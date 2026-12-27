"""Regression checks for scene controls and independently scored comparisons."""
from pathlib import Path
from copy import deepcopy
import sys
import pytest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/r1/fortieth'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1an_resize import validate_passes,edges
    from r1ah_catalog import build,register,locations,link,classify,GROUPS
    from r1an_pages import template
    from r1an_corners import aligned,project
finally:
    sys.path.pop(0)


def test_all_controls_are_open_and_located(tmp_path):
    build(tmp_path,controls=True)
    reg=register(tmp_path,'R1AN')
    folders=('thirtysixth','thirtyseventh','thirtyeighth','thirtyninth','fortieth')
    classify(reg,*(DATA.parent/f for f in folders))
    sources=locations(DATA/g/'trace.csv' for g in GROUPS)
    link(reg,sources,{},'R1AN_')
    cells=[c for group in reg.values() for c in group]
    assert len(cells)==480 and sum(bool(c['notes']) for c in cells)==313
    assert sum(len(c['notes']) for c in cells)==655
    notes=[n for c in cells for n in c['notes'] if n['report'].startswith('R1AN_')]
    assert len(notes)==21 and all(n['status']=='open' and n['trace'] for n in notes)
    refs=[t for n in notes for t in n['trace']]
    assert len(refs)==36 and len({t['sha256'] for t in refs})==20


def test_each_pass_requires_its_own_matrix_and_identity():
    base=dict(uid='a',panels=[],css=[0,0,390,440],inventory={'attached':['a','b']},
              ground=dict(modelMatrix=[1],projectionMatrix=[2],viewMatrix=[3]),hits=1)
    shots=[dict(deepcopy(base),mode=m) for m in ('all','coded','isolated','repeat')]
    validate_passes(shots)
    for k in base['ground']:
        swapped=deepcopy(shots)
        swapped[1]['ground'][k][0]+=1
        with pytest.raises(ValueError):
            validate_passes(swapped)
    shots[2]['inventory']['attached'].pop()
    with pytest.raises(ValueError):
        validate_passes(shots)


def test_edge_samples_count_lower_ground_only():
    image=np.zeros((120,24,3),dtype=np.uint8)
    mask=image.copy()
    mask[10:110,4:20,0]=255
    coded=mask.copy()
    coded[50:51,:]=[0,255,0]
    coded[104:106,:]=[0,255,0]
    image[10:]=[64,64,64]
    result=edges(image,mask,coded)
    assert result==dict(lowerInterior=126,lowerTerrain=28,columns=16,median=64.0)


def test_page_hooks_preserve_prior_reader():
    text=template()
    assert 'showScan(item);' in text and 'showMap(current);' in text
    assert 'sheet.src=images[' not in text
    assert 'crypto.subtle.digest' in text and 'request!==scanRequest' in text
    assert text.count('/*RECORDS*/')==1


def test_wrong_manhattan_turn_gives_smaller_error():
    result=aligned([53.0012-69.8688j,49.6278-76.1394j,56.0052-142.9696j])
    assert result['match']==[554.55,1200.73]
    assert result['misses']==[6.56,6.07,.22]
    assert project(dict(projection=[.2,0,0,0,0,.3],target=[1,2,0]),1+2j)==[466,453]


def test_queens_strip_challenge_is_not_a_registration():
    import csv
    with (DATA/'queens/test.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==15
    inside=[(r['bin'],float(r['shift_toward34_m'])) for r in rows if r['center_inside']=='True']
    assert inside==[('4008898',0),('4008898',2),('4008898',6.259),('4008899',6.259)]


def test_blank_early_inquiries_remain_separate():
    from collections import Counter
    sys.path.insert(0,str(ROOT/'scripts'))
    try:
        from r1an_inquiries import plan
    finally:
        sys.path.pop(0)
    records=plan()
    assert Counter(q['action'] for q in records)=={'evidence':44,'reframe':32,'authority':26}
    assert {k:sum(q['id'].startswith(k) for q in records) for k in ['BX','BK','MN','QN']}=={
        'BX':31,'BK':32,'MN':19,'QN':20}
    assert all(q['status']=='open' for q in records)
