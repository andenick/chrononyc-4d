"""Replay non-owner municipal keys and parallel street tests. Local inputs only."""
from pathlib import Path
import json,csv,hashlib,sys,math
from pyproj import Transformer
d=Path(__file__).resolve().parent
s,q=map(Path,sys.argv[1:])
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open(newline='')as f:return list(csv.DictReader(f))
for k,h in load(d/'design.json').items():
 if k.endswith(('.csv','.json')):assert sha(q/k)==h
for k,r in load(d/'receipts.json').items():
 if r['sha256']:assert sha(s/k)==r['sha256']
xy=Transformer.from_crs(4326,32618,always_xy=True).transform
ap={r['addresspointid']:r for r in load(s/'points')}
center={r['physicalid']:r for r in load(s/'ch')}
tax=load(s/'ash')
def axis(p):
 l=center[str(p)]
 a,b=l['the_geom']['coordinates'][0][::len(l['the_geom']['coordinates'][0])-1]
 x,y=xy(*a);u,v=xy(*b)
 r=math.hypot(x-u,y-v)
 return x,y,(u-x)/r,(v-y)/r,r
print('address point, street, number, BIN, station from 31 Av at 33/34 Street (m), left offset (m)')
for id,code,reverse in [(355007,9130,False),(11583,9130,False),(11582,24511,False),(353127,24511,False),(357837,9130,False),(11755,190748,True),(11761,190747,True),(11751,190747,True),(11764,190747,True)]:
 r=ap[str(id)]
 x,y,u,v,length=axis(code)
 X,Y=xy(*r['the_geom']['coordinates'])
 a,b=X-x,Y-y
 t=a*u+b*v
 station=length-t if reverse else t
 print(id,r['street_name'],r['house_number'],r['bin'],round(station,3),round(u*b-v*a,3))
for b in sorted({r['bble']for r in tax}):
 g=[r for r in tax if r['bble']==b]
 attrs={tuple(r[k]for k in ('bin','staddr','ltfront','ltdepth','bldfront','blddepth','stories'))for r in g}
 assert len(attrs)==1 and sorted(r['year']for r in g)==[f'20{n}/{n+1}'for n in range(10,19)] and all(r['period']=='FINAL'for r in g)
 t=[r for r in load(s/'legal')if b=='4'+r['block'].zfill(5)+r['lot'].zfill(4)]
 print(b,*attrs,'ACRIS numbered/total',sum(int(r['n'])for r in t if r.get('street_number')),sum(int(r['n'])for r in t))
print('Nominal segment less half mapped widths',float(center['9130']['segmentlength'])-(70+60)/2)
if (d/'review.csv').exists():
 key=lambda r:(r['id'],r['observation'])
 base=set(map(key,rows(q/'registry/observations.csv')))
 obs=rows(d/'review.csv');new=set(map(key,obs))
 assert len(new)==len(obs) and not new&base and all(r['status']=='open'for r in obs)
 assert set(map(key,rows(d/'scope.csv')))==new and len(rows(d/'scope.csv'))==len(new)
 rec=load(d/'receipts.json')
 rec['DINER']=load(d.parents[1]/'twentyeighth/queens/public.json')['DINER']
 for f in ('trace','legacy'):
  notes=rows(d/(f+'.csv'));keys=set(map(key,notes))
  assert keys==new if f=='trace'else keys<=base
  for r in notes:
   u,h=r['url'],r['sha256']
   if u.startswith('https://'):assert any(x['url']==u and x['sha256']==h for x in rec.values())
   else:assert sha(d.parents[3]/u)==h
  print(f,len(keys),len(notes))
assert len(tax)==54 and len(ap)==191 and len(center)==13
assert [ap[i]['bin']for i in ('11755','357837','11761')]==['4009053','4009053','4009059']
assert all(ap[i]['bin']=='4008898'for i in ('355007','353127','11582'))
assert ap['11583']['bin']=='4008899'
legal=[r for r in load(s/'legal') if (r['block'],r['lot'])==('625','108')]
assert sum(int(r['n'])for r in legal)==19
assert sum(int(r['n'])for r in legal if r.get('street_number','').replace('-','')=='3301')==13
assert all(not r.get('old_st_nm') for r in load(s/'old'))
assert len(load(s/'cscl'))==3 and not load(s/'dcm')
assert all(center[i]['streetwidth']==w for i,w in [('24511','35'),('190747','30'),('9130','40')])
print('Cross-street and grouped index controls pass')
