"""Fixed-sun snow sensitivity, preserving all control outcomes and denominators."""
from pathlib import Path
import csv
import sys
import json
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, map_coordinates
from r1af_surface import classify, camera, sources, project, score, pin, read, YEARS
from qa_r1ah_light import ROOT, RUNS, PASSES, LEVELS


def measure(full,root,events,key,*,runs=RUNS,passes=PASSES,levels=LEVELS,sun=None,rain=0):
    area='eastern_pkwy'
    ref=events[key+'-all']
    year=ref['image']
    if year!=runs[key][1] or ref['area']!=area or ref['year']!=2026 or ref['clock']!='12:00':
        raise ValueError('Changed scene')
    u,v,y,x=project(full,area,ref)
    alts=sources(full,area,u,v,year)
    names=['selected','flip','east','west','south','north']+[str(k) for k in YEARS if k!=year]
    frames={}
    for mode in passes:
        label=key+'-'+mode
        ev=events[label]
        path=root/(label+'.png')
        if (ev['sha256']!=pin(path) or camera(ev)!=camera(ref)
                or ('page' in ev and pin(path.with_suffix('.jpg'))!=ev['page'])
                or any(ev[k]!=ref[k] for k in ('inventory','weather','sun','year','clock','image','area','width','height'))
                or ev['ground']['uSunDir']!=(sun if sun is not None else read(ROOT/'design.json')['sun'])
                or abs(ev['ground']['uSnowCover']-levels.get(mode,.425))>1e-6
                or ev['ground']['uRainWetness']!=rain or ev['idle']!='yes'):
            raise ValueError(label)
        with Image.open(path) as im:
            if mode=='tag':
                pure=binary_erosion(classify(np.asarray(im.convert('RGB')))['ground'],np.ones((3,3),bool))
                interior=pure[np.rint(y).astype(int),np.rint(x).astype(int)]
            else:
                frames[mode]=map_coordinates(np.asarray(im.convert('L'),float),(y,x),order=1)
    if ref['sha256']!=events[key+'-repeat']['sha256']:
        raise ValueError('Ordinary scene did not repeat')
    return dict(frames=frames,interior=interior,year=year,alts=alts,names=names,
                ground=ref['ground'],weather=ref['weather'])


def paired(first,second,mask):
    """Compare two scenes under an identical camera and identical lighting."""
    delta=(first['frames']['image']-second['frames']['image'])[mask]
    if not np.any(delta):
        raise ValueError('Missing photographic difference')
    out={}
    for mode in LEVELS:
        d=(first['frames'][mode]-second['frames'][mode])[mask]
        out[mode]=dict(mean_abs=round(float(abs(d).mean()),6),
                       gain=round(float((delta@d)/(delta@delta)),7),
                       share_over_8=round(float((abs(d)>8).mean()),6))
    return out


def study(full,root,previous,out):
    report=read(root/'report.json')
    plan=read(ROOT/'design.json')
    if report['index']!=plan['pilot'] or pin(full/'index.html')!=plan['pilot'] or report['errors'] or not report['passed']:
        raise ValueError('Capture incomplete')
    events=report['events']
    groups={k:measure(full,root,events,k) for k in RUNS}
    a,b,c=[camera(events[k+'-all']) for k in RUNS]
    if a!=b or c[2][:3]==a[2][:3] or len({v['weather'] for v in groups.values()})!=1:
        raise ValueError('Camera or weather mismatch')
    common=groups['target']['interior']&groups['rival']['interior']
    result=dict(paired=paired(groups['target'],groups['rival'],common),
        prior={k:pin(previous/f'light-{k}.png')==events['target-'+k]['sha256'] for k in ('none','all','image','tag')},
        groups={})
    rows=[]
    for key,g in groups.items():
        masks={'whole':np.ones_like(g['interior']),'interior':g['interior']}
        if key!='reserve':
            masks['common']=common
        detail=result['groups'][key]={}
        for mode,actual in g['frames'].items():
            detail[mode]={}
            for pop,mask in masks.items():
                measured=score(actual,g['alts'],mask)
                rows.append(dict(scene=key,year=g['year'],mode=mode,population=pop,**measured))
                scores=np.corrcoef(np.array([actual,*g['alts']])[:,mask])[0,1:]
                if not np.isfinite(scores).all():
                    raise ValueError('Invalid scores')
                enemy=int(np.argmax(scores[1:]))+1
                detail[mode][pop]=dict(rival=g['names'][enemy],gap=round(float(scores[0]-scores[enemy]),7),
                    correlations={k:round(float(v),7) for k,v in zip(g['names'],scores)})
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    out.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(len(rows),'controls,',sum(not r['passed'] for r in rows),'failures')
    return all(r['passed'] for r in rows)


if __name__=='__main__':
    if not study(*map(Path,sys.argv[1:])):
        raise SystemExit(1)
