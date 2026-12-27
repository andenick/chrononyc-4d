"""Measure sign offsets and street image checks. Read only pinned caches. Output to scratch."""
import csv,json,hashlib,sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point
from PIL import Image,ImageDraw,ImageFont
from pyproj import Transformer
S=Path(sys.argv[1])
D=S/'r1ac-queens'
R=Path(__file__).parent
base=R.parents[1]
AB=base/'twentyeighth/queens'
pack=S/'r1ab/b/pack'
def pinned(p,h):
 raw=p.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==h,p
 return raw
def write(key,rows):
 with (D/(key+'.csv')).open('w',newline='')as f:
  w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
  w.writeheader()
  w.writerows(rows)
cfg=json.loads((R/'design.json').read_bytes())
pinned(pack/'index.html',cfg['app'])
scene=json.loads(pinned(pack/'review/astoria_33_31/scene.json',cfg['scene']))
for meta in scene['images'].values():
 pinned(pack/meta['path'],meta['sha256'])
for name,v in json.loads((AB/'views.json').read_bytes()).items():
 pinned(S/'r1ab-queens'/name,v['sha256'])
docs={k:json.loads(pinned(D/k,v['sha256']))for k,v in json.loads((R/'receipts.json').read_bytes()).items()}
masters={p['document_id']:p for p in docs['master0']+docs['legacy']}
register=[]
for row in docs['legal']:
 doc=masters[row['document_id']]
 register.append(dict(lot=row['lot'],id=row['document_id'],kind=doc['doc_type'],dated=doc.get('document_date','')[:10],recorded=doc['recorded_datetime'][:10],number=row.get('street_number',''),street=row.get('street_name','')))
assert len(register)==32 and not any(i.get('street_number')for i in docs['older'])
write('index',sorted(register,key=lambda a:(a['lot'],a['recorded'],a['id'])))
write('legal_scope',[{k:i.get(k,'')for k in ['document_id','borough','block','lot','street_number','street_name','partial_lot','property_type','easement']}for i in docs['scope']])

origin=np.subtract(scene['extent'][:2],scene['box'][:2])
posts=json.loads(pinned(S/'r1ab-queens/POSTQ',json.loads((AB/'public.json').read_bytes())['POSTQ']['sha256']))
polys={r['bin']:Polygon(r['parts'][0][0])for r in scene['records'] if r.get('bin')and r['kind']=='building'}
state=Transformer.from_crs(2263,32618,always_xy=True).transform
signrows=[]
step=np.arange(0,360,1)*np.pi/180
offsets=np.c_[np.cos(step),np.sin(step)]
for order,one,two in [('S-244487','4008898','4008899'),('S-847596','4008898','4008899'),('S-244486','4009053','4009006'),('S-847576','4009053','4009006'),('S-979742','4009053','4009006')]:
 rows=[v for v in posts if v['order_number']==order]
 first=min(float(r['distance_from_intersection'])for r in rows if r['sign_code']=='BL')
 a,b=sorted([v for v in rows if 'sign_x_coord'in v],key=lambda r:float(r['distance_from_intersection']))
 p,q=[np.array(state(v['sign_x_coord'],v['sign_y_coord']))-origin for v in [a,b]]
 d=np.linalg.norm(p-q)
 axis=(q-p)/d
 distance=[float(v['distance_from_intersection'])for v in [a,b]]
 pos,along=(p,distance[0]) if one=='4008898' else (q,distance[1])
 projected=[(pt-pos)@axis for pt in np.asarray(polys[one].exterior.coords)]
 delta=lambda t:polys[one].distance(Point(t))-polys[two].distance(Point(t))
 change=np.array([delta(pos+o)for o in offsets])
 signrows.append(dict(order=order,corner=one,neighbor=two,bl=first,near_offset=along,relative=along-first,x=round(pos[0],3),y=round(pos[1],3),span_m=round(d,3),offset_span_ft=distance[1]-distance[0],corner_distance=round(polys[one].distance(Point(pos)),3),neighbor_distance=round(polys[two].distance(Point(pos)),3),corner_wins_360=int((change<0).sum()),projected_low=round(min(projected)+.3048*(along-first),3),projected_high=round(max(projected)+.3048*(along-first),3)))
