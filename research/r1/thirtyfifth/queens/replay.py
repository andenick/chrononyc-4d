"""Offline R1AI Astoria evidence replay against R1AH and private scratch."""
import csv, hashlib, io, json, sys, re
from pathlib import Path
D=Path(__file__).resolve().parent
S=Path(sys.argv[1])
QA=S.parent/'ChronoNYC-R1AH/QA'
cfg=json.loads((D/'design.json').read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return list(csv.DictReader(p.open()))
def compare(name,text):
 p=D/name
 if '--author' in sys.argv:
  with p.open('xb') as f:f.write(text.encode())
 else:assert p.read_bytes()==text.encode(),p
for p in ['areas/report.json','routes-b/report.json','registry/matrix.csv','registry/observations.csv']:
 assert sha(QA/p)==cfg[p]
qa=json.loads((QA/'areas/report.json').read_bytes())
qn=[(k,v)for k,v in qa['items'].items()if k.startswith('astoria')]
assert len(qn)==5
for k,v in qn:
 assert sha(QA/'areas'/k)==v['sha256']
 assert v['state']['state']=='ready' and '4008898' in v['text']
 assert (v['state']['selection']=='withheld')==('1924-1924' in k)
rt=json.loads((QA/'routes-b/report.json').read_bytes())
assert rt['index']==qa['index'] and sha(QA/'routes-b/astoria_33_31-orbit.jpg')==rt['frames']['astoria_33_31-orbit']['sha256']
matrix={r['id']:int(r['R1T_through_R1AH_observations']) for r in rows(QA/'registry/matrix.csv')if r['id'].startswith('QN/')}
old=rows(QA/'registry/observations.csv')
catalog=json.load(open(S/'r1ah/d/site/review/archive/astoria_33_31.json'))
untied={(n['id'],n['observation']) for q in catalog['rows'] for n in q['notes'] if not n.get('trace')}
receipt={}
def source(key,name):
 path=S/name
 info=json.load(open(str(path)+'.json'))
 if info['sha256']:assert sha(path)==info['sha256'],name
 receipt[key]=dict(info,file=name)
for p in sorted((S/'ai-qn').glob('*.json')):source(p.stem,'ai-qn/'+p.stem)
for k in ['MH305','HGA-12-0_0','HGA-12-0_1']:source(k,'r1u-atlas/'+k)
for k in ('015_00000276','017_00000730','021_00000722','045_00000074','051_00001469'):
 source(k,'r1af-queens/ldpd_7031148_'+k)
for n,keys in [('aa','BIS REGISTER T95'),('ab','POSTQ RAMP EVENT HISTORY'),('ac','legacy scope'),('ad','early'),('ae','KU3930')]:
 for k in keys.split():source(k,'r1'+n+'-queens/'+k)
source('cp','r1d-mn/cp417.pdf')
def data(k):return json.loads((S/receipt[k]['file']).read_bytes())
assert [data('ia'+i)['response']['numFound'] for i in '014']==[0,0,0]
assert [int(re.search(r'returned <strong>(\d+)</strong>',(S/f'ai-qn/cu{i}').read_text()).group(1)) for i in range(8)]==[0,0,0,0,1,0,0,0]
assert 'ldpd_7031148_052_00000924' in (S/'ai-qn/cu4').read_text()
assert data('meta')['metadata']['date']=='1896'
post=data('POSTQ')
def signs(k):return [r for r in post if r['order_number']==k and 'sign_x_coord'in r]
times=[]
for id,side,code,window in [
 ('244486','N','R7-84','8-11AM'),('244487','S','R7-85','8-11AM'),
 ('847576','N','R7-84','8-11AM'),('847596','S','R7-85','8-11AM'),
 ('979742','N','SP-369C','8:30-10AM'),('979716','S','SP-357C','8:30-10AM')]:
 a=signs('S-'+id)
 assert len(a)==2
 days='MON & THURS' if side=='N' else 'TUES & FRI'
 for r in a:
  assert r['side_of_street']==side and r['on_street']=='31 AVENUE'
  assert {r['from_street'],r['to_street']}=={'33 STREET','34 STREET'}
  assert r['sign_code'].startswith(code) and window+' '+days in r['sign_description']
  times.append([r['order_completed_on_date'][:10],r['order_number'],side,r['sign_code'],days,window,r['sign_x_coord'],r['sign_y_coord']])
assert sorted(t[-2:] for t in times[6:8])==sorted(t[-2:] for t in times[10:12])
assert len(signs('C-826932'))==3
def emit(name,header,body):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(header.split(','));w.writerows(body);compare(name,s.getvalue())
emit('curbs.csv','order_completed,order,side,code,days,hours,x,y',times)
obs=[];tr=[];lg=[]
def cite(dest,key,k,loc):
 item=receipt[k]
 assert item['sha256'] and item['url'].startswith('https://')
 dest.append([*key,item['url'],loc,item['sha256']])
def note(q,title,limit,nxt,k,loc):
 key=('QN/E'+q.replace('.','/T'),title)
 assert key[0] in matrix
 obs.append([*key,'R1AI_QUEENS.md',limit,nxt,'open'])
 cite(tr,key,k,loc)
def prior(prefix,*sources):
 row,=[r for r in old if r['id'].startswith('QN/') and r['observation'].startswith(prefix)]
 key=(row['id'],row['observation'])
 assert key in untied
 for k,loc in sources:cite(lg,key,k,loc)
note('04.03','Kelsey dates farm subdivision and the opening of Jamaica and Second avenues to 1849','Retrospective account without station limits or lot numbers','Seek deposited division and opening map','k86','Kelsey 1896 p71 lower right, paragraph beginning In 1849 to Jamaica Avenues')
note('04.04','A 100 by 200 foot school site is reported on Academy Street','Site dimensions only. The adjacent picture depicts a different school','Recover Academy Street site deed','k86','Kelsey p71 last two lines, Fourth Ward school, beside Third Ward school picture')
note('04.11','The 1882 history reports a free school act on 16 March 1850 and a grant of eight lots in Astoria','Later account does not establish the lot widths','Locate school board minutes and grant','h309','Munsell p285 left, The Public Schools, first paragraph, No. 3')
note('04.08','Kelsey describes an Astoria ferry charter in 1864 and the earlier Manhattan terminus at 86th Street','The 92nd Street terminal belongs to a later account. The chart already marks a ferry','Recover the 1864 charter and earlier operator','k93','Kelsey p78 The New York and East River Ferry Company, last paragraph')
note('04.09','The 1896 account places the organization of Astoria Gas Company in 1853','This does not date a pipeline on Jamaica Avenue','Seek franchise and main plans','k36','Kelsey p23 right of Scene on the Shore Road, lower paragraph')
note('04.06','Astoria services in the 1850s used a village courthouse on Broadway','A use of shared space without a threshold location','Locate village courthouse plan','k103','Kelsey p88 German Second Reformed Protestant Church, 1854 to April 1856 paragraph below portrait')
note('05.03','Four lots on Second Avenue are identified for the German Second Reformed congregation','No lot numbers or east or west side given','Check Second between Grand and Jamaica against the deed','h316','Munsell p292 right column, paragraph following 5 December 1865 meeting')
note('05.04','Kelsey places the church between Grand and Jamaica on Second Avenue with dedication on 23 June 1867 and enlargement in 1889','Not Fourth Avenue. Similar text may derive from the same parish account','Check 1889 building account','k103','Kelsey p88 bottom paragraph, Second avenue, dedication and expenditure')
note('05.06','The congregation reports a parochial school teaching in English and German from November 1868 and an adjoining parsonage built in 1871','Shared or separate classrooms unknown','Find a contemporary floor plan','h316','Munsell p292 right, November 1st 1868 and following paragraph')
note('05.08','Kelsey routes an Astoria ferry branch via Vernon and Boulevard and associates electric power with 1893','No track placement at the target or service date for that branch','Recover Steinway track plan','k89','Kelsey p74 top paragraph, Dutch Kills line, Vernon and Boulevard, 1893')
note('05.09','The 1882 city water account reports iron mains only for the districts intended to be supplied','First Ward Belgian block and water text does not place a pipe on the Astoria parcel','Locate water board distribution plan','h307','Munsell p283 right column, iron pipe paragraph, and left First Ward bill')
note('05.05','The illustrated church at Newtown and Crescent shows a gabled front behind a fence and trees','The caption names Mount Carmel. This is an offsite negative control for the church near Jamaica','Check bearings against a period street map','k104','Kelsey p89 right photograph Church of Our Lady of Mt. Carmel and last paragraph, Newtown and Crescent')
note('08.11','In April 1969 opposite sides of 31 Avenue between 33 and 34 Streets carried different recorded no parking weekdays','Descriptions can be revised. A scheduled restriction does not prove actual cleaning or occupancy','Check dated sanitation schedules','POSTQ','DOT historical orders S-244486 and S-244487, April 2, R7-84 variants and R7-85, sign_description')
note('09.11','The recorded sanitation window on both faces falls from three hours in 1989 to ninety minutes in 1998 with the weekday pairs retained','Orders are endpoints only. The repeated south coordinates may be inherited','Verify effective hours with field photographs','POSTQ','DOT S-847576 and S-847596 vs S-979742 and S-979716, sign_description, both coordinate rows per order')
prior('1851 Hell Gate chart',('HGA-12-0_0','NOAA 369_5-0-1851 level 12 tile 0_0, Astoria detail x400–1100 y1060–1280'),('HGA-12-0_1','Same sheet tile 0_1 top left inlet x360–457 y78–160. Inlet name unresolved'))
prior('1851 Astoria landing',('HGA-12-0_0','NOAA 369_5-0-1851 level 12 tile 0_0, Astoria Ferry and road fragments x570–960 y1060–1280'))
for title in ('1882 ward description','1882 text traces'):prior(title,('MH305','Munsell p279 left column Third Ward, Sunswick Creek through Pearce, First and Webster'))
prior('1895 and 1896',('015_00000276','Record and Guide 9 February 1895 p242 x235–453 y815–870 Lathrop and Rapelje'),('017_00000730','18 April 1896 p684 x31–262 y729–863 and x455–685 y150–239, both starts'))
prior('Two published 97.7',('017_00000730','April 1896 p684 right x455–685 y150–239, two SE legs. Long NW leg indistinct'),('cp','CP417 sheet 316 native x1530–1820 y770–842 north 195.24 dimension west of 33 Street'))
prior('Two related mortgage',('017_00000730','18 April 1896 p684 right x455–685 y150–239, two preceding April 8 clauses including Same'))
prior('1898 Astoria foreclosure',('021_00000722','9 April 1898 p688 right x450–678 y355–412, Foreclos. Lathrop station indistinct'))
prior('1910 assessment',('045_00000074','1 January 1910 lower right Borough of Queens x440–681 y756–857, Pleasure Avenue'))
for prefix in ['1913 proposal','Tin roofing']:prior(prefix,('051_00001469','14 June 1913 p1265 upper left, first Long Island City entry, two sheds on railroad right of way'))
prior('BSA calendars',('early','BSA calendar 661-17-BZ and 739-22-S, block, lot, 25-34 to 25-38 on 33rd St'))
prior('BSA 343',('early','BSA calendar 343-19-BZ, premiseaddressstreet Jamaica Ave., Plank Road. Block and lot absent'))
prior('1903 CGS',('KU3930','Steinway School 1903 CGS description lines 97–106, coping and tanks, 13 ft scaffold'))
prior('The adopted CP417',('cp','Section 316 native x1770–2360 y842–957, Jamaica axis 39.7 then 41.7 by Patterson'))
prior('30-16 30 Drive appears',('BIS','DOB permit_si_no 162823, job 400088472, block 00591 lot 00009, issuance_date'))
prior('1995 census',('T95','Parks recordid 382274 and 382275 addresses, 218726 condition and address'))
prior('HPD registrations 943406',('REGISTER','HPD buildingid 943406 and 932905, bin, housenumber, block and lot'))
prior('HPD registration 417204',('HISTORY','HPD buildingid 417204 and 417206, bin and housenumber on 31 AVENUE'))
prior('DOT captured ramps',('RAMP','NYC DOT rampid 37801 and 37805 at cornerid 1039167, geocyclora. Negative ramp lengths excluded'))
prior('Permitted parade routes',('EVENT','event_id 209090 and 279227, event_location between 30 and 33 Streets and onward to 30 Avenue'))
prior('April 1969 order',('POSTQ','DOT S-244487, R7-85 rows, side S, distances 30 and 195'))
prior('Orders S-244485',('POSTQ','DOT S-244485, S-244486 and S-244487, April 2 1969 from_street, to_street and side'))
prior('Work order C-826932',('POSTQ','DOT C-826932, 1985-07-21, R6-1 rows with three distinct coordinates'))
prior('Order S-847596',('POSTQ','DOT S-847596 at 48 and S-244487 at 30, coordinate pairs (1005935,217426) and (1005933,217427) in feet'))
for prefix,ids in [('ACRIS deed BK','BK_6640014200456'),('FT_452','FT_4520001947352 and FT_4620002134162'),('FT_497','FT_4970002009697')]:
 prior(prefix,('scope','ACRIS legal, '+ids+', block, lot, street_number and easement'),('legacy','ACRIS master, '+ids+', recorded_datetime and doc_type'))
assert len({tuple(t[:2])for t in obs})==len(obs)
assert not untied.intersection(tuple(t[:2]) for t in obs)
assert len({tuple(t[:2]) for t in lg})==28
emit('review.csv','id,observation,report,limit,next_check,status',obs)
emit('trace.csv','id,observation,url,locator,sha256',tr)
emit('legacy.csv','id,observation,url,locator,sha256',lg)
compare('receipts.json',json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('new',len(obs),'previously empty',len({r[0]for r in obs if matrix[r[0]]==0}),'legacy notes',len({tuple(t[:2])for t in lg}),'legacy citations',len(lg),'checked receipts',len(receipt))
