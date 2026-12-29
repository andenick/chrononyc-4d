"""Offline checks for the fourteen-date comparison, including withheld geometry."""
from base64 import b64encode
import gzip
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
try:
    import city_phase_sources as source
    import city_phases as phases
    from city_frames import REG, YEARS, digest, read
finally:
    sys.path.pop(0)


def test_mosaics_match_windows_dates_and_private_use():
    pin = REG / 'phase-sources.json'
    manifest = read(pin)
    qa = read(REG / 'phase-qa.json')
    base = REG / 'frame-sources.json'
    assert manifest['source_manifest'] == digest(base.read_bytes())
    assert qa['phase_sha256'] == digest(pin.read_bytes())
    assert manifest['approved'] is manifest['public_export'] is False
    assert qa['historical_approval'] is qa['public_export'] is False
    assert source.DATES == list(range(2010, 2024, 2))
    assert len(set(source.AREAS)) == 16
    assert set(manifest['layers']) == set(map(str, source.DATES))
    windows = {w['code']: w for w in read(base)['windows']}
    refs = set()
    assert set(manifest['frames']) == {f'{c}/{y}' for c in source.AREAS for y in source.DATES}
    for label, layer in manifest['layers'].items():
        year = int(label)
        assert layer['public_export'] is False and layer['terms'] == source.TERMS and layer['credit']
        assert layer['item'].endswith('/' + source.ITEMS[year] + '?f=json')
        assert layer['when'] == source.WHEN[year]
        if year >= 2020:
            assert 'No frame date supplied' in layer['when']
        for code in source.AREAS:
            frame = manifest['frames'][f'{code}/{label}']
            expected = [u for u, _, _ in source.tiles(windows[code], layer['url'])]
            assert frame['tiles'] == expected
            refs.update(expected)
    assert refs == set(manifest['tiles']) and len(refs) == 462
    assert qa['matched_rgba'] == qa['matched_webp'] == 112
    assert qa['half_pixel_frames'] == 49
    assert set(qa['flags']) == {f'SI9591-2/{y}' for y in source.DATES}
    assert qa['flags']['SI9591-2/2016']['above_last_eight_rows'] == 4


def test_item_must_match_service_edition_and_license():
    item = dict(owner='maps.nyc.data', access='public', id=source.ITEMS[2020],
                url=source.BASE + 'NYC_Orthos_-_2020/MapServer', licenseInfo=source.TERMS)
    grid = dict(rows=256, cols=256, spatialReference=dict(latestWkid=3857),
                origin=dict(x=-source.HALF, y=source.HALF),
                lods=[dict(level=16, resolution=2.388657134), dict(level=17, resolution=1.194328567)])
    service = dict(serviceItemId=item['id'], tileInfo=grid)
    source.verify(item, service, 2020)
    for change in [dict(licenseInfo=''), dict(owner='unknown'), dict(access='private'),
                   dict(id=source.ITEMS[2018]), dict(url=source.BASE + 'NYC_Orthos_2018/MapServer')]:
        with pytest.raises(ValueError):
            source.verify(dict(item, **change), service, 2020)
    with pytest.raises(ValueError):
        source.verify(item, service, 2018)
    grid['lods'][1]['resolution'] *= 2
    with pytest.raises(ValueError, match='Resolution'):
        source.verify(item, service, 2020)


@pytest.mark.parametrize('flag', ['approved', 'public_export', 'source_manifest'])
def test_build_refuses_promotion_or_wrong_manifest(monkeypatch, tmp_path, flag):
    meta = read(REG / 'phase-sources.json')
    meta[flag] = True if flag != 'source_manifest' else '0' * 64
    monkeypatch.setattr(phases, 'read', lambda _: meta)
    monkeypatch.setattr(phases, 'pinned_reader', lambda *args: {})
    with pytest.raises(ValueError, match='source policy'):
        phases.build(None, tmp_path, None, None)


@pytest.mark.parametrize('bad_field', ['src', 'tiles'])
def test_reader_rejects_swapped_image_or_citation(monkeypatch, tmp_path, bad_field):
    key = 'union_square/2010'
    meta = read(REG / 'phase-sources.json')
    expected = meta['frames'][key]
    expected['encoded_sha256'] = digest(b'original')
    photo = dict(expected, src='original')
    photo[bad_field] = 'other' if bad_field == 'src' else meta['frames']['union_square/2012']['tiles']
    record = dict(code='union_square', vectors=b64encode(gzip.compress(b'[]')).decode())
    monkeypatch.setattr(phases, 'pinned_reader', lambda *args: dict(index=[record], field={}))
    monkeypatch.setattr(phases, 'read', lambda p: {key: photo} if p.name == 'photos.json' else meta)
    with pytest.raises(ValueError, match='Check photo ' + key):
        phases.build(None, tmp_path, None, None)


