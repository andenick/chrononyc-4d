"""Reconcile all queue rows with evidence and constrain the local R1 review scope."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research/r1/archives"
QUESTS = ROOT / "research/program/search_queue.csv"


PD = {
    "CENTRAL": "6d0f5fe2f26fdc92784673b670a85e1528a2f06958f5b2f76cdd6730a3c47365",
    "BROOKLYN": "9a6b41d409a17934510d59d7f13d1517c4d35836633b22c6220986b0908a7952",
    "CARTERVIEW": "33a2c9e33dd49e34102ff606e879c34c6914e22fc87ac787e60432413b3e24a0",
}


def verify_records(raw):
    """Recompute critical historical checks from the hash-verified local extracts."""
    from pyproj import Transformer
    from shapely.geometry import Point, shape
    from shapely import transform

    def rows(key):
        return json.loads((raw / key).read_text(encoding="utf8"))

    def text(key):
        return " ".join((raw / key).read_text(encoding="utf8").split())

    legal = [x for x in rows("DEEDS") if x["document_id"] == "FT_2590000626359"]
    parcels = {(x["block"], x["lot"]) for x in legal if x["borough"] == "2"}
    assert len(legal) == 80 and {("2966", "32"), ("2977", "322")} <= parcels
    assert ("2977", "20") not in parcels
    master, = rows("DEEDMASTER")
    assert master["doc_type"] == "AGMT" and master["recorded_datetime"].startswith("1985-10-16")
    assert "24 ft. x 48 ft. - 1152 sq. ft." in text("HUD")
    assert "Aluminum siding, double-hung wood windows" in text("HUD")
    assert "water is twenty feet" in text("WATER")
    assert "fifty feet high and thirty-five feet wide" in text("LPC0821")
    assert "forty-foot bronze screen decorated with fifteen" in text("LPC1963")
    assert "The reviewing stand was the cottage on the plaza at Union Square" in text("TIMES06")
    footprints = {x["bin"]: x for key in ("FP", "XFP") for x in rows(key)}
    assert [footprints[i]["mappluto_bbl"] for i in ("3029628", "3029351", "3029629")] == [
        "3011790047", "3011720001", "3011790061"
    ]
    assert {x["doitt_id"] for x in rows("FP") if x["mappluto_bbl"] == "1008440017"} == {
        "45280", "74013"
    }
    assert Counter(r["entrance_type"] for r in rows("MTA")) == {"Stair": 10, "Easement - Street": 2}
    addresses = {(r["house_number"], r["street_name"]): r["bin"] for r in rows("QAP")}
    assert addresses["30-94", "33"] == "4430931"
    assert addresses["30-98", "33"] == addresses["32-17", "31"] == "4430932"
    assert {r["segmentidt"] for r in rows("QNEV")} == {"0067781", "0067896"}
    for event in rows("QNEV"):
        assert event["apprstartd"].startswith("2024-04-06")
        assert event["apprenddat"].startswith("2024-12-29")
        assert event["apprdayswe"] == "sat,sun"
        assert event["apprsatope"] == event["apprsunope"] == "12:00"
        assert event["apprsatclo"] == event["apprsunclo"] == "20:00"
    assert not rows("QNRAIL")
    project = Transformer.from_crs(4326, 32618, always_xy=True).transform
    anchor = Point(project(-73.921881438, 40.763582639))
    for key, nearest in (("QNRAILBIG", 269.90), ("QNLINES", 153.77)):
        distance = min(anchor.distance(transform(shape(r["the_geom"]), project, interleaved=False)) for r in rows(key))
        assert round(distance, 2) == nearest, (key, distance)


def check(raw=None):
    if not __debug__:
        raise RuntimeError("Assertions are required. Run without -O.")
    with QUESTS.open(encoding='utf8') as f:
        tasks = {row['id']: row for row in csv.DictReader(f)}
    assert len(tasks) == 64
    missing = [x for x in ('receipts.json', 'decisions.json') if not (HERE / x).is_file()]
    if missing:
        raise AssertionError(f"{len(tasks)} queue tasks require search evidence and rights decisions. Missing {missing}")
    receipts = json.loads((HERE/'receipts.json').read_text())
    decisions = json.loads((HERE/'decisions.json').read_text())
    assert len(decisions) == len(tasks) and set(tasks) == {d['id'] for d in decisions}
    assert len(receipts) == len({r['key'] for r in receipts})
    index = {r['key']: r for r in receipts}
    for r in receipts:
        assert r['export_allowed_public_tiles'] is False
        assert r['access'] in {'metadata', 'open_data', 'text', 'pd_inspection', 'policy_hold'}
        assert r['restriction'] and re.fullmatch('[A-Za-z0-9_-]+', r['key'])
        if r['access'] == 'policy_hold':
            assert r.get('http') is None and not r.get('sha256')
        else:
            url = urlsplit(r['url'])
            assert url.scheme == 'https' and not url.username
            assert not url.hostname.endswith(('collectionguides.nyc.gov', 'iiif.nypl.org', 'newspapers.com'))
            if r['access'] == 'pd_inspection':
                assert PD[r['key']] == r['sha256']
                expected = 'docsteach.org' if r['key'] == 'CARTERVIEW' else 'prd-tnm.s3.amazonaws.com'
                assert url.hostname == expected and r['authority']
            else:
                assert not re.search(r'\.(jpg|png|tiff?)$', url.path, re.I)
            if url.hostname == 'api-collections.nypl.org':
                assert r['access'] == 'metadata' and r['rights_note']
                assert url.path.startswith('/manifests/') and r['canvas_count'] > 0
        if r.get('http') == 200:
            assert re.fullmatch('[0-9a-f]{64}', r['sha256'])
            if raw is not None:
                source = raw / r['key']
                with source.open('rb') as f:
                    computed = hashlib.file_digest(f, 'sha256').hexdigest()
                assert computed == r.get('text_sha256', r['sha256']), r['key']
    assert {k for k,r in index.items() if r['access']=='pd_inspection'} == set(PD)
    assert index['CENTRAL']['road_year'] == 1943 and index['BROOKLYN']['road_year'] == 1942
    assert index['CENTRAL']['aerial_year'] == 1941 and index['BROOKLYN']['aerial_year'] == 1940
    assert index['hist-crossing']['references'] == ['1070-E7']
    assert len({r['url'] for r in receipts if 'catalog_label' in r}) == 45
    assert len({r['url'] for r in receipts if 'url' in r}) == 174
    assert index['hist-klein']['url'] == index['NY723606f-b']['url']
    assert index['hist-east1928']['url'] == index['NY723619f-b']['url']
    assert index['NA176392']['sha256'] == index['NA542493']['sha256'] == index['NA548330']['sha256']
    if raw is not None:
        verify_records(raw)
    used = set()
    for d in decisions:
        q = tasks[d['id']]
        assert d['area'] == q['area'] and d['rights'] == q['rights']
        assert d['export_allowed_public_tiles'] is False and d['accepted_for_geometry'] is False
        assert d['evidence'] and set(d['evidence']) <= set(index)
        used.update(d['evidence'])
        assert d['finding'] and d['limit'] and d['decision']
        assert d['outcome'] in {'observed','metadata','unresolved','rejected','blocked'}
        if d['outcome'] == 'observed':
            assert any(index[k].get('http') == 200 and index[k]['access'] in ('open_data','text','pd_inspection') for k in d['evidence'])
        if d['id'] in {'BX05','QN14'}:
            assert d['outcome']=='blocked' and all(index[k]['access']=='policy_hold' for k in d['evidence'])
        if q['status'] == 'negative_control':
            assert d['outcome']=='rejected'
    assert used == set(index), sorted(set(index)-used)
    assert Counter(d['outcome'] for d in decisions) == {
        'observed': 37, 'metadata': 9, 'unresolved': 14, 'rejected': 2, 'blocked': 2
    }
    assert Counter(r.get('http') for r in receipts) == {
        200: 160, 403: 8, 504: 5, 404: 2, 400: 1, None: 2
    }
    print(f"{len(decisions)} task decisions, {len(index)} traceable entries, no promotion or export.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', type=Path, help='Verify local inspection files or PDF text extracts offline')
    check(parser.parse_args().raw)
