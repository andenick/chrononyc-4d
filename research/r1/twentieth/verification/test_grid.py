"""R1T offline controls."""
from verify_grid import *
import pytest


def test_surface():
    cell=[-1,5,1000,1400,1600,1200,9]
    right=[1,5,1420,1820,2020,1620,7]
    grid=Surface([cell,right])
    hit=grid.heights(np.array([[-1,5],[-1.5,5.5],[-2,4],[0,4],[1,6.01]]))
    np.testing.assert_allclose(hit[:3],[1.3,1.25,1])
    assert np.isinf(hit[3]) and np.isnan(hit[4])
    assert Surface([[1,1,1000,2000,3000,5000,4]]).heights(np.array([[1,1]]))[0]==2
    assert grid.edges()['open']==1
    with pytest.raises(ValueError):
        Surface([cell,cell])


def test_mask():
    p=np.array([[-2.5,1],[-2.7,1],[.49,1],[-.5,1],[.5,-1.5],[.5,1.5]])
    x,y=split(p,np.array([False,False,False,True,False,False]))
    assert x.tolist()==[True,False,True,False,False,False]
    assert y.tolist()==[False,True,False,False,True,False]
    assert not (x&y).any()


def test_loss():
    a=np.array([2.3,np.nan,2,2])
    b=np.array([2.1,2,np.nan,np.inf])
    r=compare(a,b,np.array([2,2,2,2]))
    assert (r['common'],r['lost'],r['gained'])==(1,2,1)
    assert r['all_b']['ambiguous']==1
    assert r['common_a']['flags']==1 and r['common_b']['flags']==0


def test_corner_precision():
    pose=read(EYES/'4920.json')['locations']['bankcorner']['pose']
    eye,rot=frame(pose)
    rect=np.array([[24,-62],[26,-62],[26,-60],[24,-60]])
    along,left=((rect-eye)@rot).T
    assert min(along)==0 and max(along)<36 and max(abs(left))<6
    for key in ['a','b','c']:
        rows=read(HERE.parent/'grid'/(key+'.json'))['union_square']
        n=[r[-1] for r in rows if r[:2]==[25,-61]]
        assert n==([] if key=='a' else [26])


def test_saved_trials():
    for key,count,covered in [('a',564,1),('b',378,2),('c',674,9)]:
        data=read(HERE/(key+'.json'))
        assert data['source']==pin(HERE.parent/'grid'/(key+'.json'))
        assert pin(HERE/'design.json')==data['design']
        assert sum(r['audit']['full'] for r in data['areas'].values())==count
        assert sum(p['eye'] is not None for r in data['areas'].values() for p in r['poses'].values())==covered
        assert data['scores']['X']['n']==3077 and data['scores']['Y']['n']==710
        assert data['scores']['repeat']['matched']==100 and data['scores']['repeat']['void']==1
        assert data['scores']['prior']['all_a']['matched']==2304
        assert sum(r['earlier_unique'] for r in data['areas'].values())==2252
        if key=='c':
            assert data['extension']==pin(HERE/'extension.json')
            assert data['geometry']==pin(HERE/'c_geometry.json')
            for slug,item in data['recovery'].items():
                assert item['common']==read(HERE.parent/'grid/recovered.json')[slug]['matched']
                assert item['common']+item['new']==item['full']
                assert len(item['extra_X']['flagged_cells'])==item['extra_X']['flags']
                assert len(item['extra_Y']['flagged_cells'])==item['extra_Y']['flags']


def test_clipped_edge_hypothesis():
    captures=read(HERE/'screens_c.json')
    assert captures['design']==pin(HERE/'screen_design.json')
    failures=[hit for view in captures['screens'].values() for hit in view['failures']]
    assert len(failures)==12
    assert {(hit['col'],hit['row']) for hit in failures}=={(i,408) for i in range(5)}|{(2,411)}
    for hit in failures:
        face=hit['faces'][1]
        assert face['clipped_snap_16']
        assert round(face['snap_16']['depth_mm'])==hit['forward_depth_mm']
        assert abs(face['snap_256']['depth_mm']-hit['forward_depth_mm'])>20


def test_fragment_guard():
    d=read(HERE/'screens_d.json')
    delta=read(HERE/'edges.json')
    assert delta['d']==d['app'] and len(delta['changes'])==len(d['screens'])==18
    assert sum(v['visible'] for v in d['screens'].values())==472376
    for name,scene in d['screens'].items():
        assert not scene['failures'] and not scene['plan']['errors']
        diff=delta['changes'][name]
        for layer in ('color','id','depth'):
            assert diff[layer]['different']==(6 if name.endswith('bxCorner') else 0)
            assert not diff[layer]['outside_failures']
        assert diff['map']['different']==diff['trace']['different']==0
