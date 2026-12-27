"""Acquire or recheck the five fixed R1B NYC OTI windows. No publication path."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
from pathlib import Path
import threading

import numpy as np
from PIL import Image
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT/'research/r1'
OUT = RESEARCH/'second/tiles'
SCRATCH = Path('/workspace/scratch')
TILES = SCRATCH/'r1b/tiles'
YEARS = {1924:'Ortho_1924_Mosaic',1951:'NYC_Orthos_1951',1996:'Ortho_1996_Mosaic',2024:'NYC_Orthos_2024'}
HOST = 'https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/'
PIN = 'd7d144bb9ea2e55638c61f553e6c6f9c6fa33300bf7f8cef174a5a001d340791'
LOCAL = threading.local()


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def window(bounds):
    x0,y0,x1,y1 = bounds
    return {(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)}


def plan():
    source = (RESEARCH/'outliers/coverage.json').read_bytes()
    check(digest(source)==PIN,'Review changed R1B window requests before proceeding')
    data = json.loads(source)
    areas = {s:data[s] for s in ('union_square','astoria_33_31','separate_3029669','charlotte_st','eastern_pkwy')}
    jobs = []
    for slug,area in areas.items():
        bounds = area['xyz18_inclusive']
        grid = window(bounds)
        check(len(grid)==area['tiles'],slug)
        if slug=='eastern_pkwy':
            x0,y0,x1,y1 = bounds
            pair = [window((x0,y0,77210,y1)),window((77210,y0,x1,y1))]
            check(set.union(*pair)==grid,slug)
            jobs.extend(pair)
        else:
            jobs.append(grid)
    check(all(0<len(job)<=64 for job in jobs) and len(set.union(*jobs))==234,'Job cap')
    return areas,jobs


def validate(data):
    try:
        with Image.open(io.BytesIO(data)) as img:
            check(img.size==(256,256),'Invalid tile size')
            rgba=img.convert('RGBA')
            check(rgba.getextrema()[3]==(255,255),'Incomplete alpha')
            low,high=rgba.convert('L').getextrema()
            check(high>low,'Blank tile')
            return low,high
    except OSError as e:
        raise ValueError('Undecodable source tile') from e


def request_tile(url):
    if not hasattr(LOCAL,'session'):
        session=requests.Session()
        retries=Retry(total=4,backoff_factor=1,status_forcelist=(429,500,502,503,504))
        session.mount('https://',HTTPAdapter(max_retries=retries))
        session.headers['User-Agent']='ChronoNYC4D-private-review/1.0'
        LOCAL.session=session
    response=LOCAL.session.get(url,timeout=18,allow_redirects=False)
    check(response.status_code==200,f'{response.status_code} {url}')
    return response.content


def known():
    hashes={}
    cache={}
    for slug in ('union_square','astoria_33_31'):
        for year in YEARS:
            info=json.loads((RESEARCH/f'aerial/{slug}/{year}.json').read_bytes())
            for entry in info['tiles']:
                url=entry['url']
                hashes[url]=entry['sha256']
                name=url.split('/tile/')[-1].replace('/','-')+'.tile'
                cache[url]=SCRATCH/f'r1-aerial/{slug}/raw/{year}'/name
    for entry in json.loads((RESEARCH/'outliers/oti.json').read_bytes()):
        hashes[entry['url']]=entry['sha256']
    return hashes,cache


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    check(not tmp.exists() and not tmp.is_symlink(),'Pending write '+str(tmp))
    tmp.write_bytes(data)
    tmp.replace(path)


def verify_receipt(data,review):
    """Validate QA scope and all pinned identities even in a checkout without raster bytes."""
    areas,jobs=plan()
    for doc in (data,review):
        check(doc['public'] is False and doc['registration_accepted'] is False,'Release hold')
    check(data['areas']==areas and data['source_epsg']==3857 and data['source_zoom']==18
          and data['coverage_sha256']==PIN,'Unexpected source extent')
    check(set(review['bands'])==set(areas),'Unknown review area')
    expected={(year,x,y) for x,y in set.union(*jobs) for year in YEARS}
    hashes,_=known()
    seen=set()
    for item in data['tiles']:
        y,x,row=item['year'],item['x'],item['y']
        key=(y,x,row)
        check(key in expected,f'Tile outside approved inventory or repeated {key}')
        expected.remove(key)
        url=f'{HOST}{YEARS[y]}/MapServer/tile/18/{row}/{x}'
        check(item['url']==url and item['path']==f'{y}/{x}_{row}.tile',url)
        pin=item['sha256']
        check(len(pin)==64 and all(c in '0123456789abcdef' for c in pin)
              and pin not in seen and pin==hashes.get(url,pin),url)
        check(0<=item['luma'][0]<item['luma'][1]<=255 and item['bytes']>0,url)
        seen.add(pin)
    check(not expected,'Missing tiles')
    for slug,by_year in review['bands'].items():
        x0,y0,x1,y1=areas[slug]['xyz18_inclusive']
        lengths={'x':256*(x1-x0+1),'y':256*(y1-y0+1)}
        check(set(by_year)==set(map(str,YEARS)),'Missing review epoch')
        for year,bands in by_year.items():
            for b in bands:
                check(year=='1924' and b['axis'] in lengths and
                      0<=b['start']<b['end']<=lengths[b['axis']],slug)


def diagnostics(data,review):
    """Cross-check the five visually identified source bands in native luminance."""
    verify_receipt(data,review)
    reports=[]
    for slug,area in data['areas'].items():
        x0,y0,x1,y1=area['xyz18_inclusive']
        w,h=256*(x1-x0+1),256*(y1-y0+1)
        for year in YEARS:
            pixels=np.empty((h,w),dtype=np.uint8)
            for item in data['tiles']:
                if item['year']!=year or not (x0<=item['x']<=x1 and y0<=item['y']<=y1):
                    continue
                x,y=256*(item['x']-x0),256*(item['y']-y0)
                raw=(TILES/item['path']).read_bytes()
                check(digest(raw)==item['sha256'],item['path'])
                with Image.open(io.BytesIO(raw)) as tile:
                    pixels[y:y+256,x:x+256]=np.asarray(tile.convert('L'))
            results=[]
            excluded=np.zeros_like(pixels,dtype=bool)
            for b in review['bands'][slug][str(year)]:
                vertical=b['axis']=='x'
                lines=pixels.T if vertical else pixels
                mask=excluded.T if vertical else excluded
                lo,hi=b['start'],b['end']
                mask[lo:hi,:]=True
                # Search beyond the mask edges. A peak outside the manual band needs review.
                search=lines[lo-4:hi+4,:]
                peaks=[int(part.mean(axis=1).argmax())+lo-4
                       for part in np.split(search,search.shape[1]//128,axis=1)]
                check(all(lo<=p<hi for p in peaks),f'Reinspect {slug} line')
                results.append(dict(**b,peak_px=peaks))
            reports.append(dict(slug=slug,year=year,size=[w,h],bands=results,
                                excluded_pixels=int(excluded.sum()),
                                excluded_fraction=round(float(excluded.mean()),6)))
    return reports


def run(fetch=False,record=False):
    check(TILES.resolve()==TILES and not TILES.is_relative_to(ROOT),'Use isolated tile storage')
    areas,jobs=plan()
    pins,cache=known()
    receipt=OUT/'receipts.json'
    prior=json.loads(receipt.read_bytes()) if receipt.exists() else None
    if prior:
        review=json.loads((OUT/'review.json').read_bytes())
        check(review['receipt_sha256']==digest(receipt.read_bytes()),'Stale visual review')
        verify_receipt(prior,review)
        for entry in prior['tiles']:
            url=entry['url']
            check(pins.get(url,entry['sha256'])==entry['sha256'],url)
            pins[url]=entry['sha256']
    check(prior or record,'No pinned R1B receipt')
    rows=[]
    counts={'previous':0,'verified':0,'downloaded':0}

    def acquire(key):
        year,x,y=key
        url=f'{HOST}{YEARS[year]}/MapServer/tile/18/{y}/{x}'
        rel=f'{year}/{x}_{y}.tile'
        path=TILES/rel
        check(path.resolve()==path,rel)
        if path.exists():
            data=path.read_bytes()
            mode='verified'
        elif url in cache and cache[url].is_file():
            data=cache[url].read_bytes()
            mode='previous'
        else:
            check(fetch,'Missing '+rel)
            data=request_tile(url)
            mode='downloaded'
        sha=digest(data)
        check(sha==pins.get(url,sha),f'Changed source {url}')
        low,high=validate(data)
        if not path.exists():
            save(path,data)
        check(digest(path.read_bytes())==sha,rel)
        return mode,dict(year=year,x=x,y=y,url=url,path=rel,sha256=sha,bytes=len(data),luma=[low,high])

    with ThreadPoolExecutor(max_workers=8) as pool:
        for year in YEARS:
            seen=set()
            for job in jobs:
                for mode,item in pool.map(acquire,[(year,x,y) for x,y in sorted(job-seen)]):
                    counts[mode]+=1
                    rows.append(item)
                seen|=job
                print(year,len(seen),counts,flush=True)
    check(len(rows)==936 and len({r['sha256'] for r in rows})==936,'Duplicate or missing tile')
    result=dict(public=False,registration_accepted=False,source_epsg=3857,source_zoom=18,
                coverage_sha256=PIN,attribution='NYC Office of Technology and Innovation, CC BY 4.0',
                license='https://creativecommons.org/licenses/by/4.0/',areas=areas,tiles=rows,
                assembled_at=prior['assembled_at'] if prior else datetime.now(timezone.utc).isoformat())
    check(not prior or result==prior,'Receipt mismatch')
    payload=(json.dumps(result,indent=2)+'\n').encode()
    if record and not prior:
        save(receipt,payload)
    save(TILES/'receipts.json',payload)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    result=run(args.fetch,args.record)
    if (OUT/'review.json').exists():
        review=json.loads((OUT/'review.json').read_bytes())
        measurements=diagnostics(result,review)
        report=OUT/'diagnostics.json'
        if report.exists():
            check(measurements==json.loads(report.read_bytes()),'Source diagnostics changed')
        elif args.record:
            save(report,(json.dumps(measurements,indent=2)+'\n').encode())
