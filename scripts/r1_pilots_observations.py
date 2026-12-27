"""Optional: print a candidate NYC Open Data receipt for manual comparison. No authenticated calls."""
from datetime import datetime, timezone
from hashlib import sha256
import json

import requests

QUERIES = {
    '5zhs-2jue': ('bin,the_geom,construction_year,height_roof,geom_source,base_bbl,mappluto_bbl,last_edited_date',
                  "bin='2010282'"),
    '64uk-42ks': ('address,bbl,block,lot,numfloors,yearbuilt,yearalter1,yearalter2,longitude,latitude',
                  'bbl in (2029660032,2029770020)'),
    'uf93-f8nk': ('house_number,street_name,bin,the_geom,address_status', "bin='2010282'"),
    'ipkp-snf6': ('bin,construction_year,demolition_year,base_bbl',
                  "bin='2010282' OR base_bbl='2029660032' OR base_bbl='2029770020'"),
    'qexa-qpj6': ('scen_lm_na,lp_number,desdate', "upper(scen_lm_na) like '%PROSPECT%' OR lp_number='LP-00902'"),
    '6rrm-vxj9': ('name,parkname,shape,number,location,dedicated,architect,installation',
                  'within_circle(shape,40.67238,-73.96985,250)'),
}


def capture():
    receipt = {}
    for source,(fields,where) in QUERIES.items():
        url = f'https://data.cityofnewyork.us/resource/{source}.json'
        response = requests.get(url, params={'$select':fields, '$where':where, '$limit':100}, timeout=20)
        response.raise_for_status()
        rows = response.json()
        if not isinstance(rows,list) or len(rows)>=100:
            raise ValueError(f'Incomplete response for {source}')
        receipt[source] = dict(url=response.url, retrieved_at=datetime.now(timezone.utc).isoformat(),
                               response_sha256=sha256(response.content).hexdigest(), rows=rows,
                               export_allowed_public_tiles=False)
    return receipt


if __name__=='__main__':
    print(json.dumps(capture(),sort_keys=True,indent=2))
