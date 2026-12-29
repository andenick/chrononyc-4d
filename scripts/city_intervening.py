"""Verify private early-2000s sampling receipts. Only --fetch reads the network."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
import re
import time

from PIL import Image
import requests

if __package__:
    from .city_sample import BASE, digest, inspect_tile, private_root
else:
    from city_sample import BASE, digest, inspect_tile, private_root

SOURCE = Path(__file__).resolve().parents[1] / "research/citywide"
TERMS = 'https://www.nyc.gov/home/terms-of-use.page'
REST = 'https://www.arcgis.com/sharing/rest/'
QUERY = 'orgid:yG5s3afENB5iO9fj AND (title:Orthos OR title:Orthoimagery OR title:Orthophoto)'
SEARCH = requests.Request('GET', REST+'search', params=dict(f='json', q=QUERY, num=100)).prepare().url
BROAD = ('orgid:yG5s3afENB5iO9fj AND (aerial OR orthophoto OR orthos OR orthoimagery OR photomosaic) '
         'AND (type:"Map Service" OR type:"Image Service")')
FULL = requests.Request('GET', REST+'search', params=dict(f='json', q=BROAD, num=100)).prepare().url
LAYERS = {
    2001: ('NYC_Orthos_2001_2', 'e901064d06b747838ee082520dcae2ff'),
    2004: ('NYC_Ortho_2004', '4de7fd9b3a1d47179407350de8265279'),
    2006: ('NYC_Orthos_2006', '4469a5bba7fb42458f4b9c8064062965'),
    2008: ('NYC_Orthos_2008', '4a5eb2107c7c479f83ba56e427b75781'),
}


def targets():
    areas = json.loads((SOURCE/'local.json').read_text(encoding='utf8'))
    for a in areas:
        gaps = {k: r['opaque'] for k, r in a['years'].items() if r['opaque'] < 1}
        if gaps or a['code'] in ('MN1203', 'BX0201'):
            yield a, gaps, 0
            if a['code'] in ('SI9591', 'QN1491'):
                yield a, gaps, 1


def inspect(root, pins=None, fetch=False):
    root = private_root(root)
    if fetch:
        root.mkdir(parents=True, exist_ok=True)

    def read(name, url):
        path = root / name
        new = not path.exists()
        if fetch and new and pins:
            time.sleep(.2)
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            data = response.content
        else:
            data = path.read_bytes()
        receipt = dict(file=name, url=url, sha256=digest(data), bytes=len(data))
        if pins is not None and receipt != pins[name]:
            raise ValueError(f'{name} changed. Review provider metadata before reuse.')
        if new:
            with path.open('xb') as stream:
                stream.write(data)
        return data, receipt

    directory, d = read('list.json', BASE.rstrip('/')+'?f=pjson')
    search, s = read('search.json', SEARCH)
    broad, b = read('fullsearch.json', FULL)
    extra = json.loads(broad)
    if len(extra['results']) != extra['total']:
        raise ValueError('Incomplete service search')
    _, t = read('terms.html', TERMS)
    services = json.loads(directory)['services']
    results = json.loads(search)
    if len(results['results']) != results['total']:
        raise ValueError('Incomplete ArcGIS results')
    titles = [a['name'] for a in services] + [a['title'] for a in results['results']]
    titles += [a['title'] for a in extra['results']]
    competing = [v for v in titles if re.search(r'19(?:[678]\d|9[0-5])', v)]
    metadata = dict(directory=d, search=s, terms=t, service_query=b,
                    service_hits=[r['title'] for r in extra['results']], directory_services=len(services),
                    search_items=len(results['results']), titles_1960_1995=competing)
    layers, tiles = [], []
    for year, (name, identifier) in LAYERS.items():
        base = BASE + name + '/MapServer'
        item, i = read(f'item{year}.json', REST+'content/items/'+identifier+'?f=pjson')
        service, m = read(f'service{year}.json', base+'?f=pjson')
        a, server = json.loads(item), json.loads(service)
        if not any(r['serviceItemId'] == identifier and r['url'] == base for r in services):
            raise ValueError(f'{year} directory mismatch')
        if not any(r['id'] == identifier and r.get('url') == base for r in results['results']):
            raise ValueError(f'{year} service missing from search')
        info = server['tileInfo']
        if (server['serviceItemId'] != identifier or a['id'] != identifier or a['url'] != base
                or a['owner'] != 'maps.nyc.data' or a['access'] != 'public'
                or server['fullExtent']['spatialReference']['latestWkid'] != 3857
                or (info['rows'], info['cols']) != (256, 256)
                or not any(e['level'] == 16 for e in info['lods'])):
            raise ValueError(f'{year} metadata mismatch')
        sampled = year != 2004
        layers.append(dict(item=i, service=m, title=a['title'], owner=a['owner'],
                           access=a['access'], credit=a['accessInformation'],
                           capture_html=a['description'], terms_html=a['licenseInfo'],
                           extent_4326_item=a['extent'], extent_3857_service=server['fullExtent'],
                           tile_export=server['exportTilesAllowed'], sample_status=(
                               'private_review_only' if sampled else 'metadata_only_missing_terms'),
                           public_export=False))
        if not sampled:
            continue
        if TERMS not in (a['licenseInfo'] or ''):
            raise ValueError(f'{year} missing NYC terms')
        for area, gaps, dx in targets():
            x, y = area['x']+dx, area['y']
            body, receipt = read(f'{year}-{x}-{y}.tile', f'{base}/tile/16/{y}/{x}')
            quality = inspect_tile(body)
            with Image.open(io.BytesIO(body)) as image:
                alpha = image.convert('RGBA').getchannel('A')
                zeros = alpha.histogram()[0]
                gray = image.convert('L')
                white_rows = [r for r in range(256)
                              if gray.crop((0, r, 256, r+1)).getextrema() == (255, 255)]
                tiles.append(dict(**receipt, item_id=identifier, title=a['title'],
                                  code=area['code'], offset_east=dx, center_gaps=gaps,
                                  format=image.format, transparent_pixels=zeros,
                                  quality=quality['quality'], clip=quality['clip'],
                                  white_row_count=len(white_rows), public_export=False))
    return dict(metadata=metadata, layers=layers, tiles=tiles)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('cache', type=Path)
    cmd.add_argument('--fetch', action='store_true', help='restore missing files in private cache')
    args = cmd.parse_args()
    record = json.loads((SOURCE/'intervening.json').read_text(encoding='utf8'))
    if record.get('public_export') is not False or record.get('registration_accepted') is not False:
        raise ValueError('Unexpected release state')
    expected = record['receipts']
    files = [expected['metadata'][k] for k in ('directory', 'search', 'service_query', 'terms')]
    files += [layer[k] for layer in expected['layers'] for k in ('item', 'service')]
    files += expected['tiles']
    pins = {r['file']: {k: r[k] for k in ('file', 'url', 'sha256', 'bytes')} for r in files}
    result = inspect(args.cache, pins, args.fetch)
    if result != expected or len(pins) != 51:
        raise ValueError('Intervening records or sample inventory changed')
    print('12 metadata files, 39 tiles', dict(Counter(r['quality'] for r in result['tiles'])))


if __name__ == '__main__':
    main()
