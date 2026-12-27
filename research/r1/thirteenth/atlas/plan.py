"""R1M plan and independent street labels, R1L measured scene coordinates."""
import json, sys
from pathlib import Path
import shapely as sh

ROOT=Path(__file__).resolve().parent
SITES=('union_square','astoria_33_31')
FRONTS={
 '1078701':{'UNION SQ W':[7,8],'E 16 ST':[8,9,10]},
 '1078690':{'E 16 ST':[1,2]},
 '4008898':{'31 AVE':[4,0],'33 ST':[3,4]},
 '4009053':{'31 AVE':[1,2],'33 ST':[2,3]},
 '4008438':{'31 AVE':[2,3],'33 ST':[3,4]},
 '4430932':{'31 AVE':[5,0],'33 ST':[4,5]},
 '4430931':{'33 ST':[0,1]}}
def records(pack,area):
    a=json.loads((pack/'review'/area/'scene.json').read_bytes())
    assert a['slug']==area and a['crs']==32618 and not a['public']
    return [f for f in a['records'] if f['kind']=='building' and f.get('parts')],a

def build(pack):
    rows=json.loads((ROOT.parents[2]/'expansion/astoria_33_31.json').read_bytes())
    segments=[]
    for r in rows['features']:
        if r.get('source')!='inkn-q76z':continue
        key=r['id'].split('-')[2]
        if key in {'9130','9131','24511','190748'}:
            line=[[u+0.0,v+0.0] for u,v in r['geom']]
            assert [0,0] in [line[0],line[-1]]
            segments.append(dict(id=key,name=r['name'],line=line))
    assert len(segments)==4
    contacts=[]
    edges=[]
    for slug in SITES:
        rows,scene=records(pack,slug)
        for f in rows:
            b=f.get('bin')
            if b not in FRONTS:continue
            coords=f['parts'][0][0]
            poly=sh.Polygon(coords)
            for name,indices in FRONTS[b].items():
                line=[coords[i] for i in indices]
                assert poly.boundary.covers(sh.LineString(line))
                edges.append(dict(bin=b,name=name,line=line))
            for other in rows:
                nb=other.get('bin')
                if b==nb or not nb or nb in FRONTS and nb<b:continue
                p=sh.Polygon(other['parts'][0][0])
                c=poly.boundary.intersection(p.boundary)
                if c.length<.01:continue
                c=sh.line_merge(c)
                for seg in sh.get_parts(c):
                    if seg.length>=.01:
                        contacts.append(dict(bin=b,other=nb,line=list(seg.coords)))
    return dict(crossing=[0,0],segments=segments,contacts=contacts,returns=edges)

if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1])),indent=2))
