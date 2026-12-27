"""Small public-source requests only. Each asset is cached in private scratch."""
from pathlib import Path
import requests,json,sys,hashlib,datetime
from concurrent.futures import ThreadPoolExecutor
D=Path(sys.argv[1])/'r1ag-queens';D.mkdir(exist_ok=True)
jobs={}
def add(k,url,args=None,cap=260000):jobs[k]=(url,args,cap)
def fetch(k):
 p=D/k
 j=D/(k+'.json')
 if not j.exists() or json.loads(j.read_text())['status']=='ProxyError':
  u,args,cap=jobs[k]
  meta={'url':requests.Request('GET',u,params=args).prepare().url,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':None}
  try:
   with requests.get(u,params=args,stream=True,timeout=25)as r:
    data=b''
    for chunk in r.iter_content(30000):
     data+=chunk
     if len(data)>cap:break
    meta.update(status=r.status_code)
    if len(data)<=cap:
     p.write_bytes(data)
     meta.update(size=len(data),sha256=hashlib.sha256(data).hexdigest())
  except requests.RequestException as e:meta['status']=type(e).__name__
  j.write_text(json.dumps(meta))
 m=json.loads(j.read_text())
 print(k,m['status'],m.get('size'),flush=True)
 return k,m
def run():
 with ThreadPoolExecutor(max_workers=3)as pool:res=dict(pool.map(fetch,jobs))
 (D/'receipts.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
def ia(k,q,n=65):
 add(k,'https://archive.org/advancedsearch.php',{'q':q,'output':'json','rows':n,'fl[]':['identifier','title','date']},300000)
for i,q in enumerate(['title:("city record") AND date:[1904 TO 1925]','title:("sewerage") AND title:("New York") AND date:[1865 TO 1925]','title:("Queens") AND (title:("borough") OR title:("estimate") OR title:("county")) AND date:[1880 TO 1926]','title:("City of New York") AND (title:("volume") OR title:("minutes") OR title:("record")) AND date:[1898 TO 1925]','title:("street") AND (title:("Queens") OR title:("long island")) AND date:[1850 TO 1935]','title:("improvements") AND title:("New York") AND date:[1885 TO 1925]','title:("tax") AND title:("Queens")','title:("Astoria") AND date:[1800 TO 1925]','title:("long island city") AND date:[1840 TO 1900]','title:("sewers") AND title:("New York")','title:("borough") AND title:("Queens")']):ia('ia'+str(i),q)
for i,q in enumerate(['"Rapelje" AND "Broadway" AND "jamaica"','"Jamaica" AND "Rapalje" AND "Broadway"','"Rapelje" AND "Academy" AND "jamaica"','"Rapelje" AND "Owen" AND "jamaica"','"paterson" AND "fourth av" AND "Astoria"','"Patterson" AND "4th" AND "Astoria"','"Rapelje" AND "lic" AND "sewer"','"Rapelje" AND "Jamaica" AND "Lathrop"','"Jamaica" AND "Astoria" AND "sewer" AND "4th"','"Jamaica av" AND "Long Island City" AND "5th av"','"4th av" AND "Jamaica" AND "Astoria"','"Patterson av" AND "4th" AND "Astoria"','"Jamaica av" AND "Graham av" AND "4th"','"jamaica av" AND "First Ward" AND "Long Island City"']):
 add('cu'+str(i),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=80),360000)
for i,q in enumerate(['sewer records','sewer infrastructure','infrastructure age','basement','Queens public improvements','historic fire insurance','easements','manhole','house number','water main','historic tax maps','tax lot changes']):
 add('ny'+str(i),'https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=q,limit=10),360000)
for i,q in enumerate(['Queens "blocks" AND "historical"','"Queens" AND "sewer" AND "New York City"','"Queens" AND "tax map"','"New York City" AND "sewer" AND "date"','"long island city" AND "map" AND "historical"']):
 add('es'+str(i),'https://www.arcgis.com/sharing/rest/search',dict(f='json',q=q,num=25),360000)
def archive_text(k):
 add(k,'https://archive.org/download/'+k+'/'+k+'_djvu.txt',None,1300000)
for y in range(1914,1921):archive_text(f'annualreportofpr{y}quee')
archive_text('seweragesewagedi00newyrich')
archive_text('reportbybureauof00newy')
for k,b in [('4k4u-823g','block'),('hphy-6g7m','propertyblock')]:
 add(k,'https://data.cityofnewyork.us/resource/'+k+'.json',{'$where':b+" in ('623','00623','0623')",'$limit':800},300000)
 add(k+'meta','https://data.cityofnewyork.us/api/views/'+k+'.json')
for y in range(1914,1921):
 k=f'annualreportofpr{y}quee'
 add(f'meta{y}','https://archive.org/download/'+k+'/'+k+'_scandata.xml',None,550000)
 add(f'metadata{y}','https://archive.org/metadata/'+k,None,210000)
def pic(y,n):
 add(f'pic{y}_{n}',f'https://archive.org/download/annualreportofpr{y}quee/page/{n}_w1300.jpg',None,1100000)
pic(1917,69)
for n in (29,30,70,107):pic(1917,n)
for y,nums in [(1916,[91,92]),(1918,[17,19,21]),(1920,[17,18,19,20])]:
 for n in nums:pic(y,n)
for y,nums in [(1917,[71,72]),(1918,[44,45]),(1920,[45])]:
 for n in nums:pic(y,n)
for k in ("8h5j-fqxa","bnx9-e6tj"): add(k+"meta","https://data.cityofnewyork.us/api/views/"+k+".json")
if __name__=='__main__':run()
