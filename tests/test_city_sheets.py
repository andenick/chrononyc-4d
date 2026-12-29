"""Offline City atlas checks. Use metadata and synthetic pixels only."""
from base64 import b64decode
from collections import Counter
import csv
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'research/citywide'


@pytest.fixture(scope='module')
def sheets():
    for module in ('PIL.Image', 'numpy', 'requests', 'shapely'):
        pytest.importorskip(module)
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import city_sheets
        return city_sheets
    finally:
        sys.path.pop(0)


@pytest.fixture(scope='module')
def places():
    return {r['code']: r for r in json.loads((REG / 'frame-sources.json').read_bytes())['windows']}


def test_source_inventory_and_private_pins(sheets, places):
    rows = sheets.studies(places)
    county = [r for r in rows if r['group'] == 'county']
    coast = [r for r in rows if r['group'] == 'coast']
    assert len(rows) == len({r['key'] for r in rows}) == 55
    assert Counter(r['county'] for r in county) == {
        'New York': 4, 'Queens': 14, 'Bronx': 7, 'Kings': 9, 'Richmond': 7}
    assert len({r['file'] for r in county}) == len({r['code'] for r in county}) == 41
    assert {r['code'] for r in county if places[r['code']]['kind'] == 'pilot'} == {
        'union_square', 'astoria_33_31', 'eastern_pkwy', 'charlotte_st'}
    assert all(r['year'] == 1950 and r['borough'] == places[r['code']]['borough'] for r in county)
    assert [(r['code'], r['default']) for r in county if r['default'] != 1951] == [('QN8492', 1996)]
    assert places['QN8492']['frames']['1951']['coverage'] == 0
    assert Counter(r['year'] for r in coast) == {1848: 1, 1853: 1, 1857: 2, 1861: 10}
    assert len({r['sha256'] for r in coast}) == len({r['file'] for r in coast}) == 4
    assert {places[r['code']]['borough'] for r in coast} == set(sheets.ORDER)
    assert all(r['default'] == 1924 for r in coast)
    pins = sheets.read(REG / sheets.EDITION)
    assert pins['public_export'] is pins['historical_approval'] is False
    assert set(pins['sheets']) == {r['key'] for r in rows}
    for r in rows:
        pin = pins['sheets'][r['key']]
        assert all(pin[k] == r[k] for k in ('file', 'box', 'sha256'))
        assert all(re.fullmatch('[0-9a-f]{64}', pin[k]) for k in ('preview', 'detail', 'sha256'))
        sheets.checked_box(r, pin['size'])
        if r['group'] == 'county':
            folder = r['county'].replace(' ', '_')
            assert r['url'] == (f'https://nara-1950-census.s3.amazonaws.com/1950census-maps/'
                                f'New_York/{folder}/{r["file"]}')
        else:
            assert r['url'].startswith('https://commons.wikimedia.org/wiki/File:')
        assert r['credit'].strip() and r['reading'].strip() and r['limit'].strip()


def test_reject_missing_mismatched_or_unsafe_studies(sheets, places, tmp_path, monkeypatch):
    for name in ('census-index', 'sheets-north', 'sheets-south', 'sheets-coast'):
        f = REG / (name + '.json')
        (tmp_path / f.name).write_bytes(f.read_bytes())
    monkeypatch.setattr(sheets, 'REG', tmp_path)
    north = tmp_path / 'sheets-north.json'
    source = sheets.read(north)
    for rows in (source[1:], [dict(source[0], code='eastern_pkwy'), *source[1:]],
                 [dict(r, code='MN1292') if r['code'] == 'union_square' else r for r in source]):
        north.write_text(json.dumps(rows))
        with pytest.raises(ValueError, match='County'):
            sheets.studies(places)
    north.write_text(json.dumps(source))
    coast = tmp_path / 'sheets-coast.json'
    source = sheets.read(coast)
    for patch in (dict(year=1865), dict(year=1608), dict(url='http://example.invalid'),
                  dict(file='../scan.png'), dict(credit=''), dict(sha256='z'*64), dict(src='inline'),
                  dict(limit=' '), dict(reading=''), dict(scope='exact')):
        coast.write_text(json.dumps([dict(source[0], **patch), *source[1:]]))
        with pytest.raises(ValueError):
            sheets.studies(places)


def test_crop_edges_and_strict_pixel_types(sheets):
    row = dict(file='map.png', box=[100, 150, 200])
    assert sheets.checked_box(row, (300, 350)) == (100, 150, 300, 350)
    for bad in ([101, 150, 200], [100, 151, 200], [-1, 0, 200], [0, -1, 200],
                [0, 0, 199], [True, 0, 200], [0, 0, 200.0], [0, 0], (0, 0, 200)):
        with pytest.raises(ValueError):
            sheets.checked_box(dict(row, box=bad), (300, 350))


