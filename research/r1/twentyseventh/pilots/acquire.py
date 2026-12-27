"""Bounded city evidence. Reuses pinned source references and immutable earlier raw bytes."""
from pathlib import Path
import sys,json,hashlib,io
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path.insert(0,str(R/'twentysixth/pilots'))
from collect import read,pin,HOST,LAYERS,SITES,get
from civic import api,fetch
from PIL import Image
assert pin(D/'design.json')=='38208ffc680301bc46417e7d857da874ac34255c75e36631aa72bdd6d7cf5ebf'
design=read(D/'design.json')
assert pin(R/'twentysixth/replan.json')==design['replan']
assert pin(R/'twentysixth/pilots/results.json')==design['r1z']
def records(s):
    queries=[api('usage','wavz-fkw8','bldg_id,org_code,data_as_of,room_function,count(*) as n',"bldg_id='X134' or org_code='X134'")]
    queries[0][2]['$group']='bldg_id,org_code,data_as_of,room_function'
    queries.append(api('jobs','ic3t-wcy2','bin__,job__,block,lot,house__,street_name,job_type,pre__filing_date,signoff_date,existing_height,existing_occupancy,job_description',"(bin__='2010273' OR bin__='2010282' OR (house__='1565' AND upper(street_name) LIKE '%CHARLOTTE%'))"))
    for uid,q in [('blue','Enrollment Capacity'),('school','School Buildings'),('grounds','Schoolyards'),('parks','Parks Monuments'),('gardens','Community Gardens')]:
        queries.append((uid,'https://api.us.socrata.com/api/catalog/v1',dict(domains='data.cityofnewyork.us',q=q,limit=9)))
    queries.extend([
        api("capacity","gkd7-3vk7","bldg_id,org_id,bldg_name,data_as_of","bldg_id='X134' or org_id='X134'"),
        api("pe","xqmg-7z3j","building_name,ats_code,inside_v_outside,address,function,location_name,building_code","building_code='X134' or ats_code='X134'"),
        api("rooms","wavz-fkw8","bldg_id,org_code,data_as_of,count(*) as n","bldg_id='X134' or org_code='X134'"),
        api("yards","bbtf-6p3c","location,address,dsfbldgcode,acres","dsfbldgcode='X134'"),
        api("permit","ipu4-2q9a","bin__,block,lot,house__,street_name,job_type,issuance_date,job__","bin__='2010282' OR (borough='BRONX' AND block='02966' AND lot='00032')"),
        api("tax","64uk-42ks","bbl,block,lot,address,yearbuilt,numfloors","bbl=2029660032 OR bbl=2029650082")
    ])
    queries[-4][2]["$group"]="bldg_id,org_code,data_as_of"
    queries.extend([api("lots","i38t-6if2","bbl,the_geom","bbl in ('2029650082','2029660032')"),api("aps","uf93-f8nk","bin,house_number,street_name,the_geom","bin in ('2010273','2117970','2010282')")])
    return fetch(s,queries)
def windows(s):
    old=read(R/'twentysixth/pilots/epochs.json')
    prior=read(R/'second/epochs/epochs.json')
    refs=read(s.parent/'r1b/epochs/catalog')
    assert pin(s.parent/'r1b/epochs/catalog')==prior['catalog_sha256']
    entries={}
    for site,row in old['sites'].items():
        l,t=row['origin'];slug=row['slug']
        for y in [2014,2016,1951,1996,2018,2020,2022,2024]:
            address=HOST+LAYERS[y]+'/MapServer'
            ref,=[r for r in refs['results'] if r.get('url')==address and r['owner']=='maps.nyc.data' and r['access']=='public' and prior['terms'] in (r.get('licenseInfo') or '')]
            records=[]
            pic=Image.new('RGB',(256,256))
            for x in range(l//256,(l+255)//256+1):
                for z in range(t//256,(t+255)//256+1):
                    raw=f'{y}_{x}_{z}.tile'
                    if y in [1951,1996,2024]:
                        path=s.parent/f'r1b/tiles/{y}/{x}_{z}.tile'
                        known=read(R/'second/tiles/receipts.json')['tiles']
                    else:
                        path=s.parent/f'r1b/epochs/{slug}/{raw}'
                        known=prior['sites'][slug]['layers'][str(y)]['tiles']
                    if not path.exists() and str(y) in row['layers']:
                        path=s.parent/'r1z-pilots'/raw
                        known=row['layers'][str(y)]['tiles']
                    url=f'{address}/tile/18/{z}/{x}'
                    cached=path.exists()
                    if not cached:path=s/raw
                    rec=get(path,url,'--fetch' in sys.argv and not cached)
                    if cached:assert any(r['url']==url and r['sha256']==pin(path) for r in known)
                    pic.paste(Image.open(path).convert('RGB'),(x*256-l,z*256-t))
                    records.append(dict(path=str(path.relative_to(s.parent)),**rec))
            target=s/f'{site}-{y}.png';pic.save(target)
            if str(y) in row['layers']:assert pin(target)==row['layers'][str(y)]['sha256']
            entries[target.name]=dict(origin=[l,t],sha256=pin(target),catalog=ref['id'],tiles=records)
    return entries
if __name__=='__main__':
    s=Path(sys.argv[1])
    assert not s.resolve().is_relative_to(R.parents[1])
    for kind,fn in [('civic',records),('windows',windows)]:
        data=fn(s)
        (s/(kind+'.json')).write_text(json.dumps(data,indent=2)+'\n')
