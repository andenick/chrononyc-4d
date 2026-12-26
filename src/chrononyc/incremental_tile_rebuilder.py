"""
Sprint 10: SHA-256 Content-Hashed Incremental Leaf-Tile Rebuilder & Detail Readiness Score.

Recompiles ONLY dirty building_uid .glb leaves (< 1.0 s/building) without churning sibling
tiles or root tileset.json URIs when spatial bounding boxes remain invariant (H16 / ADR-017).
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any, Callable


def compute_building_content_sha256(record: dict[str, Any]) -> str:
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def rebuild_dirty_leaf_tiles(
    records: list[dict[str, Any]],
    hashes_path: Path,
    mesh_dir: Path,
    compile_fn: Callable[[dict[str, Any], Path], Path],
) -> dict[str, Any]:
    """
    Compare each building record's SHA-256 against hashes_path and invoke compile_fn
    ONLY for new or modified building_uids.
    """
    t0 = time.perf_counter()
    prev_hashes: dict[str, str] = {}
    if hashes_path.exists():
        prev_hashes = json.loads(hashes_path.read_text(encoding="utf-8"))

    next_hashes: dict[str, str] = {}
    rebuilt: list[str] = []
    skipped = 0

    mesh_dir.mkdir(parents=True, exist_ok=True)
    for rec in records:
        uid = rec["building_uid"]
        digest = compute_building_content_sha256(rec)
        next_hashes[uid] = digest
        out_glb = mesh_dir / f"{uid}.glb"
        if prev_hashes.get(uid) == digest and out_glb.exists():
            skipped += 1
            continue
        compile_fn(rec, out_glb)
        rebuilt.append(uid)

    hashes_path.parent.mkdir(parents=True, exist_ok=True)
    hashes_path.write_text(json.dumps(next_hashes, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    elapsed_s = time.perf_counter() - t0
    per_bldg_s = (elapsed_s / len(rebuilt)) if rebuilt else 0.0
    return {
        "total_buildings": len(records),
        "rebuilt_count": len(rebuilt),
        "skipped_unchanged": skipped,
        "rebuilt_uids": rebuilt[:20],
        "elapsed_seconds": round(elapsed_s, 4),
        "seconds_per_rebuilt_building": round(per_bldg_s, 4),
    }


def compute_detail_readiness(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    if total == 0:
        return {"total": 0, "pct_t1_t2_facade": 0.0, "pct_c1_c2_color": 0.0, "pct_lod25_or_lod3": 0.0}
    t12 = sum(1 for r in records if int((r.get("surface_epistemic_tiers") or {}).get("street_facade", 3)) <= 2)
    c12 = sum(1 for r in records if int(r.get("color_epistemic_tier", 3)) <= 2)
    lod = sum(1 for r in records if r.get("lod_target", "lod2_5_grammar") in ("lod2_5_grammar", "lod3_hero"))
    return {
        "total": total,
        "pct_t1_t2_facade": round(100.0 * t12 / total, 1),
        "pct_c1_c2_color": round(100.0 * c12 / total, 1),
        "pct_lod25_or_lod3": round(100.0 * lod / total, 1),
    }
