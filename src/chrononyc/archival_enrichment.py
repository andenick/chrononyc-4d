"""Cited facts and current survey states. Never overwrite a curated timeline."""
from __future__ import annotations

import json
from pathlib import Path

from psycopg.types.json import Jsonb

from chrononyc.architectural_grammars import classify_nyc_grammar
from chrononyc.incremental_tile_rebuilder import compute_building_content_sha256
from chrononyc.license_firewall import evaluate_asset_export, evaluate_sanborn_sheet

EVIDENCE = Path(__file__).resolve().parents[2] / "data/curated/archival_evidence.json"


def add_archival_evidence(conn, dossiers, lpc_records):
    """Run in the same transaction as 003. One inventory claim per exact BIN+BBL."""
    doc = json.loads(EVIDENCE.read_text())
    sources = doc["sources"]
    claims = doc["claims"]
    for key, (kind, title, year, url, tier) in sources.items():
        if kind == "sanborn_atlas" and not evaluate_sanborn_sheet(year, "raster_redistribution").export_allowed_public_tiles:
            raise PermissionError("Sanborn edition has not entered the public domain")
        if not evaluate_asset_export(tier, [], title).export_allowed_public_tiles:
            raise PermissionError(key)
        conn.execute("""
            INSERT INTO citydb.chrononyc_archival_source
                (source_id, source_type, title, publication_year, url, license_tier, feist_facts_only, verification_status)
            VALUES (%s,%s,%s,%s,%s,%s,true,'verified_live')
            ON CONFLICT (source_id) DO UPDATE SET title=excluded.title, url=excluded.url,
                publication_year=excluded.publication_year, license_tier=excluded.license_tier
        """, ("src_"+key, kind, title, year, url, tier))

    inventory = {(r["bin"], r["bbl"]): r["raw_json"] for r in lpc_records
                 if r["dataset_source"] == "gpmc-yuvp" and r["bin"] and r["bbl"]}
    rows = conn.execute("""
        SELECT building_uid, paradata_json, condition_state, surface_epistemic_tiers, license_tier
        FROM citydb.chrononyc_building_state
        WHERE export_allowed_public_tiles AND paradata_json->>'source' LIKE 'Socrata%'
    """)
    states = 0
    for uid, props, condition, tiers, license_tier in rows:
        d = dossiers.get(uid)
        if not d:
            continue
        bin_id, bbl = props["bin"], props["bbl"]
        record = inventory.get((bin_id, bbl))
        facts = {}
        if record:
            facts = {k: record[k] for k in ("hist_dist", "des_addres", "arch_build", "date_combo",
                     "build_type", "style_prim", "mat_prim", "mat_sec")
                     if record.get(k) not in (None, "", "0", "Not determined")}
            claims.append(dict(id="inventory_"+uid, source="lpc_inventory", uid=uid, bbl=bbl,
                               block=props["block"], domain="facade_detail", date="2026",
                               locator=f"gpmc-yuvp BIN {bin_id}, BBL {bbl}", facts=facts))
        elif props["block"] not in {"2966", "2967", "2977"}:
            continue
        if not evaluate_asset_export(license_tier, [], json.dumps(facts)).export_allowed_public_tiles:
            raise PermissionError(uid)

        typology, _, color = classify_nyc_grammar({**props, "stories": d["story_count"], "condition_state": condition})
        if "mat_prim" in facts:
            color = 2
        state = {
            "fenestration": {k: d[k] for k in ("allow_shader_windows", "fenestration_style", "bay_spacing_m", "floor_to_floor_m")},
            "facade": {"inventory": facts, "sources": d["evidence_sources"], "category": d["structure_category"],
                       "height_m": d["height_m"], "stories": d["story_count"], "dob_jobs": d["dob_job_count"]},
            "materials": [d[k+"_material_id"] for k in ("base", "primary", "accent", "roof")],
            "tiers": {**tiers, "color": color},
        }
        # This is current evidence, not proof that a facade was unchanged since construction.
        result = conn.execute("""
            INSERT INTO citydb.chrononyc_building_hyperdetail_state
              (building_uid,state_id,pilot_slug,bbl,bin,typology,edtf_start,edtf_end,valid_range,
               condition_state,fenestration_json,facade_elements_json,materials_json,weathering_json,
               per_surface_epistemic_tiers,primary_color_epistemic_tier,content_sha256,license_tier,
               export_allowed_public_tiles)
            SELECT %s,'survey_2026',%s,%s,%s,%s,'2026','2026','[2026-01-01,2027-01-01)'::daterange,
                   %s,%s,%s,%s,'{}'::jsonb,%s,%s,%s,%s,true
            WHERE NOT EXISTS (
                SELECT 1 FROM citydb.chrononyc_building_hyperdetail_state
                WHERE building_uid=%s AND state_id <> 'survey_2026'
                  AND valid_range && '[2026-01-01,2027-01-01)'::daterange)
            ON CONFLICT (building_uid,state_id) DO UPDATE SET
                fenestration_json=excluded.fenestration_json, facade_elements_json=excluded.facade_elements_json,
                materials_json=excluded.materials_json, per_surface_epistemic_tiers=excluded.per_surface_epistemic_tiers,
                primary_color_epistemic_tier=excluded.primary_color_epistemic_tier, typology=excluded.typology,
                condition_state=excluded.condition_state, content_sha256=excluded.content_sha256
        """, (uid, d["pilot_slug"], bbl, bin_id, typology, condition, Jsonb(state["fenestration"]),
              Jsonb(state["facade"]), Jsonb(state["materials"]), Jsonb(state["tiers"]), color,
              compute_building_content_sha256(state), license_tier, uid))
        states += result.rowcount

    for claim in claims:
        tier = sources[claim["source"]][-1]
        if not evaluate_asset_export(tier, [], json.dumps(claim)).export_allowed_public_tiles:
            raise PermissionError(claim["id"])
        conn.execute("""
            INSERT INTO citydb.chrononyc_archival_claim
              (claim_id,source_id,target_building_uid,target_bbl,target_block,citation_locator,
               edtf_date,claim_domain,extracted_facts,epistemic_tier,defamation_checked,license_tier,export_allowed_public_tiles)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,2,true,%s,true)
            ON CONFLICT (claim_id) DO UPDATE SET extracted_facts=excluded.extracted_facts,
                citation_locator=excluded.citation_locator, edtf_date=excluded.edtf_date,
                target_building_uid=excluded.target_building_uid, target_bbl=excluded.target_bbl,
                target_block=excluded.target_block, source_id=excluded.source_id, license_tier=excluded.license_tier
        """, ("clm_"+claim["id"], "src_"+claim["source"], claim.get("uid"), claim.get("bbl"),
              claim.get("block"), claim["locator"], claim["date"], claim["domain"], Jsonb(claim["facts"]), tier))
    return {"states": states, "claims": len(claims)}
