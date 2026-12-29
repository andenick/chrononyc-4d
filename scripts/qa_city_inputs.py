"""Independently replay the private seven-date frame inputs and write a metadata-only audit."""
import argparse
import base64
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import numpy as np
from PIL import Image
from shapely.geometry import shape, box
from shapely import make_valid, transform
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'research/citywide'
PIN = '3003b2a8e76c85b351f7cc4816a3724664ca5e0c45433997abe778115fa1f054'
BASE = 'https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/'
SERVICES = {'1924':'Ortho_1924_Mosaic', '1951':'NYC_Orthos_1951', '1996':'Ortho_1996_Mosaic',
            '2001':'NYC_Orthos_2001_2', '2006':'NYC_Orthos_2006', '2008':'NYC_Orthos_2008',
            '2024':'NYC_Orthos_2024'}
PROJECT = Transformer.from_crs(4326, 3857, always_xy=True).transform


def require(condition, why):
    if not condition:
        raise ValueError(why)


def digest(data):
    return sha256(data).hexdigest()


def wire(obj):
    return json.dumps(obj, separators=(',', ':'), ensure_ascii=False).encode()


def read(path):
    return json.loads(path.read_bytes())


def check_bounds(r, areas, original):
    code, z, left, top, side = (r[k] for k in ('code','z','left','top','size'))
    n = 256 * (2**z)

    def lon(x):
        return 360*x/n - 180

    def lat(y):
        return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))

    bounds = [lon(left),lat(top+side),lon(left+side),lat(top)]
    require(max(abs(v-k) for v,k in zip(r['bounds'],bounds,strict=True))<5.1e-10,code+' extent')
    if code in original:
        a = original[code]
        require((left,top,side,z,r['nta'])==(a['x']*256,a['y']*256,256,16,code),code+' grid')
    else:
        require(z==18 and side in (640,896,1024),code+' detail grid')
    if r['nta']:
        f = areas[r['nta']]
        require(f['properties']['boroname']==r['borough'],code+' borough')
        poly = transform(make_valid(shape(f['geometry'])),PROJECT,interleaved=False)
        frame = box(*PROJECT(*bounds[:2]),*PROJECT(*bounds[2:]))
        share = frame.intersection(poly).area/frame.area
        require(abs(share-r['share'])<=.000006,code+' area share')


def check_query(url, bounds, retired):
    code = 'ipkp-snf6' if retired else '5zhs-2jue'
    req = urlsplit(url)
    require(req._replace(query='').geturl()=='https://data.cityofnewyork.us/resource/'+code+'.json',
            'Unexpected building layer')
    fields = 'the_geom,doitt_id,bin,mappluto_bbl,construction_year,height_roof'
    w,s,e,n = bounds
    ring = f'{w} {s},{e} {s},{e} {n},{w} {n},{w} {s}'
    require(parse_qs(req.query,keep_blank_values=True,strict_parsing=True)=={
        '$limit':['5000'], '$select':[fields+(',demolition_year' if retired else '')],
        '$where':["intersects(the_geom,'POLYGON(("+ring+"))')"]},'Query changed '+url)


def year(value):
    if value and value.isdigit() and 1600<=int(value)<=2026:
        return int(value)
    return None


def interior_control(r, source, polygons):
    # Independently project original vertices by the XYZ equations. Clipping
    # creates new boundary vertices. Compare only interior points after rounding.
    n = 256 * 2**r['z']
    k = 10000 / r['size']
    original = set()
    groups = source['coordinates']
    if source['type'] == 'Polygon':
        groups = [groups]
    for group in groups:
        for ring in group:
            for lon,lat in ring:
                x = n * (lon+180) / 360
                y = n * (1-math.asinh(math.tan(math.radians(lat)))/math.pi) / 2
                original.add((round(k*(x-r['left'])),round(k*(y-r['top']))))
    actual = {(x,y) for poly in polygons for ring in poly for x,y in ring
              if 0<x<10000 and 0<y<10000}
    return len(actual),len(actual-original)


