"""Offline contract checks for the private five-borough atlas."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
try:
    from city_atlas import CACHES, SOURCE, validate_record, landscape
    from city_sample import SERVICES, sample_url, private_root
    from city_replay import inventory
finally:
    sys.path.pop(0)


def sources():
    return [r for name in CACHES
            for r in json.loads((SOURCE / f'{name}.json').read_text())]


def test_unique_records():
    rows = sources()
    assert len(rows) == 263
    for field in ('id', 'sha256', 'url'):
        assert len({r[field] for r in rows}) == len(rows)
    assert sum(r['preview_ok'] for r in rows) == 251
    assert Counter(r['borough'] for r in rows) == {
        'MN': 82, 'BK': 51, 'BX': 41, 'QN': 40, 'SI': 39, 'NYC': 10}
    for r in rows:
        validate_record(r)


@pytest.mark.parametrize('field,value', [('public_export',True),('public_export',None),
    ('export_allowed_public_tiles',True),('preview_ok','true'),('rights',''),
    ('limit',''),('url','javascript:void(0)'),('sha256','123')])
def test_invalid_record(field,value):
    with pytest.raises(ValueError):
        validate_record(dict(sources()[0], **{field:value}))


def test_optimized_gate():
    code = """from city_atlas import validate_record, SOURCE
import json
r = json.loads((SOURCE/'early.json').read_text())[0]
del r['public_export']
try:
    validate_record(r)
except ValueError:
    pass
else:
    raise RuntimeError('missing release scope was accepted')
"""
    subprocess.run([sys.executable, '-B', '-O', '-c', code], check=True, cwd=ROOT/'scripts')


def test_distinguish_record_edition_from_exposure():
    d = {r['id']:r for r in sources()}
    assert not d['map-036']['preview_ok']
    assert all(r['capture_date'] is None for r in d.values() if r['id'].startswith('ph-'))
    assert d['mod-15-50']['date']=='1974-04'
    assert d['mod-18-2']['sha256'] != d['mod-18-3']['sha256']
    assert '547988' in d['mod-15-162']['url']


def test_local_readings():
    rows = json.loads((SOURCE/'local.json').read_text())
    assert len(rows)==262
    notes={}
    for source in SOURCE.glob('readings*.txt'):
        for line in source.read_text().splitlines():
            code,note=line.split('|',1)
            assert code not in notes and len(note)>30
            notes[code]=note
    assert len(notes)==len(set(notes.values()))==262
    assert {r['code'] for r in rows}==notes.keys()
    assert sum(r['share']<.5 for r in rows)==6


@pytest.mark.parametrize('name,z,count,partial,blank,pairs',[
    ('local',16,262,3,7,1543),('city',13,98,168,3,272)])
def test_aerial_inventory(name,z,count,partial,blank,pairs):
    rows = json.loads((SOURCE/f'{name}.json').read_text())
    assert len(rows)==len({(r['x'],r['y']) for r in rows})==count
    opaque=[]
    for r in rows:
        assert r['level']==z and set(map(int,r['years']))==set(SERVICES)
        for year,a in r['years'].items():
            assert a['url']==sample_url(int(year),r['x'],r['y'],z)
            opaque.append(a['opaque'])
            if a['quality']!='unchecked':
                assert not any(year in pair for pair in r['similarity'])
    assert sum(v==0 for v in opaque)==blank
    assert sum(0<v<1 for v in opaque)==partial
    assert sum(len(r['similarity']) for r in rows)==pairs


def test_modern_scope_is_mandatory():
    row = next(r for r in sources() if r['id'].startswith('mod-'))
    del row['export_allowed_public_tiles']
    with pytest.raises(ValueError):
        validate_record(row)


def test_landscape_inventory():
    rows = landscape()
    assert len(rows) == len({r['url'] for r in rows}) == 10
    assert set(' '.join(r['area'] for r in rows).split()) == {'NYC','MN','BX','SI','BK','QN'}
    assert all(r['limit'] and r['time_scope'] and r['public_export']=='false' for r in rows)


def test_no_checkout_cache(tmp_path):
    alias = tmp_path/'alias'
    alias.symlink_to(ROOT)
    with pytest.raises(ValueError):
        private_root(alias/'viewer/public')
    assert private_root(tmp_path) == tmp_path.resolve()


def test_replay_and_pack_agree_on_held_previews(tmp_path):
    allowed, held = inventory(tmp_path)
    assert held == 12
    assert len(allowed) == 251
    assert {row['id'] for _, row, _ in allowed} == {r['id'] for r in sources() if r['preview_ok']}
