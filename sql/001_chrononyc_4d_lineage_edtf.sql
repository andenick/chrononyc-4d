-- 001_chrononyc_4d_lineage_edtf.sql
-- Companion Spatio-Temporal Lineage, EDTF & License Firewall Schema for 3DCityDB v5.2.0
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE IF NOT EXISTS chrononyc_building_state (
    building_uid TEXT PRIMARY KEY CHECK (building_uid ~ '^bldg_[a-z0-9_-]+$'),
    edtf_start TEXT NOT NULL,
    edtf_end TEXT NOT NULL,
    valid_range DATERANGE NOT NULL,
    condition_state TEXT NOT NULL CHECK (condition_state IN (
        'intact', 'damaged', 'burning', 'ruin', 'demolished', 'vacant_lot', 'rebuilt'
    )),
    stories NUMERIC(4,1),
    height_m NUMERIC(6,2),
    epistemic_tier SMALLINT NOT NULL CHECK (epistemic_tier BETWEEN 1 AND 4),
    surface_epistemic_tiers JSONB NOT NULL DEFAULT '{}'::jsonb,
    license_tier TEXT NOT NULL CHECK (license_tier IN (
        'public_domain_cc0', 'open_gov_terms', 'municipal_restricted', 'copyrighted_reference_only', 'unknown'
    )),
    export_allowed_public_tiles BOOLEAN NOT NULL DEFAULT FALSE,
    footprint_2263 GEOMETRY(MultiPolygon, 2263) NOT NULL,
    paradata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    -- Prevent PostgreSQL NULL-bound +/-infinity range trap!
    CONSTRAINT chk_bounded_valid_range CHECK (NOT lower_inf(valid_range) AND NOT upper_inf(valid_range)),
    -- Enforce WS09 Green-only public R2 tile firewall!
    CONSTRAINT chk_public_export_firewall CHECK (
        NOT export_allowed_public_tiles OR license_tier IN ('public_domain_cc0', 'open_gov_terms')
    )
);

CREATE INDEX IF NOT EXISTS idx_bldg_state_gist
    ON chrononyc_building_state USING GIST (footprint_2263, valid_range);

CREATE TABLE IF NOT EXISTS chrononyc_parcel_lineage_edge (
    edge_id BIGSERIAL PRIMARY KEY,
    from_uid TEXT NOT NULL REFERENCES chrononyc_building_state(building_uid),
    to_uid TEXT NOT NULL REFERENCES chrononyc_building_state(building_uid),
    relation TEXT NOT NULL CHECK (relation IN (
        'split_from', 'merged_into', 'replaced_by', 'demolished_to_lot', 'same_structure'
    )),
    effective_date DATE NOT NULL,
    evidence_ref TEXT NOT NULL
);
