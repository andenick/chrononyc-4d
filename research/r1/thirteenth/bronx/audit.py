"""Offline area audit: dated evidence is never fitted or used to promote any geometry."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely import transform, union_all
from shapely.geometry import Polygon, box, shape

HERE = Path(__file__).resolve().parent
SCENE = 'c5d2b86627c28be2593b571bcd06de91142a6d7f6c979473b8543402adf0c40b'
BLOCKS = ('2966', '2978')


def read(f):
    return json.loads(f.read_bytes())


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def part(entry):
    return shape(dict(type='MultiPolygon', coordinates=entry['parts']))


def pct(f):
    return round(100*f, 3)


def main(root):
    sources = {}
    for r in read(HERE/'receipts.json'):
        assert not r['public'] and r['url'].startswith('https://')
        if r['sha256']:
            f=root/r['folder']/r['id']
            assert f.stat().st_size == r['bytes'] and digest(f) == r['sha256']
            sources[r['id']]=f
    base=root/'r1l/c/pack/review/charlotte_st'
    assert digest(base/'scene.json') == SCENE
    scene=read(base/'scene.json')
    assert not (scene['registration_accepted'] or scene['public'])
    for year in (1924,1951,1996,2024):
        s=scene['images'][str(year)]
        assert digest(base/f'{year}.webp') == s['sha256']
    x0,y0,x1,y1=scene['box']
    u0,v0,u1,v1=scene['extent']
    w=box(x0,y0,x1,y1)
    mask=union_all([Polygon(r) for r in scene['masks']['1924']['rings']])
    projector=Transformer.from_crs(4326,3857,always_xy=True)
    feet=Transformer.from_crs(4326,2263,always_xy=True)
    def xy(lon,lat):
        u,v=projector.transform(lon,lat)
        return np.round(x0+(x1-x0)*(u-u0)/(u1-u0),4), np.round(y0+(y1-y0)*(v-v0)/(v1-v0),4)
    def project(row,fn=xy):
        return transform(shape(row['the_geom']),fn,interleaved=False)

    rows=read(sources['lot'])
    lots={r['bbl']:project(r) for r in rows}
    metric={k:union_all([project(r,feet.transform) for r in rows if r['block']==k]) for k in BLOCKS}
    fp=read(sources['fg'])
    survey={r['bin']:r for r in csv.DictReader((HERE/'../../fifth/pilots/reconciliation.csv').open())
            if r['bbl'][2:6] in BLOCKS and r['area']=='charlotte_st'}
    served={r['bin']:r for r in scene['records'] if r.get('kind')=='pilot'}
    other={r['id']:r for r in scene['inventory']['other']}
    assert len(survey)==len(fp)==58 and set(survey)=={r['bin'] for r in fp}
    dof=read(sources['DOF'])
    rolls={r['parid']:r for r in dof if r['period']=='1'}
    assert len(rolls)==44 and len(dof)==88
    for r in dof:
        assert r['period'] in ('1','3') and r['yrbuilt']==rolls[r['parid']]['yrbuilt']
    agreements={r['borough']+r['block'].zfill(5)+r['lot'].zfill(4):r for r in read(sources['AGR']) if r['block']=='2966'}
    assert set(rolls)=={r['base_bbl'] for r in fp}=={k for k in lots if k[2:6] in BLOCKS}
    assert {k for k in rolls if k[2:6]=='2966'}-agreements.keys()=={'2029660017'}
    assert len(agreements)==32
    historical=read(sources['dss'])
    assert len(historical)>0 and read(sources['hg'])==[]
    assert all(not any(project(r).intersects(lots[k]) for k in rolls) for r in historical)
    output=[]
    for row in sorted(fp,key=lambda r:(r['base_bbl'],r['bin'])):
        k=row['base_bbl']
        i=row['bin']
        f=project(row)
        s=survey[i]
        l=lots[k]
        assert s['bbl']==k and f.is_valid and l.is_valid and l.covers(f.centroid)
        if i in served:
            p=part(served[i])
            assert p.hausdorff_distance(f)<.01 and served[i]['id']==s['uid']
            mode='served'
        else:
            assert s['uid'] in other
            mode='outline' if other[s['uid']]['paths'] else 'record'
        output.append(dict(bbl=k,bin=i,label=s['address'],uid=s['uid'],mode=mode,
                           year_fp=row.get('construction_year'),year_roll=rolls[k]['yrbuilt'],
                           agreement=k in agreements,lot_in_image_pct=pct(w.intersection(l).area/l.area),
                           footprint_in_image_pct=pct(w.intersection(f).area/f.area),
                           lot_mask_1924_pct=pct(l.intersection(mask).area/l.area),
                           footprint_mask_1924_pct=pct(f.intersection(mask).area/f.area),
                           footprint_outside_lot_pct=pct(f.difference(l).area/f.area)))
    out={r['bin']:r for r in output}
    plates=read(HERE/'plates.json')
    targets=read(HERE/'targets.json')
    assert len(targets)==len({t['bin'] for t in targets})==10
    for plate,key in zip(plates,['img4-140','Br143'],strict=True):
        raw=root/'r1m-bronx'/plate['id']
        assert digest(raw)==digest(sources[key])==plate['sha256']
        with Image.open(raw) as im:
            assert im.format=='JPEG'
            width,height=im.size
        for t in targets:
            if t['bin'] not in plate['bins']:
                continue
            x,y,x2,y2=t['box']
            assert 0<=x<x2<=width and 0<=y<y2<=height
            assert t['block']==t['bbl'][2:6]
            assert part(t).equals_exact(lots[t['bbl']],.00011)
            r=served.get(t['bin']) or out[t['bin']]
            assert t['uid']==r.get('id',r.get('uid')) and t['bbl']==r['bbl']
            assert [q['year'] for q in t['references']]==[1924,1951,1996,2024]
    assert sorted(i for p in plates for i in p['bins'])==sorted(t['bin'] for t in targets)
    proxies=[p for p in scene['records'] if p['kind']=='proxy' and '1565' in p['name']]
    assert len(proxies)==3 and all(part(p).disjoint(lots['2029660032']) for p in proxies)
    result=dict(public=False,accepted=False,scene=SCENE,
                survey=digest(HERE/'../../fifth/pilots/reconciliation.csv'),
                block_lot_distance_m=round(metric['2966'].distance(metric['2978'])*1200/3937,3),
                history_bbox_rows=len(historical),history_site_rows=0,
                source_hashes=len(sources),comparison_cases=len(targets),
                records=output)
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    main(p.parse_args().root)
