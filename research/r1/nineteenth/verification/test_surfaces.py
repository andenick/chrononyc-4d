"""Analytic tests independent of local scene files."""
import numpy as np
import pytest
from evaluate_ground import Mesh, probes, reserve, scores, square, triangles, corners


def test_plane():
    # Millimetre inputs. z=12+0.2s-0.1v. Diagonal shared and a void beyond u=2.
    cell = [1,0,12100,12500,12300,11900,5]
    tri = triangles([cell])
    point = [[1,0],[1.25,.6],[.05,.5],[0,-1],[2,1],[2.1,.1]]
    for t in [tri,tri[:,::-1]]:
        z = Mesh(t).at(point)
        np.testing.assert_allclose(z[:5], [12.2,12.19,11.96,12.1,12.3])
        assert np.isnan(z[5])


def test_diagonal_and_void():
    q = [1,0,3000,4000,5000,9000,6]
    mesh = Mesh(triangles([q]))
    np.testing.assert_allclose(mesh.at([[1,0],[.5,.5],[1.5,-.5]]),[4,6.5,4])
    assert np.isnan(Mesh(triangles([])).at([[1,0]])[0])
    assert len(probes(3,2)) == 16
    np.testing.assert_allclose(probes(3,2).mean(0), [3,2])
    assert square(mesh,1,0)['n']==16


def test_seam():
    q = [1,0,3000,3000,3000,3000,6]
    r = [3,0,3010,3010,3010,3010,6]
    mesh = Mesh(triangles([q,r]))
    hit = mesh.at([[1.99,0],[2,0],[2.01,0]])
    assert np.isinf(hit[1])
    np.testing.assert_allclose(hit[[0,2]],[3,3.01])
    assert np.isclose(Mesh(triangles([q,[3,0,3001,3001,3001,3001,6]])).at([[2,0]])[0],3.0005)
    with pytest.raises(ValueError):
        Mesh(np.zeros((1,3,3)))
    with pytest.raises(ValueError):
        triangles([q,q])


def test_control():
    assert reserve(np.array([-2.51,-2.5,-2.01,-2,-.01,0,.49,.50,2.5])).tolist() == [False,True,True,False,False,True,True,False,True]
    s = scores([1.201,1.2,1.25,np.nan,np.inf,1],[1,1,1,1,1,np.nan])
    assert s['n']==6 and s['matched']==3 and s['flags']==2
    assert s['unsupported']==1 and s['void']==1 and s['ambiguous']==1
    assert scores([],[])['p95_abs'] is None


def test_shared_vertices():
    """Independent component oracle. A diagonal reaches another cell only through an edge."""
    from evaluate_ground import HERE, read
    a,b=[read(HERE.parent/'terrain'/(case+'.json')) for case in ('a','b')]
    checked=0
    for k,rows in a.items():
        base={(u,v):z for u,v,z,z1,z2,z3,n in rows if z==z1==z2==z3}
        assert len(base)==len(rows)==len(b[k])
        for u,v,*heights,n in b[k]:
            for (du,dv),z in zip([(-1,-1),(1,-1),(1,1),(-1,1)], heights,strict=True):
                x,y=u+2*du,v+2*dv
                connected=[base[u,v]]
                if (u,y) in base:
                    connected.append(base[u,y])
                if (x,v) in base:
                    connected.append(base[x,v])
                if (x,y) in base and len(connected)>1:
                    connected.append(base[x,y])
                expected=base[u,v] if max(connected)-min(connected)>150 else round(sum(connected)/len(connected))
                assert expected==z,(k,u,v,du,dv,z,expected)
                checked+=1
    assert checked==1716


def test_frozen_summary():
    from evaluate_ground import HERE, read, pin
    paired=read(HERE/'paired.json')
    assert paired['extension']==pin(HERE/'extension.json')
    for case in ['a','b']:
        report=read(HERE/(case+'.json'))
        assert report['design']==pin(HERE/'design.json')
        assert report['source']==paired['sources'][case]==pin(HERE.parent/'terrain'/(case+'.json'))
        assert len(report['poses'])==9
        assert sum(len(row['stations']) for row in report['poses'].values())==152
        assert sum(row['audit']['squares'] for row in report['poses'].values())==429
        assert sum(x['unique_held_corridor'] for x in report['areas'].values())==2252
        assert all(x['eye']['condition']=='resolved' for x in report['poses'].values())
        assert all(t['n'] in (0,16) for row in report['poses'].values() for item in row['stations']
                   for t in (item['center'],item['left'],item['right']))
        reserved=report['scores']['reserved']
        assert (reserved['matched'],reserved['void'],reserved['ambiguous'])==(2304,49,0)
        assert reserved['flags']==paired['all'][case]['flags']
        assert report['poses']['bkFront']['scores']['reserved']['flags']==reserved['flags']
        assert report['scores']['4920_center']['flags']==1
    assert paired['all']['a']['flags']==8 and paired['all']['b']['flags']==9
    assert paired['edges']['b']['open']<paired['edges']['a']['open']
