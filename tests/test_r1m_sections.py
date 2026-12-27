"""Offline integrity checks for the private site sections."""
import json
from collections import Counter
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SURVEY = ROOT / "research/r1/thirteenth/survey"


def read(name):
    return json.loads((SURVEY / (name + ".json")).read_bytes())


def test_flight_pairs_and_packet_coverage():
    packets = read("packets")
    assert len(packets) == 228
    assert sum(v["bytes"] for v in packets.values()) == 59536207
    assert Counter(k[:5] for k in packets if k.startswith("L")) == {"L9306": 145, "L4920": 68}
    data = read("readings")
    targets = data["targets"]
    assert set(targets) == {k for a in read("design")["areas"].values() for k in a["targets"]}
    assert len(targets) == 16 and not data["accepted"] and not data["public"]
    assert all(set(v) == {"4920", "9306"} for v in targets.values())
    pairs = [row for v in targets.values() for row in v.values()]
    assert all(row["nGround"] > 0 and 0 < row["nInside"] <= row["nFirst"] for row in pairs)
    assert [sum(r[k] for r in pairs) for k in ("nFirst","nInside","nDisplay")] == [133323,96995,104215]


@pytest.mark.parametrize("key", ["2010282", "2010285"])
def test_two_pitch_controls_and_closed_surface(key, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    from r1m_roof import build
    trial = read("pitch-out")[key]
    assert 0 < trial["params"]["gable"]["slope"] < .6
    for inset, threshold in [("0.5", .1), ("1.5", .2)]:
        earlier = trial["tests"]["4920_" + inset]
        e = earlier["mae"]
        assert earlier["n"] >= 50
        assert e["gable"] < min(e["flat"], e["transverse"]) * (1-threshold)
        assert e["gable"] < e["inventory"]
    # Synthetic rectangle in the measured frame. The generator checks
    # opposite directed edges, Euler characteristic and volume.
    x, y = trial["center"]
    u, v = trial["axis"]
    a = trial["width"]/2
    ring = [[x+i*u-j*v, y+i*v+j*u] for i,j in ((a,7),(-a,7),(-a,-7),(a,-7))]
    row = dict(bin=key, parts=[[ring]])
    assert build(row, trial)["volume"] > 0
    with pytest.raises(ValueError, match="Unapproved target"):
        build(dict(row, bin="2010286"), trial)
    with pytest.raises(ValueError, match="Unapproved target"):
        build(row, dict(trial, eligible=False))


def test_visual_census():
    cap, checks = read("captures"), read("visual")
    assert not cap["errors"] and not cap["public"] and not cap["accepted"]
    assert checks["app"] == cap["app"] != checks["previous"] == read("pitch")["baseline"]
    ids = [r["id"] for r in cap["records"]]
    assert len(set(ids)) == len(ids) == 163
    assert len(checks["pages"]) == 23
    assert sorted(ids) == sorted(i for page in checks["pages"].values() for i in page)
    expected = set()
    for r in cap["records"]:
        assert set(r["panels"]) == {"photo", "plan", "profile"}
        for file in [*r["panels"].values(), r["id"]+".jpg"]:
            expected.add(r["area"] + "/" + file)
    assert len(expected) == 365 and expected == set(cap["files"])
    cases = {r["case"] for r in cap["records"]}
    assert len(cases) == 20
    assert len(checks["sources"]) == 105
    assert {f"{k}-{y}" for k in cases for y in [1924,1951,1996,2024]} <= checks["sources"].keys() <= set(ids)
    assert all(r["mae"] < 3 and r["wrong"] - r["mae"] > 19 for r in checks["sources"].values())


def test_private_budget_and_controls():
    pack = read("compact")
    assert not pack["public"] and not pack["historical_approval"]
    assert len(pack["files"]) == 54 and pack["total_bytes"] < 45 * 2**20
    assert set(read("challenges")) == {
        "missing to vacancy", "edge erases block", "four metres east", "collapse on BBL",
        "copy tower to neighbor", "swap both street names", "assign door by lot"
    }
    subprocess.run([sys.executable, str(SURVEY.parent/"brooklyn/check.py")], cwd=ROOT, check=True)
