"""Reproduce R1K screen readings and raw ground displacements. Never fit an alignment."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean, median

from pyproj import Geod, Transformer

HERE = Path(__file__).resolve().parent
R1 = HERE.parents[1]
ROOT = R1.parents[1]
G = Geod(ellps='WGS84')
FORWARD = Transformer.from_crs(4326,3857,always_xy=True).transform
INVERSE = Transformer.from_crs(3857,4326,always_xy=True).transform
YEARS = ('2024','1996','1951','1924')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def data(path):
    return json.loads(path.read_text())


def verify_readings(plan, rows):
    windows = {v['id']:v['pixels'] for v in data(HERE/'grids.json')}
    for prefix,region in data(HERE/'next.json').items():
        for i,(x,y,_,_) in enumerate(region,13):
            windows[f'{prefix}{i:02}'] = {year:[x-80,y-80] for year in YEARS}
    excluded = plan['supplement']['exclusions']
    assert set(rows).isdisjoint(excluded)
    assert set(rows) | set(excluded) == set(windows)
    reconstructed = {}
    for name in ['reads.txt','more.txt']:
        for line in (HERE/name).read_text().splitlines():
            key,*marks,radius = line.split(' | ')[0].split()
            assert key not in reconstructed
            readings = reconstructed[key] = {}
            top = ((int(key[2:])-1)%4)*336
            for i,(year,v) in enumerate(zip(YEARS,marks,strict=True)):
                if v == '-':
                    readings[year] = None
                    continue
                left = i*320
                x,y = map(int,v.split(','))
                assert left<=x<left+320 and top<=y<top+320
                u,w = windows[key][year]
                readings[year] = [u+(x-left)/2, w+(y-top)/2]
            if key not in excluded:
                assert rows[key]['pixels'] == readings
                assert rows[key]['uncertainty_m'] == int(radius)
    assert set(reconstructed) == set(windows)
    return reconstructed


def summarize(points):
    lengths = sorted(v['length'] for v in points)
    n = len(points)
    if not n:
        return {'count':0}
    return dict(count=n, mean_e=mean(v['e'] for v in points),mean_n=mean(v['n'] for v in points),
                rmse=math.sqrt(mean(x*x for x in lengths)),median=median(lengths),
                p95=lengths[math.ceil(n*.95)-1],maximum=max(lengths))


def area(prefix,sc,rows,readings,review):
    slug = sc['slug']
    assert sc['source_receipt'] == digest(R1/'second/tiles/receipts.json')
    assert sc['crs']==3857 and not sc['registration_accepted'] and not sc['public']
    w,h = sc['images']['2024']['size']
    for y in YEARS:
        im = sc['images'][y]
        assert im['size']==[w,h] and im['source_year']==int(y)
        if review:
            from PIL import Image
            path = review/slug/(y+'.webp')
            assert digest(path)==im['sha256']
            with Image.open(path) as img:
                assert img.size==(w,h)
                assert sha256(img.convert('RGB').tobytes()).hexdigest()==im['rgb_sha256']
    l,b,r,t = sc['extent']
    def ll(p):
        return INVERSE(l+p[0]*(r-l)/w,t-p[1]*(t-b)/h)
    def xy(ll_point):
        x,y=FORWARD(*ll_point)
        return [(x-l)*w/(r-l),(t-y)*h/(t-b)]
    def distance(a,c):
        return G.inv(*a,*c)[2]
    controls=[p['wgs84'] for p in data(ROOT/'data/curated/aerial_gcps.json')[slug]]
    axes={tuple(p['ll']) for p in data(R1/'sixth/pilots/frozen.json')['probes'] if p['point'].startswith(prefix)}
    assert len(controls)==16 and len(axes)==10
    prior=controls+list(axes)
    def nearest(p):
        return min(math.dist(p,xy(z)) for z in prior)
    points=[v for v in rows.values() if v['slug']==slug]
    assert len(points)==15 and all(v['id'].startswith(prefix) for v in points)
    if prefix=='BX':
        assert nearest(readings['BX10']['2024'])<24
    L,B,R,T=sc['box']
    bands=[]
    for ring in sc['masks']['1924']:
        box=[((a-L)*w/(R-L),(T-d)*h/(T-B)) for a,d in ring]
        xs,ys=zip(*box)
        assert len(set(xs))==len(set(ys))==2
        bands.append((min(xs),min(ys),max(xs),max(ys)))
    def gap(p):
        x,y=p
        return min(math.hypot(max(a-x,x-c,0),max(j-y,y-d,0)) for a,j,c,d in bands)
    out={'bands':bands,'points':{},'years':{}}
    quads={}
    for v in points:
        orig=v['pixels']['2024']
        assert nearest(orig)>24
        assert math.dist(xy(ll(orig)),orig)<1e-5
        key=v['id']
        quads[key]=('N' if orig[1]<h/2 else 'S')+('W' if orig[0]<w/2 else 'E')
        detail=out['points'][key]={'quadrant':quads[key],'nearest_prior_px':nearest(orig),
                                  'nearest_prior_m':min(distance(ll(orig),z) for z in prior)}
        for y,p in v['pixels'].items():
            if not p:
                detail[y]=None
                continue
            assert 0<=p[0]<w and 0<=p[1]<h
            if y=='1924':
                assert gap(p)>0
                detail['stripe_gap_px']=gap(p)
            if y=='2024':
                continue
            az,_,d=G.inv(*ll(orig),*ll(p))
            detail[y]={'e':math.sin(math.radians(az))*d,'n':math.cos(math.radians(az))*d,'length':d}
    for y in YEARS[1:]:
        scores={}
        for q in ('all','NW','NE','SE','SW'):
            subset=[v[y] for v in out['points'].values() if q=='all' or v['quadrant']==q]
            scores[q]={'attempted':len(subset),**summarize([v for v in subset if v])}
        out['years'][y]=scores
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review',type=Path,nargs='?',help='Optional private R1J review folder')
    args=parser.parse_args()
    plan=data(HERE/'plan.json')
    assert digest(HERE/'grids.json')==plan['panels']
    assert digest(HERE/'next.json')==plan['supplement']['panels']
    assert digest(HERE/'points.json')==plan['points_sha256']
    assert digest(HERE/'sources.json')=='dc9eab3b6489a86542db651dce60498b7ae69d530ab2b2ceadeb34320749121e'
    rows={r['id']:r for r in data(HERE/'points.json')}
    assert len(rows)==len(data(HERE/'points.json'))==30
    readings=verify_readings(plan,rows)
    src=data(HERE/'sources.json')
    report={'accepted':False,'fit':None,'basis':'2024 to earlier reading, geodesic metres, positive east and north'}
    for prefix,slug in zip(('BX','BK'),plan['areas'],strict=True):
        report[slug]=area(prefix,src[slug],rows,readings,args.review)
    print(json.dumps(report,indent=2,default=float,allow_nan=False))


if __name__=='__main__':
    main()
