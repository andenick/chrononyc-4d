"""R1 orthophoto contract. No network or raster artifacts required for tests."""
import io
import json
import runpy
from pathlib import Path

import numpy as np
import pytest
from PIL import Image
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research/r1/aerial"
api = runpy.run_path(str(ROOT / "scripts/r1_aerial.py"))


@pytest.mark.parametrize("slug", ["union_square", "astoria_33_31"])
def test_r1_exact_center_and_axis_order(slug):
    area = json.loads((ROOT / "research/expansion" / (slug + ".json")).read_text())
    x, y = Transformer.from_crs(4326, 3857, always_xy=True).transform(*area["center"])
    grid = api["grid"](area)
    w, s, e, n = area["box"]
    # The reference anchor is the local origin, not necessarily the raster midpoint.
    u, v = -w * 1024 / (e - w) - 0.5, n * 1024 / (n - s) - 0.5
    res = 2 * np.pi * 6378137 / (256 * 2**18)
    px, py = grid["x"], grid["y"]
    assert px[0,-1] > px[0,0] and py[-1,0] > py[0,0]
    assert abs((px[round(v),round(u)]+.5-2**25)*res - x) < .6
    assert abs((2**25-py[round(v),round(u)]-.5)*res - y) < .6
    assert len(grid["tiles"]) >= 16


def test_incomplete_or_invalid_coverage_is_fatal():
    with pytest.raises(ValueError):
        api["stitch"]({"tiles":[(1,1), (1,2)]}, {(1,1):b"bad"})
    for image in [Image.new("RGB", (256,256)), Image.new("RGBA",(256,256)), Image.new("RGB",(128,128))]:
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        with pytest.raises(ValueError):
            api["decode"](buf.getvalue())


def test_coverage_receipts_link_to_pinned_sources():
    probes = json.loads((ROOT / "research/expansion/aerial.json").read_text())
    assert len(probes) == 8
    for probe in probes:
        doc = json.loads((DATA / probe["slug"] / f"{probe['year']}.json").read_text())
        assert doc["year"] == probe["year"] and doc["slug"] == probe["slug"]
        assert doc["public"] is False and doc["registration_accepted"] is False
        assert doc["epsg"] == 32618 and doc["size"] == [1024,1024]
        assert doc["invalid_pixels"] == 0
        source = {tile["url"]:tile["sha256"] for tile in doc["tiles"]}
        assert source[probe["url"]] == probe["sha256"]
        assert len(doc["tiles"]) == len(source) == doc["expected_tiles"] > 1


def test_measured_offsets_and_scan_gaps():
    review = runpy.run_path(str(ROOT / "scripts/r1_aerial_review.py"))
    assert review["stats"]([[3,4],[0,0]])["p95_m"] == 5
    assert review["stats"]([[3,4],[0,0]])["rmse_m"] == pytest.approx(np.sqrt(12.5),abs=.001)
    assert review["residual"]((10,10),(25,0),(.5,.6)) == [7.5,6]
    mask = review["exclusions"]("union_square",1924)
    for col,row in [(0,425),(1023,418),(200,96),(1023,79)]:
        assert mask[row,col]
    assert not mask[300,200]
    assert not review["exclusions"]("union_square",1951).any()
    assert not review["exclusions"]("astoria_33_31",1924).any()


def test_visual_review_receipts_and_negative_displacement():
    for slug in ("union_square","astoria_33_31"):
        for year in (1924,1951,1996,2024):
            r=json.loads((DATA/slug/f"review-{year}.json").read_text())
            info=json.loads((DATA/slug/f"{year}.json").read_text())
            assert r["source_png_sha256"]==info["png_sha256"]
            assert r["accepted"] is False and r["fit_count"]==0
            assert len(r["points"])==8
            assert len({p["location"] for p in r["points"]})==8
            assert r["east_displacement_negative"]["rmse_m"]>4
            assert r["east_displacement_negative"]["p95_m"]>7
            assert r["native"]["count"]==8
            assert (r["excluded_pixels"]>0)==(slug=="union_square" and year==1924)


def test_curb_translation_and_excluded_check_windows():
    import cv2
    align=runpy.run_path(str(ROOT/"scripts/r1_aerial_align.py"))
    road=np.zeros((1024,1024),np.uint8)
    cv2.rectangle(road,(250+25,170-13),(540+25,550-13),255,-1)
    pts=np.array([[250,170],[540,170],[540,550],[250,550],[250,170]])
    check=np.array([[250,170]])
    ref=align["support"]([pts],check)
    assert np.all(np.linalg.norm(ref[:,:2]-check,axis=1)>160)
    assert np.allclose(align["fit"](road,ref,np.zeros_like(road,bool)),(25,-13),atol=1)
    assert align["status"](7,4,3,2)=="insufficient"
    assert align["status"](8,3,3.5,5)=="regression"
    assert align["status"](8,8,4.1,6)=="outside_tolerance"
    assert align["status"](8,8,3.9,7.1)=="outside_tolerance"


def test_curb_ledger_includes_failures_and_never_accepts_candidates():
    align = runpy.run_path(str(ROOT / "scripts/r1_aerial_align.py"))
    observed = align["pinned"]("curb_observations.json",align["CHECK_SHA"])
    trials = set()
    for slug, spec in align["PLAN"]["areas"].items():
        assert len(spec["checks"]) == 4
        for k,year in enumerate(align["PLAN"]["epochs"]):
            r = json.loads((DATA/slug/f"align-{year}.json").read_text())
            info = json.loads((DATA/slug/f"{year}.json").read_text())
            assert r["accepted"] is False
            assert r["source_png_sha256"] == info["png_sha256"]
            assert r["split_sha256"] == align["SPLIT_SHA"]
            assert r["observations_sha256"] == align["CHECK_SHA"]
            assert [p["observation"] for p in r["points"]] == [row[k] for row in observed["areas"][slug]]
            visible = [p for p in r["points"] if p["observation"] is not None]
            if visible:
                assert r["after"]["count"] == r["before"]["count"] == len(visible)
                for p in visible:
                    x,y = np.subtract(p["observation"],r["sampling_offset_uv"])
                    v = align["review"]["residual"](p["uv"],(x,y),info["pixel_size_m"])
                    assert p["after_m"] == pytest.approx(v,abs=0.0001)
            else:
                assert r["after"] is None and r["before"] is None
            if r["status"] == "candidate_only":
                assert len(visible) == 8 and r["candidate"]["coverage"] == "complete"
                assert r["after"]["rmse_m"] < r["before"]["rmse_m"]
                assert r["after"]["rmse_m"] <= 4 and r["after"]["p95_m"] <= 7
                trials.add((slug,year))
            else:
                assert "candidate" not in r
    assert trials == {("union_square",1996),("astoria_33_31",1996),("astoria_33_31",2024)}
