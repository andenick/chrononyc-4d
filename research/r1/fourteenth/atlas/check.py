"""R1N. Reproduce local municipal event crosswalks without uploading data or making live calls."""
from datetime import datetime
from pathlib import Path
from hashlib import sha256
import json
import sys
import pyproj
import shapely as sh
from elevation import read, compare, ROOT

# Street numbers are evidence, not keys. Each relationship must be assessed separately.
JOBS={
    '1084306':['100581595','100581602','100708799','123654296','121189203'],
    '1087833':['104190750','104059787'],
    '4538214':['420050919','420029392'],
    '4542385':['420050900','420051339']}
CONTROL={'100708799':'1009072','420050919':'4008446','420050900':'4008447','420051339':'4008448'}


def iso(t):
    return datetime.strptime(t,'%m/%d/%Y').date().isoformat() if t else None


def crosswalk(directory):
    jobs={}
    permits={}
    for key in ['MLOT','QLOT','JOB2']:
        for row in read(directory/key):
            if row['doc__']=='01':
                jobs[row['job__']]=row
    for key in ['PER','QPER','PER114']:
        for r in read(directory/key):
            if r['filing_status']=='INITIAL' and r['permit_type']==r['job_type'] and r['job_type'] in ('NB','DM'):
                permits[r['job__']]=r
    data={}
    proj=pyproj.Transformer.from_crs(4326,32618,always_xy=True)
    def geom(r):
        return sh.transform(sh.geometry.shape(r['the_geom']),proj.transform,interleaved=False)
    lots={r['bbl']:geom(r) for r in read(directory/'TAX')}
    shapes={r['bin']:geom(r) for r in read(directory/'FP2')}
    for row in read(directory/'FP2'):
        b=row['bin']
        p=shapes[b]
        item={k:row[k] for k in ('doitt_id','base_bbl','mappluto_bbl','construction_year','height_roof')}
        pluto,=[r for r in read(directory/'PLOT') if r['bbl'].split('.')[0]==item['mappluto_bbl']]
        item['pluto']={k:pluto[k] for k in ('address','yearbuilt','numfloors')}
        def overlay(p):
            return {k:dict(m2=round(g.intersection(p).area,2),
                           pct=round(100*g.intersection(p).area/p.area,2)) for k,g in lots.items() if g.intersects(p)}
        item.update(area_m2=round(p.area,2),lot_intersections=overlay(p),jobs=[])
        for prev in read(directory/'OLD'):
            if prev['base_bbl']!=row['base_bbl']:continue
            old=geom(prev)
            item['former']=dict(bin=prev['bin'],doitt_id=prev['doitt_id'],built=prev['construction_year'],
                                demolition=prev['demolition_year'],area_m2=round(old.area,2),
                                overlap_m2=round(old.intersection(p).area,2),lot_intersections=overlay(old))
        for number in JOBS[b]:
            j=jobs[number]
            a=permits[number]
            assert a['bin__']==j['bin__']==CONTROL.get(number,b)
            item['jobs'].append(dict(number=number,bin=j['bin__'],lot=j['lot'],number_on_street=j['house__'],
                street=j['street_name'],kind=j['job_type'],approval=iso(j.get('approved')),
                permit=a['permit_si_no'],initial=iso(a['issuance_date']),fully_permitted=iso(j.get('fully_permitted')),
                signoff=iso(j.get('signoff_date')),proposed_stories=j.get('proposed_no_of_stories'),
                proposed_feet=j.get('proposed_height')))
        certs=read(directory/'CO')
        item['legacy_co']={r['c_o_issue_date'][:10]:r['issue_type'] for r in certs if r['bin_number']==b}
        item['initial_now_co']={r['c_of_o_number']:r['c_of_o_issuance_date'] for r in read(directory/'CERT')
                                if r['bin']==b and r['c_of_o_filing_type']=='Initial'}
        item['hpd']=[r['buildingid'] for r in read(directory/'HPD') if r['bin']==b]
        item['address_points']=[r['addresspointid'] for r in read(directory/'AP') if r['bin']==b]
        data[b]=item
    ap,=[r for r in read(directory/'AP') if r['addresspointid']=='10173410']
    job,=[r for r in read(directory/'HOUS') if r['job_number']=='420029392']
    point=sh.Point(*proj.transform(float(job['longitude']),float(job['latitude'])))
    for b in ('4542385','4538214'):
        data[b]['distance_m']={'AP10173410':round(geom(ap).distance(shapes[b]),2),
                               'DCP420029392':round(point.distance(shapes[b]),2)}
    assert data['4538214']['legacy_co']['2013-09-20']=='Final'
    assert not data['4542385']['legacy_co']
    assert data['1084306']['initial_now_co']['1084306-0000001'].startswith('11/08/21')
    return data


def verify(scratch):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    d=scratch/'r1n-atlas'
    for record in read(ROOT/'receipts.json'):
        if 'sha256' in record:
            assert sha256((d/record['key']).read_bytes()).hexdigest()==record['sha256'],record['key']
    assert crosswalk(d)==read(ROOT/'chronology.json')
    observed=compare(scratch/'r1m/c/pack',scratch)
    assert observed==read(ROOT/'elevation.json')
    for n in ['4920','9306']:
        assert abs(observed['4542385'][n]['absolute']['median']-observed['4538214'][n]['absolute']['median'])<.5
        assert observed['1084306'][n]['relative']['median']<15 and observed['1087833'][n]['relative']['median']>35
    sources=read(ROOT.parent/'change/sources.json')
    for b in JOBS:
        frames=sources['cases'][b]['frames']
        assert len(frames)==14
        for year,source in frames.items():
            assert sha256((scratch/'r1n/crops'/b/(year+'.png')).read_bytes()).hexdigest()==source['sha256']
    print('Verified 4 target records, 10 initial permits, 8 airborne profiles and 56 crop hashes.')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
