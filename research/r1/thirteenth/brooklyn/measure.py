"""Pier depth, alternate positions, observed marks, and 1924 receiver-height challenge."""
from cloud import *
from pyproj import Geod
import cv2

def f(x):return round(float(x),4)
def xy(p):return [f(x) for x in p]
def en_frame(scene,origin):
    x,y,r,t=scene['box']
    a,b,c,d=scene['extent']
    geo=Transformer.from_crs(3857,4326,always_xy=True).transform
    axes=Geod(ellps='WGS84')
    def lonlat(p):return geo(a+(p[0]-x)*(c-a)/(r-x),b+(p[1]-y)*(d-b)/(t-y))
    def en(p):
        angle,_,dist=axes.inv(*lonlat(origin),*lonlat(p))
        return np.array([math.sin(math.radians(angle)),math.cos(math.radians(angle))])*dist
    return en
def inspect(images,scene,inv,ends,out,root):
    center=np.array(inv.centroid.coords[0])
    en=en_frame(scene,center)
    x,y,r,t=scene['box']
    marks=read(HERE/'marks.json')
    for yr in ['1924','1951','1996','2024']:
        item=scene['images'][yr]
        path=root/item['path']
        assert digest(path)==item['sha256']
        w,h=item['size']
        def world(ij):return np.array([x+(ij[0]+.5)*(r-x)/w,t-(ij[1]+.5)*(t-y)/h])
        d=marks[yr]
        q={k:world(d[k]) for k in ('west','east')}
        mid=np.mean(list(q.values()),axis=0)
        tip=en(world(d['tip'])) if d['tip'] else None
        images[yr]=dict(sha256=digest(path),m_per_pixel=[f((r-x)/w),f((t-y)/h)],direct_controls=0,
                        the_ends={side:{'scene_xy':xy(pos),'delta_EN':xy(en(pos)-en(ends[side].centroid.coords[0]))}
                                  for side,pos in q.items()},
                        midpoint_EN=xy(en(mid)),span_m=f(np.linalg.norm(en(q['west'])-en(q['east']))),
                        tip=xy(tip) if tip is not None else None,
                        relative_EN=xy(tip-en(mid)) if tip is not None else None)
        im=cv2.imread(str(path))
        img=cv2.resize(im[557:665,459:579],None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST)
        for i in range(460,580,5):
            u=(i-459)*8+4
            cv2.putText(img,str(i),(u-10,15),0,.36,(255,255,255))
            for j in range(560,666,5):
                v=(j-557)*8+4
                cv2.circle(img,(u,v),1,(165,255,255),1)
                if i==460:cv2.putText(img,str(j),(u-10,v),0,.36,(255,255,255))
        cv2.imwrite(str(out/(yr+'.png')),img)
        def point(ij):return (int((ij[0]-459)*8+4),int((ij[1]-557)*8+4))
        def projected(p):return point([(p[0]-x)*w/(r-x)-.5,(t-p[1])*h/(t-y)-.5])
        for v in ends.values():
            pts=np.array([projected(p) for p in v.exterior.coords])
            cv2.polylines(img,[pts],True,(35,241,155),2)
        for k in ('west','east','tip'):
            if d[k]:cv2.circle(img,point(d[k]),9,(30,140,255),2)
        cv2.imwrite(str(out/(yr+'-read.png')),img)

def shadow(scene,inv,meshes,z,layer,observation):
    ref=read(R1/'tenth/pilots/results.json')['shadow_'+layer]
    vectors=read(R1/'fourth/bx_bk/measurements.json')
    control=np.asarray(vectors['Park']['1924']['vectors'])[:,:2]
    slope=np.median(control/np.array(ref['sloping']['heights'][1:])[:,None],axis=0)
    delta=z-ref['tip_count_median_m'][0][1]
    en=en_frame(scene,inv.centroid.coords[0])
    result=dict(inferred_sun=False,apparent_column_slope_EN=xy(slope),receiver_delta=f(delta),
                previous=vectors['Arch']['obs'][:2],cases={})
    for name in ('released','study','raised'):
        verts=np.unique(meshes[name].reshape(-1,3),axis=0)
        pts=np.array([en(v[:2])+(v[2]+delta)*slope for v in verts])
        highest=verts[:,2].max()
        for mode,choice in [('crown',pts[verts[:,2]==highest]),('envelope',pts)]:
            front=choice[choice[:,1]>choice[:,1].max()-.01]
            tip=front.mean(axis=0)
            result['cases'][name+'_'+mode]=dict(max_z=f(highest),support_EN=xy(tip),
                  apparent_minus_prediction=xy(np.array(observation['relative_EN'])-tip),
                  fixed_minus_prediction=xy(np.array(observation['tip'])-tip),
                  old_apparent_minus_prediction=xy(np.array(result['previous'])-tip))
    return result

