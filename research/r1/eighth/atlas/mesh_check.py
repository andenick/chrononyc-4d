"""Independent barycentric test of the actual exported pavilion triangles."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from shapely.geometry import Polygon
from shapely import contains_xy, union_all

from profile import axes, models

D = Path(__file__).resolve().parent


def evaluate(points,verts):
    z = np.full(len(points),5.7)
    hit = np.zeros(len(points),dtype=int)
    surfaces = []
    for a,b,c in verts:
        mat = np.column_stack([b[:2]-a[:2],c[:2]-a[:2]])
        if abs(np.linalg.det(mat))<1e-8:
            continue  # upright face
        surfaces.append(Polygon([a[:2],b[:2],c[:2]]))
        beta,gamma = ((points-a[:2]) @ np.linalg.inv(mat).T).T
        ok = (beta>=-1e-7)&(gamma>=-1e-7)&(beta+gamma<=1+1e-7)
        z[ok] = np.maximum(z[ok],a[2]+beta[ok]*(b[2]-a[2])+gamma[ok]*(c[2]-a[2]))
        hit[ok] += 1
    return z,hit,surfaces


def compare(q,center,b,base,mesh,layer):
    inside = lambda f: contains_xy(f,q[:,0],q[:,1])
    mask = inside(b)
    core = inside(b.buffer(-.6))
    uv = axes(q[:,:2],center)
    z,hit,surfaces = evaluate(q[:,:2],mesh)
    hip = models(uv)['hip']
    outer = (~mask)&(hip>5.7)
    print(layer, 'triangles',len(mesh),'horizontal projections',len(surfaces),
          'union',union_all(surfaces).area,'sum',sum(s.area for s in surfaces),
          'spill',union_all(surfaces).difference(b).area,'building',b.area)
    for name,group in [('core',core),('edge',mask&~core),('whole',mask),
                       ('raised',mask&(hit>0)),('unmodeled',outer)]:
        if not np.any(group):
            continue
        values = q[group,2]-base
        error = abs(values-z[group])
        yield dict(layer=layer,band=name,n=len(error),returned_h50=round(float(np.median(values)),4),
                   mean_abs=round(float(error.mean()),4) if name!='unmodeled' else '',
                   median_abs=round(float(np.median(error)),4) if name!='unmodeled' else '',
                   p90_abs=round(float(np.percentile(error,90)),4) if name!='unmodeled' else '',
                   diff_over_1cm=int(np.sum(abs(z[group]-hip[group])>.01)) if name!='unmodeled' else '',
                   accepted=False)


def load(path):
    rec = next(r for r in json.loads(path.read_bytes())['areas']['union_square']['records']
               if str(r.get('bin'))=='1016108')
    print('hip vertices SHA256',hashlib.sha256(json.dumps(rec['hip'],separators=(',',':')).encode()).hexdigest())
    return np.array(rec['hip']).reshape(-1,3,3)
