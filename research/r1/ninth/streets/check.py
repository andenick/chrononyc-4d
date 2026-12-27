"""Independent control distances. Do not register, displace, or impute a grade."""
from collections import defaultdict
import argparse
import json
import math
from pathlib import Path
from statistics import median

from shapely import Point, transform, union_all

from extract import HERE, CLIP, AREAS, read, frame, shape, digest

CAMERAS = json.loads((HERE/'../view/design.json').read_bytes())
OUTPUTS = json.loads((HERE/'outputs.json').read_bytes())
QNRAMPS = set('37719 37721 37798 37793 37740 37741 37801 37805'.split())


def assess(folder,slug):
    site = AREAS[slug]
    forward,_ = frame(site)
    rows = defaultdict(list)
    for f,expected in OUTPUTS[slug]['hashes'].items():
        payload = (folder/f).read_bytes()
        assert digest(payload) == expected
        for feature in json.loads(payload)['features']:
            geom = transform(shape(feature['geometry']),forward,interleaved=False)
            properties = feature['properties']
            rows[properties['kind']].append((properties,geom))
    sidewalk, roadbed, curb = (union_all([geom for _,geom in rows[key]]) for key in ('sidewalk','roadbed','curb'))
    inside = CLIP.buffer(-1)
    core = curb.intersection(inside)
    def alignment(surface):
        boundary = surface.boundary
        return round(100*core.intersection(boundary.buffer(.25)).length/core.length,3)
    def nearest(geom,k):
        return min(rows[k],key=lambda pair:geom.distance(pair[1]))

    def inspect(x,y):
        pt=Point(x,y)
        hit=[p['subtype'] for key in ('sidewalk','roadbed') for p,g in rows[key] if g.covers(pt)]
        edge=min(pt.distance(g) for g in (curb,sidewalk.boundary,roadbed.boundary))
        spot,geo = nearest(pt,'elevation')
        values = [float(p['raw_elevation']) for p,g in rows['elevation'] if pt.distance(g)<=35]
        return dict(x=round(x,4),y=round(y,4),hit=hit,near_edge=edge<=.5,
                    curb=round(pt.distance(curb),3),sidewalk=round(pt.distance(sidewalk),3),
                    roadbed=round(pt.distance(roadbed),3),nearest_spot=spot['source_id'],
                    offset=round(pt.distance(geo),3),raw=float(spot['raw_elevation']),
                    n35=len(values),range35=[min(values),max(values)] if values else None)
    cameras={'target':inspect(0,0)}
    for name, (bearing,radius,z,_,_) in CAMERAS['areas'][slug]['poses'].items():
        theta=math.radians(bearing)
        cameras[name]=dict(**inspect(radius*math.sin(theta),radius*math.cos(theta)),camera_z=z)
    for name,pose in site['poses'].items():
        if 'eye' in pose and name not in cameras:
            # R1H supplemental cameras use the same geodesic offsets, not raw grid differences.
            b,r,z={'charlotte_st':(195,106,65),'eastern_pkwy':(315,112,22),
                   'union_square':(155,40,21),'astoria_33_31':(335,65,43)}[slug]
            assert name=='detail'
            cameras['r1h_detail']=dict(**inspect(r*math.sin(math.radians(b)),r*math.cos(math.radians(b))),camera_z=z)
    for name, pose in site['poses'].items():
        if 'eye' not in pose:
            continue
        # Check prior positions in their native plan frame before using the true bearing.
        station = cameras[name if name!='detail' else 'r1h_detail']
        ex,ey,ez = pose['eye']
        ax,ay = site['anchor']
        theta = math.atan2(ex-ax,ey-ay) - site['north']
        radius = math.hypot(ex-ax,ey-ay) * 220 / site['poses']['plan']['span']
        assert math.dist((radius*math.sin(theta),radius*math.cos(theta),ez),
                         (station['x'],station['y'],station['camera_z'])) < .01
    ramp_lengths={r['rampid']:r.get('ramp_length') for r in read(folder,slug+'-ramp')}
    ramps=[]
    for p,pt in rows['ramp']:
        sid=p['source_id']
        ramps.append(dict(id=sid,corner=p['corner'],date=p['survey'],curb=round(pt.distance(curb),3),
                          covers=[q['source_id'] for q,g in rows['sidewalk'] if g.covers(pt)],
                          roadbed=roadbed.covers(pt),invalid_length=float(ramp_lengths[sid] or 0)<0))
    controls=[r for r in ramps if r['id'] in QNRAMPS]
    if slug=='astoria_33_31':
        assert len(controls)==8 and all(len(r['covers'])==1 and r['invalid_length'] for r in controls)
    ramp_distances=[r['curb'] for r in ramps]
    return dict(cameras=cameras,geometry=dict(core_length=round(core.length,2),
                area_sidewalk=round(sidewalk.area,2),area_roadbed=round(roadbed.area,2),
                overlap=round(sidewalk.intersection(roadbed).area,5),
                sidewalk_pct=alignment(sidewalk),roadbed_pct=alignment(roadbed)),
                ramps=dict(n=len(ramps),on_sidewalk=sum(bool(r['covers']) for r in ramps),
                on_roadbed=sum(r['roadbed'] for r in ramps),negative_lengths=sum(r['invalid_length'] for r in ramps),
                dates=[min(r['date'] for r in ramps),max(r['date'] for r in ramps)],
                curb_median=median(ramp_distances),curb_max=max(ramp_distances),controls=controls))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    folder=parser.parse_args().scratch
    print(json.dumps({slug:assess(folder,slug) for slug in AREAS}, indent=2))
