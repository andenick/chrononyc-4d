"""Replay offline. The optional --record flag regenerates only this folder's derived receipts."""
import csv, gzip, io, json, sys
from pathlib import Path
from hashlib import sha256
from PIL import Image

D=Path(__file__).resolve().parent
ROOT=D.parents[3]
S=Path('/workspace/scratch')
Q=S.parent/'ChronoNYC-R1AK/QA/final/areas'
Y=ROOT/'research/r1/twentyfifth/pilots'
def sha(b): return sha256(b).hexdigest()
def obj(path): return json.loads(path.read_bytes())
def preserve(path,data):
    if '--record' in sys.argv:
        path.write_bytes(data)
    assert path.read_bytes()==data,path
def table(name,header,rows):
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(header.split())
    writer.writerows(rows)
    preserve(D/name,out.getvalue().encode())

if '--record' in sys.argv:
    inputs={p.stem:obj(p) for p in sorted((S/'al-pilots').glob('*.json'))}
    for path in [*(S/'r1y-pilots').glob('*.jpg'),*Q.glob('charlotte*.jpg'),*Q.glob('eastern*.jpg')]:
        inputs[path.stem]=dict(private_path=str(path.relative_to(S.parent)),public=False,
                               sha256=sha(path.read_bytes()),bytes=path.stat().st_size)
    preserve(D/'receipts.json',(json.dumps(inputs,indent=2,sort_keys=True)+'\n').encode())
records=obj(D/'receipts.json')
for k,r in records.items():
    path=(S if 'url' in r else S.parent)/r['private_path']
    b=path.read_bytes()
    if path.suffix=='.gz': b=gzip.decompress(b)
    assert sha(b)==r['sha256'] and len(b)==r['bytes'] and not r['public']
    if path.suffix=='.jpg': Image.open(io.BytesIO(b)).verify()
    if path.parent==Q: assert obj(Q/'report.json')['items'][path.name]['sha256']==sha(b)
queue=list(csv.DictReader((ROOT/'research/r1/thirtyseventh/queue.csv').open()))
review=[]; scope=[]; trace=[]; legacy=[]
for line in (D/'observations.psv').read_text().splitlines():
    cell,text,limit,nxt,kind,why,*citations=line.split('|')
    assert cell in {r['id'] for r in queue if r['need']=='first inquiry'}
    review.append([cell,text,'R1AL_PILOTS.md',limit,nxt,'open'])
    scope.append([cell,text,kind,why])
    assert citations and kind in ('district','unresolved')
    for c in citations:
        k,where=c.split(':')
        r=records[k]
        assert r['status']==200 and r['private_path'].endswith('.jpg')
        trace.append([cell,text,r['url'],where,r['sha256']])
# Locator ordering is the original queue order. Require row tokens to prevent accidental swaps.
targets=[
('1565 tenement','BX centroid_distance_live_1565 / 1565_tenement_1924 and images / 1924', '1565_tenement_1924 1924'),
('1951 bright','BX images / 1951 and geometries / bldg_bx_charlotte_1565_tenement_1924','1565_tenement_1924 1951'),
('1977 ruin','BX geometries / bldg_bx_charlotte_1565_ruin_1977 / other_intersections',''),
('Tan roof','BX images / 1996 and geometries / bldg_bx_b2977_2088011','2088011 1996'),
('School BIN','BX bristow_school_clearance',''),
('2117970 has','BX 9306 / observations / 2117970 / 0 and images / 2024','2117970 2024'),
('Main 2088011','BX 9306 / observations / 2088011 and 2117978 / 0 / first_p50_p95_relative',''),
('2127567 local','BX 9306 / observations / 2127567 / 0 and 20',''),
('Live 2010282','BX 9306 and 4920 / observations / 2010282 and 1565_ranch_1985 / 0',''),
('Reservoir rectangle','BK images / 1924 and geometries / bldg_bk_mt_prospect_reservoir_1856','mt_prospect_reservoir_1856 1924'),
('1924 columns','BK columns / intervals and images / 1924','gap_mckim_columns_1901 1924'),
('Bailey basin','BK parks70_to_proxy_edge and images / 1951','gap_bailey_fountain_1932 1951'),
('Blue teardrop','BK parks70_to_proxy_edge and images / 1996','gap_bailey_fountain_1932 1996'),
('Reservoir proxy','BK 9306 / observations / mt_prospect_reservoir_1856 / 0 / ground_p90_p10',''),
('No first return','BK 9306 / observations / base1 and base6 / 0 / first_over_4m','')]
older=[r for r in queue if r['report']=='R1Y_PILOTS.md']
def attach(file,where):
    file=Y/file
    legacy.append([row['id'],row['observation'],str(file.relative_to(ROOT)),where,sha(file.read_bytes())])
for row,(token,locator,image) in zip(older,targets,strict=True):
    assert row['observation'].startswith(token)
    attach('results.json',locator)
    if image:
        uid,year=image.split()
        assert uid in records
        rows=[r for r in csv.DictReader((Y/'final.csv').open()) if r['uid'].endswith(uid) and r['year']==year and r['mode']=='held']
        assert len(rows)==1
        attach('final.csv',rows[0]['uid']+' held '+year+' source comparison and edge checks')
y=obj(Y/'results.json')
assert y['BK']['parks70_to_proxy_edge']==8.98 and y['BX']['bristow_school_clearance']==9.046
assert sorted(y['BX']['geometries']['bldg_bx_charlotte_1565_ruin_1977']['other_intersections'].values())==[107.814,240.85]
assert all(y['BK']['9306']['observations'][k]['0']['first_over_4m']==0 for k in ('base1','base6'))
A=ROOT/'research/r1/twentythird/areas'
receipts={r.get("key",r.get("id")):r for r in obj(A/'receipts.json')}
bx=[r for r in queue if r['report']=='R1W_AREAS.md' and r['id'].startswith("BX/")]
assert len(bx)==4
for row in bx:
    tag=row['id']
    if tag in ['BX/E06/T04','BX/E10/T05']:
        key,where=('v310','p300 lower right Schools and Colleges, Crotona Park E, plan 470') if tag=='BX/E06/T04' else ('NOW','BIN 2009865 filing X00679970-I1 on 2022-02-15')
        r=receipts[key]
        assert sha((S/r['file']).read_bytes())==r['sha256']
        legacy.append([tag,row['observation'],r['url'],where,r['sha256']])
    else:
        for name in ('checks.json','picks.json'):
            where='BX1 and BX2' if tag.endswith('T12') else 'BX3 and BX4 versus BX1 and BX2'
            legacy.append([tag,row['observation'],str((A/name).relative_to(ROOT)),where+' in '+name,sha((A/name).read_bytes())])
assert [p['length_m'] for p in obj(A/'checks.json')['sites']['BX']['picks']]==[34.18,39.0,18.23,23.07]
table('review.csv' ,'id observation report limit next_check status',review)
table('scope.csv','id observation scope reason',scope)
for name,rows in [('trace.csv',trace),('legacy.csv',legacy)]:
    table(name,'id observation url locator sha256',rows)
print(len(records),len(review),len(trace),len(older)+len(bx),len(legacy))
