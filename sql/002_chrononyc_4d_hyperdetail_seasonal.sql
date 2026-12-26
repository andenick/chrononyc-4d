-- 002_chrononyc_4d_hyperdetail_seasonal.sql
-- ChronoNYC 4D Wave 6-10 Hyper-Detail, Archival Claims, PBR Color Provenance & 4D Seasonal Schema
-- Preserves 001_chrononyc_4d_lineage_edtf.sql backward compatibility while resolving 001's single-row
-- building_uid PRIMARY KEY limitation via GiST temporal non-overlap exclusion constraints.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- 1. Multi-state temporal architectural detail table (1 immutable building_uid -> N non-overlapping states)
CREATE TABLE IF NOT EXISTS chrononyc_building_hyperdetail_state (
    state_pk BIGSERIAL PRIMARY KEY,
    building_uid TEXT NOT NULL REFERENCES chrononyc_building_state(building_uid) ON DELETE CASCADE,
    state_id TEXT NOT NULL,
    pilot_slug TEXT NOT NULL CHECK (pilot_slug IN ('charlotte_st', 'eastern_pkwy')),
    bbl CHAR(10) CHECK (bbl ~ '^[1-5][0-9]{9}$'),
    bin CHAR(7) CHECK (bin ~ '^[1-5][0-9]{6}$'),
    typology TEXT NOT NULL CHECK (typology IN (
        'old_law_tenement', 'new_law_tenement', 'brownstone_rowhouse', 'elevator_apartment',
        'civic_landmark', 'ranch_infill', 'infrastructure', 'ruin_shell'
    )),
    lod_target TEXT NOT NULL DEFAULT 'lod2_5_grammar' CHECK (lod_target IN (
        'lod2_procedural', 'lod2_5_grammar', 'lod3_hero'
    )),
    edtf_start TEXT NOT NULL,
    edtf_end TEXT NOT NULL,
    valid_range DATERANGE NOT NULL,
    condition_state TEXT NOT NULL CHECK (condition_state IN (
        'intact', 'damaged', 'burning', 'ruin', 'demolished', 'vacant_lot', 'rebuilt'
    )),
    fenestration_json JSONB NOT NULL,
    facade_elements_json JSONB NOT NULL,
    materials_json JSONB NOT NULL,
    weathering_json JSONB NOT NULL,
    per_surface_epistemic_tiers JSONB NOT NULL,
    primary_color_epistemic_tier SMALLINT NOT NULL CHECK (primary_color_epistemic_tier BETWEEN 1 AND 4),
    content_sha256 CHAR(64) NOT NULL CHECK (content_sha256 ~ '^[0-9a-f]{64}$'),
    leaf_glb_relpath TEXT,
    last_compiled_at TIMESTAMPTZ,
    license_tier TEXT NOT NULL CHECK (license_tier IN (
        'public_domain_cc0', 'open_gov_terms', 'municipal_restricted', 'copyrighted_reference_only', 'unknown'
    )),
    export_allowed_public_tiles BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (building_uid, state_id),
    CONSTRAINT chk_hyper_bounded_valid_range CHECK (
        NOT lower_inf(valid_range) AND NOT upper_inf(valid_range)
    ),
    CONSTRAINT chk_hyper_public_export_firewall CHECK (
        NOT export_allowed_public_tiles OR license_tier IN ('public_domain_cc0', 'open_gov_terms')
    ),
    -- Prevent overlapping temporal states on the same immutable building_uid!
    CONSTRAINT excl_hyper_building_non_overlapping_dates
        EXCLUDE USING GIST (building_uid WITH =, valid_range WITH &&)
);

CREATE INDEX IF NOT EXISTS idx_hyperdetail_pilot_range
    ON chrononyc_building_hyperdetail_state USING GIST (pilot_slug, valid_range);

-- 2. Historical Street & Ward Address Crosswalk (RT-10 pre-1898 / pre-1920 renumbering -> building_uid)
CREATE TABLE IF NOT EXISTS chrononyc_historic_address_crosswalk (
    crosswalk_id BIGSERIAL PRIMARY KEY,
    historic_jurisdiction TEXT NOT NULL, -- e.g. 'Westchester_Morrisania', 'City_of_Brooklyn_Ward_9', 'Bronx_Post_1898'
    historic_street_name TEXT NOT NULL,
    historic_house_num_start INTEGER NOT NULL,
    historic_house_num_end INTEGER NOT NULL,
    parity TEXT NOT NULL CHECK (parity IN ('odd', 'even', 'both')),
    valid_range DATERANGE NOT NULL,
    modern_block TEXT NOT NULL,
    target_building_uid TEXT REFERENCES chrononyc_building_state(building_uid),
    match_confidence NUMERIC(4,3) NOT NULL CHECK (match_confidence BETWEEN 0.0 AND 1.0),
    atlas_evidence_ref TEXT NOT NULL,
    CONSTRAINT chk_xwalk_bounded_valid_range CHECK (
        NOT lower_inf(valid_range) AND NOT upper_inf(valid_range)
    )
);

