"""Cross-check each unannotated canvas against its verified source, including edge crops."""
from argparse import ArgumentParser
from pathlib import Path
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from r1k_ground import ALL, PLAN, ROOT, digest, require


def measure(src, actual, ref, box):
    h,w=src.shape[:2]
    x0,y0,x1,y1=box
    # Map output pixel centres to OpenCV's zero-based input centre convention.
    y,x=np.indices((400,640),dtype=np.float32)
    u=(x+.5-320)*(.15*w/(x1-x0))+ref[0]-.5
    v=(y+.5-200)*(.15*h/(y1-y0))+ref[1]-.5
    good=(u>=1)&(u<w-2)&(v>=1)&(v<h-2)&(x>=2)&(x<638)&(y>=2)&(y<398)
    reference=cv2.remap(src,u,v,cv2.INTER_LINEAR)
    # Give every direction the identical support, including at a clipped edge.
    control=cv2.erode(good.astype('uint8'),np.ones((21,21),np.uint8)).astype(bool)
    require(control.sum()>10000 and actual.shape==reference.shape,"Insufficient support")
    error=cv2.absdiff(reference,actual)
    shifts=[]
    for dx,dy in [(10,0),(-10,0),(0,10),(0,-10)]:
        other=np.roll(actual,(dy,dx),axis=(0,1))
        shifts.append(round(float(cv2.absdiff(reference,other)[control].mean()),4))
    mae=round(float(error[good].mean()),4)
    common=round(float(error[control].mean()),4)
    return dict(mae=mae,common=common,shifted=shifts,valid=int(good.sum()),interior=int(control.sum()),
                transfer=mae<2 and common<min(shifts))


def sheet(folder,marks,where,slug):
    # Each row shows the same reference coordinate for three earlier dates.
    font=ImageFont.truetype('DejaVuSans.ttf',18)
    for a in range(0,len(marks),4):
        batch=marks[a:a+4]
        panel=Image.new('RGB',(1920,440*len(batch)),'#10222f')
        draw=ImageDraw.Draw(panel)
        for i,m in enumerate(batch):
            for j,year in enumerate(ALL[:-1]):
                key=m['id']+'-'+year
                im=Image.open(folder/(key+'.jpg'))
                im.thumbnail((636,400))
                panel.paste(im,(j*640,i*440))
                draw.text((j*640+16,i*440+403),key+'   '+m['observations'][year]['state'],font=font,fill='#b9efe6')
        panel.save(where/f"{slug}-{1+a//4}.jpg",quality=94)


def verify(web,frames,out):
    require(not out.resolve().is_relative_to(ROOT),"Private output")
    out.mkdir(parents=True,exist_ok=True)
    audit=json.loads((frames/'audit.json').read_bytes())
    require(not audit['errors'] and audit['app']==digest((web/'index.html').read_bytes()),"Wrong capture")
    for name,sha in audit['files'].items():
        require(digest((frames/name).read_bytes())==sha,"Frame drift")
    report=dict(public=False,accepted=False,app=audit['app'],audit=digest((frames/'audit.json').read_bytes()),areas={})
    for slug,design in PLAN['areas'].items():
        area=web/'review'/slug
        marks=json.loads((area/'scene.json').read_bytes())['ground']['marks']
        rows=report['areas'][slug]={}
        folder=frames/slug
        require(len(audit['areas'][slug])==len(marks)*3,"Incomplete historical states")
        for y in ALL:
            path=area/(y+'.webp')
            require(digest(path.read_bytes())==design['images'][y]['sha256'],"Changed source")
            src=np.array(Image.open(path).convert('RGB'))
            for m in marks:
                key=m['id']+'-'+y
                actual=np.array(Image.open(folder/(key+'.png')).convert('RGB'))
                rows[key]=measure(src,actual,m['ref'],design['box'])
        sheet(folder,marks,out,slug)
        print(slug,len(rows),max(r['mae'] for r in rows.values()),[k for k,r in rows.items() if not r['transfer']],flush=True)
    (out/'transfer.json').write_text(json.dumps(report,indent=2)+'\n')
    require(all(v['transfer'] for rows in report['areas'].values() for v in rows.values()),"Inspect failed source transfers")


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for key in ('web','frames','out'):
        parser.add_argument(key,type=Path)
    verify(**vars(parser.parse_args()))
