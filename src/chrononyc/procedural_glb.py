"""
Pure-Python Binary glTF 2.0 (.glb) Procedural LoD2 Building & Per-Surface Provenance Exporter (WS05 / WS06).
Supports:
- 'intact': Old-Law / New-Law masonry tenement extrusion with flat roof & parapet cornice
- 'ruin': Non-rectilinear roofless 4-wall hollow masonry perimeter shell + interior rubble mound
- 'rebuilt': Prefabricated 24x48 ft Charlotte Gardens gable-roof raised-ranch home
Encodes London Charter Epistemic Tier (1..4) as vertex COLOR_0 RGB attributes for zero-duplication shader filtering.
"""
from __future__ import annotations
import json
import math
import struct
from pathlib import Path
import numpy as np

TIER_RGB = {
    1: (0.063, 0.725, 0.506),  # Tier 1 Emerald
    2: (0.231, 0.510, 0.965),  # Tier 2 Steel Blue
    3: (0.961, 0.620, 0.043),  # Tier 3 Amber
    4: (0.925, 0.286, 0.600),  # Tier 4 Magenta-Rose
}


def _add_quad(
    positions: list, normals: list, colors: list, indices: list,
    p0: tuple, p1: tuple, p2: tuple, p3: tuple, tier: int
) -> None:
    v0, v1, v2, v3 = np.array(p0), np.array(p1), np.array(p2), np.array(p3)
    n = np.cross(v1 - v0, v2 - v0)
    norm = np.linalg.norm(n)
    n = (n / norm).tolist() if norm > 1e-9 else [0.0, 1.0, 0.0]
    c = list(TIER_RGB.get(tier, TIER_RGB[3]))
    base = len(positions)
    positions.extend([p0, p1, p2, p3])
    normals.extend([n, n, n, n])
    colors.extend([c, c, c, c])
    indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])


def _add_box_walls(
    positions: list, normals: list, colors: list, indices: list,
    xmin: float, xmax: float, zmin: float, zmax: float,
    y0: float, y1: float, front_tier: int, side_tier: int, include_roof: bool, roof_tier: int
) -> None:
    # Front (+Z street facade)
    _add_quad(positions, normals, colors, indices, (xmin, y0, zmax), (xmax, y0, zmax), (xmax, y1, zmax), (xmin, y1, zmax), front_tier)
    # Rear (-Z)
    _add_quad(positions, normals, colors, indices, (xmax, y0, zmin), (xmin, y0, zmin), (xmin, y1, zmin), (xmax, y1, zmin), side_tier)
    # Right (+X)
    _add_quad(positions, normals, colors, indices, (xmax, y0, zmax), (xmax, y0, zmin), (xmax, y1, zmin), (xmax, y1, zmax), side_tier)
    # Left (-X)
    _add_quad(positions, normals, colors, indices, (xmin, y0, zmin), (xmin, y0, zmax), (xmin, y1, zmax), (xmin, y1, zmin), side_tier)
    if include_roof:
        _add_quad(positions, normals, colors, indices, (xmin, y1, zmax), (xmax, y1, zmax), (xmax, y1, zmin), (xmin, y1, zmin), roof_tier)


