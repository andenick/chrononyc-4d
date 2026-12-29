"""Offline register checks without the private archive or any external services."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'research/citywide'


@pytest.fixture(scope='module')
def audit():
    pytest.importorskip('PIL.Image')
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import city_sheet_register
        return city_sheet_register
    finally:
        sys.path.pop(0)


@pytest.fixture
def catalog():
    return json.loads((REG / 'census-index.json').read_bytes())


def test_county_reviews_and_gap(audit, catalog, monkeypatch):
    notes = [r for group in ('north', 'south')
             for r in json.loads((REG / f'sheets-{group}.json').read_bytes())]
    windows = json.loads((REG / 'frame-sources.json').read_bytes())['windows']
    monkeypatch.setattr(audit, 'dimensions', lambda cache, row: (9000, 9000))
    sheets = audit.register(None, catalog, notes, windows)
    assert Counter(r['county'] for r in sheets) == {
        'Bronx': 7, 'Kings': 9, 'New York': 4, 'Queens': 14, 'Richmond': 7,
    }
    assert len({r['sheet_id'] for r in sheets}) == 41
    assert all('ed' not in r and r['map_access'] == 'visually_screened' for r in sheets)
    assert [(r['code'], r['comparison_year']) for r in sheets if r['aerial_1951'] != 'full'] == [
        ('QN8492', 1996)]
    bad = [dict(r) for r in notes]
    a, b = bad[0], bad[-1]
    a['code'], b['code'] = b['code'], a['code']
    with pytest.raises(ValueError, match='Wrong county'):
        audit.register(None, catalog, bad, windows)
    with pytest.raises(ValueError, match='Sheet inventory'):
        audit.register(None, catalog, notes[:-1] + notes[:1], windows)


def test_no_url_drift_or_csv_substitution(audit, catalog):
    urls = catalog['counties']['Queens']['county_maps']
    urls[0] = urls[0].replace('/Queens/', '/Kings/')
    with pytest.raises(ValueError, match='Unexpected county map URL'):
        audit.map_urls(catalog)
    with pytest.raises(ValueError, match='original district CSV'):
        audit.finding_aid(b'invalid', catalog)
    with pytest.raises(ValueError, match='outside the checkout'):
        audit.run(ROOT, ROOT, ROOT)


def test_jpeg_hash_bounds_and_path(audit, tmp_path):
    name = '16-a2-010-04400a.jpg'
    f = tmp_path / name
    audit.Image.new('L', (1300, 1400)).save(f)
    row = dict(file=name, sha256=sha256(f.read_bytes()).hexdigest(), box=[100, 200, 1200])
    assert audit.dimensions(tmp_path, row) == (1300, 1400)
    for box in ([101, 200, 1200], [0, -1, 1000], [True, 0, 900], [0, 0, 899], [0, 0]):
        with pytest.raises(ValueError):
            audit.dimensions(tmp_path, dict(row, box=box))
    with pytest.raises(ValueError, match='Changed JPEG'):
        audit.dimensions(tmp_path, dict(row, sha256='0' * 64))
    with pytest.raises(ValueError, match='Unexpected map filename'):
        audit.dimensions(tmp_path, dict(row, file='../' + name))


def test_description_conflict_and_corrections(audit, catalog):
    reviewed = catalog['reviewed_image_sha256']
    gap = dict(ed='41-1695', county='Queens', index_description_file='', description_url='',
               description_access='unassigned', assignment='printed_conflict')
    audit.check_description(gap, reviewed)
    with pytest.raises(ValueError, match='Relinked gap'):
        audit.check_description(dict(gap, index_description_file='New_York-0041_0592.jpg'), reviewed)
    for ed, county, original, target in [
        ('31-1695', 'New York', '0041_0592', '0031_0505'),
        ('43-30', 'Richmond', '0047_0005', '0043_0010'),
    ]:
        url = (f'https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/'
               f'New_York-{target[:4]}/New_York-{target}.jpg')
        row = dict(ed=ed, county=county, index_description_file=f'New_York-{original}.jpg',
                   description_url=url, description_access='scan_verified', assignment='printed_ed_correction')
        audit.check_description(row, reviewed)
        with pytest.raises(ValueError, match='Description mismatch'):
            audit.check_description(dict(row, description_url=url.replace(target, original)), reviewed)
        with pytest.raises(ValueError, match='Description mismatch'):
            audit.check_description(dict(row, description_access='listed_only'), reviewed)
