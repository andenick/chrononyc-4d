from pathlib import Path
import sys,json
from collections import defaultdict
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path.insert(0,str(R/'twentyfifth/pilots'))
from study import Study,sources,plan,ROOT,scalar,sh,np,translate,laspy,BytesIO,read,pin
s=Path(sys.argv[1]);cache=s.parent
assert not s.resolve().is_relative_to(ROOT)
old=R/'twentyninth/pilots'
Q=Path('/workspace/ChronoNYC-R1AC/QA')
assert pin(D/'design.json')=='eb3f592df310acaf7e735591ee0aa3a4fc19566a5a43aa46c8c10cf4671d1b61'
for k,v in read(D/'design.json')['pins'].items():assert pin((ROOT if k.startswith('research') else Q)/k)==v
for row in read(D/'pages.json'):assert pin(s/row['key'])==row['sha256']
src=sources(cache)
for name in ('receipts','earlier'):
    for row in read(R/f'twentyfifth/pilots/{name}.json'):
        path=cache/'r1y-pilots'/row['key']
        if path.exists():
            assert pin(path)==row['sha256'];src[row['key']]=path
results={'accepted':False,'public':False,'packets':{},'sites':{}}
def cloud(a,flight):
    packets=results['packets'].setdefault(flight,{})
    chunks=[];missing=[]
    for key,n in plan(a,src,flight):
        if key not in src:
            missing.append(key)
            continue
        packets[key]=pin(src[key])
        d=laspy.read(BytesIO(src[key].read_bytes()))
        assert len(d.points)==n
        valid=(np.asarray(d.withheld)==0)&(np.asarray(d.z)>=-3)&(np.asarray(d.z)<=115)
        xy=a.map(np.asarray(d.x)[valid],np.asarray(d.y)[valid],6347)
        keep=sh.contains_xy(a.roi,xy[:,0],xy[:,1])
        chunks.append(np.column_stack((xy,np.asarray(d.z)[valid],np.asarray(d.classification)[valid],np.asarray(d.return_number)[valid],np.asarray(d.number_of_returns)[valid]))[keep])
    return np.vstack(chunks).T,missing

a=Study(cache/'r1x/viewer/pack','BX')
g=next(a.p[u] for u,r in a.rows.items() if r.get('bin')=='2010278')
region=sh.geometry.shape(read(old/'polygons.json')['4920'])
a.roi=sh.union_all([g,translate(region,20)]).buffer(13)
def centers(poly):
    return [(i,j) for i in range(-21,27) for j in range(-88,-32) if poly.contains(sh.Point(i+.5,j+.5))]
cells=centers(region)
inside=centers(g.buffer(-1))
assert len(cells)==23 and len(inside)==616
for flight in ['4920','9306']:
    (x,y,z,c,r,m),miss=cloud(a,flight)
    row=results['sites'][flight]=dict(missing=miss,rings={},tests=[],spot={})
    def ring(lo,hi):
        return sh.contains_xy(g.buffer(hi).difference(g.buffer(lo)),x,y)
    root=ring(0,8)
    ref=np.median(z[root&(c==2)])
    row['base']=scalar(ref)
    known={(i,j):(n,h) for i,j,n,h in read(Q/'study/cells.json')[flight]}
    for label,keep in [('all',r==1),('single',(r==1)&(m==1))]:
        groups=defaultdict(list)
        for X,Y,H in zip(x[keep],y[keep],z[keep]):
            groups[(int(np.floor(X)),int(np.floor(Y)))].append(H)
        h={k:np.median(v) for k,v in groups.items()}
        if label=='all':
            for key in [(4,-72),(1,-65),(-5,-65)]:
                rec=(len(groups[key]),scalar(h[key]-ref) if key in h else None)
                assert rec==known.get(key,(0,None))
                row['spot'][str(key)]=rec
            for name,subset in [('root',root),('near',ring(0,4)),('middle',ring(4,8)),('outer',ring(8,12)),('east',root&(x>=g.centroid.x)),('west',root&(x<g.centroid.x)),('north',root&(y>=g.centroid.y)),('south',root&(y<g.centroid.y))]:
                v=z[subset&(c==2)]
                w=z[subset&keep]
                def low(keys,b):
                    return sum(1 for k in keys if len(groups[k])>=2 and h[k]-b<=16.69)
                row['rings'][name]=dict(ground=len(v),median=scalar(np.median(v)),first=len(w),first_median=scalar(np.median(w)),split=scalar(np.mean(m[subset&keep]>1)),low=low(cells,np.median(v)),interior=low(inside,np.median(v)),interior_bad_ref=low(inside,np.median(w)))
        for dx in [0,2,20]:
            for threshold in [1,2,4,8]:
                keys=[(i+dx,j) for i,j in cells if len(groups[(i+dx,j)])>=threshold]
                pool=[p-ref for k in keys for p in groups[k]]
                row['tests'].append(dict(sample=label,dx=dx,threshold=threshold,eligible=len(keys),low=sum(1 for k in keys if h[k]-ref<=16.69),n=len(pool),mean=scalar(np.mean(pool)) if pool else None))
    print(flight,miss,row['spot'],row['rings'])
    print([(p['eligible'],p['low']) for p in row['tests']])
(s/'results.json').write_text(json.dumps(results,indent=2)+'\n')
assert not any(v['missing'] for v in results['sites'].values())
assert [v['tests'][1]['low'] for v in results['sites'].values()]==[23,18]
assert [v['tests'][5]['low'] for v in results['sites'].values()]==[11,19]
assert pin(s.parent/'r1j-pilots/img4-140')=='4aa006cdec8d18ec106a56b68e92aac1da53c21329b98ff01814ba53d79e1c2b'
for frame in ('start','1924','gap','group2'):
    assert pin(Q/f'study/d/{frame}.jpg')==read(Q/'study/d/report.json')['frames'][frame]['sha256']
# Post-design comparison only. Tree census rows cannot train a canopy mask.
trees={}
for key in ('XT95','XT05','XTREE'):
    path=cache/'r1-archives'/key
    receipt=next(row for row in read(R/'third/bx/receipts.json') if row['id']=='prior-'+key)
    assert pin(path)==receipt['sha256']
    data=read(path)
    xy=a.map(*[np.array([float(row[k]) for row in data]) for k in ['longitude','latitude']],4326)
    points=[]
    for (px,py),row in zip(xy,data):
        loc=sh.Point(px,py)
        dist=g.distance(loc)
        if dist<=12:
            points.append(dict(x=scalar(px),y=scalar(py),inside=g.contains(loc),distance=scalar(dist),species=row.get('spc_common'),status=row.get('condition',row.get('status'))))
    trees[key]=dict(pin=pin(path),count=len(data),near=points)
    print(key,len(points),points[:8])
(s/'tree_check.json').write_text(json.dumps(trees,indent=2)+'\n')
