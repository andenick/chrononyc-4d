"""Replay only on a new scratch cache. Bounded public catalog and PD facsimiles."""
from pathlib import Path
import datetime,json,hashlib,requests,sys,concurrent.futures
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
jobs={}
def add(k,u,cap=135000,**params):
 jobs[k]=(requests.Request('GET',u,params=params).prepare().url,cap)
def fetch(k):
 url,cap=jobs[k]
 p=root/k
 r=root/(k+'.json')
 if r.exists():return
 meta={'url':url,'sha256':None,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with requests.get(url,stream=True,timeout=12) as resp:
   meta['status']=resp.status_code
   data=resp.raw.read(cap+1,decode_content=True)
   if len(data)<=cap and resp.status_code==200:
    with p.open('xb')as out:out.write(data)
    meta.update(size=len(data),sha256=hashlib.sha256(data).hexdigest())
 except requests.RequestException as e:meta['status']=type(e).__name__
 with r.open('x')as out:json.dump(meta,out)
 print(k,meta['status'],meta.get('size'),flush=True)

def run():
 with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(fetch,jobs))
def find(k,q):
 add(k,'https://archive.org/advancedsearch.php',350000,q=q,output='json',rows=100,**{'fl[]':['identifier','title','date']})
def scan(k,book,n,w=980):add(k,f'https://archive.org/download/{book}/page/{n}_w{w}.jpg',3500000)
def text(k,book):add(k,f'https://archive.org/download/{book}/{book}_djvu.txt',6200000)
def meta(k,ident):add(k,'https://archive.org/metadata/'+ident,490000)
for i,q in enumerate([
'title:("New York") AND title:(atlas OR maps OR surveys) AND (Manhattan OR Bromley OR Robinson) AND date:[1855 TO 1915]',
'title:("New York") AND title:(road OR survey OR maps) AND date:[1760 TO 1855]',
'title:("New York") AND title:("stage" OR "old post road" OR "stagecoach" OR "turnpike" OR "Boston post road") AND date:[1720 TO 1930]',
'title:("New York") AND title:("colonial" OR "old New York") AND (roads OR taverns OR coaches OR transportation) AND date:[1783 TO 1930]',
'title:("City of New York") AND creator:(Bromley OR Robinson OR Dripps OR Viele OR Perris) AND date:[1850 TO 1925]',
'title:("New York") AND title:(taverns OR inns OR roads OR transportation OR "stage lines") AND date:[1800 TO 1930]',
'title:("New York") AND title:("Bowery" OR "Broadway") AND date:[1800 TO 1929]',
'title:("New York") AND title:("old streets" OR "landmarks" OR "street maps") AND date:[1800 TO 1929]',
'title:("Boston Post Road" OR "Boston post-road" OR "King s highway" OR "old stage roads") AND date:[1800 TO 1930]',
'title:("Atlas of the City of New York") AND date:[1853 TO 1929]',
'title:("New York") AND title:("guide" OR "directory" OR "pocket") AND date:[1700 TO 1783]'
]):find('s'+str(i),q)
run()
A='ldpd_6072313_000'
J='oldbostonpostroa00jen'
P='atlas_city_of_new_york_manhattan01phil'
T='oldtavernsofnewy00bayl'
for k,b in [('a',A),('j',J),('p',P),('t',T)]:
 meta(k+'m',b);text(k+'t',b)
 add(k+'s','https://archive.org/download/'+b+'/'+b+'_scandata.xml',2300000)
for i,q in enumerate(['title:("new york") AND title:("stage lines" OR "colonial roads" OR "transportation" OR "highways" OR "coaches") AND date:[1800 TO 1930] AND NOT collection:davidrumsey','title:("New York") AND title:("wills" OR "abstracts of wills") AND date:[1870 TO 1930]','title:("new york") AND title:("water supply" OR "underground" OR "geology" OR "topography") AND date:[1800 TO 1930] AND NOT collection:davidrumsey','title:("New York") AND title:(newspapers OR "gazette" OR "rivington") AND date:[1760 TO 1783]','title:("New York") AND title:("Bowery" OR "Bloomingdale Road") AND date:[1800 TO 1929] AND NOT collection:davidrumsey']):find('s'+str(i+11),q)
for i in [0,1,2,3]:scan("a"+str(i),A,"n"+str(i),660)
run()
for n in [23,24,74,77,78,104,105]:scan('j'+str(n),J,n,615)
meta('am2',A)
for i,q in enumerate(['title:("Madam Knight" OR "Sarah Kemble Knight" OR "Madam Knights") AND date:[1800 TO 1930]','title:("William Dunlap") AND title:("New York" OR diary) AND date:[1780 TO 1930]','title:("Evacuation day" OR "Anniversary of the evacuation" OR "Evacuation of New York") AND date:[1783 TO 1930]']):find('s'+str(i+16),q)
run()
K='journalsofmadamk00knig'
E='evacuationday17800rikeiala'
for k,b in [('k',K),('e',E)]:meta(k+'m',b);text(k+'t',b)
for n in [8,7,15,16,17,18]:scan('a'+str(n),A,'n'+str(n),655)
for n in [157,314,315]:scan('t'+str(n),T,n,590)
scan('e5',E,5,570)
scan('pold','ldpd_11894524_004','n28',1400)
run()
for n in [19,20,21,22,23]:scan('a'+str(n),A,'n'+str(n),670)
for n in [55,56]:scan('k'+str(n),K,n,540)
for n in [9,10,11,12,13]:scan('e'+str(n),E,n,540)
scan('t347',T,347,570)
scan('eother','centennialcelebr00bret',5,640)
run()
for n in [1300,2550]:scan("a22_"+str(n),A,'n22',n)
scan('a2b',A,'n2',395)
for n in [21,22,75,76,106]:scan('jj'+str(n),J,n,540)
for b,k,i in [(K,'k',8),(E,'e',4),(J,'j',6),(T,'t',8)]:scan(k+"title",b,"n"+str(i),445)
for i,q in enumerate(['"Ludlum" AND ("Bowerie" OR "Union Place" OR "Union Square") AND date:[1799 TO 1840]','"Union Square" AND "tenant" AND year:1975','title:("New York") AND title:("survey" OR "street commissioner" OR "common council") AND year:1812','"Bowery" AND "Spingler" AND date:[1740 TO 1784]']):find('s'+str(i+19),q)
run()
scan('eotherb','centennialcelebr00bret',5,450)
scan('e11b',E,11,390)
scan('e10b',E,10,385)
scan('k55b',K,55,360)
scan('k56b',K,56,360)
scan('t347b',T,347,370)
scan('kfirst',K,'n5',360)
scan('j74b',J,74,340)
scan('j23b',J,23,340)
scan('jj104',J,104,340)
scan('jj105',J,105,340)
meta("cmeta","centennialcelebr00bret")
run()
