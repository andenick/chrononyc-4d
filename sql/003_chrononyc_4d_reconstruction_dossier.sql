-- 003_chrononyc_4d_reconstruction_dossier.sql
-- ChronoNYC 4D Reconstruction Policy v2.0: Systematic Per-Structure Dossiers,
-- Live LPC/DOB Enrichment, Non-Tax-Lot Plaza Monuments & Hard Monument Zero-Window Guard.
-- Leaves 001_chrononyc_4d_lineage_edtf.sql and 002_chrononyc_4d_hyperdetail_seasonal.sql untouched.

CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Comprehensive Per-Structure Reconstruction Dossier (100% of zoomed-in pilot structures)
CREATE TABLE IF NOT EXISTS chrononyc_reconstruction_dossier (
    building_uid TEXT PRIMARY KEY REFERENCES chrononyc_building_state(building_uid) ON DELETE CASCADE,
    pilot_slug TEXT NOT NULL CHECK (pilot_slug IN ('charlotte_st', 'eastern_pkwy')),
    structure_category TEXT NOT NULL CHECK (structure_category IN (
        'monument_arch',
        'monument_fountain',
        'monument_colonnade',
        'infrastructure_reservoir',
        'ruin_shell_fire_damaged',
        'civic_art_moderne_monumental',
        'civic_collegiate_gothic',
        'civic_neoclassical_temple',
        'modern_glass_curtain_wall',
        'art_deco_setback_tower',
        'postwar_brick_coop',
        'elevator_apartment',
        'corner_curved_apartment',
        'old_law_tenement',
        'new_law_tenement',
        'brownstone_rowhouse',
        'ranch_infill_suburban'
    )),
    allow_shader_windows BOOLEAN NOT NULL DEFAULT FALSE,
    fenestration_style SMALLINT NOT NULL DEFAULT 0 CHECK (fenestration_style BETWEEN 0 AND 7),
    story_count NUMERIC(4,1),
    floor_to_floor_m NUMERIC(4,2) NOT NULL DEFAULT 3.30 CHECK (floor_to_floor_m BETWEEN 2.40 AND 6.50),
    bay_spacing_m NUMERIC(4,2) NOT NULL DEFAULT 2.60 CHECK (bay_spacing_m BETWEEN 1.50 AND 8.00),
    has_ground_storefront BOOLEAN NOT NULL DEFAULT FALSE,
    has_stoop BOOLEAN NOT NULL DEFAULT FALSE,
    has_setbacks BOOLEAN NOT NULL DEFAULT FALSE,
    has_pitched_roof BOOLEAN NOT NULL DEFAULT FALSE,
    primary_material_id TEXT NOT NULL,
    base_material_id TEXT NOT NULL,
    accent_material_id TEXT NOT NULL,
    roof_material_id TEXT NOT NULL,
    architect_name TEXT,
    architectural_style TEXT,
    lpc_landmark_id TEXT,
    lpc_report_url TEXT,
    historic_district TEXT,
    mappluto_proxcode TEXT,
    mappluto_lottype TEXT,
    mappluto_yearalter1 INTEGER,
    dob_job_count INTEGER NOT NULL DEFAULT 0 CHECK (dob_job_count >= 0),
    verified_wgs84_lon DOUBLE PRECISION,
    verified_wgs84_lat DOUBLE PRECISION,
    evidence_sources_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    policy_version TEXT NOT NULL DEFAULT '2.0.0',
    policy_compliant BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- HARD POLICY INVARIANT: Monuments, reservoirs, and fire-damaged ruins may NEVER receive shader windows!
    CONSTRAINT chk_monument_zero_windows CHECK (
        NOT (
            structure_category IN (
                'monument_arch',
                'monument_fountain',
                'monument_colonnade',
                'infrastructure_reservoir',
                'ruin_shell_fire_damaged'
            )
            AND (allow_shader_windows = TRUE OR fenestration_style <> 0)
        )
    )
);

CREATE INDEX IF NOT EXISTS idx_dossier_pilot_category
    ON chrononyc_reconstruction_dossier (pilot_slug, structure_category);

-- 2. Live Harvested NYC LPC Landmarks & Historic Districts (gpmc-yuvp + buis-pvji)
CREATE TABLE IF NOT EXISTS chrononyc_lpc_landmark_record (
    record_id TEXT PRIMARY KEY,
    dataset_source TEXT NOT NULL CHECK (dataset_source IN ('gpmc-yuvp', 'buis-pvji')),
    bbl CHAR(10),
    bin CHAR(7),
    lpc_name TEXT,
    lpc_lp_number TEXT,
    historic_district TEXT,
    style_primary TEXT,
    material_primary TEXT,
    material_secondary TEXT,
    architect_builder TEXT,
    date_low SMALLINT,
    date_high SMALLINT,
    build_type TEXT,
    report_url TEXT,
    raw_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    harvested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Live Harvested NYC DOB Alteration / Facade Job Rollups (ic3t-wcy2)
CREATE TABLE IF NOT EXISTS chrononyc_dob_alteration_record (
    bbl_key TEXT PRIMARY KEY,
    borough TEXT,
    block TEXT,
    lot TEXT,
    job_count INTEGER NOT NULL DEFAULT 0 CHECK (job_count >= 0),
    latest_filing_year SMALLINT,
    job_types_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    sample_descriptions_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    harvested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Dedicated Spatial Registry for Non-Tax-Lot Plaza Monuments
CREATE TABLE IF NOT EXISTS chrononyc_monument_and_plaza_feature (
    feature_uid TEXT PRIMARY KEY REFERENCES chrononyc_building_state(building_uid) ON DELETE CASCADE,
    pilot_slug TEXT NOT NULL CHECK (pilot_slug IN ('charlotte_st', 'eastern_pkwy')),
    monument_name TEXT NOT NULL,
    doitt_bin CHAR(7),
    lpc_lp_number TEXT,
    structure_category TEXT NOT NULL CHECK (structure_category IN (
        'monument_arch', 'monument_fountain', 'monument_colonnade', 'infrastructure_reservoir'
    )),
    dedicated_year SMALLINT NOT NULL,
    height_m NUMERIC(5,2) NOT NULL,
    yaw_rad DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    center_wgs84_lon DOUBLE PRECISION NOT NULL,
    center_wgs84_lat DOUBLE PRECISION NOT NULL,
    geom_4326 GEOMETRY(Polygon, 4326) NOT NULL,
    source_citation TEXT NOT NULL
);

-- 5. Automated Policy v2.0 Compliance Audit View
CREATE OR REPLACE VIEW v_chrononyc_policy_compliance_audit AS
SELECT
    pilot_slug,
    COUNT(*) AS total_dossiers,
    COUNT(*) FILTER (WHERE policy_compliant) AS compliant_count,
    COUNT(*) FILTER (WHERE structure_category IN (
        'monument_arch', 'monument_fountain', 'monument_colonnade',
        'infrastructure_reservoir', 'ruin_shell_fire_damaged'
    )) AS zero_window_protected_count,
    COUNT(*) FILTER (WHERE structure_category IN (
        'monument_arch', 'monument_fountain', 'monument_colonnade',
        'infrastructure_reservoir', 'ruin_shell_fire_damaged'
    ) AND (allow_shader_windows = TRUE OR fenestration_style <> 0)) AS window_bleed_violations,
    COUNT(*) FILTER (WHERE lpc_landmark_id IS NOT NULL OR historic_district IS NOT NULL) AS lpc_linked_count,
    COUNT(*) FILTER (WHERE dob_job_count > 0) AS dob_enriched_count
FROM chrononyc_reconstruction_dossier
GROUP BY pilot_slug;
