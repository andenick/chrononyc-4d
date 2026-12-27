#!/usr/bin/env python3
"""CLI for P2 Sanborn SamGeo2 + Tiled 768x768 Gemini VLM Feist Vectorization."""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from chrononyc.p2_sanborn_vectorize import (
    SanbornPlateSpec,
    probe_loc_sanborn_iiif,
    run_sanborn_vectorize,
)
from chrononyc.p2_vault_pipeline import get_pilot_bbox_wgs84


def main() -> int:
    ap = argparse.ArgumentParser(description="ChronoNYC 4D P2 Sanborn Vectorization")
    ap.add_argument("--plate-id", help="Required for live extraction")
    ap.add_argument("--pilot", choices=("charlotte_st", "eastern_pkwy"), default="charlotte_st")
    ap.add_argument("--pub-year", type=int)
    ap.add_argument("--source-url", help="Source manifest for this plate")
    ap.add_argument("--bounds-wgs84", type=float, nargs=4, metavar=("WEST", "SOUTH", "EAST", "NORTH"),
                    help="Registered north-up plate extent, required for live extraction")
    ap.add_argument("--width", type=int, default=2048)
    ap.add_argument("--height", type=int, default=1536)
    ap.add_argument("--image", type=Path, help="Optional local raster plate path")
    ap.add_argument("--backend", choices=("cpu_dry_run", "samgeo2", "gemini_vlm"), default="cpu_dry_run")
    ap.add_argument("--save-raster-to-public", action="store_true")
    ap.add_argument("--allow-cpu", action="store_true")
    ap.add_argument("--as-of", type=date.fromisoformat, help="Reference date YYYY-MM-DD for Sanborn PD rollover")
    ap.add_argument("--probe-loc", action="store_true", help="Probe LOC Sanborn IIIF collection availability")
    ap.add_argument("--out", type=Path, default=Path("/tmp/chrononyc_p2_sanborn.json"))
    args = ap.parse_args()

    if args.backend != "cpu_dry_run" and not all(
        (args.image, args.plate_id, args.pub_year, args.source_url, args.bounds_wgs84)
    ):
        ap.error("Live extraction requires --image, --plate-id, --pub-year, --source-url and --bounds-wgs84")
    b = get_pilot_bbox_wgs84(args.pilot)
    spec = SanbornPlateSpec(
        plate_id=args.plate_id or "nypl_bx_v14_p39_1901",
        pilot_slug=args.pilot,
        pub_year=args.pub_year if args.pub_year is not None else 1901,
        source_url=args.source_url or "https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34",
        bounds_wgs84=tuple(args.bounds_wgs84) if args.bounds_wgs84 else (b["west"], b["south"], b["east"], b["north"]),
    )
    res = run_sanborn_vectorize(
        spec=spec,
        image_size=(args.width, args.height),
        out_path=args.out,
        backend=args.backend,
        image_path=args.image,
        save_raster_to_public=args.save_raster_to_public,
        allow_cpu=args.allow_cpu,
        as_of=args.as_of,
    )
    if args.probe_loc:
        res["loc_probe"] = probe_loc_sanborn_iiif()
        args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"policy": res["policy"], "tile_count": res["tile_count"], "extraction_count": res["extraction_count"], "out": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
