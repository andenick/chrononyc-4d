"""Independent assessment of R1S surface triangles. No viewer imports or network."""
from pathlib import Path
from collections import defaultdict
import json
from hashlib import sha256
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parents[1]/'eighteenth'/'verification'
read=lambda p:json.loads(p.read_bytes())
pin=lambda p:sha256(p.read_bytes()).hexdigest()
STRIPS={-2:'right',0:'center',2:'left'}


def reserve(x):
    return np.floor(x*2).astype(int)%5==0


def corners(row):
    u,v,a,b,c,d,n=row
    if n<4 or v not in STRIPS or u<1 or u%2!=1 or not all(type(z)==int for z in [a,b,c,d,n]):
        raise ValueError('Invalid square')
    return np.array([(u-1,v-1,a/1000),(u+1,v-1,b/1000),(u+1,v+1,c/1000),(u-1,v+1,d/1000)])


def triangles(rows):
    if len(set(tuple(r[:2]) for r in rows))!=len(rows):
        raise ValueError('Duplicate square')
    return np.array([corners(r)[i] for r in rows for i in [[0,1,2],[0,2,3]]]).reshape((-1,3,3))


class Mesh:
    """Independent vertical intersections. NaN means absent, +inf an ambiguous seam."""
    def __init__(self,tri):
        self.tri=tri
        self.ab=tri[:,1:]-tri[:,0:1]
        if not np.isfinite(tri).all() or (abs(np.linalg.det(self.ab[:,:,:2]))<1e-10).any():
            raise ValueError('Invalid vertical projection')
        self.inv=np.linalg.inv(self.ab[:,:,:2])
        self.box=(tri[:,:,:2].min(1)-1e-10,tri[:,:,:2].max(1)+1e-10)

    def at(self,xy):
        xy=np.asarray(xy).reshape(-1,2)
        if not np.isfinite(xy).all():
            raise ValueError('Invalid XY')
        lo,hi=self.box
        q,t=np.nonzero(((xy[:,None]>=lo)&(xy[:,None]<=hi)).all(2))
        uv=np.einsum('ij,ijk->ik',xy[q]-self.tri[t,0,:2],self.inv[t])
        take=(uv>=-1e-10).all(1)&(uv.sum(1)<=1+1e-10)
        q,t,uv=q[take],t[take],uv[take]
        z=self.tri[t,0,2]+(uv*self.ab[t,:,2]).sum(1)
        low=np.full(len(xy),np.inf)
        high=np.full(len(xy),-np.inf)
        np.minimum.at(low,q,z)
        np.maximum.at(high,q,z)
        heights=np.full(len(xy),np.nan)
        heights[q]=(high[q]+low[q])/2
        heights[high-low>.001000001]=np.inf
        return heights


def probes(u,v):
    return np.array([[u+i,v+j] for i in (-.75,-.25,.25,.75) for j in (-.75,-.25,.25,.75)])


def square(mesh,u,v):
    z=mesh.at(probes(u,v))
    valid=z[np.isfinite(z)]
    return dict(n=len(valid),median=float(np.median(valid)) if len(valid)>=12 else np.nan)


def rounded(value):
    return round(float(value),6) if np.isfinite(value) else None


def scores(pred,observed):
    pred=np.asarray(pred,dtype=float)
    observed=np.asarray(observed,dtype=float)
    assert pred.shape==observed.shape
    support=np.isfinite(observed)
    good=np.isfinite(pred)
    valid=support&good
    err=pred[valid]-observed[valid]
    a=abs(err)
    return dict(n=len(pred),unsupported=int(sum(~support)),covered=int(sum(good)),
                void=int(sum(np.isnan(pred))),ambiguous=int(sum(np.isinf(pred))),
                matched=len(err),flags=int(sum(a>.200000001)),
                median=rounded(np.median(err)) if len(err) else None,
                median_abs=rounded(np.median(a)) if len(err) else None,
                p95_abs=rounded(np.percentile(a,95)) if len(err) else None,
                max_abs=rounded(np.max(a)) if len(err) else None)


def measured(r):
    return r['median'] if r['ok'] else np.nan


def status(z):
    return 'void' if np.isnan(z) else 'ambiguous' if np.isinf(z) else 'resolved'


def summarize(series):
    return {key:scores(*np.asarray(x,dtype=float).reshape(-1,2).T) for key,x in sorted(series.items())}


def audit(rows,train,version,allowed):
    """Recover training counts and A medians from half-open regional coordinates."""
    u,v=train[:,:2].T
    deviations=[]
    for s,w,*values,n in rows:
        assert s in allowed, (s,w)
        mask=(s-1<=u)&(u<s+1)&(w-1<=v)&(v<w+1)
        zz=train[mask,2]
        assert len(zz)==n, (s,w,n,len(zz))
        low,mid,hi=np.percentile(zz,[10,50,90])
        assert hi-low<=.300000001
        if version=='a':
            assert max(abs(np.array(values)/1000-mid))<=.000501
        deviations.extend(abs(np.array(values)/1000-mid))
    return dict(squares=len(rows),training_returns=sum(r[-1] for r in rows),
                max_vertex_departure=rounded(np.max(deviations)) if deviations else None)


