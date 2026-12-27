"""Read only the declared public packets. Output remains private."""
import hashlib
import json
from pathlib import Path
import sys
import laspy
import numpy as np
from pyproj import Transformer
from shapely import Polygon, contains_xy, union_all

HERE = Path(__file__).resolve().parent
DESIGN = json.loads((HERE/'design.json').read_text())
AREAS = DESIGN['areas']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(directory, layer, out):
    assert layer in ('4920','9306')
    if (HERE/'receipts.json').exists():
        receipts = json.loads((HERE/'receipts.json').read_text())
    else:
        receipts = [json.loads(f.read_text()) for f in sorted(directory.glob('L'+layer+'_*.json'))]
    chunks = []
    for receipt in receipts:
        if not receipt['key'].startswith('L'+layer+'_'):
            continue
        path = directory/receipt['key']
        assert sha(path)==receipt['sha256']
        f = laspy.read(path)
        assert len(f.points)==receipt['count']
        a = np.column_stack([f.x, f.y, f.z, f.gps_time, f.classification, f.return_number,
                             f.number_of_returns, f.withheld, f.point_source_id])
        for spec in AREAS.values():
            x,y,r,t = spec['window']
            mask = ((a[:,0]>=x)&(a[:,0]<=r)&(a[:,1]>=y)&(a[:,1]<=t)&
                    (a[:,2]>=-3)&(a[:,2]<=120)&(a[:,7]==0))
            chunks.append(a[mask])
    points = np.concatenate(chunks)
    print(layer, points.shape)
    assert not out.resolve().is_relative_to(HERE.parents[3])
    np.save(out/(layer+'.npy'), points)


def scene(full, slug):
    sc = json.loads((full/'review'/slug/'scene.json').read_bytes())
    row, = (r for r in sc['records'] if r.get('bin')==AREAS[slug]['bin'])
    footprint = union_all([Polygon(poly[0],poly[1:]) for poly in row['parts']])
    return sc, row, footprint


def local(points, sc):
    x,y,r,t = sc['box']
    a,b,c,d = sc['extent']
    slug = sc['slug']
    mask = points[:,0]>590000 if slug=='charlotte_st' else points[:,0]<590000
    p = points[mask].copy()
    inverse = Transformer.from_crs(6347,4326,always_xy=True).transform
    project = Transformer.from_crs(4326,sc['crs'],always_xy=True).transform
    u,v = project(*inverse(p[:,0],p[:,1]))
    p[:,0] = x+(u-a)*(r-x)/(c-a)
    p[:,1] = y+(v-b)*(t-y)/(d-b)
    return p


def inside(q, polygon):
    return contains_xy(polygon,q[:,0],q[:,1])


def samples(p, footprint):
    ground = p[p[:,4]==2]
    ground = ground[inside(ground,footprint.buffer(6)) & ~inside(ground,footprint)]
    roof = p[(p[:,4]==1)&(p[:,5]==1)&inside(p,footprint)].copy()
    roof[:,2] -= np.median(ground[:,2])
    return ground, roof


if __name__ == '__main__':
    extract(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
