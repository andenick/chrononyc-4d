"""Compare estimated station edges with separate public map layers. No alignment fit."""
from trace import *
from shapely.geometry import shape
import shapely as sh
from shapely.ops import unary_union
def transform(fn,obj):return sh.transform(obj,fn,interleaved=False)
from pyproj import Transformer
from shapely.affinity import translate
M=S.parent/'ChronoNYC-R1AC/QA/final-areas'
views=json.loads(check(M/'report.json',design['captures']))
print(views.keys())
docs={}
for k,m in json.loads((R/'receipts.json').read_text()).items():
 raw=check(D/k,m['sha256'])
 if m['status']==200 and k!='rules':docs[k]=json.loads(raw)
assert not docs['row'] and not docs['history'] and len(docs['padded'])==7
keys=['calendarnumber','block','lot','premiseaddressnumber','premiseaddressstreet','c2']
write('bsa',[{k:v.get(k,'')for k in keys}for v in docs['padded']+docs['early']])
trans=Transformer.from_crs(4326,32618,always_xy=True).transform
def local(x,y):
 uv=basis@np.array([x,y])
 return uv[0],uv[1]
def rotate(x,y):
 uv=basis@(np.array([x,y]).T-origin).T
 return uv[0],uv[1]
def loc(x,y):return rotate(*trans(x,y))
def features(name):
 return [(f['properties']['SOURCE_ID'],transform(loc,shape(f['geometry']))) for f in docs[name]['features']]
roads={str(yr):features('ROADBED_'+str(yr)+'_0' if yr!=2022 else 'Roadbed_2022_real')for yr in (2008,2012,2016,2022)}
curb=features('Curb_2022_real')
sw=features('Sidewalk_2022_real')
edges=features('Pavement_Edge_2022_real')
marks=list(csv.DictReader((R/'marks.csv').open()))
def section(s):return LineString([(-25,s),(25,s)])
rows=[]
for mark in marks:
 st=int(mark['station'])
 w,e=[float(mark[k]) if mark[k] else None for k in ('west','east')]
 row=dict(station=st,west=w,east=e,mid=(w+e)/2 if w and e else '')
 line=section(st)
 for yr,layer in roads.items():
  seg=[(sid,p.intersection(line))for sid,p in layer if p.intersects(Point(0,st))]
  if len(seg)!=1:print(st,yr,seg);continue
  key,p=seg[0]
  a,_,b,_=p.bounds
  row[yr+'_id']=key
  row[yr+'_W']=round(a,3)
  row[yr+'_E']=round(b,3)
  row[yr+'_mid']=round((a+b)/2,3)
  if yr=='2022':
   row['delta']=round((w+e-a-b)/2,3)if w and e else ''
 for tag,layer in [('curb',curb),('edge',edges),('walk',sw)]:
  hits=sorted((p.intersection(line).bounds[0],p.intersection(line).bounds[2],k)for k,p in layer if p.intersects(line))
  row[tag]='|'.join(f'{k}={a:.2f}..{b:.2f}'for a,b,k in hits)
 rows.append(row)
write('stations',rows)
for a,b in [(20,40),(45,100)]:
 print('group',a,b,np.round(np.quantile([v['delta']for v in rows if a<=v['station']<=b and v.get('delta')!=''],[0,.5,1]),3))
inner=Polygon([(float(m['west']),int(m['station']))for m in marks[:5]]+[(float(m['east']),int(m['station']))for m in marks[:5][::-1]])
polys={r['bin']:transform(local,Polygon(r['parts'][0][0]))for r in scene['records']if r.get('bin') and r['kind']=='building'}
modern=unary_union([p for k,p in roads['2022']])
sample=[]
for b in ['4008898','4008899','4008438','4009053']:
 p=polys[b];c=p.centroid
 inside=p.intersection(Polygon([(-40,20),(45,20),(45,40),(-40,40)]))
 for shift in [-2,-.5,0,.5,2]:
  band=translate(inner,xoff=shift)
  sample.append(dict(bin=b,shift=shift,east=round(c.x,3),south=round(c.y,3),area=round(inside.area,3),in_band=round(band.intersection(p).area,3),centroid_inside=band.contains(c)if 20<=c.y<=40 else '',modern_road=round(p.intersection(modern).area,3)))
write('challenge',sample)
assert views['index']==design['app']
for k,v in views['items'].items():
 if k.startswith('astoria'):
  check(M/k,v['sha256'])
  assert v['state']['selectedId']=='5zhs-2jue-212751-0'
  assert v['state']['selection']==('withheld' if k.endswith('-1924-1924.jpg') else 'visible')
assert len([v for v in rows if v['delta']!=''])==15
assert all(z['2022_W']==z['2008_W'] and z['2022_E']==z['2008_E'] for z in rows)
assert 13<polys['4008898'].centroid.x<14
assert all(z['modern_road']==0 for z in sample)
controls={'4008898':'4006230038','4008899':'4006230039','4008438':'4006140046','4009053':'4006250108'}
for key,bbl in controls.items():
 rec,=[r for r in scene['records'] if r.get('bin')==key and r['kind']=='building']
 assert len(rec['parts'])==len(rec['parts'][0])==1 and rec['bbl']==bbl
 assert polys[key].is_valid
assert len([k for k in views['items'] if k.startswith('astoria')])==5
assert [r['centroid_inside']for r in sample if r['bin']=='4008898']==[False,True,True,True,True]
assert not any(r['centroid_inside']for r in sample if r['bin']!='4008898')
