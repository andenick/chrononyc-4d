"""Prepare private daylight cameras from the four registered scene frames (registration still provisional)."""
from pathlib import Path
import argparse
import base64
from collections import Counter
import csv
import gzip
import hashlib
import json
import math

from pyproj import Geod,Transformer
from shapely.geometry import Polygon, Point
from shapely import union_all, box, constrained_delaunay_triangles, orient_polygons

ROOT=Path(__file__).resolve().parents[1]
DESIGN=ROOT/'research/r1/eighth/light'
TREES=ROOT/'research/r1/seventh/trees'
NOAA='410206b5c0e612dfd43665aee8211e0cac62b139d9d5badbd050e9d078444be1'
DAYS={'TMIN':10,'TMAX':10,'SNWD':1,'PRCP':10,'SNOW':1}
GEOD=Geod(ellps='WGS84')


def digest(b):
    return hashlib.sha256(b).hexdigest()


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def weather(station,days):
    require(digest(station.read_bytes())==NOAA,'Different station file')
    targets={s.replace('-',''):s for s in days}
    out={s:{} for s in days}
    with gzip.open(station,'rt') as f:
        for name,day,key,number,mflag,qflag,source,time in csv.reader(f):
            if day not in targets or key not in DAYS:
                continue
            row=out[targets[day]]
            require(name=='USW00094728' and key not in row,'Station identity')
            row[key]=dict(value=None if qflag or mflag=='T' or number=='-9999' else int(number)/DAYS[key],
                          trace=mflag=='T',source=source,quality=qflag,time=time)
    return out


def project(area):
    x,y,r,t=area['box']
    a,b,c,d=area['extent']
    f=Transformer.from_crs(4326,area['crs'],always_xy=True).transform
    g=Transformer.from_crs(area['crs'],4326,always_xy=True).transform
    def xy(lon,lat):
        u,v=f(lon,lat)
        return [x+(u-a)*(r-x)/(c-a),y+(v-b)*(t-y)/(d-b)]
    def wgs(i,j):
        return g(a+(i-x)*(c-a)/(r-x),b+(j-y)*(d-b)/(t-y))
    return xy,wgs


def anchors(scene,spec):
    xy,wgs=project(scene)
    if spec.get('crossing'):
        plan=scene['inventory']['plans'][0]
        require(plan['family']=='V-QN-01','Corner anchor')
        center=plan['center']
    else:
        record,=[r for r in scene['records'] if r.get('bin')==spec['bin']]
        pt=union_all([Polygon(r[0],r[1:]) for r in record['parts']]).centroid
        center=[pt.x,pt.y]
    lon,lat=wgs(*center)
    def offset(bearing,distance):
        u,v,_=GEOD.fwd(lon,lat,bearing,distance)
        return xy(u,v)
    nx,ny=offset(0,1)
    north=math.atan2(nx-center[0],ny-center[1])
    right=offset(90,110)
    left=offset(270,110)
    poses={'plan':dict(span=math.dist(left,right),center=center)}
    details={'V-BX-11':[195,106,65],'V-BK-10':[315,112,22],'V-MN-11':[155,40,21],'V-QN-11':[335,65,43]}
    spec=dict(spec,detail=details[spec['code']])
    for key in ['high','eye','detail']:
        if key not in spec:
            continue
        bearing,dist,z=spec[key]
        poses[key]=dict(eye=[*offset(bearing,dist),z],aim=[*center,0 if key=='high' else 11 if key=='detail' and spec['code']=='V-BK-10' else 1.65],
                        hfov=55 if key=='eye' else 50)
    return dict(anchor=center,wgs84=[lon,lat],north=north,poses=poses)


def population(scene,survey,alerts):
    xy,_=project(scene)
    counts=Counter(tuple(r['xy']) for r in survey)
    trees=[]
    excluded=Counter()
    for r in survey:
        i,j=xy(r['lon'],r['lat'])
        if r['condition']!='Alive':
            excluded['not_living']+=1
        elif r['id'] in alerts:
            excluded['later']+=1
        elif counts[tuple(r['xy'])]>1:
            excluded['shared']+=1
        elif not (r.get('dbh') and r['dbh']>0):
            excluded['missing_diameter']+=1
        elif not (scene['box'][0]<=i<=scene['box'][2] and scene['box'][1]<=j<=scene['box'][3]):
            excluded['edge']+=1
        else:
            trees.append([r['id'],round(i,4),round(j,4),r['dbh']])
    return trees,dict(excluded)


