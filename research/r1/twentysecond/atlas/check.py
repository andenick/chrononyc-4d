"""Offline replay. Supply private scratch root. Prints JSON."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
here=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
for r in json.loads((here/'receipts.json').read_text()):
    p=scratch/r.get('cache','r1v-atlas')/r['key']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],r['key']
def read(key):
    return json.loads((scratch/'r1v-atlas'/key).read_text())
pack=scratch/'r1u/viewer/pack'
project=Transformer.from_crs(4326,32618,always_xy=True)
result={}
for slug,axes,window in [('union_square',['E 14 ST','BROADWAY','4 AVE'],[-125,-195,125,-43]),
                         ('astoria_33_31',['31 AVE','31 ST','33 ST'],[-190,-70,48,147])]:
    scene=json.loads((pack/'review'/slug/'scene.json').read_text())
    features=json.loads((here.parents[2]/'expansion'/(slug+'.json')).read_text())['features']
    lines=[unary_union([LineString(i['geom']) for i in features if i['kind']=='street'
                        and ' '.join(i['name'].split())==key]) for key in axes]
    a,b=[lines[0].intersection(l) for l in lines[1:]]
    def xy(row,prefix):
        coords=project.transform(float(row[prefix+'_longitude']),float(row[prefix+'_latitude']))
        return Point([coords[i]-scene['extent'][i]+scene['box'][i] for i in range(2)])
    def brief(p):
        return [round(p.x,2),round(p.y,2),round(a.distance(p),2),round(b.distance(p),2)]
    q=slug.startswith('astoria')
    ids=['3','4'] if q else ['602']
    master={r['station_id']:r for r in read('STATIONS')}
    pts={i:xy(r,'gtfs') for i,r in master.items() if r['complex_id'] in ids}
    out=result[slug]=dict(window=window,images={yr:hashlib.sha256((pack/scene['images'][yr]['path']).read_bytes()).hexdigest() for yr in ['1924','1947','1951','1996','2024']},
                          axes=axes,crossings=[brief(a),brief(b)],stations={i:[master[i]['stop_name'],master[i]['structure'],master[i]['gtfs_stop_id'],*brief(p)] for i,p in pts.items()})
    out['image_rectangles_px']={}
    for yr in out['images']:
        x,y,e,n=scene['box']
        l,bottom,right,top=window
        with Image.open(pack/scene['images'][yr]['path']) as image:
            w,h=image.size
            crop=[round((l-x)*w/(e-x)),round((n-top)*h/(n-y)),
                  round((right-x)*w/(e-x)),round((n-bottom)*h/(n-y))]
            out['image_rectangles_px'][yr]=crop
            if len(sys.argv)>2:
                thumb=image.crop(crop)
                thumb.thumbnail((500,475))
                thumb.convert('RGB').save(Path(sys.argv[2])/(slug+yr+'.jpg'),quality=89)
    if q:
        out['chord_m_from_33']=round(LineString([pts['3'],pts['4']]).distance(b),2)
    for k in ['ENTRANCES','ENTAREA']:
        rows=[r for r in read(k) if r['complex_id'] in ids or (not q and 'Union Sq' in r['stop_name'])]
        out[k]=[]
        for r in rows:
            i=r['station_id']
            fields=['complex_id','gtfs_stop_id','stop_name']
            out[k].append([i,*[r[f] for f in fields],*[brief(xy(r,'entrance'))],[f for f in fields if master[i][f]!=r[f]]])
mn,qn=result['union_square'],result['astoria_33_31']
assert len(mn['ENTAREA'])==12 and sum(bool(r[-1]) for r in mn['ENTAREA'])==6
assert any(r[3]=='34 St-Herald Sq' and r[4][2]>1500 for r in mn['ENTRANCES'])
assert len(qn['ENTRANCES'])==10 and min(r[4][3] for r in qn['ENTRANCES'])>320
assert 157 < qn['chord_m_from_33'] < 159
print(json.dumps(result,indent=2))
