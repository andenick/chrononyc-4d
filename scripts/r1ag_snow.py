"""Pinned, full-factorial snow contrasts in projected image space."""
import csv
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, map_coordinates
from r1af_surface import camera, classify, project, sources, score, YEARS, pin, read

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtythird'
MODES=('none','ground','up','groundUp','other','groundOther','models','all')
SCENES={'deep':('02-01',152,1996),'light':('02-14',51,1996),'reserve':('02-14',51,2024)}


def effects(frames):
    """All four matched on-minus-off pairs for each independently toggled term."""
    results={}
    for bit,name in [(1,'ground'),(2,'up'),(4,'other')]:
        pairs={}
        for i,off in enumerate(MODES):
            if i&bit:
                continue
            diff=frames[MODES[i|bit]].astype(float)-frames[off]
            pairs[off]=dict(mean=round(float(diff.mean()),6),abs=round(float(np.abs(diff).mean()),6),
                            over8=int((np.abs(diff)>8).sum()))
        results[name]=dict(pairs=pairs,average=round(sum(x['mean'] for x in pairs.values())/4,6))
    return results


def angles(tags,slope):
    """Diagnostic only. Derivatives do not distinguish upsides from undersides."""
    valid=(tags['up']|tags['other'])&(slope[:,2]==255)
    geometric,normal=slope[valid,:2].astype(float).T/255
    result={'n':len(geometric)}
    for threshold in (.55,.70,.90):
        a=geometric>=threshold
        b=normal>=threshold
        result[str(threshold)]={k:int(v.sum()) for k,v in dict(
            both=a&b,geometric_only=a&~b,normal_only=~a&b,neither=~a&~b,
            near_boundary=(np.minimum(abs(geometric-threshold),abs(normal-threshold))<=1/255)).items()}
    return result


def run(full,root,out):
    report=read(root/'report.json')
    plan=read(DATA/'design.json')
    station=full/'data/usw00094728_daily_1869_2026.json.gz'
    if (not report['passed'] or report['errors'] or report['index']!=plan['index']
            or pin(full/'index.html')!=plan['index'] or pin(station)!=plan['weather']):
        raise ValueError('Unrecognized inputs')
    with gzip.open(station) as f:
        days=json.load(f)['days']
    events=report['events']
    prior=read(root.parent/'pairs/report.json')['events']
    detail={}
    rows=[]
    for group,(day,depth,year) in SCENES.items():
        event=events[group+'-all']
        date='2026-'+day
        area='eastern_pkwy'
        if (days[date][2:6]!=[0,0,depth,0] or not event['weather'].startswith(date)
                or abs(event['ground']['uSnowCover']-min(1,depth/120))>1e-6
                or event['area']!=area or event['clock']!='12:00' or event['image']!=year or event['year']!=2026):
            raise ValueError(group)
        u,v,y,x=project(full,area,event)
        refs=sources(full,area,u,v,year)
        labels=['upright','flip','east20','west20','south20','north20',*[str(k) for k in YEARS if k!=year]]
        frames={}
        masks={}
        for mode in ('tag','slope',*MODES,'repeat','image'):
            key=group+'-'+mode
            state=events[key]
            path=root/(key+'.png')
            if (state['sha256']!=pin(path) or camera(state)!=camera(event) or
                any(state[k]!=event[k] for k in ('inventory','year','image','area','weather','clock','width','height')) or
                ('page' in state and state['page']!=pin(path.with_suffix('.jpg')))):
                raise ValueError(key)
            with Image.open(path) as pic:
                if pic.size!=(790,710):
                    raise ValueError('Bad dimensions')
                if mode in ('tag','slope'):
                    rgb=np.asarray(pic.convert('RGB'))
                    indices=(np.rint(y).astype(int),np.rint(x).astype(int))
                    masks[mode]=rgb[indices]
                    if mode=='tag':
                        interior=binary_erosion(classify(rgb)['ground'],np.ones((3,3),bool))[indices]
                else:
                    frames[mode]=map_coordinates(np.asarray(pic.convert('L'),float),(y,x),order=1)
        tags=classify(masks['tag'])
        info=detail[group]=dict(weather=event['weather'],depth=depth,cover=min(1,depth/120),
            counts={k:int(v.sum()) for k,v in tags.items()},angles=angles(tags,masks['slope']),
            effects=effects(frames),repeat=event['sha256']==events[group+'-repeat']['sha256'],scores={})
        # Additional sensitivity only. Keep both planned populations and all failures.
        delta=np.abs(frames['up']-frames['none'])
        info['sensitivity']=dict(
            maxChangeOnGround=round(float(delta[tags['ground']].max()),6),
            maxChangeInside=round(float(delta[interior].max()),6),
            interior={k:score(frame,refs,interior) for k,frame in frames.items()})
        if not info['repeat'] or not np.array_equal(frames['all'],frames['repeat']):
            raise ValueError('Unstable capture')
        for mode,scene in frames.items():
            values=info['scores'][mode]={}
            for name,mask in [('whole',np.ones(len(u),bool)),('ground',tags['ground'])]:
                counts=score(scene,refs,mask)
                rows.append(dict(group=group,image=year,mode=mode,population=name,**counts))
                cor=np.corrcoef(np.array([scene,*refs])[:,mask])[0,1:]
                if not np.isfinite(cor).all():
                    raise ValueError('Undefined score')
                rival=1+int(np.argmax(cor[1:]))
                values[name]=dict(rival=labels[rival],gap=round(float(cor[0]-cor[rival]),7),
                    correlations={k:round(float(c),7) for k,c in zip(labels,cor)})
    detail['deep']['prior']={k:events['deep-'+k]['sha256']==prior['BK-feb-'+old]['sha256']
                               for k,old in [('all','normal'),('models','snowOff'),('tag','tag'),('image','image')]}
    detail['light']['same_image']=events['deep-image']['sha256']==events['light-image']['sha256']
    a,b,c=[camera(events[k+'-all']) for k in SCENES]
    if a!=b or c[2][:3]==a[2][:3]:
        raise ValueError('Invalid camera contrast')
    with out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    out.with_suffix('.json').write_text(json.dumps(detail,indent=2)+'\n')
    failures=sum(not r['passed'] for r in rows)
    print(len(rows),'checks,',failures,'failed')
    return not failures


if __name__=='__main__':
    if not run(*map(Path,sys.argv[1:])):
        raise SystemExit(1)
