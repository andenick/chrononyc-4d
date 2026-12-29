"""Synthetic projection and guard tests, plus the pinned seven-layer inventory."""
from pathlib import Path
import sys
import json

from shapely.geometry import box,mapping,Polygon
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
try:
    import city_frames as frames
    import city_1924 as challenge
    import city_model as models
    from city_review_index import eligible,interim,reviews
finally:
    sys.path.pop(0)


def test_grid_edges_and_axes():
    a=frames.frame("sample","name","borough",(-73.99,40.73),18,896,"pilot")
    w,s,e,n=a["bounds"]
    g=models.projected(mapping(box(w,s,e,n)),a)
    assert 0<=g.bounds[0]<0.01 and 0<=g.bounds[1]<0.01
    assert 9999.99<g.bounds[2]<=10000 and 9999.99<g.bounds[3]<=10000
    lower=models.projected(mapping(box((w+e)/2,s,e,(s+n)/2)),a)
    assert lower.bounds[:2]==pytest.approx((5000,5000),abs=1)
    assert 16<=len(list(frames.addresses(a)))<=25


def test_hole_preserved_and_degenerate_removed():
    p=Polygon([(0,0),(100,0),(100,100),(0,100)],holes=[
        [(40,40),(60,40),(60,60),(40,60)]])
    outer,hole=models.rings(p)[0]
    assert Polygon(outer,[hole]).area==9600
    assert not models.rings(box(0,0,.3,.3))


def test_wrong_year_unknown_height_and_reused_registry_id():
    a=frames.frame("sample","name","borough",(-73.99,40.73),18,896,"pilot")
    entry=dict(doitt_id="0",the_geom=mapping(box(*a["bounds"])),construction_year="0",
               demolition_year="2001",height_roof="0")
    rows,skip=models.roof_data([entry,dict(entry,height_roof='100')],a,True)
    assert skip==[] and len(rows)==2
    assert rows[0][2] is None and rows[0][5:] == [None,2001,True,1]
    assert rows[1][2]==30.48 and rows[1][8]==2
    with pytest.raises(ValueError):
        frames.check(json.dumps([entry]*5000).encode(),False)


def test_approved_bundle_inventory():
    register=frames.read(frames.REG/'frame-sources.json')
    assert register['public_export'] is False and register['historical_approval'] is False
    assert not register['preview_only']
    assert set(map(int,register['services']))=={1924,1951,1996,2001,2006,2008,2024}
    assert len(register['windows'])==270 and len(register['aerial'])==2919
    assert sum('sha256' in r for r in register['aerial'].values())==2887
    for a in register['windows']:
        assert set(a['frames'])==set(register['services'])
        assert len(a['omitted'])+a['visible']==a['rows']
        assert len(a['retired_omitted'])+a['retired_visible']==a['retired_rows']
    audit=frames.read(frames.REG/'frame-qa.json')
    assert audit['manifest_sha256']==frames.digest((frames.REG/'frame-sources.json').read_bytes())


def test_held_image_never_opened(tmp_path,monkeypatch):
    base=frames.read(frames.REG/'islands.json')
    hold=next(i for i in base if i['id']=='isl-c26')
    monkeypatch.setattr(models,'read',lambda _: [hold])
    assert 'src' not in models.controls(tmp_path)[0]
    for change in (dict(preview_ok=True),dict(export_allowed_public_tiles=None),
                   dict(public_export=True),dict(src='injected')):
        monkeypatch.setattr(models,'read',lambda _: [dict(hold,**change)])
        with pytest.raises(ValueError):
            models.controls(tmp_path)


@pytest.mark.parametrize('birth,end,old,year,answer',[
    (1924,None,False,1924,False),(1923,None,False,1924,True),
    (None,None,False,1996,False),(1923,1910,True,1951,False),
    (1950,1951,True,1951,False),(1951,1951,True,1951,False),
    (1950,1952,True,1951,True),(2000,2002,True,2001,False),
    (2000,2003,True,2001,True),(2001,2008,True,2001,False),
    (1990,None,True,1996,False)
])
def test_strict_candidate_interval(birth,end,old,year,answer):
    assert eligible([None]*5+[birth,end,old],year)==answer


def test_full_study_render_coverage():
    baseline=frames.read(frames.REG/'model-before-review.json')
    final=frames.read(frames.REG/'model-interactions.json')
    sweep=frames.read(frames.REG/'model-sweep.json')
    picks=frames.read(frames.REG/'model-touch.json')
    assert baseline['passed'] and final['passed'] and sweep['passed']
    assert final['html']==sweep['html']==picks['html']
    assert not final['errors'] and not sweep['errors'] and not picks['errors']
    assert len(picks['selected'])==8
    assert (sweep['places'],sweep['dates'],sweep['maxDraws'])==(270,1890,2)
    cases=reviews()
    cases_checked=final['tests'][1]['pairs']
    assert len(cases_checked)==56
    for r in cases_checked:
        assert cases[r['area']][str(r['year'])]
        for mode in ['aerial','dated','3d']:
            filename=f"{r['area']}-{r['year']}-{mode}.png"
            assert baseline['screens'][filename]==final['screens'][filename]
        if r['area']=='eastern_pkwy':
            assert r['volumes']==r['count']-1


def test_interim_scope():
    extra=interim()
    assert len(extra)==len(set(extra.values()))==262
    assert 'white' in extra['MN1191'].lower() or 'blank' in extra['MN1191'].lower()


def test_repeat_distance_and_amplitude():
    import numpy as np
    rng = np.random.default_rng(15)
    cells = np.tile(rng.integers(10, 210, 40), 8)
    strip = np.tile(cells, (80, 1)) + rng.normal(0, 3, (80, 320))
    result = challenge.autocorrelation(strip, 300, 480)
    assert result["lag_ft"] == 40
    assert result["r"] > .99


def test_disputed_1924_sites_remain_open():
    issues = frames.read(frames.REG / "1924-checks.json")
    assert issues["historical_approval"] is issues["public_export"] is False
    pairs = issues["astoria"]
    assert len(pairs) == 8 and all(len(pair) == 2 for pair in pairs.values())
    assert {b["row"] for b in pairs["4006230056"]} == {60, 71}
    assert {b["row"] for b in pairs["4006230057"]} == {132, 109}
    offsets = issues["charlotte"]["intersections_by_offset_ft"]
    assert set(offsets) == {"-20", "0", "20"}
    assert all(rows and all(x["layer"] == "roofs" and x["year"] in {"1985", "1986"}
                            for x in rows) for rows in offsets.values())


def test_field_guide_does_not_promote_blank():
    from hashlib import sha256
    guide = frames.read(frames.REG / "field-guide-qa.json")
    assert guide["manifest_sha256"] == sha256((frames.REG/"frame-sources.json").read_bytes()).hexdigest()
    assert guide["pages"] == 262 and guide["source_links"] == 1048
    assert guide["images"] == 1047 and guide["blank_panels"] == ["MN1191/2001"]
    assert guide["max_rgb_mae"] <= guide["rgb_mae_limit"]
    assert guide["public_export"] is guide["historical_approval"] is False
