#!/usr/bin/env python3
"""CLI for P2 MicMac v1.2.0 (CeCILL-B) ReSampFid + Time-SIFT DSM & CPU Elevation Delta."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from chrononyc.p2_micmac_timesift import (
    DEFAULT_EPOCHS,
    build_micmac_timesift_dag,
    compute_epoch_dsm_clearance_deltas,
    execute_micmac_dag,
)
from chrononyc.p2_vault_pipeline import get_pilot_bbox_wgs84

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser(description="ChronoNYC 4D P2 MicMac Time-SIFT DSM")
    ap.add_argument("--pilot", choices=("charlotte_st", "eastern_pkwy"), default="charlotte_st")
    ap.add_argument("--vault-usgs", type=Path, required=True, help="Vault USGS EROS stereo frames dir")
    ap.add_argument("--work-dir", type=Path, default=Path("/tmp/chrononyc_micmac"))
    ap.add_argument("--gcp-path", type=Path, help="MicMac 3D ground control XML, paired with SaisieAppuis.xml")
    ap.add_argument("--epochs", type=int, nargs="+", default=list(DEFAULT_EPOCHS))
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--dsm-delta", action="store_true", help="Compute CPU DSM clearance deltas from two .npy grids")
    ap.add_argument("--dsm-before", type=Path)
    ap.add_argument("--dsm-after", type=Path)
    ap.add_argument("--parcels-geojson", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    if args.dsm_delta:
        if not (args.dsm_before and args.dsm_after and args.parcels_geojson):
            ap.error("--dsm-delta requires --dsm-before, --dsm-after, and --parcels-geojson")
        b = get_pilot_bbox_wgs84(args.pilot)
        parcels = json.loads(args.parcels_geojson.read_text(encoding="utf-8"))["features"]
        deltas = compute_epoch_dsm_clearance_deltas(
            np.load(args.dsm_before),
            np.load(args.dsm_after),
            (b["west"], b["south"], b["east"], b["north"]),
            parcels,
            epoch_before=min(args.epochs),
            epoch_after=max(args.epochs),
        )
        text = json.dumps({"pilot_slug": args.pilot, "deltas": deltas}, indent=2) + "\n"
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(text, encoding="utf-8")
        print(text, end="")
        return 0

    dag = build_micmac_timesift_dag(
        pilot_slug=args.pilot,
        epochs=args.epochs,
        vault_usgs_dir=args.vault_usgs,
        work_dir=args.work_dir,
        gcp_path=args.gcp_path or args.vault_usgs / "Appuis.xml",
    )
    if args.execute and not args.plan_only:
        dag["execution"] = execute_micmac_dag(dag)
    text = json.dumps(dag, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
