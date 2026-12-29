"""Build private, self-contained 2D and 3D comparison readers. No export to a site."""
import argparse
import io
import json
import base64
import re
import gzip
from pathlib import Path

from PIL import Image
import numpy as np
from shapely import transform, make_valid
from shapely.geometry import shape, box, Polygon
from shapely.affinity import affine_transform

from city_cases import reviews
from city_sample import SIDE, HALF, SERVICES, PIN, project, digest, private_root
from city_frames import ROOT, REG, YEARS, SOURCES, LAYER, read, windows, addresses, aerial, buildings, check


def pieces(g):
    if isinstance(g,Polygon):
        yield g
    elif hasattr(g,'geoms'):
        for child in g.geoms:
            yield from pieces(child)


def projected(geo,a):
    # Same origin and scale as source tile corners. Store 1/10000 of the frame edge.
    k=256*2**(a['z']-16)/SIDE
    u=10000/a['size']
    g=transform(shape(geo),project,interleaved=False)
    if not g.is_valid:
        g=make_valid(g)
    local=affine_transform(g,[k*u,0,0,-k*u,(HALF*k-a['left'])*u,(HALF*k-a['top'])*u])
    return local.intersection(box(0,0,10000,10000))


def rings(geom):
    result=[]
    for p in pieces(geom):
        if p.area<1:
            continue
        group=[]
        for ring in [p.exterior,*p.interiors]:
            path=[]
            for x,y in list(ring.coords)[:-1]:
                pt=[round(x),round(y)]
                if not path or path[-1]!=pt:
                    path.append(pt)
            if len(path)>1 and path[-1]==path[0]:
                path.pop()
            if len(path)<3:
                group=[]
                break
            group.append(path)
        if group:
            polygon=Polygon(group[0],group[1:])
            if polygon.is_valid and polygon.area>0:
                result.append(group)
    return result


def roof_data(raw,a,retired=False):
    out=[]
    excluded=[]
    for ordinal,r in enumerate(raw,1):
        key=r['doitt_id']
        if not re.fullmatch(r'[0-9]+',key):
            raise ValueError('Unstable record identity')
        ft=float(r.get('height_roof') or 0)
        h=round(ft*1200/3937,2) if 0<ft<2100 else None
        geom=projected(r['the_geom'],a)
        parts=rings(geom)
        if not parts:
            excluded.append(key)
            continue
        edge=any(n in (0,10000) for p in parts for ring in p for point in ring for n in point)
        born=r.get('construction_year')
        end=r.get('demolition_year')
        def year(v):
            return int(v) if v and re.fullmatch('[0-9]{4}',v) and 1600<=int(v)<=2026 else None
        out.append([key,r.get('bin'),h,parts,edge,year(born),year(end),retired,ordinal])

    return out,excluded


def encode(img,quality):
    b=io.BytesIO()
    img.save(b,'WEBP',quality=quality,method=3)
    return base64.b64encode(b.getvalue()).decode()


def mosaic(root,tiles,a,year,receipts,original):
    img=Image.new('RGBA',(a['size'],a['size']))
    for x,y in addresses(a):
        path,url=aerial(root,tiles,a['z'],year,x,y)
        if url not in receipts:
            if not path.exists():
                receipts[url]={'status':'unavailable'}
                continue
            data=path.read_bytes()
            quality=check(data,True)
            receipts[url]=dict(sha256=digest(data),quality=quality)
            if year in SERVICES and a['z']==16 and digest(data)!=original[url]:
                raise ValueError('Unverified source '+url)
        if 'sha256' in receipts[url]:
            with Image.open(path) as source:
                img.paste(source.convert('RGBA'),(x*256-a['left'],y*256-a['top']))
    mask=np.asarray(img.getchannel('A'))>0
    white=np.all(np.asarray(img)[:,:,:3]>=249,axis=2)&mask
    # Separate white borders from transparency. Bright objects can be genuine.
    flags=dict(coverage=round(float(mask.mean()),6),white=round(float(white.mean()),6))
    if mask.any():
        flags['src']=encode(img,67 if a['z']==16 else 80)
    return flags


