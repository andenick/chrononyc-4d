"""Recompute exploratory controls from fixed, locally cached public NOAA packets."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import json
import sys
import laspy
import numpy as np
from pyproj import Transformer
from shapely import Polygon, Point, contains_xy

HERE=Path(__file__).resolve().parent
PLAN=json.loads((HERE/'design.json').read_text())


def sha(data):
    return sha256(data).hexdigest()


def samples(root, layer, receipts):
    parts=[]
    for entry in receipts:
        if not entry['key'].startswith('L'+layer+'_'):
            continue
        payload=(root/entry['key']).read_bytes()
        assert sha(payload)==entry['sha256']
        p=laspy.read(BytesIO(payload))
        assert len(p.points)==entry['count']
        for a in PLAN['areas'].values():
            lo,bot,hi,top=a['window']
            sel=(p.withheld==0)&(p.x>=lo)&(p.x<=hi)&(p.y>=bot)&(p.y<=top)&(p.z>=-3)&(p.z<=120)
            if sel.any():
                parts.append(np.column_stack([p.x[sel],p.y[sel],p.z[sel],p.classification[sel],p.return_number[sel]]))
    return np.concatenate(parts)


def polygons(review):
    convert=Transformer.from_crs(3857,6347,always_xy=True).transform
    targets={}
    for k,slug in [('bx','charlotte_st'),('bk','eastern_pkwy')]:
        sc=json.loads((review/slug/'scene.json').read_bytes())
        assert int(sc['crs'])==3857
        x,y,r,t=sc['box']
        a,b,c,d=sc['extent']
        for key in PLAN['areas'][k]['targets']:
            row,=[row for row in sc['records'] if key in [row['bin'],row['id']]]
            v,=row['parts']
            u,=v
            e,n=np.asarray(u).T
            targets[key]=Polygon(np.column_stack(convert(a+(e-x)*(c-a)/(r-x), b+(n-y)*(d-b)/(t-y))))
    for i,(e,n) in enumerate(PLAN['columns'],1):
        for j,name in [(-14,'S'),(0,''),(14,'N')]:
            targets['C'+str(i)+name]=Point(e,n+j).buffer(4)
    return targets


def distribution(q):
    if len(q)==0:
        return {'n':0}
    return {'n':len(q),'percentiles':np.round(np.percentile(q,[10,50,90,99,100]),3).tolist()}


def profiles(root, review, layer, receipts):
    p=samples(root,layer,receipts)
    a=p[(p[:,3]==1)&(p[:,4]==1)]
    g=p[p[:,3]==2]
    def inside(t,poly):
        return contains_xy(poly,t[:,0],t[:,1])
    result={}
    for key,poly in polygons(review).items():
        ground=g[inside(g,poly.buffer(6))&~inside(g,poly),2]
        assert len(ground)>=10
        z=np.median(ground)
        hits=a[inside(a,poly)]
        rel=hits[:,2]-z
        high=hits[rel>=12]
        result[key]=dict(ground=distribution(ground),surface=distribution(rel),
                         interior=distribution(g[inside(g,poly),2]-z),
                         high_n=len(high),high_xy=np.round(np.median(high[:,:2],0),3).tolist() if len(high) else None,
                         narrow_n=int(np.sum(inside(a,poly.buffer(-1)))))
    return result

if __name__=='__main__':
    root=Path(sys.argv[1])
    layer=sys.argv[2]
    assert layer in ('9306','4920')
    if layer=='4920':
        lock=json.loads((HERE/'freeze.json').read_text())
        assert sha(Path(__file__).read_bytes())==lock['profiles']
    receipts=[json.loads(p.read_text()) for p in sorted(root.glob('L'+layer+'_*.json'))]
    print(json.dumps(profiles(root,root.parent/'r1e/pack/review',layer,receipts),indent=1))
