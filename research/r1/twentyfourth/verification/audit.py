"""Independent, local and read-only C02/C03 replay. Inputs supplied as directories."""
from shapely.geometry import Polygon
from shapely.ops import unary_union
import csv, hashlib, json, subprocess
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from datetime import date,timedelta
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
R1=ROOT/'research/r1'
RAW=ROOT/'data/processed/tier_green_pd_cc'
PILOTS=['charlotte_st','eastern_pkwy']
ATLAS=['union_square','astoria_33_31']
ANNEX='separate_3029669'
SNAP='2026-12-26'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
day_after=lambda s:(date.fromisoformat(s)+timedelta(days=1)).isoformat()


def unique(rows,key='id'):
    result={}
    for row in rows:
        if not row[key] or row[key] in result:
            raise ValueError(f'Missing or repeated {key}')
        result[row[key]]=row
    return result


def same_keys(left,right):
    if set(left)!=set(right):
        raise ValueError('Unmatched identity')


def dated(r,iso,holds=None):
    year=int(iso[:4])
    interval=(holds or {}).get(r['id'])
    if interval and interval[0]<=year<=interval[1]:
        return False
    b=r.get('bin')
    k=r['kind']
    if k in ('monument','context') or b=='2127567':
        return iso==SNAP
    if b=='2010282' and year<=1985:return False
    if b=='1017788' and k=='building' and year<=1955:return False
    if b=='3347227' and (iso<'1892-10-21' or year in (1898,1900,1901) and iso[5:]!='12-31'):
        return False
    if k in ('pilot','proxy'):
        return r['start']<=iso<=r['stop']
    if k=='building':
        return year==2026 or bool(r.get('built') and year>r['built'])
    assert k=='historic'
    return bool(year<2026 and r.get('built') and r.get('end') and r['built']<year<r['end'])


