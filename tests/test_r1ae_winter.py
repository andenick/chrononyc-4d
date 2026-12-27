"""Synthetic and measured controls for the winter comparison and visual register."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

BASE=Path(__file__).resolve().parents[1]
DATA=BASE/'research/r1/thirtyfirst'
sys.path.insert(0,str(BASE/'scripts'))
try:
    from r1u_coverage import build
    from r1ae_winter import supports, score, compare
finally:
    sys.path.pop(0)


def test_mask_thresholds_and_repeat():
    actual=np.full(6,50.)
    masks=supports(actual,actual+[0,5,6,1,1,0],np.zeros(6),np.array([200,255,255,199,0,100]),
                   actual+[13,12,16,-13,0,1])
    assert masks['visible'].tolist()==[True,True,False,False,False,False]
    assert masks['paired'].tolist()==[True,False,False,True,False,False]
    assert masks['whole'].all()


def test_controls_and_support_cannot_be_dropped():
    obs=np.arange(404)
    other=-obs
    good=[obs]+[other]*8
    mask=obs<101
    assert score(obs,good,mask)['passed']
    assert not score(obs,good,obs<100)['passed']
    assert not score(obs,good[:-1]+[obs],mask)['passed']
    x=np.arange(410)
    assert not score(x,[x]+[-x]*8,x<101)['passed']


def test_dpr_and_wrong_side():
    src=np.zeros((720,1200,3),np.uint8)
    scene=np.full_like(src,200)
    image=scene.copy()
    image[:,:300]=src[:,:300]
    image[:,285:315]=17
    assert all(d['passed'] for d in compare(image,src,scene,.25,2).values())
    assert not compare(image,src,scene,.25,1)['source']['passed']
    assert not compare(image,scene,src,.25,2)['scene']['passed']


def test_frozen_scores():
    rows=list(csv.DictReader((DATA/'scores.csv').read_text().splitlines()))
    groups=json.loads((DATA/'scores.json').read_bytes())
    assert set(groups)=={'BK24','BK96','BKnew','BX'}
    assert len(rows)==108
    assert len({(r['group'],r['mode'],r['population']) for r in rows})==108
    for group,sizes in groups.items():
        assert sizes['total']==sum(v for k,v in sizes.items() if k!='total')
        for row in (r for r in rows if r['group']==group):
            expected=sizes['total'] if row['population']=='whole' else sizes['both']+sizes[row['population']+'_only']
            assert int(row['n'])==expected
    for group,val in [('BK24','-0.21684'),('BK96','-0.0786')]:
        match=[r for r in rows if r['group']==group and r['population']=='whole' and r['mode']=='normal']
        assert match[0]['fixed']==val and match[0]['passed']=='False'


def test_extend_open_register(tmp_path):
    build(tmp_path,winter=True)
    rows=list(csv.reader((tmp_path/'matrix.csv').read_text().splitlines()))
    assert rows[0][4]=='R1T_through_R1AE_observations'
    assert len(rows)==481 and {r[-1] for r in rows[1:]}=={'open'}
    assert sum(int(r[4]) for r in rows[1:])==329
    assert sum(r[4]!='0' for r in rows[1:])==212
