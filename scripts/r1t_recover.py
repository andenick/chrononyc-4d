"""Re-extract the same NOAA packets with a wider local ground crop and no vertical shifts."""
from r1t_grid import (ROOT,PREV,E,Path,np,stations,read,digest,ArgumentParser,
                      corridors,partition,STRtree,footprint,build,local_corners,medians,json)
from r1r_section import packet_sources,Transformer,contains_xy


def geometry(slug):
    poses=[v for v in stations() if v['area']==slug]
    _,region,_=corridors(np.empty((0,5)),poses,4)
    return region,region.buffer(3)


def extract(pack,scratch,out):
    import laspy
    sources=packet_sources(scratch)
    meta=read(E/'section/inputs.json')
    if {k:pin for k,(_,pin) in sources.items()}!=meta['packets']:
        raise ValueError('Different packet set')
    cloud=[]
    for path,pin in sources.values():
        las=laspy.read(path)
        x,y,z=map(np.asarray,(las.x,las.y,las.z))
        near=np.zeros(len(x),dtype=bool)
        for u,v in [(593320,4521210),(587200,4502950),(585350,4509860),(590990,4513075)]:
            near|=(np.abs(x-u)<240)&(np.abs(y-v)<240)
        keep=near&(las.withheld==0)&(z>=-3)&(z<=120)&(las.classification==2)
        if keep.any():
            cloud.append(np.column_stack([c[keep] for c in (x,y,z,las.classification,las.return_number)]))
    p=np.concatenate(cloud)
    ll=Transformer.from_crs(6347,4326,always_xy=True).transform(p[:,0],p[:,1])
    out.mkdir()
    for slug,item in meta['areas'].items():
        src=pack/'review'/slug/'scene.json'
        if digest(src)!=item['scene']:
            raise ValueError('Unknown scene')
        sc=read(src)
        x,y,x2,y2=sc['box']
        u,v,u2,v2=sc['extent']
        a,b=Transformer.from_crs(4326,sc['crs'],always_xy=True).transform(*ll)
        local=p.copy()
        local[:,0]=x+(a-u)*(x2-x)/(u2-u)
        local[:,1]=y+(b-v)*(y2-y)/(v2-v)
        _,roi=geometry(slug)
        keep=contains_xy(roi,local[:,0],local[:,1])
        np.save(out/(slug+'.npy'),local[keep],allow_pickle=False)
        print(slug,int(keep.sum()),flush=True)


def fit(pack,prev,wide,out):
    from collections import Counter
    meta=read(E/'section/inputs.json')
    report,grid,limits={},{},{}
    for slug,ids in read(PREV/'indices.json').items():
        item=meta['areas'][slug]
        src=pack/'review'/slug/'scene.json'
        path=prev/(slug+'.npy')
        if digest(src)!=item['scene'] or digest(path)!=item['cloud']:
            raise ValueError('Unknown control cloud or scene')
        scene=read(src)
        old=np.load(path,allow_pickle=False)
        region,roi=geometry(slug)
        common=old[(old[:,3]==2)&contains_xy(roi,old[:,0],old[:,1])]
        expanded=wide/(slug+'.npy')
        p=np.load(expanded,allow_pickle=False)
        if not np.all(p[:,3]==2) or (Counter(map(tuple,common))-Counter(map(tuple,p))):
            raise ValueError('Mismatched control points')
        poses=[v for v in stations() if v['area']==slug]
        inside,_,_=corridors(p,poses)
        use,east,north=partition(p,inside)
        tree=STRtree([footprint(scene['records'][i-1]) for i in ids])
        records,index=build(p[use],region.buffer(1e-9),roi,tree)
        assert all(r['complete'] for r in records)
        grid[slug]=local_corners(medians(records,True),index)
        limits[slug]=[[r['x'],r['y'],r['reason']] for r in records if r['reason']!='fit']
        report[slug]=dict(sha256=digest(expanded),count=len(p),matched=len(common),
                          east=int(east.sum()),north=int(north.sum()),trained=int(use.sum()),
                          fitted=len(grid[slug]),excluded=len(limits[slug]))
        print(slug,report[slug])
    out.mkdir(parents=True,exist_ok=True)
    for k,obj in [('c',grid),('limitsC',limits),('recovered',report)]:
        (out/(k+'.json')).write_text(json.dumps(obj,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ('pack','prev','wide','out'):
        cli.add_argument(k,type=Path)
    cli.add_argument('--extract',type=Path)
    a=cli.parse_args()
    if a.extract:
        if a.wide.resolve().is_relative_to(E.parents[2]):
            cli.error('Keep survey returns outside the checkout')
        extract(a.pack,a.extract,a.wide)
    fit(a.pack,a.prev,a.wide,a.out)
