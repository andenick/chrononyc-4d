"""Offline replay. Give private receipt directory, R1X pack, historic sample and atlas dir."""
from pathlib import Path
from hashlib import sha256
import json,csv,sys
from datetime import datetime
from io import StringIO
from shapely import union_all,Polygon
D=Path(__file__).resolve().parent
X,W,S,A=map(Path,sys.argv[1:5])
read=lambda f:json.loads(f.read_bytes())
digest=lambda f:sha256(f.read_bytes()).hexdigest()
V=D.parents[1]/'twentyfourth/verification/revised.csv'
F=W/'review/union_square/scene.json'
local={p.name:p for p in [W/'index.html',V,F,S,D/'design.json']}
for receipt in read(D/'receipts.json'):
    key=receipt['id']
    f=local.get(key,(A if key.startswith('BR3-') else X)/key)
    assert digest(f)==receipt['sha256'], key
assert sha256(read(S)['payload'].encode()).hexdigest()==read(S)['sha256']

ids=[r['uid']for r in csv.DictReader(V.open())if r['area']=='union_square' and r['kind']=='historic' and not r['review']]
index={r['id']:r for r in read(F)['records']}
g={k:union_all([Polygon(p[0],p[1:])for p in r['parts']])for k,r in index.items()if r['kind']=='building' or k in ids or k.startswith('ipkp-snf6-446850-')}
cur={k:v for k,v in g.items() if index[k]['kind']=='building'}
raw={'ipkp-snf6-'+r['doitt_id']+'-'+sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()[:16]+'-0':r for r in json.loads(read(S)['payload'])}
rows=[]
for k in ids:
    s=raw[k]
    r,=[t for t in read(X/'old')if all(t.get(a)==s.get(a)for a in ['bin','doitt_id','construction_year','demolition_year'])]
    assert int(r.get('construction_year',0))==(index[k].get('built') or 0)
    assert int(r.get('demolition_year',0))==(index[k].get('end') or 0)
    assert index[k].get('bin','1000000')==r['bin']
    a=g[k]
    hits=[(a.intersection(b).area/a.union(b).area,j) for j,b in cur.items()if a.intersects(b) and a.intersection(b).area>0]
    iou,j=max(hits,default=(0,''))
    c={}
    if j:
        c,=[t for t in read(X/'cur') if t['doitt_id']==j.split('-')[2]]
        assert c['bin']==index[j]['bin']
    cover=a.intersection(union_all([cur[h] for _,h in hits])).area/a.area
    dm=sorted({t['job__']for t in read(X/'jobsD')if t['job_type']=='DM' and r['base_bbl']=='1'+t['block']+t['lot'][-4:]})
    rows.append(dict(uid=k,**{q:r.get(q)for q in 'objectid bin base_bbl construction_year demolition_year last_status_type last_edited_date'.split()},area_m2=round(a.area,2),best=j,best_bin=c.get('bin'),best_base=c.get('base_bbl'),best_billing=c.get('mappluto_bbl'),best_year=c.get('construction_year'),iou=round(iou,4),joint_cover=round(cover,4),lot_DM=' '.join(dm)))
assert len(set(ids))==len(rows)==19
twin=[v for k,v in g.items() if k.startswith('ipkp-snf6-446850-')]
assert len(twin)==2 and twin[0].equals(twin[1])
for group in ['1080754 1080755','1017861 1017862','1009217','1016170 1016171 1016172 1016173 1016174 1016175','1084649 1015420']:
    a=union_all([g[r['uid']] for r in rows if r['bin']in group.split()])
    b=union_all([v for k,v in cur.items() if index[k]['bin'] in (group+' 1087725 1087083').split() and v.intersects(a)])
    print(group,a.intersection(b).area/a.union(b).area)
with StringIO() as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    assert f.getvalue()==(D/'cases.csv').read_text()
with StringIO() as f:
    w=csv.writer(f,lineterminator='\n')
    keys='job__ job_type bin__ block lot house__ street_name pre__filing_date fully_permitted signoff_date job_status_descrp withdrawal_flag'.split()
    w.writerow(keys+['initial_same_type_bin_date','bis_CO_final'])
    combined=read(X/'jobsD')+read(X/'park')
    for v in sorted({tuple(t.get(q,'')for q in keys)for t in combined}):
        issues=sorted({p['bin__']+' '+p['issuance_date']for p in read(X/'permits') if p['job__']==v[0] and p['filing_status']=='INITIAL' and p['permit_type']==v[1]})
        final=sorted({p['c_o_issue_date'][:10]for p in read(X/'bisCO') if p['job_number']==v[0] and p['issue_type']=='Final'})
        w.writerow([*v,' | '.join(issues),' | '.join(final)])
    assert f.getvalue()==(D/'jobs.csv').read_text()
assert len({r['lot_DM']for r in rows if r['best_bin']=='1087725'})==6
assert sum(not index[k].get('built') for k in ids)==9
assert sum(not index[k].get('end') for k in ids)==8
assert sum(not r['best'] for r in rows)==1
print('19 cases and filing summaries match. NOW CO counts and first/last records:')
for b in sorted({r['bin']for r in read(X/'nowCO')}):
    cs=sorted((datetime.strptime(r['c_of_o_issuance_date'].split()[0],'%m/%d/%y').date().isoformat(),r['job_filing_name'],r['c_of_o_filing_type'])for r in read(X/'nowCO') if r['bin']==b)
    print(b,len(cs),cs[0],cs[-1])
