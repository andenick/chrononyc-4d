"""Private phone plates from USGS 139309 and the four 1924 reader panels.

python scripts/city_early_plate.py 139309_1898.pdf final Brooklyn-1898.pdf
"""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

import pymupdf
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

import city_books as book
from city_frames import BASE, REG, SOURCES, digest, private_root, read

MAP = ('https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/'
       'NY/62500/NY_Brooklyn_139309_1898_62500_geo.pdf')
OTI = BASE + SOURCES[1924] + '/MapServer'
LICENSE = 'https://creativecommons.org/licenses/by/4.0/'
MAP_PIN = '6c87d5911bd53fffc9599a4a76d820d9205ee77c0c69793ef9011f3b6f38e96d'
FRAME_PIN = 'f12a72fae6151c940352eab6f63c56260d2ea9a145c454f1a3132fc516ba56e9'
STRIPS = {
    'union_square': '51ed4a03e7a93c8ed443c84733a63b2e36120aad448ad0388a75ea08c4ca4c23',
    'eastern_pkwy': 'e87d54bd5a13d76cf9c16df17a2020a152d440fd8b0b21509a984e43229116a1',
    'astoria_33_31': 'dc3ca4dba569c2c91e0290e97942d50185b6bcde50ead323d5d4b39d82571b82',
    'charlotte_st': '1511e14ed836ec16f470bfd61764d915ecf6b9295958085c71751d445c256c91',
}
# Outer bounds of the original projected window corners in top-left PDF points.
# See docs/program/CITY_EARLY_MAP.md. No feature fitting or map warping.
CLIPS = {'union_square': (139.386, 142.513, 157.824, 160.881),
         'eastern_pkwy': (222.978, 456.571, 241.428, 474.951)}
W, H = 420, 790
text, link = book.text, book.link


def inputs(pdf, shots):
    data = private_root(pdf).read_bytes()
    if digest(data) != MAP_PIN or digest((REG/'frame-sources.json').read_bytes()) != FRAME_PIN:
        raise ValueError('Check map and window edition')
    report = read(private_root(shots)/'report.json')
    if report['draft'] or report['errors'] or report['sources'] != digest((REG/'phase-sources.json').read_bytes()):
        raise ValueError('Expected the reviewed reader edition')
    photos, maps = {}, {}
    for code, pin in STRIPS.items():
        row, = [r for r in report['captures'][code] if r['year'] == 1924]
        body = (shots/f'{code}-1924.jpg').read_bytes()
        if not (pin == digest(body) == row['sha256'] and OTI in row['sources']):
            raise ValueError('Different browser strip or source for ' + code)
        with Image.open(BytesIO(body)) as strip:
            if strip.size != (960, 320):
                raise ValueError('Unexpected panel dimensions')
            photos[code] = strip.crop((0, 0, 320, 320)).convert('RGB')
    with pymupdf.open(stream=data, filetype='pdf') as doc:
        for code, box in CLIPS.items():
            pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(20, 20), clip=box, alpha=False)
            maps[code] = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    return maps, photos


def header(c, section, title, sub):
    c.setFillColor(HexColor('#F8F6EE'))
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.bookmarkPage(section)
    c.addOutlineEntry(title, section)
    text('CHRONONYC  4D     /     ' + section, 18, 11, 'bold', book.RED, w=324)
    text(f'{c.getPageNumber():02d} / 04', 18, 11, 'bold', book.RED, x=345, w=54)
    c.setStrokeColor(HexColor('#B8C8BC'))
    for y in [40, 747]:
        c.line(22, H-y, W-22, H-y)
    text(title, 49, 27, 'title')
    text(sub, 90, 13, 'body', book.MUTED)
    text('PRIVATE STUDY', 760, 10, 'bold', book.RED, w=110)
    text('NYC OTI  /  CC BY 4.0', 759, 11, 'bold', book.MUTED, x=140, w=146)
    link(LICENSE, 138, 752, 146, 31)
    text('Sources on p. 4' if c.getPageNumber() < 4 else 'End of study',
         759, 11, 'body', book.MUTED, x=304, w=97)


def panel(c, y, img, source, label, note, tag):
    size = 236
    c.drawImage(ImageReader(img), 22, H-y-size, size, size, preserveAspectRatio=True)
    link(source, 22, y, size, size)
    left = dict(x=272, w=126)
    v = text(label, y+1, 15, 'bold', book.RED, n=2, **left)
    end = text(note, v+10, 13.5, n=9, **left)
    if end > y+207:
        raise ValueError('Panel text too long')
    text(tag, y+213, 11, 'bold', book.MUTED, **left)
    link(source, 270, y+205, 128, 31)


def caption(c, heading, note):
    c.setFillColor(HexColor(book.INK))
    c.roundRect(22, H-733, 376, 93, 6, stroke=0, fill=1)
    text(heading, 650, 14, 'bold', '#FECA90', x=34, w=352)
    text(note, 674, 13, 'body', '#FFFFFF', x=34, w=352, n=3)
    c.showPage()