def crosswalk(pack,full):
    if sha(HERE/'design.json')!='c725e95c6c02e74d12403538f7dda4ffa4dc537f4c864c9c681fbc811e8a94b5':
        raise ValueError('Protocol revision')
    out=dict(public=False,accepted=False,areas={},inputs={},aliases=[],source_conflicts=[],sidecars={})
    def load(path):
        key=next(prefix+'/'+str(path.relative_to(src)) for prefix,src in [('pack',pack),('full',full),('repo',ROOT)] if path.is_relative_to(src))
        out['inputs'][key]=sha(path)
        return read(path)
    scenes={}
    for path,key in [(pack/'index.html','pack'),(full/'index.html','full')]:
        out['inputs'][key+'/index.html']=sha(path)
    out['inputs']['fifth/pilots/reconciliation.csv']=sha(R1/'fifth/pilots/reconciliation.csv')
    for name in PILOTS+ATLAS+[ANNEX]:
        rel='review/'+name+'/scene.json'
        scene=load(pack/rel)
        assert scene==load(full/rel) and not scene['public'] and scene['slug']==name
        scenes[name]=scene
    book,review,tiles,mini={},{},{},{}
    pilots=unique(csv.DictReader((R1/'fifth/pilots/reconciliation.csv').read_text().splitlines()),'uid')
    garages={x['uid'] for x in load(HERE.parent/'pilots/garages.json') if x['fp_year'] is None}
    for area in PILOTS+ATLAS:
        sc=scenes[area]
        inv=sc['inventory']
        main=unique(sc['records'])
        other=unique(inv['other'])
        annex=unique(scenes[ANNEX]['records']) if area==PILOTS[1] else {}
        raw={}
        if area in PILOTS:
            src=load(RAW/(area+'_dossiers.json'))
            fp=unique([v['properties'] for v in load(RAW/(area+'_buildings.geojson'))['features']],'building_uid')
            out['sidecars'][area]={'raw_only':sorted(fp.keys()-src.keys()),'curated_only':sorted(src.keys()-fp.keys())}
            leaves=next((full/'tilesets').glob('*_'+area+'/tileset.json'))
            local=unique([t['extras'] for t in load(leaves)['root']['children']],'building_uid')
            geo=unique([x['properties'] for x in load(full/'data'/(area+'_buildings.geojson'))['features']],'building_uid')
            same_keys(local,geo)
            same_keys(local,main|annex)
            tiles.update(local)
            mini.update(geo)
            for uid,row in src.items():
                assert row['building_uid']==uid and row['pilot_slug']==area
                ledger=pilots[uid]
                assert ledger['area']==area
                raw[uid]=dict(kind='curated' if uid not in fp else 'footprint',bin=row.get('doitt_bin') or '',bbl=row.get('bbl') or '')
                if uid in fp:
                    assert raw[uid]['bin']==fp[uid]['bin']
                if uid in local:
                    ex=local[uid]
                    a,b=ex['valid_from_iso'],ex['valid_to_iso']
                    assert ex['pg_daterange_half_open']==f'[{a},{day_after(b)})'
                    assert (a,day_after(b))==(ledger['start'],ledger['end_exclusive'])
                    for field in ['valid_from_iso','valid_to_iso','condition_state']:
                        assert ex[field]==geo[uid][field]
                    for src_key,k in [('bbl','bbl'),('doitt_bin','bin'),('height_m','height_m')]:
                        if (row.get(src_key) or None)!=(ex.get(k) or None):
                            out['source_conflicts'].append(dict(uid=uid,field=k,dossier=row.get(src_key),tile=ex.get(k)))
                    if uid in main:
                        r=main[uid]
                        for key,value in [('bin','bin'),('bbl','bbl'),('start','valid_from_iso'),('stop','valid_to_iso'),('height','height_m'),('name','display_name')]:
                            assert r[key]==ex.get(value),(uid,key)
                    else:assert annex[uid]['bin']==ex['bin']
                else:
                    assert bool(other[uid]['paths'])==(ledger['action']=='outline_only' and ledger['frame']=='inside')
            held=[]
        else:
            src=unique(load(ROOT/'research/expansion'/(area+'.json'))['features'])
            held=[uid for uid,v in src.items() if v['kind']=='entrance']
            assert len(held)==inv['held'] and not set(held).intersection(main|other)
            assert all(uid not in json.dumps(sc) for uid in held)
            for uid,item in src.items():
                if uid in held:continue
                raw[uid]=item
                if item['kind'] in ('building','historic','monument'):
                    r=main[uid]
                    for k in ('kind','bin','bbl','source','built','end','height'):
                        assert item.get(k)==r.get(k),(uid,k)
                    if item['name']!=r['name']:
                        out['aliases'].append(dict(id=uid,raw=item['name'],comparison=r['name']))
                else: assert other[uid]['paths']
        same_keys(raw,main|annex|other)
        assert inv['total']==len(main)+len(annex)+len(other)+len(held)==len(src)
        counts=Counter()
        for uid,item in raw.items():
            assert uid not in book
            role='primary' if uid in main else 'annex' if uid in annex else 'modern' if other[uid]['paths'] else 'metadata'
            counts[role]+=1
            if area in PILOTS:
                assert pilots[uid]['served']==(role if role in ('primary','annex') else 'no')
            book[uid]=dict(area=area,uid=uid,kind=item['kind'],route=role,bin=item.get('bin') or '',bbl=item.get('bbl') or '')
            for key,n in [('bin',7),('bbl',10)]:
                s=book[uid][key]
                assert not s or (s.isdigit() and len(s)==n)
        counts['rights']=len(held)
        for k in range(len(held)):
            # Separate opaque receipt slots. Do not export source identifiers or attributes.
            uid='rights-slot-%02d'%(k+1)
            book[uid]=dict(area=area,uid=uid,kind='restricted',route='rights',bin='',bbl='')
        out['areas'][area]=dict(total=len(src),routes=dict(counts),inventory_label=len(other)+len(held))
        review.update(main|annex)
    out['totals']=Counter(v['route'] for v in book.values())
    assert len(book)==2101 and len(review)==1391 and len(tiles)==279
    out['repeated']={}
    for k in ('bin','bbl'):
        for kind,rows in [('all_permitted',[v for v in book.values() if v['route']!='rights']),('comparison',list(review.values()))]:
            ct=Counter(r.get(k) or None for r in rows)
            missing=ct.pop(None,0)
            out['repeated'][kind+'_'+k]=dict(missing=missing,distinct=len(ct),groups=sum(n>1 for n in ct.values()),
                                             participants=sum(n for n in ct.values() if n>1),max_group=max(ct.values()))
    common={u:r['mesh_sha256'] for u,r in review.items() if r.get('mesh')}
    for folder,index,key in [(full,tiles,'full'),(pack,common,'pack')]:
        leaves=unique([dict(id=p.stem,file=p) for p in (folder/'tilesets').glob('*/meshes/*.glb')])
        same_keys(leaves,index)
        digests={u:sha(v['file']) for u,v in leaves.items()}
        for u,digest in common.items():
            assert digest==digests[u] and leaves[u]['file']==folder/review[u]['mesh']
        out['inputs'][key+'/mesh-index']=hashlib.sha256(json.dumps(digests,sort_keys=True).encode()).hexdigest()
    out['shared_meshes']=len(common)
    return out,book,review,tiles,mini,garages&review.keys()


