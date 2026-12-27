"""Offline contract tests. A source response or an empty page alone never passes."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research/expansion"
SLUGS = ["union_square", "astoria_33_31"]


def read(name):
    return json.loads((DATA / name).read_text())


def test_survey():
    areas = read("areas.json")
    assert [a["slug"] for a in areas] == SLUGS
    assert areas[0]["anchor"] == "M089"
    assert set(areas[1]["segments"]) == {9130, 9131, 24511, 190748}
    for area in areas:
        x, y = area["center"]
        w, s, e, n = area["bounds"]
        assert w < x < e and s < y < n
        assert 0 < (e - w) * (n - s) < 0.00004
        assert area["public"] is False
        counts = read("coverage.json")["counts"]
        for source in ("5zhs-2jue", "inkn-q76z", "ipkp-snf6", "64uk-42ks"):
            assert counts[source][area["slug"]] > 0


def test_catalog():
    catalog = read("sources.json")
    assert len({s["id"] for s in catalog}) == len(catalog) >= 55
    for row in catalog:
        assert row["url"].startswith("https://")
        assert row["tier"] in {"green", "review", "amber", "red"}
        assert row["status"] in {"measured", "metadata", "collection", "lead", "item"}
        assert all(row[k] for k in ("name","provider","use","caveat","period"))
    assert all(x in {s["id"] for s in catalog} for x in read("coverage.json")["counts"])


def test_asset_data():
    for slug in SLUGS:
        doc = read(slug+".json")
        records = doc["features"]
        assert len({f["id"] for f in records}) == len(records)
        assert {"street","building","historic"} <= {f["kind"] for f in records}
        assert ("monument" if slug == SLUGS[0] else "openstreet") in {f["kind"] for f in records}
        for f in records:
            assert f["geom"] and f["source"]
            assert f.get("height",1) > 0
            assert not f.get("allow_shader_windows",False)
            assert not set(f) & {"owner","phone","email","applicant","texture","image"}
            if "bbl" in f:
                assert len(f["bbl"]) == 10 and f["bbl"].startswith("1" if slug==SLUGS[0] else "4")


def test_storage_contract():
    sql = (ROOT/"sql/004_expansion_review.sql").read_text().lower()
    assert "create table" in sql and "references" in sql and "check" in sql
    assert "alter table chrononyc_building_hyperdetail_state" not in sql


def test_offline_atlas():
    from chrononyc.expansion import build_atlas
    html = build_atlas()
    assert "__ATLAS_JSON__" not in html
    assert len(html.encode()) < 5_000_000
    assert "astoria_33_31" in html and "union_square" in html
    assert "<script src=" not in html and "<iframe" not in html


def test_release_denied():
    from chrononyc.expansion import validate
    good = read("union_square.json")
    bad = dict(good, public=True)
    with pytest.raises(ValueError):
        validate(bad)
    good["features"][0]["source"] = "unreviewed"
    with pytest.raises(ValueError):
        validate(good)


def test_snapshot_identity_and_anchors():
    from collections import Counter
    from shapely.geometry import LineString, Point
    core = Point(0, 0)
    for area in read("areas.json"):
        doc = read(area["slug"]+".json")
        records = doc["features"]
        counts = Counter(f["kind"] for f in records)
        survey = read("coverage.json")["counts"]
        for kind, key in (("building","5zhs-2jue"),("historic","ipkp-snf6"),("monument","6rrm-vxj9")):
            assert counts[kind] == survey[key][area["slug"]]
        for f in records:
            assert f["source"] in doc["snapshots"]
            if "bin" in f:
                assert len(f["bin"]) == 7 and int(f["bin"][1:]) > 0
            if f["kind"]=="historic":
                assert "address" not in f and "style" not in f
        if "segments" in area:
            at_corner = [r for r in records if r["kind"]=="street" and LineString(r["geom"]).distance(core)<.01]
            assert {r["name"] for r in at_corner} == {"33 ST","31 AVE"}
            assert {int(f["id"].split("-")[-2]) for f in at_corner} == set(area["segments"])
        else:
            assert all("M089" in r["id"] for r in records if r["kind"]=="park")
            assert counts["park"] == 2


def test_aerial_checks():
    samples = read("aerial.json")
    assert {(r["slug"], r["year"]) for r in samples} == {
        (slug,year) for slug in SLUGS for year in (1924,1951,1996,2024)}
    for r in samples:
        assert r["range"][1] > r["range"][0]
        assert r["size"] == [256,256] and len(r["sha256"])==64
