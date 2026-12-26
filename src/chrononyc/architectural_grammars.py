"""
6 Parametric NYC Architectural Typology Grammars, Coplanar Party-Wall Scar Detection,
& Spec-Valid LoD2.5 Binary glTF 2.0 (.glb) Builder (Sprint 8 / ADR-015 / RT-09).

Encodes:
  - POSITION, NORMAL, TEXCOORD_0 (metric world-scale UVs for KTX2 PBR + Interior Mapping)
  - COLOR_0: London Charter T1-T4 Geometry Epistemic Tier RGB (backwards-compatible with Wave 4-5)
  - COLOR_1: (R=party_wall_scar_mask, G=(C_tier-1)/3, B=soot_intensity)
Supports:
  - 'old_law_tenement', 'new_law_tenement', 'brownstone_rowhouse', 'elevator_apartment'
    (distinguishing Art Deco 135 Eastern Pkwy Turner Towers from 1961 6-story postwar 35 Eastern Pkwy!),
    'ranch_infill' (HUD-3954 full brick-veneer basement + gable roof), 'ruin_shell' (hollow 0.40 m
    punched-window masonry <= 1,200 triangles/building), and 'civic_landmark'.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any

import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import triangulate

from chrononyc.procedural_glb import TIER_RGB

GRAMMAR_MATERIAL_MAP: dict[str, str] = {
    "old_law_tenement": "mat_hudson_river_common_red_brick",
    "new_law_tenement": "mat_bronx_buff_ironspot_tapestry_brick",
    "brownstone_rowhouse": "mat_belleville_portland_brownstone",
    "elevator_apartment_artdeco": "mat_indiana_oolitic_limestone_buff",
    "elevator_apartment_postwar": "mat_bronx_buff_ironspot_tapestry_brick",
    "ranch_infill": "mat_charlotte_gardens_vinyl_clapboard",
    "ruin_shell": "mat_hudson_river_common_red_brick",
    "civic_landmark": "mat_indiana_oolitic_limestone_buff",
}


def classify_nyc_grammar(props: dict[str, Any]) -> tuple[str, str, int]:
    """Return (typology, material_id, color_epistemic_tier) obeying all WS13/WS18 fixes."""
    bbl = str(props.get("bbl") or "")
    bin_id = str(props.get("bin") or "")
    cond = str(props.get("condition_state") or "intact")
    yb = int(props.get("year_built") or 1940)
    stories = float(props.get("stories") or 4.0)
    bclass = str(props.get("bldgclass") or "").upper()
    slug = str(props.get("pilot_slug") or "charlotte_st")

    if cond == "ruin":
        return "ruin_shell", "mat_hudson_river_common_red_brick", 1
    if bbl == "3011720001":
        # Adversarial Correction: 35 Eastern Pkwy is postwar 1961 6-story co-op (NOT Art Deco Grammar 4)
        return "elevator_apartment", "mat_bronx_buff_ironspot_tapestry_brick", 1
    if bbl == "3011790047":
        # Turner Towers: 135 Eastern Pkwy (1926-27, 15 fl, Sugarman & Berger Art Deco/limestone)
        return "elevator_apartment", "mat_indiana_oolitic_limestone_buff", 1
    if bbl == "2029390045" or bin_id == "2009865":
        return "civic_landmark", "mat_hudson_river_common_red_brick", 1
    if cond == "rebuilt" or (slug == "charlotte_st" and yb >= 1983 and stories <= 3.0):
        return "ranch_infill", "mat_charlotte_gardens_vinyl_clapboard", 1
    if bclass.startswith(("W", "M", "Q", "P", "Y")) or props.get("building_uid", "").startswith("bldg_bk_central_"):
        return "civic_landmark", "mat_indiana_oolitic_limestone_buff", 1
    if stories >= 8.0 or bclass.startswith(("D", "H")):
        mat = "mat_indiana_oolitic_limestone_buff" if yb < 1945 else "mat_bronx_buff_ironspot_tapestry_brick"
        return "elevator_apartment", mat, 2 if yb < 1945 else 3
    if slug == "eastern_pkwy" and stories <= 4.5 and bclass.startswith(("A", "B", "C")):
        return "brownstone_rowhouse", "mat_belleville_portland_brownstone", 1 if yb < 1915 else 2
    if yb < 1902:
        return "old_law_tenement", "mat_hudson_river_common_red_brick", 2
    return "new_law_tenement", "mat_bronx_buff_ironspot_tapestry_brick", 3


def detect_party_wall_edges(
    ring_xy: list[tuple[float, float]],
    neighbor_polys: list[Polygon],
    max_dist_m: float = 0.15,
    is_post_demolition_era: bool = False,
) -> list[bool]:
    """
    RT-09 Party-Wall Scar Rule: mark blind wall segments whose coplanar distance to an
    adjacent (or demolished prior) building footprint is <= 0.15 m.
    """
    n_edges = len(ring_xy) - 1
    flags = [False] * max(0, n_edges)
    if not is_post_demolition_era or not neighbor_polys:
        return flags
    for i in range(n_edges):
        seg = LineString([ring_xy[i], ring_xy[i + 1]])
        if seg.length < 2.0:
            continue
        for npoly in neighbor_polys:
            if seg.distance(npoly.boundary) <= max_dist_m:
                flags[i] = True
                break
    return flags


class GlbMeshBuilder:
    """Clean helper emitting glTF 2.0 (.glb) with POSITION, NORMAL, TEXCOORD_0, COLOR_0, COLOR_1."""

    def __init__(self) -> None:
        self.positions: list[tuple[float, float, float]] = []
        self.normals: list[tuple[float, float, float]] = []
        self.uvs: list[tuple[float, float]] = []
        self.color0: list[tuple[float, float, float]] = []
        self.color1: list[tuple[float, float, float]] = []
        self.indices: list[int] = []

    @property
    def triangle_count(self) -> int:
        return len(self.indices) // 3

    def add_quad(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
        u0: float, v0: float, u1: float, v1: float,
        t_tier: int,
        c_tier: int = 3,
        party_wall: float = 0.0,
        soot: float = 0.15,
    ) -> None:
        va, vb, vc = np.array(p0), np.array(p1), np.array(p2)
        n = np.cross(vb - va, vc - va)
        norm = float(np.linalg.norm(n))
        nt = tuple((n / norm).tolist()) if norm > 1e-9 else (0.0, 1.0, 0.0)
        c0 = TIER_RGB.get(t_tier, TIER_RGB[3])
        c1 = (float(party_wall), float(max(0, min(3, c_tier - 1))) / 3.0, float(max(0.0, min(1.0, soot))))
        base = len(self.positions)
        self.positions.extend([p0, p1, p2, p3])
        self.normals.extend([nt, nt, nt, nt])
        self.uvs.extend([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        self.color0.extend([c0, c0, c0, c0])
        self.color1.extend([c1, c1, c1, c1])
        self.indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def add_tri(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        uv0: tuple[float, float],
        uv1: tuple[float, float],
        uv2: tuple[float, float],
        t_tier: int,
        c_tier: int = 3,
        party_wall: float = 0.0,
        soot: float = 0.15,
    ) -> None:
        va, vb, vc = np.array(p0), np.array(p1), np.array(p2)
        n = np.cross(vb - va, vc - va)
        norm = float(np.linalg.norm(n))
        nt = tuple((n / norm).tolist()) if norm > 1e-9 else (0.0, 1.0, 0.0)
        c0 = TIER_RGB.get(t_tier, TIER_RGB[3])
        c1 = (float(party_wall), float(max(0, min(3, c_tier - 1))) / 3.0, float(max(0.0, min(1.0, soot))))
        base = len(self.positions)
        self.positions.extend([p0, p1, p2])
        self.normals.extend([nt, nt, nt])
        self.uvs.extend([uv0, uv1, uv2])
        self.color0.extend([c0, c0, c0])
        self.color1.extend([c1, c1, c1])
        self.indices.extend([base, base + 1, base + 2])

    def add_box(
        self,
        xmin: float, xmax: float, zmin: float, zmax: float,
        y0: float, y1: float,
        t_tier: int, c_tier: int = 3, soot: float = 0.15, uv_scale: float = 0.25,
        include_roof: bool = True,
    ) -> None:
        w = (xmax - xmin) * uv_scale
        d = (zmax - zmin) * uv_scale
        h = (y1 - y0) * uv_scale
        self.add_quad((xmin, y0, zmax), (xmax, y0, zmax), (xmax, y1, zmax), (xmin, y1, zmax), 0, 0, w, h, t_tier, c_tier, 0.0, soot)
        self.add_quad((xmax, y0, zmin), (xmin, y0, zmin), (xmin, y1, zmin), (xmax, y1, zmin), 0, 0, w, h, t_tier, c_tier, 0.0, soot)
        self.add_quad((xmax, y0, zmax), (xmax, y0, zmin), (xmax, y1, zmin), (xmax, y1, zmax), 0, 0, d, h, t_tier, c_tier, 0.0, soot)
        self.add_quad((xmin, y0, zmin), (xmin, y0, zmax), (xmin, y1, zmax), (xmin, y1, zmin), 0, 0, d, h, t_tier, c_tier, 0.0, soot)
        if include_roof:
            self.add_quad((xmin, y1, zmax), (xmax, y1, zmax), (xmax, y1, zmin), (xmin, y1, zmin), 0, 0, w, d, t_tier, c_tier, 0.0, soot)

    def write_glb(
        self,
        out_path: Path,
        material_id: str,
        extras: dict[str, Any] | None = None,
        offset_xz: tuple[float, float] = (0.0, 0.0),
    ) -> Path:
        pos_arr = np.asarray(self.positions, dtype=np.float32)
        if offset_xz != (0.0, 0.0):
            pos_arr[:, 0] += float(offset_xz[0])
            pos_arr[:, 2] += float(offset_xz[1])
        nrm_arr = np.asarray(self.normals, dtype=np.float32)
        uv_arr = np.asarray(self.uvs, dtype=np.float32)
        c0_arr = np.asarray(self.color0, dtype=np.float32)
        c1_arr = np.asarray(self.color1, dtype=np.float32)
        use_u32 = len(self.positions) >= 65535
        idx_arr = np.asarray(self.indices, dtype=np.uint32 if use_u32 else np.uint16)

        def _pad4(b: bytes) -> bytes:
            rem = len(b) % 4
            return b + (b"\x00" * (4 - rem) if rem else b"")

        p_b = _pad4(pos_arr.tobytes())
        n_b = _pad4(nrm_arr.tobytes())
        u_b = _pad4(uv_arr.tobytes())
        c0_b = _pad4(c0_arr.tobytes())
        c1_b = _pad4(c1_arr.tobytes())
        i_b = _pad4(idx_arr.tobytes())
        bin_blob = p_b + n_b + u_b + c0_b + c1_b + i_b

        off_p = 0
        off_n = off_p + len(p_b)
        off_u = off_n + len(n_b)
        off_c0 = off_u + len(u_b)
        off_c1 = off_c0 + len(c0_b)
        off_i = off_c1 + len(c1_b)

        p_min = pos_arr.min(axis=0).tolist()
        p_max = pos_arr.max(axis=0).tolist()

        gltf = {
            "asset": {
                "version": "2.0",
                "generator": "ChronoNYC-4D-LoD25-Grammar-0.8",
                "extras": {"material_id": material_id, **(extras or {})},
            },
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0}],
            "materials": [
                {
                    "name": material_id,
                    "pbrMetallicRoughness": {"baseColorFactor": [1.0, 1.0, 1.0, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.85},
                }
            ],
            "meshes": [
                {
                    "primitives": [
                        {
                            "attributes": {
                                "POSITION": 0,
                                "NORMAL": 1,
                                "TEXCOORD_0": 2,
                                "COLOR_0": 3,
                                "COLOR_1": 4,
                            },
                            "indices": 5,
                            "material": 0,
                        }
                    ]
                }
            ],
            "buffers": [{"byteLength": len(bin_blob)}],
            "bufferViews": [
                {"buffer": 0, "byteOffset": off_p, "byteLength": len(pos_arr.tobytes()), "target": 34962},
                {"buffer": 0, "byteOffset": off_n, "byteLength": len(nrm_arr.tobytes()), "target": 34962},
                {"buffer": 0, "byteOffset": off_u, "byteLength": len(uv_arr.tobytes()), "target": 34962},
                {"buffer": 0, "byteOffset": off_c0, "byteLength": len(c0_arr.tobytes()), "target": 34962},
                {"buffer": 0, "byteOffset": off_c1, "byteLength": len(c1_arr.tobytes()), "target": 34962},
                {"buffer": 0, "byteOffset": off_i, "byteLength": len(idx_arr.tobytes()), "target": 34963},
            ],
            "accessors": [
                {"bufferView": 0, "componentType": 5126, "count": len(pos_arr), "type": "VEC3", "min": p_min, "max": p_max},
                {"bufferView": 1, "componentType": 5126, "count": len(nrm_arr), "type": "VEC3"},
                {"bufferView": 2, "componentType": 5126, "count": len(uv_arr), "type": "VEC2"},
                {"bufferView": 3, "componentType": 5126, "count": len(c0_arr), "type": "VEC3"},
                {"bufferView": 4, "componentType": 5126, "count": len(c1_arr), "type": "VEC3"},
                {"bufferView": 5, "componentType": 5125 if use_u32 else 5123, "count": len(idx_arr), "type": "SCALAR"},
            ],
        }
        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        json_pad = (4 - (len(json_bytes) % 4)) % 4
        json_bytes += b" " * json_pad
        total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("wb") as fh:
            fh.write(struct.pack("<III", 0x46546C67, 2, total_len))
            fh.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
            fh.write(json_bytes)
            fh.write(struct.pack("<II", len(bin_blob), 0x004E4942))
            fh.write(bin_blob)
        return out_path


def _ensure_ccw(ring_xy: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if ring_xy[0] != ring_xy[-1]:
        ring_xy = ring_xy + [ring_xy[0]]
    area = 0.0
    for i in range(len(ring_xy) - 1):
        x1, y1 = ring_xy[i]
        x2, y2 = ring_xy[i + 1]
        area += (x1 * y2 - x2 * y1)
    if area < 0:
        return list(reversed(ring_xy))
    return ring_xy


def build_lod25_building_glb(
    out_path: Path,
    ring_xy_m: list[tuple[float, float]],
    height_m: float,
    condition_state: str,
    typology: str,
    material_id: str,
    surface_tiers: dict[str, int] | None = None,
    color_tier: int = 3,
    soot_intensity: float = 0.14,
    party_wall_flags: list[bool] | None = None,
) -> Path:
    """
    Build expressive LoD2.5 glTF 2.0 (.glb) in glTF Y-up coordinates (X=East, Y=Up, Z=-North):
      - Intact tenements/rowhouses/apartments: plinth base + metric-UV walls + overhanging cornice parapet + bulkhead
      - Ruin shell: hollow 0.40 m perimeter walls with real punched window bays (<=1,200 triangles) + rubble mound
      - Charlotte Gardens raised ranch: HUD-3954 full brick-veneer basement + gable roof
    """
    tiers = surface_tiers or {"street_facade": 2, "side_rear": 3, "roof": 2}
    ft = int(tiers.get("street_facade", 2))
    st = int(tiers.get("side_rear", 3))
    rt = int(tiers.get("roof", 2))

    ring = _ensure_ccw([(float(x), float(y)) for x, y in ring_xy_m])
    poly = Polygon(ring)
    if not poly.is_valid:
        poly = poly.buffer(0)
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        ring = _ensure_ccw(list(poly.exterior.coords))

    mb = GlbMeshBuilder()
    cx, cy = poly.centroid.x, poly.centroid.y
    n_edges = len(ring) - 1

    def to_3d(x: float, y: float, h: float) -> tuple[float, float, float]:
        return (x, h, -y)

    if condition_state == "ruin" or typology == "ruin_shell":
        # Punched-window hollow 0.40 m masonry shell (capped well under 1,200 triangles)
        t = 0.40
        inner_poly = poly.buffer(-t)
        inner_ring = list(inner_poly.exterior.coords) if (not inner_poly.is_empty and inner_poly.geom_type == "Polygon") else None
        for i in range(n_edges):
            x0, y0 = ring[i]
            x1, y1 = ring[i + 1]
            dx, dy = x1 - x0, y1 - y0
            seg_len = math.hypot(dx, dy)
            if seg_len < 0.2:
                continue
            # Jagged broken parapet roofline
            h0 = height_m * (0.78 + 0.20 * math.sin(i * 1.9))
            h1 = height_m * (0.78 + 0.20 * math.sin((i + 1) * 1.9))
            # Punch 2-3 open sky-visible bays along wider edges (>6m) using piers + spandrels
            n_bays = min(3, max(1, int(seg_len // 3.8))) if seg_len >= 6.0 and mb.triangle_count < 900 else 0
            ux, uy = dx / seg_len, dy / seg_len
            nx_in, ny_in = -uy * t, ux * t  # inward normal for CCW ring
            pw = 1.0 if (party_wall_flags and i < len(party_wall_flags) and party_wall_flags[i]) else 0.0
            if n_bays > 0 and pw < 0.5:
                # Ground spandrel band (0..3.2m) + upper piers + lintel beam leaving real open sky windows
                mb.add_quad(to_3d(x0, y0, 0.0), to_3d(x1, y1, 0.0), to_3d(x1, y1, 3.0), to_3d(x0, y0, 3.0), 0, 0, seg_len * 0.25, 0.75, ft, color_tier, pw, 0.65)
                bay_step = seg_len / n_bays
                pier_w = max(0.8, bay_step * 0.34)
                for b in range(n_bays + 1):
                    s0 = max(0.0, b * bay_step - pier_w * 0.5)
                    s1 = min(seg_len, b * bay_step + pier_w * 0.5)
                    if s1 - s0 < 0.25:
                        continue
                    px0, py0 = x0 + ux * s0, y0 + uy * s0
                    px1, py1 = x0 + ux * s1, y0 + uy * s1
                    ph = 0.5 * (h0 + h1)
                    # Outer face + inner face + jambs
                    mb.add_quad(to_3d(px0, py0, 3.0), to_3d(px1, py1, 3.0), to_3d(px1, py1, ph), to_3d(px0, py0, ph), 0, 0.75, (s1 - s0) * 0.25, ph * 0.25, ft, color_tier, pw, 0.72)
                    mb.add_quad(to_3d(px1 + nx_in, py1 + ny_in, 3.0), to_3d(px0 + nx_in, py0 + ny_in, 3.0), to_3d(px0 + nx_in, py0 + ny_in, ph), to_3d(px1 + nx_in, py1 + ny_in, ph), 0, 0.75, (s1 - s0) * 0.25, ph * 0.25, st, color_tier, 0.0, 0.85)
                    mb.add_quad(to_3d(px0, py0, ph), to_3d(px1, py1, ph), to_3d(px1 + nx_in, py1 + ny_in, ph), to_3d(px0 + nx_in, py0 + ny_in, ph), 0, 0, (s1 - s0) * 0.25, 0.15, st, color_tier, 0.0, 0.8)
            else:
                mb.add_quad(to_3d(x0, y0, 0.0), to_3d(x1, y1, 0.0), to_3d(x1, y1, h1), to_3d(x0, y0, h0), 0, 0, seg_len * 0.25, h0 * 0.25, st if pw > 0.5 else ft, color_tier, pw, 0.70)
                mb.add_quad(to_3d(x1 + nx_in, y1 + ny_in, 0.0), to_3d(x0 + nx_in, y0 + ny_in, 0.0), to_3d(x0 + nx_in, y0 + ny_in, h0), to_3d(x1 + nx_in, y1 + ny_in, h1), 0, 0, seg_len * 0.25, h0 * 0.25, st, color_tier, 0.0, 0.85)
                mb.add_quad(to_3d(x0, y0, h0), to_3d(x1, y1, h1), to_3d(x1 + nx_in, y1 + ny_in, h1), to_3d(px := x0 + nx_in, py := y0 + ny_in, h0), 0, 0, seg_len * 0.25, 0.15, st, color_tier, 0.0, 0.75)
        # Interior crushed-brick rubble mound
        if inner_ring is None:
            mb.add_box(cx - 2.5, cx + 2.5, -(cy + 2.5), -(cy - 2.5), 0.0, 2.0, 3, 2, 0.6)
        else:
            minx, miny, maxx, maxy = poly.bounds
            rw = min(3.8, (maxx - minx) * 0.35)
            rd = min(3.8, (maxy - miny) * 0.35)
            mb.add_box(cx - rw, cx + rw, -(cy + rd), -(cy - rd), 0.0, min(2.3, height_m * 0.22), 3, 1, 0.68)
        return mb.write_glb(out_path, material_id, {"typology": "ruin_shell", "triangles": mb.triangle_count})

    if condition_state == "rebuilt" or typology == "ranch_infill":
        # HUD-3954 Charlotte Gardens full brick-veneer basement + raised-ranch clapboard + gable roof
        minx, miny, maxx, maxy = poly.bounds
        w = max(4.0, maxx - minx)
        d = max(4.0, maxy - miny)
        base_h = min(2.6, height_m * 0.42)
        eave_h = max(base_h + 2.4, height_m * 0.78)
        ridge_h = max(eave_h + 1.5, height_m + 1.2)
        # Full brick-veneer basement plinth
        mb.add_box(minx, maxx, -maxy, -miny, 0.0, base_h, ft, color_tier, 0.06, include_roof=False)
        # Raised clapboard main level
        mb.add_box(minx - 0.12, maxx + 0.12, -(maxy + 0.12), -(miny - 0.12), base_h, eave_h, ft, color_tier, 0.04, include_roof=False)
        # Pitched gable roof along longer axis
        if w >= d:
            mid_z = -0.5 * (miny + maxy)
            mb.add_quad((minx - 0.35, eave_h, -miny + 0.35), (maxx + 0.35, eave_h, -miny + 0.35), (maxx + 0.35, ridge_h, mid_z), (minx - 0.35, ridge_h, mid_z), 0, 0, w * 0.25, d * 0.2, rt, color_tier, 0.0, 0.08)
            mb.add_quad((maxx + 0.35, eave_h, -maxy - 0.35), (minx - 0.35, eave_h, -maxy - 0.35), (minx - 0.35, ridge_h, mid_z), (maxx + 0.35, ridge_h, mid_z), 0, 0, w * 0.25, d * 0.2, rt, color_tier, 0.0, 0.08)
            mb.add_tri((minx - 0.12, eave_h, -maxy - 0.12), (minx - 0.12, eave_h, -miny + 0.12), (minx - 0.12, ridge_h, mid_z), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04)
            mb.add_tri((maxx + 0.12, eave_h, -miny + 0.12), (maxx + 0.12, eave_h, -maxy - 0.12), (maxx + 0.12, ridge_h, mid_z), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04)
        else:
            mid_x = 0.5 * (minx + maxx)
            mb.add_quad((minx - 0.35, eave_h, -maxy - 0.35), (minx - 0.35, eave_h, -miny + 0.35), (mid_x, ridge_h, -miny + 0.35), (mid_x, ridge_h, -maxy - 0.35), 0, 0, d * 0.25, w * 0.2, rt, color_tier, 0.0, 0.08)
            mb.add_quad((maxx + 0.35, eave_h, -miny + 0.35), (maxx + 0.35, eave_h, -maxy - 0.35), (mid_x, ridge_h, -maxy - 0.35), (mid_x, ridge_h, -miny + 0.35), 0, 0, d * 0.25, w * 0.2, rt, color_tier, 0.0, 0.08)
            mb.add_tri((minx - 0.12, eave_h, -miny + 0.12), (maxx + 0.12, eave_h, -miny + 0.12), (mid_x, ridge_h, -miny + 0.12), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04)
            mb.add_tri((maxx + 0.12, eave_h, -maxy - 0.12), (minx - 0.12, eave_h, -maxy - 0.12), (mid_x, ridge_h, -maxy - 0.12), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04)
        return mb.write_glb(out_path, material_id, {"typology": "ranch_infill", "foundation": "full_brick_veneer_basement", "triangles": mb.triangle_count})

    # Standard LoD2.5 grammar: ground plinth + main facade walls (with metric UVs & party-wall masks) + cornice rim + roof + bulkhead
    cornice_out = 0.28 if typology in ("old_law_tenement", "brownstone_rowhouse", "elevator_apartment") else 0.18
    cornice_h = 0.62 if typology in ("old_law_tenement", "brownstone_rowhouse", "elevator_apartment") else 0.38
    outer_poly = poly.buffer(cornice_out, join_style=2)
    outer_ring = _ensure_ccw(list(outer_poly.exterior.coords)) if outer_poly.geom_type == "Polygon" else ring

    for i in range(n_edges):
        x0, y0 = ring[i]
        x1, y1 = ring[i + 1]
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len < 0.08:
            continue
        pw = 1.0 if (party_wall_flags and i < len(party_wall_flags) and party_wall_flags[i]) else 0.0
        wall_tier = st if pw > 0.5 else ft
        u_max = seg_len * 0.25  # 1 repeat per 4 meters for crisp brick + 1 window bay per ~2-3m
        v_max = height_m * 0.25
        # Single-pass wall quad (party-wall scar shader blended in PbrHistoricalMaterial without overlapping decals!)
        mb.add_quad(
            to_3d(x0, y0, 0.0), to_3d(x1, y1, 0.0),
            to_3d(x1, y1, height_m), to_3d(x0, y0, height_m),
            0.0, 0.0, u_max, v_max,
            wall_tier, color_tier, pw, soot_intensity,
        )

    # Projecting cornice/parapet rim (adds unmistakable NYC silhouette!)
    n_out = len(outer_ring) - 1
    for i in range(n_out):
        x0, y0 = outer_ring[i]
        x1, y1 = outer_ring[i + 1]
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len < 0.08:
            continue
        mb.add_quad(
            to_3d(x0, y0, height_m), to_3d(x1, y1, height_m),
            to_3d(x1, y1, height_m + cornice_h), to_3d(x0, y0, height_m + cornice_h),
            0.0, 0.0, seg_len * 0.25, 0.2,
            st, color_tier, 0.0, soot_intensity * 1.15,
        )

    # Triangulated flat roof cap at parapet crown
    for tri in triangulate(poly):
        if not poly.contains(tri.representative_point()):
            continue
        coords = list(tri.exterior.coords)[:3]
        if len(coords) < 3:
            continue
        p0, p1, p2 = coords
        # Ensure +Y upward winding in glTF (X=x, Y=h, Z=-y)
        area = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])
        if area < 0:
            p1, p2 = p2, p1
        mb.add_tri(
            to_3d(p0[0], p0[1], height_m + 0.08),
            to_3d(p1[0], p1[1], height_m + 0.08),
            to_3d(p2[0], p2[1], height_m + 0.08),
            (p0[0] * 0.1, p0[1] * 0.1),
            (p1[0] * 0.1, p1[1] * 0.1),
            (p2[0] * 0.1, p2[1] * 0.1),
            rt, color_tier, 0.0, soot_intensity * 0.9,
        )

    # Rooftop stair bulkhead on buildings >= 10 m
    if height_m >= 10.0 and poly.area >= 90.0:
        mb.add_box(cx - 1.8, cx + 1.8, -(cy + 2.2), -(cy - 2.2), height_m + 0.05, height_m + 2.85, rt, color_tier, soot_intensity)

    return mb.write_glb(out_path, material_id, {"typology": typology, "triangles": mb.triangle_count})
