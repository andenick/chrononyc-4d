"""Reproject the supplied image to a fixed camera with no offset optimization."""
import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from pyproj import Geod

from r1_pilots_bounds import require
from r1_review import digest
from r1e_stage import Frame

cv2.setNumThreads(1)
SCALE={'charlotte_st':[700,160],'eastern_pkwy':[700,180,85],
       'union_square':[600,170],'astoria_33_31':[560,120]}


def sample(scene,shot,source,frame):
    # CSS sizes can differ slightly from the backing buffer due to rounding.
    dpr=1 if shot['width']==1440 else 2
    top=round(shot['canvas']['y']*dpr)
    w=round(shot['canvas']['width'])*dpr
    h=round(shot['canvas']['height'])*dpr
    stage=frame[top:top+h,:w]
    require(stage.shape[:2]==(h,w),'Cropped stage')
    left,bottom,right,upper=scene['box']
    pose=shot['pose']
    paths=[]
    if shot['kind']=='plan':
        width=shot['key']
        require(width in SCALE[shot['area']] and pose['width']==width and pose['pixels']==[w,h],'Wrong camera')
        cx,cy=pose['center']
        geo=Frame(scene)
        geod=Geod(ellps='WGS84')
        # Independently take two geodesic steps from the recorded center.
        east,west=[geo.local(*geod.fwd(*pose['wgs84'],az,width/2)[:2]) for az in (90,270)]
        dx,dy=np.subtract(east,west)
        azimuth=-np.arctan2(dy,dx)
        span=np.hypot(dx,dy)
        actual=2/pose['projection'][0]
        require(abs(actual-span)<.02 and abs(pose['north']-azimuth)<.0001,'Ground width or north drift')
        require(np.linalg.norm(np.subtract(geo.local(*pose['wgs84']),(cx,cy)))<.001,'Center drift')
        error=round(float(abs(actual-span)),6)
    else:
        require(not pose,'Unexpected lock')
        item,=[r for r in scene['inventory']['other'] if r['id']==shot['key']]
        paths=item['paths']
        azimuth=0
        error=None
        full=max(right-left,(upper-bottom)*w/h)*1.06
        cx,cy=(left+right)/2,(upper+bottom)/2
        span=full
        if paths:
            xy=np.concatenate(paths)
            cx,cy=(xy.min(axis=0)+xy.max(axis=0))/2
            dx,dy=np.ptp(xy,axis=0)
            span=max(full/16,dx*1.6,55,dy*1.85*w/h,55*w/h)
    a,b=np.cos(azimuth),np.sin(azimuth)
    m=span/w
    px=(np.arange(w,dtype=np.float32)+.5-w/2)*m
    py=(h/2-.5-np.arange(h,dtype=np.float32))[:,None]*m
    east=cx+a*px+b*py
    north=cy-b*px+a*py
    u=(east-left)*source.shape[1]/(right-left)-.5
    v=(upper-north)*source.shape[0]/(upper-bottom)-.5
    ref=cv2.remap(source,u.astype('float32'),v.astype('float32'),cv2.INTER_LINEAR,borderValue=(43,32,18))
    mask=(u>=2)&(v>=2)&(u<source.shape[1]-2)&(v<source.shape[0]-2)
    mask[:int(.26*h)]=False
    mask[int(.79*h):]=False
    orange=cv2.inRange(stage,(37,110,251),(45,118,255))
    expected=np.zeros_like(orange)
    for path in paths:
        xy=(np.array(path)-[cx,cy])/m
        pts=xy @ np.array([[a,-b],[-b,-a]]) + np.array([w/2-.5,h/2-.5])
        cv2.polylines(expected,[np.rint(pts).astype('int32')],False,255,1)
    if paths:
        distance=cv2.distanceTransform(255-orange,cv2.DIST_L2,5)
        visible=expected[mask]>0
        hit=round(float(np.mean(distance[mask][visible]<=3)),5) if visible.any() else 0.
        mask[cv2.dilate(expected,np.ones((15,15),np.uint8))>0]=False
    else:
        hit=None
    mask[:,1::2]=False
    require(np.count_nonzero(mask)>50000,'Missing reference support')
    actual=cv2.cvtColor(stage,cv2.COLOR_BGR2GRAY)[mask]
    def corr(img):
        return round(float(np.corrcoef(actual,cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[mask])[0,1]),5)
    score=corr(ref)
    flip=corr(ref[::-1])
    shift=corr(np.roll(ref,24,axis=1))
    counts=dict(pixels=int(mask.sum()),score=score,inverted=flip,shift24=shift,span_error_m=error,
                outline_hit=hit,orange=int(np.count_nonzero(orange)),accepted=False)
    return stage,ref,counts


def run(root,frames,out):
    result=[]
    captures=json.loads((frames/'captures.json').read_bytes())
    for shot in captures:
        scene=json.loads((root/'review'/shot['area']/'scene.json').read_bytes())
        asset=scene['images'][str(shot['year'])]
        path=root/asset['path']
        png=frames/shot['frame']
        require(digest(path)==shot['reference']==asset['sha256'] and digest(png)==shot['sha256'],'Identity mismatch')
        _,_,row=sample(scene,shot,cv2.imread(str(path)),cv2.imread(str(png)))
        result.append(dict(frame=shot['frame'],**row))
    with out.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)
    require(len({r['frame'] for r in result})==62,'Coverage')
    failed=[r for r in result if not(r['score']>.86 and r['score']>r['inverted']+.20 and
             r['score']>r['shift24']+.01 and (r['outline_hit'] is None or r['outline_hit']>.95))]
    print(len(result),'compared,',len(failed),'to review. Minimum score',min(r['score'] for r in result))
    for r in failed:
        print(r)
    require(not failed,'Inspect controls')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ['root','frames','out']:
        cli.add_argument(name,type=Path)
    run(**vars(cli.parse_args()))