def test_odd_origin_crosses_four_tiles_without_rounding():
    window = dict(z=18, left=511, top=1023, size=4)
    assert source.bounds(window) == (17, 255.5, 511.5, 2)
    addresses = list(source.tiles(window, 'test'))
    assert [url for url, _, _ in addresses] == [
        'test/tile/17/1/0', 'test/tile/17/1/1', 'test/tile/17/2/0', 'test/tile/17/2/1']
    bodies = []
    for address in addresses:
        _, i, j = address
        data = BytesIO()
        Image.new('RGB', (256, 256), (100*i, 200*(j-1), 0)).save(data, 'PNG')
        bodies.append((address, data.getvalue()))
    # Red steps east and green steps south. Only the top-left pixel blends all four.
    pixels = bytes([50, 100, 0, 255, 100, 100, 0, 255, 50, 200, 0, 255, 100, 200, 0, 255])
    result = source.crop(window, bodies)
    assert result['pixels_sha256'] == digest(pixels)
    assert result['coverage'] == 1 and result['white'] == 0


def test_all_adjustments_scoped_to_site_and_date():
    plans = {(c, y): phases.decisions(c, y) for c in source.AREAS for y in YEARS + source.DATES}
    changed = {key for key, p in plans.items() if p['hide'] or p['flat'] or p['deck']}
    expected = {
        'MN0902': [1951, 1996, 2001, 2006, 2008, 2010, 2012, 2014],
        'BK1061': [1996, 2001, 2006], 'QN8381': [1996, 2001, 2006],
        'QN0707': [2001, 2006, 2008, 2010, 2012, 2014, 2016],
        'QN8081': [1951, 1996, 2001, 2006], 'BX0491': list(range(2012, 2025, 2)),
    }
    assert len(plans) == 224
    assert changed == {(c, y) for c, dates in expected.items() for y in dates}
    assert all(plans[key]['note'] for key in changed)
    # The unraised 2010 track warrants a caveat even without a deck projection.
    track = plans['BX0491', 2010]
    assert track['note'] and track['note'] != plans['BX0491', 2012]['note']
    assert not track['deck'] and 'projected' not in track['note']
    old_changes = {f'{c}/{y}' for c, y in changed if y in YEARS and c != 'MN0902'}
    assert old_changes <= phases.REVISIONS.keys()
    assert 'QN8081/2008' in phases.REVISIONS and ('QN8081', 2008) not in changed
    for (code, year), p in plans.items():
        assert p['deck'] == (code in ('BX0491', 'QN0707') and year in expected[code])
    assert plans['QN8081', 1951]['hide'] == ['1216851', '925082']
    for year in (1996, 2001, 2006):
        assert plans['QN8081', year]['hide'] == ['1216851']
        assert plans['QN8381', year]['flat' if year == 2006 else 'hide'] == ['929257']


def roof(key, height=12, built=1930, end=None, retired=False, bin_id='1'):
    return [key, bin_id, height, None, None, built, end, retired]


@pytest.mark.parametrize('code,year,ids,counts', [
    ('BK1061', 1996, phases.FIELD, (0, 0)), ('BK1061', 2001, phases.FIELD, (0, 0)),
    ('BK1061', 2006, phases.SOUTH, (4, 0)), ('QN8381', 2006, ['929257'], (1, 0)),
    ('MN0902', 2010, phases.CAMPUS, (0, 0)), ('MN0902', 2012, phases.CAMPUS, (2, 0)),
    ('MN0902', 2014, phases.CAMPUS, (2, 0)), ('MN0902', 2016, phases.CAMPUS, (3, 3)),
])
def test_hidden_and_plan_only_volumes(code, year, ids, counts):
    p = phases.comparisons(code, [roof(i) for i in ids], year)
    assert p['original_outlines'] == p['original_volumes'] == len(ids)
    assert (p['outlines'], p['volumes']) == counts
    if code == 'MN0902' and year in (2012, 2014):
        assert p['flat'] == ['1256116', '1256117'] and p['hide'] == ['1249848']


def test_adjustment_requires_unique_eligible_volume():
    target = roof('929257')
    for rows in ([], [target, target], [roof('929257', height=None)], [roof('929257', built=1996)]):
        with pytest.raises(ValueError, match='Unmatched adjustment'):
            phases.comparisons('QN8381', rows, 1996)
    rows = [roof('a', end=2002, retired=True), roof('b', end=2003, retired=True),
            roof('c', bin_id='3347227'), roof('d', height=None), roof('e', built=2001)]
    p = phases.comparisons('eastern_pkwy', rows, 2001)
    assert (p['outlines'], p['volumes']) == (3, 1)


def test_every_new_frame_has_a_distinct_dated_reading():
    notes = phases.readings(draft=False)
    assert set(notes) == set(source.AREAS)
    for row in notes.values():
        assert list(map(int, row)) == source.DATES
        assert len(set(row.values())) == 7
        assert all('awaiting a visual reading' not in note for note in row.values())


def test_draft_can_lack_readings_but_not_duplicate_them(tmp_path, monkeypatch):
    monkeypatch.setattr(phases, 'REG', tmp_path)
    assert phases.readings(draft=True) == {}
    path = tmp_path / 'phases-pilots.txt'
    path.write_text('union_square' + '|Repeated note must fail the review.' * 7)
    with pytest.raises(ValueError, match='phase notes'):
        phases.readings(draft=True)
