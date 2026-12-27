"""Read private source packets and regenerate numeric evidence; does no fetching."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import laspy
import numpy as np
from pyproj import Transformer
from shapely.geometry import shape
from shapely import Polygon, contains_xy, Point, transform

import mesh_check
from profile import axes, bands, models

D = Path(__file__).resolve().parent
CACHE, FOREST, OUT = map(Path,sys.argv[1:4])
mesh = mesh_check.load(Path(sys.argv[4])) if len(sys.argv)>4 else None
mesh_rows = []
OUT.mkdir(exist_ok=True)
receipts = {r['key']:r for r in json.loads((D/'receipts.json').read_text())}
project = Transformer.from_crs(4326,6347,always_xy=True).transform
squares = {'MN':(585287,4509992,44), 'QN':(591004,4513066,47)}


def file(key):
    path = (FOREST if key.startswith('TP') else CACHE)/key
    if hashlib.sha256(path.read_bytes()).hexdigest()!=receipts[key]['sha256']:
        raise ValueError(key)
    return path


def source(key):
    return json.loads(file(key).read_text())


def table(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='') as s:
        w = csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read(layer):
    data = []
    info = source('EPT'+layer)
    assert info['srs']['horizontal']=='6347' and info['srs']['vertical']=='5703'
    for k,r in receipts.items():
        if not k.startswith('L'+layer+'_'):
            continue
        las = laspy.read(file(k))
        assert len(las.points)==r['count']
        a = np.column_stack((las.x,las.y,las.z,las.gps_time,las.classification,las.return_number,
                             las.number_of_returns,las.withheld,las.point_source_id))
        for area,(x,y,radius) in squares.items():
            sub = a[(abs(a[:,0]-x)<radius)&(abs(a[:,1]-y)<radius)&(a[:,2]>=-3)&(a[:,2]<=70)&(a[:,7]==0)]
            data.append(sub)
    return np.concatenate(data)


def inside(q,polygon):
    return contains_xy(polygon,q[:,0],q[:,1])


def rnd(value):
    return round(float(value),4)


def validate_strip(q,center,ground):
    uv = axes(q[:,:2],center)
    for band,take in bands(uv).items():
        for name,h in models(uv).items():
            e = h[take] - (q[take,2] - ground)
            checks.append(dict(band=band,model=name,n=len(e),median_abs=rnd(np.median(abs(e))),
                               mean_abs=rnd(abs(e).mean()),p90_abs=rnd(np.percentile(abs(e),90)),
                               signed_mean=rnd(e.mean()),accepted=False))


def canopy(area,center,layer,ground,first,structures):
    tp = {r['globalid']:r for r in source('TP'+area)}
    sites = {r['globalid']:r for r in source('SC'+area)}
    observations = {}
    for r in source('INS'+area):
        k = r.get('treepointglobalid')
        if k in tp and r.get('inspectionstatus')=='Closed' and r.get('inspectiondate','') > observations.get(k,{}).get('inspectiondate',''):
            observations[k] = r
    for k,t in sorted(tp.items()):
        s = sites.get(t.get('plantingspaceglobalid'))
        if not s or t.get('tpstructure')!='Full':
            continue
        xy = np.array(project(*t['location']['coordinates']))
        if np.linalg.norm(xy - squares[area][:2])>33:
            continue
        local = xy - center
        d = min(b.distance(Point(local)) for b in structures)
        g = ground[np.linalg.norm(ground[:,:2]-local,axis=1)<8]
        q = first[np.linalg.norm(first[:,:2]-local,axis=1)<2]
        if not len(q) or not len(g):
            continue
        high = q[q[:,2]>np.median(g[:,2])+3]
        i = observations.get(k,{})
        trees.append(dict(area=area,layer=layer,tp=t['objectid'],site=s['pssite'],space=s['objectid'],
                          east=rnd(local[0]),north=rnd(local[1]),nearest_building=rnd(d),
                          species=t.get('genusspecies'),planted=t.get('planteddate','')[:10],
                          inspection=i.get('objectid'),date=i.get('inspectiondate','')[:10],
                          state=i.get('inspectiontpcondition'),structure=i.get('inspectiontpstructure'),
                          ground_n=len(g),ground_z=rnd(np.median(g[:,2])),first_n=len(q),high_n=len(high),
                          multiple=int((high[:,6]>1).sum()),h90=rnd(np.percentile(q[:,2],90)-np.median(g[:,2])),
                          accepted=False))


checks, trees, roofs, profiles, places = [], [], [], [], []
for layer in ('4920','9306'):
    points = read(layer)
    for area,slug in [('MN','union_square'),('QN','astoria_33_31')]:
        scene = json.loads((D.parents[2]/'expansion'/(slug+'.json')).read_text())
        center = np.array(project(*scene['center']))
        p = points[abs(points[:,0]-squares[area][0])<squares[area][2]].copy()
        p[:,:2] -= center
        g = p[p[:,4]==2]
        first = p[(p[:,4]==1)&(p[:,5]==1)]
        structures = []
        for f in scene['features']:
            if f['kind']!='building':
                continue
            b = Polygon(f['geom'][0],f['geom'][1:])
            structures.append(b)
            if f.get('bin') not in ('1016108','4008898','4009053'):
                continue
            c = np.array(b.centroid.coords[0])
            grd = g[inside(g,b.buffer(6)) & ~inside(g,b)]
            base = np.median(grd[:,2])
            q = first[inside(first,b.buffer(-1.5))]
            z = np.percentile(q[:,2],[10,50,90])
            roofs.append(dict(layer=layer,bin=f['bin'],bbl=f['bbl'],local_e=rnd(c[0]),local_n=rnd(c[1]),
                              ground_n=len(grd),ground_z=rnd(base),roof_n=len(q),z10=rnd(z[0]),
                              z50=rnd(z[1]),z90=rnd(z[2]),median_height=rnd(z[1]-base),
                              lines='|'.join(str(int(k)) for k in np.unique(q[:,8])),accepted=False))
            if area=='MN':
                if layer=='4920':
                    test = p[(p[:,4]==17)&(p[:,5]==1)&(p[:,8]!=38)&inside(p,b.buffer(-.6))]
                    assert set(test[:,8])=={39}
                    validate_strip(test,c,base)
                    park = next(r for r in source('PS') if r['bin']==f['bin'])
                    other = transform(shape(park['multipolygon']),project,interleaved=False)
                    print('Parks centroid gap',other.centroid.distance(Point(c+center)))
                if mesh is not None:
                    sample = (p[(p[:,4]==17)&(p[:,5]==1)&(p[:,8]==39)]
                              if layer=='4920' else first)
                    mesh_rows.extend(mesh_check.compare(sample,c,b,base,mesh,layer))
                t = first[inside(first,b.buffer(-.6))]
                u,v = axes(t[:,:2],c).T
                for x in range(-14,15,2):
                    for y in range(-4,5,2):
                        seg = t[(u>=x-1)&(u<x+1)&(v>=y-1)&(v<y+1)]
                        profiles.append(dict(layer=layer,x=x,y=y,n=len(seg),
                                             h50=rnd(np.median(seg[:,2])-base) if len(seg) else ''))
            elif layer=='4920':
                for key in ('DA','DR'):
                    for r in source(key):
                        if r['bin']!=f['bin']:
                            continue
                        lonlat = r['location']['coordinates'] if key=='DR' else (float(r['longitude']),float(r['latitude']))
                        xy = np.array(project(*lonlat))-center
                        places.append(dict(bin=f['bin'],bbl=f['bbl'],source=key,
                                           record=r.get('objectid',r.get('license_type')),
                                           date=r.get('time_of_submission',r.get('license_issue_date'))[:10],
                                           e=rnd(xy[0]),n=rnd(xy[1]),outside_m=rnd(b.distance(Point(xy)))))
        canopy(area,center,layer,g,first,structures)
for name,rows in [('roofs',roofs),('profile',profiles),('holdout',checks),('tree_checks',trees),('dining',places)]:
    table(name,rows)

if mesh_rows:
    table('mesh',mesh_rows)
