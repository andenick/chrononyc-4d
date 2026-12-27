"""Open evidence and negative controls for the new review passes."""
from pathlib import Path
import sys
import pytest

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/r1/fortyfirst'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ao_pages import layout,PAIRS,PAGE
    from r1ah_catalog import build,register,locations,link,classify,GROUPS
    from r1ao_return import ground_check,check_pick
finally:
    sys.path.pop(0)


def test_periods(tmp_path):
    build(tmp_path,periods=True)
    reg=register(tmp_path,'R1AO')
    earlier=('thirtysixth','thirtyseventh','thirtyeighth','thirtyninth','fortieth')
    classify(reg,*(DATA.parent/f for f in earlier),DATA)
    link(reg,locations(DATA/g/'trace.csv' for g in GROUPS),{},'R1AO_')
    cells=[c for group in reg.values() for c in group]
    assert len(cells)==480 and sum(bool(c['notes']) for c in cells)==333
    assert sum(len(c['notes']) for c in cells)==685
    notes=[n for c in cells for n in c['notes'] if n['report'].startswith('R1AO_')]
    assert len(notes)==30 and all(n['status']=='open' and n['trace'] for n in notes)
    assert {n['id'][:2] for n in notes}=={'MN','QN','BX','BK'}
    assert sum(n['scope']=='rejected' for n in notes)==9
    refs=[r for n in notes for r in n['trace']]
    assert len(refs)==53 and len({r['sha256'] for r in refs})==30
    assert all(PAGE.fullmatch(r['url']) for r in refs)


def test_private_reader():
    text=layout()
    assert ' preview(item);' in text and 'sheet.removeAttribute("src")' in text
    assert text.count('if(sequence!==mapGeneration)return;')==2
    assert 'fetch(' not in text
    for y,r in PAIRS:
        assert f'Imagery {y} · Records {r}' in text


def sample():
    return dict(ground=dict(modelMatrix=[1],projectionMatrix=[1],viewMatrix=[1],uOffsetQA=0),
                inventory=dict(attached=['a']),uid='a',css=[0,0,800,600],panels=[],hits=1,sha256='control')


@pytest.mark.parametrize('fault',['uid','camera','offset','inventory','repeat'])
def test_ground_drift(fault):
    events={'reverse'+s:dict(sample(),mode=mode) for s,mode in
            zip(['','-coded','-isolated','-repeat'],['all','coded','isolated','repeat'])}
    for key,h in [('low-coded',-.25),('high-coded',.25)]:
        events[key]=dict(sample(),mode='coded')
        events[key]['ground']['uOffsetQA']=h
    ground_check(events)
    low=events['low-coded']
    if fault=='uid':low['uid']='b'
    if fault=='offset':low['ground']['uOffsetQA']=.25
    if fault=='camera':low['ground']['viewMatrix']=[2]
    if fault=='inventory':low['inventory']['attached']=[]
    if fault=='repeat':events['reverse-repeat']['sha256']='different'
    with pytest.raises(ValueError):ground_check(events)


def test_stale_highlight():
    uid='bldg_bx_b2966_2010281'
    back=dict(sample(),selected=uid,badge=uid,inspector=uid,year=2026)
    clean=dict(back,selected='',badge='',inspector='',sha256='clean',visible=True,focus='bldg_bx_b2939_2009865')
    events=dict(base=sample(),picked=dict(back,focus='subject-clear'),retained=back,clean=clean)
    baseline={'checks':{'click':back,'no-click':clean}}
    check_pick(events,baseline)
    clean['inspector']=uid
    with pytest.raises(ValueError):check_pick(events,baseline)
