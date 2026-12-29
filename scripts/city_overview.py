"""Overview tiles intersecting New York City planning geometry at zoom 13."""
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import math
from shapely import transform, union_all
from shapely.geometry import shape,box
from city_sample import PIN,digest,project,HALF,SIDE,SERVICES,sample,private_root


def grid(data):
    if digest(data)!=PIN:
        raise ValueError('Recheck the boundary edition')
    outline=union_all([transform(shape(f['geometry']),project,interleaved=False).buffer(0)
                       for f in json.loads(data)['features']])
    left,bottom,right,top=outline.bounds
    step=SIDE*8
    for i in range(math.floor((left+HALF)/step),math.ceil((right+HALF)/step)):
        for j in range(math.floor((HALF-top)/step),math.ceil((HALF-bottom)/step)):
            a,b=i*step-HALF,HALF-j*step
            if outline.intersects(box(a,b-step,a+step,b)):
                yield i,j


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('--fetch',action='store_true')
    args=ap.parse_args()
    small=private_root(args.root/'overview')
    small.mkdir(exist_ok=True)
    keys=[(year,x,y) for x,y in grid((args.root/'nta.geojson').read_bytes()) for year in SERVICES]
    print(len(keys),'overview requests',flush=True)
    with ThreadPoolExecutor(5) as pool,(small/'samples.jsonl').open('w') as log:
        for k,r in zip(keys,pool.map(lambda k:sample(small,k,args.fetch,13),keys)):
            print(json.dumps(dict(year=k[0],x=k[1],y=k[2],**r)),file=log,flush=True)
