"""R1W replay from checkout root. Read-only. Supply private R1W pack and optional R1X scratch."""
from pathlib import Path
from datetime import date,timedelta
import csv,hashlib,json,sys,subprocess,collections
P=Path(__file__).resolve().parent
E=P.parents[1]/'fifth/pilots'
BASE='3a43dfa5ba539183e70cadea717c87d3e76691b9'
def js(p):
    return json.loads(p.read_bytes())
def rows(p):
    return list(csv.DictReader(p.read_text().splitlines()))
def digest(b):
    return hashlib.sha256(b).hexdigest()
def evidence(raw):
    data={}
    for receipt in js(P/'receipts.json'):
        k=receipt['id']
        b=(raw/k).read_bytes()
        assert digest(b)==receipt['sha256'] and len(b)==receipt['bytes'],k
        if k=='metadata':
            assert b'5110 = Garage' in b and b'2100 = Building' in b
            continue
        assert receipt['status']==200
        data[k]=json.loads(b)
        if k!='catalog':
            assert len(data[k])==receipt['rows']<1000
    assert data['lot1']==data['lot']==[]
    assert data['bostonJobs']==data['bostonLot']
    assert {r['lot'] for r in data['bostonJobs']}=={'00017'}
    assert {r['bbl'] for r in data['bostonNow']}=={'2029660017'}
    assert {r['addresspointid'] for r in data['bostonAP']}=={'2018525','2018526'}
    assert {(r['bin__'],r['lot']) for r in data['butler'] if r['lot']!='07502'}=={('3388742','00038'),('3388743','00035')}
    assert {(r['bin'],r['house_number']) for r in data['apdetail'] if r['bin'].startswith('33887')}=={('3388742','34'),('3388743','26')}
    assert any(r['job_number']=='220576721' and r['issue_type']=='Final' and r['c_o_issue_date'][:10]=='2020-06-23' for r in data['bisCO'])
    assert any(r['job__']=='200680325' and r['signoff_date']=='09/13/2007' and r['proposed_height']=='12' for r in data['jobsD'])
    return [r for k,v in data.items() if k.startswith('classes') for r in v]
def day(d,step=0):
    return (date.fromisoformat(d)+timedelta(days=step)).isoformat()
def dates(row):
    # Externally expected first comparison boundaries from R1E, J and N.
    start={'2010271':'2006-01-01','2010272':'2006-01-01','3029639':'2020-01-01',
           '2124572':'2014-01-01','2124436':'2014-01-01','3395389':'2010-01-01',
           '2126638':'2023-01-01','2010282':'1986-01-01','3347227':'1892-10-21'}.get(row['bin'],row['start'])
    end=row['end_exclusive']
    anchors=[start,row['start'],end,'2026-12-26']
    gaps=[]
    if row['bin']=='3347227':
        gaps=[(f'{y}-01-01',f'{y}-12-31') for y in [1898,1900,1901]]
        anchors.extend(date for pair in gaps for date in pair)
    samples={day(x,i) for x in anchors for i in (-1,0,1)}|{f'{y}-06-15' for y in range(1856,2027)}
    held=row['action']=='hold'
    return ('' if held else start), {d: not held and start<=d<end and not any(a<=d<b for a,b in gaps) for d in sorted(samples)}
