"""Check existing R1H plan frames and first R1I overlay dimensions, not image registration."""
from pathlib import Path
import argparse
import json

from PIL import Image
from shapely import Point, transform
from shapely.geometry import shape
from acquire import AREAS, HERE, digest
from extract import frame

RESULTS = json.loads((HERE/'results.json').read_text())


def inspect(folder, prior, first, slug):
    d = prior/slug
    photos = []
    for row in json.loads((d/'frames.json').read_bytes()):
        if row['role'] != 'photo':
            continue
        img = d/row['frame']
        assert digest(img.read_bytes()) == row['sha256']
        with Image.open(img) as im:
            assert im.size == (900,560)
        assert row['slug']==slug and not row['accepted']
        assert row['trees']==row['buildings']==row['intensity']==0
        assert row['draws']==1 and not row['casts']
        assert abs(2/row['projection'][0] - AREAS[slug]['poses']['plan']['span'])<1e-5
        photos.append(dict(year=row['photo'],file=img.name,sha256=row['sha256']))
    assert [r['year'] for r in photos] == ['1924','1951','1996','2024']
    report = {'prior':photos, 'first':[]}
    for version in ("new", "phone"):
        img = first/(slug+'-'+version+'.jpg')
        with Image.open(img) as im:
            assert im.width == (1380 if version == 'new' else 320)
            size=im.size
        report['first'].append(dict(file=img.name,dimensions=size,sha256=digest(img.read_bytes())))
    if slug=='astoria_33_31':
        pt = RESULTS[slug]['cameras']['study']
        survey = RESULTS[slug]['ramps']['controls']
        f,_ = frame(AREAS[slug])
        distances = {}
        for feat in json.loads((folder/(slug+'-ramps.geojson')).read_bytes())['features']:
            sid = feat['properties']['source_id']
            if not any(c['id']==sid for c in survey):
                continue
            geo = transform(shape(feat['geometry']),f,interleaved=False)
            m = geo.distance(Point(pt['x'],pt['y']))
            distances[sid] = {'distance_m':round(m,3), 'px_at_272':round(m*272/220,2),
                              'px_at_418':round(m*418/220,2)}
        assert len(distances)==8
        report['nominal_plan_separation_from_study'] = distances
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('prior',type=Path)
    parser.add_argument('first',type=Path)
    args=parser.parse_args()
    print(json.dumps({slug:inspect(args.scratch,args.prior,args.first,slug) for slug in AREAS},indent=2))
