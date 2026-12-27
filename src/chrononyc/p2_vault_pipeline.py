"""
P2 Cold-Vault Topology, CityGML Pilot Clipper, LiDAR Index & DORIS Quarantine.

Implements CPU-verifiable guardrails and preprocessing for hamtaro's external
cold vault (G:\\Arcanum\\projects\\ChronoNYC_4D\\vault\\) without touching
Google Drive-synced folders or bulk 180 GB archives in cloud sessions.
"""
from __future__ import annotations

import hashlib
import os
import re
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image
from pyproj import Transformer, datadir

from chrononyc.dual_slice_pipeline import PILOT_ZONES, xyz_tile_bounds_wgs84
from chrononyc.iiif_nypl_allmaps_ingestor import ENABLE_ADR019_DORIS_EXTRACTOR
from chrononyc.nyc_ingestor import lonlat_to_xyz_tile

REQUIRED_VAULT_SUBDIRS: tuple[str, ...] = (
    "citygml",
    "lidar_2017",
    "usgs_aerials",
    "doris_amber",
)

DRIVE_MAX_FILE_BYTES = 64 * 1024 * 1024  # 64 MB hard ceiling inside Drive-synced trees
_ARGON_TOKEN_RE = re.compile(r"(?i)(?:^|[^a-z0-9])argon(?:[^a-z0-9]|$)")

# Bounded NOAA/NYC 2017 Topobathymetric bare-earth COG identifiers matching build_clipped_lidar_terrain.py
PILOT_LIDAR_COGS: dict[str, dict[str, Any]] = {
    "charlotte_st": {
        "cog_id": "be_NYC_030",
        "dataset_id": "7sc8-jtbz",
        "url": "https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/be_NYC_030.tif",
        "borough": "BX",
        "blocks": list(PILOT_ZONES["charlotte_st"].blocks) + ["2939"],
    },
    "eastern_pkwy": {
        "cog_id": "be_NYC_020",
        "dataset_id": "7sc8-jtbz",
        "url": "https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/be_NYC_020.tif",
        "borough": "BK",
        "blocks": list(PILOT_ZONES["eastern_pkwy"].blocks),
    },
}