def build(root,tiles,screen=False):
    if digest((tiles/'nta.geojson').read_bytes())!=PIN:
        raise ValueError('Boundary drift')
    geos={r['properties']['nta2020']:r['geometry'] for r in read(tiles/'nta.geojson')['features']}
    readings={}
    for f in REG.glob('readings*.txt'):
        for line in f.read_text().splitlines():
            code,note=line.split('|',1)
            if code in readings or not note.strip():
                raise ValueError('Reading mismatch')
            readings[code]=note
    original={s['url']:s['sha256'] for row in read(REG/'local.json') for s in row['years'].values()}
    if len(readings)!=262 or len(original)!=1048:
        raise ValueError('Check sample inventory')
    records={}
    receipts={}
    reports=[]
    for a in windows(tiles):
        fid=a['code']
        path,url=buildings(root,a)
        content=path.read_bytes()
        n=check(content,False)
        roofs,skips=roof_data(json.loads(content),a)
        if n!=len(roofs)+len(skips):
            raise ValueError('Record loss')
        oldpath,oldurl=buildings(root,a,True)
        old=oldpath.read_bytes()
        oldn=check(old,False)
        past,discarded=roof_data(json.loads(old),a,True)
        if oldn!=len(past)+len(discarded):
            raise ValueError('Historical footprint count')
        outline=[]
        share=None
        if a['nta']:
            geom=projected(geos[a['nta']],a)
            outline=rings(geom.simplify(2))
            share=round(geom.area/1e8,5)
        frames={} if screen else {year:mosaic(root,tiles,a,year,receipts,original) for year in YEARS}
        record=dict(**a,url=url,sha256=digest(content),rows=n,omitted=skips,visible=len(roofs),
                    heights=sum(bool(r[2]) for r in roofs),share=share,
                    retired_url=oldurl,retired_sha256=digest(old),retired_rows=oldn,
                    retired_visible=len(past),retired_omitted=discarded,
                    retired_heights=sum(bool(r[2]) for r in past))
        reports.append(dict(**record,frames={str(y):{k:v for k,v in f.items() if k!='src'}
                                                for y,f in frames.items()}))
        records[fid]=dict(**record,frames=frames,roofs=roofs+past,outline=outline,
                          note=readings.get(fid,''))
        row=records[fid]
        row['payload_sha256']=reports[-1]['payload_sha256']=digest(wire(
            [row['roofs'],row['frames'],row['outline'],row['note']]).encode())
        if len(records)%50==0:
            print('packed',len(records),flush=True)
    manifest=dict(public_export=False,historical_approval=False,geometry_sha256=PIN,layer=LAYER,
                  services=SOURCES,aerial=receipts,windows=reports)
    return records,manifest



def wire(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'))


def stage(root,tiles,out,screen=False):
    out=private_root(out)
    out.mkdir(exist_ok=True,parents=True)
    records,manifest=build(root,tiles,screen)
    manifest['preview_only']=bool(screen)
    (out/'manifest.json').write_text(wire(manifest))
    print(len(records),len(manifest['aerial']),flush=True)
    (out/'payload.json').write_text(wire(records))
    print('payload', (out/'payload.json').stat().st_size,flush=True)


def controls(cache):
    items=read(REG/'islands.json')
    for item in items:
        if (item.get('public_export') is not False or item.get('export_allowed_public_tiles') is not False
                or type(item.get('preview_ok'))!=bool or 'src' in item
                or not item['url'].startswith('https://')
                or (item.get('license_url') and not item['license_url'].startswith('https://'))):
            raise ValueError('Verify release scope and URL for '+item['id'])
        if item['preview_ok']:
            if item['id']=='isl-c26':
                raise ValueError('Caption conflict')
            data=(cache/Path(item['file']).name).read_bytes()
            if digest(data)!=item['sha256']:
                raise ValueError('Island control changed')
            with Image.open(io.BytesIO(data)) as src:
                src.thumbnail((820,820))
                item['src']=encode(src,80)
    return items


def render(stage_dir,js,out,preview=False):
    out=private_root(out)
    raw=(stage_dir/'manifest.json').read_bytes()
    if not preview and digest(raw)!=digest((REG/'frame-sources.json').read_bytes()):
        raise ValueError('Review changed receipts before packing')
    meta=json.loads(raw)
    if meta['historical_approval'] is not False or meta['public_export'] is not False:
        raise ValueError('Invalid release status')
    if meta['preview_only'] and not preview:
        raise ValueError('Use the complete source set')
    records=read(stage_dir/'payload.json')
    for r in meta['windows']:
        doc=records[r['code']]
        if any(doc[k]!=v for k,v in r.items() if k!='frames'):
            raise ValueError('Geometry inventory mismatch')
        if r['payload_sha256']!=digest(wire([doc['roofs'],doc['frames'],doc['outline'],doc['note']]).encode()):
            raise ValueError('Mismatched source payload')
    if len(records)!=270 or set(records)!={r['code'] for r in meta['windows']}:
        raise ValueError('Inventory mismatch')
    shell=(ROOT/'viewer/city-compare.html').read_text()
    script=js.read_text().replace('</script','<\\/script')
    # Load one compressed vector block per window. No external data requests.
    index=[]
    for k,r in records.items():
        data=wire(r.pop('roofs')).encode()
        r['vectors']=base64.b64encode(gzip.compress(data,compresslevel=5,mtime=0)).decode()
        index.append(r)
    packed=wire(dict(index=index,services=SOURCES,reviews=reviews(),islands=controls(stage_dir.parent/'islands'),
                     studies=read(REG/'frame-notes.json'),anomalies=read(REG/'frame-qa.json')['anomalies'])).replace('<',r'\u003c')
    html=shell.replace('/*MODEL*/',packed).replace('/*BUNDLE*/',script)
    if len(html.encode())>63_900_000:
        raise ValueError('Split private reader '+str(len(html.encode())))
    if html.count('/*MODEL*/') or shell.count('/*BUNDLE*/')!=1:
        raise ValueError('Invalid reader template')
    out.write_text(html)
    print(out.name,out.stat().st_size,digest(out.read_bytes()))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    commands=ap.add_subparsers(dest='mode',required=True)
    s=commands.add_parser('stage')
    s.add_argument('root',type=Path)
    s.add_argument('tiles',type=Path)
    s.add_argument('out',type=Path)
    s.add_argument('--screen',action='store_true')
    p=commands.add_parser('render')
    p.add_argument('source',type=Path)
    p.add_argument('js',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--preview',action='store_true')
    args=ap.parse_args()
    if args.mode=='stage':
        stage(args.root,args.tiles,args.out,args.screen)
    else:
        render(args.source,args.js,args.out,args.preview)
