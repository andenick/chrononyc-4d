"""R1AC. Cross-flight test of a continuous roof, no edits to assets."""
from pathlib import Path
import sys,csv,json
from collections import defaultdict
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path.insert(0,str(R/'twentyfifth/pilots'))
from study import Study,sources,plan,ROOT,scalar,sh,np,translate,laspy,BytesIO,read,pin
from r1_aerial import RES
from r1_pilots_bounds import arrays
s=Path(sys.argv[1]);cache=s.parent
assert not s.resolve().is_relative_to(ROOT)
assert pin(D/'design.json')=='84be50f7c88e80b16f7b0718ad06783e327c47d42b5cb5cd17d197d28cb89109'
frozen=read(D/'design.json')['frozen']
B=cache/'r1ab/b'
model=B/'full/tilesets/pilot_zone_a_charlotte_st/meshes/bldg_bx_b2966_2010278.glb'
assert pin(B/'full/index.html')==frozen['index'] and pin(model)==frozen['glb']
assert pin(B/'pack/review/charlotte_st/scene.json')==frozen['scene'].replace('fefcf5','fefefcf5') # correct omitted ef in predeclared scene digest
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

def stats(z,multi):
    if not len(z):return dict(n=0)
    return dict(n=len(z),q=list(map(scalar,np.percentile(z,[10,50,90]))),multi=scalar((multi>1).mean()),mid=scalar(((z>=4)&(z<=7)).mean()),high=scalar((z>9).mean()))
a=Study(cache/'r1x/viewer/pack','BX')
fg={r['bin']:a.p[u] for u,r in a.rows.items() if r.get('bin') in ['2010278','2010279','2010282','2009865']}
focus=fg['2010278']
rect=sh.box(-21,-88,27,-32)
guard=sh.union_all([*fg.values(),translate(focus,20),rect]).buffer(9)
lattice={}
allpts={}
ui={}
for flight in ['4920','9306']:
    a.roi=guard
    (x,y,z,c,r,m),_=cloud(a,flight)
    output=results['sites'][flight]={}
    a.roi=rect
    output['rect_missing']=[k for k,n in plan(a,src,flight) if k not in src]
    for b,g in fg.items():
        a.roi=g.buffer(8)
        lost=[k for k,n in plan(a,src,flight) if k not in src]
        ground=z[sh.contains_xy(a.roi.difference(g),x,y)&(c==2)]
        base=np.median(ground)
        above=z-base
        inside=sh.contains_xy(g.buffer(-1),x,y)&(r==1)
        output[b]=dict(ground_n=len(ground),ground=scalar(base),missing=lost,inner=stats(above[inside],m[inside]))
        print(flight,b,len(lost),output[b]['inner'])
        if b=='2010278':
            assert len(ground)>50
            pts=np.column_stack((x,y,above,m))[r==1]
            allpts[flight]=pts.T
            groups=defaultdict(list)
            for X,Y,H,M in pts:groups[(int(np.floor(X)),int(np.floor(Y)))].append(H)
            lattice[flight]={k:(len(v),float(np.median(v))) for k,v in groups.items()}
            ui[flight]=[[x,y,n,scalar(h)] for (x,y),(n,h) in sorted(lattice[flight].items()) if -21<=x<27 and -88<=y< -32]
            print(flight,'ref',base,len(ui[flight]),output['rect_missing'])
(s/'cells.json').write_text(json.dumps(ui,separators=(',',':'))+'\n')
def classify(flight,sign):
    cells=[]
    inside=focus.buffer(-1)
    for (x,y),(n,h) in lattice[flight].items():
        if n>=2 and sign*(h-20.69)>=4 and inside.contains(sh.Point(x+.5,y+.5)):
            cells.append(sh.box(x,y,x+1,y+1))
    return sorted(sh.get_parts(sh.union_all(cells)),key=lambda p:-p.area)
