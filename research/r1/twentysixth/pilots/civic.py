"""Bounded municipal record queries. No person or contact fields requested."""
from collect import *
import requests
def fetch(folder,queries):
    rows=[]
    for name,url,params in queries:
        path=folder/name
        if not path.exists():
            r=requests.get(url,params=params,timeout=18)
            assert len(r.content)<1350000
            path.write_bytes(r.content)
            (folder/(name+'.code')).write_text(str(r.status_code))
        response=int((folder/(name+'.code')).read_text())
        rows.append(dict(id=name,url=requests.Request('GET',url,params=params).prepare().url,http=response,
               bytes=path.stat().st_size,sha256=pin(path),utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(),public=False))
        print(name,response,path.stat().st_size,flush=True)
    return rows
def api(name,dataset,fields,where):
    return name,'https://data.cityofnewyork.us/resource/'+dataset+'.json',{'$select':fields,'$where':where,'$limit':120}
def index():
    queries=[api('job','ic3t-wcy2','bin__,job__,job_type,block,lot,job_status_descrp,latest_action_date,house__,street_name,pre__filing_date,approved,fully_permitted,signoff_date,building_type,existing_height,existingno_of_stories,existing_occupancy,job_description',"bin__='2117970' OR (bin__='2010273' AND job_type='DM')")]
    for code,q in [('sca','School Construction Authority'),('parks','Parks Capital Project'),('landmark','LPC Scenic Landmarks'),('survey','Planimetric Structures')]:
        queries.append((code,'https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=q,limit=10)))
    bbox="within_box(the_geom,40.6745,-73.9708,40.6718,-73.9691)"
    queries.extend([
        api('X134','2xh6-psuq','project_building_identifier,project_description,project_phase_name,project_status_name,project_phase_actual_start_date,project_phase_actual_end_date,project_school_name',"project_building_identifier='X134' OR upper(project_school_name) LIKE '%134%'"),
        api('scenic','qexa-qpj6','lp_number,scen_lm_na,desdate,status,the_geom',"upper(scen_lm_na) LIKE '%PROSPECT%'"),
        api('hydro','6hbv-tek4','the_geom,feat_code,source_id,status',bbox),
        api('transport','r9cu-9r7b','the_geom,feat_code,source_id,status',bbox),
        api('structures','92m5-3pwp','the_geom,feat_code,sub_code,source_id,status,descriptio',bbox),
        ('misc','https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q='Planimetric Miscellaneous',limit=5))
    ])
    edge="intersects(the_geom,'POLYGON((-73.9711 40.6716,-73.9711 40.6745,-73.9690 40.6745,-73.9690 40.6716,-73.9711 40.6716))')"
    queries.extend([api('curb','5xvt-8cbk','the_geom',edge),api('roadbed','i36f-5ih7','the_geom',edge)])
    return queries
if __name__=='__main__':
    folder=Path(sys.argv[1])
    out=fetch(folder,index())
    (folder/'civic.json').write_text(json.dumps(out,indent=2)+'\n')
