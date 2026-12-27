"""Re-use pinned small responses or collect bounded public data, no credentials."""
from pathlib import Path
import sys,requests,hashlib,datetime,json,concurrent.futures
D=Path(sys.argv[1])/'r1ae-queens'
D.mkdir(exist_ok=True)
jobs={}
def add(k,url,params=None,cap=300000):jobs[k]=(url,params,cap)
def get(k):
 target=D/k
 m=D/(k+'.json')
 if not m.exists():
  url,args,cap=jobs[k]
  with requests.get(url,params=args,stream=True,timeout=25)as r:
   raw=b''
   for chunk in r.iter_content(16000):
    raw+=chunk
    if len(raw)>cap:break
   meta={'url':r.url,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':r.status_code,'size':len(raw)if len(raw)<=cap else None,'sha256':hashlib.sha256(raw).hexdigest()if len(raw)<=cap else None}
   if meta['sha256'] is not None:target.write_bytes(raw)
   m.write_text(json.dumps(meta))
 info=json.loads(m.read_text())
 print(k,info['status'],info['size'],flush=True)
 return k,info
def run():
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:allrows=dict(pool.map(get,jobs))
 (D/'receipts.json').write_text(json.dumps(allrows,indent=2,sort_keys=True)+'\n')
for q in ['Queens topographical','monument survey','final section','street grades','historical tax map','assessment rolls','elevation control','benchmark','sewer maps']:
 add(q.replace(' ',''),'https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=q,limit=8))
for key,q in [('grades','"Queens" AND "street" AND ("grade" OR "contours" OR "survey") AND type:"Feature Service"'),('survey','"New York City" AND ("Survey Monuments" OR "Benchmarks")'),('tax','("Queens" OR "New York City") AND ("historic tax lot" OR "tax blocks" OR "assessment rolls")'),('borough','"Queens" AND ("borough" OR "topographic" OR "final map") AND "survey"')]:
 add(key,'https://www.arcgis.com/sharing/rest/search',dict(f='json',q=q,num=25))
for k,u in [('office','https://queensbp.org/topographical-services/'),('q','https://queensbp.org/topographical/'),('taxmap','https://gis.nyc.gov/taxmap/map.htm'),('boro','https://www.nyc.gov/site/queensbp/borough-services/topographical-services.page'),('nycmap','https://zola.planning.nyc.gov/'),('dcm','https://dcm.planning.nyc.gov/')]:
 add(k,u)
def archive(k,q):add(k,'https://archive.org/advancedsearch.php',{'q':q,'output':'json','rows':80,'fl[]':['identifier','title','date']})
archive('ia','(title:("assessment") OR title:("taxes") OR title:("tax rolls")) AND (subject:("New York") OR title:("Long Island City") OR title:("Queens")) AND date:[1880 TO 1925]')
archive('ia2','(title:("Queens") OR title:("Long Island City")) AND (title:("borough president") OR title:("board of estimate") OR title:("street") OR title:("annual report")) AND date:[1880 TO 1925]')
# The initial attempt at the DCM landing page returned tunnel 403. No retry.
jobs.pop('dcm')
add('topo','https://www.queensbp.nyc.gov/topography/',cap=420000)
for i in ['bsin-59hv','rgy2-tti8','2w2g-fk3i']:
 add(i,'https://data.cityofnewyork.us/api/views/'+i+'.json')
add('grade','https://data.cityofnewyork.us/resource/bsin-59hv.json',{'$where':"within_circle(the_geom,40.76357,-73.92188,145)",'$limit':300})
add('landuse','https://data.cityofnewyork.us/resource/r9ca-6t4q.json',{'$where':"bbl in ('4006230038','4006230039','4006250108')"})
for k,q in [('taxc','Department of Finance Digital Tax Map'),('z','Tax Lot History')]:add(k,'https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=q,limit=20),440000)
add('ngs','https://geodesy.noaa.gov/api/nde/bounds',dict(minlat=40.758,minlon=-73.929,maxlat=40.769,maxlon=-73.915))
add('ngs2','https://geodesy.noaa.gov/api/nde/radial',dict(lat=40.76357,lon=-73.92188,radius=1))
add('ngs3','https://geodesy.noaa.gov/api/nde/')
add('basins','https://data.cityofnewyork.us/resource/2w2g-fk3i.json',{'$where':"within_circle(the_geom,40.76357,-73.92188,145)",'$limit':100})
for k,v in [('lot','i38t-6if2'),('faces','sif6-3bej'),('bound','bhci-bpwh'),('blocks','akq4-haa2'),('text','uamn-5779')]:
 add(k,'https://data.cityofnewyork.us/resource/'+v+'.json',{'$where':"within_box(the_geom,40.76460,-73.92290,40.76253,-73.92038)" if k=='text'else "intersects(the_geom,'POLYGON((-73.92295 40.76265,-73.92058 40.76265,-73.92058 40.76444,-73.92295 40.76444,-73.92295 40.76265))')",'$limit':1500},650000)
for code in ['KU1062','KU3930','KU1065','KU3920']:
 add(code,'https://www.ngs.noaa.gov/cgi-bin/ds_mark.prl',dict(PidBox=code))
add('roll','https://www.nyc.gov/site/finance/property/property-assessments.page',cap=185000)
add('rollX','https://data.cityofnewyork.us/api/views/rgy2-tti8/files/81321b59-c289-411c-9e5d-d1abb6678196',cap=200000)
add("archive",'https://www.nyc.gov/site/finance/property/property-assessment-roll-archives.page',cap=350000)
add("KU3991",'https://www.ngs.noaa.gov/cgi-bin/ds_mark.prl',dict(PidBox='KU3991'))
add("nearall",'https://geodesy.noaa.gov/api/nde/radial',dict(lat=40.76357,lon=-73.92188,radius=1,includeSuppressed='true'))
add("taxfaces",'https://data.cityofnewyork.us/api/views/sif6-3bej.json')
add("taxlots",'https://data.cityofnewyork.us/api/views/i38t-6if2.json')
for k,v in [('north','-73.92114,40.76470'),('east','-73.92101,40.76310')]:
 add(k,'https://services6.arcgis.com/yG5s3afENB5iO9fj/arcgis/rest/services/Roadbed_2022/FeatureServer/20/query',dict(geometry='-73.92270,40.76268,'+v,geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields='*',f='geojson'))
if __name__=='__main__':
 run()
 pj=D/'receipts.json'
 memo=json.loads(pj.read_text())
 memo['dcm']={'url':'https://dcm.planning.nyc.gov/','utc':'2026-12-27T13:30Z','status':'proxy tunnel HTTP 403','sha256':None}
 pj.write_text(json.dumps(memo,indent=2,sort_keys=True)+'\n')
