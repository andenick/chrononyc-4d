"""No translation or fit. All challenge coordinates use the earlier street axes."""
from trace import *
from pyproj import Transformer
sys.path.insert(0,str(A/'thirteenth/atlas'))
from profiles import points
for k,m in json.loads((R/'receipts.json').read_bytes()).items():
 if m.get('sha256'):read(D/k,m['sha256'])
for k in ('areas-c','clocks-c','standalone'):
 attr=json.loads(read(Q/k/'report.json',design[k]))
 assert not attr['errors']
 if k!='standalone':assert attr['index']==design['app']
 rows=attr.get('items',attr.get('frames'))
 for name,f in rows.items():
  if 'astoria_33_31' in name:read(Q/k/name,f['sha256'])
read(S/'r1d-mn/cp417.pdf','f2df92366ddc25f5910a2a6b070c44a29177da98b68f767f9b7531ea084c3c0e')
load=lambda k:json.loads((D/k).read_bytes())
project=Transformer.from_crs(4326,32618,always_xy=True).transform
def uv(x,y):
 a,b=project(x,y);return plan(a-o[0],b-o[1])
def geom(f):return sh.transform(shape(f['the_geom']),uv,interleaved=False)
def roundn(k):return round(float(k),3)
control=[]
for g in load('ngs2'):
 x,y=project(float(g['lon']),float(g['lat']))
 control.append(dict(pid=g['pid'],name=g['name'],datum=g['posDatum'],source=g['posSource'],east=roundn(x-o[0]),north=roundn(y-o[1]),radius=roundn(np.hypot(x-o[0],y-o[1])),last=g['lastRecovered'],condition=g['condition']))
write('control',sorted(control,key=lambda r:r['radius']))
lots={f['bbl']:geom(f)for f in load('lot')}
roads={f['properties']['SOURCE_ID']:sh.transform(shape(f['geometry']),uv,interleaved=False)for k in ['north','east']for f in load(k)['features']}
print('road ids',list(roads))
records={r['bin']:r for r in scene['records']if r.get('bin') and r['kind']=='building'}
bins=('4008898','4008899','4009053','4008438')
polys={b:sh.transform(Polygon(records[b]['parts'][0][0]),plan,interleaved=False)for b in bins}
test=[]
for mark in csv.DictReader((R/'marks.csv').open()):
 t=int(mark['station'])
 north=mark['axis']=='N'
 line=LineString([(-22,t),(22,t)] if north else [(t,-22),(t,22)])
 cand=[(k,p.intersection(line))for k,p in roads.items() if p.intersects(line.centroid)]
 if len(cand)!=1:print('no unique road',t,len(cand));continue
 k,l=cand[0]
 w,e=l.bounds[0 if north else 1::2];mid=(w+e)/2
 row={**mark,'road_source':k,'road_min':roundn(w),'road_max':roundn(e),'center':roundn(mid)}
 for tag in ['inner','rim']:
  a,b=[mark[tag+'_'+i]for i in 'ab']
  row[tag+'_delta']=roundn((int(a)+int(b))/2-mid)if a and b else ''
 test.append(row)
write('streets',test)
for zone in ('N','E'):
 for tag in ['inner','rim']:
  vals=[x[tag+'_delta']for x in test if x['axis']==zone and x[tag+'_delta']!='']
  print(zone,tag,len(vals),np.percentile(vals,[0,50,100])if vals else None)
nodes=json.loads((A/'thirteenth/atlas/nodes.json').read_bytes())
measures=[]
ft=1200/3937
for b in bins:
 r=records[b]
 p=polys[b]; bb=r['bbl']; lot=lots[bb]
 g,=[f for f in load('grade')if float(f['bin'])==int(b)]
 assert g['bbl']==bb
 row=dict(bin=b,bbl=bb,addr=g['address'],east=roundn(p.centroid.x),south=roundn(p.centroid.y),building=roundn(p.area),lot_area=roundn(lot.area),outside_lot=roundn(p.difference(lot).area),grade_ft=g['z_grade'],floor_ft=g['z_floor'],rise_m=roundn((float(g['z_floor'])-float(g['z_grade']))*ft),subgrade=g['subgrade'])
 measures.append(row)
