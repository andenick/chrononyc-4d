"""Bounded public metadata, historical works and non-owner municipal facts only."""
import json,sys,requests,hashlib,datetime,concurrent.futures
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
jobs={}
ia='https://archive.org/'
def add(k,u,cap=175000,**kw):jobs[k]=(requests.Request('GET',u,params=kw).prepare().url,cap)
def scan(k,book,n,w=1100):add(k,f'{ia}download/{book}/page/{n}_w{w}.jpg',950000)
def text(k,book):add(k,f'{ia}download/{book}/{book}_djvu.txt',5000000)
def ny(key,ref,sel,where,group=''):
 args={'$select':sel,'$where':where,'$limit':500}
 if group:args['$group']=group
 add(key,'https://data.cityofnewyork.us/resource/'+ref+'.json',390000,**args)
def fetch(k):
 u,cap=jobs[k]
 p=out/(k+'.json')
 if p.exists():return
 rec=dict(url=u,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=None)
 try:
  with requests.get(u,stream=True,timeout=19)as resp:
   rec['status']=resp.status_code
   if resp.status_code==200:
    data=resp.raw.read(cap+1,decode_content=True)
    if len(data)<=cap:
     with (out/k).open('xb')as f:f.write(data)
     rec.update(size=len(data),sha256=hashlib.sha256(data).hexdigest())
    else:rec['oversize']=True
 except requests.RequestException as e:rec.update(status=type(e).__name__)
 with p.open('x')as f:json.dump(rec,f)
 print(k,rec['status'],rec.get('size'),flush=True)
def run():
 with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(fetch,jobs))
def find(k,q):
 add(k,ia+'advancedsearch.php',180000,q=q,output='json',rows=45,**{'fl[]':['identifier','title','date']})
riker='annalsofnewtowni00rike'
scan('mill',riker,325,1250)
scan('next',riker,161)
for i,q in enumerate(['title:("Indian deeds") AND "Long Island"','title:("deeds") AND "Albany" AND "secretary of state"','title:("Long Island City") AND date:[1840 TO 1930]','title:("Newtown") AND "Queens" AND date:[1700 TO 1930]','title:("calendar of") AND "New York" AND ("patents" OR "land papers")','title:("New York historical") AND ("Indian" OR "patents") AND date:[1800 TO 1930]','title:("Long Island") AND ("patents" OR "Indian deeds") AND date:[1800 TO 1930]','title:("Queens county") AND date:[1700 TO 1927]','title:("Astoria") AND "Queens" AND date:[1700 TO 1930]']):find('ia'+str(i),q)
for i,q in enumerate(['survey monuments','street address range','Queens dimensions tax assessments','Queens valuation tax class','street name old Queens','Queens address points assignment']):
 add('ny'+str(i),'https://api.us.socrata.com/api/catalog/v1',250000,q=q,domains='data.cityofnewyork.us',limit=10)
for i,u in enumerate(['https://www.archives.nysed.gov/research/res_tips_011_land_patents.shtml','https://findingaids.nysed.gov/do/maintained/NYSA-A0272-78.xml','https://findingaids.nysed.gov/do/maintained/NYSA-A0453-78.xml','https://www.archives.nysed.gov/research/land-records','https://www.archives.nysed.gov/research/land-records-deeds','https://www.archives.nysed.gov/research/land-records-patents']):add('state'+str(i),u,450000)
if __name__=='__main__':run()
for k,i in [('grant','calendarofnycolo00alba'),('county','historyofqueensc00unse'),('olden','cu31924032193769'),('trow','trowbusinessdire1908newy')]:text(k,i)
for i,term in enumerate(['title:("Indian deeds") AND date:[1700 TO 1929]','title:("New-York" AND "land papers") AND date:[1780 TO 1929]','title:("Indians" AND "Long Island") AND date:[1750 TO 1929]','title:("Indian" AND "Long Island") AND date:[1750 TO 1929]','title:("Long Island") AND creator:(Tooker) AND date:[1750 TO 1929]','title:("Indian" AND "Queens") AND date:[1750 TO 1929]','title:("New York" AND "historical manuscripts") AND date:[1750 TO 1929]']):find('ia'+str(10+i),term)
for id in ['qpsp-bm9z','rgy2-tti8','cqds-77ys','2v4z-66xt','3mf9-qshr','u9wf-3gbt','kj4p-ruqc','wvxf-dwi5','cspg-mfpt','i9pf-sj7c']:add('schema'+id,'https://data.cityofnewyork.us/api/views/'+id+'.json',350000)
if __name__=='__main__':run()
county='historyofqueensc00unse'
for page in (266,270,274,279):scan('q'+str(page),county,page,900)
trow='trowbusinessdire1908newy'
text('grant2','calendarofnycolo00newy')
for k in ['1904','1907']:text('trow'+k,'trowbusinessdire'+k+'newy')
ny('hpd','kj4p-ruqc','buildingid,boroid,housenumber,lowhousenumber,highhousenumber,streetname,block,lot,bin,legalstories,recordstatus',"boroid='4' and ((block=623 and lot in(38,39,137)) or (block=625 and lot in (108,79)) or (block=626 and lot in (7,11)))")
ny('hpdgeo','kj4p-ruqc','buildingid,boroid,housenumber,lowhousenumber,highhousenumber,streetname,block,lot,bin,legalstories,recordstatus',"bin in (4008898,4008899,4009053,4009059,4009050,4009062)")
ny('hpdnum','kj4p-ruqc','buildingid,boroid,housenumber,lowhousenumber,highhousenumber,streetname,block,lot,bin,legalstories,recordstatus',"boroid=4 and ((block=623 and lot in(38,39,137)) or (block=625 and lot in (108,79)) or (block=626 and lot in (7,11)))")
ny('pt','u9wf-3gbt','bin,base_bbl,geom_source,feature_code,ground_elevation,height_roof,construction_year,the_geom',"bin in ('4008898','4008899','4009053','4009059','4009050','4009062')")
if __name__=='__main__':run()
calendar='calendarofnycolo00newy'
for n in [74,96,103]:scan('land'+str(n),calendar,n,1000)
scan('lawrence','cu31924032193769',83)
for k,b in [('toc',trow),('pages',county),('cal',calendar)]:add(k,f'{ia}download/{b}/{b}_scandata.xml',2500000)
if __name__=='__main__':run()
for n in (925,923,763):scan('t'+str(n),trow,'n'+str(n),1000)
for n in (305,310,315):scan('c'+str(n),county,'n'+str(n),960)
add('times',ia+'download/cu31924032193769/cu31924032193769_scandata.xml',2000000)
if __name__=='__main__':run()
for n in (292,296,300,304):scan('c'+str(n),county,'n'+str(n),960)
scan('lawyers',trow,'n926',1050)
scan('land104',calendar,104,1000)
scan('countytitle',county,'n6',800)
for i in [86,92,98]:scan('o'+str(i),'cu31924032193769','n'+str(i),1000)
if __name__=='__main__':run()
scan('corner',trow,'n924',1200)
scan('farm','cu31924032193769','n90',1000)
scan('business',county,'n297',1000)
scan('title',trow,'n6',1000)
if __name__=='__main__':run()
