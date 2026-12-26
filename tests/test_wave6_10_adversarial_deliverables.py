"""Automated regression tests verifying all Wave 6-10 Gemini deliverables, firewall invariants, and SQL DDL."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FINDINGS_DIR = REPO_ROOT / "research" / "wave6_hyperplan" / "findings"
CATALOGS_DIR = REPO_ROOT / "research" / "wave6_hyperplan" / "catalogs"
SQL_002 = REPO_ROOT / "sql" / "002_chrononyc_4d_hyperdetail_seasonal.sql"
VALIDATOR = REPO_ROOT / "scripts" / "validate_wave6_schemas.py"


def test_strict_wave6_validator_passes_all_findings():
    res = subprocess.run(
        [sys.executable, str(VALIDATOR), "--strict", "--check-findings", str(FINDINGS_DIR)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"Validator failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}"
    assert "11 finding JSON file(s) verified" in res.stdout


def test_all_8_workstream_reports_present_and_substantive():
    expected_md = [
        "WS11_map_terrain_report.md",
        "WS12_colorization_pbr_report.md",
        "WS13_architectural_grammars_report.md",
        "WS14_progressive_pipeline_report.md",
        "WS15_archival_books_report.md",
        "WS16_iiif_mirrors_legal_report.md",
        "WS17_seasonal_weather_report.md",
        "WS18_review_synthesis.md",
    ]
    for name in expected_md:
        p = FINDINGS_DIR / name
        assert p.exists(), f"Missing report {name}"
        assert p.stat().st_size >= 1500, f"Report too short: {name}"


def test_catalogs_and_sql002_guardrails():
    swatches = json.loads((CATALOGS_DIR / "WS12_material_swatches.json").read_text(encoding="utf-8"))
    assert len(swatches["materials"]) == 12
    mirrors = json.loads((CATALOGS_DIR / "WS16_iiif_mirrors_manifest.json").read_text(encoding="utf-8"))
    excluded_names = " ".join(x["institution"] for x in mirrors["adversarial_exclusions"])
    assert "Princeton" in excluded_names
    assert "DORIS" in excluded_names

    ddl = SQL_002.read_text(encoding="utf-8")
    assert "EXCLUDE USING GIST" in ddl
    assert "chk_hyper_public_export_firewall" in ddl
    assert "chk_no_unattributed_arson" in ddl
    assert "v_chrononyc_detail_readiness_score" in ddl
