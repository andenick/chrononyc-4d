"""Check missing data, grid orientation, displaced controls and the unresolved register."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

BASE=Path(__file__).resolve().parents[1]
DATA=BASE/'research/r1/twentyninth'
sys.path.insert(0,str(BASE/'scripts'))
try:
    import r1ac_roof as roof
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def test_flight_orientation_and_missing_data():
    h,n=roof.flight([[-21,-33,2,3.5],[26,-88,3,-.4],[1,-65,1,20]])
    assert h[0,0]==3.5 and h[-1,-1]==-.4
    assert n[32,22]==1 and np.isnan(h[32,22])
    assert not n[32,23] and np.isnan(h[32,23])
    for example in ([[0,0,2,3]], [[0,-44,2,1]]*2, [[0,-44,1,np.nan]]):
        with pytest.raises(ValueError):
            roof.flight(example)


def test_no_shift_wrap_or_zero_fill():
    a=np.arange(100).reshape((10,10)).astype(float)
    a[:,4]+=10
    a[3,4]=np.nan
    results,ok=roof.metrics(np.zeros_like(a),np.ones_like(a,dtype=bool),a,a+12.)
    assert not ok[:,:4].any() and not ok[3,4] and not ok[3,8]
    assert results['n']==58 and results['earlier']['mae_m']==0
    assert results['diagnostic_pass']
    out,_=roof.metrics(np.zeros_like(a),np.ones_like(a,dtype=bool),np.ones_like(a),a)
    assert not out['diagnostic_pass']


def test_actual_roof_grid_and_counterexamples():
    with (DATA/'pilots/profile.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len({(r['x'],r['y']) for r in rows})==48*56
    def field(key):
        return roof.flight([(int(r['x']),int(r['y']),int(r['n_'+key]),float(r['first_m_'+key]))
                            for r in rows if int(r['n_'+key])>=2])[0]
    early=field('4920')
    late=field('9306')
    assert early[39,25]==2.18 and late[39,25]==2.17
    assert np.isnan(early[32,22]) and late[32,22]==-.46
    stats=json.loads((DATA/'results.json').read_bytes())
    assert sum(int(r['scene_roof']) for r in rows)==stats['plan_and_mesh']+stats['mesh_only']==761
    assert stats['late']['low']-stats['late']['low_common']==44
    assert not stats['approval'] and stats['shape']['n']==487


def test_questions_remain_open(tmp_path):
    build(tmp_path,roofs=True)
    with (tmp_path/'matrix.csv').open() as f:
        rows=list(csv.DictReader(f))
    counts=[int(r['R1T_through_R1AC_observations']) for r in rows]
    assert len(rows)==480 and {r['status'] for r in rows}=={'open'}
    assert sum(counts)==260 and sum(v>0 for v in counts)==176
