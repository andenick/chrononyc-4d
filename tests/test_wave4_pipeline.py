import datetime
import json
import struct
from pathlib import Path
import cv2
import numpy as np
import pytest

from chrononyc.edtf_parser import parse_edtf
from chrononyc.license_firewall import evaluate_asset_export, evaluate_sanborn_sheet
from chrononyc.camera_calibration import intersect_lines_2d, recover_intrinsics_from_3vp, solve_6dof_pnp
from chrononyc.procedural_glb import build_procedural_building_glb
from chrononyc.nyc_ingestor import build_nyc_ortho_tile_url, build_socrata_footprints_query, lonlat_to_xyz_tile


def test_edtf_iso8601_2_2019_half_open_ranges():
    exact = parse_edtf("1977-10-05")
    assert exact.pg_daterange_half_open == "[1977-10-05,1977-10-06)"
    assert exact.precision == "day"

    decade = parse_edtf("197X")
    assert decade.earliest_possible == datetime.date(1970, 1, 1)
    assert decade.latest_possible == datetime.date(1979, 12, 31)
    assert decade.pg_daterange_half_open == "[1970-01-01,1980-01-01)"

    interval = parse_edtf("1974~/1976?")
    assert interval.pg_daterange_half_open == "[1974-01-01,1977-01-01)"
    assert interval.is_approximate and interval.is_uncertain

    with pytest.raises(ValueError):
        parse_edtf("..")  # Unbounded infinity ranges strictly rejected


def test_sanborn_1931_rollover_and_feist_firewall():
    # On 2026-12-26: 1930 is PD (green), 1931 raster is blocked (red), 1931 Feist vectors are green
    assert evaluate_sanborn_sheet(1930, "raster_redistribution", datetime.date(2026, 12, 26)).export_allowed_public_tiles is True
    assert evaluate_sanborn_sheet(1931, "raster_redistribution", datetime.date(2026, 12, 26)).export_allowed_public_tiles is False
    assert evaluate_sanborn_sheet(1951, "feist_factual_vectors_only", datetime.date(2026, 12, 26)).export_allowed_public_tiles is True
    # On 2027-01-01 (6 days later): 1931 enters US public domain automatically!
    assert evaluate_sanborn_sheet(1931, "raster_redistribution", datetime.date(2027, 1, 1)).export_allowed_public_tiles is True


def test_ml_weights_and_defamation_firewall():
    # Clean ALIKED + RoMa on NARA PD passes Green
    clean = evaluate_asset_export("public_domain_cc0", ["aliked", "lightglue", "roma"], "Roofless brick shell recorded Oct 5, 1977.")
    assert clean.tier == "green" and clean.export_allowed_public_tiles is True

    # Adobe-NC PerspectiveFields or SuperPoint gets blocked immediately
    tainted = evaluate_asset_export("public_domain_cc0", ["perspectivefields", "geocalib"], "Clean text")
    assert tainted.tier == "red" and not tainted.export_allowed_public_tiles

    # Unattributed 'arson' allegation gets blocked by defamation guardrail
    defamatory = evaluate_asset_export("public_domain_cc0", ["aliked"], "Building burned due to suspected landlord arson in 1975.")
    assert defamatory.tier == "red" and not defamatory.export_allowed_public_tiles

    # Attributed FDNY Fire Marshal record passes
    attributed = evaluate_asset_export("public_domain_cc0", ["aliked"], "Classified as incendiary per official FDNY Fire Marshal report.")
    assert attributed.tier == "green"


def test_clean_room_3vp_cropped_principal_point_and_pnp():
    # Simulate an off-center cropped historical photograph (W=1200, H=900, true PP shifted to [685, 410], f=950)
    W, H = 1200, 900
    f_true = 950.0
    cx_true, cy_true = 685.0, 410.0
    K_true = np.array([[f_true, 0.0, cx_true], [0.0, f_true, cy_true], [0.0, 0.0, 1.0]])

    # Camera rotated so all 3 orthogonal Manhattan world axes have finite vanishing points
    rx, ry, rz = np.radians([22.0, -34.0, 6.0])
    Rx = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Ry = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Rz = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    R_cw = Rz @ Rx @ Ry
    cam_world = np.array([6.0, 4.0, -28.0])
    tvec = -R_cw @ cam_world

    # Project 3 orthogonal world directions [1,0,0], [0,1,0], [0,0,1] to exact vanishing points
    vps = []
    for axis in (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])):
        d_cam = R_cw @ axis
        hom = K_true @ d_cam
        vps.append(hom[:2] / hom[2])

    intr = recover_intrinsics_from_3vp(vps[0], vps[1], vps[2], W, H)
    assert np.allclose(intr["principal_point_px"], [cx_true, cy_true], atol=1e-4)
    assert abs(intr["f_px"] - f_true) < 1e-4

    # Project 6 3D building corners and recover 6-DoF camera pose via PnP
    pts3d = np.array([
        [-6.0, 0.0, 2.0], [2.0, 0.0, 2.0], [2.0, 15.0, 2.0],
        [-6.0, 15.0, 2.0], [2.0, 0.0, -6.0], [2.0, 12.0, -6.0]
    ], dtype=np.float64)
    rvec, _ = cv2.Rodrigues(R_cw)
    pts2d, _ = cv2.projectPoints(pts3d, rvec, tvec, K_true, np.zeros((4, 1)))
    solved = solve_6dof_pnp(pts3d, pts2d.reshape(-1, 2), intr["K"])
    assert solved["reproj_rmse_px"] < 1e-3
    assert np.allclose(solved["position"], cam_world, atol=1e-3)


def test_procedural_glb_binary_validity(tmp_path: Path):
    for state, h in [("intact", 19.8), ("ruin", 15.4), ("rebuilt", 5.8)]:
        out = build_procedural_building_glb(tmp_path / f"charlotte_{state}.glb", state, 7.32, 14.63, h)
        raw = out.read_bytes()
        magic, version, total_len = struct.unpack("<III", raw[:12])
        assert magic == 0x46546C67  # 'glTF'
        assert version == 2
        assert total_len == len(raw)
        j_len, j_type = struct.unpack("<II", raw[12:20])
        assert j_type == 0x4E4F534A
        gltf_json = json.loads(raw[20:20 + j_len].decode("utf-8"))
        assert "COLOR_0" in gltf_json["meshes"][0]["primitives"][0]["attributes"]


def test_nyc_ingestor_urls():
    x, y = lonlat_to_xyz_tile(-73.8935, 40.8357, 17)
    u1951 = build_nyc_ortho_tile_url(1951, 17, x, y)
    assert u1951.startswith("https://maps.nyc.gov/xyz/1.0.0/photo/1951/17/")
    with pytest.raises(ValueError):
        build_nyc_ortho_tile_url(2024, 17, x, y, api_key=None)
    u2024 = build_nyc_ortho_tile_url(2024, 17, x, y, api_key="test_key")
    assert "api.nyc.gov/geoserver/gwc/service/tms" in u2024
    q = build_socrata_footprints_query(["202966", "202977"])
    assert "5zhs-2jue.geojson" in q
