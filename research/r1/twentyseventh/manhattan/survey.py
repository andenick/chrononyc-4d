"""Check full intersecting NOAA EPT packet lists against today's footprints."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import laspy
import numpy as np
from pyproj import Transformer
from shapely import contains_xy, transform
from shapely.geometry import shape

CACHE = Path(sys.argv[1])
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'twentysixth/manhattan'))
from challenge import groups,e,n
from shapely.affinity import translate
LOCAL = CACHE/'r1aa-manhattan'
TR = Transformer.from_crs(32618,6347,always_xy=True)
bins = {k:transform(translate(g,e,n),TR.transform,interleaved=False) for k,g in groups.items() if k.startswith("MN")}
windows = [g.buffer(6.1).bounds for g in bins.values()]


def packet(name, url, count=None):
    path = next((CACHE/f/name for f in ['r1m/raw','r1n-pilots','r1i-height','r1y-queens','r1z-mn'] if (CACHE/f/name).exists()), LOCAL/name)
    if not path.exists():
        print(name, url, count)
        return None
    receipt=json.loads(path.with_suffix('.json').read_bytes())
    assert receipt['url']==url
    assert sha256(path.read_bytes()).hexdigest()==receipt['sha256']
    receipts[name]=dict(path=str(path.relative_to(CACHE)),url=url,sha256=receipt['sha256'])
    if count is None:
        return json.loads(path.read_bytes())
    cloud=laspy.read(path)
    assert len(cloud.points)==count
    xyz=np.column_stack((cloud.x,cloud.y,cloud.z,cloud.classification,cloud.return_number,cloud.gps_time))
    assert int(cloud.header.global_encoding.gps_time_type)==0
    return xyz[(np.asarray(cloud.withheld)==0)&(xyz[:,2]>=-3)&(xyz[:,2]<=120)]


def nodes(layer):
    url=f'https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/{layer}/'
    b=packet('EPT'+layer,url+'ept.json')['bounds']
    todo=['0-0-0-0']
    failures=0
    output=[]
    for idx in todo:
        f=packet('H'+layer+('_'+idx if idx!='0-0-0-0' else ''),url+'ept-hierarchy/'+idx+'.json')
        if f is None:
            failures+=1
            continue
        for tag,n in f.items():
            d,i,j,k=map(int,tag.split('-'))
            r=(b[3]-b[0])/2**d
            x,y,h=b[0]+i*r,b[1]+j*r,b[2]+k*r
            if h>120 or h+r<=-3 or not any(x<=u and x+r>a and y<=v and y+r>c for a,c,u,v in windows):
                continue
            if n==-1:
                todo.append(tag)
            elif n>0:
                pts=packet('L'+layer+'_'+tag,url+'ept-data/'+tag+'.laz',n)
                if pts is None:
                    failures+=1
                    continue
                relevant=np.logical_or.reduce([(pts[:,0]>=a)&(pts[:,0]<=u)&(pts[:,1]>=c)&(pts[:,1]<=v)
                                                for a,c,u,v in windows])
                output.append(pts[relevant])
    if failures:
        return None
    return np.concatenate(output)


def measure(points,g):
    x,y,z,cl,r,t=points.T
    grid=contains_xy(g.buffer(-2),x,y)&(r==1)
    grade=z[(cl==2)&contains_xy(g.buffer(6).difference(g),x,y)]
    out=dict(grade_n=len(grade),grade=float(np.median(grade)),n=int(grid.sum()),
             z_abs=np.round(np.quantile(z[grid],[.1,.5,.9]),2).tolist())
    low,high=g.bounds[1],g.bounds[3]
    for key,(lo,hi) in [('own',(low,high)),('shared',intersection)]:
        if key=='shared' and g.equals(bins['MN03']):
            continue
        cuts=np.linspace(lo,hi,4)
        out[key]=[]
        for a,b in zip(cuts,cuts[1:]):
            zz=z[grid&(y>=a)&(y<b)]
            out[key].append(dict(n=len(zz),abs_median=round(float(np.median(zz)),2) if len(zz) else None))
    return out

intersection=(max(bins[k].bounds[1] for k in ['MN13','MN19']),min(bins[k].bounds[3] for k in ['MN13','MN19']))
receipts={}
result={}
for layer in ('4920','9306'):
    p=nodes(layer)
    if p is not None:
        result[layer]={b:measure(p,g) for b,g in bins.items()}
if len(result)!=2:
    sys.exit(1)
result['packet_sha256']=receipts
p=Path(__file__).with_name('survey.json')
if '--record' in sys.argv:
    p.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
else:
    assert json.loads(p.read_bytes())==result
print('Replayed',len(receipts),'source hashes')
