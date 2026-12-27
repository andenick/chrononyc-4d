"""Replay only on a new scratch cache. Bounded public catalog and PD facsimiles."""
from pathlib import Path
import datetime,json,hashlib,requests,sys,concurrent.futures
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
jobs={}
def add(k,u,cap=135000,**params):
 jobs[k]=(requests.Request('GET',u,params=params).prepare().url,cap)
def run(k):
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
for i,url in enumerate(['https://delawaretribe.org/','https://www.munsee-delaware.com/','https://www.delawarenation-nsn.gov/history/']):
 add('nation'+str(i),url,225000)
for i,q in enumerate(['title:("annals of Newtown")','title:("Newtown") AND title:("records") AND subject:("Queens")','title:("Queens county") AND ("Revolution") AND date:[1840 TO 1900]','"Hell Gate" AND mediatype:maps','title:("Newtown") AND title:("Long Island") AND date:[1750 TO 1929]','"Newtown" AND "roads" AND "Long Island" AND date:[1784 TO 1810]','"assessment" AND "map 696" AND "First Ward"','"LP 1257" AND "Long Island City"']):
 add('ia'+str(i),'https://archive.org/advancedsearch.php',q=q,output='json',rows=40,**{'fl[]':['identifier','title','date']})
def batch():
 for k in jobs:
  if not (root/(k+'.json')).exists() and sum(f.stat().st_size for f in root.iterdir())+jobs[k][1]<5600000:run(k)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(run,jobs))
id='annalsofnewtowni00rike'
add('riker','https://archive.org/download/'+id+'/'+id+'_djvu.txt',1450000)
add('rikerinfo','https://archive.org/metadata/'+id,80000)
def page(n,w=930):add('page'+str(n),f'https://archive.org/download/{id}/page/{n}_w{w}.jpg',420000)
if __name__=='__main__': batch()
for n in [154,160,169,63,259,258,164,123,64]:page(n)
if __name__=='__main__':
 assert sum(f.stat().st_size for f in root.iterdir())+sum(cap for k,(url,cap)in jobs.items()if not(root/(k+'.json')).exists())<5600000
 with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(run,jobs))
oid='documentsletters00onderd'
add('revolution','https://archive.org/download/'+oid+'/'+oid+'_djvu.txt',980000)
if __name__=='__main__':batch()
for n in (138,137):add('ferry'+str(n),f'https://archive.org/download/{oid}/page/{n}_w930.jpg',400000)
if __name__=='__main__':batch()
