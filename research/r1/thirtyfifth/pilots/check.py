"""Replay in place with R1AH private caches. --record writes tables locally."""
import csv
import gzip
import hashlib
import io
import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
prior = base.parents[1]
q = Path('/workspace/ChronoNYC-R1AH/QA')
scratch = Path('/workspace/scratch')
d = scratch / 'ai-pilots'
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda f: json.loads(f.read_bytes())
assert sha((base/'design.json').read_bytes()) == '4505693360f33a7e721bc10d0fe2b079dfe4ce948d48aa75ab02202983c83b0e'
receipts = {}
values = {}

def insert(key, r, file):
    body = file.read_bytes()
    if file.suffix == '.gz':
        body = gzip.decompress(body)
    assert sha(body) == r['sha256'], key
    values[key] = body
    receipts[key] = dict(url=r.get('source', r['url']), utc=r['utc'], sha256=r['sha256'],
                         bytes=len(body), status=200, public=False, cache=str(file.relative_to(scratch)))

for folder, mask in [(d,'*.log'),(scratch/'r1ae-manhattan','ta19*.txt.log')]:
    for f in sorted(folder.glob(mask)):
        r = read(f)
        key = r['id']
        if folder != d and key not in ['ta1958.txt','ta1963.txt','ta1965.txt']:
            continue
        if r['status'] == 200:
            insert(key, r, f.with_suffix('.gz'))
        else:
            receipts[key] = dict(r, sha256=None, public=False)
for r in read(prior/'third/bk/receipts.json'):
    if r['id'] in ['LPC0821','LPC1963']:
        insert(r['id'][3:], r, scratch/(r['id'][3:]+'.pdf'))

for year in [1958,1963,1965]:
    t = ' '.join(values[f'ta{year}.txt'].decode().split())
    assert 'Grand Army Plaza' in t
    assert ('Brooklyn Museum' if year == 1958 else 'Grand Army Plaza, Eastern Parkway') in t
events = {r['event_location']:int(r['rows']) for r in json.loads(values['access']) if r['event_type']=='Special Event'}
assert [events['Prospect Park: Grand Army Plaza '+a] for a in ('Arch','Safety Zone West')] == [5,46]
work = [r for r in json.loads(values['permit']) if r['tostreetname']=='FLATBUSH AVENUE']
assert len(work)==4 and all(r['rows']=='2' and r['fromstreetname']=='BEND' for r in work)
assert 299+400==699 and 4*699==2796 and 4*4*4*7==448 and 2*4*3*10==240

def table(file):
    return list(csv.DictReader(io.StringIO(file.read_text())))

lookup = {}
for study, cache in [('twentyfirst','r1u-archives'),('thirtyfirst','r1ae-pilots'),('thirtysecond','r1af-pilots')]:
    for r in read(prior/study/'pilots/receipts.json'):
        key = r.get('id',r.get('key'))
        if r.get('sha256'):
            lookup[key] = r, scratch/cache/key
review = []
new = []
legacy = []
prev = table(q/'registry/observations.csv')
newcells = {r['id'] for r in table(q/'registry/matrix.csv') if r['R1T_through_R1AH_observations']=='0'}
cited = {(r['id'],r['observation']) for p in ('thirtythird/pilots/trace.csv','thirtyfourth/pilots/trace.csv','thirtyfourth/pilots/legacy.csv') for r in table(prior/p)}
for name, output in [('notes',new),('backlinks',legacy)]:
    for line in (base/(name+'.psv')).read_text().splitlines():
        *fields, references = line.split('|')
        if output is new:
            code, note, limit, follow = fields
            review.append([code,note,'R1AI_PILOTS.md',limit,follow,'open'])
        else:
            [(code,note)] = [(r['id'],r['observation']) for r in prev if r['observation'].startswith(fields[0])]
            assert (code,note) not in cited
        for ref in references.split(';'):
            key, locator = ref.split(':',1)
            if key not in receipts:
                insert(key,*lookup[key])
            item = receipts[key]
            assert item['sha256'] and item['status']==200
            output.append([code,note,item['url'],locator,item['sha256']])
frames = {}
for folder, report, files in [
        ('areas','items',[a+'-'+t+'.jpg' for a in ('charlotte_st','eastern_pkwy')
            for t in ('1924-1924','1924-2026','1951-2026','1996-2026','2024-2026')]),
        ('routes-b','frames',['charlotte_st-orbit.jpg','eastern_pkwy-orbit.jpg','trolley-1280.jpg','trolley-320.jpg'])]:
    index = read(q/folder/'report.json')
    assert index['index'].startswith('e96c678dfd264f')
    for name in files:
        key = name if folder=='areas' else Path(name).stem
        digest = sha((q/folder/name).read_bytes())
        assert digest == index[report][key]['sha256']
        frames[folder+'/'+name] = digest

def save(name, body):
    if '--record' in sys.argv:
        (base/name).write_bytes(body.encode())
    assert (base/name).read_bytes() == body.encode(), name

for name, data in [('review',review),('trace',new),('legacy',legacy)]:
    s = io.StringIO()
    w = csv.writer(s,lineterminator='\n')
    w.writerow(('id,observation,report,limit,next_check,status' if name=='review' else 'id,observation,url,locator,sha256').split(','))
    w.writerows(data)
    save(name+'.csv',s.getvalue())
    print(name,len(data),'distinct notes',len(set(tuple(r[:2]) for r in data)))
save('receipts.json',json.dumps([dict(r,id=k) for k,r in sorted(receipts.items())],indent=2)+'\n')
save('frames.json', json.dumps(frames, indent=2)+'\n')
for borough in ('BX','BK'):
    ids = {r[0] for r in review if r[0].startswith(borough)}
    print(borough,len(ids),'previously empty',len(ids & newcells))
print('receipts',len(receipts),'verified',len(values))
