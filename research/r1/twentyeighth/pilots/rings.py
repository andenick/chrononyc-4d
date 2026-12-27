"""Aggregate only. No packet writes or fitted geometry."""
from maps import *
sys.path.insert(0,str(R/'twentyfifth/pilots'))
from study import Study,sources,plan,ROOT,scalar,sh,np,translate,laspy,BytesIO
from shapely.geometry import shape
from r1_aerial import RES
s=Path(sys.argv[1]);cache=s.parent
assert not s.resolve().is_relative_to(ROOT)
assert pin(R/'twentyseventh/pilots/results.json')==design['checks']
assert pin(R/'twentyseventh/replan.json')==design['parent']
for kind in ('pack','full'):assert pin(cache/'r1aa/c'/kind/'index.html')==design[kind]
src=sources(cache)
for name in ('receipts','earlier'):
    for row in read(R/f'twentyfifth/pilots/{name}.json'):
        path=cache/'r1y-pilots'/row['key']
        if path.exists():
            assert pin(path)==row['sha256'];src[row['key']]=path
out=dict(accepted=False)
interval=read(R/'tenth/pilots/results.json')['station']
from pyproj import Transformer
a0=Study(cache/'r1x/viewer/pack','BX')
v0,v1=np.array(interval['axis_xy']);v=(v1-v0)/np.linalg.norm(v1-v0)
for uid,fp in a0.p.items():
    if '1565_' not in uid:continue
    xy=(np.array(fp.convex_hull.exterior.coords)-a0.origin)/a0.ratio+a0.web
    station=(np.stack(Transformer.from_crs(3857,6347,always_xy=True).transform(*xy.T),axis=1)-v0)@v/.3048
    out.setdefault('proxy_along_ft',{})[uid]=list(map(scalar,[station.min(),station.max()]))
    interval[uid]=dict(along_ft=out['proxy_along_ft'][uid])
print(out['proxy_along_ft'])
capture=cache/'r1aa/c/capture'
out['references']={}
for key,digest in read(capture/'report.json')['frames'].items():
    if key.startswith(('charlotte_st','eastern_pkwy')) and key.endswith('-held.jpg'):
        assert pin(capture/key)==digest;out['references'][key]=digest
for r in read(R/'twentyfirst/pilots/receipts.json'):
    if r['key'] in ('bxc-n111.jpg','bxc-n112.jpg','bxc-n141.jpg','bxc-n147.jpg','bka-n10.jpg'):
        assert pin(cache/'r1u-archives'/r['key'])==r['sha256'];out['references'][r['key']]=r['sha256']
for ref in ['r1j-pilots/img4-140']+['r1aa/c/reserve/BK2026-1996'+suffix+'.jpg' for suffix in ('','-image','-return')]:
    out['references'][ref]=pin(cache/ref)
out['front']={}
for shift in (-20,0,20):
    q=out['front'][shift]={}
    for key,r in interval.items():
        if type(r)!=dict:continue
        a,b=r['along_ft']
        q[key]={46-i:scalar(max(0,min(b,x+l+shift)-max(a,x+shift))) for i,(x,l) in enumerate([(37.5*j,37.5) for j in range(8)]+[(300+40*j,40) for j in range(5)]) if min(b,x+l+shift)>max(a,x+shift)}
for area in ('BX','BK'):
    a=Study(cache/'r1x/viewer/pack',area)
    shapes={}
    if area=='BK':
        origin=read(R/'twentysixth/pilots/epochs.json')['sites']['BK02']['origin']
        for k,pt in [('west',[53,173]),('east',[236,145]),('failed',[241,128])]:
            shapes[k]=sh.Point(((np.asarray(pt)+origin-2**25)*[RES,-RES]-a.web)*a.ratio+a.origin)
    else:
        footprints=read(ROOT/'data/processed/tier_green_pd_cc/charlotte_st_buildings.geojson')['features']
        for row in footprints:
            k=row['properties']['bin']
            if k in ('2117970','2010273'):
                shapes[k]=sh.transform(shape(row['geometry']),lambda v:a.map(v[:,0],v[:,1],4326))
    roi=sh.union_all(list(shapes.values())).buffer(15)
    roi=sh.union_all([roi,translate(roi,20)])
    o=out[area]={}
    for flight in ('4920','9306'):
        a.roi=roi
        h=o[flight]={'packets':{}}
        chunks=[]
        for key,n in plan(a,src,flight):
            if key not in src:
                h['packets'][key]=None
                continue
            h['packets'][key]=pin(src[key])
            d=laspy.read(BytesIO(src[key].read_bytes()))
            assert len(d.points)==n
            valid=(np.asarray(d.withheld)==0)&(np.asarray(d.z)>=-3)&(np.asarray(d.z)<=115)
            xy=a.map(np.asarray(d.x)[valid],np.asarray(d.y)[valid],6347)
            keep=sh.contains_xy(a.roi,xy[:,0],xy[:,1])
            chunks.append(np.column_stack((xy,np.asarray(d.z)[valid],np.asarray(d.classification)[valid],np.asarray(d.return_number)[valid]))[keep])
        x,y,z,c,r=np.vstack(chunks).T
        for k,g in shapes.items():
            for shift in (0,20):
                f=translate(g,shift)
                a.roi=f.buffer(14)
                t=h[k+str(shift)]={'missing':[u for u,n in plan(a,src,flight) if u not in src]}
                if area=='BK':
                    dist=np.hypot(x-f.x,y-f.y)
                    ring=(dist>=6)&(dist<14)
                    bands={str(i):(dist>=i)&(dist<i+2) for i in [0,2,4]}
                else:
                    ring=sh.contains_xy(f.buffer(8).difference(f),x,y)
                    bands={'inside':sh.contains_xy(f.buffer(-1),x,y)}
                ground=z[ring&(c==2)]
                t['ground']=len(ground)
                for label,m in bands.items():
                    heights=z[m&(r==1)]
                    w=t[label]={'n':len(heights)}
                    if min(len(heights),len(ground))>=20:
                        rel=heights-np.median(ground)
                        w.update(q=list(map(scalar,np.percentile(rel,[10,50,90]))),over4=scalar(np.mean(rel>4)))
                print(area,flight,k,shift,len(t['missing']),[u.get('q') for u in t.values() if isinstance(u,dict)])
print(out['front'])
(s/'results.json').write_text(json.dumps(out,indent=2)+'\n')
