"""Verify pinned Union Square evidence and regenerate the exact-key tables, offline."""
import argparse, csv, gzip, hashlib, io, json
from collections import Counter
from pathlib import Path
from statistics import median
from PIL import Image

p=argparse.ArgumentParser()
p.add_argument('--qa',type=Path,default=Path('/workspace/ChronoNYC-R1AI/QA'))
p.add_argument('--scratch',type=Path,default=Path('/workspace/scratch'))
p.add_argument('--write',action='store_true')
args=p.parse_args()
here=Path(__file__).resolve().parent
s,q=args.scratch,args.qa
digest=lambda b:hashlib.sha256(b).hexdigest()
def write(filename,b):
    target=here/filename
    if args.write: target.write_bytes(b)
    else: assert target.read_bytes()==b,filename
def document(name,obj):
    write(name+'.json',(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode())
def table(name,head,rows):
    text=io.StringIO()
    csv.writer(text,lineterminator='\n').writerows([head.split(),*rows])
    write(name+'.csv',text.getvalue().encode())
for f,h in json.loads((here/'design.json').read_bytes())['sha'].items():
    assert digest((q/f).read_bytes())==h
with (q/'registry/observations.csv').open(newline='') as f:
    previous=[r for r in csv.DictReader(f) if r['id'].startswith('MN/')]
assert len(previous)==164
frames={}
for folder,names in [('areas',['1924-1924','1924-2026','1951-2026','1996-2026','2024-2026']),('shelf',['1280-plate0','1280-plate1','1280-plate2','1280-statue']),('routes-c',['orbit'])]:
    index=json.loads((q/folder/'report.json').read_bytes())
    for token in names:
        stem='union_square-'+token
        path=q/folder/(stem+'.jpg')
        h=digest(path.read_bytes())
        item=index['items'][path.name] if folder=='areas' else index['frames'][stem]
        assert item['sha256']==h
        frames[str(path.relative_to(q))]=h
receipts={}
def pin(key,meta,path):
    rec=json.loads(meta.read_bytes())
    if rec['sha256']:
        b=path.read_bytes()
        if b[:2]==bytes([31,139]): b=gzip.decompress(b)
        assert digest(b)==rec['sha256'],key
    receipts[key]=rec
for f in sorted((s/'aj-mn').glob('*.json')):
    pin(f.stem,f,f.with_suffix(''))
pin('vol5',s/'ai-mn/co3.json',s/'ai-mn/co3')
for key,v,n in [('vol1','af','t0'),('metro','af','metro'),('harl','af','harl'),('king','ae','king'),('jen','af','jenk2')]:
    base=s/('r1'+v+'-manhattan')
    pin(key,base/(n+'.txt.log'),base/(n+'.txt.gz'))
base=s/'r1af-manhattan'
scan=base/'jenk2.s262.original.jpg'
pin('diagram',base/'jenk2.s262.read',scan)
receipts['vol3']['warning']='Local retrieval key follows metadata. The title page reads volume II, 1793–1801.'
base=s/'r1aa-manhattan'
for key,n in [('home','home_djvu.txt'),('door','home10.jpg'),('charity','char302.jpg')]:
    pin(key,base/(n+'.log'),base/n)
pin('bromley',s/'r1m-atlas/BR3-119.json',s/'r1m-atlas/BR3-119')
document('receipts',receipts)
def lines(file,lo,hi):
    return '\n'.join(gzip.decompress(file.read_bytes()).decode(errors='replace').split('\n')[lo-1:hi])
assert 'VOLUME     II' in lines(s/'aj-mn/vol3',1,120)
assert 'VOLUME     IV' in lines(s/'aj-mn/vol4',1,120)
assert '15  or  18  inches' in lines(s/'ai-mn/co3',2121,2125)
assert 'gore  between  the  Bowery  and  Broadway' in lines(s/'aj-mn/vol4',42376,42386)
img=Image.open(scan).convert('L')
assert img.size==(1943,3262)
profiles=[]
for y in (534,544,559,600,623):
    runs=[]
    for lo,hi in ((1185,1198),(1256,1268),(1271,1315)):
        dark=[x for x in range(lo,hi) if img.getpixel((x,y))<100]
        assert dark and dark==list(range(min(dark),max(dark)+1))
        runs.append(dark)
    west,east,bowery=map(median,runs)
    across=east-west
    profiles.append(dict(y=y,ink=runs,broadway_px=across,triangle_px=bowery-east,
                         inch_test_px=[round(across*n/(80*12),3) for n in (15,18)]))
assert max(r['inch_test_px'][1] for r in profiles)<min(len(r['ink'][0]) for r in profiles)

# Manual dispositions refer to the frozen, digest-checked Manhattan subsequence only.
tags={'s':'site','d':'district','p':'proposal','r':'rejected','u':'unresolved'}
scope=[]
for i,line in enumerate((here/'scope.txt').read_text().splitlines()):
    j,k,reason=line.split(' ',2)
    assert i==int(j)
    r=previous[i]
    scope.append((r['id'],r['observation'],tags[k],reason))
assert len(scope)==len(previous)
trace,legacy,notes=[],[],[]
def cite(key,locator):
    r=receipts[key]
    assert r['sha256']
    return r['url'],locator,r['sha256']
def prior(i,key,locator):
    legacy.append((*scope[i][:2],*cite(key,locator)))
def observation(topic,note,limit,follow,kind,reason,*sources):
    k=('MN/E03/T'+topic,note)
    notes.append((*k,'R1AJ_MANHATTAN.md',limit,follow,'open'))
    scope.append((*k,tags[kind],reason))
    trace.extend((*k,*cite(*source)) for source in sources)
prior(2,'vol1','Common Council I pp357–358 lines 26915–26969, 1771 proposal recited in 1788')
prior(2,'vol1','I, November 1790 three-mile stone refusal, lines 45220–45222')
prior(3,'vol1','I, Post and Bloomingdale triangle, lines 26915–26934 and 45220–45222')
prior(3,'jen','Jenkins 1911 pp236–237 lines 9214–9224, Post Road at Twenty-third')
prior(14,'vol1','I, November 1790 junction at the three-mile stone, lines 45220–45222')
prior(14,'diagram','Jenkins 1911 p221, Junction of Broadway and the Bowery, top of diagram')
prior(18,'vol3','Council II, 1794 lines 7100–7103 and 7798–7800, July 1797 reservation lines 27989–28004')
prior(18,'jen','Jenkins 1911 pp236–238 lines 9214–9246, northern fork and 1794–97 use')
prior(21,'king','King 1843 pp104–105 lines 5431–5441, river levels')
prior(25,'king','King 1843 pp105–106 lines 5441–5466, reservoir volume and cost')
prior(30,'king','King 1843 p268 lines 14273–14278, order of procession')
prior(34,'king','King 1843 pp105–106 lines 5448–5461, 6500 and 5500 feet')
prior(36,'king','King 1843 p268 lines 14281–14283, Union Place display')
prior(42,'home','Margaret Louisa Home 1904 pp7,17, opening lines 207–208 and deed lines 532–534')
prior(59,'charity','1892 New York Charities Directory p253, Margaret Louisa entry below the Association branch')
prior(65,'bromley','Bromley 1912 plate 100 n119, block 848, x1095–2335 y200–1420')
prior(66,'home','Margaret Louisa Home 1904 p17, lines 551–556, site and connection')
prior(66,'bromley','Bromley 1912 plate 100 n119, block 843, x250–1320 y2400–3190')
prior(67,'home','Margaret Louisa Home 1904 p18, lines 564–566, lot and stories')
prior(70,'home','Margaret Louisa Home 1904 p18, lines 564–566, material')
prior(70,'door','Margaret Louisa Home n10, five arches above two projecting porches')
prior(72,'home','Margaret Louisa Home 1904 p19, lines 597–601, public entry and corridor')
prior(76,'home','Margaret Louisa Home 1904, lines 639–644, heating and roof ventilation')
prior(77,'home','Margaret Louisa Home 1904 pp17,19, lines 555–556 and 605–607')
prior(80,'home','Margaret Louisa Home 1904, lines 369–370, 597–601 and 605–607')
prior(83,'door','Margaret Louisa Home n10, lower edge and flanking buildings')
prior(99,'harl','Bartholomew 1932 p54 lines 4050–4059, East Fourteenth contingency')
prior(102,'harl','Bartholomew 1932 p77 lines 5412–5420, operating lines')
prior(102,'metro','1936 guide p17 lines 1456–1464, Sea Beach express row')

observation('03','Spingler objected to a triangular remnant between the Bowery and Broadway before conditionally signing a street cession','The 1807 report concerns Broadway, a separate transaction from the 1788 purchase','Find the signed street deed and attached map','s','The objection identifies a specific remnant at the confluence.',
 ('f619','Council IV November 9 1807 p619 bottom, Spingler objection'),('f620','IV p620 opening, conditional signature'))
observation('03','In January 1808 Spingler sought cancellation and substitution of the street deed','Committee approval depended on execution and legal review','Locate the attorney’s return and recorded replacement','p','Authorization to review the replacement did not complete a substitution.',
 ('vol4','IV January 4 and 25 1808, lines 48090–48095 and 50584–50598'))
observation('11','Three interests in land leased from Spingler carried separate awards with a combined net balance of $451.10','The award does not identify three dwellings or prove payment','Trace the Treasurer’s warrant and lease sketches','s','The award names the Broadway leasehold interests affected by the opening.',
 ('f619','IV November 9 1807 p619 [322], three tenant awards and balance'),('vol4','IV November 23 1807 lines 43683–43710, separate demand and payment order'))
observation('04','The 1807 removal assessment names buildings of Burling and Dunham rather than a Spingler farmhouse','Exposure to a charge cannot identify the structure removed','Obtain the commissioners’ valuation roll','r','The charge against Spingler is not evidence that his farmhouse was removed.',
 ('f620','IV November 9 1807 p620 [323], named buildings and assessment'))
observation('04','The commissioner reported that Dunham still occupied his house in June 1807 despite payment for removal','The July notice is an order, with no date of clearance','Compare dated obstruction and possession returns','s','A named occupied structure appears in the Broadway opening record.',
 ('vol4','IV June 15 and July 6 1807 lines 32582–32597 and 33950–33971'))
observation('06','A February 1808 account puts Dunham’s kitchen and stairway in the street line and distinguishes the main dwelling','No surveyed doorway or precise lot tie','Recover the street jury plan','s','The commissioner distinguishes specific parts of the affected premises.',
 ('vol5','Council V February 29 1808 [192–193], lines 2121–2142 and 2153–2165'))
observation('05','The reported northwest corner projection was about 15 or 18 inches along an 80-foot street award','A later council report calls for a survey to determine the projection','Check the ordered survey against the deed','u','The commissioner’s estimate is insufficient to assign an edge to a drawn façade.',
 ('vol5','V February 1808 lines 2121–2126 and 2144–2156, November 1809 lines 49022–49042'))
observation('02','A December 1807 profile suggests one inch of rise per ten feet from Art Street towards the Bowery','The commissioner withheld a permanent grade recommendation','Find a final regulation profile with benchmarks','p','The pencil line was conditional on intersecting street positions.',
 ('vol4','IV pp685–686 lines 47748–47773, Broadway from Art Street to the Bowery'),('f686','IV p686 December 28 1807, first two paragraphs'))
observation('07','A January 1808 road opening order also sought winter employment','The order does not establish a passable or paved street','Check overseer payrolls and acceptance records','p','The committee sought commencement of work along the corridor.',
 ('vol4','IV January 4 1808 pp693–694 lines 48176–48207'))
observation('12','The retrospective Jenkins diagram places Dunham between Burling and Spingler heirs west of the road','The inset overlays later cross streets and cannot resolve the reported projection','Compare both sides to the council survey','s','The relative order is legible in this specific frontage diagram.',
 ('diagram','Jenkins p221 n262 upper diagram, x880–1315 y460–630 in 1943 by 3262 source'))
observation('02','A watercourse symbol borders the west ends of the three holdings in the later junction diagram','No single year, measured depth or channel width','Trace the source survey and drainage plan','u','The diagram gives no secure date for water beside the holdings.',
 ('diagram','Jenkins p221 n262, water label and double line x830–970 y425–940'))
observation('09','An 1807 drainage discussion identifies water from Broadway vented via Art and Bleecker Streets','These named outlets farther south cannot locate a pipe beneath Union Square','Find an upstream canal or drainage profile reaching the fork','d','Only context for the Art Street end of the Broadway works.',
 ('vol4','IV December 1807 [406–407], lines 46483–46494 and 46521–46526'))
observation('10','An application for hay scales at Broadway and Bowery was declined before a separate authorization at another fork','A renewed petition cannot transfer the later permit to this crossing','Check the scale inspector’s location register','r','The later authorization names Bloomingdale and Harlem, not this junction.',
 ('vol5','V lines 16277–16282, 28948–28951 and 38101–38104, September 1808 through May 1809'))
observation('11','The market committee supported a butcher stall at the Broadway and Bowery crossing in June 1809','Permission does not prove erection. The nearby shed entry concerns Fly Market','Look for stall rents or market inspections','p','The grant concerns a planned stall at the named crossing.',
 ('vol5','V June 12 1809 lines 38749–38758, stall grant and separate shed request'))
keys={r[:2] for r in notes}
assert keys=={r[:2]for r in trace} and len(keys)==len(notes)
assert len(set(r[:2] for r in scope))==len(scope)
assert len(set(r[-1] for r in scope))==len(scope)
table('review','id observation report limit next_check status',notes)
for name,group in [('trace',trace),('legacy',legacy)]:
    table(name,'id observation url locator sha256',group)
table('scope','id observation scope reason',scope)
out=dict(coverage=Counter(r[2] for r in scope),new=len(notes),legacy_notes=len(set(r[:2] for r in legacy)),legacy_links=len(legacy),trace=len(trace),
         previously_empty=sorted(set(r[0] for r in notes)-set(r['id']for r in previous)))
print(out)
document('audit',dict(**out,frames=frames,transects=profiles,
    tenant_gross_cents=27600+18500+9000,implied_deduction_cents=27600+18500+9000-45110,
    conditional_grade_pct=round(100/120,5)))
