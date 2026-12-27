"""Keep missing returns, offsets and unresolved evidence explicit."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

BASE=Path(__file__).resolve().parents[1]
DATA=BASE/'research/r1/thirtieth'
sys.path.insert(0,str(BASE/'scripts'))
try:
    import r1ad_support as support
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def test_horizontal_offset_never_wraps():
    a=np.array([[1.,2.,3.],[4.,5.,np.nan]])
    np.testing.assert_equal(support.move(a,1),[[np.nan,1,2],[np.nan,4,5]])
    np.testing.assert_equal(support.move(a,-1),[[2,3,np.nan],[5,np.nan,np.nan]])
    np.testing.assert_equal(support.move(a,0),a)
    assert np.isnan(support.move(a,3)).all()


def test_missing_and_censored_losses():
    mask=np.array([True,True,True,False])
    z=support.loss(np.array([43,np.nan,7,0]),np.array([2,5,8,90]),mask)
    assert z==dict(n=3,missing=1,mean_m=20,mae_m=21,clipped_mae_bounds_m=[8.6667,17.0])
    z=support.loss(np.array([np.nan]),np.array([1]),mask[:1])
    assert z['mae_m'] is None and z['clipped_mae_bounds_m']==[0,25]


def test_changed_payload_rejected(tmp_path):
    p=tmp_path/'roof.json'
    p.write_text('{}')
    with pytest.raises(ValueError,match='R1AC'):
        support.report(p)


def test_population_reconciles():
    obj=json.loads((DATA/'support.json').read_bytes())
    assert not obj['approval'] and not obj['public']
    assert obj['sha256']==support.PIN and obj['clipped_loss_cap_m']==25
    d=obj['samples']
    for key,v in d['interior'].items():
        assert v['n']==616
        for stat in ['n','missing']:
            assert v[stat]==d['matched'][key][stat]+d['excluded'][key][stat]
            assert v[stat]==sum(d['interior_'+z][key][stat] for z in ['low','middle','high'])
    assert d['interior_low']['earlier+0']['missing']==41
    assert d['excluded']['mesh']['mae_m']>4*d['matched']['mesh']['mae_m']
    low,high=d['interior']['earlier+0']['clipped_mae_bounds_m']
    assert low<d['interior']['mesh']['clipped_mae_bounds_m'][0]<high


def test_questions_remain_open(tmp_path):
    build(tmp_path,dating=True)
    rows=list(csv.reader((tmp_path/'matrix.csv').read_text().splitlines()))
    assert rows[0][4]=='R1T_through_R1AD_observations'
    assert len(rows)==481 and {r[-1] for r in rows[1:]}=={'open'}
    assert sum(int(r[4]) for r in rows[1:])==292
    assert sum(r[4]!='0' for r in rows[1:])==191