def vectors(r, root, logs, retired):
    code = r['code']
    k = 'retired_' if retired else ''
    uri = r[k+'url']
    check_query(uri, r['bounds'], retired)
    rel = ('retired/' if retired else 'roofs/')+code+'.json'
    raw = (root/rel).read_bytes()
    require(logs[rel]['url']==uri and logs[rel]['sha256']==digest(raw)==r[k+'sha256'],rel)
    source = json.loads(raw)
    displayed = [v for v in r['roofs'] if v[7] is retired]
    require(len(source)==r[k+'rows']<5000 and len(displayed)==r[k+'visible'],rel+' counts')
    ordinals = set()
    stats = Counter(rows=len(source),visible=len(displayed))
    for key,bin_id,h,polys,border,start,end,_,i in displayed:
        require(1<=i<=len(source) and i not in ordinals,rel+' source index')
        ordinals.add(i)
        row = source[i-1]
        ft = float(row.get('height_roof') or 0)
        expected = round(ft*1200/3937,2) if 0<ft<2100 else None
        require([key,bin_id,h,start,end]==[row['doitt_id'],row.get('bin'),expected,
                year(row.get('construction_year')),year(row.get('demolition_year'))],rel+' fields')
        require(polys and all(poly and all(len(ring)>=3 for ring in poly) for poly in polys),
                rel+' empty polygon')
        coords = [c for poly in polys for ring in poly for point in ring for c in point]
        require(min(coords)>=0 and max(coords)<=10000 and border==(0 in coords or 10000 in coords),
                rel+' clipped bounds')
        total,extra=interior_control(r,row['the_geom'],polys)
        stats['interior_vertices'] += total
        require(extra==0,rel+' inspect unexpected interior vertices at ordinal '+str(i))
        stats['new_interior_vertices'] += extra
        stats['no_interior_vertex'] += (total==0)
        stats['no_height'] += h is None
        stats['edge'] += border
        stats['zero_id'] += key=='0'
        stats['no_start'] += start is None
        if retired:
            stats['no_end'] += end is None
            if start and end:
                stats['reverse'] += start>end
                stats['same_year'] += start==end
    skipped = [row['doitt_id'] for i,row in enumerate(source,1) if i not in ordinals]
    require(skipped==r[k+'omitted'] and len(displayed)-stats['no_height']==r[k+'heights'],
            rel+' omissions')
    stats['omitted']=len(skipped)
    stats['duplicate_id_excess']=len(displayed)-len({v[0] for v in displayed})
    return stats


