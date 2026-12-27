"""Projected fixed, visible and paired-control populations for the pilot winter experiment."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from r1z_ground import project, YEARS, pin, read


def compare(frame, source, scene, fraction, ratio=1):
    """Canvas only. The toolbar, divider and slider are DOM elements."""
    h,w=frame.shape[:2]
    x=round(w*fraction)
    lo,hi=int(178*ratio),h-int(131*ratio)
    if hi<=lo:
        lo,hi=0,h
    results={}
    for name,target,a,b in [('source',source,16*ratio,x-8*ratio),('scene',scene,x+8*ratio,w-16*ratio)]:
        region=np.s_[lo:hi,int(a):int(b),:]
        diff=np.abs(frame[region].astype(int)-target[region])
        median=float(np.median(diff))
        share=float(np.mean(np.max(diff,axis=2)<=8))
        results[name]=dict(n=diff.size//3,median=median,in8=round(share,6),
                           passed=bool(median<=2 and share>=.98))
    return results


def supports(actual, repeat, black, white, blank):
    stable=np.abs(actual-repeat)<=5
    return {'whole':np.ones_like(actual,dtype=bool),
            'visible':stable & (white-black>=200),
            'paired':stable & (np.abs(actual-blank)>12)}


def score(actual, alternatives, mask):
    count=int(mask.sum())
    kept=count/len(mask)
    values=np.full(9,np.nan)
    if count>1:
        with np.errstate(invalid='ignore',divide='ignore'):
            values=np.corrcoef(np.array([actual,*alternatives])[:,mask])[0,1:]
    def fmt(v):
        return round(float(v),5) if np.isfinite(v) else None
    return dict(n=count,kept=fmt(kept),fixed=fmt(values[0]),flip=fmt(values[1]),
                shift=fmt(max(values[2:6])),wrong=fmt(max(values[6:])),
                passed=bool(count>100 and kept>=.25 and np.isfinite(values).all() and values[0]>max(values[1:])))


def sources(full,area,u,v,year):
    layers=read(full/'maps'/area/'maps_manifest.json')['layers']
    cache={}
    def sample(key,dx=0,dy=0,flip=False):
        if key not in cache:
            with Image.open(full/'orthos'/f'{area}_{key}.png') as im:
                cache[key]=np.asarray(im.convert('L'),float)
        im=cache[key]
        x,y=u*1024-.5+dx,(1-v if flip else v)*1024-.5+dy
        mat=next(l for l in layers if l['year']==key).get('registration')
        if mat:
            x,y=np.asarray(mat['inverse_affine_px'])@np.stack([x,y,np.ones_like(x)])
        return map_coordinates(im,((y+.5)*im.shape[0]/1024-.5,(x+.5)*im.shape[1]/1024-.5),
                               order=1,mode='nearest')
    return [sample(year),sample(year,flip=True),
            *[sample(year,x,y) for x,y in ((20,0),(-20,0),(0,20),(0,-20))],
            *[sample(k) for k in YEARS if k!=year]]


def run(full,frames,out):
    report=read(frames/'report.json')
    assert not report['errors'] and report['index']==pin(full/'index.html')
    events=report['events']
    rows=[]
    populations={}
    for name,e in events.items():
        if not name.endswith('-image'):continue
        group=name.split('-')[0]
        area=e['area']
        u,v,row,col=project(full,area,e)
        images={}
        for key,d in events.items():
            if key.split('-')[0]!=group:continue
            path=frames/(key+'.jpg')
            assert pin(path)==d['sha256'] and d['image']==e['image']
            if d['ground']:
                for attr in ('projectionMatrix','viewMatrix','modelMatrix'):
                    assert d['ground'][attr]==e['ground'][attr]
            with Image.open(path) as pic:
                images[key.split('-')[1]]=map_coordinates(np.asarray(pic.convert('L'),float),(row,col),order=1)
        masks=supports(*(images[k] for k in ['normal','repeat','black','white','blank']))
        reference=sources(full,area,u,v,e['image'])
        populations[group]={'total':len(u),'both':int((masks['visible']&masks['paired']).sum()),
                            'visible_only':int((masks['visible']&~masks['paired']).sum()),
                            'paired_only':int((~masks['visible']&masks['paired']).sum()),
                            'neither':int((~masks['visible']&~masks['paired']).sum())}
        for mode,actual in images.items():
            if mode in ('black','white','blank'):continue
            for population,mask in masks.items():
                rows.append(dict(group=group,image=e['image'],mode=mode,population=population,
                                 **score(actual,reference,mask)))
    if not rows:raise ValueError('No completed groups')
    with out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    out.with_suffix('.json').write_text(json.dumps(populations,indent=2)+'\n')
    print(len(rows),'tests,',sum(not r['passed'] for r in rows),'failed')
    if not all(r['passed'] for r in rows):raise SystemExit(1)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
