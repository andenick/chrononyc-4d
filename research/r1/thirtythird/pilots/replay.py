"""Offline source and field check. Test assumptions without fitting scene geometry."""
from pathlib import Path
import hashlib, math, json, csv, sys
D=Path(__file__).resolve().parent
S=Path(sys.argv[1]).resolve()
def pin(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_text())
def rows(p):
    return list(csv.DictReader(p.open()))
assert pin(D/'design.json')=='6e95340e77b7ce6e6b5ff5975c1bfb803f5def23ecbff7b32719a70a012f5ae8'
design=read(D/'design.json')
q=Path(design['root'])
for f,h in design['pins'].items():
    assert pin(q/f)==h
sources=read(D/'receipts.json')
for r in sources:
    if r['sha256']:
        assert pin(S/r.get('path',r['id']))==r['sha256']
assert 'xe30' in (S.parent/'r1c-bx/T108').read_text().splitlines()[122329]
review,trace=rows(D/'review.csv'),rows(D/'trace.csv')
assert len(review)==len(trace)==len(set(x['id'] for x in review))
for r,t in zip(review,trace):
    assert all(r[k]==t[k] for k in ('id','observation')) and r['status']=='open'
    assert t['locator'] and t['sha256'] and any(all(t[k]==s[k] for k in ('sha256','url')) for s in sources)
matrix={m['id']:m for m in rows(q/'registry/matrix.csv')}
new=[r['id'] for r in review if int(matrix[r['id']]['R1T_through_R1AF_observations'])==0]
counts={}
for section,key,prefix in [('field-c','frames',('1280-BX','1280-BK','320-BK','320-BX','390-BK','390-BX')),('areas-c','items',('charlotte_st','eastern_pkwy'))]:
    data=read(q/section/'report.json')
    assert not data['errors']
    counts[section]=0
    for name,v in data[key].items():
        if not name.startswith(prefix):
            continue
        f=name if name.endswith('.jpg') else name+'.jpg'
        assert pin(q/section/f)==v['sha256']
        if section=='areas-c':
            assert v['state']['displayedYear']==f.split('-')[1]
            assert (v['state']['selection']=='visible')==(f.startswith('charlotte_st') and f.endswith('2026.jpg'))
        counts[section]+=1
assert counts=={'areas-c':10,'field-c':70}
# Verify all captures bytewise. Keep both sets of reserve images out of visual comparison.
names=read(q/'field-c/report.json')['frames']
assert sum('reserve' in f.lower() for f in names)==10
assert all('reserve' not in r['url'] for r in trace)

# 1915 lot267/271/272 and 1916 mort233 cross-checked against v107 and tx1.
def traverse(decimal=False,east=50):
    def ft(f,i):
        return (f+i/12) if not decimal else float(str(f)+'.'+str(i))
    baseline=ft(701,10)-550
    outer=ft(276,3)
    frontage=ft(70,2)
    corner=ft(54,3)
    dy=ft(107,3)-ft(47,8)
    # Assume orthogonal directions except SE and SW and straight lines.
    # With a ft east and b ft south on first leg, the sum of squares of
    # the components of the return increases strictly with a on [0,43].
    def length(a):
        return math.hypot(a+east,dy-math.sqrt(43*43-a*a))
    lo,hi=0,43
    assert length(lo)<frontage<length(hi)
    for _ in range(60):
        a=(lo+hi)/2
        if length(a)<frontage:
            lo=a
        else:
            hi=a
    b=math.sqrt(43*43-a*a)
    assert abs(length(a)-frontage)<1e-9
    x=43/math.sqrt(2)
    return dict(frontage_ft=[baseline,frontage,corner],total_ft=outer,
        chain_excess_ft=baseline+frontage+corner-outer,
        equal_diagonals_misclosure_ft=math.hypot(x+east-frontage/math.sqrt(2),dy-x-frontage/math.sqrt(2)),
        solved_SE_degrees_south_of_east=math.degrees(math.atan2(b,a)),
        solved_SW_degrees_south_of_west=math.degrees(math.atan2(dy-b,a+east)),
        corner_chord_minus_call_ft=math.hypot(54,ft(111,9)-ft(107,3))-corner)
primary=traverse()
assert abs(primary['chain_excess_ft'])<1e-8 and abs(traverse(True)['chain_excess_ft'])>.5
print(json.dumps(dict(public=False,approved=False,pinned=counts,sources=len(sources),new_question_ids=new,
    feet_inches=primary,decimal=traverse(True),misread_east=traverse(east=30)),indent=2))
