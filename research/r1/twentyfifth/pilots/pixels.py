"""Inspect held and current desktop strokes against independent R1X coordinates."""
from study import HERE,read,pin,BOOK,current,PINS,geom,scalar
from pathlib import Path
import sys,csv,math
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
assert pin(HERE/'pixel-design.json')=='1d36136a612750ab899278d915b12596f5e0c9c33ea642518cec6d87d5613e15'

def sample(geom,cx,cy,w,h):
    pts=[]
    for part in [geom] if geom.geom_type=='Polygon' else geom.geoms:
        for ring in [part.exterior,*part.interiors]:
            coords=(np.asarray(ring.coords)-[cx,cy])*[h/w,-h/w]+h/2
            for a,b in zip(coords,coords[1:]):
                pts.append(np.linspace(a,b,max(1,math.ceil(2*np.linalg.norm(b-a))),endpoint=False))
    return np.vstack(pts)

def valid(pts,h):
    x,y=pts.T
    return (x>=8)&(y>=8)&(x<h-8)&(y<h-8)&((x>=72)|(y>=43))

def metric(projected,raw,clean,mode,dx,dy):
    r,g,b=raw.transpose(2,0,1)
    mask=(r>150)&(g>110)&(r-b>58)&(g-b>34) if mode=='held' else (g>135)&(b>115)&(g-r>56)&(b-r>38)
    changed=np.max(abs(raw-clean),axis=2)>20
    y,x=np.nonzero(mask&changed)
    ink=np.column_stack((x+.5-dx,y+.5-dy))
    h=len(raw)
    ink=ink[valid(ink,h)]
    visible=valid(projected,h)
    x,y=projected.T
    inside=(x>=0)&(x<h)&(y>=0)&(y<h)
    shifted=projected+[20,0]
    control=visible&valid(shifted,h)
    def score(points):
        if not len(points) or not len(ink):return None
        dist=cKDTree(ink).query(points)[0]
        return scalar(np.percentile(dist,95))
    return [len(projected),int((~inside).sum()),int((inside&~visible).sum()),len(ink),score(projected[visible]),int(control.sum()),score(projected[control]),score(shifted[control])]

def clean_fit(raw,images,box,cx,cy,w,h,dx,dy):
    # Fixed 4-pixel sample lattice with out-of-image, caption and edge rejection.
    xs=np.arange(8,h-8,4)+.5-dx
    ys=np.arange(8,h-8,4)+.5-dy
    x,y=np.meshgrid(xs,ys)
    W,S,E,N=box
    u=((x/h-.5)*w+cx-W)/(E-W)
    v=((y/h-.5)*w-cy+N)/(N-S)
    keep=(u>=0)&(u<1)&(v>=0)&(v<1)&((x>=72)|(y>=43))
    data=raw[8:h-8:4,8:h-8:4][keep]
    return [scalar(np.mean(abs(data-im[(v[keep]*len(im)).astype(int),(u[keep]*im.shape[1]).astype(int)]))) for im in images]

def run(pack,cap,output):
    report=read(cap/'report.json')
    index=read(HERE.parent/'design.json')['freeze']
    assert not report['errors'] and len(report['items'])==sum(index.values())==44
    result=[]
    for area,count in index.items():
        base=pack/'review'/area/'scene.json'
        assert pin(base)==PINS['pack/review/'+area+'/scene.json']
        a=read(base)
        shapes={r['id']:geom(r) for r in a['records'] if r.get('parts')}
        ids=[u for u,r in BOOK.items() if r['route']=='primary' and r['area']==area and not r['review']]
        assert len(ids)==count
        years=[1924,1951,1996,2024]
        imgs=[]
        for year in years:
            source=a['images'][str(year)]
            assert pin(pack/source['path'])==source['sha256']
            imgs.append(np.array(Image.open(pack/source['path']).convert('RGB')))
        for uid in ids:
            g=shapes[uid]
            x,y,X,Y=g.bounds
            cx,cy=(x+X)/2,(y+Y)/2
            width=max(60,1.5*max(X-x,Y-y))
            candidates=sorted((-round(g.intersection(p).area,6),k) for k,p in shapes.items() if current(k) and g.intersects(p) and g.intersection(p).area>.01)
            expected={'clean':None,'held':uid}
            if candidates:expected['current']=candidates[0][1]
            if report['stage']=='z' and len(candidates)>1 and -candidates[1][0]>=g.area*.1:
                expected['alternate']=candidates[1][1]
            files=report['items'][uid]['files']
            assert set(files)==set(expected)
            clean=[]
            for mode,target in expected.items():
                f=files[mode]
                assert pin(cap/f['file'])==report['frames'][f['file']]
                shot=Image.open(cap/f['file']).convert('RGB')
                assert len(f['panels'])==4
                for i,panel in enumerate(f['panels']):
                    frame=panel['frame']
                    assert frame['trace']==target and frame['id']==uid and frame['year']==years[i]
                    assert np.allclose([frame['cx'],frame['cy'],frame['width']],[cx,cy,width],rtol=0,atol=1e-5)
                    left,top=panel['left'],panel['top']
                    l,t=round(left),round(top)
                    h=int(panel['height'])
                    assert h==panel['height']==panel['width'] and l>=0 and t>=0 and l+h<=shot.width and t+h<=shot.height
                    raw=np.asarray(shot.crop((l,t,l+h,t+h)),dtype=np.int16)
                    if mode=='clean':
                        errors=clean_fit(raw,imgs,a['box'],cx,cy,width,h,left-l,top-t)
                        clean.append((raw,errors[i],min(v for j,v in enumerate(errors) if j!=i)))
                    else:
                        background,mae,alternative=clean[i]
                        stats=metric(sample(shapes[target],cx,cy,width,h),raw,background,mode,left-l,top-t)
                        result.append([area,uid,mode,target,years[i],mae,alternative,*stats])
    with output.open('w') as file:
        writer=csv.writer(file,lineterminator='\n')
        writer.writerow('area uid mode trace year clean_mae other_min samples clipped border_caption ink p95 common p95_common p95_east'.split())
        writer.writerows(result)
    misses=[r for r in result if not r[10] or r[11]>3 or r[12]==0 or r[13]>3 or r[14]<=3 or r[5]>=r[6]]
    print(report['index'],len(result),'tested',len(misses),'fail',misses[:3])
    print('max MAE',max(r[5] for r in result),'min margin',min(r[6]-r[5] for r in result))
    good=[r for r in result if r[10] and r[12]]
    print(len(good),max(r[11] for r in good),min(r[14] for r in good))
    if misses:raise SystemExit(1)
if __name__=='__main__':run(*(Path(a) for a in sys.argv[1:]))
