"""Automated tests for ChronoNYC 4D Reconstruction Policy v2.0 (SQL 003, multi-material GLB, zero-window guard)."""
from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
import psycopg
import pytest

from chrononyc.hero_landmarks_lod3 import (
    build_bailey_fountain_lod3,
    build_central_library_lod3,
    build_mckim_columns_pavilions_lod3,
    build_mt_prospect_reservoir_lod3,
    build_soldiers_sailors_arch_lod3,
)
from chrononyc.reconstruction_policy import assert_policy_invariants

REPO_ROOT = Path(__file__).resolve().parent.parent
PG_DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)


def _inspect_glb(path: Path) -> tuple[list[str], float]:
    raw = path.read_bytes()
    assert raw[:4] == b"glTF"
    jlen = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20:20 + jlen].decode("utf-8"))
    blob = raw[20 + jlen + 8:]
    mats = [m["name"] for m in gltf["materials"]]
    max_a = 0.0
    for prim in gltf["meshes"][0]["primitives"]:
        acc = gltf["accessors"][prim["attributes"]["COLOR_1"]]
        assert acc["type"] == "VEC4"
        bv = gltf["bufferViews"][acc["bufferView"]]
        arr = np.frombuffer(blob, dtype=np.float32, count=acc["count"] * 4, offset=bv.get("byteOffset", 0)).reshape(acc["count"], 4)
        max_a = max(max_a, float(arr[:, 3].max()))
    return mats, max_a


def test_python_policy_rejects_windows_on_monuments_and_ruins():
    for cat in ("monument_arch", "monument_fountain", "monument_colonnade", "infrastructure_reservoir", "ruin_shell_fire_damaged"):
        with pytest.raises(ValueError):
            assert_policy_invariants({"building_uid": "x", "structure_category": cat, "allow_shader_windows": True, "fenestration_style": 0})
        with pytest.raises(ValueError):
            assert_policy_invariants({"building_uid": "x", "structure_category": cat, "allow_shader_windows": False, "fenestration_style": 1})


def test_multi_material_lod3_monuments_have_strictly_zero_windows(tmp_path: Path):
    for fn, name, expected_min_mats in [
        (build_soldiers_sailors_arch_lod3, "arch.glb", 4),
        (build_bailey_fountain_lod3, "fountain.glb", 3),
        (build_mckim_columns_pavilions_lod3, "mckim.glb", 3),
        (build_mt_prospect_reservoir_lod3, "res.glb", 4),
    ]:
        p = fn(tmp_path / name)
        mats, max_a = _inspect_glb(p)
        assert len(mats) >= expected_min_mats, f"{name} expected >={expected_min_mats} mats, got {mats}"
        assert max_a == 0.0, f"{name} leaked window COLOR_1.a={max_a}"

    # Central Library has limestone + granite + gilded bronze + dark wing slots (style 6 = 0.6)
    lib_p = build_central_library_lod3(tmp_path / "lib.glb")
    mats, max_a = _inspect_glb(lib_p)
    assert "mat_gilded_carved_portal_bronze" in mats
    assert "mat_indiana_oolitic_limestone_buff" in mats
    assert abs(max_a - 0.6) < 1e-4


