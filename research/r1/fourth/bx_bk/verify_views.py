"""Private build diagnostics. Read local app, QA frames and optionally a prior capture."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from pyproj import Geod, Transformer
from shapely.geometry import MultiPoint, Polygon

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[3]
sys.path.insert(0, str(BASE / 'scripts'))
from r1_pilots_bounds import arrays

AREAS = {'charlotte_st', 'eastern_pkwy'}
SOURCE = BASE / 'viewer/public/tilesets/pilot_zone_b_eastern_pkwy/tileset.json'


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rectangle(poly):
    edges = np.diff(poly.minimum_rotated_rectangle.exterior.coords, axis=0)
    angle = np.rad2deg(np.arctan2(*max(edges, key=np.linalg.norm)[::-1])) % 180
    return {'dimensions': np.round(sorted(np.linalg.norm(edges, axis=1))[::2], 3).tolist(),
            'degNorthOfEast': round(float(angle), 3)}


def wing_test(points, alpha):
    # Style quads use two entries at each end of their 2 m horizontal span.
    slots = points[alpha > 0][:, [0, 2]] * [1, -1]
    totals = {}
    for label, first, last in [('eastern_parkway', (11.4, -86.8), (83.0, -92.8)),
                               ('flatbush_including_extension', (31.7, -208.2), (-12.8, -127.6))]:
        a, b = np.array(first), np.array(last)
        edge = b-a
        length = np.linalg.norm(edge)
        tangent = edge/length
        normal = np.array([-tangent[1], tangent[0]])
        along = (slots-a) @ tangent
        across = (slots-a) @ normal
        hits = int(np.sum((along > 0) & (along < length) & (np.abs(across) < .25)))
        assert hits % 4 == 0
        totals[label] = hits // 4
    return totals


def mesh_checks(root, scene):
    to_geo = Transformer.from_crs(4978, 4979, always_xy=True)
    earth = Geod(ellps='WGS84')
    matrix = np.array(read(SOURCE)['root']['transform']).reshape(4, 4).T
    inventory = read(HERE / 'marks.json')['parksMilestones']
    out = {}
    for item in scene['records']:
        if not item.get('studies'):
            continue
        poly = Polygon(item['parts'][0][0])
        previous = set()
        for study in sorted(item['studies'], key=lambda x: x['year']):
            key = str(study['year'])
            path = root / study['path']
            assert digest(path) == study['sha256']
            data = list(arrays(path.read_bytes()))
            pos = np.concatenate([x[0] for x in data])
            alpha = np.concatenate([x[2][:, 3] for x in data])
            row = out[key] = {'height': round(float(np.ptp(pos[:, 1])), 3),
                              'maxAlpha': round(float(alpha.max()), 3),
                              'sha256': study['sha256']}
            if key == '1941':
                row['styleQuads'] = wing_test(pos, alpha)
                continue
            assert not np.any(alpha)
            row['surveyRectangle'] = rectangle(poly)
            row['allVertexRectangle'] = rectangle(MultiPoint(pos[:, [0, 2]] * [1, -1]))
            unique = set(map(tuple, pos))
            assert previous <= unique
            added = np.array(list(unique - previous))
            previous = unique
            if key == '1892':
                continue
            center = (added.min(axis=0) + added.max(axis=0))/2
            ecef = matrix @ np.array([center[0], -center[2], 0., 1.])
            lon, lat, _ = to_geo.transform(*ecef[:3])
            marker = inventory[key]
            az, _, dist = earth.inv(lon, lat, *marker['wgs84'])
            row.update({'uniqueNewVertices': len(added), 'parks': marker['number'],
                        'modelWGS84': [lon, lat],
                        'modelToParksENLength': np.round([np.sin(np.deg2rad(az))*dist,
                                                         np.cos(np.deg2rad(az))*dist, dist], 3).tolist()})
    assert sorted(out) == ['1892', '1898', '1900', '1901', '1941']
    return out


def check(build, frames, prior=None):
    scenes = {a: read(build/'review'/a/'scene.json') for a in AREAS}
    for s in scenes.values():
        assert not s['public'] and not s['registration_accepted']
    phases = mesh_checks(build, scenes['eastern_pkwy'])
    views = []
    for x in read(frames/'studies.json'):
        if x['area'] not in AREAS:
            continue
        scene = scenes[x['area']]
        name = x['frame']
        ref = scene['images'][x['year']]
        assert digest(build/ref['path']) == ref['sha256'] == x['reference']
        assert digest(frames/name) == x['sha256'] and not x['accepted']
        assert 'dossier height' in x['note']
        if x['phase']:
            assert f"{phases[x['phase']]['height']:.1f} m · rendered vertical span" in x['note']
        v = {k: x[k] for k in ('frame', 'sha256', 'year', 'reference', 'model_date', 'phase')}
        if prior:
            image = np.asarray(Image.open(frames/name))
            old = np.asarray(Image.open(prior/name))
            assert image.shape == old.shape
            delta = (image != old).any(axis=-1)
            roi = delta[180:810, 285:790] if x['width'] == 1440 else delta[340:860, 125:665]
            v.update({'prior_sha256': digest(prior/name), 'changed_pixels': int(delta.sum()),
                      'central_changed_pixels': int(roi.sum())})
        views.append(v)
    assert len({v['frame'] for v in views}) == len(views) == 26
    return {'accepted': False, 'tilesetSHA256': digest(SOURCE), 'phases': phases, 'views': views}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('build', type=Path)
    cli.add_argument('frames', type=Path)
    cli.add_argument('--prior', type=Path)
    print(json.dumps(check(**vars(cli.parse_args())), indent=2))
