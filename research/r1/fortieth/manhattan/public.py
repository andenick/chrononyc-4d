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
for i,q in enumerate([
'title:("New York") AND title:(map OR plan) AND date:[1802 TO 1841]',
'"New York" AND "Ludlum" AND "Bowery" AND date:[1799 TO 1855]',
'"New York" AND "Ludlam" AND "Bowery" AND date:[1799 TO 1855]',
'title:("union place" OR "union square") AND ("New York" OR Manhattan) AND date:[1810 TO 1880]',
'title:("city of new york") AND title:(atlas OR maps OR wards) AND date:[1800 TO 1860]',
'title:("New York") AND creator:(Poppleton OR Randel OR Colton OR Burr OR Hooker) AND date:[1800 TO 1855]',
'title:("new york city") AND title:("street commissioner" OR "Common council papers" OR "common council documents") AND date:[1808 TO 1929]',
'title:("Union Square") AND ("Manhattan" OR "New York") AND year:1975',
'title:("New York") AND title:("ward" OR "wards") AND date:[1800 TO 1840]',
'title:("New York") AND title:(guide OR directory) AND date:[1811 TO 1832]',
'title:("New York") AND title:("map") AND date:[1842 TO 1857]'
]):find(f's{i}',q)
for i,q in enumerate(['Common Council papers','Ludlum','Ludlam','Street Commissioner']):
 add('cat'+str(i),'https://a860-collectionguides.nyc.gov/search',q=q)
add('loc','https://www.loc.gov/maps/',q='New York Bowery',dates='1805/1815',fo='json')
run()

M='mma_the_city_of_new_york_longworths_explanatory_map_and_plan_380748'
B='bluntsstrangersg1817blun'
W='newyorkasitisin100will_0'
P='ldpd_11894524_00'
add('met','https://collectionapi.metmuseum.org/public/collection/v1/objects/380748')
def meta(k,ident):
 add(k,'https://archive.org/metadata/'+ident,400000)
for k,b in [('m0',M),('b0',B),('w0',W),('p3',P+'3'),('p4',P+'4'),('p5',P+'5'),('p6',P+'6')]:meta(k,b)
for k,b in [('bt',B),('wt',W),('pt3',P+'3'),('pt4',P+'4')]:text(k,b)
for k,b in [('bs',B),('ws',W),('ps3',P+'3'),('ps4',P+'4')]:add(k,'https://archive.org/download/'+b+'/'+b+'_scandata.xml',1900000)
find('ward','"Union Square" AND ("ward" OR "Perris" OR "New York map") AND date:[1804 TO 1860]')
find('mapc','"Map of the city of New York" AND date:[1802 TO 1843] AND NOT collection:davidrumsey')
find('mapc2','"City of New York" AND "Union Place" AND date:[1810 TO 1844]')
find('ward2','"New-York" AND "wards" AND "Bowery" AND date:[1800 TO 1840]')

run()

for n in [37,36,35,34,0,1]:scan('v'+str(n),P+'4','n'+str(n),1280)
for k,b,n,w in [('blunt',B,'n6',1850),('blunt2',B,'n357',1540),('blunt37',B,'37',610),('bluntitle',B,'n7',590),('wmap',W,'n265',1580),('wg',W,'228',600),('wtitle',W,'n9',550)]:scan(k,b,n,w)
add('met1817','https://images.metmuseum.org/CRDImages/dp/original/DP216131.jpg',11500000)
add('px','https://archive.org/download/'+P+'4/'+P+'4_djvu.xml',1000000)
meta('newmap','ldpd_11290391_000')

run()

for n in [28,29,30,31]:scan('v'+str(n),P+'4','n'+str(n),1400)
for n in [0,1,34]:scan('vsmall'+str(n),P+'4','n'+str(n),685)
for k,b in [('b',B),('w',W)]:
 add(k+'dx','https://archive.org/download/'+b+'/'+b+'_djvu.xml',9300000)
for n in [4,5]:scan('bmap'+str(n),B,'n'+str(n),1650)
for n in [264,266]:scan('wmap'+str(n),W,'n'+str(n),1520)
text('gd','ldpd_11290391_000')
add('gg','https://archive.org/download/ldpd_11290391_000/ldpd_11290391_000_scandata.xml',350000)
run()

for k,b,n,w in [('b850',B,'n5',870),('w950',W,'n264',975),('wg420',W,'228',420),('w800',W,'n264',780),('b670',B,'n5',690),('b470',B,'37',470)]:scan(k,b,n,w)

run()
