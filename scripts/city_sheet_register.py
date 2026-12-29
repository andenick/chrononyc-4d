"""Audit the offline 1950 county map cache and annotate a private finding aid."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from PIL import Image

from city_census_index import (BASE, CORRECTIONS, COUNTIES, DESCRIPTIONS, INDEX,
                               INDEX_HASH, MAPS, SUMMARY, require)

REG = SUMMARY.parent
BORO = {'Bronx': 'BX', 'Brooklyn': 'BK', 'Queens': 'QN', 'Staten Island': 'SI', 'Manhattan': 'MN'}
ACCESS = 'county_maps_visually_screened'
FIELDS = ('source_id borough county ed index_description_file description_url assignment '
          'description_access county_map_directory county_map_files county_map_access').split()


def map_urls(catalog):
    require(catalog['index'] == INDEX and catalog['sha256'] == INDEX_HASH
            and catalog['counties'].keys() == COUNTIES.keys(), 'Unexpected state index')
    by_county = {}
    for county, (_, _, count, pages) in COUNTIES.items():
        area = catalog['counties'][county]
        urls = area['county_maps']
        require(len(urls) == pages and area['districts'] == count, county)
        prefix = BASE + MAPS + county.replace(' ', '_') + '/'
        for page, url in enumerate(urls):
            tail = chr(ord('a') + page)
            require(re.fullmatch(re.escape(prefix) + r'16-a2-[0-9]{3}-[0-9]{5}' + tail + r'\.jpg', url),
                    'Unexpected county map URL for ' + county)
        by_county[county] = (prefix, [url.removeprefix(prefix) for url in urls])
    return by_county


def dimensions(cache, row):
    name = row['file']
    require(re.fullmatch(r'16-a2-[0-9]{3}-[0-9]{5}[a-z]\.jpg', name), 'Unexpected map filename')
    path = cache / name
    require(not path.is_symlink() and path.is_file(), 'Missing original ' + name)
    data = path.read_bytes()
    require(sha256(data).hexdigest() == row['sha256'], 'Changed JPEG ' + name)
    with Image.open(io.BytesIO(data), formats=['JPEG']) as im:
        w, h = im.size
        im.draft('RGB', (max(1, w // 8), max(1, h // 8)))
        im.load()
    box = row['box']
    require(isinstance(box, list) and len(box) == 3 and all(type(a) is int for a in box),
            'Invalid pixel coordinates for ' + name)
    x, y, side = box
    require(900 <= side <= 1200 and 0 <= x <= w - side and 0 <= y <= h - side,
            'Crop outside map or wrong size for ' + name)
    return w, h


def register(cache, catalog, notes, windows):
    """Only reviewed sheets can be listed. The code is a comparison window, never an ED."""
    cases = {r['file']: r for r in notes}
    places = {w['code']: w for w in windows}
    require(len(notes) == len(cases) == len({r['sha256'] for r in notes}) == 41, 'Sheet inventory')
    codes = {r['code'] for r in notes}
    require(len(windows) == len(places) == 270 and len(codes) == 41
            and {c for c, p in places.items() if p['kind'] == 'pilot'} <= codes, 'Focus windows')
    records = []
    for county, (prefix, files) in map_urls(catalog).items():
        borough = COUNTIES[county][0]
        for page, name in enumerate(files, 1):
            require(name in cases, 'Missing review ' + name)
            row = cases.pop(name)
            code = row['code']
            require(code in places and places[code]['borough'] == borough, 'Wrong county for ' + code)
            require(row['scope'] in ('local', 'context', 'index') and all(
                row[k].strip() and row[k].lstrip()[0] not in '=+-@' for k in ('title', 'reading', 'limit')
            ), 'Missing or unsafe observation ' + name)
            require(catalog['reviewed_image_sha256'].get(name, row['sha256']) == row['sha256'],
                    'Conflicting original receipt ' + name)
            frames = places[code]['frames']
            year = 1996 if code == 'QN8492' else 1951
            require(frames['1951']['coverage'] == int(year == 1951) and frames[str(year)]['coverage'] == 1,
                    'Unexpected aerial coverage ' + code)
            w, h = dimensions(cache, row)
            x, y, side = row['box']
            records.append(dict(sheet_id=f'{BORO[borough]}{page:02d}', county=county, borough=borough,
                                page=page, pages=len(files), file=name, url=prefix + name,
                                sha256=row['sha256'], width_px=w, height_px=h, x_px=x, y_px=y,
                                side_px=side, map_access='visually_screened', code=code,
                                aerial_1951='unavailable' if year != 1951 else 'full', comparison_year=year,
                                scope=row['scope'], title=row['title'], reading=row['reading'], limit=row['limit']))
    require(not cases, 'Unexpected extra map reviews')
    return records


def check_description(row, reviewed):
    """Check link metadata without opening any description files."""
    ed = row['ed']
    original = row['index_description_file']
    url = row['description_url']
    folder = f"New_York-{COUNTIES[row['county']][1]:04d}"
    if ed in CORRECTIONS:
        expected, chosen = CORRECTIONS[ed]
        require(original == expected and chosen in reviewed, 'Changed correction ' + ed)
        status = 'printed_ed_correction'
    elif ed == '41-1695' or not original:
        status = 'printed_conflict' if ed == '41-1695' else 'no_index_image'
        require(not original and not url and row['assignment'] == status
                and row['description_access'] == 'unassigned', 'Relinked gap ' + ed)
        return
    else:
        chosen, status = original, 'index'
    access = 'scan_verified' if chosen in reviewed else 'listed_only'
    require(re.fullmatch(folder + r'_[0-9]{4}\.jpg', chosen)
            and url == BASE + DESCRIPTIONS + folder + '/' + chosen
            and row['assignment'] == status and row['description_access'] == access,
            'Description mismatch ' + ed)


def finding_aid(raw, catalog):
    require(sha256(raw).hexdigest() == catalog['csv_sha256'], 'Expected original district CSV')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8')))
    require(reader.fieldnames == FIELDS, 'District CSV headers')
    maps = map_urls(catalog)
    rows, seen, scans = [], set(), set()
    counts, gaps, fixes = Counter(), Counter(), Counter()
    for row in reader:
        county, ed = row['county'], row['ed']
        require(county in maps and set(row) == set(FIELDS), 'Unknown district fields')
        borough, n, _, _ = COUNTIES[county]
        require(row['borough'] == borough and re.fullmatch(f'{n}-[0-9]+[A-D]?', ed)
                and ed not in seen and row['source_id'] == 'NY-1950-' + ed, 'Invalid district ' + ed)
        seen.add(ed)
        prefix, names = maps[county]
        require(row['county_map_directory'] == prefix and row['county_map_files'] == ' '.join(names)
                and row['county_map_access'] == ('scan_verified' if county == 'Bronx' else 'listed_only'),
                'County map set mismatch ' + ed)
        check_description(row, catalog['reviewed_image_sha256'])
        counts[county] += 1
        if row['description_url']:
            scans.add(row['description_url'])
        else:
            gaps[county] += 1
        fixes[county] += ed in CORRECTIONS
        rows.append(dict(row, county_map_access=ACCESS))
    for county, area in catalog['counties'].items():
        require((counts[county], gaps[county], fixes[county]) ==
                (area['districts'], area['unassigned'], area['corrected']), 'District totals for ' + county)
    require(len(rows) == 10844 and len(scans) == 3600 and sum(gaps.values()) == 71
            and CORRECTIONS.keys() <= seen and '41-1695' in seen
            and sum(r['description_access'] == 'scan_verified' for r in rows) == 32,
            'Unexpected description totals')
    return rows


def run(cache, districts, output):
    for path in (cache, districts, output):
        require(not path.resolve().is_relative_to(REG.parents[1]), 'Keep private files outside the checkout')
    require(districts.name == '1950-districts.csv', 'Provide the original finding aid')
    catalog = json.loads(SUMMARY.read_bytes())
    notes = [r for region in ('north', 'south')
             for r in json.loads((REG / f'sheets-{region}.json').read_bytes())]
    windows = json.loads((REG / 'frame-sources.json').read_bytes())['windows']
    aid = finding_aid(districts.read_bytes(), catalog)
    sheets = register(cache, catalog, notes, windows)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as work:
        for name, rows in [('1950-map-register.csv', sheets), ('1950-finding-aid.csv', aid)]:
            path = Path(work) / name
            with path.open('w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
                writer.writeheader()
                writer.writerows(rows)
            path.replace(output / name)
    print(f'{len(sheets)} county sheets, {len(aid)} districts, 71 open gaps, 2 corrections')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path, help='Private directory of 41 county map JPEGs')
    parser.add_argument('districts', type=Path, help='Frozen 1950-districts.csv')
    parser.add_argument('output', type=Path, help='Private output directory')
    args = parser.parse_args()
    run(args.cache, args.districts, args.output)
