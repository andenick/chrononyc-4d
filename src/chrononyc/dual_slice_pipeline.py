"""
Live Green-Tier Dual-Slice Spatial Ingestion & DuckDB/PostGIS Loader (Sprint 3).

Pilot Zone A (South Bronx): Blocks 2965-2978 (focus showcase: 2966, 2967, 2977 — Charlotte St / Crotona Park East)
Pilot Zone B (Brooklyn):    Blocks 1060, 1062, 1064, 1066, 1169–1171, 1172, 1179, 1183, 1184 (Grand Army Plaza / Mount Prospect Ridge / 35 Eastern Pkwy)

Strictly gated by src/chrononyc/license_firewall.py:
- Keyless CC BY 4.0 orthophotos (1924, 1951, 1996) from maps.nyc.gov
- Socrata BUILDING (5zhs-2jue) + MapPLUTO (64uk-42ks) open government data
- LOC Sanborn Maps API filtered to <=1930 US Public Domain rasters only
- Verified NARA Federal PD catalog citations (NAID 176392, EPA DOCUMERICA 542493)
- Zero Amber/Red rasters written to tier_green_pd_cc/
"""
from __future__ import annotations

import datetime
import io
import json
import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import duckdb
import psycopg
import requests
from PIL import Image
from pyproj import Transformer

from chrononyc.edtf_parser import parse_edtf
from chrononyc.license_firewall import evaluate_asset_export, evaluate_sanborn_sheet
from chrononyc.nyc_ingestor import (
    build_nyc_ortho_tile_url,
    build_socrata_footprints_query,
    lonlat_to_xyz_tile,
)

USER_AGENT = "ChronoNYC-4D-Research/0.5 (open-source historical mapping; green-tier-only)"
HTTP_TIMEOUT = 25
ORTHO_YEARS = (1924, 1951, 1996)
FTUS_TO_M = 1200.0 / 3937.0


@dataclass(frozen=True)
class PilotSliceConfig:
    slug: str
    label: str
    borough_code: str
    blocks: tuple[str, ...]
    showcase_blocks: tuple[str, ...]
    center_lon: float
    center_lat: float
    default_navd88_ft: float
    loc_query: str
    ortho_zoom: int = 17
    ortho_grid_radius: int = 1  # 3x3 tiles (~900m x 900m at z=17)
    extra_bbls: tuple[str, ...] = ()
    showcase_bbls: tuple[str, ...] = ()


PLAZA_RIM_BLOCKS = ("1060", "1062", "1064", "1066", "1169", "1170")

PILOT_ZONES: dict[str, PilotSliceConfig] = {
    "charlotte_st": PilotSliceConfig(
        slug="charlotte_st",
        label="Pilot Zone A — South Bronx: Charlotte St & Crotona Park East",
        borough_code="BX",
        blocks=tuple(str(b) for b in range(2965, 2979)),
        showcase_blocks=("2966", "2967", "2977"),
        center_lon=-73.8935,
        center_lat=40.8357,
        default_navd88_ft=73.0,
        loc_query="Bronx New York",
        extra_bbls=("2029390045",),
        showcase_bbls=("2029390045",),
    ),
    "eastern_pkwy": PilotSliceConfig(
        slug="eastern_pkwy",
        label="Pilot Zone B — Brooklyn: Grand Army Plaza / Mount Prospect / 35 & 135 Eastern Pkwy",
        borough_code="BK",
        blocks=(*PLAZA_RIM_BLOCKS, "1171", "1172", "1179", "1183", "1184"),
        showcase_blocks=("1172", "1183"),
        center_lon=-73.9685,
        center_lat=40.6735,
        default_navd88_ft=134.0,
        loc_query="Brooklyn New York",
        showcase_bbls=("3011790047",),
    ),
}

BORO_DIGIT = {"MN": "1", "BX": "2", "BK": "3", "QN": "4", "SI": "5"}


def xyz_tile_bounds_wgs84(x_min: int, y_min: int, x_max: int, y_max: int, zoom: int) -> dict[str, float]:
    """Return exact WGS84 (west, south, east, north) bounds for an inclusive XYZ tile rectangle."""
    n = 2.0 ** zoom

    def tile_to_lon(xt: float) -> float:
        return xt / n * 360.0 - 180.0

    def tile_to_lat(yt: float) -> float:
        lat_rad = math.atan(math.sinh(math.pi * (1.0 - 2.0 * yt / n)))
        return math.degrees(lat_rad)

    return {
        "west": tile_to_lon(float(x_min)),
        "east": tile_to_lon(float(x_max + 1)),
        "north": tile_to_lat(float(y_min)),
        "south": tile_to_lat(float(y_max + 1)),
    }


def _http_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    return s


def _normalize_bbl(raw: Any) -> str:
    if raw is None:
        return ""
    s = str(raw).strip()
    if "." in s:
        s = s.split(".", 1)[0]
    return re.sub(r"\D", "", s)


