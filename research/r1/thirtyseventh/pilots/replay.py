"""Offline exact-key citation and optical tests. Python Pillow + NumPy."""
import csv, io, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

D=Path(__file__).resolve().parent
S=Path('/workspace/scratch')
Q=S.parent/'ChronoNYC-R1AJ/QA'
def sha(b):
    return hashlib.sha256(b).hexdigest()
def write(name,body):
    if '--record' in sys.argv:
        (D/name).write_bytes(body)
    assert (D/name).read_bytes()==body,name
def document(name,obj):
    write(name+'.json',(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode())
def table(name,header,rows):
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow(header.split())
    w.writerows(rows)
    write(name+'.csv',s.getvalue().encode())
def read(p):
    return json.loads(p.read_bytes())
reg=Q/'registry/observations.csv'
assert sha(reg.read_bytes())=='ea5f7ea6affcf7d2268a7ecc59d409ef08ae30aab833e736d42b4357d3cb4a3c'
assert sha((D/'marks.json').read_bytes())=='364bd6639760f414b037270525b808ef6b475950522322302b297a9efd04abaa'
assert sha((D/'design.json').read_bytes())=='99931e4874aef4674c6e4893332aa2c906a4ec0db129a185462682850b8950c2'
items=list(csv.DictReader(io.StringIO(reg.read_text())))
old={code:[r for r in items if r['id'].startswith(code+'/')] for code in ['BX','BK']}
records={}
def pin(key,record,path):
    b=path.read_bytes()
    if path.suffix=='.gz':
        b=gzip.decompress(b)
    assert sha(b)==record['sha256'],key
    records[key]=dict(record,private_path=str(path.relative_to(S)),public=False)
base=S/'ak-pilots'
for log in sorted(base.glob('*.log')):
    pin(log.stem,read(log),log.with_suffix('.gz'))
for folder,keys,suffix in [
    ('r1u-archives','bxc-n216.jpg bxn-n103.jpg bxn_djvu.txt','.log'),
    ('r1j-pilots','img4-139 img4-140','.jsonlog'),
    ('r1ad-pilots','105-674 106-51','.jsonlog'),
    ('r1ae-pilots','lot267 lot271 lot272 mk48','.jsonlog'),
    ('r1af-pilots','tree17 tree22 tree23','.jsonlog'),
    ('r1w-bk','park96-n38.jpg park96-n40.jpg park96-n5.jpg park95-n16.jpg','.log')]:
    for k in keys.split():
        pin(k,read(S/folder/(k+suffix)),S/folder/k)
for r in read(S/'r1aa-pilots/civic.json'):
    if r['id'] in ('pe','jobs'):
        pin(r['id'],r,S/'r1aa-pilots'/r['id'])
document('receipts',records)
def links(key,refs):
    for ref in refs.split(';'):
        k,locator=ref.split(':',1)
        r=records[k]
        assert r.get('http',r.get('status'))==200
        yield [*key,r['url'],locator,r['sha256']]
review,scope,trace,legacy=[],[],[],[]
for line in (D/'new.psv').read_text().splitlines():
    code,note,limit,check,kind,reason,refs=line.split('|')
    review.append([code,note,'R1AK_PILOTS.md',limit,check,'open'])
    scope.append([code,note,kind,reason])
    trace.extend(links((code,note),refs))
for line in (D/'earlier.psv').read_text().splitlines():
    ix,refs=line.split('|')
    obs=old[ix[:2]][int(ix[2:])]
    legacy.extend(links((obs['id'],obs['observation']),refs))
assert len({tuple(r[:2]) for r in legacy})==27
header='id observation url locator sha256'
table('review','id observation report limit next_check status',review)
table('scope','id observation scope reason',scope)
table('trace',header,trace)
table('legacy',header,legacy)

marks=read(D/'marks.json')
b=(base/'rand1895.jpg').read_bytes()
assert sha(b)==records[marks['source']]['sha256']
a=np.array(Image.open(io.BytesIO(b)).transpose(Image.Transpose.ROTATE_90).convert('L'),dtype=float)
assert a.shape==(2494,1861)
t=marks['transverse_test']
l,i,j,r=t['flank_plus_return']
challenge={d:[(j-i-2*d)/(r-l+2*d),(j-i+2*d)/(r-l-2*d)] for d in t['minimum_perturb_px']}
# Horizontal intensity peak within each marked position ±14 px, 5-row by 7-column mean.
# Compare each to immediately adjacent mid-bay samples, without updating any marks.
stats=[]
for xs,limits in zip(marks['shaft_x'],t['brighter_shaft_search']):
    rows=[]
    for y in t['check_y']:
        p=np.convolve(a[y-2:y+3].mean(0),np.ones(7)/7,'same')
        peaks=[int(np.argmax(p[x-14:x+15]))+x-14 for x in xs]
        restricted=[]
        for x in xs:
            lo=max(limits[0],x-14)
            hi=min(x+14,limits[1])
            restricted.append(int(np.argmax(p[lo:hi+1]))+lo)
        mids=[(x+z)//2 for x,z in zip(xs,xs[1:])]
        delta=[round(float(min(p[x],p[z])-p[m]),2) for x,z,m in zip(xs,xs[1:],mids)]
        rows.append(dict(y=y,peaks=peaks,within=restricted,bay_delta=delta))
    stats.append(rows)
frames={}
for folder,names in [('facade',['1280-1892-0','1280-1892-2','1280-1901-1']),('areas',['charlotte_st-'+p for p in ('1924-1924','1924-2026','1951-2026','2024-2026')])]:
    for name in names:
        frame=folder+'/'+name+('.png' if folder=='facade' else '.jpg')
        frames[frame]=sha((Q/'final'/frame).read_bytes())
result=dict(facade=stats,frames=frames,returns=[b-a for a,b in t['returns']],widths=[i-l,j-i,r-j],
    projected_gap=(j-i)/(r-l),stress=challenge,accepted=False,public=False)
document('results',result)
print(len(records),len(review),len(trace),len(legacy),stats)
