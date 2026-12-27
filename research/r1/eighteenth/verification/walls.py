"""A centerline clearance can miss a corner that intersects a full support rectangle."""
from profile4920 import *
from shapely import contains_xy
from shapely.geometry import Polygon,LineString


def verify(cache,out):
    data={k:read(HERE/(k+'.json'))['locations'] for k in ('4920','9306')}
    results={'accepted':False,'public':False,'sites':{}}
    for pose in POSES:
        key,slug=pose['key'],pose['area']
        scene=read(cache/'r1p/c/pack/review'/slug/'scene.json')
        row,=[r for r in scene['records'] if r.get('bin')==pose['bin']]
        poly=union_all([Polygon(g[0],g[1:]) for g in row['parts']])
        eye=np.asarray(pose['eye'][:2])
        u=np.array(pose['target'][:2],float)-eye
        u/=np.linalg.norm(u)
        v=np.array([-u[1],u[0]])
        face=poly.intersection(LineString([eye,eye+u*200])).distance(Point(eye))
        _,fl,inv=frame(cache,slug)
        result=results['sites'][key]={'face':fmt(face),'pre_wall':[],'overlaps':[],'terminal':{}}
        for s in data['4920'][key]['stations']:
            m=s['m']
            if m+1>face:continue
            rectangle=Polygon([eye+(m+a)*u+c*v for a,c in [(-1,-1),(-1,1),(1,1),(1,-1)]])
            if not rectangle.intersects(poly):
                result['pre_wall'].append(m)
                continue
            native=inv(np.array([eye+u*m,eye+u*(m+1)]))
            bounds={key:box(*(native.min(0)-5),*(native.max(0)+5))}
            overlap={'m':m,'area_m2':fmt(rectangle.intersection(poly).area)}
            for flight in data:
                raw,_,missing=packets(cache,flight,bounds)
                assert not missing
                a=fl(raw[:,:2])
                along=(a-eye)@u
                subset=(np.abs((a-eye)@v)<=1)&(along>=m-1)&(along<m+1)
                overlap[flight]=dict(samples=int(subset.sum()),inside=int(np.sum(subset&contains_xy(poly,a[:,0],a[:,1]))))
            result['overlaps'].append(overlap)
        for flight,sites in data.items():
            z=[s['center']['median'] for s in sites[key]['stations']
               if s['m'] in result['pre_wall'][-4:] and s['center']['ok']]
            result['terminal'][flight]=fmt(np.median(z)) if len(z)>=2 else None
    print({k:v for k,v in results['sites'].items() if v['overlaps']})
    out.write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
