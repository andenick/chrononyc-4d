"""Assemble a disconnected contact viewer from signed-by-digest capture lists."""
import argparse
import csv
import json
from pathlib import Path

import cv2
from r1_review import ROOT, read, digest
from r1d_pairs import image
from r1e_projection import sample
from r1_pilots_bounds import require

NAMES={'charlotte_st':'Charlotte Street','eastern_pkwy':'Eastern Parkway','union_square':'Union Square','astoria_33_31':'33rd St & 31st Ave'}


def desk(root,views,before,after,out):
    families=list(csv.DictReader((ROOT/'research/program/camera_plan.csv').open()))
    require(len({r['id'] for r in families})==48,'Family inventory')
    results=[]
    scenes={a:read(root/'review'/a/'scene.json') for a in NAMES}
    for shot in read(views/'captures.json'):
        area=shot['area']
        scene=scenes[area]
        file=views/shot['frame']
        year=shot['year']
        layer=root/scene['images'][str(year)]['path']
        require(digest(layer)==shot['reference'] and digest(file)==shot['sha256'],'Wrong source')
        stage,ref,stats=sample(scene,shot,cv2.imread(str(layer)),cv2.imread(str(file)))
        if shot['pose']:
            pose=shot['pose']
            label=pose['title']+' · '+str(pose['width'])+' m'
            note=pose['basis']+'. Width at the center latitude. Source boundaries and scan defects are retained.'
            family=pose['family']
        else:
            item,=[r for r in scene['inventory']['other'] if r['id']==shot['key']]
            label=item['name']
            note=item['source']+' · '+item['note']
            family=''
        results.append(dict(area=area,mode=shot['kind'],width=shot['width'],name=label,
                            date=str(year),source=year,family=family,note=note,id=shot['key'],
                            a=image(ref),b=image(stage),capture=shot['frame'],sha=shot['sha256'],
                            score=stats['score'],negative=stats['shift24'],accepted=False))
    require(len(results)==62,'Missing matched views')
    old={e['frame']:e for e in read(before/'timing.json') if 'frame' in e}
    for row in read(after/'timing.json'):
        if 'frame' not in row:
            continue
        name=row['frame']
        previous=old.pop(name)
        require(digest(before/name)==previous['sha256'] and digest(after/name)==row['sha256'],'Changed timeline')
        require(all(previous[k]==row[k] for k in ('record','source','year','width','area')),'Unpaired timeline')
        rec,=[r for r in scenes[row['area']]['records'] if r['id']==row['record']]
        detail=next((line for line in row['text'].splitlines() if any(word in line for word in
                     ['DOB','Overlapping','1490 Boston','new-building'])),None)
        note=detail or 'Former geometry retained as a candidate. The newer outline is withheld through 2004.'
        results.append(dict(area=row['area'],mode='date',width=row['width'],name='BIN '+rec['bin']+
                            (' · Former' if rec['kind']=='historic' else ' · Current'),date=str(row['year']),
                            source=row['source'],family='',note=note,id=row['record'],capture=name,
                            a=image(cv2.imread(str(before/name))),b=image(cv2.imread(str(after/name))),
                            sha=row['sha256'],prior=previous['visible'],shown=row['visible'],accepted=False))
    require(len(results)==86 and not old,'Timeline coverage')
    payload=json.dumps(dict(families=families,names=NAMES,items=results),ensure_ascii=False,
                       separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    template=(ROOT/'docs/program/desk.html').read_text()
    out.write_text(template.replace('/*DATA*/null',payload))
    require(out.stat().st_size<64_000_000,'Split private viewer before handoff')
    print(len(results),'paired views',len(families),'camera families,',out.stat().st_size,'bytes')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','views','before','after','out'):
        cli.add_argument(arg,type=Path)
    desk(**vars(cli.parse_args()))
