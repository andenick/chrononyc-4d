"""R1AH private replay. No appraisal of hold status from a successful replay."""
import csv
import gzip
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = Path('/workspace/scratch/r1ah-manhattan')
Q = D.parents[1] / 'ChronoNYC-R1AG/QA'
read = lambda p: json.loads(p.read_bytes())
sha = lambda b: hashlib.sha256(b).hexdigest()
tables = lambda p: list(csv.DictReader(p.read_text().splitlines()))
def cache(name):
    return gzip.decompress((D / (name + '.gz')).read_bytes())

def verify(p, b):
    item = read(p)
    assert item['bytes'] == len(b) and item['sha256'] == sha(b) and item['status'] == 200, p
    return item

items = [verify(p, cache(p.stem)) for p in sorted(D.glob('*.log'))]
old = D.parent / 'r1ad-manhattan'
for name in ('shep.75.jpg','shep.352.jpg','hobb.89.jpg','hobb.91.jpg','ap.txt'):
    raw = (old/name).read_bytes() if name.endswith('jpg') else gzip.decompress((old/(name+'.gz')).read_bytes())
    items.append(verify(old/(name+'.log'), raw))
items.append(verify(D.parent/'r1af-manhattan/jenk2.s266.read',(Q/'references/west').read_bytes()))
assert sha((old/'comparison.jpg').read_bytes()) == 'a827c8f6e0d7ccaf61dd33fe73e0911c6f66abe93c98bbb249c5fcc03b92d8d9'

controls = HERE.parents[1]/'twentyninth/manhattan/receipts.json'
prior = read(controls)
def along(w, l, target):
    result = (target - w) / (l - w)
    return round(result.real,4)

def stress(w, l, target, d):
    corners = [complex(x, y) for x,y in itertools.product([-d,d], repeat=2)]
    vals = [along(w+i,l+j,target+k) for i,j,k in itertools.product(corners,repeat=3)]
    return [min(vals), max(vals)]

axis = read(HERE/'axis.json')
test = {}
for target,i in [('liberty','7'), ('lafayette','8')]:
    triplet = [complex(*axis[k]) for k in ('washington','lincoln',target)]
    test[target] = dict(axis=along(*triplet),
        stress={str(d):stress(*triplet,d) for d in axis['stress']},
        earlier=[along(*(complex(*prior[key][k]) for k in ('9','6',i))) for key in ('paper_xy_negative_row','local_xy_m')])
assert test['liberty']['stress']['30'][0]>1 and all(0<t<1 for t in test['liberty']['earlier'])
print(test)

permits = json.loads(cache('sewer'))
assert len(permits) == 5 and {r['permitlinearfeet'] for r in permits} == {'250'}
assert [r['applicationtypeshortdesc'] for r in permits] == ['New','Amend and Reissue']+['Renew']*3
for a,b in zip(permits, permits[1:]):
    assert a['nextpermitnumber']==b['permitnumber'] and b['previouspermitnumber']==a['permitnumber']
def phrase(name, start, stop, *words):
    lines = cache(name+'.txt').decode().split('\n')
    text = ' '.join(' '.join(lines[start-1:stop]).lower().split())
    assert all(s in text for s in words), name
phrase('cornell2',9326,9349,'union square','holding a roll','granite pedestal','1868')
phrase('cornell2',9421,9435,'left foreleg raised','1854')
phrase('cornell2',9456,9485,'basins','pink marble','25 feet')
phrase('statue.statuesblinc_djvu',1384,1407,'august 25, 1929','southwest corner','southern central area')
phrase('tamm.150thanniversary00tamm_djvu',412,430,'bugles','wigwam')
assert 'union square' not in ' '.join(cache('parks.txt').decode().lower().split())
screens = []
for folder, glob in [('field-c','*-MN-*.jpg'),('links-c','*-MN-*.jpg'),('areas-c','union_square*.jpg')]:
    entry = read(Q/folder/'report.json')
    for f in sorted((Q/folder).glob(glob)):
        if folder=='areas-c':
            rec = entry['items'][f.name]
            assert rec['state']['selectedId']=='6rrm-vxj9-1676-0' and rec['state']['selection']=='withheld'
        else:
            rec = entry['frames'][f.stem]
        assert rec['sha256']==sha(f.read_bytes())
        screens.append(dict(path=str(f.relative_to(Q)),index=entry['index'],sha256=rec['sha256']))
assert len(screens)==37

assert sha((HERE/'design.json').read_bytes())=='d157b5c1b220757b28941f851e1d5a5a1e0d50c8bd35bf2813695960b40c01ad'
obj = dict(frozen={k:sha((HERE/k).read_bytes()) for k in ('design.json','reserve.json','axis.json')},
           sources=items,prior_sha256=sha(controls.read_bytes()),test=test,permits=permits,captures=screens,
           misses=['Wildcard 1955 issue metadata timed out','works1 and works2 metadata only, excluded contributor'],
           release=False)
dest = HERE/'receipts.json'
if '--record' in sys.argv:
    dest.write_text(json.dumps(obj,indent=1)+'\n')
assert read(dest)==obj
for tab, folders in [('trace',[HERE]), ('legacy',[HERE.parents[1]/p/'manhattan' for p in ['thirtieth','thirtysecond']])]:
    refs = tables(HERE/(tab+'.csv'))
    keys = lambda rows: {(r['id'],r['observation']) for r in rows}
    notes = [r for p in folders for r in tables(p/'review.csv')]
    assert all(r['status']=='open' for r in notes) and keys(refs)<=keys(notes)
    if tab=='trace':
        assert keys(notes)==keys(refs)
    for r in refs:
        assert r['locator'] and any(a['url']==r['url'] and a['sha256']==r['sha256'] for a in items)
    print(tab,len(keys(refs)),'observations,',len(refs),'source links')
print(len(items),'sources,',len(screens),'captures')
