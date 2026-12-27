"""Measured street fronts on the R1K geometry. No change to the underlying scenes."""
from pathlib import Path
from hashlib import sha256
from math import dist
import json
import sys

import laspy
import numpy as np
import shapely

ROOT = Path(__file__).resolve().parent


def get_returns(paths):
    chunks = []
    for path in paths:
        cloud = laspy.read(path)
        valid = (np.asarray(cloud.withheld) == 0)
        chunks.append(np.column_stack((cloud.x, cloud.y, cloud.z,
                                       cloud.classification, cloud.return_number))[valid])
    return np.vstack(chunks)


def compare(scene_path, evidence, previous):
    scene = json.loads(scene_path.read_bytes())
    assert scene['slug'] == 'union_square' and scene['crs'] == 32618
    assert not scene['registration_accepted'] and not scene['public']
    records = {f['bin']: f for f in scene['records'] if f.get('bin')}
    manifest = json.loads((ROOT/'returns.json').read_bytes())
    files = []
    for row in manifest:
        path = (previous if row['cache'] == 'r1h' else evidence) / row['id']
        assert sha256(path.read_bytes()).hexdigest() == row['sha256']
        files.append(path)
    x, y, z, cls, ret = get_returns(files).T
    x -= scene['extent'][0] - scene['box'][0]
    y -= scene['extent'][1] - scene['box'][1]
    targets = json.loads((ROOT/'fronts.json').read_bytes())['frames']
    observed = []
    for p in targets:
        rec = records[p['bin']]
        assert rec['address'] == str(p['no']) + ' UNION SQUARE'
        ring = rec['parts'][0][0]
        a,b = [ring[j] for j in p['vertices']]
        w = dist(a,b)
        mid = np.mean([a,b],axis=0)
        ux,uy = (np.array(b)-a)/w
        along = ux*(x-mid[0]) + uy*(y-mid[1])
        depth = uy*(mid[0]-x) + ux*(y-mid[1])
        shape = shapely.Polygon(ring)
        assert shape.contains(shapely.Point(mid[0]-3*uy, mid[1]+3*ux))
        ground = z[(cls==2)&(depth<=-2)&(depth>=-12)&(abs(along)<w/2+2)]
        roof = (ret==1)&((cls==1)|(cls==6))&shapely.contains_xy(shape,x,y)
        front = z[roof&(depth>=1.5)&(depth<=7.5)&(abs(along)<w/4)]
        assert len(ground) and len(front)
        datum = np.median(ground)
        pxh = p['ground']-p['top']
        pxw = p['x'][1]-p['x'][0]
        row = dict(no=p['no'], bin=p['bin'], bbl=rec['bbl'], id=rec['id'],
                   date_field=rec['built'], height=rec['height'], endpoints=[a,b],
                   width=round(w,4), pxh=pxh, pxw=pxw,
                   aspect=round(pxh/pxw,3), model_aspect=round(rec['height']/w,3),
                   aspect_range=[round((pxh-40)/(pxw+24),3),round((pxh+40)/(pxw-24),3)],
                   ground_n=len(ground), ground_median=round(float(datum),3), front_n=len(front),
                   front_p10_50_90=np.round(np.percentile(front-datum,[10,50,90]),2).tolist(),
                   inside_n=int(roof.sum()), inside_p90=round(float(np.percentile(z[roof]-datum,90)),2))
        observed.append(row)
    return dict(public=False,accepted=False,scene=sha256(scene_path.read_bytes()).hexdigest(),
                profile=sha256((ROOT/'fronts.json').read_bytes()).hexdigest(), rows=observed)


if __name__ == '__main__':
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2))
