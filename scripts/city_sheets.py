"""Private county maps, navigable study windows and searchable district descriptions."""
import argparse
from base64 import b64encode, b64decode
import csv
from collections import Counter
import gzip
import json
from pathlib import Path
import re

from PIL import Image
from city_block_sources import PILOTS, SITES
from city_census_index import INDEX_HASH, COUNTIES, CORRECTIONS
from city_field import BORO, pinned_reader
from city_frames import ROOT, REG, private_root, read, digest
from city_model import wire, encode
from city_queue import ROUTES, TASKS
from plan_reconstruction import ERAS, TRACKS

QUEUE = '40d1d44db480ebfac39f83432329b93b2dd824894108c5ce553bfd6405f0a949'
ORDER = ['Manhattan', 'Queens', 'Bronx', 'Brooklyn', 'Staten Island']
SPAN = (1609, 1784, 1811, 1865, 1898, 1924, 1946, 1970, 2000)
BASE = 'https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/'
EDITION = 'sheets-images.json'


# Confirmed in the geographic descriptions. See CITY_SHEETS.md.
PRINTED = {
    '31-1695': 'Manhattan borough · Assembly District 12, part of tract 261. W. 174th, Amsterdam Ave., W. 173rd and Audubon Ave. Block 13.',
    '43-30': 'Richmond borough · Assembly District 1, tract 91. Blocks 1–14. Boundaries include Henderson Ave., Brentwood Ave., Prospect Ave., Caldera Pl., Castleton Ave. and Bard Ave. See the printed page for the full route.',
}


RECHECK = frozenset({'43-35', '3-1169', '24-2181', '24-2182', '3-909', '3-944', '41-445'})


def district_text(ed, phrase, assignment, url, access):
    if ed in RECHECK:
        return ''
    if ed in PRINTED or assignment == 'printed_ed_correction':
        if (ed not in PRINTED or assignment != 'printed_ed_correction'
                or not url.endswith('/'+CORRECTIONS[ed][1]) or access != 'scan_verified'):
            raise ValueError('Review the printed correction '+ed)
        return PRINTED[ed]
    return '' if phrase in (None, 'N/A') else phrase


def descriptions(index, ledger):
    receipt = read(REG/'census-index.json')
    if digest(index.read_bytes()) != INDEX_HASH or digest(ledger.read_bytes()) != receipt['csv_sha256']:
        raise ValueError('Review the geographic index before use')
    # Read only geographical descriptions. Exclude all schedule references.
    lookup = {row['ed']: row['description'] for c in read(index)['county/city']
              if c['name'] in COUNTIES for row in c['enumeration']}
    records = []
    with ledger.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            target = r['description_url']
            if target and not re.fullmatch(re.escape(BASE)+r'New_York-(\d{4})/New_York-\1_\d{4}\.jpg', target):
                raise ValueError('Unexpected public reference')
            ed = r['ed']
            phrase = district_text(ed,lookup.pop(ed),r['assignment'],target,r['description_access'])
            records.append([ed, r['borough'], phrase, target.removeprefix(BASE),
                            'suspect' if ed in RECHECK else r['assignment'], r['description_access']])
    if lookup or len(records) != 10844 or sum(not r[3] for r in records) != 71:
        raise ValueError('Incomplete census index')
    return b64encode(gzip.compress(wire(records).encode(), compresslevel=7, mtime=0)).decode('ascii')


def lookup_year(date):
    """Group unambiguous year labels only. An edition label need not be an exposure date."""
    text = str(date).casefold()
    if 'unresolved' in text or 'between' in text or 'century' in text:
        return None
    if re.search(r'\d{4}s\b|\d{4}-(?!0[1-9]\b|1[0-2]\b)\d{2}\b', text):
        return None
    years = re.findall(r'(?<!\d)(?:1[6-9]\d{2}|20\d\d)(?!\d)', text)
    if len(years) != 1 or re.search(r'\d–\d', text):
        return None
    y = int(years[0])
    return 1+sum(y >= h for h in SPAN)


def questions(queue, places):
    if digest(queue.read_bytes()) != QUEUE:
        raise ValueError('Unexpected research ledger')
    ids = set()
    with queue.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if not re.fullmatch(r'[A-Z]{2}\d{4}/E(?:0[1-9]|10)/T(?:0[1-9]|1[0-2])', r['id']):
                raise ValueError('Check question '+r['id'])
            code, e, t = r['id'].split('/')
            a, b = int(e[1:])-1, int(t[1:])-1
            if (r['id'] in ids or r['status'] != 'open' or places[code]['kind'] != 'sample'
                    or [r[k] for k in ('code', 'period', 'track', 'search_route', 'corroboration')]
                    != [code, ERAS[a], TRACKS[b], ROUTES[a], TASKS[b]]):
                raise ValueError('Check question '+r['id'])
            ids.add(r['id'])
    if len(ids) != 31440:
        raise ValueError('Incomplete question inventory')
    return dict(eras=ERAS, tracks=TRACKS, route=ROUTES, next=TASKS)


