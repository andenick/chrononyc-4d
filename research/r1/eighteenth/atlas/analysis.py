"""Offline R1R ground falsification and parcel size screening. No fit to historic imagery."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import laspy
import numpy as np
import shapely as sh
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parents[1]
TO_GRID = Transformer.from_crs(4326, 32618, always_xy=True)
FT = .3048


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def val(a):
    return np.round(a, 4).tolist()


def tax(s, cam, origin, geom):
    rows = sorted([r for r in read(s/'VAL') if r['bin'] == cam['bin']], key=lambda r: r['year'])
    assert len(rows) == 9
    assert len({tuple(sorted((k,v) for k,v in r.items() if k != 'year')) for r in rows}) == 1
    r = rows[0]
    lot, = (v for v in read(s/'TAX') if v['bbl'] == r['bble'])
    outer, = sh.geometry.shape(lot['the_geom']).geoms
    poly = sh.transform(sh.transform(outer, TO_GRID.transform, interleaved=False), lambda x: x-origin)
    c = np.array(poly.exterior.coords)
    area = poly.area/FT**2
    out = dict(first=r, through=rows[-1]['year'], lengths_ft=val(np.linalg.norm(np.diff(c,axis=0),axis=1)/FT),
               area_ft2=val(area), footprint_ft2=val(geom.area/FT**2),
               footprint_outside_ft2=val(geom.difference(poly).area/FT**2),
               intersection_over_union=val(geom.intersection(poly).area/geom.union(poly).area))
    if cam['key'] == 'bankcorner':
        # Modern parcel perimeter has a re-entrant corner at c[2]. Project to the opposite edge.
        i = c[5]-c[0]
        split = c[0]+i*((c[2]-c[0])@i)/(i@i)
        front = sh.Polygon([*c[:3],split])
        rear = sh.Polygon([*c[2:6],split])
        assert abs(poly.area-front.area-rear.area) < .0001
        out.update(front_ft2=val(front.area/FT**2), rear_ft2=val(rear.area/FT**2),
                   delta_from_52x125_plus_25x103_25_ft2=val(area-52*125-25*103.25),
                   modern_lot_projection_scene_m=val([c[2],split]),
                   footprint_coverage_front_rear=val([g.intersection(geom).area/g.area for g in [front,rear]]))
    return out


def clouds(scratch, area, origin, mask, files):
    site = 'bank' if area=='union_square' else 'queens'
    for packet in ('4920','9306'):
        tiles = []
        for f in files:
            if not f['key'].startswith('L'+packet+'_') or f.get('site','bank') not in ('both',site):
                continue
            path = scratch/f['cache']/f['key']
            assert digest(path)==f['sha256']
            las = laspy.read(path)
            xy = np.column_stack([las.x,las.y])-origin
            keep = (np.asarray(las.classification)==2)&(np.asarray(las.withheld)==0)
            keep &= (abs(xy)<100).all(axis=1)
            tiles.append(np.column_stack([xy,las.z])[keep])
        xyz = np.vstack(tiles)
        yield packet,xyz[~sh.intersects_xy(mask, *xyz[:,:2].T)]


def test(cam, xyz):
    eye = np.array(cam['eye'][:2])
    d = np.array(cam['target'][:2])-eye
    length = np.linalg.norm(d)
    direction = d/length
    x,y,z = xyz['4920'].T
    dist = np.hypot(x-eye[0], y-eye[1])
    ring = (dist>=1)&(dist<=4)
    M = np.column_stack([x-eye[0],y-eye[1],np.ones(len(x))])[ring]
    fit,_,rank,_ = np.linalg.lstsq(M, z[ring], rcond=None)
    assert rank==3
    out = dict(n_fit=int(ring.sum()), plane_xy_intercept=val(fit), length_m=val(length),
               abs_residual_p90_m=val(np.quantile(abs(z[ring]-M@fit),.9)),
               extrapolation_delta_m=val(fit[:2]@d), flights={})
    for packet, points in xyz.items():
        xy = points[:,:2]-eye
        z = points[:,2]
        t = xy@direction
        cross = xy@[-direction[1],direction[0]]
        r = np.linalg.norm(xy,axis=1)
        residual = z-xy@fit[:2]-fit[2]
        near = r<=1
        strip = (t>=0)&(t<=length)&(abs(cross)<=1)
        delta = z[strip&(t>=length-2)]-fit[2]
        bins = []
        for i in range(int(np.ceil(length))):
            v = z[strip&(t>=i)&(t<i+1)]
            bins.append([len(v),val(np.median(v)) if len(v)>=3 else None])
        supported = [v for _,v in bins if v is not None]
        report = dict(n=int(near.sum()), n_2m=int((r<=2).sum()), median_2m=val(np.median(z[r<=2])),
                      last2_n=len(delta), last2_vs_fit_m=val(np.median(delta)) if len(delta)>=3 else None,
                      bins_n_median=bins, range_m=val(np.ptp(supported)))
        if near.any():
            report.update(median_m=val(np.median(z[near])), signed_m=val(np.median(residual[near])),
                          abs_p90_m=val(np.quantile(abs(residual[near]),.9)))
        out['flights'][packet] = report
    out['n_supported'] = out['flights']['9306']['n']>=10
    out['flat_veto'] = any(v['range_m']>.15 for v in out['flights'].values())
    return out


def main(scratch):
    s = scratch/'r1r-atlas'
    for f in read(ROOT/'sources.json'):
        if f.get('sha256'):
            assert digest(scratch/f.get('cache','r1r-atlas')/f['key'])==f['sha256']
    poses = PRIOR/'seventeenth/atlas/poses.json'
    lidar = PRIOR/'sixteenth/atlas/receipts.json'
    out = dict(poses=digest(poses), packets=digest(lidar), design=digest(ROOT/'design.json'),
               sources=digest(ROOT/'sources.json'), scenes={}, results={}, accepted=False)
    for area in ('union_square','astoria_33_31'):
        path = scratch/'r1q/d/pack/review'/area/'scene.json'
        doc = read(path)
        assert not doc['public'] and not doc['registration_accepted']
        origin = np.subtract(doc['extent'][:2],doc['box'][:2])
        out['scenes'][area] = digest(path)
        buildings = [(r.get('bin'),sh.Polygon(poly[0],poly[1:])) for r in doc['records']
                     if r['kind']=='building' for poly in r['parts']]
        mask = sh.union_all([p for _,p in buildings])
        sh.prepare(mask)
        points = dict(clouds(scratch, area, origin, mask, read(lidar)))
        for cam in read(poses):
            if cam['area']!=area or cam['key'] not in ('bankcorner','north31','south31'):
                continue
            building, = [g for code,g in buildings if code==cam['bin']]
            out['results'][cam['key']] = dict(tax=tax(s,cam,origin,building), grade=test(cam,points))
    assert len(out['results'])==3
    return out


if __name__=='__main__':
    assert __debug__
    result = main(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result,indent=2))
    else:
        assert result == read(ROOT/'results.json')
        print('Three R1R comparisons reproduced. All acceptance holds remain.')
