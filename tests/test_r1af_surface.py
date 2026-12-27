"""Synthetic controls and regression checks on the measured, private R1AF study."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'research/r1/thirtysecond'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1af_surface import classify, contributions, split, SITES, MODES
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def test_mixed_edges_are_not_surfaces():
    a=np.array([[0,247,8],[246,0,0],[0,255,9],[255,0,0],[0,0,248],[0,130,130],[235,235,235]],np.uint8)
    m=classify(a)
    assert m['ground'].tolist()==[True,False,False,False,False,False,False]
    assert m['unknown'].tolist()==[False,True,True,False,False,True,True]
    assert np.all(np.sum(list(m.values()),axis=0)==1)


def test_correlation_components_are_additive():
    scene=np.arange(40)
    src=np.sin(scene)
    rival=src[::-1]
    masks={'a':scene<5,'b':scene>=5}
    parts=contributions(scene,src,rival,masks)
    assert sum(parts.values())==pytest.approx(np.corrcoef(scene,src)[0,1]-np.corrcoef(scene,rival)[0,1])
    assert contributions(scene,rival,src,masks)['a']==pytest.approx(-parts['a'])
    with pytest.raises(ValueError):
        contributions(scene,src,rival,{'a':scene<5})


@pytest.mark.parametrize('ratio',[1,2])
def test_phone_split_bounds_and_dpr(ratio):
    ref=np.zeros((264*ratio,320*ratio,3),np.uint8)
    scene=np.full_like(ref,255)
    a=ref.copy()
    a[:,160*ratio:]=255
    a[:,152*ratio:168*ratio]=107
    a[:24*ratio]=74
    a[-24*ratio:]=74
    assert all(k['in8']==1 for k in split(a,ref,scene,ratio,True).values())
    with pytest.raises(ValueError):
        split(a,ref,scene,ratio)
    a[:,19*ratio:25*ratio]=255
    assert not split(a,ref,scene,ratio,True)['source']['passed']
    assert list(split(a,ref,None,ratio,True))==['source']


def test_study_keeps_the_failed_comparisons():
    scores=list(csv.DictReader((HERE/'scores.csv').open()))
    populations={'whole','ground','common','visible','paired'}
    assert len(scores)==len(SITES)*2*len(MODES)*len(populations)
    assert set(r['population'] for r in scores)==populations
    d=json.loads((HERE/'scores.json').read_bytes())
    assert {r['group'] for r in scores}==set(d)=={s+'-'+m for s in SITES for m in ['feb','oct']}
    for row in scores:
        if row['population']!='whole':
            continue
        a=d[row['group']]
        assert sum(c['n'] for c in a['counts'].values())==int(row['n'])
        result=a['decomposition'][row['mode']]
        assert sum(result['components'].values())==pytest.approx(result['gap'],abs=3e-7)
        assert (result['gap']>0)==(row['passed']=='True')
    assert any(r['population']=='whole' and r['mode']=='normal' and r['passed']=='False' for r in scores)


def test_registry_retains_uncertainty(tmp_path):
    build(tmp_path,surfaces=True)
    items=list(csv.DictReader((tmp_path/'matrix.csv').open()))
    assert len(items)==480 and all(x['status']=='open' for x in items)
    assert sum(int(x['R1T_through_R1AF_observations']) for x in items)>329