low=classify('4920',-1)
assert low[0].area>=4
region=low[0].simplify(0)
results['region']=sh.geometry.mapping(region)
for f in lattice:
    for sign in [-1,1]:
        ps=classify(f,sign)
        results['sites'][f]['low' if sign==-1 else 'high']=[p.area for p in ps]
        print(f,sign,[p.area for p in ps],ps[0].simplify(0) if ps else None)
    for y in range(-39,-81,-1):
        def sym(k):
            n,h=lattice[f].get(k,(0,0))
            return ' ' if not n else '.' if n<2 else 'X' if h>=18 else '+' if h>=12 else '*' if h>=5 else '_'
        print(y,''.join(sym((x,y)) for x in range(-14,22)))
    x,y,z,m=allpts[f]
    v=sh.contains_xy(region,x,y)
    print(f,stats(z[v],m[v]),flush=True)
profiles={f:classify(f,-1)[0].simplify(0) for f in lattice}
common=profiles['4920'].intersection(profiles['9306'])
(s/'polygons.json').write_text(json.dumps({f:sh.geometry.mapping(v) for f,v in profiles.items()})+'\n')
results['shared_m2']=common.area
results['cells_sha256']=pin(s/'cells.json')
results['polygons_sha256']=pin(s/'polygons.json')
tri=[]
slabs=[]
for xyz,indices,colors in arrays(model.read_bytes()):
    for pts in xyz[indices]:
        # Wall lines of triangle faces spanning at least 10 m. Descriptive GLB check only.
        if np.ptp(pts[:,1])>=10:
            edge=sh.MultiPoint(pts[:,[0,2]]*[1,-1]).convex_hull
            if edge.geom_type=='LineString':slabs.append(edge)
        if np.all(pts[:,1]>=20.68) and np.ptp(pts[:,1])<.001:
            p=sh.Polygon(pts[:,[0,2]]*[1,-1])
            if p.area>0:tri.append(p)
roof=sh.union_all(tri)
walls=sh.union_all(slabs)
results['long_wall_faces']=dict(segments=len(slabs),length=scalar(walls.length),
    touching={k:scalar(g.intersection(walls).length) for k,g in profiles.items()})
print('walls',results['long_wall_faces'])
results['coverage']={k:{'area':scalar(g.area),'under_model':scalar(roof.intersection(g).area)} for k,g in {**profiles,'common':common,'footprint':focus,'model':roof}.items()}
print('coverage',results['coverage'])
with (s/'profile.csv').open('w') as file:
    field=csv.writer(file,lineterminator='\n')
    field.writerow(['x','y','scene_roof','n_4920','first_m_4920','n_9306','first_m_9306','low_4920','low_9306'])
    for i in range(-21,27):
        for j in range(-88,-32):
            t=sh.Point(i+.5,j+.5)
            def pair(f):
                n,h=lattice[f].get((i,j),(0,None))
                return [n,scalar(h) if n else '']
            field.writerow([i,j,int(roof.covers(t)),*pair('4920'),*pair('9306'),*[int(g.covers(t)) for g in profiles.values()]])
for f in lattice:
    x,y,z,m=allpts[f]
    t=results['sites'][f]['challenge']={}
    for label,g in [('held',region),('posthoc_shared',common),('posthoc_new',profiles['9306']),('outside',focus.buffer(-1).difference(profiles['9306'].buffer(1)))] + [(f'offset_{dx}_{dy}',translate(region,dx,dy)) for dx,dy in [(-2,0),(2,0),(0,2),(0,-2),(20,0)]]:
        mask=sh.contains_xy(g,x,y)
        cells=[(n,h) for (i,j),(n,h) in lattice[f].items() if n>=2 and g.contains(sh.Point(i+.5,j+.5))]
        t[label]=stats(z[mask],m[mask])|dict(valid=len(cells),low=sum(h<=16.69 for n,h in cells))
        print('challenge',f,label,t[label])
    edge=results['sites'][f]['bands']={}
    for dist in [-2,-1,0,1]:
        ring=focus.buffer(dist+1).difference(focus.buffer(dist)).difference(profiles['9306'].buffer(1))
        chosen=sh.contains_xy(ring,x,y)
        edge[dist]=stats(z[chosen],m[chosen])|dict(roof_fraction=scalar((z[chosen]>=16.69).mean()))
    print('edge',f,edge)
