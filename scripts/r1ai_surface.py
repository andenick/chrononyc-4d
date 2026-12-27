"""Replay a reserved Brooklyn orbit and separate within/between-class correlations."""
from pathlib import Path
import csv
import json
import sys
from PIL import Image
import numpy as np
from qa_r1ai_surface import PLAN, DATA, MODES, RUNS
from r1ah_light import camera, read, score, measure, pin, project, classify
from r1ah_challenge import verify


def partition(signal,selected,alternative,masks):
    """Covariance decomposition of the difference, keeping full-frame normalization."""
    def z(x):
        x=np.asarray(x,float)
        if not np.isfinite(x).all() or x.std()==0:
            raise ValueError('Nonfinite or constant signal')
        return (x-x.mean())/x.std()
    if not masks or not np.all(sum(m.astype(int) for m in masks.values())==1):
        raise ValueError('Nonexclusive partition')
    y=z(signal)
    delta=z(selected)-z(alternative)
    classes={}
    for key,mask in masks.items():
        a,b=y[mask],delta[mask]
        if not len(a):
            continue
        classes[key]=dict(n=len(a),between=float(mask.mean()*a.mean()*b.mean()),
                          within=float(((a-a.mean())*(b-b.mean())).sum()/len(y)))
    result={k:sum(r[k] for r in classes.values()) for k in ('between','within')}
    gap=np.corrcoef([signal,selected,alternative])[0,1:]@[1,-1]
    if abs(sum(result.values())-gap)>1e-8:
        raise ValueError('Decomposition failed')
    return dict(classes=classes,gap=float(gap),**result)


def check_draw(mode,event,normal=.425):
    if mode not in MODES:
        raise ValueError('Unknown mode')
    verify(mode if mode in ('none','image','tag') else 'all',event,normal)
    expected=event['tagDraws'] if mode in ('terrain','terrainNative') else 0
    g=event['ground']
    if (event['skipped']!=expected or g['uInspectAerial']!=(mode in ('photoWithModels','image'))
            or g['uColorizeMix']!=int(mode not in ('native','terrainNative'))
            or g['uR1Mask']!=int(mode=='tag')):
        raise ValueError((mode,event['skipped'],expected,g))


def replay(full,root,previous,out):
    report=read(root/'report.json')
    if (report['errors'] or not report['passed'] or report['index']!=PLAN['pilot']
            or pin(full/'index.html')!=report['index']):
        raise ValueError('Unexpected build or capture failure')
    for name,digest in PLAN['before'].items():
        if pin(DATA.parent/'thirtyfourth'/name)!=digest:
            raise ValueError('Changed baseline')
    if pin(previous)!=read(DATA.parent/'thirtyfourth/verification.json')['captures']['light']['report']:
        raise ValueError('Prior camera receipt')
    events=report['events']
    if set(events)!={k+'-'+m for k in RUNS for m in MODES}:
        raise ValueError('Incomplete conditions')
    ref=events['reserve-all']
    if any(camera(ev)==camera(ref) for ev in read(previous)['events'].values()):
        raise ValueError('Repeated camera')
    groups={}
    for k in RUNS:
        for mode in MODES:
            ev=events[k+'-'+mode]
            check_draw(mode,ev)
            if (camera(ev)!=camera(ref) or ev['inventory']!=ref['inventory'] or ev['weather']!=ref['weather']
                    or (mode=='tag' and ev['sha256']!=events['reserve-tag']['sha256'])):
                raise ValueError('Pose, inventory, weather or tags drifted')
        groups[k]=measure(full,root,events,k,runs=RUNS,passes=MODES,levels={'none':0})
    _,_,y,x=project(full,ref['area'],ref)
    with Image.open(root/'reserve-tag.png') as im:
        masks=classify(np.asarray(im.convert('RGB'))[np.rint(y).astype(int),np.rint(x).astype(int)])
    interior=np.logical_and.reduce([g['interior'] for g in groups.values()])
    rows=[]
    detail={}
    for k,g in groups.items():
        for mode,frame in g['frames'].items():
            key=k+'-'+mode
            pairs={name:partition(frame,g['alts'][0],other,masks)
                   for name,other in zip(g['names'][6:],g['alts'][6:],strict=True)}
            detail[key]=dict(pairs=pairs)
            for population,mask in [('whole',np.ones_like(interior)),('interior',interior)]:
                metrics=score(frame,g['alts'],mask)
                vec=np.corrcoef(np.array([frame,*g['alts']])[:,mask])[0,1:]
                if not np.isfinite(vec).all():
                    raise ValueError('Invalid correlation')
                ix=1+int(np.argmax(vec[1:]))
                detail[key][population]={label:round(float(v),9) for label,v in zip(g['names'],vec,strict=True)}
                rows.append(dict(year=g['year'],mode=mode,population=population,
                                 rival=g['names'][ix],gap=round(float(vec[0]-vec[ix]),8),**metrics))
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    def rounded(v):
        return {k:rounded(x) for k,x in v.items()} if isinstance(v,dict) else round(v,9)
    out.with_suffix('.json').write_text(json.dumps(rounded(detail),indent=2)+'\n')
    print(len(rows),'checks,',sum(not r['passed'] for r in rows),'failed')
    return all(r['passed'] for r in rows)


if __name__=='__main__':
    if not replay(*map(Path,sys.argv[1:])):
        raise SystemExit(1)