def citations():
    census = read(REG/'census-index.json')
    refs = {}
    for county, row in census['counties'].items():
        for num, uri in enumerate(row['county_maps'], 1):
            refs[uri.split('/')[-1]] = dict(county=county, borough=COUNTIES[county][0],
                                            url=uri, number=num, total=len(row['county_maps']))
    return refs


def checked_box(row, size):
    box = row['box']
    if not isinstance(box, list) or len(box) != 3 or not all(type(v) is int for v in box):
        raise ValueError('Use integer crop pixels')
    x, y, side = box
    if x < 0 or y < 0 or side < 200 or x+side > size[0] or y+side > size[1]:
        raise ValueError(f'Crop outside map {row["file"]} {box} {size}')
    return x, y, x+side, y+side


def studies(places):
    refs = citations()
    result = []
    codes = set()
    for lane in ('north', 'south', 'coast'):
        for row in read(REG/f'sheets-{lane}.json'):
            name = row['file']
            if (not re.fullmatch(r'[A-Za-z0-9_.-]+\.(?:jpg|png)', name)
                    or row['scope'] not in ('local', 'context', 'index')
                    or not re.fullmatch('[0-9a-f]{64}', row['sha256'])
                    or not row['reading'].strip() or not row['limit'].strip() or 'src' in row):
                raise ValueError('Unverified sheet metadata '+name)
            code = row['code']
            borough = places[code]['borough']
            if lane != 'coast':
                ref = refs.pop(name)
                if ref['borough'] != borough:
                    raise ValueError('County mismatch '+name)
                row.update(ref, year=1950, credit='US Census Bureau · National Archives · US government work')
                ident = BORO[borough] + str(ref['number']).zfill(2)
                group = 'county'
                codes.add(code)
            else:
                if not row['url'].startswith('https://') or not (1609 <= row['year'] < 1865) or not row['credit']:
                    raise ValueError('Check historical chart '+name)
                ident = 'C'+str(1+sum(m['group']=='coast' for m in result)).zfill(2)
                group = 'coast'
            result.append(dict(**row, key=ident, group=group,
                               default=1924 if group=='coast' else (1996 if code=='QN8492' else 1951)))
    if refs or not set(PILOTS) <= codes or len({v['key'] for v in result}) != len(result):
        raise ValueError('County map coverage')
    return sorted(result, key=lambda v: (v['group']!='county', ORDER.index(places[v['code']]['borough']),
                                          v['code'] not in PILOTS, v['key']))


def make_images(root, rows):
    """Decode original sheets once. Keep reduced crops and locators outside Git."""
    root = private_root(root)
    groups = {}
    for r in rows:
        groups.setdefault(r['file'], []).append(r)
    media = {}
    meta = {'public_export': False, 'historical_approval': False, 'sheets': {}}
    for name, cases in groups.items():
        path = root / ('maps' if cases[0]['group']=='county' else 'early') / name
        if path.is_symlink() or not path.resolve().is_relative_to(root) or not path.is_file():
            raise ValueError('Missing source '+name)
        sha = digest(path.read_bytes())
        if any(r['sha256'] != sha for r in cases):
            raise ValueError('Map changed '+name)
        with Image.open(path) as source:
            if source.format not in ('JPEG','PNG') or source.width*source.height > 88_000_000:
                raise ValueError('Source format or size')
            im = source.convert('RGB')
            reduced = im.copy()
            reduced.thumbnail((510, 510), Image.Resampling.LANCZOS)
            preview = encode(reduced, 60)
            for r in cases:
                piece = im.crop(checked_box(r, im.size))
                piece.thumbnail((728,728), Image.Resampling.LANCZOS)
                detail = encode(piece, 78)
                media[r['key']] = [detail, preview]
                meta['sheets'][r['key']] = dict(sha256=sha, file=name, size=list(im.size), box=r['box'],
                                                detail=digest(detail.encode()), preview=digest(preview.encode()))
        print(name, len(media), flush=True)
    pin = REG/EDITION
    if pin.exists() and read(pin) != meta:
        raise ValueError('Unreviewed changes to map pixels')
    (root/EDITION).write_text(json.dumps(meta, indent=1)+'\n')
    (root/'media.json').write_text(wire(media))
    print('media',len(wire(media)))


