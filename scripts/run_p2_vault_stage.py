#!/usr/bin/env python3
"""CLI for P2 Cold-Vault Topology, CityGML Pilot Clipper, LiDAR Plan & USGS Fiducial Checks."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from chrononyc.p2_vault_pipeline import (
    build_lidar_clip_plan,
    clip_citygml_to_pilot_bbox,
    validate_usgs_fiducial_margins,
    validate_vault_topology,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser(description="ChronoNYC 4D P2 Cold-Vault Stage")
    ap.add_argument("--vault-root", type=Path, required=True, help="External cold-vault path (outside Google Drive)")
    ap.add_argument("--pilot", choices=("charlotte_st", "eastern_pkwy", "both"), default="both")
    ap.add_argument("--drive-sync-root", type=Path, action="append", default=[], help="Optional Drive-synced dir to enforce 64 MB rule")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--clip-citygml", type=Path, help="Path to DA_WISE_GML.zip or .gml/.xml")
    ap.add_argument("--out-geojson", type=Path, help="Output GeoJSON path when clipping CityGML")
    ap.add_argument("--check-fiducials", type=Path, nargs="*", default=[], help="USGS EROS frame image(s) to verify uncropped borders")
    ap.add_argument("--json-out", type=Path, help="Optional JSON receipt output path")
    args = ap.parse_args()

    pilots = ["charlotte_st", "eastern_pkwy"] if args.pilot == "both" else [args.pilot]
    report: dict = {
        "topology": validate_vault_topology(
            args.vault_root,
            drive_sync_roots=args.drive_sync_root,
            repo_root=REPO_ROOT,
        ),
        "lidar_plans": {p: build_lidar_clip_plan(p, args.vault_root) for p in pilots},
    }

    if report["topology"]["passed"] and not args.validate_only:
        if args.clip_citygml:
            if len(pilots) != 1:
                ap.error("--clip-citygml requires a single --pilot (charlotte_st or eastern_pkwy)")
            out_gj = args.out_geojson or (args.vault_root / "citygml" / f"{pilots[0]}_citygml_clipped.geojson")
            report["citygml_clip"] = clip_citygml_to_pilot_bbox(args.clip_citygml, pilots[0], out_gj)
        if args.check_fiducials:
            report["fiducial_checks"] = [validate_usgs_fiducial_margins(p) for p in args.check_fiducials]

    text = json.dumps(report, indent=2) + "\n"
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0 if report["topology"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
