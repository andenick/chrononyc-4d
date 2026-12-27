"""Recover the eight reserved sites, using only the licensed R1B services."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from hashlib import sha256
import json
import time

from PIL import Image
import requests
from r1b_epochs import grid, LAYERS, TERMS, HOST, windows
from r1_review import ROOT, read, digest

HERE=ROOT/'research/r1/fourteenth/change'
DESIGN=read(HERE/'design.json')
YEARS=sorted(LAYERS)


def fixed(scene,bn):
    row,=[r for r in scene['records'] if r.get('bin')==bn and r['kind'] in ('pilot','building')]
    left,top,tiles,shapes=grid(scene,row)
    return dict(origin=[left,top],bin=bn,uid=row['id'],outlines=shapes),tiles


def run(source,cache,previous,fetch=False):
    assert not cache.resolve().is_relative_to(ROOT)
    raw=cache/'raw'
    raw.mkdir(parents=True,exist_ok=True)
    catalog=previous/'epochs/catalog'
    prior=read(ROOT/'research/r1/second/epochs/epochs.json')
    assert digest(catalog)==prior['catalog_sha256']
    old=windows.check(read(previous/'tiles/receipts.json'))
    receipt=dict(public=False,accepted=False,zoom=18,size=256,catalog=prior['catalog'],
                 catalog_sha256=digest(catalog),terms=TERMS,layers={},cases={},tiles={})
    jobs={}
    for year in YEARS:
        url=HOST+LAYERS[year]+'/MapServer'
        meta,=[m for m in read(catalog)['results'] if m.get('url')==url and m['owner']=='maps.nyc.data'
               and m['access']=='public' and TERMS in str(m.get('licenseInfo'))]
        receipt['layers'][str(year)]=dict(title=meta['title'],url=url,item=meta['id'])
    for slug,bins in DESIGN['targets'].items():
        scene=read(source/'review'/slug/'scene.json')
        for bn in bins:
            info,tiles=fixed(scene,bn)
            receipt['cases'][bn]=dict(area=slug,**info,frames={})
            for year in YEARS:
                for x,y in tiles:
                    jobs[f'{year}_{x}_{y}.tile']=(year,x,y)
    assert len(jobs)<=448
    pin=HERE/'sources.json'
    known=read(pin) if pin.exists() else {}
    def get(name):
        year,x,y=jobs[name]
        url=receipt['layers'][str(year)]['url']+f'/tile/18/{y}/{x}'
        path=raw/name
        assert not path.is_symlink()
        if not path.exists() and (year,x,y) in old:
            obj=old[year,x,y]
            ref=previous/'tiles'/obj['path']
            if obj['url']!=url or digest(ref)!=obj['sha256']:
                raise ValueError('Unexpected input')
            path.write_bytes(ref.read_bytes())
        if not path.exists() and fetch:
            for i in range(4):
                try:
                    result=requests.get(url,timeout=25)
                    result.raise_for_status()
                    windows.aerial.decode(result.content)
                    path.write_bytes(result.content)
                    break
                except (requests.RequestException,ValueError) as e:
                    if i==3:
                        print(name,str(e)[:200],flush=True)
                        return None
                    time.sleep(.75*(i+1))
        stamp=known.get('tiles',{}).get(name,{}).get('checked',datetime.now(timezone.utc).isoformat())
        return dict(url=url,sha256=digest(path),bytes=path.stat().st_size,checked=stamp)
    with ThreadPoolExecutor(5) as pool:
        for k,(key,row) in enumerate(zip(jobs,pool.map(get,jobs)),1):
            if row:receipt['tiles'][key]=row
            if k%32==0:print(k,len(jobs),flush=True)
    if len(receipt['tiles'])!=len(jobs):
        raise ValueError('Incomplete crops')
    for bn,t in receipt['cases'].items():
        left,top=t['origin']
        folder=cache/'crops'/bn
        folder.mkdir(parents=True,exist_ok=True)
        for year in YEARS:
            canvas=Image.new('RGB',(256,256))
            keys=[]
            for x in range(left//256,(left+255)//256+1):
                for y in range(top//256,(top+255)//256+1):
                    key=f'{year}_{x}_{y}.tile'
                    arr=windows.aerial.decode((raw/key).read_bytes())
                    assert arr.shape==(256,256,3)
                    canvas.paste(Image.fromarray(arr),(256*x-left,256*y-top))
                    keys.append(key)
            path=folder/f'{year}.png'
            canvas.save(path)
            t['frames'][str(year)]=dict(sha256=digest(path),tiles=keys)
    if known and receipt!=known:raise ValueError('Changed evidence')
    (cache/'sources.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for key in ('source','cache','previous'):parser.add_argument(key,type=Path)
    parser.add_argument('--fetch',action='store_true')
    run(**vars(parser.parse_args()))
