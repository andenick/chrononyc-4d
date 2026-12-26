"""Unit tests for Wave 6-10 Draft 2020-12 schemas and scripts/validate_wave6_schemas.py."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = REPO_ROOT / "research" / "wave6_hyperplan" / "schemas"
VALIDATOR_SCRIPT = REPO_ROOT / "scripts" / "validate_wave6_schemas.py"


def _load_validator_module():
    spec = importlib.util.spec_from_file_location("validate_wave6_schemas", VALIDATOR_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _valid_samples() -> dict[str, dict]:
    return {
        "map_era_layer_manifest.schema.json": {
            "manifest_id": "bx_map_v1",
            "pilot_slug": "charlotte_st",
            "terrain_dem": {
                "source_crs": "EPSG:2263+6360",
                "target_crs": "EPSG:4978",
                "geoid_grid": "us_noaa_g2018u0.tif",
                "resolution_m": 0.3048,
                "license_tier": "open_gov_terms",
                "export_allowed_public_tiles": True,
                "source_url": "https://data.cityofnewyork.us/dataset/7sc8-jtbz",
                "verification_status": "needs_verification",
            },
            "terrain_deltas": [
                {
                    "delta_id": "td_bx_rubble_1977",
                    "delta_kind": "rubble_mound",
                    "edtf_start": "1975",
                    "edtf_end": "1985",
                    "max_elevation_change_m": 2.1,
                    "epistemic_tier": 2,
                    "license_tier": "public_domain_cc0",
                    "export_allowed_public_tiles": True,
                    "evidence_ref": "NARA NAID 176392",
                }
            ],
            "map_layers": [
                {
                    "layer_id": "map_bx_ortho_1951",
                    "layer_kind": "aerial_ortho_pyramid",
                    "edtf_start": "1951",
                    "edtf_end": "1951",
                    "zoom_range": [17, 19],
                    "tile_format": "ktx2_etc1s",
                    "color_mode": "material_guided_colorized",
                    "color_epistemic_tier": 3,
                    "license_tier": "open_gov_terms",
                    "export_allowed_public_tiles": True,
                    "source_url": "https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer",
                    "verification_status": "verified_live",
                }
            ],
        },
        "building_architectural_detail.schema.json": {
            "building_uid": "bldg_bx_b2966_2010278",
            "pilot_slug": "charlotte_st",
            "bbl": "2029660017",
            "bin": "2010278",
            "typology": "new_law_tenement",
            "states": [
                {
                    "state_id": "state_1940_intact",
                    "edtf_start": "1933",
                    "edtf_end": "2026-12",
                    "condition_state": "intact",
                    "lod_target": "lod2_5_grammar",
                    "fenestration": {
                        "front_bays_horizontal": 8,
                        "side_bays_horizontal": 4,
                        "window_rows_vertical": 6,
                        "sash_type": "double_hung_1_over_1",
                        "recess_depth_m": 0.16,
                        "lintel_style": "keystoned_limestone",
                        "sill_style": "projecting_stone",
                        "shutter_style": "none",
                        "interior_mapping_preset": "tenement_warm_parlor",
                    },
                    "facade_elements": {
                        "cornice": "pressed_tin_bracketed",
                        "parapet": "flat_masonry",
                        "fire_escape": True,
                        "stoop": "flush_grade_entry",
                        "storefront": True,
                        "awning": "canvas_striped_retractable",
                        "roof_superstructures": ["bulkhead", "brick_chimney", "skylight"],
                        "party_wall_scars": False,
                    },
                    "materials": [
                        {
                            "surface_zone": "primary_facade",
                            "material_name": "bronx_buff_tapestry_brick",
                            "base_color_hex": "#A9896B",
                            "roughness": 0.84,
                            "metallic": 0.0,
                            "normal_preset": "common_bond_brick_2k",
                            "archival_anchor_ref": "NYC Open Data BIN 2010278",
                            "color_epistemic_tier": 4,
                        }
                    ],
                    "weathering": {
                        "soot_intensity": 0.25,
                        "boardup_ratio": 0.0,
                        "patina_age_years": 45.0,
                    },
                    "per_surface_epistemic_tiers": {
                        "street_facade": 2,
                        "side_rear": 3,
                        "roof": 2,
                        "ornament": 3,
                        "color": 4,
                    },
                    "license_tier": "open_gov_terms",
                    "export_allowed_public_tiles": True,
                }
            ],
        },
        "archival_knowledge_extraction.schema.json": {
            "extraction_batch_id": "batch_bk_lpc_001",
            "pilot_slug": "eastern_pkwy",
            "sources": [
                {
                    "source_id": "src_lpc_central_library",
                    "source_type": "lpc_report",
                    "title": "Brooklyn Public Library Central Building Designation Report",
                    "publication_year": 1997,
                    "url": "https://s-media.nyc.gov/agencies/lpc/lp/1965.pdf",
                    "license_tier": "open_gov_terms",
                    "feist_facts_only": True,
                    "verification_status": "needs_verification",
                }
            ],
            "claims": [
                {
                    "claim_id": "clm_bk_lib_limestone",
                    "source_id": "src_lpc_central_library",
                    "target_building_uid": "bldg_bk_central_library_1941",
                    "target_block": "1183",
                    "citation_locator": "p. 12",
                    "edtf_date": "1941-02-01",
                    "claim_domain": "material_color",
                    "extracted_facts": {"facade_material": "Indiana limestone", "portal_material": "gilded bronze"},
                    "epistemic_tier": 2,
                    "defamation_checked": True,
                    "license_tier": "open_gov_terms",
                    "export_allowed_public_tiles": True,
                }
            ],
        },
        "seasonal_phenology_weather.schema.json": {
            "weather_station": {
                "station_id": "USW00094728",
                "station_name": "NY CITY CENTRAL PARK, NY US",
                "coverage_start_year": 1869,
                "coverage_end_year": 2026,
                "license_tier": "public_domain_cc0",
                "source_url": "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/",
            },
            "historical_snapshots": [
                {
                    "snapshot_id": "snap_1977_10_05_carter",
                    "pilot_slug": "charlotte_st",
                    "iso_datetime": "1977-10-05T11:30:00-04:00",
                    "label": "President Carter Charlotte St Visit",
                    "weather_metrics": {"tmax_c": 16.0, "tmin_c": 8.0, "prcp_mm": 0.0, "snow_mm": 0.0, "snwd_mm": 0.0},
                    "solar_params": {"azimuth_deg": 164.0, "elevation_deg": 43.2},
                    "expected_visual_state": "Crisp early-autumn foliage, clear shadows, dry brick rubble",
                }
            ],
            "tree_phenology_profiles": [
                {
                    "species_common": "London Planetree",
                    "species_latin": "Platanus x acerifolia",
                    "pilot_zones": ["charlotte_st", "eastern_pkwy"],
                    "gdd_budburst": 120.0,
                    "gdd_full_leaf": 380.0,
                    "autumn_peak_doy": 298,
                    "autumn_rgb_hex": "#C28B34",
                    "winter_bare": True,
                }
            ],
            "hydrography_features": [
                {
                    "feature_id": "hyd_bk_mt_prospect_reservoir",
                    "edtf_start": "1856",
                    "edtf_end": "1935",
                    "freeze_threshold_c": 0.0,
                    "active_fountain_months": [],
                }
            ],
            "street_lighting_eras": [
                {
                    "era_id": "lgt_hps_1970_2013",
                    "edtf_start": "1970",
                    "edtf_end": "2013",
                    "lamp_type": "high_pressure_sodium",
                    "color_temp_k": 2100,
                    "intensity_scale": 1.2,
                    "source_ref": "NYC DOT historic lighting timeline",
                }
            ],
            "seasonal_micro_props": [
                {
                    "prop_id": "prop_winter_steam",
                    "prop_kind": "chimney_steam",
                    "active_months": [11, 12, 1, 2, 3],
                    "trigger_temp_c_max": 4.0,
                }
            ],
        },
        "gemini_hyperplan_review_response.schema.json": {
            "review_id": "rev_wave6_20261226",
            "reviewed_package_sha256": "a" * 64,
            "repo_commit_reviewed": "fc04c02",
            "executive_verdict": "approve_with_revisions",
            "hypothesis_verdicts": [
                {
                    "hypothesis_id": f"H{i}",
                    "status": "REFINED",
                    "rationale": "Checked against primary archive and benchmark evidence.",
                    "evidence_urls": ["https://github.com/andenick/chrononyc-4d"],
                }
                for i in range(9, 17)
            ],
            "adr_reviews": [
                {
                    "adr_id": f"ADR-{i:03d}",
                    "decision": "accept",
                    "weighted_score_check": 4.5,
                    "rationale": "Meets ADR-001..ADR-010 compatibility and licensing constraints.",
                }
                for i in range(11, 21)
            ],
            "red_team_answers": [
                {
                    "question_id": f"RT-{i:02d}",
                    "finding": "Verified constraint and boundary condition.",
                    "mitigation": "Apply programmatic guard before Sprint 5 execution.",
                    "verification_status": "needs_verification",
                }
                for i in range(1, 13)
            ],
            "license_and_legal_findings": [
                {
                    "item_name": "NOAA GHCN-Daily USW00094728",
                    "license_tier": "public_domain_cc0",
                    "export_allowed_public_tiles": True,
                    "risk_summary": "Federal public domain meteorological dataset.",
                    "evidence_url": "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/",
                }
            ],
            "performance_vram_audit": {
                "desktop_target_fps": 60,
                "mobile_target_fps": 30,
                "peak_vram_mb_estimate": 480,
                "max_draw_calls_estimate": 210,
                "cloudflare_pages_under_25mib": True,
                "bottlenecks": ["KTX2 trim atlas upload", "Interior mapping shader compile"],
            },
            "approved_sprint_roadmap": [
                {
                    "sprint_number": s,
                    "title": f"Sprint {s} deliverable",
                    "compute_plane": "hybrid",
                    "stage_gate": f"Gate {s} PASS",
                    "deliverables": [f"deliverable_{s}"],
                }
                for s in range(5, 11)
            ],
        },
    }


def test_all_wave6_schemas_valid_draft2020_12():
    mod = _load_validator_module()
    validators, errors = mod.load_wave6_validators(SCHEMAS_DIR)
    assert errors == []
    assert len(validators) == 5
    for sname in mod.EXPECTED_SCHEMAS:
        data = json.loads((SCHEMAS_DIR / sname).read_text(encoding="utf-8"))
        assert data["$schema"] == "https://json-schema.org/draft/2020-12/schema"
        Draft202012Validator.check_schema(data)


def test_wave6_valid_instances_pass():
    mod = _load_validator_module()
    validators, _ = mod.load_wave6_validators(SCHEMAS_DIR)
    samples = _valid_samples()
    for sname, instance in samples.items():
        errs = list(validators[sname].iter_errors(instance))
        assert errs == [], f"{sname} unexpected errors: {errs}"
        assert mod.check_public_export_firewall(instance) == []
    assert mod.check_review_response_semantics(samples["gemini_hyperplan_review_response.schema.json"], "test") == []


def test_wave6_invalid_instances_rejected():
    mod = _load_validator_module()
    validators, _ = mod.load_wave6_validators(SCHEMAS_DIR)
    samples = _valid_samples()

    bad_bldg = copy.deepcopy(samples["building_architectural_detail.schema.json"])
    bad_bldg["building_uid"] = "INVALID UID"
    assert list(validators["building_architectural_detail.schema.json"].iter_errors(bad_bldg))

    bad_tier = copy.deepcopy(samples["archival_knowledge_extraction.schema.json"])
    bad_tier["claims"][0]["epistemic_tier"] = 5
    assert list(validators["archival_knowledge_extraction.schema.json"].iter_errors(bad_tier))

    bad_missing = copy.deepcopy(samples["map_era_layer_manifest.schema.json"])
    del bad_missing["terrain_dem"]
    assert list(validators["map_era_layer_manifest.schema.json"].iter_errors(bad_missing))

    bad_firewall = copy.deepcopy(samples["map_era_layer_manifest.schema.json"])
    bad_firewall["map_layers"][0]["license_tier"] = "municipal_restricted"
    bad_firewall["map_layers"][0]["export_allowed_public_tiles"] = True
    assert mod.check_public_export_firewall(bad_firewall)


def test_validate_wave6_schemas_cli_strict_passes():
    res = subprocess.run(
        [sys.executable, str(VALIDATOR_SCRIPT), "--strict"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "5/5 Draft 2020-12 schemas verified" in res.stdout