def test_postgis_003_chk_monument_zero_windows_rejects_violations():
    with psycopg.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            with pytest.raises(psycopg.errors.CheckViolation):
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_reconstruction_dossier (
                        building_uid, pilot_slug, structure_category, allow_shader_windows, fenestration_style,
                        primary_material_id, base_material_id, accent_material_id, roof_material_id
                    ) VALUES (
                        'bldg_bk_gap_arch_1892', 'eastern_pkwy', 'monument_arch', TRUE, 1,
                        'mat_indiana_oolitic_limestone_buff', 'mat_belgian_block_granite_paver',
                        'mat_oxidized_statuary_bronze_verdigris', 'mat_indiana_oolitic_limestone_buff'
                    )
                    """
                )
            conn.rollback()


def test_validate_reconstruction_policy_cli_strict():
    res = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "validate_reconstruction_policy.py"), "--strict"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"Policy validator failed:\n{res.stdout}\n{res.stderr}"


def test_dob_padded_lots_join_pluto_without_aliasing(monkeypatch):
    from unittest.mock import Mock

    monkeypatch.syspath_prepend(str(REPO_ROOT / "scripts"))
    from run_dossier_enrichment import _harvest_dob

    session = Mock()
    response = session.get.return_value
    response.status_code = 200
    response.json.return_value = [
        {"borough": "BROOKLYN", "block": "01179", "lot": lot}
        for lot in (" 00108 ", "108", "10108", "00000", "", None, "A108", "٠١٠٨")
    ] + [{"borough": "BRONX", "block": "2966", "lot": "00084"}]
    jobs = _harvest_dob(session)
    assert set(jobs) == {"3011790108", "2029660084"}
    assert jobs["3011790108"]["lot"] == "0108"
    assert jobs["3011790108"]["job_count"] == 2


def test_minimap_and_tiles_share_curated_ids_and_survey_geometry():
    public = REPO_ROOT / "viewer/public"
    survey = json.loads((REPO_ROOT / "data/processed/tier_green_pd_cc/surveyed_heroes.json").read_text())
    for pilot in json.loads((public / "data/pilots_manifest.json").read_text())["pilots"]:
        features = json.loads((public / pilot["geojson_url"]).read_text())["features"]
        tiles = json.loads((public / pilot["tileset_url"]).read_text())["root"]["children"]
        by_uid = {f["properties"]["building_uid"]: f for f in features}
        assert len(features) == len(by_uid) == len(tiles)
        for tile in tiles:
            ex = tile["extras"]
            f = by_uid[ex["building_uid"]]
            for key in ("valid_from_iso", "valid_to_iso"):
                assert f["properties"][key] == ex[key]
            assert f["properties"]["year_built"] == int(ex["valid_from_iso"][:4])
            assert f["properties"]["year_end"] == int(ex["valid_to_iso"][:4])
        if pilot["pilot_slug"] == "eastern_pkwy":
            assert {"1060", "1064", "1066"} <= {t["extras"]["block"] for t in tiles}
            assert by_uid["bldg_bk_gap_arch_1892"]["geometry"] == survey["3347227"]["geometry"]
            assert by_uid["bldg_bk_central_library_1941"]["geometry"] == survey["3029665"]["geometry"]
            assert by_uid["bldg_bk_mt_prospect_reservoir_1856"]["properties"]["year_end"] == 1940


def test_library_binary_contains_surveyed_limestone_and_selective_slots():
    import pyproj

    path = REPO_ROOT / "r2_dist/pilot_zone_b_eastern_pkwy"
    raw = (path / "meshes/bldg_bk_central_library_1941.glb").read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + size])
    blob = raw[28 + size:]
    assert len(doc["materials"]) == 5

    def attr(primitive, key, width):
        acc = doc["accessors"][primitive["attributes"][key]]
        view = doc["bufferViews"][acc["bufferView"]]
        return np.frombuffer(blob, dtype="<f4", count=acc["count"]*width,
                             offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0)).reshape(-1, width)

    survey = json.loads((REPO_ROOT / "data/processed/tier_green_pd_cc/surveyed_heroes.json").read_text())
    ring = survey["3029665"]["geometry"]["coordinates"][0][0]
    assert len(ring) == 128
    local = pyproj.Transformer.from_crs(4326, "+proj=aeqd +lat_0=40.6735 +lon_0=-73.9685 +datum=WGS84", always_xy=True)
    surveyed = np.array([local.transform(*p) for p in ring])
    for prim in doc["meshes"][0]["primitives"]:
        name = doc["materials"][prim["material"]]["name"]
        alpha = attr(prim, "COLOR_1", 4)[:, 3]
        if name == "mat_cast_iron_storefront_dark":
            assert np.isclose(alpha, .6).any()
        else:
            assert (alpha == 0).all()
        if name == "mat_indiana_oolitic_limestone_buff":
            positions = attr(prim, "POSITION", 3)
            wall = positions[positions[:, 1] == 20.5][:, [0, 2]] * [1, -1]
            distances = np.linalg.norm(surveyed[:, None] - wall, axis=2)
            assert distances.min(axis=1).max() < .02


def test_streetscape_anchors_obey_window_policy_and_lifetime():
    for pilot in (REPO_ROOT / "r2_dist").glob("pilot_zone_*"):
        tiles = json.loads((pilot / "tileset.json").read_text())["root"]["children"]
        extras = {t["extras"]["building_uid"]: t["extras"] for t in tiles}
        anchors = json.loads((pilot / "ornaments.json").read_text())
        assert anchors["window_trim"]
        for anchor in anchors["window_trim"] + anchors["fire_escapes"]:
            ex = extras[anchor["building_uid"]]
            assert ex["allow_shader_windows"] and ex["fenestration_style"] in (1, 2, 3)
            assert ex["condition_state"] == "intact"
            assert anchor["edtf_start"] == int(ex["valid_from_iso"][:4])
            assert anchor["edtf_end"] == int(ex["valid_to_iso"][:4])
        if "charlotte" in pilot.name:
            assert {extras[a["building_uid"]]["block"] for a in anchors["fire_escapes"]} == {"2966", "2967", "2977"}


@pytest.mark.parametrize("slug", ["charlotte_st", "eastern_pkwy"])
def test_affine_registration_held_out_curbs_and_luminance(slug):
    from chrononyc.aerial_registration import control_transform

    manifest = json.loads((REPO_ROOT / "viewer/public/maps" / slug / "maps_manifest.json").read_text())
    for layer in manifest["layers"]:
        if layer["year"] in (1924, 1951):
            _, metrics = control_transform(slug, layer["year"], manifest["bounds_wgs84"])
            assert metrics == layer["registration"]
            assert metrics["leave_one_out_rmse_m"] < metrics["raw_rmse_m"]
            assert layer["max_delta_L"] == 0.0
        else:
            assert "registration" not in layer


def test_enriched_pilot_audit_and_evidence_counts():
    with psycopg.connect(PG_DSN) as conn:
        counts = dict(conn.execute("""
            SELECT pilot_slug, dob_enriched_count FROM citydb.v_chrononyc_policy_compliance_audit
        """))
        for slug in ("charlotte_st", "eastern_pkwy"):
            assert counts[slug] > 0
        assert conn.execute("""
            SELECT count(*) FROM citydb.chrononyc_building_hyperdetail_state
            WHERE export_allowed_public_tiles
        """).fetchone()[0] >= 100
        claims, attributions = conn.execute("""
            SELECT count(*), count(*) FILTER (WHERE extracted_facts::text ILIKE '%arson%')
            FROM citydb.chrononyc_archival_claim WHERE export_allowed_public_tiles
        """).fetchone()
        assert claims >= 100 and attributions == 0


def test_shared_corner_does_not_block_a_free_street_front():
    from shapely.geometry import box
    from chrononyc.reconstruction_policy import classify_facade_edges

    ring = [(0, 0), (15, 0), (15, 8), (0, 8), (0, 0)]
    labels = classify_facade_edges(ring, [box(15, 0, 25, 8)])
    assert labels[:2] == ["street_front", "party_wall"]


def test_firewall_blocks_colormnet_even_on_green_sources():
    from chrononyc.license_firewall import evaluate_asset_export

    for model in ("ColorMNet", "yyang181/colormnet"):
        decision = evaluate_asset_export("public_domain_cc0", [model])
        assert decision.tier == "red" and not decision.export_allowed_public_tiles
