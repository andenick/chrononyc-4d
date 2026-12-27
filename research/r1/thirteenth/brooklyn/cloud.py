"""Recover low returns, including a candid test of wrong placements."""
from bases import *
from profiles import samples
from pyproj import Transformer
import shapely as shp

def cache(src,root,out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    scene,inv,ends,meshes=load(root)
    x,y,r,t=scene['box']
    a,b,c,d=scene['extent']
    records=read(R1/'tenth/pilots/receipts.json')
    for layer in ['9306','4920']:
        p=samples(src,layer,records)
        e,n=Transformer.from_crs(6347,3857,always_xy=True).transform(p[:,0],p[:,1])
        p[:,0]=x+(e-a)*(r-x)/(c-a)
        p[:,1]=y+(n-b)*(t-y)/(d-b)
        p=p[shp.contains_xy(inv.buffer(22),p[:,0],p[:,1])]
        np.save(out/(layer+'.npy'),p)
        print(layer,p.shape,p.min(0),p.max(0),np.unique(p[:,3],return_counts=True))

def inside(poly,p):return shp.contains_xy(poly,p[:,0],p[:,1])
def parts(p,inv):
    ground=p[p[:,3]==2]
    z0=float(np.median(ground[inside(inv.buffer(6),ground)&~inside(inv,ground),2]))
    d=p[:,2]-z0
    return z0,dict(ground=ground,low=p[(p[:,3]!=2)&(d>=.30)&(d<=3)],middle=p[(p[:,3]!=2)&(d>3)&(d<=8)],roof=p[(p[:,3]==1)&(d>12)&(p[:,4]==1)])

if __name__=='__main__':cache(*map(Path,sys.argv[1:]))
