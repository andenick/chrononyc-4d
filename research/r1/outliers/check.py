"""Offline R1 cross-check. Only fix the acquisition envelope, never the interpretation."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

from pyproj import Transformer
from shapely.geometry import Point, Polygon, box, shape
from shapely import transform
from difflib import SequenceMatcher

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PUB=ROOT/'viewer/public'
DATA=ROOT/'data/processed/tier_green_pd_cc'
project=Transformer.from_crs(4326,32618,always_xy=True)
inverse=Transformer.from_crs(32618,4326,always_xy=True)

def read(path):
    return json.loads(path.read_bytes())

def csv_file(name,rows):
    with (HERE/name).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def current(slug):
    if slug in ('charlotte_st','eastern_pkwy'):
        b=read(PUB/'maps'/slug/'maps_manifest.json')['bounds_wgs84']
        fields=read(PUB/'data'/f'{slug}_buildings.geojson')['features']
        return (box(b['west'],b['south'],b['east'],b['north']),
                {i['properties']['building_uid']:shape(i['geometry']) for i in fields})
    d=read(ROOT/'research/expansion'/f'{slug}.json')
    east,north=project.transform(*d['center'])
    def ll(pt):
        return inverse.transform(east+pt[0],north+pt[1])
    records={}
    for i in d['features']:
        if i['kind'] in ('historic','building'):
            records[i['id']]=Polygon([ll(p) for p in i['geom'][0]])
        if i['kind']=='monument':
            records[i['id']]=Point(ll(i['geom']))
    return box(*d['bounds']),records

def envelope(bounds,geoms):
    w,s,e,n=bounds.bounds
    for g in geoms:
        a,b,c,d=g.bounds
        w,s,e,n=min(w,a),min(s,b),max(e,c),max(n,d)
    # 0.00020 degrees longitude and 0.00015 latitude exceed 16 m throughout these areas.
    extent=[round(w-.00020,7),round(s-.00015,7),round(e+.00020,7),round(n+.00015,7)]
    assert all(box(*extent).covers(g) for g in geoms)
    w,s,e,n=extent
    tile_x=lambda lon: math.floor((lon+180)*2**18/360)
    tile_y=lambda lat: math.floor((1-math.asinh(math.tan(math.radians(lat)))/math.pi)*2**17)
    x0,x1,y0,y1=tile_x(w),tile_x(e),tile_y(n),tile_y(s)
    return dict(count=len(geoms),wsen=extent,xyz18_inclusive=[x0,y0,x1,y1],tiles=(x1-x0+1)*(y1-y0+1))

def norm(label):
    abbreviations={'STREET':'ST','AVENUE':'AVE','PARKWAY':'PKWY','PLACE':'PL','BOULEVARD':'BLVD'}
    return ' '.join(abbreviations.get(t,t) for t in label.upper().split())

def main():
    receipt=read(HERE/'nyc.json')
    if len(sys.argv)>1:
        p=Path(sys.argv[1])
        assert hashlib.sha256(p.read_bytes()).hexdigest()==receipt['extents_sha256']
        rows=list(csv.DictReader(p.open()))
        assert len(rows)==1391
        csv_file('exceptions.csv',[r for r in rows if r['extent']!='inside'])
    rows=list(csv.DictReader((HERE/'exceptions.csv').open()))
    assert Counter(i['extent'] for i in rows)=={'edge':161,'outside':31}
    data={k:v['rows'] for k,v in receipt['sources'].items()}
    buildings={i['bin']:i for i in data['5zhs-2jue']}
    pluto={i['bbl'].split('.')[0]:i for i in data['64uk-42ks']}
    points=defaultdict(list)
    point_shapes=defaultdict(list)
    for i in data['uf93-f8nk']:
        point_shapes[i['bin']].append(transform(shape(i['the_geom']),project.transform,interleaved=False))
        points[i['bin']].append(' '.join(i[k] for k in ('house_number','street_name','post_type')))
    assert len(buildings)==39 and len(pluto)==36
    requests,decisions={},[]
    for slug in ('charlotte_st','eastern_pkwy','union_square','astoria_33_31'):
        original,features=current(slug)
        kept={k:g for k,g in features.items() if k!='bldg_bk_b1183_3029669'}
        requests[slug]=envelope(original,list(kept.values()))
        for row in rows:
            if row['area']!=slug:
                continue
            key=row['id']
            assert key in features
            if row['kind']!='pilot':
                continue
            b=row['bin']
            i=buildings[b]
            assert features[key].equals_exact(shape(i['the_geom']),0)
            lot=i['mappluto_bbl']
            p=pluto[lot]
            assert key.split('_')[2]=='b'+p['block']
            labels=points[b]
            site=transform(features[key],project.transform,interleaved=False)
            gap=min((site.distance(p) for p in point_shapes[b]),default=None)
            score=max((SequenceMatcher(None,norm(p['address']),l).ratio() for l in labels),default=None)
            status='no_point' if not labels else 'agrees' if norm(p['address']) in labels else 'review'
            decisions.append(dict(uid=key,bin=b,doitt_id=i['doitt_id'],base_bbl=i['base_bbl'],bbl=lot,
                                  block=p['block'],extent=row['extent'],pluto=p['address'],addresspoints=' | '.join(sorted(labels)),
                                  nearest_point_to_polygon_m=None if gap is None else round(gap,2),
                                  best_same_bin_string_ratio=None if score is None else round(score,3),
                                  label_check=status,bldgclass=p['bldgclass'],building_year=i.get('construction_year'),
                                  pluto_year=p['yearbuilt'],recommendation='separate_site' if b=='3029669' else 'expand_image_only'))
        if slug=='eastern_pkwy':
            q=features['bldg_bk_b1183_3029669']
            requests['separate_3029669']=envelope(q,[q])
            requests['bk_before']=envelope(original,list(features.values()))
    assert len(decisions)==39
    csv_file('identity.csv',decisions)
    (HERE/'coverage.json').write_text(json.dumps(requests,indent=2)+'\n')
    print(Counter(i['label_check'] for i in decisions),requests)

if __name__=='__main__':
    main()
