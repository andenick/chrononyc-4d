"""Resolve fixed plan targets and a non-historical, single-record inventory layer."""
import argparse
import csv
from collections import Counter
import json
import math
from pathlib import Path
import re

from pyproj import Geod, Transformer
from shapely import LineString, Polygon, box, get_parts, union_all
from shapely.geometry import shape
from shapely import transform

from chrononyc import expansion
from r1_candidate_audit import audit
from r1_pilots_bounds import require
from r1_review import ROOT, read

RAW=ROOT/'data/processed/tier_green_pd_cc'
LEDGERS=ROOT/'research/r1/fifth'
NAMES={'street':'Street centerline','openstreet':'Program segment','park':'Park boundary','rail':'Unclassified structure'}
LIMITS={
    'street':'Mapped axis only. Curb, travel direction and prior alignment unknown.',
    'openstreet':'Program record only. Daily access and barrier positions unverified.',
    'park':'Modern management boundary. Historic limits and grades unresolved.',
    'rail':'Inventory subtype unresolved. Do not infer track or station position.',
}
AREAS={'charlotte_st':(597,414),'eastern_pkwy':(197,101),'union_square':(467,154),'astoria_33_31':(840,41)}


class Frame:
    def __init__(self,scene):
        self.box=box(*scene['box'])
        self.w,self.s,e,n=scene['box']
        self.x,self.y,u,v=scene['extent']
        self.dx=(e-self.w)/(u-self.x)
        self.dy=(n-self.s)/(v-self.y)
        self.fwd=Transformer.from_crs(4326,scene['crs'],always_xy=True)
        self.inv=Transformer.from_crs(scene['crs'],4326,always_xy=True)

    def local(self,lon,lat):
        x,y=self.fwd.transform(lon,lat,errcheck=True)
        return self.w+(x-self.x)*self.dx,self.s+(y-self.y)*self.dy

    def world(self,x,y):
        return self.inv.transform(self.x+(x-self.w)/self.dx,self.y+(y-self.s)/self.dy,errcheck=True)

    def pose(self,anchor,width,family,title,basis):
        x,y=anchor
        require(self.box.contains(shape({'type':'Point','coordinates':anchor})),'Offsite plan target')
        lon,lat=self.world(x,y)
        a,b=self.local(lon,lat+.0001)
        north=math.atan2(a-x,b-y)
        # Solve the horizontal local span for the stated WGS84 ground width.
        geod=Geod(ellps='WGS84')
        span=float(width)
        for _ in range(3):
            ex,ey=span/2*math.cos(north),-span/2*math.sin(north)
            length=geod.inv(*self.world(x-ex,y-ey),*self.world(x+ex,y+ey))[2]
            span*=width/length
        require(abs(length-width)<.00001,'Ground scale drift')
        return dict(family=family,title=title,basis=basis,width=width,span=span,north=north,
                    center=[x,y],wgs84=[lon,lat],height_datum=None,accepted=False)


def lines(geom,frame):
    # Clip the original linework. Intersecting filled polygons and then
    # outlining the result would invent walls at the image boundary.
    if geom.geom_type in ('Polygon','MultiPolygon'):
        geom=geom.boundary
    require(geom.geom_type in ('LineString','MultiLineString'),'Unsupported feature')
    result=[]
    for part in get_parts(geom.intersection(frame.box)):
        if part.geom_type=='LineString' and part.length>.01:
            result.append([[round(x,4),round(y,4)] for x,y in part.coords])
    return result


