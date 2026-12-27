"""R1AB municipal controls and independent locator, private scratch outputs only."""
from pathlib import Path
import csv,json,sys,hashlib,math
from shapely.geometry import Point,Polygon,box
from pyproj import Transformer
from PIL import Image,ImageDraw,ImageFont
S=Path(sys.argv[1])
D=S/'r1ab-queens'
R=Path(__file__).parent
packet=S/'r1aa/d/pack'
cfg=json.loads((R/'design.json').read_bytes())
def read(path,sha):
 raw=path.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==sha
 return raw
read(packet/'index.html',cfg['final'])
scene=json.loads(read(packet/'review/astoria_33_31/scene.json',cfg['before']['scene']))
docs={}
for k,v in json.loads((R/'public.json').read_bytes()).items():
 raw=read(D/k,v['sha256'])
 if v['status']==200:docs[k]=json.loads(raw)
assert len(docs['POSTQ'])==500 and docs['POSTQ'][-1]['order_completed_on_date'][:4]=='2001'
def write(k,rows):
 with (D/(k+'.csv')).open('w',newline='')as f:
  writer=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
  writer.writeheader()
  writer.writerows(rows)
x0,y0=[a-b for a,b in zip(scene['extent'],scene['box'])][:2]
wgs=Transformer.from_crs(4326,32618,always_xy=True).transform
state=Transformer.from_crs(2263,32618,always_xy=True).transform
def loc(a,b):
 return round(a-x0,4),round(b-y0,4)
buildings={r['bin']:Polygon(r['parts'][0][0])for r in scene['records']if r.get('bin') and r['kind']=='building'}
target=buildings['4008898']
points=[]
for name in ['POSTQ','BASINS','RAMP','DINER','CAFE']:
 for p in docs[name]:
  bn=p.get('bin','')
  if name=='POSTQ':
   if 'sign_x_coord'not in p or p['order_completed_on_date'][:4]>='2000':continue
   xy=loc(*state(p['sign_x_coord'],p['sign_y_coord']))
   if math.hypot(*xy)>35:continue
   date=p['order_completed_on_date'][:10]
   ref=p['order_number']
   desc=' '.join([p['on_street'],p['side_of_street'],p['sign_code'],p.get('distance_from_intersection','')])
  elif name in ('BASINS','RAMP'):
   xy=loc(*wgs(*p['the_geom']['coordinates']))
   date=p.get('geocyclora','')[:10]
   ref=p.get('unitid',p.get('rampid'))
   desc=(p.get('cornerid','')+' '+p.get('ramp_onstr','')).strip()
  else:
   if bn not in ('4008898','4009053'):continue
   xy=loc(*wgs(p['longitude'],p['latitude']))
   date=p.get('time_of_submission',p.get('inspection_date'))[:10]
   ref=p.get('camis',p.get('objectid'))
   desc=bn
  distance,best=min((p.distance(Point(xy)),b)for b,p in buildings.items())
  points.append(dict(dataset=name,id=ref,date=date,context=desc,x=xy[0],y=xy[1],to_4008898_m=round(target.distance(Point(xy)),3),nearest=best,minimum_m=round(distance,3)))
write('controls',points)
write('works',[{k:v.get(k,'')for k in ['permitnumber','permittypedesc','permitissuedate','issuedworkstartdate','issuedworkenddate','permithousenumber','onstreetname','fromstreetname','tostreetname','pavementshortdesc','sidewalkshortdesc']}for v in docs['PERMIT'] if 'RAMP'in v['permittypedesc']or v.get('permithousenumber')=='33-02'])
write('paving',[{k:v.get(k,'')for k in ['project_id','location_segment_id','location_on_street','location_from_street','location_to_street','location_actual_milling_start_date','location_actual_paving_end_date']}for v in docs['PROJECT']])
for b in ['4008898','4009053']:
 p=list(buildings[b].exterior.coords)
 print(b,math.dist(p[0],p[1]),math.dist(p[-2],p[-3]),math.dist(p[1],p[2]),math.dist(p[-3],p[-4]))
def position(key):
 a,=[p for p in points if p['id']==key]
 return a['x'],a['y']
for a,b in [('37801','37805'),('CB430618','37801'),('CB430618','37805')]:
 print(a,b,math.dist(position(a),position(b)))
assert len(docs['RAMP'])==8 and all(float(v['ramp_length'])<0 for v in docs['RAMP'])
assert len([v for v in docs['PROJECT'] if v['location_segment_id']=='0' and v['location_actual_paving_end_date'][:10]=='2024-08-09'])==1

navy='#122f45'; rust='#ab421d'; teal='#006663'; gold='#df942a'; muted='#455e70'; ivory='#f5f2e9'
img=Image.new('RGB',(1440,820),ivory)
pen=ImageDraw.Draw(img)
def txt(x,y,text,size=21,c=navy,bold=False,anchor='lt'):
 font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold'if bold else 'Regular')+'.ttf',size)
 box1=pen.textbbox((x,y),text,font=font,anchor=anchor)
 assert 0<box1[0] and box1[2]<1438 and box1[3]<820,(text,box1)
 pen.text((x,y),text,c,font=font,anchor=anchor)
