"""Recheck private source cache and regenerate exact keys only with --write."""
import argparse, csv, io, json, gzip, hashlib
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--workspace', type=Path, default=Path('/workspace'))
p.add_argument('--write',action='store_true')
args=p.parse_args()
here=Path(__file__).resolve().parent
root=here.parents[3]
s=args.workspace/'scratch'
q=args.workspace/'ChronoNYC-R1AK/QA'
d=s/'r1ak/d/site/review/union_square'
read=lambda f:json.loads(f.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def output(file,b):
    path=here/file
    if args.write:
        path.write_bytes(b)
    assert path.read_bytes()==b, file
def table(name,header,rows):
    buf=io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows([header.split(),*rows])
    output(name+'.csv',buf.getvalue().encode())
def csvrows(f):
    return list(csv.DictReader(f.read_text().splitlines()))
prior=[(r['id'],r['observation']) for r in csvrows(here.parent.parent/'thirtyseventh/queue.csv') if r['id'].startswith('MN/') and r['need']=='locator']
assert len(prior)==52
sources={}
def pin(k,f,item):
    meta=read(item) if isinstance(item,Path) else item
    if meta.get('sha256'):
        b=f.read_bytes()
        if b[:2]==b'\x1f\x8b':
            b=gzip.decompress(b)
        assert hashlib.sha256(b).hexdigest()==meta['sha256'],k
    sources[k]=dict(meta,cache=str(f.relative_to(s)))
for f in sorted((s/'al-mn').glob('*.json')):
    pin(f.stem,f.with_suffix(''),f)
for k in ('book1','vol7','v70'):
    pin(k,s/'ak-mn'/k,s/'ak-mn'/(k+'.json'))
for k in ['st81','st85','miller188','nels42']:
    pin(k,s/'r1ab-manhattan'/(k+'.jpg'),s/'r1ab-manhattan'/(k+'.jpg.log'))
pin('arg',s/'r1ae-manhattan/arg.txt.gz',s/'r1ae-manhattan/arg.txt.log')
pin('laf',s/'r1af-manhattan/jenk2.s265.original.jpg',s/'r1af-manhattan/jenk2.s265.read')
pin('rand',s/'r1l-atlas/RA120',s/'r1l-atlas/RA120.json')
pin('homer',d/'1942.1471.jpg',next(x for x in read(here.parent.parent/'tenth/atlas/receipts.json') if x.get('url','').endswith('1942.1471_web.jpg')))
pin('bank',d/'Wurts-XLI.jpg',dict(sha256='28f802e3da29515bd4a954cf203ebd09422cb4ab57f8088b1dda8e1fb15f32f6',url='https://archive.org/download/the-new-york-architect_1907_15-16_plates/page/n84.jpg'))
for k,folder,file in [('jobs','twentyfifth','jobs.csv'),('cases','twentyfifth','cases.csv'),('change','twentysixth','results.json'),('core','twentysixth','survey.json'),('bands','twentyseventh','survey.json')]:
    path=here.parent.parent/folder/'manhattan'/file
    sources[k]=dict(url=str(path.relative_to(root)),sha256=sha(path),kind='prior derived analysis')
for key,num,word in [('book1',12617,'Nathaniel'),('book1',14835,'Fonerden'),('1813',32560,'Nathaniel'),('1817',43330,'Nathaniel'),('1817',26023,'David'),('1817',36235,'Stephen')]:
    assert word in gzip.decompress((s/sources[key]['cache']).read_bytes()).decode().split('\n')[num-1]
frames={}
for folder,names in [('areas',['union_square-'+a for a in ['1924-1924','1924-2026','1951-2026','1996-2026','2024-2026']]),('reader',['live-union_square-correction','offline-union_square-correction'])]:
    f=q/'final'/folder
    result=read(f/'report.json')
    assert result['index']==sha(s/'r1ak/d/site/index.html')
    for name in names:
        digest=sha(f/(name+'.jpg'))
        assert digest==(result['items'][name+'.jpg'] if folder=='areas' else result['frames'][name])['sha256']
        frames[name]=digest
review=[];trace=[];legacy=[];scope=[]
def link(key,src,desc):
    ref=sources[src]
    assert ref['sha256']
    return (*key,ref['url'],desc,ref['sha256'])
def add(id,obs,limit,next_,kind,reason,*items):
    key=('MN/'+id,obs)
    review.append((*key,'R1AL_MANHATTAN.md',limit,next_,'open'))
    scope.append((*key,kind,reason))
    trace.extend(link(key,*i) for i in items)
add('E03/T09','On 16 April and 21 May 1810 the Council acted on separate well requests at Broadway and Bowery','Two authorizations cannot count sunk wells or identify a watercourse','Recover Eighth Ward repair vouchers and well returns','proposal','Reynolds sought a well at his expense and Fonerden obtained the usual terms. Neither entry certifies construction.',('p167','Council VI p167, April 16, Reynolds petition between manure inspectors and vault petitions'),('p200','Council VI p200, May 21, Fonerden after Walker Street objections'))
add('E03/T11','Philip Vickar received warm-season permission for a meat stand at Broadway and Bowery on 9 July 1810','Seasonal permission supplies no building or opening day','Seek market license receipts by holder','proposal','The grant concerns selling at the crossing. Occupancy remains unverified.',('p272','Council VI p272, request before the separate two-well application'))
add('E04/T11','On 27 May 1811 a meat-sale request from Nathan Reynolds at the junction went to the Market Committee','Shorter given name and referral leave identity and operation open','Check market returns and separately indexed licenses','proposal','A committee referral does not renew the 1810 permission to Vickar.',('p600','Council VI p600, grouped petitions between water tax and Sunday law matters'))
add('E04/T03','Longworth places Nathaniel Reynolds in the grocery trade at the Bowery and Broadway junction in the 1812 and 1817 imprints','Repeated directory family with no corner, house number or title','Check leases and assessments for four competing corners','site','Both entries identify the junction. They do not position the grocery within the Ludlum gore.',('title','Longworth IA 1813 item, printed title foot July 4th 1812'),('d1812','Longworth p258, Nathaniel between Josiah and Sands, line wraps Broadway'),('d1817','Longworth 1817–18 p358, Nathaniel immediately above Robert'),('book1','Council VI OCR 48249–48255, October 1811 petition for the gore'))
add('E04/T09','The 17 June 1811 David Dunham Broadway vault permission has First Ward supervision','The line omits a house number. Later names and addresses do not identify the house.','Find the vault permit and ward plan separately','rejected','The shared surname and Broadway are insufficient to transfer this vault to the Eighth Ward junction.',('p633','Council VI June 17, vault paragraph above Coenties Slip'),('p167','Council VI April 16, earlier Eighth Ward junction authority'),('1817','Longworth 1817 OCR 26021–26023, two David Dunham entries at 45 Broadway'))
add('E04/T07','A 25 by 100 foot Ludlam lease reported August 1811 describes Delancey Street between Ridge and Pitt','Spelling variants also occur in Mott Street leases. No common boundary established.','Retrieve the October 1812 map and title by grantor','rejected','An explicit street call excludes the tempting dimensions from the Broadway and Bowery gore.',('book1','Council VI August 19 OCR 45430–45440, manuscript 403, and October 14 OCR 48249–48255'),('vol7','Council VII OCR 17155–17160 and 17433–17436, referral naming Stephen Ludlum and later map report'))
# Half cents are printed in both the interest and total.
assert 12500-6554==5946 and 5946+2347==8293
add('E04/T03','Jackson’s 1811 Broadway claim through Henry Post itemizes a $32.77 assessment on a $62.50 award','The award date differs by a day from the 1805 jury delivery and the earlier list includes a second name','Retrieve Post to Jackson deed and joint releases before joining the entries','district','The petition names the Broadway extension to Bowery. No lot is bounded. The deduction cannot be allocated to Spingler.',('book1','Council VI May 27 OCR 40447–40449, Henry Jackson ground petition'),('p617','Council VI June 3 p617 manuscript 285, Henry Post deed and warrant arithmetic'),('v70','Council IV August 26 1805 p70, jury date and Post and Slocum land amount'))
def old(i,k,detail):
    legacy.append(link(prior[i],k,detail))
old(2,'miller188','Miller 1864 p119, Union Square paragraph naming Everett and Union Square Hotel')
old(3,'arg','The Crayon January 1855 OCR 313–332 and 391–400, model complete and casting pending')
for i in [5,7]:
    old(i,'homer','Cleveland Museum of Art 1942.1471, Homer, rider near x500 y400, foreground streetcar and bottom caption')
old(6,'nels42','Nelson p39, Union Square and Equestrian Statue of Washington')
old(8,'miller188','Miller 1864 p119, Cheever and view to Academy at Irving')
old(12,'laf','Jenkins p224, Lafayette plate, bare branches and tree at curb right of hydrant')
old(13,'bank','Architecture May 1907 plate XLI, frontage and return. Exposure date unknown.')
old(15,'rand','Rand 1898 p115, northwest view, monument below park edge with traffic between')
old(17,'st81','Saltus and Tisné p28, southeast island and cast iron spikes')
old(17,'st85','Saltus and Tisné p30, southwest corner and balustrade')
old(34,'jobs','DOB extract, BIN 1087725 DM rows on 00848, lots 33 through 38')
old(35,'change','addresses array, five records on 1080755, modified 2024-02-27, distances to MN13 and MN19')
old(35,'cases','Former footprint IDs 44755 and 44756, Merged, last edited 2024-02-27')
old(37,'jobs','Jobs 123923102 and 121206408, block 843 lot 39')
old(37,'cases','Object 45369, Alteration, successor 1091051')
old(39,'bands','4920 and 9306, MN19 shared versus MN13 shared, absolute medians')
old(43,'core','9306 deep_abs_median for MN13 and MN19, 43.62 and 56.89 m')
old(44,'bands','4920 and 9306, MN03 own first versus third band')
old(51,'change','scores arrays, last two entries of MN03 versus control_MN03 and control_MN19')
get=lambda k:root/sources[k]['url']
assert sorted(int(r['lot']) for r in csvrows(get('jobs')) if r['job_type']=='DM' and r['bin__']=='1087725')==list(range(33,39))
assert sum(r['bin']=='1080755' and r['modified']=='2024-02-27' for r in read(get('change'))['addresses'])==5
core=read(get('core'))['9306']
assert round(core['MN19']['deep_abs_median']-core['MN13']['deep_abs_median'],2)==13.27
for flight in ['4920','9306']:
    a=read(get('bands'))[flight]
    assert a['MN03']['own'][0]['abs_median']+14<a['MN03']['own'][2]['abs_median']
    assert min(i['abs_median'] for i in a['MN19']['shared'])>max(i['abs_median'] for i in a['MN13']['shared'])
table('review','id observation report limit next_check status',review)
table('scope','id observation scope reason',scope)
table('trace','id observation url locator sha256',trace)
table('legacy','id observation url locator sha256',legacy)
output('receipts.json',(json.dumps(dict(design=sha(here/'design.json'),registry=sha(q/'registry/observations.csv'),sources=sources,frames=frames,index=result['index']),indent=2,ensure_ascii=False)+'\n').encode())
print(len(review),len(trace),len(legacy),len(set(i[:2] for i in legacy)),len(frames))
