"""Offline source and rights checks for the two expansion studies."""
import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "research/expansion/archives.json"
HISTORY = ROOT / "docs/expansion/HISTORY.md"
AREAS = {"union_square", "astoria_33_31"}


def test_archive_catalog_identifiable_sources():
    items = json.loads(INDEX.read_text())
    assert len(items) == len({row["id"] for row in items})
    assert len(items) == len({row["url"] for row in items})
    for row in items:
        assert row["id"].startswith("hist-")
        url = urlsplit(row["url"])
        assert url.scheme == "https" and url.hostname and not url.username
        assert row["area"] in AREAS | {"both"}
        assert row["status"] in {"item", "collection", "lead"}
        for field in ("period", "name", "provider", "use", "caveat"):
            assert row[field].strip()
        assert row["tier"] in {"review", "amber", "red", "green"}
        assert row["tier"] != "green" or row.get("rights_evidence")
        assert row["export_allowed_public_tiles"] is False


@pytest.mark.parametrize("area", sorted(AREAS))
def test_archive_casebook_requires_local_evidence(area):
    items = json.loads(INDEX.read_text())
    local = [row for row in items if row["area"] == area]
    assert len({row["provider"] for row in local}) >= 2
    assert any(row["status"] == "item" for row in local)
    casebook = HISTORY.read_text()
    for row in local:
        assert row["id"] in casebook
    for term in ("33 ST", "31 AVE", "M089", "9130", "9131", "24511", "190748"):
        assert term in casebook


def test_photo_dates_and_neighboring_corners_stay_distinct():
    rows = {r["id"]: r for r in json.loads(INDEX.read_text())}
    corner = rows["hist-crossing"]
    assert corner["url"].endswith("18d9d0d0-c556-012f-3371-58d385a7bc34")
    assert corner["period"] == "1927" and corner["tier"] == "red"
    assert "33rd Street" in corner["name"] and "31st Avenue" in corner["name"]
    other = rows["hist-west"]
    assert other["url"] != corner["url"] and "31st Street" in other["name"]
    assert "1870" in other["period"] and "1980" in other["period"]
    assert "1931" not in other["period"]
    for entry in rows.values():
        if entry["provider"] == "NYPL":
            assert entry["url"].startswith("https://api-collections.nypl.org/manifests/")
            assert entry["rights_evidence"].strip()
            assert entry["tier"] in {"red", "review"}
