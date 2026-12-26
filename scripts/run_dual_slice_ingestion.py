#!/usr/bin/env python3
"""CLI entrypoint for Sprint 3 live dual-slice Green-tier spatial ingestion."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from chrononyc.dual_slice_pipeline import run_dual_slice_ingestion


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    pg_dsn = os.environ.get(
        "CHRONONYC_PG_DSN",
        "host=127.0.0.1 port=5439 dbname=chrononyc_4d user=chrononyc password=change_me_local_only",
    )
    parser = argparse.ArgumentParser()
    parser.add_argument("--buildings-only", action="store_true", help="Refresh DOITT and MapPLUTO, reusing cached imagery and LOC counts")
    summary = run_dual_slice_ingestion(repo_root, pg_dsn, buildings_only=parser.parse_args().buildings_only)
    print("\n=== INGESTION COMPLETE ===")
    for slug, info in summary["pilots"].items():
        print(
            f"  {slug}: {info['building_count']} buildings "
            f"({info['showcase_building_count']} showcase), "
            f"{info['loc_pd_sanborn_count']} LOC PD Sanborns"
        )
    print(f"  PostGIS: {summary['postgis']}")


if __name__ == "__main__":
    main()
