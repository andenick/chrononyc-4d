"""Offline R1D reconciliation, with optional full replay of the 22 survey payloads."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from pyproj import Transformer
from shapely import STRtree, box
from shapely.geometry import LineString, Polygon, Point

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
EXPANSION = REPO/'research/expansion'
AREAS = json.loads((EXPANSION/'areas.json').read_text())
TO_UTM = Transformer.from_crs(4326,32618,always_xy=True)
REASONS = {
    'building':'included_current_inventory',
    'historic':'included_retired_inventory',
    'monument':'included_modern_point',
    'park':'excluded_context_park_boundary',
    'rail':'excluded_context_unresolved_structure',
    'street':'excluded_context_street_axis',
    'openstreet':'excluded_context_program',
    'entrance':'excluded_context_station_access',
}
SERVED = {'building','historic','monument'}
POINTS = {'monument','entrance'}
LINES = {'street','openstreet'}


def signature(g):
    return hashlib.sha256(json.dumps(g,separators=(',',':')).encode()).hexdigest()


def geometry(r):
    c = r['geom']
    if r['kind'] in POINTS:
        return Point(c)
    if r['kind'] in LINES:
        return LineString(c)
    return Polygon(c[0], c[1:])


def frame(g, window):
    return 'inside' if window.covers(g) else ('outside' if window.disjoint(g) else 'edge')


def assemble_receipts(area, source, cache):
    slug = source['slug']
    counts = Counter(f['source'] for f in source['features'])
    out = {}
    for code,snapshot in source['snapshots'].items():
        out[code] = dict(features=counts[code],sha256=snapshot['sha256'])
        if cache:
            packet = json.loads((cache/f'{slug}-{code}.json').read_text())
            assert hashlib.sha256(packet['payload'].encode()).hexdigest() == snapshot['sha256']
            out[code]['source_rows'] = len(json.loads(packet['payload']))
    if cache:
        sys.path.insert(0,str(REPO/'scripts'))
        from assemble_expansion import assemble
        assert assemble(cache,area) == source, 'Survey replay drift'
    return out


def links(slug, features, shapes):
    """Keep every ID. Distinguish repeated identifiers, geometry and intersecting states."""
    pairs = defaultdict(set)
    for field in ['bin','bbl','part']:
        buckets = defaultdict(list)
        for i,r in enumerate(features):
            key = r['id'].rsplit('-',1)[0] if field=='part' else r.get(field)
            if key:
                buckets[key].append(i)
        for cluster in buckets.values():
            for pair in combinations(cluster,2):
                pairs[pair].add('shared_'+field if field!='part' else 'multipart')
    tree = STRtree(shapes)
    for i,g in enumerate(shapes):
        for j in tree.query(g):
            if i>=j:
                continue
            a,b = features[i], features[j]
            h = shapes[j]
            if g.equals(h):
                pairs[(i,j)].add('equal_geometry')
            if a['kind'] in ('building','historic') and b['kind'] in ('building','historic'):
                overlap = g.intersection(h).area
                if overlap > 0.01:
                    same = a['kind']==b['kind']
                    pairs[(i,j)].add('same_layer_overlap' if same else 'cross_epoch_overlap')
    flags = defaultdict(set)
    records = []
    for (i,j), categories in sorted(pairs.items()):
        a,b = features[i],features[j]
        g,h = shapes[i],shapes[j]
        same_domain = g.area>0 and h.area>0
        measure = g.intersection(h).area if same_domain else None
        for k in [i,j]:
            flags[k].update(categories)
        records.append(dict(area=slug,id_a=a['id'],id_b=b['id'],relations='|'.join(sorted(categories)),
            distance_m=round(g.distance(h),4),
            overlap_m2=round(measure,4) if same_domain else '',
            iou=round(measure/(g.area+h.area-measure),6) if same_domain else ''))
    return flags,records


def ledger(area, review, cache):
    slug = area['slug']
    raw = EXPANSION/f'{slug}.json'
    built = review/slug/'scene.json'
    source = json.loads(raw.read_text())
    scene = json.loads(built.read_text())
    sources = assemble_receipts(area,source,cache)
    origin = TO_UTM.transform(*area['center'])
    assert scene['crs']==32618 and scene['prior_box']==source['box'] and not scene['public']
    assert all(abs(world-local-origin[k%2])<.0001 for k,(world,local) in enumerate(zip(scene['extent'],scene['box'])))
    original,current = box(*source['box']),box(*scene['box'])
    features = sorted(source['features'],key=lambda r:r['id'])
    rows = {r['id']:r for r in scene['records']}
    assert len(features)==len({f['id'] for f in features})
    assert len(rows)==len(scene['records'])
    assert set(rows)=={f['id'] for f in features if f['kind'] in SERVED}
    shapes = list(map(geometry,features))
    assert all(g.is_valid and not g.is_empty for g in shapes)
    flags,pairs = links(slug,features,shapes)
    inventory = []
    for i,(r,g) in enumerate(zip(features,shapes)):
        kind = r['kind']
        served = rows.get(r['id'])
        prior,now = frame(g,original),frame(g,current)
        if served:
            expected = {k:v for k,v in r.items() if k!='geom'}
            expected['prior'] = prior
            if kind=='monument':
                expected['point'] = r['geom']
            else:
                expected['parts'] = [r['geom']]
            if r.get('bin')=='4430932':
                expected['name'] = '32-17 31 AVE / 30-98 33 ST'
                flags[i].add('address_alias_relabel')
            assert served==expected, (r['id'],set(served)^set(expected))
            assert current.contains_properly(g)
            for year,mask in scene['masks'].items():
                if r['id'] in mask['affected']:
                    flags[i].add('scan_gap_'+year)
            if kind in ('building','historic'):
                if not r.get('built'):
                    flags[i].add('missing_year')
                if r.get('built')==1924:
                    flags[i].add('unresolved_1924')
                if kind=='historic' and (not r.get('end') or not r.get('built') or r['end']-r['built']<=1):
                    flags[i].add('no_strict_interior_year')
                if not r.get('bin'):
                    flags[i].add('missing_bin')
                if not r.get('height'):
                    flags[i].add('missing_height')
                if r.get('bin')=='1017788':
                    flags[i].add('extension_hold_through_1955')
        if kind in POINTS:
            anchor = g
        elif kind in LINES:
            anchor = g.interpolate(.5,normalized=True)
        else:
            anchor = g.representative_point()
        record = dict(area=slug,id=r['id'],kind=kind,source=r['source'],name=r['name'],
            bin=r.get('bin',''),bbl=r.get('bbl',''),x_m=round(anchor.x,4),y_m=round(anchor.y,4))
        record.update(dict(zip(['west_m','south_m','east_m','north_m'],map(lambda z:round(z,4),g.bounds))))
        record.update(prior=prior,current=now,served='yes' if served else 'no',reason=REASONS[kind],
            geometry_sha256=signature(r['geom']),served_name=served['name'] if served else '',
            flags='|'.join(sorted(flags[i])))
        inventory.append(record)
    summary = dict(origin_utm_m=origin,source_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),
        scene_sha256=hashlib.sha256(built.read_bytes()).hexdigest(),sources=sources,
        rows=len(inventory),served=len(rows),kinds=Counter(r['kind'] for r in inventory),
        excluded_current=Counter(r['current'] for r in inventory if r['served']=='no'),
        exclusions=Counter(r['kind'] for r in inventory if r['served']=='no'),
        linked_pairs=Counter(tag for r in pairs for tag in r['relations'].split('|')),
        flagged_rows=Counter(tag for r in inventory for tag in r['flags'].split('|') if tag))
    return inventory,pairs,summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('review',type=Path)
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--out',type=Path,default=ROOT)
    args = parser.parse_args()
    records,pairs,stats = [],[],{}
    for area in AREAS:
        observations,links_found,stats[area['slug']] = ledger(area,args.review,args.cache)
        records.extend(observations)
        pairs.extend(links_found)
    args.out.mkdir(exist_ok=True,parents=True)
    for name,entries in [('inventory',records),('duplicates',pairs)]:
        with (args.out/(name+'.csv')).open('w') as handle:
            writer=csv.DictWriter(handle,fieldnames=entries[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(entries)
    (args.out/'summary.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main()
