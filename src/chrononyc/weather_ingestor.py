"""
NOAA NCEI GHCN-Daily Central Park Observatory (USW00094728) Weather Spine Ingestor (Sprint 5).

Enforces Wave 6-10 Amendment (RT-08 / ADR-020):
- Live keyless download: https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00094728.csv.gz
- Raw SNWD (snow depth on ground) is missing before 1912-01-01 EXCEPT 1888-03-12 (254 mm).
- Pre-1912 degree-day snowpack accumulation/melt synthesizer produces continuous snwd_effective_mm
  (yielding 330.0 mm on 1888-03-13 from Mar 12 254 mm + Mar 13 76 mm SNOW with freezing TMAX=-11.1 C).
- Computes cumulative YTD Growing Degree Days base 10 C (gdd_base10c_cum_ytd).
- Exports compact <1 MB JSON.gz rollup for browser DecompressionStream("gzip") + PostGIS bulk load.
"""
from __future__ import annotations

import csv
import datetime
import gzip
import json
from pathlib import Path
from typing import Any

import psycopg
import requests

NOAA_STATION_ID = "USW00094728"
NOAA_CSV_GZ_URL = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00094728.csv.gz"
USER_AGENT = "ChronoNYC-4D-Research/0.6 (NOAA GHCN-Daily PD ingestion)"

VERIFIED_MOMENT_DATES: tuple[dict[str, Any], ...] = (
    {
        "snapshot_id": "snap_1888_03_13_blizzard",
        "pilot_slug": "eastern_pkwy",
        "date": "1888-03-13",
        "iso_datetime": "1888-03-13T09:00:00-05:00",
        "year": 1888,
        "doy": 73,
        "solar_hour": 9.0,
        "label": "1888-03-13 Blizzard",
        "title": "Great Blizzard of 1888 (Synthesized 330 mm Snowpack)",
    },
    {
        "snapshot_id": "snap_1924_06_15_summer_reservoir",
        "pilot_slug": "eastern_pkwy",
        "date": "1924-06-15",
        "iso_datetime": "1924-06-15T14:00:00-04:00",
        "year": 1924,
        "doy": 167,
        "solar_hour": 14.0,
        "label": "1924-06-15 Reservoir",
        "title": "Mid-June 1924 Open Mount Prospect Reservoir & Canopy",
    },
    {
        "snapshot_id": "snap_1941_02_01_library_opening",
        "pilot_slug": "eastern_pkwy",
        "date": "1941-02-01",
        "iso_datetime": "1941-02-01T12:00:00-05:00",
        "year": 1941,
        "doy": 32,
        "solar_hour": 12.0,
        "label": "1941-02-01 Library",
        "title": "Central Library Opening Day (51 mm Snow Cover)",
    },
    {
        "snapshot_id": "snap_1977_07_13_blackout_2136",
        "pilot_slug": "charlotte_st",
        "date": "1977-07-13",
        "iso_datetime": "1977-07-13T21:36:00-04:00",
        "year": 1977,
        "doy": 194,
        "solar_hour": 21.6,
        "label": "1977-07-13 Blackout",
        "title": "1977 NYC Blackout Grid Collapse (21:36 EDT, FERC-Verified)",
    },
    {
        "snapshot_id": "snap_1977_10_05_carter_walk",
        "pilot_slug": "charlotte_st",
        "date": "1977-10-05",
        "iso_datetime": "1977-10-05T11:30:00-04:00",
        "year": 1977,
        "doy": 278,
        "solar_hour": 11.5,
        "label": "1977-10-05 Carter",
        "title": "Carter Charlotte St Walk (NARA NAID 176392)",
    },
    {
        "snapshot_id": "snap_1996_10_20_autumn_rain",
        "pilot_slug": "eastern_pkwy",
        "date": "1996-10-20",
        "iso_datetime": "1996-10-20T15:30:00-04:00",
        "year": 1996,
        "doy": 294,
        "solar_hour": 15.5,
        "label": "1996-10-20 Rain",
        "title": "Mid-Oct 1996 Autumn Foliage & Wet Pavement (3.8 mm Rain)",
    },
)


