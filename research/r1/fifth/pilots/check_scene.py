"""Independent private inventory check using archived manifest, with no R1E staging imports."""
import argparse
import csv
import json
from pathlib import Path
from hashlib import sha256

from pyproj import Geod, Transformer
from shapely import transform, union_all
from shapely.geometry import shape, box, MultiLineString

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT/'data/processed/tier_green_pd_cc'
WEB = ROOT/'viewer/public'
GEOD = Geod(ellps='WGS84')


def read(path):
    return json.loads(path.read_bytes())


def ref_frame(slug):
    row = next(p for p in read(WEB/'data/pilots_manifest.json')['pilots'] if p['pilot_slug']==slug)
    ortho = row['orthos'][0]
    geo, local = ortho['bounds_wgs84'], ortho['enu_rect']
    project = Transformer.from_crs(4326,3857,always_xy=True).transform
    inverse = Transformer.from_crs(3857,4326,always_xy=True).transform
    x0,y0 = project(geo['west'],geo['south'])
    x1,y1 = project(geo['east'],geo['north'])
    a,b,c,d = [local[k+'_m'] for k in ('west','south','east','north')]
    sx,sy = (c-a)/(x1-x0), (d-b)/(y1-y0)
    def forward(lon,lat):
        x,y = project(lon,lat)
        return a+sx*(x-x0),b+sy*(y-y0)
    def backward(x,y):
        return inverse(x0+(x-a)/sx,y0+(y-b)/sy)
    return forward, backward


def check(root):
    result = {}
    frozen = read(HERE/'scene.json')
    table = list(csv.DictReader((HERE/'reconciliation.csv').open()))
    assert len(table)==794 and len({r['uid']for r in table})==794
    held = {r['uid']for r in table if r['action']=='hold'}
    assert len(held)==10
    for area,count,show,feature in [('charlotte_st',414,38,'2010525'),('eastern_pkwy',101,85,'3024467')]:
        scene = read(root/'review'/area/'scene.json')
        assert not scene['registration_accepted'] and not scene['public']
        inv = scene['inventory']
        assert not inv['accepted']
        items = {x['id']:x for x in inv['other']}
        primary = {x['id']:x for x in scene['records']}
        assert len(primary)==len(scene['records']) and set(primary)==set(frozen[area]['records'])
        for uid,r in primary.items():
            actual = [r.get(k) for k in ('bin','bbl','start','stop')]
            actual.append(sha256(json.dumps(r['parts'],separators=(',',':')).encode()).hexdigest())
            assert actual==frozen[area]['records'][uid],uid
        assert len(items)==len(inv['other'])==count
        assert not set(items).intersection(primary.keys() | held)
        raw=read(RAW/(area+'_buildings.geojson'))['features']
        expected = {r['uid']:r for r in table if r['served']=='no' and r['area']==area}
        assert expected.keys()==items.keys()
        forward, backward = ref_frame(area)
        frame=box(*frozen[area]['box'])
        assert scene['box']==frozen[area]['box']
        mapped = {f['properties']['building_uid']:transform(shape(f['geometry']),forward,interleaved=False) for f in raw}
        delta=[]
        for uid,r in expected.items():
            item=items[uid]
            assert 'BIN '+r['bin']+' · BBL '+r['bbl']==item['source']
            assert item['name']==(r['address'] or uid)
            geom=mapped[uid]
            inside=frame.covers(geom)
            assert inside==(r['frame']=='inside')
            assert bool(item['paths'])==(r['action']=='outline_only')
            if not item['paths']:
                continue
            assert inside and not {'viewer_hold','historic_overlap','demolition_filing','mask1924'}.intersection(r['flags'].split('|'))
            lines=MultiLineString(item['paths'])
            assert all(line.is_closed for line in lines.geoms)
            assert abs(lines.length-geom.boundary.length)<.01
            err=geom.boundary.hausdorff_distance(lines)
            assert err<.00008,(uid,err)
            delta.append(err)
        assert len(delta)==show
        assert inv['featured'].endswith('_'+feature) and items[inv['featured']]['paths']
        if area=='charlotte_st':
            group=[mapped[f['properties']['building_uid']] for f in raw if f['properties']['block']=='2966']
            assert len(group)==47
            target=union_all(group).centroid
            widths=[700,160]
        else:
            target=transform(shape(read(RAW/'surveyed_heroes.json')['3347227']['geometry']),forward,interleaved=False).centroid
            widths=[700,180,85]
        assert [p['width'] for p in inv['plans']]==widths
        ground=[]
        for p in inv['plans']:
            assert not p['accepted'] and p['height_datum'] is None and abs(p['north'])<1e-7
            x,y=p['center']
            assert abs(x-target.x)+abs(y-target.y)<.00001
            half=p['span']/2
            width=GEOD.inv(*backward(x-half,y),*backward(x+half,y))[2]
            assert abs(width-p['width'])<.0001
            ground.append(round(width,4))
        result[area]=dict(primary=len(primary),missing=len(items),visible=len(delta),
                          withheld=len(items)-len(delta),max_boundary_m=round(max(delta),8),
                          plan_center=backward(target.x,target.y),widths_m=ground)
    annex=read(root/'review/separate_3029669/scene.json')
    assert [r['id'] for r in annex['records']]==['bldg_bk_b1183_3029669']
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    print(json.dumps(check(cli.parse_args().root),indent=2))
