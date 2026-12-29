"""Replay aerial coverage and NYC roof-height records on aligned study windows."""
import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from time import sleep

import requests
from shapely.geometry import shape

from city_sample import (BASE, SERVICES, SIDE, HALF, PIN, digest, inspect_tile, project,
                         inverse, private_root, sample_url)
from survey_expansion import query

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "research/citywide"
SOURCES = {**SERVICES, 2001:"NYC_Orthos_2001_2", 2006:"NYC_Orthos_2006", 2008:"NYC_Orthos_2008"}
YEARS = sorted(SOURCES)
ISLANDS = {"SI9591":("Hoffman Island","Swinburne Island"),
           "BX0291":("North Brother Island","South Brother Island")}
LAYER = "5zhs-2jue"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def frame(code, name, borough, lonlat, z, size, kind, nta=None):
    mpp = SIDE / (256 * 2**(z-16))
    x,y = project(*lonlat)
    left,top = round((x+HALF)/mpp-size/2),round((HALF-y)/mpp-size/2)
    w,n = inverse(left*mpp-HALF,HALF-top*mpp)
    e,s = inverse((left+size)*mpp-HALF,HALF-(top+size)*mpp)
    return dict(code=code,name=name,borough=borough,z=z,size=size,left=left,top=top,
                bounds=[round(v,9) for v in (w,s,e,n)],kind=kind,nta=nta,
                width_m=round(size*mpp*math.cos(math.radians(lonlat[1])),3))


def windows(tiles):
    raw=(tiles/'nta.geojson').read_bytes()
    if digest(raw)!=PIN:
        raise ValueError("Review DCP geometry before changing the study")
    for r in read(ROOT/'research/expansion/areas.json'):
        yield frame(r['slug'],r['name'],{'MN':'Manhattan','QN':'Queens'}[r['borough']],
                    r['center'],18,896,'pilot')
    for r in read(ROOT/'viewer/public/data/pilots_manifest.json')['pilots']:
        bx=r['pilot_slug']=='charlotte_st'
        yield frame(r['pilot_slug'],'Charlotte Street' if bx else 'Eastern Parkway',
                    'Bronx' if bx else 'Brooklyn',r['center_wgs84'],18,896,'pilot')
    for f in json.loads(raw)['features']:
        code=f['properties']['nta2020']
        if code not in ISLANDS:
            continue
        parts=sorted(shape(f['geometry']).geoms,key=lambda g:-g.area)
        for j,name in enumerate(ISLANDS[code]):
            g=parts[j]
            if (j==0) != (g.centroid.y>parts[1-j].centroid.y):
                raise ValueError('Check island ordering')
            yield frame(code+'-'+str(j+1),name,f['properties']['boroname'],
                        g.centroid.coords[0],18,(1024,640)[j],'island',code)
    for r in read(REG/'local.json'):
        a=frame(r['code'],r['name'],r['borough'],r['center'],16,256,'sample',r['code'])
        if a['left']!=r['x']*256 or a['top']!=r['y']*256:
            raise ValueError('Original window mismatch')
        yield a


def addresses(a):
    for i in range(a['left']//256,(a['left']+a['size']-1)//256+1):
        for j in range(a['top']//256,(a['top']+a['size']-1)//256+1):
            yield i,j


def aerial(root,tiles,z,year,x,y):
    name=f'{year}-{x}-{y}.tile'
    if z==16 and year in SERVICES:
        return tiles/name, sample_url(year,x,y)
    path=root/'aerial'/f'{z}-{name}'
    url=f'{BASE}{SOURCES[year]}/MapServer/tile/{z}/{y}/{x}'
    return path,url


def buildings(root,a,retired=False):
    url,params=query("ipkp-snf6" if retired else LAYER,a)
    return root/("retired" if retired else "roofs")/(a['code']+'.json'),requests.Request('GET',url,params=params).prepare().url


def check(data,tile):
    if tile:
        return inspect_tile(data)['quality']
    rows=json.loads(data)
    if not isinstance(rows,list) or len(rows)>=5000:
        raise ValueError('Review incomplete building response')
    if any(r['the_geom']['type'] not in {'Polygon','MultiPolygon'} for r in rows):
        raise ValueError('Non-polygon in response')
    return len(rows)


def acquire(pair,fetch):
    path,url=pair
    tile=path.suffix=='.tile'
    if path.exists():
        data=path.read_bytes()
        check(data,tile)
        return 'cached'
    if not fetch:
        return 'missing'
    if path.is_symlink():
        raise ValueError("Unexpected link")
    for attempt in range(3):
        try:
            sleep(.2 if tile else .45)
            r=requests.get(url,timeout=32,allow_redirects=False,headers={'User-Agent':'ChronoNYC4D/1.0 (private study)'})
            if r.status_code in (404,403,429):
                return str(r.status_code)
            if r.status_code!=200:
                raise IOError(str(r.status_code))
            check(r.content,tile)
            path.write_bytes(r.content)
            return 'new'
        except (OSError,ValueError) as exc:
            if attempt==2:
                return type(exc).__name__
            sleep(2+attempt*3)


def run(root,tiles,fetch,retired=False):
    from collections import Counter
    root=private_root(root)
    for part in ('roofs','retired','aerial'):
        private_root(root/part).mkdir(exist_ok=True,parents=True)
    work=list(windows(tiles))
    if len(work)!=270:
        raise ValueError('Study window count changed')
    tasks=[buildings(root,r,retired) for r in work]
    for r in ([] if retired else work):
        for x,y in addresses(r):
            for year in YEARS:
                if r['z']!=16 or year not in SERVICES:
                    tasks.append(aerial(root,tiles,r['z'],year,x,y))
    tasks=list(dict.fromkeys(tasks))
    print(len(tasks),'requests',flush=True)
    log=root/('retired.jsonl' if retired else 'fetch.jsonl')
    counts=Counter()
    with ThreadPoolExecutor(4) as pool,log.open('a') as fh:
        for i,((path,url),status) in enumerate(zip(tasks,pool.map(lambda k:acquire(k,fetch),tasks)),1):
            counts[status]+=1
            print(json.dumps(dict(path=str(path.relative_to(root)),url=url,status=status,
                                at=datetime.now(timezone.utc).isoformat(),
                                sha256=digest(path.read_bytes()) if path.exists() else None)),file=fh,flush=True)
            if i%100==0 or i==len(tasks):
                print(i,counts,flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('tiles',type=Path)
    ap.add_argument('--fetch',action='store_true')
    ap.add_argument('--retired',action='store_true')
    args=ap.parse_args()
    run(args.root,args.tiles,args.fetch,args.retired)
