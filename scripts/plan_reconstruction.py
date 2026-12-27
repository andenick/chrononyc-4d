"""Build a private work inventory from the checkout. No network or approval path."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'viewer/public'
AREAS = dict(BX='charlotte_st', BK='eastern_pkwy', MN='union_square', QN='astoria_33_31')
ERAS = ['Before 1609', '1609–1783', '1784–1810', '1811–1864', '1865–1897',
        '1898–1923', '1924–1945', '1946–1969', '1970–1999', '2000–capture date']
TRACKS = ['Indigenous histories, local names and stewardship', 'Landform, hydrology and ecology',
          'Parcels, titles, uses and addresses', 'Building volumes, additions and removals',
          'Elevations, roofs, materials and signage', 'Entries, interiors and accessibility',
          'Street geometry, surfaces and crossings', 'Transit, tracks and stations',
          'Subsurface infrastructure and utilities', 'Planting, furnishings and lighting',
          'Public life, livelihoods and events', 'Imagery, weather, visibility and sound evidence']


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def census():
    records, instances = [], []
    for code, area in AREAS.items():
        def add(key, category, obj, route, uri=''):
            records.append(dict(id=f'{code}/{key}', area=area, route=route, kind=category,
                                label=obj.get('display_name') or obj.get('name') or obj.get('address'),
                                bin=obj.get('bin') or obj.get('doitt_bin'), bbl=obj.get('bbl'),
                                source=uri, review='unassessed'))

        if code in ('MN', 'QN'):
            for obj in read(ROOT / f'research/expansion/{area}.json')['features']:
                add(obj['id'], obj['kind'], obj, 'atlas', obj.get('source'))
            continue
        zone = PUBLIC / 'tilesets' / f'pilot_zone_{"a" if code == "BX" else "b"}_{area}'
        dossiers = read(ROOT / f'data/processed/tier_green_pd_cc/{area}_dossiers.json')
        children = read(zone / 'tileset.json')['root']['children']
        tiles = {t['extras']['building_uid']: t['content']['uri'] for t in children}
        if len(tiles) != len(children) or tiles.keys() - dossiers.keys():
            raise ValueError(f'Unmatched or duplicate tiles in {area}')
        for key, obj in dossiers.items():
            if key != obj['building_uid'] or (key in tiles and not (zone / tiles[key]).is_file()):
                raise ValueError(key)
            add(key, obj['structure_category'], obj, 'tile' if key in tiles else 'reconcile', tiles.get(key, ''))
        groups = read(zone / 'ornaments.json')
        groups['streetlights'] = read(zone / 'streetlights.json')
        groups['trees'] = [t['properties'] for t in read(PUBLIC / f'data/{area}_trees.geojson')['features']]
        for group, objects in groups.items():
            for n, obj in enumerate(objects):
                instances.append(dict(id=f'{code}/{group}/{n}', area=area, kind=group,
                                      parent_or_tree=obj.get('building_uid') or obj.get('tree_id'),
                                      start=obj.get('edtf_start', obj.get('planted_era')),
                                      end=obj.get('edtf_end'), mask=obj.get('era_mask'),
                                      review='unassessed'))
    for rows in (records, instances):
        if len(rows) != len({r['id'] for r in rows}):
            raise ValueError('Duplicate inventory key')
    return records, instances


def validate(kind, rows):
    prefix, stop, states = {
        'search_queue': ('{}{:02}', 16, {'lead', 'prior_locator', 'offline', 'negative_control', 'conflict', 'blocked', 'metadata', 'sample_only'}),
        'camera_plan': ('V-{}-{:02}', 12, {'pending'}),
        'charters': ('R{1}-{0}', 6, {'planned'}),
    }[kind]
    expected = {prefix.format(code, i): area for code, area in AREAS.items() for i in range(1, stop+1)}
    for r in rows:
        if (None in r or any(not v or not v.strip() for v in r.values())
                or expected.pop(r['id'], None) != r['area'] or r['status'] not in states
                or (kind == 'charters' and r['id'].split('-')[0] != 'R' + r['round'])):
            raise ValueError(f"Check {kind} row {r.get('id')}")
    if expected:
        raise ValueError(f'Missing assignments {list(expected)}')


def build(out):
    out = out.resolve()
    if out.is_relative_to(ROOT):
        raise ValueError('Keep the private board outside the repository')
    out.mkdir(parents=True, exist_ok=True)
    data = {}
    for name in ('charters', 'search_queue', 'camera_plan'):
        with (ROOT / f'research/program/{name}.csv').open(encoding='utf8', newline='') as f:
            data[name] = list(csv.DictReader(f))
        validate(name, data[name])
    data['coverage'] = [dict(id=f'{code}/E{i:02}/T{j:02}', area=area, period=era, question=track,
                             status='scope and search required')
                        for code, area in AREAS.items() for i, era in enumerate(ERAS, 1)
                        for j, track in enumerate(TRACKS, 1)]
    data['records'], data['instances'] = census()
    paths = subprocess.check_output(['git', 'ls-files', '-z', 'viewer/public'], cwd=ROOT).decode().split('\0')
    data['files'] = [dict(id=p, area=next((a for a in AREAS.values() if a in p), 'shared'),
                          bytes=(ROOT / p).stat().st_size, sha256=sha256((ROOT / p).read_bytes()).hexdigest(),
                          review='classify and trace') for p in paths if p]
    data['catalog'] = [dict(x, area=x['area'] if x['area'] in AREAS.values() else 'expansion',
                            catalog_scope=x['area']) for table in ('sources', 'archives')
                       for x in read(ROOT / f'research/expansion/{table}.json')]
    for name, rows in data.items():
        print(name, len(rows))
        with (out / f'{name}.csv').open('w', encoding='utf8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows(rows)
    template = (ROOT / 'docs/program/board.html').read_text(encoding='utf8')
    payload = json.dumps(data, ensure_ascii=False).replace('<', r'\u003c')
    (out / 'Workboard.html').write_text(template.replace('/*DATA*/{}', payload), encoding='utf8')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path)
    build(cli.parse_args().out)
