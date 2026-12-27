"""Replay the DOB, OTI footprint and pre-intervention date checks on private inputs."""
from pathlib import Path
from hashlib import sha256
import json
import sys
from datetime import datetime
from shapely.geometry import shape
from shapely import transform
from pyproj import Transformer
from PIL import Image, ImageStat

here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
cache=root/'r1n-pilots'


def read(f):
    return json.loads(f.read_bytes())


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def date(v):
    for fmt in ('%Y-%m-%d','%m/%d/%Y','%m/%d/%y'):
        try:
            return datetime.strptime(v.split('T')[0].split(' ')[0],fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(v)


def fields(r,names):
    return {k:r.get(k) for k in names.split()}


tables={}
for rec in read(here/'receipts.json'):
    name=rec['id']
    f=cache/name
    assert rec['status']==200 and digest(f)==rec['sha256'], name
    assert rec['url'].startswith('https://data.cityofnewyork.us/resource/')
    tables[name]=read(f)
    assert len(tables[name])==rec['rows']<1000
assert date(tables['oldest'][0]['min_c_o_issue_date'])=='2012-07-12'
assert tables['oldest'][0]['max_c_o_issue_date'].startswith('2105')
out={}
for src in tables['fp']:
    b=src['bin']
    part=fields(src,'doitt_id base_bbl mappluto_bbl height_roof construction_year')
    part['addresses']=[fields(r,'addresspointid house_number house_number_range full_street_name address_status')
                       for r in tables['apdetail'] if r['bin']==b]
    former=[r for r in tables['hf'] if r['bin']==b]
    if former:
        old,=former
        part['earlier']=fields(old,'doitt_id demolition_year height_roof')
        new=shape(src['the_geom'])
        part['earlier']['overlap_fraction']=round(new.intersection(shape(old['the_geom'])).area/new.area,4)
    history={}
    for r in tables['jobsD']:
        if r['bin__']!=b or r['doc__']!='01':
            continue
        job=r['job__']
        assert r['withdrawal_flag']=='0'
        data=fields(r,'job_type lot house__ street_name existing_height proposed_height proposed_no_of_stories')
        data.update({k:date(r[k]) for k in ('pre__filing_date','approved','fully_permitted','signoff_date')})
        for d in tables['dims']:
            if d.get('vertical_enlrgmt')=='Y' and d['job__']==job:
                data['vertical_enlargement_sqft']=d['enlargement_sq_footage']
        permits=[p for p in tables['permits'] if p['job__']==job and p['bin__']==b and p['filing_status']=='INITIAL']
        data['initial_by_type']={k:min(date(p['issuance_date']) for p in permits if p['permit_type']==k)
                                  for k in set(p['permit_type'] for p in permits)}
        for k in ('Temporary','Final'):
            dates=sorted({date(x['c_o_issue_date']) for x in tables['co2'] if x['job_number']==job and x['issue_type']==k})
            assert dates==sorted({date(x['c_o_issue_date']) for x in tables['bisCO'] if x['job_number']==job and x['bin_number']==b and x['issue_type']==k})
            if dates:
                data[k]=dates
        assert history.setdefault(job,data)==data
    for r in tables['nowJ']:
        if r['bin']!=b or r['job_type']!='New Building' or not r['job_filing_number'].endswith('-I1'):
            continue
        job=r['job_filing_number']
        data=fields(r,'job_type lot house_no street_name proposed_height proposed_no_of_stories')
        data.update({k:date(r[k]) for k in ('filing_date','approved_date','first_permit_date','signoff_date')})
        gc=min(date(p['issued_date']) for p in tables['nowP'] if p['job_filing_number']==job and p['work_type']=='General Construction')
        assert data['first_permit_date']==gc
        for x in tables['nowCO']:
            if x['bin']==b and x['job_filing_name']==job[:-3]:
                data.setdefault(x['c_of_o_filing_type'],[]).append(date(x['c_of_o_issuance_date']))
        assert data['Final']==[data['signoff_date']]
        history[job]=data
    part['jobs']=history
    out[b]=part
assert set(out['2124436']['jobs'])=={'200738844'}
assert out['2124572']['jobs']['201055366']['vertical_enlargement_sqft']=='14352'
assert not any(r.get('vertical_enlrgmt')=='Y' and r['bin__']=='2124436' for r in tables['bxneighbors'])
assert out['3349056']['addresses'][0]['house_number_range']=='939'
assert out['2126638']['earlier']['demolition_year']=='2020'
for slug in ('charlotte_st','eastern_pkwy'):
    doc=read(root/'r1m/c/pack/review'/slug/'scene.json')
    for r in doc['records']:
        if r.get('bin') in out:
            part=out[r['bin']]
            assert 'before' not in part
            assert part['mappluto_bbl']==r['bbl']
            part['before']=fields(r,'id name height start')
assert all('before' in p for p in out.values())
sources=read(root/'r1n/sources.json')
sites,=[k for k,v in sources.items() if isinstance(v,dict) and '2124572' in v]
for b in ('2124572','2126638','3395389','3349056'):
    frames=sources[sites][b]['frames']
    assert len(frames)==14
    for year,v in frames.items():
        assert digest(root/'r1n/crops'/b/(year+'.png'))==v['sha256']
    out[b]['ordered_14_sha256']=sha256(''.join(y+frames[y]['sha256'] for y in sorted(frames)).encode()).hexdigest()
# Two separate modern footprint centers in the same imagery. No alignment fit.
origin=sources[sites]['2124572']['origin']
tr=Transformer.from_crs(4326,3857,always_xy=True)
for b in ('2124572','2124436'):
    src,=(r for r in tables['fp'] if r['bin']==b)
    x,y=transform(shape(src['the_geom']),tr.transform,interleaved=False).centroid.coords[0]
    q=[(.5+v/40075016.68557849)*2**26-c for v,c in zip((x,-y),origin)]
    out[b]['minford_center']=[round(v,2) for v in q]
    x,y=map(round,q)
    values={}
    for year in sorted(sources[sites]['2124572']['frames']):
        with Image.open(root/'r1n/crops/2124572'/(year+'.png')) as im:
            check=im.convert('L').crop((x-4,y-4,x+5,y+5))
            values[year]=ImageStat.Stat(check).median[0]
    out[b]['center_luma_9px']=values
print(json.dumps(out,sort_keys=True,indent=2))
