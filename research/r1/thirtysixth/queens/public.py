"""Bounded receipts for the Astoria crossing. Never request vehicle or person identifiers."""
import requests,json,sys,hashlib,datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
D=Path(sys.argv[1]);D.mkdir(exist_ok=True)
jobs={}
def add(k,url,cap=115000,**params):jobs[k]=(requests.Request('GET',url,params=params).prepare().url,cap)
def query(key,dataset,select,where,group=None,limit=1000,cap=320000,order=None):
 args={'$select':select,'$where':where,'$limit':limit}
 if group:args['$group']=group
 if order:args['$order']=order
 add(key,'https://data.cityofnewyork.us/resource/'+dataset+'.json',cap,**args)
cols='order_number,record_type,order_type,borough,on_street,from_street,to_street,side_of_street,order_completed_on_date,sign_code,sign_description,sign_design_voided_on_date,sign_location,distance_from_intersection,arrow_direction,facing_direction,sign_x_coord,sign_y_coord'
main="borough='Queens' and on_street='31 AVENUE' and ((from_street='33 STREET' and to_street='34 STREET') or (from_street='34 STREET' and to_street='33 STREET'))"
ctl="borough='Queens' and ((on_street='31 AVENUE' and ((from_street='32 STREET' and to_street='33 STREET') or (from_street='33 STREET' and to_street='32 STREET'))) or (on_street='33 STREET' and (from_street='31 AVENUE' or to_street='31 AVENUE')))"
for db,k in [('qt6m-xctn','orders'),('nfid-uabd','active')]:
 query(k,db,cols,main,order='order_completed_on_date')
 query(k+'Opp',db,cols,ctl+" and sign_description like '%SANITATION%'",order='order_completed_on_date')
for i,q in enumerate(('parking violations issued fiscal year','parking signs photos','street name signs','streetscape imagery','Queens assessment map 696','Queens 1940 photographs','NYC street images','Queens frontage photographs','street cleaning schedules','parking regulations historical')):
 add('catalog'+str(i),'https://api.us.socrata.com/api/catalog/v1',225000,domains='data.cityofnewyork.us',q=q,limit=6)
for i,q in enumerate(['"map no. 696" AND "Queens"','"First Ward" AND "1257" AND "Queens"','"Briell street" AND "150" AND "Jamaica"','"31 avenue" AND "33 street" AND "Astoria" AND mediatype:image','"Broadway" AND "Fourth Avenue" AND "Astoria" AND mediatype:image']):
 add('ia'+str(i),'https://archive.org/advancedsearch.php',q=q,output='json',rows=25,**{'fl[]':['identifier','title','date']})
for n,d in [('16','kiv2-tbus'),('17','2bnn-yakx'),('18','a5td-mswe')]:
 group='house_number,street_name,violation_in_front_of_or_opposite,issue_date'
 where="violation_county='Q' and violation_code=21 and street_name in ('31 AVE','31 AV','31 AVENUE','31st Ave','31 Ave','31 Avenue','31ST AVE','31ST AVENUE') and house_number between '33-01' and '33-17'"
 query('san'+n,d,group+',count(*) as n',where,group,limit=2000,cap=220000)
for i,q in enumerate(['Open Streets NYC','parking violations issued fiscal year 2024','parking violations issued fiscal year 2025','street construction protected intersections']):
 add('topic'+str(i),'https://api.us.socrata.com/api/catalog/v1',160000,domains='data.cityofnewyork.us',q=q,limit=3)
add('code','https://www.nyc.gov/site/finance/vehicles/services-violation-codes.page',210000)
add('open','https://www.nyc.gov/html/dot/html/pedestrians/openstreets.shtml',450000)
for n,d in [('16','kiv2-tbus'),('17','2bnn-yakx'),('18','a5td-mswe'),('24','8zf9-spf8'),('25','m5vz-tzqv')]:
 side='violation_in_front_of_or'+('_opposite' if int(n)<20 else '')
 group='house_number,street_name,'+side+',issue_date,violation_time,violation_precinct,street_code1'
 query('time'+n,d,group+',count(*) as n',where,group,limit=2000,cap=90000)
query('protected','bryy-vqd9','dateprotec,dateprot_1,oftcode,onstreetna,fromstreet,geoborough',"onstreetna in ('31 AVENUE','33 STREET') and fromstreet in ('31 AVENUE','33 STREET')",limit=80,cap=33000)
add('projects','https://www.nyc.gov/html/dot/html/about/current-projects.shtml',475000)
add('plans','https://www.nyc.gov/html/dot/html/pedestrians/31-ave.shtml',115000)
add('library','https://digitalarchives.queenslibrary.org/search',125000,search_api_fulltext='31st Avenue 33rd Street Astoria')
add('board','https://www.nyc.gov/site/queenscb1/meetings/meeting-materials.page',165000)
def get(k):
 loc=D/k
 if (D/(k+'.json')).exists():return
 u,cap=jobs[k]
 rec=dict(url=u,sha256=None,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cap=cap)
 try:
  with requests.get(u,timeout=24,stream=True)as resp:
   raw=resp.raw.read(cap+1,decode_content=True)
   rec.update(status=resp.status_code)
   if len(raw)<=cap:
    with loc.open('xb') as f:f.write(raw)
    rec.update(size=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 except requests.RequestException as e:rec['status']=type(e).__name__
 with (D/(k+'.json')).open('x')as f:json.dump(rec,f)
 print(k,rec['status'],rec.get('size'),flush=True)
if __name__=='__main__':
 assert sum(v[1] for v in jobs.values())<9450000
 with ThreadPoolExecutor(3) as pool:list(pool.map(get,jobs))
def documents():
 for k,n in [('check','31-ave-31-st-steinway-ph3-street-design-checklist'),('june','31-ave-vernon-blvd-51-st-jun2024'),('may','31-ave-vernon-blvd-51-st-may2024'),('sept','31-ave-vernon-blvd-51-st-sep2023')]:
  cap=9500000-sum(p.stat().st_size for p in D.iterdir())
  if cap<250000:break
  add(k,'https://www.nyc.gov/html/dot/downloads/pdf/'+n+'.pdf',min(cap,7800000))
  get(k)
if __name__=='__main__':documents()
