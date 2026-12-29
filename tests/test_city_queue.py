"""No archive access, network, or real imagery required for city queue tests."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import city_queue as queue
finally:
    sys.path.pop(0)


@pytest.fixture
def areas(tmp_path, monkeypatch):
    years = {}
    for year, visible_rows in [(1924, 0), (1951, 128), (1996, 256), (2024, 256)]:
        path = tmp_path / f'{year}-10-20.tile'
        img = Image.new('RGBA', (256, 256))
        img.paste('gray', (0, 0, 256, visible_rows))
        img.save(path, format='PNG')
        years[str(year)] = dict(year=year, x=10, y=20, url=queue.sample_url(year, 10, 20),
                                opaque=visible_rows/256, **queue.inspect_tile(path.read_bytes()))
    rows = [dict(code=f'XX{i:04}', name=f'Test, {i}', borough='Test Borough',
                 level=16, years=years, x=10, y=20) for i in reversed(range(262))]
    monkeypatch.setattr(queue, 'AREA_PIN', queue.area_digest(rows))
    return rows


def test_every_assignment_open_and_only_imagery_linked(tmp_path, areas):
    (tmp_path / 'local.json').write_text(json.dumps(areas))
    out = tmp_path / 'queue.csv'
    queue.build(tmp_path, out)
    expected = {f'XX{n:04}/E{i:02}/T{j:02}' for n in range(262)
                for i in range(1, 11) for j in range(1, 13)}
    samples = {7: (1924, 'absent'), 8: (1951, 'partial'),
               9: (1996, 'sample_only'), 10: (2024, 'sample_only')}
    with out.open(encoding='utf8', newline='') as f:
        for row in csv.DictReader(f):
            expected.remove(row['id'])
            code, era, track = row['id'].split('/')
            i, j = int(era[1:]), int(track[1:])
            assert row['status'] == 'open' and row['code'] == code
            assert row['period'] == queue.ERAS[i-1] and row['track'] == queue.TRACKS[j-1]
            assert row['search_route'] and row['corroboration']
            if i in samples and j == 12:
                year, status = samples[i]
                assert row['sample_status'] == status and row['sample_year'] == str(year)
                assert row['tile_name'] == f'{year}-10-20.tile'
                assert row['tile_sha256'] == sha256((tmp_path / row['tile_name']).read_bytes()).hexdigest()
                assert row['quality'] == ('transparent' if i < 9 else 'flat')
            else:
                assert not any(row[k] for k in queue.SAMPLE_FIELDS)
    assert not expected


def test_explicitly_unavailable_has_no_fabricated_hash(tmp_path, areas):
    a = areas[0]
    a['years']['1951'] = dict(year=1951, x=10, y=20, url=queue.sample_url(1951, 10, 20),
                              quality='unavailable')
    row = queue.sample(tmp_path, a, 1951)
    assert row['sample_status'] == 'absent' and not row.get('tile_sha256')


@pytest.mark.parametrize('field,value', [('year', 1951), ('x', 20), ('sha256', 'f' * 64),
                                         ('url', 'invalid'), ('opaque', 1), ('quality', 'unchecked')])
def test_bad_manifest_rejected(tmp_path, areas, field, value):
    areas[0]['years']['1924'][field] = value
    with pytest.raises(ValueError):
        queue.sample(tmp_path, areas[0], 1924)


def test_no_area_loss_or_public_output(tmp_path, areas):
    for rows in (areas[1:], areas[1:] + areas[1:2], [dict(areas[0], name='other')] + areas[1:]):
        with pytest.raises(ValueError, match='inventory'):
            next(queue.cells(tmp_path, rows))
    with pytest.raises(ValueError, match='private'):
        queue.build(tmp_path, queue.ROOT / 'viewer/public/queue.csv')