def test_two_crops_one_source_and_no_unreviewed_substitution(sheets, tmp_path, monkeypatch):
    source = tmp_path / 'early' / 'map.png'
    source.parent.mkdir()
    im = sheets.Image.new('RGB', (480, 240), 'black')
    im.paste('white', (240, 0, 480, 240))
    im.save(source)
    private = tmp_path / 'registry'
    private.mkdir()
    monkeypatch.setattr(sheets, 'REG', private)
    rows = [dict(key=k, group='coast', file=source.name, box=[x, 0, 240],
                 sha256=sha256(source.read_bytes()).hexdigest()) for k, x in [('a', 0), ('b', 240)]]
    with pytest.raises(ValueError, match='outside the checkout'):
        sheets.make_images(ROOT, rows)
    with pytest.raises(ValueError, match='Map changed'):
        sheets.make_images(tmp_path, [rows[0], dict(rows[1], sha256='0'*64)])
    sheets.make_images(tmp_path, rows)
    pin = private / sheets.EDITION
    pin.write_bytes((tmp_path / sheets.EDITION).read_bytes())
    loaded = [dict(r) for r in rows]
    sheets.load_images(tmp_path, loaded)
    assert loaded[0]['preview'] == loaded[1]['preview']
    for item, level in zip(loaded, (0, 255)):
        with sheets.Image.open(BytesIO(b64decode(item['src']))) as crop:
            assert crop.size == (240, 240)
            assert abs(crop.convert('L').getpixel((120, 120)) - level) < 5
    with pytest.raises(ValueError, match='Unreviewed'):
        sheets.make_images(tmp_path, [dict(rows[0], box=[1, 0, 240]), rows[1]])
    media = tmp_path / 'media.json'
    original = sheets.read(media)
    for replacement in ({'a': original['a']}, dict(original, a=original['b']),
                        dict(original, b=[original['b'][0], 'bad-preview'])):
        media.write_text(json.dumps(replacement))
        with pytest.raises(ValueError):
            sheets.load_images(tmp_path, [dict(r) for r in rows])
    media.write_text(json.dumps(original))
    receipt = sheets.read(pin)
    for flag in ('public_export', 'historical_approval'):
        pin.write_text(json.dumps(dict(receipt, **{flag: True})))
        with pytest.raises(ValueError, match='private edition'):
            sheets.load_images(tmp_path, rows)


def test_archive_eras_respect_boundaries_and_indeterminate_dates(sheets):
    for i, threshold in enumerate((1609, 1784, 1811, 1865, 1898, 1924, 1946, 1970, 2000), 1):
        assert sheets.lookup_year(threshold-1) == i
        assert sheets.lookup_year(threshold) == i+1
    assert sheets.lookup_year('December 1898 edition') == 6
    assert sheets.lookup_year('1943-02') == 7
    assert sheets.lookup_year('1925-07-12') == 7
    for label in (None, '', '17th century', '1664–1668', '1791–93', '1791-93', '1940s',
                  'between 1942 and 1948', '1900 in catalog, capture year unresolved',
                  'Unresolved 1951', '1918-02-20 caption, catalog 1917–18'):
        assert sheets.lookup_year(label) is None, label


def test_question_matrix_and_invalid_rows(sheets, places, tmp_path, monkeypatch):
    samples = sorted(code for code, p in places.items() if p['kind'] == 'sample')
    assert (len(samples), len(sheets.ERAS), len(sheets.TRACKS)) == (262, 10, 12)
    path = tmp_path / 'questions.csv'
    fields = ('id', 'code', 'period', 'track', 'status', 'search_route', 'corroboration')

    def row(code, i, j):
        return [f'{code}/E{i:02}/T{j:02}', code, sheets.ERAS[i-1], sheets.TRACKS[j-1], 'open',
                sheets.ROUTES[i-1], sheets.TASKS[j-1]]

    def write(rows):
        with path.open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(fields)
            writer.writerows(rows)
        monkeypatch.setattr(sheets, 'QUEUE', sha256(path.read_bytes()).hexdigest())

    path.write_bytes(b'unreviewed')
    with pytest.raises(ValueError, match='ledger'):
        sheets.questions(path, places)
    write(row(code, i, j) for code in samples for i in range(1, 11) for j in range(1, 13))
    assert sheets.questions(path, places) == dict(eras=sheets.ERAS, tracks=sheets.TRACKS,
                                                 route=sheets.ROUTES, next=sheets.TASKS)
    first = row(samples[0], 1, 1)
    write([first])
    with pytest.raises(ValueError, match='Incomplete'):
        sheets.questions(path, places)
    for bad in (first, row('union_square', 1, 1), row(samples[0], 0, 1), row(samples[0], 1, 0),
                [f'{samples[1]}/X01/T01', *row(samples[1], 1, 1)[1:]]):
        write([first, bad])
        with pytest.raises(ValueError, match='[Qq]uestion'):
            sheets.questions(path, places)
    for i in range(1, len(fields)):
        bad = row(samples[0], 1, 2)
        bad[i] = 'closed'
        write([first, bad])
        with pytest.raises(ValueError, match='[Qq]uestion'):
            sheets.questions(path, places)


