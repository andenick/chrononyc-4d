#!/usr/bin/env python3
"""CLI for P2 COLMAP 4.2.1+ (ALIKED/DISK) + standalone gsplat >=1.5.3 + offline gotiler -> .spz."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from chrononyc.p2_splat_pipeline import (
    build_splat_execution_dag,
    execute_splat_dag,
    validate_spz_manifest,
)


def main() -> int:
    ap = argparse.ArgumentParser(description="ChronoNYC 4D P2 3DGS / .spz Pipeline")
    ap.add_argument("--pilot", choices=("charlotte_st", "eastern_pkwy"), default="charlotte_st")
    ap.add_argument("--hero-block", default="2966")
    ap.add_argument("--feature-extractor", default="aliked")
    ap.add_argument("--source-license-tier", default="public_domain_cc0")
    ap.add_argument("--out-dir", type=Path, default=Path("/tmp/chrononyc_splat"))
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--verify-spz-manifest", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    if args.verify_spz_manifest:
        doc = json.loads(args.verify_spz_manifest.read_text(encoding="utf-8"))
        res = validate_spz_manifest(doc)
        print(json.dumps(res, indent=2))
        return 0

    cfg = {
        "pilot_slug": args.pilot,
        "hero_block": args.hero_block,
        "feature_extractor": args.feature_extractor,
        "mapper": "colmap_global",
        "colmap_version": "4.2.1",
        "splat_trainer": "gsplat",
        "gsplat_min_version": "1.5.3",
        "gotiler_mode": "offline_local_cli",
        "source_license_tier": args.source_license_tier,
        "ml_components_used": [],
    }
    dag = build_splat_execution_dag(cfg, args.out_dir)
    if args.execute and not args.plan_only:
        dag["execution"] = execute_splat_dag(dag)
    text = json.dumps(dag, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
