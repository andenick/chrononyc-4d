"""Optional network refresh of bounded non-personal public records in private scratch."""
import sys,requests,json,datetime
from pathlib import Path
from hashlib import sha256

D=Path(sys.argv[1])/'r1z-qn'
D.mkdir(exist_ok=True)
links={}
taxids="bbl in ('4005910009','4006490055','4006490056','4006490057','4006490157','4006497501')"


def get(key,identifier,where='',fields=''):
    base="https://data.cityofnewyork.us/"
    suffix="resource/" if fields else "api/views/"
    params={'$select':fields,'$where':where,'$limit':500} if fields else None
    target=D/key
    receipt=D/(key+'.json')
    if not target.is_file():
        with requests.get(base+suffix+identifier+'.json',params=params,stream=True,timeout=15) as resp:
            data=next(resp.iter_content(450000))
            assert len(data)<450000
            info=dict(url=resp.url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      http=resp.status_code,sha256=sha256(data).hexdigest(),id=identifier)
            receipt.write_text(json.dumps(info))
            target.write_bytes(data)
    links[key]=json.loads(receipt.read_bytes())
    print(key,links[key]['http'],target.stat().st_size)
    return json.loads(target.read_bytes()) if links[key]['http']==200 else []


get('TAX','i38t-6if2',taxids,'bbl,block,lot,condo_flag,effective_tax_year,bill_bbl_flag,the_geom')
get('CHANGE','qt5r-nqxp',taxids+" and field in ('YearBuilt','NumBldgs','NumFloors','LotArea','yearbuilt','numbldgs','numfloors','lotarea')",'bbl,field,old_value,new_value,type,version')
for key,i in [('LEG','8h5j-fqxa'),('MAST','bnx9-e6tj')]:
    obj=get(key,i)
    if obj:
        print(obj['name'],','.join(c['fieldName'] for c in obj['columns']))
legal=get('BASE','8h5j-fqxa',"borough=4 and ((block=649 and lot in (55,56,57,157,7501)) or (block=591 and lot=9))","document_id,block,lot,partial_lot,property_type,street_number,street_name,good_through_date")
ids=sorted({r['document_id'] for r in legal if '2006'<=r['document_id'][:4]<='2012' and r['document_id'].isalnum()})
print(len(legal),len(ids))
for i in range(0,min(200,len(ids)),60):
    which=','.join("'"+k+"'" for k in ids[i:i+60])
    get('INDEX'+str(i),'bnx9-e6tj',"document_id in ("+which+")","document_id,doc_type,document_date,recorded_datetime")
(D/'municipal.json').write_text(json.dumps(links,indent=1)+'\n')
