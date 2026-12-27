"""Independent scene-space tests. Use disk GLBs and coordinates, never the browser target list."""
from pathlib import Path
import json
import math
import struct
import numpy as np
from scipy.spatial.transform import Rotation
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon

from harness import digest,footprint

SNAPSHOT='2026-12-26'
HELD={'bldg_bx_b2965_2117970','bldg_bx_b2977_2088011','bldg_bx_b2965_2127567',
      'bldg_bk_b1183_3029669','bldg_bk_mt_prospect_reservoir_1856',
      'bldg_bk_gap_mckim_columns_1901','bldg_bk_gap_bailey_fountain_1932'}


def usable(r):
    if r['id'] in HELD or r['kind'] in ('historic','proxy'):
        return False
    if r.get('start'):
        return r['start']<=SNAPSHOT<=r['stop']
    return True


def glb(path,sha):
    assert digest(path)==sha
    raw=path.read_bytes()
    magic,version,total,length,kind=struct.unpack_from('<5I',raw)
    assert (magic,version,total,kind)==(0x46546C67,2,len(raw),0x4e4f534a)
    doc=json.loads(raw[20:20+length])
    assert doc['nodes']==[dict(mesh=0)]
    def arr(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride') and v['buffer']==0
        form={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'VEC3':3,'SCALAR':1}[a['type']]
        offset=28+length+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,dtype=form,count=a['count']*n,offset=offset).reshape(-1,n)
    for p in doc['meshes'][0]['primitives']:
        xyz=arr(p['attributes']['POSITION']).astype(float)
        assert p.get('mode',4)==4
        # The source GLB convention is [east, up, -north].
        enu=xyz[:,[0,2,1]]*[1,-1,1]
        indices=arr(p['indices']).reshape(-1,3) if 'indices' in p else np.arange(len(enu)).reshape(-1,3)
        yield enu[indices]


def prism(polygon,lo,hi):
    faces=[]
    for tri in constrained_delaunay_triangles(polygon).geoms:
        for h in (lo,hi):
            faces.append([[*v,h] for v in list(tri.exterior.coords)[:3]])
    for ring in (polygon.exterior,*polygon.interiors):
        for a,b in zip(ring.coords, list(ring.coords)[1:]):
            faces.append([[*a,lo],[*b,lo],[*b,hi]])
            faces.append([[*a,lo],[*b,hi],[*a,hi]])
    return np.asarray(faces,float)


def plinth(pt):
    theta=math.radians(28)
    ux,uy=np.array([math.sin(theta),math.cos(theta)]),np.array([-math.cos(theta),math.sin(theta)])
    for length,width,z0,z1 in ((5.1816,2.9718,0,.254),(4.572,2.3622,.254,3.9624)):
        yield prism(Polygon([np.array(pt)+i*length/2*ux+j*width/2*uy
                            for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]),z0,z1)


def shapes(root,r,phase=True):
    if r.get('mesh'):
        path,sha=r['mesh'],r['mesh_sha256']
        if phase and r.get('studies'):
            variant=r['studies'][-1]
            path,sha=variant['path'],variant['sha256']
        yield from glb(root/path,sha)
    elif r['id']=='6rrm-vxj9-1676-0':
        yield from plinth(r['point'])
    elif r.get('point'):
        yield prism(footprint(r),0,0)
    else:
        for rings in r['parts']:
            yield prism(Polygon(rings[0],rings[1:]),0,r.get('height') or 0)


class Geometry:
    def __init__(self,root,scene,phase=True):
        meshes=[]
        self.ids=[]
        for r in scene['records']:
            if usable(r):
                for a in shapes(root,r,phase):
                    if a.size:
                        self.ids.extend([r['id']]*len(a))
                        meshes.append(a)
        self.tris=np.concatenate(meshes)+[0,0,.08]

    def hits(self,cam,frac):
        origin,ray=cam.ray(frac)
        # Möller–Trumbore, two-sided, closest nonnegative distance in world units.
        a,b,c=self.tris.transpose(1,0,2)
        e,f=b-a,c-a
        cross=np.cross(ray,f)
        dot=lambda x,y:np.sum(x*y,axis=1)
        det=dot(e,cross)
        vec=origin-a
        q=np.cross(vec,e)
        with np.errstate(divide='ignore',invalid='ignore'):
            u=dot(vec,cross)/det
            v=dot(q,ray)/det
            t=dot(q,f)/det
            mask=(np.abs(det)>1e-9)&(u>=0)&(v>=0)&(u+v<=1)&(t>0)
        order=np.flatnonzero(mask)[np.argsort(t[mask])]
        return [(self.ids[i],origin+t[i]*ray)for i in order]


class Camera:
    def __init__(self,raw):
        self.origin=np.asarray(raw['xyz'])
        self.rotation=Rotation.from_quat(raw['quaternion']).as_matrix()
        self.proj=np.asarray(raw['projection']).reshape(4,4).T
        self.inv=np.linalg.inv(self.proj)
        target=np.asarray(raw['target'])
        self.error=math.dist(self.screen(target),(.5,.5))
        assert self.error<1e-6
        assert abs(np.linalg.norm(raw['quaternion'])-1)<1e-6

    def screen(self,xyz):
        v=self.rotation.T@(np.array(xyz)-self.origin)
        q=self.proj@np.r_[v,1.]
        return np.array([.5+.5*q[0]/q[3],.5-.5*q[1]/q[3]])

    def ray(self,frac):
        q=self.inv@[2*frac[0]-1,1-2*frac[1],-1,1]
        t=self.inv@[2*frac[0]-1,1-2*frac[1],1,1]
        a=self.rotation@(q[:3]/q[3])+self.origin
        b=self.rotation@(t[:3]/t[3])+self.origin
        return a,(b-a)/np.linalg.norm(b-a)
