"""Local replay. Uses the existing predeclared R1AI register. No requests."""
import csv
import io
import math
import collections
from PIL import Image
from measure import D, S, stage, marks, replay, read, np, json, sys, hashlib, gzip

q=S.parent/'ChronoNYC-R1AI/QA'
reg=q/'registry/observations.csv'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(reg.read_bytes())=='e95ac7e8c78a7d229fe5bf19d4247e2975b214e7165bf6093987470526b966e9'
assert sha((D/'design.json').read_bytes())=='62e243af29d6c1c8a198a92d928b92b89ac118467a3e6cc5c71927a87113ba31'
assert sha((D/'marks.json').read_bytes())=='c3868b2f88efa31cd188bd81407c705a5ae390e85563e7398fc5b860e2bd8233'
rows=list(csv.DictReader(io.StringIO(reg.read_text())))
old={c:[r for r in rows if r['id'].startswith(c+'/')] for c in ('BX','BK')}
scope=[]
notes=[]
trace=[]
receipts={}
body={}
kinds={'s':'site','p':'proposal','u':'unresolved','d':'district','r':'rejected'}
for key in sorted(stage.glob('*.log')):
    rec=read(key)
    if rec['status']==200:
        raw=gzip.decompress(key.with_suffix('.gz').read_bytes())
        assert sha(raw)==rec['sha256']
        body[rec['id']]=raw
    else:
        rec['sha256']=None
    receipts[rec['id']]=dict(rec,public=False)
assert body['e1p368']==(stage/'eagle1893.jpg').read_bytes()
assert Image.open(io.BytesIO(body['e1p368'])).size==(1152,1655)
for line in (D/'assignment.psv').read_text().splitlines():
    key,kind,reason=line.split('|')
    src=old[key[:2]][int(key[2:])]
    scope.append([src['id'],src['observation'],kinds[kind],reason])
assert len(scope)==208 and len({tuple(r[:2]) for r in scope})==208
for line in (D/'new.psv').read_text().splitlines():
    code,text,limit,follow,kind,reason,refs=line.split('|')
    scope.append([code,text,kinds[kind],reason])
    notes.append([code,text,'R1AJ_PILOTS.md',limit,follow,'open'])
    for ref in refs.split(';'):
        k,locator=ref.split(':',1)
        trace.append([code,text,receipts[k]['url'],locator,sha(body[k])])

def save(name,b):
    if '--record' in sys.argv:
        (D/name).write_bytes(b)
    assert (D/name).read_bytes()==b,name

def table(name,columns,rows):
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow(columns.split(','))
    w.writerows(rows)
    save(name+'.csv',s.getvalue().encode())

table('review','id,observation,report,limit,next_check,status',notes)
table('scope','id,observation,scope,reason',scope)
table('trace','id,observation,url,locator,sha256',trace)
table('legacy','id,observation,url,locator,sha256',[])
save('receipts.json',(json.dumps(list(receipts.values()),indent=2)+'\n').encode())
print('scope',len(scope),'notes',len(notes),'links',len(trace))
for c in old:
    print(c,collections.Counter(r[2] for r in scope if r[0].startswith(c)))
print('receipts',len(receipts),len(body))

data=lambda k:json.loads(body[k])
def signs(area,order,code):
    return [r for r in data(area) if r['order_number']==order and r.get('sign_code')==code]
def xy(rows):
    return np.array([[float(r['sign_x_coord']),float(r['sign_y_coord'])] for r in rows])
def lengths(points):
    return [round(float(v),3) for v in np.linalg.norm(points[1:]-points[:-1],axis=1)]

# Follow-up to existing address observations. No party data and no title inference.
master={i['document_id']:i for i in data('master2')}
assert len(data('legal'))==72 and len(master)==71
ties=[]
for x in data('legal'):
    k=x['document_id']
    m=master[k]
    if m['doc_type']=='DEED' and m['recorded_datetime']<'1990':
        ties.append((k,x['lot'],x.get('street_number'),m['document_date'][:10],m['recorded_datetime'][:10]))
assert len(ties)==7
assert collections.Counter((x[1],x[2]) for x in ties)=={('17',None):2, ('17','1500'):1, ('23','1510'):2, ('32','1565'):2}
a=signs('cs','S-265725','R7-70')
b=signs('cs','S-874677','R7-70')
assert [int(r['distance_from_intersection']) for r in a+b]==[20,126,240,34,138,252]
assert all('7AM-4PM SCHOOL DAYS' in r['sign_description'] for r in a+b)
assert signs('cp','S-265361','R7-61A')[0]['sign_description'].find('3/25/92')>=0
assert [int(r['distance_from_intersection']) for r in signs('cs','S-056691','R7-83')]==[40,135]
assert len(set(tuple(p) for p in xy(signs('cp','SC736882','W9-1'))))==1
closures=[r for r in data('cs') if r.get('sign_code')=='SR-766']
assert len(closures)==3 and all(r['from_street']=='CROTONA PARK EAST' and '11AM-1PM SCHOOL DAYS' in r['sign_description'] for r in closures)
basins=[r for r in data('311') if 'SC1' in r.get('descriptor','')]
assert len(basins)==2 and 'completed' in basins[0]['resolution_description'] and 'previously' in basins[1]['resolution_description']
a,b=xy(a),xy(b)
axis=(a[2]-a[0])/np.linalg.norm(a[2]-a[0])
side=(b-a)@np.array([-axis[1],axis[0]])
assert "w 80'" in data('archdata')[0]['dimen'] and "w 35'" in data('archdata')[0]['dimen']
report=read(q/'facade/report.json')
assert report['index'].startswith('43cd1ed1')
frames={}
for key,r in report['frames'].items():
    path=q/'facade'/(key+'.png')
    digest=sha(path.read_bytes())
    assert digest==r['canvas']
    assert sha(path.with_suffix('.jpg').read_bytes())==r['sha256']
    samples=read(D.parents[1]/'thirtyfifth/facade-results.json')['scans'][key]['samples']
    arr=np.asarray(Image.open(path)).astype(int)
    for s in samples:
        line=arr[s['row'],:,0]-arr[s['row'],:,2]
        edges=1+np.where(np.diff((line>s['cut']).astype(int)))[0]
        assert edges.tolist()==s['edges'],(key,s,edges.tolist())
    frames[key]=dict(jpg=r['sha256'],canvas=digest)
assert len(frames)==6
out=dict(deeds=sorted(ties),survey=replay(),orders={'1973_ft':lengths(a),'1991_ft':lengths(b),'normal_ft':np.abs(side).round(3).tolist(),
    'along_ft':((b-a)@axis).round(3).tolist()},images=frames)
save('result.json',(json.dumps(out,indent=2)+'\n').encode())
print('computed',out['orders'])