def download_ghcn_csv_gz(dest_path: Path, force: bool = False) -> Path:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    if dest_path.exists() and dest_path.stat().st_size > 1_000_000 and not force:
        return dest_path
    resp = requests.get(NOAA_CSV_GZ_URL, headers={"User-Agent": USER_AGENT}, timeout=60)
    resp.raise_for_status()
    dest_path.write_bytes(resp.content)
    return dest_path


def parse_and_synthesize_daily_records(csv_gz_path: Path) -> list[dict[str, Any]]:
    """
    Parse GHCN-Daily station CSV.GZ into continuous chronological daily dicts
    with degree-day pre-1912 snowpack synthesis and cumulative YTD GDD base 10 C.
    """
    by_date: dict[str, dict[str, float | None]] = {}
    with gzip.open(csv_gz_path, "rt", encoding="utf-8", errors="replace") as fh:
        reader = csv.reader(fh)
        for row in reader:
            if len(row) < 4:
                continue
            station, ymd, elem, raw_val = row[0], row[1], row[2], row[3]
            if station != NOAA_STATION_ID:
                continue
            if elem not in ("TMAX", "TMIN", "PRCP", "SNOW", "SNWD"):
                continue
            if len(ymd) != 8:
                continue
            # GHCN units: TMAX/TMIN/PRCP in tenths; SNOW/SNWD in whole mm
            try:
                val = float(raw_val)
            except ValueError:
                continue
            if val <= -9990.0:
                continue
            iso_date = f"{ymd[0:4]}-{ymd[4:6]}-{ymd[6:8]}"
            rec = by_date.get(iso_date)
            if rec is None:
                rec = {"tmax_c": None, "tmin_c": None, "prcp_mm": None, "snow_mm": None, "snwd_obs_mm": None}
                by_date[iso_date] = rec
            if elem == "TMAX":
                rec["tmax_c"] = round(val / 10.0, 1)
            elif elem == "TMIN":
                rec["tmin_c"] = round(val / 10.0, 1)
            elif elem == "PRCP":
                rec["prcp_mm"] = round(max(0.0, val / 10.0), 1)
            elif elem == "SNOW":
                rec["snow_mm"] = round(max(0.0, val), 1)
            elif elem == "SNWD":
                rec["snwd_obs_mm"] = round(max(0.0, val), 1)

    sorted_dates = sorted(by_date.keys())
    records: list[dict[str, Any]] = []
    snowpack_mm = 0.0
    prev_year = -1
    gdd_ytd = 0.0

    for iso_date in sorted_dates:
        rec = by_date[iso_date]
        year = int(iso_date[0:4])
        if year != prev_year:
            gdd_ytd = 0.0
            prev_year = year

        tmax = rec["tmax_c"]
        tmin = rec["tmin_c"]
        prcp = rec["prcp_mm"] if rec["prcp_mm"] is not None else 0.0
        snow = rec["snow_mm"] if rec["snow_mm"] is not None else 0.0
        snwd_obs = rec["snwd_obs_mm"]

        if tmax is not None and tmin is not None:
            tmean = 0.5 * (tmax + tmin)
            gdd_ytd += max(0.0, tmean - 10.0)
        else:
            tmean = 0.0

        if snwd_obs is not None:
            snwd_eff = snwd_obs
            snowpack_mm = snwd_obs
            synthesized = False
        else:
            # Degree-day snowpack accumulation/melt model for missing pre-1912 SNWD
            melt = 0.0
            if tmean > 0.0:
                melt = tmean * 18.0 + (prcp * 0.5 if prcp > 0.0 else 0.0)
            snowpack_mm = max(0.0, snowpack_mm + snow - melt)
            # Guard against drifting across hot summer gaps
            month = int(iso_date[5:7])
            if month in (6, 7, 8, 9) and snow == 0.0:
                snowpack_mm = 0.0
            snwd_eff = round(snowpack_mm, 1)
            synthesized = snwd_eff > 0.0 or year < 1912

        records.append({
            "obs_date": iso_date,
            "tmax_c": tmax,
            "tmin_c": tmin,
            "prcp_mm": prcp,
            "snow_mm": snow,
            "snwd_observed_mm": snwd_obs,
            "snwd_effective_mm": round(snwd_eff, 1),
            "snwd_is_synthesized": synthesized,
            "gdd_base10c_cum_ytd": round(gdd_ytd, 1),
        })

    return records


