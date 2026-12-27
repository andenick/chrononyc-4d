"""Verify the bounded private R1AF collection and captured field comparisons."""
import json, gzip, hashlib, sys
from pathlib import Path
D=Path('/workspace/scratch/r1af-manhattan')
Q=D.parents[1]/'ChronoNYC-R1AE/QA'
out=Path(__file__).with_name('receipts.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
rows=[]
for p in sorted(D.glob('*.log')):
    r=read(p)
    if p.stem.startswith('fail-'): # malformed URL during local cache setup, discarded
        continue
    assert sha(gzip.decompress(p.with_suffix('.gz').read_bytes()))==r['sha256'],p
    rows.append(r)
for p in sorted(D.glob('*.read')):
    r=read(p)
    assert sha((D/r['id']).read_bytes())==r['private_preview_sha256']
    if p.stem in ['jenk2.s266','jenk2.s265','jenk2.s262']:
        raw=p.with_suffix('.original.jpg')
        assert sha(raw.read_bytes())==r['sha256']
        r['private_original']=raw.name
    rows.append(r)
captures=[]
for name,pattern in [('areas-c','union_square*.jpg'),('field-d','*-MN-*.jpg')]:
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
assert len(captures)==15

def check(key,a,b,*tokens):
    lines=gzip.decompress((D/(key+'.txt.gz')).read_bytes()).decode().split('\n')
    text=' '.join(' '.join(lines[a-1:b]).lower().split())
    for term in tokens:
        assert term in text,(key,a,term)
check('t0',45219,45232,'three mile stone','rejected')
check('next1',7167,7172,'triangular','bloomingdale')
check('next1',27263,27294,'post','military stores','passage')
check('brid',1090,1110,'union-place','tenth-street','fresh air')
check('harl',4050,4060,'100 feet','union square','when and if necessary')
check('harl',5411,5422,'street-canarsie','fourth avenue')
check('metro',1451,1465,'sea beach','union')
check('jenk',9290,9315,'1788','spingler','university place')
check('jenk',9367,9428,'southeast','southwest','west side of union square')
check('jenk',9827,9869,'boston post-road','1794 to 1797','arsenal')
obj=dict(design_sha256=sha(out.with_name('design.json').read_bytes()),sources=rows,captures=captures)
if '--record' in sys.argv:
    out.write_text(json.dumps(obj,indent=1)+'\n')
assert read(out)==obj
print(len(rows),'source responses, 10 text checks,',len(captures),'captures verified')
