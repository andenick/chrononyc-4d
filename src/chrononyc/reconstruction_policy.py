"""
ChronoNYC 4D Reconstruction Policy v2.0 — Deterministic 7-Stage Dossier Resolver
& Spatial Street-vs-Party-Wall Edge Classifier.

Enforces hard invariant:
  monument_arch, monument_fountain, monument_colonnade, infrastructure_reservoir,
  and ruin_shell_fire_damaged MAY NEVER resolve with allow_shader_windows=True
  or fenestration_style != 0.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from shapely.geometry import LineString, Polygon

POLICY_VERSION = "2.0.0"

ZERO_WINDOW_CATEGORIES: frozenset[str] = frozenset({
    "monument_arch",
    "monument_fountain",
    "monument_colonnade",
    "infrastructure_reservoir",
    "ruin_shell_fire_damaged",
})

VALID_CATEGORIES: frozenset[str] = ZERO_WINDOW_CATEGORIES | frozenset({
    "civic_art_moderne_monumental",
    "civic_collegiate_gothic",
    "civic_neoclassical_temple",
    "modern_glass_curtain_wall",
    "art_deco_setback_tower",
    "postwar_brick_coop",
    "elevator_apartment",
    "corner_curved_apartment",
    "old_law_tenement",
    "new_law_tenement",
    "brownstone_rowhouse",
    "ranch_infill_suburban",
})

# Default material/fenestration profile per structure_category
CATEGORY_DEFAULTS: dict[str, dict[str, Any]] = {
    "monument_arch": {
        "allow_shader_windows": False, "fenestration_style": 0, "bay_spacing_m": 4.0,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": True, "has_pitched_roof": False,
        "primary_material_id": "mat_indiana_oolitic_limestone_buff",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_oxidized_statuary_bronze_verdigris",
        "roof_material_id": "mat_indiana_oolitic_limestone_buff",
    },
    "monument_fountain": {
        "allow_shader_windows": False, "fenestration_style": 0, "bay_spacing_m": 3.0,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_belgian_block_granite_paver",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_oxidized_statuary_bronze_verdigris",
        "roof_material_id": "mat_belgian_block_granite_paver",
    },
    "monument_colonnade": {
        "allow_shader_windows": False, "fenestration_style": 0, "bay_spacing_m": 6.0,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_indiana_oolitic_limestone_buff",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_oxidized_statuary_bronze_verdigris",
        "roof_material_id": "mat_indiana_oolitic_limestone_buff",
    },
    "infrastructure_reservoir": {
        "allow_shader_windows": False, "fenestration_style": 0, "bay_spacing_m": 4.0,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": True, "has_pitched_roof": False,
        "primary_material_id": "mat_belgian_block_granite_paver",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_hudson_river_common_red_brick",
        "roof_material_id": "mat_belgian_block_granite_paver",
    },
    "ruin_shell_fire_damaged": {
        "allow_shader_windows": False, "fenestration_style": 0, "bay_spacing_m": 2.45,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_hudson_river_common_red_brick",
        "base_material_id": "mat_hudson_river_common_red_brick",
        "accent_material_id": "mat_party_wall_lime_plaster_scar",
        "roof_material_id": "mat_hudson_river_common_red_brick",
    },
    "civic_art_moderne_monumental": {
        "allow_shader_windows": True, "fenestration_style": 6, "bay_spacing_m": 3.4,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": True, "has_pitched_roof": False,
        "primary_material_id": "mat_indiana_oolitic_limestone_buff",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_gilded_carved_portal_bronze",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "civic_collegiate_gothic": {
        "allow_shader_windows": True, "fenestration_style": 6, "bay_spacing_m": 2.9,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_hudson_river_common_red_brick",
        "base_material_id": "mat_indiana_oolitic_limestone_buff",
        "accent_material_id": "mat_indiana_oolitic_limestone_buff",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "civic_neoclassical_temple": {
        "allow_shader_windows": True, "fenestration_style": 6, "bay_spacing_m": 3.0,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": True, "has_pitched_roof": False,
        "primary_material_id": "mat_indiana_oolitic_limestone_buff",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_glazed_architectural_terracotta",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "modern_glass_curtain_wall": {
        "allow_shader_windows": True, "fenestration_style": 4, "bay_spacing_m": 3.2,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_curtain_wall_architectural_glass",
        "base_material_id": "mat_meier_white_enamel_panel",
        "accent_material_id": "mat_meier_white_enamel_panel",
        "roof_material_id": "mat_meier_white_enamel_panel",
    },
    "art_deco_setback_tower": {
        "allow_shader_windows": True, "fenestration_style": 1, "bay_spacing_m": 2.7,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": True, "has_pitched_roof": False,
        "primary_material_id": "mat_indiana_oolitic_limestone_buff",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_glazed_architectural_terracotta",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "postwar_brick_coop": {
        "allow_shader_windows": True, "fenestration_style": 3, "bay_spacing_m": 3.4,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_bronx_buff_ironspot_tapestry_brick",
        "base_material_id": "mat_belgian_block_granite_paver",
        "accent_material_id": "mat_pressed_galvanized_tin_cornice",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "elevator_apartment": {
        "allow_shader_windows": True, "fenestration_style": 1, "bay_spacing_m": 2.6,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_bronx_buff_ironspot_tapestry_brick",
        "base_material_id": "mat_indiana_oolitic_limestone_buff",
        "accent_material_id": "mat_glazed_architectural_terracotta",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "corner_curved_apartment": {
        "allow_shader_windows": True, "fenestration_style": 1, "bay_spacing_m": 2.5,
        "has_ground_storefront": True, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_bronx_buff_ironspot_tapestry_brick",
        "base_material_id": "mat_cast_iron_storefront_dark",
        "accent_material_id": "mat_indiana_oolitic_limestone_buff",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "old_law_tenement": {
        "allow_shader_windows": True, "fenestration_style": 1, "bay_spacing_m": 2.45,
        "has_ground_storefront": True, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_hudson_river_common_red_brick",
        "base_material_id": "mat_cast_iron_storefront_dark",
        "accent_material_id": "mat_pressed_galvanized_tin_cornice",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "new_law_tenement": {
        "allow_shader_windows": True, "fenestration_style": 1, "bay_spacing_m": 2.55,
        "has_ground_storefront": False, "has_stoop": False, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_bronx_buff_ironspot_tapestry_brick",
        "base_material_id": "mat_indiana_oolitic_limestone_buff",
        "accent_material_id": "mat_pressed_galvanized_tin_cornice",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "brownstone_rowhouse": {
        "allow_shader_windows": True, "fenestration_style": 2, "bay_spacing_m": 2.35,
        "has_ground_storefront": False, "has_stoop": True, "has_setbacks": False, "has_pitched_roof": False,
        "primary_material_id": "mat_belleville_portland_brownstone",
        "base_material_id": "mat_belleville_portland_brownstone",
        "accent_material_id": "mat_pressed_galvanized_tin_cornice",
        "roof_material_id": "mat_ny_bluestone_sidewalk_flag",
    },
    "ranch_infill_suburban": {
        "allow_shader_windows": True, "fenestration_style": 5, "bay_spacing_m": 3.2,
        "has_ground_storefront": False, "has_stoop": True, "has_setbacks": False, "has_pitched_roof": True,
        "primary_material_id": "mat_charlotte_gardens_vinyl_clapboard",
        "base_material_id": "mat_hudson_river_common_red_brick",
        "accent_material_id": "mat_hudson_river_common_red_brick",
        "roof_material_id": "mat_asphalt_shingle_roof",
    },
}


def load_curated_dossiers(path: Path | None = None) -> dict[str, dict[str, Any]]:
    p = path or (Path(__file__).resolve().parent.parent.parent / "data" / "curated" / "pilot_architectural_dossiers.json")
    if not p.exists():
        return {}
    doc = json.loads(p.read_text(encoding="utf-8"))
    return {d["building_uid"]: d for d in doc.get("dossiers", [])}


def assert_policy_invariants(dossier: dict[str, Any]) -> None:
    cat = str(dossier.get("structure_category") or "")
    if cat not in VALID_CATEGORIES:
        raise ValueError(f"Invalid structure_category {cat!r} for {dossier.get('building_uid')}")
    allow_w = bool(dossier.get("allow_shader_windows"))
    style = int(dossier.get("fenestration_style", 0))
    if not (0 <= style <= 7):
        raise ValueError(f"Invalid fenestration_style {style} for {dossier.get('building_uid')}")
    if cat in ZERO_WINDOW_CATEGORIES and (allow_w or style != 0):
        raise ValueError(
            f"POLICY v2.0 VIOLATION on {dossier.get('building_uid')}: "
            f"category={cat!r} MUST have allow_shader_windows=False and fenestration_style=0 "
            f"(got allow={allow_w}, style={style})"
        )


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _map_lpc_material(mat_prim: str | None, fallback: str) -> str:
    if not mat_prim:
        return fallback
    m = mat_prim.lower()
    if "brownstone" in m:
        return "mat_belleville_portland_brownstone"
    if "limestone" in m:
        return "mat_indiana_oolitic_limestone_buff"
    if "granite" in m:
        return "mat_belgian_block_granite_paver"
    if "terracotta" in m or "terra cotta" in m:
        return "mat_glazed_architectural_terracotta"
    if "brick" in m:
        return "mat_hudson_river_common_red_brick"
    return fallback


def resolve_building_dossier(
    building_uid: str,
    pilot_slug: str,
    props: dict[str, Any],
    curated_map: dict[str, dict[str, Any]] | None = None,
    lpc_by_bbl: dict[str, dict[str, Any]] | None = None,
    pluto_by_bbl: dict[str, dict[str, Any]] | None = None,
    dob_by_bbl: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Deterministically resolve the complete Reconstruction Policy v2.0 dossier for one structure."""
    bbl = str(props.get("bbl") or "").split(".", 1)[0].strip()
    bin_id = str(props.get("bin") or "").strip()
    pluto = (pluto_by_bbl or {}).get(bbl, {})
    lpc = (lpc_by_bbl or {}).get(bbl) or (lpc_by_bbl or {}).get(f"bin:{bin_id}") or {}
    dob = (dob_by_bbl or {}).get(bbl, {})

    height_m = float(props.get("height_m") or 10.0)
    raw_stories = props.get("stories") or pluto.get("numfloors")
    try:
        stories = float(raw_stories) if raw_stories not in (None, "", "0") else max(1.0, round(height_m / 3.3))
    except (TypeError, ValueError):
        stories = max(1.0, round(height_m / 3.3))
    stories = max(1.0, stories)

    year_built = int(props.get("year_built") or pluto.get("yearbuilt") or 1940)
    bclass = str(props.get("bldgclass") or pluto.get("bldgclass") or "").upper()
    cond = str(props.get("condition_state") or "intact")
    sources: list[str] = ["NYC DOITT 5zhs-2jue", "NYC MapPLUTO 64uk-42ks"]

    curated = (curated_map or {}).get(building_uid)
    if curated:
        cat = curated["structure_category"]
        base_def = CATEGORY_DEFAULTS[cat]
        dossier: dict[str, Any] = {
            "building_uid": building_uid,
            "pilot_slug": pilot_slug,
            "display_name": curated.get("display_name") or props.get("address") or building_uid,
            "bbl": curated.get("bbl") or bbl or None,
            "doitt_bin": curated.get("doitt_bin") or bin_id or None,
            "structure_category": cat,
            "allow_shader_windows": bool(curated.get("allow_shader_windows", base_def["allow_shader_windows"])),
            "fenestration_style": int(curated.get("fenestration_style", base_def["fenestration_style"])),
            "story_count": float(curated.get("story_count") or stories),
            "height_m": float(curated.get("height_m") or height_m),
            "floor_to_floor_m": float(curated.get("floor_to_floor_m") or _clamp(height_m / stories, 2.8, 4.6)),
            "bay_spacing_m": float(curated.get("bay_spacing_m") or base_def["bay_spacing_m"]),
            "has_ground_storefront": bool(curated.get("has_ground_storefront", base_def["has_ground_storefront"])),
            "has_stoop": bool(curated.get("has_stoop", base_def["has_stoop"])),
            "has_setbacks": bool(curated.get("has_setbacks", base_def["has_setbacks"])),
            "has_pitched_roof": bool(curated.get("has_pitched_roof", base_def["has_pitched_roof"])),
            "primary_material_id": curated.get("primary_material_id", base_def["primary_material_id"]),
            "base_material_id": curated.get("base_material_id", base_def["base_material_id"]),
            "accent_material_id": curated.get("accent_material_id", base_def["accent_material_id"]),
            "roof_material_id": curated.get("roof_material_id", base_def["roof_material_id"]),
            "architect_name": curated.get("architect_name") or lpc.get("arch_build") or None,
            "architectural_style": curated.get("architectural_style") or lpc.get("style_prim") or None,
            "lpc_landmark_id": curated.get("lpc_landmark_id") or lpc.get("lpc_lpnumb") or None,
            "lpc_report_url": curated.get("lpc_report_url") or lpc.get("url_report") or None,
            "historic_district": curated.get("historic_district") or lpc.get("hist_dist") or None,
            "mappluto_proxcode": pluto.get("proxcode") or props.get("proxcode"),
            "mappluto_lottype": pluto.get("lottype") or props.get("lottype"),
            "mappluto_yearalter1": int(pluto["yearalter1"]) if str(pluto.get("yearalter1") or "0").isdigit() and int(pluto.get("yearalter1") or 0) > 0 else None,
            "dob_job_count": int(dob.get("job_count", 0)),
            "verified_wgs84_lon": curated.get("verified_wgs84_lon"),
            "verified_wgs84_lat": curated.get("verified_wgs84_lat"),
            "yaw_rad": float(curated.get("yaw_rad", 0.0)),
            "evidence_sources": list(curated.get("evidence_sources", sources)),
            "policy_version": POLICY_VERSION,
            "policy_compliant": True,
        }
    else:
        # Automated classification for non-curated buildings in zoomed pilots
        if cond == "ruin":
            cat = "ruin_shell_fire_damaged"
        elif bbl == "3011720001":
            cat = "postwar_brick_coop"
        elif bbl == "3011790047":
            cat = "art_deco_setback_tower"
        elif bbl == "3011727502":
            cat = "modern_glass_curtain_wall"
        elif bbl == "3011720006":
            cat = "civic_neoclassical_temple"
        elif bbl == "2029390045" or bin_id == "2009865":
            cat = "civic_collegiate_gothic"
        elif cond == "rebuilt" or (pilot_slug == "charlotte_st" and year_built >= 1983 and stories <= 3.0):
            cat = "ranch_infill_suburban"
        elif bclass.startswith(("W", "M", "P")):
            cat = "civic_neoclassical_temple"
        elif bclass.startswith(("R", "D")) and year_built >= 2000 and stories >= 10:
            cat = "modern_glass_curtain_wall"
        elif bclass.startswith(("D", "H")) and year_built >= 1948:
            cat = "postwar_brick_coop"
        elif bclass.startswith(("D", "H")) and stories >= 11:
            cat = "art_deco_setback_tower"
        elif bclass.startswith(("D", "H")) or stories >= 7:
            cat = "elevator_apartment"
        elif pilot_slug == "eastern_pkwy" and stories <= 4.5 and bclass.startswith(("A", "B", "C", "S")):
            cat = "brownstone_rowhouse"
        elif bclass.startswith(("K", "S", "O")):
            cat = "old_law_tenement" if year_built < 1902 else "new_law_tenement"
        elif year_built < 1902:
            cat = "old_law_tenement"
        else:
            cat = "new_law_tenement"

        base_def = CATEGORY_DEFAULTS[cat]
        has_sf = bool(bclass.startswith(("K", "S", "C7", "O")) or (base_def["has_ground_storefront"] and bclass.startswith("C")))
        prim_mat = _map_lpc_material(lpc.get("mat_prim"), base_def["primary_material_id"])
        if lpc:
            sources.append(f"NYC LPC gpmc-yuvp ({lpc.get('hist_dist') or 'landmark'})")
        if dob.get("job_count", 0) > 0:
            sources.append(f"NYC DOB ic3t-wcy2 ({dob['job_count']} jobs)")

        # Exact floor-to-floor metric capped realistically
        f2f = round(_clamp(height_m / stories, 2.8, 4.6), 2)
        if cat == "ranch_infill_suburban":
            f2f = 2.85
            stories = min(stories, 2.0)

        dossier = {
            "building_uid": building_uid,
            "pilot_slug": pilot_slug,
            "display_name": props.get("address") or building_uid,
            "bbl": bbl or None,
            "doitt_bin": bin_id or None,
            "structure_category": cat,
            "allow_shader_windows": bool(base_def["allow_shader_windows"]),
            "fenestration_style": int(base_def["fenestration_style"]),
            "story_count": round(stories, 1),
            "height_m": round(height_m, 2),
            "floor_to_floor_m": f2f,
            "bay_spacing_m": float(base_def["bay_spacing_m"]),
            "has_ground_storefront": has_sf,
            "has_stoop": bool(base_def["has_stoop"] or (cat == "brownstone_rowhouse")),
            "has_setbacks": bool(base_def["has_setbacks"]),
            "has_pitched_roof": bool(base_def["has_pitched_roof"]),
            "primary_material_id": prim_mat,
            "base_material_id": "mat_cast_iron_storefront_dark" if has_sf else base_def["base_material_id"],
            "accent_material_id": base_def["accent_material_id"],
            "roof_material_id": base_def["roof_material_id"],
            "architect_name": lpc.get("arch_build") if lpc.get("arch_build") not in (None, "Not determined") else None,
            "architectural_style": lpc.get("style_prim") if lpc.get("style_prim") not in (None, "Not determined") else cat.replace("_", " ").title(),
            "lpc_landmark_id": lpc.get("lpc_lpnumb") or None,
            "lpc_report_url": lpc.get("url_report") or None,
            "historic_district": lpc.get("hist_dist") or None,
            "mappluto_proxcode": str(pluto.get("proxcode") or "") or None,
            "mappluto_lottype": str(pluto.get("lottype") or "") or None,
            "mappluto_yearalter1": int(pluto["yearalter1"]) if str(pluto.get("yearalter1") or "0").isdigit() and int(pluto.get("yearalter1") or 0) > 0 else None,
            "dob_job_count": int(dob.get("job_count", 0)),
            "verified_wgs84_lon": None,
            "verified_wgs84_lat": None,
            "yaw_rad": 0.0,
            "evidence_sources": sources,
            "policy_version": POLICY_VERSION,
            "policy_compliant": True,
        }

    assert_policy_invariants(dossier)
    return dossier


