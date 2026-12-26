"""
OGC 3D Tiles 1.1 (`asset.version: "1.1"`) Hybrid Static-Spine + Per-Era Delta Packager (WS06 / ADR-006).
Computes exact WGS84 (lon, lat, h_ellipsoid_m) -> EPSG:4978 ECEF 4x4 column-major ENU root transforms,
enforces the WS09 Green-only license & defamation firewall before emitting public R2 assets,
and writes Cloudflare R2-ready `tileset.json` + `.glb` directory trees.
"""
from __future__ import annotations
import json
import math
import shutil
from dataclasses import dataclass
from pathlib import Path
from chrononyc.edtf_parser import parse_edtf
from chrononyc.license_firewall import evaluate_asset_export

WGS84_A = 6378137.0
WGS84_F = 1.0 / 298.257223563
WGS84_E2 = WGS84_F * (2.0 - WGS84_F)


def wgs84_to_ecef_enu_transform(lon_deg: float, lat_deg: float, h_ellipsoid_m: float) -> list[float]:
    """
    Compute a 16-element column-major 4x4 affine matrix mapping LOCAL_ENU (X=East, Y=North, Z=Up)
    in meters directly into WGS84 ECEF (`EPSG:4978`) per OGC 3D Tiles 1.1 specification.
    Note: In NYC, h_ellipsoid_m = h_NAVD88_m + geoid_undulation (~ -31.4 m via NOAA GEOID18).
    """
    lon = math.radians(lon_deg)
    lat = math.radians(lat_deg)
    sin_lat, cos_lat = math.sin(lat), math.cos(lat)
    sin_lon, cos_lon = math.sin(lon), math.cos(lon)

    n_rad = WGS84_A / math.sqrt(1.0 - WGS84_E2 * sin_lat * sin_lat)
    x0 = (n_rad + h_ellipsoid_m) * cos_lat * cos_lon
    y0 = (n_rad + h_ellipsoid_m) * cos_lat * sin_lon
    z0 = (n_rad * (1.0 - WGS84_E2) + h_ellipsoid_m) * sin_lat

    east = (-sin_lon, cos_lon, 0.0)
    north = (-sin_lat * cos_lon, -sin_lat * sin_lon, cos_lat)
    up = (cos_lat * cos_lon, cos_lat * sin_lon, sin_lat)

    return [
        east[0], east[1], east[2], 0.0,
        north[0], north[1], north[2], 0.0,
        up[0], up[1], up[2], 0.0,
        x0, y0, z0, 1.0,
    ]


@dataclass(frozen=True)
class TileFeatureInput:
    building_uid: str
    glb_source_path: Path
    edtf_span: str
    condition_state: str
    epistemic_tier: int
    surface_epistemic_tiers: dict[str, int]
    license_tier: str
    ml_components_used: list[str]
    narrative_text: str
    enu_offset_xyz: tuple[float, float, float]
    half_extents_xyz: tuple[float, float, float]


def compile_r2_3dtiles11_package(
    out_dir: Path,
    anchor_slug: str,
    origin_lon_deg: float,
    origin_lat_deg: float,
    origin_h_ellipsoid_m: float,
    features: list[TileFeatureInput],
) -> Path:
    """
    Compile an OGC 3D Tiles 1.1 tileset directory gated by the WS09 Green license firewall.
    Raises PermissionError if any feature violates Green public-export rules.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    meshes_dir = out_dir / "meshes"
    meshes_dir.mkdir(parents=True, exist_ok=True)

    children = []
    max_extent = 25.0

    for feat in features:
        fw = evaluate_asset_export(feat.license_tier, feat.ml_components_used, feat.narrative_text)
        if not fw.export_allowed_public_tiles:
            raise PermissionError(
                f"Public R2 export blocked for {feat.building_uid}: [{fw.tier.upper()}] {fw.reason}"
            )
        if not feat.glb_source_path.exists():
            raise FileNotFoundError(f"Missing .glb binary: {feat.glb_source_path}")

        interval = parse_edtf(feat.edtf_span)
        dest_name = f"{feat.building_uid}.glb"
        shutil.copy2(feat.glb_source_path, meshes_dir / dest_name)

        ox, oy, oz = feat.enu_offset_xyz
        hx, hy, hz = feat.half_extents_xyz
        max_extent = max(max_extent, abs(ox) + hx, abs(oy) + hy, abs(oz) + hz * 2)

        children.append({
            "boundingVolume": {
                "box": [ox, oy, oz + hz, hx, 0.0, 0.0, 0.0, hy, 0.0, 0.0, 0.0, hz]
            },
            "geometricError": 0.0,
            "refine": "ADD",
            "contents": [{"uri": f"meshes/{dest_name}"}],
            "extras": {
                "building_uid": feat.building_uid,
                "condition_state": feat.condition_state,
                "edtf_raw": interval.edtf_raw,
                "valid_from_iso": interval.earliest_possible.isoformat(),
                "valid_to_iso": interval.latest_possible.isoformat(),
                "pg_daterange_half_open": interval.pg_daterange_half_open,
                "epistemic_tier": feat.epistemic_tier,
                "surface_epistemic_tiers": feat.surface_epistemic_tiers,
                "license_tier": feat.license_tier,
                "export_allowed_public_tiles": True,
            },
        })

    tileset = {
        "asset": {
            "version": "1.1",
            "generator": "ChronoNYC-4D-TilesetPackager-0.5",
        },
        "geometricError": round(max_extent * 2.5, 2),
        "root": {
            "transform": [round(v, 8) for v in wgs84_to_ecef_enu_transform(origin_lon_deg, origin_lat_deg, origin_h_ellipsoid_m)],
            "boundingVolume": {
                "box": [0.0, 0.0, max_extent * 0.5, max_extent, 0.0, 0.0, 0.0, max_extent, 0.0, 0.0, 0.0, max_extent * 0.5]
            },
            "geometricError": round(max_extent * 0.6, 2),
            "refine": "ADD",
            "extras": {
                "anchor_slug": anchor_slug,
                "crs": "EPSG:4978",
                "vertical_datum_note": "Ellipsoidal height transformed via PROJ EPSG:2263+6360 -> EPSG:4978 (us_noaa_g2018u0.tif)",
            },
            "children": children,
        },
    }

    tileset_path = out_dir / "tileset.json"
    tileset_path.write_text(json.dumps(tileset, indent=2) + "\n", encoding="utf-8")
    return tileset_path
