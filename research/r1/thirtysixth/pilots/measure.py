"""Read previously downloaded NOAA packet trees. No network or fitting."""
import sys, json, itertools, hashlib, gzip
from pathlib import Path
import numpy as np
import laspy
from pyproj import Transformer
D=Path(__file__).resolve().parent
S=Path('/workspace/scratch')
stage=S/'aj-pilots'
folders=[S/'r1j-pilots',S/'r1w-bk']
read=lambda p:json.loads(p.read_bytes())
marks=read(D/'marks.json')
loaded={}
def locate(k):
    for p in folders:
        if (p/k).exists():
            f=p/k
            receipt=read(p/(k+('.json' if p==folders[0] else '.log')))
            assert hashlib.sha256(f.read_bytes()).hexdigest()==receipt['sha256']
            loaded[k]={j:receipt[j] for j in ('url','sha256')}
            return f
    raise FileNotFoundError(k)

def survey(layer):
    x,y=Transformer.from_crs(4326,6347,always_xy=True).transform(*json.loads(gzip.decompress((stage/'archdata.gz').read_bytes()))[0]['shape']['coordinates'])
    bounds=read(locate('EPT'+layer))['bounds']
    todo=['0-0-0-0']
    parts=[]
    missing=[]
    for idx in todo:
        key='H'+layer+('_'+idx if idx!='0-0-0-0' else '')
        try: node=read(locate(key))
        except FileNotFoundError:
            missing.append(key)
            continue
        for k,n in node.items():
            z,i,j,h=map(int,k.split('-'))
            r=(bounds[3]-bounds[0])/2**z
            u,v,a=bounds[0]+i*r,bounds[1]+j*r,bounds[2]+h*r
            if a>115 or a+r<=-3 or x+24<u or x-24>=u+r or y+24<v or y-24>=v+r:continue
            if n==-1:todo.append(k)
            elif n>0:
                name='L'+layer+'_'+k
                try: p=locate(name)
                except FileNotFoundError:
                    missing.append(name)
                    continue
                d=laspy.read(p)
                assert len(d.points)==n
                keep=d.withheld==0
                parts.append(np.column_stack([d.x[keep]-x,d.y[keep]-y,d.z[keep],d.classification[keep],d.return_number[keep]]))
    U,V,H,C,R=np.concatenate(parts).T
    rad=np.hypot(U,V)
    g=(C==2)&(rad>=17)&(rad<=24)
    level=float(np.median(H[g]))
    H=H-level
    X=U*np.cos(.125)+V*np.sin(.125)
    Y=V*np.cos(.125)-U*np.sin(.125)
    pad=(abs(X)<=18)&(abs(Y)<=11)&(R==1)
    low=pad&(H>4)&(H<9)
    out=dict(missing=missing,ground=level,n=int(g.sum()),low_open=int((low&(abs(X)<=3)).sum()),all_low=int(low.sum()))
    for h in (15,18,20):
        a=X[pad&(H>h)]
        if len(a):
            edges=np.percentile(a,[0,1,99,100])
            out[h]=dict(n=len(a),edges=edges.round(3).tolist(),span=round(float(np.ptp(a)),3),p98=round(float(edges[2]-edges[1]),3))
    return out

def ratio(a,b,c,d):
    return [(c-b)/(d-a),(b-a)/(d-c),35*(d-a)/(c-b)]

def replay():
    out={k:survey(k) for k in ['9306','4920']}
    for name in ('xs','alternate'):
        p=np.array(marks[name])
        out[name]={'nominal':ratio(*p.astype(float))}
        for error in marks['stress']:
            options=np.array([ratio(*(p+e)) for e in itertools.product((-error,error),repeat=4)])
            out[name][error]=[options.min(0).round(5).tolist(),options.max(0).round(5).tolist()]
    out['packets']=loaded
    return out
if __name__=='__main__':
    print(json.dumps(replay(),indent=1))
