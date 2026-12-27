"""Verify public-source lineage, modern inventory isolation and plan camera controls."""
from collections import Counter
import importlib
import json
from pathlib import Path
import sys

import numpy as np
import pytest
from shapely import Polygon

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def api():
    sys.path.insert(0,str(ROOT/'scripts'))
    try:
        yield importlib.import_module('r1e_stage')
    finally:
        sys.path.pop(0)


@pytest.fixture(scope='module')
def scenes(api):
    return {s['slug']:s for s in importlib.import_module('r1b_windows').scenes() if s['slug'] in api.AREAS}


@pytest.mark.parametrize('slug,paths,held,widths',[
    ('charlotte_st',38,0,[700,160]),('eastern_pkwy',85,0,[700,180,85]),
    ('union_square',142,12,[600,170]),('astoria_33_31',41,0,[560,120])])
def test_extra_records_are_separate(api,scenes,slug,paths,held,widths):
    scene=scenes[slug]
    frozen=json.dumps(scene)
    d=api.dataset(scene)
    assert json.dumps(scene)==frozen
    assert not d['accepted'] and d['held']==held
    assert sum(bool(r['paths']) for r in d['other'])==paths
    assert set(r['id'] for r in d['other']).isdisjoint(r['id'] for r in scene['records'])
    assert all('start' not in r and 'mesh' not in r and 'height' not in r for r in d['other'])
    assert 'i9wp-a4ja' not in json.dumps(d)
    assert [p['width'] for p in d['plans']]==widths
    frame=api.Frame(scene)
    for p in d['plans']:
        assert not p['accepted'] and p['height_datum'] is None
        assert np.allclose(frame.local(*p['wgs84']),p['center'],atol=1e-5)
        assert p['span']==pytest.approx(p['width'],rel=.002)
        assert abs(p['north'])<.02


def test_accounting(api,scenes):
    datasets=[api.dataset(s) for s in scenes.values()]
    assert sum(d['total'] for d in datasets)==2101
    assert sum(len(s['records']) for s in scenes.values())+1==1391
    counts=Counter(r['group'] for d in datasets for r in d['other'])
    assert counts=={'Street centerline':117,'Program segment':4,'Park boundary':2,
                    'Unclassified structure':60,'Building':123,'Record only':392}


def test_clip_must_not_create_walls(api):
    frame=api.Frame({'box':[0,0,10,10],'extent':[0,0,10,10],'crs':3857})
    edges=api.lines(Polygon([(-5,-5),(5,-5),(5,5),(-5,5)]),frame)
    assert edges==[[[5,0],[5,5],[0,5]]]
    assert api.lines(Polygon([(-1,-1),(11,-1),(11,11),(-1,11)]),frame)==[]


def test_wrong_target_fails_closed(api,scenes):
    frame=api.Frame(scenes['astoria_33_31'])
    with pytest.raises(ValueError,match='Offsite'):
        frame.pose((1000,1000),560,'V-QN-01','test','test')


def test_swapped_area_rejected(api,scenes):
    scene=dict(scenes['union_square'],slug='astoria_33_31')
    with pytest.raises(ValueError,match='Anchor drift'):
        api.dataset(scene)


def test_projection_rejects_mislabeled_camera(api,scenes):
    scene=scenes['eastern_pkwy']
    pose=api.dataset(scene)['plans'][0]
    shot=dict(width=1440,canvas=dict(y=0,width=400,height=400),pose=pose,key=700,kind='plan',area='eastern_pkwy')
    pose.update(pixels=[400,400],projection=[2/180])
    blank=np.zeros((400,400,3),np.uint8)
    with pytest.raises(ValueError,match='Ground width'):
        importlib.import_module('r1e_projection').sample(scene,shot,blank,blank)
