"""Optional bounded municipal field queries. No addresses of people or owner names."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, datetime, json, requests, sys
D=Path(sys.argv[1])/'r1ab-queens'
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
def metadata(ids):
    for k in ids.split():
        jobs[k]=('https://data.cityofnewyork.us/api/views/'+k+'.json',None)

def run():
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=dict(pool.map(get,jobs))
    (D/'public.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')

metadata('pitm-atqc 4dx7-axux tvpp-9vvx bzkx-2q9z 2ngi-t7g2 9w7m-hzhe 43nn-pn8j')
for key,term in [('DINING','dining'),('PAVING','resurfacing streets'),('VAULT','sidewalk vault'),('SIGNS','traffic signs'),('LAND','sidewalk cafe'),('ACCESS','curb ramps'),('PERMITS','street permits')]:
    jobs[key]=('https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=term,limit=6))
metadata('fpeh-f7ci qcdj-rwhu ufzp-rrqu ffaf-8mrv tqtj-sjs8 4twk-9yq2 mqt5-ctec 9pcs-9p23 8y4t-faws 4yik-2t9d 3zy2-a8eg')
where="bin in ('4008898','4009053','4008438','4430931','4430932','4008581','4008899','4009054')"
query('DINER','pitm-atqc','objectid,seating_interest_sidewalk,business_address,sidewalk_dimensions_length,sidewalk_dimensions_width,sidewalk_dimensions_area,roadway_dimensions_length,roadway_dimensions_width,roadway_dimensions_area,approved_for_sidewalk_seating,approved_for_roadway_seating,time_of_submission,latitude,longitude,bin,bbl',where)
query('CHECK','4dx7-axux','seatingchoice,businessaddress,restaurantinspectionid,inspectedon,agencycode,latitude,longitude,bin,bbl',where)
query('CAFE','43nn-pn8j','distinct camis,building,street,inspection_date,latitude,longitude,bin,bbl',where+" and inspection_date > '1980-01-01T00:00:00'")
query('HISTORY','tesw-yqqr','buildingid,bin,housenumber,streetname,lastregistrationdate',where)
for k,t in [('CEMS','historical event permits'),('NYC','pedestrian space'),('SEWER','catch basin'),('SIG','street signs')]:
    jobs[k]=('https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=t,limit=6))
metadata('bkfu-528j 2w2g-fk3i 2c5m-rke8 qt6m-xctn nfid-uabd guiy-frxt nyis-y4yr uebm-cmjr uiay-nctu')
query('RAMP','ufzp-rrqu','the_geom,cornerid,rampid,ramp_onstr,geocyclora,borough,stname1,stname2,curb_reveal,ramp_running_slope_total,dws_conditions,ramp_width,ramp_length,ramp_cross_slope',"within_circle(the_geom,40.76358,-73.9219,65)")
query('DINING2','fpeh-f7ci','street,license_type,license_status,license_issue_date,license_expiration_date,latitude,longitude,bin,bbl',where)
query('CAFE2','qcdj-rwhu','license_nbr,lic_status,building,street,city,swc_type,swc_tables,swc_chairs,dohmh,app_id,app_status_date,submit_date,expiration_date',"zip='11106' and building in ('33-01','33-02','31-05','30-95','3301','3302','3105','3095')")
query('PAVED','ffaf-8mrv','project_id,borough_code,location_on_street,location_from_street,location_to_street,location_segment_id,location_actual_milling_start_date,location_actual_paving_end_date,location_wkt',"location_segment_id in ('9130','9131','24511','190748','009130','009131','024511')")
query('PERMIT','tqtj-sjs8','permitnumber,permittypedesc,permitissuedate,issuedworkstartdate,issuedworkenddate,permithousenumber,onstreetname,fromstreetname,tostreetname,pavementshortdesc,sidewalkshortdesc,oftcode',"boroughname='QUEENS' and onstreetname in ('31 AVENUE','33 STREET') and (fromstreetname in ('31 AVENUE','33 STREET') or tostreetname in ('31 AVENUE','33 STREET'))")
query('MTM','4twk-9yq2','requestnumber,status,category,requesttype,datereceived,dateclosed,mainstreet,crossstreet1,crossstreet2,mainstreetcode',"mainstreet in ('31 AVENUE','33 STREET') and crossstreet1 in ('31 AVENUE','33 STREET')")
query('BASINS','2w2g-fk3i','the_geom,unitid,latitude,longitude,point_x,point_y',"within_circle(the_geom,40.76358,-73.9219,38)")
query('PROJECT','ffaf-8mrv','project_id,borough_code,location_on_street,location_from_street,location_to_street,location_segment_id,location_actual_milling_start_date,location_actual_paving_end_date,location_wkt',"borough_code='Q' and location_on_street in ('31 AVENUE','33 STREET') and (location_from_street in ('31 AVENUE','33 STREET') or location_to_street in ('31 AVENUE','33 STREET'))")
for k,d in [('POST','qt6m-xctn'),('RULE','nfid-uabd')]:
    query(k,d,'order_number,record_type,borough,on_street,from_street,to_street,side_of_street,order_completed_on_date,sign_code,sign_description,distance_from_intersection,facing_direction,sign_x_coord,sign_y_coord',"borough='Q' and on_street in ('31 AVENUE','33 STREET') and (from_street in ('31 AVENUE','33 STREET') or to_street in ('31 AVENUE','33 STREET'))")
query('SIGN','nyis-y4yr','job__,bin__,house__,street_name,job_status_descrp,sign_illumination,sign_height_roof,sign_height_curb,sign_sq_footage,approved,fully_permitted',where.replace('bin ','bin__ '))
query('EVENT','bkfu-528j','event_id,event_agency,event_type,start_date_time,end_date_time,event_location,event_street_side,street_closure_type',"event_borough='Queens' and upper(event_location) like '%31 AVENUE%' and upper(event_location) like '%33 STREET%' and start_date_time<'2021-01-01T00:00:00'")
for k in ['POST','RULE']:
    url,args=jobs[k]
    jobs[k+'Q']=(url,{**args,'$where':args['$where'].replace("borough='Q'","borough='Queens'"),'$order':'order_completed_on_date asc'})
if __name__=='__main__': run()
