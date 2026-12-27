"""
Resilient Non-LOC IIIF v3 Mirror & NYC Parks Forestry Tree Ingestor (Sprint 5).

Enforces Wave 6-10 Adversarial Amendments (RT-04, RT-06, ADR-018, ADR-019):
- Uses NYPL Digital Collections IIIF v3 (https://api-collections.nypl.org/manifests/{uuid}),
  Wikimedia Commons NYPL Sanborn TIFF mirrors, Allmaps W3C annotations, and David Rumsey IIIF.
- Explicitly EXCLUDES Princeton University Library (NJ-only Sanborn coverage) and Richmond DSL
  Mapping Inequality GeoJSON (CC-BY-NC).
- Keeps ADR-019 offline Amber DORIS extractor DISABLED by default (raises PermissionError).
- Reads the NYC Parks 2015 street tree census (uvpi-gqnh) for Pilot A & Pilot B bounding boxes.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

import requests

USER_AGENT = "ChronoNYC-4D-Research/0.6 (NYPL IIIF v3 + NYC Open Data Forestry)"

# ADR-019 Mandatory Safety Gate: MUST remain False until written NYC DORIS authorization exists.
ENABLE_ADR019_DORIS_EXTRACTOR = False

EXCLUDED_MIRROR_TOKENS = ("princeton", "richmond", "mappinginequality", "dsl.richmond.edu", "colormnet")

PILOT_NYPL_MANIFEST_UUIDS: dict[str, list[dict[str, str]]] = {
    "charlotte_st": [
        {
            "uuid": "1cdfd490-c5fc-012f-d90e-58d385a7bc34",
            "title": "NYPL Sanborn Bronx Vol. 14 (1901) Plate 39 — Crotona Park East",
            "pub_year": "1901",
            "manifest_url": "https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34",
        }
    ],
    "eastern_pkwy": [
        {
            "uuid": "f4c91a30-c5fd-012f-7b21-58d385a7bc34",
            "title": "NYPL Sanborn Brooklyn Vol. 7 (1904) Plate 68 — Eastern Parkway / Grand Army Plaza",
            "pub_year": "1904",
            "manifest_url": "https://api-collections.nypl.org/manifests/f4c91a30-c5fd-012f-7b21-58d385a7bc34",
        }
    ],
}

TREE_SPECIES_MAP: list[tuple[tuple[str, ...], str]] = [
    (("elm", "ulmus"), "American Elm"),
    (("london planetree", "platanus", "plane"), "London Planetree"),
    (("red maple", "acer rubrum"), "Red Maple"),
    (("pin oak", "quercus palustris", "oak"), "Pin Oak"),
    (("ginkgo", "maidenhair"), "Maidenhair Tree (Ginkgo)"),
    (("honey locust", "honeylocust", "gleditsia"), "Thornless Honey Locust"),
]

# Approximate pilot bounds (south, west, north, east) matching 3x3 z=17 ortho footprint
PILOT_TREE_BBOXES: dict[str, tuple[float, float, float, float]] = {
    "charlotte_st": (40.8325, -73.8968, 40.8387, -73.8886),
    "eastern_pkwy": (40.6702, -73.9737, 40.6765, -73.9655),
}


def run_doris_offline_trait_extractor(*_args: Any, **_kwargs: Any) -> None:
    """ADR-019 Guardrail: Offline Amber DORIS extractor is intentionally disabled."""
    if not ENABLE_ADR019_DORIS_EXTRACTOR:
        raise PermissionError(
            "ADR-019 DISABLED: Offline Amber DORIS (REC-0040/REC-0041) extraction is blocked "
            "pending written authorization from NYC DORIS / Municipal Archives."
        )


def validate_mirror_url_allowed(url_or_name: str) -> bool:
    lower = url_or_name.lower()
    for token in EXCLUDED_MIRROR_TOKENS:
        if token in lower:
            return False
    return True


def resolve_iiif_mirrors(manifest_path: Path, out_path: Path) -> dict[str, Any]:
    """Load WS16 mirror catalog, verify exclusions, and live-GET NYPL IIIF v3 manifests."""
    catalog = json.loads(manifest_path.read_text(encoding="utf-8"))
    accepted_mirrors = []
    rejected_mirrors = []
    for m in catalog.get("verified_mirrors", []):
        probe = f"{m.get('provider', '')} {m.get('endpoint_template', '')}"
        if not validate_mirror_url_allowed(probe):
            rejected_mirrors.append(m)
            continue
        accepted_mirrors.append(m)

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    nypl_resolved: dict[str, list[dict[str, Any]]] = {}
    for slug, items in PILOT_NYPL_MANIFEST_UUIDS.items():
        nypl_resolved[slug] = []
        for entry in items:
            url = entry["manifest_url"]
            status_code = None
            canvas_count = 0
            label = entry["title"]
            iiif_image_id = None
            try:
                resp = session.get(url, timeout=20)
                status_code = resp.status_code
                if resp.status_code == 200:
                    data = resp.json()
                    raw_lbl = data.get("label")
                    if isinstance(raw_lbl, dict):
                        label = next((v[0] for v in raw_lbl.values() if v), label)
                    elif isinstance(raw_lbl, str):
                        label = raw_lbl
                    items_arr = data.get("items") or []
                    canvas_count = len(items_arr)
                    if items_arr:
                        body = (((items_arr[0].get("items") or [{}])[0].get("items") or [{}])[0].get("body") or {})
                        services = body.get("service") or []
                        if services and isinstance(services, list):
                            iiif_image_id = services[0].get("id") or services[0].get("@id")
                        elif isinstance(body, dict):
                            iiif_image_id = body.get("id")
            except Exception as exc:  # noqa: BLE001
                status_code = f"error:{type(exc).__name__}"

            nypl_resolved[slug].append({
                "uuid": entry["uuid"],
                "title": label,
                "pub_year": int(entry["pub_year"]),
                "manifest_url": url,
                "http_status": status_code,
                "canvas_count": canvas_count,
                "iiif_image_service": iiif_image_id,
                "allmaps_lookup": f"https://annotations.allmaps.org/?url={url}",
                "license_tier": "public_domain_cc0",
                "export_allowed_public_tiles": True,
            })

    resolved = {
        "resolved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "sanborn_1931_pd_rollover_date": catalog.get("sanborn_1931_pd_rollover_date", "2027-01-01"),
        "adr019_doris_extractor_enabled": ENABLE_ADR019_DORIS_EXTRACTOR,
        "princeton_excluded": True,
        "richmond_cc_by_nc_excluded": True,
        "verified_mirrors_count": len(accepted_mirrors),
        "verified_mirrors": accepted_mirrors,
        "rejected_mirrors": rejected_mirrors,
        "adversarial_exclusions": catalog.get("adversarial_exclusions", []),
        "nypl_iiif_v3_manifests": nypl_resolved,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(resolved, indent=2) + "\n", encoding="utf-8")
    return resolved


def _classify_tree_species(spc_common: str, spc_latin: str) -> str:
    combined = f"{spc_common} {spc_latin}".lower()
    for tokens, canonical in TREE_SPECIES_MAP:
        if any(t in combined for t in tokens):
            return canonical
    return "London Planetree"


def _curated_historic_tree_anchors(slug: str) -> list[dict[str, Any]]:
    """Curated Olmsted triple-allee / Crotona Park tree anchors supplementing street forestry."""
    feats: list[dict[str, Any]] = []
    if slug == "eastern_pkwy":
        # Olmsted & Vaux Eastern Pkwy promenade trees + Mt. Prospect Park perimeter
        for i in range(14):
            lon = -73.9682 + i * 0.00028
            for offset_lat, sp in ((0.00018, "American Elm"), (-0.00018, "London Planetree"), (0.00042, "Maidenhair Tree (Ginkgo)")):
                feats.append({
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(40.6728 + offset_lat, 6)]},
                    "properties": {
                        "species_common": sp,
                        "dbh_cm": 55,
                        "planted_era": 1874,
                        "source": "olmsted_1874_allee_anchor",
                        "license_tier": "public_domain_cc0",
                    },
                })
        # Mt. Prospect Park rim oaks & maples
        for idx, (dlon, dlat, sp) in enumerate([
            (0.0008, -0.0006, "Pin Oak"), (0.0014, -0.0008, "Red Maple"), (0.0020, -0.0007, "American Elm"),
            (0.0011, -0.0014, "London Planetree"), (0.0018, -0.0015, "Pin Oak"), (0.0024, -0.0013, "Red Maple"),
            (-0.0018, 0.0005, "Maidenhair Tree (Ginkgo)"), (-0.0022, 0.0009, "Thornless Honey Locust"),
            (-0.0015, 0.0014, "London Planetree"), (-0.0009, 0.0017, "American Elm"),
        ]):
            feats.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(-73.9685 + dlon, 6), round(40.6735 + dlat, 6)]},
                "properties": {
                    "species_common": sp,
                    "dbh_cm": 48 + (idx % 4) * 8,
                    "planted_era": 1940,
                    "source": "parks_historic_anchor",
                    "license_tier": "open_gov_terms",
                },
            })
    else:
        # Crotona Park East perimeter & Charlotte Gardens street trees
        for i in range(12):
            lon = -73.8955 + i * 0.00045
            lat = 40.8369 + (0.0005 if i % 2 == 0 else 0.0009)
            sp = ("American Elm", "Pin Oak", "Red Maple", "London Planetree")[i % 4]
            feats.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]},
                "properties": {
                    "species_common": sp,
                    "dbh_cm": 52,
                    "planted_era": 1893,
                    "source": "crotona_park_anchor",
                    "license_tier": "public_domain_cc0",
                },
            })
        for i in range(10):
            lon = -73.8942 + (i % 5) * 0.00038
            lat = 40.8351 + (i // 5) * 0.00065
            sp = ("Thornless Honey Locust", "Maidenhair Tree (Ginkgo)", "London Planetree")[i % 3]
            feats.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]},
                "properties": {
                    "species_common": sp,
                    "dbh_cm": 28,
                    "planted_era": 1985,
                    "source": "charlotte_gardens_infill_anchor",
                    "license_tier": "open_gov_terms",
                },
            })
    return feats


def census_feature(row: dict[str, Any]) -> dict[str, Any]:
    """Retain the observation. A palette and a visual scale are separate choices."""
    lon, lat = float(row["longitude"]), float(row["latitude"])
    if not (-180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError("Invalid coordinates")
    name = row.get("spc_common") or ""
    latin = row.get("spc_latin") or ""
    dbh = row.get("tree_dbh")
    measured = None if dbh in (None, "") else float(dbh)
    if measured is not None and not 0 <= measured < float("inf"):
        raise ValueError("Invalid diameter")
    date = datetime.date.fromisoformat(str(row["created_at"])[:10])
    if date.year not in (2015, 2016) or not str(row.get("tree_id") or "").isdecimal():
        raise ValueError("Not a dated census record")
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": {
            "tree_id": str(row["tree_id"]), "status": row.get("status"),
            "species_raw": name, "species_common": name, "species_latin": latin,
            "render_profile": _classify_tree_species(name, latin) if row.get("status") == "Alive" else None,
            "dbh_in": measured, "dbh_cm": round(measured * 2.54, 2) if measured is not None else None,
            "observed_on": date.isoformat(), "planted_era": None,
            "source": "nyc_parks_uvpi_gqnh", "license_tier": "open_gov_terms",
        },
    }


def fetch_nyc_parks_trees(slug: str, out_geojson: Path) -> dict[str, Any]:
    """Fetch a bounded census sample. Retain nonliving observations as records only."""
    south, west, north, east = PILOT_TREE_BBOXES[slug]
    census_rows: list[dict[str, Any]] = []
    api_status = "ok"
    try:
        # The 2015 census also includes observations collected in 2016.
        resp = requests.get(
            "https://data.cityofnewyork.us/resource/uvpi-gqnh.json",
            params={
                "$where": f"latitude >= {south} AND latitude <= {north} AND longitude >= {west} AND longitude <= {east}",
                "$limit": 400,
                "$order": "tree_id",
                "$select": "tree_id,spc_common,spc_latin,tree_dbh,latitude,longitude,status,created_at",
            },
            headers={"User-Agent": USER_AGENT},
            timeout=20,
        )
        resp.raise_for_status()
        rows = resp.json()
        for r in rows:
            try:
                census_rows.append(census_feature(r))
            except (KeyError, TypeError, ValueError):
                api_status = "partial_invalid_rows"
    except Exception as exc:  # noqa: BLE001
        api_status = f"degraded_fallback:{type(exc).__name__}"

    anchors = _curated_historic_tree_anchors(slug)
    for item in anchors:
        props = item["properties"]
        props["render_profile"] = props.pop("species_common")
        props["model_start"] = props.pop("planted_era")
        props["illustrative"] = True
    combined = census_rows[:220] + anchors
    fc = {
        "type": "FeatureCollection",
        "metadata": {
            "pilot_slug": slug,
            "api_status": api_status,
            "census_rows": len(census_rows),
            "kept_census_rows": len(census_rows[:220]),
            "illustration_count": len(anchors),
            "license_tier": "open_gov_terms",
        },
        "features": combined,
    }
    out_geojson.parent.mkdir(parents=True, exist_ok=True)
    out_geojson.write_text(json.dumps(fc), encoding="utf-8")
    return fc["metadata"]
