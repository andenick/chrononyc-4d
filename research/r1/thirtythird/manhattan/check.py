"""Verify the bounded private R1AG collection and captured field comparisons."""
import json, gzip, hashlib, sys
from pathlib import Path
D=Path('/workspace/scratch/r1ag-manhattan')
Q=D.parents[1]/'ChronoNYC-R1AF/QA'
out=Path(__file__).with_name('receipts.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
rows=[]
for p in sorted(D.glob('*.log')):
    r=read(p)
    assert sha(gzip.decompress(p.with_suffix('.gz').read_bytes()))==r['sha256'],p
    rows.append(r)
for p in sorted(D.glob('*.read')):
    r=read(p)
    assert sha((D/r['id']).read_bytes())==r['private_preview_sha256']
    if p.stem=="witt.s30":
        raw=p.with_suffix('.original.jpg')
        assert sha(raw.read_bytes())==r['sha256']
        r['private_original']=raw.name
    rows.append(r)
captures=[]
for name,pattern in [('areas-c','union_square*.jpg'),('field-c','*-MN-*.jpg')]:
    d=Q/name
    report=read(d/'report.json')
    for p in sorted(d.glob(pattern)):
        if name=='areas-c':
            entry=report['items'][p.name]
            state=entry['state']
            assert state['selection']=='withheld' and state['selectedId']=='6rrm-vxj9-1676-0'
        else:
            entry=report['frames'][p.stem]
            assert entry['site']=='Union Square' and entry['overflow']==0
        assert sha(p.read_bytes())==entry['sha256']
        captures.append(dict(file=str(p.relative_to(Q)),index=report['index'],sha256=entry['sha256']))
assert len(captures)==25

import math,itertools,csv
from shapely.geometry import Polygon
for p in sorted(D.glob('*.pdfrec')):
    r=read(p)
    assert sha(p.with_suffix('.txt').read_bytes())==r['text_sha']
    rows.append(r)
prior=D.parent/'r1af-manhattan'
jr=read(prior/'jenk2.s266.read')
assert sha((prior/'jenk2.s266.original.jpg').read_bytes())==jr['sha256']
rows.append(jr)
app=D.parent/'r1af/a/pack/review/union_square'
s=read(app/'scene.json')
a=s['images']['1924']
assert s['crs']==32618 and not s['registration_accepted']
assert sha((app/'1924.webp').read_bytes())==a['sha256']
x0,y0,x1,y1=s['box']
w,h=a['size']
def pos(c,r):return complex(x0+c*(x1-x0)/w,y1-r*(y1-y0)/h)
def pair(z):return [round(z.real,4),round(z.imag,4)]
def unit(z):return z/abs(z)
def xy(id):return [complex(*p) for p in next(r for r in s['records'] if r.get('bin')==id)['parts'][0][0]]
l,d=xy('1016063'),xy('1016085')
dec=(d[2]+d[1])/2
cl,cd=[complex(*Polygon(list(map(pair,q))).centroid.coords[0]) for q in [l,d]]
pts={'SW':pos(500,937),'SE':pos(731,1039)}
for r in s['records']:
    if r['id'] in ('6rrm-vxj9-913-0','6rrm-vxj9-884-0'):
        pts[r['name']]=complex(*r['point'])
def sweep(z):
    return [pos(500+i,937+j) for i,j in itertools.product([-12,0,12],repeat=2)] if z==pts['SW'] else [z]
def bounds(vals):return [round(f(vals),3) for f in (min,max)]
axes={}
for name,p,q in [('lincoln',l[5],l[3]),('decker',d[2],d[1]),('centroids',cl,cd)]:
    u=unit(q-p)
    axes[name]=dict(gridNorth_deg=90-math.degrees(math.atan2(u.imag,u.real)),origin=pair(p),
        offsets={n:bounds([-((v-p)/u).imag for v in sweep(z)]) for n,z in pts.items()})
u=unit(l[3]-l[5])
eyes=[pts['SW']-u*dist-1j*u*right for dist,right in itertools.product([25,30,35],[5,10,15])]
angles={n:bounds([math.degrees(math.atan2(z.imag,z.real)) for eye in eyes for v in sweep(pt) for z in [(v-eye)/(dec-eye)]]) for n,pt in pts.items()}
def angle(z):return math.degrees(math.atan2(z.imag,z.real))
nominal=angle((pts['SW']-eyes[4])/(dec-eyes[4]))
def local(k):return json.loads(gzip.decompress((D/(k+'.gz')).read_bytes()))
assert any(r['lpc_lpnumb']=='LP-01538' and r['block']=='844' and '846' in r['lpc_sitede'] for r in local('b1'))
assert '844, Lot 19' in (D/'union.txt').read_text()
assert local('totals')[0]=={'event_type':'Special Event','event_location':'Union Square Park: North Plaza','rows':'229'}
assert any(r['event_location']=='Union Square Park: Center Lawn' and r['rows']=='2' for r in local('totals'))
print('nominal',nominal)
obj=dict(nominal=nominal,design=[sha(out.with_name(p).read_bytes()) for p in ('design.json','control.json')],sources=rows,captures=captures,
 scene_sha256=sha((app/'scene.json').read_bytes()),aerial=a,axes=axes,points={k:pair(v) for k,v in pts.items()},
 eye=pair(eyes[4]),front=pair(dec),left_angles_deg=angles)
print(axes,angles,pair(eyes[4]),obj['points'])
if '--record' in sys.argv:out.write_text(json.dumps(obj,indent=1)+'\n')
assert read(out)==obj
if out.with_name('trace.csv').exists():
    with out.with_name('review.csv').open() as f:review=list(csv.DictReader(f))
    with out.with_name('trace.csv').open() as f:trace=list(csv.DictReader(f))
    assert len(review)==len(trace)
    for i,t in zip(review,trace):
        assert i['id']==t['id'] and i['observation']==t['observation'] and i['status']=='open'
        assert any(t['url']==r['url'] and t['sha256']==r['sha256'] for r in rows)
    print(len(rows),'receipts',len(captures),'frames',len(review),'traces')
def phrase(key,begin,end,*terms):
    lines=gzip.decompress((D/(key+'.txt.gz')).read_bytes()).decode().split('\n')
    data=' '.join(' '.join(lines[begin-1:end]).lower().split())
    assert all(term in data for term in terms),key
phrase('earlyhotel',64,114,'1864','rooms of the union league club','breakfast')
phrase('massmtg',34,39,'1862')
phrase('massmtg',772,777,'everett house','band','artillery')
assert 'four bays' in (D/'lincoln.txt').read_text()
assert 'one "N" is missing' in (D/'union.txt').read_text()
