"""
ChronoNYC 4D Reconstruction Policy v2.0 — Multi-Material GlbMeshBuilder &
4-Level Parametric NYC Architectural Grammar Engine (LoD2.5).

Vertex Attributes:
  - POSITION (VEC3 float32)
  - NORMAL (VEC3 float32)
  - TEXCOORD_0 (VEC2 float32, metric world-scale UVs)
  - COLOR_0 (VEC3 float32): London Charter T1-T4 Geometry Epistemic Tier RGB
  - COLOR_1 (VEC4 float32):
      R = party_wall_scar_mask (0..1)
      G = (color_epistemic_tier - 1) / 3.0
      B = soot_intensity (0..1)
      A = fenestration_style / 10.0  (0.0 = STRICTLY ZERO SHADER WINDOWS!)

Multi-Material:
  - GlbMeshBuilder buckets faces by material_id and emits one glTF 2.0 primitive
    per used material with gltf["materials"][i]["name"] == material_id.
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
from chrononyc.reconstruction_policy import (
    ZERO_WINDOW_CATEGORIES,
    select_front_edge_midpoint,
)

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
    """Legacy-compatible helper returning (typology, material_id, color_epistemic_tier)."""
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
        return "elevator_apartment", "mat_bronx_buff_ironspot_tapestry_brick", 1
    if bbl == "3011790047":
        return "elevator_apartment", "mat_indiana_oolitic_limestone_buff", 1
    if bbl == "3011727502":
        return "elevator_apartment", "mat_curtain_wall_architectural_glass", 1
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
    """RT-09 Party-Wall Scar Rule: blind walls within <= 0.15 m of demolished/adjacent neighbor."""
    n_edges = len(ring_xy) - 1
    flags = [False] * max(0, n_edges)
    if not is_post_demolition_era or not neighbor_polys:
        return flags
    for i in range(n_edges):
        seg = LineString([ring_xy[i], ring_xy[i + 1]])
        if seg.length < 2.0:
            continue
        for npoly in neighbor_polys:
            if seg.interpolate(.5, normalized=True).distance(npoly.boundary) <= max_dist_m:
                flags[i] = True
                break
    return flags


class _PrimitiveBucket:
    __slots__ = ("positions", "normals", "uvs", "color0", "color1", "indices")

    def __init__(self) -> None:
        self.positions: list[tuple[float, float, float]] = []
        self.normals: list[tuple[float, float, float]] = []
        self.uvs: list[tuple[float, float]] = []
        self.color0: list[tuple[float, float, float]] = []
        self.color1: list[tuple[float, float, float, float]] = []
        self.indices: list[int] = []


class GlbMeshBuilder:
    """Multi-material glTF 2.0 (.glb) builder with COLOR_1.a per-face fenestration mask."""

    def __init__(self, default_material: str = "__default__") -> None:
        self._current_material = default_material
        self._buckets: dict[str, _PrimitiveBucket] = {}

    def set_material(self, material_id: str) -> None:
        self._current_material = material_id

    def _bucket(self, material_id: str | None = None) -> _PrimitiveBucket:
        key = material_id or self._current_material
        b = self._buckets.get(key)
        if b is None:
            b = _PrimitiveBucket()
            self._buckets[key] = b
        return b

    @property
    def triangle_count(self) -> int:
        return sum(len(b.indices) // 3 for b in self._buckets.values())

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
        win_style: int = 0,
        material_id: str | None = None,
    ) -> None:
        va, vb, vc = np.array(p0), np.array(p1), np.array(p2)
        n = np.cross(vb - va, vc - va)
        norm = float(np.linalg.norm(n))
        nt = tuple((n / norm).tolist()) if norm > 1e-9 else (0.0, 1.0, 0.0)
        c0 = TIER_RGB.get(t_tier, TIER_RGB[3])
        c1 = (
            float(party_wall),
            float(max(0, min(3, c_tier - 1))) / 3.0,
            float(max(0.0, min(1.0, soot))),
            float(max(0, min(7, int(win_style)))) / 10.0,
        )
        b = self._bucket(material_id)
        base = len(b.positions)
        b.positions.extend([p0, p1, p2, p3])
        b.normals.extend([nt, nt, nt, nt])
        b.uvs.extend([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        b.color0.extend([c0, c0, c0, c0])
        b.color1.extend([c1, c1, c1, c1])
        b.indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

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
        win_style: int = 0,
        material_id: str | None = None,
    ) -> None:
        va, vb, vc = np.array(p0), np.array(p1), np.array(p2)
        n = np.cross(vb - va, vc - va)
        norm = float(np.linalg.norm(n))
        nt = tuple((n / norm).tolist()) if norm > 1e-9 else (0.0, 1.0, 0.0)
        c0 = TIER_RGB.get(t_tier, TIER_RGB[3])
        c1 = (
            float(party_wall),
            float(max(0, min(3, c_tier - 1))) / 3.0,
            float(max(0.0, min(1.0, soot))),
            float(max(0, min(7, int(win_style)))) / 10.0,
        )
        b = self._bucket(material_id)
        base = len(b.positions)
        b.positions.extend([p0, p1, p2])
        b.normals.extend([nt, nt, nt])
        b.uvs.extend([uv0, uv1, uv2])
        b.color0.extend([c0, c0, c0])
        b.color1.extend([c1, c1, c1])
        b.indices.extend([base, base + 1, base + 2])

    def add_box(
        self,
        xmin: float, xmax: float, zmin: float, zmax: float,
        y0: float, y1: float,
        t_tier: int, c_tier: int = 3, soot: float = 0.15, uv_scale: float = 0.25,
        include_roof: bool = True,
        win_style: int = 0,
        material_id: str | None = None,
    ) -> None:
        w = (xmax - xmin) * uv_scale
        d = (zmax - zmin) * uv_scale
        h = (y1 - y0) * uv_scale
        self.add_quad((xmin, y0, zmax), (xmax, y0, zmax), (xmax, y1, zmax), (xmin, y1, zmax), 0, 0, w, h, t_tier, c_tier, 0.0, soot, win_style, material_id)
        self.add_quad((xmax, y0, zmin), (xmin, y0, zmin), (xmin, y1, zmin), (xmax, y1, zmin), 0, 0, w, h, t_tier, c_tier, 0.0, soot, win_style, material_id)
        self.add_quad((xmax, y0, zmax), (xmax, y0, zmin), (xmax, y1, zmin), (xmax, y1, zmax), 0, 0, d, h, t_tier, c_tier, 0.0, soot, win_style, material_id)
        self.add_quad((xmin, y0, zmin), (xmin, y0, zmax), (xmin, y1, zmax), (xmin, y1, zmin), 0, 0, d, h, t_tier, c_tier, 0.0, soot, win_style, material_id)
        if include_roof:
            self.add_quad((xmin, y1, zmax), (xmax, y1, zmax), (xmax, y1, zmin), (xmin, y1, zmin), 0, 0, w, d, t_tier, c_tier, 0.0, soot, 0, material_id)

    def add_cylinder(
        self,
        cx: float, cz: float, y0: float, y1: float,
        r_bottom: float, r_top: float, n_sides: int = 12,
        t_tier: int = 1, c_tier: int = 1, soot: float = 0.08,
        cap_top: bool = True, material_id: str | None = None,
    ) -> None:
        for i in range(n_sides):
            a0 = 2.0 * math.pi * i / n_sides
            a1 = 2.0 * math.pi * (i + 1) / n_sides
            x0b, z0b = cx + r_bottom * math.cos(a0), cz + r_bottom * math.sin(a0)
            x1b, z1b = cx + r_bottom * math.cos(a1), cz + r_bottom * math.sin(a1)
            x0t, z0t = cx + r_top * math.cos(a0), cz + r_top * math.sin(a0)
            x1t, z1t = cx + r_top * math.cos(a1), cz + r_top * math.sin(a1)
            self.add_quad((x0b, y0, z0b), (x1b, y0, z1b), (x1t, y1, z1t), (x0t, y1, z0t), 0, 0, 0.8, (y1 - y0) * 0.25, t_tier, c_tier, 0.0, soot, 0, material_id)
            if cap_top:
                self.add_tri((x0t, y1, z0t), (x1t, y1, z1t), (cx, y1, cz), (0, 0), (1, 0), (0.5, 1), t_tier, c_tier, 0.0, soot, 0, material_id)

    def add_dome(
        self,
        cx: float, cz: float, y_base: float, radius: float, height: float,
        rings: int = 4, segs: int = 12,
        t_tier: int = 1, c_tier: int = 1, soot: float = 0.06,
        material_id: str | None = None,
    ) -> None:
        for r in range(rings):
            phi0 = (0.5 * math.pi) * (r / rings)
            phi1 = (0.5 * math.pi) * ((r + 1) / rings)
            rr0, yy0 = radius * math.cos(phi0), y_base + height * math.sin(phi0)
            rr1, yy1 = radius * math.cos(phi1), y_base + height * math.sin(phi1)
            for s in range(segs):
                a0 = 2.0 * math.pi * s / segs
                a1 = 2.0 * math.pi * (s + 1) / segs
                self.add_quad(
                    (cx + rr0 * math.cos(a0), yy0, cz + rr0 * math.sin(a0)),
                    (cx + rr0 * math.cos(a1), yy0, cz + rr0 * math.sin(a1)),
                    (cx + rr1 * math.cos(a1), yy1, cz + rr1 * math.sin(a1)),
                    (cx + rr1 * math.cos(a0), yy1, cz + rr1 * math.sin(a0)),
                    0, 0, 0.5, 0.5, t_tier, c_tier, 0.0, soot, 0, material_id,
                )

    def write_glb(
        self,
        out_path: Path,
        material_id: str,
        extras: dict[str, Any] | None = None,
        offset_xz: tuple[float, float] = (0.0, 0.0),
        yaw_rad: float = 0.0,
    ) -> Path:
        # Merge __default__ bucket into fallback material_id
        merged: dict[str, _PrimitiveBucket] = {}
        for k, b in self._buckets.items():
            if not b.positions:
                continue
            target_k = material_id if k == "__default__" else k
            dst = merged.get(target_k)
            if dst is None:
                merged[target_k] = b
            else:
                off = len(dst.positions)
                dst.positions.extend(b.positions)
                dst.normals.extend(b.normals)
                dst.uvs.extend(b.uvs)
                dst.color0.extend(b.color0)
                dst.color1.extend(b.color1)
                dst.indices.extend(i + off for i in b.indices)

        def _pad4(raw: bytes) -> bytes:
            rem = len(raw) % 4
            return raw + (b"\x00" * (4 - rem) if rem else b"")

        ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
        ox, oz = float(offset_xz[0]), float(offset_xz[1])

        blob_parts: list[bytes] = []
        cursor = 0
        buffer_views: list[dict[str, Any]] = []
        accessors: list[dict[str, Any]] = []
        materials: list[dict[str, Any]] = []
        primitives: list[dict[str, Any]] = []

        for m_idx, (mat_name, b) in enumerate(merged.items()):
            pos_arr = np.asarray(b.positions, dtype=np.float32)
            nrm_arr = np.asarray(b.normals, dtype=np.float32)
            if abs(yaw_rad) > 1e-6:
                px, pz = pos_arr[:, 0].copy(), pos_arr[:, 2].copy()
                pos_arr[:, 0] = px * ca + pz * sa
                pos_arr[:, 2] = -px * sa + pz * ca
                nx, nz = nrm_arr[:, 0].copy(), nrm_arr[:, 2].copy()
                nrm_arr[:, 0] = nx * ca + nz * sa
                nrm_arr[:, 2] = -nx * sa + nz * ca
            if ox != 0.0 or oz != 0.0:
                pos_arr[:, 0] += ox
                pos_arr[:, 2] += oz

            uv_arr = np.asarray(b.uvs, dtype=np.float32)
            c0_arr = np.asarray(b.color0, dtype=np.float32)
            c1_arr = np.asarray(b.color1, dtype=np.float32)
            use_u32 = len(b.positions) >= 65535
            idx_arr = np.asarray(b.indices, dtype=np.uint32 if use_u32 else np.uint16)

            def _append_view(arr: np.ndarray, target: int) -> tuple[int, int]:
                nonlocal cursor
                raw = arr.tobytes()
                padded = _pad4(raw)
                bv_idx = len(buffer_views)
                buffer_views.append({"buffer": 0, "byteOffset": cursor, "byteLength": len(raw), "target": target})
                blob_parts.append(padded)
                cursor += len(padded)
                return bv_idx, len(arr)

            bv_p, cnt_p = _append_view(pos_arr, 34962)
            bv_n, cnt_n = _append_view(nrm_arr, 34962)
            bv_u, cnt_u = _append_view(uv_arr, 34962)
            bv_c0, cnt_c0 = _append_view(c0_arr, 34962)
            bv_c1, cnt_c1 = _append_view(c1_arr, 34962)
            bv_i, cnt_i = _append_view(idx_arr, 34963)

            acc_base = len(accessors)
            accessors.extend([
                {"bufferView": bv_p, "componentType": 5126, "count": cnt_p, "type": "VEC3", "min": pos_arr.min(axis=0).tolist(), "max": pos_arr.max(axis=0).tolist()},
                {"bufferView": bv_n, "componentType": 5126, "count": cnt_n, "type": "VEC3"},
                {"bufferView": bv_u, "componentType": 5126, "count": cnt_u, "type": "VEC2"},
                {"bufferView": bv_c0, "componentType": 5126, "count": cnt_c0, "type": "VEC3"},
                {"bufferView": bv_c1, "componentType": 5126, "count": cnt_c1, "type": "VEC4"},
                {"bufferView": bv_i, "componentType": 5125 if use_u32 else 5123, "count": cnt_i, "type": "SCALAR"},
            ])

            materials.append({
                "name": mat_name,
                "pbrMetallicRoughness": {"baseColorFactor": [1.0, 1.0, 1.0, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.85},
            })
            primitives.append({
                "attributes": {
                    "POSITION": acc_base,
                    "NORMAL": acc_base + 1,
                    "TEXCOORD_0": acc_base + 2,
                    "COLOR_0": acc_base + 3,
                    "COLOR_1": acc_base + 4,
                },
                "indices": acc_base + 5,
                "material": m_idx,
            })

        bin_blob = b"".join(blob_parts)
        gltf = {
            "asset": {
                "version": "2.0",
                "generator": "ChronoNYC-4D-Policy-v2.0-MultiMaterial",
                "extras": {"material_id": material_id, "materials_used": list(merged.keys()), **(extras or {})},
            },
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0}],
            "materials": materials,
            "meshes": [{"primitives": primitives}],
            "buffers": [{"byteLength": len(bin_blob)}],
            "bufferViews": buffer_views,
            "accessors": accessors,
        }
        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        json_bytes += b" " * ((4 - (len(json_bytes) % 4)) % 4)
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
    return list(reversed(ring_xy)) if area < 0 else ring_xy


def _extrude_tier(
    mb: GlbMeshBuilder,
    poly: Polygon,
    y0: float,
    y1: float,
    mat_id: str,
    win_style: int,
    t_tier: int,
    c_tier: int,
    soot: float,
    edge_labels: list[str] | None = None,
    party_wall_flags: list[bool] | None = None,
    add_cap: bool = True,
    cap_mat_id: str | None = None,
    uv_scale: float = 1.0,
) -> None:
    ring = _ensure_ccw(list(poly.exterior.coords))
    n_edges = len(ring) - 1

    def to_3d(x: float, y: float, h: float) -> tuple[float, float, float]:
        return (x, h, -y)

    for i in range(n_edges):
        x0, y0p = ring[i]
        x1, y1p = ring[i + 1]
        seg_len = math.hypot(x1 - x0, y1p - y0p)
        if seg_len < 0.08:
            continue
        lbl = edge_labels[i] if (edge_labels and i < len(edge_labels)) else "side_rear"
        pw = 1.0 if (party_wall_flags and i < len(party_wall_flags) and party_wall_flags[i]) else 0.0
        # STRICT POLICY: party walls NEVER receive windows!
        ws = 0 if (lbl == "party_wall" or pw > 0.5) else win_style
        mb.add_quad(
            to_3d(x0, y0p, y0), to_3d(x1, y1p, y0),
            to_3d(x1, y1p, y1), to_3d(x0, y0p, y1),
            0.0, y0 * uv_scale, seg_len * uv_scale, y1 * uv_scale,
            t_tier, c_tier, pw, soot, ws, material_id=mat_id,
        )

    if add_cap:
        cm = cap_mat_id or mat_id
        for tri in triangulate(poly):
            if not poly.contains(tri.representative_point()):
                continue
            coords = list(tri.exterior.coords)[:3]
            if len(coords) < 3:
                continue
            p0, p1, p2 = coords
            if (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1]) < 0:
                p1, p2 = p2, p1
            mb.add_tri(
                to_3d(p0[0], p0[1], y1), to_3d(p1[0], p1[1], y1), to_3d(p2[0], p2[1], y1),
                (p0[0] * 0.15, p0[1] * 0.15), (p1[0] * 0.15, p1[1] * 0.15), (p2[0] * 0.15, p2[1] * 0.15),
                t_tier, c_tier, 0.0, soot * 0.9, win_style=0, material_id=cm,
            )


def _add_belt_course(mb: GlbMeshBuilder, poly: Polygon, y: float, thickness: float, out_m: float, mat_id: str, t_tier: int, c_tier: int, soot: float) -> None:
    bp = poly.buffer(out_m, join_style=2)
    if bp.is_empty or bp.geom_type != "Polygon":
        return
    _extrude_tier(mb, bp, y, y + thickness, mat_id, win_style=0, t_tier=t_tier, c_tier=c_tier, soot=soot, add_cap=True, cap_mat_id=mat_id, uv_scale=0.35)


def _add_stoop(mb: GlbMeshBuilder, mx: float, my: float, yaw_xy: float, height_m: float, mat_id: str, t_tier: int, c_tier: int) -> None:
    """Small projecting front stone stoop (4 steps + landing) perpendicular to front edge."""
    ux, uy = math.cos(yaw_xy), math.sin(yaw_xy)
    # Outward normal for CCW ring edge (ux, uy) is (+uy, -ux)
    ox, oy = uy, -ux
    n_steps = 4
    w_half = 1.05
    step_d = 0.55
    for s in range(n_steps):
        d0 = s * step_d
        d1 = (s + 1) * step_d
        sh = height_m * (1.0 - s / n_steps)
        p0 = (mx - ux * w_half + ox * d0, sh, -(my - uy * w_half + oy * d0))
        p1 = (mx + ux * w_half + ox * d0, sh, -(my + uy * w_half + oy * d0))
        p2 = (mx + ux * w_half + ox * d1, sh, -(my + uy * w_half + oy * d1))
        p3 = (mx - ux * w_half + ox * d1, sh, -(my - uy * w_half + oy * d1))
        mb.add_quad(p0, p1, p2, p3, 0, 0, 1.0, 0.4, t_tier, c_tier, 0.0, 0.12, 0, material_id=mat_id)
        # Front riser
        r0 = (p3[0], 0.0, p3[2])
        r1 = (p2[0], 0.0, p2[2])
        mb.add_quad(r0, r1, p2, p3, 0, 0, 1.0, 0.4, t_tier, c_tier, 0.0, 0.16, 0, material_id=mat_id)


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
    dossier: dict[str, Any] | None = None,
    edge_labels: list[str] | None = None,
) -> Path:
    """
    Build expressive 4-level multi-material LoD2.5 glTF 2.0 (.glb) driven by Reconstruction Policy v2.0 dossier.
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

    mb = GlbMeshBuilder(default_material=material_id)
    cx, cy = poly.centroid.x, poly.centroid.y
    n_edges = len(ring) - 1

    cat = (dossier or {}).get("structure_category") or typology
    prim_mat = (dossier or {}).get("primary_material_id") or material_id
    base_mat = (dossier or {}).get("base_material_id") or "mat_belgian_block_granite_paver"
    accent_mat = (dossier or {}).get("accent_material_id") or "mat_pressed_galvanized_tin_cornice"
    roof_mat = (dossier or {}).get("roof_material_id") or "mat_ny_bluestone_sidewalk_flag"
    win_style = int((dossier or {}).get("fenestration_style", 0 if cat in ZERO_WINDOW_CATEGORIES else 1))
    allow_windows = bool((dossier or {}).get("allow_shader_windows", cat not in ZERO_WINDOW_CATEGORIES))
    if not allow_windows or cat in ZERO_WINDOW_CATEGORIES:
        win_style = 0
    has_storefront = bool((dossier or {}).get("has_ground_storefront", False))
    has_stoop = bool((dossier or {}).get("has_stoop", typology == "brownstone_rowhouse"))
    has_setbacks = bool((dossier or {}).get("has_setbacks", False))
    f2f_m = float((dossier or {}).get("floor_to_floor_m", 3.3))

    def to_3d(x: float, y: float, h: float) -> tuple[float, float, float]:
        return (x, h, -y)

    # 1. Ruin shell: hollow 0.40 m punched-window masonry shell — ZERO shader windows!
    if condition_state == "ruin" or cat == "ruin_shell_fire_damaged" or typology == "ruin_shell":
        t = 0.40
        inner_poly = poly.buffer(-t)
        for i in range(n_edges):
            x0, y0 = ring[i]
            x1, y1 = ring[i + 1]
            dx, dy = x1 - x0, y1 - y0
            seg_len = math.hypot(dx, dy)
            if seg_len < 0.2:
                continue
            h0 = height_m * (0.78 + 0.20 * math.sin(i * 1.9))
            h1 = height_m * (0.78 + 0.20 * math.sin((i + 1) * 1.9))
            n_bays = min(3, max(1, int(seg_len // 3.8))) if seg_len >= 6.0 and mb.triangle_count < 900 else 0
            ux, uy = dx / seg_len, dy / seg_len
            nx_in, ny_in = -uy * t, ux * t
            pw = 1.0 if (party_wall_flags and i < len(party_wall_flags) and party_wall_flags[i]) else 0.0
            if n_bays > 0 and pw < 0.5:
                mb.add_quad(to_3d(x0, y0, 0.0), to_3d(x1, y1, 0.0), to_3d(x1, y1, 3.0), to_3d(x0, y0, 3.0), 0, 0, seg_len * 0.25, 0.75, ft, color_tier, pw, 0.68, win_style=0, material_id=prim_mat)
                bay_step = seg_len / n_bays
                pier_w = max(0.8, bay_step * 0.34)
                for b in range(n_bays + 1):
                    s0 = max(0.0, b * bay_step - pier_w * 0.5)
                    s1 = min(seg_len, b * bay_step + pier_w * 0.5)
                    if s1 - s0 < 0.25:
                        continue
                    px0, py0 = x0 + ux * s0, y0 + uy * s0
                    px1, py1 = x0 + ux * s1, y0 + uy * s1
                    # Irregular breaks, blackened reveals, and surviving floor bands.
                    ph = max(3.2, h0 + (h1-h0)*b/n_bays - .65*abs(math.sin(4*i+2*b)))
                    for px, py in ((px0, py0), (px1, py1)):
                        inner = (px + nx_in, py + ny_in)
                        mb.add_quad(to_3d(px, py, 3), to_3d(*inner, 3), to_3d(*inner, ph),
                                    to_3d(px, py, ph), 0, 0, .4, ph-3, st, color_tier,
                                    soot=.98, win_style=0, material_id=prim_mat)
                    if b < n_bays:
                        end = (b+1)*bay_step - pier_w*.5
                        for level in range(1, int((min(ph,h1)-.4)/f2f_m)+1):
                            y = level*f2f_m
                            a, c = (x0+ux*s1, y0+uy*s1), (x0+ux*end, y0+uy*end)
                            mb.add_quad(to_3d(*a,y), to_3d(*c,y), to_3d(*c,y+.38),
                                        to_3d(*a,y+.38), 0, 0, end-s1, .38, st, color_tier,
                                        soot=.95, win_style=0, material_id=prim_mat)
                    mb.add_quad(to_3d(px0, py0, 3.0), to_3d(px1, py1, 3.0), to_3d(px1, py1, ph), to_3d(px0, py0, ph), 0, 0.75, (s1 - s0) * 0.25, ph * 0.25, ft, color_tier, pw, 0.74, win_style=0, material_id=prim_mat)
                    mb.add_quad(to_3d(px1 + nx_in, py1 + ny_in, 3.0), to_3d(px0 + nx_in, py0 + ny_in, 3.0), to_3d(px0 + nx_in, py0 + ny_in, ph), to_3d(px1 + nx_in, py1 + ny_in, ph), 0, 0.75, (s1 - s0) * 0.25, ph * 0.25, st, color_tier, 0.0, 0.86, win_style=0, material_id=prim_mat)
                    mb.add_quad(to_3d(px0, py0, ph), to_3d(px1, py1, ph), to_3d(px1 + nx_in, py1 + ny_in, ph), to_3d(px0 + nx_in, py0 + ny_in, ph), 0, 0, (s1 - s0) * 0.25, 0.15, st, color_tier, 0.0, 0.82, win_style=0, material_id=prim_mat)
            else:
                mb.add_quad(to_3d(x0, y0, 0.0), to_3d(x1, y1, 0.0), to_3d(x1, y1, h1), to_3d(x0, y0, h0), 0, 0, seg_len * 0.25, h0 * 0.25, st if pw > 0.5 else ft, color_tier, pw, 0.72, win_style=0, material_id=prim_mat)
                mb.add_quad(to_3d(x1 + nx_in, y1 + ny_in, 0.0), to_3d(x0 + nx_in, y0 + ny_in, 0.0), to_3d(x0 + nx_in, y0 + ny_in, h0), to_3d(x1 + nx_in, y1 + ny_in, h1), 0, 0, seg_len * 0.25, h0 * 0.25, st, color_tier, 0.0, 0.86, win_style=0, material_id=prim_mat)
                mb.add_quad(to_3d(x0, y0, h0), to_3d(x1, y1, h1), to_3d(x1 + nx_in, y1 + ny_in, h1), to_3d(x0 + nx_in, y0 + ny_in, h0), 0, 0, seg_len * 0.25, 0.15, st, color_tier, 0.0, 0.78, win_style=0, material_id=prim_mat)
        minx, miny, maxx, maxy = poly.bounds
        rw = min(3.8, (maxx - minx) * 0.35) if not inner_poly.is_empty else 2.5
        rd = min(3.8, (maxy - miny) * 0.35) if not inner_poly.is_empty else 2.5
        mb.add_box(cx - rw, cx + rw, -(cy + rd), -(cy - rd), 0.0, min(2.3, height_m * 0.22), 3, 1, 0.70, win_style=0, material_id="mat_party_wall_lime_plaster_scar")
        return mb.write_glb(out_path, prim_mat, {"typology": "ruin_shell", "structure_category": "ruin_shell_fire_damaged", "allow_shader_windows": False, "triangles": mb.triangle_count})

    # 2. Charlotte Gardens HUD-3954 Raised Ranch (full brick basement + clapboard + pitched shingle roof)
    if condition_state == "rebuilt" or cat == "ranch_infill_suburban" or typology == "ranch_infill":
        minx, miny, maxx, maxy = poly.bounds
        w = max(4.0, maxx - minx)
        d = max(4.0, maxy - miny)
        base_h = min(2.45, height_m * 0.44)
        eave_h = max(base_h + 2.6, height_m * 0.80)
        ridge_h = max(eave_h + 1.45, height_m + 1.2)
        # Level 0: Full red-brick basement (ZERO windows!) + dark garage bay recess
        mb.add_box(minx, maxx, -maxy, -miny, 0.0, base_h, ft, color_tier, 0.06, include_roof=False, win_style=0, material_id=base_mat)
        mb.add_quad((minx + 0.6, 0.0, -miny + 0.04), (minx + min(3.1, w * 0.42), 0.0, -miny + 0.04), (minx + min(3.1, w * 0.42), base_h * 0.84, -miny + 0.04), (minx + 0.6, base_h * 0.84, -miny + 0.04), 0, 0, 1.0, 1.0, ft, color_tier, 0.0, 0.12, 0, material_id="mat_cast_iron_storefront_dark")
        # Level 1: Raised vinyl clapboard main floor (Style 5 sparse suburban windows)
        mb.add_box(minx - 0.12, maxx + 0.12, -(maxy + 0.12), -(miny - 0.12), base_h, eave_h, ft, color_tier, 0.04, include_roof=False, win_style=5, material_id=prim_mat)
        # Entry steps porch
        mb.add_box(minx + w * 0.55, minx + w * 0.55 + 1.6, -miny + 0.12, -miny + 1.35, 0.0, base_h, ft, color_tier, 0.08, include_roof=True, win_style=0, material_id=base_mat)
        # Level 2: Pitched charcoal asphalt-shingle gable roof (ZERO windows!)
        if w >= d:
            mid_z = -0.5 * (miny + maxy)
            mb.add_quad((minx - 0.38, eave_h, -miny + 0.38), (maxx + 0.38, eave_h, -miny + 0.38), (maxx + 0.38, ridge_h, mid_z), (minx - 0.38, ridge_h, mid_z), 0, 0, w * 0.3, d * 0.25, rt, color_tier, 0.0, 0.08, 0, material_id=roof_mat)
            mb.add_quad((maxx + 0.38, eave_h, -maxy - 0.38), (minx - 0.38, eave_h, -maxy - 0.38), (minx - 0.38, ridge_h, mid_z), (maxx + 0.38, ridge_h, mid_z), 0, 0, w * 0.3, d * 0.25, rt, color_tier, 0.0, 0.08, 0, material_id=roof_mat)
            mb.add_tri((minx - 0.12, eave_h, -maxy - 0.12), (minx - 0.12, eave_h, -miny + 0.12), (minx - 0.12, ridge_h, mid_z), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04, 0, material_id=prim_mat)
            mb.add_tri((maxx + 0.12, eave_h, -miny + 0.12), (maxx + 0.12, eave_h, -maxy - 0.12), (maxx + 0.12, ridge_h, mid_z), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04, 0, material_id=prim_mat)
        else:
            mid_x = 0.5 * (minx + maxx)
            mb.add_quad((minx - 0.38, eave_h, -maxy - 0.38), (minx - 0.38, eave_h, -miny + 0.38), (mid_x, ridge_h, -miny + 0.38), (mid_x, ridge_h, -maxy - 0.38), 0, 0, d * 0.3, w * 0.25, rt, color_tier, 0.0, 0.08, 0, material_id=roof_mat)
            mb.add_quad((maxx + 0.38, eave_h, -miny + 0.38), (maxx + 0.38, eave_h, -maxy - 0.38), (mid_x, ridge_h, -maxy - 0.38), (mid_x, ridge_h, -miny + 0.38), 0, 0, d * 0.3, w * 0.25, rt, color_tier, 0.0, 0.08, 0, material_id=roof_mat)
            mb.add_tri((minx - 0.12, eave_h, -miny + 0.12), (maxx + 0.12, eave_h, -miny + 0.12), (mid_x, ridge_h, -miny + 0.12), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04, 0, material_id=prim_mat)
            mb.add_tri((maxx + 0.12, eave_h, -maxy - 0.12), (minx - 0.12, eave_h, -maxy - 0.12), (mid_x, ridge_h, -maxy - 0.12), (0, 0), (1, 0), (0.5, 0.6), st, color_tier, 0.0, 0.04, 0, material_id=prim_mat)
        return mb.write_glb(out_path, prim_mat, {"typology": "ranch_infill", "structure_category": "ranch_infill_suburban", "triangles": mb.triangle_count})

    # 3. Modern Glass Curtain Wall (1 Grand Army Plaza — Richard Meier white aluminum bands + glass)
    if cat == "modern_glass_curtain_wall":
        # Ground lobby base
        _extrude_tier(mb, poly, 0.0, 3.8, "mat_meier_white_enamel_panel", win_style=4, t_tier=ft, c_tier=1, soot=0.04, edge_labels=edge_labels, add_cap=False, uv_scale=0.3)
        # Main reflective glass shaft
        _extrude_tier(mb, poly, 3.8, height_m, "mat_curtain_wall_architectural_glass", win_style=4, t_tier=ft, c_tier=1, soot=0.03, edge_labels=edge_labels, add_cap=True, cap_mat_id="mat_meier_white_enamel_panel", uv_scale=1.0)
        # Projecting white enamel horizontal floor-slab/balcony bands
        band_step = max(3.1, f2f_m)
        y_band = 3.8
        while y_band < height_m - 0.8:
            _add_belt_course(mb, poly, y_band, 0.42, 0.34, "mat_meier_white_enamel_panel", ft, 1, 0.03)
            y_band += band_step
        _add_belt_course(mb, poly, height_m, 0.85, 0.38, "mat_meier_white_enamel_panel", ft, 1, 0.04)
        mb.add_box(cx - 3.5, cx + 3.5, -(cy + 4.0), -(cy - 4.0), height_m + 0.05, height_m + 4.2, rt, 1, 0.04, win_style=0, material_id="mat_meier_white_enamel_panel")
        return mb.write_glb(out_path, prim_mat, {"typology": typology, "structure_category": cat, "triangles": mb.triangle_count})

    # 4. Standard 4-Level NYC Masonry Building Decomposition (Tenements, Apartments, Brownstones, Setback Towers)
    base_h = 3.5 if has_storefront else min(2.4, height_m * 0.16)
    shaft_top = height_m * 0.72 if (has_setbacks and height_m >= 24.0) else height_m

    # Level 0: Base / Plinth or Cast-Iron Ground-Floor Storefront
    for i in range(n_edges):
        x0, y0p = ring[i]
        x1, y1p = ring[i + 1]
        seg_len = math.hypot(x1 - x0, y1p - y0p)
        if seg_len < 0.08:
            continue
        lbl = edge_labels[i] if (edge_labels and i < len(edge_labels)) else "street_front" if i == 0 else "side_rear"
        pw = 1.0 if (party_wall_flags and i < len(party_wall_flags) and party_wall_flags[i]) else 0.0
        if has_storefront and lbl == "street_front" and pw < 0.5:
            b_mat, b_ws = "mat_cast_iron_storefront_dark", 7
        else:
            b_mat, b_ws = base_mat, 0
        mb.add_quad(
            to_3d(x0, y0p, 0.0), to_3d(x1, y1p, 0.0),
            to_3d(x1, y1p, base_h), to_3d(x0, y0p, base_h),
            0.0, 0.0, seg_len, base_h,
            st if pw > 0.5 else ft, color_tier, pw, soot_intensity * 0.9, b_ws, material_id=b_mat,
        )

    # Projecting stone belt course above base plinth/storefront (Level 1 divider)
    _add_belt_course(mb, poly, base_h, 0.34, 0.18, accent_mat, ft, color_tier, soot_intensity)

    # Level 1: Optional brownstone front stoop
    if has_stoop and edge_labels:
        front = select_front_edge_midpoint(ring, edge_labels)
        if front:
            _add_stoop(mb, front[0], front[1], front[2], min(2.2, base_h), base_mat, ft, color_tier)

    # Level 2: Main Shaft (per-edge window style, zero on party walls, exact metric UVs!)
    _extrude_tier(
        mb, poly, base_h + 0.34, shaft_top, prim_mat,
        win_style=win_style, t_tier=ft, c_tier=color_tier, soot=soot_intensity,
        edge_labels=edge_labels, party_wall_flags=party_wall_flags,
        add_cap=True, cap_mat_id=roof_mat, uv_scale=1.0,
    )

    # Stepped Upper Setbacks & Twin Rooftop Turrets (Art Deco 135 Eastern Pkwy / Neoclassical 17 Eastern Pkwy)
    crown_poly = poly
    if has_setbacks and height_m >= 24.0:
        tier1 = poly.buffer(-2.6, join_style=2)
        if tier1.geom_type == "MultiPolygon":
            tier1 = max(tier1.geoms, key=lambda g: g.area)
        if not tier1.is_empty and tier1.geom_type == "Polygon" and tier1.area > 35.0:
            _add_belt_course(mb, poly, shaft_top, 0.55, 0.24, accent_mat, st, color_tier, soot_intensity)
            tier1_top = height_m * 0.89
            _extrude_tier(mb, tier1, shaft_top + 0.55, tier1_top, prim_mat, win_style=win_style, t_tier=ft, c_tier=color_tier, soot=soot_intensity * 0.9, add_cap=True, cap_mat_id=roof_mat, uv_scale=1.0)
            crown_poly = tier1
            tier2 = tier1.buffer(-2.2, join_style=2)
            if tier2.geom_type == "MultiPolygon":
                tier2 = max(tier2.geoms, key=lambda g: g.area)
            if not tier2.is_empty and tier2.geom_type == "Polygon" and tier2.area > 20.0:
                _add_belt_course(mb, tier1, tier1_top, 0.45, 0.22, accent_mat, st, color_tier, soot_intensity)
                _extrude_tier(mb, tier2, tier1_top + 0.45, height_m, prim_mat, win_style=win_style, t_tier=ft, c_tier=color_tier, soot=soot_intensity * 0.85, add_cap=True, cap_mat_id=roof_mat, uv_scale=1.0)
                crown_poly = tier2
                if cat == "art_deco_setback_tower":
                    # Signature Turner Towers twin stepped rooftop lanterns/water-tank enclosures
                    bminx, bminy, bmaxx, bmaxy = tier2.bounds
                    mb.add_box(bminx + 1.5, bminx + 7.5, -(bmaxy - 1.5), -(bmaxy - 7.5), height_m, height_m + 5.8, ft, color_tier, 0.08, win_style=0, material_id=accent_mat)
                    mb.add_box(bmaxx - 7.5, bmaxx - 1.5, -(bmaxy - 1.5), -(bmaxy - 7.5), height_m, height_m + 5.8, ft, color_tier, 0.08, win_style=0, material_id=accent_mat)

    # Level 3: Overhanging Cornice / Parapet Crown (win_style=0) & Non-Windowed Stair Bulkhead
    cornice_out = 0.34 if cat in ("old_law_tenement", "brownstone_rowhouse", "corner_curved_apartment") else 0.22
    cornice_h = 0.72 if cat in ("old_law_tenement", "brownstone_rowhouse", "corner_curved_apartment") else 0.48
    _add_belt_course(mb, crown_poly, height_m, cornice_h, cornice_out, accent_mat, st, color_tier, soot_intensity * 1.1)

    if height_m >= 10.0 and crown_poly.area >= 90.0:
        ccx, ccy = crown_poly.centroid.x, crown_poly.centroid.y
        mb.add_box(ccx - 1.9, ccx + 1.9, -(ccy + 2.2), -(ccy - 2.2), height_m + 0.08, height_m + 2.95, rt, color_tier, soot_intensity, win_style=0, material_id=base_mat)

    return mb.write_glb(out_path, prim_mat, {
        "typology": typology,
        "structure_category": cat,
        "allow_shader_windows": allow_windows,
        "fenestration_style": win_style,
        "triangles": mb.triangle_count,
    })
