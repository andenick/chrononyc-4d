"""Review committed receipts without cached imagery."""
from pathlib import Path
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parent
read=lambda file:json.loads((ROOT/file).read_bytes())
digest=lambda file:sha256((ROOT/file).read_bytes()).hexdigest()
assert digest('design.json')=='1df44b778ed59b14e00bef76cb45fbd43db02a618fbaa704f811be4fdc9758db'
src=read('native.json')
assert src['inputs']==digest('../change/sources.json')
identity=read('identity.json')
assert not identity['public'] and not identity['accepted'] and identity['plan']==digest('design.json')
assert len(src['sites'])==8 and len(read('../change/sources.json')['tiles'])==src['tile_count']==392
assert set(src['sites'])==set(read('design.json')['subjects'])==set(identity['sites'])
for key,r in src['sites'].items():
    assert r['max_vertex_error']<=1
    assert len(r['frames'])==14 and '2004' not in r['frames']
    assert all(f['max_delta']==0 and min(f['shifts'])>0 for f in r['frames'].values())
    assert r['neighbor_inside'] is False
print('Native crops and record identity pass')

# With a run directory, check private replay results instead of stored summaries.
import sys
from collections import Counter
revision=read('revision.json')
assert digest('revision.json')=='12354889effeda39cb28b5dacc547e27b6909e605bf80e5776348dfd871577b8'
web=read('webp.json')
assert web['inputs']==digest('../change/dates.json')
assert set(web['cases'])==set(identity['sites'])
for site,frames in web['cases'].items():
    assert frames.keys()==src['sites'][site]['frames'].keys()
    for y,r in frames.items():
        assert y!=str(r['next_year']) and r['mae']<min(r['next_error'],r['wrong_neighbor'])
        assert len(r['shifts'])==4 and r['interior']<min(r['shifts'])
stage=read('stage.json')
assert sum(sum(x['kinds'].values()) for x in stage['sites'].values())==198
assert sum(x['vertices'] for x in stage['sites'].values())==2146
assert max(x['max_error_px'] for x in stage['sites'].values())<1
assert [k for k,r in stage['sites'].items() if r['damage']]==['2124572']
damage,=stage['sites']['2124572']['damage']
assert damage['bounds']==[161,0,174,256] and damage['year']==1924 and 25<damage['overlap']<26

years=[1924,1951,1994,*range(1996,2027)]
for name in ('a','b'):
    folder=Path(sys.argv[1])/name if len(sys.argv)>1 else None
    if folder:assert read(folder/'stage.json')==stage
    ui,mobile,paint=[read(folder/(k+'.json') if folder else name+'-'+k+'.json') for k in ('ui','mobile','paint')]
    assert ui['app']==mobile['app']==paint['app']==read(name+'-ui.json')['app']
    assert ui['years']==paint['years']==years
    assert ui['sites'].keys()==paint['sites'].keys()==identity['sites'].keys()
    assert all(not q['accepted'] and not q['public'] and not q['errors'] for q in (ui,mobile,paint))
    assert ui['viewport']==paint['viewport']==[1440,900] and mobile['viewport']==[390,844]
    count=changes=0
    samples=Counter()
    for bn,s in identity['sites'].items():
        r=ui['sites'][bn]
        assert r['current']==s['source']['id']
        assert len(r['pixel_mae'])==len(r['clear_mae'])==14 and max(r['clear_mae'])<1
        assert r['dash_distance']<3 and r['line_gap']<5
        a,b=s['period']
        active={y for y in years if a<=y<=b}
        removed=[]
        if name=='b' and bn in revision['holds']:
            x,z=revision['holds'][bn]
            removed=[y for y in years if x<=y<=z]
            assert set(removed)<=active
            active-=set(removed)
        assert r['changes']==[[y,r['current'],''] for y in removed]
        changes+=len(removed)
        former={str(y):q['id'] for q in s['former'] if q['period'] and q['bin']==bn
                for y in years if q['period'][0]<=y<=q['period'][1]}
        assert former==r['former']
        assert active.isdisjoint(map(int,former))
        active.update(map(int,former))
        assert sorted(active)==r['active'] and sorted(set(years)-active)==r['disabled']
        count+=len(active)
        p=paint['sites'][bn]
        assert not p['different'] and '4' not in p['classes']
        assert sum(p['classes'].values())==p['grid_size']*len(years)
        samples.update(p['classes'])
    assert sum(samples.values())==972502 and samples['3']==6024
    assert changes==(revision['expected_target_years_removed'] if name=='b' else 0)
    assert mobile['failed']==dict(uid='',go=True,clear=True)
    assert mobile['alert_visible']==(name=='b') and '4538214' in mobile['retried']
    assert mobile['controls']['overflow']==0
    assert mobile['jump']['record']==identity['sites']['4542385']['source']['id']
    assert mobile['jump']['date']=='2024-06-15'
    assert mobile['former']['record']==ui['sites']['1084306']['former']['1994']
    assert mobile['former']['date']=='1994-06-15'
    print(name,ui['app'],'active',count,'removed',changes,'samples',samples)
