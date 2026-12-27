"""R1Y Queens offline audit. No network. Write private crops only to scratch."""
import csv
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw
from pyproj import Transformer
from shapely.geometry import Polygon
from shapely.ops import unary_union


here = Path(__file__).resolve().parent
repo = here.parents[3]
scratch = Path(sys.argv[1])
pack = scratch/'r1x/viewer/pack'
slug = 'astoria_33_31'
output = scratch/'r1y-queens'
receipt = json.loads((here/'receipts.json').read_text())
files = {key:scratch/info['cached']/key for key, info in receipt.items()}
for key, path in files.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt[key]['sha256']
assert sum(key.endswith('.tile') for key in files) == 86
tables = {k:json.loads(f.read_bytes()) for k,f in files.items() if not k.endswith('.tile') and k!='doc'}
assert all(len(tables[k])<1000 for k in tables)
scene = json.loads((pack/'review'/slug/'scene.json').read_bytes())
rows = {r['id']:r for r in scene['records']}
current = [i for i,r in rows.items() if r['kind']=='building']
with (repo/'research/r1/twentyfourth/verification/revised.csv').open() as source:
    cases = [r['uid']for r in csv.DictReader(source)
             if r['area']==slug and r['kind']=='historic' and not r['review']]
assert len(cases)==len(set(cases))==16
shapes = {i:unary_union([Polygon(p[0],p[1:]) for p in r['parts']]) for i,r in rows.items()}
packet = json.loads((scratch/'expansion/sample/astoria_33_31-ipkp-snf6.json').read_bytes())
assert packet['sha256']==hashlib.sha256(packet['payload'].encode()).hexdigest()
assert packet['sha256']==json.loads((repo/'research/expansion'/f'{slug}.json').read_bytes())['snapshots']['ipkp-snf6']['sha256']
fields = packet['query']['$select'].split(',')


def uid(row):
    fields_hash = hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
    return f"ipkp-snf6-{row['doitt_id']}-{fields_hash[:16]}-0"


raw = {uid(r):r for r in json.loads(packet['payload'])}
full = {uid({key:r[key] for key in fields if key in r}):r for r in tables['full']}
assert len(full)==len(tables['full'])
project = Transformer.from_crs(32618,3857,always_xy=True).transform
l,b,r,t = scene['box']
east,north = scene['extent'][0]-l,scene['extent'][1]-b
refs = {}
for year in [1924,1951,1996,2024]:
    metadata = scene['images'][str(year)]
    source = pack/metadata['path']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == metadata['sha256']
    refs[year] = Image.open(source).convert('RGB')


def pixel(x,y):
    u,v = project(x+east,y+north)
    return (1+u/20037508.342789244)*33554432, (1-v/20037508.342789244)*33554432


