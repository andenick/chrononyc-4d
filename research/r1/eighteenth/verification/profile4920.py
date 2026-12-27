"""Generate R1R grade controls from prior local NOAA EPT nodes. No download or interpolation."""
from collections import defaultdict,Counter
from hashlib import sha256
from pathlib import Path
import json,sys
import numpy as np
from pyproj import Transformer
from shapely import transform,union_all
from shapely.geometry import Point,shape,box

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
read=lambda p:json.loads(p.read_bytes())
pin=lambda p:sha256(p.read_bytes()).hexdigest()
fmt=lambda x:round(float(x),5)
DESIGN=read(HERE/'design.json')
POSES=read(ROOT/'seventeenth/pilots/poses.json')+read(ROOT/'seventeenth/atlas/poses.json')+[read(HERE.parent/'pilots/pose.json')]
assert DESIGN['stations']+[read(HERE/'extension.json')['station']]==[q['key'] for q in POSES]
SLUGS=list(dict.fromkeys(q['area'] for q in POSES))
CACHES=['r1i-height','r1q-pilots','r1h-atlas','r1p-atlas','r1l-atlas','r1n-atlas','r1j-atlas']


def matches(flight,url):
    return flight in ('4920','9306') and url.startswith('https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/'+flight+'/')


def stats(z,minimum=4):
    if not len(z):return dict(n=0,median=None,ok=False)
    a,b,c=np.percentile(z,[10,50,90])
    return dict(n=len(z),p10=fmt(a),median=fmt(b),p90=fmt(c),span=fmt(c-a),ok=bool(len(z)>=minimum and c-a<=.300000001))


def circle(pts,origin,radius):
    delta=pts[:,:2]-origin
    inside=np.linalg.norm(delta,axis=1)<=radius
    x,y=delta[inside].T
    sectors=np.floor((np.arctan2(y,x)%(2*np.pi))/(np.pi/2)).astype(int)
    out=stats(pts[inside,2],6)
    out['q']=len(np.unique(sectors[(x!=0)|(y!=0)]))
    out['ok'] &= out['q']>=3
    return out


def planar(point,layers):
    if not layers:return None
    p=Point(point)
    tags=[name for name,g in layers.items() if name!='curb' and g.covers(p)]
    return dict(tags=tags,curb_m=fmt(layers['curb'].distance(p)))


def profile(p,pts,layers=None):
    eye=np.array(p['eye'][:2])
    axis=np.array(p['target'][:2])-eye
    length=np.linalg.norm(axis)
    axis=axis/length
    left=np.array([-axis[1],axis[0]])
    u,v=(pts[:,:2]-eye)@axis,(pts[:,:2]-eye)@left
    obs=circle(pts,eye,1.5)
    offsets={k:circle(pts,eye+shift,1.5) for k,shift in zip('ENWS',([1,0],[0,1],[-1,0],[0,-1]))}
    z=[t['median'] for t in [obs,*offsets.values()] if t['ok']]
    stations=[]
    stop=length-2.
    for start in range(0,int(stop)-1,2):
        mask=(u>=start)&(u<start+2)
        band=lambda valid:stats(pts[mask&valid,2])
        station=eye+axis*(start+1)
        stations.append(dict(m=start+1,center=band(np.abs(v)<=1),left=band((v>1)&(v<=3)),
                             right=band((v< -1)&(v>=-3)),plan=planar(station,layers)))
    terminal=[s['center']['median'] for s in stations if s['m']>=stop-8 and s['center']['ok']]
    ref=fmt(np.median(terminal)) if len(terminal)>=2 else None
    spread=fmt(max(z)-min(z)) if len(z)>=2 else None
    return dict(reach=fmt(length),plan=planar(eye,layers),eye=obs,
                small=circle(pts,eye,.75),large=circle(pts,eye,3),offsets=offsets,spread=spread,
                shift_flag=None if spread is None else spread>.2,stations=stations,
                remainder=stats(pts[(u>=len(stations)*2)&(u<stop)&(np.abs(v)<=1),2]),
                reference=ref,terminal_count=len(terminal),
                rise=fmt(ref-obs['median']) if ref is not None and obs['ok'] else None)


def frame(cache,slug):
    sc=cache/'r1p/c/pack/review'/slug/'scene.json'
    assert pin(sc)==read(ROOT/'seventeenth/verification/design.json')['pins'][slug]
    scene=read(sc)
    a,b,c,d=scene['extent']
    x,y,w,h=scene['box']
    origin=np.array([a,b])
    scale=np.array([(w-x)/(c-a),(h-y)/(d-b)])
    geo=Transformer.from_crs(4326,scene['crs'],always_xy=True)
    native=Transformer.from_crs(6347,4326,always_xy=True)
    def from_geo(points):
        return (np.array(geo.transform(*points.T)).T-origin)*scale+[x,y]
    def from_native(points):
        return from_geo(np.array(native.transform(*points.T)).T)
    def to_native(points):
        c=np.array(geo.transform(*((points-[x,y])/scale+origin).T,direction='INVERSE'))
        return np.array(native.transform(*c,direction='INVERSE')).T
    return from_geo,from_native,to_native