def atlas(slug,frame):
    area=expansion.read(slug)
    expansion.validate(area)
    require(math.hypot(*frame.local(*area['center']))<1e-5,'Anchor drift')
    extra=[]
    blocked=0
    for f in area['features']:
        kind=f['kind']
        if kind in ('building','historic','monument'):
            continue
        if kind=='entrance':
            blocked+=1
            continue
        require(kind in NAMES,'Unknown kind')
        g=f['geom']
        geom=LineString(g) if kind in ('street','openstreet') else Polygon(g[0],g[1:])
        extra.append(dict(id=f['id'],name=f['name'],group=NAMES[kind],source=f['source'],
                          note=LIMITS[kind],paths=lines(geom,frame)))
    require(blocked==(12 if slug=='union_square' else 0),'Rights count')
    if slug=='union_square':
        park=[p for f in area['features'] if f['kind']=='park' for p in f['geom'][0]]
        south=min(park,key=lambda p:frame.world(*p)[1])
        poses=[frame.pose((0,0),600,'V-MN-01','Union Square','M089 municipal anchor'),
               frame.pose(south,170,'V-MN-01','South tip','Southernmost M089 boundary vertex (part 2)')]
        featured='enfh-gkve-M089-0'
    else:
        segments=[f for f in area['features'] if f['id'] in {f'inkn-q76z-{k}-0' for k in area['segments']}]
        require(len(segments)==4 and all(min(math.hypot(*p) for p in f['geom'])<.1 for f in segments),'Crossing mismatch')
        poses=[frame.pose((0,0),w,'V-QN-01','33rd & 31st','Centerlines 9130, 9131, 24511 and 190748') for w in (560,120)]
        featured='uiay-nctu-214-0'
    return extra,blocked,poses,featured


def pilots(slug,frame):
    data=read(RAW/(slug+'_buildings.geojson'))['features']
    geometries={f['properties']['building_uid']:transform(shape(f['geometry']),frame.local,interleaved=False) for f in data}
    if slug=='charlotte_st':
        group=[geometries[f['properties']['building_uid']] for f in data if str(f['properties']['block'])=='2966']
        require(len(group)==47,'Block inventory')
        anchor=union_all(group).centroid.coords[0]
        plans=[frame.pose(anchor,w,'V-BX-01','Block 2966','Center of 47 current footprints. Legal boundary unverified') for w in (700,160)]
    else:
        geom=shape(read(RAW/'surveyed_heroes.json')['3347227']['geometry'])
        anchor=transform(geom,frame.local,interleaved=False).centroid.coords[0]
        plans=[frame.pose(anchor,w,'V-BK-02' if w==85 else 'V-BK-01','Memorial Arch','Survey footprint centroid · BIN 3347227') for w in (700,180,85)]
    with (LEDGERS/'pilots/reconciliation.csv').open() as stream:
        rows=[r for r in csv.DictReader(stream) if r['area']==slug and r['served']=='no']
    extra=[]
    for r in rows:
        uid=r['uid']
        geom=geometries[uid]
        show=r['action']=='outline_only' and r['frame']=='inside'
        paths=lines(geom,frame) if show else []
        extra.append(dict(id=uid,name=r['address'] or uid,group='Building' if paths else 'Record only',
                          source='BIN '+r['bin']+' · BBL '+r['bbl'],paths=paths,
                          note='Current footprint only. Earlier walls and entrances unknown.' if paths else
                          'No display geometry. '+r['frame'].capitalize()+' relative to the image window.'))
    featured='bldg_bk_b1060_3024467' if slug=='eastern_pkwy' else 'bldg_bx_b2978_2010525'
    return extra,0,plans,featured


def dataset(scene):
    slug=scene['slug']
    total,missing=AREAS[slug]
    extra,blocked,plans,featured=(atlas if scene['crs']==32618 else pilots)(slug,Frame(scene))
    require(len(extra)+blocked==missing and total==len(scene['records'])+missing+(slug=='eastern_pkwy'),'Accounting')
    require(len({r['id'] for r in extra+scene['records']})==len(extra)+len(scene['records']),'Repeated ID')
    require(any(r['id']==featured and r['paths'] for r in extra),'Featured example missing')
    require(not re.search(r'i9wp-a4ja|\barson\b|https?://',json.dumps(extra),re.I),'Restricted metadata')
    return dict(total=total,other=extra,held=blocked,featured=featured,plans=plans,accepted=False)


def stage(root):
    root=root.resolve()
    require(not root.is_relative_to(ROOT) and not any(p.is_symlink() for p in root.rglob('*')),'Use a private copy')
    audit(root)
    scenes={}
    for slug in AREAS:
        path=root/'review'/slug/'scene.json'
        scene=read(path)
        require('inventory' not in scene and all(r.get('mesh_sha256') for r in scene['records'] if r.get('mesh')),'Stage R1D first')
        inventory=scene['inventory']=dataset(scene)
        scenes[path]=json.dumps(scene,separators=(',',':'),allow_nan=False)
        print(slug,Counter(r['group'] for r in inventory['other']),inventory['featured'])
    for path,content in scenes.items():
        path.write_text(content)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    stage(parser.parse_args().root)
