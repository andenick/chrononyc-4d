"""Independent R1T replay against original R1S, shared 2 m control grids and disjoint holdouts."""
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
from shapely import Point, Polygon, box, LineString, union_all, contains_xy

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parents[1]/'nineteenth'
EYES=HERE.parents[1]/'eighteenth/verification'
read=lambda p:json.loads(p.read_bytes())
pin=lambda p:sha256(p.read_bytes()).hexdigest()


def split(p,original):
    x=np.floor(2*p[:,0]).astype(int)%5==0
    y=~x&~original&(np.floor(2*p[:,1]).astype(int)%5==2)
    return x,y


def rounded(z):
    return round(float(z),6) if np.isfinite(z) else None


def score(z,expected):
    err=(z-expected)[np.isfinite(z)]
    e=np.abs(err)
    return dict(n=len(z),matched=len(err),void=int(np.isnan(z).sum()),ambiguous=int(np.isinf(z).sum()),
                flags=int(sum(e>.200000001)),median=rounded(np.median(err)) if len(e) else None,
                abs=rounded(np.median(e)) if len(e) else None,p95=rounded(np.percentile(e,95)) if len(e) else None,
                worst=rounded(e.max()) if len(e) else None)


def compare(a,b,expected):
    ga,gb=np.isfinite(a),np.isfinite(b)
    both=ga&gb
    return dict(common=int(sum(both)),lost=int(sum(ga&~gb)),gained=int(sum(~ga&gb)),
                all_a=score(a,expected),all_b=score(b,expected),
                common_a=score(a[both],expected[both]),common_b=score(b[both],expected[both]))


class Surface:
    """Piecewise exact barycentric lookup on the two triangles, no snapping into voids."""
    def __init__(self,rows,legacy=False):
        self.cells={}
        for x,y,a,b,c,d,n in rows:
            if (x,y) in self.cells or x%2!=1 or y%2!=(0 if legacy else 1) or n<4:
                raise ValueError('Bad cell')
            self.cells[x,y]=np.array([a,b,c,d],float)/1000

    def heights(self,xy):
        x,y=xy.T
        hi=np.full(len(x),-np.inf)
        lo=-hi
        for (i,j),(a,b,c,d) in self.cells.items():
            hit=(np.abs(x-i)<=1)&(np.abs(y-j)<=1)
            u,v=(x[hit]-i+1)/2,(y[hit]-j+1)/2
            z=a*(1-np.maximum(u,v))+b*np.maximum(0,u-v)+c*np.minimum(u,v)+d*np.maximum(0,v-u)
            hi[hit]=np.maximum(hi[hit],z)
            lo[hit]=np.minimum(lo[hit],z)
        result=np.full(len(x),np.nan)
        has=hi>=lo
        result[has]=(hi[has]+lo[has])/2
        result[hi-lo>.001000001]=np.inf
        return result

    def edges(self):
        gaps=[]
        for (i,j),z in self.cells.items():
            for k,a,b in [((i+2,j),[1,2],[0,3]),((i,j+2),[2,3],[1,0])]:
                if k in self.cells:
                    gaps.append(round(float(max(np.abs(z[a]-self.cells[k][b]))),6))
        return dict(shared=len(gaps),open=sum(v>0 for v in gaps),above15cm=sum(v>.15 for v in gaps),
                    maximum=max(gaps,default=None),external=4*len(self.cells)-2*len(gaps))


def frame(pose):
    eye=np.array(pose['eye'][:2])
    ux,uy=pose['target'][:2]-eye
    return eye,np.array([[ux,-uy],[uy,ux]])/np.hypot(ux,uy)


def footprint(rec):
    return union_all([Polygon(g[0],g[1:]) for g in rec['parts']])


def region(views,records,indices,back=0):
    bounds=[]
    shapes=[]
    bins=set()
    for item in views.values():
        pose=item['pose']
        eye,rot=frame(pose)
        bins.add(pose['bin'])
        limit=2*len(item['stations'])
        ring=np.array([[-back,-6],[limit,-6],[limit,6],[-back,6]])
        bounds.append(Polygon(eye+ring@rot.T))
        shapes.append(LineString([eye,pose['target'][:2]]).buffer(4))
    shapes.extend(footprint(r).buffer(7) for r in records if r.get('bin') in bins and r.get('parts'))
    obstacles=union_all([footprint(records[n-1]) for n in indices])
    crop=union_all(shapes).intersection(box(-130,-250,160,170))
    return union_all(bounds),crop,obstacles


