"""Find which R1 records have any base imagery beneath them.

Geometric intersection alone cannot show whether a historical image actually
depicts the subject. Opaque scan damage is independent of these edge checks.
"""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path

from shapely import Point, Polygon, box, union_all

AREAS=('charlotte_st','eastern_pkwy','union_square','astoria_33_31')


def rows(root):
    for slug in AREAS:
        path=root/'review'/slug/'scene.json'
        scene=json.loads(path.read_bytes())
        bounds=box(*scene['box'])
        for obj in scene['records']:
            if 'point' in obj:
                geometry=Point(obj['point'])
            else:
                parts=[Polygon(shell,holes) for shell,*holes in obj['parts']]
                if any(not shape.is_valid for shape in parts):
                    raise ValueError(obj['id'])
                geometry=union_all(parts)
            coverage='inside' if bounds.covers(geometry) else 'outside' if bounds.disjoint(geometry) else 'edge'
            portion=None if geometry.area==0 else round(geometry.intersection(bounds).area/geometry.area,6)
            x0,y0,x1,y1=geometry.bounds
            w,s,e,n=scene['box']
            yield dict(area=slug,id=obj['id'],bin=obj.get('bin'),label=obj['name'],kind=obj['kind'],
                       extent=coverage,overlap_fraction=portion,
                       west_needed_m=round(max(0,w-x0),2),south_needed_m=round(max(0,s-y0),2),
                       east_needed_m=round(max(0,x1-e),2),north_needed_m=round(max(0,y1-n),2),
                       historical_match='unverified')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('report',type=Path)
    args=cli.parse_args()
    records=list(rows(args.root))
    if len(records)!=1391 or len({(r['area'],r['id']) for r in records})!=len(records):
        raise ValueError('Reconcile the inventory')
    for slug in AREAS:
        subset=[r for r in records if r['area']==slug]
        print(slug,Counter(r['extent'] for r in subset),{key:max(r[key] for r in subset)
            for key in records[0] if key.endswith('_needed_m')})
    with args.report.open('w',newline='',encoding='utf8') as stream:
        table=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
        table.writeheader()
        table.writerows(records)