def fetch_socrata_buildings(session: requests.Session, cfg: PilotSliceConfig) -> dict[str, Any]:
    bdigit = BORO_DIGIT[cfg.borough_code]
    prefixes = [f"{bdigit}{int(b):05d}" for b in cfg.blocks]
    url = build_socrata_footprints_query(prefixes, limit=5000)
    resp = session.get(url, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    fc = resp.json()
    if cfg.extra_bbls:
        bbl_list = ",".join(f"'{b}'" for b in cfg.extra_bbls)
        extra_resp = session.get(
            "https://data.cityofnewyork.us/resource/5zhs-2jue.geojson",
            params={"$where": f"mappluto_bbl in ({bbl_list}) OR base_bbl in ({bbl_list})", "$limit": 500},
            timeout=HTTP_TIMEOUT,
        )
        if extra_resp.status_code == 200:
            extra_fc = extra_resp.json()
            existing = {f.get("properties", {}).get("bin") for f in fc.get("features", [])}
            for feat in extra_fc.get("features", []):
                if feat.get("properties", {}).get("bin") not in existing:
                    fc.setdefault("features", []).append(feat)
    return fc


def fetch_socrata_mappluto(session: requests.Session, cfg: PilotSliceConfig) -> list[dict[str, Any]]:
    block_list = ",".join(f"'{int(b)}'" for b in cfg.blocks)
    where = f"borough='{cfg.borough_code}' AND block in ({block_list})"
    resp = session.get(
        "https://data.cityofnewyork.us/resource/64uk-42ks.json",
        params={"$where": where, "$limit": 5000},
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    rows = resp.json()
    if cfg.extra_bbls:
        bbl_list = ",".join(f"'{b}'" for b in cfg.extra_bbls)
        extra_resp = session.get(
            "https://data.cityofnewyork.us/resource/64uk-42ks.json",
            params={"$where": f"bbl in ({bbl_list})", "$limit": 200},
            timeout=HTTP_TIMEOUT,
        )
        if extra_resp.status_code == 200:
            existing = {_normalize_bbl(r.get("bbl")) for r in rows}
            for r in extra_resp.json():
                if _normalize_bbl(r.get("bbl")) not in existing:
                    rows.append(r)
    return rows


ARCGIS_ORTHO_SERVICES: dict[int, str] = {
    1924: "Ortho_1924_Mosaic",
    1951: "NYC_Orthos_1951",
    1996: "Ortho_1996_Mosaic",
    2024: "NYC_Orthos_2024",
}


def fetch_stitched_orthos(
    session: requests.Session, cfg: PilotSliceConfig, ortho_dir: Path
) -> list[dict[str, Any]]:
    """Fetch 3x3 zoom-17 keyless CC BY 4.0 orthophoto tiles from NYC OTI ArcGIS Online and stitch into PNGs."""
    ortho_dir.mkdir(parents=True, exist_ok=True)
    cx, cy = lonlat_to_xyz_tile(cfg.center_lon, cfg.center_lat, cfg.ortho_zoom)
    r = cfg.ortho_grid_radius
    x_min, x_max = cx - r, cx + r
    y_min, y_max = cy - r, cy + r
    grid_w = x_max - x_min + 1
    grid_h = y_max - y_min + 1
    tile_px = 256
    bounds = xyz_tile_bounds_wgs84(x_min, y_min, x_max, y_max, cfg.ortho_zoom)

    manifests: list[dict[str, Any]] = []
    for year in (1924, 1951, 1996, 2024):
        service = ARCGIS_ORTHO_SERVICES[year]
        canvas = Image.new("RGB", (grid_w * tile_px, grid_h * tile_px), (15, 23, 42))
        fetched = 0
        for dy, ty in enumerate(range(y_min, y_max + 1)):
            for dx, tx in enumerate(range(x_min, x_max + 1)):
                url = (
                    f"https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/"
                    f"{service}/MapServer/tile/{cfg.ortho_zoom}/{ty}/{tx}"
                )
                resp = session.get(url, timeout=HTTP_TIMEOUT)
                ctype = (resp.headers.get("content-type") or "").lower()
                is_image = ctype.startswith("image/") or (
                    ctype.startswith("application/octet-stream")
                    and (resp.content[:2] == b"\xff\xd8" or resp.content[:8] == b"\x89PNG\r\n\x1a\n")
                )
                if resp.status_code == 200 and is_image and len(resp.content) > 1024:
                    tile = Image.open(io.BytesIO(resp.content)).convert("RGB")
                    if tile.size != (tile_px, tile_px):
                        tile = tile.resize((tile_px, tile_px), Image.Resampling.BILINEAR)
                    canvas.paste(tile, (dx * tile_px, dy * tile_px))
                    fetched += 1
        out_name = f"{cfg.slug}_{year}.png"
        out_path = ortho_dir / out_name
        canvas.save(out_path, format="PNG", optimize=True)
        manifests.append({
            "pilot_slug": cfg.slug,
            "year": year,
            "filename": out_name,
            "width_px": canvas.width,
            "height_px": canvas.height,
            "tiles_fetched": fetched,
            "tiles_expected": grid_w * grid_h,
            "zoom": cfg.ortho_zoom,
            "bounds_wgs84": bounds,
            "license_tier": "open_gov_terms",
            "license_note": f"NYC OTI ArcGIS Online ({service}) CC BY 4.0 keyless orthophotos",
        })

    return manifests


def _extract_pub_year(item: dict[str, Any]) -> int | None:
    raw_date = str(item.get("date") or "")
    m = re.search(r"\b(1[89][0-9]{2}|20[0-2][0-9])\b", raw_date)
    if m:
        return int(m.group(1))
    dates = item.get("dates") or []
    for d in dates:
        m = re.search(r"\b(1[89][0-9]{2}|20[0-2][0-9])\b", str(d))
        if m:
            return int(m.group(1))
    return None


def fetch_loc_sanborn_pd(
    session: requests.Session, cfg: PilotSliceConfig, out_path: Path, as_of: datetime.date | None = None
) -> list[dict[str, Any]]:
    """Query LOC Sanborn Maps JSON API and retain ONLY <=1930 US Public Domain entries via firewall."""
    ref_date = as_of or datetime.date.today()
    results: list[dict[str, Any]] = []
    api_status = "ok"
    api_url = f"https://www.loc.gov/collections/sanborn-maps/?q={requests.utils.quote(cfg.loc_query)}&fo=json&c=10"
    for attempt in range(2):
        try:
            resp = session.get(
                "https://www.loc.gov/collections/sanborn-maps/",
                params={"q": cfg.loc_query, "fo": "json", "c": 10},
                headers={"User-Agent": "Mozilla/5.0 (compatible; ChronoNYC-4D/0.5)"},
                timeout=18,
            )
            resp.raise_for_status()
            payload = resp.json()
            results = payload.get("results", [])
            break
        except Exception as exc:  # noqa: BLE001
            api_status = f"degraded_timeout_or_error: {type(exc).__name__}"
            print(f"  [warn] LOC Sanborn API attempt {attempt+1} failed for {cfg.slug}: {exc}")

    pd_entries: list[dict[str, Any]] = []
    skipped_post_cutoff = 0
    for item in results:
        pub_year = _extract_pub_year(item)
        if pub_year is None:
            continue
        fw = evaluate_sanborn_sheet(pub_year, "raster_redistribution", as_of=ref_date)
        if not fw.export_allowed_public_tiles:
            skipped_post_cutoff += 1
            continue
        pd_entries.append({
            "id": item.get("id", ""),
            "title": item.get("title", ""),
            "pub_year": pub_year,
            "date_raw": item.get("date", ""),
            "url": item.get("url", item.get("id", "")),
            "image_url": (item.get("image_url") or [None])[0],
            "license_tier": "public_domain_cc0",
            "firewall_reason": fw.reason,
            "export_allowed_public_tiles": True,
        })

    doc = {
        "pilot_slug": cfg.slug,
        "query": cfg.loc_query,
        "api_url": api_url,
        "api_status": api_status,
        "fetched_at": ref_date.isoformat(),
        "total_api_results": len(results),
        "pd_green_retained": len(pd_entries),
        "post_cutoff_filtered_out": skipped_post_cutoff,
        "items": pd_entries,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    return pd_entries


def join_and_save_duckdb(
    cfg: PilotSliceConfig,
    buildings_fc: dict[str, Any],
    pluto_rows: list[dict[str, Any]],
    out_geojson: Path,
    duckdb_path: Path,
) -> list[dict[str, Any]]:
    """Join Socrata BUILDING footprints with MapPLUTO on 10-digit BBL via DuckDB 2.0."""
    con = duckdb.connect(str(duckdb_path))
    bldg_records = []
    for feat in buildings_fc.get("features", []):
        props = feat.get("properties") or {}
        geom = feat.get("geometry")
        if not geom:
            continue
        bbl = _normalize_bbl(props.get("mappluto_bbl") or props.get("base_bbl"))
        base_bbl = _normalize_bbl(props.get("base_bbl"))
        bldg_records.append({
            "bin": str(props.get("bin") or ""),
            "doitt_id": str(props.get("doitt_id") or ""),
            "bbl": bbl,
            "base_bbl": base_bbl,
            "construction_year_bldg": _safe_int(props.get("construction_year")),
            "height_roof_ft": _safe_float(props.get("height_roof")),
            "ground_elevation_ft": _safe_float(props.get("ground_elevation")),
            "last_status_type": str(props.get("last_status_type") or ""),
            "geom_source": str(props.get("geom_source") or ""),
            "shape_area_ft2": _safe_float(props.get("shape_area")),
            "geometry_json": json.dumps(geom),
        })

    pluto_clean = []
    for row in pluto_rows:
        bbl = _normalize_bbl(row.get("bbl"))
        if not bbl:
            continue
        pluto_clean.append({
            "bbl": bbl,
            "block": str(row.get("block") or ""),
            "lot": str(row.get("lot") or ""),
            "address": str(row.get("address") or ""),
            "owner_exempt_flag": bool((_safe_float(row.get("exempttot")) or 0) > 0),
            "bldgclass": str(row.get("bldgclass") or ""),
            "landuse": str(row.get("landuse") or ""),
            "yearbuilt": _safe_int(row.get("yearbuilt")),
            "yearalter1": _safe_int(row.get("yearalter1")),
            "numfloors": _safe_float(row.get("numfloors")),
            "unitsres": _safe_int(row.get("unitsres")),
        })

    con.execute("CREATE OR REPLACE TABLE raw_bldg (bin VARCHAR, doitt_id VARCHAR, bbl VARCHAR, base_bbl VARCHAR, construction_year_bldg INT, height_roof_ft DOUBLE, ground_elevation_ft DOUBLE, last_status_type VARCHAR, geom_source VARCHAR, shape_area_ft2 DOUBLE, geometry_json VARCHAR)")
    con.execute("CREATE OR REPLACE TABLE raw_pluto (bbl VARCHAR, block VARCHAR, lot VARCHAR, address VARCHAR, owner_exempt_flag BOOLEAN, bldgclass VARCHAR, landuse VARCHAR, yearbuilt INT, yearalter1 INT, numfloors DOUBLE, unitsres INT)")

    if bldg_records:
        con.executemany(
            "INSERT INTO raw_bldg VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [tuple(r.values()) for r in bldg_records],
        )
    if pluto_clean:
        con.executemany(
            "INSERT INTO raw_pluto VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [tuple(r.values()) for r in pluto_clean],
        )

    table_name = f"joined_{cfg.slug}"
    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT
            b.bin,
            b.doitt_id,
            COALESCE(NULLIF(b.bbl, ''), b.base_bbl) AS bbl,
            b.base_bbl,
            COALESCE(p.block, SUBSTR(b.base_bbl, 2, 5)) AS block,
            COALESCE(p.lot, SUBSTR(b.base_bbl, 7, 4)) AS lot,
            COALESCE(p.address, '') AS address,
            COALESCE(p.bldgclass, '') AS bldgclass,
            COALESCE(p.landuse, '') AS landuse,
            COALESCE(NULLIF(b.construction_year_bldg, 0), NULLIF(p.yearbuilt, 0)) AS year_built,
            p.numfloors,
            p.unitsres,
            b.height_roof_ft,
            b.ground_elevation_ft,
            b.last_status_type,
            b.geom_source,
            b.shape_area_ft2,
            b.geometry_json
        FROM raw_bldg b
        LEFT JOIN raw_pluto p
          ON b.bbl = p.bbl OR b.base_bbl = p.bbl
    """)

    rows = con.execute(f"SELECT * FROM {table_name}").fetchall()
    cols = [d[0] for d in con.description]
    con.close()

    features: list[dict[str, Any]] = []
    seen_bins: set[str] = set()
    for row in rows:
        rec = dict(zip(cols, row))
        # Deduplicate left-join fanouts if both bbl and base_bbl hit
        dedup_key = f"{rec['bin']}:{rec['doitt_id']}:{rec['bbl']}"
        if dedup_key in seen_bins:
            continue
        seen_bins.add(dedup_key)
        block_clean = str(int(rec["block"])) if str(rec["block"]).isdigit() else str(rec["block"])
        height_m = round((rec["height_roof_ft"] or 24.0) * FTUS_TO_M, 2)
        if height_m < 2.5:
            height_m = 6.0
        ground_ft = rec["ground_elevation_ft"]
        elev_m = round((cfg.default_navd88_ft if ground_ft is None else ground_ft) * FTUS_TO_M, 2)
        year_built = rec["year_built"] or 1940
        stories = rec["numfloors"]
        address = rec["address"]
        bbl_norm = str(rec["bbl"] or "")
        is_showcase = (block_clean in cfg.showcase_blocks) or (bbl_norm in cfg.showcase_bbls)
        uid_suffix = re.sub(r"[^a-z0-9]", "", (rec["bin"] or rec["doitt_id"] or rec["bbl"]).lower())
        building_uid = f"bldg_{cfg.borough_code.lower()}_b{block_clean}_{uid_suffix}"
        if bbl_norm == "3011720001":
            # Adversarial Correction: 35 Eastern Pkwy is postwar 1961 6-story co-op (NOT Turner Towers)
            year_built = 1961
            stories = 6
            address = "35 EASTERN PARKWAY"
            is_showcase = True
        elif bbl_norm == "3011790047":
            # Adversarial Correction: Turner Towers is 135 Eastern Pkwy (Block 1179 Lot 47, 1926-27, 15 fl)
            year_built = 1927
            stories = 15
            address = "135 EASTERN PARKWAY"
            is_showcase = True
        elif bbl_norm == "2029390045" or str(rec["bin"] or "") == "2009865":
            # Hero #4: P.S. 061 Francisco Oller (Bronx Block 2939 Lot 45, 1921, 5 fl)
            year_built = 1921
            stories = 5
            address = "1550 CROTONA PARK EAST"
            is_showcase = True
        props = {
            "building_uid": building_uid,
            "pilot_slug": cfg.slug,
            "borough": cfg.borough_code,
            "block": block_clean,
            "lot": str(rec["lot"] or "").lstrip("0") or "0",
            "bbl": rec["bbl"],
            "bin": rec["bin"],
            "address": address,
            "bldgclass": rec["bldgclass"],
            "year_built": int(year_built),
            "stories": stories,
            "units_res": rec["unitsres"],
            "height_m": height_m,
            "ground_elevation_m": elev_m,
            "ground_elevation_source": "pilot_default" if ground_ft is None else "building",
            "is_showcase_block": is_showcase,
            "condition_state": "rebuilt" if int(year_built) >= 1983 and cfg.slug == "charlotte_st" else "intact",
            "epistemic_tier": 1 if rec["geom_source"] == "Photogrammetric" else 2,
            "license_tier": "open_gov_terms",
            "export_allowed_public_tiles": True,
        }
        features.append({
            "type": "Feature",
            "geometry": json.loads(rec["geometry_json"]),
            "properties": props,
        })

    fc = {
        "type": "FeatureCollection",
        "metadata": {
            "pilot_slug": cfg.slug,
            "label": cfg.label,
            "feature_count": len(features),
            "license_tier": "open_gov_terms",
            "sources": ["Socrata 5zhs-2jue (BUILDING)", "Socrata 64uk-42ks (MapPLUTO)"],
        },
        "features": features,
    }
    out_geojson.parent.mkdir(parents=True, exist_ok=True)
    out_geojson.write_text(json.dumps(fc), encoding="utf-8")
    return features


def _safe_int(val: Any) -> int | None:
    try:
        if val is None or str(val).strip() == "":
            return None
        return int(float(val))
    except (ValueError, TypeError, OverflowError):
        return None


def _safe_float(val: Any) -> float | None:
    try:
        if val is None or str(val).strip() == "":
            return None
        result = float(val)
        return result if math.isfinite(result) else None
    except (ValueError, TypeError, OverflowError):
        return None


def _rect_poly_wgs84(lon: float, lat: float, half_w_m: float, half_d_m: float) -> dict[str, Any]:
    dlon = half_w_m / (111320.0 * math.cos(math.radians(lat)))
    dlat = half_d_m / 110540.0
    return {
        "type": "MultiPolygon",
        "coordinates": [[[[lon - dlon, lat - dlat], [lon + dlon, lat - dlat], [lon + dlon, lat + dlat], [lon - dlon, lat + dlat], [lon - dlon, lat - dlat]]]],
    }


def curated_historical_states() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Firewall-verified historical states & parcel lineage edges for both pilot slices."""
    states = [
        {
            "building_uid": "bldg_bx_charlotte_1565_tenement_1924",
            "edtf_span": "1924/1976",
            "condition_state": "intact",
            "stories": 6,
            "height_m": 19.8,
            "epistemic_tier": 2,
            "surface_epistemic_tiers": {"street_facade": 2, "side_rear": 3, "roof": 2},
            "license_tier": "open_gov_terms",
            "narrative_text": "Representative 6-story New-Law brick tenement on Charlotte St prior to the 1970s fire crisis (maps.nyc.gov 1924/1951 CC BY 4.0).",
            "geom": _rect_poly_wgs84(-73.89346, 40.83566, 5.7, 10.5),
            "paradata": {"pilot_slug": "charlotte_st", "address": "1565 Charlotte St (historical proxy)", "block": "2966", "evidence_refs": ["maps.nyc.gov 1924", "maps.nyc.gov 1951"]},
        },
        {
            "building_uid": "bldg_bx_charlotte_1565_ruin_1977",
            "edtf_span": "1977-01/1980-08",
            "condition_state": "ruin",
            "stories": 5,
            "height_m": 15.4,
            "epistemic_tier": 2,
            "surface_epistemic_tiers": {"street_facade": 1, "side_rear": 3, "roof": 3},
            "license_tier": "public_domain_cc0",
            "narrative_text": "Roofless hollow brick shell documented during Oct 5, 1977 Presidential visit (NARA NAID 176392; Federal PD).",
            "geom": _rect_poly_wgs84(-73.89346, 40.83566, 5.7, 10.5),
            "paradata": {"pilot_slug": "charlotte_st", "address": "1565 Charlotte St (Oct 1977 shell)", "block": "2966", "evidence_refs": ["NARA NAID 176392", "EPA DOCUMERICA 542493"]},
        },
        {
            "building_uid": "bldg_bx_charlotte_1565_ranch_1985",
            "edtf_span": "1984-03/2026-12",
            "condition_state": "rebuilt",
            "stories": 1.5,
            "height_m": 5.8,
            "epistemic_tier": 1,
            "surface_epistemic_tiers": {"street_facade": 1, "side_rear": 1, "roof": 1},
            "license_tier": "open_gov_terms",
            "narrative_text": "Charlotte Gardens 24x48 ft prefabricated raised-ranch home built via Mid-Bronx Desperadoes redevelopment (HUD-3954).",
            "geom": _rect_poly_wgs84(-73.89348, 40.83567, 3.66, 7.32),
            "paradata": {"pilot_slug": "charlotte_st", "address": "Charlotte Gardens Lot (Block 2966)", "block": "2966", "evidence_refs": ["HUD-3954", "Socrata 5zhs-2jue"]},
        },
        {
            "building_uid": "bldg_bk_mt_prospect_reservoir_1856",
            "edtf_span": "1856/1940",
            "condition_state": "intact",
            "stories": 1,
            "height_m": 12.2,
            "epistemic_tier": 2,
            "surface_epistemic_tiers": {"street_facade": 2, "side_rear": 2, "roof": 2},
            "license_tier": "public_domain_cc0",
            "narrative_text": "Historic Mount Prospect Reservoir embankment and basin atop Mount Prospect Ridge (1856-1940 transfer to NYC Parks; NYPL Sanborn PD & 1924 Ortho).",
            "geom": _rect_poly_wgs84(-73.96725, 40.67195, 42.0, 32.0),
            "paradata": {"pilot_slug": "eastern_pkwy", "address": "Mount Prospect Reservoir (historical)", "block": "1179", "evidence_refs": ["NYC OTI 1924", "NYPL Sanborn Vol. 7 PD", "NYC Parks 1940 transfer"]},
        },
        {
            "building_uid": "bldg_bk_gap_arch_1892",
            "edtf_span": "1892/2026-12",
            "condition_state": "intact",
            "stories": 1,
            "height_m": 27.8,
            "epistemic_tier": 1,
            "surface_epistemic_tiers": {"street_facade": 1, "side_rear": 1, "roof": 1},
            "license_tier": "open_gov_terms",
            "narrative_text": "Soldiers' and Sailors' Memorial Arch (John H. Duncan, 1892; sculptures by Frederick MacMonnies; LPC LP-00821; DOITT BIN 3347227). Non-habitable monumental arch — zero windows permitted.",
            "geom": _rect_poly_wgs84(-73.969905, 40.672996, 12.2, 6.2),
            "paradata": {"pilot_slug": "eastern_pkwy", "address": "Grand Army Plaza Arch", "block": "1117", "doitt_bin": "3347227", "evidence_refs": ["NYC DOITT 5zhs-2jue BIN 3347227", "NYC LPC LP-00821"]},
        },
        {
            "building_uid": "bldg_bk_gap_bailey_fountain_1932",
            "edtf_span": "1932/2026-12",
            "condition_state": "intact",
            "stories": 1,
            "height_m": 6.8,
            "epistemic_tier": 1,
            "surface_epistemic_tiers": {"street_facade": 1, "side_rear": 1, "roof": 1},
            "license_tier": "open_gov_terms",
            "narrative_text": "Bailey Fountain (Edgerton Swartwout / Eugene Savage, 1932) at Grand Army Plaza north oval. Non-habitable civic fountain — zero windows permitted.",
            "geom": _rect_poly_wgs84(-73.96985, 40.67385, 11.0, 11.0),
            "paradata": {"pilot_slug": "eastern_pkwy", "address": "Bailey Fountain, Grand Army Plaza", "block": "1117", "evidence_refs": ["NYC Parks Monument Registry", "NYC OTI 1951-2024 orthos"]},
        },
        {
            "building_uid": "bldg_bk_gap_mckim_columns_1901",
            "edtf_span": "1894/2026-12",
            "condition_state": "intact",
            "stories": 1,
            "height_m": 11.8,
            "epistemic_tier": 1,
            "surface_epistemic_tiers": {"street_facade": 1, "side_rear": 1, "roof": 1},
            "license_tier": "open_gov_terms",
            "narrative_text": "McKim, Mead & White 4 Granite Columns & 2 Classical Park Entrance Pavilions (1894-1901; Prospect Park Scenic Landmark). Non-habitable colonnade — zero windows permitted.",
            "geom": _rect_poly_wgs84(-73.96985, 40.67238, 28.0, 9.0),
            "paradata": {"pilot_slug": "eastern_pkwy", "address": "Grand Army Plaza South Colonnade", "block": "1117", "evidence_refs": ["NYC Parks / Prospect Park Scenic Landmark", "NYC OTI 1924-2024 orthos"]},
        },
        {
            "building_uid": "bldg_bk_central_library_1941",
            "edtf_span": "1941-02-01/2026-12",
            "condition_state": "rebuilt",
            "stories": 5,
            "height_m": 29.3,
            "epistemic_tier": 1,
            "surface_epistemic_tiers": {"street_facade": 1, "side_rear": 1, "roof": 1},
            "license_tier": "open_gov_terms",
            "narrative_text": "Brooklyn Public Library Central Library (Githens & Keally, 1941; LPC LP-01963; DOITT BIN 3029665). Sweeping concave blank limestone facade with gilded-bronze portal screen and splayed wing reading rooms.",
            "geom": _rect_poly_wgs84(-73.968090, 40.672141, 42.0, 44.0),
            "paradata": {"pilot_slug": "eastern_pkwy", "address": "10 Grand Army Plaza", "block": "1183", "bbl": "3011830002", "doitt_bin": "3029665", "evidence_refs": ["NYC DOITT 5zhs-2jue BIN 3029665", "NYC LPC LP-01963"]},
        },
    ]
    edges = [
        {
            "from_uid": "bldg_bx_charlotte_1565_tenement_1924",
            "to_uid": "bldg_bx_charlotte_1565_ruin_1977",
            "relation": "same_structure",
            "effective_date": "1977-01-01",
            "evidence_ref": "NARA NAID 176392 (Oct 5, 1977)",
        },
        {
            "from_uid": "bldg_bx_charlotte_1565_ruin_1977",
            "to_uid": "bldg_bx_charlotte_1565_ranch_1985",
            "relation": "replaced_by",
            "effective_date": "1984-03-01",
            "evidence_ref": "HUD-3954 Charlotte Gardens",
        },
        {
            "from_uid": "bldg_bk_mt_prospect_reservoir_1856",
            "to_uid": "bldg_bk_central_library_1941",
            "relation": "replaced_by",
            "effective_date": "1941-02-01",
            "evidence_ref": "Brooklyn Public Library Central opening / maps.nyc.gov 1951",
        },
    ]
    return states, edges


def load_into_postgis(
    dsn: str,
    features_by_pilot: dict[str, list[dict[str, Any]]],
) -> dict[str, int]:
    """Load real ingested footprints + curated historical states & lineage edges into 3DCityDB PostGIS."""
    inserted_buildings = 0
    inserted_curated = 0
    inserted_edges = 0

    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            for slug, feats in features_by_pilot.items():
                for feat in feats:
                    p = feat["properties"]
                    fw = evaluate_asset_export(p["license_tier"], [], p.get("address", ""))
                    if not fw.export_allowed_public_tiles:
                        continue
                    yb = max(1800, min(2026, int(p["year_built"])))
                    edtf_start = f"{yb}"
                    edtf_end = "2026-12"
                    interval = parse_edtf(f"{edtf_start}/{edtf_end}")
                    tier = int(p["epistemic_tier"])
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
                            height_m = EXCLUDED.height_m,
                            paradata_json = EXCLUDED.paradata_json,
                            valid_range = EXCLUDED.valid_range
                        """,
                        (
                            p["building_uid"],
                            edtf_start,
                            edtf_end,
                            interval.pg_daterange_half_open,
                            p["condition_state"],
                            p["stories"],
                            p["height_m"],
                            tier,
                            json.dumps({"street_facade": tier, "side_rear": max(tier, 2), "roof": tier}),
                            p["license_tier"],
                            True,
                            json.dumps(feat["geometry"]),
                            json.dumps({
                                "pilot_slug": slug,
                                "bbl": p["bbl"],
                                "bin": p["bin"],
                                "block": p["block"],
                                "address": p["address"],
                                "bldgclass": p["bldgclass"],
                                "year_built": yb,
                                "source": "Socrata 5zhs-2jue + 64uk-42ks",
                            }),
                        ),
                    )
                    inserted_buildings += 1

            states, edges = curated_historical_states()
            for st in states:
                fw = evaluate_asset_export(st["license_tier"], [], st["narrative_text"])
                if not fw.export_allowed_public_tiles:
                    raise PermissionError(f"Curated state blocked by firewall: {st['building_uid']} ({fw.reason})")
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
                        edtf_end = EXCLUDED.edtf_end,
                        valid_range = EXCLUDED.valid_range,
                        condition_state = EXCLUDED.condition_state,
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
                inserted_curated += 1

            cur.execute("DELETE FROM citydb.chrononyc_parcel_lineage_edge")
            for edge in edges:
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_parcel_lineage_edge (
                        from_uid, to_uid, relation, effective_date, evidence_ref
                    ) VALUES (%s, %s, %s, %s::date, %s)
                    """,
                    (
                        edge["from_uid"],
                        edge["to_uid"],
                        edge["relation"],
                        edge["effective_date"],
                        edge["evidence_ref"],
                    ),
                )
                inserted_edges += 1
        conn.commit()

    return {
        "live_buildings_upserted": inserted_buildings,
        "curated_states_upserted": inserted_curated,
        "lineage_edges_inserted": inserted_edges,
    }


def run_dual_slice_ingestion(repo_root: Path, pg_dsn: str, *, buildings_only: bool = False) -> dict[str, Any]:
    out_root = repo_root / "data" / "processed" / "tier_green_pd_cc"
    ortho_dir = out_root / "orthos"
    duckdb_path = out_root / "chrononyc_dual_slice.duckdb"
    out_root.mkdir(parents=True, exist_ok=True)

    session = _http_session()
    summary: dict[str, Any] = {
        "ingested_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pilots": {},
        "nara_citations": [
            {
                "naid": "176392",
                "title": "HUD Secretary Patricia Harris, President Jimmy Carter, and Mayor Abraham Beame walking on Charlotte St, South Bronx (Oct 5, 1977)",
                "license_tier": "public_domain_cc0",
                "url": "https://catalog.archives.gov/id/176392",
            },
            {
                "naid": "542493",
                "title": "EPA DOCUMERICA Series (1971-1977) — Environmental Photography",
                "license_tier": "public_domain_cc0",
                "url": "https://catalog.archives.gov/id/542493",
            },
        ],
    }

    features_by_pilot: dict[str, list[dict[str, Any]]] = {}
    all_ortho_manifests: list[dict[str, Any]] = []

    if buildings_only:
        cached = json.loads((out_root / "ingestion_summary.json").read_text())["pilots"]
    for slug, cfg in PILOT_ZONES.items():
        print(f"\n=== Ingesting {cfg.label} ===")
        bldg_fc = fetch_socrata_buildings(session, cfg)
        pluto_rows = fetch_socrata_mappluto(session, cfg)
        print(f"  Socrata BUILDING features: {len(bldg_fc.get('features', []))} | MapPLUTO rows: {len(pluto_rows)}")

        out_geojson = out_root / f"{slug}_buildings.geojson"
        joined_feats = join_and_save_duckdb(cfg, bldg_fc, pluto_rows, out_geojson, duckdb_path)
        features_by_pilot[slug] = joined_feats

        ortho_manifests = cached[slug]["orthos"] if buildings_only else fetch_stitched_orthos(session, cfg, ortho_dir)
        all_ortho_manifests.extend(ortho_manifests)
        ortho_status = [f"{m['year']}({m['tiles_fetched']}/{m['tiles_expected']})" for m in ortho_manifests]
        print(f"  Orthophotos stitched: {ortho_status}")

        sanborn_file = out_root / f"loc_sanborn_pd_{cfg.borough_code.lower()}.json"
        pd_count = cached[slug]["loc_pd_sanborn_count"] if buildings_only else len(fetch_loc_sanborn_pd(session, cfg, sanborn_file))
        print(f"  LOC Sanborn <=1930 PD items retained: {pd_count}")

        summary["pilots"][slug] = {
            "blocks": list(cfg.blocks),
            "showcase_blocks": list(cfg.showcase_blocks),
            "building_count": len(joined_feats),
            "showcase_building_count": sum(1 for f in joined_feats if f["properties"]["is_showcase_block"]),
            "pluto_rows": len(pluto_rows),
            "loc_pd_sanborn_count": pd_count,
            "orthos": ortho_manifests,
            "center_wgs84": [cfg.center_lon, cfg.center_lat],
            "default_navd88_ft": cfg.default_navd88_ft,
        }

    # Record ortho manifest inside DuckDB too
    con = duckdb.connect(str(duckdb_path))
    con.execute("CREATE OR REPLACE TABLE ortho_manifests (pilot_slug VARCHAR, year INT, filename VARCHAR, zoom INT, west DOUBLE, south DOUBLE, east DOUBLE, north DOUBLE, tiles_fetched INT)")
    con.executemany(
        "INSERT INTO ortho_manifests VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                m["pilot_slug"], m["year"], m["filename"], m["zoom"],
                m["bounds_wgs84"]["west"], m["bounds_wgs84"]["south"],
                m["bounds_wgs84"]["east"], m["bounds_wgs84"]["north"],
                m["tiles_fetched"],
            )
            for m in all_ortho_manifests
        ],
    )
    con.close()

    # Load into PostGIS
    print("\n=== Loading Green-Tier Entities into PostGIS (3DCityDB v5.2.0) ===")
    pg_stats = load_into_postgis(pg_dsn, features_by_pilot)
    summary["postgis"] = pg_stats
    print(f"  PostGIS loaded: {pg_stats}")

    summary_path = out_root / "ingestion_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary
