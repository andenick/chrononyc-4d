"""Offline replay. Editorial readings are keyed by printed page, never OCR line alone."""
import argparse, csv, gzip, hashlib, io, json, zipfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--workspace', type=Path, default=Path('/workspace'))
ap.add_argument('--write', action='store_true')
args = ap.parse_args()
here = Path(__file__).resolve().parent
old = here.parents[1]/'thirtyeighth/manhattan'
scratch = args.workspace/'scratch'
d = scratch/'am-manhattan'
sha = lambda b: hashlib.sha256(b).hexdigest()
def emit(name, b):
    f = here/name
    if args.write:
        f.write_bytes(b)
    assert f.read_bytes() == b, name
def table(name, header, rows):
    buf = io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows([header.split(),*rows])
    emit(name+'.csv',buf.getvalue().encode())
def old_text():
    for file in ['trace.csv','legacy.csv']:
        for r in csv.DictReader((old/file).read_text().splitlines()):
            if r['url'].endswith('_djvu.txt'):
                yield r

pages = {
'vi602':'Council VI p602, 27 May 1811, Jackson petition below James and Delancey paving. Amounts are on p617.',
'vi682':'Council VI p682, 19 August 1811, [403] Mott 934 and 932 then the separate 25 by 100 foot Delancey lot.',
'vi727':'Council VI p727, 14 October 1811 [83], bottom. Ludlum gore petition. No grocer or dimensions.',
'vi728':'Council VI p728, 14 October 1811 [84], first two lines complete the referral to the Committee on Surveys.',
'd186':'Longworth 1817–18 p186, after Dunfield. David R. Dunham and David Dunham, merchant, both at 45 Broadway. Six years later.',
'vii269':'Council VII p269 [1], opening of 5 October 1812 meeting above the attendance list.',
'vii270':'Council VII p270 [4–5], 5 October running head. Fulton ferry and Greenwich market are other business.',
'vii274':'Council VII p274, 5 October 1812 [14], last lines. Fire Department lot in Mulberry Street continues on p275.',
'vii275':'Council VII p275 [15], Street Commissioner referral of Ludlum gore before the new 12 October heading [17].',
'vii278':'Council VII p278, 12 October 1812 between [22] and [23], Broadway and Bowery map report after Ridgeway. Exclude the dock map above.'
}
receipts = {}
for k,loc in pages.items():
    f = d/(k+('w540' if k.startswith('d') else 'w640')+'.json')
    r = json.loads(f.read_bytes())
    b = (d/(r['sha256']+'.jpg')).read_bytes()
    assert r['status']==200 and sha(b)==r['sha256'] and len(b)==r['bytes']
    assert b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9'
    receipts[k]=dict(r,locator=loc,rights='US public domain, Longworth 1817' if k.startswith('d') else 'US public domain, City of New York 1917 edition')
meta = {k:json.loads((d/(k+'meta.json')).read_bytes()) for k in ('vi','vii','d','c')}
def ref(k):
    r = receipts[k]
    return [r['url'],pages[k],r['sha256']]
frames = {}
with zipfile.ZipFile(args.workspace/'ChronoNYC-R1AL-Atlas-QA.zip') as z:
    for p in sorted(z.namelist()):
        if 'union_square' in p and p.endswith('.jpg') and any(w in p for w in ['/areas/','-entry.jpg','-orbit.jpg','-proposal.jpg','live-union_square-context.jpg']):
            frames[p] = sha(z.read(p))
assert len(frames)==10
with zipfile.ZipFile(args.workspace/'ChronoNYC-R1AL-Viewer.zip') as z:
    archive = z.read('viewer/review/archive/union_square.json')
    index = sha(z.read('viewer/index.html'))
catalog = {(q['id'],n['observation']):n for q in json.loads(archive)['rows'] for n in q['notes']}
old_rows = list(old_text())
links = [('ak-mn/book1','vi727 vi728'),('al-mn/1817','d186'),('ak-mn/book1','vi682 vi727 vi728'),
         ('ak-mn/vol7','vii275 vii278'),('ak-mn/book1','vi602'),(None,'')]
