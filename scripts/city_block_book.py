"""Create and verify a private mobile PDF of 80 Block history reader views."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import pymupdf
from PIL import Image
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas

import city_books as layout
from city_books import INK, MUTED, RED, link, text
from city_block_sources import DATES, PILOTS, SITES, detail, url
from city_blocks import FOCUS, notes as block_notes
from city_frames import REG, digest, private_root, read


W, H = 432, 1302
PAPER, PALE, LINE, HINT = '#FAF8F1', '#E2ECE6', '#B4C9C0', '#F5E5D6'
BY = 'https://creativecommons.org/licenses/by/4.0/'
TERMS = 'https://www.nyc.gov/home/terms-of-use.page'
FEATURE = ('QN1001', 1924)
PERIODS = ('1924 / 1951', '1996 / 2024')


def load(shots, draft):
    report = read(shots / 'report.json')
    if (report['draft'] is not draft or report['passed'] is not True or report['errors'] != []
            or set(report['captures']) != set(SITES)):
        raise ValueError('Wrong edition or incomplete browser checks')
    if not draft and report != read(REG / 'block-views.json'):
        raise ValueError('Browser receipt differs from the reviewed edition')
    sources = read(REG / 'block-sources.json')
    if (sources['public_export'] is not False or sources['historical_approval'] is not False
            or sources['parent'] != read(REG / 'early-views.json')['html']):
        raise ValueError('Check source edition')
    places = {r['code']: r for r in read(REG / 'frame-sources.json')['windows'] if r['code'] in SITES}
    notes = block_notes(False)
    samples = {}
    for code in SITES:
        place = places[code]
        records = report['captures'][code]
        for y, row in zip(DATES, records, strict=True):
            key = f'{code}/{y}'
            period = str(y)
            note = notes[code][period]
            src = sources['frames'][key]
            layer = sources['catalog'][period]
            links = set(row['links'])
            expected = {place['url'], place['retired_url'], layer['item'], BY, *src['tiles']}
            focus = int(row['focus'])
            if (row['year'] != period or not expected <= links or (not draft and row['note'] != note)
                    or not 0 <= row['lifted'] <= row['group'] <= row['plans']
                    or not row['lifted'] <= row['volumes'] <= row['plans']
                    or row['replay'] != '#' + key + '/orbit/dated/omit/' + str(focus)):
                raise ValueError('Check reader and observation for ' + key)
            raw = (shots / f'{code}-{y}.jpg').read_bytes()
            if digest(raw) != row['sha256']:
                raise ValueError('Changed browser strip ' + key)
            with Image.open(BytesIO(raw)) as im:
                if im.format != 'JPEG' or im.size != (1340, 268):
                    raise ValueError('Unexpected image format for ' + key)
                im.verify()
            # At 2x the reader clamps the center to keep the detail in bounds.
            center = tuple(min(.75, max(.25, v)) for v in FOCUS.get(code, (.5, .5)))
            grid = detail(place, y)
            x, yy = [int((grid[axis] + center[i] * grid['size']) // 256)
                     for i, axis in enumerate(('left', 'top'))]
            source_tile = url(y, grid['z'], x, yy)
            if source_tile not in src['tiles'] or (not src['coverage'] and not row['warning']):
                raise ValueError('Check coverage or detail tile ' + key)
            samples[code, y] = dict(row, note=note, center=center, tile=source_tile, item=layer['item'],
                                    credit=layer['credit'], covered=bool(src['coverage']),
                                    strip=ImageReader(BytesIO(raw)))
    return places, samples, report


def bar(x, y, w, height, fill):
    layout.c.setFillColor(HexColor(fill))
    layout.c.rect(x, H - y - height, w, height, fill=1, stroke=0)


def jump(key, x, y, w, height):
    layout.c.linkRect('', key, (x, H-y-height, x+w, H-y), relative=0, thickness=0)


def photo(sample, panel, x, y, side, frame=False):
    """Clip one browser panel without extracting, resampling or re-encoding its JPEG."""
    c = layout.c
    c.saveState()
    path = c.beginPath()
    path.rect(x, H-y-side, side, side)
    c.clipPath(path, stroke=0)
    c.drawImage(sample['strip'], x-panel*side, H-y-side, 5*side, side)
    if frame and sample['covered']:
        cx, cy = sample['center']
        for width, color in ((3, INK), (1.5, '#FFF9DF')):
            c.setStrokeColor(HexColor(color))
            c.setLineWidth(width)
            c.rect(x+(cx-.25)*side, H-y-(cy+.25)*side, side/2, side/2, stroke=1)
    c.restoreState()


def page(key, title, draft):
    c = layout.c
    c.bookmarkPage(key, fit='FitH', top=H)
    c.addOutlineEntry(title, key)
    bar(0, 0, W, H, PAPER)
    bar(0, 0, W, 42, INK)
    text(f'{c.getPageNumber():02d}', 13, 12, 'bold', PAPER, 390, 26)
    label = 'DRAFT' if draft else 'PRIVATE'
    if key == 'index':
        text('CHRONONYC  4D     /     ' + label + '  STUDY', 13, 12, 'bold', PAPER, 18, 360)
    else:
        text('‹  INDEX', 13, 12, 'bold', PAPER, 18, 82)
        jump('index', 5, 2, 92, 38)
        text('CHRONONYC  4D   /   ' + label, 14, 11, 'bold', PALE, 108, 261)


def index(places, samples, draft):
    page('index', 'Block history', draft)
    text('Block history', 57, 33, 'title', INK, 18, 396)
    text('Four aerial surveys across twenty New York locations', 109, 14, 'bold', MUTED, 18, 396)
    sample = samples[FEATURE]
    if sample['focus'] != '1920':
        raise ValueError('Cover example has changed')
    remain = sample['volumes'] - sample['lifted']
    for i, (panel, label) in enumerate(((0, '1924 AERIAL'), (3, 'DATED MODEL'), (4, 'WITHOUT 1920'))):
        x = 18 + 134*i
        photo(sample, panel, x, 147, 128)
        text(label, 283, 11, 'bold', RED, x, 129)
    text('South Ozone Park    ›', 314, 18, 'bold', INK, 18, 390)
    text(f"Of {sample['volumes']} raised shapes, {sample['lifted']} rely on a reported 1920 start. "
         f"Hiding that year leaves {remain}. Which roofs can you see in the photograph?",
         344, 14, 'body', MUTED, 18, 396, 4)
    jump(FEATURE[0] + '-0', 18, 142, 396, 272)
    text('Tap a period to compare two surveys', 425, 16, 'bold', INK, 18, 396)
    text('The first four locations are the original pilots.', 454, 13, 'body', MUTED, 18, 396)
    for i, code in enumerate(SITES):
        y = 486 + 33*i
        bar(18, y, 396, 33, INK if code in PILOTS else PALE if i % 2 == 0 else PAPER)
        name = places[code]['name']
        wraps = pdfmetrics.stringWidth(name, 'bold', 12.5) > 202
        end = text(name, y+(2 if wraps else 8), 11 if wraps else 12.5, 'bold',
                   PAPER if code in PILOTS else INK, 24, 202, 2)
        if end > y+33:
            raise ValueError('Index label overflow ' + code)
        for period, label in enumerate(PERIODS):
            x = 231 + 92*period
            text(label, y+9, 11.5, 'bold', PALE if code in PILOTS else RED, x+1, 86)
            jump(code+'-'+str(period), x-3, y, 91, 33)
    text('Reading the images', 1162, 16, 'bold', INK, 18, 396)
    text('Pinch to zoom. The box shows the detail. Tap the aerial for its catalog or the detail for its center tile. '
         'Dates label mosaics. The last model hides one recorded start year to test which buildings depend on it.',
         1191, 13, 'body', MUTED, 18, 396, 4)
    text('South Ozone Park   /   NYC OTI   /   CC BY 4.0', 1276, 11, 'bold', RED, 18, 391)
    link(BY, 17, 1269, 396, 27)
    layout.c.showPage()


def count(value, label):
    return f'{value} {label}' + ('' if value == 1 else 's')


def comparison(top, item):
    year = item['year']
    focus = item['focus']
    hidden = item['lifted']
    left = item['volumes'] - hidden
    text(year, top, 22, 'bold', RED, 18, 75)
    caution = item['warning']
    text(caution or 'North up    /    White box marks the detail', top+7, 12,
         'bold' if caution else 'body', RED if caution else MUTED, 102, 312)
    text('AERIAL    /    ' + item['credit'], top+34, 11.5, 'bold', INK, 18, 194)
    text('2× DETAIL', top+34, 11.5, 'bold', INK, 220, 194)
    for col in range(2):
        x = 18 + 202*col
        photo(item, col, x, top+53, 194, frame=col == 0)
        if not item['covered']:
            # Render the reader's actual blank panel and annotate it explicitly.
            text('No aerial' if col == 0 else 'No detail', top+140, 16, 'bold', PAPER, x+52, 136)
    link(item['item'], 18, top+29, 194, 218)
    if item['covered']:
        link(item['tile'], 220, top+29, 194, 218)

    labels = (count(item['plans'], 'outline'), count(item['volumes'], 'volume'), f'Omit {focus} · {left} left')
    for j, label in enumerate(labels):
        x = 18 + j*134
        text(label, top+257, 12, 'bold', RED if j == 2 else INK, x, 128)
        photo(item, 2+j, x, top+276, 128)

    bar(18, top+412, 396, 30, HINT if hidden else PALE)
    if not item['plans']:
        note = 'No dated outlines to test in this view.'
    elif not item['group']:
        note = f'No dated outline here reports a {focus} start.'
    else:
        note = (f"{focus} start   /   {item['group']} of {count(item['plans'], 'outline')}   ·   "
                f"{count(hidden, 'volume')} hidden")
    text(note, top+419, 12, 'bold', INK, 26, 380)
    end = text(item['note'], top+453, 14, 'body', INK, 18, 396, 4)
    if end > top+531:
        raise ValueError('Observation overflow ' + item['replay'])


def spread(code, place, samples, phase, draft):
    name = place['name']
    label = PERIODS[phase]
    page(f'{code}-{phase}', name + ' · ' + label, draft)
    text(name, 52, 22, 'title', INK, 18, 396, 2)
    area = place['borough'] + '   /   ' + ('Pilot' if code in PILOTS else code)
    text(f"{area}   /   {place['width_m']:.0f} m across", 111, 11.5, 'bold', MUTED, 18, 262)
    bar(286, 103, 128, 30, PALE)
    target = PERIODS[1-phase]
    text(('‹  ' + target if phase else target + '  ›'), 111, 12, 'bold', RED, 301, 108)
    jump(f'{code}-{1-phase}', 286, 100, 128, 36)
    bar(18, 142, 396, 1, LINE)
    for offset, y in enumerate(DATES[2*phase:2*phase+2]):
        comparison(151 + offset*539, samples[code, y])
    bar(18, 682, 396, 1, LINE)
    bar(18, 1222, 396, 1, LINE)
    for j, (label, source) in enumerate((('Current footprints', place['url']),
                                         ('Retired footprints', place['retired_url']),
                                         ('NYC terms', TERMS))):
        x = 18 + j*144
        text(label+'  ›', 1234, 11, 'bold', RED, x, 135 if j < 2 else 104)
        link(source, x, 1226, 138 if j < 2 else 104, 29)
    text('Adapted aerials   /   CC BY 4.0', 1266, 11, 'bold', RED, 18, 201)
    link(BY, 18, 1258, 201, 31)
    text('Dates and heights unverified', 1266, 11, 'body', MUTED, 235, 179)
    layout.c.showPage()


def verify(raw, places, samples, out):
    """Check every original JPEG, rendered page, destination, note and source URL."""
    checks = []
    with pymupdf.open(stream=raw, filetype='pdf') as doc:
        if len(doc) != 41 or len(doc.get_toc()) != 41:
            raise ValueError('Check page and bookmark totals')
        for page_index, p in enumerate(doc):
            targets, urls, notes = [], set(), []
            for annot in p.get_links():
                if not p.rect.contains(annot['from']):
                    raise ValueError('Link outside page')
                if annot.get('uri', '').startswith('https://'):
                    urls.add(annot['uri'])
                else:
                    to = annot['page']
                    targets.append(int(to)-1 if isinstance(to, str) else to)
            if page_index:
                position, phase = divmod(page_index-1, 2)
                code = SITES[position]
                area = places[code]
                years = DATES[phase*2:phase*2+2]
                items = [samples[code, y] for y in years]
                expected_links = {BY, TERMS, area['url'], area['retired_url']}
                for sample in items:
                    expected_links.add(sample['item'])
                    if sample['covered']:
                        expected_links.add(sample['tile'])
                    notes.append(sample['note'])
                expected_targets = [0, page_index + (1 if not phase else -1)]
                expected_images = [r['sha256'] for r in items for _ in range(5)]
            else:
                code, years = 'index', ()
                expected_links = {BY}
                labels = [word for word in p.get_text('words') if 486 <= word[1] < 1146 and word[0] < 228]
                for i, key in enumerate(SITES):
                    y = 486 + 33*i
                    label = ' '.join(w[4] for w in labels if w[1] >= y and w[3] <= y+33)
                    if label != places[key]['name']:
                        raise ValueError('Check index label for ' + key)
                expected_targets = [1 + 2*SITES.index(FEATURE[0]), *range(1, 41)]
                expected_images = [samples[FEATURE]['sha256']] * 3
            if targets != expected_targets or urls != expected_links:
                raise ValueError('Broken navigation or source links on ' + code)
            # The PDF has one original JPEG per strip and clips it for each panel.
            images = p.get_image_info(xrefs=True)
            originals = [digest(doc.xref_stream_raw(im['xref'])) for im in images]
            if originals != expected_images:
                raise ValueError('Rendered panels differ from the original JPEGs on ' + code)
            for word in p.get_text('words'):
                if not p.rect.contains(pymupdf.Rect(word[:4])):
                    raise ValueError('Page overflow ' + str(word))
            contents = ' '.join(p.get_text().split())
            if any(' '.join(note.split()) not in contents for note in notes):
                raise ValueError('Incomplete observation on ' + code)
            pix = p.get_pixmap()
            if page_index in (0, 1, 3, 10, 13, 24, 33, 34, 40):
                pix.save(out / 'previews' / f'block-{page_index+1:02d}.png')
            checks.append(dict(page=page_index+1, code=code, dates=years, links=len(urls)+len(targets),
                               image_placements=len(images), raster=digest(pix.samples),
                               replay=[samples[code, y]['replay'] for y in years],
                               strips=[samples[code, y]['sha256'] for y in years]))
    return checks


def build(shots, out, draft=False):
    shots, out = map(private_root, (shots, out))
    places, samples, report = load(shots, draft)
    (out / 'previews').mkdir(parents=True, exist_ok=True)
    buf = BytesIO()
    old = rl_config.useA85
    try:
        rl_config.useA85 = 0
        layout.W, layout.H = W, H
        c = layout.c = Canvas(buf, pagesize=(W, H), invariant=1, pageCompression=1)
        c.setTitle('ChronoNYC 4D · Block history')
        c.setAuthor('ChronoNYC 4D')
        index(places, samples, draft)
        for code in SITES:
            for phase in range(2):
                spread(code, places[code], samples, phase, draft)
        c.save()
    finally:
        rl_config.useA85 = old
    raw = buf.getvalue()
    if len(raw) >= 64_000_000:
        raise ValueError('Check file size')
    pages = verify(raw, places, samples, out)
    receipt = dict(html=report['html'], draft=draft, sha256=digest(raw), size=len(raw), captures=len(samples),
                   browser_report=digest((shots / 'report.json').read_bytes()),
                   sources=digest((REG / 'block-sources.json').read_bytes()), pages=pages)
    (out / 'Block-history.pdf').write_bytes(raw)
    (out / 'block-book.json').write_text(json.dumps(receipt, indent=1) + '\n')
    print(len(pages), len(raw), receipt['sha256'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('shots', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--draft', action='store_true', help='Verify a trial run and use the new visual readings')
    build(**vars(cli.parse_args()))
