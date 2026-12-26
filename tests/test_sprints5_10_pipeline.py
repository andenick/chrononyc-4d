"""Automated verification tests enforcing all 14 mandatory Wave 6-10 amendments (Sprints 5-10)."""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

import numpy as np
import psycopg
import pytest

from chrononyc.architectural_grammars import build_lod25_building_glb, classify_nyc_grammar
from chrononyc.dual_slice_pipeline import PILOT_ZONES, curated_historical_states
from chrononyc.hero_landmarks_lod3 import (
    build_central_library_lod3,
    build_mt_prospect_reservoir_lod3,
    build_ps61_bronx_lod3,
    build_soldiers_sailors_arch_lod3,
)
from chrononyc.iiif_nypl_allmaps_ingestor import (
    ENABLE_ADR019_DORIS_EXTRACTOR,
    run_doris_offline_trait_extractor,
    validate_mirror_url_allowed,
)
from chrononyc.incremental_tile_rebuilder import rebuild_dirty_leaf_tiles
from chrononyc.oklab_sanborn_colorizer import (
    assert_colorization_model_allowed,
    colorize_archival_oklab_locked,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
PG_DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)


def test_weather_rollup_pre1912_snowpack_and_1996_rain():
    gz_path = REPO_ROOT / "data" / "processed" / "tier_green_pd_cc" / "usw00094728_daily_1869_2026.json.gz"
    assert gz_path.exists()
    assert gz_path.stat().st_size < 1_000_000
    payload = json.loads(gzip.decompress(gz_path.read_bytes()).decode("utf-8"))
    assert payload["total_days"] >= 57000
    assert payload["pre_1912_snwd_observed_days"] == 1
    # 1888-03-13: synthesized 330 mm from Mar 12 (254) + Mar 13 (76)
    assert payload["days"]["1888-03-13"][4] == 330.0
    assert payload["days"]["1888-03-13"][5] == 1  # synthesized flag
    # 1941-02-01: 51 mm observed snow cover
    assert payload["days"]["1941-02-01"][4] == 51.0
    # 1996-10-20: 3.8 mm coastal storm rain
    assert payload["days"]["1996-10-20"][2] == 3.8
    # Blackout preset timestamp corrected to 21:36 EDT
    b_snap = next(s for s in payload["snapshots"] if s["date"] == "1977-07-13")
    assert "21:36:00" in b_snap["iso_datetime"]


def test_iiif_mirror_exclusions_and_adr019_doris_disabled():
    assert ENABLE_ADR019_DORIS_EXTRACTOR is False
    with pytest.raises(PermissionError):
        run_doris_offline_trait_extractor()
    assert not validate_mirror_url_allowed("https://maps.princeton.edu/sanborn")
    assert not validate_mirror_url_allowed("https://dsl.richmond.edu/panorama/redlining/")
    assert validate_mirror_url_allowed("https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34")


def test_oklab_luminance_locked_and_colormnet_blocked():
    with pytest.raises(PermissionError):
        assert_colorization_model_allowed("yyang181/ColorMNet")
    with pytest.raises(PermissionError):
        assert_colorization_model_allowed("deoldify")
    assert_colorization_model_allowed("oklab_masked_reinhard_sanborn_v1")

    gray = np.full((64, 64, 3), 140, dtype=np.uint8)
    splat = np.zeros((64, 64, 4), dtype=np.uint8)
    splat[..., 0] = 200  # road
    splat[16:48, 16:48, 1] = 255  # brick building
    splat[0:16, :, 2] = 255  # park
    out_rgb, max_delta_L = colorize_archival_oklab_locked(gray, splat)
    assert out_rgb.shape == gray.shape
    assert max_delta_L == 0.0


def test_pilot_bbl_amendments_and_4_lod3_heroes(tmp_path: Path):
    assert "2029390045" in PILOT_ZONES["charlotte_st"].extra_bbls
    assert "3011790047" in PILOT_ZONES["eastern_pkwy"].showcase_bbls

    # 35 Eastern Pkwy (1961 6fl postwar) != Turner Towers 135 Eastern Pkwy (1927 15fl limestone)
    typ35, mat35, _ = classify_nyc_grammar({"bbl": "3011720001", "year_built": 1961, "stories": 6})
    typ135, mat135, _ = classify_nyc_grammar({"bbl": "3011790047", "year_built": 1927, "stories": 15})
    assert typ35 == "elevator_apartment" and mat35 == "mat_bronx_buff_ironspot_tapestry_brick"
    assert typ135 == "elevator_apartment" and mat135 == "mat_indiana_oolitic_limestone_buff"

    states, _ = curated_historical_states()
    res_state = next(s for s in states if s["building_uid"] == "bldg_bk_mt_prospect_reservoir_1856")
    assert res_state["edtf_span"] == "1856/1940"

    # Build all 4 LoD3 hero meshes + verify GLB header magic
    for fn, name in [
        (build_central_library_lod3, "lib.glb"),
        (build_soldiers_sailors_arch_lod3, "arch.glb"),
        (build_mt_prospect_reservoir_lod3, "res.glb"),
        (build_ps61_bronx_lod3, "ps61.glb"),
    ]:
        p = fn(tmp_path / name)
        assert p.read_bytes()[:4] == b"glTF"

    # Verify offset_xz shifts vertex positions into pilot ENU space
    shifted_p = build_central_library_lod3(tmp_path / "lib_shifted.glb", offset_xz=(25.0, -105.0), yaw_rad=0.0)
    raw = shifted_p.read_bytes()
    json_len = int.from_bytes(raw[12:16], "little")
    gltf_doc = json.loads(raw[20:20 + json_len].decode("utf-8"))
    pos_acc = gltf_doc["accessors"][0]
    assert pos_acc["min"][0] > -20.0 and pos_acc["max"][0] > 50.0
    assert pos_acc["min"][2] < -110.0

    # Verify 1024x1024 PBR KTX2 manifest resolution (12 WS12 core + 4 Policy v2.0 architectural)
    mat_manifest = json.loads((REPO_ROOT / "viewer" / "public" / "materials_ktx2_1k" / "materials_manifest.json").read_text())
    assert mat_manifest["default_resolution"] == 1024
    assert len(mat_manifest["materials"]) >= 12