def build_procedural_building_glb(
    out_path: Path,
    condition_state: str,
    width_m: float,
    depth_m: float,
    height_m: float,
    surface_tiers: dict[str, int] | None = None,
) -> Path:
    """Write a spec-valid glTF 2.0 binary (.glb) for intact tenement, hollow ruin shell, or gable raised ranch."""
    tiers = surface_tiers or {"street_facade": 1, "side_rear": 3, "roof": 2}
    ft = tiers.get("street_facade", 1)
    st = tiers.get("side_rear", 3)
    rt = tiers.get("roof", 2)

    hx, hz = width_m * 0.5, depth_m * 0.5
    positions, normals, colors, indices = [], [], [], []

    if condition_state == "intact":
        _add_box_walls(positions, normals, colors, indices, -hx, hx, -hz, hz, 0.0, height_m, ft, st, True, rt)
        # Parapet cornice rim
        _add_box_walls(positions, normals, colors, indices, -hx - 0.18, hx + 0.18, -hz - 0.18, hz + 0.18, height_m, height_m + 0.45, st, st, True, rt)
    elif condition_state == "ruin":
        # 4 hollow 0.40m (16-inch New-Law brick) perimeter walls with NO roof + interior rubble mound
        t = 0.40
        _add_box_walls(positions, normals, colors, indices, -hx, hx, hz - t, hz, 0.0, height_m, ft, st, True, st)
        _add_box_walls(positions, normals, colors, indices, -hx, hx, -hz, -hz + t, 0.0, height_m * 0.85, st, st, True, st)
        _add_box_walls(positions, normals, colors, indices, -hx, -hx + t, -hz + t, hz - t, 0.0, height_m * 0.9, st, st, True, st)
        _add_box_walls(positions, normals, colors, indices, hx - t, hx, -hz + t, hz - t, 0.0, height_m * 0.92, st, st, True, st)
        # Interior rubble mound
        _add_box_walls(positions, normals, colors, indices, -hx * 0.7, hx * 0.7, -hz * 0.7, hz * 0.7, 0.0, min(2.2, height_m * 0.2), 3, 3, True, 3)
    elif condition_state == "rebuilt":
        # Charlotte Gardens 24x48 ft raised ranch + pitched gable roof
        eave_h = height_m * 0.68
        _add_box_walls(positions, normals, colors, indices, -hx, hx, -hz, hz, 0.0, eave_h, ft, st, False, rt)
        # Pitched roof slopes
        _add_quad(positions, normals, colors, indices, (-hx - 0.25, eave_h, hz + 0.25), (hx + 0.25, eave_h, hz + 0.25), (hx + 0.25, height_m, 0.0), (-hx - 0.25, height_m, 0.0), rt)
        _add_quad(positions, normals, colors, indices, (hx + 0.25, eave_h, -hz - 0.25), (-hx - 0.25, eave_h, -hz - 0.25), (-hx - 0.25, height_m, 0.0), (hx + 0.25, height_m, 0.0), rt)
    else:
        # Vacant lot slab
        _add_box_walls(positions, normals, colors, indices, -hx, hx, -hz, hz, 0.0, 0.15, 2, 2, True, 2)

    pos_arr = np.asarray(positions, dtype=np.float32)
    nrm_arr = np.asarray(normals, dtype=np.float32)
    col_arr = np.asarray(colors, dtype=np.float32)
    idx_arr = np.asarray(indices, dtype=np.uint16)

    pos_bytes = pos_arr.tobytes()
    nrm_bytes = nrm_arr.tobytes()
    col_bytes = col_arr.tobytes()
    idx_bytes = idx_arr.tobytes()
    if len(idx_bytes) % 4 != 0:
        idx_bytes += b"\x00" * (4 - (len(idx_bytes) % 4))

    bin_blob = pos_bytes + nrm_bytes + col_bytes + idx_bytes
    if len(bin_blob) % 4 != 0:
        bin_blob += b"\x00" * (4 - (len(bin_blob) % 4))

    off_pos = 0
    off_nrm = len(pos_bytes)
    off_col = off_nrm + len(nrm_bytes)
    off_idx = off_col + len(col_bytes)

    gltf = {
        "asset": {"version": "2.0", "generator": "ChronoNYC-4D-ProceduralGLB-0.4"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": f"chrononyc_{condition_state}"}],
        "meshes": [{
            "primitives": [{
                "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
                "indices": 3,
                "mode": 4
            }]
        }],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": off_pos, "byteLength": len(pos_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_nrm, "byteLength": len(nrm_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_col, "byteLength": len(col_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_idx, "byteLength": len(idx_arr) * 2, "target": 34963},
        ],
        "accessors": [
            {
                "bufferView": 0, "componentType": 5126, "count": len(pos_arr), "type": "VEC3",
                "min": pos_arr.min(axis=0).tolist(), "max": pos_arr.max(axis=0).tolist()
            },
            {"bufferView": 1, "componentType": 5126, "count": len(nrm_arr), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": len(col_arr), "type": "VEC3"},
            {"bufferView": 3, "componentType": 5123, "count": len(idx_arr), "type": "SCALAR"},
        ],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    if len(json_bytes) % 4 != 0:
        json_bytes += b" " * (4 - (len(json_bytes) % 4))

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)  # 'glTF', v2
    json_hdr = struct.pack("<II", len(json_bytes), 0x4E4F534A)  # 'JSON'
    bin_hdr = struct.pack("<II", len(bin_blob), 0x004E4942)  # BIN chunk

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(header + json_hdr + json_bytes + bin_hdr + bin_blob)
    return out_path


def _triangulate_poly_enu_xy(ring_xy: list[tuple[float, float]]) -> tuple[list[tuple[float, float]], list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]]]:
    """Return CCW exterior ring vertices and CCW roof triangles inside a polygon."""
    from shapely.geometry import Polygon
    from shapely.ops import triangulate

    poly = Polygon(ring_xy)
    if not poly.is_valid:
        poly = poly.buffer(0)
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda g: g.area)
    if poly.is_empty or poly.area < 0.25:
        return [], []

    if not poly.exterior.is_ccw:
        poly = Polygon(list(reversed(poly.exterior.coords)))
    ext = [(float(x), float(y)) for x, y in list(poly.exterior.coords)[:-1]]
    if len(ext) < 3:
        return [], []

    roof_tris = []
    for t in triangulate(poly):
        if t.area > 1e-4 and poly.contains(t.representative_point()):
            p0, p1, p2 = [(float(x), float(y)) for x, y in list(t.exterior.coords)[:3]]
            cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
            if cross < 0:
                p1, p2 = p2, p1
            roof_tris.append((p0, p1, p2))
    return ext, roof_tris


