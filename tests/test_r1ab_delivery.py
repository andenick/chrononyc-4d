"""Regression checks for exact delivery pins and the open observation register."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research/r1/twentyeighth"
sys.path.insert(0, str(ROOT / 'scripts'))
try:
    from r1ab_inventory import index, PINS, ZONES
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def test_frozen_trees():
    freeze = json.loads((DATA/'design.json').read_bytes())['frozen']
    pins = json.loads(PINS.read_bytes())
    assert set(pins) == set(ZONES)
    for zone, size in ZONES.items():
        tree = pins[zone]
        assert len(tree) == size+1
        assert tree.pop("tileset.json").split(":")[1] == freeze[f'd/full/tilesets/{zone}/tileset.json']
        for path, value in tree.items():
            assert re.fullmatch(r'meshes/bldg_[a-zA-Z0-9_]+\.glb', path)
            assert re.fullmatch(r'[1-9]\d*:[0-9a-f]{64}', value)


def test_equal_length_corruption(tmp_path):
    mesh = tmp_path/'meshes/bldg_12.glb'
    mesh.parent.mkdir()
    raw = b'glTF\x02\0\0\0\x10\0\0\0abcd'
    mesh.write_bytes(raw)
    leaf = dict(extras=dict(building_uid="bldg_12"), content=dict(uri="meshes/bldg_12.glb"))
    root = tmp_path/'tileset.json'
    root.write_text(json.dumps(dict(root=dict(children=[leaf]))))
    expected = hashlib.sha256(root.read_bytes()).hexdigest()
    original = index(tmp_path, 1, expected)
    mesh.write_bytes(raw[:-1]+b'e')
    assert original != index(tmp_path, 1, expected)
    mesh.write_bytes(raw[:-1])
    with pytest.raises(ValueError, match="Bad GLB"):
        index(tmp_path, 1, expected)
    mesh.write_bytes(raw)
    root.write_text(json.dumps(dict(root=dict(children=[leaf, leaf]))))
    with pytest.raises(ValueError, match="Unreviewed root"):
        index(tmp_path, 2, expected)
    with pytest.raises(ValueError, match="Unexpected leaf"):
        index(tmp_path, 2, hashlib.sha256(root.read_bytes()).hexdigest())


def test_all_cells_still_open(tmp_path):
    build(tmp_path, gaps=True)
    with (tmp_path/'matrix.csv').open() as stream:
        cells = list(csv.DictReader(stream))
    assert len(cells) == 480 and {r["status"] for r in cells} == {"open"}
    counts = [int(r["R1T_through_R1AB_observations"]) for r in cells]
    assert sum(counts) == 230 and sum(n > 0 for n in counts) == 161
