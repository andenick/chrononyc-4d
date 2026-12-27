"""From repo root, supply raw response, R1AL QA and public page folders."""
import csv, datetime, hashlib, json, math, sys
from pathlib import Path
from pyproj import Transformer
d=Path(__file__).resolve().parent
r,q,s=map(Path,sys.argv[1:])
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def key(row):return row['id'],row['observation']
for k,h in read(d/'design.json')['pins'].items():assert sha(Path(k))==h
o=d.parents[1]/'thirtyeighth'
cfg=read(o/'verification.json')
assert sha(q/'registry/observations.csv')==cfg['register']['observations.csv']
old=set(map(key,rows(q/'registry/observations.csv')))
obs=rows(d/'review.csv')
notes=set(map(key,obs))
assert len(notes)==len(obs) and not notes&old and all(x['status']=='open' for x in obs)
assert sorted(map(key,rows(d/'scope.csv')))==sorted(notes)
sources=read(d/'receipts.json')
for k,x in sources.items():
    if x['sha256']:assert sha(r/k)==x['sha256'],k
links=rows(d/'trace.csv')
assert set(map(key,links))==notes
up=rows(d/'upgrades.csv')
for x in up:
    assert key(x) in old and any(key(y)==key(x) and y['sha256']==x['previous'] for y in rows(o/'queens/trace.csv'))
pages=set()
for x in links+up:
    h=x['sha256']
    assert any(y['sha256']==h and y['url']==x['url'] for y in sources.values())
    if x['url'].endswith('.jpg'):
        assert sha(s/(h+'.jpg'))==h
        pages.add(h)
print(len(notes),len(links),len(up),len(pages))
for name,keys in [('areas',['1924-1924.jpg','1924-2026.jpg','1951-2026.jpg','1996-2026.jpg','2024-2026.jpg']),('shelf',['1280-zoom0','1280-zoom2']),('routes',['orbit'])]:
    sub='final/'+name
    p=q/sub/'report.json'
    assert sha(p)==cfg['captures'][sub]['report']
    report=read(p)
    assert report['index']==cfg['viewer']
    for tail in keys:
        k='astoria_33_31-'+tail
        h=report['items' if name=='areas' else 'frames'][k]['sha256']
        assert sha(q/sub/(k if k.endswith('.jpg')else k+'.jpg'))==h
def index(k):return {int(x['bin']):x for x in read(r/k)}
a,b,t=map(index,['hpdgeo','hpdnum','pt'])
assert len(a)==len(t)==6 and len(b)==7
for n,row in a.items():
    assert row==b[n]
    assert t[n]['base_bbl']=='4%05d%04d'%(int(row['block']),int(row['lot']))
tr=Transformer.from_crs(4326,32618,always_xy=True)
def xy(n):return tr.transform(*t[n]['the_geom']['coordinates'])
for n,m in [(4008898,4008899),(4009053,4009059)]:print(n,m,math.dist(xy(n),xy(m)))
for n in (4008898,4008899):
    assert round(sum(float(t[n][k])for k in ('ground_elevation','height_roof')),2)==76.64
assert datetime.date(1754,1,21).weekday()==0