def _add_quad_uv(
    positions: list,
    normals: list,
    colors: list,
    uvs: list,
    indices: list,
    p0: tuple,
    p1: tuple,
    p2: tuple,
    p3: tuple,
    uv0: tuple,
    uv1: tuple,
    uv2: tuple,
    uv3: tuple,
    tier: int,
) -> None:
    v0, v1, v2, v3 = np.array(p0), np.array(p1), np.array(p2), np.array(p3)
    n = np.cross(v1 - v0, v2 - v0)
    norm = np.linalg.norm(n)
    n = (n / norm).tolist() if norm > 1e-9 else [0.0, 1.0, 0.0]
    c = list(TIER_RGB.get(tier, TIER_RGB[3]))
    base = len(positions)
    positions.extend([p0, p1, p2, p3])
    normals.extend([n, n, n, n])
    colors.extend([c, c, c, c])
    uvs.extend([uv0, uv1, uv2, uv3])
    indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])


def build_footprint_polygon_glb(
    out_path: Path,
    ring_enu_xy: list[tuple[float, float]],
    height_m: float,
    condition_state: str = "intact",
    surface_tiers: dict[str, int] | None = None,
    base_y_m: float = 0.0,
) -> Path:
    """
    Extrude an arbitrary NYC building footprint ring (local ENU meters: East, North) into a
    spec-valid glTF 2.0 binary (.glb) in glTF Y-up convention (X=East, Y=Up, Z=-North),
    complete with POSITION, NORMAL, COLOR_0 (London Charter epistemic tier), and TEXCOORD_0.
    """
    tiers = surface_tiers or {"street_facade": 1, "side_rear": 2, "roof": 2}
    ft = tiers.get("street_facade", 1)
    st = tiers.get("side_rear", 2)
    rt = tiers.get("roof", 2)

    ext, roof_tris = _triangulate_poly_enu_xy(ring_enu_xy)
    if not ext or not roof_tris:
        raise ValueError(f"Degenerate footprint polygon for {out_path.name}")

    positions: list[tuple[float, float, float]] = []
    normals: list[list[float]] = []
    colors: list[list[float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    y0 = float(base_y_m)
    y1 = float(base_y_m + max(height_m, 1.5))

    def to_gltf(ex: float, ny: float, up: float) -> tuple[float, float, float]:
        return (ex, up, -ny)

    # Identify longest street-facing edge as epistemic 'street_facade'
    n_pts = len(ext)
    lengths = [math.hypot(ext[(i + 1) % n_pts][0] - ext[i][0], ext[(i + 1) % n_pts][1] - ext[i][1]) for i in range(n_pts)]
    front_idx = int(np.argmax(lengths)) if lengths else 0

    if condition_state == "ruin":
        # Open roofless perimeter walls with varied parapet heights + low interior rubble cap
        for i in range(n_pts):
            ax, ay = ext[i]
            bx, by = ext[(i + 1) % n_pts]
            wall_h = y1 * (0.98 if i == front_idx else 0.78 + 0.14 * ((i * 7) % 3) / 2.0)
            tier = ft if i == front_idx else st
            u_span = max(lengths[i] / 8.0, 0.25)
            v_span = max((wall_h - y0) / 8.0, 0.25)
            # Outer face
            _add_quad_uv(positions, normals, colors, uvs, indices, to_gltf(ax, ay, y0), to_gltf(bx, by, y0), to_gltf(bx, by, wall_h), to_gltf(ax, ay, wall_h), (0.0, 0.0), (u_span, 0.0), (u_span, v_span), (0.0, v_span), tier)
            # Inner charred wall face (reversed winding)
            _add_quad_uv(positions, normals, colors, uvs, indices, to_gltf(bx, by, y0), to_gltf(ax, ay, y0), to_gltf(ax, ay, wall_h), to_gltf(bx, by, wall_h), (0.0, 0.0), (u_span, 0.0), (u_span, v_span), (0.0, v_span), 3)
        rubble_y = y0 + min(2.0, height_m * 0.18)
        for p0, p1, p2 in roof_tris:
            base = len(positions)
            c = list(TIER_RGB[3])
            positions.extend([to_gltf(p0[0], p0[1], rubble_y), to_gltf(p1[0], p1[1], rubble_y), to_gltf(p2[0], p2[1], rubble_y)])
            normals.extend([[0.0, 1.0, 0.0]] * 3)
            colors.extend([c, c, c])
            uvs.extend([(p0[0] / 10.0, p0[1] / 10.0), (p1[0] / 10.0, p1[1] / 10.0), (p2[0] / 10.0, p2[1] / 10.0)])
            indices.extend([base, base + 1, base + 2])
    else:
        for i in range(n_pts):
            ax, ay = ext[i]
            bx, by = ext[(i + 1) % n_pts]
            tier = ft if i == front_idx else st
            u_span = max(lengths[i] / 8.0, 0.25)
            v_span = max((y1 - y0) / 8.0, 0.25)
            _add_quad_uv(positions, normals, colors, uvs, indices, to_gltf(ax, ay, y0), to_gltf(bx, by, y0), to_gltf(bx, by, y1), to_gltf(ax, ay, y1), (0.0, 0.0), (u_span, 0.0), (u_span, v_span), (0.0, v_span), tier)

        # Roof cap (slightly pitched peak for 'rebuilt' Charlotte Gardens feel or flat parapet for 'intact')
        cx = sum(p[0] for p in ext) / n_pts
        cy = sum(p[1] for p in ext) / n_pts
        roof_c = list(TIER_RGB.get(rt, TIER_RGB[2]))
        for p0, p1, p2 in roof_tris:
            base = len(positions)
            if condition_state == "rebuilt" and height_m < 9.0:
                peak_y = y1 + 1.2
                # Slight crown at centroid for low-rise residential roofs
                positions.extend([to_gltf(p0[0], p0[1], y1), to_gltf(p1[0], p1[1], y1), to_gltf(cx, cy, peak_y)])
                v0, v1, v2 = np.array(positions[-3]), np.array(positions[-2]), np.array(positions[-1])
                n = np.cross(v1 - v0, v2 - v0)
                norm = np.linalg.norm(n)
                n_list = (n / norm).tolist() if norm > 1e-9 else [0.0, 1.0, 0.0]
                normals.extend([n_list, n_list, n_list])
            else:
                positions.extend([to_gltf(p0[0], p0[1], y1), to_gltf(p1[0], p1[1], y1), to_gltf(p2[0], p2[1], y1)])
                normals.extend([[0.0, 1.0, 0.0]] * 3)
            colors.extend([roof_c, roof_c, roof_c])
            uvs.extend([(p0[0] / 10.0, p0[1] / 10.0), (p1[0] / 10.0, p1[1] / 10.0), (p2[0] / 10.0, p2[1] / 10.0)])
            indices.extend([base, base + 1, base + 2])

    pos_arr = np.asarray(positions, dtype=np.float32)
    nrm_arr = np.asarray(normals, dtype=np.float32)
    col_arr = np.asarray(colors, dtype=np.float32)
    uv_arr = np.asarray(uvs, dtype=np.float32)
    idx_dtype = np.uint32 if len(positions) > 65535 else np.uint16
    idx_comp = 5125 if idx_dtype is np.uint32 else 5123
    idx_arr = np.asarray(indices, dtype=idx_dtype)

    pos_bytes = pos_arr.tobytes()
    nrm_bytes = nrm_arr.tobytes()
    col_bytes = col_arr.tobytes()
    uv_bytes = uv_arr.tobytes()
    idx_bytes = idx_arr.tobytes()
    if len(idx_bytes) % 4 != 0:
        idx_bytes += b"\x00" * (4 - (len(idx_bytes) % 4))

    bin_blob = pos_bytes + nrm_bytes + col_bytes + uv_bytes + idx_bytes
    off_pos = 0
    off_nrm = off_pos + len(pos_bytes)
    off_col = off_nrm + len(nrm_bytes)
    off_uv = off_col + len(col_bytes)
    off_idx = off_uv + len(uv_bytes)

    gltf = {
        "asset": {"version": "2.0", "generator": "ChronoNYC-4D-ProceduralGLB-0.5-Polygon"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": f"chrononyc_poly_{condition_state}"}],
        "meshes": [{
            "primitives": [{
                "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "TEXCOORD_0": 3},
                "indices": 4,
                "mode": 4,
            }]
        }],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": off_pos, "byteLength": len(pos_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_nrm, "byteLength": len(nrm_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_col, "byteLength": len(col_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_uv, "byteLength": len(uv_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": off_idx, "byteLength": len(idx_arr) * idx_arr.itemsize, "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(pos_arr), "type": "VEC3", "min": pos_arr.min(axis=0).tolist(), "max": pos_arr.max(axis=0).tolist()},
            {"bufferView": 1, "componentType": 5126, "count": len(nrm_arr), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": len(col_arr), "type": "VEC3"},
            {"bufferView": 3, "componentType": 5126, "count": len(uv_arr), "type": "VEC2"},
            {"bufferView": 4, "componentType": idx_comp, "count": len(idx_arr), "type": "SCALAR"},
        ],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    if len(json_bytes) % 4 != 0:
        json_bytes += b" " * (4 - (len(json_bytes) % 4))

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    json_hdr = struct.pack("<II", len(json_bytes), 0x4E4F534A)
    bin_hdr = struct.pack("<II", len(bin_blob), 0x004E4942)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(header + json_hdr + json_bytes + bin_hdr + bin_blob)
    return out_path
