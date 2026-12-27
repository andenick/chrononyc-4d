"""Independent Q12, Q14 and Q16 height tests. Replay only, no writes to source caches."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timedelta
import csv
import json
import sys

import laspy
import numpy as np
import shapely as sh
from shapely.affinity import translate

HERE = Path(__file__).resolve().parent
Y = HERE.parents[1]/'twentyfifth/queens'
S = Path(sys.argv[1])
OUT = S/'r1z-qn'
pack = S/'r1y/viewer/pack/review/astoria_33_31'
scene = json.loads((pack/'scene.json').read_bytes())
origin = np.subtract(scene['extent'][:2],scene['box'][:2])
plan = json.loads((HERE/'design.json').read_bytes())
pins = json.loads((HERE/'nodes.json').read_bytes())
assert scene['crs']==32618 and not scene['public']
assert sha256((pack/"scene.json").read_bytes()).hexdigest()==json.loads((Y/"pins.json").read_bytes())["scene"]


def table(name):
    return list(csv.DictReader((Y/(name+'.csv')).read_text().splitlines()))


def write(name,data):
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def polygon(uid):
    item, = [a for a in scene['records'] if a['id']==uid]
    part, = item['parts']
    p=sh.Polygon(part[0],part[1:])
    assert p.is_valid
    return p


def day(gps):
    gps=float(gps)+1e9
    return (datetime(1980,1,6)+timedelta(seconds=gps-(18 if gps>=1167264018 else 16))).date().isoformat()


def read(code):
    out=[]
    for key,meta in pins.items():
        if code not in key:
            continue
        p=S/meta['cache']
        assert sha256(p.read_bytes()).hexdigest()==meta['sha256']
        if not key.startswith('L'):
            continue
        a=laspy.read(p)
        assert len(a.points)==meta['n']
        x,y=a.x-origin[0],a.y-origin[1]
        ok=((np.asarray(a.withheld)==0)&(np.asarray(a.z)>=-3)&(np.asarray(a.z)<=55)&
            (((x>=-130)&(x<=-82)&(y>=161)&(y<=205))|
             ((x>=167)&(x<=215)&(y>=-284)&(y<=-238))))
        out.append(np.column_stack([x,y,a.z,a.classification,a.return_number,a.gps_time,a.point_source_id])[ok])
    return np.concatenate(out)


cases={c['case']:c for c in table('cases') if c['case'] in plan['pairs']}
old={k:polygon(c['uid']) for k,c in cases.items()}
hits=[a for a in table('spatial') if a['case'] in cases]
current={a['bin']:polygon(a['id']) for a in hits}
assert [a['bin'] for a in hits]==sum(plan['pairs'].values(),[])
disks={k:sh.Point(x,y).buffer(r) for k,(x,y,r) in plan['control_disks'].items()}
buildings=[polygon(a['id']) for a in scene['records'] if a['kind']=='building' and len(a['parts'])==1]
assert all(not any(p.intersects(b) for b in buildings) for p in disks.values())


def mask(points,p):
    return sh.contains_xy(p,points[:,0],points[:,1])


def r(n):
    return round(float(n),4)


def q(z):
    if not len(z):
        return '','',''
    return tuple(map(r,np.percentile(z,[10,50,90])))


def collect(code,rows):
    points=read(code)
    ground=points[points[:,3]==2]
    first=points[points[:,4]==1]
    high=first[np.isin(first[:,3],[1,6])]
    for a in hits:
        b=a['bin']
        k=a['case']
        current_poly=current[b]
        overlap=old[k].intersection(current_poly)
        exterior=disks['Q12' if k=='Q12' else 'Q14_Q16']
        g=ground[mask(ground,current_poly.buffer(8))&~mask(ground,current_poly),2]
        alt=ground[mask(ground,exterior),2]
        assert len(g)>=30
        for name,p in [('shared',overlap.buffer(-1)),('shared15',overlap.buffer(-1.5)),
                       ('full',current_poly.buffer(-1)),('outside',exterior)]:
            group=first if name=='outside' else high
            sub=group[mask(group,p)]
            z=sub[:,2]
            p10,med,p90=q(z-np.median(g))
            rows.append(dict(source=code,case=k,bin=b,region=name,area=r(p.area),
                day_gps='|'.join(sorted({day(t) for t in sub[:,5]})),
                swaths='|'.join(map(str,np.unique(sub[:,6]).astype(int))),
                g_n=len(g),g50=r(np.median(g)),disk_n=len(alt),disk50=q(alt)[1],
                n=len(z),z50=q(z)[1],h10=p10,h50=med,h90=p90,
                disk_h50=q(z-np.median(alt))[1] if len(alt) else '',
                old_m=r(float(cases[k]['height_ft'])*.3048),current_m=r(float(a['roof_ft'])*.3048),
                primary_n_ok=len(z)>=30 and len(g)>=30,disk_n_ok=len(alt)>=30,accepted=False))


def shift():
    p,q=[current[k] for k in plan['pairs']['Q16']]
    line=p.boundary.intersection(q.boundary)
    a,b=np.array(line.coords)
    normal=np.array([a[1]-b[1],b[0]-a[0]])/line.length
    if np.dot(normal,np.subtract(q.centroid.coords[0],p.centroid.coords[0]))<0:
        normal=-normal
    rows=[]
    for amount in [-1,-.5,0,.5,1]:
        delta=amount*normal
        shifted=translate(old['Q16'],*delta)
        s,t=[shifted.intersection(g).area for g in (p,q)]
        rows.append(dict(shift=amount,dx=r(delta[0]),dy=r(delta[1]),area4538649=r(s),area4538648=r(t),
                         share4538649=r(s/shifted.area),share4538648=r(t/shifted.area),
                         lead_m2=r(s-t),accepted=False))
    return rows


if __name__=='__main__':
    write('shift',shift())
    rows=[]
    for code in ('4920','9306'):
        collect(code,rows)
        write('height',rows)
