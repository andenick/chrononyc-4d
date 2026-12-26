"""Offline regressions for the public release. The geometry oracle reads actual floats."""
from __future__ import annotations

import json
from pathlib import Path
import struct
from types import SimpleNamespace

import numpy as np
import pytest
from pyproj import Transformer

from chrononyc import dual_slice_pipeline as pipeline

BASE = Path(__file__).resolve().parents[1]
SLUG = "charlotte_st"


def _positions(raw):
    """Read every primitive's POSITION independently of accessor min/max."""
    size = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20:20 + size])
    assert gltf["nodes"] == [{"mesh": 0}]
    for primitive in gltf["meshes"][0]["primitives"]:
        acc = gltf["accessors"][primitive["attributes"]["POSITION"]]
        view = gltf["bufferViews"][acc["bufferView"]]
        offset = 28 + size + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        assert acc["type"] == "VEC3" and acc["componentType"] == 5126
        xyz = np.ndarray((acc["count"], 3), dtype="<f4", buffer=raw, offset=offset,
                         strides=(view.get("byteStride", 12), 4))
        # Y-up glTF to the parent east, north, up tile frame.
        yield xyz[:, [0, 2, 1]] * [1, -1, 1]


def _overflow(tile, xyz):
    box = np.array(tile["boundingVolume"]["box"])
    assert box.shape == (12,) and np.all(box[3::4] > 0)
    assert (box[[4, 5, 6, 8, 9, 10]] == 0).all()
    return float(np.max(np.abs(xyz - box[:3]) - box[3::4]))


def _check_pack(path):
    root = json.loads(path.read_text())["root"]
    assert root["children"]
    misses, root_misses, vertices, primitives = [], [], 0, 0
    for child in root["children"]:
        assert "transform" not in child
        assert child["extras"]["export_allowed_public_tiles"] is True
        raw = (path.parent / child["content"]["uri"]).read_bytes()
        chunks = list(_positions(raw))
        primitives += len(chunks)
        xyz = np.concatenate(chunks)
        assert np.isfinite(xyz).all()
        vertices += len(xyz)
        misses.append(_overflow(child, xyz))
        root_misses.append(_overflow(root, xyz))
    summary = (f"{path.parent.name} meshes={len(misses)} primitives={primitives} vertices={vertices} "
               f"outside_2mm={sum(x > .002 for x in misses)} outside_1m={sum(x > 1 for x in misses)} "
               f"max_excess_m={max(0., max(misses)):.6f} root_misses={sum(x > 1e-7 for x in root_misses)}")
    print(summary)
    assert max(misses + root_misses) <= 1e-7, summary


@pytest.mark.parametrize("pilot", ["pilot_zone_a_charlotte_st", "pilot_zone_b_eastern_pkwy"])
def test_public_mesh_containment(pilot):
    release = BASE / "r2_dist" / pilot
    viewer = BASE / "viewer" / "public" / "tilesets" / pilot
    assert (release / "tileset.json").read_bytes() == (viewer / "tileset.json").read_bytes()
    for mesh in (release / "meshes").glob("*.glb"):
        assert mesh.read_bytes() == (viewer / "meshes" / mesh.name).read_bytes()
    _check_pack(release / "tileset.json")


@pytest.fixture
def builder(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(BASE / "scripts"))
    import build_dual_slice_tilesets as tiles
    relative = Path("data/processed/tier_green_pd_cc") / f"{SLUG}_buildings.geojson"
    (tmp_path / relative).parent.mkdir(parents=True)
    fc = json.loads((BASE / relative).read_text())
    fc["features"] = fc["features"][:1]
    (tmp_path / relative).write_text(json.dumps(fc))
    summary = {"pilots": {SLUG: {"orthos": [], "loc_pd_sanborn_count": 0}}}

    def compile_pilot():
        return tiles._compile_pilot(tmp_path, SLUG, "pilot", summary, [], {})

    return tiles, compile_pilot


def test_cached_mesh_still_obeys_new_export_policy(builder, tmp_path, monkeypatch):
    tiles, build = builder
    assert build()["incremental_rebuild"]["rebuilt_count"] == 1
    assert build()["incremental_rebuild"]["skipped_unchanged"] == 1
    old_manifest = tmp_path / "r2_dist/pilot/tileset.json"
    before = old_manifest.read_bytes()
    orphan = old_manifest.parent / "meshes/old.glb"
    orphan.write_bytes(b"preflight must run before removing stale leaves")
    monkeypatch.setattr(tiles, "evaluate_asset_export", lambda *args:
                        SimpleNamespace(export_allowed_public_tiles=False, reason="withdrawn permission"))
    with pytest.raises(PermissionError, match="withdrawn permission"):
        build()
    assert orphan.exists() and old_manifest.read_bytes() == before


@pytest.mark.parametrize("target", ["terrain", "tiles"])
def test_missing_vertical_grid_aborts_before_output(builder, monkeypatch, tmp_path, target):
    import build_clipped_lidar_terrain as terrain
    real = Transformer.from_crs

    def no_grid(source, *args, **kwargs):
        if source == "EPSG:2263+6360":
            return SimpleNamespace(transform=lambda *coords, **kw: coords,
                                   get_last_used_operation=lambda: SimpleNamespace(definition="proj=noop"))
        return real(source, *args, **kwargs)

    monkeypatch.setattr(Transformer, "from_crs", no_grid)
    monkeypatch.setattr(terrain, "_clip_noaa_dem_vsicurl",
                        lambda *_: pytest.fail("DEM request attempted before verifying GEOID18"))
    with pytest.raises(RuntimeError, match="GEOID18"):
        if target == "tiles":
            builder[1]()
        else:
            terrain.build_pilot_terrain(SLUG)
    assert not (tmp_path / "r2_dist").exists()


@pytest.mark.parametrize("value", [0.0, -5.0, None, "NaN", "inf"])
def test_elevation_and_provenance(tmp_path, value):
    cfg = pipeline.PILOT_ZONES[SLUG]
    building = {"type": "Feature", "geometry": pipeline._rect_poly_wgs84(-73.8935, 40.8357, 4, 4),
                "properties": {"bin": "TEST", "base_bbl": "2999900001", "ground_elevation": value}}
    fc = pipeline.join_and_save_duckdb(cfg, {"features": [building]}, [],
                                       tmp_path / "geo.json", tmp_path / "test.duckdb")
    props = fc[0]["properties"]
    fallback = value in (None, "NaN", "inf")
    expected = cfg.default_navd88_ft if fallback else value
    assert props["ground_elevation_m"] == round(expected * pipeline.FTUS_TO_M, 2)
    assert props["ground_elevation_source"] == ("pilot_default" if fallback else "building")
