"""Generate only the two optional modern profile trials. No GLB replacement."""
from collections import Counter
import numpy as np
import shapely as sh
from shapely.ops import split
from r1h_light import require


def build(row,spec):
    require(spec['eligible'] and row['bin'] in {'2010282','2010285'},'Unapproved target')
    (part,)=row['parts']
    (ring,)=part
    footprint=sh.Polygon(ring)
    center=np.array(spec['center'])
    normal=np.array(spec['axis'])
    along=np.array([-normal[1],normal[0]])
    ridge=sh.LineString([center+100*along,center-100*along])
    halves=split(footprint,ridge)
    require(len(halves.geoms)==2,'Ridge intersection')
    params=spec['params']['gable']
    def top(v):
        return round(params['ridge']-params['slope']*abs((np.array(v)-center)@normal),6)
    faces=[]
    for half in halves.geoms:
        for tri in sh.constrained_delaunay_triangles(half).geoms:
            a,b,c,_=sh.orient_polygons(tri).exterior.coords
            faces.append([(*v,top(v)) for v in (a,b,c)])
            faces.append([(*v,0.) for v in (c,b,a)])
        edge=list(sh.orient_polygons(half).exterior.coords)
        for a,b in zip(edge,edge[1:]):
            if max(abs((np.array(v)-center)@normal) for v in [a,b])<.00001:
                continue
            lo,hi=(*a,0.),(*b,0.)
            above,back=(*b,top(b)),(*a,top(a))
            faces.extend([[lo,hi,above],[lo,above,back]])
    xyz=np.round(np.array(faces),6)
    pairs=Counter((tuple(a),tuple(b)) for f in xyz for a,b in zip(f,np.roll(f,-1,axis=0)))
    require(all(count==1 and pairs[b,a]==1 for (a,b),count in pairs.items()),'Open mesh')
    require(len(set(p[0] for p in pairs))-len(pairs)//2+len(xyz)==2,'Euler characteristic')
    volume=sum(np.linalg.det(f) for f in xyz)/6
    expect=footprint.area*(params['ridge']-.25*params['slope']*spec['width'])
    require(abs(volume/expect-1)<.002,'Gable volume')
    return dict(xyz=xyz.ravel().tolist(),axis=spec['axis'],ridge=params['ridge'],volume=round(float(volume),4))
