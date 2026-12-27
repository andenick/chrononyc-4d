"""Produce a self-contained visual and archive review index from a QA run."""
import argparse
import csv
from base64 import b64encode
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]


AREAS={'charlotte_st':'BX','eastern_pkwy':'BK','union_square':'MN','astoria_33_31':'QN'}
LABELS=[y+suffix for y in ('1924','1947','1951','1996','2024') for suffix in ('','-outline')]
LABELS+=['swipe','mass','selected']


def check_matrix(register):
    remaining={(a,w,l) for a in AREAS for w in (390,1440) for l in LABELS}
    for row in register:
        slot=(row['area'],row['width'],row['label'])
        if (slot not in remaining or row['accepted'] is not False
                or row['frame']!='{1}-{0}-{2}.png'.format(*slot)):
            raise ValueError('Unexpected, promoted or duplicate view')
        remaining.remove(slot)
    if remaining:
        raise ValueError('Missing comparison frames')
    with (ROOT/'research/program/camera_plan.csv').open(encoding='utf8',newline='') as file:
        shots=list(csv.DictReader(file))
    ids={(f'V-{code}-{n:02}',area,'pending') for area,code in AREAS.items() for n in range(1,13)}
    if len(shots)!=48 or {(r['id'],r['area'],r['status']) for r in shots}!=ids:
        raise ValueError('Review the camera plan before changing R1')
    return shots


def gallery(frames: Path, out: Path, expanded=False, investigated=False):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("Write this private review outside the checkout")
    register=json.loads((frames/'frames.json').read_text())
    shots=check_matrix(register)
    pictures={}
    for row in register:
        source=frames/row['frame']
        if hashlib.sha256(source.read_bytes()).hexdigest()!=row['sha256']:
            raise ValueError(source)
        jpeg=subprocess.check_output(['convert',str(source),'-resize','1250x1280>','-quality','86','jpg:-'])
        key=f"{row['area']}/{row['width']}/{row['label']}"
        if key in pictures:
            raise ValueError(key)
        pictures[key]="data:image/jpeg;base64,"+b64encode(jpeg).decode()
    data={'images':pictures,'shots':shots,'frames':register}
    for table in ('decisions','receipts'):
        data[table]=json.loads((ROOT/f'research/r1/archives/{table}.json').read_text())
    with (ROOT/'research/r1/followup/queue.csv').open(encoding='utf8',newline='') as file:
        todo=list(csv.DictReader(file))
    by_shot={shot['id']:shot['area'] for shot in shots}
    parents={d['id']:d['area'] for d in data['decisions']}
    if (len(todo)!=80 or len({t['id'] for t in todo})!=80
            or {s for t in todo for s in t['camera_ids'].split()}!=set(by_shot)
            or {t['parent'] for t in todo}!=set(parents)):
        raise ValueError('Incomplete R1 archive coverage')
    for t in todo:
        if (t['status'] not in {'pending','held'} or t['export_allowed_public_tiles']!='false'
                or t['area']!=parents[t['parent']] or not t['camera_ids'].split()
                or any(t['area']!=by_shot[k] for k in t['camera_ids'].split())):
            raise ValueError(t['id'])
    if expanded or investigated:
        from r1b_inspection import priority
        results={r['id']:r['observation'] for r in priority()}
        if investigated:
            from r1c_findings import investigations
            results.update(investigations(todo))
            if set(results) != {r['id'] for r in todo}:
                raise ValueError('Incomplete research crosswalk')
            data['investigated']=True
        for item in todo:
            if item['id'] in results:
                item['review']=results[item['id']]
    data['todo']=sorted(todo,key=lambda r:r['priority'])
    template=(ROOT/'docs/program/gallery.html').read_text()
    out.write_text(template.replace('/*EVIDENCE*/{}',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('frames',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--expanded',action='store_true')
    cli.add_argument('--investigated',action='store_true')
    args=cli.parse_args()
    gallery(args.frames,args.out,args.expanded,args.investigated)
