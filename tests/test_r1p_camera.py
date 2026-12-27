"""Validate documented private browser results. These do not accept a historical reconstruction."""
import json
from pathlib import Path

import pytest

BASE=Path(__file__).resolve().parents[1]/'research/r1/sixteenth'


def read(name):
    return json.loads((BASE/(name+'.json')).read_bytes())


def test_ledger_revisions():
    a,b,c=[read('camera/'+v) for v in ['first','second','final']]
    assert len({x['app'] for x in [a,b,c]})==3
    assert [len(x['frames']) for x in (a,b,c)]==[103,289,316]
    assert set(a['frames'])<set(b['frames'])<set(c['frames'])
    assert all(not x['errors'] for x in (a,b,c))
    assert a['sources']==b['sources']==c['sources'] and len(c['sources'])==27
    assert all(k.startswith('bx-ledge-') for k in set(c['frames'])-set(b['frames']))
    book=read('camera/ledger')
    assert not book['errors'] and book['passes']==3*len(c['frames'])


def test_independent_camera_bounds():
    check=read('verification/b')
    assert check['app']==read('camera/second')['app']
    assert not check['public'] and not check['accepted']
    assert all(all(values.values()) for values in check['negative'].values())
    assert check['summary']['wrong_id_interior']==0
    assert check['summary']['strict_depth_pass']<len(check['frames'])
    for key,v in check['frames'].items():
        assert v['id_pass'] and v['agenda_pass']
        if '-wide' in key or key.endswith('-plan126'):
            assert v['border']==0


def test_school_ledge_exception_remains_explicit():
    ledge=read('pilots/ledge')
    assert ledge['app']==read('camera/final')['app']
    views=ledge['views']
    assert len(views)==27
    for name in ('orbit90','orbit270','wide90','wide270'):
        r=views[name]
        assert r['filled']==r['old_holes']>0 and r['new_holes']==0
    assert all(v['changed_roof']==0 for v in views.values())
    assert views['plan']['edge_added']==592
    assert views['plan']['depth_changes_existing']==views['plan']['max_abs_z_mm']==0
    assert sum(v['new_holes'] for v in views.values())==20


@pytest.mark.parametrize('area',['bx','bk'])
@pytest.mark.parametrize('layer',['4920','9306'])
def test_roof_interior(area,layer):
    data=read('camera/roofs')[area+'-'+layer]
    r=data['interior']
    assert r['same_pilot']['covered']==r['same_study']['covered']
    assert r['same_study']['mae']<r['same_pilot']['mae']
    assert r['study']['covered']>=.98*r['samples']
    assert data['edge']['study']['mae']>r['study']['mae']


def test_directions_and_ui():
    r=read('camera/motion')
    assert not r['errors']
    assert len(r['widths'])==12 and all(v==[0,[]] for v in r['widths'].values())
    assert len(r['sweeps'])==4
    for name,rows in r['sweeps'].items():
        angles=[v for _,v,_ in rows[1:-1]]
        assert rows[-1][1]==0 and max(angles)-min(angles)>340
        assert angles==sorted(angles,reverse=name.endswith('-ccw'))
