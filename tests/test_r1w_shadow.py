"""Controls for the neutral shadow receiver and the protected historical evidence."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

SCRIPTS=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
try:
    from r1w_reader import W, window, read
    from r1w_receiver import project, score, prediction, X, Z
    from r1u_coverage import build
    from shapely import contains_xy
finally:
    sys.path.pop(0)


def receipt(key):
    return json.loads((W/(key+'.json')).read_bytes())


def test_solar_axes_and_datum():
    a=np.array([[5.,-.18,8.],[5.,19.82,8.]])
    assert np.allclose(project(a,[1.,1.,.5]),[[5,8],[-15,-2]])
    with pytest.raises(ValueError):
        project(a,[0,0,1])


def test_alternate_position_and_spill():
    poly=prediction(None,[0,1,1],'box')
    pixels=contains_xy(poly,X,Z)
    good=score(poly,pixels)
    assert good['xor']==0 and good['recall']==1 and good['shifted']==0
    pixels[0,0]=True
    assert score(poly,pixels)['outside']==1


def test_trial_progression():
    b,c,d=[receipt(k+'-geometry') for k in 'bcd']
    assert not b['passed'] and not c['passed'] and d['passed']
    assert b['scores']['167-12/box']['recall']<.65
    assert sum(v['outside'] for v in c['scores'].values())==131
    assert sum(v['core'] for v in d['scores'].values())==81597
    alternate=receipt('verification/d')['cases']
    assert sum(x.get('core',0) for pair in alternate.values() for x in pair.values())==81425
    for row in receipt('verification/compare').values():
        assert row['0']['xor']==row['1.5']['xor']==0
    assert all(v['miss']==v['outside']==0 and v['shifted']<.55 for v in d['scores'].values())
    a=receipt('a')['captures']
    for key,t in receipt('d')['captures'].items():
        assert t['aerial']==a[key]['aerial']==t['return']
        assert t['plane']==t['stress']
        for kind in ['box','arch']:
            assert t['aerial'][kind+'Pixels']==0
            assert (t['plane'][kind+'Pixels']>0)==(key!='80-0')


def test_abstain_and_withhold():
    assert window([150,190],None,80)==[110,150,190,230]
    assert not receipt('brooklyn/results')['exposure_confirmed']
    assert sum(b is None for _,_,_,b in receipt('areas/picks'))==3
    with pytest.raises(ValueError,match='Unexpected image'):
        read(W/'receiver.json','0'*64)
    r=receipt('reader-b')
    assert not r['errors'] and len(r['cases'])==328
    for k,row in r['cases'].items():
        assert row[0]<=0 and row[3]==k.endswith('-cue')


def test_mode_exit_and_rail_clear():
    r=receipt('pilots')
    assert len(r['checks'])==10 and not r['errors']
    for k,row in r['checks'].items():
        active=k in ('morning','noon','afternoon','night','from-off','bronx')
        assert active==row['enabled']==bool(row['badge'])
        assert not row['rail'] and all(flag==active for flag in row['sliders']+row['imagery'])
    assert 'direct light off' in r['checks']['night']['badge']


def test_no_approved_coverage(tmp_path):
    build(tmp_path,shadows=True)
    with (tmp_path/'matrix.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==480 and all(row['status']=='open' for row in rows)
    with (tmp_path/'observations.csv').open() as f:
        notes=[r for r in csv.DictReader(f) if r['report'].startswith('R1W_')]
    assert len(notes)==20 and all(r['status']=='open' and r['next_check'] for r in notes)
    assert {r['id'][:2] for r in notes}=={'BX','BK','MN','QN'}
