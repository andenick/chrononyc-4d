"""Independently reconcile both halves and plate against source bytes at recorded CSS coordinates."""
from pathlib import Path
from functools import lru_cache
import sys
import csv
import json
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
import numpy as np

from r1ae_field import sha, SITES

PLATES={
    'BK':('w294','parks169','bk13'),
    'BX':('v107','lease895','bronx213'),
    'MN':('witt.s30.original.jpg','west','../comparison.jpg'),
    'QN':('pic1920_19','cross.png','../Street.png')
}


def expected(qa,name,state):
    width,area,rest=name.split('-',2)
    v=state['view']
    ref=rest.split('-')[0] if rest.endswith(('-card','-plate','-zoom')) else 'prior' if rest=='register' else 'latest'
    if width=='390':
        ref='latest'
    plate=qa/'references'/PLATES[area][('latest','new','prior').index(ref)]
    if v in ('records','1951','1996','2024'):
        root=qa/'areas-c'
        key=SITES[list(PLATES).index(area)]
        left=root/(key+('-1924-1924.jpg' if v=='records' else '-1924-2026.jpg'))
        right=root/f"{key}-{'1924' if v=='records' else v}-2026.jpg"
    else:
        mode=rest.removeprefix(v+'-') if rest.startswith(v+'-') else 'normal'
        if v in ('BK-deep','BK-light','BK-reserve'):
            root=qa/'snow'
            left=root/(v[3:]+'-image.png')
            right=root/(v[3:]+'-'+mode+'.png')
        else:
            root=qa/'pairs'
            left=root/(v+('-normal.png' if mode=='season' else '-image.png'))
            if mode=='season':
                v=v[:-3]+('oct' if v.endswith('feb') else 'feb')
                mode='normal'
            right=root/(v+'-'+mode+'.png')
    return left,right,plate


@lru_cache(8)
def gray(path,scale,rotate=False):
    with Image.open(path) as im:
        if rotate:
            im=im.transpose(Image.Transpose.ROTATE_90)
        signal=np.asarray(im.convert('L'),np.float32)
    return gaussian_filter(signal,scale)


def compare(frame,base,rect,region,rotate=False):
    x,y,w,h=rect
    x0,y0,x1,y1=region
    yy,xx=np.mgrid[round(y0)+3:round(y1)-3:2,round(x0)+3:round(x1)-3:2]
    with Image.open(base) as im:
        scale=(im.height if rotate else im.width)/w
    ref=gray(base,round(max(.5,1.25*scale),3),rotate)
    target=map_coordinates(ref,((yy+.5-y)*ref.shape[0]/h-.5,(xx+.5-x)*scale-.5),order=1,mode='nearest')
    shown=frame[yy,xx]
    return dict(n=shown.size,r=round(float(np.corrcoef(shown.ravel(),target.ravel())[0,1]),5),
                mae=round(float(np.abs(shown-target).mean()),4))


def run(qa,out):
    root=qa/'field-c'
    frames=json.loads((root/'report.json').read_bytes())['frames']
    rows=[]
    for name,state in frames.items():
        src=expected(qa,name,state)
        dom=state['decoded']
        for i,path in enumerate(src):
            if sha(path)!=dom[i]['sha256']:
                raise ValueError((name,path))
        if state['dialog']:
            continue
        x,y,w,h=state['bounds']
        frame=gray(root/(name+'.jpg'),1.25)
        regions=[(x,y,x+w/2-21,y+h),(x+w/2+21,y,x+w,y+h),state['crop']]
        for i,kind in enumerate(['left','right','plate']):
            metrics=compare(frame,src[i],dom[i]['bounds'],regions[i])
            rows.append(dict(frame=name,part=kind,file=src[i].name,**metrics))
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(frames)*3,'DOM inputs,',len(rows),'visible samples')
    for kind in ('left','right','plate'):
        print(kind,min((r['r'],r['frame']) for r in rows if r['part']==kind))


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
