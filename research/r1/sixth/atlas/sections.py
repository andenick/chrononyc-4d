"""Prespecified development-only midblock sections. Read crops before unsealing offsets."""
from pathlib import Path
import argparse,hashlib,json,csv
from collections import defaultdict
import numpy as np
import cv2
from shapely import transform
from shapely.ops import unary_union
from shapely.geometry import shape, Polygon, Point
from pyproj import Transformer
root=Path(__file__).resolve().parent
names={'MN':'union_square','QN':'astoria_33_31'}
tr=Transformer.from_crs(4326,32618,always_xy=True)
digest=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()

def sections():
    east=lambda q:f'East {q} Street'
    S=lambda q:f'{q} Street'
    M='5 Avenue'
    I='Irving Place'
    P='Park Avenue South'
    B='Broadway'
    U='University Place'
    V='31 Avenue'
    for road,i in [(M,14),(M,15),(M,16),(M,17),(M,18),(I,14),(I,15),(I,16),
                   (I,17),(P,18),(P,19),(U,11),(U,12),(U,13)]:
        yield 'MN',road,east(i),east(i+1)
    for i,a,b in [(12,U,B),(13,M,U),(14,I,'3 Avenue'),(15,M,'Union Square West'),
                  (16,'Union Square East',I),(19,B,P)]:
        yield 'MN',east(i),a,b
    for i in range(29,37):
        yield 'QN',V,S(i),S(i+1)
    for i in (30,32,33,34,35,36,37):
        yield 'QN',S(i),B,V
    for i in (32,33,34,35):
        yield 'QN',S(i),V,'30 Avenue'
    yield 'QN',B,S(32),S(33)

def stations(inputs,review):
    info=json.loads((root.parents[1]/'fifth/atlas/summary.json').read_text())
    counters=defaultdict(int)
    roads={}
    receipts={x['key']:x for x in json.loads((root.parents[1]/'fourth/mn_qn/receipts.json').read_text())}
    for area,slug in names.items():
        path=inputs/('AXIS'+area)
        assert digest(path)==receipts[path.name]['sha256']
        roads[area]=[(v['street_nm'],v['streetwidt'],transform(shape(v['the_geom']),
            tr.transform,interleaved=False)) for v in json.loads(path.read_text())
            if v.get('feat_type')=='Mapped_St' and v.get('street_nm')]
    for area,name,a,b in sections():
        counters[area]+=1
        slug=names[area]
        code=area+str(counters[area]).zfill(2)
        origin=info[slug]['origin_utm_m']
        lines=lambda road:unary_union([r[2] for r in roads[area] if r[0]==road])
        base=lines(name)
        def cut(road):
            p=base.intersection(lines(road))
            assert p.geom_type=='Point' and not p.is_empty,(code,road)
            return np.array(p.coords[0])
        start,end=cut(a),cut(b)
        mid=base.interpolate(base.project(Point((start+end)/2)))
        axis=np.array(mid.coords[0])-origin
        u=(end-start)/np.linalg.norm(end-start)
        left=np.array([-u[1],u[0]])
        widths={row[1] for row in roads[area] if row[0]==name and row[2].distance(mid)<.02}
        assert len(widths)==1 and next(iter(widths)).isdigit(),(code,widths)
        yield dict(code=code,name=name,start=a,end=b,width_ft=int(next(iter(widths))),
                   x=axis[0],y=axis[1],nx=left[0],ny=left[1])

def offset(code,year):
    k=hashlib.sha256(f'R1F/{year}/{code}'.encode()).digest()
    return (k[2]%81-40),1 if k[3]%2 else -1

def bundle(review,slug,year):
    scene=json.loads((review/slug/'scene.json').read_text())
    path=review/slug/f'{year}.webp'
    assert digest(path)==scene['images'][str(year)]['sha256']
    assert scene['registration_accepted'] is False
    img=cv2.imread(str(path),0)
    return scene,img

def generate(args):
    args.out.mkdir(exist_ok=True,parents=True)
    table=list(stations(args.inputs,args.review))
    scenes={}
    for area,slug in names.items():
        points=[p for p in table if p['code'].startswith(area)]
        for year in (1924,1951):
            scene,img=bundle(args.review,slug,year)
            w,s,e,n=scene['box']
            scenes[slug+'/'+str(year)]=scene['images'][str(year)]['sha256']
            canvas=np.zeros((5*155,4*310),np.uint8)
            for i,r in enumerate(points):
                jitter,flip=offset(r['code'],year)
                yy,xx=np.mgrid[:121,:301]
                across=(xx-150-jitter)*flip/5
                along=(60-yy)*flip/5
                x=r['x']+across*r['nx']+along*r['ny']
                y=r['y']+across*r['ny']-along*r['nx']
                patch=cv2.remap(img,((x-w)*img.shape[1]/(e-w)-.5).astype(np.float32),
                    ((n-y)*img.shape[0]/(n-s)-.5).astype(np.float32),cv2.INTER_LINEAR)
                u=i%4*310
                v=i//4*155
                canvas[v+18:v+139,u:u+301]=patch
                for tick in range(0,301,10):
                    ht=7 if tick%50==0 else 3
                    canvas[v+18-ht:v+18,u+tick]=255
                    canvas[v+139:v+139+ht,u+tick]=255
                    if tick%50==0:
                        cv2.putText(canvas,str(tick),(u+tick-8,v+153),0,.29,230)
                for q in [0,295]:
                    canvas[v+78,u+q:u+q+6]=255
                cv2.putText(canvas,r['code'],(u+8,v+12),0,.4,255)
            cv2.imwrite(str(args.out/f'{area}{year}.png'),canvas)
    with (args.out/'stations.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=table[0],lineterminator='\n')
        w.writeheader()
        w.writerows(table)
    print(json.dumps(scenes,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['inputs','review','out']:
        p.add_argument(arg,type=Path)
    generate(p.parse_args())