def build(pdf, shots, out):
    maps, photos = inputs(pdf, shots)
    out = private_root(out)
    if out.suffix.lower() != '.pdf' or out == pdf.resolve():
        raise ValueError('Select a separate private PDF output')
    data = BytesIO()
    c = Canvas(data, pagesize=(W, H), invariant=1, pageCompression=1)
    book.c, book.W, book.H = c, W, H
    c.setTitle('ChronoNYC 4D | Brooklyn sheet, 1898 and four 1924 aerials')
    c.setAuthor('ChronoNYC 4D')
    header(c, 'MANHATTAN', 'Union Square', 'North up   /   About 405 m across   /   Same study window')
    panel(c, 124, maps['union_square'], MAP, '1898 map',
          'Follow the rounded space down to the triangle where the streets divide. Thick lines simplify the blocks.',
          'USGS  /  139309')
    panel(c, 379, photos['union_square'], OTI, '1924 aerial',
          'The southern triangle is still visible. The white stripe cuts across the park paths and is a scan defect.',
          'NYC OTI  /  1924')
    caption(c, 'The estimated centers differ by about 50 m',
            'The park shape helps locate the square. Its mapped center cannot fix the position of a particular roof.')

    header(c, 'BROOKLYN', 'Grand Army Plaza', 'Eastern Parkway   /   North up   /   About 405 m across')
    panel(c, 124, maps['eastern_pkwy'], MAP, '1898 map',
          'Look for the blue circle at upper left, a black mark just south of it and blue hatching at lower right.',
          'USGS  /  139309')
    panel(c, 379, photos['eastern_pkwy'], OTI, '1924 aerial',
          'A pale rim surrounds the oval. The dark form to its south could be a different feature from the black mark.',
          'NYC OTI  /  1924')
    caption(c, 'About 71 m at the oval and 49 m farther south',
            'These are gaps between possible matches. The symbols cannot establish the Arch position or the length of its shadow.')

    header(c, 'QUEENS   +   BRONX', 'North of the sheet', '1924 aerials only   /   North up   /   About 405 m across')
    panel(c, 124, photos['astoria_33_31'], OTI, 'Astoria',
          '33rd Street and 31st Avenue. Pale paths cross a tract south of the intersection. A lot boundary is hard to trace.',
          'NYC OTI  /  1924')
    panel(c, 379, photos['charlotte_st'], OTI, 'Charlotte Street',
          'Short roofs follow the bend. Long rows at lower right show why a sparse 3D layer cannot establish vacancy.',
          'NYC OTI  /  1924')
    caption(c, 'The Brooklyn sheet ends at 40°45′ N',
            'Both windows lie beyond that edge. These two aerials document the other pilots without implying an 1898 match.')

    header(c, 'FIELD NOTES', 'How to read the plates', 'Tap an image or its credit to open the source online.')
    for y, heading, note, url in [
        (132, '01    USGS  /  Brooklyn quadrangle',
         'Sheet 139309, December 1898 edition. Surveys in 1888-89 and 1897. Scale 1:62,500. US public domain. These enlarged details keep the original GeoPDF placement. No symbol was moved to fit a later photo.', MAP),
        (294, '02    NYC OTI  /  1924 mosaic',
         'New York City Office of Technology and Innovation. Each aerial reproduces the left 320-pixel panel of a browser capture. The mosaic labeled 1924 also mentions 1951 in its description. Local flight dates remain open.', OTI),
        (457, '03    Attribution 4.0  /  CC BY',
         'The 1924 source is credited under CC BY 4.0. The reader combines and reduces the tiles. This private study crops the reader captures to the aerial view and scales them for a phone.', LICENSE),
    ]:
        text(heading, y, 16, 'bold', book.RED)
        link(url, 22, y-6, 376, 31)
        text(note, y+32, 14, n=6)
    caption(c, 'Why the offsets matter',
            'Four printed corners give about 10 m root mean square error against the embedded grid. The larger park offsets may involve different features.')
    c.save()
    raw = data.getvalue()
    with pymupdf.open(stream=raw, filetype='pdf') as result:
        a, b, q, x = STRIPS
        panels = [(maps[a], photos[a]), (maps[b], photos[b]), (photos[q], photos[x]), ()]
        for page, expected in zip(result, panels, strict=True):
            actual = [pymupdf.Pixmap(result, row[0]).samples for row in page.get_images()]
            if sorted(actual) != sorted(img.tobytes() for img in expected):
                raise ValueError('Changed PDF panel')
            links = {item['uri'] for item in page.get_links()}
            if links != ({LICENSE, OTI} if page.number == 2 else {LICENSE, OTI, MAP}):
                raise ValueError('Check PDF links')
    out.write_bytes(raw)
    print(len(raw), digest(raw), flush=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('pdf', 'shots', 'out'):
        parser.add_argument(arg, type=Path)
    build(**vars(parser.parse_args()))
