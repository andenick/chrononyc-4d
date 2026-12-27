"""Private four-area archive, fixed-sun, and cross-year controls."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ah_catalog import DATA, GROUPS, locations, link, register, build, traces, attach
    from r1ah_light import paired, LEVELS, RUNS
    from r1ah_challenge import verify
finally:
    sys.path.pop(0)


def test_cross_year_difference_gain_matches_known_signal():
    first=dict(frames={'image':np.arange(7.)})
    second=dict(frames={'image':np.zeros(7)})
    for k,v in LEVELS.items():
        first['frames'][k]=np.arange(7.)*(1-v)+20
        second['frames'][k]=np.full(7,20.)
    mask=np.arange(7)>1
    values=paired(first,second,mask)
    for k,v in LEVELS.items():
        assert values[k]['gain']==pytest.approx(1-v)
    with pytest.raises(ValueError):
        paired(first,first,mask)


def test_same_sun_retains_each_failure():
    rows=list(csv.DictReader((DATA/'light.csv').open()))
    data=json.loads((DATA/'light.json').read_bytes())
    assert len(rows)==56 and all(data['prior'].values())
    assert {r['scene'] for r in rows}==set(RUNS)
    assert {r['scene'] for r in rows if r['passed']=='False'}=={'target'}
    assert sum(r['passed']=='False' for r in rows)==6
    for row in rows:
        result=data['groups'][row['scene']][row['mode']][row['population']]
        assert len(result['correlations'])==9
        assert (row['passed']=='True')==(result['gap']>0)
        if row['mode']=='image':
            assert row['passed']=='True' and float(row['fixed'])>.9


@pytest.mark.parametrize('url',['javascript:alert(1)','https://person@archive.org/a','//localhost/','../../secret','research/r1/../r1/test'])
def test_reject_unrecognized_citation(url,tmp_path):
    f=tmp_path/'test.csv'
    f.write_text('id,observation,url,locator,sha256\n'+f'a,n,{url},p12,'+'1'*64+'\n')
    with pytest.raises(ValueError):
        locations([f])


def test_link_must_match_exact_note():
    key=('a','b')
    reg={'mock':[{'id':'a','notes':[dict(observation='c',report='earlier.md')]}]}
    with pytest.raises(ValueError):
        link(reg,{},{key:[]})


def test_complete_catalog_is_still_open(tmp_path):
    build(tmp_path,light=True)
    reg=register(tmp_path,'R1AH')
    attach(reg,traces((DATA.parent/'thirtythird').glob('*/trace.csv')))
    link(reg,locations(DATA/g/'trace.csv' for g in GROUPS),locations([DATA/'supplement.csv',*(DATA/g/'legacy.csv' for g in GROUPS)]))
    cards=json.loads((DATA/'cards.json').read_bytes())
    assert set(cards)==set(reg) and len(cards)==4
    assert sum(len(row['notes']) for group in reg.values() for row in group)==440
    for area,rows in reg.items():
        assert len(rows)==120 and all(q['status']=='open' for q in rows)
        pins={t['sha256'] for q in rows for n in q['notes'] for t in n.get('trace',[])}
        assert len(cards[area])==3
        for card in cards[area]:
            assert set(card.get('witnesses',[card['sha256']]))<=pins


def test_rotated_camera_decisions():
    data=json.loads((DATA/'results.json').read_bytes())
    assert data['posthoc'] and not data['approved'] and len(data['rows'])==24
    assert len(data['identical'])==5 and all(data['identical'].values())
    failures=[r for r in data['rows'] if not r['passed']]
    assert len(failures)==5
    assert all(r['year']==1996 and r['population']=='whole' and r['gap']<0 for r in failures)
    assert {r['mode']:r['rival'] for r in failures}==dict(
        all='1951',repeat='1951',ground='1951',none='2024',models='2024')


def test_probe_requires_both_surfaces():
    event={'covers':{'model':{'0':567},'terrain':{'.425':3}},'tagDraws':567}
    verify('ground',event)
    for wrong in ('all','models','none','image','unknown'):
        with pytest.raises(ValueError):
            verify(wrong,event)
    for wrong in ({},{'0':566},{'0':565,'0.425':2},{'nan':567}):
        event['covers']['model']=wrong
        with pytest.raises(ValueError):
            verify('ground',event)