def plans(cache,slug,from_geo,receipt):
    layers=defaultdict(list)
    for suffix in ('','-plazas'):
        path=cache/'r1i-streets'/(slug+suffix+'.geojson')
        if not suffix:assert pin(path)==read(ROOT/'ninth/streets/outputs.json')[slug]['hashes'][path.name]
        receipt[path.name]=pin(path)
        for f in read(path)['features']:
            layers[f['properties']['kind']].append(transform(shape(f['geometry']),from_geo))
    if slug in SLUGS[:2]:
        keys=('BXroad','BXwalk','BXcurb') if slug==SLUGS[0] else ('BKroadm2','BKwalk2','BKcurb2')
        log={f['key']:f for f in read(ROOT/'seventeenth/pilots/receipts.json')}
        for kind,key in zip(('roadbed','sidewalk','curb'),keys):
            path=cache/log[key]['cache']/key
            assert pin(path)==log[key]['sha256']
            receipt[key]=pin(path)
            layers[kind].extend(transform(shape(r['the_geom']),from_geo) for r in read(path))
    return {k:union_all(v) for k,v in layers.items()}


def local_file(cache,key,flight):
    for folder in CACHES:
        path=cache/folder/key
        if path.exists():
            meta=read(path.with_name(key+'.json'))
            assert meta['key']==key and matches(flight,meta['url']) and meta['sha256']==pin(path)
            return path,dict(folder=folder,sha256=meta['sha256'],url=meta['url'])
    return None,None


def packets(cache,flight,bounds):
    import laspy
    log={}
    def fetch(k):
        path,src=local_file(cache,k,flight)
        if path:log[k]=src
        return path
    ept=read(fetch('EPT'+flight))
    assert ept['srs']['horizontal']=='6347' and ept['srs']['vertical']=='5703'
    lo,hi=np.array(ept['bounds']).reshape((2,3))
    data=[]
    missing={}
    visited=set()
    def scan(node=''):
        path=fetch('H'+flight+('_'+node if node else ''))
        if not path:raise ValueError('Missing EPT hierarchy '+node)
        for key,count in read(path).items():
            level,x,y,z=map(int,key.split('-'))
            low=lo+(hi-lo)*[x,y,z]/(2**level)
            high=low+(hi-lo)/(2**level)
            if high[2]<-10 or low[2]>120:continue
            tile=box(*low[:2],*high[:2])
            sites=[k for k,b in bounds.items() if tile.intersects(b)]
            if not sites:continue
            if count<0:
                scan(key)
                continue
            if not count:continue
            assert key not in visited
            visited.add(key)
            laz=fetch('L'+flight+'_'+key)
            if not laz:
                missing[key]=sites
                continue
            packet=laspy.read(laz)
            assert len(packet.points)==count
            keep=(np.asarray(packet.classification)==2)&(np.asarray(packet.withheld)==0)
            raw=np.column_stack([np.asarray(channel)[keep] for channel in [packet.x,packet.y,packet.z]])
            assert np.isfinite(raw).all()
            mask=np.zeros(len(raw),bool)
            for site in sites:
                x,y,r,t=bounds[site].bounds
                mask|=(raw[:,0]>=x)&(raw[:,0]<=r)&(raw[:,1]>=y)&(raw[:,1]<=t)
            data.append(raw[mask])
    scan()
    return np.concatenate(data),log,missing


def generate(cache,flight,out):
    bounds={}
    for p in POSES:
        xy=np.array([p['eye'][:2],p['target'][:2]])
        ground=frame(cache,p['area'])[2](xy)
        bounds[p['key']]=box(*(ground.min(axis=0)-5),*(ground.max(axis=0)+5))
    xyz,receipts,missing=packets(cache,flight,bounds)
    print(flight,len(receipts),len(xyz),'missing',missing)
    result=dict(approved=False,public=False,design=pin(HERE/'design.json'),extension=pin(HERE/'extension.json'),
                flight=flight,sources=receipts,missing=missing,plan_sources={},locations={})
    for slug in SLUGS:
        fg,fl,_=frame(cache,slug)
        layers=plans(cache,slug,fg,result['plan_sources'])
        local=np.column_stack([fl(xyz[:,:2]),xyz[:,2]])
        for p in POSES:
            if p['area']!=slug:continue
            study=profile(p,local,layers)
            study['pose']=p
            result['locations'][p['key']]=study
            a=study['eye']
            print(p['key'],a,study['plan'],study['spread'],study['rise'],sum(s['center']['ok'] for s in study['stations']),len(study['stations']))
    out.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    generate(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
