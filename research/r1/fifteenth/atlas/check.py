"""Recheck three independent locator predictions against private R1N C input."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import laspy
import numpy as np
import shapely as sh
from PIL import Image
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent


def load(k):
    return json.loads((ROOT / (k + '.json')).read_bytes())


def pin(path):
    return sha256(path.read_bytes()).hexdigest()


def poly(r):
    p, = r['parts']
    return sh.Polygon(p[0], p[1:])


def roof(paths, off, shell):
    court = sh.Polygon(shell.interiors[0])
    report = {}
    for layer, count in [('4920', 10), ('9306', 25)]:
        series = [p for k, p in paths.items() if k.startswith('L'+layer+'_')]
        assert len(series) == count
        rows = []
        for p in series:
            pts = laspy.read(p)
            ok = ((np.asarray(pts.withheld) == 0) & (pts.return_number == 1)
                  & np.isin(pts.classification, (1, 6, 2)))
            x, y = pts.x - off[0], pts.y - off[1]
            keep = ok & sh.contains_xy(sh.Polygon(shell.exterior), x, y)
            rows.append(np.column_stack((x, y, pts.z))[keep])
        x, y, z = np.vstack(rows).T
        item = {}
        for k, geom in [('solid', shell), ('void', court)]:
            v = z[sh.contains_xy(geom.buffer(-1.5), x, y)]
            item[k] = {'n': len(v), 'z10_50_90_m': np.round(
                np.quantile(v, [.1, .5, .9]), 3).tolist() if len(v) else []}
        drop = (item['solid']['z10_50_90_m'][1] - item['void']['z10_50_90_m'][1]
                if min(item[k]['n'] for k in ('solid', 'void')) >= 10 else None)
        item['drop_m'] = round(drop, 3) if drop is not None else None
        item['meets_screen'] = drop is not None and drop >= 4
        report[layer] = item
    return report


def compute(scratch):
    plan = load('design')
    pack = scratch / 'r1n/c/pack'
    paths = {}
    for item in load('receipts'):
        src = scratch / item['cache'] / item['key']
        assert pin(src) == item.get('local_sha256', item['sha256']), src
        paths[item['key']] = src
    ap = json.loads(paths['AP'].read_bytes())
    assert {p['addresspointid'] for p in ap} == {'11582', '355007', '353127', '11150'}
    assert {p['buildingid'] for p in json.loads(paths['HPD'].read_bytes())} == {'417204', '419300'}
    tf = Transformer.from_crs(4326, 32618, always_xy=True)
    out = {}
    for test in plan['tests']:
        site, b = test['slug'], test['bin']
        path = pack / 'review' / site / 'scene.json'
        scene = json.loads(path.read_bytes())
        off = np.subtract(scene['extent'][:2], scene['box'][:2])
        x0, y0, x1, y1 = scene['box']
        rows = [r for r in scene['records'] if r.get('kind') == 'building']
        hit, = [r for r in rows if r['id'] == test['id']]
        assert hit['bin'] == b
        shape = poly(hit)
        p = sh.Point(test['point'])
        assert [r['id'] for r in rows if poly(r).contains(p)] == [test['id']]
        row = dict(scene=pin(path), built=hit['built'], area_m2=round(shape.area, 3),
                   clearance_m=round(p.distance(shape.boundary), 3), source_pixel_xy={})
        assert max(hit['built'], 1955 if b == '1017788' else 0)+1 == test['first_proxy']
        for year in plan['layers']:
            d = scene['images'][year]
            f = pack / d['path']
            assert pin(f) == d['sha256']
            with Image.open(f) as im:
                w, h = im.size
            row['source_pixel_xy'][year] = [
                [round((x-x0)*w/(x1-x0), 3), round((y1-y)*h/(y1-y0), 3)]
                for x, y in [test['point']] + test.get('negative', [])]
        if b == '1017788':
            a = np.array(shape.exterior.coords)
            axis = a[2] - a[0]
            axis /= np.linalg.norm(axis)
            row['extent_along_15_m'] = round(float(np.ptp(a@axis)), 3)
            row['rear_width_m'] = round(float(np.linalg.norm(a[4]-a[3])), 3)
            row['rear_depth_m'] = round(float(np.linalg.norm(a[4]-a[6])), 3)
        else:
            row['address_dist_m'] = {
                q['addresspointid']: round(shape.distance(sh.Point(
                    np.subtract(tf.transform(*q['the_geom']['coordinates']), off))), 3)
                for q in ap if q['bin'] == b}
        if 'negative' in test:
            hole, = shape.interiors
            void = sh.Polygon(hole)
            assert void.contains(shape.centroid)
            row['hole_m2'] = round(void.area, 3)
            row['negative_clearances_m'] = []
            for xy in test['negative']:
                q = sh.Point(xy)
                assert void.contains(q) and not any(poly(r).covers(q) for r in rows)
                row['negative_clearances_m'].append(round(q.distance(hole), 3))
            row['lidar'] = roof(paths, off, shape)
            readings = load('readings')['readings']
            assert [r['year'] for r in readings] == plan['layers']
            row['reading_offsets_m'] = {}
            for r in readings:
                y = r['year']
                if not r['xy']:
                    assert y == '1947'
                    continue
                w, h = scene['images'][y]['size']
                u, v = r['xy']
                dx = x0 + u*(x1-x0)/w - void.centroid.x
                dy = y1 - v*(y1-y0)/h - void.centroid.y
                row['reading_offsets_m'][y] = np.round(
                    [dx, dy, np.hypot(dx, dy)], 2).tolist()
        out[b] = row
    return out


if __name__ == '__main__':
    assert __debug__
    result = compute(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        assert result == load('results')
        print('Three locations, two negative picks, fifteen image addresses and both flights replayed.')
