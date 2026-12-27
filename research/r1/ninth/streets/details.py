"""Check supplementary records, preserve negative results and emit private WGS84 plaza polygons."""
import argparse
import json
from pathlib import Path
from shapely import Point, transform
from shapely.geometry import shape, mapping
from shapely.geometry.polygon import orient

from acquire import AREAS, HERE, digest
from extract import frame, parts, CLIP
from supplement import MORE

PINS = json.loads((HERE/'supplement-receipts.json').read_text())
RESULTS = json.loads((HERE/'results.json').read_text())


def analyze(root):
    records = {}
    for pin in PINS:
        source = (root/pin['id']).read_bytes()
        assert digest(source) == pin['sha256'], pin['id']
        if not pin['id'].endswith('.xlsx'):
            records[pin['id']] = json.loads(source)
    for kind, dataset in MORE.items():
        agency = 'OTI' if kind == 'plaza' else 'DOT'
        meta = records['metadata-'+kind]
        assert meta['id'] == dataset and agency in meta['attribution'] and meta['provenance'] == 'official'
    summary = {}
    for slug, site in AREAS.items():
        forward, inverse = frame(site)
        cameras = RESULTS[slug]['cameras']
        features, out = [], {}
        for kind, dataset in MORE.items():
            name = slug+'-'+kind
            raw = records[name]
            assert len(raw) == int(records[name+'-count'][0]['total']) < 1000
            matches = []
            for row in raw:
                data = row['wkt_geometry' if kind == 'raised' else 'the_geom']
                geo = transform(shape(data),forward,interleaved=False)
                assert not geo.is_empty and geo.is_valid
                if kind == 'plaza':
                    assert row['status'] in ('New','Updated','Unchanged') and row['sub_code']=='600000'
                    assert geo.geom_type in ('Polygon','MultiPolygon')
                    sid = row['source_id'].removesuffix('.0')
                    key = digest(json.dumps(data,sort_keys=True).encode())[:16]
                    for seq, poly in enumerate(parts(geo.intersection(CLIP),'Polygon')):
                        ident = f'{dataset}-{sid}-{key}-{seq}'
                        props = dict(kind=kind,id=ident,source=dataset,source_id=sid,subtype=row['sub_code'])
                        exported = transform(orient(poly,1),inverse,interleaved=False)
                        assert poly.is_valid and exported.is_valid
                        assert poly.hausdorff_distance(transform(exported,forward,interleaved=False)) < .01
                        features.append(dict(type='Feature',id=ident,properties=props,geometry=mapping(exported)))
                    match = dict(source_id=sid,contains=[k for k,v in cameras.items() if geo.covers(Point(v['x'],v['y']))])
                    match['boundary_m'] = {k:round(geo.boundary.distance(Point(v['x'],v['y'])),3) for k,v in cameras.items()}
                else:
                    assert kind in ('leading','accessible') and geo.geom_type=='Point'
                    label = row.get('location') or row['main_street']+' / '+row['cross_stree']
                    match = dict(location=label,installed=(row.get('date_insta') or row['install_da'])[:10])
                match['distance_m'] = {k:round(geo.distance(Point(v['x'],v['y'])),3) for k,v in cameras.items()}
                matches.append(match)
            out[kind] = matches
        assert len(set(f['id'] for f in features)) == len(features)
        collection = dict(type='FeatureCollection',features=sorted(features,key=lambda f:f['id']))
        payload = (json.dumps(collection,separators=(',',':'),allow_nan=False)+'\n').encode()
        file = root/(slug+'-plazas.geojson')
        file.write_bytes(payload)
        out['hashes'] = {file.name:digest(payload)}
        summary[slug] = out
    return summary


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    root = parser.parse_args().scratch.resolve()
    assert not root.is_relative_to(HERE.parents[3])
    print(json.dumps(analyze(root),indent=2))
