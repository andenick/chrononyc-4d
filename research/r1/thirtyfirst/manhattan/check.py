"""Rebuild private-cache receipt list and verify archived claims offline."""
from pathlib import Path
import json, gzip, hashlib, re, sys
root=Path('/workspace/scratch')
n=root/'r1ae-manhattan'
qa=root.parent/'ChronoNYC-R1AD/QA'
out=Path(__file__).with_name('receipts.json')
digest=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text())
records=[]
for p in sorted(n.glob('*.log')):
    r=read(p)
    if p.with_suffix('.gz').exists():
        assert digest(gzip.decompress(p.with_suffix('.gz').read_bytes()))==r['sha256'],p
    records.append(r)
for p in sorted(n.glob('*.read')):
    r=read(p)
    assert digest((n/r['id']).read_bytes())==r['private_preview_sha256']
    records.append(r)
for path in ['r1-archives/NPS','r1b-mnqn/PDCM','r1c-mn/ART','r1ad-manhattan/shep.75.jpg','r1ad-manhattan/shep.352.jpg']:
    p=root/path
    r=read(Path(str(p)+('.receipt' if p.name=='NPS' else '.log' if p.suffix else '.json')))
    r['cache_sha256']=digest(p.read_bytes())
    if p.name!='NPS':
        assert r['sha256']==r['cache_sha256'],path
    records.append(r)
art={i['number']:i for i in read(root/'r1c-mn/ART')}
assert art['766']['dedicated'].startswith('1930-07-04')
assert art['1676']['dedicated'].startswith('1856-07-04')
r=read(qa/'areas-c/report.json')
for p in sorted([*(qa/'areas-c').glob('union_square*.jpg'),*(qa/'standalone').glob('*union_square*.jpg')]):
    h=digest(p.read_bytes())
    if p.parent.name=='areas-c':
        i=r['items'][p.name]
        assert h==i['sha256'] and i['state']['selection']=='withheld' and i['state']['selectedId']=='6rrm-vxj9-1676-0'
    records.append(dict(capture=str(p.relative_to(qa)),sha256=h))
assert sum('capture' in i for i in records)==11
papers=sorted(n.glob('dw*.txt.gz'))
assert len(papers)==32
def text(p):
    return gzip.decompress(p.read_bytes()).decode('utf8','replace')
hits={p.stem:[i for i,x in enumerate(text(p).split('\n'),1) if re.search(r'statue|pedestal|equestrian|monument|flagstaff',x,re.I)] for p in papers}
assert 'cast in bronze' in text(n/'arg.txt.gz')
res=dict(design=digest(out.with_name('design.json').read_bytes()),index=r['index'],records=records,ocr_line_leads=hits)
if '--record' in sys.argv:
    out.write_text(json.dumps(res,indent=1)+'\n')
assert res==read(out)
print(len(records),'receipts',len(papers),'issues',sum(map(len,hits.values())),'search leads')

# OCR locators use one-based inclusive line ranges. Never treat a hit as an image.
def locate(src, start, end, *phrases):
    rows=text(n/(src+'.txt.gz')).split('\n')
    section=' '.join(' '.join(rows[start-1:end]).split()).lower()
    for term in phrases:
        assert term.lower() in section,(src,term)
locate('arg',313,400,'just completed','bridle-arm','cast in bronze')
locate('king',5429,5479,'39 feet','20 feet','6500 feet','5500 feet','wooden reservoir')
locate('king',14268,14285,'Union Park','Union Place','Croton water')
locate('ta1954',5028,5037,'moving','57,000')
locate('ta1957',848,861,'being extended','14th Street')
locate('ta1958',795,807,'have been lengthened','gap fillers','59th Street')
locate('ta1958',844,872,'Grand Army','under contract','Lexington')
locate('ta1959',1416,1459,'14th St.','Union Square')
locate('ta1961',851,880,'Union Square','completed')
locate('ta1966',989,995,'six cameras','northbound','149th')
print('10 text controls passed')
