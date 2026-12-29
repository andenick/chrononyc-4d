"""Reproduce Block-review.csv and optionally recover private reduced previews."""
import argparse
from base64 import b64decode
from collections import Counter
import csv
import gzip
import json
from pathlib import Path

from city_block_lines import bright_lines
from city_block_archive import sources as archive
from city_block_sources import DATES, SITES
from city_blocks import audit, load_frames, notes, select_year
from city_field import pinned_reader
from city_frames import REG, digest, private_root, read
from city_model import wire
from city_phase_index import coverage, sources
from city_phases import comparisons


def validate(data, reports):
    block = data['block']
    codes = [r['code'] for r in data['index']]
    shots = reports['views']['captures']
    extra = {code+'/'+a['year']: a for code, series in reports['outliers']['captures'].items()
             for a in series}
    if set(extra) != {k+'/'+y for k in ('BX0902', 'QN1303', 'BK1702') for y in ('1924', '1951')}:
        raise ValueError('Unexpected supplemental views')
    sweep = reports['sweep']['views']
    if (block['draft'] is not False or block['compact'] is not False
            or len(codes) != 270 or len(set(codes)) != 270 or set(codes) != set(sweep)
            or set(shots) != set(SITES) or not set(SITES) <= set(codes)
            or block['notes'] != notes(False)):
        raise ValueError('Wrong reader or review coverage')
    pin = read(REG / 'block-sources.json')
    counts_by_key = {a['code']+'/'+str(a['year']): a for a in read(REG / 'frame-qa.json')['anomalies']}
    counts_by_key.update(pin['frames'])
    if block['catalog'] != pin['catalog'] or pin['public_export'] is not False:
        raise ValueError('Service citations or rights changed')
    for r in data['index']:
        code = r['code']
        rows = json.loads(gzip.decompress(b64decode(r['vectors'], validate=True)))
        counts = {}
        for i, year in enumerate(DATES):
            y = str(year)
            key = f'{code}/{y}'
            f = r['frames'][y]
            c = comparisons(code, rows, year)
            stat = counts[y] = audit(rows, year, c)
            focus = str(block['focus'][code])
            group = stat['years'].get(focus, 0)
            lifted = stat['raised'].get(focus, 0)
            n1920 = stat['years'].get('1920', 0)
            seen = sweep[code][y]
            if (c != data['phase']['cases'][code][y] or seen['outlines'] != c['outlines']
                    or (year == 1924 and seen['volumes'] != c['volumes'])
                    or (seen['focus'], seen['group'], seen['reported1920']) != (focus, group, n1920)):
                raise ValueError('Browser mismatch ' + key)
            level = coverage(f)
            if level == 'missing':
                level = 'tiles unavailable' if f.get('missing_http') else 'transparent'
                if level not in seen['flags']:
                    raise ValueError('Check coverage ' + key)
            refs = sources(data, r, y)
            layer = block['catalog'][y]
            if layer['url'] != refs['aerial_service'] + '?f=pjson':
                raise ValueError('Service mismatch ' + key)
            refs['catalog'] = layer['item']
            refs['metadata_sha256'] = layer['sha256']
            omit = f'#{key}/orbit/dated/omit/{focus}'
            note = strip = ''
            if code in SITES:
                view = shots[code][i]
                tiles = pin['frames'][key]['tiles']
                note = block['notes'][code][y]
                strip = view['sha256']
                if (view['year'] != y or view['note'] != note or view['replay'] != omit
                        or view['plans'] != c['outlines'] or view['volumes'] != c['volumes']
                        or (view['group'], view['lifted']) != (group, lifted)
                        or f['tiles'] != tiles or not set(tiles) <= set(view['links'])):
                    raise ValueError('Capture mismatch ' + key)
                refs['tile_sources'] = ' '.join(tiles)
            supplemental = ''
            if key in extra:
                shot = extra[key]
                if (shot['replay'] != omit or shot['plans'] != c['outlines']
                        or shot['group'] != group or shot['volumes'] != c['volumes']
                        or not set(refs['tile_sources'].split()) <= set(shot['links'])):
                    raise ValueError('Check outlier ' + key)
                supplemental = shot['sha256']
            columns, lines = bright_lines(f)
            if (columns or lines) and not seen['flags']:
                raise ValueError('Missing image warning ' + key)
            if key == 'BX0902/1924' and columns != '25..29':
                raise ValueError('Check Soundview band')
            source_counts = counts_by_key.get(key, {})
            yield dict(id=key, place=r['name'], borough=r['borough'], kind=r['kind'],
                       aerial=y, result='open', coverage=level, browser_flag=seen['flags'],
                       source_white_columns=source_counts.get('white_columns', ''),
                       source_white_rows=source_counts.get('white_rows', ''),
                       bright_columns=columns, bright_rows=lines, supplemental_sha256=supplemental,
                       closer_look=note, strip_sha256=strip, earlier_reading=data['reviews'][code][y],
                       caution=c['note'], outlines=c['outlines'], volumes=c['volumes'],
                       reported_year=focus, group_outlines=group, group_volumes=lifted,
                       remaining_outlines=c['outlines']-group, remaining_volumes=c['volumes']-lifted,
                       reported_1920=n1920, aerial_view=f'#{key}/photo/dated',
                       plan=f'#{key}/plan/dated', orbit=f'#{key}/orbit/dated', omit=omit,
                       only=f'#{key}/orbit/dated/only/{focus}', nta=r['nta'],
                       inside_modern_nta=r['share'], opacity=f['coverage'], near_white=f['white'],
                       public_export=False, **refs)
        if select_year(code, counts) != block['focus'][code]:
            raise ValueError('Unexpected year selection ' + code)


def recover(data, folder):
    """Recover reduced images from the checked reader. Keep the originals separate."""
    root = private_root(folder)
    blocks = {r['code']+'/'+y: f['src'] for r in data['index'] if r['code'] in SITES
              for y, f in r['frames'].items() if f.get('src')}
    refs = {r['file']: r['src'] for r in data['block']['archive']}
    root.mkdir(parents=True, exist_ok=False)
    (root / 'blocks.json').write_text(wire(blocks))
    (root / 'references.json').write_text(wire(refs))
    load_frames(root)
    if json.loads(wire(archive(root))) != data['block']['archive']:
        raise ValueError('Archive mismatch')


def export(html, out, restore=None):
    out = private_root(out)
    if out.suffix.lower() != '.csv' or out == html.resolve():
        raise ValueError('Use a private CSV path')
    reports = {k: read(REG / ('block-' + k + '.json')) for k in ('views', 'sweep', 'ui', 'outliers')}
    data = pinned_reader(html, 'block-views.json', 'html')
    for r in reports.values():
        if (r['passed'] is not True or r['errors'] or r.get('draft', False) is not False
                or r['html'] != reports['views']['html']):
            raise ValueError('Require passing checks for the same release')
    rows = list(validate(data, reports))
    inventory = Counter(r['coverage'] for r in rows)
    if (len(rows) != 1080 or sum(bool(r['strip_sha256']) for r in rows) != 80
            or inventory != {'full': 1067, 'partial': 4, 'transparent': 6, 'tiles unavailable': 3}):
        raise ValueError('Check evidence totals ' + str(inventory))
    if restore:
        recover(data, restore)
    with out.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'open', digest(out.read_bytes()))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('html', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--recover', type=Path)
    args = cli.parse_args()
    export(args.html, args.out, args.recover)
