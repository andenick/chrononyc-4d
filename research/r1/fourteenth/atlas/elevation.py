"""Airborne roof evidence only, no corrections to source geometry."""
import json
from hashlib import sha256
from datetime import datetime, timedelta
from pathlib import Path
import sys
import numpy as np
import laspy
import shapely as sh

ROOT=Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def dist(z):
    out={'n':len(z)}
    if len(z)>=30:
        lo,med,hi=np.percentile(z,[10,50,90]).round(3).tolist()
        out.update(p10=lo,median=med,p90=hi)
    return out


def date(seconds):
    adjusted=1e9+float(seconds)
    offset=18 if adjusted>=1167264018 else 16
    return str((datetime(1980,1,6)+timedelta(seconds=adjusted-offset)).date())


def compare(pack,scratch):
    outputs={}
    targets=read(ROOT/'design.json')['ids']
    for site in ['union_square','astoria_33_31']:
        scene=read(pack/'review'/site/'scene.json')
        assert scene['crs']==32618 and not scene['public']
        origin=np.array(scene['extent'][:2])-scene['box'][:2]
        shapes={f['bin']:sh.Polygon(f['parts'][0][0]) for f in scene['records']
                if f.get('bin') in targets and f['kind']=='building'}
        if site=='union_square':
            old,=[sh.Polygon(f['parts'][0][0]) for f in scene['records']
                  if f.get('bin')=='1084306' and f['kind']=='historic']
        for tag in ['4920','9306']:
            arrays=[]
            for row in read(ROOT/'nodes.json'):
                if not row['key'].startswith('L'+tag):continue
                path=scratch/(row['cache']+'-atlas')/row['key']
                assert sha256(path.read_bytes()).hexdigest()==row['sha256']
                with laspy.open(path) as stream:
                    if any(stream.header.maxs[i]<origin[i]-300 or stream.header.mins[i]>origin[i]+300 for i in [0,1]):
                        continue
                    c=stream.read()
                x,y=np.asarray(c.x)-origin[0],np.asarray(c.y)-origin[1]
                ok=(np.asarray(c.withheld)==0)&(abs(x)<300)&(abs(y)<300)
                arrays.append(np.column_stack((x,y,c.z,c.classification,c.return_number,c.gps_time))[ok])
            x,y,z,cls,ret,t=np.vstack(arrays).T
            for b,foot in shapes.items():
                grade=(cls==2)&sh.contains_xy(foot.buffer(8),x,y)&~sh.contains_xy(foot,x,y)
                p=foot.intersection(old) if b=='1084306' else foot
                roof=sh.contains_xy(p.buffer(-2),x,y)&np.isin(cls,[1,6])&(ret==1)
                g=dist(z[grade])
                result=dict(ground=g,absolute=dist(z[roof]),relative=dist(z[roof]-g['median']),
                            days=sorted({date(i) for i in t[roof]}))
                outputs.setdefault(b,{})[tag]=result
    return outputs


if __name__=='__main__':
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2))