def inspect(mesh,refs,eligible,rot,hold):
    eye=mesh.at([[0,0]])[0]
    shifted=mesh.at(np.array([[1,0],[-1,0],[0,1],[0,-1]])@rot)
    spread=np.r_[eye,shifted]
    spread=spread[np.isfinite(spread)]
    spread=rounded(np.ptp(spread)) if len(spread)>=2 else None
    result=dict(eye=dict(value=rounded(eye),condition=status(eye),
                residual={f:rounded(eye-measured(q['eye'])) for f,q in refs.items()},
                cardinal=[rounded(x) for x in shifted],states=[status(x) for x in shifted],
                spread=spread,flag=spread>.2 if spread is not None else None),stations=[])
    series=defaultdict(list)
    for i,item in enumerate(eligible):
        s=item['m']
        before=item['before']
        out=dict(m=s,before=before)
        pair=[]
        for v,key in STRIPS.items():
            pred=mesh.at([[s,v]])[0]
            ap=square(mesh,s,v)
            observed={f:measured(data['stations'][i][key]) for f,data in refs.items()}
            pair.append([pred,observed['4920']])
            rec=out[key]=dict(height=rounded(pred),condition=status(pred),n=ap['n'],aperture=rounded(ap['median']))
            for flight,z in observed.items():
                rec[flight]=rounded(pred-z)
                if before:
                    series[flight+'_'+key].append([pred,z])
                    series[flight+'_area_'+key].append([ap['median'],z])
        if before:
            with np.errstate(invalid='ignore'):
                rd=np.subtract(pair[0],pair[-1])
            series['4920_right_minus_left'].append(rd)
            out['cross_residual']=rounded(rd[0]-rd[1])
        result['stations'].append(out)
    z=mesh.at(hold[:,:2])
    series['reserved']=list(np.column_stack([z,hold[:,2]]))
    result['scores']=summarize(series)
    return result,series


def evaluate(cache,version,out):
    assert version in ('a','b')
    design=read(HERE/'design.json')
    src=HERE.parent/'terrain'/(version+'.json')
    rows=read(src)
    refs={}
    for key,digest in design['pins'].items():
        path=cache/'inputs.json' if key=='inputs' else PRIOR/(key+'.json')
        assert pin(path)==digest
        refs[key]=read(path)
    eligible=refs['comparison']['sites']
    assert rows.keys()==eligible.keys() and len(rows)==9
    result=dict(public=False,approved=False,version=version,source=pin(src),design=pin(HERE/'design.json'),areas={},poses={})
    all_scores=defaultdict(list)
    for slug,meta in refs['inputs']['areas'].items():
        path=cache/(slug+'.npy')
        assert pin(path)==meta['cloud']
        cloud=np.load(path,allow_pickle=False)
        pts=cloud[cloud[:,3]==2,:3]
        test=reserve(pts[:,0])
        unique=set()
        pooled=[]
        for k,items in eligible.items():
            obs={f:refs[f]['locations'][k] for f in ('4920','9306')}
            pose=obs['4920']['pose']
            if pose['area']!=slug:
                continue
            assert pose==obs['9306']['pose']
            origin=np.array(pose['eye'][:2])
            axis=pose['target'][:2]-origin
            u,v=axis/np.linalg.norm(axis)
            rot=np.array([[u,-v],[v,u]])
            local=np.column_stack([(pts[:,:2]-origin)@rot,pts[:,2]])
            stations=items['samples']
            included=test&(local[:,0]>=0)&(local[:,0]<len(stations)*2)&(local[:,1]>=-3)&(local[:,1]<3)
            unique.update(np.where(included)[0].tolist())
            audit_info=audit(rows[k],local[~test],version,{q['m'] for q in stations if q['before']})
            item,series=inspect(Mesh(triangles(rows[k])),obs,stations,rot,local[included])
            item['audit']=audit_info
            result['poses'][k]=item
            print(k,audit_info,item['scores']['reserved'],item['eye'])
            pooled.extend(series['reserved'])
            for name,data in series.items():
                all_scores[name].extend(data)
        result['areas'][slug]=dict(ground=len(pts),withheld=int(test.sum()),unique_held_corridor=len(unique),
                                   pooled=summarize({'samples':pooled})['samples'])
    assert rows.keys()==result['poses'].keys()
    result['scores']=summarize(all_scores)
    print(result['scores'])
    out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