assert len(old_rows)==len(links)
upgrades=[]
for row,(path,keys) in zip(old_rows,links):
    key = row['id'],row['observation']
    assert {k:row[k] for k in ('url','locator','sha256')} in catalog[key]['trace']
    if path is None:
        assert not keys and 'jstor-25526759' in row['url']
        continue
    b = gzip.decompress((scratch/path).read_bytes())
    if path == 'ak-mn/vol7':
        lines = b.decode().split('\n')
        assert '[1]' in lines[16813] and '5  1812' in lines[16813]
        assert '[15]' in lines[17155] and '[17]' in lines[17205]
        assert 'last  Meeting' in lines[17432] and 'not  expedient' in lines[17435]
    elif path == 'ak-mn/book1':
        lines = b.decode().split('\n')
        assert 'Jackson' in lines[40446] and 'Delancey' in lines[45436]
        assert 'Ludlum' in lines[48250] and 'Surveys' in lines[48259]
    assert sha(b)==row['sha256']
    for k in keys.split():
        assert row['url'].split('/')[-2] == ref(k)[0].split('/')[-3]
        upgrades.append([*key,sha(b),*ref(k)])
comparisons = {}
for name in ['p617','p633','d1812','d1817']:
    item = scratch/'al-mn'/name
    digest = sha(gzip.decompress(item.read_bytes()))
    row = next(r for r in csv.DictReader((old/'trace.csv').read_text().splitlines()) if r['sha256']==digest)
    comparisons[name] = row
# All amounts in half-cents, avoiding a cent-rounding error.
assert 12500 - 6554 + 2347 == 8293
assert len(set(r[4] for r in upgrades))==7
assert len(set(tuple(r[:3]) for r in upgrades))==5
assert len(set(tuple(r[:2]) for r in upgrades))==4
table('upgrades','id observation previous url locator sha256',upgrades)
reviews=[]; scopes=[]; traces=[]
def note(q,obs,limit,check,scope,reason,refs):
    key = 'MN/E04/'+q,obs
    assert key not in catalog
    reviews.append([*key,'R1AM_MANHATTAN.md',limit,check,'open'])
    scopes.append([*key,scope,reason])
    traces.extend([*key,*ref(k)] for k in refs.split())
note('T03','On 14 October 1811 the proposed assessment for keeping the Broadway and Bowery gore vacant went to the Committee on Surveys',
     'Petitioners wanted the beneficiaries assessed. The referral supplies no levy or purchase.',
     'Seek a Surveys return and executed assessment roll','proposal',
     'The request to buy and finance this open space precedes the referral across a page break.','vi727 vi728')
note('T07','The Broadway and Bowery referral belongs to 5 October 1812, seven days before the map report',
     'The running head reads 12 October. The new meeting begins below the referral. Neither minute gives boundaries.',
     'Locate the Street Commissioner return with its attached map','site',
     'The intersection and Ludlum are explicit in the referral. The procedural date is specific even though the street line is unknown.',
     'vii269 vii274 vii275 vii278')
note('T07','The approved dock plan on the same page as the Broadway and Bowery report concerns Montgomery and Corlears streets',
     'The 50 and 70 foot street widths belong to the waterfront plan.',
     'Require the separate gore drawing before assigning widths','rejected',
     'The Ridgeway lease intervenes between two distinct decisions. Approval of the first plan cannot locate the gore.','vii278')
table('review','id observation report limit next_check status',reviews)
table('scope','id observation scope reason',scopes)
table('trace','id observation url locator sha256',traces)
emit('receipts.json',(json.dumps(dict(pages=receipts,comparisons=comparisons,metadata=meta,held=old_rows[-1],reason='JSTOR wrapper has noncommercial redistribution language. No image imported.',frames=frames,archive=sha(archive),index=index,public=False),indent=2,ensure_ascii=False)+'\n').encode())
print(len(upgrades),'page links,',len(reviews),'new notes,',len(traces),'citations,',len(frames),'R1AL frames,',sum(r['bytes'] for r in receipts.values()),'JPEG bytes')
