-- Opt-in local review only. Install once into a fresh, isolated schema in a transaction.
-- Requires PostGIS and btree_gist. No writes or foreign keys to 001–003.
DO $$
BEGIN
    IF current_schema IS NULL OR current_schema !~ '^chrononyc_review_[a-z0-9_]+$' THEN
        RAISE EXCEPTION 'Select a new chrononyc_review_<suffix> schema before running 004';
    END IF;
END $$;

CREATE TABLE review_area (
    pilot_slug text NOT NULL CHECK (pilot_slug IN ('union_square', 'astoria_33_31')),
    area_version integer NOT NULL CHECK (area_version > 0),
    bounds_4326 geometry(Polygon,4326) NOT NULL,
    PRIMARY KEY (pilot_slug, area_version),
    CHECK (ST_IsValid(bounds_4326) AND NOT ST_IsEmpty(bounds_4326)
           AND ST_CoveredBy(bounds_4326, ST_MakeEnvelope(-74.3,40.45,-73.65,40.95,4326)))
);

-- Deliberately narrow. Add a source only after reviewing the agency and allowed use.
CREATE TABLE review_snapshot (
    pilot_slug text NOT NULL,
    area_version integer NOT NULL,
    snapshot_id text NOT NULL CHECK (btrim(snapshot_id) <> ''),
    source_id text NOT NULL CHECK (source_id IN (
        '5zhs-2jue', 'ipkp-snf6', 'enfh-gkve', 'inkn-q76z',
        'dwer-xbgx', '6rrm-vxj9', 'uiay-nctu', 'k5k6-6jex'
    )),
    source_url text NOT NULL CHECK (source_url ~ (
        '^https://data[.]cityofnewyork[.]us/(resource|d|api/views)/' ||
        source_id || '([.](geo)?json)?($|[?])'
    )),
    retrieved_at timestamptz NOT NULL CHECK (isfinite(retrieved_at)),
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    license_tier text NOT NULL CHECK (license_tier IN ('public_domain_cc0', 'open_gov_terms')),
    PRIMARY KEY (pilot_slug, area_version, snapshot_id),
    FOREIGN KEY (pilot_slug, area_version) REFERENCES review_area
);

CREATE TABLE review_asset (
    pilot_slug text NOT NULL,
    area_version integer NOT NULL,
    snapshot_id text NOT NULL,
    asset_id text NOT NULL CHECK (btrim(asset_id) <> ''),
    asset_kind text NOT NULL CHECK (asset_kind IN (
        'building', 'historic_footprint', 'monument', 'plaza', 'park', 'street',
        'transit', 'tree', 'street_furniture', 'ruin', 'infrastructure'
    )),
    source_locator text NOT NULL CHECK (btrim(source_locator) <> ''),
    geom_4326 geometry(Geometry,4326) NOT NULL,
    bin text,
    bbl text,
    height_m double precision CHECK (height_m > 0 AND height_m < 'Infinity'::float8),
    valid_range daterange, -- NULL = observed only, no approved temporal inference
    allow_shader_windows boolean NOT NULL DEFAULT false CHECK (NOT allow_shader_windows),
    fenestration_style smallint NOT NULL DEFAULT 0 CHECK (fenestration_style = 0),
    color_1_a double precision NOT NULL DEFAULT 0 CHECK (color_1_a = 0),
    export_allowed_public_tiles boolean NOT NULL DEFAULT false CHECK (NOT export_allowed_public_tiles),
    PRIMARY KEY (pilot_slug, area_version, asset_id, snapshot_id),
    FOREIGN KEY (pilot_slug, area_version, snapshot_id) REFERENCES review_snapshot,
    CHECK (bin ~ '^[14][0-9]{6}$' AND right(bin,6) <> '000000'
           AND left(bin,1) = CASE pilot_slug WHEN 'union_square' THEN '1' ELSE '4' END),
    CHECK (bbl ~ '^[14][0-9]{9}$' AND substring(bbl,2,5) <> '00000' AND right(bbl,4) <> '0000'
           AND left(bbl,1) = CASE pilot_slug WHEN 'union_square' THEN '1' ELSE '4' END),
    CHECK (ST_IsValid(geom_4326) AND NOT ST_IsEmpty(geom_4326)
           AND GeometryType(geom_4326) = CASE
               WHEN asset_kind IN ('tree','monument','street_furniture') THEN 'POINT'
               WHEN asset_kind = 'street' THEN 'LINESTRING'
               ELSE 'POLYGON' END),
    CHECK (valid_range IS NULL OR (NOT isempty(valid_range)
           AND NOT lower_inf(valid_range) AND NOT upper_inf(valid_range)
           AND isfinite(lower(valid_range)) AND isfinite(upper(valid_range)))),
    EXCLUDE USING gist (pilot_slug WITH =, area_version WITH =, asset_id WITH =, valid_range WITH &&)
        WHERE (valid_range IS NOT NULL)
);

