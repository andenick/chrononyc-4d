#!/usr/bin/env python3
"""
ChronoNYC 4D Reconstruction Policy v2.0 — Live Multi-Source Dossier Enrichment.

Harvests live Green-tier NYC Open Data records:
  - MapPLUTO rich attributes (64uk-42ks: proxcode, lottype, yearalter1, bldgfront, bldgdepth, histdist, landmark)
  - NYC LPC Historic Districts (gpmc-yuvp) & Individual Landmarks (buis-pvji: LP-00821, LP-01963)
  - NYC DOB Job Application Filings (ic3t-wcy2) job counts & scopes
  - NYC DOITT exact surveyed footprints (5zhs-2jue) for BIN 3347227 (Arch) & BIN 3029665 (Central Library)

Populates PostGIS 003 tables & writes data/processed/tier_green_pd_cc/{pilot}_dossiers.json + surveyed_heroes.json.
"""
from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path
from typing import Any

import psycopg
import requests

from chrononyc.archival_enrichment import add_archival_evidence
from chrononyc.dual_slice_pipeline import PILOT_ZONES, curated_historical_states
from chrononyc.edtf_parser import parse_edtf
from chrononyc.reconstruction_policy import (
    load_curated_dossiers,
    resolve_building_dossier,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "processed" / "tier_green_pd_cc"
PG_DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)
USER_AGENT = "ChronoNYC-4D-Policy-v2/1.0 (open-gov architectural dossier enrichment)"


BK_BLOCKS = ",".join(f"'{b}'" for b in PILOT_ZONES["eastern_pkwy"].blocks)
DOB_BK_BLOCKS = ",".join(f"'{b.zfill(5)}'" for b in PILOT_ZONES["eastern_pkwy"].blocks)


def _norm_bbl(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).strip().split(".", 1)[0]
    return "".join(ch for ch in s if ch.isdigit())


def _safe_int(val: Any) -> int | None:
    try:
        v = int(float(str(val).strip()))
        return v if v > 0 else None
    except (TypeError, ValueError):
        return None


def _harvest_pluto_rich(session: requests.Session) -> dict[str, dict[str, Any]]:
    where = (
        f"(borough='BK' AND block in ({BK_BLOCKS})) "
        "OR (borough='BX' AND block between '2965' and '2978') "
        "OR bbl in ('2029390045','3011790047','3011830002')"
    )
    r = session.get(
        "https://data.cityofnewyork.us/resource/64uk-42ks.json",
        params={"$where": where, "$limit": 5000},
        timeout=30,
    )
    r.raise_for_status()
    out: dict[str, dict[str, Any]] = {}
    for row in r.json():
        bbl = _norm_bbl(row.get("bbl"))
        if bbl:
            out[bbl] = row
    return out


