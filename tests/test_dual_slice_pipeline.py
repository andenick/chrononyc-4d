import json
import struct
from pathlib import Path

import pyproj
import pytest

from chrononyc.dual_slice_pipeline import xyz_tile_bounds_wgs84
from chrononyc.procedural_glb import build_footprint_polygon_glb
from chrononyc.license_firewall import evaluate_asset_export


def test_build_footprint_polygon_glb_concave_l_shape(tmp_path: Path):
    # Concave L-shaped building footprint in local ENU meters
    l_ring = [
        (0.0, 0.0),
        (16.0, 0.0),
        (16.0, 7.0),
        (7.0, 7.0),
        (7.0, 18.0),
        (0.0, 18.0),
        (0.0, 0.0),
    ]
    for state in ("intact", "ruin", "rebuilt"):
        out = build_footprint_polygon_glb(
            tmp_path / f"l_shape_{state}.glb",
            l_ring,
            height_m=15.0 if state != "rebuilt" else 6.0,
            condition_state=state,
        )
        raw = out.read_bytes()
        magic, version, total_len = struct.unpack("<III", raw[:12])
        assert magic == 0x46546C67
        assert version == 2
        assert total_len == len(raw)
        j_len, j_type = struct.unpack("<II", raw[12:20])
        assert j_type == 0x4E4F534A
        gltf = json.loads(raw[20 : 20 + j_len].decode("utf-8"))
        attrs = gltf["meshes"][0]["primitives"][0]["attributes"]
        assert {"POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0"}.issubset(attrs.keys())


def test_compound_3d_geodesy_geoid18_undulation():
    t_to_2263 = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
    t_to_4979 = pyproj.Transformer.from_crs("EPSG:2263+6360", "EPSG:4979", always_xy=True)
    ftus_to_m = 1200.0 / 3937.0
    for lon, lat, h_ft in [(-73.8935, 40.8357, 73.0), (-73.9685, 40.6735, 134.0)]:
        e, n = t_to_2263.transform(lon, lat)
        _, _, h_ellip = t_to_4979.transform(e, n, h_ft)
        und = h_ellip - h_ft * ftus_to_m
        assert -33.0 < und < -29.0, f"Unexpected GEOID18 undulation: {und}"


def test_xyz_tile_bounds_wgs84():
    from chrononyc.nyc_ingestor import lonlat_to_xyz_tile

    cx, cy = lonlat_to_xyz_tile(-73.8935, 40.8357, 17)
    b = xyz_tile_bounds_wgs84(cx - 1, cy - 1, cx + 1, cy + 1, 17)
    assert b["west"] < -73.8935 < b["east"]
    assert b["south"] < 40.8357 < b["north"]


def test_firewall_blocks_amber_and_red_exports():
    assert not evaluate_asset_export("municipal_restricted", ["aliked"], "DORIS tax photo").export_allowed_public_tiles
    assert not evaluate_asset_export("copyrighted_reference_only", [], "Living photographer").export_allowed_public_tiles
    assert evaluate_asset_export("open_gov_terms", ["sam2"], "Socrata BUILDING footprint").export_allowed_public_tiles
