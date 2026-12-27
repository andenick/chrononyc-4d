"""Private R1I comparison invariants. No network, GIS service or local cache needed."""
from base64 import b64encode
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import r1i_sightlines as model
import r1i_measure as inspect_view

HERE=model.HERE
PIN=json.loads((HERE/'inputs.json').read_bytes())
CHECKS=json.loads((HERE/'checks.json').read_bytes())


def test_no_promotion_or_stale_build():
    for obj in [PIN,CHECKS,model.RUN]:
        assert obj['accepted'] is False and obj['public'] is False
        assert set(obj['areas'])=={'charlotte_st','eastern_pkwy','union_square','astoria_33_31'}
    assert not PIN['preview']
    assert PIN['prior']==json.loads((model.PREVIOUS/'checks.json').read_bytes())['payload']
    assert model.RUN['date']=='2026-07-15'
    assert len(CHECKS['app'])==64


def test_blind_geometry_and_holdout_are_distinct():
    folder=HERE.parent/'height'
    lock=json.loads((folder/'freeze.json').read_bytes())
    assert PIN['study']==lock['geometry']
    for name,sha in lock['files'].items():
        assert model.digest((folder/name).read_bytes())==sha
    for slug,n in [('charlotte_st',6),('eastern_pkwy',11)]:
        data=PIN['areas'][slug]
        assert data['solids']==n
        assert data['surveys']['9306']['raw']==lock['training']!=data['surveys']['4920']['raw']


@pytest.mark.parametrize('slug',model.RUN['areas'])
def test_frame_denominators_and_frozen_controls(slug):
    data=PIN['areas'][slug]
    spec=model.RUN['areas'][slug]
    result=CHECKS['areas'][slug]
    roles=result['roles']
    assert result['frames']==sum(roles.values())
    assert roles['orbit']==60 and roles['earlier']==36
    assert roles['pose']==6*len(spec['poses'])
    assert roles['spot']>0 and roles['prior']==roles['recovered']==1
    assert result['max_pose']<.001 and result['max_ray_error']<.001
    assert 0<result['max_draws']<250
    assert sorted(result['shifted'])==sorted(data['photos'])==model.YEARS
    assert all(len(v)==4 and max(v)<.97 for v in result['shifted'].values())
    assert set(data['poses'])==set(spec['poses'])|{f'o{i}' for i in range(0,360,30)}
    for name,pose in spec['poses'].items():
        assert data['poses'][name]['spec']==pose
    for v in result['views']:
        if v['adjusted']:
            assert v['grade']['n']>=5 and spec['poses'][v['view']][2]==1.65


def test_readback_accounts_for_every_missing_sample():
    with (HERE/'surfaces.csv').open() as f:
        rows=list(csv.DictReader(f))
    records={(r['area'],r['layer'],r['model'],r['band']):r for r in rows}
    assert len(records)==len(rows)==48
    for key,r in records.items():
        assert int(r['coverage'])+int(r['missing'])==int(r['observations'])
        assert int(r['outside'])<=int(r['missing']) and r['accepted']=='False'
        if key[3]=='whole':
            for k in ['observations','missing','coverage']:
                assert int(r[k])==sum(int(records[(*key[:3],band)][k]) for band in ['edge','inset'])
        if key[0]=='astoria_33_31':
            assert r['mae']==records[(*key[:2],'old',key[3])]['mae']
    assert int(records['charlotte_st','4920','old','inset']['missing'])==1132
    assert int(records['eastern_pkwy','4920','study','edge']['missing'])==15


def test_ray_both_faces_and_near_far_rejection():
    tri=np.array([[1,-1,-1],[1,1,-1],[1,0,1]],float)
    eye=np.zeros(3)
    aim=np.array([2.,0,0])
    for t in (tri,tri[::-1]):
        assert inspect_view.intersect(np.array([t*3,t,t*.01]),eye,aim)==1.
        assert inspect_view.intersect(np.array([t*3,t*.01]),eye,aim) is None


def test_sparse_grade_cannot_shift_eye():
    obs=np.array([[0.,0.,.3]]*4+[[2.,0.,100.]])
    with pytest.raises(ValueError,match='Unsupported local ground'):
        inspect_view.check_grade(dict(grade=dict(n=4,z=.3),adjusted=True),obs,
                                 dict(spec=[90,60,1.65],eye=[0,0,1.65]))


def test_first_returns_cannot_be_swapped(tmp_path):
    raw=np.array([[0,0,0],[150,100,200]],dtype='<i2').tobytes()
    info=dict(ground=1,first=1,payload=b64encode(raw),sha256=model.digest(raw))
    area=dict(anchor=[10,10],surveys={'test':info})
    path=tmp_path/'first.npy'
    np.save(path,[[11.5,11,2]])
    inspect_view.observations(area,'test',path)
    np.save(path,[[11.5,11,2.02]])
    with pytest.raises(ValueError,match='Wrong first returns'):
        inspect_view.observations(area,'test',path)


def test_one_pixel_drift_fails(tmp_path):
    pixels=np.random.default_rng(42).integers(0,256,(560,900),dtype='uint8')
    a,b=tmp_path/'a.png',tmp_path/'b.png'
    Image.fromarray(pixels).save(a)
    assert len(inspect_view.displacement(a,a))==4
    pixels[0,0]^=1
    Image.fromarray(pixels).save(b)
    with pytest.raises(ValueError,match='Aerial transfer'):
        inspect_view.displacement(a,b)


def test_no_in_repo_build():
    with pytest.raises(ValueError,match='outside Git'):
        model.build(None,None,None,None,ROOT/'viewer/public')
