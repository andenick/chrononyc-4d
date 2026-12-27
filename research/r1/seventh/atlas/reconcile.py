"""Replay the dated municipal record checks from a private local cache. No network."""
import csv
import hashlib
import json
import sys
from math import dist as delta
from collections import defaultdict
from pathlib import Path

from pyproj import Transformer
from shapely import from_wkt, transform
from shapely.geometry import Point, Polygon, shape
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
CACHE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(exist_ok=True)
utm = Transformer.from_crs(4326, 32618, always_xy=True).transform
trial = Transformer.from_crs(2263, 32618, always_xy=True).transform
receipts = {r['key']: r for r in json.loads((HERE / 'receipts.json').read_text())}


def load(key):
    buf = (CACHE / key).read_bytes()
    if hashlib.sha256(buf).hexdigest() != receipts[key]['sha256']:
        raise ValueError('Digest changed for ' + key)
    return json.loads(buf)


def table(key, rows):
    with (OUT / (key + '.csv')).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def keyed(key):
    rows = load(key)
    index = {row['globalid']: row for row in rows}
    assert len(index) == len(rows)
    return index


def point(row):
    return Point(*utm(*row.get('geometry', row.get('location'))['coordinates']))


def attrs(row):
    if row.get('longitude') and row.get('latitude'):
        return Point(*utm(float(row['longitude']), float(row['latitude'])))


def date(row, key):
    return row.get(key, '')[:10]


def ids(seq):
    return '|'.join(sorted(r['objectid'] for r in seq))


def dist(p, q):
    if p is not None and q is not None:
        return round(p.distance(q), 2)


lines = defaultdict(list)
for detail in load('DETAILS'):
    lines[detail['work_order_id']].append(detail)
removal_lines = defaultdict(list)
for detail in load('REMOVALS'):
    removal_lines[detail['work_order_id']].append(detail)
