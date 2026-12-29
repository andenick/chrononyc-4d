"""Offline checks of the six USGS editions, frame joins and private reader."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'research/citywide'
BASE = REG / 'frame-sources.json'
EARLY = REG / 'early-sources.json'
# The central crop may touch fewer sheets than the surrounding context.
SEAMS = {
    **dict.fromkeys(('BK0601', 'BK0703', 'MN0201'), ('139309', '255388')),
    **dict.fromkeys(('MN0661', 'QN0201', 'QN0261', 'QN1101'), ('139309', '472515')),
    'MN0401': ('472515', '255300'),
    'QN1301': ('139676', '148121'),
}


def test_edition_inventory_and_window_coverage():
    """Run even without the PDF renderer or geospatial packages."""
    src = json.loads(EARLY.read_bytes())
    windows = json.loads(BASE.read_bytes())['windows']
    assert src['prior'] == sha256(BASE.read_bytes()).hexdigest()
    assert src['historical_approval'] is src['public_export'] is False
    assert src['side'] == 176 and src['scale'] == 6
    assert src['order'] == list(src['sheets']) == [
        '139309', '255388', '472515', '255300', '139676', '148121']
    assert [s['title'] for s in src['sheets'].values()] == [
        'Brooklyn', 'Staten Island', 'Harlem', 'Paterson', 'Hempstead', 'Oyster Bay']
    for key, layer in src['sheets'].items():
        assert layer['year'] == (1891 if key == '472515' else 1898)
        assert layer['url'].startswith('https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/')
        assert unquote(layer['url']).endswith(f"_{layer['title']}_{key}_{layer['year']}_62500_geo.pdf")
        assert layer['survey'] and all(re.fullmatch('[a-f0-9]{64}', layer[k]) for k in ('sha256', 'xml_sha256'))
        w, s, e, n = layer['bounds']
        assert e - w == n - s == .25
    frames = src['frames']
    assert len(windows) == len(frames) == len({r['webp'] for r in frames.values()}) == 270
    assert set(frames) == {r['code'] for r in windows}
    seams = {}
    for code, frame in frames.items():
        parts = frame['parts']
        assert list(parts) == [k for k in src['order'] if k in parts]
        assert frame['missing'] == frame['context_missing'] == 0
        assert sum(p['context'] for p in parts.values()) == 352**2
        assert sum(p['inside'] for p in parts.values()) == 176**2
        assert all(0 <= p['inside'] <= p['context'] and p['overlap'] == 0 for p in parts.values())
        inside = tuple(k for k, p in parts.items() if p['inside'])
        if len(inside) > 1:
            seams[code] = inside
    assert seams == SEAMS
    assert Counter(len(r['parts']) for r in frames.values()) == {1: 247, 2: 22, 4: 1}


@pytest.fixture(scope='module')
def modules():
    for package in ('pymupdf', 'numpy', 'PIL.Image', 'pyproj', 'shapely', 'requests'):
        pytest.importorskip(package)
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import city_early_sources as source
        import city_survey as reader
    finally:
        sys.path.pop(0)
    return source, reader


def test_center_box_uses_exact_aerial_extent(modules):
    source, _ = modules
    windows = json.loads(BASE.read_bytes())['windows']
    for row in windows:
        x, y = source.grid(row)
        assert x.shape == y.shape == (5, 5)
        assert (x[1, 1], y[3, 1], x[1, 3], y[1, 3]) == pytest.approx(row['bounds'], abs=1e-8)
        assert x[2, 0] < x[2, 1] < x[2, 3] < x[2, 4]
        assert y[0, 2] > y[1, 2] > y[3, 2] > y[4, 2]
    with pytest.raises(ValueError, match='Aerial frame changed'):
        source.grid(dict(row, top=row['top'] + 1))


def test_neatline_mask_excludes_printed_margin(modules):
    source, _ = modules
    np = source.np
    axis = np.linspace(0, 32, 5)
    coords = np.stack(np.meshgrid(axis, axis), axis=-1)
    edge = source.Polygon([(0, 0), (16, 0), (16, 24), (0, 24)])
    sheet = source.Image.new('RGB', (32 * source.SCALE,) * 2, 'red')
    _, mask = source.patch(sheet, coords, edge)
    assert mask.shape == (352, 352)
    assert mask[:264, :176].all()
    assert mask.sum() == 264 * 176


def test_reject_replaced_scan_and_checkout_writes(modules, tmp_path):
    source, _ = modules
    (tmp_path / '255388.pdf').write_bytes(b'wrong scan')
    with pytest.raises(ValueError, match='Unreviewed edition'):
        source.verified_sheet(tmp_path, '255388')
    with pytest.raises(ValueError, match='outside the checkout'):
        source.make(ROOT)


@pytest.fixture
def inputs():
    # Synthetic payloads need no private map cache or HTTP calls.
    source = json.loads(EARLY.read_bytes())
    maps = {code: 'test-' + code for code in source['frames']}
    for code, value in maps.items():
        source['frames'][code]['webp'] = sha256(value.encode()).hexdigest()
    return source, maps


def test_reader_context_distinct_from_inner_box(modules, inputs):
    source, reader = modules
    meta, maps = inputs
    assert list(source.PINS) == meta['order']
    assert set(source.PINS) == {k for k in meta['sheets'] if source.sheet_url(k) == meta['sheets'][k]['url']}
    data = reader.compose(meta, maps, None)
    assert data['source'] == sha256(EARLY.read_bytes()).hexdigest()
    assert data['cases']['MN0401']['context'] == meta['order'][:4]
    assert data['cases']['MN0401']['inside'] == ['472515', '255300']
    assert data['cases']['MN0401']['note'] == 'Visual comparison pending.'
    assert data['cases']['BK0201']['inside'] == ['139309']
    assert len(data['cases']) == 270


@pytest.mark.parametrize('field,value', [
    ('historical_approval', True), ('public_export', 0), ('public_export', True),
    ('prior', '0' * 64), ('side', 352),
])
def test_refuse_unreviewed_manifest(modules, inputs, field, value):
    _, reader = modules
    meta, maps = inputs
    meta[field] = value
    with pytest.raises(ValueError, match='source manifest'):
        reader.compose(meta, maps, None)


@pytest.mark.parametrize('field', ['url', 'year', 'survey', 'sha256'])
def test_reject_substituted_sheet(modules, inputs, field):
    _, reader = modules
    meta, maps = inputs
    meta['sheets']['472515'][field] = meta['sheets']['255388'][field]
    with pytest.raises(ValueError, match='sheet identity'):
        reader.compose(meta, maps, None)


def test_refuse_missing_or_misassigned_crop(modules, inputs):
    _, reader = modules
    meta, maps = inputs
    maps['MN0401'] = maps['MN0201']
    with pytest.raises(ValueError, match='Unexpected image MN0401'):
        reader.compose(meta, maps, None)
    del maps['MN0401']
    with pytest.raises(ValueError, match='source manifest'):
        reader.compose(meta, maps, None)


def test_embedded_constraints_checked_even_on_digest_match(modules, monkeypatch, tmp_path):
    source, _ = modules
    # A fabricated, single-page map exercises parser checks after the digest check.
    geo = """[<< /Description (Staten Island) /ProjectionType (PH) /Units (m)
    /Datum (NAS-C) /OriginLatitude (40.5) /CentralMeridian (-74.125)
    /FalseEasting (0) /FalseNorthing (0)
    /CTM [(22.048611111)(0)(0)(22.048611111)(-13000)(-1900)]
    /Neatline [(0)(0)(10)(0)(10)(8)(0)(8)] >>]"""
    name = '255388'
    path = tmp_path / (name + '.pdf')
    for access, use in [('None', 'None.'), ('Restricted', 'None.'), ('None', 'Permission required.')]:
        xml = f"""<record><westbc>-74.25</westbc><southbc>40.5</southbc>
            <eastbc>-74</eastbc><northbc>40.75</northbc><pubdate>1898</pubdate>
            <accconst>{access}</accconst><useconst>{use}</useconst></record>"""
        with source.pymupdf.open() as doc:
            page = doc.new_page()
            doc.xref_set_key(page.xref, 'LGIDict', geo)
            doc.embfile_add('test.xml', xml.encode())
            blob = doc.tobytes()
        path.write_bytes(blob)
        monkeypatch.setitem(source.PINS, name, (*source.PINS[name][:-1], sha256(blob).hexdigest()))
        if access == 'None' and use == 'None.':
            doc, meta, _ = source.verified_sheet(tmp_path, name)
            doc.close()
            assert meta['xml_sha256'] == sha256(xml.encode()).hexdigest()
        else:
            with pytest.raises(ValueError, match='use constraints'):
                source.verified_sheet(tmp_path, name)


def test_sheet_centers_match_stored_pdf_points(modules):
    source, _ = modules
    src = json.loads(EARLY.read_bytes())
    assert source.DATUM == src['transform']
    windows = json.loads(BASE.read_bytes())['windows']
    grids = {r['code']: source.grid(r) for r in windows}
    for key, sheet in src['sheets'].items():
        west, south, east, _ = sheet['bounds']
        proj = source.Transformer.from_pipeline(
            f"{src['transform']} step proj=poly lat_0={south} lon_0={(west + east) / 2} ellps=clrk66")
        for code, frame in src['frames'].items():
            if key in frame['parts']:
                xy = source.points(grids[code], sheet, proj)
                assert xy[2, 2].tolist() == pytest.approx(frame['parts'][key]['center'], abs=1e-5)
                assert xy[0, 0, 0] < xy[0, -1, 0] and xy[0, 0, 1] < xy[-1, 0, 1]


def test_all_readings_in_correct_borough_group():
    groups = {'north': {'Bronx'}, 'south': {'Brooklyn'}, 'east': {'Queens'},
              'west': {'Manhattan', 'Staten Island'}}
    windows = json.loads(BASE.read_bytes())['windows']
    notes = {}
    for lane, boroughs in groups.items():
        codes = {w['code'] for w in windows if w['borough'] in boroughs}
        for line in (REG / f'early-{lane}.txt').read_text(encoding='utf-8').splitlines():
            code, note = line.split('|')
            assert code in codes and code not in notes
            assert 30 <= len(note) <= 205 and note.strip() == note
            assert note != 'Visual comparison pending.'
            notes[code] = note
            codes.remove(code)
        assert not codes
    assert len(notes) == len(set(notes.values())) == 270


def test_completed_reader_uses_note_for_each_map(modules, inputs):
    _, reader = modules
    meta, maps = inputs
    notes = reader.observations()
    cases = reader.compose(meta, maps, notes)['cases']
    assert set(cases) == set(notes) == set(maps)
    for code, entry in cases.items():
        assert entry['note'] == notes[code] and entry['src'] == maps[code]
