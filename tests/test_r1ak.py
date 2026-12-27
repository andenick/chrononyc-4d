"""R1AK controls for the count experiment and the historical erratum."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np
import pytest

from chrononyc.hero_landmarks_lod3 import build_soldiers_sailors_arch_lod3 as arch

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/r1/thirtyseventh'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ak_pier import package,CONTROL,arrays
    from r1ah_catalog import correct,classify,register,build
finally:
    sys.path.pop(0)


def test_count_study_is_local(tmp_path):
    base=arch(tmp_path/'control.glb',offset_xz=(-118.79,55.941),study_year=1892)
    assert sha256(base.read_bytes()).hexdigest()==CONTROL
    rec=package(base,tmp_path)
    alt=(tmp_path/Path(rec['path']).name).read_bytes()
    assert sha256(alt).hexdigest()==rec['sha256']!=CONTROL
    meta=json.loads(alt[20:20+struct.unpack_from('<I',alt,12)[0]])['asset']['extras']
    assert meta['public'] is meta['historical_approval'] is meta['allow_shader_windows'] is False
    assert meta['dimensions']=='estimated' and meta['exposure_date'] is None
    assert meta['pier_study']=='front-count-only'
    def bounds(data):
        parts=list(arrays(data))
        assert all((c[:,3]==0).all() for _,_,c in parts)
        points=np.vstack([p for p,_,_ in parts])
        return np.array([points.min(0),points.max(0)])
    np.testing.assert_array_equal(bounds(base.read_bytes()),bounds(alt))
    base.write_bytes(alt)
    with pytest.raises(ValueError,match='control'):
        package(base,tmp_path)


@pytest.mark.parametrize('year',[None,1898,1900,1901])
def test_count_study_never_in_composite_or_later_phases(tmp_path,year):
    with pytest.raises(ValueError,match='plain-crown'):
        arch(tmp_path/'wrong.glb',study_year=year,pier_study=True)


def test_correct_only_with_documentary_support():
    changes=json.loads((DATA/'corrections.json').read_bytes())
    item,=changes
    old=dict(observation=item['earlier'])
    new=dict(observation=item['replacement'],report='R1AK_MANHATTAN.md')
    registry={'union_square':[dict(id=item['id'],notes=[old,new])]}
    with pytest.raises(ValueError,match='source'):
        correct(registry,changes)
    new['trace']=[{'locator':'test'}]
    correct(registry,changes)
    assert '1975' in old['correction'] and '1974' in old['observation']
    assert 'separate records' in old['reason']
    with pytest.raises(ValueError,match='duplicate'):
        correct(registry,changes)


def test_all_observations_scoped(tmp_path):
    build(tmp_path,relief=True)
    groups=register(tmp_path,'R1AK')
    classify(groups,DATA.parent/'thirtysixth',DATA)
    notes=[n for rows in groups.values() for row in rows for n in row['notes']]
    assert len(notes)==572 and all(n['reason'].strip() for n in notes)
    assert sum(bool(row['notes']) for rows in groups.values() for row in rows)==288