write('offsets',signrows)
epochs=json.loads((base/'second/epochs/epochs.json').read_bytes())['sites']['astoria_33_31']
assert epochs['zoom']==18 and epochs['size']==256
px,py=np.meshgrid(*[np.arange(256)+.5+c for c in epochs['origin']])
lon=px/2**26*360-180
lat=np.rad2deg(np.arctan(np.sinh(np.pi*(1-2*py/2**26))))
x,y=Transformer.from_crs(4326,32618,always_xy=True).transform(lon,lat)
xy=np.stack([x-origin[0],y-origin[1]],axis=-1)
plan=json.loads((base/'thirteenth/atlas/plan.json').read_bytes())
masks={}
for row in plan['segments']:
 arm={'9130':'E','9131':'W','190748':'N','24511':'S'}[row['id']]
 v=np.asarray(min((p for p in row['line'] if any(p)),key=np.linalg.norm))
 v=v/np.linalg.norm(v)
 t=xy@v
 u=xy@np.array([-v[1],v[0]])
 for half in [.75,1.5,2.5]:
  masks[arm,half]=(t>=12)&(t<=28)&(np.abs(u)<=half)
images={}
for yr,ref in epochs['layers'].items():
 p=S/'r1b/epochs/astoria_33_31'/(yr+'.png')
 pinned(p,ref['sha256'])
 images[int(yr)]=Image.open(p).convert('RGB')
sheet=Image.new('RGB',(4*256,4*280),'white')
pen=ImageDraw.Draw(sheet)
for i,year in enumerate(sorted(images)):
 left=i%4*256;top=i//4*280
 sheet.paste(images[year],(left,top+19))
 pen.text((left+2,top+2),str(year),fill='black')
sheet.save(D/'inspect.jpg',quality=95)
measure=[]
for before,after,target in [(2008,2010,'EW'),(2012,2014,'S'),(2016,2020,'N')]:
 for half in [.75,1.5,2.5]:
  def signal(yr,k):return np.median(np.asarray(images[yr])[masks[k,half]].mean(axis=1))
  diff={k:signal(after,k)-signal(before,k)for k in 'EWNS'}
  control=np.median([v for k,v in diff.items()if k not in target])
  for k in 'EWNS':
   measure.append(dict(before=before,after=after,half=half,arm=k,n=masks[k,half].sum(),median_before=round(signal(before,k),2),median_after=round(signal(after,k),2),delta=round(diff[k],2),control=round(control,2),relative=round(diff[k]-control,2),target=k in target,lead=k in target and diff[k]-control<=-10))
write('strips',measure)
# End-to-end identity of prior compact browser controls.
for path in [pack/'index.html',*(pack/'review/astoria_33_31').iterdir()]:
 assert path.read_bytes()==(S/'r1aa/d/pack'/path.relative_to(pack)).read_bytes()
assert not docs['enhanced']
assert all(a['easement']=='N'for a in docs['scope'])
assert [i['corner_wins_360']for i in signrows]==[0,0,0,360,360]
assert [r['arm']for r in measure if r['lead']]==['W']*3+['N']*3
assert max(np.abs(np.array([xy[int(y),int(x)]for x,y in epochs['shapes'][0][0]])-np.array(polys['4008898'].exterior.coords)).ravel())<.4

navy='#132f45'; rust='#a1411f'; teal='#006663'; gold='#dda35b'; muted='#42586a'; ivory='#f5f2e9'
img=Image.new('RGB',(1440,820),ivory)
pen=ImageDraw.Draw(img)
def txt(x,y,text,size=21,c=navy,bold=False,anchor='lt'):
 font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold'if bold else 'Regular')+'.ttf',size)
 box1=pen.textbbox((x,y),text,font=font,anchor=anchor)
 assert 0<box1[0] and box1[2]<1438 and box1[3]<818,(text,box1)
 pen.text((x,y),text,c,font=font,anchor=anchor)
