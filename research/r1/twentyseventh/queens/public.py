"""Optional bounded municipal field queries. No addresses of people or owner names."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, datetime, json, requests, sys
D=Path(sys.argv[1])/'r1aa-queens'
D.mkdir(exist_ok=True)
jobs={}
def query(key,id,fields,where):
    jobs[key]=('https://data.cityofnewyork.us/resource/'+id+'.json',{'$select':fields,'$where':where,'$limit':500})
def get(key):
    target=D/key
    rec=D/(key+'.json')
    if not target.exists():
        uri,args=jobs[key]
        with requests.get(uri,params=args,stream=True,timeout=30) as response:
            payload=b''
            for part in response.iter_content(100000):
                payload+=part
                if len(payload)>=1000000:raise ValueError('size cap')
            assert len(payload)<1000000
            details=dict(url=response.url,status=response.status_code,bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest(),
                         utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
            target.write_bytes(payload)
            rec.write_text(json.dumps(details))
    result=json.loads(rec.read_bytes())
    print(key,result['status'],result['bytes'],flush=True)
    return key,result
sel=" in ('4538648','4538649','4538650','4007600','4009867','4009868')"
query('HPD','kj4p-ruqc','buildingid,bin,block,lot,housenumber,streetname,legalstories,recordstatus','bin'+sel)
query('NOW','w9ak-ipjd','bin,job_filing_number,house_no,street_name,existing_height,proposed_height,existing_stories,proposed_no_of_stories,filing_date','bin'+sel)
query('BIS','ipu4-2q9a','bin__,job__,job_type,house__,street_name,block,lot,filing_status,permit_type,permit_sequence__,permit_subtype,issuance_date,expiration_date,permit_si_no','bin__'+sel)
for key,term in [('FDNY','fdny inspection'),('ENTRANCE','building entrances'),('CONDO','condominium'),('CURB','curb cuts'),('PLUMB','plumbing'),('ELEVATOR','elevator inspection'),('PLAN','building plans')]:
    jobs[key]=('https://api.us.socrata.com/api/catalog/v1',{'domains':'data.cityofnewyork.us','q':term,'limit':8})
for key,id in [('MTREE','uvpi-gqnh'),('MHPD','tesw-yqqr'),('MEX','tmtm-j8yc'),('MADR','bc8t-ecyu'),('MDOB','rbx6-tga4')]:
    jobs[key]=('https://data.cityofnewyork.us/api/views/'+id+'.json',None)


def run():
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=dict(pool.map(get,jobs))
    (D/'public.json').write_text(json.dumps(results,indent=1,sort_keys=True)+'\n')


query('REGISTER','tesw-yqqr','buildingid,bin,block,lot,housenumber,streetname,lastregistrationdate,registrationenddate','bin'+sel)
query('APPROVED','rbx6-tga4','job_filing_number,house_no,street_name,block,lot,bin,work_type,issued_date,approved_date','bin'+sel)
query('LIFTS','e5aq-a4j2','house_number,street_name,block,lot,bin,periodic_latest_inspection,status_date','bin'+sel)
query('CONDOMAP','p8u6-a6it','condo_base_bbl,condo_number,condo_billing_bbl,condo_base_lot',"condo_billing_bbl='4006497501'")
query('PREVENT','ssq6-fkht','number,street,last_visit_dt,bin,bbl','bin'+sel)
query('INSPECT','itd7-gx3g','bldg_current_bin_fk,location_1_address,insp_inspect_dt,bbl','bldg_current_bin_fk'+sel)
query('T15','uvpi-gqnh','tree_id,created_at,address,bin,bbl,latitude,longitude,curb_loc,sidewalk,status',"(latitude between 40.76089 and 40.76152 and longitude between -73.91997 and -73.919) or (latitude between 40.76499 and 40.76548 and longitude between -73.92364 and -73.92279)")
for key,id in [('M95','kyad-zm4j'),('M05','29bw-z7pj')]:
    jobs[key]=('https://data.cityofnewyork.us/api/views/'+id+'.json',None)

query('T95','kyad-zm4j','recordid,address,latitude,longitude,condition,sidewalk_condition,spc_common',jobs['T15'][1]['$where'])
query('T05','29bw-z7pj','objectid,cen_year,address,latitude,longitude,sidw_crack,sidw_raise,status,spc_common',jobs['T15'][1]['$where'])
query('CONTROL','tesw-yqqr','buildingid,bin,block,lot,housenumber,streetname,lastregistrationdate',"boroid='4' and housenumber in ('31-34','31-36','31-38') and streetname in ('33 STREET','37 STREET')")
query('OLD','ipu4-2q9a','bin__,job__,permit_type,house__,street_name,block,lot,filing_status,issuance_date,permit_si_no',"borough='QUEENS' and block='00649' and lot in ('00055','00056','00057','00157') and filing_status='INITIAL'")
query('OLDJ','ic3t-wcy2','bin__,job__,house__,street_name,block,lot,job_type,signoff_date,approved,proposed_height,proposed_no_of_stories,existing_height,existingno_of_stories',"borough='QUEENS' and doc__='01' and ((block='00649' and lot in ('00055','00056','00057','00157')) or (block='00591' and lot='00009'))")
for key,xy in [('CORNER','40.76525|-73.9231'),('FRONT','40.76118|-73.91958')]:
    jobs[key]=('https://commons.wikimedia.org/w/api.php',{'action':'query','format':'json','list':'geosearch','gsnamespace':6,'gsradius':75,'gslimit':50,'gscoord':xy})
for i,querystring in enumerate(['"31-36" AND "37 Street" AND "Astoria"','"30-16" AND "30 Drive" AND "Astoria"']):
    jobs['HIST'+str(i)]=('https://archive.org/advancedsearch.php',{'q':querystring,'fl[]':['identifier','title','date'],'rows':12,'output':'json'})
if __name__=='__main__':
    run()
