"""Request only the four public OTI mosaics for selected study windows."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import time

import requests
from city_frames import REG, BASE, check, digest, private_root, read, addresses, acquire
from city_sample import HALF, SERVICES

PILOTS=('union_square','astoria_33_31','charlotte_st','eastern_pkwy')
SITES=PILOTS+tuple('QN1001 QN1101 BK1602 BK0261 BX0303 SI9561 MN0401 BK1801 BX1004 SI0202 BK1201 BX1071 QN8492 BX0491 MN0902 SI0291'.split())
DATES=(1924,1951,1996,2024)
CATALOG=dict(zip(DATES,('afbb5db6b3fd494384357923e6c72622','bca6c3f866f844b490925cc9c26d2e40',
                        'bf7f000f52ad405bb49a55b578d7a2ee','423f15185bd04f8dad8d99fba736772f'),strict=True))


def detail(r,y):
    z=19 if r['code'] in PILOTS and y==1924 else 18
    factor=2**(z-r['z'])
    if factor not in (1,2,4):
        raise ValueError('Registration changed')
    return dict(code=r['code'],z=z,**{v:r[v]*factor for v in ('size','left','top')})


def targets():
    windows={a['code']:a for a in read(REG/'frame-sources.json')['windows']}
    for year in DATES:
        for code in SITES:
            a=detail(windows[code],year)
            for x,y in addresses(a):
                yield year, a['z'], x,y


def url(year,z,x,y):
    return f'{BASE}{SERVICES[year]}/MapServer/tile/{z}/{y}/{x}'


def tile(root,year,z,x,y):
    return root/'tiles'/f'{z}-{year}-{x}-{y}.tile'


def catalog_urls(year):
    return (BASE+SERVICES[year]+'/MapServer?f=pjson',
            'https://www.arcgis.com/home/item.html?id='+CATALOG[year])


def valid_grid(info):
    """Match the parent Web Mercator origin and the zoom indices used in tile URLs."""
    try:
        ref=info['spatialReference']
        origin=info['origin']
        lods=info['lods']
        return (info['rows']==info['cols']==256 and ref['wkid'] in (3857,102100)
                and ref.get('latestWkid',3857)==3857
                and abs(origin['x']+HALF)<=1e-5 and abs(origin['y']-HALF)<=1e-5
                and all(lods[z]['level']==z and
                        abs(lods[z]['resolution']-2*HALF/(256*2**z))<=1e-6 for z in (18,19)))
    except (KeyError, IndexError, TypeError):
        return False


def metadata(root,fetch):
    result={}
    for y in DATES:
        path=root/f'{y}.json'
        u,item=catalog_urls(y)
        if fetch and not path.exists():
            r=requests.get(u,timeout=25,allow_redirects=False)
            if r.status_code!=200:
                raise ValueError('Service unavailable')
            path.write_bytes(r.content)
        meta=read(path)
        if meta.get('serviceItemId')!=CATALOG[y] or not valid_grid(meta.get('tileInfo')):
            raise ValueError('Unexpected map service')
        result[str(y)]=dict(url=u,sha256=digest(path.read_bytes()),credit=meta['copyrightText'],item=item)
    return result


def get(root,cache,fetch):
    root=private_root(root)
    private_root(root/'tiles').mkdir(exist_ok=True,parents=True)
    metadata(root,fetch)
    work=list(dict.fromkeys(targets()))
    print('tiles',len(work),flush=True)
    pinned=read(REG/'frame-sources.json')['aerial']
    def retrieve(t):
        path=tile(root,*t)
        u=url(*t)
        if cache and not path.exists() and u in pinned:
            candidate=cache/path.name
            if candidate.is_file():
                body=candidate.read_bytes()
                if digest(body)!=pinned[u]['sha256']:
                    raise ValueError('Cached data changed')
                check(body,True)
                path.write_bytes(body)
        status=acquire((path,u),fetch)
        return dict(url=u,at=datetime.now(timezone.utc).isoformat(),status=status,
                    sha256=digest(path.read_bytes()) if path.exists() else None)
    counts=Counter()
    with (root/'access.jsonl').open('a') as log,ThreadPoolExecutor(5) as pool:
        for i,r in enumerate(pool.map(retrieve,work),1):
            counts[r['status']]+=1
            print(json.dumps(r),file=log,flush=True)
            if i%100==0 or i==len(work):
                print(i,counts,flush=True)
    if counts['429']:
        raise ValueError('Rate limited. Hold any retries.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('--cache',type=Path)
    cli.add_argument('--fetch',action='store_true')
    get(**vars(cli.parse_args()))
