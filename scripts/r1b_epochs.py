"""Small independent site histories. Retain unregistered NYC mosaics outside the checkout."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
import requests
import r1b_windows as windows
from r1b_tiles import HOST, YEARS
from r1_review import ROOT, read, digest

SITES=dict(charlotte_st='2117970',eastern_pkwy='3347227',union_square='1016108',astoria_33_31='4008898')
LAYERS={**YEARS,2001:'NYC_Orthos_2001_2',2020:'NYC_Orthos_-_2020',
        **{k:f'NYC_Orthos_{k}' for k in [2006,2008,2010,2012,2014,2016,2018,2022]}}
CATALOG='https://www.arcgis.com/sharing/rest/search'
PARAMS=dict(f='json',q='orgid:yG5s3afENB5iO9fj AND (title:Orthos OR title:Orthoimagery OR title:Orthophoto)',num=100)
TERMS='https://www.nyc.gov/home/terms-of-use.page'


def grid(scene,record):
    """256 pixels across at native zoom, centred on the item bounding box."""
    a,b,c,d=windows.geometry(record).bounds
    w,s,e,n=scene['box']
    x0,y0,x1,y1=scene['extent']
    def native(u,v):
        x,y=windows.project(scene['crs'],3857)(x0+(u-w)*(x1-x0)/(e-w),y0+(v-s)*(y1-y0)/(n-s))
        return x/windows.aerial.RES+2**25,2**25-y/windows.aerial.RES
    x,y=native((a+c)*.5,(b+d)*.5)
    left,top=round(x)-128,round(y)-128
    tiles=[(i,j) for j in range(top//256,(top+255)//256+1)
           for i in range(left//256,(left+255)//256+1)]
    if len(tiles)>4:
        raise ValueError('Window too large')
    def convert(pt):
        u,v=native(*pt)
        return [round(u-left,3),round(v-top,3)]
    shapes=[[[convert(pt) for pt in ring] for ring in shape] for shape in record['parts']]
    return left,top,tiles,shapes


def run(build,folder,tiles,fetch):
    if folder.resolve().is_relative_to(ROOT) or folder.resolve().is_relative_to(build.resolve()):
        raise ValueError('Use private scratch')
    folder.mkdir(parents=True,exist_ok=True)
    catalog=folder/'catalog'
    if fetch and not catalog.exists():
        response=requests.get(CATALOG,params=PARAMS,timeout=35)
        response.raise_for_status()
        catalog.write_bytes(response.content)
    services=read(catalog)['results']
    previous=windows.check(read(tiles/'receipts.json'))
    receipt=dict(public=False,historical_approval=False,registered=False,terms=TERMS,
                 catalog=requests.Request('GET',CATALOG,params=PARAMS).prepare().url,
                 catalog_sha256=digest(catalog),sites={},observed_utc=datetime.now(timezone.utc).isoformat())
    pinned=ROOT/'research/r1/second/epochs/epochs.json'
    if pinned.exists():
        receipt['observed_utc']=read(pinned)['observed_utc']
        if digest(catalog)!=read(pinned)['catalog_sha256']:
            raise ValueError('Catalog revision changed')
    for slug,bin_id in SITES.items():
        scene=read(build/'review'/slug/'scene.json')
        record,=[r for r in scene['records'] if r.get('bin')==bin_id]
        left,top,positions,shapes=grid(scene,record)
        site=receipt['sites'][slug]=dict(bin=bin_id,origin=[left,top],size=256,zoom=18,shapes=shapes,layers={})
        directory=folder/slug
        directory.mkdir(exist_ok=True)
        for year,layer in sorted(LAYERS.items()):
            base=HOST+layer+'/MapServer'
            meta,=[r for r in services if r.get('url')==base and r['owner']=='maps.nyc.data'
                   and r['access']=='public' and TERMS in (r.get('licenseInfo') or '')]
            def retrieve(ij):
                i,j=ij
                url=f'{base}/tile/18/{j}/{i}'
                path=directory/f'{year}_{i}_{j}.tile'
                if (year,i,j) in previous:
                    row=previous[year,i,j]
                    path=tiles/row['path']
                    if row['url']!=url or digest(path)!=row['sha256']:
                        raise ValueError('Mismatched reference')
                if fetch and not path.exists():
                    r=requests.get(url,timeout=35)
                    r.raise_for_status()
                    windows.aerial.decode(r.content)
                    path.write_bytes(r.content)
                data=path.read_bytes()
                return windows.aerial.decode(data),dict(url=url,x=i,y=j,sha256=sha256(data).hexdigest())
            with ThreadPoolExecutor(max_workers=4) as executor:
                captures=list(executor.map(retrieve,positions))
            img=np.zeros((256,256,3),np.uint8)
            for (i,j),(rgb,_) in zip(positions,captures):
                dx,dy=i*256-left,j*256-top
                img[max(0,dy):256+min(0,dy),max(0,dx):256+min(0,dx)]=rgb[max(0,-dy):256-max(0,dy),max(0,-dx):256-max(0,dx)]
            path=directory/f'{year}.png'
            Image.fromarray(img).save(path)
            site['layers'][str(year)]=dict(title=meta['title'],catalog_id=meta['id'],description=meta.get('snippet'),
                 tiles=[r for _,r in captures],sha256=digest(path))
            print(slug,year,len(positions),flush=True)
    if pinned.exists() and read(pinned)!=receipt:
        raise ValueError('Sources have changed')
    (folder/'epochs.json').write_text(json.dumps(receipt,indent=2)+'\n')


def history(folder,target):
    import base64
    if target.resolve().is_relative_to(ROOT):
        raise ValueError('Use private output')
    doc=read(folder/'epochs.json')
    if doc!=read(ROOT/'research/r1/second/epochs/epochs.json') or doc['public'] is not False:
        raise ValueError('Receipt mismatch')
    for slug,site in doc['sites'].items():
        for year,layer in site['layers'].items():
            crop=folder/slug/(year+'.png')
            if digest(crop)!=layer['sha256']:
                raise ValueError('Modified crop')
            layer['image']='data:image/png;base64,'+base64.b64encode(crop.read_bytes()).decode()
    page=(ROOT/'docs/program/r1b_history.html').read_text()
    target.write_text(page.replace('/*EPOCHS*/{}',json.dumps(doc['sites']).replace('<',r'\u003c')))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('build','folder','tiles'):
        cli.add_argument(name,type=Path)
    cli.add_argument('--fetch',action='store_true')
    cli.add_argument('--html',type=Path)
    args=cli.parse_args()
    run(args.build,args.folder,args.tiles,args.fetch)
    if args.html:
        history(args.folder,args.html)
