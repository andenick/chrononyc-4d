"""Offline block-reader tests. No tile cache, browser or network required."""
from base64 import b64encode
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'research/citywide'
DATES = (1924, 1951, 1996, 2024)
GROUPS = {
    'bronx': 'charlotte_st BX0303 BX1004 BX1071 BX0491'.split(),
    'brooklyn': 'eastern_pkwy BK1602 BK0261 BK1801 BK1201'.split(),
    'queens': 'astoria_33_31 QN1001 QN1101 QN8492'.split(),
    'west': 'union_square SI9561 MN0401 SI0202 MN0902 SI0291'.split(),
}
SITES = {site for group in GROUPS.values() for site in group}
GAPS = {'QN8492/1924', 'QN8492/1951'}


def test_private_edition_tile_lineage_and_two_distinct_gaps():
    """Recompute the tile ranges independently from the parent survey windows."""
    data = json.loads((REG / 'block-sources.json').read_bytes())
    assert data['historical_approval'] is data['public_export'] is False
    assert data['parent'] == json.loads((REG / 'early-views.json').read_bytes())['html']
    assert set(data['catalog']) == set(map(str, DATES))
    assert set(data['frames']) == {f'{code}/{y}' for code in SITES for y in DATES}
    base = json.loads((REG / 'frame-sources.json').read_bytes())
    windows = {row['code']: row for row in base['windows']}
    refs = set()
    for key, frame in data['frames'].items():
        code, year = key.split('/')
        prior = windows[code]
        assert frame['code'] == code
        z = 19 if year == '1924' and prior['kind'] == 'pilot' else 18
        assert frame['z'] == z
        for k in ('size', 'left', 'top'):
            assert frame[k] == prior[k] * 2 ** (z - prior['z'])
        service = data['catalog'][year]['url'].removesuffix('?f=pjson')
        left, top, size = frame['left'], frame['top'], frame['size']
        urls = [f'{service}/tile/{z}/{y}/{x}'
                for x in range(left // 256, (left + size - 1) // 256 + 1)
                for y in range(top // 256, (top + size - 1) // 256 + 1)]
        assert frame['tiles'] == urls
        refs.update(urls)
        if key in GAPS:
            assert frame['coverage'] == 0 and frame['webp'] is None
            assert 'alignment' not in frame
            assert (frame['raw'] is None) == (year == '1951')
        else:
            assert frame['coverage'] == 1
            a = frame['alignment']
            assert a['shared'] >= 1000 and len(a['controls']) == 3
            assert a['mae'] < min(a['controls'])
            assert all(re.fullmatch('[a-f0-9]{64}', frame[k]) for k in ('raw', 'webp'))
    assert refs == set(data['tiles']) and len(refs) == 1502
    shared = refs.intersection(base['aerial'])
    assert len(shared) == 234
    assert all(data['tiles'][u] == base['aerial'][u]['sha256'] for u in shared)
    missing = {u for u, pin in data['tiles'].items() if pin == '404'}
    assert missing == set(data['frames']['QN8492/1951']['tiles']) and len(missing) == 16
    assert all(re.fullmatch('[a-f0-9]{64}', data['tiles'][u]) for u in refs - missing)


@pytest.fixture(scope='module')
def modules():
    pytest.importorskip('shapely', minversion='2.0')
    for package in ('requests', 'pyproj', 'numpy', 'PIL.Image'):
        pytest.importorskip(package)
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import city_block_sources as source
        import city_block_frames as frames
        import city_blocks as reader
    finally:
        sys.path.pop(0)
    return source, frames, reader


def test_site_and_service_scope(modules):
    source, _, _ = modules
    data = json.loads((REG / 'block-sources.json').read_bytes())
    assert tuple(source.DATES) == DATES
    assert len(source.SITES) == len(SITES) and set(source.SITES) == SITES
    assert {source.url(*t) for t in source.targets()} == set(data['tiles'])
    for y in DATES:
        layer = data['catalog'][str(y)]
        assert layer['item'].endswith('=' + source.CATALOG[y])
        assert layer['url'] == source.BASE + source.SERVICES[y] + '/MapServer?f=pjson'
        assert layer['credit']
    with pytest.raises(ValueError, match='Registration'):
        source.detail(dict(code='QN1001', z=15), 1924)
    with pytest.raises(ValueError, match='outside the checkout'):
        source.get(ROOT, None, False)


def test_reject_changed_service_or_grid(modules, tmp_path):
    source, _, _ = modules
    grid = dict(rows=256, cols=256, spatialReference={'wkid': 3857},
                origin={'x': -20037508.342789244, 'y': 20037508.342789244},
                lods=[dict(level=z, resolution=156543.03392804097 / 2**z) for z in range(20)])
    for year in DATES:
        meta = dict(serviceItemId=source.CATALOG[year], tileInfo=grid, copyrightText='NYC')
        (tmp_path / f'{year}.json').write_text(json.dumps(meta))
    assert set(source.metadata(tmp_path, False)) == set(map(str, DATES))
    mislabeled = [dict(lod) for lod in grid['lods']]
    mislabeled[18]['level'] = 17
    for changed in (dict(meta, serviceItemId=source.CATALOG[1951]),
                    dict(meta, tileInfo=dict(grid, cols=512)),
                    dict(meta, tileInfo=dict(grid, origin=dict(grid['origin'], x=-20037508.0))),
                    dict(meta, tileInfo=dict(grid, origin=dict(grid['origin'], y=20037508.0))),
                    dict(meta, tileInfo=dict(grid, origin={})),
                    dict(meta, tileInfo=dict(grid, lods=mislabeled)),
                    dict(meta, tileInfo=dict(grid, lods=grid['lods'][:-1])),
                    dict(meta, tileInfo=dict(grid, spatialReference={'wkid': 4326})),
                    dict(meta, tileInfo=dict(grid, lods=grid['lods'][:-1] + [grid['lods'][18]]))):
        (tmp_path / '2024.json').write_text(json.dumps(changed))
        with pytest.raises(ValueError, match='Unexpected map service'):
            source.metadata(tmp_path, False)


def test_offline_cache_pin_and_deduplication(modules, tmp_path, monkeypatch):
    source, _, _ = modules
    target = (1951, 18, 12, 34)
    url = source.url(*target)
    staged = source.tile(tmp_path, *target)
    cache = tmp_path / 'previous'
    cache.mkdir()
    (cache / staged.name).write_bytes(b'changed')
    pin = {url: {'sha256': sha256(b'original').hexdigest()}}
    monkeypatch.setattr(source, 'read', lambda path: {'aerial': pin})
    monkeypatch.setattr(source, 'metadata', lambda *args: {})
    monkeypatch.setattr(source, 'targets', lambda: [target, target])
    monkeypatch.setattr(source, 'acquire', lambda *args: '429')
    with pytest.raises(ValueError, match='Cached data changed'):
        source.get(tmp_path, cache, False)
    assert not staged.exists()
    with pytest.raises(ValueError, match='Rate limited'):
        source.get(tmp_path, None, False)
    record, = (tmp_path / 'access.jsonl').read_text().splitlines()
    receipt = json.loads(record)
    assert receipt['url'] == url and receipt['status'] == '429' and receipt['sha256'] is None


def test_missing_tiles_need_full_site_specific_404_receipt(modules, tmp_path):
    source, frames, _ = modules
    row = dict(code='QN8492', z=18, left=256, top=512, size=512,
               frames={'1951': {'coverage': 0}})
    urls = [source.url(1951, 18, x, y) for x in (1, 2) for y in (2, 3)]
    log = tmp_path / 'access.jsonl'
    for status in ('403', '429', '404'):
        log.write_text(''.join(json.dumps(dict(url=u, status=status, sha256=None)) + '\n'
                               for u in urls))
        if status != '404':
            with pytest.raises(ValueError, match='Missing tile'):
                frames.make_frame(tmp_path, row, 1951, {})
    receipts = {}
    frame, src = frames.make_frame(tmp_path, row, 1951, receipts)
    assert src is frame['raw'] is frame['webp'] is None
    assert receipts == dict.fromkeys(urls, '404')
    with pytest.raises(ValueError, match='Missing tile'):
        frames.make_frame(tmp_path, dict(row, code='QN1101'), 1951, {})
    (tmp_path / 'tiles').mkdir()
    source_tile = source.tile(tmp_path, 1951, 18, 1, 2)
    frames.Image.new('RGBA', (256, 256)).save(source_tile, 'PNG')
    with pytest.raises(ValueError, match='Mixed tile gap'):
        frames.make_frame(tmp_path, row, 1951, {})


def test_offset_crop_alpha_and_scan_line_mask(modules, tmp_path, monkeypatch):
    source, frames, _ = modules
    row = dict(code='QN1001', z=18, left=240, top=10, size=64,
               frames={'1924': {'coverage': 1}})
    (tmp_path / 'tiles').mkdir()
    for i, color in enumerate(('white', 'black')):
        frames.Image.new('RGBA', (256, 256), color).save(source.tile(tmp_path, 1924, 18, i, 0), 'PNG')
    # Check the uncompressed pixels independently of the installed WebP encoder.
    monkeypatch.setattr(frames, 'encode', lambda image, quality: 'synthetic')
    meta, _ = frames.make_frame(tmp_path, row, 1924, {})
    expected = (b'\xff' * 64 + b'\x00\x00\x00\xff' * 48) * 64
    assert meta['raw'] == sha256(expected).hexdigest()
    assert meta['white_columns'] == 16 and meta['white_rows'] == 0
    assert meta['white'] == .25 and meta['coverage'] == 1
    for i in (0, 1):
        frames.Image.new('RGBA', (256, 256), (255, 255, 255, 0)).save(
            source.tile(tmp_path, 1924, 18, i, 0), 'PNG')
    blank, thumb = frames.make_frame(tmp_path, row, 1924, {})
    assert blank['raw'] and thumb is None and blank['coverage'] == blank['white'] == 0


def test_registration_controls_require_common_opaque_pixels(modules):
    _, frames, _ = modules
    yy, xx = frames.np.indices((80, 80))
    old = frames.Image.fromarray(((xx + 3 * yy) % 256).astype('uint8')).convert('RGBA')
    result = frames.alignment(old, old)
    assert result['mae'] == 0 < min(result['controls'])
    assert result['shared'] == (80 - 2 * result['shift']) ** 2
    blank = frames.Image.new('RGBA', old.size)
    assert frames.alignment(old, blank) == frames.alignment(blank, old) == {'shared': 0}


def test_changed_acquisition_stops_before_writing_any_private_output(modules, tmp_path, monkeypatch):
    _, frames, _ = modules
    reader = tmp_path / 'parent.html'
    reader.write_bytes(b'private synthetic input')
    monkeypatch.setattr(frames, 'pinned_reader', lambda *args: {'index': [{'code': 'QN1001'}]})
    monkeypatch.setattr(frames, 'SITES', ('QN1001',))
    monkeypatch.setattr(frames, 'DATES', (1924,))
    monkeypatch.setattr(frames, 'make_frame', lambda *args: ({'coverage': 1}, 'changed'))
    monkeypatch.setattr(frames, 'metadata', lambda *args: {})
    with pytest.raises(ValueError, match='Acquisition changed'):
        frames.build(reader, tmp_path)
    assert not (tmp_path / 'block-sources.json').exists()
    assert not (tmp_path / 'blocks.json').exists()


def roof(key, start, end=None, retired=False, height=5, bin_id='1'):
    return [key, bin_id, height, [], False, start, end, retired, 1]


def test_date_boundaries_plan_only_records_and_withheld_shapes(modules):
    _, _, reader = modules
    rows = [roof('born', 1924), roof('unknown', None), roof('gone', 1910, 1924, True),
            roof('former', 1920, 1951, True), roof('no-end', 1910, retired=True),
            roof('active-with-end', 1910, 2020), roof('no-height', 1920, height=None),
            roof('withheld', 1911), roof('flat', 1912), roof('special', 1913, bin_id='3347227')]
    choice = dict(hide=['withheld'], flat=['flat'], outlines=4, volumes=1)
    assert reader.audit(rows, 1924, choice) == {
        'years': {'1912': 1, '1913': 1, '1920': 2}, 'raised': {'1920': 1}, 'outlines': 4, 'volumes': 1}
    assert [row[0] for row in reader.dated(rows, 1951, choice)] == ['born', 'no-height', 'flat', 'special']
    for key in ('outlines', 'volumes'):
        with pytest.raises(ValueError, match='Baseline changed'):
            reader.audit(rows, 1924, {**choice, key: 0})


def test_sensitivity_uses_first_nonempty_year_counts_after_adjustment(modules):
    _, _, reader = modules
    rows = [roof(k, 1930) for k in ('1256116', '1256117', '1249848')]
    rows += [roof('1', 1929), roof('2', 1929, height=None), roof('3', 1938)]
    counts = {str(y): reader.audit(rows, y, reader.comparisons('MN0902', rows, y)) for y in DATES}
    assert counts['1924']['years'] == {}
    assert counts['1951'] == counts['1996']
    assert counts['1951']['years'] == {'1929': 2, '1938': 1}
    assert counts['2024']['raised'] == {'1929': 1, '1930': 3, '1938': 1}
    assert reader.select_year('QN8492', counts) == 1929
    for code, year in {'astoria_33_31': 1921, 'BK1201': 1920, 'SI0202': 1925, 'MN0902': 1930}.items():
        assert reader.select_year(code, counts) == year


@pytest.fixture
def block_cache(modules, tmp_path, monkeypatch):
    """Keep the real citations but substitute deterministic image payloads."""
    _, _, reader = modules
    manifest = json.loads((REG / 'block-sources.json').read_bytes())
    images = {}
    for key, frame in manifest['frames'].items():
        if frame['webp']:
            images[key] = b64encode(key.encode()).decode()
            frame['webp'] = sha256(images[key].encode()).hexdigest()
    monkeypatch.setattr(reader, 'REG', tmp_path)
    windows = json.loads((REG / 'frame-sources.json').read_bytes())['windows']
    (tmp_path / 'frame-sources.json').write_text(json.dumps({'windows': windows, 'aerial': {}}))
    (tmp_path / 'early-views.json').write_bytes((REG / 'early-views.json').read_bytes())
    (tmp_path / 'block-sources.json').write_text(json.dumps(manifest))
    (tmp_path / 'blocks.json').write_text(json.dumps(images))
    return reader, manifest, images


@pytest.mark.parametrize('key,value', [('parent', '0' * 64), ('public_export', 0),
                                       ('public_export', True), ('historical_approval', True)])
def test_reject_wrong_parent_or_release_flag(block_cache, tmp_path, key, value):
    reader, manifest, _ = block_cache
    manifest[key] = value
    (tmp_path / 'block-sources.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='source edition'):
        reader.load_frames(tmp_path)


@pytest.mark.parametrize('problem', ['wrong-date', 'missing-thumb', 'missing-gap', 'filled-gap'])
def test_reject_wrong_image_inventory(block_cache, tmp_path, problem):
    reader, manifest, images = block_cache
    if problem == 'wrong-date':
        images['QN1101/1996'] = images['QN1101/2024']
    if problem == 'missing-thumb':
        del images['QN1101/1996']
    if problem == 'missing-gap':
        del manifest['frames']['QN8492/1924']
        (tmp_path / 'block-sources.json').write_text(json.dumps(manifest))
    if problem == 'filled-gap':
        images['QN8492/1951'] = images['QN8492/1996']
    (tmp_path / 'blocks.json').write_text(json.dumps(images))
    with pytest.raises(ValueError, match='Unexpected thumbnail|source edition'):
        reader.load_frames(tmp_path)


@pytest.mark.parametrize('problem', ['year', 'site', 'order', 'offset', 'catalog', 'missing-receipt', 'gap'])
def test_reject_misattributed_tile_even_with_matching_thumbnail(block_cache, tmp_path, problem):
    reader, manifest, _ = block_cache
    frames = manifest['frames']
    frame = frames['QN1101/2024']
    if problem == 'year':
        frame['tiles'] = frames['QN1101/1951']['tiles']
    elif problem == 'site':
        # Transplant both the crop and its citations, retaining a valid thumbnail.
        other = frames['QN1001/2024']
        frame.update({k: other[k] for k in ('tiles', 'left', 'top')})
    elif problem == 'order':
        frame['tiles'].reverse()
    elif problem == 'offset':
        frame['left'] += 1
    elif problem == 'catalog':
        manifest['catalog']['2024'] = manifest['catalog']['1951']
    elif problem == 'missing-receipt':
        del manifest['tiles'][frame['tiles'][0]]
    elif problem == 'gap':
        frames['QN8492/1951']['tiles'] = frames['QN8492/1924']['tiles']
    (tmp_path / 'block-sources.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='citation'):
        reader.load_frames(tmp_path)


@pytest.mark.parametrize('compact', [True, False])
def test_assemble_does_not_reuse_old_frames_or_add_dates(block_cache, tmp_path, monkeypatch, compact):
    reader, meta, images = block_cache
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    import city_block_archive
    monkeypatch.setattr(city_block_archive, 'sources', lambda root: [])
    monkeypatch.setattr(reader, 'bright_lines', lambda frame: ('', ''))
    codes = list(reader.SITES) + ['MN0201']
    dates = [str(y) for y in (*DATES, 2001)]
    old = dict.fromkeys(dates, {'src': 'old', 'coverage': 1.0})
    rows = [roof(k, 1930) for k in ('1256116', '1256117', '1249848')]
    packed = b64encode(gzip.compress(json.dumps(rows).encode())).decode()
    index = [dict(code=k, frames=old, vectors=packed) for k in codes]
    parent = dict(index=index, early={'cases': dict.fromkeys(codes)}, services=old, field={},
                  reviews=dict.fromkeys(codes, old), anomalies=[dict(code='MN0201', year=2001)])
    monkeypatch.setattr(reader, 'pinned_reader', lambda *args: parent)
    result, evidence = reader.assemble(None, tmp_path, draft=True, compact=compact)
    assert result['block']['draft'] and result['block']['compact'] == compact
    assert set(evidence) == set(result['reviews']) == (SITES if compact else set(codes))
    assert list(result['services']) == list(map(str, DATES))
    assert all(a['year'] != 2001 for a in result['anomalies'])
    for row in result['index']:
        assert list(row['frames']) == list(map(str, DATES))
        for y, frame in row['frames'].items():
            key = row['code'] + '/' + y
            if row['code'] == 'MN0201':
                assert frame['src'] == 'old'
                continue
            assert frame['tiles'] == meta['frames'][key]['tiles']
            assert frame.get('missing_http', False) == (key == 'QN8492/1951')
            if key in GAPS:
                assert 'src' not in frame
            else:
                assert frame['src'] == images[key]


def test_each_site_and_date_has_a_distinct_borough_observation():
    unique = set()
    for group, sites in GROUPS.items():
        remaining = set(sites)
        for line in (REG / f'blocks-{group}.txt').read_text(encoding='utf-8').splitlines():
            site, *values = line.split('|')
            assert site in remaining
            remaining.remove(site)
            assert len(values) == len(DATES)
            for note in values:
                assert note == note.strip() and 30 <= len(note) <= 245
                assert note != 'Initial view for inspection.' and note not in unique
                unique.add(note)
        assert not remaining
    assert len(unique) == 80


def test_notes_keep_date_order_and_reject_duplicate_or_short_readings(modules, tmp_path, monkeypatch):
    _, _, reader = modules
    reviewed = reader.notes(draft=False)
    assert reviewed.keys() == SITES
    for group in GROUPS:
        filename = f'blocks-{group}.txt'
        original = (REG / filename).read_text(encoding='utf-8')
        for line in original.splitlines():
            code, *texts = line.split('|')
            assert reviewed[code] == dict(zip(map(str, DATES), texts, strict=True))
        (tmp_path / filename).write_text(original, encoding='utf-8')
    monkeypatch.setattr(reader, 'REG', tmp_path)
    path = tmp_path / 'blocks-queens.txt'
    first, *others = path.read_text(encoding='utf-8').splitlines()
    code, a, b, c, d = first.split('|')
    for invalid in ([first, first], [], ['|'.join([code, a, b, c, a])],
                    ['|'.join([code, a, b, c])], ['|'.join([code, a, b, c, 'short'])]):
        path.write_text('\n'.join(invalid + others), encoding='utf-8')
        with pytest.raises(ValueError):
            reader.notes(draft=False)
    draft = reader.notes(draft=True)
    assert draft.keys() == SITES and all(set(v) == set(map(str, DATES)) for v in draft.values())


def test_distinguish_unavailable_from_transparent_island_tiles(modules):
    import city_block_sources as src
    from city_frames import addresses
    reg = json.loads((REG / 'frame-sources.json').read_bytes())
    for code, expected in [('SI9591', {'transparent'}),
                           ('SI9591-1', {'transparent', 'unavailable'}),
                           ('SI9591-2', {'unavailable'})]:
        row = next(r for r in reg['windows'] if r['code'] == code)
        records = [reg['aerial'][src.url(1996, row['z'], x, j)] for x, j in addresses(row)]
        assert {r.get('quality', r.get('status')) for r in records} == expected


def test_index_preserves_ed_conflict_and_requires_printed_correction(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    import city_census_index as idx
    assert idx.description(None, '41-1695', 'New_York-0041', set()) == ('', '', 'printed_conflict')
    raw = idx.DESCRIPTIONS + 'New_York-0041New_York-0041_0592.jpg'
    key = idx.DESCRIPTIONS + 'New_York-0031/New_York-0031_0505.jpg'
    assert idx.description(raw, '31-1695', 'New_York-0031', {key}) == (
        'New_York-0041_0592.jpg', idx.BASE+key, 'printed_ed_correction')
    with pytest.raises(ValueError):
        idx.description(raw, '31-1695', 'New_York-0031', set())
    with pytest.raises(ValueError):
        idx.description(raw.replace('0592', '0593'), '31-1695', 'New_York-0031', {key})


def test_archival_previews_remain_cited_and_plain_text():
    manifest = REG / 'block-archive.json'
    archive = json.loads(manifest.read_bytes())
    proof = json.loads((REG / 'block-previews.json').read_bytes())
    assert not archive['public_export'] and not archive['historical_approval']
    assert proof['manifest'] == sha256(manifest.read_bytes()).hexdigest()
    assert len(archive['records']) == len(proof['records']) == 27
    assert {a['file'] for a in archive['records']} == set(proof['records'])
    for r in archive['records']:
        assert r['rights'] and r['url'].startswith('https://') and '](' not in r['note']
        assert re.fullmatch(r'[0-9a-f]{64}', r['sha256'])


def test_bright_lines_handles_transparency_threshold_and_orientation(monkeypatch):
    from io import BytesIO
    from PIL import Image
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    from city_block_lines import bright_lines

    def scan(image):
        buf = BytesIO()
        image.save(buf, 'PNG')
        return bright_lines({'src': b64encode(buf.getvalue()).decode()})

    assert bright_lines({}) == ('', '')
    image = Image.new('RGBA', (10, 8), (255, 255, 255, 0))
    for x, gray, alpha, height in [(1, 245, 245, 6), (2, 255, 255, 7), (3, 245, 244, 8),
                                   (4, 244, 255, 8), (5, 255, 255, 5), (6, 255, 255, 8)]:
        for y in range(height):
            image.putpixel((x, y), (gray, gray, gray, alpha))
    assert scan(image) == ('1..2 6..6', '')
    assert scan(image.transpose(Image.Transpose.TRANSPOSE)) == ('', '1..2 6..6')