clouds=[]
for site in ('4920','9306'):
 x,y,z,c,ret,_=points([i for i in nodes if i['id'].startswith('L'+site+'_')],S,'astoria_33_31',o)
 e,s=plan(x[c==2],y[c==2]);z=z[c==2]
 for b,p in polys.items():
  adj=sh.contains_xy(p.buffer(2).difference(p),e,s)
  r=measures[bins.index(b)]
  vals=[roundn(k) for k in np.percentile(z[adj],[5,50,95])]if adj.sum() else [None]*3
  clouds.append(dict(site=site,bin=b,n=adj.sum(),z05=vals[0],z50=vals[1],z95=vals[2],z05_minus_grade=roundn(vals[0]-float(r['grade_ft'])*ft)if vals[0]is not None else None))
 for label,u,v in [('33st',0,0),('34st',79.32,0)]:
  keep=(e-u)**2+(s-v)**2<4**2
  vals=[roundn(k)for k in np.percentile(z[keep],[5,50,95])]if keep.sum()else[None]*3
  clouds.append(dict(site=site,bin=label,n=keep.sum(),z05=vals[0],z50=vals[1],z95=vals[2],z05_minus_grade=''))
write('footprints',measures)
write('laser',clouds)
faces=[]
for f in load('faces'):
 bb=f['bbl']
 if bb[:7] in ['4006230','4006250']or bb=='4006140046':
  g=geom(f)
  if g.distance(Point(0,0))>86:continue
  faces.append(dict(bbl=bb,face=f.get('block_face_flag',''),source=f.get('source',''),error=f.get('lot_face_length_error',''),nominal_ft=f.get('lot_face_length',''),index_distance=f.get('distance',''),line_ft=roundn(g.length/ft),x=roundn(g.centroid.x),y=roundn(g.centroid.y),xspan=roundn(g.bounds[2]-g.bounds[0]),yspan=roundn(g.bounds[3]-g.bounds[1])))
write('faces',sorted(faces,key=lambda f:(f['bbl'],f['x'])))
summary=[]
for block in ('4006230','4006250'):
 a=sorted([f for f in faces if f['bbl'].startswith(block)and f['face']=='1'and f['xspan']>1 and abs(f['y'])<15],key=lambda f:f['x'])
 total=sum(float(f['nominal_ft']) for f in a)
 digital=sum(f['line_ft']for f in a)
 nominal=194.66 if block=='4006230'else 195.24
 assert all(r['error']=='0'for r in a)
 summary.append(dict(row=block,lots='|'.join(str(int(r['bbl'][6:]))for r in a),cp417=nominal,cogis_ft=roundn(total),geometry_ft=roundn(digital),geometric_minus_nominal_ft=roundn(digital-nominal),line_min_x=min(p['x']-p['xspan']/2 for p in a),line_max_x=max(p['x']+p['xspan']/2 for p in a)))
write('fronts',summary)
assert len(control)==11 and min(q['radius']for q in control)>750
assert all(x['road_source']==(10350004002 if x['axis']=='N' else 10350002502)for x in test)
assert len(test)==27 and len(faces)>40
assert all(abs(x['cp417']-x['cogis_ft'])<.025 and abs(x['geometric_minus_nominal_ft'])>2 for x in summary)
# Four-metre radius can include gutter points, test a different radius and an explicit wrong axis.
counter=[]
for site in ['4920','9306']:
 x,y,z,c,ret,_=points([i for i in nodes if i['id'].startswith('L'+site+'_')],S,'astoria_33_31',o)
 e,s=plan(x[c==2],y[c==2]);z=z[c==2]
 for radius in [3,4,5]:
  for label,u,v in [('modern',0,0),('band',10,-4.5)]:
   m1=z[(e-u)**2+(s-v)**2<radius**2]
   m2=z[(e-79.32-u)**2+(s-v)**2<radius**2]
   delta=roundn(np.median(m2)-np.median(m1))if min(len(m1),len(m2))>=10 else ''
   counter.append(dict(site=site,r=radius,axis=label,n33=len(m1),n34=len(m2),rise_m=delta,cp417_m=roundn(2*ft)))
write('rise',counter)
trow=read(S/'r1s-atlas/TROW2txt','ab43633f582aba8e818ed53d7a51775329956843519c15cc433896abb224d09f')
assert trow.count(b'Rapelje  av')>=2
# Candidate B and C were seen before this pass. Verify the C graphic is still centered.
frame=np.array(Image.open(Q/'standalone/320-astoria_33_31-enlarge.jpg').convert('L'))
for x,y in [(161,349),(237,304)]:
 iy,ix=np.where(frame[y-9:y+10,x-9:x+10]<100)
 assert len(ix)>30 and max(abs(ix.mean()-9),abs(iy.mean()-9))<1