def _sha256_file(path: Path, chunk_bytes: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(chunk_bytes)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def _has_argon_segment(path: Path) -> bool:
    return any(_ARGON_TOKEN_RE.search(part) for part in path.parts)


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def get_pilot_bbox_wgs84(pilot_slug: str) -> dict[str, float]:
    """Return the exact z=17 3x3 orthophoto WGS84 bounds for a pilot zone."""
    if pilot_slug not in PILOT_ZONES:
        raise ValueError(f"Unknown pilot_slug '{pilot_slug}'; expected one of {sorted(PILOT_ZONES)}")
    cfg = PILOT_ZONES[pilot_slug]
    cx, cy = lonlat_to_xyz_tile(cfg.center_lon, cfg.center_lat, cfg.ortho_zoom)
    r = cfg.ortho_grid_radius
    return xyz_tile_bounds_wgs84(cx - r, cy - r, cx + r, cy + r, cfg.ortho_zoom)


def audit_doris_amber_quarantine(
    vault_root: Path,
    public_dirs: list[Path],
) -> dict[str, Any]:
    """Confirm Amber DORIS assets remain quarantined and ADR-019 extractor stays disabled."""
    if ENABLE_ADR019_DORIS_EXTRACTOR:
        raise PermissionError(
            "ADR-019 VIOLATION: ENABLE_ADR019_DORIS_EXTRACTOR must remain False."
        )
    amber_dir = vault_root / "doris_amber"
    amber_hashes: dict[str, str] = {}
    amber_files: list[dict[str, Any]] = []
    if amber_dir.exists():
        for p in sorted(amber_dir.rglob("*")):
            if p.is_file():
                digest = _sha256_file(p)
                amber_hashes[digest] = str(p)
                amber_files.append(
                    {
                        "path": str(p),
                        "size_bytes": p.stat().st_size,
                        "sha256": digest,
                        "export_allowed_public_tiles": False,
                    }
                )

    leaked: list[dict[str, str]] = []
    for pub_dir in public_dirs:
        if not pub_dir.exists():
            continue
        for p in pub_dir.rglob("*"):
            if p.is_symlink():
                try:
                    target = p.resolve(strict=False)
                except OSError:
                    continue
                if amber_dir.exists() and _is_within(target, amber_dir):
                    leaked.append({"public_path": str(p), "reason": "symlink_into_doris_amber", "amber_source": str(target)})
            elif p.is_file() and amber_hashes:
                digest = _sha256_file(p)
                if digest in amber_hashes:
                    leaked.append({"public_path": str(p), "reason": "sha256_match_doris_amber", "amber_source": amber_hashes[digest]})

    return {
        "adr019_doris_extractor_enabled": ENABLE_ADR019_DORIS_EXTRACTOR,
        "amber_dir": str(amber_dir),
        "amber_file_count": len(amber_files),
        "export_allowed_public_tiles": False,
        "public_leak_count": len(leaked),
        "public_leaks": leaked,
        "passed": (not ENABLE_ADR019_DORIS_EXTRACTOR) and len(leaked) == 0,
    }


def validate_vault_topology(
    vault_root: Path,
    drive_sync_roots: list[Path] | None = None,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Validate cold-vault storage invariants, no Argon naming, Drive 64 MB rule, and DORIS quarantine."""
    errors: list[str] = []
    vault_path = Path(vault_root)

    if _has_argon_segment(vault_path):
        errors.append(f"Forbidden 'Argon' directory segment in vault_root: {vault_path}")

    if vault_path.exists():
        for p in vault_path.rglob("*"):
            if p.is_dir() and _has_argon_segment(p.relative_to(vault_path)):
                errors.append(f"Forbidden 'Argon' directory inside vault: {p}")

    missing_subdirs = [s for s in REQUIRED_VAULT_SUBDIRS if not (vault_path / s).is_dir()]

    drive_violations: list[str] = []
    for drv in drive_sync_roots or []:
        drv_path = Path(drv)
        if _is_within(vault_path, drv_path):
            msg = f"vault_root {vault_path} must NOT reside inside Drive-synced directory {drv_path}"
            drive_violations.append(msg)
            errors.append(msg)
        if drv_path.exists():
            for p in drv_path.rglob("*"):
                if p.is_file() and p.stat().st_size > DRIVE_MAX_FILE_BYTES:
                    msg = f"File exceeds 64 MB Drive limit ({p.stat().st_size} bytes): {p}"
                    drive_violations.append(msg)
                    errors.append(msg)

    public_dirs: list[Path] = []
    if repo_root is not None:
        rpath = Path(repo_root)
        if _has_argon_segment(rpath):
            errors.append(f"Forbidden 'Argon' directory segment in repo_root: {rpath}")
        if rpath.exists():
            for p in rpath.rglob("*"):
                if ".git" in p.parts:
                    continue
                if p.is_dir() and _has_argon_segment(p.relative_to(rpath)):
                    errors.append(f"Forbidden 'Argon' directory inside repo: {p}")
        public_dirs = [rpath / "r2_dist", rpath / "viewer" / "public"]

    quarantine = audit_doris_amber_quarantine(vault_path, public_dirs)
    if not quarantine["passed"]:
        errors.append(f"DORIS Amber quarantine violation: {quarantine['public_leaks']}")

    return {
        "vault_root": str(vault_path),
        "vault_exists": vault_path.exists(),
        "required_subdirs": list(REQUIRED_VAULT_SUBDIRS),
        "missing_subdirs": missing_subdirs,
        "drive_violations": drive_violations,
        "doris_quarantine": quarantine,
        "errors": errors,
        "passed": not errors and not missing_subdirs,
    }


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def verify_geoid18_available(search_dirs: list[Path] | None = None) -> Path:
    """Search active pyproj data paths as well as system and user grid locations."""
    if search_dirs is None:
        paths = [os.getenv("PROJ_DATA", ""), os.getenv("PROJ_LIB", ""), datadir.get_data_dir(),
                 datadir.get_user_data_dir(), "/usr/share/proj"]
        search_dirs = [Path(d) for path in paths for d in path.split(os.pathsep) if d]
    for directory in search_dirs:
        grid = Path(directory) / "us_noaa_g2018u0.tif"
        if grid.is_file() and grid.stat().st_size > 1_000_000:
            return grid
    raise FileNotFoundError("Missing NOAA GEOID18 grid us_noaa_g2018u0.tif for EPSG:2263+6360")


def _extract_building_features_from_xml(
    xml_bytes: bytes,
    bounds_wgs84: dict[str, float],
    pilot_slug: str,
    t_2263_4979: Transformer,
    t_4979_4978: Transformer,
) -> list[dict[str, Any]]:
    """
    Parse CityGML Building elements using stdlib ElementTree following NYC DA_WISE_GML
    conventions (referenced from mkturkcan/valdrada, MIT).
    """
    root = ET.fromstring(xml_bytes)
    features: list[dict[str, Any]] = []

    for elem in root.iter():
        if _local_tag(elem.tag) != "Building":
            continue

        gml_id = ""
        for k, v in elem.attrib.items():
            if _local_tag(k) == "id":
                gml_id = v
                break

        height_ft: float | None = None
        year_built: int | None = None
        doitt_bin: str | None = None
        bbl: str | None = None
        rings_4326: list[list[list[float]]] = []
        base_z_m: float | None = None

        for child in elem.iter():
            ltag = _local_tag(child.tag)
            txt = (child.text or "").strip()
            if ltag == "measuredHeight" and txt:
                try:
                    height_ft = float(txt)
                except ValueError:
                    pass
            elif ltag == "yearOfConstruction" and txt:
                try:
                    year_built = int(txt[:4])
                except ValueError:
                    pass
            elif ltag == "stringAttribute":
                attr_name = child.attrib.get("name", "").lower()
                val_el = next((c for c in child if _local_tag(c.tag) == "value" and c.text), None)
                if val_el is not None:
                    val = val_el.text.strip()
                    if attr_name == "bin":
                        doitt_bin = val
                    elif attr_name in ("mappluto_bbl", "bbl"):
                        bbl = val
            elif ltag == "posList" and txt:
                dim = int(child.attrib.get("srsDimension", "3"))
                nums = [float(x) for x in txt.split()]
                if len(nums) < dim * 3 or len(nums) % dim != 0:
                    continue
                ring: list[list[float]] = []
                zs_m: list[float] = []
                for i in range(0, len(nums), dim):
                    x_ft, y_ft = nums[i], nums[i + 1]
                    z_ft = nums[i + 2] if dim >= 3 else 0.0
                    lon, lat, h_ellip = t_2263_4979.transform(x_ft, y_ft, z_ft)
                    ring.append([round(lon, 7), round(lat, 7)])
                    zs_m.append(h_ellip)
                if ring[0] != ring[-1]:
                    ring.append(ring[0])
                rings_4326.append(ring)
                if base_z_m is None or min(zs_m) < base_z_m:
                    base_z_m = min(zs_m)

        if not rings_4326:
            continue

        # Select lowest/largest footprint ring proxy
        all_pts = [pt for r in rings_4326 for pt in r]
        lons = [p[0] for p in all_pts]
        lats = [p[1] for p in all_pts]
        intersects = not (
            max(lons) < bounds_wgs84["west"]
            or min(lons) > bounds_wgs84["east"]
            or max(lats) < bounds_wgs84["south"]
            or min(lats) > bounds_wgs84["north"]
        )
        if not intersects:
            continue

        cx = sum(lons) / len(lons)
        cy = sum(lats) / len(lats)
        ecef_xyz = list(t_4979_4978.transform(cx, cy, base_z_m or 0.0))
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [rings_4326[0]]},
                "properties": {
                    "gml_id": gml_id,
                    "pilot_slug": pilot_slug,
                    "bin": doitt_bin,
                    "bbl": bbl,
                    "year_built": year_built,
                    "measured_height_ft": height_ft,
                    "ellipsoid_base_z_m": round(base_z_m or 0.0, 3),
                    "centroid_ecef_m": [round(v, 3) for v in ecef_xyz],
                    "source": "nyc_da_wise_citygml_valdrada_mit",
                    "license_tier": "open_gov_terms",
                    "export_allowed_public_tiles": True,
                },
            }
        )
    return features


def clip_citygml_to_pilot_bbox(
    gml_or_zip: Path,
    pilot_slug: str,
    out_geojson: Path,
) -> dict[str, Any]:
    """Clip NYC DA_WISE CityGML (.gml/.xml/.zip) to a pilot bounding box with GEOID18 elevation."""
    src_path = Path(gml_or_zip)
    if not src_path.is_file():
        raise FileNotFoundError(f"CityGML input not found: {src_path}")

    geoid = verify_geoid18_available()
    bounds = get_pilot_bbox_wgs84(pilot_slug)
    t_2263_4979 = Transformer.from_crs("EPSG:2263+6360", "EPSG:4979", always_xy=True, allow_ballpark=False)
    t_4979_4978 = Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)

    features: list[dict[str, Any]] = []
    members_scanned = 0
    if src_path.suffix.lower() == ".zip":
        with zipfile.ZipFile(src_path, "r") as zf:
            for name in sorted(zf.namelist()):
                if name.lower().endswith((".gml", ".xml")):
                    members_scanned += 1
                    features.extend(
                        _extract_building_features_from_xml(
                            zf.read(name), bounds, pilot_slug, t_2263_4979, t_4979_4978
                        )
                    )
    else:
        members_scanned = 1
        features.extend(
            _extract_building_features_from_xml(
                src_path.read_bytes(), bounds, pilot_slug, t_2263_4979, t_4979_4978
            )
        )

    import json

    fc = {
        "type": "FeatureCollection",
        "metadata": {
            "pilot_slug": pilot_slug,
            "source_file": src_path.name,
            "source_sha256": _sha256_file(src_path),
            "bounds_wgs84": bounds,
            "crs_source": "EPSG:2263+6360",
            "crs_output": "EPSG:4326 (with EPSG:4979/4978 GEOID18 heights)",
            "geoid18_grid": geoid.name,
            "members_scanned": members_scanned,
            "clipped_building_count": len(features),
            "reference_convention": "mkturkcan/valdrada (MIT)",
            "license_tier": "open_gov_terms",
            "export_allowed_public_tiles": True,
        },
        "features": features,
    }
    out_geojson = Path(out_geojson)
    out_geojson.parent.mkdir(parents=True, exist_ok=True)
    out_geojson.write_text(json.dumps(fc, indent=2) + "\n", encoding="utf-8")
    return fc["metadata"]


def build_lidar_clip_plan(pilot_slug: str, vault_root: Path) -> dict[str, Any]:
    """Build bounded 2017 NYC Topobathymetric LiDAR (7sc8-jtbz) clip plan avoiding 180 GB full download."""
    if pilot_slug not in PILOT_LIDAR_COGS:
        raise ValueError(f"Unknown pilot_slug '{pilot_slug}'; expected one of {sorted(PILOT_LIDAR_COGS)}")
    bounds = get_pilot_bbox_wgs84(pilot_slug)
    info = PILOT_LIDAR_COGS[pilot_slug]
    t_4326_2263 = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
    x_min, y_min, x_max, y_max = t_4326_2263.transform_bounds(
        bounds["west"], bounds["south"], bounds["east"], bounds["north"], errcheck=True
    )
    target_dir = Path(vault_root) / "lidar_2017" / pilot_slug
    out_tif = target_dir / f"{info['cog_id']}_clipped.tif"
    return {
        "pilot_slug": pilot_slug,
        "dataset_id": info["dataset_id"],
        "target_cog_id": info["cog_id"],
        "product": "NOAA 9307 bare-earth DEM (raster)",
        "raw_laz_staged": False,
        "full_city_download_avoided_gb": 180,
        "bounds_wgs84": bounds,
        "bounds_epsg2263_ftus": {
            "xmin": round(x_min, 2),
            "ymin": round(y_min, 2),
            "xmax": round(x_max, 2),
            "ymax": round(y_max, 2),
        },
        "source_vsicurl_uri": f"/vsicurl/{info['url']}",
        "output_clipped_path": str(out_tif),
        "gdal_clip_cmd": [
            "gdalwarp",
            "-t_srs", "EPSG:2263",
            "-te", f"{x_min:.2f}", f"{y_min:.2f}", f"{x_max:.2f}", f"{y_max:.2f}",
            "-of", "GTiff",
            "-co", "COMPRESS=DEFLATE",
            f"/vsicurl/{info['url']}",
            str(out_tif),
        ],
        "license_tier": "public_domain_cc0",
        "export_allowed_public_tiles": True,
    }


def validate_usgs_fiducial_margins(
    image_path: Path,
    min_dim_px: int = 1000,
) -> dict[str, Any]:
    """
    Verify scanned USGS EROS analog aerial frame retains uncropped fiducial borders.
    Raises ValueError on pre-cropped frames that would break MicMac ReSampFid.
    """
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"USGS frame not found: {path}")

    with Image.open(path) as im:
        gray = np.asarray(im.convert("L"), dtype=np.float32)

    h, w = gray.shape
    if min(w, h) < min_dim_px:
        raise ValueError(f"USGS scan too small ({w}x{h} < {min_dim_px}px minimum) — likely thumbnail/cropped: {path.name}")

    aspect = w / float(h)
    if not (0.85 <= aspect <= 1.18):
        raise ValueError(f"USGS analog frame aspect ratio {aspect:.3f} outside [0.85, 1.18] — likely cropped: {path.name}")

    bh = max(4, int(round(h * 0.06)))
    bw = max(4, int(round(w * 0.06)))
    interior = gray[bh * 2 : h - bh * 2, bw * 2 : w - bw * 2]
    interior_mean = float(interior.mean())
    edges = {
        "top": gray[:bh, :],
        "bottom": gray[h - bh :, :],
        "left": gray[:, :bw],
        "right": gray[:, w - bw :],
    }

    edge_stats: dict[str, dict[str, float]] = {}
    missing_edges: list[str] = []
    for name, strip in edges.items():
        s_mean = float(strip.mean())
        s_dark_frac = float((strip < 45.0).mean())
        s_contrast = float(strip.max() - strip.min())
        # Intact analog frame borders show dark film rebates (mean noticeably lower than scene
        # OR >=20% dark border pixels OR sharp fiducial target contrast against bright rebate).
        intact = (s_dark_frac >= 0.20) or (interior_mean - s_mean >= 25.0) or (s_mean < 60.0 and s_contrast >= 100.0)
        edge_stats[name] = {
            "mean": round(s_mean, 2),
            "dark_frac": round(s_dark_frac, 3),
            "contrast": round(s_contrast, 2),
            "intact": intact,
        }
        if not intact:
            missing_edges.append(name)

    if missing_edges:
        raise ValueError(
            f"USGS EROS frame appears pre-cropped on edge(s) {missing_edges}; "
            f"MicMac ReSampFid requires intact fiducial borders on all 4 sides ({path.name})."
        )

    return {
        "file": str(path),
        "width_px": w,
        "height_px": h,
        "aspect_ratio": round(aspect, 4),
        "interior_mean_luma": round(interior_mean, 2),
        "edges": edge_stats,
        "fiducials_intact": True,
    }
