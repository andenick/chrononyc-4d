"""Compare R1R and independent grounds. Preserve every unsupported or missing sample."""
from profile4920 import *
from shapely import contains_xy
from shapely.geometry import Polygon,LineString


def held(key):
    path=HERE/(key+'.json')
    data=read(path)
    assert key==data['flight'] and data['design']==pin(HERE/'design.json') and not data['missing']
    assert all(matches(key,q['url']) for q in data['sources'].values())
    return data['locations']


def pair(new,old):
    return fmt(new-old) if new is not None and old is not None else None


def terminal(z):
    return fmt(np.median(z)) if len(z)>=2 else None


def agree(n,s):
    return n['n']==s['n'] and n['ok']==s['valid'] and all(
      abs(n[k]-s[j])<=.00050001 if n['n'] else j not in s
      for k,j in [('p10','lo'),('median','mid'),('p90','hi')])


def evaluate(o,n,fit,poly,full):
    assert o['pose']==n['pose']
    p=n['pose']
    eye=np.asarray(p['eye'][:2])
    delta=np.asarray(p['target'][:2])-eye
    ray=LineString([eye,eye+delta*10])
    face=poly.intersection(ray).distance(Point(eye))
    assert abs(fit['face']-face)<.00051 and fit['bin']==p['bin']
    assert agree(n['eye'],fit['eye']) and n['eye']['q']==fit['eye']['quadrants']
    diff=pair(n['eye']['median'],o['eye']['median']) if n['eye']['ok'] and o['eye']['ok'] else None
    relative=fmt(n['eye']['median']+1.65-fit['base'])
    assert abs(relative-fit['relative'])<.00051
    samples=[]
    for a,b,r in zip(o['stations'],n['stations'],fit['sections'],strict=True):
        assert a['m']==b['m']==r['s']
        assert agree(b['center'],r)
        along=delta/np.linalg.norm(delta)
        across=np.array([-along[1],along[0]])
        cell=Polygon([eye+(r['s']+dx)*along+dy*across for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        before=(r['s']+1<=face) and not (full and cell.intersects(poly))
        assert r['before']==before
        if p['key']=='bxCorner' and r['s']==29:
            assert cell.intersects(poly) and abs(cell.intersection(poly).area-.06935)<1e-5
            assert before!=full
        assert a['plan']==b['plan']
        dx={k:pair(b[k]['median'],a[k]['median']) if a[k]['ok'] and b[k]['ok'] else None
            for k in ['left','center','right']}
        samples.append(dict(m=r['s'],before=r['before'],tags=b['plan']['tags'],**dx))
    nearby=[x for x in samples if x['before']][-4:]
    refs={}
    for key,q in [('4920',o),('9306',n)]:
        station={s['m']:s['center'] for s in q['stations']}
        supported=[station[x['m']]['median'] for x in nearby if station[x['m']]['ok']]
        matched=[station[x['m']]['median'] for x in nearby if x['center'] is not None]
        refs[key]=dict(reference=q['reference'],rise=q['rise'],last_four_pre_wall=terminal(supported),
                    matched=terminal(matched),last=supported[-1] if supported else None)
    assert abs(refs['9306']['last_four_pre_wall']-fit['end'])<.00051
    changes={k:pair(refs['9306'][k],refs['4920'][k]) for k in refs['9306']}
    return dict(eye_difference=diff,base=fit['base'],relative=relative,reference=refs,differences=changes,
                face_m=fmt(face),samples=samples)


def probe(q,local):
    v=np.asarray(q['target'][:2])-q['eye'][:2]
    v/=np.linalg.norm(v)
    u,y=(local[:,:2]-q['eye'][:2])@v,(local[:,:2]-q['eye'][:2])@[-v[1],v[0]]
    result={}
    for a,b in [(0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)]:
        subset=(u>=42+a)&(u<44+a)&(np.abs(y-b)<=1)
        result[f'{a},{b}']=stats(local[subset,2])
    return result


def inspect(cache,out,phase=Path('profile.json')):
    o,n=held('4920'),held('9306')
    path=HERE.parent/'section'/phase
    assert path.name in ('profile.json','first.json')
    fit=read(path)
    result=dict(approved=False,public=False,controls={k:pin(HERE/(k+'.json')) for k in
                  ['design','extension','4920','9306','sensitivity']},fit=pin(path),sites={},extra={})
    result['geodesy']={k:getattr(Transformer.from_crs(6347,4326,always_xy=True),k) for k in ['description','accuracy','definition']}
    polys={}
    targets={}
    for p in POSES:
        slug,key,bn=p['area'],p['key'],p['bin']
        sc=read(cache/'r1p/c/pack/review'/slug/'scene.json')
        r,=[r for r in sc['records'] if r.get('bin')==bn]
        poly=union_all([Polygon(g[0],g[1:]) for g in r['parts']])
        polys[bn]=slug,poly
        native=frame(cache,slug)[2]
        x1,y1,x2,y2=poly.bounds
        xy=native(np.array([[x,y] for x in (x1,x2) for y in (y1,y2)]))
        targets[bn]=box(*(xy.min(axis=0)-7),*(xy.max(axis=0)+7))
        result['sites'][key]=evaluate(o[key],n[key],fit[key],poly,path.name=='profile.json')
    # Include the 43 m sensitivity region even if it falls outside the ring envelope.
    q=o['bkFront']['pose']
    targets['plaza']=box(*(frame(cache,'eastern_pkwy')[2](np.array([q['target'][:2],q['target'][:2]]))[0]-12),
                         *(frame(cache,'eastern_pkwy')[2](np.array([q['target'][:2],q['target'][:2]]))[0]+12))
    for flight in ['4920','9306']:
        xyz,log,missing=packets(cache,flight,targets)
        extra=result['extra'][flight]=dict(missing=missing,sources=log,rings={})
        for bn,(slug,poly) in polys.items():
            xy=frame(cache,slug)[1](xyz[:,:2])
            ring=poly.buffer(6).difference(poly)
            measurements=xyz[contains_xy(ring,xy[:,0],xy[:,1]),2]
            extra['rings'][bn]=dict(n=len(measurements),median=fmt(np.median(measurements)),
                   complete=all(bn not in keys for keys in missing.values()))
            if slug=='eastern_pkwy':
                extra['plaza_shift']=probe(q,np.column_stack([xy,xyz[:,2]]))
                assert extra['plaza_shift']['0,0']==held(flight)['bkFront']['stations'][21]['center']
        print(flight,missing,extra['rings'],extra['plaza_shift'])
    for key,row in result['sites'].items():
        print(key,row['eye_difference'],row['differences'])
    out.write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))
