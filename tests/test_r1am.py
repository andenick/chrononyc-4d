"""Controls for camera framing, observation scope and print/OCR comparisons."""
import sys
from pathlib import Path
import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/r1/thirtyninth'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1am_readings import add_page,supplement,GROUPS,locations
    from r1ah_catalog import build,register,classify
    from r1am_subjects import bounds,measure
finally:
    sys.path.pop(0)


def test_preserve_ocr_and_reject_substitutions():
    item='https://archive.org/download/first/'
    old=dict(url=item+'first_djvu.txt',locator='lines 10–20',sha256='a'*64)
    scan=dict(url=item+'page/12_w640.jpg',locator='p. 12',sha256='b'*64,previous=old['sha256'])
    trace=[old.copy()]
    for invalid in [dict(scan,previous='1'*64),dict(scan,url=scan['url'].replace('first','other')),
                    dict(scan,locator=''),dict(scan,url='https://example.com/page/12.jpg')]:
        with pytest.raises(ValueError):
            add_page(trace,invalid)
    assert trace==[old]
    add_page(trace,scan)
    assert trace==[old,scan]
    with pytest.raises(ValueError):
        add_page(trace,scan)


def test_new_sources_and_companions(tmp_path):
    build(tmp_path,readings=True)
    groups=register(tmp_path,'R1AM')
    classify(groups,*(DATA.parent/name for name in ('thirtysixth','thirtyseventh','thirtyeighth','thirtyninth')))
    rows=[q for group in groups.values() for q in group]
    assert len(rows)==480 and sum(bool(q['notes']) for q in rows)==313
    notes=[n for row in rows for n in row['notes']]
    assert len(notes)==634
    chapters=[(DATA.parent/'thirtyeighth','R1AL_'),(DATA,'R1AM_')]
    for folder,prefix in chapters:
        links=locations(folder/g/'trace.csv' for g in GROUPS)
        for n in notes:
            if n['report'].startswith(prefix):
                n['trace']=links.pop((n['id'],n['observation']))
        assert not links
    supplement(groups,DATA)
    readings=[n for n in notes if n['report'].startswith(('R1AM_','R1AL_'))]
    assert len(readings)==62
    traces=[t for n in readings for t in n['trace']]
    assert len(traces)==105 and sum('previous' in t for t in traces)==10
    assert len({t['sha256'] for t in traces if t['url'].endswith('.jpg')})==66
    assert all(any(t.get('previous')==ref['sha256'] for t in n['trace'])
               for n in readings for ref in n['trace'] if ref['url'].endswith('_djvu.txt'))


def test_canvas_inside_but_under_controls():
    matrix=np.eye(4).flatten().tolist()
    ev=dict(ground=dict(projectionMatrix=matrix,viewMatrix=matrix),css=[0,0,100,100],panels=[])
    xyz=np.array([[-.5,-.5,0],[.5,.5,0]])
    assert bounds(xyz,ev)['clearance']==25
    ev['panels']=[[10,0,90,24]]
    assert not bounds(xyz,ev)['inside']
    ev['panels']=[]
    xyz[0,0]=-1.1
    assert not bounds(xyz,ev)['inside']


def test_occluder_accounting():
    ev=dict(width=20,height=20,css=[0,0,20,20],panels=[[0,0,4,20]])
    target=np.zeros((20,20,3),dtype=np.uint8)
    target[:]=[255,0,0]
    coded=target.copy()
    coded[:,10]=[0,255,0]
    coded[:,11]=[0,0,255]
    coded[:,12]=[127,127,127]
    score=measure(target,coded,ev)
    assert score['interior']==324 and score['panelOverSubject']==54
    assert score['terrain']==score['neighbor']==score['unclassified']==18
    assert score['usable']==round(12/18,6)
    with pytest.raises(ValueError):
        measure(target*0,coded,ev)


def test_same_edition_other_leaf(tmp_path):
    import csv
    path=tmp_path/'queens'
    path.mkdir()
    with (DATA/'queens/trace.csv').open() as f:
        page=next(row for row in csv.DictReader(f) if '/161_w' in row['url'])
    with (DATA/'queens/upgrades.csv').open() as f:
        record,=csv.DictReader(f)
    old=dict(url=record['url'].split('/page/')[0]+'/annalsofnewtowni00rike_djvu.txt',
             sha256=record['previous'])
    record.update(url=page['url'],sha256=page['sha256'])
    with (path/'upgrades.csv').open('w') as out:
        writer=csv.DictWriter(out,fieldnames=list(record),lineterminator='\n')
        writer.writeheader()
        writer.writerow(record)
    note=dict(record,report='R1AL_QUEENS.md',trace=[old])
    with pytest.raises(ValueError,match='independent review'):
        supplement({'astoria_33_31':[dict(notes=[note])]},tmp_path)
    assert note['trace']==[old]
