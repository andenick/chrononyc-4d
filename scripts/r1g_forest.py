"""Reconcile historical censuses, preserving shared locations and unknown dates."""
import argparse
import base64
from collections import Counter
import json
import math
from pathlib import Path

from chrononyc.iiif_nypl_allmaps_ingestor import census_feature
from r1g_sources import FROZEN,AREAS,DATA,PHOTOS,check,digest,ROOT,query

PILOTS=('charlotte_st','eastern_pkwy')


def read(path,ref):
    raw=path.read_bytes()
    check(digest(raw)==ref['sha256'] and len(raw)==ref['bytes'],'Source changed '+path.name)
    return raw


def project(lon,lat,origin):
    n=2**26
    return [(lon+180)*n/360-origin[0]*256,
            (1-math.asinh(math.tan(math.radians(lat)))/math.pi)*n/2-origin[1]*256]


def points(cache,slug,year,survey):
    ref=survey['surveys'][str(year)]
    check(ref['url']==query(slug,year) and ref['control']['url']==query(slug,year,True),'Query drift')
    control=json.loads(read(cache/f'{year}-count.json',ref['control']))
    rows=json.loads(read(cache/f'{year}.json',ref))
    key=DATA[year][1].split(',')[0]
    result={}
    west,south,east,north=AREAS[slug]['wsen']
    for item in rows:
        rid=item[key]
        check(rid.isdecimal() and rid not in result,'Missing or duplicate record ID')
        lon,lat=map(float,(item['longitude'],item['latitude']))
        check(west<=lon<=east and south<=lat<=north,'Outside study')
        coords=project(lon,lat,survey['origin'])
        status=item.get('condition') if year==1995 else item.get('status')
        check(status in ('Planting Space','Unknown','Stump','Dead','Excellent','Poor','Good','Alive'),'Condition')
        result[rid]=dict(id=rid,xy=[round(v,6) for v in coords],condition=status,
                         common=item.get('spc_common') or '',lon=lon,lat=lat)
        if year==2015:
            p=census_feature(item)['properties']
            result[rid].update(observed=p['observed_on'],latin=p['species_latin'],dbh=p['dbh_in'])
            if status=='Stump':
                result[rid]['stump']=item.get('stump_diam')
    check(len(result)==ref['count']==int(control[0]['total']),'Lost row')
    return result


def pilot(slug,items,full):
    name=slug+'_trees.geojson'
    frozen=ROOT/'viewer/public/data'/name
    original=json.loads(frozen.read_bytes())
    features=original['features']
    ids=set()
    counts=Counter()
    for i,feature in enumerate(features):
        props=feature['properties']
        if props['source']!='nyc_parks_uvpi_gqnh':
            props['render_profile']=props.pop('species_common')
            props['model_start']=props.pop('planted_era')
            props['illustrative']=True
            counts['illustrations']+=1
            continue
        k=props['tree_id']
        check(k not in ids and k in items,'Pilot mismatch')
        ids.add(k)
        row=items[k]
        check([round(row[a],6) for a in ('lon','lat')]==feature['geometry']['coordinates'],'Point mismatch')
        check(row['common']==props['species_raw'],'Changed species')
        fresh=census_feature(dict(tree_id=k,spc_common=row['common'],spc_latin=row['latin'],
                                   tree_dbh=row['dbh'],status=row['condition'],created_at=row['observed'],
                                   longitude=row['lon'],latitude=row['lat']))
        features[i]=fresh
        row.update(legacy=props['species_common'],profile=fresh['properties']['render_profile'])
        counts[row['condition']]+=1
        counts['diameter_different']+=int(fresh['properties']['dbh_cm']!=props['dbh_cm'])
    check(len(ids)==220,'Changed pilot selection')
    original['metadata']=dict(pilot_slug=slug,census_rows=len(ids),illustration_count=counts['illustrations'],
                              observation='uvpi-gqnh',public=False,planted_dates_known=False)
    data=(json.dumps(original,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    if full:
        path=full/'data'/name
        check(not path.resolve().is_relative_to(ROOT) and path.read_bytes() in (frozen.read_bytes(),data),
              'Use unmodified private pilot build')
        path.write_bytes(data)
    return dict(counts=dict(counts),before=digest(frozen.read_bytes()),after=digest(data))


def photo(cache,prior,slug,year,tiles,bounds):
    x,y,r,b=bounds
    check([(a['x'],a['y']) for a in tiles]==[(i,j) for j in range(y,b+1) for i in range(x,r+1)],'Tile order')
    result=[]
    for ref in tiles:
        i,j=ref['x'],ref['y']
        file=f'{year}_{i}_{j}.tile'
        if year in (1996,2024):
            path=prior/'tiles'/str(year)/f'{i}_{j}.tile'
        elif ref['prior']:
            path=prior/'epochs'/slug/file
        else:
            path=cache/slug/file
        result.append([ref['sha256'],base64.b64encode(read(path,ref)).decode()])
    return result


def build(cache,prior,out,full):
    check(not out.resolve().is_relative_to(ROOT),'Use private output')
    out.mkdir(exist_ok=True,parents=True)
    lock=(FROZEN/'receipts.json').read_bytes()
    check(lock==(cache/'receipts.json').read_bytes(),'Receipts changed')
    src=json.loads(lock)
    data=dict(public=False,registered=False,accepted=False,areas={})
    metrics=dict(source=digest(lock),public=False,accepted=False,areas={})
    for year in DATA:
        read(cache/f'{year}.json',src['metadata'][str(year)])
    for slug,a in AREAS.items():
        sheet=src['areas'][slug]
        bounds=a['xyz18_inclusive']
        x,y,u,v=bounds
        size=[(u-x+1)*256,(v-y+1)*256]
        check(sheet['origin']==[x,y] and sheet['bounds']==a['wsen'],'Shifted window')
        scene=data['areas'][slug]=dict(size=size,origin=[x,y],sets={},photos={})
        area=metrics['areas'][slug]={}
        for yr in DATA:
            items=points(cache/slug,slug,yr,sheet)
            if yr==2015 and slug in PILOTS:
                area['pilot']=pilot(slug,items,full)
            rows=scene['sets'][str(yr)]=list(items.values())
            counts=Counter(tuple(r['xy']) for r in rows)
            check(all(0<=i<size[0] and 0<=j<size[1] for i,j in counts),'Unmapped location')
            area[str(yr)]=dict(count=len(rows),points=len(counts),max_group=max(counts.values()),
                shared_rows=sum(c for c in counts.values() if c>1),conditions=dict(Counter(r['condition'] for r in rows)),
                collected=dict(Counter(r['observed'][:4] for r in rows if 'observed' in r)))
        for year in PHOTOS:
            scene['photos'][str(year)]=photo(cache,prior,slug,year,sheet['photos'][str(year)]['tiles'],bounds)
        print(slug,[(k,area[str(k)]['count']) for k in DATA],area.get('pilot',{}).get('counts',{}))
    raw=json.dumps(data,allow_nan=False,separators=(',',':')).encode()
    check(len(raw)<60_000_000,'Split reader')
    metrics['payload']=digest(raw)
    (out/'forest.json').write_bytes(raw)
    (out/'summary.json').write_text(json.dumps(metrics,indent=2)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('cache','prior','out'):
        cli.add_argument(key,type=Path)
    cli.add_argument('--full',type=Path)
    build(**vars(cli.parse_args()))
