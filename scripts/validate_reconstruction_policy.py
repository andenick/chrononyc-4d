#!/usr/bin/env python3
"""
ChronoNYC 4D Reconstruction Policy v2.0 — Strict Automated Compliance Validator.

Enforces Rules P1-P4 across compiled binary .glb meshes, tileset.json, and PostGIS 003:
  P1: ZERO vertices with COLOR_1.a > 0.0 on ANY monument_*, infrastructure_reservoir, or ruin_shell_fire_damaged .glb.
  P2: 100% of compiled tileset entries carry valid Policy v2.0 dossier metadata and PostGIS audit has 0 violations.
  P3: Soldiers' & Sailors' Arch centroid within <= 3.0 m of surveyed BIN 3347227 (-73.969905, 40.672996);
      Central Library centroid within <= 5.0 m of surveyed BIN 3029665 (-73.968090, 40.672141).
  P4: r2_dist total <= 45 MB, active pilot+shared <= 25 MB, 0 files > 10 MB.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import struct
import sys
from pathlib import Path

import numpy as np
import psycopg
from pyproj import Transformer

from chrononyc.reconstruction_policy import ZERO_WINDOW_CATEGORIES

REPO_ROOT = Path(__file__).resolve().parent.parent
PG_DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)


def _read_glb(path: Path) -> tuple[dict, bytes]:
    raw = path.read_bytes()
    if raw[:4] != b"glTF":
        raise ValueError(f"Invalid GLB magic on {path}")
    json_len = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20:20 + json_len].decode("utf-8"))
    bin_off = 20 + json_len + 8
    return gltf, raw[bin_off:]


def _max_color1_alpha(glb_path: Path) -> tuple[float, int, list[str]]:
    gltf, bin_blob = _read_glb(glb_path)
    max_a = 0.0
    prim_count = 0
    mats = [m.get("name", "") for m in gltf.get("materials", [])]
    bvs = gltf.get("bufferViews", [])
    accs = gltf.get("accessors", [])
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            prim_count += 1
            c1_idx = prim.get("attributes", {}).get("COLOR_1")
            if c1_idx is None:
                continue
            acc = accs[c1_idx]
            if acc["type"] != "VEC4":
                continue
            bv = bvs[acc["bufferView"]]
            start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            cnt = acc["count"]
            arr = np.frombuffer(bin_blob, dtype=np.float32, count=cnt * 4, offset=start).reshape(cnt, 4)
            if cnt > 0:
                max_a = max(max_a, float(arr[:, 3].max()))
    return max_a, prim_count, mats


def _dir_bytes(path: Path) -> int:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    errors: list[str] = []
    protected_checked = 0
    total_tiles = 0

    for sub in ("pilot_zone_a_charlotte_st", "pilot_zone_b_eastern_pkwy"):
        ts_path = REPO_ROOT / "r2_dist" / sub / "tileset.json"
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        origin_lon, origin_lat, origin_h = ts["root"]["extras"]["origin_wgs84"]
        t_4979_4978 = Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)
        x0, y0, z0 = t_4979_4978.transform(origin_lon, origin_lat, origin_h)
        lon_r, lat_r = math.radians(origin_lon), math.radians(origin_lat)
        sl, cl = math.sin(lat_r), math.cos(lat_r)
        so, co = math.sin(lon_r), math.cos(lon_r)
        east_u = np.array([-so, co, 0.0])
        north_u = np.array([-sl * co, -sl * so, cl])
        origin_vec = np.array([x0, y0, z0])

        def _enu(lon: float, lat: float) -> tuple[float, float]:
            X, Y, Z = t_4979_4978.transform(lon, lat, origin_h)
            d = np.array([X, Y, Z]) - origin_vec
            return float(d @ east_u), float(d @ north_u)

        for child in ts["root"]["children"]:
            total_tiles += 1
            ex = child["extras"]
            uid = ex["building_uid"]
            cat = ex.get("structure_category")
            glb_p = REPO_ROOT / "r2_dist" / sub / child["content"]["uri"]
            if not glb_p.exists():
                errors.append(f"Missing GLB: {glb_p}")
                continue
            max_a, prim_count, mats = _max_color1_alpha(glb_p)

            # Rule P1: zero window vertices on monuments, reservoirs, ruins
            if cat in ZERO_WINDOW_CATEGORIES:
                protected_checked += 1
                if ex.get("allow_shader_windows") is not False or ex.get("fenestration_style") != 0:
                    errors.append(f"P1 metadata fail on {uid}: cat={cat}, allow={ex.get('allow_shader_windows')}, style={ex.get('fenestration_style')}")
                if max_a > 1e-6:
                    errors.append(f"P1 BINARY GLB FAIL on {uid} ({cat}): found COLOR_1.a={max_a:.3f} (>0 windows!)")

            # Rule P2: valid Policy v2.0 metadata
            if ex.get("policy_version") != "2.0.0" or not cat:
                errors.append(f"P2 missing Policy v2.0 metadata on {uid}")

            # Rule P3: exact surveyed placement for Arch & Central Library
            box = child["boundingVolume"]["box"]
            bx, by = float(box[0]), float(box[1])
            if uid == "bldg_bk_gap_arch_1892":
                ex_e, ex_n = _enu(-73.969905, 40.672996)
                dist = math.hypot(bx - ex_e, by - ex_n)
                if dist > 3.0:
                    errors.append(f"P3 Arch offset too large: {dist:.2f} m (> 3.0 m)")
                else:
                    print(f"P3 PASS: Arch BIN 3347227 offset={dist:.2f} m, prims={prim_count}, mats={mats}, max_win_a={max_a:.3f}")
            elif uid == "bldg_bk_central_library_1941":
                ex_e, ex_n = _enu(-73.968090, 40.672141)
                dist = math.hypot(bx - ex_e, by - ex_n)
                if dist > 5.0:
                    errors.append(f"P3 Central Library offset too large: {dist:.2f} m (> 5.0 m)")
                else:
                    print(f"P3 PASS: Central Library BIN 3029665 offset={dist:.2f} m, prims={prim_count}, mats={mats}")

    # Rule P2b: PostGIS 003 SQL audit
    with psycopg.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pilot_slug, total_dossiers, compliant_count, zero_window_protected_count, window_bleed_violations FROM citydb.v_chrononyc_policy_compliance_audit ORDER BY pilot_slug")
            rows = cur.fetchall()
            if len(rows) != 2:
                errors.append(f"P2 SQL audit expected 2 pilots, got {len(rows)}")
            for r in rows:
                print(f"P2 SQL AUDIT: {r}")
                if r[4] != 0 or r[1] != r[2]:
                    errors.append(f"P2 SQL audit failure: {r}")

    # Rule P4: R2 & file size budgets
    pa_mb = _dir_bytes(REPO_ROOT / "r2_dist" / "pilot_zone_a_charlotte_st") / (1024 * 1024)
    pb_mb = _dir_bytes(REPO_ROOT / "r2_dist" / "pilot_zone_b_eastern_pkwy") / (1024 * 1024)
    sh_mb = _dir_bytes(REPO_ROOT / "r2_dist" / "shared") / (1024 * 1024)
    tot_mb = pa_mb + pb_mb + sh_mb
    active_mb = max(pa_mb, pb_mb) + sh_mb
    print(f"P4 BUDGETS: pilot_a={pa_mb:.2f} MB, pilot_b={pb_mb:.2f} MB, shared={sh_mb:.2f} MB, active={active_mb:.2f} MB (<=25), total={tot_mb:.2f} MB (<=45)")
    if active_mb > 25.0:
        errors.append(f"P4 active R2 payload {active_mb:.2f} MB exceeds 25 MB")
    if tot_mb > 45.0:
        errors.append(f"P4 total r2_dist {tot_mb:.2f} MB exceeds 45 MB")
    for p in (REPO_ROOT / "r2_dist").rglob("*"):
        if p.is_file() and p.stat().st_size > 10 * 1024 * 1024:
            errors.append(f"P4 file > 10 MB: {p}")

    if errors:
        print("POLICY v2.0 VALIDATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1 if args.strict else 0

    print(f"POLICY v2.0 VALIDATION PASSED: {total_tiles} tiles checked, {protected_checked} zero-window protected structures verified (0 violations).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