CREATE INDEX review_asset_geom ON review_asset USING gist (geom_4326);
CREATE INDEX review_asset_bbl ON review_asset (pilot_slug, area_version, bbl) WHERE bbl IS NOT NULL;
CREATE INDEX review_asset_bin ON review_asset (pilot_slug, area_version, bin) WHERE bin IS NOT NULL;
CREATE INDEX review_asset_snapshot ON review_asset (pilot_slug, area_version, snapshot_id);

-- Real footprints can straddle the boundary. Allow intersection, retain source vertices.
CREATE FUNCTION review_check_observation() RETURNS trigger LANGUAGE plpgsql SET search_path FROM CURRENT AS $$
BEGIN
    IF NOT ST_Intersects(NEW.geom_4326, (
        SELECT bounds_4326 FROM review_area
        WHERE pilot_slug = NEW.pilot_slug AND area_version = NEW.area_version
    )) THEN
        RAISE EXCEPTION 'Feature outside study area' USING ERRCODE = 'check_violation';
    END IF;
    -- Typed observations only. New classes without a reviewed feed remain unavailable.
    IF EXISTS (
        SELECT 1 FROM review_snapshot s
        WHERE (s.pilot_slug, s.area_version, s.snapshot_id) =
              (NEW.pilot_slug, NEW.area_version, NEW.snapshot_id)
          AND NEW.asset_kind IS DISTINCT FROM CASE s.source_id
              WHEN '5zhs-2jue' THEN 'building'
              WHEN 'ipkp-snf6' THEN 'historic_footprint'
              WHEN 'enfh-gkve' THEN 'park'
              WHEN 'inkn-q76z' THEN 'street'
              WHEN 'uiay-nctu' THEN 'street'
              WHEN 'dwer-xbgx' THEN 'infrastructure'
              WHEN '6rrm-vxj9' THEN 'monument'
              WHEN 'k5k6-6jex' THEN 'plaza' END
    ) THEN
        RAISE EXCEPTION 'Source does not support this asset kind' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER review_asset_observation AFTER INSERT ON review_asset
    FOR EACH ROW EXECUTE FUNCTION review_check_observation();

-- Pin provenance and geometry. Correct metadata by loading a fresh version.
CREATE FUNCTION review_freeze() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Create a new version instead of rewriting a review record'
        USING ERRCODE = 'check_violation';
END $$;
CREATE TRIGGER review_freeze_area BEFORE UPDATE ON review_area
    FOR EACH ROW EXECUTE FUNCTION review_freeze();
CREATE TRIGGER review_freeze_snapshot BEFORE UPDATE ON review_snapshot
    FOR EACH ROW EXECUTE FUNCTION review_freeze();
CREATE TRIGGER review_freeze_asset BEFORE UPDATE ON review_asset
    FOR EACH ROW EXECUTE FUNCTION review_freeze();

CREATE VIEW review_evidence AS
SELECT a.*, s.source_id, s.source_url, s.retrieved_at, s.sha256, s.license_tier
FROM review_asset a
JOIN review_snapshot s USING (pilot_slug, area_version, snapshot_id);
