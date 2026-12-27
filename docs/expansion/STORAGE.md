# Local evidence store for Union Square and Astoria

**Draft only.** [SQL 004](../../sql/004_expansion_review.sql) defines an independent PostGIS review store. The standalone atlas reads its bundled data. It has no runtime database dependency. Public tile export is always false in this store. No production migration, server endpoint, outreach, or public write is part of this step.

## Why this is separate

The checks on hyperdetail states and the rebuild queue in SQL 002 and on dossiers and plaza features in SQL 003 each admit only the original Bronx and Brooklyn pilots. The baseline catalog inspection found all four. Keep SQL 001–003 intact. A decision about production schemas comes **after** inspection of the real sources and a rehearsal of a separate migration.

## Local rehearsal

Use the existing development database on loopback with PostGIS, btree_gist and schema creation rights. Use the project Python environment from the repository root.

```sh
PYTHONPATH=src python -m pytest -q -s -rs tests/test_expansion_storage.py tests/test_expansion_load.py
```

The [test fixture](../../tests/test_expansion_storage.py) takes connection settings from `CHRONONYC_PG_DSN`, pins the address to IPv4 loopback, creates a uniquely named schema inside a transaction, applies 004, and forces rollback. It checks that the schema disappeared. The [load rehearsal](../../tests/test_expansion_load.py) reads both committed JSON surveys, constructs observations and counts the rows recovered through the joined view. A missing input fails the replay. An unavailable local database results in a skip. Require **zero skips** for sign-off. Run the tests with an account scoped to the disposable development database. No test needs permission to update existing pilot records.

For a manual rehearsal in a local psql session, use a fresh name and this sequence. PostgreSQL aborts the transaction on any DDL error. Close the session to roll back after failure.

```sql
\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA chrononyc_review_rehearsal;
SET LOCAL search_path TO chrononyc_review_rehearsal, public, citydb;
\i sql/004_expansion_review.sql
-- Load reviewed data here, or inspect the empty shape.
SELECT pilot_slug, area_version, asset_kind, count(*)
FROM review_evidence GROUP BY 1,2,3 ORDER BY 1,2,3;
ROLLBACK;
```

The migration checks the schema prefix and fails on a second install into the same schema. Give write access to trusted ingestion roles alone. It pins the spatial trigger's search path at creation, so deny untrusted schema creation in every lookup schema. Keep the original schema name during restore or reinstall the migration there from source.

The version 1 replay pins 455 Union Square and 840 Astoria rows. It excludes 12 MTA entrance references. Count geometry parts separately from provider records. One Parks property yielded two polygons, and 74 Manhattan centerline records yielded 78 line parts. A future version needs a reviewed, documented change to these counts.

## Keys and persistence

| Object | Identity | Interpretation |
|---|---|---|
| `review_area` | `pilot_slug, area_version` | Exactly `union_square` or `astoria_33_31`. The polygon encloses a study extent. Increment the version if the frame, extract set, precision or interpretation changes. |
| `review_snapshot` | area key + `snapshot_id` | One retrieval, with source ID, HTTPS query, UTC retrieval instant, SHA-256 of provider response bytes and rights tier. For these fixtures one query per layer permits using the source ID as snapshot ID. Use a fresh version or distinct snapshot ID on subsequent retrieval. |
| `review_asset` | area key + `asset_id, snapshot_id` | One point, line or polygon observation, optional seven-digit BIN, ten-digit BBL, height in metres, and a locator within the cited extract. Keep polygon holes and separate part identifiers. |
| `review_evidence` | same as asset | Read model joined on all three snapshot key columns. Do not combine on the source dataset ID alone. |

Reconstruct WGS84 coordinates by projecting the stored center in longitude, latitude order into EPSG:32618. Add the local east and north offsets in metres **before** transforming the resulting vertices to EPSG:4326. These are review copies at atlas precision. Retrieve the original polygon and preserve its coordinate reference system for any production model. A footprint crossing a box edge can intersect both studies. Never infer legal ownership or clip the building to the rectangle. For existing geometry in EPSG:2263 use an explicit horizontal transformation. Roof height above grade is separate from datum elevation. Absolute 3D placement still requires vertical control and GEOID18.

