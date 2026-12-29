"""Verify and sample seven NYC mosaics on sixteen existing windows."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import math
from pathlib import Path
import time
import numpy as np
from PIL import Image
import requests
from city_frames import BASE, HALF, REG, digest, private_root, read
from city_model import encode, wire

DATES = list(range(2010,2024,2))
TERMS = 'https://www.nyc.gov/home/terms-of-use.page'
AREAS = 'union_square astoria_33_31 charlotte_st eastern_pkwy MN0902 BX0491 BK1061 QN8081 QN8381 SI0291 BK1091 QN0707 SI9591-1 SI9591-2 BX0291-1 BX0291-2'.split()
WHEN = {
    2010:'April 1–10 outside Manhattan, June 15 in Manhattan.',
    2012:'March 30–April 6 outside Manhattan, June 15–16 and 20 in Manhattan.',
    2014:'April 1–3 outside Manhattan, April 25 water, June 1 in Manhattan.',
    2016:'March 26–April 5.',
    2018:'April 14–May 2.',
    2020:'State program 2020. No frame date supplied.',
    2022:'Final city mosaic. No frame date supplied.'
}
ITEMS = dict(zip(DATES, [
    'cec6905f03b947f8824be81e45d1992b','bb9a39d9d9be4b30ac66d283246f1daf',
    '922db9c671974e7986c5338e0bd6ba4c','a6d81617ea674d0fa29510faae2252ad',
    'b79e60a9686042debae52e069764a286','cb5571a887b945aa873cb3b1ef489d57',
    '75b225ab7c8c402f85de74f7883d62a0'],strict=True))


def request(path, url, fetch):
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError('Private cache required')
    if not path.exists() and fetch:
        for delay in (.35, 2, 6):
            time.sleep(delay)
            try:
                r=requests.get(url, timeout=40, allow_redirects=False,
                               headers={'User-Agent':'ChronoNYCResearch/1.0 (private study)'})
            except requests.RequestException:
                continue
            if r.status_code==200:
                raw=r.content
                if path.suffix=='.tile':
                    with Image.open(BytesIO(raw)) as im:
                        if im.size!=(256,256):
                            raise ValueError('Grid mismatch')
                        im.verify()
                elif 'error' in json.loads(raw):
                    raise ValueError(url)
                path.write_bytes(raw)
                break
            if r.status_code not in (500,502,503,504):
                raise ValueError((r.status_code,url))
    return path.read_bytes()


def verify(item, service, year):
    name='NYC_Orthos_'+('-_' if year==2020 else '')+str(year)
    info=service['tileInfo']
    if not (item['owner']=='maps.nyc.data' and item['access']=='public'
            and item['url']==BASE+name+'/MapServer' and TERMS in item['licenseInfo']
            and item['id']==ITEMS[year]==service['serviceItemId']
            and info['spatialReference']['latestWkid']==3857 and info['rows']==info['cols']==256
            and all(abs(info['origin'][k]-v)<1e-5 for k,v in [('x',-HALF),('y',HALF)])):
        raise ValueError('Unexpected license, item or service grid '+str(year))
    for z in (16,17):
        lod=next(x for x in info['lods'] if x['level']==z)
        if abs(lod['resolution']-2*HALF/(256*2**z))>1e-7:
            raise ValueError('Resolution changed')


def catalog(root,fetch):
    out={}
    for y in DATES:
        name='NYC_Orthos_'+('-_' if y==2020 else '')+str(y)
        target=BASE+name+'/MapServer'
        url='https://www.arcgis.com/sharing/rest/content/items/'+ITEMS[y]+'?f=json'
        item=request(root/f'item{y}.json',url,fetch)
        service=request(root/f'service{y}.json',target+'?f=pjson',fetch)
        data=json.loads(item)
        api=json.loads(service)
        verify(data,api,y)
        out[y]=dict(item=url,layer=name,url=target,when=WHEN[y],terms=TERMS,credit=
            data['accessInformation'] or 'NY State Orthoimagery Program - 2020',
            item_sha256=digest(item),service_sha256=digest(service),
            export_tiles_allowed=api['exportTilesAllowed'], public_export=False)
    return out


def bounds(a):
    z=min(17,a['z'])
    factor=2**(a['z']-z)
    left,top,side=(a[k]/factor for k in ('left','top','size'))
    return z,left,top,int(side)


def tiles(a, url):
    z,left,top,side=bounds(a)
    for j in range(int(top//256),math.ceil((top+side)/256)):
        for i in range(int(left//256),math.ceil((left+side)/256)):
            yield f'{url}/tile/{z}/{j}/{i}',i,j


def acquire(root,fetch):
    layers=catalog(root,fetch)
    stage=root/'tiles'
    stage.mkdir(exist_ok=True)
    regions={r['code']:r for r in read(REG/'frame-sources.json')['windows']}
    cases=[(code,y,list(tiles(regions[code],layers[y]['url']))) for code in AREAS for y in DATES]
    names=dict.fromkeys(u for _,_,items in cases for u,_,_ in items)
    print(len(cases),'cases',len(names),'unique requests',flush=True)
    def retrieve(url):
        return url,request(stage/(digest(url.encode())+'.tile'),url,fetch)
    with ThreadPoolExecutor(max_workers=3) as pool:
        files={}
        for i,(url,data) in enumerate(pool.map(retrieve,names),1):
            files[url]=data
            if i%50==0:
                print(i,flush=True)
    return layers,regions,cases,files



def crop(a, sources):
    z,left,top,side=bounds(a)
    # Odd z18 origins fall halfway through a z17 pixel. Retain that edge offset.
    x0,y0=int(left//256)*256,int(top//256)*256
    w,h=(math.ceil((left+side-x0)/256)*256,math.ceil((top+side-y0)/256)*256)
    im=Image.new('RGBA',(w,h))
    for (_,i,j),body in sources:
        with Image.open(BytesIO(body)) as tile:
            if tile.size!=(256,256):
                raise ValueError('Not a source tile')
            im.paste(tile.convert('RGBA'),(256*i-x0,256*j-y0))
    rect=(left-x0,top-y0,left-x0+side,top-y0+side)
    pic=im.resize((side,side),Image.Resampling.BILINEAR,box=rect)
    arr=np.asarray(pic)
    mask=arr[:,:,3]>0
    white=(np.all(arr[:,:,:3]>=249,axis=2)&mask)
    encoded=encode(pic,75)
    return dict(coverage=round(float(mask.mean()),6),white=round(float(white.mean()),6),
                white_rows=int(white.all(axis=1).sum()),white_columns=int(white.all(axis=0).sum()),
                side=side,z=z,pixels_sha256=digest(pic.tobytes()),encoded_sha256=digest(encoded.encode()),
                src=encoded)


def prepare(dest,fetch=False):
    root=private_root(dest)
    root.mkdir(parents=True,exist_ok=True)
    layers,regions,cases,files=acquire(root,fetch)
    payload={}
    receipts={}
    for code,y,items in cases:
        frame=crop(regions[code],[(v,files[v[0]]) for v in items])
        frame['tiles']=[v[0] for v in items]
        key=f'{code}/{y}'
        receipts[key]={k:v for k,v in frame.items() if k!='src'}
        payload[key]=frame
    report=dict(approved=False,public_export=False,
                source_manifest=digest((REG/'frame-sources.json').read_bytes()),
                layers=layers,tiles={u:digest(data) for u,data in files.items()},frames=receipts)
    raw=wire(report).encode()
    pin=REG/'phase-sources.json'
    if pin.exists() and raw!=pin.read_bytes():
        raise ValueError('Input changes require a new edition')
    (root/'phase-sources.json').write_bytes(raw)
    (root/'photos.json').write_text(wire(payload))
    print('Verified',digest(raw),len(wire(payload)),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--fetch',action='store_true')
    prepare(**vars(parser.parse_args()))
