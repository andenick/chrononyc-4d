"""Exploratory cross-check. Independent modern acquisitions do not date the original road."""
from trace import *
sys.path.insert(0,str(base/'thirteenth/atlas'))
from profiles import points
nodes=json.loads((base/'thirteenth/atlas/nodes.json').read_bytes())
scores=[]
for code in ['4920','9306']:
 x,y,z,cls,ret,t=points([r for r in nodes if r['id'].startswith('L'+code+'_')],S,'astoria_33_31',origin)
 e,s=basis@np.vstack([x,y])
 for name,lo,hi in [('target',20,40),('distal',45,100)]:
  for strip,a,b in [('modern',-4,4),('light',6,14),('west_control',-14,-6),('east_walk',6,9),('east_wall',11,14)]:
   m=(e>=a)&(e<b)&(s>=lo)&(s<hi)&(ret==1)
   g=m&(cls==2)
   scores.append(dict(layer=code,group=name,strip=strip,n=int(m.sum()),ground=int(g.sum()),ground_pct=round(g.sum()/m.sum()*100,1)if m.sum()>=30 else '',z50=round(float(np.median(z[m])),2)if m.sum()>=30 else ''))
write('laser',scores)
