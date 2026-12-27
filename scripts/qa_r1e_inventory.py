"""Visit every permitted modern context item. Capture canvas before presentation."""
import argparse
import base64
import csv
import hashlib
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse

import cv2
import numpy as np
from playwright.sync_api import sync_playwright

from qa_r1_review import CASES
from r1_review import digest

cv2.setNumThreads(1)
CAPTURE="""key=>{
    const list=document.querySelector('#extra-list');
    list.value=key;
    list.dispatchEvent(new Event('change'));
    const c=document.querySelector('canvas');
    const shown=document.querySelector('#extra-note').innerText.includes(key);
    const modern=document.querySelector('#view-label').innerText.includes('Modern record');
    const count=Number(c.dataset.draws);
    const ready=c.dataset.state==='ready'&&c.dataset.displayedYear==='2024';
    if(!ready || !shown || !modern || list.value!==key)throw Error('Wrong context selection '+key);
    if(count===1)return [count,''];
    // Read the actual WebGL framebuffer in this task, without the HTML controls.
    const mini=document.createElement('canvas');
    mini.width=Math.round(c.width/2);mini.height=Math.round(c.height/2);
    mini.getContext('2d').drawImage(c,0,0,mini.width,mini.height);
    return [count,mini.toDataURL('image/png').split(',')[1]];
}"""


def inspect(img,scene,row,src,dpr):
    pts=np.concatenate(row['paths'])
    center=(pts.min(axis=0)+pts.max(axis=0))/2
    h,w=img.shape[:2]
    width,height=((1092,833) if dpr==1 else (390,405))
    west,south,east,north=scene['box']
    dx,dy=np.ptp(pts,axis=0)
    full=1.06*max(east-west,(north-south)*width/height)
    span=max(55,dx*1.6,max(dy*1.85,55)*width/height)
    scale=max(full/16,min(span,full/.6))/width
    sx,sy=scale*width/w,scale*height/h
    edge=np.zeros((h,w),np.uint8)
    for path in row['paths']:
        xy=(np.array(path)-center)/[sx,-sy]+[w/2-.5,h/2-.5]
        cv2.polylines(edge,[np.rint(xy).astype('int32')],False,255,1)
    # Downsampling softens screen-space strokes. Search the predicted line
    # for the actual orange selection color, allowing antialiasing.
    b,g,r=cv2.split(img.astype(np.int16))
    orange=(r>165)&(r-g>64)&(g-b>30)
    dist=cv2.distanceTransform((~orange).astype('uint8'),cv2.DIST_L2,5)
    hit=float(np.mean(dist[edge>0]<=2))
    tx=center[0]+(np.arange(w,dtype='float32')+.5-w/2)*sx
    ty=center[1]-(np.arange(h,dtype='float32')+.5-h/2)*sy
    u,v=np.meshgrid((tx-west)*src.shape[1]/(east-west)-.5,(north-ty)*src.shape[0]/(north-south)-.5)
    orig=cv2.remap(src,u.astype('float32'),v.astype('float32'),cv2.INTER_LINEAR,borderValue=(43,32,18))
    valid=(u>2)&(v>2)&(u<src.shape[1]-3)&(v<src.shape[0]-3)
    valid[cv2.dilate(edge,np.ones((11,11),'uint8'))>0]=False
    a,b=[cv2.cvtColor(mat,cv2.COLOR_BGR2GRAY) for mat in (orig,img)]
    score=float(np.corrcoef(a[valid],b[valid])[0,1])
    pair=np.hstack((cv2.resize(orig,(200,160)),cv2.resize(img,(200,160))))
    return round(hit,5),round(score,5),pair


def run(root,out):
    root=root.resolve()
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    rows=[]
    def route(r):
        url=urlparse(r.request.url)
        path=(root/(url.path.lstrip('/') or 'index.html')).resolve()
        if url.netloc!='review.invalid' or not path.is_relative_to(root) or not path.is_file():
            errors.append(str(url))
            r.abort()
            return
        r.fulfill(path=path)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for width,height in [(1440,900),(390,844)]:
            dpr=1 if width==1440 else 2
            p=b.new_page(offline=True,viewport=dict(width=width,height=height),is_mobile=width==390,
                         has_touch=width==390,device_scale_factor=dpr)
            p.route('**/*',route)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            for area in CASES:
                scene=json.loads((root/'review'/area/'scene.json').read_bytes())
                source=scene['images']['2024']
                assert digest(root/source['path'])==source['sha256']
                src=cv2.imread(str(root/source['path']))
                p.goto('https://review.invalid/?review='+area)
                p.wait_for_selector('canvas[data-state="ready"]')
                p.select_option('#layer','inventory')
                p.wait_for_selector('canvas[data-state="ready"][data-displayed-year="2024"]')
                records=scene['inventory']['other']
                assert p.locator('#extra-list option').count()==len(records)+1
                # Exercise one complete list without narrowing the search.
                for item in sorted(records,key=lambda r:not r['paths']):
                    count,raw=p.evaluate(CAPTURE,item['id'])
                    assert bool(raw)==bool(item['paths']) and count in (1,3),item['id']
                    row=dict(width=width,area=area,id=item['id'],draws=count,hit='',correlation='',
                             capture='',digest='',source=source['sha256'],accepted=False)
                    if raw:
                        bytes_=base64.b64decode(raw)
                        img=cv2.imdecode(np.frombuffer(bytes_,np.uint8),cv2.IMREAD_COLOR)
                        hit,score,pair=inspect(img,scene,item,src,dpr)
                        file=out/f"{width}-{area}-{item['id']}.jpg"
                        cv2.imwrite(str(file),pair,[cv2.IMWRITE_JPEG_QUALITY,92])
                        row.update(hit=hit,correlation=score,capture=file.name,digest=digest(file))
                    rows.append(row)
                print(area,width,len(records),'selections',len(rows),'cumulative',flush=True)
                with (out/'checks.csv').open('w') as f:
                    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
                    w.writeheader()
                    w.writerows(rows)
            p.close()
        b.close()
    pictures=[r for r in rows if r['capture']]
    failed=[r['id'] for r in pictures if not (r['hit']>=.95 and r['correlation']>.9)]
    print(len(pictures),'images',len(failed),'flagged',failed[:12],flush=True)
    assert len(pictures)==612 and len(rows)==1396 and not errors and not failed,(errors,failed)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))
