"""Prepare a private contact sheet and reconcile new evidence with the P0 queue."""
from __future__ import annotations
import argparse
import base64
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re

from PIL import Image

from r1_review import ROOT, digest, read, YEARS

RESEARCH=ROOT/'research/r1'
SECOND=RESEARCH/'second'


def priority():
    """Return recorded observations, preserving the original proposed tests."""
    with (RESEARCH/'followup/queue.csv').open(encoding='utf8',newline='') as f:
        rows={r['id']:r for r in csv.DictReader(f) if r['priority']=='P0'}
    findings={}
    for item in read(SECOND/'bx_bk/decisions.json'):
        key=item['id']
        if item['area']!=rows[key]['area'] or item['camera_ids']!=rows[key]['camera_ids'].split():
            raise ValueError('Camera mismatch '+key)
        findings[key]=dict(result=item['disposition'],finding=item['finding'],limit=item['limit'],
                           report='R1B_BX_BK.md',receipts=item['evidence'])
    for line in (ROOT/'docs/program/R1B_MN_QN.md').read_text().splitlines():
        if not line.startswith('**F-'):
            continue
        label,text=line[2:].split('** ',1)
        keys,subject=label.split(' · ',1)
        for key in keys.split(' and '):
            findings[key]=dict(result=subject,finding=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',text),
                               limit='Historical approval remains open.',report='R1B_MN_QN.md')
    if set(rows)!=set(findings) or len(rows)!=32:
        raise ValueError('Missing P0 evidence')
    return [dict(**rows[k],observation=v,historical_approval=False) for k,v in findings.items()]


def expected(root):
    tasks={}
    for slug in ('union_square','astoria_33_31','charlotte_st','eastern_pkwy','separate_3029669'):
        scene=read(root/'review'/slug/'scene.json')
        if scene['public'] is not False or scene['registration_accepted'] is not False:
            raise ValueError(slug)
        damage={y:set(scene['masks'].get(str(y),{}).get('affected',[])) for y in YEARS}
        for row in scene['records']:
            for year in YEARS:
                affected=row['id'] in damage[year]
                if affected or row['prior']!='inside':
                    tasks[slug,row['id'],year]=(row['prior'],affected)
    if (len(tasks),sum(hit for _,hit in tasks.values()))!=(838,82):
        raise ValueError('Reconcile new task scope')
    return tasks


def verify_pair(r,tasks,folder):
    if (r['prior'],r['seam'])!=tasks.pop((r['area'],r['id'],r['year'])):
        raise ValueError('Wrong observation')
    path=folder/r['file']
    if (path.resolve().parent!=folder.resolve() or digest(path)!=r['sha256']
        or r['historical_review']!='open' or r['span_m']<r['max_dimension_m']):
        raise ValueError('Check source, crop or approval '+r['file'])
    return path


def make(root,folder,target):
    if target.resolve().is_relative_to(ROOT) or target.resolve().is_relative_to(root.resolve()):
        raise ValueError('Separate private delivery folder required')
    tasks=expected(root)
    rows=read(folder/'pairs.json')
    groups={}
    for r in rows:
        path=verify_pair(r,tasks,folder)
        group=groups.setdefault((r['area'],r['id']),dict(
            **{k:r[k] for k in ('area','id','label','bin','prior','span_m')},seam=False,images=[]))
        with Image.open(path) as im:
            if im.size!=(448,224):
                raise ValueError(path)
            buf=io.BytesIO()
            im.save(buf,format='WEBP',quality=88,method=2)
        group['images'].append(dict(year=r['year'],hash=r['sha256'],seam=r['seam'],
                                     url='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()))
        group['seam']|=r['seam']
    if tasks or len(groups)!=252:
        raise ValueError('Incomplete captures')
    template=(ROOT/'docs/program/r1b_inspection.html').read_text()
    target.write_text(template.replace('/*DATA*/[]',json.dumps(list(groups.values()),ensure_ascii=False).replace('<',r'\u003c')))
    print('Verified',len(rows),'pairs',len(groups),'records',Counter(r['prior'] for r in groups.values()))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('build','pairs','output'):
        cli.add_argument(name,type=Path)
    args=cli.parse_args()
    make(args.build,args.pairs,args.output)
