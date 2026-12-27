"""Replay atlas facts in a disposable local PostGIS schema. No network sources."""
import json
from pathlib import Path

from pyproj import Transformer

from test_expansion_storage import sandbox

DATA = Path(__file__).resolve().parents[1] / "research/expansion"
KINDS = {
    "building": ("5zhs-2jue", "building", "Polygon"),
    "historic": ("ipkp-snf6", "historic_footprint", "Polygon"),
    "park": ("enfh-gkve", "park", "Polygon"),
    "rail": ("dwer-xbgx", "infrastructure", "Polygon"),
    "street": ("inkn-q76z", "street", "LineString"),
    "openstreet": ("uiay-nctu", "street", "LineString"),
    "monument": ("6rrm-vxj9", "monument", "Point"),
}
UTM = Transformer.from_crs(4326, 32618, always_xy=True)


def load_area(db, area, trusted):
    slug, version = area["slug"], area["version"]
    atlas = json.loads((DATA / f"{slug}.json").read_text())
    assert atlas["slug"] == slug and atlas["version"] == version
    assert area["public"] is False and atlas["public"] is False
    assert atlas["center"] == area["center"] and atlas["bounds"] == area["bounds"]
    east, north = UTM.transform(*area["center"], errcheck=True)
    db.execute("""
        INSERT INTO review_area VALUES (%s,%s,ST_MakeEnvelope(%s,%s,%s,%s,4326))
    """, (slug, version, *area["bounds"]))
    sources = set()
    rows = []
    for f in atlas["features"]:
        if f["kind"] == "entrance":  # MTA references await rights review.
            assert f["source"] == "i9wp-a4ja"
            continue
        code, kind, geo_type = KINDS[f["kind"]]
        assert code == f["source"] and code in trusted
        assert not f.get("allow_shader_windows") and not f.get("export_allowed_public_tiles")
        if code not in sources:
            snap = atlas["snapshots"][code]
            db.execute("""
                INSERT INTO review_snapshot
                (pilot_slug,area_version,snapshot_id,source_id,source_url,retrieved_at,sha256,license_tier)
                VALUES (%s,%s,%s,%s,%s,%s,%s,'open_gov_terms')
            """, (slug, version, code, code, snap["url"], snap["retrieved_at"], snap["sha256"]))
            sources.add(code)
        geom = json.dumps({"type": geo_type, "coordinates": f["geom"]}, allow_nan=False)
        rows.append((slug, version, code, f["id"], kind, f["id"], geom, east, north,
                     f.get("bin"), f.get("bbl"), f.get("height")))
    with db.cursor() as cur:
        cur.executemany("""
            INSERT INTO review_asset
              (pilot_slug,area_version,snapshot_id,asset_id,asset_kind,source_locator,geom_4326,bin,bbl,height_m)
            VALUES (%s,%s,%s,%s,%s,%s,
              ST_Transform(ST_Translate(ST_SetSRID(ST_GeomFromGeoJSON(%s),32618),%s,%s),4326),%s,%s,%s)
        """, rows)
    assert rows
    return len(rows)


def test_review_loads_both_local_surveys():
    areas = json.loads((DATA / "areas.json").read_text())
    catalog = json.loads((DATA / "sources.json").read_text())
    trusted = {s["id"] for s in catalog if s["tier"] == "green" and s["status"] == "measured"}
    assert {a["slug"] for a in areas} == {"union_square", "astoria_33_31"}
    for area in areas:
        assert (DATA / (area["slug"] + ".json")).is_file()
    with sandbox() as db:
        expected = {a["slug"]: load_area(db, a, trusted) for a in areas}
        actual = db.execute("""
            SELECT pilot_slug, count(*) FROM review_evidence
            WHERE NOT export_allowed_public_tiles AND NOT allow_shader_windows
              AND color_1_a=0 AND valid_range IS NULL AND ST_SRID(geom_4326)=4326
            GROUP BY pilot_slug
        """).fetchall()
        assert dict(actual) == expected == {"union_square": 455, "astoria_33_31": 840}
        print("Rollback-only evidence counts", dict(actual))
