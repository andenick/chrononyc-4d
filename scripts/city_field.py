"""Build a private map and archive reader from the two verified offline readers."""
from pathlib import Path
from io import BytesIO
import argparse
import json
from base64 import b64decode
from PIL import Image, ImageOps
from city_model import wire, encode
from city_frames import REG, ROOT, YEARS, digest, read, private_root

MODELS = {'north', 'south', 'east', 'central'}
HOLD = {'hist-h28','hist-m43','hist-m181','2_122','4_7','8_78'}
BORO = {'Bronx':'BX','Brooklyn':'BK','Queens':'QN','Staten Island':'SI','Manhattan':'MN'}
MARKER = '<script id="payload" type="application/json">'
HARBOR = {
    'SI9591-1':'The upright northern symbol labeled Hoffmann Island has short west marks. Compare the two projections visible on the 1924 aerial.',
    'SI9591-2':'The more oblique southern symbol reads Dix Island. Its western arm and orientation are consistent with the later Swinburne window.',
    'MN0191':'Compare the round mark at the northwest end of Governors Island with the square to its east. The map generalizes the angular fort walls.',
    'BK1091':'The diagonal crosses marsh hatching. The 1924 aerial shows dark ground beside the diagonal and the model supplies no historical grade.',
    'SI0191':'A drainage line cuts through Snug Harbor. The 2006 pool cannot be identified with the mapped pool farther south.',
    'SI0291':'Fresh Kills turns north among marsh branches. Compare the 1924 bend and the crossing visible in 1996. Tide matters for bank positions.'
}


def check(raw, expected):
    if digest(raw) != expected:
        raise ValueError('Review source digest before reuse')
    return raw


def pinned_reader(path, name, key):
    raw = check(path.read_bytes(), read(REG / name)[key])
    return json.loads(raw.decode().split(MARKER,1)[1].split('</script>',1)[0])


def preview(raw, size):
    with Image.open(BytesIO(raw)) as source:
        im = ImageOps.exif_transpose(source)
        im.thumbnail((size, size), Image.Resampling.LANCZOS)
        return encode(im, 73)


def additional(root, areas, seen):
    items = []
    for name, folder in [('areas-early','historic'), ('areas-postwar','modern')]:
        for r in read(REG/(name+'.json')):
            if (r['public_export'] is not False or r.get('export_allowed_public_tiles',False) is not False
                    or type(r.get('preview_ok'))!=bool or r['preview_ok'] != (r['id'] not in HOLD)
                    or not r['url'].startswith('https://commons.wikimedia.org/wiki/File:')
                    or not r.get('license_url','https://').startswith('https://')
                    or Path(r['file']).name!=r['file'] or 'src' in r or not r['rights']):
                raise ValueError('Check reference '+r['id'])
            if r.get('status')=='duplicate':
                if r['sha256'] not in seen:
                    raise ValueError('Duplicate no longer matches')
                continue
            if r['sha256'] in seen:
                raise ValueError('Repeated preview')
            seen.add(r['sha256'])
            if r['preview_ok']:
                raw = check((root/folder/r['file']).read_bytes(), r['sha256'])
                r['src'] = preview(raw, 560)
            r['group'] = 'supplement'
            r['borough'] = BORO[areas[r['code']]['borough']] if r['code'] else 'NYC'
            r['id'] = 'local-' + r['id']
            items.append(r)
    info = read(REG/'harbor-1898.json')
    if info['public_export'] is not False or info['approved_geometry'] is not False:
        raise ValueError('Invalid map permissions')
    for code, note in HARBOR.items():
        h = info['controls'][code]['map_detail_sha256']
        raw = check((root/'early'/(code+'.png')).read_bytes(), h)
        items.append(dict(id='sheet-'+code, code=code, group='survey', borough=BORO[areas[code]['borough']],
                          title='Staten Island quadrangle · '+areas[code]['name'], date='December 1898 edition',
                          author=info['author'], rights=info['rights'], url=info['url'], sha256=h,
                          source_sha256=info['sha256'], observation=note, src=preview(raw,680),
                          limit='Surveyed 1888–89 and 1897. This 1:62,500 map detail extends beyond the study window. Symbols do not establish individual building geometry.'))
    if len(items)!=34 or len([x for x in items if 'src' in x])!=29:
        raise ValueError('Review new preview decisions')
    return items


