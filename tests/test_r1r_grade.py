"""Private ground fit, exclusions and camera controls. No assertion of historical accuracy."""
import json
from pathlib import Path
import sys
import numpy as np
import pytest
from shapely.geometry import Polygon


BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'scripts'))
try:
    import r1r_section as s
    from r1r_pair import pair
finally:
    sys.path.pop(0)


def read(key):
    return json.loads((s.E/(key+'.json')).read_bytes())


def test_no_ground_substitution():
    assert not s.statistics([])['valid']
    assert not s.statistics([1]*3)['valid']
    assert s.statistics([1]*4)['valid']
    assert not s.statistics([1,1,1,2])['valid']
    cloud=np.array([[x,y,6,2,1] for x in (.25,.5,.75) for y in (.25,.5,.75)])
    view=dict(bin='x',eye=[0,0,1.65],target=[12,0,4])
    shape=Polygon([(10,-1),(13,-1),(13,1),(10,1)])
    row=s.profile(cloud,view,shape,6)
    assert not row['eye']['valid'] and row['relative'] is None and row['end'] is None


def test_off_axis_overlap():
    shape=Polygon([(7,0),(5,1),(13,1),(13,-1),(9,-1)])
    view=dict(bin='x',eye=[0,0,1.65],target=[12,0,4])
    cloud=np.array([[x,y,6,2,1] for x in np.arange(-1,12,.25) for y in (-.75,.75)])
    row=s.profile(cloud,view,shape,8)
    assert row['relative']==-.35 and row['face']==7
    assert [w['before'] for w in row['sections']]==[True,True,False,False,False]


def test_correction():
    a,b=read('section/first'),read('section/profile')
    assert len(a)==len(b)==9
    assert sum(len(v['sections']) for v in b.values())==152
    assert sum(w['before'] for v in b.values() for w in v['sections'])==146
    assert {k for k in b if a[k]!=b[k]}=={'bxCorner'}
    assert a['bxCorner']['sections'][14]['before'] and not b['bxCorner']['sections'][14]['before']
    assert all(v['base']==v['ring'] and v['ringCount']>=30 and v['eye']['valid'] for v in b.values())
    assert {k for k,v in b.items() if v['relative']<0}=={'bkFront','bkWing','bxCorner'}


def test_independent_flight():
    a,b=read('verification/4920'),read('section/profile')
    prior=pair(b,a)
    assert prior==read('section/earlier')
    assert {k for k,v in prior.items() if v['eye'] is None}=={'bankfront','bkWing'}
    assert prior['bxCorner']['grade'][14:] == [None]*6
    assert b['bkFront']['sections'][21]['mid']-prior['bkFront']['grade'][21]==pytest.approx(.315)
    a['locations']['bxWalk']['stations'][0]['m']=10
    with pytest.raises(ValueError):
        pair(b,a)


def test_preserve_render_failures():
    a,b=read('section/a'),read('section/b')
    assert a['app']!=b['app']
    for record in [a,b]:
        assert not record['errors'] and record['checks']==152 and len(record['captures'])==36
    checks=read('section/metrics')
    assert {k for k,v in checks.items() if v['survey']['base_band']>1000}=={'bkFront','bkWing','bxCorner'}
    assert all(x['revised']==(['trace'] if k=='bkFront' else []) for k,v in checks.items() for x in v.values())
