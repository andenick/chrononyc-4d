"""One absolute terrain per site. Exclude two groups of survey controls before fitting."""
from r1s_terrain import (ROOT as PREV, BASE, E, Path, stations, read, digest, statistics,
                         footprint, np, ArgumentParser, Polygon, json, STRtree,
                         Counter, defaultdict, CORNERS, share)
from shapely import LineString, box, union_all, prepare

ROOT=BASE/'twentieth/grid'


def corridors(p,poses,back=0):
    profiles=read(E/'section/profile.json')
    footprint_set=[]
    scan=[]
    inside=np.zeros(len(p),bool)
    for v in poses:
        origin=np.array(v['eye'][:2])
        aim=np.array(v['target'][:2])
        axis=aim-origin
        axis=axis/np.linalg.norm(axis)
        side=np.array([-axis[1],axis[0]])
        length=2*len(profiles[v['key']]['sections'])
        d=p[:,:2]-origin
        u,t=d@axis,d@side
        inside|=(u>=0)&(u<length)&(t>=-3)&(t<3)
        footprint_set.append(Polygon([origin+x*axis+y*side for x,y in
                                      [(-back,-6),(length,-6),(length,6),(-back,6)]]))
        scan.append(LineString([origin,aim]).buffer(4))
    return inside,union_all(footprint_set),scan


def partition(p,inside):
    primary=np.floor(2*p[:,0]).astype(int)%5==0
    secondary=(np.floor(2*p[:,1]).astype(int)%5==2)&~inside&~primary
    return ~(primary|secondary),primary,secondary


def samples(cloud,pack,slug,ids):
    meta=read(E/'section/inputs.json')['areas'][slug]
    path=pack/'review'/slug/'scene.json'
    src=cloud/(slug+'.npy')
    if digest(path)!=meta['scene'] or digest(src)!=meta['cloud']:
        raise ValueError('Unknown source or scene')
    p=np.load(src,allow_pickle=False)
    p=p[p[:,3]==2]
    poses=[v for v in stations() if v['area']==slug]
    buildings=read(path)['records']
    inside,region,cut=corridors(p,poses)
    use,east,north=partition(p,inside)
    pins={v['bin'] for v in poses}
    cut.extend(footprint(r).buffer(7) for r in buildings if r.get('bin') in pins and r.get('parts'))
    roi=union_all(cut).intersection(box(-130,-250,160,170))
    tree=STRtree([footprint(buildings[i-1]) for i in ids])
    counts=dict(training=int(use.sum()),east=int(east.sum()),north=int(north.sum()))
    return p[use],region,roi,tree,counts


def build(p,region,roi,tree):
    prepare(region)
    prepare(roi)
    lo,bot,hi,top=region.bounds
    cell_index=defaultdict(list)
    for row in p:
        i,j=2*np.floor(row[:2]/2).astype(int)+1
        cell_index[int(i),int(j)].append(row[:3])
    log=[]
    for x in range(int(np.floor(lo/2))*2+1,int(np.ceil(hi)),2):
        for y in range(int(np.floor(bot/2))*2+1,int(np.ceil(top)),2):
            square=box(x-1,y-1,x+1,y+1)
            if not region.covers(square):
                continue
            rows=cell_index[x,y]
            stats=statistics([r[2] for r in rows])
            reason=('building' if len(tree.query(square,predicate='intersects')) else
                    'sparse' if len(rows)<4 else 'spread' if not stats['valid'] else 'fit')
            log.append(dict(x=x,y=y,reason=reason,complete=bool(roi.covers(square)),**stats))
    return log,cell_index


def medians(log,strict):
    return [[r['x'],r['y'],*([round(1000*r['mid'])]*4),r['n']] for r in log
            if r['reason']=='fit' and (not strict or r['complete'])]


def local_corners(rows,index):
    out=[r.copy() for r in rows]
    nodes=defaultdict(dict)
    for i,(x,y,*heights) in enumerate(rows):
        for j,(dx,dy) in enumerate(CORNERS):
            nodes[x+dx,y+dy][x,y]=(i,j+2,heights[j])
    for (u,v),near in nodes.items():
        pending=set(near)
        while pending:
            stack=[pending.pop()]
            group=[]
            while stack:
                x,y=stack.pop()
                group.append((x,y))
                adjacent=pending&{(x+2,y),(x-2,y),(x,y-2),(x,y+2)}
                pending-=adjacent
                stack.extend(sorted(adjacent))
            heights=[near[c][2] for c in group]
            if len(group)<2 or max(heights)-min(heights)>150:
                continue
            votes=[]
            for c in sorted(group):
                z=near[c][2]
                samples=[1000*h for x,y,h in index[c] if (x-u)**2+(y-v)**2<=1]
                votes.append((z+np.mean(samples))/2 if samples else z)
            avg=np.mean(heights)
            result=round(float(np.clip(np.mean(votes),avg-50,avg+50)))
            for c in group:
                i,j,_=near[c]
                out[i][j]=result
    return out


def run(pack,cloud,out):
    if digest(cloud/'inputs.json')!=digest(E/'section/inputs.json'):
        raise ValueError('Unverified set of returns')
    a,b,report,limits={},{},{},{}
    for slug,ids in read(PREV/'indices.json').items():
        p,region,roi,tree,counts=samples(cloud,pack,slug,ids)
        log,index=build(p,region,roi,tree)
        a[slug]=share(medians(log,False))
        report[slug]=dict(counts=counts,cells=log)
        better,cells=build(p,region.buffer(1e-9),roi,tree)
        b[slug]=local_corners(medians(better,True),cells)
        limits[slug]=[[r['x'],r['y'],r['reason'] if r['reason']!='fit' else 'edge']
                      for r in better if r['reason']!='fit' or not r['complete']]
        print(slug,len(b[slug]),counts,Counter(r['reason'] for r in log),len(medians(log,True)))
    out.mkdir(parents=True,exist_ok=True)
    for k,v in [('a',a),('audit',report),('b',b),('limits',limits)]:
        (out/(k+'.json')).write_text(json.dumps(v,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ('pack','cloud','out'):
        cli.add_argument(key,type=Path)
    args=cli.parse_args()
    run(args.pack,args.cloud,args.out)
