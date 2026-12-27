"""Assemble expanded R1 comparison planes only inside a fresh private review build."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely import Point, Polygon, box, union_all

from chrononyc import expansion
import r1_aerial as aerial
import r1b_tiles as source
from r1_review import ROOT, PUBLIC, YEARS, read, digest, pilots, survey, topo
from r1_pilots_bounds import fix_private_bounds
from r1_pilots_ranch import fix_private_ranches

PLAN, _ = source.plan()
DETACHED = 'separate_3029669'
RECEIPTS = ROOT/'research/r1/second/tiles/receipts.json'


def project(a,b):
    return Transformer.from_crs(a,b,always_xy=True).transform


def geometry(record):
    if 'point' in record:
        return Point(record['point'])
    return union_all([Polygon(shell,holes) for shell,*holes in record['parts']])


def frame(slug):
    w,s,e,n = PLAN[slug]['wsen']
    if slug in aerial.AREA_IDS:
        # Inscribe the UTM window. A circumscribed rectangle would run
        # off the southern edge of the Astoria tile request after rotation.
        utm = project(4326,32618)
        sw,nw,se,ne = utm(w,s),utm(w,n),utm(e,s),utm(e,n)
        extent=[max(sw[0],nw[0]),max(sw[1],se[1]),min(se[0],ne[0]),min(nw[1],ne[1])]
        ox,oy=utm(*expansion.read(slug)['center'])
        return 32618,extent,[v-o for v,o in zip(extent,(ox,oy,ox,oy))]
    base='eastern_pkwy' if slug==DETACHED else slug
    manifest=read(PUBLIC/'data/pilots_manifest.json')
    p=next(p for p in manifest['pilots'] if p['pilot_slug']==base)['orthos'][0]
    mercator=project(4326,3857)
    extent=[*mercator(w,s),*mercator(e,n)]
    geo=p['bounds_wgs84']
    x0,y0=mercator(geo['west'],geo['south'])
    x1,y1=mercator(geo['east'],geo['north'])
    a,b,c,d=[p['enu_rect'][k+'_m'] for k in ('west','south','east','north')]
    # Exactly the transform used for the archived pilot vertices.
    def local(x,y):
        return [a+(x-x0)*(c-a)/(x1-x0), b+(y-y0)*(d-b)/(y1-y0)]
    return 3857,extent,local(*extent[:2])+local(*extent[2:])


def scenes():
    bx,bk=pilots()
    item,=[r for r in bk['records'] if r.get('bin')=='3029669']
    bk['records'].remove(item)
    standalone={k:item[k] for k in ('bin','bbl','id','parts')}
    standalone.update(name='35 Empire Blvd / 35 Washington Ave', kind='context',
                      source='BUILDING · PLUTO · AddressPoint')
    annex=dict(slug=DETACHED,public=False,records=[standalone],box=bk['box'])
    areas=[bx,bk,*map(survey,aerial.AREA_IDS),annex]
    counts=Counter()
    for area in areas:
        slug=area['slug']
        code,extent,bounds=frame(slug)
        previous=box(*area['box'])
        current=box(*bounds)
        margin=float('inf')
        if len(area['records'])!=PLAN[slug]['count']:
            raise ValueError('Inventory drift '+slug)
        for r in area['records']:
            g=geometry(r)
            if not g.is_valid or g.is_empty or not current.contains_properly(g):
                raise ValueError('Unsupported footprint '+r['id'])
            margin=min(margin,g.distance(current.boundary))
            r['prior']='inside' if previous.covers(g) else 'outside' if previous.disjoint(g) else 'edge'
            counts[r['prior']]+=1
        area.update(prior_box=area['box'],box=bounds,crs=code,extent=extent,
                    registration_accepted=False,min_margin_m=round(margin,3))
    if counts!=Counter(inside=1199,edge=161,outside=31):
        raise ValueError(f'Previous coverage changed {counts}')
    return areas


def layout(scene):
    slug=scene['slug']
    i,j,u,v=PLAN[slug]['xyz18_inclusive']
    tiles=[(x,y) for y in range(j,v+1) for x in range(i,u+1)]
    w,s,e,n=scene['extent']
    to_xyz=project(scene['crs'],3857)
    width,height=np.subtract(to_xyz(e,n),to_xyz(w,s))
    # Retain approximately native ground sampling up to the review texture limit.
    scale=max(aerial.RES,max(width,height)/1536)
    nx,ny=round(width/scale),round(height/scale)
    x,y=np.meshgrid(w+(np.arange(nx)+.5)*(e-w)/nx,n-(np.arange(ny)+.5)*(n-s)/ny)
    x,y=to_xyz(x,y,errcheck=True)
    x=x/aerial.RES+2**25-.5
    y=2**25-y/aerial.RES-.5
    support=min(x.min()-i*256,y.min()-j*256,(u+1)*256-1-x.max(),(v+1)*256-1-y.max())
    if support<=0:
        raise ValueError('Interpolation reaches a missing tile')
    return dict(x=x,y=y,tiles=tiles,support_px=round(float(support),4))


def check(receipt):
    if (receipt.get('public') is not False or receipt.get('registration_accepted') is not False
            or receipt.get('source_epsg')!=3857 or receipt.get('source_zoom')!=18
            or receipt.get('areas')!=PLAN or receipt!=read(RECEIPTS)):
        raise ValueError('Unverified sources')
    result={}
    for record in receipt['tiles']:
        y,i,j=[record[k] for k in ('year','x','y')]
        if record['path']!=f'{y}/{i}_{j}.tile' or record['url']!=f'{source.HOST}{source.YEARS[y]}/MapServer/tile/18/{j}/{i}':
            raise ValueError(record['path'])
        result[y,i,j]=record
    if len(result)!=936 or len(result)!=len(receipt['tiles']):
        raise ValueError('Duplicate or missing tile')
    return result


def scan_exclusions(scene):
    """Conservatively include the one-pixel bilinear support of damaged bands."""
    metadata=read(RECEIPTS.with_name('review.json'))
    if (metadata['receipt_sha256']!=digest(RECEIPTS) or metadata['public'] is not False
            or metadata['registration_accepted'] is not False):
        raise ValueError('Review the scan marks again')
    slug=scene['slug']
    i,j,u,v=PLAN[slug]['xyz18_inclusive']
    w,s,e,n=scene['extent']
    a,b,c,d=scene['box']
    transform=project(3857,scene['crs'])
    def xy(x,y):
        east,north=transform(((i*256+x)-2**25)*aerial.RES,(2**25-(j*256+y))*aerial.RES)
        return a+(east-w)*(c-a)/(e-w), b+(north-s)*(d-b)/(n-s)
    # Supplemental mask from the first 820-pair inspection. Keep the initial
    # source review intact so later checks can reproduce the missed seam.
    if slug=='union_square':
        metadata['bands'][slug]['1951']=[dict(axis='y',start=540,end=547)]
    masks={}
    for year,ranges in metadata['bands'][slug].items():
        if not ranges:
            continue
        polygons=[]
        for band in ranges:
            x0,y0,x1,y1=0,0,(u-i+1)*256,(v-j+1)*256
            if band['axis']=='x':
                x0,x1=band['start']-1,band['end']+1
            elif band['axis']=='y':
                y0,y1=band['start']-1,band['end']+1
            else:
                raise ValueError('Unexpected scan direction')
            ring=Polygon([xy(x0,y0),xy(x1,y0),xy(x1,y1),xy(x0,y1)])
            clipped=ring.intersection(box(*scene['box']))
            if clipped.is_empty or clipped.geom_type!='Polygon':
                raise ValueError('Check scan band extent')
            polygons.append(clipped)
        combined=union_all(polygons)
        ids=[r['id'] for r in scene['records'] if combined.intersects(geometry(r))]
        masks[year]=dict(rings=[list(p.exterior.coords) for p in polygons], affected=ids,
                         area_m2=round(combined.area,3))
    return masks


def stage(root, tiles, archives):
    root=root.resolve()
    if (root.is_relative_to(ROOT) or not (root/'index.html').is_file()
            or (root/'review').exists() or any(p.is_symlink() for p in root.rglob('*'))):
        raise ValueError('Use a fresh private review build outside checkout')
    records=check(read(tiles/'receipts.json'))
    report=dict(public=False,historical_approval=False,tiles_sha256=digest(RECEIPTS),areas={})
    with tempfile.TemporaryDirectory(dir=root.parent) as temp:
        out=Path(temp)
        for scene in scenes():
            slug=scene['slug']
            folder=out/slug
            folder.mkdir()
            grid=layout(scene)
            layers=scene['images']={}
            for year in YEARS:
                raw={}
                for x,y in grid['tiles']:
                    tile=records[year,x,y]
                    data=(tiles/tile['path']).read_bytes()
                    if sha256(data).hexdigest()!=tile['sha256']:
                        raise ValueError(tile['path'])
                    raw[x,y]=data
                _,pixels=aerial.stitch(grid,raw)
                path=folder/f'{year}.webp'
                im=Image.fromarray(pixels)
                im.save(path,format='WEBP',lossless=True,method=3)
                with Image.open(path) as decoded:
                    if not np.array_equal(pixels,np.asarray(decoded)):
                        raise ValueError('WebP pixel drift')
                layers[year]=dict(path=f'review/{slug}/{path.name}',sha256=digest(path),
                                  rgb_sha256=sha256(pixels.tobytes()).hexdigest(),size=im.size,
                                  source_year=year,source_tiles=len(raw))
            layers[1947]=topo(slug,folder,archives,grid=(scene['crs'],scene['extent']))
            if slug in aerial.AREA_IDS:
                for y in YEARS:
                    reference=read(ROOT/f'research/r1/aerial/{slug}/review-{y}.json')
                    layers[y]['original_window_rmse']=reference['native']['rmse_m']
            scene['masks']=scan_exclusions(scene)
            scene['source_receipt']=report['tiles_sha256']
            (folder/'scene.json').write_text(json.dumps(scene,separators=(',',':'),allow_nan=False))
            report['areas'][slug]=dict(count=len(scene['records']),support_px=grid['support_px'],
                previous=Counter(r['prior'] for r in scene['records']),
                **{k:scene[k] for k in ('crs','extent','box','prior_box','min_margin_m','images','masks')})
            print(slug,len(scene['records']),im.size,grid['support_px'],scene['min_margin_m'],flush=True)
        (out/'coverage.json').write_text(json.dumps(report,indent=2))
        (out/'ranches.json').write_text(json.dumps(fix_private_ranches(root),indent=2))
        (out/'bounds.json').write_text(json.dumps(fix_private_bounds(root),indent=2))
        out.rename(root/'review')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('tiles',type=Path)
    cli.add_argument('archives',type=Path)
    args=cli.parse_args()
    stage(args.root,args.tiles,args.archives)
