"""Replay captured frames and compare AP point containment. No browser or network."""
import hashlib
import json
import sys
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

root = Path(__file__).resolve().parent
scratch = Path(sys.argv[1])
pack = scratch / 'r1x/viewer/pack'
prior = scratch / 'r1w/viewer/pack'
slugs = ['union_square', 'astoria_33_31']


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


out = {}
for tag, folder, app in [('before', scratch/'r1x/before', prior),
                         ('final', scratch/'r1x/viewer/capture', pack)]:
    report = read(folder/'report.json')
    assert report['index'] == sha(app/'index.html') and not report['errors']
    shots = {}
    for name, digest in report['shots'].items():
        if name.startswith(('1', '4', *slugs)):
            assert sha(folder/(name+'.jpg')) == digest
            shots[name] = digest
    out[tag] = dict(index=report['index'], shots=shots)
assert len(out['before']['shots'])==14 and len(out['final']['shots'])==22

tr = Transformer.from_crs(4326,32618,always_xy=True).transform
receipt = read(root/'locations.json')
file = scratch/receipt['file']
assert sha(file) == receipt['sha256']
points = read(file)
assert len(points) == 8
# Independent annual filter for MN and QN. No BX/BK garage or phase records.
intervals = {
    '5zhs-2jue-922813-0': (0,2004), '5zhs-2jue-989383-0': (0,2006),
    '5zhs-2jue-962095-0': (2000,2003), 'ipkp-snf6-0-0bad78b66bbcd156-0': (2000,2003),
    '5zhs-2jue-1255478-0': (2011,2012), 'ipkp-snf6-265307-1e4b1e3eac2dcf38-0': (2011,2012),
    '5zhs-2jue-999004-0': (2000,2007), 'ipkp-snf6-595801-c099d3ff00f4ebc8-0': (2000,2007)
}


def expected(row,date):
    if date == '2026-12-26':
        return row['kind'] in ('building','monument')
    year = int(date[:4])
    start = row.get('built')
    if not start or start == 1800 or start >= year:
        return False
    lo, hi = intervals.get(row['id'], (-1,-1))
    if lo <= year <= hi:
        return False
    if row['kind']=='building':
        return row.get('bin')!='1017788' or year>=1956
    return row['kind']=='historic' and (row.get('end') or 0)>year


for slug in slugs:
    name = Path('review')/slug/'scene.json'
    assert sha(pack/name) == sha(prior/name)
    scene = read(pack/name)
    captures = report['areas'][slug]
    tally = {}
    for date, value in captures['filters'].items():
        entries = {k:int(v) for k,v in (s.split(' · ') for s in value.splitlines()[2:-1])}
        assert sum(entries.values()) == len(scene['records'])
        tally[date] = entries.get('Date eligible',0)
        assert tally[date] == sum(expected(row,date) for row in scene['records'])
    assert len(tally) == 21
    assert [r['visible'] for r in captures['map']] == [False, True]
    assert all(r['count']==tally[r['date']] for r in captures['map'])
    assert all(row['snapshot']=='visible' and (row['selection']=='visible')==(key=='1091051')
               for key,row in captures['observations'].items())
    shapes = {r['id']:unary_union([Polygon(part[0],part[1:]) for part in r['parts']])
              for r in scene['records'] if r['kind']=='building'}
    observations = {}
    for r in scene['records']:
        if r['kind']!='building':
            continue
        for pt in points:
            if pt['bin']!=r.get('bin'):
                continue
            x,y = tr(*pt['the_geom']['coordinates'])
            q = Point(x-scene['extent'][0]+scene['box'][0],y-scene['extent'][1]+scene['box'][1])
            assert [key for key,g in shapes.items() if g.covers(q)] == [r['id']]
            observations[pt['addresspointid']] = dict(bin=r['bin'], house=pt['house_number'],
                x=round(q.x,3),y=round(q.y,3),edge_m=round(shapes[r['id']].boundary.distance(q),3),
                next_m=round(min(g.distance(q) for key,g in shapes.items() if key!=r['id']),3))
    out[slug] = dict(scene=sha(pack/name), points=observations, eligible=tally)
assert sum(len(out[s]['points']) for s in slugs) == 8
print(json.dumps(out,sort_keys=True,indent=2))
