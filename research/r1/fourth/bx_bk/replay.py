"""Offline remeasurement from development marks. No network or control fitting."""
import hashlib
import json
from pathlib import Path

import numpy as np
from pyproj import Geod

ROOT = Path(__file__).resolve().parent
EARTH = Geod(ellps='WGS84')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_text())


def en(a, b):
    az, _, distance = EARTH.inv(*a, *b)
    angle = np.deg2rad(az)
    return np.round([distance * np.sin(angle), distance * np.cos(angle), distance, az], 3)


def replay():
    marks, record, expected = map(read, ('marks', 'receipts', 'measurements'))
    assert record['public'] is False and record['registration_accepted'] is False
    assert hashlib.sha256((ROOT / 'protocol.json').read_bytes()).hexdigest() == record['protocol']
    source = ROOT.parents[3] / record['modelSource']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == record['modelSha256']
    bases = json.loads(source.read_text())['bases']
    np.testing.assert_equal(en(bases[1]['centroid_wgs84'], bases[4]['centroid_wgs84'])[2],
                            expected['Park']['modelSpan'])
    seen = set()

    def point(area, year, index):
        xy = np.array(marks['cropOrigins_z18'][area]) + np.array(index) + 0.5
        seen.add((int(year), *map(int, xy // 256)))
        u, v = xy / 2**26
        return np.array([360 * u - 180, np.rad2deg(np.arctan(np.sinh((1 - 2 * v) * np.pi)))])

    ps = expected['PS']
    for year, ends in {**marks['PS']['years'], 'alternate1996': marks['PS']['alternate1996']}.items():
        a, b = [point('PS', year[-4:], p) for p in ends]
        np.testing.assert_equal(en(a, b), ps[year]['edge'])
        np.testing.assert_equal(en(np.mean(ps['modernEdge'], axis=0), (a+b)/2),
                                ps[year]['modernToObsMid'])
    for year, ends in marks['Park']['years'].items():
        if ends is None:
            assert year == '1951'
            continue
        pairs = [[point('park', year, p) for p in line] for line in ends]
        np.testing.assert_equal(en(pairs[0][0], pairs[-1][0]), expected['Park'][year]['span'])
        vectors = [en(*pair) for pair in pairs]
        np.testing.assert_equal(np.array(vectors), expected['Park'][year]['vectors'])
        if year == '1924':
            median = np.median(vectors, axis=0)[:2]

    arm = marks['Arch']
    obs = en(point('Arch', 1924, np.mean(arm['darkEnds'], axis=0)),
             point('Arch', 1924, arm['candidateTip']))
    np.testing.assert_equal(obs, expected['Arch']['obs'])
    for h in [80, 105]:
        for c in [50, 59+11/12]:
            error = np.linalg.norm(obs[:2] - median * h / c)
            assert round(error, 3) == expected['Arch'][f'{h}/{c:.3f}']['norm']
    assert seen <= {(r['year'], r['x'], r['y']) for r in record['tiles']}
    hyde = marks['Hyde']
    north = np.diff(hyde['north'], axis=0)[0]
    north = north / np.linalg.norm(north)
    axes = np.array([[-north[1], north[0]], north])
    for name, origin in hyde['corners'].items():
        row = expected['Hyde'][name]
        atlas = axes @ (np.array(hyde['arch']) - origin) * .3048 / hyde['scale']
        modern = en(row['corner'], expected['Arch']['FP'])[:2]
        assert round(np.linalg.norm(atlas - modern), 3) == row['norm']
    print('Development arithmetic verified. No positional acceptance.')


if __name__ == '__main__':
    replay()
