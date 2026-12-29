"""Bounded, private citywide NTA sampling. A tile is a lead, never a survey."""
import argparse
import hashlib
import io
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image, ImageStat
from pyproj import Transformer
from shapely.geometry import shape, box, mapping
from shapely.ops import polylabel
from shapely import transform

NTA = 'https://data.cityofnewyork.us/resource/9nt8-h7nd.geojson'
PIN = '3003b2a8e76c85b351f7cc4816a3724664ca5e0c45433997abe778115fa1f054'
BASE = 'https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/'
SERVICES = {1924:'Ortho_1924_Mosaic',1951:'NYC_Orthos_1951',
            1996:'Ortho_1996_Mosaic',2024:'NYC_Orthos_2024'}
SIDE = 2 * math.pi * 6378137 / 65536
HALF = SIDE * 32768
project = Transformer.from_crs(4326,3857,always_xy=True).transform
inverse = Transformer.from_crs(3857,4326,always_xy=True).transform


def private_root(root):
    path = root.resolve()
    if path.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError('Keep private imagery outside the checkout')
    return path


def digest(b):
    return hashlib.sha256(b).hexdigest()


def regions(raw):
    if digest(raw) != PIN:
        raise ValueError('Changed DCP geometry. Review boundary vintage before updating the pin.')
    out = []
    for f in json.loads(raw)['features']:
        p = f['properties']
        poly = transform(shape(f['geometry']),project,interleaved=False).buffer(0)
        largest = max(getattr(poly,'geoms',[poly]),key=lambda g:g.area)
        c = polylabel(largest,tolerance=5)
        i,j = math.floor((HALF+c.x)/SIDE),math.floor((HALF-c.y)/SIDE)
        def score(x,y):
            a,b = x*SIDE-HALF,HALF-y*SIDE
            tile = box(a,b-SIDE,a+SIDE,b)
            share = tile.intersection(poly).area / tile.area
            return share, -tile.centroid.distance(c), x, y
        share,_,x,y = max(score(u,v) for u in range(i-1,i+2) for v in range(j-1,j+2))
        a,b = x*SIDE-HALF,HALF-y*SIDE
        lon,lat = inverse(a+SIDE/2,b-SIDE/2)
        out.append(dict(code=p['nta2020'],name=p['ntaname'],type=p['ntatype'],
                        borough=p['boroname'],x=x,y=y,share=round(share,5),
                        center=[round(lon,6),round(lat,6)],
                        anchor=[round(k,6) for k in inverse(c.x,c.y)],
                        outline=mapping(poly.simplify(42))))
    if len(out)!=262 or len({r['code'] for r in out})!=262:
        raise ValueError('NTA inventory changed')
    return sorted(out,key=lambda d:d['code'])


def sample_url(year,x,y,level=16):
    return f'{BASE}{SERVICES[year]}/MapServer/tile/{level}/{y}/{x}'


def inspect_tile(data):
    with Image.open(io.BytesIO(data)) as im:
        if im.size!=(256,256) or im.format not in ('JPEG','PNG'):
            raise ValueError('Unexpected image format or size')
        alpha=im.convert('RGBA').getchannel('A')
        gray=im.convert('L')
        sd=ImageStat.Stat(gray).stddev[0]
        levels=gray.histogram()
        clip=(levels[0]+levels[255])/65536
        quality=('transparent' if alpha.getextrema()[0]<255 else
                 'flat' if sd<3 else 'clipping' if clip>.2 else 'unchecked')
        return dict(sha256=digest(data),sd=round(sd,2),clip=round(clip,4),quality=quality)


def sample(root,key,online,level=16):
    year,x,y=key
    path=root/f'{year}-{x}-{y}.tile'
    url=sample_url(year,x,y,level)
    for attempt in range(3):
        try:
            if path.exists():
                data=path.read_bytes()
            elif online:
                time.sleep(.2)
                r=requests.get(url,timeout=16,headers={'User-Agent':'ChronoNYC-Research/1.0 (private visual comparison)'})
                if r.status_code in (403,404,429):
                    return dict(quality='unavailable',error=str(r.status_code),url=url)
                r.raise_for_status()
                data=r.content
            else:
                return dict(quality='unavailable',error='not cached',url=url)
            info=inspect_tile(data)
            if not path.exists():
                path.write_bytes(data)
            return dict(url=url,**info)
        except (OSError,ValueError) as err:
            if attempt==2:
                return dict(quality='unavailable',error=type(err).__name__,url=url)
            time.sleep(1+attempt)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('--fetch',action='store_true')
    args=ap.parse_args()
    root=private_root(args.root)
    root.mkdir(exist_ok=True,parents=True)
    src=root/'nta.geojson'
    if args.fetch and not src.exists():
        r=requests.get(NTA,timeout=45)
        r.raise_for_status()
        regions(r.content)
        src.write_bytes(r.content)
    areas=regions(src.read_bytes())
    (root/'areas.json').write_text(json.dumps(areas))
    keys=list(dict.fromkeys((y,p['x'],p['y']) for p in areas for y in SERVICES))
    print(len(keys),'unique requests',flush=True)
    with ThreadPoolExecutor(6) as pool, (root/'samples.jsonl').open('w') as log:
        for n,(key,rec) in enumerate(zip(keys,pool.map(lambda k:sample(root,k,args.fetch),keys))):
            print(json.dumps(dict(year=key[0],x=key[1],y=key[2],**rec)),file=log,flush=True)
            if n % 100 == 0:
                print(n,rec['quality'],flush=True)

if __name__=='__main__':
    main()
