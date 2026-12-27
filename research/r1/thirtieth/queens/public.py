"""Bounded discovery and source retrieval. No credentials or user uploads."""
import datetime,hashlib,json,sys,requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
D=Path(sys.argv[1])/'r1ad-queens'
D.mkdir(exist_ok=True)
jobs={}
def get(k):
 if not (D/k).exists():
  url,args,cap=jobs[k]
  with requests.get(url,params=args,stream=True,timeout=30)as r:
   raw=b''
   for d in r.iter_content(64000):
    raw+=d
    if len(raw)>cap:raise ValueError(k)
   meta={'url':r.url,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'status':r.status_code,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
   (D/k).write_bytes(raw)
   (D/(k+'.json')).write_text(json.dumps(meta))
 m=json.loads((D/(k+'.json')).read_bytes())
 print(k,m['status'],m['bytes'],flush=True)
 return k,m
for term in ['planimetric','roadbed','curb','street pavement','sidewalk','survey monuments','historic streets','1916']:
 jobs[term.replace(' ','')]=('https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=term,limit=12),500000)
jobs['city']=('https://www.arcgis.com/sharing/rest/search',dict(f='json',q='orgid:yG5s3afENB5iO9fj AND (title:curb OR title:roadbed OR title:sidewalk OR title:pavement)',num=40),450000)
jobs['ia']=('https://archive.org/advancedsearch.php',dict(q='title:("Queens") AND (title:("map") OR title:("atlas") OR title:("streets")) AND date:[1880 TO 1925]',rows=80,output='json',**{'fl[]':['identifier','title','date']}),200000)
def run():
 with ThreadPoolExecutor(max_workers=3)as pool:
  res=dict(pool.map(get,jobs))
 (D/'receipts.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
for i in ['f72e-3i4c','99rv-74dm','yvxd-uipr','5xvt-8cbk','i36f-5ih7']:
 jobs[i]=('https://data.cityofnewyork.us/api/views/'+i+'.json',None,600000)
for code in ['Roadbed_2022','ROADBED_2008','ROADBED_2012','ROADBED_2016','Curb_2022','Pavement_Edge_2022','Sidewalk_2022']:
 base='https://services6.arcgis.com/yG5s3afENB5iO9fj/arcgis/rest/services/'+code+'/FeatureServer'
 jobs[code]=(base,dict(f='json'),250000)
 jobs[code+'_0']=(base+'/0/query',dict(geometry='-73.92266,40.76273,-73.92174,40.76356',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields='*',f='geojson'),900000)
jobs['dcp']=('https://www.arcgis.com/sharing/rest/search',dict(f='json',q='("1916" AND "zoning" AND "New York")',num=20),500000)
for code,n in [('Roadbed_2022',20),('Curb_2022',4),('Pavement_Edge_2022',14),('Sidewalk_2022',22)]:
 url,args,cap=jobs[code+'_0']
 jobs[code+'_real']=(url.replace('/0/query','/'+str(n)+'/query'),args,cap)
for k,where in [('history',"borough='Queens' and block in ('623','625','614','616','624','622','626')"),('early',"borough='Queens' and c2<=1924 and (upper(premiseaddressstreet) like '%JAMAICA%' or upper(premiseaddressstreet) like '%PATTERSON%' or upper(premiseaddressstreet) like '31%' or upper(premiseaddressstreet) like '33%')")]:
 jobs[k]=('https://data.cityofnewyork.us/resource/f72e-3i4c.json',{'$select':'calendarnumber,premiseaddressnumber,premiseaddressstreet,block,lot,c1,c2,c3,bin,bbl,latitude,longitude','$where':where,'$limit':400},350000)
jobs['rules']=('https://raw.githubusercontent.com/CityOfNewYork/nyc-planimetrics/master/Capture_Rules.md',None,450000)
url,args,cap=jobs['history']
jobs['padded']=(url,{**args,'$where':"borough='Queens' and block in ('00623','00625','00614','00616','00624','00622','00626')"},cap)
jobs['row']=(url,{**args,'$where':"borough='Queens' and (bbl in ('4006230038','4006230039','4006250108') or bin in ('4008898','4008899','4009053'))"},cap)
if __name__=='__main__':run()
