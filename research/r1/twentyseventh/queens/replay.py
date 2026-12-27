"""Offline building measurements and dated address controls. Use as a script."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import csv
from datetime import datetime
import numpy as np
from pyproj import Transformer
from shapely import Point
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
D=Path(sys.argv[1])/'r1aa-queens'
Z=HERE.parents[1]/'twentysixth/queens'
sys.path.insert(0,str(Z))
from measure import read, mask, current, old, origin, r

frozen=json.loads((HERE/'design.json').read_bytes())
packet=D.parent/'r1z/c/pack'
for filename,key in [('index.html','app'),('review/astoria_33_31/scene.json','scene')]:
    assert sha256((packet/filename).read_bytes()).hexdigest()==frozen['inputs'][key]
docs={}
counts=[]
for key,meta in json.loads((HERE/'public.json').read_bytes()).items():
    buf=(D/key).read_bytes()
    assert sha256(buf).hexdigest()==meta['sha256']
    doc=json.loads(buf) if meta["status"]==200 else {}
    if isinstance(doc,list):
        assert len(doc)<500
        docs[key]=doc
    counts.append(dict(key=key,code=meta['status'],rows=len(doc) if isinstance(doc,list) else len(doc.get('results',[])) if 'results'in doc else ''))

def write(title,rows):
    with (D/(title+'.csv')).open('w',newline='') as out:
        w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def date(x):
    return datetime.strptime(x,'%m/%d/%Y').date().isoformat() if '/' in x else x[:10]

def cloud(code):
    q=read(code)
    p=current['4007600']
    ground=q[(q[:,3]==2)&mask(q,p.buffer(8))&~mask(q,p)]
    grade=np.median(ground[:,2])
    first=q[np.isin(q[:,3],[1,6])&(q[:,4]==1)]
    sub=first[mask(first,p.intersection(old['Q12']).buffer(-1))]
    uv=(sub[:,:2]-np.array(p.centroid.coords[0])) @ np.array([[.8578,.514],[-.514,.8578]])
    return np.c_[uv,sub[:,2]-grade,sub[:,6],sub[:,:2]],q

def sections(train,test):
    rows=[]
    halves=np.array([np.median(train[train[:,1]<0,2]),np.median(train[train[:,1]>=0,2])])
    const=np.median(train[:,2])
    def score(key,part):
        z=part[:,2]
        stance=part[:,1]>=0
        models={'old16':.3048*16,'current6081':.3048*60.81462875,'proposal70':.3048*70,
                'fit_one':const,'two':halves[stance.astype(int)],'swapped':halves[(~stance).astype(int)]}
        eligible=min(stance.sum(),(~stance).sum())>=30
        errors={k:r(np.abs(z-v).mean()) for k,v in models.items()}
        rows.append(dict(sample=key,n_sw=(~stance).sum(),n_ne=stance.sum(),median_sw=r(np.median(z[~stance])),
             median_ne=r(np.median(z[stance])),**errors,n_ok=eligible,
             improved=eligible and all(errors['two']<v for k,v in errors.items() if k!='two'),accepted=False))
    score('train_2014',train)
    score('test_2017',test)
    for swath in np.unique(test[:,3]):
        score(int(swath),test[test[:,3]==swath])
    cells={}
    for a in test:
        cells.setdefault(tuple(np.floor(a[4:])),[]).append(a)
    score('cells',np.array([np.median(v,axis=0) for v in cells.values()]))
    write('sections',rows)

def foliage(clouds):
    xy=Transformer.from_crs(4326,32618,always_xy=True).transform
    trees=[]
    for key,field in [('T95','recordid'),('T05','objectid'),('T15','tree_id')]:
        for a in docs[key]:
            point=np.subtract(xy(float(a['longitude']),float(a['latitude'])),origin)
            distance,b=min((p.distance(Point(point)),b) for b,p in current.items())
            row={'key':key,'id':a[field],'filed':a.get('created_at',a.get('cen_year',''))[:10],'address':a['address'],
                 'bin':a.get('bin',''),'x':r(point[0]),'y':r(point[1]),'nearest_of_four':b,
                 'distance_m':r(distance),'status':a.get('status',a.get('condition',''))}
            for yr,q in clouds.items():
                dist=np.linalg.norm(q[:,:2]-point,axis=1)
                grd=q[(dist<=5)&(q[:,3]==2),2]
                sub=q[(dist<=1.5)&(q[:,4]==1)]
                row[yr+'_first']=len(sub) if len(grd)>=30 else ''
                row[yr+'_high']=int((sub[:,2]>np.median(grd)+2).sum()) if len(grd)>=30 else ''
            trees.append(row)
    write('trees',trees)
    assert len([t for t in trees if t['id']in ('307268','307269','307270')
                and t['bin']==t['nearest_of_four']])==3

def jobs():
    items=[]
    for a in docs['BIS']:
        if a['filing_status']!='INITIAL':continue
        items.append(dict(bin=a['bin__'],job=a['job__'],permit=a['permit_si_no'],address=a['house__']+' '+a['street_name'],
                     lot=a['lot'],issued=date(a['issuance_date']),type=a['permit_type'],subtype=a.get('permit_subtype','')))
    write('permits',items)
    records=[]
    seen=set()
    for a in docs['OLDJ']:
        k=tuple(sorted(a.items()))
        if k in seen: continue
        seen.add(k)
        records.append(dict(bin=a['bin__'],job=a['job__'],address=a['house__']+' '+a['street_name'],
                     lot=a['lot'],approved=date(a.get('approved','')),signed=date(a.get('signoff_date','')),kind=a['job_type'],
                     existing_ft=a.get('existing_height',''),proposed_ft=a.get('proposed_height',''),
                     existing_stories=a.get('existingno_of_stories',''),proposed_stories=a.get('proposed_no_of_stories','')))
    write('jobs',records)
    write('counts',counts)
    assert not any(v['lot']=='00056' for v in docs['OLD']+docs['OLDJ'])
    assert len(docs['CONDOMAP'])==3
    assert {v['condo_number'] for v in docs['CONDOMAP']}=={'772'}
    assert len(docs['CONTROL'])==4
    assert not any(v['streetname']=='33 STREET' and v['bin']=='4538649' for v in docs['CONTROL'])
    write('hp',docs['HPD'])
    write('condo',docs['CONDOMAP'])
    events=[]
    for row in docs['INSPECT']:
        events.append(dict(source='itd7-gx3g',bin=row['bldg_current_bin_fk'],bbl=row['bbl'],when=date(row['insp_inspect_dt']),kind='inspection',address=row.get('location_1_address','')))
    for row in docs['PREVENT']:
        events.append(dict(source='ssq6-fkht',bin=row['bin'],bbl=row['bbl'],when=date(row['last_visit_dt']),kind='last visit',address=row['number']+' '+row['street']))
    for row in docs['LIFTS']:
        for fld in ['status_date','periodic_latest_inspection']:
            if fld in row:
                events.append(dict(source='e5aq-a4j2',bin=row['bin'],bbl='',when=date(row[fld]),kind=fld,address=row['house_number']+' '+row['street_name']))
    write('visits',events)
    write('registrations',[{k:a[k]for k in ['buildingid','bin','block','lot','housenumber','streetname','lastregistrationdate']} for a in docs['CONTROL']])

if __name__=='__main__':
    jobs()
    train,q14=cloud('4920')
    test,q17=cloud('9306')
    sections(train,test)
    foliage({'2014':q14,'2017':q17})
