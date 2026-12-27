"""Explore NW pitch vs two alternative flats. Inspection only, no fitted geometry."""
import json
from pathlib import Path
import sys
from profiles import ROOT, SITES, points, records, np, sh


def compare(pack,scratch):
    rows,s=records(pack,SITES[1])
    ring=np.array(next(r for r in rows if r.get('bin')=='4430932')['parts'][0][0])
    poly=sh.Polygon(ring)
    a=ring[5]
    axes=np.array([ring[4]-a,ring[0]-a])
    width,length=np.linalg.norm(axes,axis=1)
    offset=np.subtract(s['extent'][:2],s['box'][:2])
    nodes=json.loads((ROOT/'nodes.json').read_bytes())
    item=json.loads((ROOT/'profiles.json').read_bytes())['targets']['4430932']
    out={}
    for n in ('9306','4920'):
        x,y,z,cls,ret,_=points([r for r in nodes if r['id'].startswith('L'+n+'_')],scratch,SITES[1],offset)
        upper=sh.contains_xy(poly,x,y)&np.isin(cls,[1,6])&(ret==1)
        xy=np.column_stack((x[upper],y[upper]))
        h=z[upper]-item[n]['ground']['median']
        u,v=((xy-a)@(axes/np.array([[width],[length]])).T).T
        ridge=11.4-.5*abs(u-.5*width)
        candidates={'existing':11.6,'flat':10.63,'ridge':ridge,
                    'one_hip':np.minimum(ridge,9.1+.5*v),
                    'two_hips':np.minimum(ridge,9.1+.5*np.minimum(v,length-v)),
                    'rotated':11.4-.5*abs(v-.5*length)}
        out[n]={}
        for inset in (0,.75,1.5):
            inside=sh.contains_xy(poly.buffer(-inset),*xy.T)
            results={}
            for tag,model in candidates.items():
                err=abs(h-model)[inside]
                results[tag]=dict(mae=round(float(err.mean()),4),med=round(float(np.median(err)),4))
            out[n][str(inset)]=dict(n=int(inside.sum()),scores=results)
    return out


if __name__=='__main__':
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2))
