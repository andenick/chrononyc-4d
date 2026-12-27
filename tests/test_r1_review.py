from pathlib import Path
import copy
import runpy

import pytest
from chrononyc import expansion

ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / 'scripts/r1_review.py'))


def test_existing_geometry_preserves_pilot_identity_and_uncertain_interval():
    for pilot, n in zip(api['pilots'](), [183, 96]):
        assert len(pilot['records']) == n
        assert len({x['id'] for x in pilot['records']}) == n
        assert all(x['parts'] and x['start'] and x['stop'] for x in pilot['records'])
    bx = api['pilots']()[0]
    proxy = [r for r in bx['records'] if r['kind'] == 'proxy']
    assert len(proxy) == 3
    assert not any(r['start'] <= '1983-07-01' <= r['stop'] for r in proxy)


def test_city_observations_are_not_historical_states():
    rows = []
    for slug in ['union_square','astoria_33_31']:
        data = api['survey'](slug)
        assert data['public'] is False
        assert all(not r.get('start') and not r.get('stop') for r in data['records'])
        assert not any(r['source']=='i9wp-a4ja' for r in data['records'])
        rows.extend(x for x in data['records'] if x['kind']=='building')
    assert len(rows)==1034
    assert sum(len(x['parts'][0]) > 1 for x in rows)==4
    assert sum(not x.get('built') for x in rows)==8
    assert len([x for x in rows if x.get('bbl')=='1008440017'])==2


def test_mismatched_aerial_fails_closed():
    a = expansion.read('union_square')
    r = api['read'](ROOT / 'research/r1/aerial/union_square/1924.json')
    api['validate_receipt'](a,1924,r,r['png_sha256'])
    for key, value in [('public',True),('year',1951),('png_sha256','x'),('box',[0,0,1,1]),('invalid_pixels',1)]:
        bad = copy.deepcopy(r)
        bad[key]=value
        with pytest.raises(ValueError):
            api['validate_receipt'](a,1924,bad,r['png_sha256'])


def test_landmarks_use_real_mesh_not_solid_extrusion():
    bx,bk=api['pilots']()
    meshes=[r['mesh'] for r in bx['records']+bk['records'] if 'mesh' in r]
    assert len(meshes)==9
    assert all((ROOT/'viewer/public'/path).is_file() for path in meshes)
    assert any('gap_arch_1892.glb' in path for path in meshes)


def test_two_bins_never_share_the_queens_lot_label():
    records=api['survey']('astoria_33_31')['records']
    names={r.get('bin'):r['name'] for r in records}
    assert '30-94' in names['4430931'] and '30-94' not in names['4430932']