beds, roads, removals = [], [], []
for area, slug in [('MN', 'union_square'), ('QN', 'astoria_33_31')]:
    district = json.loads((HERE.parents[2] / 'expansion' / (slug + '.json')).read_text())
    origin = Point(*utm(*district['center']))
    if area == 'MN':
        park = unary_union([Polygon(f['geom'][0], f['geom'][1:]) for f in district['features']
                            if f['kind'] == 'park' and 'M089' in f['id']])
        active = unary_union([transform(shape(r["shape"]), utm, interleaved=False) for r in load('ACT')])
        print('M089 area in acres', park.area / 4046.8564224, active.area / 4046.8564224)
    trees = keyed('TP' + area)
    spaces = keyed('SPACE' + area)
    inspections = keyed('INSP' + area)
    census = load('C15' + area)
    for _, order in sorted(keyed('ORDER' + area).items()):
        ins = inspections.get(order.get('inspectionglobalid'), {})
        space = spaces.get(ins.get('plantingspaceglobalid'), {})
        old = trees.get(ins.get('treepointglobalid'), {})
        if 'Removal' in order.get('wotype',''):
            items = removal_lines[order['objectid']]
            removals.append(dict(area=area,order=order['objectid'],type=order['wotype'],
                                 status=order['wostatus'],closed=date(order, 'closeddate'),
                                 actual_finish=date(order,'actualfinishdate'),
                                 inspection=ins.get('objectid'),space=space.get('objectid'),
                                 inspected_tp=old.get('objectid'),species=old.get('genusspecies'),
                                 structure=old.get('tpstructure'),
                                 transactions='|'.join(sorted(r['transaction_id'] for r in items))))
        if not order.get('wotype','').startswith('Tree Plant'):
            continue
        site = [t for t in trees.values() if space and t.get('plantingspaceglobalid') == space['globalid']]
        items = lines[order['objectid']]
        # Only same-contract, positive single-tree transactions support a date comparison.
        evidence = [r for r in items if 'PROCURED STREET TREES' in r['line_item_description']
                    and r['contract_number'] == order.get('wocontract')
                    and r['unit_of_measure'] == 'EA' and float(r['units_used']) == 1]
        matches = [(r, t) for r in evidence for t in site
                   if date(t, 'planteddate') and date(r, 'transaction_date') == date(t, 'planteddate')]
        detail, candidate = matches[0] if len(matches)==1 and order['wostatus']!='Cancel' else ({}, {})
        p = point(space) if space else None
        local = Point(p.x-origin.x, p.y-origin.y) if space else None
        near = min(census, key=lambda r: p.distance(attrs(r))) if space else {}
        beds.append(dict(area=area, order=order['objectid'], status=order['wostatus'],
                         type=order['wotype'], contract=order.get('wocontract'),
                         opened=date(order, 'createddate'), closed=date(order, 'closeddate'),
                         inspection=ins.get('objectid'), inspected_tp=old.get('objectid'),
                         space=space.get('objectid'), site=space.get('pssite'),
                         order_physical=order.get('physicalid'), space_physical=space.get('physicalid'),
                         site_points=ids(site), positive_lines=len(evidence), match_count=len(matches),
                         transaction=detail.get('transaction_id'), matched_tp=candidate.get('objectid'),
                         matched_date=date(candidate, 'planteddate'), species=candidate.get('genusspecies'),
                         structure=candidate.get('tpstructure'), order_conflict_m=dist(point(order),attrs(order)),
                         order_to_space_m=dist(point(order),p),
                         space_to_tp_m=dist(p,point(candidate)) if candidate else None,
                         space_e=round(local.x,2) if local else None, space_n=round(local.y,2) if local else None,
                         in_M089=park.covers(local) if area=='MN' and local else None,
                         nearest_c15=near.get('tree_id'), census_m=dist(p,attrs(near))))
    key = 'NODES' if area=='QN' else 'RESURFACEMN'
    for n, row in enumerate(load(key), 1):
        if area=='MN' and 'UNION SQUARE' not in row.get('location_on_street',''):
            continue
        geom = transform(from_wkt(row["location_wkt"]), trial, interleaved=False)
        roads.append(dict(source=key,row=n,project=row['project_id'],status=row['project_status'],
                          segment=row.get('location_segment_id'),node=row.get('location_node_id'),
                          street=row['location_on_street'],start=row.get('location_from_street'),
                          end=row.get('location_to_street'),
                          mill_start=date(row,'location_actual_milling_start_date'),
                          mill_end=date(row,'location_actual_milling_end_date'),
                          pave_start=date(row,'location_actual_paving_start_date'),
                          pave_end=date(row,'location_actual_paving_end_date'),
                          trial_center_m=dist(origin,geom)))
table('planting', beds)
table('removals',removals)
table('paving', roads)

# Second test uses the wider frozen R1G 2015 windows. Keep every later event.

survey = json.loads((HERE.parent / 'trees' / 'receipts.json').read_text())['areas']
collisions = []
for area, slug in [('MN','union_square'), ('QN','astoria_33_31')]:
    buf = (Path(sys.argv[3]) / slug / '2015.json').read_bytes()
    ref = survey[slug]['surveys']['2015']
    if hashlib.sha256(buf).hexdigest() != ref['sha256']:
        raise ValueError('Census digest changed for ' + slug)
    census = json.loads(buf)
    points = load('FULL' + area)
    dated = [(t,utm(*t['location']['coordinates'])) for t in points if t.get('planteddate')]
    print(area, len(census), len(points), len(dated))
    for r in census:
        c = utm(float(r['longitude']),float(r['latitude']))
        for t,p in dated:
            d = delta(p,c)
            if d >= 0.1 or date(t,'planteddate') <= date(r,'created_at'):
                continue
            a = r.get('spc_latin','').split()
            b = t.get('genusspecies','').split()
            flag = 'missing_taxon' if not a or not b else (
                'different_genus' if a[0]!=b[0] else
                'different_epithet' if a[:2]!=b[:2] else 'similar_name')
            collisions.append(dict(area=area,census=r['tree_id'],recorded=date(r,'created_at'),
                                   status=r['status'],census_taxon=r.get('spc_latin'),
                                   lon=r['longitude'],lat=r['latitude'],tp=t['objectid'],
                                   planted=date(t,'planteddate'),species=t.get('genusspecies'),
                                   structure=t.get('tpstructure'),separation_m=round(d,6),flag=flag))
table('reuse', sorted(collisions,key=lambda r:(r['area'],int(r['census']),r['planted'])))
