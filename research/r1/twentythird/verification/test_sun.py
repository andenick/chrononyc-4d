import numpy as np
from solar_check import project, orbital, area_xy


def test_displacement():
    a=np.array([[1.,2.,3.],[4.,5.,0.]])
    assert np.allclose(project(a,np.array([1.,-1.,1.])),[[-2,5],[4,5]])
    assert np.allclose(project(a,np.array([1.,-1.,1.]),(-2.,.5,0.)),[[-8,11],[4,5]])
    assert project(a,np.array([1.,1.,-1.])) is None
    assert project(a,np.array([0.,-1.,0.])) is None


def test_sun_sides():
    from datetime import datetime
    t=datetime.fromisoformat('1924-03-20T12:00:00+00:00').timestamp()
    assert orbital(t+3600*2,-74,41)[0]>0
    assert orbital(t+3600*8,-74,41)[0]<0
    assert orbital(t+3600*5,-74,41)[2]>0
    assert orbital(t+3600*17,-74,41)[2]<0


def test_duplicate_faces():
    t=np.array([[[0,0],[1,0],[0,1]],[[0,0],[0,1],[1,0]],[[2,3],[2,3],[3,4]]])
    assert np.isclose(area_xy(t).area,.5)


def test_solar_receipt():
    from solar_check import HERE, read, pin
    result=read(HERE/'results.json')
    assert result['pins']['design.json']==pin(HERE/'design.json')
    rows=result['cases']
    assert len(rows)==18
    assert [rows[k]['solar_min'] for k in ('ridge','summer')]==[710,784]
    assert max(v['error_deg'] for v in rows.values()) < .10
    assert min(v['plus30_deg'] for v in rows.values()) > 6
    assert min(v['east_reversed_deg'] for v in rows.values() if v['solar_min'] in {540,900}) > 80
    assert not rows['midnight']['daylight'] and 'three' not in rows['midnight']
    for row in rows.values():
        if row['daylight']:
            assert row['three']['max_error_m'] < .001
            assert row['three']['outside']==row['three']['plane_outside']==0
    assert all(not v['receiver']['fixed_inside'] for v in result['historical'].values())


def test_culling_challenge():
    from solar_check import HERE, read
    june=read(HERE/'faces.json')['cases']['167-12']
    assert june['box']['legacy']['count']==960
    assert june['box']['all']['count']==2600
    for obj in june.values():
        assert obj['legacy']['half_dark_iou'] > obj['all']['half_dark_iou']


def test_captured_transition():
    from solar_check import HERE, read
    for variant,failures,outside in [('b',6,129),('c',0,131),('d',0,0)]:
        rows=read(HERE/(variant+'.json'))['cases']
        assert len(rows)==6
        assert all(v['night'] and v['changed']==0 for v in rows['80-0'].values())
        masks=[v for day in rows.values() for v in day.values() if not v['night']]
        assert len(masks)==10 and sum(v['core'] for v in masks)==81425
        assert sum(v['missing_core']>0 for v in masks)==failures
        assert sum(v['extraneous'] for v in masks)==outside
        assert all(v['brightening']==0 for v in masks)
        if variant=='d':
            assert all(v['core_recall']==1 and v['plus20_recall']<.55 for v in masks)
            assert min(v['half_intensity_iou'] for v in masks)>.96
