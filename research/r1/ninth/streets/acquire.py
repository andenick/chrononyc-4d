"""Bounded NYC Open Data reads to a private evidence cache. No uploads."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import requests
from urllib.parse import urlsplit
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / 'protocol.json').read_text())
AREAS = json.loads((HERE / '../../eighth/light/observations.json').read_text())['areas']
NYC = 'https://data.cityofnewyork.us'
DATASETS = PLAN['inputs']
LIMIT = 3_000_000


def url(path, **params):
    return requests.Request('GET', NYC + path, params={'$'+k: v for k, v in params.items()}).prepare().url


def requests_for(key, resource):
    yield 'metadata-'+key, url('/api/views/'+resource+'.json')
    for slug, site in AREAS.items():
        lat, lon = site['wgs84'][1], site['wgs84'][0]
        inv = Transformer.from_crs(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m',
                                   4326, always_xy=True)
        corners = [inv.transform(i,j) for i in (-142,142) for j in (-142,142)]
        left, right = min(x for x,y in corners), max(x for x,y in corners)
        bottom, top = min(y for x,y in corners), max(y for x,y in corners)
        ring = [(left,bottom),(left,top),(right,top),(right,bottom),(left,bottom)]
        wkt = ','.join(f'{x:.8f} {y:.8f}' for x,y in ring)
        path = '/resource/'+resource+'.json'
        geometry = 'wkt_geometry' if key=='raised' else 'the_geom'
        where = "intersects("+geometry+",'POLYGON(("+wkt+"))')"
        select = 'the_geom,rampid,cornerid,ramp_onstr,stname1,stname2,geocyclora,ramp_length' if key == 'ramp' else '*'
        yield slug+'-'+key, url(path, select=select, where=where, limit=1000)
        yield slug+'-'+key+'-count', url(path, select='count(*) as total', where=where)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def fetch(task):
    folder, name, query = task
    target = folder/name
    log = folder/(name+'.receipt')
    if target.exists() and log.exists():
        prev = json.loads(log.read_text())
        if prev['url'] == query and prev['sha256'] == digest(target.read_bytes()):
            return prev
    entry = dict(id=name, url=query, sha256=None)
    for _ in range(2):
        entry['utc'] = datetime.now(timezone.utc).isoformat()
        try:
            with requests.get(query, stream=True, timeout=25, allow_redirects=False) as resp:
                entry['status'] = resp.status_code
                if resp.status_code == 303 and name.endswith('.xlsx'):
                    link = resp.headers['Location']
                    host = entry['redirect_host'] = urlsplit(link).hostname
                    if urlsplit(link).scheme == 'https' and host == 'sa-core-blob-storage-us-east-1-fedramp-prod.s3-fips.us-east-1.amazonaws.com':
                        query = link
                        continue
                if resp.status_code != 200:
                    entry['error'] = 'HTTP '+str(resp.status_code)
                    if resp.status_code < 500:
                        break
                    continue
                data = bytearray()
                for chunk in resp.iter_content(32768):
                    data.extend(chunk)
                    if len(data) > LIMIT or sum(p.stat().st_size for p in folder.iterdir())+len(data)>100_000_000:
                        raise ValueError('size limit')
                if name.endswith('.xlsx'):
                    if data[:2]!=b'PK':
                        raise ValueError('invalid dictionary')
                    doc = {'name':name}
                else:
                    doc = json.loads(data)
                entry.update(sha256=digest(data), size=len(data))
                entry.pop('error',None)
                target.write_bytes(data)
                print(name,len(data),len(doc) if isinstance(doc,list) else doc.get('name'), flush=True)
                break
        except (requests.RequestException, ValueError) as exc:
            entry['error'] = type(exc).__name__
            if isinstance(exc, ValueError):
                break
        time.sleep(1)
    log.write_text(json.dumps(entry,indent=2)+'\n')
    return entry


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    opts = parser.parse_args()
    root = opts.scratch.resolve()
    assert not root.is_relative_to(HERE.parents[3])
    root.mkdir(exist_ok=True, parents=True)
    tasks = [(root, name, query) for key, resource in DATASETS.items()
             for name, query in requests_for(key,resource)]
    tasks.append((root,'crosswalk-catalog',
                  'https://api.us.socrata.com/api/catalog/v1?domains=data.cityofnewyork.us&q=crosswalk&limit=20'))
    with ThreadPoolExecutor(max_workers=3) as workers:
        receipts = list(workers.map(fetch,tasks))
    (root/'receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
    print([r['id'] for r in receipts if not r['sha256']])
