"""Independent right-handed perspective projection and two-sided ray/depth tests."""
from poses import *
from types import SimpleNamespace
from collections import Counter
from geometry import Geometry

def basis(q,high):
    eye=np.array(q['eye'])
    aim=np.array(q['target'])
    if high:aim[2]=q['studyZ']
    unit=lambda a:a/np.linalg.norm(a)
    front=unit(aim-eye)
    right=unit(np.cross(front,[0,0,1]))
    up=np.cross(right,front)
    return eye,np.array([right,up,front]).T


def crop(poly,near):
    out=[]
    for a,b in zip(poly,[*poly[1:],poly[0]]):
        if a[2]>=near:out.append(a)
        if (a[2]>=near)!=(b[2]>=near):
            out.append(a+(b-a)*(near-a[2])/(b[2]-a[2]))
    return out


def project(site,q,high=False,width=120,near=.10,far=2000,with_solo=False):
    g=site.model
    p,basis3=basis(q,high)
    fov=math.tan(math.radians(27.5))
    h=2*width//3
    f=width/2/fov
    verts=(g.tris-p)@basis3
    x,y,z=verts.transpose(2,0,1)
    keep=np.any(z>near,axis=1)&np.any(z<far,axis=1)
    for axis,k in [(x,fov),(y,fov/1.5)]:
        keep&=(axis<=z*k).any(1)&(axis>=-z*k).any(1)
    depths=np.zeros((h,width))
    hits=np.full((h,width),-1)
    target=np.zeros((h,width),bool)
    ident=uid(site.d,q['bin'])['id']
    for idx in np.nonzero(keep)[0]:
        tri=verts[idx]
        poly=crop(tri,near) if (tri[:,2]<near).any() else tri
        for i in range(1,len(poly)-1):
            t=np.array([poly[0],poly[i],poly[i+1]])
            inv=1/t[:,2]
            u,v=(t[:,:2]*inv[:,None]*[f,-f]+[width/2-.5,h/2-.5]).T
            l=max(0,math.ceil(min(u)));r=min(width-1,math.floor(max(u)))
            a=max(0,math.ceil(min(v)));b=min(h-1,math.floor(max(v)))
            if r<l or b<a:continue
            det=(v[1]-v[2])*(u[0]-u[2])+(u[2]-u[1])*(v[0]-v[2])
            if abs(det)<1e-10:continue
            xs=np.arange(l,r+1)-u[2];ys=np.arange(a,b+1)[:,None]-v[2]
            s=((v[1]-v[2])*xs+(u[2]-u[1])*ys)/det
            t0=((v[2]-v[0])*xs+(u[0]-u[2])*ys)/det
            w=1-s-t0
            depth=s*inv[0]+t0*inv[1]+w*inv[2]
            mask=(s>=0)&(t0>=0)&(w>=0)&(depth>=1/far)
            window=np.s_[a:b+1,l:r+1]
            if g.ids[idx]==ident:target[window]|=mask
            sub=depths[window]
            take=mask&(depth>sub)
            sub[take]=depth[take]
            hits[window][take]=idx
    ids=np.array(g.ids+[''])
    visible=(ids==ident)[hits]
    blockers=Counter(ids[hits[target&~visible]].tolist())
    core=g.hits(SimpleNamespace(ray=lambda uv:(p,basis3[:,2])),[.5,.5])
    ray=core[0] if core else None
    foreign=next((t for t in core if t[0]!=ident),None)
    idx=np.where(visible)
    details=dict(target_fraction=round(float(visible.mean()),5),
                projected_fraction=round(float(target.mean()),5),
                bounds=[int(fn(a)) for fn in (np.min,np.max) for a in idx[::-1]] if visible.any() else None,
                blockers=dict(blockers),first=ray[0] if ray else None,first_point=ray[1].round(4).tolist() if ray else None,
                foreign=foreign[0] if foreign else None)
    return (details,visible,target) if with_solo else (details,visible)


def evaluate(site,q):
    x,y=site.geo(q['eye'])
    lon,lat=site.geo(q['target'])
    a,b,dist=geod.inv(lon,lat,x,y)
    p=Point(q['eye'][:2])
    return dict(eye_wgs84=[x,y],target_wgs84=[lon,lat],bearing=a%360,distance_m=dist,
                nearest_mass_m=p.distance(site.masses),surface=site.surface(q['eye']),
                level=project(site,q)[0],study=project(site,q,True)[0])


if __name__=='__main__':
    root,curbs,out=map(Path,sys.argv[1:])
    assert not out.resolve().is_relative_to(HERE.parents[3])
    proposals=read(HERE/'choices.json')['alternatives']
    indices={'2009865':1,'2010278':0,'3029665':1,'1078701':0}
    recommendations={}
    result={}
    for slug,subjects in C.items():
        site=Site(root,curbs,slug)
        alt=[]
        for bn in subjects:
            eye,target,note=proposals[bn]
            if bn in indices:
                eye,target=read(HERE/'revisions.json')['candidates'][bn][indices[bn]]
            if bn=='3029665':note='Sidewalk study toward the plaza. Steps and portal depth unverified.'
            q=site.pose(bn,eye,target,subjects[bn][0],'alternative',note)
            alt.append(q)
        recommendations[slug]=alt
        result[slug]=dict(hashes=site.hashes,rows=[])
        for q in alt+site.controls():
            test=evaluate(site,q)
            print(q['bin'],q['kind'],q['surface'],[(test[m]['first'],test[m]['target_fraction'],test[m]['bounds']) for m in ('level','study')],flush=True)
            result[slug]['rows'].append(dict(pose=q,**test))
    rejected={k:[dict(r['pose'],note=read(HERE/'comments.json')[r['pose']['bin']]) for r in a['rows']
                 if r['pose']['note']=='Envelope center'] for k,a in result.items()}
    for name,data in [('measures',result),('poses',recommendations),('rejected',rejected)]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2,default=float)+'\n')
