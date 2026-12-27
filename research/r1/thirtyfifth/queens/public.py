"""Replay only on a new scratch cache. Bounded public catalog and PD facsimiles."""
from pathlib import Path
import datetime,json,hashlib,requests,sys,concurrent.futures
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
jobs={}
def add(k,u,cap=135000,**params):
 jobs[k]=(requests.Request('GET',u,params=params).prepare().url,cap)
for i,q in enumerate(['"LP 1257" AND "Queens"', '"Queens" AND "assessment" AND "map 696"', 'title:("Long Island City") AND date:[1830 TO 1897]', 'title:("Astoria") AND title:("street") AND subject:("Queens")','title:("Queens") AND title:("assessors")','title:("Astoria") AND title:("New York") AND date:[1811 TO 1900]']):
 add('ia'+str(i),'https://archive.org/advancedsearch.php',q=q,output='json',rows=40,**{'fl[]':['identifier','title','date']})
for i,q in enumerate(['"Briell" AND "Jamaica" AND "150" AND "Astoria"','"Fifth avenue" AND "Jamaica" AND "Briell"','"Briell" AND "Queens" AND "mortgage"','"Jamaica avenue" AND "Fifth avenue" AND "Astoria"','"Armac" AND "Long Island City"','"Map 696" AND "Queens"','"Briell" AND "Long Island City" AND "150"','"assessment" AND "Rapelje" AND "1257"']):
 add('cu'+str(i),'https://rerecord.library.columbia.edu/results.php',ocr_text=q,rows=18)
def page(prefix,k,n,w=1100):
 add(prefix+str(n),f'https://archive.org/download/{k}/page/n{n}_w{w}.jpg',680000)
m='historyofqueensc00unse'
for n in [306,307,308,309,310,311,312,313,314,315,316,317,318,319,320,321,322,323,324,325]:page('h',m,n)
kelsey="historyoflongisl00kels"
for suf in ["_djvu.txt","_scandata.xml"]:add("kel"+suf,"https://archive.org/download/"+kelsey+"/"+kelsey+suf,1300000)
add("meta","https://archive.org/metadata/"+kelsey,120000)
for n in [35,36,37,89,90,92,96,97,106,107,110,111,172,173,174]: page("k",kelsey,n,1240)
for n in [86,93,94,103,104,169]:page("k",kelsey,n,1090)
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
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,jobs))
