"""Make a private mobile guide from verified in-app map, aerial and WebGL captures."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re

import pymupdf
from PIL import Image
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

import city_books as layout
from city_books import INK, MUTED, RED, link, text
from city_block_book import BY, TERMS, PAPER, PALE, HINT
from city_block_sources import SITES, catalog_urls, detail, url
from city_frames import REG, digest, private_root, read
from city_sheets import studies

W, H = 420, 1080
SCOPE = {'local': 'Local comparison', 'context': 'Wider context', 'index': 'Index only'}
ATTRIBUTION = {1924: 'NYC OTI', 1951: 'NYC OTI and NYS DOS', 1996: 'NYC and NYC OTI'}
PDF = 'Maps-and-aerials.pdf'


def load(shots, draft):
    report = read(shots / 'report.json')
    if (report['passed'] is not True or report['errors'] != []
            or not re.fullmatch('[0-9a-f]{64}', report['html'])):
        raise ValueError('Use a passing capture report')
    if not draft and (report.get('draft') or report != read(REG / 'sheets-views.json')):
        raise ValueError('Review changed browser captures first')
    frames = read(REG / 'frame-sources.json')
    if frames['public_export'] is not False or frames['historical_approval'] is not False:
        raise ValueError('Check the private edition')
    places = {r['code']: r for r in frames['windows']}
    expected = studies(places)
    images = read(REG / 'sheets-images.json')
    if images['public_export'] is not False or images['historical_approval'] is not False:
        raise ValueError('Check private map sources')
    cards = {r['key']: r for r in report['cards']}
    if len(cards) != len(report['cards']) or set(cards) != {r['key'] for r in expected}:
        raise ValueError('Missing, extra or duplicated map captures')
    records = []
    for row in expected:
        key, code = row['key'], row['code']
        card, place, date = cards[key], places[code], row['default']
        pin = images['sheets'][key]
        if any(pin[k] != row[k] for k in ('file', 'sha256', 'box')):
            raise ValueError('Unexpected original or crop ' + key)
        if (any(card.get(k) != v for k, v in row.items()) or date != card['date']
                or type(card['volumes']) is not int or card['volumes'] < 0):
            raise ValueError('Wrong map, date or caption for ' + key)
        grid = detail(place, date) if code in SITES else place
        x, y = ((grid[k] + grid['size']//2)//256 for k in ('left', 'top'))
        if card['tile'] and card['tile'] != url(date, grid['z'], x, y):
            raise ValueError('Unexpected aerial tile for ' + key)
        raw = (shots / (key + '.jpg')).read_bytes()
        if digest(raw) != card['capture']:
            raise ValueError('Changed browser capture ' + key)
        with Image.open(BytesIO(raw)) as im:
            if im.format != 'JPEG' or im.size != (960, 320):
                raise ValueError('Unexpected capture format ' + key)
            im.verify()
        records.append(dict(card, date=date, place=place, item=catalog_urls(date)[1],
                            replay=f'#pair/{key}/{date}/orbit',
                            strip=ImageReader(BytesIO(raw))))
    for r in records:
        r['other'] = next((dict(key=q['key'], year=q['year']) for q in records
                           if q['code'] == r['code'] and q['group'] != r['group']), None)
    return records, report


def bar(x, y, w, h, color):
    layout.c.setFillColor(HexColor(color))
    layout.c.rect(x, H-y-h, w, h, stroke=0, fill=1)


def jump(key, x, y, w, h):
    layout.c.linkRect('', key, (x, H-y-h, x+w, H-y), relative=0, thickness=0)


def panel(card, col, x, y, side):
    """Retain the JPEG byte for byte and clip to one browser panel."""
    c = layout.c
    c.saveState()
    frame = c.beginPath()
    frame.rect(x, H-y-side, side, side)
    c.clipPath(frame, stroke=0)
    c.drawImage(card['strip'], x-col*side, H-y-side, 3*side, side)
    c.restoreState()


def start(key, title, draft, index=None):
    c = layout.c
    c.bookmarkPage(key, fit='FitH', top=H)
    c.addOutlineEntry(title, key)
    bar(0, 0, W, H, PAPER)
    bar(0, 0, W, 42, INK)
    if index is not None:
        text('‹  INDEX', 12, 12, 'bold', PAPER, 18, 72)
        jump('index'+str(index), 0, 0, 90, 42)
    name = 'CHRONONYC  4D    /    PRIVATE ' + ('DRAFT' if draft else 'STUDY')
    text(name, 13, 11, 'bold', PALE, 100 if index is not None else 18, 252)
    text(f'{c.getPageNumber():02}', 12, 12, 'bold', PAPER, 375, 32)


def sections(records):
    # Keep the charts together and balance the final two county lists.
    for group in ('county', 'coast'):
        rows = [r for r in records if r['group'] == group]
        while rows:
            size = (len(rows) + 13)//14
            n = len(rows)//size
            yield rows[:n]
            rows = rows[n:]


def contents(batch, n, tabs, offset, draft):
    count = len(tabs)
    start('index'+str(n), 'Index ' + str(n+1) + ' · ' + tabs[n], draft)
    text('Maps and aerials', 52, 30, 'title', INK, 18, 288)
    text(f'INDEX   {n+1} / {count}', 68, 11, 'bold', RED, 315, 91)
    first = batch[0]
    label = '1950 CENSUS' if first['group'] == 'county' else f"{first['year']} CHART"
    for i, label in enumerate((label, f"{first['date']} AERIAL", '3D STUDY')):
        x = 18+130*i
        panel(first, i, x, 105, 124)
        text(label, 235, 11, 'bold', MUTED, x, 124)
    text(first['title']+'  ›', 257, 16, 'bold', INK, 18, 384)
    jump(first['key'], 18, 95, 384, 185)
    text(first['credit'], 286, 10.5, 'body', MUTED, 18, 384, 2)
    text(ATTRIBUTION[first['date']]+'   /   Adapted aerials   /   CC BY 4.0', 317, 11, 'bold', RED, 18, 384)
    link(BY, 18, 314, 384, 24)
    text('KEY', 349, 10.5, 'bold', RED, 22, 51)
    text('TAP A PLACE', 349, 10.5, 'bold', RED, 82, 218)
    text('YEAR', 349, 10.5, 'bold', RED, 317, 40)
    text('PAGE', 349, 10.5, 'bold', RED, 365, 41)
    for i, r in enumerate(batch):
        y = 370 + 41*i
        bar(18, y, 384, 41, PALE if i % 2 == 0 else PAPER)
        text(r['key'], y+12, 12, 'bold', RED, 22, 53)
        text(r['title'], y+12, 12.5, 'bold', INK, 82, 225)
        text(str(r['year']), y+12, 12, 'body', MUTED, 317, 44)
        text(str(offset+i+1)+'  ›', y+12, 12, 'bold', RED, 368, 34)
        jump(r['key'], 18, y, 384, 41)
    text('1950 is the census year. Copies may be later. Aerial dates label mosaics. '
         'To reopen a view, add its #pair path to the atlas address.',
         957, 13, 'body', MUTED, 18, 384, 3)
    bar(0, 1025, W, 55, INK)
    for i in range(count):
        w = W/count
        if i == n:
            bar(i*w, 1025, w, 55, RED)
        text(tabs[i], 1044, 13, 'bold', PAPER, w*i+13, w-24)
        jump('index'+str(i), i*w, 1025, w, 55)
    layout.c.showPage()


def comparison(r, index, draft):
    place, date = r['place'], r['date']
    start(r['key'], r['key']+' · '+r['title'], draft, index)
    text(f"{r['key']}   /   {place['borough'].upper()}", 55, 12, 'bold', RED, 18, 221)
    text(SCOPE[r['scope']].upper(), 55, 11.5, 'bold', MUTED, 259, 143)
    text(r['title'], 77, 25, 'title', INK, 18, 384)
    kind = 'CENSUS YEAR' if r['group'] == 'county' else 'CHART'
    if r['scope'] == 'index':
        kind = 'SURVEY INDEX'
    text(f"{kind}   /   {r['year']}", 118, 12, 'bold', INK, 18, 252)
    text('Open original  ›', 118, 12, 'bold', RED, 288, 115)
    bar(18, 144, 384, 320, PALE)
    panel(r, 0, 50, 144, 320)
    link(r['url'], 18, 109, 384, 355)
    text(r['credit'], 472, 11, 'body', MUTED, 18, 384, 2)
    text(r['reading'], 505, 13.5, 'body', INK, 18, 384, 5)
    warning = r.get('flags') or 'Dated model · Building heights are estimates'
    text(warning, 594, 11.5, 'bold', RED if r.get('flags') else MUTED, 18, 384)
    text(f'{date}   /   AERIAL', 616, 12, 'bold', RED, 18, 187)
    amount = str(r['volumes']) + (' VOLUME' if r['volumes'] == 1 else ' VOLUMES')
    text('3D   /   '+amount, 616, 12, 'bold', INK, 215, 187)
    panel(r, 1, 18, 640, 187)
    panel(r, 2, 215, 640, 187)
    link(r['item'], 18, 607, 187, 220)
    bar(18, 840, 384, 112, HINT)
    text('LIMITS OF THIS COMPARISON', 848, 11, 'bold', RED, 28, 364)
    text(r['limit'], 869, 13.5, 'body', INK, 28, 364, 4)
    text(ATTRIBUTION[date]+'   /   Adapted aerials   /   CC BY 4.0', 965, 11, 'bold', RED, 18, 384)
    link(BY, 18, 957, 384, 28)
    for i, (label, target) in enumerate([('Current records', place['url']), ('Retired records', place['retired_url']),
                                          ('NYC terms', TERMS), ('Center tile', r['tile'])]):
        x, w = [(18,110), (130,110), (244,76), (322,80)][i]
        if target:
            text(label+'  ›', 995, 11, 'bold', RED, x, w-4)
            link(target, x, 985, w, 33)
    bar(0, 1025, W, 55, INK)
    text('City atlas   '+r['replay'], 1032, 11, 'bold', PAPER, 18, 232)
    text('Scales and directions vary.', 1052, 11.5, 'body', PALE, 18, 232)
    if r['other']:
        other = r['other']
        text('Same study area', 1032, 11, 'body', PALE, 262, 136)
        text(f"{other['year']} map   /   {other['key']}  ›", 1050, 12, 'bold', PAPER, 262, 140)
        jump(other['key'], 249, 1025, 171, 55)
    else:
        text('‹  Back to index', 1044, 13, 'bold', PAPER, 262, 139)
        jump('index'+str(index), 249, 1025, 171, 55)
    layout.c.showPage()


def verify(raw, batches):
    """Inspect every rendered page, annotation and embedded original strip."""
    checks, n = [], len(batches)
    items = [(i, r) for i, batch in enumerate(batches) for r in batch]
    positions = {card['key']: n+i for i, (_, card) in enumerate(items)}
    with pymupdf.open(stream=raw, filetype='pdf') as doc:
        if len(doc) != n+len(items) or len(doc.get_toc()) != len(doc):
            raise ValueError('Check index and study page counts')
        for pos, page in enumerate(doc):
            if pos < n:
                rows = batches[pos]
                card = rows[0]
                base = n + sum(map(len, batches[:pos]))
                jumps = [base, *range(base, base+len(rows)), *range(n)]
                links = [BY]
                words = [card['credit'], *(r['title'] for r in rows)]
                key = 'index'+str(pos)
            else:
                idx, card = items[pos-n]
                jumps = [idx, positions[card['other']['key']] if card['other'] else idx]
                links = [card['url'], card['item'], BY, card['place']['url'], card['place']['retired_url'], TERMS]
                if card['tile']:
                    links.append(card['tile'])
                words = [card[k] for k in ('title', 'credit', 'reading', 'limit', 'replay')]
                if card.get('flags'):
                    words.append(card['flags'])
                key = card['key']
            found, urls = [], []
            for annot in page.get_links():
                if not page.rect.contains(annot['from']):
                    raise ValueError('Off-page link on ' + key)
                if 'uri' in annot:
                    urls.append(annot['uri'])
                else:
                    to = annot['page']
                    found.append(int(to)-1 if isinstance(to, str) else to)
            if jumps != found or links != urls:
                raise ValueError('Unexpected navigation or sources on ' + key)
            if any(not page.rect.contains(pymupdf.Rect(w[:4])) for w in page.get_text('words')):
                raise ValueError('Off-page text on ' + key)
            content = ' '.join(page.get_text().split())
            if any(' '.join(s.split()) not in content for s in words):
                raise ValueError('Missing caption on ' + key)
            # A repeated JPEG hash alone cannot reveal a panel sampled from the wrong column.
            boxes = [(18+i*130, 105, 124) for i in range(3)] if pos < n else [
                (50, 144, 320), (18, 640, 187), (215, 640, 187)]
            images = []
            for j, (image, (x, y, side)) in enumerate(zip(page.get_image_info(xrefs=True), boxes, strict=True)):
                if image['bbox'] != (x-j*side, y, x+(3-j)*side, y+side):
                    raise ValueError('Wrong panel on ' + key)
                images.append(digest(doc.xref_stream_raw(image['xref'])))
            if images != [card['capture']]*3:
                raise ValueError('Changed or missing browser image on ' + key)
            checks.append(dict(page=pos+1, key=key, code=card['code'], links=len(urls)+len(found),
                               source=card['sha256'], source_year=card['year'], aerial_year=card['date'],
                               replay=card['replay'],
                               capture=card['capture'], raster=digest(page.get_pixmap().samples)))
    return checks


def build(shots, out, draft=False):
    shots, out = map(private_root, (shots, out))
    cards, report = load(shots, draft)
    batches = list(sections(cards))
    buf = BytesIO()
    old = (rl_config.useA85, layout.W, layout.H, getattr(layout, 'c', None))
    try:
        rl_config.useA85 = 0
        layout.W, layout.H = W, H
        c = layout.c = Canvas(buf, pagesize=(W, H), invariant=1, pageCompression=1)
        c.setTitle('ChronoNYC 4D · Maps and aerials')
        c.setAuthor('ChronoNYC 4D')
        tabs = ['Charts' if b[0]['group'] == 'coast' else ' / '.join(dict.fromkeys(r['key'][:2] for r in b))
                for b in batches]
        offset = len(batches)
        for i, batch in enumerate(batches):
            contents(batch, i, tabs, offset, draft)
            offset += len(batch)
        for i, batch in enumerate(batches):
            for card in batch:
                comparison(card, i, draft)
        c.save()
    finally:
        rl_config.useA85, layout.W, layout.H, layout.c = old
    raw = buf.getvalue()
    if len(raw) >= 64_000_000:
        raise ValueError('Check file size')
    pages = verify(raw, batches)
    receipt = dict(html=report['html'], browser_report=digest((shots/'report.json').read_bytes()),
                   map_sources=digest((REG/'sheets-images.json').read_bytes()),
                   draft=draft, public_export=False, historical_approval=False,
                   sha256=digest(raw), size=len(raw), captures=len(cards), pages=pages)
    out.mkdir(parents=True, exist_ok=True)
    (out/PDF).write_bytes(raw)
    (out/'book.json').write_text(json.dumps(receipt, indent=1)+'\n')
    print(len(pages), len(raw), receipt['sha256'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('shots', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--draft', action='store_true', help='Mark a layout test before capture review')
    build(**vars(cli.parse_args()))
