"""Supplementary modern street measurements. No surface fitting, routing or historical inference."""
import argparse
from base64 import b64decode
import json
from pathlib import Path

import numpy as np
from shapely import transform
from shapely.geometry import shape

from acquire import AREAS, HERE, digest
from extract import CLIP, frame, read


def sensitivity(root):
    slug = 'eastern_pkwy'
    fwd, _ = frame(AREAS[slug])
    row, = (r for r in read(root,slug+'-sidewalk') if r['source_id'].removesuffix('.0')=='19380004262')
    whole = transform(shape(row['the_geom']),fwd,interleaved=False)
    assert not whole.is_valid
    fragment = whole.intersection(CLIP)
    assert fragment.is_valid
    hits = [r['rampid'] for r in read(root,slug+'-ramp')
            if fragment.covers(transform(shape(r['the_geom']),fwd,interleaved=False))]
    return dict(id=row['source_id'],area_m2=round(fragment.area,3),ramp_hits=hits,excluded=True)


def grade(area, survey):
    raw = b64decode(survey['payload'],validate=True)
    assert digest(raw)==survey['sha256']
    points = np.frombuffer(raw,'<i2').reshape(-1,3)[:survey['ground']].astype(float)/100
    points += [*area['anchor'], survey['base']]
    rows, residuals = [], []
    for r in area['streets']:
        if r['kind']!='elevation':
            continue
        xy = np.asarray(r['paths'][0][0])
        z = points[np.sum((points[:,:2]-xy)**2,axis=1)<=1.5**2,2]
        row = dict(id=r['id'],n=len(z))
        if len(z)>=5:
            lo,typical,hi = np.percentile(z,[10,50,90])
            diff = float(r['ft']*1200/3937-typical)
            residuals.append(diff)
            row.update(spot_ft=r['ft'],median_m=round(float(typical),4),delta_m=round(diff,4),
                       spread_m=round(float(hi-lo),4),flag=abs(diff)>.25 or float(hi-lo)>.20+1e-9)
        rows.append(row)
    errors=np.abs(residuals)
    stats=dict(available=len(rows),tested=len(residuals),missing=len(rows)-len(residuals),
               flagged=sum(bool(r.get('flag')) for r in rows))
    if len(errors):
        stats.update(median_delta_m=round(float(np.median(residuals)),4),
                     median_abs_m=round(float(np.median(errors)),4),max_abs_m=round(float(errors.max()),4))
    return dict(stats=stats,measurements=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('packet',type=Path)
    args=parser.parse_args()
    payload=args.packet.read_bytes()
    pins=json.loads((HERE/'../view/inputs.json').read_bytes())
    assert digest(payload)==pins['payload']
    source=json.loads(payload)
    assert not any(source[k] for k in ['preview','public','accepted'])
    output=dict(payload=pins['payload'],sensitivity=sensitivity(args.scratch),areas={})
    for slug in AREAS:
        area=source['areas'][slug]
        assert area['wgs84']==AREAS[slug]['wgs84']
        output['areas'][slug]={key:grade(area,area['surveys'][key]) for key in ('9306','4920')}
    print(json.dumps(output,indent=2,allow_nan=False))
