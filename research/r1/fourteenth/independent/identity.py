"""Alternative lon/lat to slippy-map conversion and independent June 15 expectations."""
from pathlib import Path
import sys,json,math
from hashlib import sha256
import numpy as np
from shapely import transform
from shapely.geometry import Polygon
from shapely.ops import unary_union
from pyproj import Transformer

HERE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def digest(p):return sha256(p.read_bytes()).hexdigest()
plan=read(HERE/'design.json')
BINS=plan['subjects']
BASE='cefbd378b12e2879620c32f8488843f296151f41'
DATES=list(range(1996,2027))
LAYERS=[1924,1951,1996,2001,2006,2008,2010,2012,2014,2016,2018,2020,2022,2024]


def interval(r):
    if r.get('start'):
        return [int(r['start'][:4]), int(r['stop'][:4])]
    if r['kind']=='historic' and (not r.get('built') or not r.get('end')):return None
    if r['id']=='ipkp-snf6-0-0bad78b66bbcd156-0':return None  # R1M TimelineHolds suppresses 2000–03
    return [r['built']+1 if r.get('built') else 2026, r['end']-1 if r.get('end') else 2026]


def polygon(r):
    return unary_union([Polygon(q[0],q[1:]) for q in r['parts']])


def project(scene):
    x0,y0,x1,y1=scene['extent']
    a,b,c,d=scene['box']
    ll=Transformer.from_crs(scene['crs'],4326,always_xy=True)
    def convert(x,y):
        lon,lat=ll.transform(x0+(x-a)*(x1-x0)/(c-a),y0+(y-b)*(y1-y0)/(d-b))
        return (np.asarray(lon)/180+1)*2**25, (1-np.arcsinh(np.tan(np.deg2rad(lat)))/np.pi)*2**25
    return convert


def pixel(shape,proj):
    return transform(shape,proj,interleaved=False)


def coordinates(p):
    if hasattr(p,'geoms'):return [part for g in p.geoms for part in coordinates(g)]
    return [[np.round(np.asarray(r.coords),6).tolist() for r in [p.exterior,*p.interiors]]]


def local(scene,target):
    proj=project(scene)
    world=polygon(target)
    center=world.envelope.centroid
    x,y=proj(center.x,center.y)
    ix,iy=int(math.floor(x+.5))-128,int(math.floor(y+.5))-128
    def local_convert(x,y):
        a,b=proj(x,y)
        return a-ix,b-iy
    return ix,iy,local_convert


def prep(root):
    out={}
    scenes={p.parent.name:(p,read(p)) for p in root.glob('review/*/scene.json')}
    for bn in BINS:
        (slug,target),=[(slug,r) for slug,(p,d) in scenes.items() for r in d['records']
                       if r.get('bin')==bn and r['kind'] in ['pilot','building']]
        path,doc=scenes[slug]
        ix,iy,fn=local(doc,target)
        rows=[r for r in doc['records'] if r.get('parts') and r.get('bin') and
              r['kind'] in ['pilot','building','historic']]
        main=pixel(polygon(target),fn)
        assert main.is_valid
        source=polygon(target)
        anchors=main.representative_point()
        choose=[r for r in rows if r['bin']!=bn and r['kind'] in ['pilot','building']]
        neighbours=[]
        for r in choose:
            g=pixel(polygon(r),fn)
            if g.intersection(main).area>.01:continue
            hold=anchors.distance(g.representative_point())
            neighbours.append((hold,r,g))
        dist,neighbour,adjacent=min(neighbours,key=lambda t:t[0])
        others=[r for r in rows if r['kind']=='historic' and (r['bin']==bn or polygon(r).intersection(source).area>1)]
        def stamp(r):
            return {k:r[k] for k in ('bin','bbl','id','name','kind','built','end','start','stop') if k in r}
        candidates=[dict(id=r['id'],bin=r['bin'],kind=r['kind'],record=stamp(r),period=interval(r),
                         overlap_m2=round(polygon(r).intersection(source).area,2),
                         regions=coordinates(pixel(polygon(r),fn))) for r in others]
        out[bn]=dict(area=slug,scene=digest(path),source=stamp(target),origin=[ix,iy],
                     current=coordinates(main),center=list(anchors.coords[0]),period=interval(target),
                     former=candidates,neighbor=stamp(neighbour),near=list(adjacent.representative_point().coords[0]),
                     separation_px=round(dist,2),same_names=[stamp(r) for r in choose if r['name']==target['name']],
                     tiles=sorted({(x//256,y//256) for x in [ix,ix+255] for y in [iy,iy+255]}))
    return {'public':False,'accepted':False,'plan':digest(HERE/'design.json'),'sites':out}


if __name__=='__main__':
    root=Path(sys.argv[1]);o=Path(sys.argv[2])
    q=prep(root)
    save(o/'identity.json',q)
    for b,t in q['sites'].items():print(b,t['source']['name'],t['period'],t['neighbor']['bin'],
        t['separation_px'],[(i['bin'],i['period'],i['overlap_m2']) for i in t['former']],len(t['same_names']),t['origin'])
