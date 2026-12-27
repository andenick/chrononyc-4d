"""Scope and identity checks for the private historical reference viewer."""
import importlib
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def api():
    sys.path.insert(0,str(ROOT/'scripts'))
    try:
        yield importlib.import_module('r1f_native'),importlib.import_module('r1f_camera')
    finally:
        sys.path.pop(0)


@pytest.mark.parametrize('length',[1,128,640,641,1184,1536,1792,2048,2304,2560])
def test_overlap_and_support(api,length):
    native,_=api
    xs=native.offsets(length)
    assert abs(xs[-1]+native.SIZE-length+xs[0])<=1
    assert xs[0]<=0 and xs[-1]+native.SIZE>=length
    assert all(native.SIZE-(b-a)==96 for a,b in zip(xs,xs[1:]))
    for i in range(length):
        assert 1<=sum(x<=i<x+native.SIZE for x in xs)<=2


def test_native_coverage(api):
    native,_=api
    receipt=json.loads((native.OUT/'receipts.json').read_bytes())
    totals=[]
    for slug in native.LABELS:
        a=receipt['areas'][slug]
        x,y,u,v=a['xyz18_inclusive']
        n,m=[len(native.offsets(k*256)) for k in (u-x+1,v-y+1)]
        totals.append((n*m,2*n*m-n-m))
    assert totals==[(16,24),(25,40),(12,17),(9,12),(1,0)]
    assert sum(n for n,_ in totals)*4+len(totals)==257
    assert sum(k for _,k in totals)*4==372


def test_reject_ineligible_inputs(api,tmp_path):
    native,_=api
    with pytest.raises(ValueError,match='outside checkout'):
        native.stage(tmp_path,tmp_path,ROOT/'artifact')
    with pytest.raises(ValueError,match='Invalid pixel'):
        native.offsets(0)
    fake=tmp_path/'BROOKLYN'
    fake.write_bytes(b'irrelevant bytes')
    with pytest.raises(ValueError,match='edition'):
        native.sheet(fake,())
    (tmp_path/'receipts.json').write_bytes(b'{}')
    with pytest.raises(ValueError,match='Tile receipt drift'):
        native.stage(tmp_path,tmp_path,tmp_path/'test.json')


def test_grid_orientation_and_pixel_centers(api):
    _,camera=api
    x,y=camera.indices((0,0),5,5,5,(2**17,2**17))
    assert x[2,2]==pytest.approx(-.5,abs=1e-6)
    assert y[2,2]==pytest.approx(-.5,abs=1e-6)
    assert np.all(np.diff(x,axis=1)>0) and np.all(np.diff(y,axis=0)>0)
    assert np.allclose(x[2,:],x[0,:],atol=1e-5)
    assert np.allclose(y[:,2],y[:,0],atol=1e-5)


def test_year_and_gap_controls(api):
    _,camera=api
    random=np.random.default_rng(1)
    images={year:random.integers(0,256,(640,640,3),dtype=np.uint8) for year in (1924,1951)}
    xy=np.meshgrid(*[np.arange(640,dtype='float32')]*2)
    _,mask,result=camera.measure({'year':1924},images[1924],images,xy,[dict(axis='x',start=100,end=128)])
    assert not mask[:,98:130].any() and mask[320,97] and mask[320,130]
    assert result['score']==1 and result['mae']==0
    assert max(result[k] for k in ('wrong_year','flipped','shift_max'))<.02


def test_frozen_browser_receipts(api):
    import csv
    native,_=api
    folder=ROOT/'research/r1/sixth/native'
    m=json.loads((folder/'review.json').read_text())
    assert not any(m[k] for k in ('accepted','public','historical_registration','release',
                                  'ground_checks_accepted','complete_families'))
    assert m['receipt']==native.digest((native.OUT/'receipts.json').read_bytes())
    for path,sha in m['evidence'].items():
        assert native.digest((folder/path).read_bytes())==sha
    with (folder/'windows.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len({r['name'] for r in rows})==257
    assert sum(int(r['overlaps']) for r in rows)==372
    for r in rows:
        assert r['source_rgb']==r['render_rgb'] and int(r['pixels_changed'])==0
        slug,year,cell=r['name'].split('-')
        a=m['areas'][slug]
        if year=='1947':
            a=a['topo']
            assert a['parent']==native.SHEETS[a['sheet']][1]
        assert int(r['x'])==a['columns'][ord(cell[0])-65]
        assert int(r['y'])==a['rows'][int(cell[1])-1]
    with (folder/'camera.csv').open() as f:
        shots=list(csv.DictReader(f))
    widths={'charlotte_st':[700,160],'eastern_pkwy':[700,180,85],
            'union_square':[600,170],'astoria_33_31':[560,120]}
    assert {(s['area'],int(s['width']),int(s['year']),int(s['layout'])) for s in shots}=={
        (slug,n,y,w) for slug,nums in widths.items() for n in nums for y in (1924,1951) for w in (1440,390)}
    assert len(shots)==36 and sum(int(r['pixels']) for r in shots)==13191824
    for r in shots:
        assert r['accepted']=='False'
        assert float(r['score'])>max(float(r[k]) for k in ('wrong_year','flipped','shift_max'))