def masks(views,p):
    original={}
    broad={}
    for key,v in views.items():
        eye,rot=frame(v['pose'])
        u,w=((p[:,:2]-eye)@rot).T
        along=(u>=0)&(u<2*len(v['stations']))
        original[key]=along&(w>=-3)&(w<3)
        broad[key]=along&(w>=-6)&(w<6)
    return original,np.any(list(broad.values()),axis=0)


def source(cache,slug,meta):
    cloud=cache/'r1r/returns'/(slug+'.npy')
    scene=cache/'r1s/b/pack/review'/slug/'scene.json'
    assert pin(cloud)==meta['cloud'] and pin(scene)==meta['scene']
    p=np.load(cloud,allow_pickle=False)
    return p[p[:,3]==2,:3],read(scene)['records']


def grid_audit(geometry,train,rows,candidate):
    wide,crop,blocked=geometry
    lo,bot,hi,top=wide.bounds
    expected={}
    partial=[]
    ratios=[]
    excluded={}
    reasons=Counter()
    for i in range(int(np.floor(lo/2))*2+1,int(np.ceil(hi/2))*2,2):
        for j in range(int(np.floor(bot/2))*2+1,int(np.ceil(top/2))*2,2):
            cell=box(i-1,j-1,i+1,j+1)
            if not wide.covers(cell) and cell.difference(wide).area>1e-12:
                continue
            if blocked.intersects(cell):
                excluded[i,j]='building'
                reasons['obstacle']+=1
                continue
            x,y=train[:,:2].T
            zz=train[(i-1<=x)&(x<i+1)&(j-1<=y)&(y<j+1),2]
            if len(zz)<4:
                excluded[i,j]='sparse'
                reasons['sparse']+=1
                continue
            low,mid,high=np.percentile(zz,[10,50,90])
            if high-low>.300000001:
                excluded[i,j]='spread'
                reasons['spread']+=1
                continue
            if candidate in ('b','c') and not crop.covers(cell):
                excluded[i,j]='edge'
                reasons['source_boundary']+=1
                continue
            expected[i,j]=len(zz)
            reasons['eligible']+=1
            if not crop.covers(cell):
                ratio=crop.intersection(cell).area/4
                partial.append([i,j,rounded(ratio)])
                ratios.append(ratio)
    observed={(x,y):n for x,y,*_,n in rows}
    exception=[]
    if candidate=='a' and expected.get((25,-61))==26 and (25,-61) not in observed:
        del expected[25,-61]
        exception.append([25,-61,26])
    assert expected==observed,(set(expected.items())-set(observed.items()),set(observed.items())-set(expected.items()))
    return dict(exclusions=[[x,y,tag] for (x,y),tag in sorted(excluded.items())],full=len(rows),reasons=dict(reasons),precision_miss=exception,partial=partial,below_half=sum(x<.5 for x in ratios),
                outside_area=rounded(sum((1-r)*4 for r in ratios)),minimum_fraction=min(map(rounded,ratios),default=1))


