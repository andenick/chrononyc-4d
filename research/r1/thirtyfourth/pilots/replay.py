"""Private offline check of R1AH pilot sources. No georeferencing or image fitting."""
from pathlib import Path
import csv, hashlib, json, sys, math

D=Path(__file__).resolve().parent
S=Path(sys.argv[1]).resolve()

def read(p):
    return json.loads(p.read_text())

def table(p):
    with p.open() as handle:
        return list(csv.DictReader(handle))

def pin(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

assert pin(D/'design.json')=='b5a791eaf3bca01761112a19725a429aa74f8201d0c03d9aaae8addd3cf2a216'
design=read(D/'design.json')
q=Path(design['root'])
for k,v in design['pins'].items():
    assert pin(q/k)==v
sources=read(D/'receipts.json')
successful={r['id']:r for r in sources if r['sha256']}
for k,r in successful.items():
    assert pin(S/r.get('path',k))==r['sha256'],k
photos=('lease895','parks169','bk13','bronx213')
for k in photos:
    assert pin(q/'references'/k)==successful[k]['sha256']
pairs={(r['url'],r['sha256']) for r in successful.values()}

def key(row):
    return row['id'],row['observation']

review=table(D/'review.csv')
old=table(q/'registry/observations.csv')
trace=table(D/'trace.csv')
legacy=table(D/'legacy.csv')
def bound(t,rows):
    return bool(t['sha256'] and t['locator'] and (t['url'],t['sha256']) in pairs
                and sum(key(t)==key(r) and r['status']=='open' for r in rows)==1)
assert len(trace)==len(review)==len(set(map(key,trace)))
assert all(bound(t,review) for t in trace) and all(bound(t,old) for t in legacy)
assert {successful[k]['sha256'] for k in photos}<={t['sha256'] for t in legacy}
assert not bound(dict(trace[0],sha256=trace[-1]['sha256']),review)
assert not bound(dict(trace[0],observation=trace[-1]['observation']),review)
for token,keys in [('1500 Boston Road is printed',['bronx213','105-674']),('1916 lease names 1510',['lease895','mort233'])]:
    assert {r['sha256'] for r in legacy if r['observation'].startswith(token)}=={successful[k]['sha256'] for k in keys}
matrix={m['id']:m for m in table(q/'registry/matrix.csv')}
new=[r['id'] for r in review if int(matrix[r['id']]['R1T_through_R1AG_observations'])==0]
count={}
for area,field,prefix in [('areas-c','items',('charlotte_st','eastern_pkwy')),
                          ('field-c','frames',tuple(f'{width}-{area}' for width in [320,390,1280] for area in ['BX','BK']))]:
    data=read(q/area/'report.json')
    assert not data['errors']
    count[area]=0
    for name,rec in data[field].items():
        if not name.startswith(prefix) or 'reserve' in name:continue
        f=name if name.endswith('.jpg') else name+'.jpg'
        assert pin(q/area/f)==rec['sha256']
        if area=='areas-c':
            assert rec['state']['displayedYear']==f.split('-')[1]
            assert (rec['state']['selection']=='visible')==(f.startswith('charlotte_st') and f.endswith('2026.jpg'))
        count[area]+=1
assert count['areas-c']==10 and count['field-c']>=16

# Hypothetical local tract axes, feet, origin at Wilkins baseline 550 ft.
# Straight diagonals except the first combined street edge. Experiment only.
ft=lambda f,i:f+i/12
P=ft(151,10)
assert abs(550+P-ft(701,10))<1e-8
assert abs(P+ft(70,2)+ft(54,3)-ft(276,3))<1e-8
assert 75000+40000+55000==170000
assert 100-4+50+54==200
# The 1506 leg is the one in the prior trial, solved without the 151.10 entry.
assert pin(D.parent.parent/'thirtythird/pilots/results.json')=='0b270ce9ca1cf23794120e3747f0a9b5fcb9fd12e2af8663a96acbd3c5982a81'
assert pin(D.parent.parent/'thirtysecond/pilots/results.json')=='b4c6e013befd22807e74b1affbb1245ce626336a2bb8b86752eb41c13e3e05e7'
r=read(D.parent.parent/'thirtythird/pilots/results.json')
def polygon_area(poly):
    return abs(sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]))/2)
def hypothesis(alpha):
    ang=math.radians(alpha)
    end=(96-43*math.cos(ang),25+ft(47,8)+43*math.sin(ang))
    chord=math.hypot(*end)
    simple=polygon_area([(0,0),end,(96,25+ft(47,8)),(96,25),(100,25),(100,0)])
    out=dict(end_ft=end,chord_ft=chord,arc_excess_ft=P-chord,
             chord_polygon_m2=simple*.3048**2)
    if chord<P:
        # Alternative N then NE at an unknown turn. Solve q + hypot(x,y-q) = P.
        x,y=end
        q=(P**2-chord**2)/(2*(P-y))
        assert 0<q<y and abs(q+math.hypot(x,y-q)-P)<1e-7
        out.update(north_ft=q,ne_ft=P-q,ne_degrees=math.degrees(math.atan2(y-q,x)),
                   broken_m2=(simple+q*x/2)*.3048**2)
        # One circular arc illustrates non-uniqueness. No curvature observed.
        lo,hi=0,math.pi
        for _ in range(70):
            a=(lo+hi)/2
            if 2*P*math.sin(a/2)/a>chord:lo=a
            else:hi=a
        radius=P/a
        segment=radius**2*(a-math.sin(a))/2
        out.update(arc_radius_ft=radius,area_examples_m2=[(simple+sign*segment)*.3048**2 for sign in [-1,1]])
    return out
primary=hypothesis(r['feet_inches']['solved_SE_degrees_south_of_east'])
negative=hypothesis(r['misread_east']['solved_SE_degrees_south_of_east'])
# y69map raw 4598 x 2920. Hand readings. 0 and 1500 ticks and center.
assert pin(S/'y69map')==successful['y69map']['sha256']
def dist(p,q):
    return math.hypot(p[0]-q[0],p[1]-q[1])
center=(3933,1728)
lengths=dict(center_diameter=dist((3890,1728),(3976,1728)),
             entrance_offset=dist(center,(3666,1728)),
             label_offset=dist(center,(3480,2092)))
# ±5 pixels at each endpoint, ±10 on span. No correction for paper distortion.
tests={k:[1500*(v-10)/670,1500*v/660,1500*(v+10)/650] for k,v in lengths.items()}
print(json.dumps(dict(approved=False,public=False,records=len(sources),verified=len(successful),
    hashes=count,observations=len(review),legacy_links=len(legacy),legacy_notes=len(set(map(key,legacy))),
    new=new,BX=dict(printed_ft=P,scenario=primary,ocr_counterexample=negative,
      modern_m2=read(D.parent.parent/'thirtysecond/pilots/results.json')['BX']['area_m2']),
    BK=dict(scale_1500_ft_px=660,track_radius_px=200*660/1500,plan_values_ft=tests)),indent=2))