def observations(areas, complete=True):
    wanted = {r for r in areas if areas[r]['kind']=='sample'}
    notes = {}
    for lane in sorted(MODELS):
        path = REG / f'scenes-{lane}.txt'
        if not path.exists() and not complete:
            continue
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            key, *fields = line.split('|')
            if (key in notes or key not in wanted or len(fields)!=7 or
                    any(len(v.strip())<25 or len(v)>260 for v in fields)):
                raise ValueError('Check visual readings '+key)
            notes[key] = dict(zip(map(str,YEARS), fields, strict=True))
    if complete and set(notes)!=wanted:
        raise ValueError('Unreviewed scenes remain')
    return notes


def corrected_counts(ledger):
    # Measured against pinned DOITT IDs 1256116, 1256117 and 1249848.
    original = [(47,47),(91,89),(102,100),(102,100),(103,101),(101,101),(86,86)]
    for year, pair in zip(YEARS, original, strict=True):
        entry = ledger[f'MN0902/{year}']
        if (entry['outlines'],entry['volumes'])!=pair:
            raise ValueError('Recheck campus source rows')
        if 1930 < year < 2015:
            entry['outlines'] -= 3
            entry['volumes'] -= 3
            entry['followup'] = 'Three modern shapes withheld. Check campus records for predecessor structures.'
    return ledger


def archive(atlas, root, areas):
    items = atlas['items']
    if len(items)!=263 or sum('src' in v for v in items)!=251:
        raise ValueError('Original archive changed')
    for item in items:
        if 'src' in item:
            item['src'] = preview(b64decode(item['src'].split(',')[1],validate=True), 238)
    add = additional(root,areas,{v['sha256'] for v in items})
    shapes = [dict(code=x['code'],path=x['path'],pos=x['pos']) for x in atlas['areas']]
    if len(shapes)!=262 or any(areas[x['code']]['kind']!='sample' for x in shapes):
        raise ValueError('Map inventory mismatch')
    return dict(archive=add+items, shapes=shapes, w=atlas['w'], h=atlas['h'], landscape=atlas['landscape'])


def build(atlas, reader, root, bundle, out, draft=False, cache=None):
    out = private_root(out)
    old = pinned_reader(reader,'model-sweep.json','html')
    areas = {row['code']:row for row in old['index']}
    if draft and cache and cache.exists():
        extra = read(cache)
    else:
        extra = archive(pinned_reader(atlas,'qa-full.json','html_sha256'),root,areas)
        if draft and cache:
            private_root(cache).write_text(wire(extra))
    notes = observations(areas,not draft)
    old['reviews'].update(notes)
    old['field'] = extra
    old['field']['draft'] = draft
    shell = (ROOT/'viewer/city-compare.html').read_text()
    script = bundle.read_text().replace('</script','<\\/script')
    final = shell.replace('/*MODEL*/',wire(old).replace('<',r'\u003c')).replace('/*BUNDLE*/',script)
    if len(final.encode()) >= 63_900_000:
        raise ValueError('Split oversized reader '+str(len(final.encode())))
    out.write_text(final)
    print(len(extra['archive']), 'references',len(notes),'areas',out.stat().st_size,digest(out.read_bytes()))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ('atlas','reader','root','bundle','out'):
        ap.add_argument(key,type=Path)
    ap.add_argument('--draft',action='store_true')
    ap.add_argument('--cache',type=Path)
    build(**vars(ap.parse_args()))
