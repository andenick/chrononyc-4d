"""Cross-flight, fixed-outline roof comparison after seeing the first sections."""
from measure import HERE, points, local, sample, DESIGN
from pathlib import Path
import sys
import numpy as np
import json
import shapely as sh

SPEC=json.loads((HERE/'pitch.json').read_bytes())


def project(p,center,axis):
    return np.abs((p[:,:2]-center)@axis)


def fit(z,u,flat=False):
    def evaluate(slope):
        intercept=np.median(z+slope*u)
        return np.abs(z-(intercept-slope*u)).mean(),float(slope),float(intercept)
    _,s,b=min(evaluate(i/100) for i in range(1 if flat else 61))
    return dict(slope=s,ridge=round(b,4))


def analyze(scene,data,bn):
    row,=[v for v in scene['records'] if v.get('bin')==bn]
    spec=DESIGN['areas']['charlotte_st']['targets'][bn]
    poly=sh.Polygon(row['parts'][0][0])
    rect=sh.minimum_rotated_rectangle(poly)
    center=np.array(rect.centroid.coords[0])
    vec=np.diff(rect.exterior.coords,axis=0)
    width=np.linalg.norm(vec,axis=1)
    unit=vec[np.argmin(width)]/width.min()
    if unit[0]<0:
        unit=-unit
    axes={'gable':unit,'transverse':np.array([-unit[1],unit[0]]),'flat':unit,'inventory':unit}
    def window(layer,margin):
        q=local(data[layer],scene,spec['window'])
        value,_=sample(q,row)
        ok=(q[:,4]==1)&np.isin(q[:,3],[1,6])&sh.contains_xy(poly.buffer(-margin),q[:,0],q[:,1])
        return q[ok]
    fit_data=window('9306',.5)
    params={name:fit(fit_data[:,2],project(fit_data,center,axis),name=='flat') for name,axis in axes.items()}
    params['inventory']=dict(slope=0,ridge=row['height'])
    result={}
    checks=[]
    for layer in ['9306','4920']:
        for margin in [.5,1.5]:
            q=window(layer,margin)
            errors={}
            for name,model in params.items():
                abs_error=np.abs(q[:,2]-(model['ridge']-model['slope']*project(q,center,axes[name])))
                errors[name]=float(abs_error.mean())
            gain=min(1-errors['gable']/errors[k] for k in ['flat','transverse'])
            if layer=='4920':
                checks.append(gain>=(.1 if margin==.5 else .2) and len(q)>=50)
            result[layer+'_'+str(margin)]=dict(n=len(q),mae={k:round(v,5) for k,v in errors.items()},gain=round(gain,4))
    return dict(axis=unit.round(8).tolist(),center=center.round(6).tolist(),width=round(float(width.min()),5),
                params=params,tests=result,eligible=bool(all(checks) and 0<params['gable']['slope']<.60))


if __name__=='__main__':
    pack,folder=map(Path,sys.argv[1:])
    scene=json.loads((pack/'review/charlotte_st/scene.json').read_bytes())
    data={layer:points(folder,layer) for layer in ['9306','4920']}
    print(json.dumps({bn:analyze(scene,data,bn) for bn in SPEC['targets']},indent=2))
