#!/usr/bin/env python3
"""
Compile Firewall-Verified Dual-Slice OGC 3D Tiles 1.1 Packages from Live Ingested NYC Data (Sprint 4).

Outputs:
  - r2_dist/pilot_zone_a_charlotte_st/{tileset.json, manifest.json, meshes/*.glb}
  - r2_dist/pilot_zone_b_eastern_pkwy/{tileset.json, manifest.json, meshes/*.glb}
Mirrors compact web assets into viewer/public/{tilesets,orthos,data,labs}/.
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

import numpy as np
from pyproj import Transformer

from chrononyc.dual_slice_pipeline import PILOT_ZONES, curated_historical_states
from chrononyc.edtf_parser import parse_edtf
from chrononyc.license_firewall import evaluate_asset_export
from chrononyc.procedural_glb import build_footprint_polygon_glb
from chrononyc.tileset_packager import wgs84_to_ecef_enu_transform

FTUS_TO_M = 1200.0 / 3937.0
MAX_LIVE_BUILDINGS_PER_PILOT = 180


def _geodetic_to_enu_projector(origin_lon: float, origin_lat: float, origin_h_ellip: float):
    """Exact WGS84 geodetic -> local tangent ENU (meters) via EPSG:4978."""
    t_4979_to_4978 = Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)
    x0, y0, z0 = t_4979_to_4978.transform(origin_lon, origin_lat, origin_h_ellip)
    lon_r, lat_r = math.radians(origin_lon), math.radians(origin_lat)
    sl, cl = math.sin(lat_r), math.cos(lat_r)
    so, co = math.sin(lon_r), math.cos(lon_r)
    east_u = np.array([-so, co, 0.0])
    north_u = np.array([-sl * co, -sl * so, cl])
    up_u = np.array([cl * co, cl * so, sl])
    origin_vec = np.array([x0, y0, z0])

    def project_lonlat(lon: float, lat: float, h_ellip: float | None = None) -> tuple[float, float, float]:
        h = origin_h_ellip if h_ellip is None else h_ellip
        X, Y, Z = t_4979_to_4978.transform(lon, lat, h)
        d = np.array([X, Y, Z]) - origin_vec
        return float(d @ east_u), float(d @ north_u), float(d @ up_u)

    return project_lonlat


def _extract_outer_ring_lonlat(geom: dict[str, Any]) -> list[tuple[float, float]]:
    gtype = geom.get("type")
    coords = geom.get("coordinates") or []
    if gtype == "Polygon" and coords:
        return [(float(p[0]), float(p[1])) for p in coords[0]]
    if gtype == "MultiPolygon" and coords:
        # Pick largest ring by vertex count / bbox area
        best = max(coords, key=lambda poly: len(poly[0]))
        return [(float(p[0]), float(p[1])) for p in best[0]]
    return []


def _compile_pilot(
    repo_root: Path,
    pilot_slug: str,
    r2_subdir: str,
    summary: dict[str, Any],
    curated_states: list[dict[str, Any]],
) -> dict[str, Any]:
    cfg = PILOT_ZONES[pilot_slug]
    p_info = summary["pilots"][pilot_slug]
    geojson_path = repo_root / "data" / "processed" / "tier_green_pd_cc" / f"{pilot_slug}_buildings.geojson"
    fc = json.loads(geojson_path.read_text(encoding="utf-8"))

    # Compute exact GEOID18 ellipsoidal anchor height via EPSG:2263+6360 -> EPSG:4979
    t_to_2263 = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
    t_comp_to_4979 = Transformer.from_crs("EPSG:2263+6360", "EPSG:4979", always_xy=True)
    e0, n0 = t_to_2263.transform(cfg.center_lon, cfg.center_lat)
    _, _, origin_h_ellip = t_comp_to_4979.transform(e0, n0, cfg.default_navd88_ft)
    project_ll = _geodetic_to_enu_projector(cfg.center_lon, cfg.center_lat, origin_h_ellip)

    out_dir = repo_root / "r2_dist" / r2_subdir
    meshes_dir = out_dir / "meshes"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    meshes_dir.mkdir(parents=True, exist_ok=True)

    # Sort so showcase blocks come first, then nearest to pilot centroid
    def _sort_key(feat: dict[str, Any]) -> tuple[int, float]:
        p = feat["properties"]
        ring = _extract_outer_ring_lonlat(feat["geometry"])
        if not ring:
            return (1, 1e9)
        cx = sum(pt[0] for pt in ring) / len(ring)
        cy = sum(pt[1] for pt in ring) / len(ring)
        dist = math.hypot((cx - cfg.center_lon) * 85000.0, (cy - cfg.center_lat) * 111000.0)
        return (0 if p.get("is_showcase_block") else 1, dist)

    selected_feats = sorted(fc["features"], key=_sort_key)[:MAX_LIVE_BUILDINGS_PER_PILOT]

    children = []
    max_extent = 120.0
    total_glb_bytes = 0
    built_count = 0

    def add_feature_tile(
        uid: str,
        ring_ll: list[tuple[float, float]],
        height_m: float,
        condition_state: str,
        edtf_span: str,
        epistemic_tier: int,
        surface_tiers: dict[str, int],
        license_tier: str,
        narrative: str,
        extra_meta: dict[str, Any],
    ) -> None:
        nonlocal max_extent, total_glb_bytes, built_count
        fw = evaluate_asset_export(license_tier, ["aliked", "sam2"], narrative)
        if not fw.export_allowed_public_tiles:
            raise PermissionError(f"Blocked by license firewall for {uid}: {fw.reason}")

        ring_enu = [(project_ll(lon, lat)[0], project_ll(lon, lat)[1]) for lon, lat in ring_ll]
        if len(ring_enu) < 4:
            return
        xs = [p[0] for p in ring_enu]
        ys = [p[1] for p in ring_enu]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        cx, cy = 0.5 * (xmin + xmax), 0.5 * (ymin + ymax)
        hx = max(0.5 * (xmax - xmin), 0.5)
        hy = max(0.5 * (ymax - ymin), 0.5)
        hz = max(0.5 * height_m, 0.75)

        out_glb = meshes_dir / f"{uid}.glb"
        try:
            build_footprint_polygon_glb(
                out_glb,
                ring_enu,
                height_m=height_m,
                condition_state=condition_state,
                surface_tiers=surface_tiers,
                base_y_m=0.0,
            )
        except ValueError:
            return

        total_glb_bytes += out_glb.stat().st_size
        built_count += 1
        max_extent = max(max_extent, abs(xmin), abs(xmax), abs(ymin), abs(ymax), height_m * 2.0)

        interval = parse_edtf(edtf_span)
        children.append({
            "boundingVolume": {
                "box": [round(cx, 3), round(cy, 3), round(hz, 3), round(hx, 3), 0.0, 0.0, 0.0, round(hy, 3), 0.0, 0.0, 0.0, round(hz, 3)]
            },
            "geometricError": 0.0,
            "refine": "ADD",
            "content": {"uri": f"meshes/{uid}.glb"},
            "extras": {
                "building_uid": uid,
                "condition_state": condition_state,
                "edtf_raw": interval.edtf_raw,
                "valid_from_iso": interval.earliest_possible.isoformat(),
                "valid_to_iso": interval.latest_possible.isoformat(),
                "pg_daterange_half_open": interval.pg_daterange_half_open,
                "epistemic_tier": epistemic_tier,
                "surface_epistemic_tiers": surface_tiers,
                "license_tier": license_tier,
                "export_allowed_public_tiles": True,
                "height_m": round(height_m, 2),
                "narrative": narrative,
                **extra_meta,
            },
        })

    # Live NYC Socrata footprints
    for feat in selected_feats:
        p = feat["properties"]
        ring = _extract_outer_ring_lonlat(feat["geometry"])
        yb = max(1850, min(2026, int(p.get("year_built") or 1940)))
        tier = int(p.get("epistemic_tier") or 2)
        add_feature_tile(
            uid=p["building_uid"],
            ring_ll=ring,
            height_m=float(p.get("height_m") or 10.0),
            condition_state=p.get("condition_state", "intact"),
            edtf_span=f"{yb}/2026-12",
            epistemic_tier=tier,
            surface_tiers={"street_facade": tier, "side_rear": max(tier, 2), "roof": tier},
            license_tier=p.get("license_tier", "open_gov_terms"),
            narrative=f"NYC Open Data footprint (BIN {p.get('bin') or 'n/a'}, built ~{yb}, Class {p.get('bldgclass') or 'n/a'}).",
            extra_meta={
                "bbl": p.get("bbl", ""),
                "bin": p.get("bin", ""),
                "block": p.get("block", ""),
                "address": p.get("address", ""),
                "bldgclass": p.get("bldgclass", ""),
                "year_built": yb,
                "stories": p.get("stories"),
                "is_curated_historical": False,
                "is_showcase_block": bool(p.get("is_showcase_block")),
            },
        )

    # Curated historical states (Charlotte 1924/1977/1985; Brooklyn Reservoir/Arch/Library)
    for st in curated_states:
        if st["paradata"].get("pilot_slug") != pilot_slug:
            continue
        ring = _extract_outer_ring_lonlat(st["geom"])
        add_feature_tile(
            uid=st["building_uid"],
            ring_ll=ring,
            height_m=float(st["height_m"]),
            condition_state=st["condition_state"],
            edtf_span=st["edtf_span"],
            epistemic_tier=int(st["epistemic_tier"]),
            surface_tiers=st["surface_epistemic_tiers"],
            license_tier=st["license_tier"],
            narrative=st["narrative_text"],
            extra_meta={
                "block": st["paradata"].get("block", ""),
                "address": st["paradata"].get("address", ""),
                "stories": st["stories"],
                "evidence_refs": st["paradata"].get("evidence_refs", []),
                "is_curated_historical": True,
                "is_showcase_block": True,
            },
        )

    tileset = {
        "asset": {
            "version": "1.1",
            "generator": "ChronoNYC-4D-TilesetPackager-0.5-DualSlice",
        },
        "geometricError": round(max_extent * 2.5, 2),
        "root": {
            "transform": [round(v, 8) for v in wgs84_to_ecef_enu_transform(cfg.center_lon, cfg.center_lat, origin_h_ellip)],
            "boundingVolume": {
                "box": [0.0, 0.0, round(max_extent * 0.25, 3), round(max_extent, 3), 0.0, 0.0, 0.0, round(max_extent, 3), 0.0, 0.0, 0.0, round(max_extent * 0.25, 3)]
            },
            "geometricError": round(max_extent * 0.5, 2),
            "refine": "ADD",
            "extras": {
                "anchor_slug": r2_subdir,
                "pilot_slug": pilot_slug,
                "crs": "EPSG:4978",
                "origin_wgs84": [cfg.center_lon, cfg.center_lat, round(origin_h_ellip, 3)],
                "origin_navd88_ft": cfg.default_navd88_ft,
                "vertical_datum_note": "Compound EPSG:2263+6360 -> EPSG:4978 via NOAA GEOID18 (us_noaa_g2018u0.tif)",
            },
            "children": children,
        },
    }

    tileset_path = out_dir / "tileset.json"
    tileset_path.write_text(json.dumps(tileset, indent=2) + "\n", encoding="utf-8")

    # Convert ortho bounds into local ENU meters for zero-jitter ground-plane draping in Three.js
    orthos_out = []
    for om in p_info["orthos"]:
        b = om["bounds_wgs84"]
        sw = project_ll(b["west"], b["south"])
        ne = project_ll(b["east"], b["north"])
        orthos_out.append({
            **om,
            "url": f"./orthos/{om['filename']}",
            "enu_rect": {
                "west_m": round(sw[0], 3),
                "south_m": round(sw[1], 3),
                "east_m": round(ne[0], 3),
                "north_m": round(ne[1], 3),
            },
        })

    # Sample historical camera frustum for projective shader demonstration
    if pilot_slug == "charlotte_st":
        frustum = {
            "id": "nara_jc_whsp_176392_proxy",
            "label": "Oct 5, 1977 — Charlotte St Presidential Inspection Frustum (NARA NAID 176392)",
            "license_tier": "public_domain_cc0",
            "year": 1977,
            "pos_enu_xyz": [-34.0, 26.0, 14.0],  # Three.js Y-up (X=East, Y=Up, Z=-North)
            "target_enu_xyz": [0.0, 8.0, 0.0],
            "fov_deg": 48.0,
            "aspect": 1.494,
            "principal_point_shift_xy": [0.04, -0.02],
        }
        era_presets = [
            {"year": 1924, "label": "1924 Pre-War", "ortho": 1924},
            {"year": 1940, "label": "1940 WPA Baseline", "ortho": 1951},
            {"year": 1951, "label": "1951 Post-War", "ortho": 1951},
            {"year": 1977, "label": "1977 Crisis Shells", "ortho": 1951},
            {"year": 1986, "label": "1986 Charlotte Gardens", "ortho": 1996},
            {"year": 2026, "label": "2026 Modern", "ortho": 1996},
        ]
    else:
        frustum = {
            "id": "bpl_gap_arch_1941_proxy",
            "label": "Feb 1, 1941 — Grand Army Plaza & Central Library Opening Frustum (Open Gov Proxy)",
            "license_tier": "open_gov_terms",
            "year": 1941,
            "pos_enu_xyz": [-85.0, 38.0, -70.0],
            "target_enu_xyz": [20.0, 10.0, 80.0],
            "fov_deg": 50.0,
            "aspect": 1.5,
            "principal_point_shift_xy": [0.0, 0.0],
        }
        era_presets = [
            {"year": 1856, "label": "1856 Reservoir", "ortho": 1924},
            {"year": 1892, "label": "1892 Soldiers' Arch", "ortho": 1924},
            {"year": 1924, "label": "1924 Ridge & Park", "ortho": 1924},
            {"year": 1941, "label": "1941 Central Library", "ortho": 1951},
            {"year": 1961, "label": "1961 35 Eastern Pkwy", "ortho": 1951},
            {"year": 2026, "label": "2026 Cultural Spine", "ortho": 1996},
        ]

    manifest = {
        "pilot_slug": pilot_slug,
        "r2_subdir": r2_subdir,
        "label": cfg.label,
        "center_wgs84": [cfg.center_lon, cfg.center_lat],
        "origin_h_ellipsoid_m": round(origin_h_ellip, 3),
        "origin_navd88_ft": cfg.default_navd88_ft,
        "tileset_url": f"./tilesets/{r2_subdir}/tileset.json",
        "geojson_url": f"./data/{pilot_slug}_buildings.geojson",
        "mesh_count": built_count,
        "total_glb_bytes": total_glb_bytes,
        "loc_pd_sanborn_count": p_info["loc_pd_sanborn_count"],
        "orthos": orthos_out,
        "era_presets": era_presets,
        "sample_frustum": frustum,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    summary_path = repo_root / "data" / "processed" / "tier_green_pd_cc" / "ingestion_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    states, _ = curated_historical_states()

    manifests = []
    for pilot_slug, r2_subdir in [
        ("charlotte_st", "pilot_zone_a_charlotte_st"),
        ("eastern_pkwy", "pilot_zone_b_eastern_pkwy"),
    ]:
        m = _compile_pilot(repo_root, pilot_slug, r2_subdir, summary, states)
        manifests.append(m)
        print(f"Compiled {r2_subdir}: {m['mesh_count']} .glb meshes ({m['total_glb_bytes']/1024:.1f} KB)")

    # Mirror compact assets into viewer/public/
    pub_dir = repo_root / "viewer" / "public"
    for sub in ("tilesets", "orthos", "data", "labs"):
        dst = pub_dir / sub
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True, exist_ok=True)

    for m in manifests:
        shutil.copytree(repo_root / "r2_dist" / m["r2_subdir"], pub_dir / "tilesets" / m["r2_subdir"])
        shutil.copy2(
            repo_root / "data" / "processed" / "tier_green_pd_cc" / f"{m['pilot_slug']}_buildings.geojson",
            pub_dir / "data" / f"{m['pilot_slug']}_buildings.geojson",
        )
        for om in m["orthos"]:
            shutil.copy2(
                repo_root / "data" / "processed" / "tier_green_pd_cc" / "orthos" / om["filename"],
                pub_dir / "orthos" / om["filename"],
            )

    for html in (repo_root / "web").glob("*.html"):
        shutil.copy2(html, pub_dir / "labs" / html.name)

    worker_src = repo_root / "viewer" / "node_modules" / "maplibre-gl" / "dist" / "maplibre-gl-worker.mjs"
    if worker_src.is_file():
        assets_dir = pub_dir / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(worker_src, assets_dir / "maplibre-gl-worker.mjs")

    (pub_dir / "data" / "pilots_manifest.json").write_text(
        json.dumps({"pilots": manifests, "nara_citations": summary["nara_citations"]}, indent=2) + "\n",
        encoding="utf-8",
    )
    print("Mirrored dual-slice tilesets, orthos, GeoJSONs, MapLibre worker, and Wave 5 HTML labs into viewer/public/")


if __name__ == "__main__":
    main()
