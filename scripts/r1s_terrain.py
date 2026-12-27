"""Build supported ground squares without borrowing from the withheld swaths."""
from r1r_section import (BASE, E, Path, stations, read, digest, statistics,
                         footprint, np, ArgumentParser, Polygon, json)
from shapely import STRtree
from collections import Counter,defaultdict


ROOT=BASE/'nineteenth/terrain'
CORNERS=[(-1,-1),(1,-1),(1,1),(-1,1)]


def training(p):
    return p[(p[:,3]==2)&(np.floor(2*p[:,0]).astype(int)%5!=0)]


def build(p,v,r,obstacles):
    start=np.array(v['eye'][:2])
    f=np.array(v['target'][:2])-start
    f=f/np.linalg.norm(f)
    left=np.array([-f[1],f[0]])
    axis=(p[:,:2]-start)@f
    across=(p[:,:2]-start)@left
    rows=[]
    log=[]
    for w in r['sections']:
        s=w['s']
        for t in (-2,0,2):
            rect=Polygon([start+(s+x)*f+(t+y)*left for x,y in CORNERS])
            hit=len(obstacles.query(rect,predicate='intersects'))
            keep=(axis>=s-1)&(axis<s+1)&(across>=t-1)&(across<t+1)
            stats=statistics(p[keep,2])
            reason=('wall' if not w['before'] else 'overlap' if hit else
                    'sparse' if stats['n']<4 else 'spread' if not stats['valid'] else 'fit')
            if reason=='fit':
                rows.append([s,t,*([round(1000*stats['mid'])]*4),stats['n']])
            log.append(dict(s=s,left=t,reason=reason,**stats))
    return rows,log


def share(rows):
    # Topology is local to one lattice vertex. A diagonal does not bridge a missing edge.
    out=[list(row) for row in rows]
    nodes=defaultdict(dict)
    for i,(s,t,*z) in enumerate(rows):
        for j,(dx,dy) in enumerate(CORNERS):
            nodes[s+dx,t+dy][s,t]=(i,j+2,z[j])
    for near in nodes.values():
        unseen=set(near)
        while unseen:
            group=[]
            todo=[unseen.pop()]
            while todo:
                x,y=todo.pop()
                group.append(near[x,y])
                adj={(x+2,y),(x-2,y),(x,y-2),(x,y+2)}&unseen
                todo.extend(adj)
                unseen-=adj
            heights=[z for i,j,z in group]
            if max(heights)-min(heights)<=150:
                value=round(sum(heights)/len(heights))
                for i,j,z in group:
                    out[i][j]=value
    return out


def run(pack,cloud,out):
    if digest(cloud/'inputs.json')!=digest(E/'section/inputs.json'):
        raise ValueError('Unknown 2017 returns')
    meta=read(E/'section/inputs.json')['areas']
    index=read(ROOT/'indices.json')
    a,report={},{}
    profiles=read(E/'section/profile.json')
    for slug,codes in index.items():
        scene=pack/'review'/slug/'scene.json'
        src=cloud/(slug+'.npy')
        if digest(scene)!=meta[slug]['scene'] or digest(src)!=meta[slug]['cloud']:
            raise ValueError('Survey/scene mismatch')
        p=training(np.load(src,allow_pickle=False))
        rec=read(scene)['records']
        obstacles=STRtree([footprint(rec[i-1]) for i in codes])
        for v in stations():
            if v['area']==slug:
                k=v['key']
                a[k],report[k]=build(p,v,profiles[k],obstacles)
                print(k,Counter(q['reason'] for q in report[k]))
    assert len(a)==9 and sum(map(len,report.values()))==456
    out.mkdir(parents=True,exist_ok=True)
    for key,obj in [('a',a),('b',{k:share(v) for k,v in a.items()}),('audit',report)]:
        (out/(key+'.json')).write_text(json.dumps(obj,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ('pack','cloud','out'):
        cli.add_argument(key,type=Path)
    args=cli.parse_args()
    run(args.pack,args.cloud,args.out)
