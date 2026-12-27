"""Reconcile the complete silhouette before comparing inward-buffer sample counts."""
from solar_check import Path, sys, np, HERE, read, mesh
from pixels import projected, contains_xy
from r1w_receiver import X, Z, prediction, ARCH
import json


def check(site):
    data=site/ARCH
    alt=mesh(data)
    primary=read(HERE.parent/'d-geometry.json')['scores']
    independent=read(HERE/'d.json')['cases']
    result={}
    for key,t in read(HERE.parent/'d.json')['captures'].items():
        direction=np.array(t['plane']['dir'])
        if direction[1]<=0:
            continue
        a=prediction(data.read_bytes(),direction,'arch')
        b=projected(alt,direction[[0,2,1]]*[1,-1,1])
        row={}
        for radius in (0,-1.5,1.5):
            u=a if radius==0 else a.buffer(radius)
            v=b if radius==0 else b.buffer(radius)
            i,j=contains_xy(u,X,Z),contains_xy(v,X,-Z)
            row[str(radius)]=dict(fixed=int(i.sum()),floating=int(j.sum()),xor=int((i^j).sum()))
            if radius<0:
                assert int(i.sum())==primary[key+'/arch']['core']
                assert int(j.sum())==independent[key]['arch']['core']
            if radius==0:
                assert not (i^j).any()
        result[key]=row
    return result


if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1])),indent=2))
