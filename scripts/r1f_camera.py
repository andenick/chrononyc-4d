"""Test WebGL plan views against native pixel captures on WGS84 geodesics."""
import argparse
import base64
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from pyproj import Transformer

from r1f_native import SIZE, OUT, ROOT, LABELS, check, digest

cv2.setNumThreads(1)


def mosaic(folder,rows,area,year):
    x,y,u,v=area['xyz18_inclusive']
    w,h=(u-x+1)*256,(v-y+1)*256
    image=np.zeros((h,w,3),dtype='uint8')
    counts=np.zeros((h,w),dtype='uint8')
    for row in rows:
        if '-'+str(year)+'-' not in row['name']:
            continue
        x0,y0=int(row['x']),int(row['y'])
        path=folder/row['name']
        check(path.name==row['name'] and digest(path.read_bytes())==row['png'],'Window identity')
        rgb=cv2.imread(str(path))
        check(digest(rgb[:,:,::-1].tobytes())==row['source_rgb']==row['render_rgb'],'Pixel drift')
        a,b=max(0,x0),max(0,y0)
        c,d=min(x0+SIZE,w),min(y0+SIZE,h)
        new=rgb[b-y0:d-y0,a-x0:c-x0]
        seen=counts[b:d,a:c]>0
        check(np.array_equal(new[seen],image[b:d,a:c][seen]),'Overlap disagreement')
        image[b:d,a:c]=new
        counts[b:d,a:c]+=1
    check(counts.min()==1 and counts.max()<=4,'Coverage')
    return image


def indices(center,span,w,h,origin):
    # Azimuthal equidistant at the declared camera center. Pixel positions
    # use the nominal span, independent of the scene projection matrix.
    lon,lat=center
    plane=f'+proj=aeqd +ellps=WGS84 +lat_0={lat} +lon_0={lon} +units=m'
    invert=Transformer.from_crs(plane,4326,always_xy=True)
    dx,dy=np.meshgrid((np.arange(w)+.5-w/2)*(span/w),(h/2-np.arange(h)-.5)*(span/w))
    longitude,latitude=invert.transform(dx,dy,errcheck=True)
    world=256*(2**18)
    u=(longitude+180)/360*world-origin[0]*256-.5
    v=(1-np.arcsinh(np.tan(np.radians(latitude)))/np.pi)*.5*world-origin[1]*256-.5
    return u.astype('float32'),v.astype('float32')


def measure(shot,stage,mosaics,xy,gaps):
    year=shot['year']
    source=mosaics[year]
    h,w=stage.shape[:2]
    u,v=xy
    mask=(u>=2)&(v>=2)&(u<source.shape[1]-2)&(v<source.shape[0]-2)
    mask[:int(.28*h)]=False
    mask[int(.76*h):]=False
    # The same samples must support both years. Exclude both seam neighborhoods.
    for b in gaps:
        p=u if b['axis']=='x' else v
        mask&=(p<b['start']-2)|(p>=b['end']+2)
    if np.any(np.all(stage[mask]==[43,32,18],axis=-1)):
        mask&=~np.all(stage==[43,32,18],axis=-1)
    check(mask.sum()>75000,'Insufficient support')
    def project(src):
        return cv2.remap(src,u,v,cv2.INTER_LINEAR,borderValue=(43,32,18))
    def gray(img):
        return cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[mask].astype('float32')
    data=gray(stage)
    def score(img):
        return round(float(np.corrcoef(data,gray(img))[0,1]),6)
    ref=project(source)
    diff=np.abs(data-gray(ref))
    control=[score(np.roll(ref,shift,axis=axis)) for shift in (-24,24) for axis in (0,1)]
    metrics=dict(pixels=int(mask.sum()),score=score(ref),wrong_year=score(project(mosaics[3875-year])),
                 flipped=score(ref[::-1]),shift_max=max(control),mae=round(float(diff.mean()),3),
                 p95=int(np.percentile(diff,95,method='higher')))
    return ref,mask,metrics


def embed(img):
    ok,raw=cv2.imencode('.webp',img,[cv2.IMWRITE_WEBP_QUALITY,89])
    check(ok,'Encoding')
    return 'data:image/webp;base64,'+base64.b64encode(raw).decode()


def run(views,windows,out):
    check(not out.resolve().is_relative_to(ROOT),'Private output only')
    out.mkdir(exist_ok=True,parents=True)
    receipt=json.loads((OUT/'receipts.json').read_text())
    review=json.loads((OUT/'review.json').read_text())
    check(digest((OUT/'receipts.json').read_bytes())==review['receipt_sha256'],'Receipt')
    with (windows/'windows.csv').open() as f:
        rows=list(csv.DictReader(f))
    shots=json.loads((views/'captures.json').read_text())
    records=[]
    display=[]
    for slug,title in LABELS.items():
        subset=[s for s in shots if s['area']==slug and s['kind']=='plan']
        if not subset:
            continue
        area=receipt['areas'][slug]
        subset_rows=[r for r in rows if r['name'].startswith(slug+'-')]
        images={year:mosaic(windows,subset_rows,area,year) for year in (1924,1951)}
        grids={}
        for shot in subset:
            path=views/shot['frame']
            check(path.name==shot['frame'] and digest(path.read_bytes())==shot['sha256'],'Capture substitution')
            pose=shot['pose']
            w,h=pose['pixels']
            y=round(shot['canvas']['y']*pose['dpr'])
            stage=cv2.imread(str(path))[y:y+h,:w]
            check(stage.shape[:2]==(h,w) and shot['key']==pose['width'],'Canvas dimensions')
            key=(*pose['wgs84'],shot['key'],w,h)
            if key not in grids:
                grids[key]=indices(pose['wgs84'],shot['key'],w,h,area['xyz18_inclusive'][:2])
            ref,mask,metrics=measure(shot,stage,images,grids[key],review['bands'][slug]['1924'])
            row=dict(frame=path.name,sha=shot['sha256'],area=slug,year=shot['year'],camera=pose['family'],
                     width=shot['key'],layout=shot['width'],accepted=False,**metrics)
            records.append(row)
            print(path.name,metrics['score'],metrics['shift_max'],metrics['wrong_year'],metrics['mae'],flush=True)
            overlay=cv2.absdiff(stage,ref)
            overlay=cv2.convertScaleAbs(overlay,alpha=3)
            overlay[~mask]=(43,32,18)
            display.append(dict(**row,title=title,scene=embed(stage),source=embed(ref),delta=embed(overlay)))
    with (out/'camera.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    check(len({r['frame'] for r in records})==36,'Incomplete matrix')
    html=Path(__file__).with_suffix('.html').read_text().replace('__PAIRS__',json.dumps(display).replace('<','\\u003c'))
    check(len(html.encode())<64000000,'Split report')
    (out/'Cameras.html').write_text(html)
    check(all(r['score']>max(r['wrong_year'],r['shift_max'],r['flipped']) for r in records),'Control wins')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('views','windows','out'):
        cli.add_argument(name,type=Path)
    run(**vars(cli.parse_args()))