def run(root,raw=None):
    sys.path.insert(0,str(E))
    import check_scene
    check_scene.check(root)
    table=rows(E/'reconciliation.csv')
    by={r['bin']:r for r in table if r['route']!='curated'}
    city={r['bin']:r for r in rows(E/'city.csv')}
    assert len(city)==786 and city.keys()==by.keys()
    manual=js(P/'garages.json')
    garages={r['bin']:r for r in manual}
    assert len(garages)==len(manual)==42
    if raw:
        fresh=evidence(raw)
        assert len(fresh)==786 and set(by)=={x['bin'] for x in fresh}
        for x in fresh:
            b=x['bin']
            c=city[b]
            assert (x['doitt_id'],x['base_bbl'],x['mappluto_bbl'],x.get('construction_year',''))==(c['fp_id'],c['base_lot'],c['fp_lot'],c['fp_year'])
            assert x['feature_code']==('5110' if b in garages else '2100')
    curated=json.loads(subprocess.check_output(['git','show',BASE+':data/curated/pilot_architectural_dossiers.json']))['dossiers']
    manual_lot={d['building_uid']:d.get('bbl') or '' for d in curated}
    assert len(manual_lot)==15 and {r['bin'] for r in table if manual_lot.get(r['uid'],r['bbl'])!=r['bbl']}=={'2010278'}
    primary={}; extras={}
    for area in ('charlotte_st','eastern_pkwy','separate_3029669'):
        s=js(root/'review'/area/'scene.json')
        for r in s['records']:
            assert r['id'] not in primary
            primary[r['id']]=r
        for r in s.get('inventory',{}).get('other',[]):
            assert r['id'] not in extras
            extras[r['id']]=r
    assert len(primary)==279 and len(extras)==515 and not primary.keys() & extras.keys()
    out=[]; tests=[]
    for r in table:
        uid,b=r['uid'],r['bin']
        c=city[b] if r['route']!='curated' else {}
        if b in garages:
            assert garages[b]==dict(bin=b,uid=uid,code='5110',fp_year=int(c['fp_year'] or 0) or None,lot_year=int(c['pl_year'] or 0) or None)
        start=stop=''
        if r['served']=='no':
            q=extras[uid]
            assert bool(q['paths'])==(r['action']=='outline_only') and not any(k in q for k in ('built','start','stop'))
            assert b in q['source'] and r['bbl'] in q['source']
        else:
            q=primary[uid]
            assert (q.get('bin') or '')==b and (q.get('bbl') or '')==r['bbl']
            if r['served']=='primary':
                assert q['start']==r['start'] and day(q['stop'],1)==r['end_exclusive']
            else:
                assert q['kind']=='context' and b=='3029669'
            start,days=dates(r)
            if start:stop=q['stop']
            tests.append(({k:q[k] for k in ('id','bin','kind','start','stop') if k in q},days))
        tags=[]
        if b in garages:tags.append('garage')
        if c and not c['fp_year']:tags.append('no_fp_year')
        if c and c['base_lot']!=r['bbl']:tags.append('billing')
        if c and min(int(c['fp_year'] or 0),int(c['pl_year'] or 0)) and abs(int(c['fp_year'])-int(c['pl_year']))>=5:tags.append('year_gap')
        if b=='2010278':tags.append('curated_lot')
        if start and start!=r['start']:tags.append('delayed')
        if b=='3347227':tags.append('phase_gaps')
        if c:
            for tag in ('dm_signed','nb_permitted','historic_overlap'):
                if c[tag] not in ('','0'):tags.append(tag)
        out.append(dict(uid=uid,bin=b,base=c.get('base_lot',''),billing=r['bbl'],code='5110' if b in garages else '2100' if c else '',fp_year=c.get('fp_year',''),lot_year=c.get('pl_year',''),route=r['action'],nominal=r['start'],first=start,last=stop,warning='|'.join(tags)))
    sources={name:subprocess.check_output(["git","show",BASE+":viewer/src/scene/"+name+".ts"],text=True) for name in ("LinkedPlan","EvidenceHolds","TimelineHolds","SceneDates")}
    n=subprocess.check_output(['node',str(P/'boundaries.mjs')],input=json.dumps(dict(cases=tests,sources=sources)).encode())
    print('boundary samples',int(n),'warnings',collections.Counter(t for row in out for t in row['warning'].split('|') if t),file=sys.stderr)
    w=csv.DictWriter(sys.stdout,fieldnames=out[0],lineterminator='\n')
    w.writeheader();w.writerows(out)
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
