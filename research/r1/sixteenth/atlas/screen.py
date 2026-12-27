"""Independent ground-plane EYE and north-up PLAN test, in modern local coordinates."""
from pathlib import Path
from hashlib import sha256
import sys
import json

import numpy as np
from pyproj import Geod, Proj, Transformer
import shapely as sh

HERE = Path(__file__).resolve().parent
G = Geod(ellps='WGS84')
FWD = Transformer.from_crs(4326, 32618, always_xy=True)
INV = Transformer.from_crs(32618, 4326, always_xy=True)
Q = 'astoria_33_31'
M = 'union_square'
NE, SE, BANK = '4009053', '4008898', '1017788'
IDS = {Q:{NE:('4006250108',1,2,45),SE:('4006230038',4,5,225)},
       M:{BANK:('1008710001',13,14,270)}}


def read(path):
    return json.loads(path.read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def short(x):
    return np.round(np.asarray(x), 5).tolist()


def measure(scratch, slug, side=False):
    scene = scratch/'r1o/b/pack/review'/slug/'scene.json'
    m = read(scene)
    assert not m['public'] and m['crs'] == 32618 and not m['registration_accepted']
    origin = np.subtract(m['extent'][:2], m['box'][:2])
    assert np.linalg.norm(np.subtract(m['extent'][2:], m['box'][2:])-origin)<1e-7
    area = sh.Point(0,0) if slug == Q else sh.Point(88,-57)
    rows = []
    for r in m['records']:
        if r.get('kind') not in ('building','historic'):
            continue
        for ring in r['parts']:
            g = sh.Polygon(ring[0], ring[1:])
            if g.distance(area)>70:
                continue
            if r['kind']=='building':
                assert r.get('built') and r['built']<2024
                rows.append((r, g))
            else:
                assert r.get('end') and r['end']<=2024
    footprints = {r['bin']:g for r,g in rows if r.get('bin') in IDS[slug]}
    assert len(footprints) == len(IDS[slug])
    polys = np.array([g for r,g in rows])
    hosts = np.array([r['bin'] for r,g in rows])
    centers = {b:np.array(g.envelope.centroid.coords[0]) for b,g in footprints.items()}
    mid = np.mean(list(centers.values()),axis=0)
    surfaces = []
    pins = {'scene':digest(scene)}
    for suffix in ['', '-plazas']:
        path = scratch/'r1i-streets'/(slug+suffix+'.geojson')
        if not path.exists():
            assert slug == Q and suffix
            continue
        pins[path.name] = digest(path)
        for f in read(path)['features']:
            if f['geometry']['type']!='Polygon':
                continue
            poly = sh.transform(sh.geometry.shape(f['geometry']), FWD.transform, interleaved=False)
            poly = sh.transform(poly, lambda v:v-origin)
            kind = 'plaza' if suffix else ('sidewalk' if f['id'].startswith('52n9') else 'roadbed')
            surfaces.append((kind, f['id'], poly))
    sidewalk = sh.union_all([g for k,i,g in surfaces if k=='sidewalk'])

    def geo(p):
        return INV.transform(*(p+origin))

    def point(p, angle, radius):
        return np.array(FWD.transform(*G.fwd(*geo(p), angle, radius)[:2]))-origin

    def offset(p):
        a,_,r = G.inv(*geo(mid), *geo(p))
        return r*np.array([np.sin(np.radians(a)), np.cos(np.radians(a))])

    gamma = Proj('epsg:32618').get_factors(*geo(mid)).meridian_convergence
    north = point(mid,0,45)
    assert abs(np.degrees(np.arctan2(*(north-mid)))+gamma)<1e-4
    report = dict(pins=pins, shared_xy=short(mid), shared_ll=geo(mid),
                  north45=short(north), convergence_deg=round(gamma,6), buildings={})
    for b,(bbl,i,j,desired) in IDS[slug].items():
        if side:
            assert b == BANK
            i,j = 8,9
        geom = footprints[b]
        assert [r['bbl'] for r,g in rows if r.get('bin')==b] == [bbl]
        va, vb = np.array(geom.exterior.coords)[[i,j]]
        face = (va+vb)/2
        assert geom.boundary.distance(sh.Point(face))<1e-5
        candidates = np.linspace(va,vb,103)[1:-1]
        radius = 18 if slug==Q else 32
        angles = [45,225] if slug==Q else [270,90]
        endpoints = np.array([offset(v) for v in [va,vb]])
        plan = np.array([offset(v) for v in geom.exterior.coords])
        screen = np.column_stack((.5+endpoints[:,0]/90,.5-endpoints[:,1]/90))
        item = report['buildings'][b] = dict(bbl=bbl,face=short([va,vb]), length_m=round(float(np.linalg.norm(vb-va)),3),
            center=short(centers[b]), face_mid=short(face), face_mid_ll=geo(face),
            plan_uv=short(screen), plan_margin_m=round(float(45-np.max(abs(plan))),3),
            bearings=[], alternatives=[])
        def visible(eye,t):
            view = t-eye
            dirs = candidates-eye
            seen = (dirs@view)/(np.linalg.norm(view)*np.linalg.norm(dirs,axis=1))>=np.cos(np.deg2rad(27.5))
            rays = sh.linestrings(np.stack([np.tile(eye,(101,1)),eye+.999999*dirs],axis=1))
            for g in polys[sh.intersects(polys, sh.convex_hull(sh.MultiPoint([eye,va,vb])))]:
                seen &= ~sh.intersects(g, rays)
                if not seen.any():
                    break
            return int(seen.sum())
        def span(eye):
            u,v = va-eye,vb-eye
            return np.degrees(np.arccos((u@v)/(np.linalg.norm(u)*np.linalg.norm(v))))
        def eye_case(mode,t,a):
            eye = point(t,a,radius)
            q = sh.Point(eye)
            direct = sh.LineString([eye,t+(t-eye)*.000001])
            hits = sorted((q.distance(g.intersection(direct)),bid) for bid,g in zip(hosts,polys)
                          if g.intersects(direct))
            grid = t+radius*np.array([np.sin(np.deg2rad(a)),np.cos(np.deg2rad(a))])
            return dict(target=mode,span_deg=round(float(span(eye)),3),bearing=a,radius=radius,eye=short(eye),eye_ll=geo(eye),
                        grid_error_m=round(float(np.linalg.norm(grid-eye)),3),
                        surface=[k+' '+fid for k,fid,g in surfaces if g.covers(q)],
                        inside=list(hosts[sh.covers(polys,q)]),
                        first=[str(hits[0][1]),round(hits[0][0],3)] if hits else None,
                        visible_of_101=visible(eye,t))
        for k,t in [('envelope',centers[b]),('face',face)]+([('shared',mid)] if slug==Q else []):
            for a in angles:
                item['bearings'].append(eye_case(k,t,a))
        for a in sorted(range(360),key=lambda v:(abs((v-desired+180)%360-180),v)):
            eye = point(face,a,radius)
            p = sh.Point(eye)
            if not sidewalk.buffer(-.35).covers(p) or np.min(sh.distance(polys,p))<1:
                continue
            if visible(eye,face)==101:
                alt = eye_case('face',face,a)
                alt['eye_displacement_from_recipe_m']=round(float(np.linalg.norm(
                    eye-point(centers[b], desired,radius))),3)
                item['alternatives'].append(alt)
                break
        if side or slug==Q:
            inward = sidewalk.buffer(-.35)
            useful = []
            nominal = point(centers[b], desired, radius)
            for radius in range(radius, 43 if side else 36):
                for a in range(360):
                    eye = point(face,a,radius)
                    if not inward.covers(sh.Point(eye)) or span(eye)<14:
                        continue
                    useful.append((np.linalg.norm(eye-nominal),a,radius))
            item['reframed'] = []
            for d,a,radius in sorted(useful):
                eye = point(face,a,radius)
                if np.min(sh.distance(polys,sh.Point(eye)))<1 or visible(eye,face)<101:
                    continue
                alt = eye_case('face',face,a)
                alt['eye_displacement_from_recipe_m'] = round(float(d),3)
                item['reframed'].append(alt)
                break
        item['ap'] = {}
        for r in read(scratch/'r1p-atlas/AP'):
            if r['bin']==b:
                ll = r['the_geom']['coordinates']
                xy = np.asarray(FWD.transform(*ll))-origin
                item['ap'][r['addresspointid']] = dict(xy=short(xy), name=r['house_number']+' '+r['street_name']+' '+r['post_type'],
                    inside=geom.covers(sh.Point(xy)), to_face_m=round(sh.LineString([va,vb]).distance(sh.Point(xy)),3))
    return report


if __name__=='__main__':
    scratch = Path(sys.argv[1])
    base = {s:measure(scratch,s) for s in (Q,M)}
    base['east_15_side'] = measure(scratch,M,True)['buildings'][BANK]
    print(json.dumps(base,indent=2))
