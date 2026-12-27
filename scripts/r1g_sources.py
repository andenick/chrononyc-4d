"""Acquire or replay the four-area private street-tree evidence packet."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
from time import sleep
import requests

from r1b_tiles import check,digest,ROOT,OUT,HOST,validate
from r1b_epochs import LAYERS,TERMS

FROZEN=ROOT/'research/r1/seventh/trees'
EPOCHS=ROOT/'research/r1/second/epochs/epochs.json'
AREAS={k:v for k,v in json.loads((OUT/'receipts.json').read_bytes())['areas'].items() if k!='separate_3029669'}
DATA={
    1995:('kyad-zm4j','recordid,condition,spc_common,latitude,longitude'),
    2005:('29bw-z7pj','objectid,status,spc_common,latitude,longitude'),
    2015:('uvpi-gqnh','tree_id,status,spc_common,spc_latin,tree_dbh,stump_diam,created_at,latitude,longitude')
}
PHOTOS=(1996,2006,2014,2016,2024)
LIMIT=5000


def query(slug,year,count=False):
    w,s,e,n=AREAS[slug]['wsen']
    code,fields=DATA[year]
    params={'$select':'count(*) as total' if count else fields,
            '$where':f'longitude between {w} and {e} and latitude between {s} and {n}'}
    if not count:
        params.update({'$order':fields.split(',')[0],'$limit':LIMIT})
    return requests.Request('GET',f'https://data.cityofnewyork.us/resource/{code}.json',params=params).prepare().url


def read_source(path,url,fetch,pin=None):
    if fetch and not path.exists():
        for i in range(3):
            try:
                res=requests.get(url,timeout=35)
                res.raise_for_status()
                if path.suffix=='.tile':
                    validate(res.content)
                else:
                    res.json()
                path.write_bytes(res.content)
                break
            except (requests.RequestException,ValueError):
                if i==2:
                    raise
                sleep(1+i)
    body=path.read_bytes()
    sha=digest(body)
    check(pin is None or sha==pin,'Changed '+path.name)
    return body,dict(url=url,sha256=sha,bytes=len(body))


def acquire(cache,prior,fetch):
    check(not cache.resolve().is_relative_to(ROOT),'Keep originals outside the checkout')
    cache.mkdir(parents=True,exist_ok=True)
    old=json.loads((OUT/'receipts.json').read_bytes())
    known={(r['year'],r['x'],r['y']):r for r in old['tiles']}
    sites=json.loads(EPOCHS.read_bytes())
    catalog=(prior/'epochs/catalog').read_bytes()
    check(digest(catalog)==sites['catalog_sha256'],'Catalog mismatch')
    services=json.loads(catalog)['results']
    out=dict(public=False,registered=False,historical_approval=False,terms=TERMS,
             catalog_sha256=digest(catalog),window_sha256=digest((OUT/'receipts.json').read_bytes()),
             metadata={},areas={})
    for y,(code,fields) in DATA.items():
        url=f'https://data.cityofnewyork.us/api/views/{code}.json'
        body,ref=read_source(cache/f'{y}.json',url,fetch)
        meta=json.loads(body)
        check(meta['id']==code and set(fields.split(','))<={c['fieldName'] for c in meta['columns']},'Columns '+str(y))
        out['metadata'][str(y)]=dict(name=meta['name'],**ref)
    for slug,a in AREAS.items():
        dest=cache/slug
        dest.mkdir(exist_ok=True)
        area=out['areas'][slug]=dict(bounds=a['wsen'],origin=a['xyz18_inclusive'][:2],surveys={},photos={})
        for y in DATA:
            body,ref=read_source(dest/f'{y}.json',query(slug,y),fetch)
            count,control=read_source(dest/f'{y}-count.json',query(slug,y,True),fetch)
            rows=json.loads(body)
            check(0<len(rows)==int(json.loads(count)[0]['total'])<LIMIT,'Count drift')
            area['surveys'][str(y)]=dict(**ref,count=len(rows),control=control)
            print(slug,y,len(rows),flush=True)
    for slug,a in AREAS.items():
        dest=cache/slug
        x,y,u,v=a['xyz18_inclusive']
        for yr in PHOTOS:
            base=HOST+LAYERS[yr]+'/MapServer'
            meta,=[r for r in services if r.get('url')==base and r['owner']=='maps.nyc.data'
                   and r['access']=='public' and TERMS in (r.get('licenseInfo') or '')]
            site=sites['sites'][slug]['layers'][str(yr)]
            check(meta['id']==site['catalog_id'],'Unexpected layer')
            pins={(r['x'],r['y']):r for r in site['tiles']}
            def tile(pos):
                i,j=pos
                key=yr,i,j
                url=f'{base}/tile/18/{j}/{i}'
                file=f'{yr}_{i}_{j}.tile'
                if key in known:
                    pin=known[key]
                    path=prior/'tiles'/pin['path']
                elif pos in pins:
                    pin=pins[pos]
                    path=prior/'epochs'/slug/file
                else:
                    pin=None
                    path=dest/file
                check(pin is None or pin['url']==url,'Tile identity')
                body,ref=read_source(path,url,fetch and pin is None,pin and pin['sha256'])
                validate(body)
                return dict(x=i,y=j,prior=bool(pin),**ref)
            with ThreadPoolExecutor(max_workers=4) as pool:
                rows=list(pool.map(tile,[(i,j) for j in range(y,v+1) for i in range(x,u+1)]))
            out['areas'][slug]['photos'][str(yr)]=dict(catalog_id=meta['id'],tiles=rows)
            print(slug,yr,len(rows),flush=True)
    pinned=FROZEN/'receipts.json'
    if pinned.exists():
        before=json.loads(pinned.read_bytes())
        out['acquired_by_utc']=before['acquired_by_utc']
        check(out==before,'Frozen source mismatch')
    else:
        out['acquired_by_utc']=datetime.now(timezone.utc).isoformat()
    (cache/'receipts.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('cache',type=Path)
    cli.add_argument('prior',type=Path)
    cli.add_argument('--fetch',action='store_true')
    acquire(**vars(cli.parse_args()))
