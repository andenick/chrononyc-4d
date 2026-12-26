#!/usr/bin/env python3
"""Strict Draft 2020-12 Validator & Firewall Checker for ChronoNYC 4D Wave 6-10 Hyperplan Schemas."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

EXPECTED_SCHEMAS = [
    "map_era_layer_manifest.schema.json",
    "building_architectural_detail.schema.json",
    "archival_knowledge_extraction.schema.json",
    "seasonal_phenology_weather.schema.json",
    "gemini_hyperplan_review_response.schema.json",
]

GREEN_LICENSE_TIERS = {"public_domain_cc0", "open_gov_terms"}

EXPECTED_HYPOTHESES = {f"H{i}" for i in range(9, 17)}
EXPECTED_ADRS = {f"ADR-{i:03d}" for i in range(11, 21)}
EXPECTED_RED_TEAM = {f"RT-{i:02d}" for i in range(1, 13)}


def _build_format_checker() -> FormatChecker:
    checker = FormatChecker()

    @checker.checks("uri")
    def _is_uri(value: Any) -> bool:
        if not isinstance(value, str):
            return True
        parsed = urlparse(value)
        return bool(parsed.scheme and parsed.netloc)

    return checker


def infer_schema_for_file(filename: str) -> str | None:
    lower = filename.lower()
    if "map_layers" in lower or "map_era_layer" in lower:
        return "map_era_layer_manifest.schema.json"
    if "buildings" in lower or "building_architectural_detail" in lower:
        return "building_architectural_detail.schema.json"
    if "extractions" in lower or "archival_knowledge" in lower:
        return "archival_knowledge_extraction.schema.json"
    if "seasonal_phenology" in lower:
        return "seasonal_phenology_weather.schema.json"
    if "gemini_review_response" in lower or "gemini_hyperplan_review_response" in lower:
        return "gemini_hyperplan_review_response.schema.json"
    return None


def check_public_export_firewall(obj: Any, path: str = "$") -> list[str]:
    """Recursively ensure export_allowed_public_tiles=true never pairs with non-Green license_tier."""
    errors: list[str] = []
    if isinstance(obj, dict):
        if obj.get("export_allowed_public_tiles") is True:
            tier = obj.get("license_tier")
            if tier not in GREEN_LICENSE_TIERS:
                errors.append(
                    f"{path}: export_allowed_public_tiles=true requires Green license_tier "
                    f"{sorted(GREEN_LICENSE_TIERS)}, got {tier!r}"
                )
        for key, value in obj.items():
            errors.extend(check_public_export_firewall(value, f"{path}.{key}"))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            errors.extend(check_public_export_firewall(item, f"{path}[{idx}]"))
    return errors


def check_review_response_semantics(payload: dict[str, Any], label: str) -> list[str]:
    errors: list[str] = []
    h_ids = [item["hypothesis_id"] for item in payload.get("hypothesis_verdicts", [])]
    if set(h_ids) != EXPECTED_HYPOTHESES or len(h_ids) != len(set(h_ids)):
        errors.append(
            f"{label}: hypothesis_verdicts must cover unique IDs {sorted(EXPECTED_HYPOTHESES)}, got {h_ids}"
        )

    adr_ids = [item["adr_id"] for item in payload.get("adr_reviews", [])]
    if set(adr_ids) != EXPECTED_ADRS or len(adr_ids) != len(set(adr_ids)):
        errors.append(
            f"{label}: adr_reviews must cover unique IDs {sorted(EXPECTED_ADRS)}, got {adr_ids}"
        )

    rt_ids = [item["question_id"] for item in payload.get("red_team_answers", [])]
    if set(rt_ids) != EXPECTED_RED_TEAM or len(rt_ids) != len(set(rt_ids)):
        errors.append(
            f"{label}: red_team_answers must cover unique IDs {sorted(EXPECTED_RED_TEAM)}, got {rt_ids}"
        )

    sprints = [item["sprint_number"] for item in payload.get("approved_sprint_roadmap", [])]
    if set(sprints) != {5, 6, 7, 8, 9, 10} or len(sprints) != len(set(sprints)):
        errors.append(f"{label}: approved_sprint_roadmap must cover unique sprints [5..10], got {sprints}")

    return errors


def load_wave6_validators(schemas_dir: Path) -> tuple[dict[str, Draft202012Validator], list[str]]:
    errors: list[str] = []
    validators: dict[str, Draft202012Validator] = {}
    fmt_checker = _build_format_checker()

    for sname in EXPECTED_SCHEMAS:
        spath = schemas_dir / sname
        if not spath.exists():
            errors.append(f"Missing Wave 6 schema: {spath}")
            continue
        schema_data = json.loads(spath.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema_data)
        validators[sname] = Draft202012Validator(schema_data, format_checker=fmt_checker)
    return validators, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate ChronoNYC 4D Wave 6-10 schemas and Gemini return JSONs.")
    parser.add_argument("--strict", action="store_true", help="Fail on any missing file, schema error, or firewall breach.")
    parser.add_argument("--check-findings", type=Path, default=None, help="Directory containing Gemini Wave 6-10 JSON findings.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    schemas_dir = repo_root / "research" / "wave6_hyperplan" / "schemas"

    validators, errors = load_wave6_validators(schemas_dir)

    print(f"{'Wave 6 Schema':<48} | {'Status'}")
    print("-" * 60)
    for sname in EXPECTED_SCHEMAS:
        status = "PASS" if sname in validators else "FAIL"
        print(f"{sname:<48} | {status}")

    checked_findings = 0
    if args.check_findings is not None:
        if not args.check_findings.is_dir():
            errors.append(f"--check-findings path is not a directory: {args.check_findings}")
        else:
            for jpath in sorted(args.check_findings.glob("*.json")):
                sname = infer_schema_for_file(jpath.name)
                if sname is None:
                    if args.strict:
                        errors.append(f"Unrecognized Wave 6 JSON filename (cannot infer schema): {jpath.name}")
                    continue
                if sname not in validators:
                    continue
                payload = json.loads(jpath.read_text(encoding="utf-8"))
                for verr in validators[sname].iter_errors(payload):
                    errors.append(f"{jpath.name} -> {list(verr.path)}: {verr.message}")
                errors.extend(check_public_export_firewall(payload, jpath.name))
                if sname == "gemini_hyperplan_review_response.schema.json":
                    errors.extend(check_review_response_semantics(payload, jpath.name))
                checked_findings += 1

    if errors:
        print("\nWAVE 6 VALIDATION ERRORS:", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    msg = f"\nWAVE 6 VALIDATION PASSED: {len(validators)}/{len(EXPECTED_SCHEMAS)} Draft 2020-12 schemas verified"
    if args.check_findings is not None:
        msg += f" + {checked_findings} finding JSON file(s) verified"
    print(msg + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
