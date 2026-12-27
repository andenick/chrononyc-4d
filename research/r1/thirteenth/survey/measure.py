"""Two independent acquisitions, fixed coordinate transform, no fitted registration."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
import laspy
import shapely as sh
from pyproj import Transformer

HERE=Path(__file__).resolve().parent
DESIGN=json.loads((HERE/'design.json').read_bytes())
PINS=json.loads((HERE/'packets.json').read_bytes())
LAYERS=['4920','9306']


def points(folder,layer):
    windows=[v['window'] for s in DESIGN['areas'].values() for v in s['targets'].values()]
    chunks=[]
    for key,r in PINS.items():
        if not key.startswith('L'+layer+'_'):
            continue
        path=folder/key
        if sha256(path.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Survey drift '+key)
        data=laspy.read(path)
        assert len(data.points)==r['count']
        x,y,z=map(np.asarray,(data.x,data.y,data.z))
        valid=(np.asarray(data.withheld)==0)&(z>=-3)&(z<=120)
        keep=np.zeros(len(x),dtype=bool)
        for a,b,c,d in windows:
            keep|=(x>=a)&(x<=c)&(y>=b)&(y<=d)
        mask=keep&valid
        chunks.append(np.column_stack([np.asarray(f)[mask] for f in [x,y,z,data.classification,data.return_number,data.gps_time]]))
    return np.concatenate(chunks)


def local(data,scene,window):
    w,s,e,n=window
    x,y=data[:,:2].T
    q=data[(x>=w)&(x<=e)&(y>=s)&(y<=n)].copy()
    lon,lat=Transformer.from_crs(6347,4326,always_xy=True).transform(*q[:,:2].T)
    x,y=Transformer.from_crs(4326,scene['crs'],always_xy=True).transform(lon,lat)
    a,b,c,d=scene['box']
    w,s,e,n=scene['extent']
    q[:,0]=a+(x-w)*(c-a)/(e-w)
    q[:,1]=b+(y-s)*(d-b)/(n-s)
    return q


def thin(q):
    order=np.argsort(-q[:,2],kind='stable')
    pixels=np.floor(q[order,:2]*4).astype(np.int32)
    _,indices=np.unique(pixels,axis=0,return_index=True)
    return q[order[indices],:3]


def encode(points,base):
    packed=np.rint((points-base)*100)
    assert np.max(np.abs(packed))<32768
    return b64encode(packed.astype('<i2').tobytes()).decode('ascii')


def sample(q,row):
    footprint=sh.union_all([sh.Polygon(p[0],p[1:]) for p in row['parts']])
    def inside(g):
        return sh.contains_xy(g,q[:,0],q[:,1])
    interior=inside(footprint)
    grade=(q[:,3]==2)&~interior&inside(footprint.buffer(8))
    roof=np.isin(q[:,3],[1,6])&(q[:,4]==1)&interior
    inset=roof&inside(footprint.buffer(-1.5))
    assert grade.sum()>=20 and inset.sum()>=20
    height=float(np.median(q[grade,2]))
    q[:,2]-=height
    z=q[inset,2]
    base=[round(footprint.centroid.x,2),round(footprint.centroid.y,2),0.]
    summary=dict(base=base,grade=round(height,3),nGround=int(grade.sum()),nFirst=int(roof.sum()),nInside=len(z),
                 nDisplay=len(thin(q[roof])),gps=[float(q[:,5].min()),float(q[:,5].max())],
                 percentiles=np.percentile(z,[10,50,90]).round(3).tolist(),
                 medianDelta=round(float(np.median(z))-row['height'],3))
    payload=dict(roof=encode(thin(q[roof]),base))
    if row['bin']=='3347227':
        ground=q[(q[:,3]==2)&inside(footprint.buffer(10)),:3]
        payload['ground']=encode(ground,base)
        summary['nPlaza']=len(ground)
    return summary,payload


def measure(pack,folder,out):
    if out.resolve().is_relative_to(HERE.parents[3]):
        raise ValueError('Private output only')
    out.mkdir(parents=True,exist_ok=True)
    totals={}
    payload={}
    for layer in LAYERS:
        data=points(folder,layer)
        for slug,area in DESIGN['areas'].items():
            raw=(pack/'review'/slug/'scene.json').read_bytes()
            assert sha256(raw).hexdigest()==area['sha256']
            scene=json.loads(raw)
            for bn,target in area['targets'].items():
                row,=[r for r in scene['records'] if r.get('bin')==bn and r['id']==target['uid']]
                q=local(data,scene,target['window'])
                value,blobs=sample(q,row)
                payload.setdefault(bn,{})[layer]=blobs
                totals.setdefault(bn,{})[layer]=value
                print(layer,bn,row['height'],value['percentiles'],value['nInside'],value['nDisplay'],flush=True)
    encoded=json.dumps(payload,separators=(',',':'),sort_keys=True).encode()
    print('Display bytes',len(encoded))
    (out/'cloud.json').write_bytes(encoded)
    (out/'readings.json').write_text(json.dumps(dict(accepted=False,public=False,sha256=sha256(encoded).hexdigest(),targets=totals),
                                              indent=2)+'\n')


if __name__=='__main__':
    measure(*map(Path,sys.argv[1:]))