**Identity traps.** Store identifiers as text. Exclude borough-only BIN placeholders and all-zero block or lot components. The historical survey returned BIN 1000000 once, BIN 4000000 twice, repeats of 1009385 and 4008474, and 40 missing BBLs across 69 rows. Preserve unmatched records and distinguish parts. To relate dates, require evidence of parcel splits, merges, demolition and replacement before assigning a stable cross-epoch entity. A BBL can carry multiple buildings. Do not infer continuity from an address, a repeated BIN or proximity alone.

**Time.** Retrieval timestamps measure the observation process. They cannot date the structure. All survey rows enter with NULL `valid_range`. Even supplied construction and demolition years remain provider attributes in the survey until reviewed. Dated interpretations require finite, nonempty intervals in PostgreSQL's canonical half-open form. Ranges for the same asset in a study version may touch but must never overlap. Keep conflicting raw observations undated. A later claims pipeline must preserve individual sources, EDTF precision, rejected alternatives and separate shape and color confidence.

**Rights.** The active ingest path uses seven reviewed municipal feeds for local geometry. The SQL contract also allows DOT pedestrian plaza polygons from k5k6-6jex. Each insert must match the expected source, asset kind and geometry. Reserved kinds without an approved feed cannot be loaded. The schema checks source ID and host against that list. NYC datasets use `open_gov_terms` in the replay. MTA entrances remain outside this store. The replay also checks the source catalog for a measured Green record before insertion. The SQL receipt validates a checksum's form. The acquisition pipeline must hash the original response and retain its bytes in private permitted storage for independent verification. A matching URL alone cannot prove rights. There are no image, narrative, owner or contact fields. Keep Amber and Red material, private correspondence, unlicensed ML outputs, tax-photo extraction and post-cutoff plate imagery out. Window generation is disabled across the entire study, including buildings, plazas, ruins and monuments. An eventual GLB still needs per-vertex inspection for `COLOR_1.a = 0.0` on protected structures.

## Read contract and promotion decision

For local analysis, query the view with bound parameters. This example returns only *reviewed dated* assets and therefore returns no rows for the current surveys. Use `valid_range IS NULL` in a separate, clearly labeled observation mode.

```sql
SELECT asset_id, snapshot_id, asset_kind, source_locator, source_id,
       ST_AsGeoJSON(geom_4326) AS geometry, bin, bbl, height_m
FROM review_evidence
WHERE pilot_slug = $1 AND area_version = $2
  AND valid_range @> $3::date
  AND ST_Intersects(geom_4326, ST_MakeEnvelope($4,$5,$6,$7,4326))
ORDER BY asset_id, snapshot_id LIMIT 501;
```

If evidence volume later requires a backend, provide an authenticated read-only endpoint at `GET /review/v1/areas/{slug}/versions/{version}/features`. Accept one approved box within the study and exactly one of `mode=observed` or `date=YYYY-MM-DD`. Reject unsupported layers, invalid bounds and mixed modes with 400. Require authentication and permission for the area, then return 404 for an absent version. Return up to 500 features plus a continuation cursor from the final returned asset and snapshot keys, scoped to the same query. Resume via tuple comparison. Omit raw provider queries, internal storage paths and reviewer data. Use private no-store responses, a least-privilege view reader and a statement timeout. Before adding a service, compare this query with the static atlas on a fixed extract and require identical feature keys and geometry counts. Prefer the static path while it fits the offline budget.

## Recovery and release controls

- For these rehearsals the only rollback operation is the transaction rollback. Confirm absence of the temporary schema and rerun the legacy policy validator.
- For a future retained review store, save a versioned manifest with source hashes, code revision, schema version, area extents, row counts and rejected rows. Snapshot permitted raw data and maintain separate encrypted backups of reviewed metadata. Keep backups outside Drive and public asset trees. Retain the preceding verified version until the new one passes a clean restore.
- Rebuild in an isolated database with the same PostGIS and btree_gist versions, load the pinned snapshots, compare per-area keys and source hashes, and repeat time, geometry, export, lock and rollback checks. Restore the previous release pointer on any mismatch. UPDATE guards alone do not stop the database owner from deleting rows. Restrict DELETE, TRUNCATE and DDL separately.
- Publication would require a distinct approved release manifest, a rights audit, a policy and budget check, and human and community approval. This review schema has no public promotion switch.
