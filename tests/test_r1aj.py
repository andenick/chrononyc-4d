"""R1AJ. Keep display identity, interpretation and geometry approval separate."""
import csv
import json
import sys
from pathlib import Path
from hashlib import sha256
from collections import Counter
import pytest

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/r1/thirtysixth'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ah_catalog import build,register,classify,SCOPES
    from qa_r1ai_coverage import expected,SITES
    from r1ai_surface import check_draw
finally:
    sys.path.pop(0)


def test_frozen_pilot_aerials():
    viewer=ROOT/'viewer'
    public=viewer/'public'
    pins=json.loads((viewer/'src/scene/aerialPins.json').read_bytes())
    assert len(pins)==len(set(pins.values()))==20
    files=set()
    for area in ('charlotte_st','eastern_pkwy'):
        manifest=json.loads((public/'maps'/area/'maps_manifest.json').read_bytes())
        assert manifest['pilot_slug']==area
        for layer in manifest['layers']:
            year=layer['year']
            assert year in (1924,1951,1996,2024)
            assert layer['color_epistemic_tier']==(3 if year<1996 else 1)
            files.add(f'./orthos/{area}_{year}.png')
            for role in ('bw','color'):
                fmt='native' if year>=1996 else role
                url=layer[role+'_url']
                assert url==f'./maps/{area}/ortho_{year}_{fmt}.ktx2'
                files.add(url)
    assert pins=={f:sha256((public/f).read_bytes()).hexdigest() for f in files}


def test_scopes_all_and_only_open_notes(tmp_path):
    build(tmp_path,scope=True)
    groups=register(tmp_path,'R1AJ')
    classify(groups,DATA)
    notes=[n for group in groups.values() for row in group for n in row['notes']]
    assert len(notes)==539 and all(n['reason'].strip() for n in notes)
    counts=Counter(n['scope'] for n in notes)
    assert counts==dict(site=340,district=74,rejected=34,proposal=51,unresolved=40)
    for kind in SCOPES:
        for axis in ('period','question'):
            result=expected(groups,axis,kind)
            assert sum(len(n) for _,_,_,rs in result for _,n in rs or [])==counts[kind]
    assert set(groups)==set(SITES)


@pytest.mark.parametrize('fault',['missing','extra','duplicate','wrong area','no reason','bad label'])
def test_invalid_scope_join(tmp_path,fault):
    good='MN/E01/T01,observation,site,Direct address'
    rows={'missing':[],'extra':[good,good.replace('01,','02,')],'duplicate':[good,good],
          'wrong area':[good.replace('MN','QN')],'no reason':[good.rsplit(',',1)[0]+', '],
          'bad label':[good.replace('site','approved')]}[fault]
    for area in ('manhattan','queens','pilots'):
        (tmp_path/area).mkdir()
        (tmp_path/area/'scope.csv').write_text('id,observation,scope,reason\n'+
                                            ('\n'.join(rows) if area=='manhattan' else ''))
    with pytest.raises(ValueError):
        classify({'union_square':[dict(id='MN/E01/T01',notes=[dict(observation='observation')])]},tmp_path)


def test_eagle_correction():
    card=json.loads((DATA/'eagle.json').read_bytes())
    traces=list(csv.DictReader((DATA/'pilots/trace.csv').open()))
    row,=[r for r in traces if r['sha256']==card['sha256']]
    assert row['id']=='BK/E05/T05'
    assert all('three apparent shafts' in t for t in (card['text'],row['observation']))


def test_summer_rejects_winter_values():
    d=dict(covers=dict(terrain={'0':3},model={'0':15}),tagDraws=15,skipped=15,
           ground=dict(uInspectAerial=False,uColorizeMix=1,uR1Mask=0))
    check_draw('terrain',d,normal=0)
    with pytest.raises(ValueError):
        check_draw('terrain',d)
    d['covers']['terrain']={'.425':3}
    with pytest.raises(ValueError):
        check_draw('terrain',d,normal=0)