def pavilion(record,origin):
    """Triangulate the short-ridge hip study clipped to the footprint, in local metres."""
    def uv(x,y):
        dx,dy=x-origin[0],y-origin[1]
        return (.877*dx-.48*dy-.30,.48*dx+.877*dy+.85)
    def vertex(u,v,h=None):
        z=max(8.2,10.15-.475*max(abs(u),abs(v)-1.4)) if h is None else h
        u+=.30
        v-=.85
        q=.877**2+.48**2
        return [origin[0]+(.877*u+.48*v)/q,origin[1]+(-.48*u+.877*v)/q,z]
    (ring,),=record['parts']
    roof=Polygon([uv(*p) for p in ring]).intersection(box(-4.2,-5.4,4.2,5.25))
    w=(10.15-8.2)/.475
    # Intersections of the four planes including the level strip at the eaves.
    middle=box(-w,-w-1.4,w,w+1.4)
    zones=[roof.difference(middle)]
    for sign in [-1,1]:
        zones.append(roof.intersection(Polygon([(0,-1.4),(sign*w,-w-1.4),(sign*w,w+1.4),(0,1.4)])))
        zones.append(roof.intersection(Polygon([(0,sign*1.4),(-w,sign*(w+1.4)),(w,sign*(w+1.4))])))
    require(abs(sum(z.area for z in zones)-roof.area)<1e-6,'Missing roof area')
    tris=[]
    for region in zones:
        for poly in getattr(region,'geoms',[region]):
            if poly.area<1e-8:
                continue
            poly=orient_polygons(poly)
            for tri in constrained_delaunay_triangles(poly).geoms:
                tris.extend(vertex(*p) for p in list(orient_polygons(tri).exterior.coords)[:3])
            coords=list(poly.exterior.coords)
            for p,q in zip(coords,coords[1:]):
                if roof.boundary.distance(Point((p[0]+q[0])/2,(p[1]+q[1])/2))>1e-7:
                    continue
                a,b,c,d=vertex(*p,5.7),vertex(*q,5.7),vertex(*q),vertex(*p)
                tris.extend([a,b,c,a,c,d])
    return tris


def prepare(full,forest,station,out):
    require(not out.resolve().is_relative_to(ROOT),'Private output only')
    out.mkdir(exist_ok=True,parents=True)
    design=json.loads((DESIGN/'design.json').read_bytes())
    raw=forest.read_bytes()
    require(digest(raw)==json.loads((TREES/'summary.json').read_bytes())['payload'],'Survey drift')
    surveys=json.loads(raw)['areas']
    notes=json.loads((TREES/'notes.json').read_bytes())
    dates=sorted(set(design['dates']+sum([s['extra'] for s in design['areas'].values()],[])))
    station_data=weather(station,dates)
    data=dict(public=False,accepted=False,station=station_data,areas={})
    audit=dict(public=False,accepted=False,station=station_data,source=NOAA,areas={})
    for slug,spec in design['areas'].items():
        raw=(full/'review'/slug/'scene.json').read_bytes()
        sc=json.loads(raw)
        require(sc['public'] is False and sc['registration_accepted'] is False and sc['slug']==slug,'Scene contract')
        config=anchors(sc,spec)
        trees,omit=population(sc,surveys[slug]['sets']['2015'],notes[slug]['conflicts'])
        ref=dict(**config,scene=digest(raw),trees=len(trees),excluded=omit,sources={})
        def asset(path,sha,mime):
            src=(full/path).resolve()
            require(src.is_relative_to(full.resolve()),'External path')
            payload=src.read_bytes()
            require(digest(payload)==sha,'Asset changed')
            ref['sources'][path]=sha
            return 'data:'+mime+';base64,'+base64.b64encode(payload).decode()
        for row in sc['records']:
            if 'mesh' in row:
                row['mesh']=asset(row['mesh'],row['mesh_sha256'],'model/gltf-binary')
                for s in row.get('studies',[]):
                    s['path']=asset(s['path'],s['sha256'],'model/gltf-binary')
        if slug=='union_square':
            subject,=[r for r in sc['records'] if r.get('bin')=='1016108']
            subject['hip']=pavilion(subject,config['anchor'])
            ref['roof_triangles']=len(subject['hip'])//3
        photos={}
        for y in ['1924','1951','1996','2024']:
            im=sc['images'][y]
            photos[y]=dict(path=asset(im['path'],im['sha256'],'image/webp'),sha256=im['sha256'])
        data['areas'][slug]=dict(**spec,**config,trees=trees,records=sc['records'],box=sc['box'],photos=photos)
        audit['areas'][slug]=ref
        print(slug,spec['code'],len(trees),omit,config['wgs84'])
    packet=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    audit['payload']=digest(packet)
    (out/'light.json').write_bytes(packet)
    (out/'observations.json').write_text(json.dumps(audit,indent=2)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('full','forest','station','out'):
        cli.add_argument(key,type=Path)
    prepare(**vars(cli.parse_args()))
