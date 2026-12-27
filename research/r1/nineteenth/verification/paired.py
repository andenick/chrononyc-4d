"""Compare paired errors and common edges on A and B with all gaps retained."""
from evaluate_ground import *


def seam(rows):
    """Return the maximum vertex discontinuity along each shared full edge."""
    edges=defaultdict(list)
    for row in rows:
        vertices=corners(row)
        for i,first in enumerate(vertices):
            second=vertices[(i+1)%4]
            a,b=sorted((tuple(first),tuple(second)))
            edges[(a[:2],b[:2])].append([a[2],b[2]])
    assert all(len(v)<=2 for v in edges.values())
    return {k:round(float(np.abs(np.subtract(*v)).max()),6) for k,v in edges.items() if len(v)==2}


def summary(edges):
    return dict(n=len(edges),open=sum(v>0 for v in edges.values()),above15cm=sum(v>.15 for v in edges.values()),
                max_gap=max(edges.values(),default=None))


def paired(data):
    a,b,z=np.asarray(data).reshape(-1,3).T
    valid=np.isfinite(a)&np.isfinite(b)
    delta=abs(b[valid]-z[valid])-abs(a[valid]-z[valid])
    return dict(n=len(z),void_both=int(sum(np.isnan(a)&np.isnan(b))),
                a_only=int(sum(np.isfinite(a)&~np.isfinite(b))),
                b_only=int(sum(~np.isfinite(a)&np.isfinite(b))),
                a=scores(a[valid],z[valid]),b=scores(b[valid],z[valid]),
                improved=int(sum(delta< -1e-8)),worse=int(sum(delta>1e-8)),equal=int(sum(abs(delta)<=1e-8)),
                delta_mean_abs=rounded(np.mean(delta)) if len(delta) else None)


def run(cache,out):
    source={k:HERE.parent/'terrain'/(k+'.json') for k in ['a','b']}
    geoms={k:read(v) for k,v in source.items()}
    refs={k:read(HERE/(k+'.json')) for k in source}
    assert all(pin(v)==refs[k]['source'] and refs[k]['design']==pin(HERE/'design.json') for k,v in source.items())
    meta=read(cache/'inputs.json')['areas']
    old=read(PRIOR/'4920.json')['locations']
    rec=dict(approved=False,public=False,sources={k:pin(v) for k,v in source.items()},poses={},flags=[],edges={})
    aggregate=[]
    repeat=defaultdict(list)
    all_edges={k:{} for k in source}
    for key,obs in old.items():
        pose=obs['pose']
        cloudfile=cache/(pose['area']+'.npy')
        assert pin(cloudfile)==meta[pose['area']]['cloud']
        p=np.load(cloudfile,allow_pickle=False)
        p=p[(p[:,3]==2)&reserve(p[:,0])]
        origin=np.array(pose['eye'][:2])
        u,v=pose['target'][:2]-origin
        uv=(p[:,:2]-origin)@np.array([[u,-v],[v,u]])/np.hypot(u,v)
        take=(uv[:,0]>=0)&(uv[:,0]<2*len(obs['stations']))&(uv[:,1]>=-3)&(uv[:,1]<3)
        uv,z=uv[take],p[take,2]
        forecasts=[]
        edge_stats={}
        fields=[]
        for k in source:
            cells=geoms[k][key]
            fields.append(sorted((s,w,n) for s,w,*_,n in cells))
            edge=seam(cells)
            all_edges[k].update({(key,x):value for x,value in edge.items()})
            edge_stats[k]=summary(edge)
            y=Mesh(triangles(cells)).at(uv)
            assert scores(y,z)==refs[k]['poses'][key]['scores']['reserved']
            forecasts.append(y)
        assert fields[0]==fields[1]
        pair=np.column_stack([*forecasts,z])
        aggregate.extend(pair)
        for row,values in zip(np.flatnonzero(take),pair,strict=True):
            repeat[(pose["area"],int(row))].append(values[:2])
        rec['poses'][key]=dict(comparison=paired(pair),edges=edge_stats)
        for s,w,_ in fields[0]:
            in_square=(abs(uv[:,0]-s)<=1)&(abs(uv[:,1]-w)<=1)
            q=pair[in_square]
            if len(q) and (abs(q[:,:2]-q[:,2:])>.200000001).any():
                rec['flags'].append(dict(key=key,s=s,offset=w,comparison=paired(q)))
    rec['all']=paired(aggregate)
    assert all_edges['a'].keys()==all_edges['b'].keys()
    rec['edges']={k:summary(edge) for k,edge in all_edges.items()}
    rec['extension']=pin(HERE/'extension.json')
    seen=[np.array(v) for v in repeat.values() if len(v)>1]
    rec['same_xy']=dict(unique=len(repeat),repeated=len(seen),occurrences=sum(map(len,seen)))
    for j,case in enumerate(source):
        ranges=[np.ptp(v[np.isfinite(v[:,j]),j]) for v in seen if np.isfinite(v[:,j]).sum()>=2]
        rec['same_xy'][case]=scores(ranges,np.zeros(len(ranges)))
    print(rec['same_xy'])
    print(rec['all'],rec['edges'])
    print([(q['key'],q['s'],q['offset'],q['comparison']['a']['flags'],q['comparison']['b']['flags']) for q in rec['flags']])
    out.write_text(json.dumps(rec,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
