"""Checks for the private four-site comparison and its recorded limitations."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/r1/tenth/link"


def read(name):
    return json.loads((EVIDENCE / (name + ".json")).read_bytes())


def test_link_design_and_scope():
    assert hashlib.sha256((EVIDENCE / "design.json").read_bytes()).hexdigest() == (
        "e14b78e169453ae549ba02da7dc3ecf4d56b7b9f0cb12a03358fe6145f2fc96a")
    design = read("design")
    assert not design["accepted"] and not design["public"]
    assert sum(len(s["dates"]) for s in design["sites"].values()) == 27
    assert sum(len(s["ids"]) for s in design["sites"].values()) == 8
    for slug in design["sites"]:
        for year in design["photo"]:
            suffix = "png" if year == 1947 else "webp"
            assert len(design["source"][f"review/{slug}/{year}.{suffix}"]) == 64


def test_transfer_and_rerender():
    data, delta = read("transfer"), read("delta")
    assert not data["accepted"] and not data["public"]
    assert data["areas"].keys() == delta.keys() == read("design")["sites"].keys()
    assert sum(v["screens"] for v in data["areas"].values()) == 124
    assert sum(v["maps"] for v in data["areas"].values()) == 102
    for slug, stats in data["areas"].items():
        match = delta[slug]
        assert match["app"] == data["app"] != match["prior"]
        assert match["after"] == stats["result"]
        assert match["frames"] == stats["screens"]
        assert match["identical_maps"] == stats["maps"]
        assert not match["accepted"] and not match["public"]
        assert set(map(int, stats["observations"])) == {1924, 1947, 1951, 1996, 2024}
        for row in stats["observations"].values():
            assert row["transfer"] and not row["accepted"]
            assert row["peak"] == [0, 0]
            assert len(row["control"]) == 4
            assert row["correlation"] > max(.98, max(row["control"]) + .02)


def test_integrity_and_retry():
    data = read("recovery")
    assert data["index"] == read("transfer")["app"]
    assert not data["accepted"] and not data["public"] and not data["errors"]
    events = {e["case"]: e for e in data["events"]}
    assert events["mesh"]["missing"] == 1 and not events["mesh"]["present"]
    assert not events["source"]["photo"]
    for case in ("source-retry", "mesh-retry", "rapid"):
        assert events[case]["present"] and events[case]["photo"]
        assert events[case]["status"] == "ready" and not events[case]["missing"]
    assert data["files"]["blocked-print.jpg"] != data["files"]["restored-print.jpg"]


def test_print_staging_is_atomic_on_changed_input(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    import r1j_stage
    folder = tmp_path / "review/union_square"
    folder.mkdir(parents=True)
    scene = folder / "scene.json"
    before = b'{"slug":"union_square","public":false}'
    scene.write_bytes(before)
    (tmp_path / "CMA1.jpg").write_bytes(b"first")
    (tmp_path / "CMA2.jpg").write_bytes(b"tampered")
    monkeypatch.setitem(r1j_stage.PLATES, "1942.1233", r1j_stage.digest(b"first"))
    with pytest.raises(ValueError, match="CC0 source mismatch"):
        r1j_stage.stage(tmp_path, tmp_path)
    assert scene.read_bytes() == before and not list(folder.glob("*.jpg"))


def test_dates_and_plinth():
    subprocess.run(["node", "scripts/qa_r1j_dates.cjs"], cwd=ROOT, check=True)


@pytest.mark.parametrize("area", ["atlas", "pilots", "independent"])
def test_recorded_observations(area):
    subprocess.run([sys.executable, "-B", EVIDENCE.parent / area / "check.py"], cwd=ROOT, check=True)
