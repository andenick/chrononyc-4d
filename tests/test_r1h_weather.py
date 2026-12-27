"""Provenance and end-to-end weather cases. No new requests to NOAA."""
from datetime import date, timedelta
import gzip
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/r1/eighth/weather"
SOURCE = json.loads((EVIDENCE / "source.json").read_bytes())
PACK = ROOT / "viewer/public/data/usw00094728_daily_1869_2026.json.gz"


def test_pinned_rollup_dates_and_provenance():
    from chrononyc.weather_ingestor import NOAA_CSV_GZ_URL
    assert SOURCE["source"]["url"] == NOAA_CSV_GZ_URL
    assert SOURCE["source"]["rows"] == 466077
    packed = PACK.read_bytes()
    assert packed == (ROOT / "data/processed/tier_green_pd_cc" / PACK.name).read_bytes()
    assert sha256(packed).hexdigest() == SOURCE["compressed_sha256"]
    payload = gzip.decompress(packed)
    assert sha256(payload).hexdigest() == SOURCE["payload_sha256"]
    doc = json.loads(payload)
    rows, snapshots = doc.pop("days"), doc.pop("snapshots")
    assert doc == SOURCE["release"]
    assert len(snapshots) == SOURCE["matching_presets"] == 6
    assert len(rows) == SOURCE["matching_days"] == 57693
    first = date(1869, 1, 1)
    assert all(date.fromisoformat(k) == first + timedelta(days=i) for i, k in enumerate(rows))
    assert max(rows) == "2026-12-16"
    assert [k for k,r in rows.items() if None in r[:2]] == SOURCE["missing_temperatures"]
    assert [k for k,r in rows.items() if None not in r[:2] and r[0] < r[1]] == SOURCE["inverted_temperatures"]


def test_flag_diagnostics_and_browser_exceptions():
    from collections import Counter
    raw = SOURCE["nonblank_quality_or_presumed_zero"]
    assert Counter(r[1] for r in raw if r[4]) == dict(TMAX=34, TMIN=34, SNOW=11, SNWD=4)
    assert SOURCE["counts"]["SNWD"]["missing"] == 16561
    assert SOURCE["counts"]["SNOW"]["missing"] == 166
    assert SOURCE["unmarked_missing_depth"] == 731
    assert SOURCE["positive_precip_and_snow"] == 2133
    code = " ".join((ROOT / "viewer/src/scene/SeasonalWeatherEngine.ts").read_text().split())
    assert SOURCE["payload_sha256"] in code
    for mask in SOURCE["masked_dates"].values():
        assert mask in code


def test_three_weather_replay():
    if not shutil.which("node") or not (ROOT / "viewer/node_modules/typescript").exists():
        pytest.skip("Run npm ci in viewer to enable actual THREE weather checks")
    check = subprocess.run(["node", "scripts/qa_r1h_weather.cjs"], cwd=ROOT, capture_output=True, timeout=90)
    assert check.returncode == 0, (check.stderr, check.stdout)
    result = json.loads(check.stdout)
    assert result == json.loads((EVIDENCE / "replay.json").read_bytes())
    assert len(result["cases"]) == 21 and all(r["passed"] for r in result["cases"])