txt(54,33,'ASTORIA    /    31 AVENUE AT 33 STREET      •      CITY SIGN ORDERS',20,teal,True)
txt(52,75,'Did the parking signs move?',41,navy,True)
txt(54,141,'Two signs on the south side have the same offsets from the building line. The starting reference changed.',22,muted)
pen.rectangle((52,191,1388,481),'white')
def xp(s):return int(334+4.9*s)
for y,yr,oid,baseft in [(280,'1969','S-244487',0),(390,'1989','S-847596',18)]:
 txt(82,y-11,yr,25,navy,True)
 txt(82,y+25,oid,17,muted)
 pen.line((xp(-baseft),y,xp(195),y),muted,3)
 if baseft:
  pen.line((xp(-18),y-14,xp(-18),y+14),rust,4)
  txt(xp(-18)-6,y+37,'Curb   0',17,rust,True,'mm')
 for n in (30,195):
  x=xp(n)
  pen.ellipse((x-9,y-9,x+9,y+9),fill=teal)
  txt(x,y-33,str(n+baseft),22,teal,True,'mm')
 txt(xp(109),y-17,'165 ft',21,muted,True,'mm')
 txt(xp(0),y-33,str(baseft),22,navy,True,'mm')
pen.line((xp(0),268,xp(0),313),navy,3)
pen.line((xp(0),379,xp(0),414),navy,3)
txt(xp(0),217,'Building line',18,navy,True,'mm')
txt(1354,454,'Recorded offsets in presumed feet   •   East toward 34 Street',17,muted,False,'rm')
txt(54,514,'Which footprint is closer?',25,navy,True)
txt(54,565,'1969  /  South sign',21,muted)
txt(54,606,'1989  /  South sign',21,muted)
for r,y in zip(signrows[:2],[565,606]):
 txt(304,y,f"33-02    {r['corner_distance']:.2f} m",21)
 txt(535,y,f"33-04    {r['neighbor_distance']:.2f} m",21,teal,True)
txt(825,514,'The other side gives a different result',24,navy,True)
txt(825,563,'On the north side the nearer footprint changes',21)
txt(825,602,'from 33-03 in 1969 to 33-01 in 1989.',21)
txt(55,679,'Distances are to current footprints. A sign location cannot establish the address of a historical entrance.',22,rust,True)
pen.line((52,722,1384,722),'#bccfcf',2)
txt(52,745,'NYC DOT   qt6m-xctn    •    S-244487, S-847596, S-244486 and S-847576      /      NYC OTI   5zhs-2jue',19,muted)
txt(52,780,'ChronoNYC 4D     /     Approximate positions     •     Private review only',18,muted)
img.save(D/'SignOrders.png',optimize=True)
# Post-screen crosswalk check. Fixed window about the junction, no fitting to a mark.
detail=Image.new('RGB',(4*320,2*346),'white')
pen=ImageDraw.Draw(detail)
for i,yr in enumerate([2006,2008,2010,2016,2018,2020,2022,2024]):
 tx,ty=i%4*320,i//4*346
 pen.text((tx+8,ty+1),str(yr),fill='black')
 detail.paste(images[yr].crop((89,14,169,94)).resize((320,320),Image.Resampling.NEAREST),(tx,ty+20))
detail.save(D/'crossing.png')
# Project all five location hypotheses into each marked window, retaining fixed coordinates.
hits=[]
for row in signrows:
 x,y=np.array([row['x'],row['y']])+origin
 lon,lat=Transformer.from_crs(32618,4326,always_xy=True).transform(x,y)
 col=2**26*(lon+180)/360-epochs['origin'][0]
 line=2**25*(1-np.arcsinh(np.tan(np.deg2rad(lat)))/np.pi)-epochs['origin'][1]
 hit=dict(order=row['order'],x=round(col,2),y=round(line,2))
 for yr in [1996,2016,2018,2024]:
  window=np.asarray(images[yr])[int(line)-2:int(line)+3,int(col)-2:int(col)+3]
  hit[str(yr)]=round(np.median(window.mean(axis=2)),1)
 hits.append(hit)
write('windows',hits)
# Exploratory stress test beyond the frozen 1 m movement.
stress=[]
for r in signrows:
 one,two=polys[r['corner']],polys[r['neighbor']]
 for radius in [1,2,3,5]:
  pts=[Point(v)for v in np.array([r['x'],r['y']])+offsets*radius]
  n=sum(one.distance(p)<two.distance(p)for p in pts)
  assert radius!=1 or n==r['corner_wins_360']
  stress.append(dict(order=r['order'],radius=radius,corner_wins=n,other_or_tied=360-n))
write('stress',stress)
