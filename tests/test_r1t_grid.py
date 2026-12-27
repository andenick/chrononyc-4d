"""Regression checks for shared XY, support, and screen coverage in the private viewer."""
from pathlib import Path
import sys

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
try:
    from r1t_grid import ROOT, local_corners, medians, partition, read
finally:
    sys.path.pop(0)


def doc(name):
    return read(ROOT / (name + '.json'))


def test_holdouts_are_disjoint_even_at_negative_edges():
    xy = np.array([(-2.5, 1), (-2, -1.5), (-.01, -1), (0, 1), (.5, 1), (.5, 1.49)])
    inside = np.array([False]*5 + [True])
    fit, east, north = partition(xy, inside)
    assert np.flatnonzero(east).tolist() == [0, 3]
    assert np.flatnonzero(north).tolist() == [1, 4]
    assert np.flatnonzero(fit).tolist() == [2, 5]


def test_corner_connectivity_and_displacement_limit():
    a = [-1, -1, 1000, 1000, 1000, 1000, 9]
    b = [1, -1, 1150, 1150, 1150, 1150, 8]
    c = [1, 1, 1151, 1151, 1151, 1151, 7]
    samples = {(1, 1): [], (-1, -1): [(-.01, -.1, 1.3)]*9, (1, -1): [(0, -.1, 1.45)]}
    assert local_corners([a, c], {}) == [a, c]
    new_a, new_b = local_corners([a, b], samples)
    assert new_a[3:5] == [1075, 1125]
    assert [new_b[2], new_b[5]] == [1075, 1125]
    assert local_corners([a, b, c], samples)[0][4] == 1000
    assert a[3:5] == [1000, 1000]


def test_partial_squares_are_not_strict_predictions():
    for slug, audit in doc('audit').items():
        expected = [r[:2] for r in medians(audit['cells'], strict=True)]
        # B restores one boundary square lost to floating point cancellation in A.
        extra = [[25, -61]] if slug == "union_square" else []
        assert sorted(expected + extra) == [r[:2] for r in doc("b")[slug]]
        assert len(expected) < len(medians(audit['cells'], strict=False))


def test_no_hidden_infill_in_wider_grid():
    areas = doc('recovered')
    assert sum(v['matched'] for v in areas.values()) == 20039
    assert sum(v['count'] for v in areas.values()) == 38338
    counts = dict(charlotte_st=223, eastern_pkwy=229, union_square=151, astoria_33_31=71)
    assert set(areas) == set(counts)
    for slug, n in counts.items():
        rows = doc('c')[slug]
        excluded = {(x,y) for x,y,_ in doc('limitsC')[slug]}
        fitted = {(r[0],r[1]) for r in rows}
        assert len(fitted) == len(rows) == areas[slug]['fitted'] == n
        assert len(excluded) == areas[slug]['excluded']
        assert not fitted & excluded
        assert all(r[-1] >= 4 and r[0] % 2 and r[1] % 2 for r in rows)


def test_grazing_rays_and_capture_scope():
    runs = [doc('run' + k) for k in 'ABCD']
    assert len({r['app'] for r in runs}) == 4
    metrics = doc('metrics')
    for r in runs:
        assert len(r['captures']) == len(r['picked']) == 18 and not r['errors']
        assert set(r['captures']) == set(metrics)
    assert sum(v['d']['px'] for v in metrics.values()) == 472376
    for key, variants in metrics.items():
        bad = key.endswith('bxCorner')
        assert (variants['c']['edge_mm'] > 20) == bad
        d = variants['d']
        assert d['changed'] == [6 if bad else 0]*3
        assert d['max_mm'] < 3 and d['edge_mm'] < 10
        assert bool(d['covered_other']) == bad
        assert bool(d['covered_target']) == key.endswith('bkFront')
