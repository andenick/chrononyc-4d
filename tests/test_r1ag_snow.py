"""Guard the private evidence links and independent surface toggles."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ag_snow import angles, effects, DATA, MODES, SCENES
    from r1ag_field import attach, compact, PLATES, register, traces
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def test_factorial_keeps_all_four_backgrounds():
    a={name:np.array([i+9*(i==7),i],np.uint8) for i,name in enumerate(MODES)}
    result=effects(a)
    for key,bit in zip(('ground','up','other'),(1,2,4)):
        assert result[key]['average']==bit+9/8
        assert len(result[key]['pairs'])==4
        assert sum(row['over8'] for row in result[key]['pairs'].values())==1


def test_normals_and_geometric_slopes_can_disagree():
    tags=dict(up=np.array([1,0,1,0],bool),other=np.array([0,1,0,0],bool))
    mask=np.array([[1,255,255],[255,0,255],[255,255,253],[255,0,255]],np.uint8)
    result=angles(tags,mask)
    assert result['n']==2
    assert result['0.7']['geometric_only']==result['0.7']['normal_only']==1


def test_no_open_reference_promoted(tmp_path):
    build(tmp_path,snow=True)
    refs=traces(DATA.glob('*/trace.csv'))
    records=attach(register(tmp_path,'R1AG'),refs)
    rows=[q for area in records.values() for q in area]
    assert len(rows)==480 and all(q['status']=='open' for q in rows)
    assert sum(bool(q['notes']) for q in rows)==240
    notes=[n for q in rows for n in q['notes']]
    assert len(notes)==404 and sum('trace' in n for n in notes)==len(refs)==37
    assert set(PLATES.values())<={t['sha256'] for n in notes for t in n.get('trace',[])}
    with pytest.raises(ValueError):
        attach({},refs)


@pytest.mark.parametrize('url',['javascript:alert(1)','https://user@archive.org/a','https://archive.org.invalid'])
def test_refuse_unverified_locator_hosts(tmp_path,url):
    p=tmp_path/'traces.csv'
    p.write_text(f'id,observation,url,locator,sha256\na,b,{url},p19,\n')
    with pytest.raises(ValueError):
        traces([p])


def test_embed_identical_bytes_only_once():
    images={'a':'123','b':'234','c':'123','d':'123'}
    assert compact(images)=={'c':'a','d':'a'}
    assert images=={'a':'123','b':'234'}


def test_every_score_includes_each_decoy():
    study=json.loads((DATA/'scores.json').read_bytes())
    assert study['light']['same_image'] and all(study['deep']['prior'].values())
    rows=list(csv.DictReader((DATA/'scores.csv').open()))
    assert len(rows)==60
    for group in SCENES:
        assert study[group]['repeat']
        assert set(study[group]['scores'])==set(MODES)|{'image','repeat'}
    for row in rows:
        info=study[row['group']]['scores'][row['mode']][row['population']]
        assert len(info['correlations'])==9
        assert abs(info['correlations']['upright']-float(row['fixed']))<=.0000051
        assert (row['passed']=='True')==(info['gap']>0 and float(row['kept'])>=.25 and int(row['n'])>100)


def test_posthoc_edge_check_preserves_deep_failure():
    data=json.loads((DATA/'scores.json').read_bytes())
    for group in SCENES:
        check=data[group]['sensitivity']
        assert check['maxChangeOnGround']>0 and check['maxChangeInside']==0
        assert check['interior']['all']['passed']==(group!='deep')


def test_screen_measurements_cover_each_panel():
    with (DATA/'display.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==339 and len({r['frame'] for r in rows})==113
    for part in ('left','right','plate'):
        assert len({r['frame'] for r in rows if r['part']==part})==113
    assert all(float(r['r'])>.94 for r in rows)