def _harvest_lpc(session: requests.Session) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    records: list[dict[str, Any]] = []
    by_key: dict[str, dict[str, Any]] = {}

    # 1. Historic District Buildings (gpmc-yuvp)
    r1 = session.get(
        "https://data.cityofnewyork.us/resource/gpmc-yuvp.json",
        params={
            "$where": f"(borough='BK' AND block in ({BK_BLOCKS})) OR (borough='BX' AND block in ('2939','2965','2966','2967','2977'))",
            "$limit": 1000,
        },
        timeout=30,
    )
    r1.raise_for_status()
    for row in r1.json():
        bbl = _norm_bbl(row.get("bbl"))
        bin_id = str(row.get("bin") or "").strip()
        rec_id = f"gpmc_{bin_id or bbl}_{len(records)}"
        item = {
            "record_id": rec_id,
            "dataset_source": "gpmc-yuvp",
            "bbl": bbl if len(bbl) == 10 else None,
            "bin": bin_id if len(bin_id) == 7 else None,
            "lpc_name": row.get("build_nme") or row.get("des_addres"),
            "lpc_lp_number": None,
            "historic_district": row.get("hist_dist"),
            "style_primary": row.get("style_prim"),
            "material_primary": row.get("mat_prim"),
            "material_secondary": row.get("mat_sec"),
            "architect_builder": row.get("arch_build"),
            "date_low": _safe_int(row.get("date_low")),
            "date_high": _safe_int(row.get("date_high")),
            "build_type": row.get("build_type"),
            "report_url": None,
            "raw_json": {k: v for k, v in row.items() if k != "the_geom"},
        }
        records.append(item)
        if bbl and (bbl not in by_key or row.get("style_prim") not in (None, "Not determined")):
            by_key[bbl] = row
        if bin_id:
            by_key[f"bin:{bin_id}"] = row

    # 2. Individual Landmarks (buis-pvji): Soldiers' & Sailors' Arch + Central Library
    for q in ("Grand Army", "Central Building"):
        r2 = session.get(
            "https://data.cityofnewyork.us/resource/buis-pvji.json",
            params={"$q": q, "$limit": 20},
            timeout=20,
        )
        r2.raise_for_status()
        for row in r2.json():
            lp = str(row.get("lpc_lpnumb") or "").strip()
            if lp not in ("LP-00821", "LP-01963"):
                continue
            bbl = _norm_bbl(row.get("bbl"))
            rec_id = f"buis_{lp}"
            if any(x["record_id"] == rec_id for x in records):
                continue
            item = {
                "record_id": rec_id,
                "dataset_source": "buis-pvji",
                "bbl": bbl if len(bbl) == 10 else None,
                "bin": None,
                "lpc_name": row.get("lpc_name"),
                "lpc_lp_number": lp,
                "historic_district": None,
                "style_primary": "Beaux-Arts Triumphal Arch" if lp == "LP-00821" else "Art Deco / Stripped Classical",
                "material_primary": "Granite & Bronze" if lp == "LP-00821" else "Indiana Limestone & Bronze",
                "material_secondary": None,
                "architect_builder": "John H. Duncan" if lp == "LP-00821" else "Githens & Keally",
                "date_low": 1892 if lp == "LP-00821" else 1941,
                "date_high": 1892 if lp == "LP-00821" else 1941,
                "build_type": row.get("landmarkty"),
                "report_url": row.get("url_report"),
                "raw_json": {k: v for k, v in row.items() if k != "the_geom"},
            }
            records.append(item)
            if len(bbl) == 10:
                by_key[bbl] = {**by_key.get(bbl, {}), **row}

    return records, by_key


def _harvest_dob(session: requests.Session) -> dict[str, dict[str, Any]]:
    where = (
        f"(borough='BROOKLYN' AND block in ({DOB_BK_BLOCKS})) "
        "OR (borough='BRONX' AND block in ('02939','02965','02966','02967','02977'))"
    )
    # A single page can omit entire blocks when the pilot grows.
    rows = []
    while True:
        r = session.get(
            "https://data.cityofnewyork.us/resource/ic3t-wcy2.json",
            params={"$where": where, "$order": ":id", "$limit": 2500, "$offset": len(rows),
                    "$select": "borough,block,lot,job_type,pre__filing_date,latest_action_date,job_description"},
            timeout=45,
        )
        r.raise_for_status()
        page = r.json()
        rows.extend(page)
        if len(page) < 2500:
            break
    out: dict[str, dict[str, Any]] = {}
    boro_digit = {"MANHATTAN": "1", "BRONX": "2", "BROOKLYN": "3", "QUEENS": "4", "STATEN ISLAND": "5"}
    grouped: dict[str, dict[str, Any]] = {}
    for row in rows:
        b_code = boro_digit.get(str(row.get("borough") or "").upper())
        blk = str(row.get("block") or "").strip()
        # DOB pads to five digits. Never truncate a significant digit into another parcel.
        lot = str(row.get("lot") or "").strip().lstrip("0")
        if not b_code or not (blk.isascii() and lot.isascii() and blk.isdecimal() and len(blk) <= 5 and lot.isdecimal() and len(lot) <= 4):
            continue
        blk, lot = blk.zfill(5), lot.zfill(4)
        bbl = f"{b_code}{blk}{lot}"
        entry = grouped.setdefault(bbl, {
            "bbl_key": bbl,
            "borough": row.get("borough"),
            "block": blk,
            "lot": lot,
            "job_count": 0,
            "latest_filing_year": None,
            "types": Counter(),
            "descs": [],
        })
        entry["job_count"] += 1
        jt = str(row.get("job_type") or "UNK")
        entry["types"][jt] += 1
        fdate = str(row.get("pre__filing_date") or row.get("latest_action_date") or "")
        for tok in fdate.replace("-", "/").split("/"):
            if len(tok) == 4 and tok.isdigit() and 1990 <= int(tok) <= 2030:
                yr = int(tok)
                if entry["latest_filing_year"] is None or yr > entry["latest_filing_year"]:
                    entry["latest_filing_year"] = yr
        desc = str(row.get("job_description") or "").strip()
        if desc and len(entry["descs"]) < 3 and desc not in entry["descs"]:
            entry["descs"].append(desc[:140])

    for bbl, e in grouped.items():
        out[bbl] = {
            "bbl_key": bbl,
            "borough": e["borough"],
            "block": e["block"],
            "lot": e["lot"],
            "job_count": e["job_count"],
            "latest_filing_year": e["latest_filing_year"],
            "job_types_json": dict(e["types"]),
            "sample_descriptions_json": e["descs"],
        }
    return out