def image_check(r, y, sources, seen, logs, root, originals, pinned):
    code, z, left, top, side = (r[k] for k in ('code','z','left','top','size'))
    a = np.zeros((side,side,4),dtype=np.uint8)
    absent = 0
    for j in range(top//256, math.ceil((top+side)/256)):
        for i in range(left//256, math.ceil((left+side)/256)):
            url = f'{BASE}{SERVICES[y]}/MapServer/tile/{z}/{j}/{i}'
            seen.add(url)
            name = f'{y}-{i}-{j}.tile'
            rec = sources[url]
            if z==16 and y in ('1924','1951','1996','2024'):
                path = originals/name
                require(url in pinned,code+' unpinned original')
            else:
                rel = f'aerial/{z}-'+name
                path = root/rel
                logged = logs[rel]
                require(logged['url']==url and logged['sha256']==rec.get('sha256'),url)
                if not path.exists():
                    require(rec=={'status':'unavailable'} and logged['status']=='404',url)
                    absent += 1
                    continue
            data = path.read_bytes()
            require(digest(data)==rec['sha256'] and pinned.get(url,rec['sha256'])==rec['sha256'],url)
            with Image.open(BytesIO(data)) as im:
                require(im.size==(256,256) and im.format in ('JPEG','PNG'),url)
                pix=np.asarray(im.convert('RGBA'))
            x,y0=i*256-left,j*256-top
            x1,y1=max(0,x),max(0,y0)
            x2,y2=min(side,x+256),min(side,y0+256)
            a[y1:y2,x1:x2]=pix[y1-y0:y2-y0,x1-x:x2-x]
    title=code+' '+y
    mask = a[:,:,3]>0
    bright = mask & (a[:,:,:3].min(axis=2)>=249)
    black = mask & (a[:,:,:3].max(axis=2)==0)
    flag = r['frames'][y]
    require(round(float(mask.mean()),6)==flag['coverage'] and
            round(float(bright.mean()),6)==flag['white'],title+' flags')
    require(('src' in flag)==bool(mask.any()),title+' presence')
    if mask.any():
        body = base64.b64decode(flag['src'],validate=True)
        with Image.open(BytesIO(body)) as im:
            require(im.format=='WEBP' and im.size==(side,side) and
                    np.array_equal(np.asarray(im.convert('RGBA'))[:,:,3],a[:,:,3]),title+' alpha')
        encoded=BytesIO()
        Image.fromarray(a).save(encoded,format='WEBP',quality=67 if z==16 else 80,method=3)
        require(body==encoded.getvalue(),title+' rendered bytes')
    return dict(code=code,year=y,coverage=flag['coverage'],white=flag['white'],
                white_rows=int(bright.all(axis=1).sum()),white_columns=int(bright.all(axis=0).sum()),
                solid_black=round(float(black.mean()),6),
                missing_sources=absent,source_rgba_sha256=digest(a.tobytes()))


def run(stage,root,originals):
    manifest=(stage/'manifest.json').read_bytes()
    meta=json.loads(manifest)
    payload=read(stage/'payload.json')
    require(all(meta[key] is False for key in ('public_export','historical_approval','preview_only')),
            'Publication or incomplete run')
    require(len(meta['windows'])==len(payload)==270 and
            set(payload)=={r['code'] for r in meta['windows']} and meta['services']==SERVICES,
            'Window or date inventory')
    geo=(originals/'nta.geojson').read_bytes()
    require(digest(geo)==PIN==meta['geometry_sha256'],'Geometry digest')
    areas={f['properties']['nta2020']:f for f in json.loads(geo)['features']}
    original={r['code']:r for r in read(REG/'local.json')}
    require(len(areas)==262 and areas.keys()==original.keys() and areas.keys()<=payload.keys(),
            'NTA census')
    pinned={v['url']:v['sha256'] for r in original.values() for v in r['years'].values()}
    pinned.update({r['url']:r['sha256'] for r in read(REG/'intervening.json')['receipts']['tiles']})
    logs={}
    for file in ('fetch.jsonl','retired.jsonl'):
        for line in (root/file).read_text().splitlines():
            entry=json.loads(line)
            logs[entry['path']]=entry
    frames,seen,stats,problems=[],set(),[Counter(),Counter()],{}
    for i,w in enumerate(meta['windows'],1):
        code=w['code']
        r=payload[code]
        require(all(r[k]==v for k,v in w.items() if k!='frames'),code+' manifest')
        require(w['payload_sha256']==digest(wire([r[k] for k in ('roofs','frames','outline','note')])),
                code+' digest')
        check_bounds(r,areas,original)
        for old in (False,True):
            stat=vectors(r,root,logs,old)
            stats[old].update(stat)
            if old and stat['reverse']:
                problems[code]=stat['reverse']
        require(set(r['frames'])==set(w['frames'])==SERVICES.keys(),code+' service years')
        for y in SERVICES:
            require(w['frames'][y]=={k:v for k,v in r['frames'][y].items() if k!='src'},
                    code+' '+y+' reported flags')
            frames.append(image_check(r,y,meta['aerial'],seen,logs,root,originals,pinned))
        if i%50==0:
            print(i,'windows verified',flush=True)
    require(seen==meta['aerial'].keys(),'Source inventory')
    require(len(seen.intersection(pinned))==1081,'Independent sample inventory')
    require(len(areas)==sum(v['kind']=='sample' for v in payload.values())
            and Counter(r['kind'] for r in payload.values())==
            {'sample':262,'pilot':4,'island':4},'Window categories')
    return dict(manifest_sha256=digest(manifest),public_export=False,historical_approval=False,
                windows=len(payload),frames=len(frames),source_urls=len(seen),
                unavailable=sum('sha256' not in v for v in meta['aerial'].values()),
                external_pins=len(seen.intersection(pinned)),current=stats[0],retired=stats[1],
                reversed_by_window=problems,frame_checks_sha256=digest(wire(frames)),
                queries=len(payload)*2,
                all_white=sum(t['white']==1 for t in frames),
                all_black=sum(t['solid_black']==1 for t in frames),
                empty=sum(t['coverage']==0 for t in frames),
                partial=sum(0<t['coverage']<1 for t in frames),
                no_current_geometry=[key for key,v in payload.items() if v['visible']==0],
                frame_hashes={t['code']+'/'+t['year']:t['source_rgba_sha256'] for t in frames},
                anomalies=[t for t in frames if t['coverage']<1 or t['white']>.04 or t['solid_black']>.04
                           or t['white_rows'] or t['white_columns']])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('stage','root','originals','report'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    data=run(args.stage,args.root,args.originals)
    if args.report.suffix!='.json':
        parser.error('Choose a JSON report')
    args.report.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print({k:v for k,v in data.items() if k not in ('anomalies','reversed_by_window','frame_hashes')})
