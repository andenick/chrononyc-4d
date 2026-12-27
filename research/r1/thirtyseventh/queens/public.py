"""Queens public municipal and bibliographic records without person or financial fields."""
from pathlib import Path
import requests,json,sys,hashlib,datetime
from concurrent.futures import ThreadPoolExecutor
D=Path(sys.argv[1]);D.mkdir(exist_ok=True)
jobs={}
def add(key,url,cap=125000,**params):jobs[key]=(url,cap,params)
def ny(key,ref,sel,where,group='',cap=125000,limit=500):
 args={'$select':sel,'$where':where,'$limit':limit}
 if group:args['$group']=group
 add(key,'https://data.cityofnewyork.us/resource/'+ref+'.json',cap,**args)
def fetch(k):
 u,cap,args=jobs[k]
 p=D/(k+'.json')
 if p.exists():return
 rec=dict(url=requests.Request('GET',u,params=args).prepare().url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=None)
 try:
  with requests.get(u,params=args,stream=True,timeout=21)as resp:
   data=resp.raw.read(cap+1,decode_content=True)
   rec['status']=resp.status_code
   if len(data)<=cap:
    with (D/k).open('xb')as f:f.write(data)
    rec.update(size=len(data),sha256=hashlib.sha256(data).hexdigest())
 except requests.RequestException as e:rec.update(status=type(e).__name__)
 with p.open('x')as f:json.dump(rec,f)
 print(k,rec['status'],rec.get('size'),flush=True)
for i,q in enumerate(['Property Address Directory','historical property assessment','Queens street numbering','Queens alteration maps','Street Name Changes','street centerline address range','historical tax map','NYC address assignment','Queens tax lot addresses','curb location']):
 add('ny'+str(i),'https://api.us.socrata.com/api/catalog/v1',155000,q=q,domains='data.cityofnewyork.us',limit=5)
for i,q in enumerate(['"Local Board" AND "Long Island City" AND "Queens"','"First Ward" AND "assessment" AND "Astoria"','"renumbering" AND "Queens"','"street names" AND "Long Island City" AND "Maps"','"Queens" AND creator:(Sanborn) AND date:[1888 TO 1930]','"city record" AND "New York" AND date:[1920 TO 1923]','"Astoria" AND "map" AND "Long Island City" AND date:[1888 TO 1930]','"Patterson Avenue" AND "Queens" AND "Rapelje"']):
 add('ia'+str(i),'https://archive.org/advancedsearch.php',60000,q=q,output='json',rows=25,**{'fl[]':['identifier','date','title']})
for i,q in enumerate(['Astoria Queens Sanborn','Long Island City ward','Queens Astoria map 1898']):
 add('loc'+str(i),'https://www.loc.gov/maps/',220000,q=q,fo='json',c=6)
for k,path in [('tax','https://www.nyc.gov/site/finance/property/property-digital-tax-map.page'),('qtopo','https://queensbp.nyc.gov/topographical-bureau/'),('map','https://nycplanning.github.io/dcm/'),('ward','https://www.nyc.gov/site/records/historical-records/collections.page')]:
 add(k,path,185000)
group='block,lot,street_name,street_number'
ny('legal','8h5j-fqxa',group+',count(*) as n',"borough=4 and ((block=623 and lot in (37,38,39)) or (block=625 and lot in (108,8,79,80,81,82,83,84)) or (block=626 and lot in (11,10,9,8,7)))",group)
ny('points','uf93-f8nk','bin,addresspointid,street_name,post_type,house_number,address_source,address_status,the_geom',"within_circle(the_geom,40.76358,-73.92186,150)",cap=220000)
def run():
 left=8750000-sum(p.stat().st_size for p in D.iterdir())
 assert sum(v[1]for k,v in jobs.items()if not (D/(k+'.json')).exists())<left
 with ThreadPoolExecutor(3)as pool:list(pool.map(fetch,jobs))
