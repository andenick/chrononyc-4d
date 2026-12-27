"""Read-only frontage comparison. Arguments: R1AN restore root, scan directory, optional raw response cache."""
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
old=read(d.parents[1]/'fortieth/verification.json')
raw=read(d/'receipts.json')
if len(sys.argv)>3:
    for k,r in raw.items():
        if r['sha256']:assert sha(Path(sys.argv[3])/k)==r['sha256']
def keys(name):return {(r['id'],r['observation'])for r in rows(name)}
assert keys('review')==keys('scope')==keys('trace') and all(r['status']=='open' for r in rows('review'))
for t in rows('trace'):
    assert any(r['url']==t['url']and r['sha256']==t['sha256']for r in raw.values())
    assert sha(s/(t['sha256']+'.jpg'))==t['sha256']
assert Image.open(s/(raw['pold']['sha256']+'.jpg')).size==(2400,2800)
path='review/union_square/scene.json'
scene=base/'apps/viewer'/path
assert sha(scene)==old['assets'][path]
item=next(r for r in read(scene)['records']if r.get('bin')=='1083247')
assert item['built']==1988
line=item['parts'][0][0]
modern=[line[i] for i in (14,11,7)]

scans={s/(t['sha256']+'.jpg')for t in rows('trace')}
assert len(scans)==11 and sum(p.stat().st_size for p in scans)==2324027
assert len(rows('trace'))==20 and len(keys('review'))==len(rows('review'))==len(rows('scope'))==9
for p in scans:
    assert sha(p)==p.stem
    with Image.open(p)as im:
        assert im.format=='JPEG'
        im.load()
assert read(scene)['registration_accepted'] is False
# Unregistered pixels from upper left. North end, turn, south end, held-out midpoint of no.6.
picks={'pold':((555,1157),(555,1241),(780,1546),(709.5,1448.5)),
       'a22_1300':((1544,1450),(1544,1466),(1605,1555),(1586.5,1527))}
def measure(a,b,c,m):
    u=math.dist(a,b)
    v=math.dist(b,c)
    t=sum((mm-bb)*(cc-bb) for mm,bb,cc in zip(m,b,c))/v
    return u/(u+v),(u+t)/(u+v)
current=measure(*modern,modern[-1])[0]
print('1988 short fraction',current)
for k,points in picks.items():
    with Image.open(s/(raw[k]['sha256']+'.jpg'))as im:
        assert im.size=={'pold':(2400,2800),'a22_1300':(2451,1684)}[k]
    results=[measure(*[(x+dx,y+dy)for (x,y),(dx,dy) in zip(points,deltas)])
             for deltas in itertools.product(list(itertools.product((-3,0,3),repeat=2)),repeat=4)]
    print(k,measure(*points),len(results),[(min(c),max(c)) for c in zip(*results)])
    if k=='pold':assert min(t[0]for t in results)>current
measured={}
for folder,fn in [('areas','items'),('routes','frames')]:
    p=qa/folder/'report.json';r=read(p)
    assert sha(p)==old['captures'][folder]['report'] and r['index']==old['viewer']
    for k,obj in r[fn].items():
        if 'union_square' not in k:continue
        pic=p.parent/(k if k.endswith('.jpg') else k+'.jpg')
        assert sha(pic)==obj['sha256']
        if folder!='areas':continue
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
            return sum(any(cyan(a[0]+i*(b[0]-a[0])/20+off+dx,a[1]+i*(b[1]-a[1])/20)for dx in range(-2,3))for i in range(1,20))
        measured[k]=(count(0),count(-15),count(15))
        print(k,'predicted',*(tuple(round(i,1) for i in p)for p in [a,b,c]),'on,-15,+15',*measured[k])

assert measured=={'union_square-'+k+'.jpg':v for k,v in {
    '1924-1924':(0,0,0),'1924-2026':(19,0,4),'1951-2026':(19,0,4),
    '1996-2026':(19,0,3),'2024-2026':(19,0,5)}.items()}
