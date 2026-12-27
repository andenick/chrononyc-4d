"""Replay the frozen tests with local, hash-matched files only. No network or image export."""
from pathlib import Path
import csv
from hashlib import sha256
import sys
import json
import numpy as np
from PIL import Image
from shapely import Polygon, union_all, contains_xy, Point
from pyproj import Transformer

D = Path(__file__).resolve().parent
S = Path(sys.argv[1])
Q = S/'r1z-mn'
read = lambda f: json.loads(f.read_bytes())
pin = lambda f: sha256(f.read_bytes()).hexdigest()
v = read(S/'r1x/viewer/pack/review/union_square/scene.json')
index = {r['id']:r for r in v['records']}
g = {k:union_all([Polygon(p[0],p[1:]) for p in r['parts']]) for k,r in index.items() if r.get('parts')}
cases = list(csv.DictReader((D.parents[1]/'twentyfifth/manhattan/cases.csv').open()))
keys = {f'MN{i:02d}':cases[i-1]['uid'] for i in (3,13,19)}
groups = {k:g[uid] for k,uid in keys.items()}
groups['MN1319'] = groups['MN13'].union(groups['MN19'])
site = lambda key: 'MN03' if '03' in key else 'MN1319'
for key,uid in keys.items():
    row = cases[int(key[-2:])-1]
    others = [k for k in g if index[k]['kind']=='building'
              and index[k].get('bbl','')[:6]==row['base_bbl'][:6]
              and k!=row['best'] and g[k].area>=300]
    first = min(others, key=lambda k:(g[k].distance(groups[key]), k))
    print('Control',key,first,index[first]["bin"],file=sys.stderr)
    groups['control_'+key] = g[first]

years = [2016,2018,2020,2022,2024]
to_web = Transformer.from_crs(32618,3857,always_xy=True).transform
from_wgs = Transformer.from_crs(4326,32618,always_xy=True).transform
e,n = (v['extent'][a]-v['box'][a] for a in (0,1))
M = 20037508.342789244

def pixel(x,y):
    wx,wy = to_web(x+e,y+n)
    return (wx+M)*2**25/M,(M-wy)*2**25/M

def frame(name,year,high=False):
    half = 360 if high else 128
    tiles = read(Q/('detail.json' if high else 'tiles.json'))
    image = Image.new('RGB',(2*half,2*half))
    filled = 0
    for t in tiles:
        if t['site']!=name or str(year) not in t['id'].split('_')[0]:
            continue
        f = S/t['file']
        assert pin(f)==t['sha256']
        _,ty,tx = map(int,t['url'].split('/')[-3:])
        i,j = t['center']
        im = Image.open(f)
        assert im.size==(256,256)
        x,y = tx*256-i+half,ty*256-j+half
        image.paste(im,(x,y))
        filled += (min(x+256,half*2)-max(x,0))*(min(y+256,half*2)-max(y,0))
    assert filled==4*half*half
    return np.asarray(image), (i-half,j-half)

def measure():
    results={}
    for k,shape in groups.items():
        x,y,X,Y = shape.bounds
        xx,yy = np.meshgrid(np.arange(np.ceil(x*2),X*2)/2,np.arange(np.ceil(y*2),Y*2)/2)
        keep = contains_xy(shape.buffer(-2),xx,yy)
        u,w = pixel(xx[keep],yy[keep])
        levels=[]
        for yr in years:
            im,(ox,oy) = frame(site(k),yr)
            i,j = np.floor(u-ox).astype(int),np.floor(w-oy).astype(int)
            assert min(i.min(),j.min())>=0 and max(i.max(),j.max())<256
            levels.append(im[j,i] @ [0.299,0.587,0.114])
        data = np.array(levels)
        results[k] = dict(n=len(u),mean=data.mean(axis=1).round(2).tolist(),
                          sd=data.std(axis=1).round(2).tolist(),
                          scores=(1-np.corrcoef(data).diagonal(1)).round(4).tolist())
    return results

def address():
    out=[]
    for a in read(Q/'points'):
        x,y=from_wgs(*a['the_geom']['coordinates'])
        pt=Point(x-e,y-n)
        out.append(dict(id=a['addresspointid'],house=a['house_number'],street=a['full_street_name'],
                        bin=a['bin'],modified=a['modified_date'][:10],
                        xy=np.round([pt.x,pt.y],3).tolist(),
                        distances={k:round(pt.distance(groups[k]),3) for k in keys}))
    return out

if __name__=='__main__':
    out=dict(scores=measure(),addresses=address())
    print(json.dumps(out,indent=1))
    if '--record' in sys.argv:
        (D/'results.json').write_text(json.dumps(out,indent=2)+'\n')
    else:
        for r in read(D/'receipts.json'):
            assert pin(S/r['path'])==r['sha256'], r['path']
        assert out==read(D/'results.json')
