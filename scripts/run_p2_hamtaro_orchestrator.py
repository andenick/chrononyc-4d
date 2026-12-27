#!/usr/bin/env python3
"""
Unified P2 Orchestrator for hamtaro (RTX 5090 sm_120) & CPU-only Preflight Verification.

Never fakes GPU/cold-vault execution: detects CUDA sm_120 / mm3d / colmap / gotiler
honestly, enforces all Green/Amber/Red licensing and Release Hold invariants, and
emits a structured JSON receipt.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from chrononyc.iiif_nypl_allmaps_ingestor import ENABLE_ADR019_DORIS_EXTRACTOR
from chrononyc.license_firewall import BLOCKED_NC_COMPONENTS, evaluate_sanborn_sheet
from chrononyc.p2_micmac_timesift import (
    DEFAULT_EPOCHS,
    build_micmac_timesift_dag,
    execute_micmac_dag,
    verify_geoid18_available,
)
from chrononyc.p2_sanborn_vectorize import (
    SanbornPlateSpec,
    run_sanborn_vectorize,
)
from chrononyc.p2_splat_pipeline import (
    build_splat_execution_dag,
    execute_splat_dag,
)
from chrononyc.p2_vault_pipeline import (
    build_lidar_clip_plan,
    get_pilot_bbox_wgs84,
    validate_vault_topology,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def _probe_hardware() -> dict[str, Any]:
    nvidia_smi = shutil.which("nvidia-smi")
    gpu_name = None
    cuda_cap = None
    if nvidia_smi:
        res = subprocess.run(
            [nvidia_smi, "--query-gpu=name,compute_cap", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            parts = [p.strip() for p in res.stdout.splitlines()[0].split(",")]
            gpu_name = parts[0]
            if len(parts) > 1:
                cuda_cap = parts[1]
    target = cuda_cap == "12.0" and "RTX 5090" in (gpu_name or "")
    return {
        "execution_mode": "rtx5090_sm120" if target else ("cuda_gpu" if gpu_name else "cpu_only"),
        "gpu_name": gpu_name,
        "gemini_key_present": bool(os.getenv("GEMINI_API_KEY", "").strip()),
        "compute_cap": cuda_cap,
        "is_blackwell_sm120": cuda_cap == "12.0",
        "binaries": {
            "toktx": shutil.which("toktx") or (str(Path.home() / ".local/ktx/bin/toktx") if (Path.home() / ".local/ktx/bin/toktx").is_file() else None),
            "mm3d": shutil.which("mm3d"),
            "colmap": shutil.which("colmap"),
            "gotiler": shutil.which("gotiler"),
            "pdal": shutil.which("pdal"),
            "gdalwarp": shutil.which("gdalwarp"),
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ChronoNYC 4D P2 Unified Orchestrator")
    ap.add_argument("--preflight", action="store_true", help="Inspect hardware, GEOID18, firewall, and stage readiness")
    ap.add_argument("--stage", choices=("vault", "sanborn", "micmac", "splat", "pbr2k", "all"), default="all")
    ap.add_argument("--pilot", choices=("charlotte_st", "eastern_pkwy", "both"), default="both")
    ap.add_argument("--vault-root", type=Path, default=Path("/tmp/chrononyc_vault_dry_run"))
    ap.add_argument("--drive-sync-root", type=Path, action="append", default=[])
    ap.add_argument("--dry-run", action="store_true", help="Generate validated DAGs/dry-run outputs without GPU/bulk execution")
    ap.add_argument("--as-of", type=datetime.date.fromisoformat, default=datetime.date.today())
    ap.add_argument("--receipt-out", type=Path, help="Optional path to write JSON receipt")
    args = ap.parse_args(argv)

    pilots = ["charlotte_st", "eastern_pkwy"] if args.pilot == "both" else [args.pilot]
    stages = ["vault", "sanborn", "micmac", "splat", "pbr2k"] if args.stage == "all" else [args.stage]

    geoid_path = None
    geoid_error = None
    try:
        geoid_path = str(verify_geoid18_available())
    except FileNotFoundError as exc:
        geoid_error = str(exc)

    sanborn_1931_raster = evaluate_sanborn_sheet(1931, "raster_redistribution", as_of=args.as_of)
    receipt: dict[str, Any] = {
        "schema_version": "1.0.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "as_of": args.as_of.isoformat(),
        "dry_run": args.dry_run,
        "preflight": args.preflight,
        "hardware": _probe_hardware(),
        "geoid18_grid": geoid_path,
        "geoid18_error": geoid_error,
        "safeguards": {
            "adr019_doris_extractor_enabled": ENABLE_ADR019_DORIS_EXTRACTOR,
            "colormnet_blocked": "colormnet" in BLOCKED_NC_COMPONENTS,
            "superpoint_blocked": "superpoint" in BLOCKED_NC_COMPONENTS,
            "sanborn_1931_raster_allowed_as_of": sanborn_1931_raster.export_allowed_public_tiles,
            "sanborn_1931_pd_rollover_date": "2027-01-01",
            "cloudflare_public_deploy_status": "HELD",
            "google_drive_upload_performed": False,
        },
        "stages": {},
    }

    planning = args.dry_run or args.preflight
    missing: list[str] = []
    def finish(status: str, code: int) -> int:
        receipt["overall_status"] = status
        receipt["missing_prerequisites"] = missing
        text = json.dumps(receipt, indent=2) + "\n"
        if args.receipt_out:
            args.receipt_out.parent.mkdir(parents=True, exist_ok=True)
            args.receipt_out.write_text(text, encoding="utf-8")
        print(text, end="")
        return code

    hw = receipt["hardware"]
    if "vault" in stages:
        topo = validate_vault_topology(args.vault_root, drive_sync_roots=args.drive_sync_root, repo_root=REPO_ROOT)
        receipt["stages"]["vault"] = {
            "status": "validated" if topo["passed"] else ("failed" if topo["errors"] else "missing"),
            "vault_exists": topo["vault_exists"],
            "errors": topo["errors"],
            "topology_passed": topo["passed"],
            "missing_subdirs": topo["missing_subdirs"],
            "doris_public_leaks": topo["doris_quarantine"]["public_leak_count"],
            "lidar_plans": {p: build_lidar_clip_plan(p, args.vault_root)["target_cog_id"] for p in pilots},
        }
        missing.extend(str(args.vault_root / d) for d in topo["missing_subdirs"])
        if topo["errors"] or (not planning and not topo["passed"]):
            return finish("failed", 1)

    if ("vault" in stages or "micmac" in stages) and geoid_error:
        missing.append(geoid_error)
        return finish("failed", 1)
    if ("splat" in stages or "sanborn" in stages) and hw["execution_mode"] != "rtx5090_sm120":
        missing.append("RTX 5090 sm_120")
    if "sanborn" in stages and not hw["gemini_key_present"]:
        missing.append("GEMINI_API_KEY")
    for stage, binaries in (("micmac", ["mm3d", "pdal"]), ("splat", ["colmap", "gotiler"]), ("pbr2k", ["toktx"])):
        if stage in stages:
            missing.extend(tool for tool in binaries if not hw["binaries"][tool])
    if "micmac" in stages:
        for pilot in pilots:
            folder = args.vault_root / "usgs_aerials" / pilot
            for control in ("Appuis.xml", "SaisieAppuis.xml"):
                if not (folder / control).is_file():
                    missing.append(str(folder / control))
            for year in DEFAULT_EPOCHS:
                epoch = folder / str(year)
                if not epoch.is_dir() or len(list(epoch.glob("*.tif"))) < 2:
                    missing.append(f"Stereo pair in {epoch}")
    if missing and not planning:
        return finish("blocked", 1)

    if "sanborn" in stages:
        sanborn_out: dict[str, Any] = {}
        for p in pilots:
            b = get_pilot_bbox_wgs84(p)
            spec = SanbornPlateSpec(
                plate_id=f"preflight_{p}_1931",
                pilot_slug=p,
                pub_year=1931,
                source_url=(
                    "https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34"
                    if p == "charlotte_st"
                    else "https://api-collections.nypl.org/manifests/f4c91a30-c5fd-012f-7b21-58d385a7bc34"
                ),
                bounds_wgs84=(b["west"], b["south"], b["east"], b["north"]),
            )
            res = run_sanborn_vectorize(
                spec=spec,
                image_size=(2048, 1536),
                out_path=Path(f"/tmp/chrononyc_p2_preflight_sanborn_{p}.json"),
                backend="cpu_dry_run",
                save_raster_to_public=False,
                as_of=args.as_of,
            )
            sanborn_out[p] = {
                "status": "dry_run_ok" if args.dry_run or args.preflight else "planned",
                "tile_count": res["tile_count"],
                "feist_facts_only": res["policy"]["feist_facts_only"],
                "raster_redistribution_allowed": res["policy"]["raster_redistribution_allowed"],
            }
        receipt["stages"]["sanborn"] = sanborn_out

    if "micmac" in stages:
        micmac_out: dict[str, Any] = {}
        for p in pilots:
            dag = build_micmac_timesift_dag(
                pilot_slug=p,
                epochs=list(DEFAULT_EPOCHS),
                vault_usgs_dir=args.vault_root / "usgs_aerials" / p,
                work_dir=Path(f"/tmp/chrononyc_micmac_{p}"),
                gcp_path=args.vault_root / "usgs_aerials" / p / "Appuis.xml",
            )
            entry: dict[str, Any] = {
                "status": "plan_only" if (args.dry_run or args.preflight or not dag["mm3d_available"]) else "executed",
                "license": dag["license"],
                "epochs": dag["epochs"],
                "mm3d_available": dag["mm3d_available"],
                "command_count": len(dag["commands"]),
            }
            if not args.dry_run and not args.preflight and dag["mm3d_available"]:
                entry["execution"] = execute_micmac_dag(dag)
            micmac_out[p] = entry
        receipt["stages"]["micmac"] = micmac_out

    if "splat" in stages:
        splat_out: dict[str, Any] = {}
        for p in pilots:
            hero_block = "2966" if p == "charlotte_st" else "1183"
            dag = build_splat_execution_dag(
                {
                    "pilot_slug": p,
                    "hero_block": hero_block,
                    "feature_extractor": "aliked",
                    "mapper": "colmap_global",
                    "colmap_version": "4.2.1",
                    "splat_trainer": "gsplat",
                    "gsplat_min_version": "1.5.3",
                    "gotiler_mode": "offline_local_cli",
                    "source_license_tier": "public_domain_cc0",
                    "ml_components_used": [],
                },
                Path(f"/tmp/chrononyc_splat_{p}"),
            )
            can_run = dag["tools_present"]["colmap"] and dag["tools_present"]["gotiler"] and hw["execution_mode"] == "rtx5090_sm120"
            entry = {
                "status": "plan_only" if (args.dry_run or args.preflight or not can_run) else "executed",
                "feature_extractor": dag["validated_config"]["feature_extractor"],
                "mapper": dag["validated_config"]["mapper"],
                "splat_trainer": dag["validated_config"]["splat_trainer"],
                "gotiler_mode": dag["validated_config"]["gotiler_mode"],
                "tools_present": dag["tools_present"],
            }
            if not args.dry_run and not args.preflight and can_run:
                entry["execution"] = execute_splat_dag(dag)
            splat_out[p] = entry
        receipt["stages"]["splat"] = splat_out

    if "pbr2k" in stages:
        toktx_bin = receipt["hardware"]["binaries"]["toktx"]
        pbr_entry: dict[str, Any] = {
            "toktx_available": toktx_bin is not None,
            "default_out_dir": str(REPO_ROOT / "data/raw/materials_ktx2_2k"),
            "r2_dist_modified": False,
        }
        if args.dry_run or args.preflight:
            pbr_entry["status"] = "ready" if toktx_bin else "missing_toktx"
        else:
            res = subprocess.run(
                [sys.executable, str(REPO_ROOT / "scripts/build_pbr_ktx2_materials.py"), "--tier", "2k"],
                cwd=str(REPO_ROOT),
                check=False,
            )
            pbr_entry["status"] = "built" if res.returncode == 0 else f"failed:{res.returncode}"
        receipt["stages"]["pbr2k"] = pbr_entry

        if pbr_entry["status"].startswith("failed"):
            return finish("failed", 1)

    # Dry runs describe a plan. They never certify a trained model or a populated vault.
    if missing:
        return finish("blocked", 0 if planning else 1)
    return finish("plan_only" if planning else ("partial" if "sanborn" in stages or "vault" in stages else "ok"), 0)


if __name__ == "__main__":
    raise SystemExit(main())
