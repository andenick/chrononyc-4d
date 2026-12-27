"""Provisional alignment evidence, pixel conventions and withheld comparisons."""
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "research/r1/eleventh"


def read(name):
    return json.loads((STUDY / f"{name}.json").read_bytes())


@pytest.fixture
def ground(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    import r1k_ground
    return r1k_ground


def scene(slug):
    area = read("ground/design")["areas"][slug]
    return dict(slug=slug, public=False, **area)


def test_frozen_comparisons(ground):
    assert sha256((STUDY / "ground/design.json").read_bytes()).hexdigest() == (
        "18076f6e4e6fb5b2698571e7f44459dec7a4b804931308c2eafc69856a4abdee")
    report = read("ground/report")
    points = read("pilots/points") + read("atlas/points")
    assert len(points) == len({m["id"] for m in points}) == 58
    for slug in ground.PLAN["areas"]:
        subset = [p for p in points if p["slug"] == slug]
        assert ground.analyze(scene(slug), subset) == report[slug]
        assert not report[slug]["accepted"] and not report[slug]["fitted"]
    counts = [row["all"] for area in report.values() for row in area["stats"].values()]
    assert sum(c["attempted"] for c in counts) == 174
    assert sum(c["missing"] for c in counts) == 47
    assert sum(c["observed"] for c in counts) == 127


def test_mask_radius_and_signed_axes(ground):
    area = scene("union_square")
    mark = read("atlas/points")[0]
    mark["pixels"] = {"2024": [600,600], "1924": [604,598], "1951": None, "1996": [604,598]}
    x0, y0, x1, y1 = area["box"]
    w, h = area["images"]["1924"]["size"]
    dx, dy = (x1-x0)/w, (y1-y0)/h
    x, y = x0+604*dx, y1-598*dy
    # A reading can lie outside a gap but within its uncertainty radius.
    area["masks"] = {"1924": {"rings": [[[x+1,y-1],[x+2,y-1],[x+2,y+1],[x+1,y+1]]]}}
    readings = ground.analyze(area, [mark])["marks"][0]["observations"]
    assert readings["1924"] == dict(state="masked", delta=None)
    assert readings["1951"] == dict(state="missing", delta=None)
    assert readings["1996"]["delta"] == pytest.approx([4*dx, 2*dy], abs=1e-6)


def test_missing_is_not_zero(ground):
    obs = [dict(state="observed",delta=[x,0]) for x in range(1,21)]
    absent = [dict(state="missing",delta=None)]*100
    assert "rmse" not in ground.summary(absent)
    row = ground.summary(obs + absent)
    assert row["p95"] == 19 and row["median"] == 10.5
    assert row["maximum"] == 20 and row["mean_east"] == 10.5


def test_refuse_damaged_inputs(ground):
    area = scene("union_square")
    first = read("atlas/points")[0]
    with pytest.raises(ValueError,match="Identity"):
        ground.analyze(area, [first,first])
    first["pixels"]["2024"] = [-1,0]
    with pytest.raises(ValueError,match="Off sheet"):
        ground.analyze(area, [first])
    area["images"]["1924"]["sha256"] = "0"*64
    with pytest.raises(ValueError,match="Wrong frame"):
        ground.analyze(area, [first])


def test_crops_and_recovery():
    t = read("ground/transfer")
    checks = [v for area in t["areas"].values() for v in area.values()]
    assert len(checks) == 232 and not t["accepted"] and not t["public"]
    assert all(r["transfer"] and r["mae"] < 2 and r["common"] < min(r["shifted"]) for r in checks)
    recovery = read("ground/recovery")
    assert recovery["app"] == t["app"] == read("independent/occlusion")["index"]
    assert not recovery["errors"]
    assert len(recovery["events"]) == 7
    for event in recovery["events"]:
        if event["case"].startswith("reject"):
            assert not any(event["content"]) and event["state"] == "error"
        else:
            assert all(event["content"][:2]) and event["state"] == "ready"


@pytest.mark.parametrize("script", ["pilots/negative.py", "independent/check.py"])
def test_independent_checks(script):
    subprocess.run([sys.executable,"-B",STUDY/script], cwd=ROOT,check=True)
