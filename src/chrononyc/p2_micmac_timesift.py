"""
P2 MicMac v1.2.0 (CeCILL-B) ReSampFid + Joint Multi-Epoch Time-SIFT DSM Pipeline.

Generates license-verified MicMac command DAGs for uncropped USGS EROS analog
stereo frames (1954 -> 1966 -> 1974 -> 1980) with mandatory GEOID18 compound
datum verification, plus CPU-runnable per-parcel DSM elevation clearance deltas.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from chrononyc.license_firewall import evaluate_asset_export
from chrononyc.p2_vault_pipeline import validate_usgs_fiducial_margins, verify_geoid18_available

DEFAULT_EPOCHS: tuple[int, ...] = (1954, 1966, 1974, 1980)
MICMAC_LICENSE = "CeCILL-B"


def build_micmac_timesift_dag(
    pilot_slug: str,
    epochs: list[int] | None,
    vault_usgs_dir: Path,
    work_dir: Path,
    gcp_path: Path,
    license_tier: str = "public_domain_cc0",
) -> dict[str, Any]:
    """Construct an ordered MicMac v1.2.0 (CeCILL-B) ReSampFid + Time-SIFT DSM command DAG."""
    decision = evaluate_asset_export(license_tier, ["micmac_v1.2.0_cecill_b"])
    if not decision.export_allowed_public_tiles:
        raise PermissionError(f"MicMac input blocked by license firewall: {decision.reason}")

    geoid_grid = verify_geoid18_available()
    use_epochs = sorted(epochs if epochs is not None else list(DEFAULT_EPOCHS))
    if len(use_epochs) < 2:
        raise ValueError("Time-SIFT requires at least 2 epochs")

    vault_dir = Path(vault_usgs_dir).resolve()
    wdir = Path(work_dir).resolve()
    gcp_path = Path(gcp_path).resolve()
    measures = gcp_path.with_name("SaisieAppuis.xml")
    pattern = "|".join(f"epoch_{yr}_.*\\.tif" for yr in use_epochs)
    commands: list[dict[str, Any]] = []

    for yr in use_epochs:
        commands.append(
            {
                "stage": f"resampfid_{yr}",
                "epoch": yr,
                "precondition": "validate_usgs_fiducial_margins (uncropped borders on all 4 edges)",
                "cmd": [
                    "mm3d", "ReSampFid",
                    f"{vault_dir / str(yr)}/.*\\.tif",
                    "0.025",
                    f"Out={wdir / f'epoch_{yr}'}/",
                ],
            }
        )

    commands.extend(
        [
            {
                "stage": "tapioca_timesift",
                "cmd": ["mm3d", "Tapioca", "MulScale", f".*({pattern})", "800", "2500", "ExpTxt=1"],
            },
            {
                "stage": "tapas_relative",
                "cmd": ["mm3d", "Tapas", "FraserBasic", f".*({pattern})", "Out=Rel"],
            },
            {
                "stage": "gcp_bascule",
                "gcp_path": str(gcp_path),
                "cmd": ["mm3d", "GCPBascule", f".*({pattern})", "Rel", "TerrainInit", str(gcp_path), str(measures)],
            },
            {
                "stage": "campari_joint_bundle",
                "cmd": [
                    "mm3d", "Campari", f".*({pattern})", "TerrainInit", "TimeSIFT",
                    f"GCP=[{gcp_path},0.5,{measures},1.5]",
                ],
            },
            {
                "stage": "malt_urban_dsm",
                "cmd": [
                    "mm3d", "Malt", "UrbanMNE", f".*({pattern})", "TimeSIFT",
                    "DirMEC=MEC-Urban/", "ZoomF=2",
                ],
            },
            {
                "stage": "nuage2ply",
                "cmd": ["mm3d", "Nuage2Ply", "MEC-Urban/NuageImProf_STD-MALT_Etape_7.xml", f"Out={wdir / 'timesift_dsm.ply'}"],
            },
            {
                "stage": "crs_compound_transform",
                "geoid18_grid": str(geoid_grid),
                "cmd": [
                    "pdal", "translate",
                    str(wdir / "timesift_dsm.ply"),
                    str(wdir / "timesift_dsm_epsg4978.laz"),
                    "reprojection",
                    "--filters.reprojection.in_srs=EPSG:2263+6360",
                    "--filters.reprojection.out_srs=EPSG:4978",
                ],
            },
        ]
    )

    return {
        "pilot_slug": pilot_slug,
        "tool": "MicMac v1.2.0",
        "license": MICMAC_LICENSE,
        "epochs": use_epochs,
        "vault_usgs_dir": str(vault_dir),
        "work_dir": str(wdir),
        "ground_control": str(gcp_path),
        "image_measurements": str(measures),
        "geoid18_grid": str(geoid_grid),
        "mm3d_available": shutil.which("mm3d") is not None,
        "commands": commands,
    }


def execute_micmac_dag(dag: dict[str, Any], min_fiducial_dim_px: int = 1000) -> dict[str, Any]:
    """Execute a built MicMac DAG on a workstation with mm3d installed and uncropped USGS frames."""
    if shutil.which("mm3d") is None:
        raise RuntimeError("mm3d (MicMac v1.2.0) is not installed on PATH; run on hamtaro WSL2.")
    if not shutil.which("pdal"):
        raise RuntimeError("PDAL is required for the compound CRS transform")
    for key in ("ground_control", "image_measurements"):
        control = Path(dag[key])
        if control.suffix.lower() != ".xml" or not control.is_file():
            raise FileNotFoundError(f"Missing MicMac {key} XML: {control}")
    vault_dir = Path(dag["vault_usgs_dir"])
    checked_frames = 0
    for yr in dag["epochs"]:
        ep_dir = vault_dir / str(yr)
        if not ep_dir.is_dir():
            raise FileNotFoundError(f"Missing USGS epoch directory: {ep_dir}")
        frames = sorted(p for p in ep_dir.glob("*.tif") if p.is_file())
        if len(frames) < 2:
            raise FileNotFoundError(f"Stereo processing requires two or more USGS TIFFs for {yr}")
        for img in frames:
            validate_usgs_fiducial_margins(img, min_dim_px=min_fiducial_dim_px)
            checked_frames += 1
    if checked_frames == 0:
        raise FileNotFoundError(f"No USGS TIFF frames found under {vault_dir}")

    wdir = Path(dag["work_dir"])
    wdir.mkdir(parents=True, exist_ok=True)
    for step in dag["commands"]:
        subprocess.run(step["cmd"], cwd=str(wdir), check=True)
    return {"status": "completed", "checked_frames": checked_frames, "stages": len(dag["commands"])}


def compute_epoch_dsm_clearance_deltas(
    dsm_before: np.ndarray,
    dsm_after: np.ndarray,
    bounds_wgs84: tuple[float, float, float, float],
    parcels_geojson: list[dict[str, Any]],
    epoch_before: int,
    epoch_after: int,
    clearance_threshold_m: float = -3.0,
) -> list[dict[str, Any]]:
    """
    Compute per-parcel elevation changes (dZ = after - before) across two co-registered DSMs.
    Strictly neutral factual labels ('cleared', 'built_or_raised', 'unchanged') — zero arson claims.
    """
    if dsm_before.shape != dsm_after.shape or dsm_before.ndim != 2:
        raise ValueError(f"DSM shape mismatch: {dsm_before.shape} vs {dsm_after.shape}")

    h, w = dsm_before.shape
    west, south, east, north = bounds_wgs84
    dz_grid = dsm_after.astype(np.float64) - dsm_before.astype(np.float64)
    results: list[dict[str, Any]] = []

    for feat in parcels_geojson:
        props = feat.get("properties") or {}
        geom = feat.get("geometry") or {}
        gtype = geom.get("type")
        coords = geom.get("coordinates") or []
        if gtype == "Polygon" and coords:
            rings = [coords[0]]
        elif gtype == "MultiPolygon" and coords:
            rings = [poly[0] for poly in coords if poly]
        else:
            continue

        mask_img = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask_img)
        for ring in rings:
            px_ring = [
                (
                    (lon - west) / (east - west) * (w - 1),
                    (north - lat) / (north - south) * (h - 1),
                )
                for lon, lat in ring
            ]
            if len(px_ring) >= 3:
                draw.polygon(px_ring, fill=1)

        mask = np.asarray(mask_img, dtype=bool)
        if not mask.any():
            continue
        vals = dz_grid[mask]
        finite = vals[np.isfinite(vals)]
        if finite.size == 0:
            continue

        dz_med = float(np.median(finite))
        dz_p90 = float(np.percentile(finite, 90))
        if dz_med <= clearance_threshold_m:
            status = "cleared"
        elif dz_med >= abs(clearance_threshold_m):
            status = "built_or_raised"
        else:
            status = "unchanged"

        out_row = {
            "building_uid": props.get("building_uid") or props.get("bbl") or "unknown",
            "bbl": props.get("bbl"),
            "epoch_before": epoch_before,
            "epoch_after": epoch_after,
            "pixel_count": int(finite.size),
            "dz_median_m": round(dz_med, 3),
            "dz_p90_m": round(dz_p90, 3),
            "status": status,
            "causal_label": None,  # factual geometry delta only
        }
        decision = evaluate_asset_export("public_domain_cc0", ["micmac_v1.2.0_cecill_b"], json.dumps(out_row))
        if not decision.export_allowed_public_tiles:
            raise PermissionError(decision.reason)
        results.append(out_row)

    return results
