"""Apply frozen criteria around each supplied 2024 choice. Keep all missing states."""
from argparse import ArgumentParser
import json
from pathlib import Path

from transfer import HERE, DESIGN, Site, trial, gradient, digest, compact
from inspect_patches import pair,label
import cv2
import numpy as np


def compare(row,ref,target,pitch):
    a,b=[row['pixels'][k] for k in ['2024','1996']]
    result={'id':row['id']}
    if a is None or b is None:
        return dict(result,reason='missing')
    col,rownum=np.rint(np.array(a)-.5).astype(int)
    dx,dy=(np.array(b)-a)*[1,-1]*pitch
    result.update(pixel=[int(col),int(rownum)],manual_m=[dx,dy])
    h,w=ref.shape[:2]
    radius=round(10/np.mean(pitch))+2*round(5/np.mean(pitch))
    if min(col,rownum,w-col-1,h-rownum-1)<radius:
        return dict(result,reason='margin')
    selected=trial(ref,target,result['pixel'],result['pixel'],pitch)
    delta=selected['delta_m']
    return dict(result,match=selected,discrepancy_m=float(np.hypot(dx-delta[0],dy-delta[1])),
                reason='failed' if selected['reject'] else 'candidate')


def run(review,curbs,folder,files):
    assert not folder.resolve().is_relative_to(HERE.parents[3])
    folder.mkdir(parents=True,exist_ok=True)
    design=HERE/'manual-plan.json'
    assert digest(design)=='9121d96aa547812ff159fe5bab2b63924abd733b8177220fd016e9c1ad111acd'
    names=[HERE.parent/k/'points.json' for k in files]
    rows=[row for path in names for row in json.loads(path.read_text())]
    report=dict(design=digest(design),inputs={p.parent.name:digest(p) for p in names},
                registration_accepted=False,areas={})
    summary=json.loads((HERE/'summary.json').read_text())
    for slug in json.loads(DESIGN.read_text())['centers_m']:
        subset=[r for r in rows if r['slug']==slug]
        if not subset:continue
        site=Site(review,slug,curbs)
        assert summary['areas'][slug]['hashes']==site.receipts
        ref,target=[gradient(cv2.cvtColor(site.rasters[y],cv2.COLOR_BGR2GRAY)) for y in ('2024','1996')]
        shots=[]
        cases=[]
        for row in subset:
            record=compare(row,ref,target,site.pitch)
            cases.append(record)
            print(slug,row['id'],record['reason'],record.get('discrepancy_m'))
            if record['reason']=='candidate':
                shots.append(label(pair(site,record),row['id']+'  2024 / 1996'))
        if shots:
            cv2.imwrite(str(folder/(slug+'-manual.jpg')),np.vstack(shots))
        report['areas'][slug]=cases
    assert sum(map(len,report['areas'].values()))==len(rows)
    (folder/'manual.json').write_text(json.dumps(compact(report),indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ['review','curbs','out']:p.add_argument(name,type=Path)
    p.add_argument('--sets',nargs='+',choices=['pilots','atlas'],default=['pilots','atlas'])
    args=p.parse_args()
    run(args.review,args.curbs,args.out,args.sets)
