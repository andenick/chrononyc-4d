"""Private ground-section experiment from verified R1I, R1P and R1Q NOAA nodes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import math
import numpy as np
from shapely import Point, LineString, Polygon, contains_xy, union_all
from pyproj import Transformer

BASE=Path(__file__).resolve().parents[1]/'research/r1'
E=BASE/'eighteenth'
Q=BASE/'seventeenth'
SITES=('charlotte_st','eastern_pkwy','union_square','astoria_33_31')


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def packet_sources(scratch):
    sources={}
    for catalog in (BASE/'ninth/height/receipts.json',BASE/'sixteenth/atlas/receipts.json',Q/'pilots/receipts.json'):
        for record in read(catalog):
            key=record['key']
            if not key.startswith('L9306_'):
                continue
            directory='r1i-height' if catalog.parent.name=='height' else record['cache']
            path=scratch/directory/key
            expected=record.get('local_sha256',record['sha256'])
            if digest(path)!=expected or ('/geoid18/9306/' not in record['url']):
                raise ValueError('Source mismatch '+key)
            if key in sources and sources[key][1]!=expected:
                raise ValueError('Conflicting packet '+key)
            sources[key]=(path,expected)
    return sources


def extract(scratch,pack,out):
    import laspy
    sources=packet_sources(scratch)
    cloud=[]
    for path,pin in sources.values():
        las=laspy.read(path)
        x,y,z=map(np.asarray,(las.x,las.y,las.z))
        include=np.zeros(len(x),dtype=bool)
        for u,v in [(593320,4521210),(587200,4502950),(585350,4509860),(590990,4513075)]:
            include|=(np.abs(x-u)<240)&(np.abs(y-v)<240)
        keep=include&(las.withheld==0)&(z>=-3)&(z<=120)
        if keep.any():
            cloud.append(np.column_stack([v[keep] for v in (x,y,z,las.classification,las.return_number)]))
    p=np.concatenate(cloud)
    metadata={'packets':{key:pin for key,(path,pin) in sources.items()},'areas':{}}
    for slug in SITES:
        src=pack/'review'/slug/'scene.json'
        sc=read(src)
        x,y,x2,y2=sc['box']
        u,v,u2,v2=sc['extent']
        inv=Transformer.from_crs(6347,4326,always_xy=True).transform
        project=Transformer.from_crs(4326,sc['crs'],always_xy=True).transform
        a,b=project(*inv(p[:,0],p[:,1]))
        local=p.copy()
        local[:,0]=x+(a-u)*(x2-x)/(u2-u)
        local[:,1]=y+(b-v)*(y2-y)/(v2-v)
        rows=local[(local[:,0]>-130)&(local[:,0]<160)&(local[:,1]>-250)&(local[:,1]<170)]
        ids={r['bin'] for r in stations() if r['area']==slug}
        shapes=[footprint(r).buffer(7) for r in sc['records'] if r.get('bin') in ids and r.get('parts')]
        for pose in stations():
            if pose['area']==slug:
                shapes.append(LineString([pose['eye'][:2],pose['target'][:2]]).buffer(4))
        roi=union_all(shapes)
        sample=rows[contains_xy(roi,rows[:,0],rows[:,1])]
        assert len(sample)>0
        path=out/(slug+'.npy')
        np.save(path,sample,allow_pickle=False)
        metadata['areas'][slug]={'scene':digest(src),'cloud':digest(path),'count':len(sample)}
    (out/'inputs.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')


def stations():
    return read(Q/'pilots/poses.json')+[read(E/'pilots/pose.json')]+read(Q/'atlas/poses.json')


def footprint(record):
    return union_all([Polygon(poly[0],poly[1:]) for poly in record['parts']])


def statistics(z,min_n=4):
    if not len(z):
        return dict(n=0,valid=False)
    a,b,c=map(float,np.quantile(z,[.1,.5,.9]))
    return dict(n=len(z),lo=round(a,3),mid=round(b,3),hi=round(c,3),
                valid=bool(len(z)>=min_n and c-a<=.3+1e-9))


def profile(p,pose,polygon,anchor):
    xy=np.array(pose['eye'][:2])
    target=np.array(pose['target'][:2])
    delta=target-xy
    length=float(np.linalg.norm(delta))
    f=delta/length
    assert length>4 and not polygon.covers(Point(xy))
    wall=LineString([xy,target+f*90]).intersection(polygon)
    assert not wall.is_empty
    face=Point(xy).distance(wall)
    d=p[:,:2]-xy
    u=d@f
    across=d@np.array([-f[1],f[0]])
    ground=p[:,3]==2
    eye=ground&(np.linalg.norm(d,axis=1)<=1.5)
    obs=statistics(p[eye,2],6)
    obs['quadrants']=int(len(np.unique((d[eye,0]>=0)*2+(d[eye,1]>=0))))
    obs['valid']=obs['valid'] and obs['quadrants']>=3
    height=round(obs['mid']+1.65-anchor,3) if obs['valid'] else None
    window=(abs(across)<=1.0)
    fore=(p[:,3]==1)&(p[:,4]==1)
    stripes=[]
    for i in range(0,math.floor(length)-3,2):
        strip=window&(u>=i)&(u<i+2)
        grade=statistics(p[strip&ground,2])
        first=p[strip&fore,2]
        normal=np.array([-f[1],f[0]])
        square=Polygon([xy+f*(i+t)+normal*w for t,w in [(0,-1),(0,1),(2,1),(2,-1)]])
        stripe={'s':i+1,**grade,'before':bool(i+2<=face and square.disjoint(polygon)),'first':len(first)}
        if len(first):
            stripe['top']=round(float(np.max(first)),3)
        stripes.append(stripe)
    near=[s for s in stripes if s['before']][-4:]
    admitted=[s['mid'] for s in near if s['valid']]
    terminal=round(float(np.median(admitted)),3) if len(admitted)>=2 else None
    return dict(bin=pose['bin'],eye=obs,relative=height,base=anchor,face=round(face,3),
                length=round(length,3),end=terminal,sections=stripes)


def run(pack,source):
    inputs=read(source/'inputs.json')
    result={}
    for slug in SITES:
        scene=pack/'review'/slug/'scene.json'
        sourcefile=source/(slug+'.npy')
        meta=inputs['areas'][slug]
        if digest(scene)!=meta['scene'] or digest(sourcefile)!=meta['cloud']:
            raise ValueError('Unverified data '+slug)
        sc=read(scene)
        p=np.load(sourcefile,allow_pickle=False)
        assert p.shape==(meta['count'],5) and np.isfinite(p).all()
        for pose in stations():
            if pose['area']!=slug:
                continue
            row,=[r for r in sc['records'] if r.get('bin')==pose['bin']]
            polygon=footprint(row)
            valid=(p[:,3]==2)&contains_xy(polygon.buffer(6).difference(polygon),p[:,0],p[:,1])
            assert valid.sum()>=30
            local=round(float(np.median(p[valid,2])),3)
            anchor=sc['surveyRoof']['ground'] if 'surveyRoof' in sc else local
            key=pose['key']
            rec=profile(p,pose,polygon,anchor)
            rec.update(ringCount=int(valid.sum()),ring=local)
            result[key]=rec
            print(key,rec['eye'],rec['relative'],anchor,local,rec['end'])
    assert len(result)==9
    return result


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('pack',type=Path)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--extract',type=Path)
    args=cli.parse_args()
    if args.extract:
        if args.source.resolve().is_relative_to(BASE.parents[1]):
            cli.error('Private data must remain outside the checkout')
        args.source.mkdir()
        extract(args.extract,args.pack,args.source)
    report=run(args.pack,args.source)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
