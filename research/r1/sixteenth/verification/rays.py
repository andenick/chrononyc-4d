"""Double-precision two-sided first-hit renderer for the R1P isolated controls."""
from pathlib import Path
from hashlib import sha256
from datetime import date
from functools import lru_cache
import math,sys,json
import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]/'scripts'))
from r1_pilots_bounds import arrays

W,H=720,480
read=lambda f:json.loads(f.read_bytes())
sha=lambda b:sha256(b).hexdigest()
PLAN=read(HERE/'design.json')


def unpack(rgb):
    return rgb.astype(np.int32)@np.array([65536,256,1],np.int32)


def extrude(r):
    parts=[]
    for outer,*holes in r['parts']:
        p=Polygon(outer,holes)
        assert p.is_valid and p.area>0
        cap=constrained_delaunay_triangles(p)
        assert abs(sum(t.area for t in cap.geoms)-p.area)<1e-6
        for t in cap.geoms:
            for z in (0,r['height']):
                parts.append([(*xy,z) for xy in list(t.exterior.coords)[:3]])
        for ring in (p.exterior,*p.interiors):
            xy=list(ring.coords)
            for a,b in zip(xy,xy[1:]):
                c,e=(*a,r['height']),(*b,r['height'])
                parts.extend([[(*a,0),(*b,0),e],[(*a,0),e,c]])
    return np.asarray(parts,float)


@lru_cache(None)
def source(root,area):
    f=root/'review'/area/'scene.json'
    assert sha(f.read_bytes())==PLAN['scenes'][area]
    doc=read(f)
    assert not doc['public'] and doc['slug']==area and not doc['registration_accepted']
    result={}
    for bn in PLAN['subjects'][area]:
        r,=[r for r in doc['records'] if r.get('bin')==bn]
        result[bn]=r
    return result


@lru_cache(None)
def load(root,area,bn):
    r=source(root,area)[bn]
    if bn in ('2009865','3029665'):
        if bn=='2009865':
            path,pin=r['mesh'],r['mesh_sha256']
        else:
            study,=[p for p in r['studies'] if p['year']==1941]
            path,pin=study['path'],study['sha256']
        data=(root/path).read_bytes()
        assert sha(data)==pin
        xyz=np.concatenate([p.astype(float)[:,[0,2,1]][faces]*[1,-1,1] for p,faces,_ in arrays(data)])
    else:
        assert not r.get('mesh')
        path=None
        pin=sha(json.dumps([r['parts'],r['height']],separators=(',',':')).encode())
        xyz=extrude(r)
    info=dict(uid=r['id'],path=path,source_hash=pin,triangles=len(xyz),
              bounds=[op(xyz,axis=(0,1)).round(6).tolist() for op in (np.min,np.max)],
              dossier_height=r['height'])
    return info,xyz


def objects(root,q):
    area=q['area']
    admitted={bn for bn,start in PLAN['subjects'][area].items()
              if date.fromisoformat(start)<=date.fromisoformat(q['date'])<=date(2026,12,31)}
    shapes=[]
    groups={}
    for row in q['rows']:
        bn=row['bin']
        code=row['code']
        if bn not in admitted or type(code)!=int or not 0<code<2**24 or code in groups:
            raise ValueError('Unexpected row/date/code')
        info,raw=load(root,area,bn)
        if row['id']!=info['uid'] or (row.get('path') or None)!=info['path']:
            raise ValueError('Wrong dated model')
        shapes.append((code,raw))
        groups[code]=bn
        admitted.remove(bn)
    return shapes,groups,sorted(admitted)


def normalized(v):
    n=np.linalg.norm(v)
    assert np.isfinite(n) and n>1e-10
    return v/n


def basis(q):
    eye=np.asarray(q['eye'],float)
    axis=normalized(np.asarray(q['target'],float)-eye)
    right=normalized(np.cross(axis,np.asarray(q['up'],float)))
    vertical=np.cross(right,axis)
    return eye,np.array([right,vertical,axis]).T


def clip(t,near):
    """Conservative projection box for triangles crossing the near plane."""
    out=[]
    for i,b in enumerate(t):
        a=t[i-1]
        if (a[2]<near)!=(b[2]<near):
            out.append(a+(near-a[2])/(b[2]-a[2])*(b-a))
        if b[2]>=near:out.append(b)
    return np.asarray(out)


def render(q,objects,near=.10,far=2000):
    eye,rot=basis(q)
    assert q['hfov'] in (0,55)
    ortho=q['hfov']==0
    step=q['width']/W if ortho else math.tan(math.radians(q['hfov']*.5))*2/W
    assert step>0
    depth=np.full((H,W),np.inf)
    ids=np.zeros((H,W),np.int32)
    # Orthographic rays start in the image plane and point forward. For
    # perspective, directions are deliberately unnormalized so t = forward depth.
    xs=(np.arange(W)+.5-W/2)*step
    ys=(H/2-.5-np.arange(H))*step
    for code,xyz in objects:
        vertices=(xyz-eye)@rot
        x,y,z=vertices.transpose((2,0,1))
        keep=(z>=near).any(1)&(z<=far).any(1)
        for dim,extent in [(x,W),(y,H)]:
            limit=step*extent*.5*(1 if ortho else z)
            keep&=(dim<=limit).any(1)&(dim>=-limit).any(1)
        for tri in vertices[keep]:
            points=clip(tri,near) if tri[:,2].min()<near else tri
            coords=points[:,:2] if ortho else points[:,:2]/points[:,2,None]
            coords=coords*[1/step,-1/step]+[W/2,H/2]
            left,top=np.maximum(np.floor(coords.min(0)).astype(int),0)
            right,bottom=np.minimum(np.ceil(coords.max(0)).astype(int),[W,H])
            if left>=right or top>=bottom:continue
            x=xs[left:right]
            y=ys[top:bottom,None]
            a,b,c=tri
            e,f=b-a,c-a
            n=np.cross(e,f)
            nn=n@n
            if nn<1e-22:continue
            # Independent ray/plane intersection, followed by the triangle's
            # edge-coordinate test. No browser camera matrix is consumed.
            with np.errstate(divide='ignore',invalid='ignore'):
                if ortho:
                    t=(n@a-n[0]*x-n[1]*y)/n[2]
                    vx=x-a[0]
                    vy=y-a[1]
                else:
                    t=(n@a)/(n[0]*x+n[1]*y+n[2])
                    vx=x*t-a[0]
                    vy=y*t-a[1]
                vz=t-a[2]
                u=np.cross(f,n)/nn
                v=np.cross(n,e)/nn
                s=u[0]*vx+u[1]*vy+u[2]*vz
                r=v[0]*vx+v[1]*vy+v[2]*vz
                inside=(s>=-1e-10)&(r>=-1e-10)&(s+r<=1+1e-10)
            window=np.s_[top:bottom,left:right]
            dst=depth[window]
            hit=inside&(t>=near)&(t<=far)&(t<dst)
            dst[hit]=t[hit]
            ids[window][hit]=code
    depth[ids==0]=0
    return ids,np.floor(1000*depth+.5).astype(np.int32)
