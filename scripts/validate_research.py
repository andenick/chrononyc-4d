#!/usr/bin/env python3
"""Strict Draft 2020-12 JSON Schema & Cross-Artifact Semantic Validator for ChronoNYC 4D."""
import argparse
import json
import math
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

FILE_SCHEMA_MAP = {
    "WS01_precedents.json": "dataset_source.schema.json",
    "WS02_repos.json": "repo_evaluation.schema.json",
    "WS03_bronx_datasets.json": "dataset_source.schema.json",
    "WS04_geospatial_datasets.json": "dataset_source.schema.json",
    "WS05_pipeline_repos.json": "repo_evaluation.schema.json",
    "WS05_reconstruction_adrs.json": "decision_matrix.schema.json",
    "WS06_rendering_adrs.json": "decision_matrix.schema.json",
    "WS07_pose_repos.json": "repo_evaluation.schema.json",
    "WS08_sample_entities.json": "4d_entity_model.schema.json",
    "WS08_data_model_adrs.json": "decision_matrix.schema.json",
    "WS09_license_matrix.json": "dataset_source.schema.json",
    "WS10_adrs.json": "decision_matrix.schema.json",
}

EXPECTED_REPORTS = [
    "WS01_precedents_report.md",
    "WS02_oss_audit_report.md",
    "WS03_bronx_archives_report.md",
    "WS04_geospatial_spine_report.md",
    "WS05_reconstruction_pipelines_report.md",
    "WS06_rendering_streaming_report.md",
    "WS07_pose_estimation_report.md",
    "WS08_data_model_report.md",
    "WS09_licensing_ethics_report.md",
    "WS10_master_synthesis_report.md",
]

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="Fail on any missing file or semantic warning")
    parser.add_argument("--status", action="store_true", help="Print workstream completion table")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    schemas_dir = repo_root / "research" / "schemas"
    findings_dir = repo_root / "research" / "findings"

    schemas = {}
    for sfile in schemas_dir.glob("*.schema.json"):
        data = json.loads(sfile.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(data)
        schemas[sfile.name] = Draft202012Validator(data)

    errors = []
    rows = []

    for rpt in EXPECTED_REPORTS:
        p = findings_dir / rpt
        if not p.exists() or p.stat().st_size < 200:
            errors.append(f"Missing or stub report: {rpt}")
            rows.append((rpt, "MD_REPORT", "FAIL", 0))
        else:
            rows.append((rpt, "MD_REPORT", "PASS", p.stat().st_size))

    for jname, sname in FILE_SCHEMA_MAP.items():
        jp = findings_dir / jname
        if not jp.exists():
            errors.append(f"Missing JSON artifact: {jname}")
            rows.append((jname, sname, "MISSING", 0))
            continue
        payload = json.loads(jp.read_text(encoding="utf-8"))
        validator = schemas[sname]
        v_errs = list(validator.iter_errors(payload))
        for e in v_errs:
            errors.append(f"{jname} -> {list(e.path)}: {e.message}")

        # Semantic checks for ADR decision matrices
        if sname == "decision_matrix.schema.json":
            for dec in payload.get("decisions", []):
                adr_id = dec["adr_id"]
                c_names = [c["name"] for c in dec["criteria"]]
                w_sum = sum(c["weight"] for c in dec["criteria"])
                if not math.isclose(w_sum, 1.0, abs_tol=0.01):
                    errors.append(f"{jname}:{adr_id} criteria weights sum to {w_sum:.4f} (expected 1.0 +- 0.01)")
                opt_names = [o["name"] for o in dec["options"]]
                if dec["recommended_option"] not in opt_names:
                    errors.append(f"{jname}:{adr_id} recommended_option '{dec['recommended_option']}' not in options")
                for opt in dec["options"]:
                    if set(opt["scores"].keys()) != set(c_names):
                        errors.append(f"{jname}:{adr_id} option '{opt['name']}' score keys mismatch criteria")

        # Semantic checks for 4D entity graph
        if sname == "4d_entity_model.schema.json":
            uids = {b["building_uid"] for b in payload.get("buildings", [])}
            for edge in payload.get("lineage_edges", []):
                if args.strict and (edge["from_uid"] not in uids or edge["to_uid"] not in uids):
                    errors.append(f"{jname} lineage edge {edge['from_uid']} -> {edge['to_uid']} references missing building_uid")

        count = sum(len(v) for v in payload.values() if isinstance(v, list))
        rows.append((jname, sname, "PASS" if not v_errs else "FAIL", count))

    if args.status:
        print(f"{'Artifact':<40} | {'Contract':<30} | {'Status':<7} | {'Count/Bytes'}")
        print("-" * 96)
        for name, contract, st, metric in rows:
            print(f"{name:<40} | {contract:<30} | {st:<7} | {metric}")

    if errors:
        print("\nVALIDATION ERRORS:", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    print(f"\nSTRICT VALIDATION PASSED: {len(EXPECTED_REPORTS)} Markdown reports + {len(FILE_SCHEMA_MAP)} JSON artifacts verified.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
