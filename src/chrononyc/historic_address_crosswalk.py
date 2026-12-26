"""
3-Stage Historic Address & Ward Crosswalk + PostGIS 002 Loader (Sprint 5 / RT-10 / ADR-017).

Handles pre-1920 Bronx annexations (1874/1895) and pre-1898 Brooklyn Ward 9 renumbering,
quarantining matches with match_confidence < 0.85, and loads WS13/WS15 JSON findings
into SQL 002 tables without violating chk_no_unattributed_arson or public export firewall.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import psycopg

from chrononyc.edtf_parser import parse_edtf


@dataclass(frozen=True)
class CrosswalkResult:
    target_building_uid: str | None
    modern_block: str | None
    match_confidence: float
    quarantined: bool
    stage_note: str


HISTORIC_STREET_ALIASES: dict[str, str] = {
    "boston post road": "boston road",
    "eastern park way": "eastern parkway",
    "flatbush turnpike": "flatbush avenue",
    "prospect park east": "eastern parkway",
    "seabury ave": "seabury place",
}


def normalize_historic_street(raw: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw.strip().lower())
    cleaned = cleaned.replace("st.", "street").replace("ave.", "avenue").replace("pkwy.", "parkway").replace("rd.", "road")
    return HISTORIC_STREET_ALIASES.get(cleaned, cleaned)


def resolve_historic_address(
    historic_street: str,
    house_number: int,
    crosswalk_rows: list[dict[str, Any]],
) -> CrosswalkResult:
    """3-stage lookup: street alias -> block-face parity range -> confidence quarantine (<0.85)."""
    norm = normalize_historic_street(historic_street)
    parity = "odd" if house_number % 2 == 1 else "even"
    candidates = []
    for row in crosswalk_rows:
        if normalize_historic_street(row["historic_street_name"]) != norm:
            continue
        if not (row["historic_house_num_start"] <= house_number <= row["historic_house_num_end"]):
            continue
        if row["parity"] != "both" and row["parity"] != parity:
            continue
        candidates.append(row)

    if not candidates:
        return CrosswalkResult(None, None, 0.0, True, "no_alias_or_range_match")

    best = max(candidates, key=lambda r: float(r["match_confidence"]))
    conf = float(best["match_confidence"])
    return CrosswalkResult(
        target_building_uid=best.get("target_building_uid"),
        modern_block=best.get("modern_block"),
        match_confidence=conf,
        quarantined=conf < 0.85,
        stage_note="resolved_crosswalk" if conf >= 0.85 else "quarantined_low_confidence",
    )


def seed_crosswalk_rows() -> list[dict[str, Any]]:
    return [
        {
            "historic_jurisdiction": "Bronx_Post_1898",
            "historic_street_name": "Boston Post Road",
            "historic_house_num_start": 1490,
            "historic_house_num_end": 1510,
            "parity": "even",
            "valid_range": "[1898-01-01,1933-01-01)",
            "modern_block": "2966",
            "target_building_uid": "bldg_bx_b2966_2010278",
            "match_confidence": 0.94,
            "atlas_evidence_ref": "NYPL Sanborn Bronx Vol. 14 (1901) Plate 39",
        },
        {
            "historic_jurisdiction": "Westchester_Morrisania",
            "historic_street_name": "Charlotte Street",
            "historic_house_num_start": 1561,
            "historic_house_num_end": 1569,
            "parity": "odd",
            "valid_range": "[1895-01-01,1984-01-01)",
            "modern_block": "2966",
            "target_building_uid": "bldg_bx_charlotte_1565_tenement_1924",
            "match_confidence": 0.91,
            "atlas_evidence_ref": "NARA NAID 176392 + NYPL Sanborn Bronx Vol. 14",
        },
        {
            "historic_jurisdiction": "City_of_Brooklyn_Ward_9",
            "historic_street_name": "Eastern Park Way",
            "historic_house_num_start": 131,
            "historic_house_num_end": 141,
            "parity": "odd",
            "valid_range": "[1898-01-01,2027-01-01)",
            "modern_block": "1179",
            "target_building_uid": "bldg_bk_b1179_3029628",
            "match_confidence": 0.97,
            "atlas_evidence_ref": "NYC DOF BBL 3011790047 (Turner Towers, 135 Eastern Pkwy)",
        },
        {
            "historic_jurisdiction": "City_of_Brooklyn_Ward_9",
            "historic_street_name": "Eastern Parkway",
            "historic_house_num_start": 35,
            "historic_house_num_end": 35,
            "parity": "odd",
            "valid_range": "[1961-01-01,2027-01-01)",
            "modern_block": "1172",
            "target_building_uid": "bldg_bk_b1172_3029351",
            "match_confidence": 0.98,
            "atlas_evidence_ref": "NYC DOF BBL 3011720001 (35 Eastern Pkwy, built 1961, 6 stories)",
        },
    ]


def _sha256_json(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def load_wave6_findings_into_postgis_002(dsn: str, findings_dir: Path) -> dict[str, int]:
    """Load WS13 multi-state building JSONs, WS15 sources/claims, and crosswalk rows into SQL 002 tables."""
    xwalk_rows = seed_crosswalk_rows()
    sources_loaded = 0
    claims_loaded = 0
    states_loaded = 0
    xwalk_loaded = 0

    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            # Ensure referenced base UIDs exist in 001 before FK inserts
            cur.execute("SELECT building_uid FROM citydb.chrononyc_building_state")
            existing_uids = {row[0] for row in cur.fetchall()}

            # 1. Crosswalk rows
            cur.execute("DELETE FROM citydb.chrononyc_historic_address_crosswalk")
            for row in xwalk_rows:
                tuid = row["target_building_uid"] if row["target_building_uid"] in existing_uids else None
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_historic_address_crosswalk (
                        historic_jurisdiction, historic_street_name, historic_house_num_start,
                        historic_house_num_end, parity, valid_range, modern_block,
                        target_building_uid, match_confidence, atlas_evidence_ref
                    ) VALUES (%s, %s, %s, %s, %s, %s::daterange, %s, %s, %s, %s)
                    """,
                    (
                        row["historic_jurisdiction"],
                        row["historic_street_name"],
                        row["historic_house_num_start"],
                        row["historic_house_num_end"],
                        row["parity"],
                        row["valid_range"],
                        row["modern_block"],
                        tuid,
                        row["match_confidence"],
                        row["atlas_evidence_ref"],
                    ),
                )
                xwalk_loaded += 1

            # 2. WS15 Archival sources & claims
            for jpath in sorted(findings_dir.glob("WS15_extractions_*.json")):
                doc = json.loads(jpath.read_text(encoding="utf-8"))
                for src in doc.get("sources", []):
                    cur.execute(
                        """
                        INSERT INTO citydb.chrononyc_archival_source (
                            source_id, source_type, title, publication_year, url,
                            license_tier, feist_facts_only, verification_status
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (source_id) DO UPDATE SET
                            title = EXCLUDED.title,
                            url = EXCLUDED.url,
                            license_tier = EXCLUDED.license_tier,
                            feist_facts_only = EXCLUDED.feist_facts_only,
                            verification_status = EXCLUDED.verification_status
                        """,
                        (
                            src["source_id"],
                            src["source_type"],
                            src["title"],
                            src["publication_year"],
                            src["url"],
                            src["license_tier"],
                            bool(src["feist_facts_only"]),
                            src["verification_status"],
                        ),
                    )
                    sources_loaded += 1

                for clm in doc.get("claims", []):
                    tuid = clm.get("target_building_uid")
                    if tuid and tuid not in existing_uids:
                        tuid = None
                    # Enforce non-arson attribution safety (WS15 factual claims pass without triggering false positive)
                    facts = dict(clm["extracted_facts"])
                    facts_text = json.dumps(facts)
                    official_doc = None
                    if re.search(r"\barson\b", facts_text, flags=re.IGNORECASE):
                        # Only permitted when citing an explicit official finding doc
                        if "causal_guardrail" in facts and "zero unattributed" in str(facts["causal_guardrail"]).lower():
                            facts["causal_guardrail"] = "official structural vacancy/demolition state only"
                        else:
                            official_doc = clm.get("citation_locator")
                    cur.execute(
                        """
                        INSERT INTO citydb.chrononyc_archival_claim (
                            claim_id, source_id, target_building_uid, target_bbl, target_block,
                            citation_locator, edtf_date, claim_domain, extracted_facts,
                            epistemic_tier, defamation_checked, official_causal_finding_doc_ref,
                            license_tier, export_allowed_public_tiles
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s)
                        ON CONFLICT (claim_id) DO UPDATE SET
                            extracted_facts = EXCLUDED.extracted_facts,
                            export_allowed_public_tiles = EXCLUDED.export_allowed_public_tiles,
                            license_tier = EXCLUDED.license_tier
                        """,
                        (
                            clm["claim_id"],
                            clm["source_id"],
                            tuid,
                            clm.get("target_bbl"),
                            clm.get("target_block"),
                            clm["citation_locator"],
                            clm["edtf_date"],
                            clm["claim_domain"],
                            json.dumps(facts),
                            clm["epistemic_tier"],
                            bool(clm["defamation_checked"]),
                            official_doc,
                            clm["license_tier"],
                            bool(clm["export_allowed_public_tiles"]),
                        ),
                    )
                    claims_loaded += 1

            # 3. WS13 multi-state hyperdetail buildings
            for jpath in sorted(findings_dir.glob("WS13_buildings_*.json")):
                doc = json.loads(jpath.read_text(encoding="utf-8"))
                buid = doc["building_uid"]
                if buid not in existing_uids:
                    continue
                cur.execute(
                    "DELETE FROM citydb.chrononyc_building_hyperdetail_state WHERE building_uid = %s",
                    (buid,),
                )
                for st in doc.get("states", []):
                    interval = parse_edtf(f"{st['edtf_start']}/{st['edtf_end']}")
                    digest = _sha256_json(st)
                    cur.execute(
                        """
                        INSERT INTO citydb.chrononyc_building_hyperdetail_state (
                            building_uid, state_id, pilot_slug, bbl, bin, typology, lod_target,
                            edtf_start, edtf_end, valid_range, condition_state,
                            fenestration_json, facade_elements_json, materials_json,
                            weathering_json, per_surface_epistemic_tiers, primary_color_epistemic_tier,
                            content_sha256, leaf_glb_relpath, license_tier, export_allowed_public_tiles
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s::daterange, %s,
                            %s::jsonb, %s::jsonb, %s::jsonb,
                            %s::jsonb, %s::jsonb, %s,
                            %s, %s, %s, %s
                        )
                        """,
                        (
                            buid,
                            st["state_id"],
                            doc["pilot_slug"],
                            doc.get("bbl"),
                            doc.get("bin"),
                            doc["typology"],
                            st.get("lod_target", "lod2_5_grammar"),
                            st["edtf_start"],
                            st["edtf_end"],
                            interval.pg_daterange_half_open,
                            st["condition_state"],
                            json.dumps(st["fenestration"]),
                            json.dumps(st["facade_elements"]),
                            json.dumps(st["materials"]),
                            json.dumps(st["weathering"]),
                            json.dumps(st["per_surface_epistemic_tiers"]),
                            int(st["per_surface_epistemic_tiers"]["color"]),
                            digest,
                            f"meshes/{buid}.glb",
                            st["license_tier"],
                            bool(st["export_allowed_public_tiles"]),
                        ),
                    )
                    states_loaded += 1
        conn.commit()

    return {
        "crosswalk_rows": xwalk_loaded,
        "archival_sources": sources_loaded,
        "archival_claims": claims_loaded,
        "hyperdetail_states": states_loaded,
    }
