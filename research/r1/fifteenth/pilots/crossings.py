"""Counter-check approximate map readings. No calibration or reidentification as ground control."""
from pathlib import Path
from hashlib import sha256
import sys
import json
from shapely import transform, union_all
from shapely.geometry import shape,Point
from pyproj import Transformer

here=Path(__file__).resolve().parent
read=lambda f: json.loads(f.read_bytes())
cache=Path(sys.argv[1])
reads=read(here/'reads.json')
axis=Transformer.from_crs(4326,32618,always_xy=True)
display=Transformer.from_crs(3857,32618,always_xy=True)
alternate=[('Underhill Avenue','Eastern Parkway'),('Underhill Avenue','Lincoln Place'),
           ('Underhill Avenue',"St. John's Place")]


def check(slug,code):
    a,b,c,d=read(cache/'r1n/c/pack/review'/slug/'scene.json')['extent']
    dc=cache/'r1f-pilots'/(code+'DC')
    receipt=read(dc.with_suffix('.jsonlog'))
    assert sha256(dc.read_bytes()).hexdigest()==receipt['sha256']
    result={k:receipt[k] for k in ('url','sha256')}
    result['probes']=[]
    linework={}
    for r in read(dc):
        if r['feat_type']=='Mapped_St':
            linework.setdefault(r['street_nm'],[]).append(
                transform(shape(r['the_geom']),axis.transform,interleaved=False))
    streets={k:union_all(parts) for k,parts in linework.items()}

    def loc(x,y):
        return Point(*display.transform(a+(c-a)*x/768,d-(d-b)*y/768))

    for i,(s1,s2,x,y) in enumerate(reads[slug]):
        p=loc(x,y)
        row=dict(pixel=[x,y],six_px_m=round(max(loc(x+6,y).distance(p),loc(x,y+6).distance(p)),2))
        result['probes'].append(row)

        def measure(s,t):
            g=streets[s].intersection(streets[t])
            out=dict(streets=[s,t],type=g.geom_type)
            if g.is_empty:
                out.update(type='no crossing in query')
            elif g.geom_type=='Point':
                out.update(east_m=round(p.x-g.x,2),north_m=round(p.y-g.y,2),distance_m=round(p.distance(g),2))
            return out

        row['first']=measure(s1,s2)
        if code=='BK':
            row['post_hoc']=measure(*alternate[i])
    return result


print(json.dumps({'charlotte_st':check('charlotte_st','BX'),'eastern_pkwy':check('eastern_pkwy','BK')},indent=2))
