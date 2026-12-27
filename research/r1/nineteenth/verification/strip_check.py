"""Probe projected triangle interiors in both sets of desktop B screenshots."""
from evaluate_ground import HERE, PRIOR, read, pin, triangles
from pathlib import Path
from PIL import Image
import json
import numpy as np
import sys


def run(directory,out):
    src=HERE.parent/'terrain/b.json'
    views=read(src)
    poses=read(PRIOR/'4920.json')['locations']
    receipts=dict(source=pin(src),approved=False,public=False,charts={})
    for k,cells in views.items():
        xyz=triangles(cells)
        s,t,z=xyz.transpose(2,0,1)
        h=np.ptp(z)
        length=round(poses[k]['reach'],3)
        # Desktop viewBox at 900 CSS pixels in a centered panel.
        x=222+(68+s*684/length+t*10)*900/820
        y=34+(107-58*(z-z.min())/max(.45,h)-11*t)*900/820
        x,y=x.mean(1).astype(int),y.mean(1).astype(int)
        data=receipts['charts'][k]=dict(triangles=len(x),min_mm=round(z.min()*1000),max_mm=round(z.max()*1000))
        pair=[]
        for variant in ('survey','survey-study'):
            path=directory/variant/(k+'-strip.png')
            img=np.array(Image.open(path).convert('RGB'))
            pair.append(img)
            assert img.shape[1]==1344
            flags=[]
            for j,(u,v) in enumerate(zip(x,y)):
                row=cells[j//2]
                color=[57,144,153] if row[1] else [123,224,189]
                if not (img[v-1:v+2,u-1:u+2]==color).all(2).any():
                    flags.append(dict(row=row[:2],face=j%2,x=int(u),y=int(v)))
            data[variant]=dict(sha256=pin(path),mismatch=flags)
            print(k,variant,len(x),flags)
        data['different_pixels']=int((pair[0]!=pair[1]).any(2).sum())
    out.write_text(json.dumps(receipts,indent=1)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
