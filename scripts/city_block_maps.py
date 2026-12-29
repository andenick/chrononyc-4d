"""Render six phone pages from cited county sheets and verified 1951 app captures."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image
import pymupdf as pdf

from city_frames import REG, digest, private_root, read

BASE = 'https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/'
CASES = [
    ('union_square', 'Manhattan', 'Union Square', 'New_York/16-a2-010-04400d.jpg',
     (3060, 375, 3870, 935), '3741ac38b456a89672db87df71eca11b9f03a81238847f7cf896e50cfb54ce74',
     'The small triangle beside the rounded end of the park is block 16. This copy of the 1950 office map is dated June 30, 1953.',
     'Follow the long shadow southeast of the park. The model leaves much of that corner flat. A district line cannot supply its missing walls.'),
    ('astoria_33_31', 'Queens', '33rd Street at 31st Avenue', 'Queens/16-a2-025-04453d.jpg',
     (2470, 3180, 3280, 3740), '91ce3056c6740144530d145455bec9cd6873309b9fce94c3f223fb56c910f845',
     'Look just right of the orange 105 for the crossing at the corner of hatched block 5. The hatching points to a separate detail map.',
     'Long rows of roofs fill the block in 1951. Hiding the 1921 group removes 36 model volumes. The map cannot establish their construction dates.'),
    ('charlotte_st', 'Bronx', 'Charlotte Street', 'Bronx/16-a2-002-04263d.jpg',
     (5170, 3425, 5920, 3975), '6e6d28dd77f020e4cde28f8427ef8e6c01aa6b6e14b9d025ce6a5143b9dc245e',
     'The park edge bends above the hatched street blocks. The district descriptions name 1519 Charlotte. They do not trace the building perimeter.',
     'The inner row at the bend stays flat. Across six withheld junctions the map fit misses by 33 m RMS, too far to place walls.'),
    ('eastern_pkwy', 'Brooklyn', 'Grand Army Plaza', 'Kings/16-a2-010-04351b.jpg',
     (4330, 2710, 6220, 4260), 'c154dacaa2b5b468424a8b61c5677444df58c48aea2860040d7f31e48d491df7',
     'Find the oval where the diagonal approaches the park. The orange marks show district boundaries and numbers. The map gives no monument heights.',
     'The curved roads frame the open space. The model keeps the Arch flat because a solid footprint would fill its opening. Its shadow still needs an independent control.'),
    ('BK0261', 'Brooklyn', 'Wallabout Basin', 'Kings/16-a2-010-04351a.jpg',
     (2050, 5050, 4300, 6700), '2a96c0903eec2844de65fcb709b2f34609625de6f379f72c8bf709af1feecbfd',
     'The map labels the Navy Yard and distinguishes the edge of the basin. Its large administrative areas cannot identify individual market sheds.',
     'Look for the long, broad roofs near the water. Compare them with the December 1944 oblique NH 93235 in Sources. The viewing angle shifts the roof edges.'),
    ('SI9561', 'Staten Island', 'Fort Wadsworth', 'Richmond/16-a2-025-04459c.jpg',
     (6420, 4850, 8290, 6360), '79792d46a9574ce53bac0981edfa2c2f64c29c908b11bc8814d2e156fdc8b90d',
     'The reservation carries orange 213. The separate list on sheet 1 gives 214 for the Army base. Keep the two references distinct.',
     'The enclosure is visible through a horizontal break in the aerial. Hiding the 1931 group removes all 11 raised volumes. A fort plan is needed to check them.')
]
INK = (0.04, 0.2, 0.19)
RUST = (0.64, 0.21, 0.09)
CREAM = (0.985, 0.97, 0.93)
W, H = 410, 855


def crop(path, sha, box):
    raw = path.read_bytes()
    if digest(raw) != sha:
        raise ValueError('Check source ' + path.name)
    with Image.open(BytesIO(raw)) as im:
        if box[2] > im.width or box[3] > im.height:
            raise ValueError('Crop exceeds frame')
        piece = im.crop(box).convert('RGB')
        piece.thumbnail((1180, 1080), Image.Resampling.LANCZOS)
        buf = BytesIO()
        piece.save(buf, 'JPEG', quality=94)
        return buf.getvalue()


def make(root, shots, out):
    root, shots, out = map(private_root, (root, shots, out))
    out.mkdir(exist_ok=True, parents=True)
    proof = read(REG / 'block-views.json')
    if read(shots / 'report.json') != proof or not proof['passed'] or proof['draft'] or proof['errors']:
        raise ValueError('Use reviewed captures')
    places = {r['code']: r for r in read(REG / 'frame-sources.json')['windows']}
    layer = read(REG / 'block-sources.json')['catalog']['1951']['item']
    book = pdf.open()
    book.set_metadata(dict(title='ChronoNYC 4D | District maps and aerials', author='ChronoNYC 4D'))
    links = []
    for i, (code, borough, title, source, box, sha, note, test) in enumerate(CASES):
        p = book.new_page(width=W, height=H)
        p.draw_rect(p.rect, color=None, fill=CREAM)
        p.draw_rect((0, 0, W, 40), color=None, fill=INK)

        def line(x, y, content, font='hebo', size=11, color=INK):
            if pdf.get_text_length(content, fontname=font, fontsize=size) + x > W-16:
                raise ValueError('Title too wide ' + content)
            p.insert_text((x, y), content, fontsize=size, fontname=font, color=color)

        def para(y, content):
            result = p.insert_textbox((20, y, W-20, y+76), content, fontsize=13.5,
                                      lineheight=1.22, fontname='helv', color=INK)
            if result < 0:
                raise ValueError('Caption exceeds box ' + code)

        line(20, 25, 'CHRONONYC  4D    /    PRIVATE STUDY', size=10, color=CREAM)
        line(345, 25, f'0{i+1} / 06', color=CREAM)
        line(20, 66, borough.upper()+'    /    1950 CENSUS MAP', color=RUST)
        line(20, 100, title, 'tibo', 28)
        panel = pdf.Rect(20, 114, W-20, 396)
        p.insert_image(panel, stream=crop(root / Path(source).name, sha, box))
        line(20, 413, 'US Census Bureau  /  NARA  /  '+Path(source).name+'  /  Open scan', size=10, color=RUST)
        para(427, note)
        r = next(v for v in proof['captures'][code] if v['year'] == '1951')
        line(20, 516, '1951    /    AERIAL', color=RUST)
        line(211, 516, f'MODEL    /    {r["volumes"]} VOLUMES', color=RUST)
        for x, j in [(20, 0), (211, 3)]:
            p.insert_image((x, 528, x+179, 707), stream=crop(shots / (code+'-1951.jpg'), r['sha256'],
                           (j*268, 0, (j+1)*268, 268)))
        para(720, test)
        p.draw_line((20, 801), (390, 801), color=INK, width=0.5)
        line(20, 820, 'NYC OTI and NYS DOS  /  CC BY 4.0  /  Crops and 3D study', size=10)
        line(20, 839, 'Current records', size=10, color=RUST)
        line(112, 839, 'Retired records', size=10, color=RUST)
        line(209, 839, 'Scale and direction vary.', 'helv', 10)
        refs = [((16, 110, 394, 422), BASE+source), ((20, 523, 199, 707), layer),
                ((211, 523, 390, 707), places[code]['url']),
                ((20, 827, 108, 849), places[code]['url']),
                ((112, 827, 202, 849), places[code]['retired_url']),
                ((20, 806, 384, 826), 'https://creativecommons.org/licenses/by/4.0/')]
        for rect, url in refs:
            p.insert_link({'kind': pdf.LINK_URI, 'uri': url, 'from': pdf.Rect(rect)})
        links.append([url for _, url in refs])
    raw = book.tobytes(garbage=4, deflate=True, no_new_id=True)
    with pdf.open(stream=raw, filetype='pdf') as check:
        for i, page in enumerate(check):
            if (len(page.get_image_info()) != 3 or CASES[i][2] not in page.get_text()
                    or [v['uri'] for v in page.get_links()] != links[i]):
                raise ValueError('Check map page ' + str(i+1))
            page.get_pixmap().save(out / ('map-'+str(i+1)+'.png'))
    (out / 'District-maps.pdf').write_bytes(raw)
    print(len(CASES), digest(raw))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('root', 'shots', 'out'):
        cli.add_argument(key, type=Path)
    make(**vars(cli.parse_args()))
