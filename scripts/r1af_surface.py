"""Compare surface classes and source alternatives on a fixed projection."""
import csv
import sys
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from r1ae_winter import supports, score, sources, project, pin, read, YEARS


def split(actual, left, right, ratio=1, phone=False):
    h,w,c=actual.shape
    x=round(w/2)
    lo,hi=(24,24) if phone else (178,131)
    lo,hi=lo*ratio,h-hi*ratio
    if hi<=lo or x<=24*ratio or c!=3:
        raise ValueError('Insufficient canvas')
    result={}
    for name,target,a,b in [('source',left,16*ratio,x-8*ratio),('right',right,x+8*ratio,w-16*ratio)]:
        if target is None:
            continue
        if target.shape!=actual.shape:
            raise ValueError('Canvas changed')
        delta=np.abs(target[lo:hi,a:b].astype(np.int16)-actual[lo:hi,a:b])
        med=float(np.median(delta))
        share=float(np.mean(delta.max(axis=2)<=8))
        result[name]=dict(n=delta.size//3,median=med,in8=round(share,6),passed=med<=2 and share>=.98)
    return result


def classify(rgb):
    """Use pure tags only. Mixed pixels and uninstrumented materials stay unknown."""
    rgb=rgb.astype(np.int16)
    masks={}
    for name,color in [('ground',[0,255,0]),('up',[255,0,0]),('other',[0,0,255])]:
        masks[name]=np.abs(rgb-color).max(axis=-1)<=8
    masks['unknown']=~np.logical_or.reduce(list(masks.values()))
    return masks

MODES=('normal','snowOff','photoWithModels','repeat','image')
SITES=('BK','BX','reserve')


def contributions(scene,reference,competitor,masks):
    """Decompose a full correlation difference without renormalizing subgroups."""
    def z(a):
        a=np.asarray(a,dtype=float)
        return (a-a.mean())/a.std()
    terms=z(scene)*(z(reference)-z(competitor))
    if not np.all(np.isfinite(terms)) or not np.all(sum(m.astype(int) for m in masks.values())==1):
        raise ValueError('Invalid support or constant signal')
    return {k:float(terms[m].sum()/terms.size) for k,m in masks.items()}


def measure(full,root,events,name):
    event=events[name+'-normal']
    image=event['image']
    u,v,y,x=project(full,event['area'],event)
    src=sources(full,event['area'],u,v,image)
    labels=['upright','flip','east20','west20','south20','north20',*[str(k) for k in YEARS if k!=image]]
    projected={}
    tags=None
    for mode in (*MODES,'tag','black','white','blank'):
        key=name+'-'+mode
        state=events[key]
        path=root/(key+'.png')
        if state['sha256']!=pin(path) or state['inventory']!=event['inventory']:
            raise ValueError(key)
        for k in ('year','image','area','weather','clock','width','height'):
            if state[k]!=event[k]:
                raise ValueError((key,k))
        if mode!='blank':
            for k in ('projectionMatrix','viewMatrix','modelMatrix'):
                if state['ground'][k]!=event['ground'][k]:
                    raise ValueError((key,k))
        with Image.open(path) as pic:
            if pic.size!=(event['width'],event['height']):
                raise ValueError('Pixel scale changed')
            if mode=='tag':
                tags=classify(np.asarray(pic.convert('RGB'))[np.rint(y).astype(int),np.rint(x).astype(int)])
            else:
                projected[mode]=map_coordinates(np.asarray(pic.convert('L'),float),(y,x),order=1)
    masks=supports(*(projected[k] for k in ('normal','repeat','black','white','blank')))
    masks['ground']=tags['ground']
    counts={k:dict(n=int(m.sum()),visible=int((m&masks['visible']).sum()),
                   paired=int((m&masks['paired']).sum())) for k,m in tags.items()}
    return dict(event=event,masks=masks,tags=tags,counts=counts,labels=labels,src=src,projected=projected)


def camera(event):
    return [event['ground'][k] for k in ('modelMatrix','projectionMatrix','viewMatrix')]


def study(full,root,out,sites=SITES):
    report=read(root/'report.json')
    if report['index']!=pin(full/'index.html') or report['errors']:
        raise ValueError('Capture mismatch')
    if sites==SITES and not report['passed']:
        raise ValueError('Incomplete run')
    rows=[]
    detail={}
    for site in sites:
        pair={m:measure(full,root,report['events'],site+'-'+m) for m in ('feb','oct')}
        winter,fall=pair.values()
        a,b=winter['event'],fall['event']
        if camera(a)!=camera(b) or any(a[k]!=b[k] for k in ('image','year','area','clock')):
            raise ValueError('Mismatched seasons')
        if not (a['ground']['uSnowCover']>0 and b['ground']['uSnowCover']==0):
            raise ValueError('Snow contrast missing')
        common=winter['tags']['ground'] & fall['tags']['ground']
        for month,d in pair.items():
            key=site+'-'+month
            info=detail[key]={'counts':d['counts'],'weather':d['event']['weather'],'decomposition':{},
                              'sameAerialPixels':bool(np.array_equal(winter['projected']['image'],fall['projected']['image']))}
            d['masks']['common']=common
            for mode in MODES:
                scene=d['projected'][mode]
                values=np.corrcoef(np.array([scene,*d['src']]))[0,1:]
                rival=1+int(np.argmax(values[1:]))
                weights=contributions(scene,d['src'][0],d['src'][rival],d['tags'])
                gap=values[0]-values[rival]
                if abs(sum(weights.values())-gap)>1e-8:
                    raise ValueError('Component sum')
                info['decomposition'][mode]=dict(rival=d['labels'][rival],gap=round(float(gap),7),
                    components={k:round(v,7) for k,v in weights.items()},
                    correlations=dict(zip(d['labels'],map(lambda v:round(float(v),7),values))))
                for label,mask in d['masks'].items():
                    rows.append(dict(group=key,image=a['image'],mode=mode,population=label,**score(scene,d['src'],mask)))
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    out.with_suffix('.json').write_text(json.dumps(detail,indent=2)+'\n')
    print(len(rows),'checks,',sum(not r['passed'] for r in rows),'failed')
    return all(r['passed'] for r in rows)


if __name__=='__main__':
    if not study(*map(Path,sys.argv[1:4]),tuple(sys.argv[4:]) or SITES):
        raise SystemExit(1)
