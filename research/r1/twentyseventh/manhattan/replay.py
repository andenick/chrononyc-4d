"""Private, offline. Replay absolute checks without fitting."""
from pathlib import Path
from hashlib import sha256
import json
import math
import sys

root = Path(sys.argv[1])
here = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_bytes())
digest = lambda p: sha256(p.read_bytes()).hexdigest()
scratch = root/'r1aa-manhattan'
prior = root/'r1z/c/pack'
files = sorted(scratch.glob('*.log'))
receipts = [read(p) for p in files]
for r in receipts:
    assert digest(scratch/r['id']) == r['sha256']
plate = read(here/'plates.json')[0]
assert digest(scratch/plate['id']) == plate['sha256']
atlas = read(root/'r1m-atlas/BR3-119.json')
assert digest(root/'r1m-atlas/BR3-119') == atlas['sha256']
scene = prior/'review/union_square/scene.json'
rows = [r for r in read(scene)['records'] if r.get('bbl')=='1008430039']
assert len(rows)==2
front = {}
for r in rows:
    p = r['parts'][0][0]
    a,b = p[:2] if r['kind']=='building' else p[-2:]
    w = math.dist(a,b)
    dx,dy = (b[0]-a[0])/w,(b[1]-a[1])/w
    depth = max((x-a[0])*dy-(y-a[1])*dx for x,y in p)
    front[r['bin']] = dict(width_m=round(w,3),depth_m=round(depth,3))
s = read(here/'survey.json')
for year in ['4920','9306']:
    t=s[year]
    for site in ['MN03','MN13','MN19']:
        assert t[site]['grade_n']>0
        for group in ('own','shared'):
            assert all(x['n']>=100 for x in t[site].get(group,[]))
    assert t['MN03']['z_abs'][1]-t['MN03']['grade']<31.39
    assert all(e['abs_median']>w['abs_median'] for w,e in zip(t['MN13']['shared'],t['MN19']['shared']))
qa=root/'r1aa/b/front'
browser=read(qa/'report.json')
for name,h in browser['files'].items():
    assert digest(qa/name)==h
record=dict(archive=receipts,atlas=atlas,review=browser,scene=digest(scene),
            viewer=digest(prior/'index.html'),front_m=front)
out=here/'receipts.json'
if '--record' in sys.argv:
    out.write_text(json.dumps(record,indent=2)+'\n')
else:
    assert read(out)==record
print(front)
