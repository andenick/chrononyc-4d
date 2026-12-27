"""Independent invariants for the R1AI orbit, archive and facade review."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ai_surface import partition,check_draw,DATA,PLAN
    from r1ai_facade import band
    from r1ah_catalog import GROUPS,locations,link,register,build,traces,attach
    from qa_r1ai_coverage import expected
finally:
    sys.path.pop(0)


def test_partition_recovers_between_and_within():
    side=np.array([True,True,False,False])
    parts={'left':side,'right':~side}
    a=[1.,1.,2.,2.]
    b=[2.,2.,1.,1.]
    c=partition(a,a,b,parts)
    assert c['between']==pytest.approx(2) and c['within']==0
    d=partition([0,1,1,0],[0,1,1,0],[1,0,0,1],parts)
    assert d['within']==pytest.approx(2) and d['between']==0
    with pytest.raises(ValueError):
        partition(a,a,b,{'left':side,'right':side})
    with pytest.raises(ValueError):
        partition(a,a,[1]*4,parts)


def test_tagged_suppression_requires_actual_counts():
    e=dict(covers=dict(terrain={'.425':3},model={'.425':15}),tagDraws=15,skipped=15,
           ground=dict(uInspectAerial=False,uColorizeMix=1,uR1Mask=0))
    check_draw('terrain',e)
    for mode in ('terrainNative','all','none','bad'):
        with pytest.raises(ValueError):
            check_draw(mode,e)
    e['skipped']=14
    with pytest.raises(ValueError):
        check_draw('terrain',e)


def test_preserve_entire_orbit():
    rows=list(csv.DictReader((DATA/'scores.csv').open()))
    detail=json.loads((DATA/'scores.json').read_bytes())
    assert len(detail)==24
    assert sorted((int(r['year']),r['mode'],r['population']) for r in rows)==sorted(
        (yr,m,p) for yr in PLAN['years'] for m in PLAN['modes'] if m!='tag' for p in ('whole','interior'))
    assert [(r['year'],r['mode'],r['population'],r['rival']) for r in rows if r['passed']=='False']==[
        ('1996','none','whole','2024')]
    for rec in detail.values():
        for rival,v in rec['pairs'].items():
            assert v['between']+v['within']==pytest.approx(v['gap'],abs=2e-9)
            assert v['gap']==pytest.approx(rec['whole']['selected']-rec['whole'][rival],abs=2e-9)


def test_edge_precision():
    assert band([0,10,30,40],0)==[.5,.5,.5]
    assert band([0,10,30,40],1)==pytest.approx([18/42,.5,22/38])
    with pytest.raises(ValueError):
        band([0,4,22,32],2)


def test_preserve_unresolved_edges():
    result=json.loads((DATA/'facade-results.json').read_bytes())
    assert not result['approved'] and len(result['scans'])==6
    for r in result['scans'].values():
        assert len(r['samples'])==15
        for s in r['samples']:
            if s['cut']==24:
                assert 'range' not in s
            else:
                lo,_,hi=s['range']
                assert lo<=result['geometry']<=hi


def test_coverage_is_not_closure(tmp_path):
    build(tmp_path,orbit=True)
    reg=register(tmp_path,'R1AI')
    prior=DATA.parent/'thirtyfourth'
    attach(reg,traces((DATA.parent/'thirtythird').glob('*/trace.csv')))
    link(reg,locations(prior/g/'trace.csv' for g in GROUPS),
         locations([prior/'supplement.csv',*(prior/g/'legacy.csv' for g in GROUPS)]))
    link(reg,locations(DATA/g/'trace.csv' for g in GROUPS),
         locations(DATA/g/'legacy.csv' for g in GROUPS),'R1AI_')
    rows=[q for group in reg.values() for q in group]
    assert len(rows)==480 and all(r['status']=='open' for r in rows)
    for by,n in [('period',40),('question',48)]:
        for status,count in [('empty',196),('locator',225),('report',278)]:
            table=expected(reg,by,status)
            assert len(table)==n
            if status=='empty':
                assert sum(k for _,_,k,_ in table)==count
            else:
                assert sum(len(s) for _,_,_,r in table for _,s in r or [])==count
    assert sum(len(n.get('trace',[])) for q in rows for n in q['notes'])==245
