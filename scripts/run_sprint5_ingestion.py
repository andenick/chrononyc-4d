#!/usr/bin/env python3
"""Sprint 5 Runner: Updated Pilot BBLs, PostGIS 002, NOAA USW00094728 + Pre-1912 Snowpack, NYPL IIIF v3 & Trees."""
from __future__ import annotations

import json
import os
from pathlib import Path

import psycopg

from chrononyc.dual_slice_pipeline import (
    PILOT_ZONES,
    _http_session,
    fetch_socrata_buildings,
    fetch_socrata_mappluto,
    join_and_save_duckdb,
    load_into_postgis,
)
from chrononyc.historic_address_crosswalk import load_wave6_findings_into_postgis_002
from chrononyc.iiif_nypl_allmaps_ingestor import fetch_nyc_parks_trees, resolve_iiif_mirrors
from chrononyc.weather_ingestor import (
    download_ghcn_csv_gz,
    export_compact_weather_gz,
    load_weather_into_postgis,
    parse_and_synthesize_daily_records,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
PG_DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)


def main() -> int:
    out_root = REPO_ROOT / "data" / "processed" / "tier_green_pd_cc"
    out_root.mkdir(parents=True, exist_ok=True)
    raw_weather = REPO_ROOT / "data" / "raw" / "weather" / "USW00094728.csv.gz"
    weather_gz = out_root / "usw00094728_daily_1869_2026.json.gz"
    viewer_data = REPO_ROOT / "viewer" / "public" / "data"
    viewer_data.mkdir(parents=True, exist_ok=True)
    duckdb_path = out_root / "chrononyc_dual_slice.duckdb"

    print("=== Sprint 5.1: Re-ingesting Dual-Slice Buildings (incl. P.S. 61 2939/45, Turner Towers 1179/47 & 35 EPkwy 1961 fix) ===")
    session = _http_session()
    features_by_pilot = {}
    for slug, cfg in PILOT_ZONES.items():
        bldg_fc = fetch_socrata_buildings(session, cfg)
        pluto_rows = fetch_socrata_mappluto(session, cfg)
        out_geojson = out_root / f"{slug}_buildings.geojson"
        joined = join_and_save_duckdb(cfg, bldg_fc, pluto_rows, out_geojson, duckdb_path)
        features_by_pilot[slug] = joined
        print(f"  {slug}: {len(joined)} joined buildings ({sum(1 for f in joined if f['properties']['is_showcase_block'])} showcase)")
    pg001 = load_into_postgis(PG_DSN, features_by_pilot)
    print(f"  PostGIS 001 refreshed: {pg001}")

    print("\n=== Sprint 5.2: NOAA GHCN-Daily USW00094728 + Pre-1912 Degree-Day Snowpack ===")
    download_ghcn_csv_gz(raw_weather)
    records = parse_and_synthesize_daily_records(raw_weather)
    w_summary = export_compact_weather_gz(records, weather_gz)
    (viewer_data / weather_gz.name).write_bytes(weather_gz.read_bytes())
    w_loaded = load_weather_into_postgis(PG_DSN, records)
    print(f"  Days parsed: {w_summary['total_days']} ({w_summary['coverage_start']}..{w_summary['coverage_end']})")
    print(f"  Pre-1912 observed SNWD days: {w_summary['pre_1912_snwd_observed_days']} | gz bytes: {w_summary['gz_bytes']} | PG rows: {w_loaded}")
    for dt, obs in w_summary["snapshots"].items():
        print(f"    {dt}: {obs}")

    print("\n=== Sprint 5.3: NYPL IIIF v3 Mirrors (excl. Princeton/Richmond; ADR-019 DORIS DISABLED) ===")
    iiif_manifest = REPO_ROOT / "research" / "wave6_hyperplan" / "catalogs" / "WS16_iiif_mirrors_manifest.json"
    iiif_out = out_root / "iiif_mirrors_resolved.json"
    resolved = resolve_iiif_mirrors(iiif_manifest, iiif_out)
    (viewer_data / iiif_out.name).write_bytes(iiif_out.read_bytes())
    print(f"  Verified mirrors: {resolved['verified_mirrors_count']} | ADR-019 DORIS enabled: {resolved['adr019_doris_extractor_enabled']}")
    for slug, items in resolved["nypl_iiif_v3_manifests"].items():
        print(f"    {slug}: {[(x['uuid'][:8], x['http_status'], x['canvas_count']) for x in items]}")

    print("\n=== Sprint 5.4: NYC Parks Forestry Street Trees (uvpi-gqnh) + Historic Canopy Anchors ===")
    tree_meta = {}
    for slug in PILOT_ZONES:
        t_out = out_root / f"{slug}_trees.geojson"
        meta = fetch_nyc_parks_trees(slug, t_out)
        (viewer_data / t_out.name).write_bytes(t_out.read_bytes())
        tree_meta[slug] = meta
        print(f"  {slug} trees: {meta}")

    print("\n=== Sprint 5.5: PostGIS 002 Findings, Crosswalk & Readiness View ===")
    findings_dir = REPO_ROOT / "research" / "wave6_hyperplan" / "findings"
    pg002 = load_wave6_findings_into_postgis_002(PG_DSN, findings_dir)
    print(f"  PostGIS 002 loaded: {pg002}")

    with psycopg.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM citydb.v_chrononyc_detail_readiness_score ORDER BY pilot_slug")
            readiness = cur.fetchall()
            print(f"  v_chrononyc_detail_readiness_score: {readiness}")

    sprint5_summary = {
        "postgis_001": pg001,
        "postgis_002": pg002,
        "weather": {k: v for k, v in w_summary.items() if k != "snapshots"},
        "weather_snapshots": w_summary["snapshots"],
        "trees": tree_meta,
        "iiif_mirrors_count": resolved["verified_mirrors_count"],
        "adr019_doris_enabled": resolved["adr019_doris_extractor_enabled"],
        "princeton_excluded": resolved["princeton_excluded"],
    }
    (out_root / "sprint5_summary.json").write_text(json.dumps(sprint5_summary, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