def _harvest_surveyed_heroes(session: requests.Session) -> dict[str, Any]:
    r = session.get(
        "https://data.cityofnewyork.us/resource/5zhs-2jue.geojson",
        params={"$where": "bin in ('3347227', '3029665')", "$limit": 10},
        timeout=20,
    )
    r.raise_for_status()
    out: dict[str, Any] = {}
    for feat in r.json().get("features", []):
        bin_id = str(feat.get("properties", {}).get("bin") or "")
        if bin_id in ("3347227", "3029665"):
            out[bin_id] = feat
    return out


def _upsert_curated_states_001(conn: psycopg.Connection, states: list[dict[str, Any]]) -> None:
    with conn.cursor() as cur:
        for st in states:
            interval = parse_edtf(st["edtf_span"])
            parts = st["edtf_span"].split("/")
            edtf_start = parts[0]
            edtf_end = parts[1] if len(parts) > 1 else parts[0]
            cur.execute(
                """
                INSERT INTO citydb.chrononyc_building_state (
                    building_uid, edtf_start, edtf_end, valid_range,
                    condition_state, stories, height_m, epistemic_tier,
                    surface_epistemic_tiers, license_tier, export_allowed_public_tiles,
                    footprint_2263, paradata_json
                ) VALUES (
                    %s, %s, %s, %s::daterange,
                    %s, %s, %s, %s,
                    %s::jsonb, %s, %s,
                    ST_Multi(ST_Transform(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326), 2263)),
                    %s::jsonb
                )
                ON CONFLICT (building_uid) DO UPDATE SET
                    edtf_start = EXCLUDED.edtf_start,
                    edtf_end = EXCLUDED.edtf_end,
                    valid_range = EXCLUDED.valid_range,
                    stories = EXCLUDED.stories,
                    height_m = EXCLUDED.height_m,
                    footprint_2263 = EXCLUDED.footprint_2263,
                    paradata_json = EXCLUDED.paradata_json
                """,
                (
                    st["building_uid"],
                    edtf_start,
                    edtf_end,
                    interval.pg_daterange_half_open,
                    st["condition_state"],
                    st["stories"],
                    st["height_m"],
                    st["epistemic_tier"],
                    json.dumps(st["surface_epistemic_tiers"]),
                    st["license_tier"],
                    True,
                    json.dumps(st["geom"]),
                    json.dumps({**st["paradata"], "narrative": st["narrative_text"], "curated_historical_state": True}),
                ),
            )


