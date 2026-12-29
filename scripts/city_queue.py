"""Generate a private, open research queue from city_measure.py's local.json and tiles.

NTA names are modern search anchors. A sample only documents availability at one
tile for a nominal mosaic year. Neither a lead nor a fully opaque tile establishes
historical coverage, rights clearance, a reconstruction decision or a review pass.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image

if __package__:
    from .city_sample import inspect_tile, sample_url
    from .plan_reconstruction import ERAS, TRACKS, ROOT
else:
    from city_sample import inspect_tile, sample_url
    from plan_reconstruction import ERAS, TRACKS, ROOT

# Pin code/name/borough and sampled tile coordinates from city_sample's DCP snapshot.
AREA_PIN = '5107d7bdf2dc073c8f94610ca9153ba9983028702aa04958a2ae697a0b07fd9d'
YEARS = {7: 1924, 8: 1951, 9: 1996, 10: 2024}
ROUTES = [
    'Seek community-authorized Lenape histories and published environmental studies. Protect sensitive sites.',
    'Search New Netherland records and Library of Congress coastal charts under period names.',
    'Compare early federal census districts with dated harbor charts and local town records.',
    'Check Coast Survey sheets, town maps and street-opening records by historic jurisdiction.',
    'Search USGS sheets and dated Library of Congress panoramas by former town or ward.',
    'Check census maps, USGS revisions and Library of Congress street views by historic address.',
    'Compare 1924 aerials with dated FSA/OWI views. Check sheet rights before using fire maps.',
    'Locate 1951 aerial features in independent USGS frame indexes and dated engineering surveys.',
    'Search NARA DOCUMERICA and USGS aerial indexes. Check against the 1996 mosaic.',
    'Match NYC orthophoto flights to dated NYC Open Data releases and independent field records.',
]
TASKS = [
    'Confirm names and stewardship with authorized community sources. Record consent limits.',
    'Tie a landform or water edge to two dated surveys. Reconcile elevation datums.',
    'Trace title and address changes across parcel splits with independent maps and deeds.',
    'Bracket footprint and height changes with independent oblique views and dated plans.',
    'Compare roof edges and facade details across two viewpoints. Flag occlusion.',
    'Check entrances and accessible routes against an authorized plan and a dated street view.',
    'Compare crossing widths, grade and surface with a survey and ground view.',
    'Check alignment and service dates against track plans and independent operating records.',
    'Compare published utility histories with public works reports. Withhold sensitive details.',
    'Match trees, fixtures and shadows against inventories and season-matched views.',
    'Cross-check event, date and location with consented accounts and a second dated source.',
    'Verify capture date, rights, masks and camera controls independently. Seek separate sound records.',
]
SAMPLE_FIELDS = ('sample_year', 'tile_name', 'tile_sha256', 'tile_url', 'quality',
                 'opaque_fraction', 'sample_status')


def area_digest(areas):
    keys = sorted((r['code'], r['name'], r['borough'], r['x'], r['y']) for r in areas)
    return sha256(json.dumps(keys, ensure_ascii=False).encode()).hexdigest()


def sample(root, area, year):
    x, y = area['x'], area['y']
    rec = area['years'][str(year)]
    url = sample_url(year, x, y)
    name = f'{year}-{x}-{y}.tile'
    if (rec['year'], rec['x'], rec['y'], rec['url']) != (year, x, y, url):
        raise ValueError(f'Mismatched tile reference for {name}')
    if rec['quality'] == 'unavailable' and 'sha256' not in rec:
        return dict(sample_year=year, tile_url=url, quality='unavailable', sample_status='absent')
    path = root / name
    measured = inspect_tile(path.read_bytes())
    with Image.open(path) as img:
        alpha = img.convert('RGBA').getchannel('A')
        opaque = round(1 - alpha.histogram()[0] / (256 * 256), 5)
    if any(rec[k] != v for k, v in measured.items()) or opaque != rec['opaque']:
        raise ValueError(f'Tile digest or quality mismatch for {name}')
    status = 'absent' if not opaque else 'partial' if opaque < 1 else 'sample_only'
    return dict(sample_year=year, tile_name=name, tile_sha256=rec['sha256'], tile_url=url,
                quality=rec['quality'], opaque_fraction=opaque, sample_status=status)


def cells(root, areas):
    if (len(areas) != 262 or len({a['code'] for a in areas}) != 262
            or area_digest(areas) != AREA_PIN):
        raise ValueError('Review changed NTA inventory or coordinates')
    if len(ERAS) != 10 or len(TRACKS) != 12:
        raise ValueError('Review changed planning axes')
    for area in sorted(areas, key=lambda a: a['code']):
        code = area['code']
        if area['level'] != 16 or set(area['years']) != set(map(str, YEARS.values())):
            raise ValueError(f'Unexpected tile level or year inventory for {code}')
        for i, (era, route) in enumerate(zip(ERAS, ROUTES, strict=True), 1):
            for j, (track, task) in enumerate(zip(TRACKS, TASKS, strict=True), 1):
                row = dict(id=f'{code}/E{i:02}/T{j:02}', code=code, name=area['name'],
                           borough=area['borough'], period=era, track=track, status='open',
                           search_route=route, corroboration=task)
                row.update(dict.fromkeys(SAMPLE_FIELDS, ''))
                if i in YEARS and j == 12:
                    row.update(sample(root, area, YEARS[i]))
                yield row


def build(root, out):
    out = out.resolve()
    if out.is_relative_to(ROOT.resolve()) or out.suffix.lower() != '.csv':
        raise ValueError('Choose a private CSV outside the checkout')
    manifest = (root / 'local.json').read_bytes()
    rows = list(cells(root, json.loads(manifest)))
    counts = Counter(row['sample_status'] for row in rows if row['sample_status'])
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print('local.json SHA256', sha256(manifest).hexdigest())
    print(out, 'SHA256', sha256(out.read_bytes()).hexdigest())
    print(len(rows), 'open cells,', sum(counts.values()), 'sample checks', dict(counts))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path, help='Private directory with local.json and original tiles')
    cli.add_argument('out', type=Path, help='Output CSV outside the repository')
    args = cli.parse_args()
    build(args.root, args.out)