def load_images(root, rows):
    pin = read(REG/EDITION)
    images = read(private_root(root)/'media.json')
    if (pin['public_export'] is not False or pin['historical_approval'] is not False
            or set(images) != set(pin['sheets']) or set(images) != {v['key'] for v in rows}):
        raise ValueError('Wrong private edition')
    for r in rows:
        detail, preview = images[r['key']]
        check = pin['sheets'][r['key']]
        if (check['file'] != r['file'] or check['sha256'] != r['sha256'] or check['box'] != r['box']
                or check['detail'] != digest(detail.encode()) or check['preview'] != digest(preview.encode())):
            raise ValueError('Check map and clipping '+r['key'])
        checked_box(r, check['size'])
        r.update(src=detail, preview=preview, dimensions=check['size'])


def assemble(blocks, survey, root, index, ledger, queue, compact=False):
    data = pinned_reader(blocks, 'block-views.json', 'html')
    places = {v['code']:v for v in data['index']}
    questions_data = questions(queue, places)
    lookup = descriptions(index, ledger)
    rows = studies(places)
    load_images(root, rows)
    archive = data['field']['archive']
    series = [lookup_year(r['date']) for r in archive]
    prior = pinned_reader(survey, 'early-views.json', 'html')
    old = {v['code']:v for v in prior['index']}
    for code in SITES:
        cur = places[code]
        ref = old[code]
        for k in ('left','top','size','z','bounds','vectors'):
            if cur[k] != ref[k]:
                raise ValueError('Changed window '+code)
        # Keep the default comparison and original pilot mosaics at full detail.
        if code not in PILOTS and code != 'QN8492':
            cur['frames']['1996'] = ref['frames']['1996']
    del prior, old
    deck = dict(cards=rows, ed=lookup, queue=questions_data, eras=series, boro=BORO, compact=compact,
                areas=[{k:p[k] for k in ('code','name','kind','borough')} for p in places.values()])
    if compact:
        retain = {r['code'] for r in rows} | set(SITES)
        data['index'] = [a for a in data['index'] if a['code'] in retain]
        for d, key in [(data,'reviews'),(data['early'],'cases'),(data['phase'],'cases')]:
            d[key] = {k:v for k,v in d[key].items() if k in retain}
        data['anomalies'] = [v for v in data['anomalies'] if v['code'] in retain]
        deck['archive'] = archive
        deck['landscape'] = data['field']['landscape']
        data['field'] = None
        data['block']['compact'] = True
        data['islands'] = []
    data['atlas'] = deck
    return data


def make_reader(data, engine, target):
    shell = (ROOT/'viewer/city-compare.html').read_text().replace('Building studies','City atlas')
    add = (ROOT/'viewer/city-sheets.html').read_text()
    css, markup = add.split('<!-- atlas -->')
    shell = shell.replace('</style></head><body>', css+'</style></head><body>'+markup+'\n')
    shell = shell.replace('/*MODEL*/',wire(data).replace('<',r'\u003c'))
    raw = shell.replace('/*BUNDLE*/', engine.read_text().replace('</script',r'<\/script')).encode()
    if len(raw) >= 64_000_000:
        raise ValueError('Check file budget '+str(len(raw)))
    private_root(target).write_bytes(raw)
    receipt = dict(html=digest(raw), compact=data['atlas']['compact'], map_pin=digest((REG/EDITION).read_bytes()),
                   index=INDEX_HASH, queue=QUEUE, cards=[r['key'] for r in data['atlas']['cards']],
                   areas=len(data['index']), period_counts=dict(Counter(str(y) for y in data['atlas']['eras'])))
    target.with_suffix('.json').write_text(wire(receipt))
    print(target.name, len(raw), receipt['areas'], receipt['html'], flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest='action',required=True)
    src = sub.add_parser('images')
    src.add_argument('root', type=Path)
    build = sub.add_parser('reader')
    for name in ('blocks','survey','root','index','ledger','queue','engine','target'):
        build.add_argument(name,type=Path)
    build.add_argument('--compact', action='store_true')
    args = cli.parse_args()
    if args.action == 'images':
        areas = {v['code']:v for v in read(REG/'frame-sources.json')['windows']}
        make_images(args.root, studies(areas))
    else:
        make_reader(assemble(args.blocks,args.survey,args.root,args.index,args.ledger,args.queue,args.compact),
                    args.engine,args.target)
