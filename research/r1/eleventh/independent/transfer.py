"""R1K independent, private image-patch transfer. No scene fitting."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path

import cv2
import numpy as np
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely import transform
from shapely.ops import nearest_points, unary_union

HERE=Path(__file__).resolve().parent
DESIGN=HERE/'design.json'
SHIFT={'right_up':(3,4),'left_down':(-3,-4),'fraction':(2.4,-1.6),'outside':(24,0)}
cv2.setNumThreads(1)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def gradient(a):
    b=cv2.GaussianBlur(a.astype(np.float32)/255,(0,0),1)
    return np.stack([cv2.Sobel(b,cv2.CV_32F,x,y,ksize=3,scale=.125)
                     for x,y in [(1,0),(0,1)]],axis=2)


def patch(a,center,h):
    x,y=center
    p=a[y-h:y+h+1,x-h:x+h+1]
    assert p.shape[:2]==(2*h+1,2*h+1)
    return p


def rms(m):
    return math.sqrt(float(np.mean(np.sum(m*m,axis=2))))


def level(src,dst,a,b,pitch,support):
    unit=np.mean(pitch)
    h,r=round(support/unit),round(5/unit)
    p=patch(src,a,h)
    area=patch(dst,b,h+r)
    score=cv2.matchTemplate(area,p,cv2.TM_CCORR_NORMED)
    y,x=np.unravel_index(score.argmax(),score.shape)
    dx,dy=int(x-r),int(r-y)
    best=float(score[y,x])
    alt=np.indices(score.shape)
    peak2=float(score[np.hypot((alt[0]-y)*pitch[1],(alt[1]-x)*pitch[0])>=2].max())
    end=b+[dx,-dy]
    q=patch(dst,end,h)
    return end,dict(px=[dx,dy],score=best,margin=best-peak2,
                    rms=min(rms(p),rms(q)),edge=max(abs(dx),abs(dy))==r)


def trial(src,dst,a,b,pitch):
    a,b=np.array(a),np.array(b)
    end,f=level(src,dst,a,b,pitch,10)
    start,r=level(dst,src,end,a+(end-b),pitch,10)
    second,s=level(src,dst,a,b,pitch,6)
    d=float(np.linalg.norm((start-a)*pitch))
    t=float(np.linalg.norm((second-end)*pitch))
    failures=[]
    for axis,result in [('F',f),('R',r),('S',s)]:
        if result['edge']:failures.append(axis+'-boundary')
        if result['score']<(.40 if axis=='S' else .50):failures.append(axis+'-score')
        if axis!='S':
            if result['rms']<.01:failures.append(axis+'-flat')
            if result['margin']<.1:failures.append(axis+'-ambiguous')
    if d>1:failures.append('cycle')
    if t>1:failures.append('support')
    return dict(delta_m=(np.array(f['px'])*pitch).tolist(),forward=f,reverse=r,
                small=s,cycle_m=d,scale_m=t,reject=failures)


class Site:
    def __init__(self,root,slug,curbs):
        src=root/slug/'scene.json'
        data=json.loads(src.read_bytes())
        assert data['slug']==slug and not data['registration_accepted'] and not data['public']
        x,y,t,u=data['box']
        self.xy=np.array([x,u])
        self.slug=slug
        self.receipts={'scene':digest(src)}
        self.rasters={}
        for year in ('1996','2024'):
            image=data['images'][year]
            path=src.parent/(year+'.webp')
            assert digest(path)==image['sha256']
            self.receipts[year]=image['sha256']
            arr=cv2.imread(str(path),cv2.IMREAD_COLOR)
            h,w=arr.shape[:2]
            assert [w,h]==image['size'] and image['source_year']==int(year)
            self.rasters[year]=arr
        assert self.rasters['1996'].shape==self.rasters['2024'].shape
        self.pitch=np.array([(t-x)/w,(u-y)/h])
        street=curbs/(slug+'.geojson')
        manifest=json.loads((HERE.parents[1]/'ninth/streets/outputs.json').read_bytes())
        self.receipts['curbs']=digest(street)
        assert self.receipts['curbs']==manifest[slug]['hashes'][street.name]
        a,b,c,d=data['extent']
        tr=Transformer.from_crs(4326,data['crs'],always_xy=True)
        def project(lon,lat):
            m,n=tr.transform(lon,lat)
            return (np.array(m)-a)*(t-x)/(c-a)+x,(np.array(n)-b)*(u-y)/(d-b)+y
        lines=[transform(shape(row['geometry']),project,interleaved=False)
               for row in json.loads(street.read_bytes())['features'] if row['id'].startswith('5xvt-8cbk-')]
        self.curb=unary_union(lines)
        assert not self.curb.is_empty

    def pixel(self,point):
        return np.rint((np.array(point)-self.xy)*[1,-1]/self.pitch-.5).astype(int)

    def probes(self,center):
        curb=[]
        grid=[]
        for j in range(2,-3,-1):
            for i in range(-2,3):
                pt=Point(center[0]+16*i,center[1]+16*j)
                grid.append(pt)
                q=nearest_points(pt,self.curb)[1]
                if pt.distance(q)<=20 and all(q.distance(v)>=10 for v in curb):
                    curb.append(q)
        for code,points in [('G',grid),('C',curb)]:
            for i,p in enumerate(points,1):
                yield dict(id=code+str(i).zfill(2),xy=[p.x,p.y],pixel=self.pixel([p.x,p.y]).tolist(),
                           curb_m=p.distance(self.curb),
                           quad=('N' if p.y>=center[1] else 'S')+('E' if p.x>=center[0] else 'W'))


def shifted(a,dx,dy):
    m=np.array([[1,0,dx],[0,1,-dy]],dtype=np.float64)
    return cv2.warpAffine(a,m,(a.shape[1],a.shape[0]),flags=cv2.INTER_LINEAR)


def run(site,center):
    pitch=site.pitch
    point_rows=list(site.probes(center))
    a,b=[cv2.cvtColor(site.rasters[year],cv2.COLOR_BGR2GRAY) for year in ('2024','1996')]
    reference,target=gradient(a),gradient(b)
    east=[round(90/pitch[0]),0]
    for row in point_rows:
        p=np.asarray(row['pixel'])
        row['match']=trial(reference,target,p,p,pitch)
        row['controls']={'east':trial(reference,target,p,p+east,pitch)}
    for label,(dx,dy) in SHIFT.items():
        dest=gradient(shifted(a,dx,dy))
        for row in point_rows:
            p=row['pixel']
            result=trial(reference,dest,p,p,pitch)
            result['error_px']=math.dist(result['forward']['px'],(dx,dy))
            row['controls'][label]=result
    def summary(rows):
        samples=[r for r in rows if not r['match']['reject']]
        return dict(total=len(rows),passed=len(samples),quadrants=sorted({r['quad'] for r in samples}),
                    passes=[r['id'] for r in samples])
    control={}
    for key in list(SHIFT)+['east']:
        results=[r['controls'][key] for r in point_rows]
        errors=[r['error_px'] for r in results if 'error_px' in r]
        control[key]=dict(passed=sum(not r['reject'] for r in results),
                          max_error_px=max(errors) if errors else None)
    return dict(hashes=site.receipts,pitch_m=site.pitch.tolist(),grid=summary(point_rows[:25]),
                curb=summary(point_rows[25:]),controls=control,rows=point_rows)


def negative():
    examples={'flat':np.zeros((101,101),np.uint8),
              'periodic':np.uint8((np.indices((101,101))[1]%8>=4)*255)}
    out={}
    for key,a in examples.items():
        g=gradient(a)
        out[key]=trial(g,g,[50,50],[50,50],np.array([.5,.5]))
    return out


def compact(q):
    if isinstance(q,dict):return {k:compact(v) for k,v in q.items()}
    if isinstance(q,list):return [compact(v) for v in q]
    if isinstance(q,float):return round(q,6)
    return q


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('review',type=Path)
    p.add_argument('curbs',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    assert not args.out.resolve().is_relative_to(HERE.parents[3])
    args.out.mkdir(parents=True,exist_ok=True)
    data=json.loads(DESIGN.read_bytes())
    assert digest(DESIGN)=='02ffca4172d72f8df3679189fb2b2429d7b18847162dc6312db71b3f681a12b3'
    report=dict(design=digest(DESIGN),opencv=cv2.__version__,registration_accepted=False,negative=negative(),areas={})
    for slug,center in data['centers_m'].items():
        area=run(Site(args.review,slug,args.curbs),center)
        print(slug,area['grid'],area['curb'],area['controls'],flush=True)
        (args.out/(slug+'.json')).write_text(json.dumps(compact(area.pop('rows')),separators=(',',':'))+'\n')
        area['row_digest']=digest(args.out/(slug+'.json'))
        report['areas'][slug]=area
    (args.out/'summary.json').write_text(json.dumps(compact(report),indent=2)+'\n')
