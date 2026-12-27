"""Bounded public NYC DOF queries, excluding names and financial information."""
from pathlib import Path
import requests,json,sys,hashlib,datetime
D=Path(sys.argv[1])/'r1ac-queens'
D.mkdir(exist_ok=True)
receipts={}
def get(k,id,where,fields):
 dest=D/k
 if not dest.exists():
  args={'$select':fields,'$where':where,'$limit':500}
  r=requests.get('https://data.cityofnewyork.us/resource/'+id+'.json',params=args,timeout=30)
  assert len(r.content)<250000
  meta=dict(source=id,status=r.status_code,sha256=hashlib.sha256(r.content).hexdigest(),url=r.url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  dest.write_bytes(r.content)
  (D/(k+'.json')).write_text(json.dumps(meta))
 receipts[k]=json.loads((D/(k+'.json')).read_bytes())
 (D/'receipts.json').write_text(json.dumps(receipts,sort_keys=True,indent=2)+'\n')
 data=json.loads(dest.read_bytes())
 print(k,len(data),receipts[k]['status'],flush=True)
 assert isinstance(data,list) and len(data)<500
 return data
rows=get('legal','8h5j-fqxa',"borough=4 and ((block=623 and lot in (38,39)) or (block=625 and lot=108))","document_id,block,lot,partial_lot,property_type,street_number,street_name,good_through_date")
ids=sorted({a['document_id']for a in rows if a['document_id'].isalnum()})
for i in range(0,len(ids),55):
 get('master'+str(i),'bnx9-e6tj',"document_id in ("+','.join("'"+s+"'" for s in ids[i:i+55])+")","document_id,doc_type,document_date,recorded_datetime")
old=sorted({a['document_id']for a in rows if '_'in a['document_id'] and a['document_id'].replace('_','').isalnum()})
get('legacy','bnx9-e6tj',"document_id in ("+','.join("'"+s+"'"for s in old)+")","document_id,doc_type,document_date,recorded_datetime")
get('older','8h5j-fqxa',"borough=4 and block=623 and lot between 35 and 47 and starts_with(document_id,'BK_')","document_id,block,lot,street_number,street_name,partial_lot")
get('scope','8h5j-fqxa',"document_id in ('FT_4970002009697','FT_4580002071258','BK_6640014200456','BK_7440077800721','BK_8040125700600','FT_4620002134162','FT_4520001947352','2003120102364001')","document_id,borough,block,lot,street_number,street_name,partial_lot,property_type,easement")
def metadata(k,url,args=None):
 p=D/k
 if not p.exists():
  reply=requests.get(url,params=args,timeout=25)
  assert len(reply.content)<300000
  record=dict(url=reply.url,status=reply.status_code,sha256=hashlib.sha256(reply.content).hexdigest(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  p.write_bytes(reply.content)
  (D/(k+'.json')).write_text(json.dumps(record))
 receipts[k]=json.loads((D/(k+'.json')).read_bytes())
 (D/'receipts.json').write_text(json.dumps(receipts,sort_keys=True,indent=2)+'\n')
metadata('cat','https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q='crosswalk markings',limit=9))
for k in ['bssx-36gg','6ax4-q5k4']:
 metadata(k,'https://data.cityofnewyork.us/api/views/'+k+'.json')
metadata('lines','https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q='pavement markings',limit=9))
get('enhanced','6ax4-q5k4','within_circle(the_geom,40.76358,-73.9219,50)','the_geom,date_imple,long,lat')
