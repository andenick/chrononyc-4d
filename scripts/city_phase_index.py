"""Export private Citywide-review.csv from the frozen Phases reader.

Run python scripts/city_phase_index.py /private/ChronoNYC-Phases.html /private/Citywide-review.csv
Place the reader and CSV together. Append a fragment to the reader URL to reopen a view.
"""
import argparse
from base64 import b64decode
from collections import Counter
import csv
import gzip
import json
from pathlib import Path

from city_field import MARKER, check
from city_frames import BASE, REG, YEARS, digest, private_root, read
from city_phase_sources import AREAS, DATES, TERMS
from city_phases import comparisons

CREDITS = {1951: 'NYC OTI · NYS DOS', 1996: 'NYC OTI · NYC', 2001: 'NYP DOS',
           2006: 'New York State Orthoimagery Program', 2008: 'New York State Orthoimagery Program'}
CC_BY = 'https://creativecommons.org/licenses/by/4.0/'
EXPECTED = Counter(full=1978, missing=9, white=1, partial=14)


def coverage(frame):
    if not frame['coverage']:
        return 'missing'
    if frame['white'] >= .999:
        return 'white'
    return 'partial' if frame['coverage'] < 1 else 'full'


def sources(data, row, y):
    layer = data['phase']['layers'].get(y)
    base = BASE + data['services'][y] + '/MapServer'
    if layer:
        if layer['url'] != base or layer['public_export'] is not False:
            raise ValueError('Unexpected source ' + y)
        tiles = row['frames'][y]['tiles']
        credit, terms = layer['credit'], layer['terms']
    else:
        def span(start):
            return range(start // 256, (start + row['size'] + 255) // 256)
        tiles = [f"{base}/tile/{row['z']}/{j}/{i}"
                 for i in span(row['left']) for j in span(row['top'])]
        credit = CREDITS.get(int(y), 'NYC OTI')
        terms = TERMS if int(y) in (2001, 2006, 2008) else CC_BY
    if not tiles or any(not t.startswith(base + '/tile/') for t in tiles):
        raise ValueError('Unexpected tile source ' + y)
    return dict(aerial_service=base, credit=credit, terms=terms,
                catalog=layer['item'] if layer else '', flight_note=layer['when'] if layer else '',
                current_source=row['url'], retired_source=row['retired_url'],
                tile_sources=' '.join(tiles), current_sha256=row['sha256'],
                retired_sha256=row['retired_sha256'])


def entries(data):
    areas = set(AREAS)
    codes = {r['code'] for r in data['index']}
    if (data['field']['draft'] is not False or len(codes) != 270 or len(areas) != 16
            or not areas <= codes or set(data['phase']['cases']) != areas
            or set(data['reviews']) != codes):
        raise ValueError('Incomplete or draft reader')
    for r in data['index']:
        code = r['code']
        dates = sorted(YEARS + (DATES if code in areas else []))
        notes = data['reviews'][code]
        cases = data['phase']['cases'].get(code, {})
        if (set(map(str, dates)) != set(r['frames']) or set(notes) != set(r['frames'])
                or (code in areas and set(cases) != set(notes))):
            raise ValueError('Incomplete dates for ' + code)
        vectors = json.loads(gzip.decompress(b64decode(r['vectors'], validate=True)))
        for year in dates:
            y = str(year)
            key = code + '/' + y
            f = r['frames'][y]
            c = comparisons(code, vectors, year)
            if not notes[y].strip() or (code in areas and c != cases[y]):
                raise ValueError('Check counts, holds or observation for ' + key)
            yield dict(id=key, place=r['name'], borough=r['borough'], kind=r['kind'],
                       aerial='2001–02' if year == 2001 else y, result='open',
                       coverage=coverage(f), reading=notes[y], caution=c['note'],
                       outlines=c['outlines'], volumes=c['volumes'],
                       photo=f'#{key}/photo/dated', plan=f'#{key}/plan/dated',
                       orbit=f'#{key}/orbit/dated', before_review=f'#{key}/orbit/raw',
                       original_outlines=c['original_outlines'], original_volumes=c['original_volumes'],
                       hidden_doitt=' '.join(c['hide']), flat_doitt=' '.join(c['flat']),
                       deck_projection=c['deck'], opacity=f['coverage'], near_white=f['white'],
                       nta=r['nta'], inside_modern_nta=r['share'], public_export=False,
                       **sources(data, r, y))


def export(html, out, pin):
    out = private_root(out)
    if out.suffix.lower() != '.csv' or out == html.resolve():
        raise ValueError('Use a separate private CSV path')
    raw = check(html.read_bytes(), pin)
    data = json.loads(raw.split(MARKER.encode(), 1)[1].split(b'</script>', 1)[0])
    rows = list(entries(data))
    counts = Counter(r['coverage'] for r in rows)
    if len(rows) != 2002 or len({r['id'] for r in rows}) != 2002 or counts != EXPECTED:
        raise ValueError(f'Unexpected inventory {len(rows)} {counts}')
    with out.open('w', encoding='utf-8-sig', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'open', dict(counts), digest(out.read_bytes()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('html', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--survey', action='store_true')
    args = cli.parse_args()
    prefix = 'early' if args.survey else 'phase'
    report = read(REG / (prefix + '-views.json'))
    if (report['passed'] is not True or report['draft'] is not False or report['errors']
            or report['sources'] != digest((REG / (prefix + '-sources.json')).read_bytes())):
        raise ValueError('Require completed reader QA for the current sources')
    export(args.html, args.out, report['html'])


if __name__ == '__main__':
    main()
