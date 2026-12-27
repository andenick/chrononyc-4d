"""Reconstruct the point-disk diagnostic and the second Library capture geometry."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon


def circle(area):
    results = {}
    for layer, survey in area['surveys'].items():
        buf = b64decode(survey['payload'], validate=True)
        assert sha256(buf).hexdigest() == survey['sha256']
        ground = np.frombuffer(buf,'<i2').reshape(-1,3)[:survey['ground']]
        xyz = np.float32(ground*.01 + [*area['anchor'],0])
        for key, pose in area['poses'].items():
            if pose['eye'][2] != 1.65:
                continue
            hits = xyz[np.linalg.norm(xyz[:,:2]-np.array(pose['eye'][:2]),axis=1)<=1.5]
            offset = round(float(np.median(hits[:,2])),3) if len(hits)>=5 else None
            results[f'{layer}_{key}'] = dict(samples=len(hits),offset=offset)
    return results


def geometry(area):
    sols = [(s['name'],s['height'],Polygon(piece[0],piece[1:]))
            for s in area['solids'] for piece in s['parts']]
    center = np.array(area['anchor'])
    az = np.radians(30) + area['north']
    v = np.array([np.sin(az),np.cos(az)])*area['span']/2
    cut = LineString([center-v,center+v])
    result = {k:dict(offset=round(q.distance(cut),3),
                     overlap=round(q.intersection(cut).length,3))
              for k,_,q in sols if k.endswith('_tower')}
    assert result['north_tower']['overlap']>5
    assert 0<result['south_tower']['offset']<1.5
    pose = area['poses']['study']
    eye = np.array(pose['eye'])
    aim = np.array(pose['aim'])
    fwd = (aim-eye)/np.linalg.norm(aim-eye)
    right = np.cross(fwd,[0,0,1])
    right /= np.linalg.norm(right)
    up = np.cross(right,fwd)
    # 1380 px desktop JPEG. Width of the rendered area is about 802 px.
    focal = 401/np.tan(np.radians(pose['hfov']/2))
    for x in (619,632,645):
        d = fwd+(x-443)*right/focal+(490-253)*up/focal
        ray = LineString([eye[:2],eye[:2]+d[:2]*180])
        crossings = []
        for name,height,polygon in sols:
            overlap = polygon.intersection(ray)
            if overlap.is_empty:
                continue
            t = Point(eye[:2]).distance(overlap)/np.linalg.norm(d[:2])
            z = eye[2]+t*d[2]
            crossings.append((t,name,height,z))
        _,name,h,z = min(crossings)
        hit = any(c[3]<=c[2] for c in crossings)
        assert hit == (x!=632)
        result[str(x)] = dict(first=name,top=h,ray_z=round(float(z),3),hit=hit)
    return result


def captures(area, folder, key, records, disks):
    """Verify grade, selected ring and skyline diagnostics in private canvas captures."""
    from PIL import Image
    from pyproj import Geod
    geod = Geod(ellps="WGS84")
    directory = folder / key
    manifest = json.loads((directory / 'browser.json').read_bytes())
    assert not manifest['errors'] and not manifest['accepted']
    frames = (directory / 'frames.json').read_bytes()
    assert sha256(frames).hexdigest()==manifest['files']['frames.json']
    rows = json.loads(frames)
    marks = {f['id']:f for f in area['streets'] if f['kind']=='elevation'}
    raw = json.loads((records / ('BKelev' if key=='eastern_pkwy' else 'MNelev')).read_bytes())
    angle = area['north']
    cs,sn = np.cos(angle),np.sin(angle)
    rotation = np.array([[cs,-sn],[-sn,-cs]])
    scale = 900/area['width']
    ids, shifts, errors, source_errors = set(),{},[],[]
    zero, adjusted = 0, set()
    frontal = {}
    for r in rows:
        frame = directory / r['frame']
        assert sha256(frame.read_bytes()).hexdigest()==r['sha256'] and not r['accepted']
        if r['role']=='raised':
            case = r['id']+'_'+r['view']
            adjusted.add(case)
            disk = disks[case]
            assert disk['samples']==r['grade']['n'] and r['adjusted']
            assert abs(r['eye'][2]-1.65-disk['offset'])<.001
            if r['eye'][2]<0:
                assert 'below' in r['warning']
        if (r['mode']=='both' and r['role'] in ('pose','raised') and r['grade']
                and key=='eastern_pkwy'):
            rgb = np.asarray(Image.open(frame),int)
            warm = rgb[:,400:500,0]-rgb[:,400:500,2]>30
            row = np.where(warm.mean(axis=1)>.5)[0].max(initial=-1)
            shifts.setdefault(r['id']+'_'+r['view'],[]).append(int(row))
        if (key=='union_square' and r['view'] in ('plaza','inset')
                and r['role']=='pose' and r['mode']=='study'):
            rgb = np.asarray(Image.open(frame),int)
            y,x = np.where(rgb[:,:,0]-rgb[:,:,2]>30)
            frontal[r['view']] = list(map(int,[x.min(),x.max(),y.min(),y.max()]))
        if r['role']!='spot':
            continue
        point = marks[r['spot']]
        zero += int(point['source_id']=='0')
        assert r['spot'] not in ids
        ids.add(r['spot'])
        xy = np.asarray(point['paths'][0][0])-area['anchor']
        uv = [450,280]+scale*(rotation@xy)
        pixels = np.asarray(Image.open(frame))[:,:,:3]
        y,x = np.where((pixels==[147,242,255]).all(axis=2))
        assert len(x)>180
        ring = np.array([x.mean()+.5,y.mean()+.5])
        errors.append(float(np.linalg.norm(ring-uv)))
        candidates = []
        for record in raw:
            if (str(int(float(record['source_id'])))!=point['source_id']
                    or abs(float(record['elevation'])-point['ft'])>.00001):
                continue
            az,_,dist = geod.inv(*area['wgs84'], *record['the_geom']['coordinates'])
            true_uv = [450,280]+scale*dist*np.array([np.sin(np.radians(az)),-np.cos(np.radians(az))])
            candidates.append(float(np.linalg.norm(ring-true_uv)))
        if candidates:
            source_errors.append(min(candidates))
    expected = {'eastern_pkwy':(163,20,5,17),'union_square':(181,33,1,30)}
    assert (len(rows),len(ids),zero,len(source_errors))==expected[key]
    assert adjusted==set(disks) and max(errors)<1 and max(source_errors)<1
    assert len(shifts)==(6 if key=='eastern_pkwy' else 0)
    return dict(app=manifest['app'], frontal=frontal, frames=len(rows), marks=len(ids),
                zeros=zero, max_px=round(max(errors),3),
                source_matched=len(source_errors), source_max_px=round(max(source_errors),3), edges=shifts)


if __name__=='__main__':
    src = json.loads(Path(sys.argv[1]).read_bytes())
    assert not any(src[k] for k in ('public','accepted','preview'))
    report = {k:circle(src['areas'][k]) for k in ('eastern_pkwy','union_square')}
    report['bk_geometry'] = geometry(src['areas']['eastern_pkwy'])
    if len(sys.argv)>2:
        folder = Path(sys.argv[2])
        report['captures'] = {key:captures(src['areas'][key],folder,key,Path(sys.argv[3]),report[key])
                              for key in sys.argv[4:] or ('eastern_pkwy','union_square')}
    print(json.dumps(report,indent=2,sort_keys=True))