if __name__=='__main__':run()
spatial="within_box(the_geom,40.76454,-73.9231,40.76262,-73.9201)"
ny('dcm','g6zj-tzgn','*',spatial,cap=200000)
ny('cscl','inkn-q76z','*',spatial,cap=240000)
ny('ash','yjxr-fw8i','year,bble,period,easement,block,lot,staddr,ltdepth,ltfront,blddepth,bldfront,stories,bldgcl,bin',"boro='4' and ((block=623 and lot in(38,39)) or (block=625 and lot in (108,79)) or (block=626 and lot in (7,11)))",cap=350000,limit=1300)
for ref in ['yjxr-fw8i','bc8t-ecyu','uf93-f8nk','g6zj-tzgn','inkn-q76z']:
 add('view'+ref,'https://data.cityofnewyork.us/api/views/'+ref+'.json',185000)
for i,q in enumerate(['"Queens Borough" AND "street names"','"First Ward" AND "Queens"','"Long Island City" AND "numbering"','"city record" AND date:[1918 TO 1923]','"Astoria" AND "Long Island City" AND mediatype:texts AND date:[1910 TO 1930]','"Queens" AND "public improvements"','"Borough of Queens" AND title:(report) AND date:[1918 TO 1930]']):
 add('map'+str(i),'https://archive.org/advancedsearch.php',99000,q=q,output='json',rows=90,**{'fl[]':['identifier','date','title']})
for i,q in enumerate(['"Queens" AND "renumbering"','"Long Island City" AND "numbering"','"house numbering" AND "Queens"','"Fourth avenue" AND "Jamaica avenue" AND "assessment"','"31st avenue" AND "33d street" AND "Queens"','"Briell" AND "100"','"First Ward" AND "paving" AND "Queens"','"Rapelje" AND "Jamaica" AND "Fourth"']):
 add('col'+str(i),'https://rerecord.library.columbia.edu/results.php',110000,ocr_text=q,rows=16)
if __name__=='__main__':run()
area="intersects(the_geom,'POLYGON((-73.9231 40.76262,-73.9201 40.76262,-73.9201 40.76454,-73.9231 40.76454,-73.9231 40.76262))')"
for k,ref in [('ch','inkn-q76z'),('old','g6zj-tzgn')]:ny(k,ref,'*',area,cap=245000)
for i,label in enumerate(['BRIEL','RAPEL','JAMAICA','PATTERSON']):
 ny('alias'+str(i),'g6zj-tzgn','borough,street_nm,old_st_nm,streetwidt,record_st,build_stat',"upper(old_st_nm) like '%"+label+"%'",limit=140)
for i,q in enumerate(['"Briell st" AND "Jamaica"','"Rapelje av" AND "Jamaica"','"Briell st" AND "n Jamaica"','"Briell street" AND "Jamaica avenue"','"Briell st" AND "Broadway"','"Briell" AND "Astoria" AND "150"','"Briell" AND "Armac"','"Briell" AND "Graham" AND "street"','"Briell" AND "Patterson"','"Jamaica" AND "Briell" AND "Queens"']):
 add('corner'+str(i),'https://rerecord.library.columbia.edu/results.php',185000,ocr_text=q,rows=24)
def scan(v,n):
 root=f'ldpd_7031148_{v:03}';file=f'{root}_{n:08}'
 add(f'p{v}_{n}',f'https://www1.columbia.edu/sec/cu/lweb/digital/collections/cul/texts/{root}/gallery/images/{file}.jpg',1500000)
 add(f'ocr{v}_{n}','https://rerecord.library.columbia.edu/document.php',160000,vol=root,page=file)
scan(14,489)
if __name__=='__main__':run()
for v,n in [(14,525),(19,805),(53,1208)]:
 root=f'ldpd_7031148_{v:03}';file=f'{root}_{n:08}'
 add(f'p{v}_{n}',f'https://www1.columbia.edu/sec/cu/lweb/digital/collections/cul/texts/{root}/gallery/images/{file}.jpg',440000)
for v,n in [(54,459),(54,495),(59,771),(93,982)]:
 add(f'book{v}_{n}',f'https://archive.org/download/realestaterecord{v}newy/page/{n}_w1200.jpg',920000)
if __name__=='__main__':run()