def test_incremental_leaf_rebuild_under_1s(tmp_path: Path):
    records = [
        {"building_uid": "bldg_test_1", "h": 12.0},
        {"building_uid": "bldg_test_2", "h": 16.0},
    ]

    def _compile(rec, out_glb: Path) -> Path:
        return build_lod25_building_glb(
            out_glb, [(0, 0), (10, 0), (10, 8), (0, 8), (0, 0)],
            height_m=rec["h"], condition_state="intact",
            typology="new_law_tenement", material_id="mat_bronx_buff_ironspot_tapestry_brick",
        )

    hpath = tmp_path / "leaf_hashes.json"
    mdir = tmp_path / "meshes"
    r1 = rebuild_dirty_leaf_tiles(records, hpath, mdir, _compile)
    assert r1["rebuilt_count"] == 2
    assert r1["seconds_per_rebuilt_building"] < 1.0

    # Mutate only 1 building -> only 1 leaf rebuilt!
    records[0]["h"] = 15.0
    r2 = rebuild_dirty_leaf_tiles(records, hpath, mdir, _compile)
    assert r2["rebuilt_count"] == 1
    assert r2["skipped_unchanged"] == 1


def test_postgis_002_anti_arson_and_non_overlap_constraints():
    with psycopg.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            # 1. Verify chk_no_unattributed_arson rejects unattributed arson claim
            with pytest.raises(psycopg.errors.CheckViolation):
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_archival_claim (
                        claim_id, source_id, citation_locator, edtf_date, claim_domain,
                        extracted_facts, epistemic_tier, defamation_checked, license_tier, export_allowed_public_tiles
                    ) VALUES (
                        'clm_test_bad_arson', 'src_nara_naid_176392', 'test', '1977', 'fire_policy_event',
                        '{"note": "alleged arson"}'::jsonb, 4, false, 'public_domain_cc0', false
                    )
                    """
                )
            conn.rollback()

            # 2. Verify EXCLUDE USING GIST rejects overlapping dates on same building_uid
            with pytest.raises(psycopg.errors.ExclusionViolation):
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_building_hyperdetail_state (
                        building_uid, state_id, pilot_slug, typology, edtf_start, edtf_end, valid_range,
                        condition_state, fenestration_json, facade_elements_json, materials_json,
                        weathering_json, per_surface_epistemic_tiers, primary_color_epistemic_tier,
                        content_sha256, license_tier, export_allowed_public_tiles
                    ) VALUES (
                        'bldg_bx_b2966_2010278', 'state_overlap_test', 'charlotte_st', 'new_law_tenement',
                        '1950', '1960', '[1950-01-01,1961-01-01)'::daterange, 'intact',
                        '{}'::jsonb, '{}'::jsonb, '[]'::jsonb, '{}'::jsonb, '{"color":3}'::jsonb, 3,
                        repeat('a', 64), 'open_gov_terms', true
                    )
                    """
                )
            conn.rollback()


def test_terrain_irt_omission_and_map_oklab_manifest():
    bk_terrain = json.loads((REPO_ROOT / "viewer" / "public" / "terrain" / "eastern_pkwy" / "terrain_meta.json").read_text())
    assert bk_terrain["clipped_raw_tif_mb"] < 15.0
    assert bk_terrain["irt_open_portal_omitted"] is True
    assert all("irt" not in d["delta_id"].lower() for d in bk_terrain["deltas"])

    bx_maps = json.loads((REPO_ROOT / "viewer" / "public" / "maps" / "charlotte_st" / "maps_manifest.json").read_text())
    assert bx_maps["max_delta_L"] == 0.0
    assert bx_maps["zoom_cap_policy"] == {"1924": 18, "1951": 18, "1996": 19, "2024": 20}
