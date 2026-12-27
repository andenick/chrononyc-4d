"""Verify private cache bytes, compute cross-feet in cents and reproduce exact registry keys."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--workspace', type=Path, default=Path('/workspace'))
p.add_argument('--write', action='store_true')
args = p.parse_args()
here = Path(__file__).resolve().parent
s = args.workspace/'scratch'
q = args.workspace/'ChronoNYC-R1AJ/QA'
design = json.loads((here/'design.json').read_bytes())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def output(name, b):
    if args.write:
        (here/name).write_bytes(b)
    assert (here/name).read_bytes()==b, name
def table(name, header, data):
    stream = io.StringIO()
    csv.writer(stream, lineterminator='\n').writerows([header.split(), *data])
    output(name+'.csv',stream.getvalue().encode())

for file, digest in design['before'].items():
    assert sha((q/'registry'/file).read_bytes())==digest
with (q/'registry/observations.csv').open() as f:
    prior=[(r['id'],r['observation']) for r in csv.DictReader(f) if r['id'].startswith('MN/')]
assert len(prior)==178
new, direct, legacy, scope=[],[],[],[]
receipts={}
def pin(key, path, metadata):
    item=json.loads(metadata.read_bytes())
    if item.get('sha256'):
        raw=path.read_bytes()
        if raw.startswith(bytes([31,139])):
            raw=gzip.decompress(raw)
        assert sha(raw)==item['sha256'],key
    receipts[key]=item
cache=s/'ak-mn'
for meta in sorted(cache.glob('*.json')):
    if meta.stem!='design':
        pin(meta.stem,meta.with_suffix(''),meta)
for name, folder in [('vol4','aj-mn'),('f619','aj-mn'),('f620','aj-mn'),
                     ('v6p80','ai-mn'),('leaf168','ai-mn')]:
    pin(name,s/folder/name,s/folder/(name+'.json'))
for name in ['hobb','ap','nyt01-02','nyt01-03','wed','jul0','ta1954','ta1957','ta1958','ta1959','ta1961','ta1966']:
    d=s/('r1ae-manhattan' if name.startswith('ta') else 'r1ad-manhattan')
    pin(name,d/(name+'.txt.gz'),d/(name+'.txt.log'))
d=s/'r1ad-manhattan'
pin('lincoln',d/'ap.36.jpg',d/'ap.36.jpg.log')
frames={}
for folder,names in [('areas',['1924-1924','1924-2026','1951-2026','1996-2026','2024-2026']),
                     ('shelf',['1280-plate0','1280-plate1','1280-plate2','1280-statue'])]:
    report=json.loads((q/'final'/folder/'report.json').read_bytes())
    assert report['index'].startswith('6748ffa68b44')
    for token in names:
        stem='union_square-'+token
        path=q/'final'/folder/(stem+'.jpg')
        digest=sha(path.read_bytes())
        row=report['items'][path.name] if folder=='areas' else report['frames'][stem]
        assert row['sha256']==digest
        frames[str(path.relative_to(q))]=digest

# Independent transcription from IV pp70,132,619,620,643. Do not net the two proceedings.
land=[145000,45700,45000,133500,118700,6250,5000,4500,3500]
structures=[100000,90000,5000]
assert (sum(land),sum(structures),sum(land+structures))==(507150,195000,702150)
warrants=[123700,4500,5000,49200]
assert warrants==[land[4]+structures[2],land[7],land[6],land[1]+land[8]]
assert sum(warrants)==182400
assert 257500-(land[3]+structures[1])==34000
assert land[0]+structures[0]==245000
gross=sum([27600,18500,9000])
net=45110
assert gross-net==9990 and gross-net+20910==30900
assert net+20910==66020 and 66020-30900==35120
def links(target, pair, sources):
    for key,locator in sources:
        rec=receipts[key]
        assert rec['sha256']
        target.append((*pair,rec['url'],locator,rec['sha256']))
def add(cell, claim, limit, need, category, why, *sources):
    pair=('MN/'+cell,claim)
    assert pair not in prior and all(row[:2]!=pair for row in new)
    new.append((*pair,'R1AK_MANHATTAN.md',limit,need,'open'))
    scope.append((*pair,category,why))
    links(direct,pair,sources)

south=('v6p80','Stokes VI p80, Brevoort Farm A and B, 1667 and 1668 confirmations compared with the tract divisions at left')
north=('leaf168','Stokes VI p81, Grant to Simon Congo, left column, annotation history and two 1760 parts')
add('E02/T02','The swamp boundaries in the 1667 and 1668 confirmations describe the southern holdings, outside the separately described 45 acres','Later compiled grant abstracts cannot fix a wetland edge at the square','Recover original grant bounds and compare hydrology independently','rejected','The swamp call is attached to a different tract. It cannot delineate water at the later Spingler farm.',south,north)
add('E02/T03','Stokes traces the early 45-acre attribution to an annotated map and 1877 letter and marks intervening deeds unrecorded','A retrospective chain with an unidentified intermediary','Locate surviving deed evidence before assigning any early owner','unresolved','The chain leading to the two later farms contains explicit gaps.',north)
add('E03/T07','An 1803 committee proposed an 80-foot Broadway extension across the Bowery conditional on cessions','The direction changes toward the Middle Road and does not confer title','Find the cession schedule and parcel plan','proposal','The width belongs to the conditional extension across the junction.',('book0','Council III July 11 1803 lines 22542–22594, owners and resolution'))
add('E03/T07','In 1804 the Council referred to plan No. 2 and asked about voluntary cessions and possible changes','The plan itself is missing from this passage','Recover the plan held by the Street Commissioner','proposal','The instruction seeks cessions and still allows alterations.',('book0','III May 28 1804 lines 35447–35460 near manuscript 459'))
add('E03/T03','Henry Splingler and others opposed taking Broadway through their land in June 1804','The variant spelling and later conditional agreement do not prove a parcel match','Compare the signed petition with the street deed','site','The petition identifies Broadway through the objectors’ land toward Bowery.',('iii549','III p549 June 25 1804, petition between Judah and Wade'))
add('E03/T03','An April 1805 report distinguishes a conditional cession leaving a gore from Dunham and both Burlings','Faint print and no appended plot in this reading','Obtain Hunn’s underlying return for Art Street to Tulip tree','site','The report specifies the corridor and distinguishes the objectors.',('iii734','III p734 April 22 1805 after manuscript 183, paragraph beginning The Street Commissioner'),('book0','III OCR lines 49044 and 49131–49154, session and jury request. Use scan for damaged type'))
jury=('v70','IV p70 lower half, jury summary for extending Broadway, Hunn report printed under August 26 1805')
deed=('v132','IV p132 January 27 1806, deeds accepted at manuscript 455 and final four warrant rows')
add('E03/T04','The 1805 Broadway jury total of $7021.50 includes $50 for moving a fence in the $1950 building column','Two building amounts and one fence item cannot count houses','Find the signed verdict and attached valuation schedule','district','The account spans an extension with several owners.',jury)
add('E03/T03','The four upper Broadway deeds accepted January 27 1806 accompany warrants totaling $1824','Name variants and grouped sums leave original parcel boundaries uncertain','Check deed book folios and acknowledgments','district','The four transfers concern an entire extension, without a corner schedule.',jury,deed)
add('E03/T03','Thomas Burling’s later $2575 warrant exceeds his initial combined jury entries by $340','A new-trial motion does not explain the adjustment by itself','Retrieve the court’s disposition and amended schedule','unresolved','The same name and project recur but the basis changed or is missing.',jury,('vol4','IV lines 4537–4551 motion and 9638–9653 warrant 20 before February 17 meeting'))
add('E03/T11','The 1807 Broadway award appears in the payment orders as No. 529 for $451.10 to Hunn','An order is neither a receipt nor a second award','Locate the paid voucher and three releases','site','Payee, amount and purpose cross-check the Spingler tenant order.',('vol4','IV lines 43671–43711 November 23 order distinguishing Angevine collection'),('v643','IV p643 under manuscript 364, last warrant, No. 529'))
add('E03/T03','Implied tenant assessments of $99.90 plus $209.10 reproduce the $309 baseline in Hunn’s account','The allocation to each tenant remains unknown','Find the original assessment roll and abatements','site','The comparison uses amounts in the same two-page report.',('f619','IV p619 November 9 1807, three tenant amounts and net'),('f620','IV p620, Spingler charge, total exposure and difference'))
add('E03/T07','The 1807 perpetual square condition concerns the arsenal grant at Post and Bloomingdale Roads','A different triangular parcel cannot define Union Square','Trace the separate conditional arsenal grant','rejected','The grant ties the triangle to Old Potter’s Field and a different road pair.',('vol4','IV lines 43901–43911, federal grant dated November 17 and condition'))
add('E03/T05','On April 9 1810 the attorney reported a recent survey of Dunham’s projection by Hunn’s successor','The measured distance is absent from the report','Find the drawing filed with Van Hook’s abatement recommendation','site','An earlier obstruction is identified, but its extent remains unknown.',('book1','VI pp156–157 lines 11992–12015, Jarvis complaint and survey'),('img157','VI p157 top, April 9 1810, survey and abatement order'))
add('E03/T04','An August 1810 memorial challenged an assumed removal of Dunham’s obstruction and Dunham responded','No final clearance inspection or identification of the surviving part','Find the committee report after August 22','site','The objection specifies the projecting Broadway house.',('vi311','VI p311 Spingler and Fonerden memorial and renewed removal order'),('book1','VI lines 21656, 21761–21770 and 21883–21922, August 13 and 22 sessions'))
add('E04/T03','In October 1811 petitioners sought public purchase of Stephen Ludlum’s Broadway and Bowery gore before building','The request cannot identify the earlier Spingler remnant','Check the Ludlum deed and overlap with older plans','proposal','Petitioners requested a purchase to keep this land vacant.',('img727','VI p727 October 14 1811 bottom, petition after manuscript 83'),('book1','VI lines 48249–48260, continuation and referral'))
add('E04/T07','In October 1812 the commissioner reported a map of the Broadway and Bowery gore and the Board declined further action','The minutes do not provide corners or show subsequent construction','Seek the October 12 map and signed title schedule','site','The previous meeting names Ludlum at this intersection.',('vol7','VII lines 17155–17157 Ludlum, 17206 next meeting, 17433–17436 report'),('vii278','VII p278 October 12 1812, second map report after Ridgeway lease'))
for key in ['U1932_TEXT','U1936_TEXT','U1976_TEXT','ART']:
    root=s/('r1c-mn' if key=='ART' else 'r1b-mnqn')
    pin(key,root/key,root/(key+'.json'))
study=('U1976_TEXT','DCP 1976 lines 795–805 Mays shoppers and lines 945–952 Map 10 circulation observations')
add('E09/T11','DCP observed pedestrians near Mays and Klein’s in 1974 and surveyed 400 shoppers passing Mays in spring 1975','Corrects the earlier merged date and sample in R1AC. No continuous crowd series','Recover Map 10 count intervals and the 1975 questionnaire separately','site','Two successive observations concern different samples on Fourteenth Street.',study)
def old(i,*sources):
    links(legacy,prior[i],sources)
old(55,('ap','Appleton 1881 lines 1722–1732 and 1760–1767, Lafayette and sparrows'))
old(61,('hobb','Hobbs 1889 theatre list line 4015'))
old(62,('lincoln','Appleton p21, scan n36, open carriage approach beside Lincoln'))
old(64,('hobb','Hobbs lines 4202–4209, Broadway and University Place'))
old(67,('ap','Appleton lines 1752–1756, north plaza gas lamps'),('hobb','Hobbs lines 517–522, special occasions'))
old(74,('ap','Appleton lines 1756–1760, reviewing officers on balcony'))
old(103,('nyt01-02','New York Times January 2 1929 p23, lines 34164–34182 furniture move'))
old(105,('wed','New York Times January 9 1929 p2, lines 1875–1897, northwest gap'))
old(111,('nyt01-03','New York Times January 3 1929 p10 lines 10160–10191 first executive'))
old(121,('ART','NYC Parks M089 number 766, dedicated field'),('U1932_TEXT','Centennial account lines 472–474 erection chronology'))
old(124,('U1936_TEXT','Tammany 1936 lines 388–394, raising at 9 o’clock'))
old(125,('jul0','New York Times July 5 1929, lines 108–119 and 6164–6169 dedication caption'))
old(126,('U1932_TEXT','Centennial luncheon lines 268–280, Hotel America site'))
old(132,('ta1957','NYCTA FY57 lines 849–859 Lexington Avenue'),('ta1958','NYCTA FY58 lines 795–803 Lexington Avenue'))
old(135,('ta1958','NYCTA FY58 lines 795–803 gap fillers'))
old(137,('ta1966','NYCTA FY66 lines 989–994, six cameras on northbound platform'))
old(138,('ta1954','NYCTA FY54 lines 5028–5037, $57,000 control room and wiring'))
old(139,('ta1959','NYCTA FY59 lines 1414–1424 Lexington line completed lighting'),('ta1961','NYCTA FY61 lines 853–881, BMT 14th Street line completed lighting'))
for i,loc in [(142,'1630–1636 slope grading'),(146,'1630–1639 replacement of steps'),(148,'954–961 four intersections'),(149,'909–916 Transit Authority station counts'),(150,'1654–1658 basin realignment'),(152,'1611–1615 and 1649–1655 hedge and island')]:
    old(i,('U1976_TEXT','DCP 1976 OCR lines '+loc))
# Preserve the exact old key while making the contradiction explicit in its locator.
old(153,('U1976_TEXT','Correction: DCP lines 945–948 give 1974 circulation observations. Lines 801–803 date the Mays shopper survey to spring 1975.'))
header='id observation url locator sha256'
table('trace',header,direct)
table('legacy',header,legacy)
table('review','id observation report limit next_check status',new)
table('scope','id observation scope reason',scope)
output('receipts.json',(json.dumps(dict(sources=receipts,frames=frames,design=sha((here/'design.json').read_bytes())),indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
print(len(new),'open,', len(direct),'new references,',len(legacy),'older references for',len(set(row[:2] for row in legacy)),'notes')
