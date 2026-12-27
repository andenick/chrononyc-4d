"""Post-visual cross-check. This cannot establish a terrace or a split elevation."""
from profiles import *


def bands(pack,scratch):
    plan=build(pack)
    a,b=np.array(next(r['line'] for r in plan['contacts'] if r['other']=='4008928'))
    u=(b-a)/np.linalg.norm(b-a)
    rows, s=records(pack,SITES[1])
    poly=sh.Polygon(next(r['parts'][0][0] for r in rows if r['bin']=='4008898'))
    offset=np.subtract(s['extent'][:2],s['box'][:2])
    nodes=json.loads((ROOT/'nodes.json').read_bytes())
    target=json.loads((ROOT/'profiles.json').read_bytes())['targets']['4008898']
    out={}
    for n in ('9306','4920'):
        x,y,z,cls,ret,t=points([r for r in nodes if r['id'].startswith('L'+n+'_')],scratch,SITES[1],offset)
        ok=sh.contains_xy(poly,x,y)&np.isin(cls,[1,6])&(ret==1)
        p=np.column_stack([x[ok],y[ok]])-a
        width=p@u
        d=abs(p@np.array([-u[1],u[0]]))
        h=z[ok]-target[n]['ground']['median']
        out[n]=[]
        for lo,hi in [(0,4),(4,8),(8,22),(22,26)]:
            q=h[(width>=.75)&(width<=np.linalg.norm(b-a)-.75)&(d>=lo)&(d<hi)]
            out[n].append(dict(start=lo,end=hi,low=int(((q>=3.5)&(q<=5)).sum()),
                               main=int(((q>=9)&(q<=12)).sum()),**level(q)))
    return out


if __name__=='__main__':
    print(json.dumps(bands(*map(Path,sys.argv[1:])),indent=2))
