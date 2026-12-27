"""Optional read-only NYC Open Data receipt refresh. Redirect stdout to a new location."""
import csv
import datetime
import hashlib
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]


def capture(extents):
    rows = [r for r in csv.DictReader(extents.open()) if r['kind']=='pilot' and r['extent']!='inside']
    bins = sorted({r['bin'] for r in rows})
    lots = sorted({r['bbl'] for r in csv.DictReader((ROOT/'research/r1/pilots/dossiers.csv').open()) if r['bin'] in bins})
    assert len(bins)==39 and all(i.isdigit() for i in bins+lots)
    queries={
        '5zhs-2jue': ('bin,doitt_id,the_geom,base_bbl,mappluto_bbl,construction_year,height_roof',
                      f'bin in {tuple(bins)}'),
        '64uk-42ks': ('bbl,address,block,lot,bldgclass,landuse,yearbuilt,latitude,longitude,numfloors',
                      f"bbl in ({','.join(lots)}) OR (borough='BK' AND address='35 WASHINGTON AVENUE')"),
        'uf93-f8nk': ('bin,house_number,street_name,post_type,boroughcode,the_geom,address_status',
                      f"bin in {tuple(bins)} OR (boroughcode='3' AND street_name='WASHINGTON' AND house_number='35')"),
    }
    receipt={}
    for source,(fields,where) in queries.items():
        r=requests.get('https://data.cityofnewyork.us/resource/'+source+'.json',
                       params={'$select':fields,'$where':where,'$limit':1000},timeout=20)
        r.raise_for_status()
        data=r.json()
        assert len(data)<1000
        receipt[source]=dict(url=r.url, sha256=hashlib.sha256(r.content).hexdigest(),
                             retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), rows=data,
                             public=False)
    return dict(extents_sha256=hashlib.sha256(extents.read_bytes()).hexdigest(), sources=receipt)


if __name__=='__main__':
    import sys
    print(json.dumps(capture(Path(sys.argv[1])),indent=2,sort_keys=True))