def evidence(geom,v,g,local):
    side=geom.centroid.coords[0]
    margin=geom.buffer(-.5)
    subset=g[inside(margin,g)]
    dist=shp.distance(geom.boundary,shp.points(subset[:,:2]))
    bottom={}
    for n in ('low','middle'):
        pts=local[n][inside(v.buffer(4),local[n])]
        corners=np.array(v.exterior.coords)
        counts=[]
        for a,b in zip(corners,corners[1:]):
            counts.append(int(np.sum(shp.distance(shp.points(pts[:,:2]),LineString([a,b]))<=.5)))
        bottom[n]=dict(candidates=len(pts),face_counts=counts,faces_5=sum(c>=5 for c in counts))
    def count(poly,a=g):return int(inside(poly,a).sum())
    return dict(area=f(geom.area),centroid=xy(side),
             ground={str(m):count(geom.buffer(-m)) for m in [0,.5,1,1.5,2]},
             first_returns=count(margin,g[g[:,4]==1]),depth=f(dist.max(initial=0)),
             z_core=xy(np.percentile(subset[:,2],[10,50,90])) if len(subset) else None,
             highest_penetration=xy(subset[dist.argmax()]) if len(subset) else None,
             cardinal_inset={str(m):[count(translate(margin,dx*m,dy*m)) for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)]] for m in [2,4]},
             **(bottom if geom.equals(v) else {}))

def run(root,out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    scene,inv,ends,meshes=load(root)
    assert read(HERE/'ends.json')==pairs(union_all(list(ends.values())))
    assert read(HERE/'bases.json')=={k:pairs(sections(meshes[k],.1)) for k in ('study','released')}
    q={k:digest(HERE/(k+'.json')) for k in ('design','marks','bases','ends')}
    q.update(public=False,accepted=False,scene=digest(root/'review/eastern_pkwy/scene.json'),
             inventory_area=f(inv.area),inventory_bridge=f(inv.area-sum(v.area for v in ends.values())),
             images={},meshes={},surveys={})
    inspect(q['images'],scene,inv,ends,out,root)
    sites={'ends':ends}
    for name,tri in meshes.items():
        slices=[sections(tri,h) for h in [.10,1.65,5]]
        gaps=[group(a)['west'].distance(group(a)['east']) for a in slices]
        projected=union_all([a for v in tri if (a:=Polygon(v[:,:2])).area>0])
        q['meshes'][name]=dict(areas=xy(a.area for a in slices),gaps=xy(gaps),
          parts=[len(get_parts(a)) for a in slices],projection=f(projected.area),
          undersides=int((tri[:,:,2]==0).all(axis=1).sum()),clear=all(a.distance(inv.centroid)>1 for a in slices))
        if name in ['released','study']:sites[name]=group(slices[0])
    for layer in ['9306','4920']:
        p=np.load(out/(layer+'.npy'))
        z,local=parts(p,inv)
        g=local['ground']
        result={k:{side:evidence(v,ends[side],g,local) for side,v in g0.items()} for k,g0 in sites.items()}
        q['surveys'][layer]=dict(cache=digest(out/(layer+'.npy')),z0=f(z),sites=result,
              inv_core=int(inside(inv.buffer(-.5),g).sum()),inventory=int(inside(inv,g).sum()),
              projected_end_gap=f(ends['west'].distance(ends['east'])),
              shadow=shadow(scene,inv,meshes,z,layer,q['images']['1924']),approved=False)
    save(out/'results.json',q)

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
