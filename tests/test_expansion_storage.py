"""Opt-in expansion SQL runs only in a fresh local schema, always rolled back."""
from contextlib import contextmanager
import os
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg import errors, sql
import pytest

DDL = Path(__file__).resolve().parents[1] / "sql/004_expansion_review.sql"
DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)


@contextmanager
def sandbox():
    schema = "chrononyc_review_" + uuid4().hex
    # hostaddr pins this test to loopback even when an external DSN was exported.
    try:
        conn = psycopg.connect(DSN, hostaddr="127.0.0.1", connect_timeout=5, autocommit=True)
    except psycopg.OperationalError as exc:
        if exc.sqlstate is None:
            pytest.skip("Local PostGIS unavailable")
        raise
    with conn as db:
        with db.transaction(force_rollback=True):
            db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            db.execute(sql.SQL("SET LOCAL search_path TO {}, public, citydb").format(sql.Identifier(schema)))
            db.execute(DDL.read_text())
            yield db
        assert db.execute("SELECT to_regnamespace(%s)", (schema,)).fetchone() == (None,)


@pytest.fixture
def review():
    with sandbox() as db:
        db.execute("""
            INSERT INTO review_area (pilot_slug, area_version, bounds_4326) VALUES
              ('union_square',1,ST_MakeEnvelope(-73.994,40.732,-73.987,40.739,4326)),
              ('union_square',2,ST_MakeEnvelope(-73.994,40.732,-73.987,40.739,4326)),
              ('astoria_33_31',1,ST_MakeEnvelope(-73.925,40.761,-73.919,40.766,4326))
        """)
        db.execute("""
            INSERT INTO review_snapshot
              (pilot_slug,area_version,snapshot_id,source_id,source_url,retrieved_at,sha256,license_tier)
            VALUES ('union_square',1,'current','5zhs-2jue','https://data.cityofnewyork.us/d/5zhs-2jue',
                    now(),repeat('a',64),'open_gov_terms')
        """)
        db.execute("""
            INSERT INTO review_snapshot
              (pilot_slug,area_version,snapshot_id,source_id,source_url,retrieved_at,sha256,license_tier)
            VALUES ('union_square',1,'parks','6rrm-vxj9','https://data.cityofnewyork.us/d/6rrm-vxj9',
                    now(),repeat('c',64),'open_gov_terms')
        """)
        yield db


def insert(db, **attrs):
    record = dict(pilot_slug="union_square", area_version=1, snapshot_id="current",
                  asset_id="test", asset_kind="building", source_locator="doitt_id=101",
                  geom_4326="SRID=4326;POLYGON((-73.990 40.735,-73.989 40.735,-73.989 40.736,-73.990 40.735))")
    record.update(attrs)
    db.execute(sql.SQL("INSERT INTO review_asset ({}) VALUES ({})").format(
        sql.SQL(",").join(map(sql.Identifier, record)), sql.SQL(",").join([sql.Placeholder()] * len(record))
    ), tuple(record.values()))


def test_review_window_and_export_lock(review):
    for kind in ("building", "monument", "ruin", "plaza", "infrastructure"):
        for invalid in ({"allow_shader_windows": True}, {"fenestration_style": 1}, {"color_1_a": 0.00001},
                        {"export_allowed_public_tiles": True}):
            point = {"snapshot_id": "parks", "geom_4326": "SRID=4326;POINT(-73.990 40.735)"}
            geometry = point if kind == "monument" else {}
            with pytest.raises(errors.CheckViolation) as exc, review.transaction():
                insert(review, asset_kind=kind, **geometry, **invalid)
            # A shape/source rejection would mask a broken window or export constraint.
            assert exc.value.diag.constraint_name == "review_asset_" + next(iter(invalid)) + "_check"
    insert(review, snapshot_id="parks", asset_kind="monument", geom_4326="SRID=4326;POINT(-73.990 40.735)")
    assert review.execute("""
        SELECT bin, bbl, valid_range, allow_shader_windows, fenestration_style, color_1_a,
               export_allowed_public_tiles FROM review_asset
    """).fetchone() == (None, None, None, False, 0, 0, False)


