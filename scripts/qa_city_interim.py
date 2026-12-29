"""Verify the private neighborhood book against its staged images and review ledger offline."""
import argparse
from base64 import b64decode
import csv
from io import BytesIO, StringIO
import json
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageStat

from city_frames import read, digest
from city_review_index import entries
from city_sample import BASE

# Native 8-bit RGB channel units. JPEG quality 85 need not preserve WebP bytes.
MAX_MAE = 8.0
TERMS = {'https://www.nyc.gov/home/terms-of-use.page',
         'https://creativecommons.org/licenses/by/4.0/'}


def clean(text):
    return ' '.join(text.split())


def check(stage, ledger, book):
    raw = ledger.read_bytes()
    rows = list(csv.DictReader(StringIO(raw.decode('utf-8-sig'), newline='')))
    index = {r['id']: r for r in rows}
    # entries also pins manifest.json and verifies each payload digest.
    expected = {r['id']: r for r in entries(stage)}
    if len(rows) != 1890 or len(index) != len(rows) or index.keys() != expected.keys():
        raise ValueError('Incomplete or duplicated ledger ids')
    for key, rec in expected.items():
        if index[key] != {k: '' if v is None else str(v) for k, v in rec.items()}:
            raise ValueError('Ledger mismatch ' + key)

    manifest = read(stage / 'manifest.json')
    data = read(stage / 'payload.json')
    places = sorted((r for r in manifest['windows'] if r['kind'] == 'sample'),
                    key=lambda r: (r['borough'], r['name']))
    errors, blanks = {}, []
    links_checked = 0
    pdf = book.read_bytes()
    with pymupdf.open(stream=pdf, filetype='pdf') as doc:
        if len(doc) != 262 or len(places) != len(doc):
            raise ValueError('Unexpected number of neighborhoods')
        for page, rec in zip(doc, places, strict=True):
            code = rec['code']
            text = clean(page.get_text())
            note = clean(page.get_text(clip=(20, 550, 400, 638)))
            if (rec['borough'].upper() + ' / ' + code not in text
                    or clean(rec['name']) not in text or 'PRIVATE STUDY / R1 OPEN' not in text):
                raise ValueError('Page identity ' + code)
            images = page.get_image_info(xrefs=True)
            links = page.get_links()
            if len(links) != 6 or not TERMS.issubset({l.get('uri') for l in links}):
                raise ValueError('Source or terms links ' + code)
            used = 0
            for i, year in enumerate(('2001', '2006', '2008', '2024')):
                key = code + '/' + year
                if year != '2024' and note != clean(index[key]['reading']):
                    raise ValueError('Page reading ' + key)
                x, y = 22 + 192 * (i % 2), 128 + 207 * (i // 2)
                box = (x, y, x + 184, y + 184)
                service = manifest['services'][year]
                url = f"{BASE}{service}/MapServer/tile/16/{rec['top']//256}/{rec['left']//256}"
                targets = [l.get('uri') for l in links if tuple(l['from']) == box]
                if targets != [url] or not manifest['aerial'].get(url, {}).get('sha256'):
                    raise ValueError('Panel link ' + key)
                links_checked += 1
                frame = rec['frames'][year]
                label = index[key]['aerial']
                if frame['white'] >= .999:
                    label += ' / BLANK'
                elif frame['white'] >= .04:
                    label += ' / WHITE AREAS'
                elif frame['coverage'] < 1:
                    label += ' / CHECK GAPS'
                if clean(page.get_text(clip=(x, y - 18, x + 184, y - 2))) != label:
                    raise ValueError('Panel label ' + key)
                matches = [im for im in images if tuple(im['bbox']) == box]
                if frame['white'] >= .999 or not frame['coverage']:
                    if matches or clean(page.get_text(clip=box)) != 'No usable image':
                        raise ValueError('Missing-data placeholder ' + key)
                    blanks.append(key)
                    continue
                if len(matches) != 1 or matches[0]['transform'] != (184, 0, 0, 184, x, y):
                    raise ValueError('Panel placement ' + key)
                src = data[code]['frames'][year]['src']
                original = Image.open(BytesIO(b64decode(src, validate=True))).convert('RGB')
                embedded = doc.extract_image(matches[0]['xref'])
                actual = Image.open(BytesIO(embedded['image'])).convert('RGB')
                if original.size != (256, 256) or actual.size != original.size:
                    raise ValueError('Panel dimensions ' + key)
                diff = ImageChops.difference(actual, original)
                errors[key] = sum(ImageStat.Stat(diff).mean) / 3
                if errors[key] > MAX_MAE:
                    raise ValueError(f'RGB mismatch {key} MAE {errors[key]:.3f}')
                used += 1
            if used != len(images):
                raise ValueError('Extra image ' + code)
    if blanks != ['MN1191/2001']:
        raise ValueError('Unexpected blank list')
    worst = max(errors, key=errors.get)
    return dict(pages=len(places), ledger_rows=len(rows), page_reading_checks=3*len(places),
                source_links=links_checked, terms_links=2*len(places), images=len(errors),
                blank_panels=blanks, rgb_mae_limit=MAX_MAE, worst_panel=worst,
                max_rgb_mae=round(errors[worst], 6),
                mean_rgb_mae=round(sum(errors.values()) / len(errors), 6),
                pdf_sha256=digest(pdf), csv_sha256=digest(raw),
                manifest_sha256=digest((stage / 'manifest.json').read_bytes()),
                historical_approval=False, public_export=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('stage', 'ledger', 'book'):
        parser.add_argument(arg, type=Path)
    print(json.dumps(check(**vars(parser.parse_args())), indent=2))
