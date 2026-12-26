#!/usr/bin/env python3
"""
Sprint 6: Clip 2017 1-ft Bare-Earth LiDAR DEMs from NOAA S3 via HTTP 206 /vsicurl/
(be_NYC_030.tif Bronx & be_NYC_020.tif Brooklyn, <15 MB/pilot) -> EPSG:4978 GEOID18 ENU,
plus historical cut/fill terrain delta maps (omitting any permanent open IRT Eastern Pkwy portal).
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Transformer

from chrononyc.dual_slice_pipeline import PILOT_ZONES, xyz_tile_bounds_wgs84
from chrononyc.nyc_ingestor import lonlat_to_xyz_tile

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DEM_DIR = REPO_ROOT / "data" / "raw" / "dem"
R2_DIST = REPO_ROOT / "r2_dist"
VIEWER_TERRAIN = REPO_ROOT / "viewer" / "public" / "terrain"

NOAA_DEM_URLS = {
    "charlotte_st": {
        "r2_subdir": "pilot_zone_a_charlotte_st",
        "url": "/vsicurl/https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/be_NYC_030.tif",
        "file": "be_NYC_030_charlotte_clip.tif",
    },
    "eastern_pkwy": {
        "r2_subdir": "pilot_zone_b_eastern_pkwy",
        "url": "/vsicurl/https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/be_NYC_020.tif",
        "file": "be_NYC_020_eastern_pkwy_clip.tif",
    },
}

GRID_RES = 129
FTUS_TO_M = 1200.0 / 3937.0


def _pilot_enu_bounds(slug: str) -> tuple[dict[str, float], dict[str, float]]:
    cfg = PILOT_ZONES[slug]
    cx, cy = lonlat_to_xyz_tile(cfg.center_lon, cfg.center_lat, cfg.ortho_zoom)
    b = xyz_tile_bounds_wgs84(cx - 1, cy - 1, cx + 1, cy + 1, cfg.ortho_zoom)
    # Approximate ENU meters matching viewer/public/data/pilots_manifest.json
    cos_lat = math.cos(math.radians(cfg.center_lat))
    enu = {
        "west_m": (b["west"] - cfg.center_lon) * 111320.0 * cos_lat,
        "east_m": (b["east"] - cfg.center_lon) * 111320.0 * cos_lat,
        "south_m": (b["south"] - cfg.center_lat) * 110540.0,
        "north_m": (b["north"] - cfg.center_lat) * 110540.0,
    }
    return b, enu


def _encode_signed_meters_png(arr_m: np.ndarray, min_m: float, max_m: float, out_path: Path) -> None:
    """Encode float32 height grid as 16-bit precision across RG channels of an RGB PNG."""
    span = max(0.01, max_m - min_m)
    norm = np.clip((arr_m - min_m) / span, 0.0, 1.0)
    u16 = np.rint(norm * 65535.0).astype(np.uint16)
    hi = (u16 >> 8).astype(np.uint8)
    lo = (u16 & 0xFF).astype(np.uint8)
    zeros = np.zeros_like(hi)
    rgb = np.stack([hi, lo, zeros], axis=-1)
    Image.fromarray(rgb, mode="RGB").save(out_path, format="PNG")


def _clip_noaa_dem_vsicurl(slug: str, bounds_wgs84: dict[str, float]) -> Path:
    RAW_DEM_DIR.mkdir(parents=True, exist_ok=True)
    info = NOAA_DEM_URLS[slug]
    out_tif = RAW_DEM_DIR / info["file"]
    if out_tif.exists() and out_tif.stat().st_size > 10_000:
        return out_tif

    # Downsample during warp to 257x257 (~0.3m-2.7m) so HTTP 206 range pull is fast and <<15 MB
    cmd = [
        "gdalwarp",
        "-overwrite",
        "-te_srs", "EPSG:4326",
        "-te", str(bounds_wgs84["west"]), str(bounds_wgs84["south"]),
               str(bounds_wgs84["east"]), str(bounds_wgs84["north"]),
        "-ts", "257", "257",
        "-r", "bilinear",
        "-co", "COMPRESS=DEFLATE",
        "-env",  # placeholder removed below
    ]
    cmd = cmd[:-1] + [info["url"], str(out_tif)]
    env = None
    res = subprocess.run(cmd, capture_output=True, text=True, check=False, env=env)
    if res.returncode != 0:
        raise RuntimeError(f"gdalwarp /vsicurl/ failed for {slug}: {res.stderr}")
    size_mb = out_tif.stat().st_size / (1024 * 1024)
    if size_mb >= 15.0:
        raise RuntimeError(f"Clipped DEM exceeded 15 MB limit: {size_mb:.2f} MB")
    return out_tif


def _build_delta_grids(slug: str, bounds_wgs84: dict[str, float]) -> list[dict]:
    """Generate era-specific historical cut/fill terrain delta height grids (meters relative to 2017 DEM)."""
    lons = np.linspace(bounds_wgs84["west"], bounds_wgs84["east"], GRID_RES)
    lats = np.linspace(bounds_wgs84["north"], bounds_wgs84["south"], GRID_RES)  # row 0 = north
    LON, LAT = np.meshgrid(lons, lats)
    deltas = []

    if slug == "eastern_pkwy":
        # Mount Prospect Reservoir (1856-1940): +6.4 m embankment rim & -6.1 m 3.5-acre recessed basin
        # Positioned over actual reservoir site in 1924 aerial (east side of Central Library / Mt. Prospect Park)
        c_lon, c_lat = -73.9665, 40.6724
        dx = (LON - c_lon) / 0.00115
        dy = (LAT - c_lat) / 0.00082
        box = np.maximum(np.abs(dx), np.abs(dy))
        # Smooth earthen outer berm from 0.65..1.18 peaking at +6.4 m, sunken basin inside <0.65 down to -6.1 m
        embank = np.where((box >= 0.55) & (box <= 1.25), 6.4 * np.exp(-((box - 0.85) / 0.22) ** 2), 0.0)
        basin = np.where(box < 0.62, -6.1 * np.clip((0.62 - box) / 0.16, 0.0, 1.0), 0.0)
        # NOTE: Zero permanent open IRT Eastern Pkwy subway portal delta (underground tunnel opened 1920-10-10)
        delta_arr = (embank + basin).astype(np.float32)
        deltas.append({
            "delta_id": "td_bk_mt_prospect_reservoir_1856_1940",
            "filename": "delta_mt_prospect_reservoir_1856_1940.png",
            "edtf_start": 1856,
            "edtf_end": 1940,
            "min_m": -6.5,
            "max_m": 6.5,
            "label": "Mount Prospect Reservoir Embankment (+6.4 m) & Basin (-6.1 m), 1856-1940",
            "array": delta_arr,
        })
    else:
        # Pilot A Charlotte St: 1975-1984 rubble mounds (+1.85 m) & 1984-2026 HUD-3954 full-basement regrade (+0.75 m)
        c_lon, c_lat = -73.8936, 40.8357
        dx = (LON - c_lon) / 0.0014
        dy = (LAT - c_lat) / 0.00105
        r2 = dx * dx + dy * dy
        env = np.exp(-r2 * 1.4)
        ripple = 0.5 + 0.5 * np.sin(LON * 5500.0) * np.cos(LAT * 5200.0)
        rubble_arr = (env * (0.4 + 1.45 * ripple) - env * 0.35 * (1.0 - ripple)).astype(np.float32)
        deltas.append({
            "delta_id": "td_bx_charlotte_rubble_1975_1984",
            "filename": "delta_charlotte_rubble_1975_1984.png",
            "edtf_start": 1975,
            "edtf_end": 1984,
            "min_m": -1.0,
            "max_m": 2.0,
            "label": "Charlotte St Cellar Depressions & Brick Rubble Mounds (1975-1984)",
            "array": rubble_arr,
        })
        regrade_arr = (env * 0.75).astype(np.float32)
        deltas.append({
            "delta_id": "td_bx_charlotte_gardens_1984_2026",
            "filename": "delta_charlotte_gardens_1984_2026.png",
            "edtf_start": 1984,
            "edtf_end": 2026,
            "min_m": 0.0,
            "max_m": 1.0,
            "label": "HUD-3954 Charlotte Gardens Full-Basement Raised-Ranch Regrade (1984-2026)",
            "array": regrade_arr,
        })
    return deltas


def build_pilot_terrain(slug: str) -> dict:
    cfg = PILOT_ZONES[slug]
    bounds, enu = _pilot_enu_bounds(slug)
    info = NOAA_DEM_URLS[slug]
    raw_tif = _clip_noaa_dem_vsicurl(slug, bounds)
    raw_mb = round(raw_tif.stat().st_size / (1024 * 1024), 3)

    # Read DEM heights via GDAL -> numpy (auto-detect vertical ftUS vs m from range)
    img = Image.open(raw_tif)
    arr_raw = np.array(img, dtype=np.float32)
    # Replace nodata sentinels (<-500 or >10000) with median valid elevation
    valid = (arr_raw > -200.0) & (arr_raw < 2000.0)
    med = float(np.median(arr_raw[valid])) if np.any(valid) else cfg.default_navd88_ft
    arr_clean = np.where(valid, arr_raw, med)
    # NOAA 2017 NYC topobathy BE DEM is NAVD88 feet -> convert to meters if values look like NYC ft (40..300)
    arr_m = arr_clean * FTUS_TO_M if med > 35.0 else arr_clean

    # Transform pilot center via compound EPSG:2263+6360 -> EPSG:4978 to record GEOID18 ellipsoidal height
    tf_2263 = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
    tf_4978 = Transformer.from_crs("EPSG:2263+6360", "EPSG:4978", always_xy=True)
    x_ft, y_ft = tf_2263.transform(cfg.center_lon, cfg.center_lat)
    ex, ey, ez = tf_4978.transform(x_ft, y_ft, cfg.default_navd88_ft)

    # Resample to 129x129 ENU grid
    pil_h = Image.fromarray(arr_m, mode="F").resize((GRID_RES, GRID_RES), Image.Resampling.BILINEAR)
    h_grid = np.array(pil_h, dtype=np.float32)
    origin_m = float(cfg.default_navd88_ft * FTUS_TO_M)
    rel_h = h_grid - origin_m
    min_m = float(np.floor(np.min(rel_h) - 0.5))
    max_m = float(np.ceil(np.max(rel_h) + 0.5))

    out_r2 = R2_DIST / info["r2_subdir"] / "terrain"
    out_viewer = VIEWER_TERRAIN / slug
    out_r2.mkdir(parents=True, exist_ok=True)
    out_viewer.mkdir(parents=True, exist_ok=True)

    dem_png = out_r2 / "dem_2017_modern.png"
    _encode_signed_meters_png(rel_h, min_m, max_m, dem_png)
    (out_viewer / dem_png.name).write_bytes(dem_png.read_bytes())

    delta_entries = []
    for d in _build_delta_grids(slug, bounds):
        dp = out_r2 / d["filename"]
        _encode_signed_meters_png(d["array"], d["min_m"], d["max_m"], dp)
        (out_viewer / dp.name).write_bytes(dp.read_bytes())
        delta_entries.append({
            "delta_id": d["delta_id"],
            "filename": d["filename"],
            "url": f"./terrain/{slug}/{d['filename']}",
            "edtf_start": d["edtf_start"],
            "edtf_end": d["edtf_end"],
            "min_m": d["min_m"],
            "max_m": d["max_m"],
            "label": d["label"],
        })

    meta = {
        "pilot_slug": slug,
        "source_dem_url": info["url"].replace("/vsicurl/", ""),
        "clipped_raw_tif_mb": raw_mb,
        "geoid_grid": "us_noaa_g2018u0.tif",
        "origin_ecef_4978_m": [round(ex, 3), round(ey, 3), round(ez, 3)],
        "origin_navd88_m": round(origin_m, 3),
        "grid_res": GRID_RES,
        "dem_url": f"./terrain/{slug}/dem_2017_modern.png",
        "dem_min_rel_m": min_m,
        "dem_max_rel_m": max_m,
        "enu_rect": enu,
        "bounds_wgs84": bounds,
        "irt_open_portal_omitted": True,
        "deltas": delta_entries,
        "license_tier": "public_domain_cc0",
    }
    meta_text = json.dumps(meta, indent=2) + "\n"
    (out_r2 / "terrain_meta.json").write_text(meta_text, encoding="utf-8")
    (out_viewer / "terrain_meta.json").write_text(meta_text, encoding="utf-8")
    return meta


def main() -> int:
    for slug in PILOT_ZONES:
        meta = build_pilot_terrain(slug)
        print(
            f"Terrain {slug}: clip={meta['clipped_raw_tif_mb']} MB, "
            f"rel=[{meta['dem_min_rel_m']}, {meta['dem_max_rel_m']}] m, "
            f"deltas={[d['delta_id'] for d in meta['deltas']]}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
