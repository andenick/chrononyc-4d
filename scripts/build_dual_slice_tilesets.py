#!/usr/bin/env python3
"""
Compile Firewall-Verified Dual-Slice OGC 3D Tiles 1.1 Packages (Sprints 4 -> 8 -> 10).

Upgrades:
  - 6 Parametric NYC Architectural Grammars + Coplanar <=0.15m Party-Wall Scars (LoD2.5)
  - 4 Clean-Room LoD3 Hero Landmarks (Central Library, Soldiers' & Sailors' Arch,
    Mount Prospect Reservoir & Tower, P.S. 061 Francisco Oller Bronx Block 2939 Lot 45)
  - Ornament & 6-Era Streetlight InstancedMesh anchor manifests
  - SHA-256 Incremental Leaf-Tile Hashes & Detail Readiness Summary
  - Preserves r2_dist/{pilot}/{terrain,maps} and viewer/public/data/{weather,iiif,trees}
  - Singular 1.1 content.uri for 3d-tiles-renderer@0.5.5 zero-warning streaming
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

import numpy as np
from pyproj import Transformer
from shapely.geometry import Polygon

from chrononyc.architectural_grammars import (
    build_lod25_building_glb,
    classify_nyc_grammar,
    detect_party_wall_edges,
)
from chrononyc.dual_slice_pipeline import PILOT_ZONES, curated_historical_states
from chrononyc.edtf_parser import parse_edtf
from chrononyc.hero_landmarks_lod3 import (
    build_central_library_lod3,
    build_mt_prospect_reservoir_lod3,
    build_ps61_bronx_lod3,
    build_soldiers_sailors_arch_lod3,
)
from chrononyc.incremental_tile_rebuilder import (
    compute_detail_readiness,
    rebuild_dirty_leaf_tiles,
)
from chrononyc.license_firewall import evaluate_asset_export
from chrononyc.tileset_packager import wgs84_to_ecef_enu_transform

MAX_LIVE_BUILDINGS_PER_PILOT = 180


def _geodetic_to_enu_projector(origin_lon: float, origin_lat: float, origin_h_ellip: float):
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
        best = max(coords, key=lambda poly: len(poly[0]))
        return [(float(p[0]), float(p[1])) for p in best[0]]
    return []


def _generate_streetlight_anchors(pilot_slug: str) -> list[dict[str, Any]]:
    """Curated ENU streetlamp positions (Three.js Y-up: X=East, Y=Up, Z=-North) along primary corridors."""
    lamps: list[dict[str, Any]] = []
    if pilot_slug == "charlotte_st":
        # Boston Rd corridor + Charlotte St + Crotona Park East promenade
        for i in range(-5, 6):
            lamps.append({"x": i * 32.0, "y": 0.0, "z": -18.0, "era_mask": "all"})
            lamps.append({"x": -35.0 + i * 26.0, "y": 0.0, "z": 12.0 + i * 8.0, "era_mask": "all"})
        for j in range(-3, 4):
            lamps.append({"x": 45.0, "y": 0.0, "z": j * 30.0, "era_mask": "all"})
    else:
        # Grand Army Plaza oval + Eastern Pkwy triple-allee + Flatbush Ave
        for i in range(12):
            ang = 2.0 * math.pi * i / 12.0
            lamps.append({"x": -125.0 + 48.0 * math.cos(ang), "y": 0.0, "z": -72.0 + 70.0 * math.sin(ang), "era_mask": "all"})
        for i in range(0, 8):
            lamps.append({"x": -55.0 + i * 38.0, "y": 0.0, "z": 58.0, "era_mask": "all"})
            lamps.append({"x": -55.0 + i * 38.0, "y": 0.0, "z": 86.0, "era_mask": "all"})
    return lamps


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

    t_to_2263 = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
    t_comp_to_4979 = Transformer.from_crs("EPSG:2263+6360", "EPSG:4979", always_xy=True)
    e0, n0 = t_to_2263.transform(cfg.center_lon, cfg.center_lat)
    _, _, origin_h_ellip = t_comp_to_4979.transform(e0, n0, cfg.default_navd88_ft)
    project_ll = _geodetic_to_enu_projector(cfg.center_lon, cfg.center_lat, origin_h_ellip)

    out_dir = repo_root / "r2_dist" / r2_subdir
    meshes_dir = out_dir / "meshes"
    meshes_dir.mkdir(parents=True, exist_ok=True)
    # Only rebuild meshes dir via incremental SHA-256 hashes (preserve terrain/ and maps/!)
    hashes_path = out_dir / "leaf_hashes.json"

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

    # Pre-project ENU polygons so coplanar party-wall adjacency (<=0.15m) can be detected
    proj_polys: list[tuple[str, Polygon]] = []
    for feat in selected_feats:
        ring = _extract_outer_ring_lonlat(feat["geometry"])
        if len(ring) >= 4:
            r_enu = [(project_ll(lon, lat)[0], project_ll(lon, lat)[1]) for lon, lat in ring]
            poly = Polygon(r_enu)
            if not poly.is_valid:
                poly = poly.buffer(0)
            if poly.geom_type == "Polygon":
                proj_polys.append((feat["properties"]["building_uid"], poly))

    build_records: list[dict[str, Any]] = []
    ornaments: dict[str, list[dict[str, Any]]] = {
        "fire_escapes": [],
        "water_towers": [],
        "stoops": [],
        "chimneys": [],
        "striped_awnings": [],
    }

    for feat in selected_feats:
        p = feat["properties"]
        if pilot_slug == "eastern_pkwy" and str(p.get("bbl") or "") == "3011830002":
            continue
        ring_ll = _extract_outer_ring_lonlat(feat["geometry"])
        ring_enu = [(project_ll(lon, lat)[0], project_ll(lon, lat)[1]) for lon, lat in ring_ll]
        if len(ring_enu) < 4:
            continue
        yb = max(1850, min(2026, int(p.get("year_built") or 1940)))
        tier = int(p.get("epistemic_tier") or 2)
        typology, mat_id, c_tier = classify_nyc_grammar(p)
        height_m = float(p.get("height_m") or 10.0)
        is_ps61 = str(p.get("bbl") or "") == "2029390045" or str(p.get("bin") or "") == "2009865"
        lod_target = "lod3_hero" if is_ps61 else "lod2_5_grammar"

        # Compute coplanar neighbor list for surviving corner buildings post-1973 in Charlotte St
        neighbors = [poly for uid, poly in proj_polys if uid != p["building_uid"]]
        # Mark party-wall scars on Bronx buildings surviving on showcase blocks in the 1973-1985 window
        is_scar_candidate = pilot_slug == "charlotte_st" and p["building_uid"] == "bldg_bx_b2966_2010278"
        pw_flags = detect_party_wall_edges(ring_enu, neighbors, max_dist_m=0.15, is_post_demolition_era=is_scar_candidate)

        build_records.append({
            "building_uid": p["building_uid"],
            "ring_enu": ring_enu,
            "height_m": height_m,
            "condition_state": p.get("condition_state", "intact"),
            "typology": typology,
            "material_id": mat_id,
            "color_epistemic_tier": c_tier,
            "lod_target": lod_target,
            "edtf_span": f"{yb}/2026-12",
            "epistemic_tier": tier,
            "surface_epistemic_tiers": {"street_facade": tier, "side_rear": max(tier, 2), "roof": tier},
            "license_tier": p.get("license_tier", "open_gov_terms"),
            "narrative": f"NYC Open Data footprint (BIN {p.get('bin') or 'n/a'}, built ~{yb}, {typology}, Class {p.get('bldgclass') or 'n/a'}).",
            "party_wall_flags": pw_flags,
            "hero_builder": "ps61_bronx" if is_ps61 else None,
            "extra_meta": {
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
        })

        # Emit instanced ornament anchor coordinates (Three.js Y-up: X=East, Y=Up, Z=-North)
        xs = [pt[0] for pt in ring_enu]
        ys = [pt[1] for pt in ring_enu]
        cx_enu, cy_enu = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
        front_x, front_y = ring_enu[0][0], ring_enu[0][1]
        dx_f = ring_enu[1][0] - front_x
        dy_f = ring_enu[1][1] - front_y
        yaw = -math.atan2(dy_f, dx_f)
        if typology in ("old_law_tenement", "new_law_tenement") and height_m >= 10.0:
            ornaments["fire_escapes"].append({"x": round(front_x + dx_f * 0.5, 2), "y": round(height_m * 0.45, 2), "z": round(-(front_y + dy_f * 0.5), 2), "yaw": round(yaw, 3), "scale_y": round(height_m * 0.72, 2), "edtf_start": yb, "edtf_end": 2026})
            if height_m >= 15.0:
                ornaments["striped_awnings"].append({"x": round(front_x + dx_f * 0.5, 2), "y": 3.2, "z": round(-(front_y + dy_f * 0.5), 2), "yaw": round(yaw, 3), "scale_y": 1.0, "edtf_start": yb, "edtf_end": 2026})
        if typology == "elevator_apartment" and height_m >= 18.0:
            ornaments["water_towers"].append({"x": round(cx_enu, 2), "y": round(height_m + 0.2, 2), "z": round(-cy_enu, 2), "yaw": 0.0, "scale_y": 1.0, "edtf_start": yb, "edtf_end": 2026})
        if typology == "brownstone_rowhouse":
            ornaments["stoops"].append({"x": round(front_x + dx_f * 0.5, 2), "y": 0.0, "z": round(-(front_y + dy_f * 0.5), 2), "yaw": round(yaw, 3), "scale_y": 1.0, "edtf_start": yb, "edtf_end": 2026})
        if height_m >= 8.0 and typology != "ranch_infill":
            ornaments["chimneys"].append({"x": round(cx_enu + 1.5, 2), "y": round(height_m + 0.1, 2), "z": round(-(cy_enu + 1.5), 2), "yaw": 0.0, "scale_y": 1.0, "edtf_start": yb, "edtf_end": 2026})

    # Curated historical states + LoD3 heroes
    hero_map = {
        "bldg_bk_central_library_1941": "central_library",
        "bldg_bk_gap_arch_1892": "gap_arch",
        "bldg_bk_mt_prospect_reservoir_1856": "mt_prospect_reservoir",
    }
    for st in curated_states:
        if st["paradata"].get("pilot_slug") != pilot_slug:
            continue
        ring_ll = _extract_outer_ring_lonlat(st["geom"])
        ring_enu = [(project_ll(lon, lat)[0], project_ll(lon, lat)[1]) for lon, lat in ring_ll]
        uid = st["building_uid"]
        hero_key = hero_map.get(uid)
        typ = "ruin_shell" if st["condition_state"] == "ruin" else ("ranch_infill" if st["condition_state"] == "rebuilt" and pilot_slug == "charlotte_st" else "civic_landmark" if hero_key else "new_law_tenement")
        mat = "mat_indiana_oolitic_limestone_buff" if hero_key in ("central_library", "gap_arch") else ("mat_belgian_block_granite_paver" if hero_key == "mt_prospect_reservoir" else ("mat_charlotte_gardens_vinyl_clapboard" if typ == "ranch_infill" else "mat_hudson_river_common_red_brick"))
        extra_meta = {
            "block": st["paradata"].get("block", ""),
            "address": st["paradata"].get("address", ""),
            "stories": st["stories"],
            "evidence_refs": st["paradata"].get("evidence_refs", []),
            "is_curated_historical": True,
            "is_showcase_block": True,
        }
        if uid == "bldg_bk_central_library_1941":
            extra_meta["bbl"] = "3011830002"
        build_records.append({
            "building_uid": uid,
            "ring_enu": ring_enu,
            "height_m": float(st["height_m"]),
            "condition_state": st["condition_state"],
            "typology": typ,
            "material_id": mat,
            "color_epistemic_tier": 1 if hero_key or st["condition_state"] in ("ruin", "rebuilt") else 2,
            "lod_target": "lod3_hero" if hero_key else "lod2_5_grammar",
            "edtf_span": st["edtf_span"],
            "epistemic_tier": int(st["epistemic_tier"]),
            "surface_epistemic_tiers": st["surface_epistemic_tiers"],
            "license_tier": st["license_tier"],
            "narrative": st["narrative_text"],
            "party_wall_flags": [],
            "hero_builder": hero_key,
            "extra_meta": extra_meta,
        })

    # Attach exact ENU centroid offset (X=East, Z=-North) to all LoD3 hero records (triggers dirty rebuild)
    for rec in build_records:
        if rec.get("hero_builder"):
            r_enu = rec["ring_enu"]
            xs_h = [pt[0] for pt in r_enu]
            ys_h = [pt[1] for pt in r_enu]
            cx_h = 0.5 * (min(xs_h) + max(xs_h))
            cy_h = 0.5 * (min(ys_h) + max(ys_h))
            rec["hero_offset_xz"] = [round(cx_h, 3), round(-cy_h, 3)]

    # Compile leaves incrementally via SHA-256 content hashes!
    def _compile_one(rec: dict[str, Any], out_glb: Path) -> Path:
        fw = evaluate_asset_export(rec["license_tier"], ["aliked", "sam2"], rec["narrative"])
        if not fw.export_allowed_public_tiles:
            raise PermissionError(f"Blocked by license firewall for {rec['building_uid']}: {fw.reason}")
        hb = rec.get("hero_builder")
        off_raw = rec.get("hero_offset_xz", (0.0, 0.0))
        off = (float(off_raw[0]), float(off_raw[1]))
        if hb == "central_library":
            return build_central_library_lod3(out_glb, offset_xz=off)
        if hb == "gap_arch":
            return build_soldiers_sailors_arch_lod3(out_glb, offset_xz=off)
        if hb == "mt_prospect_reservoir":
            return build_mt_prospect_reservoir_lod3(out_glb, offset_xz=off)
        if hb == "ps61_bronx":
            return build_ps61_bronx_lod3(out_glb, offset_xz=off)
        return build_lod25_building_glb(
            out_glb,
            rec["ring_enu"],
            height_m=rec["height_m"],
            condition_state=rec["condition_state"],
            typology=rec["typology"],
            material_id=rec["material_id"],
            surface_tiers=rec["surface_epistemic_tiers"],
            color_tier=rec["color_epistemic_tier"],
            soot_intensity=0.68 if rec["condition_state"] == "ruin" else (0.06 if rec["typology"] == "ranch_infill" else 0.16),
            party_wall_flags=rec["party_wall_flags"],
        )

    rebuild_stats = rebuild_dirty_leaf_tiles(build_records, hashes_path, meshes_dir, _compile_one)
    readiness = compute_detail_readiness(build_records)

    children = []
    max_extent = 120.0
    total_glb_bytes = 0
    built_count = 0
    for rec in build_records:
        uid = rec["building_uid"]
        out_glb = meshes_dir / f"{uid}.glb"
        if not out_glb.exists():
            continue
        ring_enu = rec["ring_enu"]
        xs = [pt[0] for pt in ring_enu]
        ys = [pt[1] for pt in ring_enu]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        cx, cy = 0.5 * (xmin + xmax), 0.5 * (ymin + ymax)
        hx = max(0.5 * (xmax - xmin), 0.5)
        hy = max(0.5 * (ymax - ymin), 0.5)
        hz = max(0.5 * rec["height_m"], 0.75)

        total_glb_bytes += out_glb.stat().st_size
        built_count += 1
        max_extent = max(max_extent, abs(xmin), abs(xmax), abs(ymin), abs(ymax), rec["height_m"] * 2.0)
        interval = parse_edtf(rec["edtf_span"])

        # Center LoD3 hero bounding box accurately on its footprint
        children.append({
            "boundingVolume": {
                "box": [round(cx, 3), round(cy, 3), round(hz, 3), round(hx, 3), 0.0, 0.0, 0.0, round(hy, 3), 0.0, 0.0, 0.0, round(hz, 3)]
            },
            "geometricError": 0.0,
            "refine": "ADD",
            "content": {"uri": f"meshes/{uid}.glb"},
            "extras": {
                "building_uid": uid,
                "condition_state": rec["condition_state"],
                "typology": rec["typology"],
                "lod_target": rec["lod_target"],
                "material_id": rec["material_id"],
                "color_epistemic_tier": rec["color_epistemic_tier"],
                "edtf_raw": interval.edtf_raw,
                "valid_from_iso": interval.earliest_possible.isoformat(),
                "valid_to_iso": interval.latest_possible.isoformat(),
                "pg_daterange_half_open": interval.pg_daterange_half_open,
                "epistemic_tier": rec["epistemic_tier"],
                "surface_epistemic_tiers": rec["surface_epistemic_tiers"],
                "license_tier": rec["license_tier"],
                "export_allowed_public_tiles": True,
                "height_m": round(rec["height_m"], 2),
                "narrative": rec["narrative"],
                "has_hero_geometry": bool(rec.get("hero_builder")),
                **rec["extra_meta"],
            },
        })

    # Write ornaments & streetlights JSONs
    (out_dir / "ornaments.json").write_text(json.dumps(ornaments, indent=2) + "\n", encoding="utf-8")
    lamps = _generate_streetlight_anchors(pilot_slug)
    (out_dir / "streetlights.json").write_text(json.dumps(lamps, indent=2) + "\n", encoding="utf-8")
    (out_dir / "detail_readiness_summary.json").write_text(json.dumps({"readiness": readiness, "rebuild": rebuild_stats}, indent=2) + "\n", encoding="utf-8")

    tileset = {
        "asset": {"version": "1.1", "generator": "ChronoNYC-4D-TilesetPackager-0.8-LoD25-Hero"},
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
    (out_dir / "tileset.json").write_text(json.dumps(tileset, indent=2) + "\n", encoding="utf-8")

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

    if pilot_slug == "charlotte_st":
        frustum = {
            "id": "nara_jc_whsp_176392_proxy",
            "label": "Oct 5, 1977 — Charlotte St Presidential Inspection Frustum (NARA NAID 176392)",
            "license_tier": "public_domain_cc0",
            "year": 1977,
            "pos_enu_xyz": [-34.0, 26.0, 14.0],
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
            {"year": 2026, "label": "2026 Modern", "ortho": 2024},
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
            {"year": 2026, "label": "2026 Cultural Spine", "ortho": 2024},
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
        "trees_url": f"./data/{pilot_slug}_trees.geojson",
        "terrain_meta_url": f"./terrain/{pilot_slug}/terrain_meta.json",
        "maps_manifest_url": f"./maps/{pilot_slug}/maps_manifest.json",
        "ornaments_url": f"./tilesets/{r2_subdir}/ornaments.json",
        "streetlights_url": f"./tilesets/{r2_subdir}/streetlights.json",
        "mesh_count": built_count,
        "total_glb_bytes": total_glb_bytes,
        "loc_pd_sanborn_count": p_info["loc_pd_sanborn_count"],
        "detail_readiness": readiness,
        "incremental_rebuild": rebuild_stats,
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
        print(
            f"Compiled {r2_subdir}: {m['mesh_count']} .glb meshes ({m['total_glb_bytes']/1024:.1f} KB), "
            f"rebuilt={m['incremental_rebuild']['rebuilt_count']} ({m['incremental_rebuild']['seconds_per_rebuilt_building']}s/bldg), "
            f"readiness={m['detail_readiness']}"
        )

    pub_dir = repo_root / "viewer" / "public"
    for sub in ("tilesets", "orthos", "labs"):
        dst = pub_dir / sub
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True, exist_ok=True)
    (pub_dir / "data").mkdir(parents=True, exist_ok=True)

    for m in manifests:
        dst_ts = pub_dir / "tilesets" / m["r2_subdir"]
        dst_ts.mkdir(parents=True, exist_ok=True)
        src_ts = repo_root / "r2_dist" / m["r2_subdir"]
        # Copy tileset files (skip duplicating terrain/maps under public/tilesets since viewer serves public/terrain & public/maps)
        for item in src_ts.iterdir():
            if item.name in ("terrain", "maps"):
                continue
            if item.is_dir():
                shutil.copytree(item, dst_ts / item.name)
            else:
                shutil.copy2(item, dst_ts / item.name)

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
    print("Mirrored LoD2.5/LoD3 tilesets, orthos, manifests, MapLibre worker & Wave 5 labs into viewer/public/")


if __name__ == "__main__":
    main()