def samples(review):
    # Both sides of each leap-aware year, every non-annual boundary and selected published dates.
    dates={f'{y}-{md}' for y in range(1800,2027) for md in ('01-01','12-31')}
    dates.update(f'{y}-07-01' for y in (1924,1940,1941,1951,1996,2024,2026))
    dates.update(f'{y}-06-15' for y in range(1996,2027))
    dates.update(['1924-03-20','1941-02-03','1977-10-05','1985-11-21','2000-02-29','2026-07-15'])
    edges={SNAP,'1892-10-21','1898-12-31','1900-12-31','1901-12-31'}
    edges.update(v[k] for v in review.values() if 'start' in v for k in ('start','stop'))
    for s in edges:
        for n in (-1,0,1):
            d=str(date.fromisoformat(s)+timedelta(days=n))
            if '1800'<=d<'2027':dates.add(d)
    return sorted(dates)


def mask_test(out,book,review,tiles,mini,garages,current):
    days=samples(review)
    reduced=[{k:v for k,v in r.items() if k not in ('studies','parts')}|dict(parts=bool(r.get('parts'))) for r in review.values()]
    for r in reduced:r['area']=book[r['id']]['area'] if r['kind']!='context' else ANNEX
    areas=[dict(slug=k,inventory=dict(total=v['total'],held=v['routes']['rights'],other=[dict(paths=[1])]*v['routes'].get('modern',0)+[dict(paths=[])]*v['routes'].get('metadata',0))) for k,v in out['areas'].items()]
    req=dict(rows=reduced,areas=areas,tiles=list(tiles.values()),mini=list(mini.values()),current=current,days=days)
    if not current:
        base='3a43dfa5ba539183e70cadea717c87d3e76691b9:viewer/src/scene/'
        names='LinkedPlan SceneDates TimelineHolds EvidenceHolds StreetCamera ReviewAssets PilotHolds SolarClock TilesViewport MinimapPanel HistoricalReview Survey MapReader Daylight InstancedOrnaments'
        req['original']={k:subprocess.check_output(['git','show',base+k+'.ts'],cwd=ROOT,text=True) for k in names.split()}
    js=json.loads(subprocess.check_output(['node',str(HERE/'check.cjs')],input=json.dumps(req).encode()))
    assert len(js['results'])==len(days)
    main_src='viewer/src/main.ts'
    main_pin=sha(ROOT/main_src) if current else hashlib.sha256(subprocess.check_output(['git','show','3a43dfa5ba539183e70cadea717c87d3e76691b9:'+main_src],cwd=ROOT)).hexdigest()
    js['pins']['main.ts']=main_pin
    out.update(tallies=js['totals'],injected_missing=js['missing'],relabels=js['labels'])
    if current:
        assert js['totals']==len(days)*8
        assert not any(x['issued'] for x in js['direct'].values())
    out.update(production=js['pins'],direct_selection=js['direct'],current=current)
    held=set(js['withheld'])
    holds={k:(v['from'],v['through']) for k,v in js['transitions'].items()}
    assert not (held|holds.keys())-review.keys()
    out['holds']=dict(permanent=sorted(held),ranges=holds)
    if current:
        assert json.loads(json.dumps(out['holds']))==read(HERE/'results.json')['holds']
    unknown={k for k,r in review.items() if r['kind']=='building' and not r.get('built')}
    same={k for k,r in review.items() if r['kind']=='building' and r.get('built')==2026}
    sentinel={k for k,r in review.items() if r.get('built')==1800}
    out['restrictions']=dict(garages=sorted(garages),unknown=sorted(unknown),same=sorted(same),sentinel=sorted(sentinel))
    assert (len(garages),len(unknown),len(same),len(sentinel))==(7,8,3,3)
    masks=defaultdict(list)
    mismatches=Counter()
    differences=defaultdict(list)
    duplicate=defaultdict(list)
    out['counts']={}
    for iso,(bits,tilebits) in zip(days,js['results']):
        assert len(bits)==len(review) and len(tilebits)==len(tiles)
        yr=int(iso[:4])
        values={k:(v=='1') for k,v in zip(mini,tilebits)}
        active=defaultdict(Counter)
        seen=defaultdict(list)
        for (uid,r),flag in zip(review.items(),bits):
            kind=r['kind']
            area=book[uid]['area']
            if kind=='context':area=ANNEX
            expected=dated(r,iso,holds)
            if current:
                if uid in garages or uid in unknown or uid in same or uid in sentinel:
                    expected=iso==SNAP and kind!='historic'
            incl=bool(int(flag)&1)
            street=bool(int(flag)&2)
            if incl!=expected:mismatches[(uid,'review')]+=1
            show=incl and (kind=='context' or uid not in held)
            if street!=(show and kind!='context' and bool(r.get('parts') and (r.get('height') or r.get('mesh')))):
                mismatches[(uid,'street')]+=1
            live=values.get(uid)
            if live is not None:
                t=tiles[uid]
                allowed=t['valid_from_iso']<=iso<=t['valid_to_iso'] and uid not in held
                if uid in holds and holds[uid][0]<=yr<=holds[uid][1]:allowed=False
                if current and (uid in garages or (r['bin']=='2010282' and yr<1986) or (r['bin']=='3347227' and yr<1902)):allowed=False
                if live!=allowed:mismatches[(uid,'live')]+=1
                if live!=show and kind!='context':differences[uid].append((iso,live))
                if live:active[area]['tile']+=1
            if incl:active[area]['all']+=1
            if street:active[area]['street']+=1
            if show:
                active[area]['normal']+=1
                form='point' if r.get('point') else 'mesh' if r.get('mesh') else 'solid' if r.get('height') else 'flat'
                active[area][form]+=1
                if r.get('bin'):seen[r['bin']].append(uid)
            masks[uid].append((show,street,live))
        for b,ids in seen.items():
            if len(ids)>1:duplicate[tuple(sorted(ids))].append(iso)
        if iso in {'1892-10-20','1892-10-21','1898-12-30','1901-12-31','1902-01-01','1924-07-01','1940-07-01',
                   '1941-01-31','1941-02-01','1941-07-01','1951-07-01','1977-10-05','1985-11-21','1986-01-01',
                   '1996-07-01','2024-07-01','2026-01-01','2026-07-15','2026-12-25',SNAP,'2026-12-27'}:
            out['counts'][iso]={a:dict(active[a]) for a in PILOTS+ATLAS+[ANNEX]}
    # The predicate is constant between event dates, including explicit subannual boundaries.
    def ranges(flags):
        starts=[]
        for i,flag in enumerate(flags):
            if flag and (not i or not flags[i-1]):start=days[i]
            if flag and (i+1==len(days) or not flags[i+1]):
                stop=days[i] if i+1==len(days) else str(date.fromisoformat(days[i+1])-timedelta(days=1))
                starts.append(start+'..'+stop)
        return '|'.join(starts)
    out['coactive_bin']=[dict(ids=ids,first=v[0],last=v[-1],sample_dates=len(v)) for ids,v in duplicate.items()]
    for pair in out['coactive_bin']:
        a,b=[review[k] for k in pair['ids']]
        polys=lambda r:unary_union([Polygon(poly[0],poly[1:]) for poly in r['parts']])
        x,y=polys(a),polys(b)
        pair.update(bin=a['bin'],distance_m=round(x.distance(y),4),intersection_m2=round(x.intersection(y).area,4))
    out['pilot_divergence']={k:dict(first=v[0][0],last=v[-1][0],sample_dates=len(v),
                                      live_only=sum(i for _,i in v)) for k,v in differences.items()}
    never=Counter()
    for uid,r in review.items():
        row=book[uid]
        show,street,live=zip(*masks[uid])
        row.update(review=ranges(show),street=ranges(street),pilot=ranges(live) if uid in tiles else '',
                   review_kind=r['kind'],review_bbl=r.get('bbl') or '',review_bin=r.get('bin') or '')
        if not any(show):
            reason='held' if uid in held else 'missing built' if not r.get('built') else 'missing end' if not r.get('end') else 'no eligible interval'
            if reason=='no eligible interval':
                reason=('sentinel' if r['built']==1800 else 'reversed' if r['built']>r['end'] else
                        'same year' if r['built']==r['end'] else 'adjacent years' if r['built']+1==r['end'] else 'disputed interval')
            never[(row['area'],reason)]+=1
    out['never_default']=[dict(area=a,reason=r,n=n) for (a,r),n in sorted(never.items())]
    out['challenge']=dict(samples=len(days),date_rows=len(masks),record_date_pairs=len(days)*len(masks),
                         tile_date_pairs=len(days)*len(tiles),differences=sum(mismatches.values()),
                         failures=[dict(id=i,rule=k,n=v) for (i,k),v in sorted(mismatches.items())])
    return out


def main():
    p=ArgumentParser()
    for k in ('pack','full'):p.add_argument(k,type=Path)
    p.add_argument('--current',action='store_true')
    args=p.parse_args()
    out,book,*inputs=crosswalk(args.pack.resolve(),args.full.resolve())
    mask_test(out,book,*inputs,args.current)
    print(json.dumps(out['challenge']))
    assert not out['challenge']['differences']
    base='revised' if args.current else 'results'
    with (HERE/(base+'.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames='area uid route kind bin bbl review_kind review_bin review_bbl review street pilot'.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(book[k] for k in sorted(book))
    tmp=HERE/(base+'.tmp')
    tmp.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    tmp.replace(HERE/(base+'.json'))


if __name__=='__main__':
    main()
