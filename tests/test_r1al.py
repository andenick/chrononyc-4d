"""Early history, source separation and live pilot counts."""
from collections import Counter
from pathlib import Path
import json
import sys

import pytest

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/r1/thirtyeighth'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ah_catalog import build, classify, locations, regional_reading, register, GROUPS
    from r1al_ground import meter
    from r1al_pages import jpg
finally:
    sys.path.pop(0)


def test_early_coverage(tmp_path):
    build(tmp_path,early=True)
    records=register(tmp_path,'R1AL')
    classify(records,DATA.parent/'thirtysixth',DATA.parent/'thirtyseventh',DATA)
    rows=[q for area in records.values() for q in area]
    assert len(rows)==480 and sum(bool(q['notes']) for q in rows)==312
    assert Counter(q['id'][:2] for q in rows if q['notes'] and q['id'].split('/')[1]
                   in {'E01','E02','E03'})=={'BX':5,'BK':4,'MN':17,'QN':15}
    notes=[n for q in rows for n in q['notes']]
    assert len(notes)==609
    new={(n['id'],n['observation']) for n in notes if n['report'].startswith('R1AL_')}
    direct=locations(DATA/g/'trace.csv' for g in GROUPS)
    legacy=locations(DATA/g/'legacy.csv' for g in GROUPS)
    assert len(new)==37 and new==direct.keys() and new.isdisjoint(legacy)
    assert len(legacy)==58 and sum(map(len,legacy.values()))==77 and sum(map(len,direct.values()))==52


@pytest.mark.parametrize('fault',['coordinates','changed','repeated','no limit'])
def test_block_invalid_regional_reading(tmp_path,fault):
    reading=regional_reading(DATA)
    if fault=='coordinates':
        reading['spatial']=True
    if fault=='changed':
        reading['sources'][0]['sha256']='a'*64
    if fault=='repeated':
        reading['sources'][1]=reading['sources'][0]
    if fault=='no limit':
        reading['limit']='   '
    (tmp_path/'regional.json').write_text(json.dumps(reading))
    receipt='regional-search.json'
    (tmp_path/receipt).write_bytes((DATA/receipt).read_bytes())
    with pytest.raises(ValueError):
        regional_reading(tmp_path)


def test_three_frame_meter():
    assert meter(dict(stats='Calls: 1',mainDraws=3))==1
    for hud,observed in [(71,3),(175,213),(1,2),(250,750),(0,0)]:
        with pytest.raises(ValueError):
            meter(dict(stats=f'Calls: {hud}',mainDraws=observed))


def test_page_rejects_changed_or_mislabeled_image():
    from io import BytesIO
    from hashlib import sha256
    from PIL import Image
    data=BytesIO()
    Image.new('RGB',(1,1)).save(data,'PNG')
    png=data.getvalue()
    with pytest.raises(ValueError,match='digest'):
        jpg(png,'0'*64)
    with pytest.raises(ValueError,match='JPEG'):
        jpg(png,sha256(png).hexdigest())
