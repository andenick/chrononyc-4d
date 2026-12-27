"""Read-only replay of ID reconciliation and municipal snapshots. Optional private crops."""
import csv
import hashlib
import json
import sys
from pathlib import Path

from shapely.geometry import Polygon
from shapely.ops import unary_union

here = Path(__file__).resolve().parent
early = here.parents[1] / 'fifth/atlas'
sys.path.insert(0, str(early))
import reconcile

scratch = Path(sys.argv[1])
pack = scratch / 'r1w/viewer/pack'
files = {}
for receipt in json.loads((here / 'receipts.json').read_text()):
    data = (scratch / receipt['file']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == receipt['sha256']
    rows = json.loads(data)
    assert len(rows) == receipt.get('rows', len(rows)) < 2000
    files[receipt['key']] = rows


def shape(row):
    return unary_union([Polygon(p[0], p[1:]) for p in row['parts']])


def data(slug):
    return json.loads((pack / 'review' / slug / 'scene.json').read_text())


def original(filename, slug):
    with (early / (filename + '.csv')).open() as fp:
        return [r for r in csv.DictReader(fp) if r['area'] == slug]


out = {}
slugs = []
for area in reconcile.AREAS:
    slug = area['slug']
    slugs.append(slug)
    source, links, info = reconcile.ledger(area, pack / 'review', None)
    for name, entries in [('inventory', source), ('duplicates', links)]:
        baseline = original(name, slug)
        assert [{k: str(v) for k, v in r.items()} for r in entries] == baseline, name
    frame = data(slug)
    records = frame['records']
    by_id = {r['id']: r for r in records}
    other = {r['id']: r for r in frame['inventory']['other']}
    assert len(other) == len(frame['inventory']['other'])
    assert set(other) == {r['id'] for r in source if r['kind'] not in reconcile.SERVED | {'entrance'}}
    assert all(r['source'] == other[r['id']]['source'] for r in source if r['id'] in other)
    same = []
    for pair in links:
        if 'same_layer_overlap' not in pair['relations']:
            continue
        a, b = (by_id[pair[k]] for k in ['id_a', 'id_b'])
        assert round(shape(a).intersection(shape(b)).area, 4) == pair['overlap_m2']
        same.append([a['id'], b['id'], a.get('built'), a.get('end'), b.get('built'), b.get('end'), pair['overlap_m2']])
    assert {(r['current'], r['former']) for r in original('overlap', slug)} == {
        (r['id_a'], r['id_b']) for r in links if 'cross_epoch_overlap' in r['relations']}
    jobs = []
    for row in records:
        if row['kind'] != 'building':
            continue
        for j in files['XHOUS']:
            if j['bin'] == row.get('bin') and j['job_type'] == 'New Building':
                jobs.append([row['bin'], row.get('built'), j['job_number'], j.get('datepermit', '')[:10],
                             j.get('datecomplt', '')[:10]])
    out[slug] = dict(records=len(records), other=len(other), excluded=frame['inventory']['held'],
                     scene=info['scene_sha256'], same_layer=same, new_building=jobs,
                     plates={year: hashlib.sha256((pack / frame['images'][year]['path']).read_bytes()).hexdigest()
                             for year in ['1924', '1951', '1996', '2024']})
    if slug == 'union_square':
        old = shape(by_id['ipkp-snf6-145073-c91b8f6cb926fc53-0'])
        pieces = [shape(by_id['5zhs-2jue-' + i + '-0']) for i in ['145073', '1305945']]
        out[slug]['old_1015420_iou'] = [round(old.intersection(g).area / old.union(g).area, 6)
                                        for g in pieces + [unary_union(pieces)]]
        assert any(str(r.get('bin')) == '1090084' and r['description'] == 'Newsstand' for r in files['PS'])
        out[slug]['newsstand_area_m2'] = round(shape(by_id['5zhs-2jue-1260389-0']).area, 3)

def addresses(b):
    return [[a['addresspointid'], a['house_number'], a['street_name']] for a in files['AP'] if a['bin']==b]

out['address_examples'] = {b:addresses(b) for b in '4538649 4538650 4538648 1091051 1085790 1084649'.split()}
out['issuances'] = [[r['job_filing_name'],r['application_number'],r['bin'],r.get('lot'),r.get('bbl'),
                     r['c_of_o_filing_type'],r['c_of_o_issuance_date'].split()[0]]
                    for r in files['CERT'] if r['job_filing_name'] in ['Q00985440','Q01098849']]
print(json.dumps(out,indent=2,sort_keys=True))
if len(sys.argv) < 3:
    sys.exit()
from PIL import Image, ImageDraw

ids = ('1090923 1017904 1084649 1090084 1009384 1091051 1085790 1088551 1090822 '
       '4538648 4007601 4609026 4008591 4626046 4625229 4007588 4008475 4008539 4540107').split()
for slug in slugs:
    frame = data(slug)
    left, bottom, right, top = frame['box']
    records = {r.get('bin'): r for r in frame['records'] if r['kind'] == 'building'}
    images = [Image.open(pack / frame['images'][str(year)]['path']).convert('RGB')
              for year in (1924, 1951, 1996, 2024)]
    for key in ids:
        if key not in records:
            continue
        c = shape(records[key]).centroid
        width = 94
        strip = Image.new('RGB', (244 * 4, 244))
        for j, im in enumerate(images):
            bounds = [(c.x-width/2-left)*im.width/(right-left), (top-c.y-width/2)*im.height/(top-bottom),
                      (c.x+width/2-left)*im.width/(right-left), (top-c.y+width/2)*im.height/(top-bottom)]
            crop = im.transform((244,244), Image.Transform.EXTENT, bounds, Image.Resampling.BILINEAR)
            draw = ImageDraw.Draw(crop)
            if j == 3:
                for parts in records[key]['parts']:
                    for ring in parts:
                        line = [((x-c.x)*244/width+122, (c.y-y)*244/width+122) for x,y in ring]
                        draw.line(line, (252,131,17), 2)
            if j == 0:
                draw.text((8,6), key, (243,212,47))
            strip.paste(crop, (244*j,0))
        strip.save(Path(sys.argv[2]) / (key+'.jpg'), quality=94)

# Follow-up OTI z18 coverage for the three largest non-held DCP gaps.
from pyproj import Transformer
project = Transformer.from_crs(32618,3857,always_xy=True).transform
cache = scratch / 'r1x-atlas'
for tile in json.loads((here / 'tiles.json').read_text()):
    assert hashlib.sha256((cache / tile['file']).read_bytes()).hexdigest() == tile['sha256']
for slug in slugs:
    frame = data(slug)
    ox = frame['extent'][0] - frame['box'][0]
    oy = frame['extent'][1] - frame['box'][1]
    for row in frame['records']:
        key = row.get('bin')
        if key not in ['4007588','1088551','4540107'] or row['kind']!='building':
            continue
        c = shape(row).centroid
        x, y = project(c.x+ox, c.y+oy)
        tx = (x/20037508.342789244 + 1)*131072
        ty = (1 - y/20037508.342789244)*131072
        strip = Image.new('RGB',(1024,256))
        for j, year in enumerate([2006,2008,2010,2012]):
            canvas = Image.new('RGB',(512,256))
            for k in [0,1]:
                path = cache / f'{year}_{int(tx)+k-1}_{int(ty)}.tile'
                if k == 1 or tx%1 < 0.25:
                    canvas.paste(Image.open(path),(256*k,0))
            u = round((1+tx%1)*256)
            v = round(ty%1*256)
            crop = canvas.crop((u-64,v-64,u+64,v+64)).resize((256,256))
            strip.paste(crop,(256*j,0))
        strip.save(Path(sys.argv[2])/(key+'time.jpg'),quality=95)
