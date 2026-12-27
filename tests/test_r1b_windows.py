"""Reject wrong reference planes and unsupported transfers to historical dates."""
import importlib
from pathlib import Path

import pytest


@pytest.fixture
def windows(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'scripts'))
    return importlib.import_module('r1b_windows')


def test_comparison_inventory_and_disputes(windows):
    scenes = windows.scenes()
    assert [len(s['records']) for s in scenes] == [183,95,313,799,1]
    assert [sum(r['prior'] != 'inside' for r in s['records']) for s in scenes] == [19,19,64,89,1]
    assert sum(len(s['records']) for s in scenes)==1391
    separate, = scenes[-1]['records']
    assert separate['bin']=='3029669' and separate['kind']=='context'
    assert separate['prior']=='outside' and separate['source']=='BUILDING · PLUTO · AddressPoint'
    assert not {'mesh','height','start','stop','built','end'}.intersection(separate)
    for s in scenes:
        assert s['public'] is False and s['registration_accepted'] is False
        assert s['min_margin_m'] > 0


def test_all_grids_stay_on_their_source(windows):
    for scene in windows.scenes():
        g=windows.layout(scene)
        assert min(g['x'].shape)>100
        assert 0 < g['support_px'] and len(g['tiles'])==windows.PLAN[scene['slug']]['tiles']
        scene['extent'][1]-=500
        with pytest.raises(ValueError):
            windows.layout(scene)


def test_no_missing_or_substituted_receipts(windows):
    for receipt in [{},{'public':True},dict(public=False,registration_accepted=False,source_zoom=18,source_epsg=3857,tiles=[],areas={})]:
        with pytest.raises(ValueError):
            windows.check(receipt)


def test_scan_coverage_keeps_affected_records(windows):
    for scene,n in zip(windows.scenes(),(6,1,54,0,0)):
        masks=windows.scan_exclusions(scene)
        if n==0:
            assert not masks
            continue
        if scene['slug']=='union_square':
            import csv
            matched=windows.ROOT/'research/r1/second/edge_mn_qn/source_1951.csv'
            with matched.open() as file:
                assert set(masks['1951']['affected'])=={r['id'] for r in csv.DictReader(file)}
        else:
            assert set(masks)=={'1924'}
        info=masks['1924']
        assert len(info['affected'])==n and info['area_m2']>0
        assert set(info['affected']).issubset(r['id'] for r in scene['records'])
        for ring in info['rings']:
            assert windows.box(*scene['box']).covers(windows.Polygon(ring))


def test_annual_inspection_deliverables_remain_private(windows):
    import r1b_inspection as review
    import r1b_epochs as timeline
    results=review.priority()
    assert len(results)==32
    assert all(r['historical_approval'] is False and r['export_allowed_public_tiles']=='false' for r in results)
    source=windows.read(review.SECOND/'epochs/epochs.json')
    assert source['public'] is False and source['registered'] is False
    assert source['terms']==timeline.TERMS and set(source['sites'])==set(timeline.SITES)
    for scene in windows.scenes()[:4]:
        site=source['sites'][scene['slug']]
        row,=[r for r in scene['records'] if r.get('bin')==site['bin']]
        assert site['bin']==timeline.SITES[scene['slug']]
        x,y,tiles,shape=timeline.grid(scene,row)
        assert site['origin']==[x,y] and site['shapes']==shape
        assert set(site['layers'])==set(map(str,timeline.LAYERS))
        for year,layer in site['layers'].items():
            assert [(t['x'],t['y']) for t in layer['tiles']]==tiles
            for t in layer['tiles']:
                assert t['url']==f"{timeline.HOST}{timeline.LAYERS[int(year)]}/MapServer/tile/18/{t['y']}/{t['x']}"
                assert len(t['sha256'])==64
    permit=windows.read(review.SECOND/'epochs/bristow.json')
    job,=permit['dm_job']
    issued,=permit['dm_permit']
    assert job['job__']==issued['job__']=='201202867'
    assert job['bin__']==issued['bin__']=='2117970'
    assert issued['issuance_date']=='03/05/2020' and issued['permit_status']=='ISSUED'
    assert 'bldg_bx_b2965_2117970' in (windows.ROOT/'viewer/src/scene/EvidenceHolds.ts').read_text()


def test_capture_schedule_tracks_every_epoch_not_only_the_first(windows,tmp_path):
    import r1b_inspection as review
    import json
    for scene in windows.scenes():
        scene['masks']=windows.scan_exclusions(scene)
        path=tmp_path/'review'/scene['slug']
        path.mkdir(parents=True)
        (path/'scene.json').write_text(json.dumps(scene))
    tasks=review.expected(tmp_path)
    assert len({(slug,key) for slug,key,year in tasks})==252
    assert sum(y==1951 and damage for (_,_,y),(_,damage) in tasks.items())==21
    assert sum(y==1924 and damage for (_,_,y),(_,damage) in tasks.items())==61
    scene['public']=True
    (path/'scene.json').write_text(json.dumps(scene))
    with pytest.raises(ValueError):
        review.expected(tmp_path)
