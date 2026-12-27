"""Read-only frontage comparison. Arguments: R1AM restore root, scan directory, optional raw response cache."""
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
old=read(d.parents[1]/'thirtyninth/verification.json')
raw=read(d/'receipts.json')
if len(sys.argv)>3:
    for k,r in raw.items():
        if r['sha256']:assert sha(Path(sys.argv[3])/k)==r['sha256']
def keys(name):return {(r['id'],r['observation'])for r in rows(name)}
assert keys('review')==keys('scope')==keys('trace') and all(r['status']=='open' for r in rows('review'))
for t in rows('trace'):
    assert any(r['url']==t['url']and r['sha256']==t['sha256']for r in raw.values())
    assert sha(s/(t['sha256']+'.jpg'))==t['sha256']
assert Image.open(s/(raw['v28']['sha256']+'.jpg')).size==(2400,2800)
path='review/union_square/scene.json'
scene=base/'apps/viewer'/path
assert sha(scene)==old['assets'][path]
item=next(r for r in read(scene)['records']if r.get('bin')=='1083247')
assert item['built']==1988
line=item['parts'][0][0]
modern=[line[i] for i in (14,11,7)]
# n28 upper-left pixels, 15th to 14th. Ruler 0 to 300 feet.
picks=[[555,1157],[555,1241],[780,1546]]
def metrics(pts,scale=1):
    a,b,c=pts
    u,v=math.dist(a,b),math.dist(b,c)
    return [round(x,3)for x in (u*scale,v*scale,u/(u+v),math.degrees(math.acos((math.dist(a,c)**2-u*u-v*v)/(2*u*v))))]
print('1853',metrics(picks,300*.3048/571),'modern',metrics(modern))
points=picks
cases=[metrics([[x+dx,y+dy]for (x,y),(dx,dy) in zip(points,shift)])for shift in itertools.product(list(itertools.product((-3,0,3),repeat=2)),repeat=3)]
print('729 choices',[(min(c),max(c)) for c in list(zip(*cases))[2:]])
measured={}
for folder,fn in [('areas','items'),('routes','frames'),('shelf','frames')]:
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
            return sum(any(cyan(b[0]+i*(c[0]-b[0])/100+off+dx,b[1]+i*(c[1]-b[1])/100)for dx in range(-2,3))for i in range(1,100))
        measured[k]=(count(0),count(-15),count(15))
        print(k,'predicted',*(tuple(round(i,1) for i in p)for p in [a,b,c]),'on,-15,+15',*measured[k])

# Challenge the recorded results on these exact saved files.
expected={'1924-1924':(0,0,0),'1924-2026':(99,0,0),'1951-2026':(99,0,0),
          '1996-2026':(99,0,0),'2024-2026':(99,0,1)}
assert measured=={'union_square-'+k+'.jpg':v for k,v in expected.items()}
