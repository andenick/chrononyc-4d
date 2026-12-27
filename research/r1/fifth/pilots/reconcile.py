"""Rebuild the two private inventory crosswalks from frozen evidence or exact City responses."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys

from pyproj import Transformer
from shapely import transform
from shapely.geometry import shape, box, Polygon
from shapely.strtree import STRtree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from r1_pilots import load, route, SURVEY

PROJ = Transformer.from_crs(4326, 3857, always_xy=True).transform
AREAS = {'BX': 'charlotte_st', 'BK': 'eastern_pkwy'}
ANNEX = 'separate_3029669'


def read(path):
    return json.loads(path.read_bytes())


def sig(value, sort=False):
    return sha256(json.dumps(value, sort_keys=sort, separators=(',', ':')).encode()).hexdigest()


def group(rows, key):
    g = defaultdict(list)
    for row in rows:
        g[str(row.get(key, '')).split('.')[0]].append(row)
    return g


def csv_text(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def city_rows(folder, prior):
    groups = defaultdict(list)
    for receipt in read(HERE/'receipts.json'):
        key = receipt['id']
        if receipt['http']!=200 or key.startswith('meta'):
            continue
        path = folder/key
        assert sha256(path.read_bytes()).hexdigest() == receipt['sha256'], key
        items = read(path)
        assert len(items) < 1000, key
        for row in items:
            row['source'] = key
        groups[key[2:4] if key.startswith(('BX','BK')) else key].extend(items)
    fp, pl = group(groups['FP'],'bin'), group(groups['PL'],'bbl')
    ap, lpc = group(groups['AP'],'bin'), group(groups['DIST'],'bin')
    hi, bh = group(groups['HI'],'bin'), group(groups['BH'],'base_bbl')
    jobs = group(groups['JB'],'bin__')
    rows = []
    for item in prior:
        if item['route'] == 'curated':
            continue
        b, lot = item['bin'], item['bbl']
        f, = fp[b]
        p, = pl[lot]
        points = ap[b]
        geom = shape(f['the_geom'])
        inside = [pt for pt in points if pt.get('the_geom') and geom.covers(shape(pt['the_geom']))]
        valid = [pt for pt in inside if not pt.get('address_status')]
        hist = {sig(h['the_geom']): h for h in bh[lot]+hi[b] if 'the_geom' in h}
        overlap = [h for h in hist.values() if geom.intersection(shape(h['the_geom'])).area > geom.area*.05]
        def tags(items, field):
            return '|'.join(sorted(set(x[field] for x in items if x.get(field))))
        dd = [j for j in jobs[b] if j.get('withdrawal_flag')!='1']
        demo = [j for j in dd if j['job_type']=='DM' and j.get('signoff_date')]
        new = [j for j in dd if j['job_type']=='NB' and j.get('fully_permitted')]
        rim = [pt for pt in valid if pt.get('street_name')=='PLAZA ST']
        landmark = [r for r in lpc[b] if 'PLAZA STREET' in r.get('des_addres','').upper()]
        rows.append(dict(bin=b, fp_id=f.get('doitt_id'), fp_lot=f.get('mappluto_bbl'), base_lot=f.get('base_bbl'),
                         fp_year=f.get('construction_year'), fp_sha256=sig(f['the_geom'],True),
                         pl_year=p.get('yearbuilt'), pl_address=p.get('address'), pl_alter1=p.get('yearalter1'),
                         floors=p.get('numfloors'), ap_count=len(points), ap_inside=len(inside),
                         ap_unflagged=tags(valid,'addresspointid'), plaza_ap=tags(rim,'addresspointid'),
                         district_match=tags(landmark,'des_addres'), historic_bin=len(hi[b]),
                         historic_lot=len(bh[lot]), historic_overlap=len(overlap),
                         demolition_years=tags(overlap,'demolition_year'), dm_signed=tags(demo,'job__'),
                         nb_permitted=tags(new,'job__'), sources=tags([f,p]+points+hi[b]+bh[lot]+jobs[b]+lpc[b],'source')))
    return csv_text(rows)


def build(prior, city, scene):
    holds = set(re.findall(r'"(bldg_[^"]+)"',(ROOT/'viewer/src/scene/EvidenceHolds.ts').read_text()))
    rows = []
    for code, area in AREAS.items():
        src, pane = load(area), scene[area]
        records = {r['uid']:r for r in prior if r['area']==code}
        assert set(records) == set(src['dossier'])
        live = src['live']
        rank_data = {uid: route(area,f) for uid,f in live.items()}
        ranked = sorted([u for u,t in rank_data.items() if t[0]=='live'],key=lambda u:rank_data[u][1])
        assert set(ranked[:180]) | src['curated'].keys() == set(src['tile']) == set(src['mini'])
        assert set(src['tile']) == set(pane['records']) | (set(scene[ANNEX]['records']) if code=='BK' else set())
        w,s,e,n = pane['box']
        x,y,u,v = pane['extent']
        frame = box(w,s,e,n)
        masks = [Polygon(ring) for ring in pane['masks']['1924']['rings']]
        def local(a,b):
            h,k = PROJ(a,b)
            return w+(h-x)*(e-w)/(u-x), s+(k-y)*(n-s)/(v-y)
        geometry = {}
        for uid,item in records.items():
            if uid in live:
                geom = live[uid]['geometry']
                props = live[uid]['properties']
                assert props['bin']==item['bin'] and props['bbl']==item['bbl']
                _,_,raw,lot = src['joined'][item['bin']]
                assert lot==item['bbl'] and json.loads(raw)==geom
                method = rank_data[uid][0]
                if method=='live':
                    assert ranked.index(uid)+1==int(item['rank'])
                    if int(item['rank'])>180:
                        method='cap'
                assert method==item['route']
            else:
                geom = src['surveyed'][SURVEY[uid]]['geometry'] if uid in SURVEY else src['curated'][uid]['geom']
            assert sig(geom,True)==item['geometry_sha256']
            geometry[uid] = shape(geom)
        items = list(geometry)
        tree = STRtree(list(geometry.values()))
        lots = Counter(r['bbl'] for r in records.values() if r['bbl'])
        for uid,item in records.items():
            b, lot = item['bin'], item['bbl']
            c = city.get(b,{})
            served = 'primary' if uid in pane['records'] else 'annex' if uid in scene[ANNEX]['records'] else 'no'
            if served!='no':
                snapshot = (pane if served=='primary' else scene[ANNEX])['records'][uid]
                if served=='primary':
                    assert (snapshot[0] or '')==b and (snapshot[1] or '')==lot, (uid,snapshot[:2],b,lot)
                    assert snapshot[2]==item['start'] and str(date.fromisoformat(snapshot[3])+timedelta(days=1))==item['end_exclusive']
            g = geometry[uid]
            pos = transform(g,local,interleaved=False)
            coverage = 'inside' if frame.covers(pos) else 'edge' if frame.intersects(pos) else 'outside'
            damaged = any(mask.intersects(pos)for mask in masks)
            flags = []
            neighbors = []
            for i in tree.query(g):
                other = items[i]
                if uid!=other and g.intersection(geometry[other]).area >= min(g.area,geometry[other].area)*.1:
                    neighbors.append(other)
            if neighbors: flags.append('overlap10')
            if damaged: flags.append('mask1924')
            if lots[lot]>1: flags.append('shared_lot')
            if uid in holds: flags.append('viewer_hold')
            if item['year_basis']=='default': flags.append('fallback_year')
            if c:
                if c['fp_sha256']!=item['geometry_sha256']: flags.append('changed_polygon')
                if c['fp_lot']!=lot: flags.append('changed_lot')
                if not c['ap_unflagged']: flags.append('address_unverified')
                if c['fp_year']!=c['pl_year']: flags.append('years_differ')
                if c['historic_bin']!='0': flags.append('historic_bin')
                if c['historic_overlap']!='0': flags.append('historic_overlap')
                if c['dm_signed']: flags.append('demolition_filing')
                if item['route']=='rim' and c['plaza_ap'] and c['district_match']: flags.append('rim_alias')
            elif item['route']!='curated':
                raise ValueError('Missing city row '+uid)
            action = 'hold' if uid in holds else 'existing'
            if served=='no':
                conflict = set(flags)&{'overlap10','changed_polygon','changed_lot','mask1924','fallback_year','historic_bin','historic_overlap','demolition_filing'}
                action = 'outline_only' if coverage=='inside' and not conflict else 'metadata_only'
            rows.append(dict(area=area,uid=uid,bin=b,bbl=lot,address=item['address'],served=served,route=item['route'],
                             rank=item['rank'],lon=round(g.centroid.x,9),lat=round(g.centroid.y,9),
                             east_m=round(pos.centroid.x,4),north_m=round(pos.centroid.y,4),frame=coverage,
                             year='' if item['year_basis']=='default' else item['effective_year'],year_basis=item['year_basis'],
                             action=action,flags='|'.join(flags),lot_rows=lots[lot],overlap_uids='|'.join(sorted(neighbors)),
                             category=item['category'],start=item['start'],end_exclusive=item['end_exclusive'],
                             outline=item['outline'],geometry_sha256=item['geometry_sha256']))
    return rows


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raw',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    prior=list(csv.DictReader((ROOT/'research/r1/pilots/dossiers.csv').open()))
    cityfile=HERE/'city.csv'
    if args.raw:
        text=city_rows(args.raw,prior)
        if args.write: cityfile.write_text(text)
        assert cityfile.read_text()==text
    city={r['bin']:r for r in csv.DictReader(cityfile.open())}
    assert len(city)==786
    rows=build(prior,city,read(HERE/'scene.json'))
    assert len(rows)==len({r['uid'] for r in rows})==794
    assert Counter(r['served'] for r in rows)=={'primary':278,'annex':1,'no':515}
    assert Counter(r['action'] for r in rows)=={'existing':269,'hold':10,'metadata_only':392,'outline_only':123}
    assert {r['bin'] for r in rows if 'rim_alias' in r['flags']}=={'3024467'}
    for r in rows:
        if r['served']=='no':
            assert not r['start'] and not r['end_exclusive']
        if r['action']=='outline_only':
            assert r['served']=='no' and r['frame']=='inside'
            assert r['geometry_sha256']==city[r['bin']]['fp_sha256']
            assert not set(r['flags'].split('|')).intersection({'viewer_hold','fallback_year','mask1924'})

    path=HERE/'reconciliation.csv'
    if args.write: path.write_text(csv_text(rows))
    assert path.read_text()==csv_text(rows)
    print(Counter((r['route'],r['frame'],r['action'])for r in rows))



if __name__=='__main__':
    main()
