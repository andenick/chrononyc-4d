"""Verify pilot framing against all vertices and measure depth-tested subject loss."""
import sys
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion
from qa_r1am_subjects import DATA,PLAN,arrays,ZONES
from r1ah_light import read,pin,camera


def bounds(xyz,ev):
    # GLBs here use already-local coordinates. In particular, the position of the
    # terrain mesh is NOT an offset to be applied to the building.
    proj,view=[np.array(ev['ground'][k]).reshape(4,4).T for k in ('projectionMatrix','viewMatrix')]
    h=np.c_[xyz,np.ones(len(xyz))]@(proj@view).T
    if (h[:,3]<=0).any() or (np.abs(h[:,2])>h[:,3]).any():
        raise ValueError('Depth clipping')
    w,height=ev['css'][2:]
    xy=(h[:,:2]/h[:,3:4]*[1,-1]+1)*[w/2,height/2]
    x,y=xy.min(0)
    right,bottom=xy.max(0)
    clearance=[x,y,w-right,height-bottom]
    clearance.extend(max(left-right,top-bottom,x-end,y-base) for left,top,end,base in ev['panels'])
    return dict(box=np.round([x,y,right,bottom],2).tolist(),clearance=round(float(min(clearance)),3),
                inside=bool(min(clearance)>=8))


def mask(frame,color):
    return (np.abs(frame.astype('int16')-color)<=8).all(2)


def measure(isolated,coded,ev):
    subject=mask(isolated,[255,0,0])
    core=binary_erosion(subject,np.ones((3,3),bool))
    if core.sum()<=100:
        raise ValueError('Insufficient subject area')
    yy,xx=np.where(core)
    x=(xx+.5)*ev['css'][2]/ev['width']
    y=(yy+.5)*ev['css'][3]/ev['height']
    covered=np.zeros(len(xx),bool)
    for left,top,right,bottom in ev['panels']:
        covered|=(x>=left)&(x<right)&(y>=top)&(y<bottom)
    ids=[mask(coded,c)[core] for c in ([255,0,0],[0,255,0],[0,0,255])]
    kept,terrain,other=ids
    n=len(kept)
    return dict(interior=n,subject=int(kept.sum()),terrain=int(terrain.sum()),
                neighbor=int(other.sum()),unclassified=int((~(kept|terrain|other)).sum()),
                panelOverSubject=int((covered&kept).sum()),usable=round(float((kept&~covered).mean()),6))


def evaluate(site,folder):
    report=read(folder/'report.json')
    if not report['passed'] or report['errors'] or report['index']!=pin(site/'index.html'):
        raise ValueError('Build mismatch or test errors')
    area=report['area']
    prior=report['prior']
    result={}
    events=report['events']
    used=set()
    for k,e in events.items():
        if (e['sha256']!=pin(folder/(k+'.png')) or
            ('page' in e and e['page']!=pin(folder/(k+'.jpg'))) or
            e['year']!=2026 or e['clock']!='13:00' or e['image']!=1996 or
            e['idle']!='yes' or not e['weather'].startswith('2026-04-26')):
            raise ValueError('Frame or time changed '+k)
        if e['mode'] in ('all','repeat'):
            if not len(e['draws'])==3 or not all(0<x<250 for x in e['draws']):
                raise ValueError('Draw budget '+k)
            if e['draws'][-1]!=int(e['stats'].split('Calls: ')[1]):
                raise ValueError('HUD '+k)
    for v in PLAN['views']:
        if v['area']!=area:continue
        uid=v['uid']
        short=uid.split('_')[-1]
        path=site/'tilesets'/ZONES[area]/'meshes'/(uid+'.glb')
        vertices=np.vstack([pos for pos,_,_ in arrays(path.read_bytes())])
        record=result[uid]={'model':pin(path)}
        for side in (['control'] if prior else ['first','other']):
            base=short+'-'+side
            event=events[base]
            for suffix in ['','-isolated','-coded','-repeat']:
                k=base+suffix
                item=events[k]
                used.add(k)
                if (item['uid']!=uid or uid not in item['inventory']['attached'] or
                    item['inventory']!=event['inventory'] or
                    (suffix in ('-isolated','-coded') and not item['hits']) or
                    (suffix not in ('-isolated','-coded') and camera(item)!=camera(event))):
                    raise ValueError(k)
            def rgb(mode):
                with Image.open(folder/(base+'-'+mode+'.png')) as pic:
                    return np.asarray(pic.convert('RGB'))
            check=dict(**bounds(vertices,event),**measure(rgb('isolated'),rgb('coded'),event),
                       exactRepeat=event['sha256']==events[base+'-repeat']['sha256'],draws=event['draws'])
            check['passed']=check['inside'] and check['usable']>=.9 and check['exactRepeat']
            record[side]=check
        if not prior:
            used.update({short+'-start',short+'-back'})
            a,b=events[short+'-start'],events[short+'-back']
            record['return']=dict(sameCanvas=a['sha256']==b['sha256'],sameCamera=camera(a)==camera(b),
                                  sameInventory=a['inventory']==b['inventory'])
            if camera(events[short+'-first'])==camera(events[short+'-other']):
                raise ValueError('Repeated viewpoint')
    if used!=set(events) or not result:
        raise ValueError('Incomplete sequence')
    return result


if __name__=='__main__':
    print(json.dumps(evaluate(*map(Path,sys.argv[1:])),indent=2))
