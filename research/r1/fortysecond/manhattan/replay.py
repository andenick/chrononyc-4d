"""Read-only frontage comparison. Arguments: R1AO restore root, scan directory, optional raw response cache."""
import csv,json,hashlib,math,sys,itertools
from pathlib import Path
from PIL import Image
d=Path(__file__).resolve().parent
base,s=map(Path,sys.argv[1:3])
qa=base/'Evidence/QA'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def rows(k):
    with (d/(k+'.csv')).open(newline='')as f:return list(csv.DictReader(f))
old=read(d.parents[1]/'fortyfirst/verification.json')
raw=read(d/'receipts.json')
if len(sys.argv)>3:
    for k,r in raw.items():
        if r['sha256']:assert sha(Path(sys.argv[3])/k)==r['sha256']
def keys(name):return {(r['id'],r['observation'])for r in rows(name)}
assert keys('review')==keys('scope')==keys('trace') and all(r['status']=='open' for r in rows('review'))
for t in rows('trace'):
    assert any(r['url']==t['url']and r['sha256']==t['sha256']for r in raw.values())
    assert sha(s/(t['sha256']+'.jpg'))==t['sha256']
assert Image.open(s/(raw['hyden145w1050']['sha256']+'.jpg')).size==(1932,3039)
path='review/union_square/scene.json'
scene=base/'apps/viewer'/path
assert sha(scene)==old['assets'][path]
item=next(r for r in read(scene)['records']if r.get('bin')=='1017788')
assert item['built']==1907 and item['bbl']=='1008710001'
line=item['parts'][0][0]
modern=[line[i] for i in (9,6,0)]

scans={s/(t['sha256']+'.jpg')for t in rows('trace')}
assert len(scans)==9 and sum(p.stat().st_size for p in scans)==1860104
assert len(rows('trace'))==17 and len(keys('review'))==len(rows('review'))==len(rows('scope'))==9
for p in scans:
    assert sha(p)==p.stem
    with Image.open(p)as im:
        assert im.format=='JPEG'
        im.load()
assert read(scene)['registration_accepted'] is False
# Manually read Hyde plate 112 in JPEG pixels after one CCW quarter-turn.
a,b,c=(1019,1102),(1019,1150),(1248,1471)
for dy in (0,-6,6):
    k=(b[0],b[1]+dy)
    print('Hyde vertical shift',dy,math.dist(a,k)/(math.dist(a,k)+math.dist(k,c)))
print('Bank frontage',modern[:2],math.dist(*modern[:2]))
measured={}
for folder,fn in [('areas','items')]:
    p=qa/folder/'report.json';r=read(p)
    assert sha(p)==old['captures'][folder]['report'] and r['index']==old['assets']['index.html']
    for k,obj in r[fn].items():
        if 'union_square' not in k:continue
        pic=p.parent/(k if k.endswith('.jpg') else k+'.jpg')
        assert sha(pic)==obj['sha256']
        assert not r['errors']
        im=Image.open(pic).convert('RGB');assert im.size==(1280,840)
        state=obj['state'];assert state['selection']=='withheld'
        camera=json.loads(state['camera']);A=camera['projection'];x,y,_=camera['target']
        def project(X,Y):return (466+466*A[0]*(X-x),453-387*A[5]*(Y-y))
        assert state['wipe']=='0,466,932'
        a,b,c=map(lambda p:project(*p),modern)
        def cyan(x,y):
            rr,g,bb=im.getpixel((int(x),int(y)))
            return min(g,bb)-rr>=24
        def count(off):
            return sum(any(cyan(a[0]+i*(b[0]-a[0])/20,a[1]+i*(b[1]-a[1])/20+off+dx)for dx in range(-2,3))for i in range(1,20))
        measured[k]=(count(0),count(-15),count(15))
        print(k,'predicted',*(tuple(round(i,1) for i in p)for p in [a,b,c]),'on,-15,+15',*measured[k])

assert len(measured)==5
assert measured=={'union_square-'+k+'.jpg':v for k,v in {
    '1924-1924':(0,0,0),'1924-2026':(19,0,0),'1951-2026':(19,0,0),
    '1996-2026':(3,0,0),'2024-2026':(19,7,5)}.items()}