def test_pinned_descriptions_exclude_schedules_and_preserve_gaps(sheets, tmp_path, monkeypatch):
    index, ledger = tmp_path / 'ny.json', tmp_path / 'districts.csv'
    rows = [dict(ed=str(n), description='River edge', schedule='excluded') for n in range(10844)]
    index.write_text(json.dumps({'county/city': [dict(name='Queens', enumeration=rows)]}))
    target = sheets.BASE + 'New_York-0041/New_York-0041_0001.jpg'
    monkeypatch.setattr(sheets, 'REG', tmp_path)
    monkeypatch.setattr(sheets, 'INDEX_HASH', sha256(index.read_bytes()).hexdigest())

    def fixture(url, missing):
        with ledger.open('w', encoding='utf-8-sig', newline='') as f:
            out = csv.writer(f)
            out.writerow(['ed', 'borough', 'description_url', 'assignment', 'description_access'])
            for n in range(len(rows)):
                out.writerow([n, 'Queens', '' if n < missing else url, 'test', 'unassigned'
                              if n < missing else 'listed_only'])
        receipt = dict(csv_sha256=sha256(ledger.read_bytes()).hexdigest())
        (tmp_path / 'census-index.json').write_text(json.dumps(receipt))

    fixture(target, 71)
    decoded = json.loads(gzip.decompress(b64decode(sheets.descriptions(index, ledger))))
    assert len(decoded) == 10844 and sum(not row[3] for row in decoded) == 71
    assert decoded[71] == ['71', 'Queens', 'River edge', target.removeprefix(sheets.BASE),
                           'test', 'listed_only']
    ledger.write_bytes(b'changed')
    with pytest.raises(ValueError, match='geographic index'):
        sheets.descriptions(index, ledger)
    fixture(target, 70)
    with pytest.raises(ValueError, match='Incomplete census index'):
        sheets.descriptions(index, ledger)
    for bad in (target.replace('descriptions', 'schedules'), target.replace('0041_', '0031_')):
        fixture(bad, 71)
        with pytest.raises(ValueError, match='Unexpected public reference'):
            sheets.descriptions(index, ledger)


def test_compact_keeps_selected_windows_and_checks_registration(sheets, places, monkeypatch):
    ids = ['union_square', 'QN8492', 'QN1001', 'QN0871', 'MN0661']
    records = {k: dict(places[k], vectors='test', frames={'1996': 'full'}) for k in ids}
    prior = {k: dict(v, frames={'1996': 'preview'}) for k, v in records.items()}

    def reader(_, name, key):
        if name == 'early-views.json':
            return dict(index=list(prior.values()))
        return dict(index=list(records.values()), field=dict(archive=[], landscape=[]),
                    reviews=records, early=dict(cases=records), phase=dict(cases=records),
                    anomalies=[dict(code=k) for k in ids], block={}, islands=[])

    monkeypatch.setattr(sheets, 'pinned_reader', reader)
    monkeypatch.setattr(sheets, 'SITES', ids[:3])
    monkeypatch.setattr(sheets, 'questions', lambda *args: {})
    monkeypatch.setattr(sheets, 'descriptions', lambda *args: '')
    monkeypatch.setattr(sheets, 'studies', lambda _: [dict(code='QN0871')])
    monkeypatch.setattr(sheets, 'load_images', lambda *args: None)
    compact = sheets.assemble(None, None, None, None, None, None, compact=True)
    assert [r['code'] for r in compact['atlas']['areas']] == ids
    assert [r['code'] for r in compact['index']] == ids[:-1]
    assert [r['frames']['1996'] for r in compact['index']] == ['full', 'full', 'preview', 'full']
    assert set(compact['reviews']) == set(compact['phase']['cases']) == set(ids[:-1])
    assert [r['code'] for r in compact['anomalies']] == ids[:-1]
    assert compact['field'] is None and compact['block']['compact']
    prior['QN1001']['bounds'] = [0, 0, 1, 1]
    with pytest.raises(ValueError, match='Changed window QN1001'):
        sheets.assemble(None, None, None, None, None, None)


def test_printed_corrections_and_unresolved_search_text(sheets):
    for ed, original, expected in [('31-1695','Queens borough','Audubon Ave.'),
                                   ('43-30','Sharon town','Bard Ave.')]:
        before, after = sheets.CORRECTIONS[ed]
        args = (ed,original,'printed_ed_correction')
        text = sheets.district_text(*args,'/'+after,'scan_verified')
        assert expected in text and original not in text
        for uri,status in [('/'+before,'scan_verified'),('/'+after,'listed_only')]:
            with pytest.raises(ValueError, match='printed correction'):
                sheets.district_text(*args,uri,status)
    assert len(sheets.RECHECK)==7 and not sheets.RECHECK.intersection(sheets.PRINTED)
    for ed in sheets.RECHECK:
        assert not sheets.district_text(ed,'Suspect text','index','', 'listed_only')
    assert not sheets.district_text('41-1695','N/A','printed_conflict','','unassigned')
