"""Street census display and private crosswalk safeguards."""
from collections import Counter
import csv
import importlib
import json
from pathlib import Path
import sys

import pytest
from pyproj import Transformer

from chrononyc.iiif_nypl_allmaps_ingestor import census_feature,fetch_nyc_parks_trees

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'research/r1/seventh/trees'
EXAMPLE=dict(tree_id='194624',status='Alive',spc_common='silver maple',spc_latin='Acer saccharinum',
             tree_dbh='4',created_at='2015-09-01T00:00:00.000',longitude='-73.8921472',latitude='40.83343874')


@pytest.fixture(scope='module')
def api():
    sys.path.insert(0,str(ROOT/'scripts'))
    try:
        yield importlib.import_module('r1g_forest')
    finally:
        sys.path.pop(0)


@pytest.mark.parametrize('common,latin,profile',[
    ('silver maple','Acer saccharinum','London Planetree'),
    ('willow oak','Quercus phellos','Pin Oak'),
    ('red maple','Acer rubrum','Red Maple')])
def test_separate_profiles(common,latin,profile):
    props=census_feature(dict(EXAMPLE,spc_common=common,spc_latin=latin))['properties']
    assert props['species_common']==props['species_raw']==common
    assert props['species_latin']==latin and props['render_profile']==profile
    assert props['planted_era'] is None and props['observed_on']=='2015-09-01'
    assert props['dbh_cm']==10.16 and props['dbh_in']==4


@pytest.mark.parametrize('status',['Dead','Stump','Unknown',None])
def test_no_live_profile(status):
    props=census_feature(dict(EXAMPLE,status=status,tree_dbh=None,created_at='2016-02-29'))['properties']
    assert props['status']==status and props['render_profile'] is None
    assert props['observed_on']=='2016-02-29' and props['dbh_in'] is None


@pytest.mark.parametrize('field,value',[('created_at','2015-02-29'),('created_at','1955-01-01'),
                                      ('longitude','nan'),('tree_id',''),('tree_dbh','-2')])
def test_invalid_source_fields(field,value):
    with pytest.raises(ValueError):
        census_feature(dict(EXAMPLE,**{field:value}))


def test_new_ingestion_and_procedural_separation(monkeypatch,tmp_path):
    class Response:
        def raise_for_status(self):
            pass
        def json(self):
            return [EXAMPLE,dict(EXAMPLE,tree_id='194625',created_at=None)]
    def fetch(url,params,**rest):
        assert url.endswith('/uvpi-gqnh.json') and 'created_at' in params['$select']
        assert params['$order']=='tree_id'
        return Response()
    monkeypatch.setattr('requests.get',fetch)
    meta=fetch_nyc_parks_trees('charlotte_st',tmp_path/'sample.json')
    fc=json.loads((tmp_path/'sample.json').read_bytes())
    assert fc['metadata']==meta
    assert fc['metadata']['api_status']=='partial_invalid_rows'
    assert fc['features'][0]['properties']['tree_id']=='194624'
    assert fc['metadata']['kept_census_rows']==1 and fc['metadata']['illustration_count']==22
    for feature in fc['features'][1:]:
        p=feature['properties']
        assert p['illustrative'] and 'model_start' in p and 'planted_era' not in p


