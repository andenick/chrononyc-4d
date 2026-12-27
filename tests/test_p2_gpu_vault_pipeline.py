"""Automated tests for P2 cold-vault, Sanborn SamGeo/VLM, MicMac Time-SIFT, COLMAP/gsplat/gotiler, and lazy 2K PBR."""
from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw
from pyproj import Transformer

from chrononyc.iiif_nypl_allmaps_ingestor import ENABLE_ADR019_DORIS_EXTRACTOR
from chrononyc.p2_micmac_timesift import (
    build_micmac_timesift_dag,
    compute_epoch_dsm_clearance_deltas,
    verify_geoid18_available,
)
from chrononyc.p2_sanborn_vectorize import (
    SanbornPlateSpec,
    enforce_sanborn_vectorization_policy,
    run_sanborn_vectorize,
    sanitize_feist_vlm_extractions,
    slice_sanborn_plate_tiles,
)
from chrononyc.p2_splat_pipeline import (
    SPZ_MAX_FILE_BYTES,
    build_splat_execution_dag,
    validate_splat_pipeline_config,
    validate_spz_manifest,
)
from chrononyc.p2_vault_pipeline import (
    DRIVE_MAX_FILE_BYTES,
    REQUIRED_VAULT_SUBDIRS,
    audit_doris_amber_quarantine,
    build_lidar_clip_plan,
    clip_citygml_to_pilot_bbox,
    get_pilot_bbox_wgs84,
    validate_usgs_fiducial_margins,
    validate_vault_topology,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def _make_vault(root: Path) -> Path:
    for sub in REQUIRED_VAULT_SUBDIRS:
        (root / sub).mkdir(parents=True, exist_ok=True)
    return root


def test_vault_topology_blocks_argon_and_oversized_drive_files(tmp_path: Path):
    vault = _make_vault(tmp_path / "vault")
    res = validate_vault_topology(vault, repo_root=REPO_ROOT)
    assert res["passed"] and not res["missing_subdirs"]
    assert res["doris_quarantine"]["adr019_doris_extractor_enabled"] is False
    assert ENABLE_ADR019_DORIS_EXTRACTOR is False

    # Reject Argon directory name
    bad_vault = _make_vault(tmp_path / "Argon_vault")
    assert not validate_vault_topology(bad_vault)["passed"]

    # Reject vault placed inside Drive-synced path
    drive_dir = tmp_path / "MyDrive"
    drive_dir.mkdir()
    nested = _make_vault(drive_dir / "vault_inside")
    assert not validate_vault_topology(nested, drive_sync_roots=[drive_dir])["passed"]

    # Reject >64 MB sparse file inside Drive-synced directory
    big = drive_dir / "too_big.bin"
    with big.open("wb") as fh:
        fh.seek(DRIVE_MAX_FILE_BYTES + 1)
        fh.write(b"\0")
    res_big = validate_vault_topology(vault, drive_sync_roots=[drive_dir])
    assert not res_big["passed"] and res_big["drive_violations"]


def test_doris_amber_quarantine_detects_public_leak(tmp_path: Path):
    vault = _make_vault(tmp_path / "vault")
    secret = vault / "doris_amber" / "tax_photo_rec0040.jpg"
    secret.write_bytes(b"amber-doris-bytes-fixture")

    pub = tmp_path / "public"
    pub.mkdir()
    clean = audit_doris_amber_quarantine(vault, [pub])
    assert clean["passed"] and clean["public_leak_count"] == 0

    (pub / "leaked_copy.jpg").write_bytes(b"amber-doris-bytes-fixture")
    dirty = audit_doris_amber_quarantine(vault, [pub])
    assert not dirty["passed"] and dirty["public_leak_count"] == 1


def test_citygml_clipper_filters_pilot_bbox_and_applies_geoid18(tmp_path: Path):
    bounds = get_pilot_bbox_wgs84("charlotte_st")
    t_4326_2263 = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
    cx_in, cy_in = t_4326_2263.transform(
        (bounds["west"] + bounds["east"]) / 2,
        (bounds["south"] + bounds["north"]) / 2,
    )
    cx_out, cy_out = t_4326_2263.transform(-74.01, 40.70)  # Lower Manhattan outside pilot

    def _ring(x: float, y: float, z: float = 0.0) -> str:
        pts = [(x, y, z), (x + 50, y, z), (x + 50, y + 60, z), (x, y + 60, z), (x, y, z)]
        return " ".join(f"{px:.2f} {py:.2f} {pz:.2f}" for px, py, pz in pts)

    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<core:CityModel xmlns:core="http://www.opengis.net/citygml/2.0"
                xmlns:bldg="http://www.opengis.net/citygml/building/2.0"
                xmlns:gen="http://www.opengis.net/citygml/generics/2.0"
                xmlns:gml="http://www.opengis.net/gml">
  <core:cityObjectMember>
    <bldg:Building gml:id="BIN_IN">
      <gen:stringAttribute name="BIN"><gen:value>2010278</gen:value></gen:stringAttribute>
      <gen:stringAttribute name="MAPPLUTO_BBL"><gen:value>2029660001</gen:value></gen:stringAttribute>
      <bldg:yearOfConstruction>1924</bldg:yearOfConstruction>
      <bldg:measuredHeight>55.0</bldg:measuredHeight>
      <gml:posList srsDimension="3">{_ring(cx_in, cy_in, 0.0)}</gml:posList>
    </bldg:Building>
  </core:cityObjectMember>
  <core:cityObjectMember>
    <bldg:Building gml:id="BIN_OUT">
      <bldg:measuredHeight>120.0</bldg:measuredHeight>
      <gml:posList srsDimension="3">{_ring(cx_out, cy_out, 0.0)}</gml:posList>
    </bldg:Building>
  </core:cityObjectMember>
</core:CityModel>
"""
    zpath = tmp_path / "da_wise_sample.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("tile_bx.gml", xml)

    out_gj = tmp_path / "clipped.geojson"
    meta = clip_citygml_to_pilot_bbox(zpath, "charlotte_st", out_gj)
    assert meta["clipped_building_count"] == 1
    doc = json.loads(out_gj.read_text())
    feat = doc["features"][0]
    assert feat["properties"]["bin"] == "2010278"
    assert -35.0 < feat["properties"]["ellipsoid_base_z_m"] < -28.0


def test_lidar_clip_plans_bounded_for_both_pilots(tmp_path: Path):
    for slug, expected_cog in (("charlotte_st", "be_NYC_030"), ("eastern_pkwy", "be_NYC_020")):
        plan = build_lidar_clip_plan(slug, tmp_path)
        assert plan["target_cog_id"] == expected_cog
        meta_path = REPO_ROOT / "viewer/public/terrain" / slug / "terrain_meta.json"
        assert plan["source_vsicurl_uri"] == "/vsicurl/" + json.loads(meta_path.read_text())["source_dem_url"]
        assert plan["raw_laz_staged"] is False
        assert plan["full_city_download_avoided_gb"] == 180
        assert plan["export_allowed_public_tiles"] is True
        assert plan["bounds_epsg2263_ftus"]["xmax"] > plan["bounds_epsg2263_ftus"]["xmin"]


def test_usgs_fiducial_margin_check_accepts_uncropped_and_rejects_cropped(tmp_path: Path):
    arr = np.full((1024, 1024), 165, dtype=np.uint8)
    # Dark outer rebate frame on all 4 edges (uncropped analog frame)
    arr[:70, :] = 18
    arr[-70:, :] = 18
    arr[:, :70] = 18
    arr[:, -70:] = 18
    uncropped = tmp_path / "eros_uncropped.tif"
    Image.fromarray(arr, mode="L").save(uncropped)
    res = validate_usgs_fiducial_margins(uncropped)
    assert res["fiducials_intact"] is True

    cropped = tmp_path / "eros_cropped.tif"
    Image.fromarray(arr[120:-120, 120:-120], mode="L").save(cropped)
    with pytest.raises(ValueError):
        validate_usgs_fiducial_margins(cropped)


def test_sanborn_1931_rollover_feist_and_exclusions(tmp_path: Path):
    spec_1931 = SanbornPlateSpec(
        plate_id="bx_1931_p1",
        pilot_slug="charlotte_st",
        pub_year=1931,
        source_url="https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34",
        bounds_wgs84=(-73.8968, 40.8325, -73.8885, 40.8387),
    )
    # 1931 raster blocked on 2026-12-31, unlocked on 2027-01-01
    with pytest.raises(PermissionError):
        enforce_sanborn_vectorization_policy(spec_1931, save_raster_to_public=True, as_of=date(2026, 12, 31))
    unlocked = enforce_sanborn_vectorization_policy(spec_1931, save_raster_to_public=True, as_of=date(2027, 1, 1))
    assert unlocked["raster_redistribution_allowed"] is True

    # 1935 raster stays blocked even in 2027; Feist factual vectors succeed and strip image crops
    spec_1935 = SanbornPlateSpec(
        plate_id="bx_1935_p1",
        pilot_slug="charlotte_st",
        pub_year=1935,
        source_url="https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34",
        bounds_wgs84=(-73.8968, 40.8325, -73.8885, 40.8387),
    )
    with pytest.raises(PermissionError):
        enforce_sanborn_vectorization_policy(spec_1935, save_raster_to_public=True, as_of=date(2027, 1, 1))
    clean = sanitize_feist_vlm_extractions(
        [{"footprint_wgs84": [], "stories": 5, "construction_material": "brick", "image_crop_b64": "STRIP_ME"}],
        spec_1935,
        as_of=date(2027, 1, 1),
    )
    assert "image_crop_b64" not in clean[0]
    assert clean[0]["feist_facts_only"] is True
    assert clean[0]["raster_redistribution_allowed"] is False

    # Mirror exclusions: Princeton NJ-only & Richmond CC-BY-NC blocked
    for bad_url in ("https://maps.princeton.edu/sanborn/x", "https://dsl.richmond.edu/panorama/redlining/x"):
        bad = SanbornPlateSpec("bad", "charlotte_st", 1901, bad_url, (-73.9, 40.8, -73.8, 40.9))
        with pytest.raises(PermissionError):
            enforce_sanborn_vectorization_policy(bad, save_raster_to_public=False)

    # Anti-defamation: unattributed arson blocked; FDNY Fire Marshal citation allowed
    spec_1901 = SanbornPlateSpec("bx_1901", "charlotte_st", 1901, spec_1931.source_url, spec_1931.bounds_wgs84)
    with pytest.raises(PermissionError):
        sanitize_feist_vlm_extractions([{"stories": 5, "building_use": "suspected arson"}], spec_1901)
    ok_cited = sanitize_feist_vlm_extractions([{"stories": 5, "building_use": "FDNY Fire Marshal arson report"}], spec_1901)
    assert len(ok_cited) == 1

    # Tiling grid covers full plate with 768px tiles
    tiles = slice_sanborn_plate_tiles((2048, 1536), spec_1901.bounds_wgs84, tile_size=768, overlap=96)
    assert len(tiles) >= 6
    assert max(t["pixel_box"][2] for t in tiles) == 2048
    assert max(t["pixel_box"][3] for t in tiles) == 1536

    dry = run_sanborn_vectorize(spec_1901, (2048, 1536), tmp_path / "sanborn.json", backend="cpu_dry_run")
    assert dry["tile_count"] == len(tiles)


def test_micmac_dag_and_cpu_dsm_clearance_deltas(tmp_path: Path):
    geoid = verify_geoid18_available()
    assert geoid.name == "us_noaa_g2018u0.tif"

    dag = build_micmac_timesift_dag(
        pilot_slug="charlotte_st",
        epochs=[1954, 1966, 1974, 1980],
        vault_usgs_dir=tmp_path / "usgs",
        work_dir=tmp_path / "work",
        gcp_path=REPO_ROOT / "data/curated/aerial_gcps.json",
    )
    assert dag["license"] == "CeCILL-B"
    stages = [c["stage"] for c in dag["commands"]]
    assert "resampfid_1954" in stages and "tapioca_timesift" in stages and "crs_compound_transform" in stages

    # Synthetic 100x100 DSM before/after clearance test with neutral labels
    before = np.full((100, 100), 20.0, dtype=np.float32)
    after = np.full((100, 100), 20.0, dtype=np.float32)
    after[20:40, 20:40] = 5.0  # cleared (-15 m)
    after[60:80, 60:80] = 32.0  # built (+12 m)
    bounds = (0.0, 0.0, 1.0, 1.0)
    parcels = [
        {"properties": {"building_uid": "bldg_cleared"}, "geometry": {"type": "Polygon", "coordinates": [[[0.22, 0.62], [0.38, 0.62], [0.38, 0.78], [0.22, 0.78], [0.22, 0.62]]]}},
        {"properties": {"building_uid": "bldg_built"}, "geometry": {"type": "Polygon", "coordinates": [[[0.62, 0.22], [0.78, 0.22], [0.78, 0.38], [0.62, 0.38], [0.62, 0.22]]]}},
        {"properties": {"building_uid": "bldg_same"}, "geometry": {"type": "Polygon", "coordinates": [[[0.05, 0.05], [0.15, 0.05], [0.15, 0.15], [0.05, 0.15], [0.05, 0.05]]]}},
    ]
    deltas = compute_epoch_dsm_clearance_deltas(before, after, bounds, parcels, 1966, 1974)
    by_id = {d["building_uid"]: d for d in deltas}
    assert by_id["bldg_cleared"]["status"] == "cleared" and by_id["bldg_cleared"]["causal_label"] is None
    assert by_id["bldg_built"]["status"] == "built_or_raised"
    assert by_id["bldg_same"]["status"] == "unchanged"


def test_splat_pipeline_firewall_and_spz_manifest(tmp_path: Path):
    base_cfg = {
        "pilot_slug": "charlotte_st",
        "hero_block": "2966",
        "feature_extractor": "aliked",
        "mapper": "colmap_global",
        "colmap_version": "4.2.1",
        "splat_trainer": "gsplat",
        "gsplat_min_version": "1.5.3",
        "gotiler_mode": "offline_local_cli",
        "source_license_tier": "public_domain_cc0",
        "ml_components_used": [],
    }
    for ext in ("aliked", "disk"):
        dag = build_splat_execution_dag({**base_cfg, "feature_extractor": ext}, tmp_path / ext)
        assert dag["validated_config"]["feature_extractor"] == ext

    # Reject blocked NC extractors & tainted components
    for bad_ext in ("superpoint", "perspectivefields", "efficientloftr_prl", "dust3r", "mast3r", "vggt", "colormnet"):
        with pytest.raises((ValueError, PermissionError)):
            validate_splat_pipeline_config({**base_cfg, "feature_extractor": bad_ext})
    for bad_comp in ("colormnet", "graphdeco_inria_3dgs", "2d_gaussian_splatting_inria", "glomap", "nerfstudio==1.1.5", "gsplat==1.4.0"):
        with pytest.raises((ValueError, PermissionError)):
            validate_splat_pipeline_config({**base_cfg, "ml_components_used": [bad_comp]})

    # Reject standalone archived glomap, pre-Blackwell gsplat 1.4.0, and gotiler SaaS mode
    with pytest.raises(ValueError):
        validate_splat_pipeline_config({**base_cfg, "mapper": "glomap"})
    with pytest.raises(ValueError):
        validate_splat_pipeline_config({**base_cfg, "gsplat_min_version": "1.4.0"})
    with pytest.raises(PermissionError):
        validate_splat_pipeline_config({**base_cfg, "gotiler_mode": "public_saas"})

    # SPZ manifest budget validation
    ok_manifest = {
        "pilot_slug": "charlotte_st",
        "hero_block": "2966",
        "spz_file": "block_2966.spz",
        "spz_bytes": 4_200_000,
        "enu_offset_xyz": [1.0, 0.0, -2.5],
        "license_tier": "public_domain_cc0",
        "ml_components_used": ["aliked", "gsplat"],
    }
    assert validate_spz_manifest(ok_manifest)["valid"] is True
    with pytest.raises(ValueError):
        validate_spz_manifest({**ok_manifest, "spz_bytes": SPZ_MAX_FILE_BYTES + 1})


def test_pbr_2k_builder_isolated_and_does_not_touch_r2_dist(tmp_path: Path):
    out_2k = tmp_path / "materials_ktx2_2k"
    before_1k = (REPO_ROOT / "r2_dist/shared/materials_ktx2_1k/materials_manifest.json").read_text()
    res = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/build_pbr_ktx2_materials.py"),
            "--tier", "2k",
            "--out-dir", str(out_2k),
            "--materials", "mat_hudson_river_common_red_brick",
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    manifest = json.loads((out_2k / "materials_manifest.json").read_text())
    assert manifest["default_resolution"] == 2048 and manifest["tier"] == "2k"
    assert len(manifest["materials"]) == 1
    for p in out_2k.glob("*.ktx2"):
        assert 0 < p.stat().st_size <= 10 * 1024 * 1024
        assert p.read_bytes()[:12] == b"\xabKTX 20\xbb\r\n\x1a\n"
    after_1k = (REPO_ROOT / "r2_dist/shared/materials_ktx2_1k/materials_manifest.json").read_text()
    assert before_1k == after_1k


def test_missing_vault_never_validated_or_created(tmp_path):
    root = tmp_path / "missing"
    assert not validate_vault_topology(root)["passed"]
    out = tmp_path / "preflight.json"
    result = subprocess.run([
        sys.executable, "scripts/run_p2_hamtaro_orchestrator.py", "--stage", "vault",
        "--vault-root", str(root), "--dry-run", "--preflight", "--receipt-out", str(out)
    ], cwd=REPO_ROOT, capture_output=True, text=True, check=True)
    receipt = json.loads(out.read_text())
    assert json.loads(result.stdout) == receipt
    assert receipt["overall_status"] == "blocked"
    assert receipt["stages"]["vault"]["status"] == "missing"
    assert not root.exists()
    attempt = subprocess.run([
        sys.executable, "scripts/run_p2_vault_stage.py", "--vault-root", str(root),
        "--pilot", "charlotte_st", "--clip-citygml", "missing.zip",
    ], cwd=REPO_ROOT, capture_output=True, text=True)
    assert attempt.returncode == 1 and "citygml_clip" not in json.loads(attempt.stdout)


def test_active_proj_grid_and_no_fake_fallback(tmp_path):
    with pytest.raises(FileNotFoundError):
        verify_geoid18_available([tmp_path])
    assert verify_geoid18_available().stat().st_size > 1_000_000


def test_spz_rejects_unknown_provenance_and_invalid_offsets():
    doc = dict(pilot_slug="charlotte_st", hero_block="2966", spz_file="test.spz",
               spz_bytes=4200, enu_offset_xyz=[0, 0, 0], license_tier="public_domain_cc0",
               ml_components_used=["disk", "gsplat"])
    for extra in ("EfficientLoFTR", "INRIA 3DGS", "graphdeco-inria/gaussian-splatting",
                  "open/DUSt3R", "SuperPoint==1.0", "ColorMNet"):
        with pytest.raises(PermissionError):
            validate_spz_manifest({**doc, "ml_components_used": ["disk", "gsplat", extra]})
    for change in (dict(ml_components_used=[]), dict(enu_offset_xyz=[0, float("nan"), 0]),
                   dict(feature_extractor="SuperPoint")):
        with pytest.raises(ValueError):
            validate_spz_manifest({**doc, **change})


def test_shadow_samples_fail_closed_without_two_piers(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "scripts"))
    from check_p2_alignment import shadow_samples
    image = np.full((1024, 1024), 255, dtype=np.uint8)
    image[557:563, 460:470] = 0
    with pytest.raises(ValueError):
        shadow_samples(image, 110)
    image[557:563, 486:496] = 0
    assert np.allclose(np.median(shadow_samples(image, 110), axis=0), [478, 560])


def test_samgeo_api_vectorizes_temporary_labels_only(monkeypatch, tmp_path):
    # Contract test with no model weights, network calls or GPU inference.
    from types import SimpleNamespace
    import chrononyc.p2_sanborn_vectorize as pipeline
    image = tmp_path / "input.png"
    Image.new("L", (800, 600)).save(image)
    seen = []

    class MaskContract:
        def generate(self, source, output, unique):
            assert source == str(image) and unique
            seen.append(Path(output))
            seen[0].write_bytes(b"test mask")

        def raster_to_vector(self, mask, vector):
            assert Path(mask) == seen[0] and Path(mask).read_bytes() == b"test mask"
            Path(vector).write_bytes(b"contract test only")

    monkeypatch.setitem(sys.modules, "samgeo", SimpleNamespace(SamGeo2=lambda **kwargs: MaskContract()))
    monkeypatch.setattr(pipeline, "_check_samgeo_gpu", lambda **kwargs: None)
    spec = SanbornPlateSpec("test", "charlotte_st", 1931, "https://www.loc.gov/test", (-74, 40, -73, 41))
    result = run_sanborn_vectorize(spec, (1, 1), tmp_path / "result.json", backend="samgeo2", image_path=image)
    assert result["tile_count"] == 2
    assert not seen[0].exists()
    assert result["mask_vectors_for_review"].endswith(".gpkg")


def test_live_sanborn_does_not_invent_source_or_plate_extent(tmp_path):
    result = subprocess.run(
        [sys.executable, "scripts/run_p2_sanborn_vectorize.py", "--backend", "gemini_vlm",
         "--image", str(tmp_path / "unknown.tif")], cwd=REPO_ROOT, text=True, capture_output=True
    )
    assert result.returncode == 2 and "--bounds-wgs84" in result.stderr
    with pytest.raises(ValueError, match="WGS84"):
        slice_sanborn_plate_tiles((512, 512), (-73, 40, -74, 41))
