"""Guard the private terrain test against infill, source leakage and false coverage."""
import json
from pathlib import Path
import sys
import numpy as np

SCRIPTS=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
try:
    from r1s_terrain import ROOT,share,read,training
finally:
    sys.path.pop(0)


def doc(name):
    return read(ROOT/(name+'.json'))


def test_reserve_strips_across_zero():
    x=np.array([-2.5,-2.001,-2.,-.001,0.,.49,.50,2.5,2.51,3.,3.2])
    p=np.column_stack((x,x,x,np.full(len(x),2)))
    p[-1,3]=1
    assert list(training(p)[:,0])==[-2.,-.001,.50,3.]


def test_shared_corners_never_bridge_voids():
    def row(s,t,z):
        return [s,t,z,z,z,z,8]
    a=row(1,0,10000)
    b=row(3,0,10150)
    c=row(3,2,10151)
    assert share([a,c])==[a,c]
    assert share([a,b])[0][3:5]==[10075,10075]
    assert share([a,b,c])[0][3:5]==[10075,10000]
    assert a==row(1,0,10000)


def test_frozen_geometry_and_rejections():
    a,b,log=map(doc,['a','b','audit'])
    assert set(a)==set(b)==set(log) and len(a)==9
    assert sum(map(len,a.values()))==429 and sum(map(len,log.values()))==456
    assert {k:share(v) for k,v in a.items()}==b
    for key,rows in log.items():
        assert [(s,t,n) for s,t,*z,n in b[key]]==[
            (r['s'],r['left'],r['n']) for r in rows if r['reason']=='fit']
    assert len([w for w in log['bxCorner'] if w['reason']=='wall'])==18
    assert not any(s==13 for s,t,*z in b['bkFront'])


def test_primary_and_revised_images():
    a,b,c=map(doc,['runA','runB','runC'])
    assert len({r['app'] for r in (a,b,c)})==3
    assert b['captures']==c['captures']
    for run in [a,b,c]:
        assert len(run['picked'])==len(run['captures'])==18 and not run['errors']
    r=doc('metrics')
    assert set(r)==set(c['captures'])
    assert sum(row['b']['px'] for row in r.values())==299585
    for key,v in r.items():
        for row in v.values():
            assert row['covered_other']==0 and row['max_mm']<3
            assert bool(row['covered_target'])==key.endswith(('bankcorner','bkFront'))


def test_unmatched_points_retained():
    paired=json.loads((ROOT.parent/'verification/paired.json').read_text())
    per_view=[v['comparison'] for v in paired['poses'].values()]
    assert sum(v['n'] for v in per_view)==2353
    assert sum(v['void_both'] for v in per_view)==49
    assert sum(v['b']['matched'] for v in per_view)==2304
    assert sum(v['b']['flags'] for v in per_view)==9
    assert paired['poses']['bkFront']['comparison']['n']==281
