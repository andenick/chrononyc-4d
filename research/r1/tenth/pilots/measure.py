"""Apply the predeclared height challenge. No image registration, date or address inference."""
from profiles import *
from pyproj import Geod
from shapely.geometry import shape
from shapely import transform

earth = Geod(ellps='WGS84')
utm = Transformer.from_crs(4326,6347,always_xy=True).transform
wgs = Transformer.from_crs(6347,4326,always_xy=True).transform


def receiver(xy, vector, ground):
    bearing=np.degrees(np.arctan2(*vector))
    lon,lat,_=earth.fwd(*wgs(*xy),bearing,float(np.linalg.norm(vector)))
    disk=ground[np.linalg.norm(ground[:,:2]-utm(lon,lat),axis=1)<2,2]
    assert len(disk)>=5
    return [len(disk),round(float(np.median(disk)),3)]


def shadow(data,points,arch):
    marks=json.loads((HERE.parents[1]/'fourth/bx_bk/measurements.json').read_bytes())
    observed=np.array(marks['Arch']['obs'][:2])
    vectors=np.array(marks['Park']['1924']['vectors'])[:,:2]
    g=points[points[:,3]==2]
    keys=['3347227','C1','C2','C3','C4']
    tops=np.array([data[k]['surface']['percentiles'][-1] for k in keys])
    base=np.array([data[k]['ground']['percentiles'][1] for k in keys])
    tips=[receiver(arch.centroid.coords[0],observed,g)]
    for k,v in zip(keys[1:],vectors):
        assert data[k]['high_n']>=2
        tips.append(receiver(data[k]['high_xy'],v,g))
    out={'tip_count_median_m':tips}
    for name,heights in [('flat',tops),('sloping',tops+base-np.array(tips)[:,1])]:
        forecasts=vectors*heights[0]/heights[1:,None]
        predicted=np.median(forecasts,axis=0)
        out[name]=dict(heights=np.round(heights,3).tolist(),forecast_EN=np.round(predicted,3).tolist(),
                       error_EN=np.round(observed-predicted,3).tolist(),
                       residual=round(float(np.linalg.norm(observed-predicted)),3))
    return out


def station(root,shapes):
    lots=json.loads((root/'lot').read_bytes())
    geo={r['bbl']:transform(shape(r['the_geom']),utm,interleaved=False) for r in lots}
    # Modern street-side vertices of lots 144 and 23. Check orientation in plan.
    v0=np.asarray(geo['2029660144'].geoms[0].exterior.coords[1])
    v1=np.asarray(geo['2029660023'].geoms[0].exterior.coords[-2])
    direction=(v1-v0)/np.linalg.norm(v1-v0)
    modern=geo['2029660032']
    out={'axis_xy':[v0.tolist(),v1.tolist()],'length_ft':round(float(np.linalg.norm(v1-v0)/.3048),2)}
    for key,p in {**shapes,'lot32':modern}.items():
        if key not in [*PLAN['areas']['bx']['targets'],'lot32']:
            continue
        center=p.centroid
        coords=np.array(p.convex_hull.exterior.coords)
        along=(coords-v0)@direction/.3048
        cross=(coords-v0)@np.array([direction[1],-direction[0]])/.3048
        out[key]=dict(candidate_lots=[k for k,q in geo.items() if q.contains(center)],
                      center_station_ft=round(float((center.coords[0]-v0)@direction/.3048),2),
                      along_ft=np.round([along.min(),along.max()],2).tolist(),
                      cross_ft=np.round([cross.min(),cross.max()],2).tolist(),
                      in_lot_fraction=round(p.intersection(modern).area/p.area,4))
    return out


def frames(review,shapes):
    result={}
    for key in ['3347227',*PLAN['areas']['bx']['targets']]:
        slug='eastern_pkwy' if key=='3347227' else 'charlotte_st'
        sc=json.loads((review/slug/'scene.json').read_text())
        a,b,c,d=sc['extent']
        x,y=Transformer.from_crs(6347,3857,always_xy=True).transform(*shapes[key].centroid.coords[0])
        result[key]={}
        for year,s in sc['images'].items():
            if "size" not in s: continue
            w,h=s['size']
            result[key][year]=[round((x-a)*w/(c-a)-.5,2),round((d-y)*h/(d-b)-.5,2)]
    return result


def compute(root):
    review=root.parent/'r1e/pack/review'
    shapes=polygons(review)
    records=json.loads((HERE/'receipts.json').read_text())
    result=dict(public=False,accepted=False,freeze=sha((HERE/'freeze.json').read_bytes()),
                station=station(root,shapes),pixels=frames(review,shapes))
    for layer in ['9306','4920']:
        d=profiles(root,review,layer,records)
        result[layer]=d
        result['shadow_'+layer]=shadow(d,samples(root,layer,records),shapes['3347227'])
        c=np.array([d['C'+str(i)]['high_xy'] for i in range(1,5)])
        result['span_'+layer]=round(float(np.linalg.norm(c[3]-c[0])),3)
        if layer=='9306':
            prev=c
        else:
            result['offsets']=np.round(np.linalg.norm(prev-c,axis=1),3).tolist()
    return result


if __name__=='__main__':
    print(json.dumps(compute(Path(sys.argv[1]).resolve()),indent=2))
