"""Recheck R1AE held captures. Reuse R1Z projection, independently sample four years and split frame RGB."""
from pathlib import Path
from PIL import Image
import json,hashlib,csv
import numpy as np
for folder in ['a','more']:
 p=Path('/workspace/ChronoNYC-R1AE/QA')/folder
 t=json.loads((p/'report.json').read_text());print(folder,t.get('errors'))
 for k,r in t['frames'].items():
  group,w=k.rsplit('-',1)
  if group not in ('phone','dense','BK24'):continue
  f=p/(k+'.png')
  assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
  if w in ['normal','source']:continue
  N=t['frames'][group+'-normal']
  same=all(N['ground'][h]==r['ground'][h]==t['frames'][group+'-source']['ground'][h] for h in ['modelMatrix','viewMatrix','projectionMatrix'])
  a=np.array(Image.open(f).convert('RGB')).astype('i')
  h,width=a.shape[:2];e=8*r['ratio']
  mid=round(width*(int(w)/100 if w!='return' else .5))
  s=np.array(Image.open(p/(group+('-source.png' if w!='return' else '-normal.png'))).convert('RGB'))
  n=np.array(Image.open(p/(group+'-normal.png')).convert('RGB'))
  d=np.abs(np.where((np.arange(width)<mid)[None,:,None],s,n)-a).max(2)
  d[:,mid-e:mid+e]=0
  assert same and d.max()==0 and r['overflow']==0
  print(k,r['ratio'],width,h,same,d.max(),(d>0).sum(),(d>8).sum(),r['overflow'])

from r1z_ground import project, pin,read
Q=Path('/workspace/ChronoNYC-R1AE/QA')
S=Path('/workspace/scratch/r1ae')
R=read(Q/'winter/report.json')['events']
print('winter groups',len(R))
for group in ['BK24','BK96','BX','BKnew']:
 if group+'-image' not in R:
  assert group=='BKnew'
  continue
 D=R[group+'-image']
 A=D['area'];F=S/'a/full'
 u,v,y,x=project(F,A,D)
 def sample(arr,x,y):
  x=x.clip(0,arr.shape[1]-1.01);y=y.clip(0,arr.shape[0]-1.01)
  i,j=x.astype(int),y.astype(int)
  dx=x-i;dy=y-j
  return (arr[j,i]*(1-dx)+arr[j,i+1]*dx)*(1-dy)+(arr[j+1,i]*(1-dx)+arr[j+1,i+1]*dx)*dy
 def get(mode):
  key=group+'-'+mode
  f=Q/'winter'/(key+'.jpg')
  assert pin(f)==R[key]['sha256']
  return sample(np.asarray(Image.open(f).convert('L'),float),x,y)
 aa={k.split('-',1)[1]:get(k.split('-',1)[1]) for k in R if k.startswith(group+'-')}
 stable=abs(aa['normal']-aa['repeat'])<=5
 vis=stable & (aa['white']-aa['black']>=200)
 pair=stable&(abs(aa['normal']-aa['blank'])>12)
 ys=[1924,1951,1996,2024]
 layers=read(F/'maps'/A/'maps_manifest.json')['layers']
 src={yr:np.asarray(Image.open(F/'orthos'/f'{A}_{yr}.png').convert('L'),float) for yr in ys}
 def alt(yr,dx=0,dy=0,flip=False):
  p=np.stack([u*1024-.5+dx,(1-v if flip else v)*1024-.5+dy,np.ones_like(v)])
  m=next(d.get('registration') for d in layers if d['year']==yr)
  if m:p=np.array(m['inverse_affine_px'])@p
  a=src[yr]
  return sample(a,(p[0]+.5)*a.shape[1]/1024-.5,(p[1]+.5)*a.shape[0]/1024-.5)
 k=D['image']
 refs=[alt(k),alt(k,flip=True),alt(k,20),alt(k,-20),alt(k,0,20),alt(k,0,-20)]+[alt(t) for t in ys if t!=k]
 W=[r for r in csv.DictReader((S/'two.csv').open()) if r['group']==group]
 print(group,'samples',len(u),'both visible paired only',sum(pair&vis),sum(vis&~pair),sum(pair&~vis),'wrong year order',[t for t in ys if t!=k])
 n=0
 for pop,ok in [('whole',np.ones_like(vis,dtype=bool)),('visible',vis),('paired',pair)]:
  for m,z in aa.items():
   c=np.corrcoef(np.asarray([z,*refs])[:,ok])[0,1:]
   if m in ['normal','image','snowOff']: print(group,pop,m,np.round(c[[0,6,7,8]],5))
   for row in W:
    if row['mode']==m and row['population']==pop:
     assert int(row['n'])==sum(ok)
     assert max(abs(np.array([c[0],c[1],max(c[2:6]),max(c[6:])])-np.array([float(row[t]) for t in ('fixed','flip','shift','wrong')])))<.0000051
     n+=1
 if group in ['BK24','BK96']:assert n==27
 print(n,'reproduced')
