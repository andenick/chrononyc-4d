"""The private sheet challenges R1X holds without changing any playback interval."""
import csv
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from r1y_cases import HERE,PREV,TARGET,read,ledger,reason,surface
    from r1y_sources import checked,require
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def test_ledger_is_exactly_the_empty_intervals():
    index=read(TARGET)
    cases=read(HERE/'intersections.json')
    with (PREV/'revised.csv').open() as f:
        held=[r for r in csv.DictReader(f) if r['route']=='primary' and not r['review']]
    assert len(held)==len(cases)==44
    other=ledger()
    for area,group in index.items():
        assert [r['uid'] for r in held if r['area']==area]==[item['id'] for item in group]
        for row in group:
            uid=row['id']
            assert cases[uid]['coverage']==1
            assert (row['other'],row['entry'])==other.pop(uid,('',None))
            assert (row['crop']>0)==(cases[uid]['outside']>0)
            assert row['union']<=row['percent']<=100
    assert not other and sum(bool(r['overlaps']) for r in cases.values())==33
    assert sum(bool(r['outside']) for r in cases.values())==3
    assert index['astoria_33_31'][-1]['alternate']==dict(id='5zhs-2jue-1231734-0',bin='4538648',percent=47.3,union=28.9)
    assert index['astoria_33_31'][1]['union']==50 and index['astoria_33_31'][1]['percent']==100


def test_hold_reasons_and_eligible_counterexample():
    row=dict(id='X',kind='historic',built=2005,end=2003)
    rules=dict(permanent=[],ranges={'X':[2006,2007]})
    assert reason(row,rules)=='Reversed years'
    assert reason(dict(row,end=2008),rules)=='Disputed interval'
    with pytest.raises(ValueError,match='Available year'):
        reason(dict(row,end=2009),rules)
    with pytest.raises(ValueError,match='Invalid surface'):
        surface(dict(id='X',parts=[[[[0,0],[1,1],[2,2]]]]))


def test_sources_contaminated_or_swapped(tmp_path):
    f=tmp_path/'corrupt.tile'
    f.write_bytes(b'other')
    with pytest.raises(ValueError,match='Digest mismatch'):
        checked(f,'0'*64)
    with (HERE/'raw.csv').open() as f:
        scores=list(csv.DictReader(f))
    assert len({(r['year'],r['uid'],r['layer']) for r in scores})==484
    for row in scores:
        metric={k:float(row[k]) for k in ('center','kept','shift','wrong')}
        require(metric)
        for altered in [dict(kept=.64),dict(center=.75),dict(shift=1),dict(wrong=1)]:
            with pytest.raises(ValueError):require(metric|altered)


def test_registry_grants_nothing(tmp_path):
    build(tmp_path,withheld=True)
    with (tmp_path/'matrix.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==480 and all(r['status']=='open' for r in rows)
    assert sum(bool(r['reports']) for r in rows)==105
    assert sum(int(r['R1T_through_R1Y_observations']) for r in rows)==140
