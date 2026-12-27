"""Derive clipped private WGS84 street overlays from hash-checked municipal responses."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from pyproj import Transformer
from shapely import box, is_valid_reason, transform
from shapely.geometry import shape, mapping
from shapely.geometry.polygon import orient

from acquire import AREAS, DATASETS, HERE, digest

TYPES = dict(curb='LineString', roadbed='Polygon', sidewalk='Polygon', ramp='Point', elevation='Point')
CLIP = box(-140, -140, 140, 140)
SOURCES = {i['id']:i for i in json.loads((HERE/'receipts.json').read_bytes())}


def read(folder, name):
    data = (folder/name).read_bytes()
    if digest(data) != SOURCES[name]['sha256']:
        raise ValueError('Response changed: '+name)
    return json.loads(data)


def frame(site):
    lon, lat = site['wgs84']
    local = f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m'
    return (Transformer.from_crs(4326, local, always_xy=True).transform,
            Transformer.from_crs(local, 4326, always_xy=True).transform)


def parts(geom, target):
    if geom.is_empty:
        return
    if geom.geom_type == target:
        yield geom
    elif hasattr(geom,'geoms'):
        for member in geom.geoms:
            yield from parts(member,target)


def extract(folder, slug):
    forward, back = frame(AREAS[slug])
    layers, stats = defaultdict(list), {}
    for kind, dataset in DATASETS.items():
        agency = 'Department of Transportation' if kind=='ramp' else 'Office of Technology and Innovation'
        meta = read(folder, 'metadata-'+kind)
        assert meta["id"]==dataset and agency in meta["attribution"] and meta["provenance"]=="official"
        name = slug+'-'+kind
        rows = read(folder, name)
        assert len(rows)==int(read(folder, name+'-count')[0]['total'])<1000
        rejected, counts, ids = [], Counter(), Counter()
        for row in rows:
            source_id = str(row['rampid'] if kind=='ramp' else row['source_id']).removesuffix('.0')
            ids[source_id] += 1
            if kind=='elevation' and row['sub_code']!='300000':
                counts['other_subtype'] += 1
                continue
            if kind!='ramp' and row['status'] not in ('Unchanged','New','Updated'):
                raise ValueError('Unapproved status')
            geom = shape(row['the_geom'])
            if not geom.is_valid or geom.is_empty:
                rejected.append(dict(id=source_id, reason=is_valid_reason(geom)))
                continue
            assert geom.geom_type in (TYPES[kind], 'Multi'+TYPES[kind])
            inside = transform(geom,forward,interleaved=False).intersection(CLIP)
            clipped = list(parts(inside,TYPES[kind]))
            counts['inside' if clipped else 'outside'] += 1
            key = digest(json.dumps(row['the_geom'],sort_keys=True).encode())[:16]
            for seq, part in enumerate(clipped):
                if part.geom_type=='Polygon':
                    part = orient(part,sign=1)
                exported = transform(part,back,interleaved=False)
                assert part.is_valid and exported.is_valid
                assert part.hausdorff_distance(transform(exported, forward,interleaved=False)) < .01
                ident = f'{dataset}-{source_id}-{key}-{seq}'
                props = dict(kind=kind,id=ident,source=dataset,source_id=source_id)
                if kind=='ramp':
                    props.update(corner=row.get('cornerid'),survey=(row.get('geocyclora') or '')[:10])
                else:
                    props.update(subtype=row['sub_code'])
                if kind=='elevation':
                    props.update(raw_elevation=row['elevation'])
                feature = dict(type='Feature',id=ident,geometry=mapping(exported),properties=props)
                layers[kind].append(feature)
        stats[kind] = dict(rows=len(rows), rejected=rejected, parts=len(layers[kind]),
                           repeated_ids={k:v for k,v in ids.items() if v>1},**counts)
    hashes = {}
    for suffix, kinds in [('',('curb','sidewalk','roadbed')),('-ramps',('ramp',)),('-spots',('elevation',))]:
        features = sorted([entry for k in kinds for entry in layers[k]], key=lambda f:f['id'])
        assert features and len(set(f['id'] for f in features)) == len(features)
        collection = dict(type='FeatureCollection',features=features)
        payload = (json.dumps(collection,separators=(',',':'),allow_nan=False)+'\n').encode()
        file = folder/(slug+suffix+'.geojson')
        file.write_bytes(payload)
        hashes[file.name] = digest(payload)
    return dict(wgs84=AREAS[slug]['wgs84'],stats=stats,hashes=hashes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    root = parser.parse_args().scratch.resolve()
    assert not root.is_relative_to(HERE.parents[3])
    print(json.dumps({slug:extract(root,slug) for slug in AREAS}, indent=2))
