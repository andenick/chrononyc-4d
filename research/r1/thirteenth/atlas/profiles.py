"""Measure roof bands relative to grade in two dated, pre-existing airborne collections."""
from hashlib import sha256
import sys
from pathlib import Path
import json
import laspy
import numpy as np
import shapely as sh
from plan import ROOT, SITES, FRONTS, records, build


def points(rows, scratch, site, offset):
    chunks = []
    for f in rows:
        path = scratch / (f['cache']+'-atlas') / f['id']
        assert sha256(path.read_bytes()).hexdigest() == f['sha256'], f['id']
        with laspy.open(path) as handle:
            if any(handle.header.maxs[i] < offset[i]-200 or
                   handle.header.mins[i] > offset[i]+200 for i in [0,1]):
                continue
            cloud = handle.read()
        x,y = cloud.x-offset[0], cloud.y-offset[1]
        ok = (np.abs(x)<200) & (np.abs(y)<200) & (np.asarray(cloud.withheld)==0)
        chunks.append(np.column_stack((x, y, cloud.z, cloud.classification, cloud.return_number, cloud.gps_time))[ok])
    return np.vstack(chunks).T


def level(values):
    n = len(values)
    if n < 10:
        return dict(n=n, median=None)
    p10, med, p90 = np.quantile(values,[.1,.5,.9])
    return dict(n=n, median=round(float(med),3), p10=round(float(p10),3), p90=round(float(p90),3))


def sample(pointset,rec,edges,walls):
    x,y,z,cls,ret,t = pointset
    b = rec['bin']
    assert len(rec['parts'])==len(rec['parts'][0])==1
    poly = sh.Polygon(rec['parts'][0][0])
    assert poly.is_valid
    inside = sh.contains_xy(poly, x, y)
    ground = (cls==2) & ~inside & sh.contains_xy(poly.buffer(8),x,y)
    assert ground.sum()>=10
    grade = float(np.median(z[ground]))
    upper = inside & np.isin(cls,[1,6]) & (ret==1)
    xy = np.column_stack((x[upper],y[upper]))
    h = z[upper]-grade
    inset = sh.contains_xy(poly.buffer(-1.5),*xy.T)
    def strip(r,wall):
        line = np.array(r['line'])
        a, d = line[0], line[-1]-line[0]
        length = float(np.linalg.norm(d))
        assert abs(sh.LineString(line).length-length)<.001
        u = d/length
        w = (xy-a)@u
        depth = abs((xy-a)@np.array([-u[1],u[0]]))
        cut, hi = (1.5,3) if wall else (.2*length,4)
        ok = (w>=cut)&(w<=length-cut)&(depth>=1.5)&(depth<=hi)
        return dict(length=round(length,3),**level(h[ok]))
    return dict(ground=level(z[ground]), gps=[float(t[upper].min()),float(t[upper].max())],
                full=level(h),inset=level(h[inset]),
                street={r['name']:strip(r,False) for r in edges if r['bin']==b},
                contact={r['other' if b==r['bin'] else 'bin']:strip(r,True)
                         for r in walls if b in [r['bin'],r['other']]})


def run(pack,scratch):
    data = build(pack)
    assert json.dumps(data)==json.dumps(json.loads((ROOT/'plan.json').read_bytes()))
    keep = set(FRONTS)|{r['other'] for r in data['contacts']}
    nodes = json.loads((ROOT/'nodes.json').read_bytes())
    out = {}
    for site in SITES:
        rows,s = records(pack,site)
        offset = np.subtract(s['extent'][:2],s['box'][:2])
        for n in ['9306','4920']:
            cloud = points([r for r in nodes if r['id'].startswith('L'+n+'_')],scratch,site,offset)
            for r in rows:
                if r['bin'] in keep:
                    item = out.setdefault(r['bin'],{k:r[k] for k in ('id','height','bbl','built','address')})
                    item[n] = sample(cloud,r,data['returns'],data['contacts'])
    return dict(targets=out,public=False,accepted=False)


if __name__=='__main__':
    print(json.dumps(run(*map(Path,sys.argv[1:])),indent=2))
