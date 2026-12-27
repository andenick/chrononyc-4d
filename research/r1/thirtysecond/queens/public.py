"""Small public-source requests only. Each asset is cached in private scratch."""
from pathlib import Path
import requests,json,sys,hashlib,datetime
from concurrent.futures import ThreadPoolExecutor
D=Path(sys.argv[1])/'r1af-queens';D.mkdir(exist_ok=True)
jobs={}
def add(k,url,args=None,cap=260000):jobs[k]=(url,args,cap)
def fetch(k):
 p=D/k
 j=D/(k+'.json')
 if not j.exists():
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
for k,q in [('board','title:("board of estimate") AND title:("minutes") AND date:[1897 TO 1930]'),('lic','title:("Long Island City") AND date:[1868 TO 1925]'),('queens','title:("Queens") AND (title:("atlas") OR title:("map") OR title:("street")) AND date:[1890 TO 1930]'),('tax','title:("assessed") AND title:("real estate") AND title:("New York")'),('maps','title:("Long Island") AND (title:("atlas") OR title:("map")) AND date:[1850 TO 1925]'),('city','title:("city record") AND creator:("new york") AND date:[1899 TO 1924]')]:
 add(k,'https://archive.org/advancedsearch.php',{'q':q,'output':'json','rows':160,'fl[]':['identifier','title','date']})
for k,q in enumerate(['"Rapelje av"','Rapelje AND "Jamaica av"','Rapelje AND Patterson','"Jamaica av" AND "Fourth av"','Rapelje AND "Grand av"','"Rapalje av"','"Rapelje avenue"','"Patterson av" AND Astoria','"4th av" AND "Patterson" AND Queens','"Rapelje" AND Astoria','"Rapalje" AND "Jamaica"']):
 add('cu'+str(k),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=60))
def page(v,n):
 key=f'ldpd_7031148_{v:03}'
 item=f'{key}_{n:08}'
 add(item,'https://www1.columbia.edu/sec/cu/lweb/digital/collections/cul/texts/'+key+'/gallery/images/'+item+'.jpg',None,1500000)
 add('txt'+item,'https://rerecord.library.columbia.edu/document.php',dict(vol=key,page=item),350000)
for v,n in [(15,276),(17,730),(15,315),(16,358),(45,74),(51,1469),(49,1770),(53,656)]:page(v,n)
for k,q in enumerate(['"Lathrop st" AND "Jamaica"','"Rapelje" AND "sewer" AND "First Ward"','"Lathrop" AND "Rapelje"','"Rapelje" AND "Patterson av"','"fourth" AND "jamaica avenue" AND "first ward"','"Rapelje" AND "Broadway" AND "Fourth"','"Jamaica av" AND "4th av" AND "L I City"','"Rapelje" AND "Jamaica" AND "4th Ward"','"Patterson avenue" AND "Fourth avenue"','"Patterson" AND "Jamaica" AND "Astoria"']):
 add('more'+str(k),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=70))
for v,n in [(21,722),(22,972),(14,283),(13,691),(13,1136)]:page(v,n)
for k,q in enumerate(['"Rapelje" AND "Lathrop" AND "Jamaica"','"Lathrop" AND "3d av" AND "Astoria"','"Fourth" AND "Rapelje" AND "Jamaica"','"Patterson" AND "Jamaica" AND "first ward"','"Lathrop" AND "Fourth av" AND "Queens"','"Rapelje" AND "Queens" AND "assessments"','"Rapelje" AND "first ward" AND "Long Island City"','"Rapelje" AND "Lathrop" AND "Grand"']):
 add('detail'+str(k),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=100),430000)
add('ocr17','https://rerecord.library.columbia.edu/document.php',dict(vol='ldpd_7031148_017',page='ldpd_7031148_017_00000730'),540000)
add('vol57.pdf','https://rerecord.library.columbia.edu/pdf_files/ldpd_7031148_017_16.pdf',None,14500000)
if __name__=='__main__':run()