def test_review_snapshot_firewall(review):
    for tier in ("unknown", "municipal_restricted", "copyrighted_reference_only"):
        with pytest.raises(errors.CheckViolation), review.transaction():
            review.execute("""
                INSERT INTO review_snapshot
                (pilot_slug,area_version,snapshot_id,source_id,source_url,retrieved_at,sha256,license_tier)
                VALUES ('union_square',1,'unsafe','5zhs-2jue','https://data.cityofnewyork.us/d/5zhs-2jue',
                        now(),repeat('a',64),%s)
            """, (tier,))
    for attr in ({"area_version": 2}, {"pilot_slug": "astoria_33_31", "geom_4326": "SRID=4326;POINT(-73.922 40.764)",
                                      "asset_kind": "tree"}):
        with pytest.raises(errors.ForeignKeyViolation), review.transaction():
            insert(review, **attr)


def test_review_rejects_bad_spatial_keys_and_time(review):
    for invalid in ({"bbl": "00001"}, {"bbl": "4000010001"}, {"bin": "100000"},
                    {"bin": "1000000"}, {"bbl": "1000000001"}, {"bbl": "1000010000"},
                    {"height_m": "NaN"}, {"geom_4326": "SRID=4326;POLYGON EMPTY"},
                    {"geom_4326": "SRID=4326;POLYGON((-73.922 40.762,-73.921 40.762,-73.921 40.763,-73.922 40.762))"},
                    {"source_locator": " "}, {"valid_range": "empty"}, {"valid_range": "[1900-01-01,)"},
                    {"valid_range": "[-infinity,1920-01-01)"}):
        with pytest.raises(errors.CheckViolation), review.transaction():
            insert(review, **invalid)
    insert(review, bin="1000001", bbl="1000010001", valid_range="[1900-01-01,1910-01-01)")
    review.execute("""
        INSERT INTO review_snapshot
        (pilot_slug,area_version,snapshot_id,source_id,source_url,retrieved_at,sha256,license_tier)
        VALUES ('union_square',1,'later','ipkp-snf6','https://data.cityofnewyork.us/d/ipkp-snf6',
                now(),repeat('b',64),'open_gov_terms')
    """)
    with pytest.raises(errors.ExclusionViolation), review.transaction():
        insert(review, snapshot_id="later", asset_kind="historic_footprint", valid_range="[1909-01-01,1930-01-01)")
    insert(review, snapshot_id="later", asset_kind="historic_footprint", valid_range="[1910-01-01,1930-01-01)")
    rows = review.execute("""
        SELECT snapshot_id, source_id FROM review_evidence
        WHERE pilot_slug='union_square' AND area_version=1 AND valid_range @> DATE '1910-01-01'
    """).fetchall()
    assert rows == [("later", "ipkp-snf6")]


def test_review_isolation_and_provenance(review):
    insert(review)
    for edit in (
        "UPDATE review_area SET area_version=2",
        "UPDATE review_snapshot SET source_id='ipkp-snf6'",
        "UPDATE review_asset SET asset_kind='monument'",
    ):
        with pytest.raises(errors.CheckViolation), review.transaction():
            review.execute(edit)
    for code, url in (
        ("doris_amber", "https://data.cityofnewyork.us/d/doris_amber"),
        ("ipkp-snf6", "https://data.cityofnewyork.us/d/5zhs-2jue"),
        ("5zhs-2jue", "https://unreviewed.example/d/5zhs-2jue"),
    ):
        with pytest.raises(errors.CheckViolation), review.transaction():
            review.execute("""
                INSERT INTO review_snapshot
                (pilot_slug,area_version,snapshot_id,source_id,source_url,retrieved_at,sha256,license_tier)
                VALUES ('union_square',1,'spoofed',%s,%s,now(),repeat('a',64),'open_gov_terms')
            """, (code, url))
    # A misplaced run against the ordinary search path must abort before its first CREATE.
    with pytest.raises(errors.RaiseException, match="chrononyc_review_"), review.transaction():
        review.execute("SET LOCAL search_path TO public, citydb")
        review.execute(DDL.read_text())


def test_review_rejects_wrong_feature_source_or_geometry(review):
    # The case must fail on the source match, even with a well-formed footprint.
    with pytest.raises(errors.CheckViolation), review.transaction():
        insert(review, snapshot_id="parks")
    with pytest.raises(errors.CheckViolation), review.transaction():
        insert(review, snapshot_id="parks", asset_kind="monument")
    with pytest.raises(errors.CheckViolation), review.transaction():
        insert(review, asset_kind="monument", geom_4326="SRID=4326;POINT(-73.990 40.735)")
