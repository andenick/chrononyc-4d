"""Small public-source requests only. Each asset is cached in private scratch."""
from pathlib import Path
import requests,json,sys,hashlib,datetime
from concurrent.futures import ThreadPoolExecutor
D=Path(sys.argv[1])/'r1ah-queens';D.mkdir(exist_ok=True)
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
for i,q in enumerate(['"assessment map" AND "Queens"','"board of assessors" AND "New York City"','"Broadway to Jamaica" AND Queens','"1257" AND "4th avenue" AND "Jamaica"','"long island city" AND "public works"','title:("Queens Borough") AND date:[1897 TO 1930]','title:("Queens") AND title:("Astoria") AND mediatype:image','title:("Astoria") AND title:("street") AND mediatype:image','title:("street improvement") AND creator:("new york")','"Assessment maps" AND "New York" AND "Queens"','"Queens" AND "paving" AND mediatype:image']):
 add('ia'+str(i),'https://archive.org/advancedsearch.php',{'q':q,'output':'json','rows':120,'fl[]':['identifier','title','date']},160000)
for i,q in enumerate(['"Queens" AND "Assessment Maps"','"assessment maps" AND "Broadway"','"Rapelje" AND "assessment"','"4th av" AND "Jamaica av" AND "assessments"','"Broadway to Jamaica"','"Jamaica av" AND "East Side" AND "Queens" AND "4th av"','"Briell" AND "Patterson"','"Briell" AND "Rapelje"','"Briell" AND "Jamaica"','"Briell" AND "Astoria"']):
 add('cu'+str(i),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=32),140000)
for i,q in enumerate(['Queens assessment maps','Queens paving Long Island City','Long Island City assessment','Queens tax maps','historical assessment rolls','public improvements and assessment','Queens final maps','Queens street profile']):
 add('ny'+str(i),'https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=q,limit=3),86000)
 add('es'+str(i),'https://www.arcgis.com/sharing/rest/search',dict(f='json',q=q,num=8),86000)
for y in (1921,1922,1923,1924):
 add(f'metadata{y}',f'https://archive.org/metadata/annualreportofpr{y}quee',None,85000)
for k in ('queensboroughbei00cham','queensboroughnew02cham','queensboroughnew00cham','queensboroughnew01cham','queensboroughbor00cham'):
 add(k,'https://archive.org/download/'+k+'/'+k+'_djvu.txt',None,720000)
def pic(y,n):
 add(f'pic{y}_{n}',f'https://archive.org/download/annualreportofpr{y}quee/page/{n}_w1300.jpg',None,1100000)
def page(v,n):
 key=f'ldpd_7031148_{v:03}'
 item=f'{key}_{n:08}'
 add(item,'https://www1.columbia.edu/sec/cu/lweb/digital/collections/cul/texts/'+key+'/gallery/images/'+item+'.jpg',None,1350000)
 add('txt'+item,'https://rerecord.library.columbia.edu/document.php',dict(vol=key,page=item),160000)
for v,n in [(64,829),(42,983),(42,1031),(41,1133),(52,924),(51,136)]:page(v,n)
for i,q in enumerate(['"Fourth avenue" AND "Rapelje street"','"Fourth avenue" AND "Jamaica avenue" AND "paving"','"4th avenue" AND "Broadway to Jamaica avenue"','"Rapelje street" AND "Graham"','"Fourth avenue" AND "Graham avenue" AND "Sewer"','"Fifth avenue" AND "Broadway to Jamaica avenue"','"Rapelje" AND "sewer" AND "Fourth avenue"','"Fourth avenue" AND "Broadway to Jamaica"','"Jamaica avenue" AND "Broadway" AND "1257"']):
 add('new'+str(i),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=40),162000)
def leaf(k,n,name):
 add(name,'https://archive.org/download/'+k+'/page/'+str(n)+'_w1200.jpg',None,1040000)
for n in [73,74]:leaf('queensboroughnew00cham',n,'chapter'+str(n))
add('chamber','https://archive.org/metadata/queensboroughnew00cham',None,138000)
for n in [784]:leaf('realestaterecord92newy',n,'record'+str(n))
for i,q in enumerate(['"Briell" AND "apartment"','"Armac Realty" AND "Jamaica"','"Armac Realty" AND "Briell"','"Rapelje" AND "Jamaica" AND "Astoria"','"List 158" AND "sewer" AND "Queens"','"List 696" AND "Queens"','"assessment" AND "1257" AND "First Ward" AND "Broadway"','"Jamaica av" AND "both sides" AND "Steinway"','"Broadway to Graham" AND "fourth"','"Fourth" AND "Broadway to Jamaica" AND "ward"','"fourth avenue" AND "Briell"']):
 add('sel'+str(i),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=35),168000)
for k in ('queensboroughnew01cham','queensboroughnew02cham','queensboroughnew00chamrich','realestaterecord92newy'):
 add('m'+k,'https://archive.org/metadata/'+k,None,115000)
for v,p in [(82,945),(82,993),(91,90),(91,89),(81,1093)]:
 leaf(f'realestaterecord{v}newy',p,'record'+str(p))
for n in [73,74]:leaf('queensboroughnew02cham',n,'station'+str(n))
targets=['4006250001','4006250084','4006250082','4006250081','4006250079','4006250076','4006260007','4006260009','4006260010','4006260011','4006260012','4006230038','4006230039','4006230044','4006230137','4006230037']
def query(key,ds,select,where):
 add(key,'https://data.cityofnewyork.us/resource/'+ds+'.json',{'$select':select,'$where':where,'$limit':220},125000)
query('front','sif6-3bej','bbl,lot,block,lot_face_length,lot_face_length_error,block_face_flag,source,the_geom',"bbl in ('"+"','".join(targets)+"') and block_face_flag='1'")
for num,q in enumerate(["bbl in ("+",".join(targets)+")","bbl in ('"+"','".join(targets)+"')"]):
 query('pluto'+str(num),'64uk-42ks','bbl,address,yearbuilt,numfloors,lotfront,lotdepth,bldgfront,bldgdepth,bldgclass',q)
for i,q in enumerate(['"150" AND "Jamaica" AND "Briell"','"150" AND "jamaica" AND "armAc"','"Briell" AND "Wilbur"','"150 ft north of Jamaica" AND "Astoria"','"150 ft north of Jamaica" AND "Briell"','"Fifth avenue" AND "Armac Realty"','"Fifth av" AND "150" AND "Jamaica" AND "Long Island City"','"Fourth avenue" AND "Jamaica" AND "automobile service"']):
 add('last'+str(i),'https://rerecord.library.columbia.edu/results.php',dict(ocr_text=q,rows=28),122000)
if __name__=='__main__':run()