def main() -> int:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    print("Harvesting rich MapPLUTO (64uk-42ks)...")
    pluto_by_bbl = _harvest_pluto_rich(session)
    print(f"  MapPLUTO records: {len(pluto_by_bbl)}")

    print("Harvesting NYC LPC Historic Districts (gpmc-yuvp) & Individual Landmarks (buis-pvji)...")
    lpc_records, lpc_by_key = _harvest_lpc(session)
    print(f"  LPC records: {len(lpc_records)}")

    print("Harvesting NYC DOB Job Filings (ic3t-wcy2)...")
    dob_by_bbl = _harvest_dob(session)
    print(f"  DOB BBL rollups: {len(dob_by_bbl)}")

    print("Harvesting exact DOITT surveyed hero footprints (BIN 3347227 Arch, BIN 3029665 Central Library)...")
    surveyed_heroes = _harvest_surveyed_heroes(session)
    print(f"  Surveyed hero BINs: {sorted(surveyed_heroes.keys())}")
    (DATA_DIR / "surveyed_heroes.json").write_text(json.dumps(surveyed_heroes, indent=2) + "\n", encoding="utf-8")

    curated_map = load_curated_dossiers()
    states, _ = curated_historical_states()

    # Replace Arch & Library curated polygons with exact DOITT surveyed geometries if fetched
    for st in states:
        if st["building_uid"] == "bldg_bk_gap_arch_1892" and "3347227" in surveyed_heroes:
            st["geom"] = surveyed_heroes["3347227"]["geometry"]
        if st["building_uid"] == "bldg_bk_central_library_1941" and "3029665" in surveyed_heroes:
            st["geom"] = surveyed_heroes["3029665"]["geometry"]

    dossiers_by_pilot: dict[str, dict[str, dict[str, Any]]] = {"charlotte_st": {}, "eastern_pkwy": {}}
    all_dossiers: list[dict[str, Any]] = []

    for slug in ("charlotte_st", "eastern_pkwy"):
        fc = json.loads((DATA_DIR / f"{slug}_buildings.geojson").read_text(encoding="utf-8"))
        for feat in fc["features"]:
            p = feat["properties"]
            uid = p["building_uid"]
            # Skip duplicate live Socrata Central Library row (represented by curated LoD3 hero)
            if slug == "eastern_pkwy" and _norm_bbl(p.get("bbl")) == "3011830002":
                continue
            d = resolve_building_dossier(uid, slug, p, curated_map, lpc_by_key, pluto_by_bbl, dob_by_bbl)
            dossiers_by_pilot[slug][uid] = d
            all_dossiers.append(d)

    for st in states:
        slug = st["paradata"]["pilot_slug"]
        uid = st["building_uid"]
        props = {
            "bbl": st["paradata"].get("bbl"),
            "bin": st["paradata"].get("doitt_bin"),
            "address": st["paradata"].get("address"),
            "height_m": st["height_m"],
            "stories": st["stories"],
            "condition_state": st["condition_state"],
        }
        d = resolve_building_dossier(uid, slug, props, curated_map, lpc_by_key, pluto_by_bbl, dob_by_bbl)
        dossiers_by_pilot[slug][uid] = d
        all_dossiers.append(d)

    for slug, dmap in dossiers_by_pilot.items():
        out_p = DATA_DIR / f"{slug}_dossiers.json"
        out_p.write_text(json.dumps(dmap, indent=2) + "\n", encoding="utf-8")
        print(f"  Wrote {out_p.name}: {len(dmap)} dossiers")

    # Populate PostGIS 001 (new monuments + exact Arch/Lib geoms) & 003 tables
    with psycopg.connect(PG_DSN) as conn:
        _upsert_curated_states_001(conn, states)
        with conn.cursor() as cur:
            for rec in lpc_records:
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_lpc_landmark_record (
                        record_id, dataset_source, bbl, bin, lpc_name, lpc_lp_number,
                        historic_district, style_primary, material_primary, material_secondary,
                        architect_builder, date_low, date_high, build_type, report_url, raw_json
                    ) VALUES (
                        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb
                    )
                    ON CONFLICT (record_id) DO UPDATE SET
                        lpc_name = EXCLUDED.lpc_name,
                        style_primary = EXCLUDED.style_primary,
                        material_primary = EXCLUDED.material_primary,
                        raw_json = EXCLUDED.raw_json
                    """,
                    (
                        rec["record_id"], rec["dataset_source"], rec["bbl"], rec["bin"],
                        rec["lpc_name"], rec["lpc_lp_number"], rec["historic_district"],
                        rec["style_primary"], rec["material_primary"], rec["material_secondary"],
                        rec["architect_builder"], rec["date_low"], rec["date_high"],
                        rec["build_type"], rec["report_url"], json.dumps(rec["raw_json"]),
                    ),
                )

            for bbl, dob in dob_by_bbl.items():
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_dob_alteration_record (
                        bbl_key, borough, block, lot, job_count, latest_filing_year,
                        job_types_json, sample_descriptions_json
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb)
                    ON CONFLICT (bbl_key) DO UPDATE SET
                        job_count = EXCLUDED.job_count,
                        latest_filing_year = EXCLUDED.latest_filing_year,
                        job_types_json = EXCLUDED.job_types_json,
                        sample_descriptions_json = EXCLUDED.sample_descriptions_json
                    """,
                    (
                        bbl, dob["borough"], dob["block"], dob["lot"],
                        dob["job_count"], dob["latest_filing_year"],
                        json.dumps(dob["job_types_json"]), json.dumps(dob["sample_descriptions_json"]),
                    ),
                )

            for d in all_dossiers:
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_reconstruction_dossier (
                        building_uid, pilot_slug, structure_category, allow_shader_windows, fenestration_style,
                        story_count, floor_to_floor_m, bay_spacing_m,
                        has_ground_storefront, has_stoop, has_setbacks, has_pitched_roof,
                        primary_material_id, base_material_id, accent_material_id, roof_material_id,
                        architect_name, architectural_style, lpc_landmark_id, lpc_report_url, historic_district,
                        mappluto_proxcode, mappluto_lottype, mappluto_yearalter1, dob_job_count,
                        verified_wgs84_lon, verified_wgs84_lat, evidence_sources_json,
                        policy_version, policy_compliant
                    ) VALUES (
                        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s
                    )
                    ON CONFLICT (building_uid) DO UPDATE SET
                        structure_category = EXCLUDED.structure_category,
                        allow_shader_windows = EXCLUDED.allow_shader_windows,
                        fenestration_style = EXCLUDED.fenestration_style,
                        story_count = EXCLUDED.story_count,
                        floor_to_floor_m = EXCLUDED.floor_to_floor_m,
                        bay_spacing_m = EXCLUDED.bay_spacing_m,
                        has_ground_storefront = EXCLUDED.has_ground_storefront,
                        has_stoop = EXCLUDED.has_stoop,
                        has_setbacks = EXCLUDED.has_setbacks,
                        has_pitched_roof = EXCLUDED.has_pitched_roof,
                        primary_material_id = EXCLUDED.primary_material_id,
                        base_material_id = EXCLUDED.base_material_id,
                        accent_material_id = EXCLUDED.accent_material_id,
                        roof_material_id = EXCLUDED.roof_material_id,
                        architect_name = EXCLUDED.architect_name,
                        architectural_style = EXCLUDED.architectural_style,
                        lpc_landmark_id = EXCLUDED.lpc_landmark_id,
                        lpc_report_url = EXCLUDED.lpc_report_url,
                        historic_district = EXCLUDED.historic_district,
                        mappluto_proxcode = EXCLUDED.mappluto_proxcode,
                        mappluto_lottype = EXCLUDED.mappluto_lottype,
                        mappluto_yearalter1 = EXCLUDED.mappluto_yearalter1,
                        dob_job_count = EXCLUDED.dob_job_count,
                        verified_wgs84_lon = EXCLUDED.verified_wgs84_lon,
                        verified_wgs84_lat = EXCLUDED.verified_wgs84_lat,
                        evidence_sources_json = EXCLUDED.evidence_sources_json,
                        policy_version = EXCLUDED.policy_version,
                        policy_compliant = EXCLUDED.policy_compliant,
                        updated_at = NOW()
                    """,
                    (
                        d["building_uid"], d["pilot_slug"], d["structure_category"],
                        d["allow_shader_windows"], d["fenestration_style"],
                        d["story_count"], d["floor_to_floor_m"], d["bay_spacing_m"],
                        d["has_ground_storefront"], d["has_stoop"], d["has_setbacks"], d["has_pitched_roof"],
                        d["primary_material_id"], d["base_material_id"], d["accent_material_id"], d["roof_material_id"],
                        d["architect_name"], d["architectural_style"], d["lpc_landmark_id"], d["lpc_report_url"], d["historic_district"],
                        d["mappluto_proxcode"], d["mappluto_lottype"], d["mappluto_yearalter1"], d["dob_job_count"],
                        d["verified_wgs84_lon"], d["verified_wgs84_lat"], json.dumps(d["evidence_sources"]),
                        d["policy_version"], d["policy_compliant"],
                    ),
                )

            # Populate non-tax-lot Grand Army Plaza monument registry
            mon_rows = [
                ("bldg_bk_gap_arch_1892", "eastern_pkwy", "Soldiers' and Sailors' Memorial Arch", "3347227", "LP-00821", "monument_arch", 1892, 27.8, 0.125, -73.969905, 40.672996, "DOITT BIN 3347227 & LPC LP-00821"),
                ("bldg_bk_gap_bailey_fountain_1932", "eastern_pkwy", "Bailey Fountain", None, None, "monument_fountain", 1932, 6.8, 0.0, -73.96985, 40.67385, "NYC Parks Monument Registry (1932)"),
                ("bldg_bk_gap_mckim_columns_1901", "eastern_pkwy", "McKim, Mead & White Columns & Park Pavilions", None, "LP-00902", "monument_colonnade", 1894, 11.8, 0.125, -73.96985, 40.67238, "Prospect Park Scenic Landmark (1894-1901)"),
                ("bldg_bk_mt_prospect_reservoir_1856", "eastern_pkwy", "Mount Prospect Reservoir & Standpipe Tower", None, None, "infrastructure_reservoir", 1856, 37.5, 0.0, -73.967349, 40.671892, "Brooklyn Water Works / 1924 Aerial"),
            ]
            states_by_uid = {s["building_uid"]: s for s in states}
            for row in mon_rows:
                geom_json = json.dumps(states_by_uid[row[0]]["geom"])
                # Normalize MultiPolygon -> first Polygon for GEOMETRY(Polygon, 4326)
                g_obj = states_by_uid[row[0]]["geom"]
                if g_obj.get("type") == "MultiPolygon":
                    geom_json = json.dumps({"type": "Polygon", "coordinates": g_obj["coordinates"][0]})
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_monument_and_plaza_feature (
                        feature_uid, pilot_slug, monument_name, doitt_bin, lpc_lp_number,
                        structure_category, dedicated_year, height_m, yaw_rad,
                        center_wgs84_lon, center_wgs84_lat, geom_4326, source_citation
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326),%s)
                    ON CONFLICT (feature_uid) DO UPDATE SET
                        center_wgs84_lon = EXCLUDED.center_wgs84_lon,
                        center_wgs84_lat = EXCLUDED.center_wgs84_lat,
                        geom_4326 = EXCLUDED.geom_4326,
                        height_m = EXCLUDED.height_m
                    """,
                    (*row[:11], geom_json, row[11]),
                )
        print("  Evidence:", add_archival_evidence(conn, {d["building_uid"]: d for d in all_dossiers}, lpc_records))
        conn.commit()

        # Print SQL compliance audit
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM citydb.v_chrononyc_policy_compliance_audit ORDER BY pilot_slug")
            for row in cur.fetchall():
                print("  AUDIT:", row)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