def export_compact_weather_gz(records: list[dict[str, Any]], out_gz_path: Path) -> dict[str, Any]:
    """Write compact column-oriented JSON.gz (<1 MB) suitable for browser DecompressionStream('gzip')."""
    out_gz_path.parent.mkdir(parents=True, exist_ok=True)
    by_date = {r["obs_date"]: r for r in records}

    # Compact map keyed by YYYY-MM-DD -> [tmax, tmin, prcp, snow, snwd_eff, synth(0|1), gdd10]
    days_compact: dict[str, list[Any]] = {}
    pre_1912_snwd_obs_count = 0
    for r in records:
        if r["obs_date"] < "1912-01-01" and r["snwd_observed_mm"] is not None:
            pre_1912_snwd_obs_count += 1
        days_compact[r["obs_date"]] = [
            r["tmax_c"],
            r["tmin_c"],
            r["prcp_mm"],
            r["snow_mm"],
            r["snwd_effective_mm"],
            1 if r["snwd_is_synthesized"] else 0,
            r["gdd_base10c_cum_ytd"],
        ]

    snapshots = []
    for m in VERIFIED_MOMENT_DATES:
        obs = by_date.get(m["date"])
        snapshots.append({
            **m,
            "weather": obs,
        })

    payload = {
        "station_id": NOAA_STATION_ID,
        "station_name": "NY CITY CENTRAL PARK, NY US",
        "license_tier": "public_domain_cc0",
        "source_url": NOAA_CSV_GZ_URL,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_days": len(records),
        "coverage_start": records[0]["obs_date"] if records else None,
        "coverage_end": records[-1]["obs_date"] if records else None,
        "pre_1912_snwd_observed_days": pre_1912_snwd_obs_count,
        "schema": ["tmax_c", "tmin_c", "prcp_mm", "snow_mm", "snwd_effective_mm", "snwd_synthesized", "gdd_base10c_cum_ytd"],
        "snapshots": snapshots,
        "days": days_compact,
    }
    raw_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    with gzip.open(out_gz_path, "wb", compresslevel=9) as fh:
        fh.write(raw_bytes)

    return {
        "total_days": len(records),
        "coverage_start": payload["coverage_start"],
        "coverage_end": payload["coverage_end"],
        "pre_1912_snwd_observed_days": pre_1912_snwd_obs_count,
        "gz_bytes": out_gz_path.stat().st_size,
        "snapshots": {s["date"]: s["weather"] for s in snapshots},
    }


def load_weather_into_postgis(dsn: str, records: list[dict[str, Any]]) -> int:
    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE citydb.chrononyc_weather_daily")
            with cur.copy(
                """
                COPY citydb.chrononyc_weather_daily (
                    obs_date, station_id, tmax_c, tmin_c, prcp_mm, snow_mm,
                    snwd_observed_mm, snwd_effective_mm, snwd_is_synthesized, gdd_base10c_cum_ytd
                ) FROM STDIN
                """
            ) as copy:
                for r in records:
                    copy.write_row((
                        r["obs_date"],
                        NOAA_STATION_ID,
                        r["tmax_c"],
                        r["tmin_c"],
                        r["prcp_mm"],
                        r["snow_mm"],
                        r["snwd_observed_mm"],
                        r["snwd_effective_mm"],
                        r["snwd_is_synthesized"],
                        r["gdd_base10c_cum_ytd"],
                    ))
        conn.commit()
    return len(records)