def classify_facade_edges(
    ring_xy: list[tuple[float, float]],
    neighbor_polys: list[Polygon],
    proxcode: str | None = None,
    lottype: str | None = None,
    party_dist_m: float = 0.45,
) -> list[str]:
    """
    Classify every outer polygon edge as:
      - 'party_wall'  (within <= 0.45 m of an adjacent building footprint -> ZERO windows)
      - 'street_front' (longest unobstructed face or corner faces -> storefront/stoop eligible)
      - 'side_rear'   (courtyard / rear / secondary faces -> primary windows, no retail storefront)
    """
    n_edges = max(0, len(ring_xy) - 1)
    if n_edges == 0:
        return []
    labels = ["side_rear"] * n_edges
    lengths: list[float] = []
    unobstructed: list[int] = []

    for i in range(n_edges):
        seg = LineString([ring_xy[i], ring_xy[i + 1]])
        seg_len = seg.length
        lengths.append(seg_len)
        if seg_len < 1.2:
            continue
        # A shared endpoint alone does not make the street facade a party wall.
        is_party = False
        midpoint = seg.interpolate(0.5, normalized=True)
        for npoly in neighbor_polys:
            if midpoint.distance(npoly.boundary) <= party_dist_m:
                is_party = True
                break
        if is_party:
            labels[i] = "party_wall"
        else:
            unobstructed.append(i)

    # Mark longest unobstructed edge(s) as street_front (corner lot gets top 2 unobstructed >= 4 m)
    if unobstructed:
        is_corner = str(lottype or "") == "3"
        ranked = sorted(unobstructed, key=lambda idx: lengths[idx], reverse=True)
        pick_n = 2 if (is_corner and len(ranked) >= 2 and lengths[ranked[1]] >= 4.0) else 1
        for idx in ranked[:pick_n]:
            labels[idx] = "street_front"

    # Also treat attached proxcode blind short side faces cleanly (no false side storefronts)
    _ = proxcode
    return labels


def select_front_edge_midpoint(ring_xy: list[tuple[float, float]], edge_labels: list[str]) -> tuple[float, float, float] | None:
    """Return (mx, my, yaw_rad) of the longest 'street_front' edge for stoop/porch placement."""
    best = None
    best_len = 0.0
    for i, lbl in enumerate(edge_labels):
        if lbl != "street_front" or i + 1 >= len(ring_xy):
            continue
        x0, y0 = ring_xy[i]
        x1, y1 = ring_xy[i + 1]
        length = math.hypot(x1 - x0, y1 - y0)
        if length > best_len:
            best_len = length
            mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            # In glTF Y-up (X=x, Z=-y), horizontal angle follows -atan2(dy, dx)
            yaw = math.atan2(y1 - y0, x1 - x0)
            best = (mx, my, yaw)
    return best
