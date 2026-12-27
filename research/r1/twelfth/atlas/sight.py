"""Screen three points per frontage. No claim of terrestrial visibility or alignment."""
from pathlib import Path
import math
import sys
import json
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, LineString, shape
from pyproj import Transformer

ROOT=Path(__file__).resolve().parent


def inspect(pack, roads):
    scene=json.loads((pack/'review/union_square/scene.json').read_bytes())
    rows=json.loads((ROOT/'results.json').read_bytes())['rows']
    shapes=[(Polygon(ring[0],ring[1:]),f['bin']) for f in scene['records']
            if f.get('height') and f.get('bin') for ring in f['parts']]
    geo=Transformer.from_crs(32618,4326,always_xy=True)
    origin=np.array(scene['extent'][:2])-np.array(scene['box'][:2])
    features=json.loads((roads/'union_square.geojson').read_bytes())['features']
    results=[]
    for eye in ([74.5,98,1.65],[76,116,1.65],[80,107,1.65]):
        pt=Point(geo.transform(*(origin+eye[:2])))
        hit=[f['id'] for f in features if f['geometry']['type']=='Polygon' and shape(f['geometry']).covers(pt)]
        target=np.array([-21,115,29.0])
        forward=target-eye
        forward/=np.linalg.norm(forward)
        right=np.cross(forward,[0,0,1])
        right/=np.linalg.norm(right)
        up=np.cross(right,forward)
        f=480/math.tan(math.radians(55/2))
        X,Y=[],[]
        blockers=set()
        for row in rows:
            a,b=np.array(row['endpoints'])
            for t in (.05,.5,.95):
                loc=a+t*(b-a)
                line=LineString([eye[:2],loc])
                for p,bn in shapes:
                    if bn!=row['bin'] and p.intersects(line):
                        blockers.add(bn)
                for z in (.01,row['height']):
                    q=np.r_[loc,z]-eye
                    X.append(480+f*np.dot(q,right)/np.dot(q,forward))
                    Y.append(320-f*np.dot(q,up)/np.dot(q,forward))
        results.append(dict(eye=eye,target=target.tolist(),surface=hit,blockers=sorted(blockers),
                            ranges_xy=np.round([min(X),max(X),min(Y),max(Y)]).tolist()))
    return results


if __name__=='__main__':
    print(json.dumps(inspect(*map(Path,sys.argv[1:])),indent=2))
