"""Compare the actual WebGL edge inspector against independently sampled z18 tiles."""
import argparse
import base64
import io
import json
import math
from hashlib import sha256
from pathlib import Path
import shutil
from urllib.parse import urlparse

import cv2
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from r1b_windows import PLAN, DETACHED, geometry, read, digest, check, project, aerial, ROOT
from r1_review import YEARS

# Capture directly after controls trigger the real render, before WebGL clears its buffer.
CAPTURE = """([id,year,steps,size])=>{
 const get=id=>document.getElementById(id);
 const choice=get('choices');
 if(choice.value!==id){
 choice.value=id;
 choice.dispatchEvent(new Event('change'));
 if(!get('record').textContent.includes(id))throw Error('selection '+id);
 for(let i=0;i<Math.abs(steps);i++)get(steps<0?'farther':'closer').click();
 }
 document.querySelector('[data-year="'+year+'"]').click();
 const stage=get('review-scene');
 const out=document.createElement('canvas');
 out.height=out.width=size;
 out.getContext('2d').drawImage(stage,(size-stage.width)/2,(size-stage.height)/2);
 return [out.toDataURL(),stage.width,stage.height,get('vintage').textContent,get('record').textContent];
}"""


def reference(scene, origin, size, dx, pixels, x0, y0):
    """Independent output-pixel to raw z18 map, without using the compiled image."""
    w,s,e,n=scene['box']
    l,b,r,t=scene['extent']
    u=(np.arange(size)+.5-size/2)*dx
    a,h=np.meshgrid(l+(origin[0]+u-w)*(r-l)/(e-w), b+(origin[1]-u-s)*(t-b)/(n-s))
    x,y=project(scene['crs'],3857)(a,h)
    x=(x/aerial.RES+2**25-.5-x0*256).astype('float32')
    y=(2**25-y/aerial.RES-.5-y0*256).astype('float32')
    # Both comparisons stop at the real image plane, even where adjacent tiles exist.
    visible=(a>=l)&(a<=r)&(h>=b)&(h<=t)
    result=cv2.remap(pixels,x,y,cv2.INTER_LINEAR)
    result[~visible]=[18,32,43]
    return result,visible


def sources(slug,tiles,receipts):
    i,j,u,v=PLAN[slug]['xyz18_inclusive']
    def raw(year,x,y):
        row=receipts[year,x,y]
        buf=(tiles/row['path']).read_bytes()
        if sha256(buf).hexdigest()!=row['sha256']:
            raise ValueError(row['path'])
        return aerial.decode(buf)
    return {year:np.vstack([np.hstack([raw(year,x,y) for x in range(i,u+1)])
            for y in range(j,v+1)]) for year in YEARS}


def run(root,tiles,out,smoke):
    root=root.resolve()
    if out.resolve().is_relative_to(ROOT) or out.resolve().is_relative_to(root):
        raise ValueError('Keep inspection frames outside served folders')
    out.mkdir(parents=True,exist_ok=False)
    receipts=check(read(tiles/'receipts.json'))
    errors=[]
    results=[]
    def route(req):
        url=urlparse(req.request.url)
        file=(root/(url.path.lstrip('/') or 'index.html')).resolve()
        if url.netloc!='local.invalid' or not file.is_relative_to(root) or not file.is_file():
            errors.append(str(url))
            req.abort()
        else:
            req.fulfill(path=file)

    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        page=browser.new_page(offline=True,viewport=dict(width=960,height=660))
        page.route('**/*',route)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.set_default_timeout(90000)
        for slug in PLAN:
            scene=read(root/'review'/slug/'scene.json')
            raw=sources(slug,tiles,receipts)
            x0,y0=PLAN[slug]['xyz18_inclusive'][:2]
            page.goto('https://local.invalid/?review='+slug)
            page.wait_for_selector(f'canvas[data-area="{slug}"]')
            page.select_option('#layer','audit')
            assert page.is_visible('#audit') and not page.is_visible('#model-year')
            a,b,c,d=scene['box']
            width,height=page.evaluate('''()=>{const el=document.querySelector('#review-scene');return [el.width,el.height]}''')
            scale=1.06*max((c-a)/width,(d-b)/height)
            damage={year:set(scene['masks'].get(str(year),{}).get('affected',[])) for year in YEARS}
            damaged=set.union(*damage.values())
            targets=[r for r in scene['records'] if r['prior']!='inside' or r['id'] in damaged]
            if smoke:
                targets=targets[:1]
            for idx,r in enumerate(targets):
                w,s,e,n=geometry(r).bounds
                center=[(w+e)/2,(n+s)/2]
                size=224
                zoom=1.3 if slug==DETACHED else 3
                steps=0
                while max(e-w,n-s,36)*1.3*zoom*1.5<scale*size and zoom*1.5<30:
                    steps+=1
                    zoom*=1.5
                while max(e-w,n-s)*1.15*zoom>scale*size and zoom>.6:
                    steps-=1
                    zoom=max(.6,zoom/1.5)
                if max(e-w,n-s)*zoom>scale*size:
                    raise ValueError('Increase capture crop for '+r['id'])
                for year in YEARS:
                    if r['prior']=='inside' and r['id'] not in damage[year]:
                        continue
                    shown=page.locator('canvas').first.get_attribute('data-displayed-year')
                    if shown is not None and shown!=str(year):
                        page.click(f'[data-year="{year}"]')
                        page.wait_for_selector('canvas[data-state="ready"]')
                    uri,pw_,ph_,stamp,text=page.evaluate(CAPTURE,[r['id'],year,steps,size])
                    assert (pw_,ph_)==(width,height) and stamp==str(year) and not errors,errors
                    assert ('Intersects damaged' in text)==(r['id'] in damage[year])
                    buf=base64.b64decode(uri.split(',')[1])
                    panel=np.asarray(Image.open(io.BytesIO(buf)).convert('RGB'))
                    ref,valid=reference(scene,center,size,scale/zoom,raw[year],x0,y0)
                    # Do not align the two by searching. Preserve differences in all colors.
                    diff=np.max(np.abs(panel.astype(float)-ref),axis=2)
                    selected=np.sum((panel[:,:,0]>186)&(panel[:,:,1]<155)&(panel[:,:,2]<128)&(diff>30))
                    name=f'{slug}-{idx:03}-{year}.png'
                    pair=np.concatenate([ref,panel],axis=1)
                    Image.fromarray(pair).save(out/name,compress_level=2)
                    results.append(dict(area=slug,id=r['id'],bin=r.get('bin'),label=r['name'],prior=r['prior'],
                        year=year,file=name,sha256=digest(out/name),capture_sha256=sha256(buf).hexdigest(),
                        center=center,span_m=round(size*scale/zoom,3),max_dimension_m=round(max(e-w,n-s),3),
                        seam=(r['id'] in damage[year]),orange_pixels=int(selected),
                        median_difference=float(np.median(diff[valid])),historical_review='open'))
                if idx%10==0:print(slug,idx+1,'of',len(targets),flush=True)
            (out/'pairs.json').write_text(json.dumps(results,indent=2))
        browser.close()
    assert not errors,errors
    print(len(results),'matched views',len(errors),'errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','tiles','out'):
        cli.add_argument(arg,type=Path)
    cli.add_argument('--smoke',action='store_true')
    args=cli.parse_args()
    run(args.root,args.tiles,args.out,args.smoke)