def evaluate(cache,version,out):
    assert version in ('a','b','c')
    meta=cache/'r1r/returns/inputs.json'
    locks=read(PRIOR/'verification/design.json')['pins']
    assert pin(meta)==locks['inputs'] and pin(EYES/'4920.json')==locks['4920']
    poses=read(EYES/'4920.json')['locations']
    indices=read(PRIOR/'terrain/indices.json')
    legacy=read(PRIOR/'terrain/b.json')
    path=HERE.parent/'grid'/(version+'.json')
    geometry=read(path)
    all_data={}
    result=dict(public=False,approved=False,version=version,design=pin(HERE/'design.json'),source=pin(path),areas={})
    for slug,profile in read(meta)['areas'].items():
        p,records=source(cache,slug,profile)
        views={k:v for k,v in poses.items() if v['pose']['area']==slug}
        boundary=region(views,records,indices[slug])
        old,wide=masks(views,p)
        counts=np.sum(list(old.values()),axis=0)
        x,y=split(p,counts>0)
        rows=geometry[slug]
        surface=Surface(rows)
        train=p[~(x|y)]
        if version=='c':
            boundary,train,extra=recover(cache,slug,boundary,views,records,indices[slug],p,surface)
            result['extension']=pin(HERE/'extension.json')
            result['geometry']=pin(HERE/'c_geometry.json')
            result.setdefault('recovery',{})[slug]=extra
        audit=grid_audit(boundary,train,rows,version)
        if version=='c':
            assert audit['exclusions']==sorted(read(HERE.parent/'grid/limitsC.json')[slug])
        if version=='b':
            assert audit['exclusions']==sorted(read(HERE.parent/'grid/limits.json')[slug])
        z=surface.heights(p[:,:2])
        print(slug,len(rows),len(audit['partial']),audit['below_half'],audit['outside_area'],audit['minimum_fraction'],surface.edges(),score(z[y&wide],p[y&wide,2]))
        multiple=x&(counts>1)
        block=result['areas'][slug]=dict(audit=audit,edges=surface.edges(),poses={},
              repeat=score(z[multiple],p[multiple,2]),earlier_unique=int(sum(x&(counts>0))))
        all_data.setdefault('repeat',[]).append(np.column_stack([z[multiple],p[multiple,2]]))
        for name,m in [('X',x),('Y',y)]:
            take=m&wide
            block[name]=dict(population=int(m.sum()),score=score(z[take],p[take,2]))
            all_data.setdefault(name,[]).append(np.column_stack([z[take],p[take,2]]))
        for key,v in views.items():
            obs,rot=frame(v['pose'])
            mask=old[key]&x
            uv=(p[mask,:2]-obs)@rot
            prior=Surface(legacy[key],legacy=True).heights(uv)
            cur=surface.heights(p[mask,:2])
            assert np.array_equal(z[mask],cur,equal_nan=True)
            delta=compare(prior,cur,p[mask,2])
            all_data.setdefault('prior',[]).append(np.column_stack([prior,cur,p[mask,2]]))
            block['poses'][key]=dict(eye=rounded(surface.heights(obs[None,:])[0]),comparison=delta)
    result['scores']={name:(compare if name=='prior' else score)(*np.vstack(groups).T) for name,groups in all_data.items()}
    print(result['scores'])
    out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


def recover(cache,slug,boundary,views,records,idx,p,surface):
    path=cache/'r1t/wide'/(slug+'.npy')
    new=np.load(path,allow_pickle=False)
    assert (new[:,3]==2).all()
    grid,_,buildings=region(views,records,idx,4)
    guard=grid.buffer(3)
    new=new[:,:3]
    old_clip=contains_xy(guard,*p[:,:2].T)
    in_previous=contains_xy(boundary[1],*new[:,:2].T)
    assert contains_xy(guard,*new[:,:2].T).all()
    assert Counter(map(tuple,p[old_clip]))==Counter(map(tuple,new[in_previous]))
    original,_=masks(views,new)
    x,y=split(new,np.any(list(original.values()),axis=0))
    eligible=contains_xy(grid,*new[:,:2].T)&~in_previous
    extra=dict(source=pin(path),full=len(new),common=int(old_clip.sum()),new=int(sum(~in_previous)))
    for label,mask in [('extra_X',x),('extra_Y',y)]:
        test=new[eligible&mask]
        z=surface.heights(test[:,:2])
        extra[label]=score(z,test[:,2])
        errors=z-test[:,2]
        extra[label]['flagged_cells']=[[int(2*(u//2)+1),int(2*(v//2)+1),rounded(e)] for (u,v,_),e
                                       in zip(test,errors,strict=True) if np.isfinite(e) and abs(e)>.200000001]
    published=read(HERE.parent/'grid/recovered.json')[slug]
    assert published['sha256']==pin(path) and published['matched']==extra['common']
    assert published['east']==sum(x) and published['north']==sum(y)
    return (grid,guard,buildings),new[~(x|y)],extra


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