def test_twelve_area_censuses_and_photo_evidence(api):
    raw=(FOLDER/'receipts.json').read_bytes()
    source=json.loads(raw)
    summary=json.loads((FOLDER/'summary.json').read_bytes())
    assert api.digest(raw)==summary['source']
    assert not any(source[k] for k in ('public','registered','historical_approval'))
    assert set(source['areas'])==set(api.AREAS)
    ids=set()
    for slug,a in source['areas'].items():
        for yr in api.DATA:
            table=a['surveys'][str(yr)]
            assert table['url']==api.query(slug,yr)
            assert table['control']['url']==api.query(slug,yr,True)
            assert table['count']==summary['areas'][slug][str(yr)]['count']<5000
        for y in api.PHOTOS:
            for t in a['photos'][str(y)]['tiles']:
                k=y,t['x'],t['y']
                assert k not in ids
                ids.add(k)
                assert t['url'].endswith('/tile/18/'+str(k[2])+'/'+str(k[1]))
    assert len(ids)==1160
    for year,n,unique in [(1995,2138,1043),(2005,2383,1164),(2015,2919,2917)]:
        tables=[a[str(year)] for a in summary['areas'].values()]
        assert sum(t['count'] for t in tables)==n
        assert sum(t['points'] for t in tables)==unique
    totals=Counter()
    for slug in api.PILOTS:
        p=summary['areas'][slug]['pilot']
        assert p['before']==api.digest((ROOT/'viewer/public/data'/(slug+'_trees.geojson')).read_bytes())
        totals.update(p['counts'])
    assert [totals[k] for k in ('Alive','Dead','Stump','illustrations')]==[423,5,12,74]


def test_xyz18_transform(api):
    lon,lat=map(float,(EXAMPLE['longitude'],EXAMPLE['latitude']))
    i,j=api.AREAS['charlotte_st']['xyz18_inclusive'][:2]
    x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(lon,lat)
    scale=2**26/40075016.68557849
    assert api.project(lon,lat,[i,j])==pytest.approx([x*scale+2**25-i*256,2**25-y*scale-j*256],abs=1e-6)


def test_no_conflict_by_name_only():
    notes=json.loads((FOLDER/'notes.json').read_text())
    with (FOLDER.parent/'atlas/reuse.csv').open() as f:
        rows=list(csv.DictReader(f))
    for k,ab in [('astoria_33_31','QN'),('union_square','MN')]:
        assert set(notes[k]['conflicts'])=={r['census'] for r in rows if r['area']==ab and r['flag'].startswith('different_')}
    assert sum(len(a['conflicts']) for a in notes.values())==42
    assert all(i in notes['union_square']['conflicts']['81403'] for i in ('6491691','14756877','2018'))


def test_review_receipts_cover_every_selected_row_and_counterexample():
    review=json.loads((FOLDER/'review.json').read_text())
    assert not any(review[k] for k in ('historical_approval','public','source_registered','physical_device'))
    first,replay=(review['reader'][stage] for stage in ('trees','tested'))
    assert first['photos']==replay['photos']
    assert first['html']!=replay['html']==review['entries']['Trees.html']
    assert first['counts']['overpaint']==594
    assert replay['counts']==dict(overpaint=0,conflicts=42,pilot=440)
    summary=json.loads((FOLDER/'summary.json').read_text())['areas']
    assert {(r['area'],r['year']) for r in replay['photos']}=={
        (slug,yr) for slug in summary for yr in (1996,2006,2014,2016,2024)}
    assert len(replay['photos'])==20
    assert sum(r['pixels'] for r in replay['photos'])==76_021_760
    for stage in (first,replay):
        assert {key:r['rows'] for key,r in stage['surveys'].items()}=={
            f'{area}-{yr}.csv':table[str(yr)]['count']
            for area,table in summary.items() for yr in (1995,2005,2015)}
        assert sum(r['occluded'] for r in stage['surveys'].values())==stage['counts']['overpaint']
    notes=json.loads((FOLDER/'notes.json').read_text())
    wanted={(area,k) for area,v in notes.items() for k in v['conflicts']}
    wanted.update({('charlotte_st','194624'),('eastern_pkwy','189700')})
    with (FOLDER/'panels.csv').open() as handle:
        rows=list(csv.DictReader(handle))
    assert {(row['area'],row['tree_id'],int(row['year'])) for row in rows}=={
        (area,k,y) for area,k in wanted for y in (2014,2016,2024)}
    assert len(rows)==132 and all(row['truth_accepted']=='False' for row in rows)
