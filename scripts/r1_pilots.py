"""Reconcile the two historical pilots from tracked local inputs, without rebuilding tiles."""
from collections import Counter
import csv
from datetime import timedelta
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import sys

import cv2
import duckdb
import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import shape
from shapely import transform, polygonize, LineString, Point, STRtree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts'))
from r1_pilots_bounds import arrays, measure, ZONES
from chrononyc.dual_slice_pipeline import PILOT_ZONES, PLAZA_RIM_BLOCKS, curated_historical_states
from chrononyc.edtf_parser import parse_edtf

DATA = ROOT / 'data/processed/tier_green_pd_cc'
APP = ROOT / 'viewer/public'
OUT = ROOT / 'research/r1/pilots'
SURVEY = {'bldg_bk_gap_arch_1892':'3347227', 'bldg_bk_central_library_1941':'3029665'}
CORNERS = {'937 UNION STREET', '916 UNION STREET', '920 UNION STREET',
           '1 PROSPECT PARK WEST', '397 FLATBUSH AVENUE', '399 FLATBUSH AVENUE'}
PROJECT = Transformer.from_crs(4326, 32618, always_xy=True).transform


def read(path):
    return json.loads(path.read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def index(items, key):
    result = {f[key]['building_uid']:f for f in items}
    require(len(items) == len(result), f'Duplicate {key}')
    return result


def load(slug):
    zone = APP / 'tilesets' / ZONES[slug]
    with duckdb.connect(str(DATA/'chrononyc_dual_slice.duckdb'), read_only=True) as db:
        records = db.execute(f'SELECT bin,year_built,height_roof_ft,geometry_json,bbl FROM joined_{slug}').fetchall()
    db_by_bin = {row[0]:row[1:] for row in records}
    require(len(records) == len(db_by_bin), 'Duplicate joined BIN')
    return dict(
        live=index(read(DATA/f'{slug}_buildings.geojson')['features'], 'properties'),
        joined=db_by_bin,
        dossier=read(DATA/f'{slug}_dossiers.json'),
        tile=index(read(zone/'tileset.json')['root']['children'], 'extras'),
        mini=index(read(APP/f'data/{slug}_buildings.geojson')['features'], 'properties'),
        curated={s['building_uid']:s for s in curated_historical_states()[0] if s['paradata']['pilot_slug']==slug},
        surveyed=read(DATA/'surveyed_heroes.json'),
        curbs=read(OUT/f'input/{slug}_curbs.json')['geometry_by_source_id'],
    )


def route(slug, feature):
    # Replay build_dual_slice_tilesets.py. The closing vertex contributes to the mean.
    cfg = PILOT_ZONES[slug]
    p, g = feature['properties'], feature['geometry']
    ring = g['coordinates'][0] if g['type']=='Polygon' else max(g['coordinates'], key=lambda poly:len(poly[0]))[0]
    lon, lat = [sum(coords)/len(ring) for coords in zip(*ring)]
    dist = math.hypot((lon-cfg.center_lon)*85000, (lat-cfg.center_lat)*111000)
    decision = 'live'
    if slug=='eastern_pkwy':
        if p['block'] in PLAZA_RIM_BLOCKS:
            if 'PLAZA ST ' not in p['address'] and p['address'] not in CORNERS:
                decision = 'rim'
        elif p['bbl']=='3011830002':
            decision = 'replaced'
        elif p['bbl']=='3011830001' and lat<40.6705:
            decision = 'south'
    return decision, (not p['is_showcase_block'], dist), lat


def check(slug, s):
    zone, area = ZONES[slug], PILOT_ZONES[slug].borough_code
    live, curated, tiles, mini = s['live'], s['curated'], s['tile'], s['mini']
    decisions = {uid:route(slug, f) for uid,f in live.items()}
    omitted = [u for u,d in decisions.items() if d[0]=='replaced']
    kept = sorted((u for u,d in decisions.items() if d[0]=='live'), key=lambda u:decisions[u][1])
    ranks = {u:i for i,u in enumerate(kept, 1)}
    expected = set(kept[:180]) | curated.keys()
    require(expected == tiles.keys() == mini.keys(), f'{slug} selection diverged')
    require((live.keys() - set(omitted)) | curated.keys() == s['dossier'].keys(), f'{slug} dossier divergence')
    require(len(live)==len(s['joined']), f'{slug} joined count')
    rows, geometries = [], {}
    for i,uid in enumerate([*live,*curated]):
        if uid in live:
            props, geom = live[uid]['properties'], live[uid]['geometry']
            how, (_,dist), lat = decisions[uid]
            raw_year, height, raw_geom, bbl = s['joined'][props['bin']]
            require(json.loads(raw_geom)==geom and bbl==props['bbl'], f'{uid} joined identity')
            if how=='replaced':
                continue
            if ranks.get(uid,0)>180:
                how='cap'
            built = props['year_built']
            basis = 'default' if not raw_year else 'override' if raw_year!=built else 'joined'
            span = f'{max(1850,min(2026,built or 1940))}/2026-12'
            state = props['condition_state']
            evidence = 'current_footprint'
        else:
            st = curated[uid]
            props, span, state = st['paradata'], st['edtf_span'], st['condition_state']
            geom = s['surveyed'][SURVEY[uid]]['geometry'] if uid in SURVEY else st['geom']
            how, basis = 'curated','curated'
            dist = lat = built = height = raw_year = None
            evidence = 'surveyed_outline' if uid in SURVEY else 'proxy'
        geometries[uid] = transform(shape(geom), PROJECT, interleaved=False)
        dossier = s['dossier'][uid]
        require(dossier['building_uid']==uid and dossier['pilot_slug']==slug, uid)
        begin = end = mesh = ''
        outside = [None]*3
        if uid in tiles:
            tile, feature = tiles[uid], mini[uid]
            ex, p = tile['extras'], feature['properties']
            dates = parse_edtf(span)
            begin = str(dates.earliest_possible)
            end = str(dates.latest_possible + timedelta(days=1))
            require(ex['edtf_raw']==span and ex['pg_daterange_half_open']==dates.pg_daterange_half_open, uid)
            for prop, value in [('valid_from_iso',begin),('valid_to_iso',str(dates.latest_possible)),('condition_state',state)]:
                require(p[prop]==ex[prop]==value, f'{uid} {prop}')
            require(feature['geometry']==geom, f'{uid} minimap footprint')
            uri = tile['content']['uri']
            require(uri==f'meshes/{uid}.glb', uri)
            data = (APP/'tilesets'/zone/uri).read_bytes()
            require(data[:4]==b'glTF' and data==(ROOT/'r2_dist'/zone/uri).read_bytes(), uid)
            mesh = sha256(data).hexdigest()
            outside = measure(tile,data)[0].round(6).tolist()
        rows.append(dict(area=area, uid=uid, route=how, live_index=i if uid in live else None,
                         block=props.get('block'), bin=props.get('bin') or SURVEY.get(uid), bbl=props.get('bbl'),
                         address=props.get('address'), showcase=props.get('is_showcase_block'), rank=ranks.get(uid),
                         distance_key=round(dist,6) if dist is not None else None,
                         mean_lat=round(lat,10) if lat else None, joined_year=raw_year, joined_roof_ft=height,
                         effective_year=built, year_basis=basis, condition=state, outline=evidence,
                         category=dossier['structure_category'], windows=dossier['allow_shader_windows'],
                         start=begin, end_exclusive=end, mesh_sha256=mesh,
                         outside_east_m=outside[0], outside_north_m=outside[1], outside_up_m=outside[2],
                         geometry_sha256=sha256(json.dumps(geom,sort_keys=True,separators=(',',':')).encode()).hexdigest()))
    report = dict(replaced_live=omitted, routes=Counter(r['route'] for r in rows),
                  dates=Counter(r['year_basis'] for r in rows),
                  tile_counts={date:sum(r['start']<=date<r['end_exclusive'] for r in rows)
                               for date in ('1924-07-01','1940-07-01','1977-10-05','1986-07-01','2026-07-01')})
    report['bounds_exceed_1cm'] = sum(max(r['outside_east_m'],r['outside_north_m'],r['outside_up_m'])>.01
                                      for r in rows if r['start'])
    report['neighbors'] = {}
    for uid in curated:
        site = geometries[uid]
        pairs = [(site.distance(geometries[u]),u) for u in live if u in geometries]
        report['neighbors'][uid] = [
            dict(uid=u, edge_m=round(d,2), overlap_m2=round(site.intersection(geometries[u]).area,2),
                 selected=u in tiles, year=live[u]['properties']['year_built'])
            for d,u in sorted(pairs) if d==0 or d==min(pairs)[0]]
    if area=='BX':
        life = sorted((r['start'],r['end_exclusive']) for r in rows if r['route']=='curated')
        report['proxy_gap'] = [life[1][1],life[2][0]]
    anchor = 'bldg_bx_charlotte_1565_tenement_1924' if area=='BX' else 'bldg_bk_gap_arch_1892'
    report['holdout'] = holdout(slug, geometries[anchor].centroid)
    deltas = read(APP/f'terrain/{slug}/terrain_meta.json')['deltas']
    report['terrain_conflicts'] = [year for year in range(1850,2027)
                                   if sum(d['edtf_start']<=year<=d['edtf_end'] for d in deltas)>1]
    report['defaulted_selected'] = [r['uid'] for r in rows if r['year_basis']=='default' and r['start']]
    curbs = {k:projected(v) for k,v in s['curbs'].items()}
    report['curb_crossings'] = {u:crossings(geometries[u],curbs) for u in curated}
    receipt = read(OUT/'input/nyc.json')
    city = {source:d['rows'] for source,d in receipt.items() if d['export_allowed_public_tiles'] is False}
    if area=='BX':
        require('14225005601' in curbs, 'Missing curb')
        report['address'] = address(s,city,geometries)
        report['ranch_audit'] = ranch_audit(s,geometries)
    else:
        require({'19225019067','19225019069','19225019070','19225019082','19225019084'} <= curbs.keys(), 'Missing curb')
        report.update(plaza(s,city,curbs,geometries))
    return rows, report


def holdout(slug, site):
    """Refit on distant curbs, withholding all rows belonging to the three nearest curb IDs."""
    controls = read(ROOT/'data/curated/aerial_gcps.json')[slug]
    coords = np.array([PROJECT(*c['wgs84']) for c in controls])
    focus = np.array([site.x,site.y])
    order = np.argsort(np.linalg.norm(coords-focus, axis=1))
    ids = list(dict.fromkeys(controls[i]['curb_id'] for i in order))[:3]
    held = np.array([c['curb_id'] in ids for c in controls])
    result = dict(held_rows=np.where(held)[0].tolist(), held_ids=ids, controls=len(coords))
    for year in (1924,1951):
        px = np.array([c[f'px_{year}'] for c in controls])
        design = np.column_stack([px, np.ones(len(px))])
        fit, _, rank, _ = np.linalg.lstsq(design[~held],coords[~held]-focus,rcond=None)
        require(rank==3,'Degenerate aerial fit')
        errors = np.linalg.norm(design[held]@fit+focus-coords[held], axis=1)
        target = -fit[2] @ np.linalg.inv(fit[:2])
        result[str(year)] = dict(median_m=round(float(np.median(errors)),2), max_m=round(float(max(errors)),2),
                            errors_m=errors.round(2).tolist(), target_px=target.round(1).tolist())
    return result


def instances(slug, s):
    area, zone = PILOT_ZONES[slug].borough_code, APP/'tilesets'/ZONES[slug]
    for group,items in read(zone/'ornaments.json').items():
        for i,item in enumerate(items):
            host = item['building_uid']
            require(host in s['tile'],f'Parent absent {host}')
            tile = s['tile'][host]['extras']
            start, end = item['edtf_start'], item['edtf_end']
            exact = f'{start}-01-01'==tile['valid_from_iso'] and f'{end}-12-31'==tile['valid_to_iso']
            yield dict(id=f'{area}/{group}/{i}',source='procedural_ornament', host=host,
                       parent_check='exact' if exact else 'date_mismatch', start=start, end=end)
    for i,item in enumerate(read(zone/'streetlights.json')):
        yield dict(id=f'{area}/streetlights/{i}', source='procedural_lamp', mask=item['era_mask'])
    for i,f in enumerate(read(APP/f'data/{slug}_trees.geojson')['features']):
        p = f['properties']
        raw, common = p.get('species_raw') or '', p['species_common']
        source = 'uvpi-gqnh' if p['source']=='nyc_parks_uvpi_gqnh' else 'modeled_tree'
        tier = 'unknown'
        if raw:
            if raw.lower()==common.lower():
                tier = 'same_label'
            elif raw.lower() in ('honeylocust','ginkgo'):
                tier = 'possible_alias'
            else:
                tier = 'different_taxon'
        yield dict(species_check=tier, id=f"{area}/trees/{i}", tree_id=p.get("tree_id"), origin=p["source"], source=source, start=p['planted_era'],
                   raw=raw, common=common, dbh_cm=p['dbh_cm'], planting_verified='no',
                   species_difference=('yes' if raw.lower()!=common.lower() else 'no') if raw else '')


def as_csv(rows):
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def render():
    dossiers, items, report = [], [], {}
    for slug in ZONES:
        s = load(slug)
        rows, info = check(slug,s)
        instances_here = list(instances(slug,s))
        info['instances'] = Counter(r['source'] for r in instances_here)
        info['parents'] = Counter(r['parent_check'] for r in instances_here if r.get('host'))
        info['species'] = Counter(r['species_check'] for r in instances_here if 'species_check' in r)
        info['species_differences'] = sum(r.get('species_difference')=='yes' for r in instances_here)
        report[PILOT_ZONES[slug].borough_code] = info
        dossiers.extend(rows)
        items.extend(instances_here)
        info['inputs_sha256'] = {path.name:sha256(path.read_bytes()).hexdigest()
            for path in (OUT/'input/nyc.json',OUT/f'input/{slug}_curbs.json',ROOT/'data/curated/aerial_gcps.json',
                         DATA/f'{slug}_buildings.geojson',DATA/f'{slug}_dossiers.json',
                         APP/f'tilesets/{ZONES[slug]}/tileset.json',APP/f'data/{slug}_buildings.geojson')}
    return {'dossiers.csv':as_csv(dossiers), 'instances.csv':as_csv(items),
            'audit.json':json.dumps(report, sort_keys=True, indent=2)+'\n'}


def projected(geometry):
    return transform(shape(geometry),PROJECT,interleaved=False)


def crossings(outline, curbs):
    return {k:round(outline.intersection(line).length,2)
            for k,line in curbs.items() if outline.intersects(line)}


def offsets(reference, target):
    a,b = reference.centroid,target.centroid
    return dict(east_m=round(b.x-a.x,2),north_m=round(b.y-a.y,2),
                radius_m=round(a.distance(b),2), edge_m=round(reference.distance(target),2),
                overlap_m2=round(reference.intersection(target).area,2))


def address(s,city,geometries):
    uid = 'bldg_bx_b2966_2010282'
    feature = s['live'][uid]
    modern = geometries[uid]
    (building,), (pluto,), (point,) = (city[k] for k in ('5zhs-2jue','64uk-42ks','uf93-f8nk'))
    bbl = pluto['bbl'].split('.')[0]
    require(building['the_geom']==feature['geometry'] and building['bin']==point['bin']=='2010282',uid)
    require(bbl==feature['properties']['bbl']==building['base_bbl']==building['mappluto_bbl'],uid)
    require(pluto['yearbuilt']==building['construction_year']==str(feature['properties']['year_built']),uid)
    require(pluto['address']==feature['properties']['address']=='1565 CHARLOTTE STREET',uid)
    require(point['house_number']=='1565' and point['street_name']=='CHARLOTTE',uid)
    wave = read(ROOT/'research/wave6_hyperplan/findings/WS13_buildings_charlotte_st_1565_chain.json')
    return dict(bin=building['bin'], bbl=bbl, year=pluto['yearbuilt'],
                footprint_m2=round(modern.area,2),
                address_to_footprint_m=round(modern.distance(projected(point['the_geom'])),2),
                wave6_bbl=wave['bbl'], wave6_intervals=[[r['edtf_start'],r['edtf_end']] for r in wave['states']],
                historic_query_rows=len(city['ipkp-snf6']),
                holdout=holdout('charlotte_st',modern.centroid),
                proxy_offsets={u:offsets(modern,geometries[u]) for u in s['curated']})


ECEF_TO_GRID = Transformer.from_crs(4978,32618,always_xy=True)

def ground_boxes(data, matrix, locked=False):
    """Trace ground edges from triangles. The generator leaves the box bottoms open."""
    xy = ECEF_TO_GRID
    edges=[]
    for vertices,tris,color in arrays(data):
        if locked:
            require(np.all(color[:,3]==0),'Colonnade shader window')
        # Y-up mesh maps to local east, north, up as (x,-z,y).
        x,y,z=vertices.T
        ecef=matrix@np.array([x,-z,y,np.ones(len(x))])
        east,north,_=xy.transform(*ecef[:3])
        ground=np.column_stack([east,north])
        for tri in tris:
            base=tri[y[tri]==0]
            if len(base)==2:
                edges.append(LineString(ground[base]))
    parts=sorted(polygonize(edges).geoms,key=lambda g:g.centroid.x)
    require(parts,'Missing GLB base')
    return parts


def ranch_audit(s,geometries):
    """Measure live BX basement walls against the corresponding source ring."""
    folder=APP/'tilesets'/ZONES['charlotte_st']
    matrix=np.array(read(folder/'tileset.json')['root']['transform']).reshape(4,4).T
    bases,checks,ratios={},{},[]
    for uid,tile in s['tile'].items():
        if uid not in s['live'] or tile['extras']['condition_state']!='rebuilt':
            continue
        data=(folder/tile['content']['uri']).read_bytes()
        base=max(ground_boxes(data,matrix),key=lambda p:p.area)
        source=geometries[uid]
        iou=source.intersection(base).area/source.union(base).area
        ratios.append(iou)
        checks[uid]=dict(source_m2=round(source.area,2),base_m2=round(base.area,2),iou=round(iou,4))
        bases[uid]=base
    keys=list(bases)
    tree=STRtree(list(bases.values()))
    errors=[]
    for uid,base in bases.items():
        for index in sorted(tree.query(base)):
            other=keys[index]
            if uid>=other:
                continue
            physical=geometries[uid].intersection(geometries[other]).area
            rendered=base.intersection(bases[other]).area
            if physical<.1 and rendered>1:
                errors.append(dict(pair=[uid,other],source_m2=round(physical,2),base_m2=round(rendered,2)))
    return dict(base_checks=checks, introduced_overlaps=errors,
                median_iou=round(float(np.median(ratios)),4))


def plaza(s,city,curbs,geometries):
    uid='bldg_bk_gap_mckim_columns_1901'
    pairs={'1463':'bldg_bk_gap_arch_1892','289':uid,'70':'bldg_bk_gap_bailey_fountain_1932'}
    parks={i['number']:i for i in city['6rrm-vxj9']}
    scenic=next(i for i in city['qexa-qpj6'] if i['scen_lm_na']=='Prospect Park')
    folder=APP/'tilesets'/ZONES['eastern_pkwy']
    matrix=np.array(read(folder/'tileset.json')['root']['transform']).reshape(4,4).T
    bases=ground_boxes((folder/f'meshes/{uid}.glb').read_bytes(),matrix,locked=True)
    require(len(bases)==6,'Missing colonnade base')
    return dict(scenic_lp=scenic['lp_number'],dossier_lp=s['dossier'][uid]['lpc_landmark_id'],
                column_bases=[dict(area_m2=round(g.area,2),curbs=crossings(g,curbs),
                                   outside_m2=round(g.difference(geometries[uid]).area,2)) for g in bases],
                fountain_check=fountain_check(geometries[pairs['70']],projected(parks['70']['shape'])),
                basin=basin_check(geometries['bldg_bk_mt_prospect_reservoir_1856']),
                column_holdout=holdout('eastern_pkwy',geometries[uid].centroid),
                parks_offsets={k:offsets(geometries[u],projected(parks[k]['shape'])) for k,u in pairs.items()})


def pixel_projector():
    """Map existing 768-pixel OTI Web Mercator edge coordinates to UTM 18N."""
    slug = 'eastern_pkwy'
    bounds = read(APP/'maps'/slug/'maps_manifest.json')['bounds_wgs84']
    w,s,e,n = [bounds[k] for k in ('west','south','east','north')]
    forward = Transformer.from_crs(4326,3857,always_xy=True).transform
    back = Transformer.from_crs(3857,32618,always_xy=True).transform
    x0,y0 = forward(w,n)
    x1,y1 = forward(e,s)

    return lambda x,y: Point(*back(x0+x*(x1-x0)/768,y0+y*(y1-y0)/768))


def basin_check(proxy):
    """Compare the 1924 dark basin, procedural delta minimum and modeled footprint."""
    to_ground=pixel_projector()
    folder=APP/'terrain/eastern_pkwy'
    meta=read(folder/'terrain_meta.json')
    delta=folder/meta['deltas'][0]['filename']
    bounds=meta['bounds_wgs84']
    with Image.open(delta) as img:
        rgb=np.asarray(img,dtype=np.uint16)
    depth=rgb[:,:,0]*256+rgb[:,:,1]
    rows,cols=np.where(depth==depth.min())
    lon=bounds['west']+(bounds['east']-bounds['west'])*cols.mean()/(depth.shape[1]-1)
    lat=bounds['north']+(bounds['south']-bounds['north'])*rows.mean()/(depth.shape[0]-1)
    terrain=Point(*PROJECT(lon,lat))
    image=APP/'orthos/eastern_pkwy_1924.png'
    with Image.open(image) as img:
        require(img.size==(768,768),'Unexpected OTI dimensions')
        patch=np.asarray(img.convert('L'))[500:715,560:760]
    samples=[]
    for threshold in (85,95,105,115):
        # Bridge the thin horizontal mosaic seam through the pool.
        mask=cv2.morphologyEx(np.uint8(patch<threshold),cv2.MORPH_CLOSE,np.ones((5,1),np.uint8))
        _,_,stats,centroids=cv2.connectedComponentsWithStats(mask)
        hits=[i for i,(x,y,width,height,area) in enumerate(stats)
              if x and y and x+width<200 and y+height<215 and area>10000]
        require(len(hits)==1, 'Reinspect the 1924 water mask')
        px=centroids[hits[0]]+[560.5,500.5]
        point=to_ground(*px)
        samples.append(dict(threshold=threshold,px=px.round(2).tolist(),pixels=int(stats[hits[0],4]),
                            terrain_m=round(point.distance(terrain),2),
                            proxy_m=round(point.distance(proxy.centroid),2)))
    return dict(samples=samples,terrain_to_proxy_m=round(terrain.distance(proxy.centroid),2),
                delta_sha256=sha256(delta.read_bytes()).hexdigest(),
                image_sha256=sha256(image.read_bytes()).hexdigest())


def fountain_check(proxy,parks):
    """Compare the dark basin detail in the unaligned 1951 OTI image with both locations."""
    slug = 'eastern_pkwy'
    to_ground=pixel_projector()

    def residual(x,y):
        center=to_ground(x,y)
        return dict(px=[round(float(x),2),round(float(y),2)],
                    parks_distance_m=round(center.distance(parks),2),
                    proxy_distance_m=round(center.distance(proxy.centroid),2))

    path=APP/'orthos/eastern_pkwy_1951.png'
    with Image.open(path) as img:
        require(img.size==(768,768), 'Unexpected OTI dimensions')
        patch=np.asarray(img.convert('L'))[304:338,323:348]
    centers=[]
    for threshold in (90,105,120,135):
        _,_,stats,centroids=cv2.connectedComponentsWithStats(np.uint8(patch<threshold))
        matches=[centroids[i] for i,(x,y,width,height,area) in enumerate(stats)
                 if x>0 and y>0 and x+width<25 and y+height<34 and area>20]
        require(len(matches)==1, 'Review the 1951 basin ROI')
        centers.append(dict(threshold=threshold,**residual(*(matches[0]+[323.5,304.5]))))
    return {'1951_dark_centers':centers, '2024_manual_center':residual(336,319),
            '1951_sha256':sha256(path.read_bytes()).hexdigest(),
            '2024_sha256':sha256((APP/'orthos/eastern_pkwy_2024.png').read_bytes()).hexdigest(),
            '1951_proxy_z18':holdout(slug,proxy.centroid)['1951'],
            '1951_parks_z18':holdout(slug,parks)['1951']}


if __name__=='__main__':
    files = render()
    OUT.mkdir(parents=True, exist_ok=True)
    for name,data in files.items():
        (OUT/name).write_text(data)