-- 3. Archival Sources & Claims Ledger (with anti-defamation guardrail banning unattributed 'arson')
CREATE TABLE IF NOT EXISTS chrononyc_archival_source (
    source_id TEXT PRIMARY KEY CHECK (source_id ~ '^src_[a-z0-9_-]+$'),
    source_type TEXT NOT NULL CHECK (source_type IN (
        'municipal_api', 'lpc_report', 'real_estate_record', 'old_book',
        'city_directory', 'newspaper', 'census_policy', 'sanborn_atlas', 'visual_archive'
    )),
    title TEXT NOT NULL,
    publication_year SMALLINT NOT NULL CHECK (publication_year BETWEEN 1600 AND 2030),
    url TEXT NOT NULL,
    license_tier TEXT NOT NULL CHECK (license_tier IN (
        'public_domain_cc0', 'open_gov_terms', 'municipal_restricted', 'copyrighted_reference_only', 'unknown'
    )),
    feist_facts_only BOOLEAN NOT NULL DEFAULT TRUE,
    verification_status TEXT NOT NULL CHECK (verification_status IN (
        'verified_live', 'needs_verification', 'blocked'
    ))
);

CREATE TABLE IF NOT EXISTS chrononyc_archival_claim (
    claim_id TEXT PRIMARY KEY CHECK (claim_id ~ '^clm_[a-z0-9_-]+$'),
    source_id TEXT NOT NULL REFERENCES chrononyc_archival_source(source_id),
    target_building_uid TEXT REFERENCES chrononyc_building_state(building_uid),
    target_bbl CHAR(10) CHECK (target_bbl ~ '^[1-5][0-9]{9}$'),
    target_block TEXT,
    citation_locator TEXT NOT NULL,
    edtf_date TEXT NOT NULL,
    claim_domain TEXT NOT NULL CHECK (claim_domain IN (
        'geometry_stories', 'material_color', 'facade_detail', 'storefront_signage',
        'landscape_streetscape', 'fire_policy_event', 'ownership_lineage', 'weather_season'
    )),
    extracted_facts JSONB NOT NULL,
    epistemic_tier SMALLINT NOT NULL CHECK (epistemic_tier BETWEEN 1 AND 4),
    defamation_checked BOOLEAN NOT NULL DEFAULT FALSE,
    official_causal_finding_doc_ref TEXT,
    license_tier TEXT NOT NULL CHECK (license_tier IN (
        'public_domain_cc0', 'open_gov_terms', 'municipal_restricted', 'copyrighted_reference_only', 'unknown'
    )),
    export_allowed_public_tiles BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT chk_claim_public_export_firewall CHECK (
        NOT export_allowed_public_tiles OR (
            license_tier IN ('public_domain_cc0', 'open_gov_terms') AND defamation_checked = TRUE
        )
    ),
    -- Hard ADR-009 / RT-12 guardrail: block 'arson' in extracted_facts unless backed by an official finding ref!
    CONSTRAINT chk_no_unattributed_arson CHECK (
        extracted_facts::text !~* '\marson\M' OR official_causal_finding_doc_ref IS NOT NULL
    )
);

-- 4. NOAA GHCN-Daily USW00094728 Weather Spine (with synthesized pre-1912 snow depth flag)
CREATE TABLE IF NOT EXISTS chrononyc_weather_daily (
    obs_date DATE PRIMARY KEY,
    station_id TEXT NOT NULL DEFAULT 'USW00094728' CHECK (station_id = 'USW00094728'),
    tmax_c NUMERIC(4,1),
    tmin_c NUMERIC(4,1),
    prcp_mm NUMERIC(6,1) CHECK (prcp_mm >= 0),
    snow_mm NUMERIC(6,1) CHECK (snow_mm >= 0),
    snwd_observed_mm NUMERIC(6,1) CHECK (snwd_observed_mm >= 0),
    snwd_effective_mm NUMERIC(6,1) NOT NULL DEFAULT 0 CHECK (snwd_effective_mm >= 0),
    snwd_is_synthesized BOOLEAN NOT NULL DEFAULT FALSE,
    gdd_base10c_cum_ytd NUMERIC(7,1) NOT NULL DEFAULT 0 CHECK (gdd_base10c_cum_ytd >= 0)
);

-- 5. Incremental Leaf-Tile Dirty Queue & Pilot Detail Readiness Score View (WS14 / ADR-017)
CREATE TABLE IF NOT EXISTS chrononyc_tile_rebuild_queue (
    building_uid TEXT PRIMARY KEY REFERENCES chrononyc_building_state(building_uid) ON DELETE CASCADE,
    pilot_slug TEXT NOT NULL CHECK (pilot_slug IN ('charlotte_st', 'eastern_pkwy')),
    previous_sha256 CHAR(64),
    pending_sha256 CHAR(64) NOT NULL,
    bbox_changed BOOLEAN NOT NULL DEFAULT FALSE,
    queued_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMPTZ
);

CREATE OR REPLACE VIEW v_chrononyc_detail_readiness_score AS
SELECT
    pilot_slug,
    COUNT(DISTINCT building_uid) AS total_buildings,
    ROUND(100.0 * COUNT(DISTINCT building_uid) FILTER (
        WHERE (per_surface_epistemic_tiers->>'street_facade')::int <= 2
    ) / NULLIF(COUNT(DISTINCT building_uid), 0), 1) AS pct_verified_facade_t1_t2,
    ROUND(100.0 * COUNT(DISTINCT building_uid) FILTER (
        WHERE primary_color_epistemic_tier <= 2
    ) / NULLIF(COUNT(DISTINCT building_uid), 0), 1) AS pct_documented_color_c1_c2,
    ROUND(100.0 * COUNT(DISTINCT building_uid) FILTER (
        WHERE lod_target IN ('lod2_5_grammar', 'lod3_hero')
    ) / NULLIF(COUNT(DISTINCT building_uid), 0), 1) AS pct_expressive_lod25_or_lod3
FROM chrononyc_building_hyperdetail_state
GROUP BY pilot_slug;
