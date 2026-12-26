import json
from pathlib import Path
import numpy as np
import pytest

from chrononyc.procedural_glb import build_procedural_building_glb
from chrononyc.tileset_packager import TileFeatureInput, compile_r2_3dtiles11_package, wgs84_to_ecef_enu_transform
from chrononyc.shader_library import GLSL_PASS2_PROJECTIVE_OCCLUSION_FRAGMENT, build_off_axis_webgl_projection_matrix


def test_wgs84_to_ecef_enu_orthonormality_and_radius():
    # Charlotte Gardens Bronx (40.8357 N, -73.8935 W, h=-8.4m)
    m = np.array(wgs84_to_ecef_enu_transform(-73.8935, 40.8357, -8.4)).reshape(4, 4).T
    R = m[:3, :3]
    origin_ecef = m[:3, 3]
    # Orthonormal right-handed ENU basis: R^T R = I and det(R) = +1
    assert np.allclose(R.T @ R, np.eye(3), atol=1e-6)
    assert abs(np.linalg.det(R) - 1.0) < 1e-6
    # Earth radius at 40.83 deg latitude is ~6,369 km
    rad = float(np.linalg.norm(origin_ecef))
    assert 6_365_000.0 < rad < 6_375_000.0


def test_ogc_3dtiles_11_packager_green_pass_and_amber_block(tmp_path: Path):
    glb1 = build_procedural_building_glb(tmp_path / "b1.glb", "ruin", 11.4, 21.0, 15.4)
    glb2 = build_procedural_building_glb(tmp_path / "b2.glb", "rebuilt", 7.32, 14.63, 5.8)

    feats = [
        TileFeatureInput(
            building_uid="bldg_bx_charlotte_1565_ruin_1977",
            glb_source_path=glb1,
            edtf_span="1977-01-01/1980-08-31",
            condition_state="ruin",
            epistemic_tier=2,
            surface_epistemic_tiers={"street_facade": 1, "side_rear": 3, "roof": 2},
            license_tier="public_domain_cc0",
            ml_components_used=["aliked", "lightglue", "roma"],
            narrative_text="Roofless masonry shell documented Oct 5, 1977 (NARA NAID 176392).",
            enu_offset_xyz=(0.0, 0.0, 0.0),
            half_extents_xyz=(5.7, 10.5, 7.7),
        ),
        TileFeatureInput(
            building_uid="bldg_bx_charlotte_1565_ranch_1985",
            glb_source_path=glb2,
            edtf_span="1984-03/2026-12",
            condition_state="rebuilt",
            epistemic_tier=1,
            surface_epistemic_tiers={"street_facade": 1, "side_rear": 1, "roof": 1},
            license_tier="open_gov_terms",
            ml_components_used=["sam2"],
            narrative_text="Charlotte Gardens 24x48 ft raised ranch (HUD-3954).",
            enu_offset_xyz=(0.0, 0.0, 0.0),
            half_extents_xyz=(3.66, 7.32, 2.9),
        ),
    ]

    t_path = compile_r2_3dtiles11_package(tmp_path / "r2_out", "charlotte_pilot", -73.8935, 40.8357, -8.4, feats)
    doc = json.loads(t_path.read_text(encoding="utf-8"))
    assert doc["asset"]["version"] == "1.1"
    assert len(doc["root"]["transform"]) == 16
    assert len(doc["root"]["children"]) == 2
    assert (tmp_path / "r2_out" / "meshes" / "bldg_bx_charlotte_1565_ruin_1977.glb").exists()

    # Verify Amber/DORIS or NC-tainted asset raises PermissionError before writing to public R2
    bad_feat = TileFeatureInput(
        building_uid="bldg_amber_leak",
        glb_source_path=glb1,
        edtf_span="1940",
        condition_state="intact",
        epistemic_tier=1,
        surface_epistemic_tiers={"street_facade": 1},
        license_tier="municipal_restricted",
        ml_components_used=["aliked"],
        narrative_text="Unverified DORIS texture.",
        enu_offset_xyz=(0.0, 0.0, 0.0),
        half_extents_xyz=(5.0, 5.0, 8.0),
    )
    with pytest.raises(PermissionError):
        compile_r2_3dtiles11_package(tmp_path / "r2_fail", "leak_test", -73.8935, 40.8357, -8.4, [bad_feat])


def test_off_axis_cropped_webgl_projection_matrix():
    W, H, f = 1200, 900, 950.0
    # Shifted principal point [720, 390] instead of center [600, 450]
    P = build_off_axis_webgl_projection_matrix(W, H, f, cx_px=720.0, cy_px=390.0, near_m=1.0, far_m=100.0)
    # A ray straight down the camera optical axis [0, 0, -10, 1] in OpenGL camera space (-Z forward)
    # must project to NDC x = (2*cx - W)/W = +0.20, NDC y = (H - 2*cy)/H = +0.133333!
    clip = P @ np.array([0.0, 0.0, -10.0, 1.0])
    ndc = clip[:3] / clip[3]
    assert np.isclose(ndc[0], (2.0 * 720.0 - W) / W, atol=1e-6)
    assert np.isclose(ndc[1], (H - 2.0 * 390.0) / H, atol=1e-6)
    assert "uHistDepthTex" in GLSL_PASS2_PROJECTIVE_OCCLUSION_FRAGMENT
