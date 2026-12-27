import numpy as np
from rails import probes, route_xy, HEADS
from shapely import LineString


def test_positions():
    assert np.allclose(route_xy([[0,0],[512,512],[1024,1024]],[-30,-6,10,8]),[[-30,8],[-10,1],[10,-6]])
    assert np.allclose(np.diff(HEADS)[::2],1.435)
    line=LineString([(0,0),(30,0),(30,50)])
    offsets=probes(line)
    assert set(offsets)==set([0,-1.65,1.65,*HEADS])
    assert np.isclose(offsets[0].length,80)
    assert np.isclose(offsets[-1.65].coords[0][1],-1.65)
    assert np.isclose(offsets[1.65].coords[-1][0],30-1.65)


def test_projected_endcaps():
    from screen import support
    p=np.array([[0.,0.],[20.,0.]])
    x=np.array([-2.3675,1.,5.,20.9325])
    y=np.array([0.,2.3675,0.,0.])
    h,cap=support(p,x,y)
    assert np.allclose(h,[0.,0.,.9325,0.]) and cap.tolist()==[True,False,False,True]


def test_assets_and_probes():
    from rails import HERE,read
    j=read(HERE/'geometry.json')['pilots']
    k=read(HERE/'controls.json')['pilots']
    assert sum(x['inventory']['total'] for x in j.values())==279
    for slug,v in j.items():
        assert not any(row['overlapping'] for row in v['dates'].values())
        assert v['direct']['0']['supported']>v['direct']['0']['length']*.30
        assert v['direct']['0']['roadbed']>v['plus20E']['0']['roadbed']
        assert k[slug]['bounded_core_m2']['removed']>0
    assert k['eastern_pkwy']['curb_crossings'][0]['id']=='19225019619'
    assert 15.34<k['eastern_pkwy']['gap']['outside'][0]['length']<15.35


def test_initial_pilot_leak():
    from rails import HERE,read
    a=read(HERE/'legacy.json')
    assert not a['errors'] and len(a['rows'])==28
    rows=a['rows']
    assert not rows['initial']['checked'] and rows['bk-inherited']['checked']
    assert rows['bk-inherited']['draw']['enabled'] and rows['bk-inherited']['base']=='1951'
    assert rows['bx-2024']['disabled'] and rows['bx-return']['draw']['enabled']
    assert max(x['max_xy_delta_m'] for x in rows.values())<.0001


def test_probe_masks():
    from rails import HERE,read
    for v in ('a','b'):
        data=read(HERE/(v+'.json'))
        for code,site in data['sites'].items():
            cases=site['cases']
            assert len(cases)==20
            assert sum(t['forbidden']>0 for t in cases.values())==(10 if v=='a' else 0)
            assert max(item['outside_peak'] for item in cases.values())<=1
            assert max(item['outside_mm'] for item in cases.values())<7
            assert all(cases[key]['changed']==0 for key in ['1899','1951','zero'])
            assert all(cases[key]['body_core']==cases[key]['expected_core']>0 for key in
                       ['1900','1924','1940','1941','1948','1950','clock'])
            assert cases['1924']['caps']==(40 if code=='bk' else 0)


def test_end_caps_removed():
    from rails import HERE,read
    comp=read(HERE/'bc.json')
    assert comp['bx']['on_delta_counts']==[]
    assert len(comp['bk']['on_delta_counts'])==8
    assert sum(v for _,v in comp['bk']['on_delta_counts'])==320
    for code,site in read(HERE/'c.json')['sites'].items():
        assert len(site['cases'])==20
        assert all(row['forbidden']==row['caps']==0 for row in site['cases'].values())
        assert site['cases']['1924']['body_core']==(744 if code=='bx' else 247)


def test_full_pilot_guard():
    from rails import HERE,read
    b=read(HERE/'revised.json')
    assert not b['errors'] and len(b['rows'])==28
    assert b['x_z']==read(HERE/'legacy.json')['x_z']
    for name,state in b['rows'].items():
        expected=name in ('bx-requested','bk-requested','bx-final','bk-final')
        assert state['checked']==state['draw']['enabled']==expected
        assert not expected or state['base']=='1924'
        assert state['draw']['year']==int(state['hud'])
    assert b['rows']['bk-inherited']['disabled']
