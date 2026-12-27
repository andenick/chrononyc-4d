"""Count paired height errors and the availability cost of enforcing the R1R crop."""
from verify_grid import *


def paired(cache,out,second='b'):
    files={k:HERE.parent/'grid'/(k+'.json') for k in (('a','b') if second=='b' else ('b','c'))}
    grids={k:read(v) for k,v in files.items()}
    assert all(pin(v)==read(HERE/(k+'.json'))['source'] for k,v in files.items())
    data=dict(approved=False,public=False,pins={k:pin(v) for k,v in files.items()},areas={})
    meta=read(cache/'r1r/returns/inputs.json')['areas']
    all_data={}
    poses=read(EYES/'4920.json')['locations']
    for slug,profile in meta.items():
        p,_=source(cache,slug,profile)
        old,wide=masks({k:v for k,v in poses.items() if v['pose']['area']==slug},p)
        counts=np.sum(list(old.values()),axis=0)
        x,y=split(p,counts>0)
        a,b=(Surface(grids[k][slug]) for k in files)
        za,zb=a.heights(p[:,:2]),b.heights(p[:,:2])
        report=data['areas'][slug]=dict(dropped=len(a.cells.keys()-b.cells.keys()),new=sorted(b.cells.keys()-a.cells.keys()))
        for label,mask in [('east',x&wide),('north',y&wide),('repeat',x&(counts>1))]:
            vals=np.column_stack([za[mask],zb[mask],p[mask,2]])
            report[label]=compare(*vals.T)
            all_data.setdefault(label,[]).append(vals)
            flags=mask&np.isfinite(zb)&(np.abs(zb-p[:,2])>.200000001)
            cells=Counter(tuple(2*np.floor(r[:2]/2).astype(int)+1) for r in p[flags])
            report[label+'_b_flags']=[[int(u),int(v),n] for (u,v),n in sorted(cells.items())]
        for previous in old.values():
            mask=previous&x
            all_data.setdefault('old_corridor',[]).append(np.column_stack([za[mask],zb[mask],p[mask,2]]))
    data['summary']={k:compare(*np.vstack(vals).T) for k,vals in all_data.items()}
    print(data['summary'])
    out.write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    paired(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