a=Study(cache/'r1x/viewer/pack','BK')
origin=read(R/'twentysixth/pilots/epochs.json')['sites']['BK02']['origin']
spots={}
for k,pt in [('west',[53,173]),('east',[236,145]),('failed',[241,128])]:
    p=sh.Point(((np.asarray(pt)+origin-2**25)*[RES,-RES]-a.web)*a.ratio+a.origin)
    spots[k]=p
    spots[k+'20']=translate(p,20)
a.roi=sh.union_all(list(spots.values())).buffer(15)
bk=results['BK']={}
for f in lattice:
    (x,y,z,c,r,m),missing=cloud(a,f)
    t=bk[f]={'missing':missing}
    for label,p in spots.items():
        dist=np.hypot(x-p.x,y-p.y)
        base=np.median(z[(dist>=6)&(dist<14)&(c==2)])
        t[label]={}
        for lo in [0,4]:
            keep=(dist>=lo)&(dist<lo+2)&(r==1)
            bins=defaultdict(list)
            for u,v,h in zip(x[keep],y[keep],z[keep]-base):
                bins[(int(np.floor(u)),int(np.floor(v)))].append(h)
            med=np.array([np.median(data) for data in bins.values()])
            t[label][lo]=stats(z[keep]-base,m[keep])|dict(cell_n=len(med),cell_mid=int(((med>=4)&(med<=7)).sum()),cell_high=int((med>9).sum()))
        print(f,label,t[label])
# Descriptive sections selected after seeing the maps, independent of the discovery threshold.
results['rows']={}
for row in [-65,-72]:
    cut=sh.LineString([(-25,row+.5),(32,row+.5)])
    bounds=lambda f: [scalar(z) for z in f.intersection(cut).bounds[::2]]
    results['rows'][row]={'roof':bounds(roof),'inventory':bounds(focus)}
    for f in lattice:
        valid=sorted(i for (i,j),(n,h) in lattice[f].items() if j==row and n>=2 and h>=16.69 and -15<=i<=20)
        results['rows'][row][f]=valid
print('inspection',results['rows'])
# Private side-by-side OTI diagnostic. The rasters never leave scratch.
from PIL import Image,ImageDraw
folder=B/'pack/review/charlotte_st'
box=read(folder/'scene.json')['box']
out=Image.new('RGB',(4*320,2*320))
results['images']={}
for k,year in enumerate(['1924','1951','1996','2024']):
    path=folder/(year+'.webp')
    results['images'][year]=pin(path)
    raster=Image.open(path).convert('RGB')
    def xy(v):
        a,b,c,d=box
        return (np.array(v)-[a,d])/[c-a,b-d]*raster.size
    x0,y0=xy([-33,-24])
    x1,y1=xy([39,-96])
    tile=raster.resize((320,320),Image.Resampling.BILINEAR,box=(x0,y0,x1,y1))
    out.paste(tile,(k*320,0))
    draw=ImageDraw.Draw(tile)
    for g,col in [(focus,'#ffff00'),(profiles['9306'],'#00ffff'),(region,'#ff3090')]:
        for ring in [g.exterior,*g.interiors]:
            draw.line([((x+33)*320/72,(-24-y)*320/72) for x,y in ring.coords],fill=col,width=1)
    out.paste(tile,(k*320,320))
out.save(s/'comparison.jpg',quality=95)
results['csv_sha256']=pin(s/'profile.csv')
assert results['coverage']['common']['area']==18
assert not any(r['rect_missing'] for r in results['sites'].values())
assert results['sites']['9306']['challenge']['held']['low']==18
(s/'results.json').write_text(json.dumps(results,indent=2)+'\n')
