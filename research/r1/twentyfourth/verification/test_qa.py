"""Negative controls and baseline regression checks. Run here with pytest."""
import pytest
from audit import unique, same_keys, dated, day_after, HERE, read


def test_lost_repeated_or_orphan_key():
    src=[dict(id='1',bin='1000001',bbl='1000000001'),dict(id='2',bin='1000001',bbl='1000000001')]
    u=unique(src)
    for field in ('bin','bbl'):
        with pytest.raises(ValueError):
            unique(src,field)
    with pytest.raises(ValueError):
        unique(src+src[:1])
    with pytest.raises(ValueError):
        same_keys(u,unique(src[1:]))
    with pytest.raises(ValueError):
        same_keys(u,unique(src+[dict(id='3')]))


def test_closed_end():
    row=dict(id='x',kind='pilot',start='1977-01-01',stop='1980-08-31')
    assert day_after(row['stop'])=='1980-09-01'
    assert day_after('1900-02-28')=='1900-03-01'
    assert day_after('2000-02-28')=='2000-02-29'
    assert dated(row,'1980-08-31')
    assert not dated(row,'1980-09-01')
    assert not dated(dict(row,stop='1980-08-30'),'1980-08-31')


def test_controls():
    arch=dict(kind='pilot',id='a',bin='3347227',start='1892-01-01',stop='2026-12-31')
    assert not dated(arch,'1892-10-20') and dated(arch,'1892-10-21')
    assert not dated(arch,'1898-12-30') and dated(arch,'1898-12-31')
    assert not dated(dict(id='x',kind='building',built=1924),'1924-12-31')
    assert not dated(dict(id='x',kind='historic',built=1930,end=1996),'1996-01-01')
    assert not dated(dict(id='x',kind='historic',built=1930),'1996-01-01')
    assert not dated(dict(id='x',kind='monument'),'2026-12-25')
    assert dated(dict(id='x',kind='monument'),'2026-12-26')
    assert not dated(dict(id='x',kind='building',built=1930),'2002-01-01',{'x':(2002,2003)})


def test_receipt():
    r=read(HERE/'results.json')
    assert r['totals']==dict(primary=1390,annex=1,modern=306,metadata=392,rights=12)
    assert r['challenge']['date_rows']==1391
    assert r['challenge']['differences']==0
    assert len(r['pilot_divergence'])==2
    assert len(r['aliases'])==1


def test_correction_boundaries():
    import csv
    old,new=[read(HERE/(f+'.json')) for f in ('results','revised')]
    assert new['tallies']==4592 and new['injected_missing']>0
    assert old['challenge']==new['challenge'] and old['holds']==new['holds']
    assert all(v['issued'] and not v['eligible'] for v in old['direct_selection'].values())
    assert all(not v['issued'] and not v['eligible'] for v in new['direct_selection'].values())
    assert not any(v['live_only'] for v in new['pilot_divergence'].values())
    before,after=[unique(csv.DictReader((HERE/(k+'.csv')).read_text().splitlines()),'uid') for k in ('results','revised')]
    same_keys(before,after)
    assert len(after)==2101
    assert [sum(before[u][k]!=after[u][k] for u in before) for k in ('review','street','pilot')]==[20,19,8]
    assert after['bldg_bk_gap_arch_1892']['pilot'].startswith('1902-01-01')
    assert after['bldg_bx_b2966_2010282']['pilot'].startswith('1986-01-01')
    assert after['bldg_bk_central_library_1941']['pilot'].startswith('1941-02-01')
    for group,ids in new['restrictions'].items():
        for uid in ids:
            row=after[uid]
            if group=='garages':assert not row['pilot']
            expected='' if row['bin']=='2127567' or row['kind']=='historic' else '2026-12-26..2026-12-26'
            assert row['review']==expected


def test_key_collisions():
    r=read(HERE/'revised.json')
    assert r['repeated']['comparison_bin']['groups']==26
    assert r['repeated']['comparison_bbl']['groups']==152
    assert {p['bin'] for p in r['coactive_bin']}=={'4008474','4008478','4519067'}
    assert all(p['intersection_m2']==0 and p['distance_m']>1 for p in r['coactive_bin'])
    assert len(r['source_conflicts'])==3
    assert sum(v['n'] for v in r['never_default'])==44


def test_saved_browser_receipt():
    obs=read(HERE/'browser.json')
    assert obs['pack']==read(HERE/'revised.json')['inputs']['pack/index.html']
    assert obs['filters']==84 and obs['cleared']==4
    assert sum(obs['dispositions'].values())==1390*21
    for name,count,on in [('selections',28,19),('map',8,4)]:
        values=obs[name].values()
        assert len(values)==count and sum(row['eligible'] for row in values)==on
        assert all(row['support']==int(row['eligible']) for row in values)
        assert all(row['east20px']<=.50 for row in values)