txt(54,33,'ASTORIA    /    SOUTH CORNER      •      BIN 4008898',20,teal,True)
txt(52,75,'33-02 31 Avenue   /   Reading the curb',41,navy,True)
txt(54,142,'City records from different dates on a single modern plan. The symbols do not establish what survived.',22,muted)
pen.rectangle((52,200,705,687),fill='white')
def xy(x,y):return (376+x*6.35,355-y*6.35)
for b,p in buildings.items():
 g=p.intersection(box(-50, -51,51,24))
 if g.geom_type!='Polygon' or g.is_empty:continue
 pen.polygon([xy(*v)for v in g.exterior.coords], fill=teal if b=='4008898' else '#afc9c8' if b=='4009053'else '#dfe6e5',outline='white',width=2)
for p in points:
 x,y=xy(p['x'],p['y'])
 if p['dataset']=='RAMP':pen.ellipse((x-6,y-6,x+6,y+6),teal,'white',2)
 if p['id']=='S-244487':pen.rectangle((x-6,y-6,x+6,y+6),gold,navy,2)
 if p['id']=='5434':
  pen.line((x-8,y-8,x+8,y+8),rust,5)
  pen.line((x+8,y-8,x-8,y+8),rust,5)
for x,y,label,c in ((374,541,'33-02',teal),(534,265,'33-01',navy),(194,629,'5434',rust)):
 pen.rounded_rectangle((x-40,y-17,x+40,y+17),5,c)
 txt(x,y,label,19,'white',True,'mm')
pen.line((80,651,143.5,651),navy,4)
txt(80,617,'10 m',18)
txt(661,217,'N',17,navy,True)
pen.polygon([(667,239),(660,255),(674,255)],navy)
pen.line((667,249,667,282),navy,3)
txt(752,215,'1969    /    Parking sign',24,navy,True)
pen.rectangle((721,222,735,236),gold,navy,2)
txt(752,261,'Order S-244487 places a sign on the south side.',21)
txt(752,294,'Its point lies closer to 33-04 than to 33-02.',21)
txt(752,354,'2018    /    Eight ramp points',24,navy,True)
pen.ellipse((720,359,736,375),teal)
txt(752,398,'At corner 1039167, ramps 37801 and 37805',21)
txt(752,431,'are 3.25 m apart. Neither identifies a doorway.',21)
txt(752,492,'2020    /    A distant address pin',24,navy,True)
pen.line((720,499,736,515),rust,4)
pen.line((736,499,720,515),rust,4)
txt(752,536,'Application 5434 at 31-05 33 Street cites the',21)
txt(752,569,'corner BIN. Its pin is 19.7 m outside the footprint.',21)
txt(752,627,'Teal building   33-02    /    Dark label   33-01',20,teal,True)
txt(752,659,'Grid north    •    Locations approximate',19,muted)
pen.line((52,716,1384,716),'#b9c9c8',2)
txt(52,739,'NYC DOT   qt6m-xctn  /  ufzp-rrqu  /  pitm-atqc      •      NYC OTI   5zhs-2jue',19,muted)
txt(52,779,'ChronoNYC 4D     /     Original diagram     •     Private review only',18,muted)
img.save(D/'Corner.png',optimize=True)
a,b=[position(i)for i in ('S-244487','S-847596')]
print('1969 to 1989',round(math.dist(a,b),3))
assert position('S-979716')==b
signs=[p for p in points if p['id']=='C-826932']
rows=[]
for i in signs:
 xy=i['x'],i['y']
 m,key=min((math.dist(xy,position(v)),v)for v in ('CB430617','CB430618','CB430619'))
 rows.append(dict(order=i['id'],x=i['x'],y=i['y'],nearest_basin=key,gap=round(m,3)))
write('counter',rows)
assert sorted(v['nearest_basin']for v in rows)==['CB430617','CB430618','CB430619']
assert {a['event_id'] for a in docs['EVENT'] if '31 AVENUE between 30 STREET and 33 STREET,  33 STREET between 31 AVENUE and 30 AVENUE' in a['event_location']}=={'209090','279227'}
for p in points:
 if p['id']=='5434':
  assert p['to_4008898_m']>19 and p['nearest']=='4008896'
# Follow-up after observing that the two orders used different zero lines.
pairs=[]
for order in ['S-244487','S-847596']:
 items=[i for i in docs['POSTQ']if i['order_number']==order]
 base=min(float(i['distance_from_intersection']) for i in items if i['sign_code']=='BL')
 for v in sorted((v for v in items if v['sign_code']=='R7-85'),key=lambda v:float(v['distance_from_intersection'])):
  x,y=loc(*state(v['sign_x_coord'],v['sign_y_coord']))
  z=float(v['distance_from_intersection'])
  pairs.append(dict(order=order,offset=z,building_line=base,relative=z-base,x=x,y=y))
write('chainage',pairs)
assert [a['relative']for a in pairs]==[30,195,30,195]
for i in [0,1]:
 u,v=pairs[i],pairs[i+2]
 print('repeated position',u['relative'],math.hypot(u['x']-v['x'],u['y']-v['y']))