def inspect(n,uid):
    center = shapes[uid].centroid
    u,v = pixel(center.x,center.y)
    span = 96 * 40075016.68557849 / (2**26) * .757
    panel = Image.new('RGB',(1800,200))
    dates = [2006,2008,2010,2012,2014] if n in (7,8,12,13) else [2001,2006,2008,2010,2012]
    for j,year in enumerate([1924,1951,1996,*dates,2024]):
        if year in refs:
            image = refs[year]
            def xy(x,y):
                return (x-l)*image.width/(r-l),(t-y)*image.height/(t-b)
            box = (*xy(center.x-span/2,center.y+span/2),*xy(center.x+span/2,center.y-span/2))
            crop = image.transform((200,200),Image.Transform.EXTENT,box,Image.Resampling.BILINEAR)
        else:
            mosaic = Image.new('RGB',(96,96))
            for a in range(int((u-48)//256),int((u+48)//256)+1):
                for h in range(int((v-48)//256),int((v+48)//256)+1):
                    path = files[f'{year}_{a}_{h}.tile']
                    tile = Image.open(path)
                    assert tile.size==(256,256)
                    mosaic.paste(tile,(a*256-round(u)+48,h*256-round(v)+48))
            crop = mosaic.resize((200,200),Image.Resampling.BILINEAR)
        draw = ImageDraw.Draw(crop)
        if year in [1996,2024]:
            for part in rows[uid]['parts']:
                for ring in part:
                    draw.line([((x-center.x)*200/span+100,(center.y-y)*200/span+100)for x,y in ring],(255,161,54),1)
        draw.rectangle((0,0,71,15),fill=(0,0,0))
        draw.text((2,1),f'{n:02} / {year}',fill=(255,255,255))
        panel.paste(crop,(j*200,0))
    panel.save(output/f'q{n:02}.jpg',quality=93)


def table(name,records):
    with (output/f'{name}.csv').open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


summaries = []
for n,i in enumerate(cases,1):
    record=full[i]
    assert raw[i] == {k:record[k] for k in fields if k in record}
    row=rows[i]
    start,end=int(record['construction_year']),int(record['demolition_year'])
    assert row.get('built')==(start or None) and row['end']==end and row['bin']==record['bin']
    kind = ('no_start' if not start else 'reversed' if start>end else 'equal' if start==end
            else 'adjacent' if start+1==end else 'held')
    if kind=='held':
        assert row['bin']=='4009963' and (start,end)==(2010,2013)
    g=shapes[i]
    pairs=sorted([(g.intersection(shapes[j]).area/g.union(shapes[j]).area,j)
                  for j in current if g.intersects(shapes[j])],reverse=True)
    matches='|'.join(rows[j]['bin'] for j in current if rows[j].get('bin')==row['bin'])
    multiple='|'.join(f"{rows[j]['bin']}={q:.6f}" for q,j in pairs if q>.000001)
    best=rows[pairs[0][1]] if pairs else {}
    summary=dict(case=f'Q{n:02}',uid=i,objectid=record['objectid'],doitt=record['doitt_id'],bin=row['bin'],
                 base_bbl=record['base_bbl'],start_raw=start,end_raw=end,code=kind,edited=record['last_edited_date'][:10],
                 status=record['last_status_type'],geom_source=record.get('geom_source',''),height_ft=record.get('height_roof',''),
                 x=round(g.centroid.x,3),y=round(g.centroid.y,3),area_m2=round(g.area,3),same_bin=matches,
                 current_iou=multiple,best_id=best.get('id',''),best_year=best.get('built',''))
    summaries.append(summary)
    if '--crops' in sys.argv:
        inspect(n,i)
table('cases',summaries)

# Compare DOB job-level dates with individual permits, without equating either
# with a physically surveyed building event. Match both raw lot and BIN.
def iso(text):
    if not text:
        return ''
    return datetime.strptime(text,'%m/%d/%Y').date().isoformat() if '/' in text else text[:10]


def lot(row):
    return '4'+row['block']+str(int(row['lot'])).zfill(4)


def links(row):
    keys=[]
    for q in summaries:
        components=[]
        if q['base_bbl']==lot(row):
            components.append('lot')
        if q['bin']==row['bin__']:
            components.append('historic')
        if row['bin__'] in q['current_iou']:
            components.append('spatial')
        if components:
            keys.append(q['case']+'-'+ '+'.join(components))
    return '|'.join(keys)


events={}
for row in tables['JOB']+tables['lotJOB']:
    num=row['job__']
    fields=[level for level in tables['levels'] if level['job__']==num and level['bin__']==row['bin__']]
    assert len(set(json.dumps(x,sort_keys=True) for x in fields))==1
    level=fields[0]
    issues={iso(p.get('issuance_date')) for p in tables['permit']+tables['lotpermit']
            if p['job__']==num and p['bin__']==row['bin__'] and p['permit_type']==p['job_type']==row['job_type']
            and p['filing_status']=='INITIAL'}
    event=dict(job=num,kind=row['job_type'],bin=row['bin__'],lot=lot(row),
               address=row['house__']+' '+row['street_name'],initial='|'.join(sorted(issues)),
               fully_permitted=iso(row.get('fully_permitted')),signed=iso(row.get('signoff_date')),
               disposition=row['job_status_descrp'],old_stories=level.get('existingno_of_stories',''),
               old_height=level.get('existing_height',''),new_stories=level.get('proposed_no_of_stories',''),
               new_height=level.get('proposed_height',''),links=links(row))
    assert num not in events or events[num]==event
    events[num]=event
table('events',[events[k] for k in sorted(events)])

# Post-hoc negative controls use a different group of historic rows.
assert set(raw)==set(full) and len(full)==45
controls=[]
for i in sorted(raw):
    for j in current:
        if not rows[j].get('bin') or rows[j]['bin']!=raw[i].get('bin'):
            continue
        controls.append(dict(group='target' if i in cases else 'other',historic=i,current=j,
                             bin=rows[j]['bin'],old_start=raw[i]['construction_year'],
                             old_end=raw[i].get('demolition_year',''),new_start=rows[j].get('built',''),
                             distance_m=round(shapes[i].distance(shapes[j]),4),
                             equal_year=int(rows[j].get('built')==int(raw[i]['construction_year']))))
table('controls',controls)
assert not any(p['lot']=='00009' for p in tables['perm591'])
assert not any(p['lot']=='00009' and p['block']=='00591' and p['job_type']=='DM' for p in tables['levels'])
assert all(r['last_status_type']=='Demolition' and not r.get('mappluto_bbl') for r in map(full.get,cases))
for q in summaries:
    if not q['best_id']:
        continue
    row = rows[q['best_id']]
    live, = [x for x in tables['present'] if x['bin']==row['bin'] and x['doitt_id']==q['best_id'].split('-')[2]]
    assert int(live.get('construction_year',0))==(row.get('built') or 0)
    assert round(float(live['height_roof'])*1200/3937,2)==row['height']

# A matching administrative year is a challenge, never a chronology correction.
links_by_case=[]
for q in summaries:
    dm=[e for e in events.values() if e['lot']==q['base_bbl'] and e['kind']=='DM' and e['signed']]
    same=any(int(e['signed'][:4])==q['end_raw'] for e in dm)
    links_by_case.append(dict(case=q['case'],dm_same_lot='|'.join(sorted(e['job'] for e in dm)),
        signed_year_hit='none' if not dm else 'yes' if same else 'no',
        signed_same_bin='|'.join(sorted(e['job'] for e in dm if e['bin']==q['bin'])),
        positive_start_repeated='unknown' if not q['start_raw'] or not q['best_year'] else
            'yes' if q['start_raw']==q['best_year'] else 'no',
        all_candidate_starts_held='yes'))
table('timing',links_by_case)
assert sum(x['signed_year_hit']=='yes' for x in links_by_case)==12
assert sum(x['positive_start_repeated']=='yes' for x in links_by_case)==10
assert sum(x['group']=='target' and x['equal_year'] for x in controls)==9
assert sum(x['group']=='other' and x['equal_year'] for x in controls)==3

plate=scene['images']['1947']
assert hashlib.sha256((pack/plate['path']).read_bytes()).hexdigest()==plate['sha256']
pins=dict(scene=hashlib.sha256((pack/'review'/slug/'scene.json').read_bytes()).hexdigest(),
          survey=packet['sha256'],query=packet['url'],survey_utc=packet['retrieved_at'],
          epochs={k:m['sha256'] for k,m in scene['images'].items()},accepted=False)
(output/'pins.json').write_text(json.dumps(pins,sort_keys=True,indent=2)+'\n')

intersections=[]
for q in summaries:
    g=shapes[q['uid']]
    ranking=sorted(((g.intersection(shapes[j]).area,j) for j in current if g.intersects(shapes[j])),reverse=True)
    if ranking:
        assert ranking[0][1]==q['best_id']
    else:
        assert q['case']=='Q13'
        ranking=[(0,j) for distance,j in sorted((g.distance(shapes[j]),j) for j in current)[:2]]
    for rank,(area,j) in enumerate(ranking,1):
        live=next((x for x in tables['present'] if x['doitt_id']==j.split('-')[2]),{})
        intersections.append(dict(case=q['case'],area_rank=rank if area else '',id=j,
            bin=rows[j]['bin'],base_bbl=live.get('base_bbl',''),mappluto=rows[j].get('bbl',''),
            roof_ft=live.get('height_roof',''),distance_m=round(g.distance(shapes[j]),4),
            intersection_m2=round(area,4),share_old=round(area/g.area,5),share_new=round(area/shapes[j].area,5)))
table('spatial',intersections)

# Guard the specific counterexamples, beyond matching aggregate counts.
assert len(events)==45
assert [x['case'] for x in links_by_case if x['signed_year_hit']=='no']==['Q07','Q08','Q13']
assert [x['case'] for x in links_by_case if x['signed_year_hit']=='none']==['Q12']
assert all(events[k]['initial']<events[k]['fully_permitted'] for k in ['401481883','401175768'])
assert [e['job_number'] for e in tables['CO'] if e['issue_type']=='Final']==['420092278']
assert [e['datecomplt'][:10] for e in tables['HOUS'] if e['job_number']=='420242687']==['2010-10-06']
assert {p['addresspointid'] for p in tables['AP'] if p['bin']=='4007600'}=={'10136','10137'}
assert [r['bin'] for r in intersections if r['case']=='Q16']==['4538649','4538648']
assert [r['case'] for r in summaries if not r['best_id']]==['Q13']
assert len([r for r in summaries if r['doitt']=='0'])==6
assert shapes[cases[5]].disjoint(shapes['ipkp-snf6-923640-98c95623076f1a0c-0'])
assert all(rows[i]['kind']=='historic' and rows[i]['source']=='ipkp-snf6' for i in cases)
if '--crops' in sys.argv:
    checks=[]
    for k,i in enumerate(cases,1):
        path=output/f'q{k:02}.jpg'
        x,y=pixel(shapes[i].centroid.x,shapes[i].centroid.y)
        checks.append(dict(case=f'Q{k:02}',uid=i,center_z18_x=round(x,3),center_z18_y=round(y,3),
                           sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    table('panels',checks)
