# WS08 — 4D Spatio-Temporal Data Model, BBL Lineage Graph & Provenance
## 1. Persistent `building_uid` Lineage Graph vs. Mutating NYC BBLs (`H7 VALIDATED`)
Verified NYC Property Information Portal records for **Charlotte Gardens** (**Blocks 2966, 2967, and 2977**, Pre-ACRIS deed `10/16/1985` `FT_2590000626359`, e.g., `1565 Charlotte St` = `2029660032`, `1425 Charlotte St` = `2029770322`) prove that 1983–1985 urban-renewal re-platting consolidated narrow `25–50 ft` pre-fire tenement BBLs into `6,000 sq ft` suburban ranch lots—breaking naive BBL primary keys. `HistoricalBuildingState` therefore keys on immutable `building_uid` connected via `parcel_lineage_edge` (`split_from`, `merged_into`, `replaced_by`, `demolished_to_lot`, `same_structure`).

## 2. Deterministic ISO 8601-2:2019 (EDTF) → PostgreSQL `daterange` Mapping
- Store `edtf_raw TEXT NOT NULL` (2019 LoC spec: uppercase `X` unspecified digits `197X`, `?` uncertain, `~` approximate, `%` both, `{1974..1976}` all-of set, `[1974..1976]` one-of set) alongside `earliest_possible DATE`, `latest_possible DATE`, and half-open **`valid_range DATERANGE` (`'[)'`)** indexed via `USING gist (valid_range)`.
- **Critical SQL Guardrail**: Never pass `NULL` bounds into `daterange(min, max)` without an explicit open-interval flag, because PostgreSQL treats `NULL` bounds as `-infinity`/`+infinity`, matching every era query!

## 3. Concrete Patch Diff for `4d_entity_model.schema.json` (Materialized in `4d_entity_model_v2_patched.schema.json`)
1. Add `surface_epistemic_tiers` (`footprint`, `street_facade`, `side_rear_walls`, `roof_geometry`) so unphotographed rear walls (`Tier 3`) never masquerade as photographed street facades (`Tier 1`).
2. Add `edtf_start` / `edtf_end` strings inside `time_span`.
3. Add `principal_point_px: [cx, cy]` and `radial_distortion_k1_k2: [k1, k2]` inside `OrientedHistoricalPhoto.intrinsics` to support cropped prints calibrated by `PerspectiveFields` + `GeoCalib`.
4. Add `export_allowed_public_tiles: boolean` on both buildings and photos to enforce the `WS09` Green/Amber/Red firewall at compile time.
