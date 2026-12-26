# ChronoNYC 4D — Astra Agent Continuation Handoff

**Repository**: `https://github.com/andenick/chrononyc-4d` (public, branch `main`, baseline commit `2e32347`)  
**Handoff Date**: `2026-12-26`  
**Machine-Readable Envelope**: [HANDOFF_20261226_CHRONONYC_4D_ASTRA_CONTINUATION.json](handoff/HANDOFF_20261226_CHRONONYC_4D_ASTRA_CONTINUATION.json)  
**Companion Institutional Memory**: [ENGINEERING_LEARNINGS_AND_POSTMORTEMS.md](ENGINEERING_LEARNINGS_AND_POSTMORTEMS.md)  
**Reconstruction Contract**: [SYSTEMATIC_RECONSTRUCTION_POLICY.md](policy/SYSTEMATIC_RECONSTRUCTION_POLICY.md)  
**Local RTX 5090 GPU Continuation**: [HAMTARO_GPU_HANDOFF.md](HAMTARO_GPU_HANDOFF.md)

> [!IMPORTANT]
> **Release Hold**: Public Cloudflare Pages / R2 deployment is **HELD** pending human review and South Bronx community archive outreach ([SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md](ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md)). Do **not** deploy publicly and do **not** upload datasets to Google Drive without explicit user sign-off.

---

## 1. Executive State Snapshot

All Wave 1–10 research, Sprints 1–10 CPU/PostGIS/3D Tiles/Web Viewer execution, and **Reconstruction Policy v2.0** are built, verified, committed, and pushed to `origin main`.

| Commit | Milestone | Summary |
| :--- | :--- | :--- |
| `fc04c02` | Sprints 1–4 | Dual-slice ingestion, DuckDB 2.0 + 3DCityDB v5.2.0 PostGIS (`sql/001`), PROJ `GEOID18`, initial OGC 3D Tiles 1.1 & Vite viewer, Wave 5 labs (`22/22` research, `13/13` pytest) |
| `4d6e243` | Wave 6–10 Hyperplan | 5 Draft 2020-12 schemas, `validate_wave6_schemas.py`, `PACKAGE_20261226_CHRONONYC_4D_WAVE6_GEMINI_REVIEW.json` |
| `1afc259` | Sprints 5–10 | All 14 mandatory amendments from Gemini adversarial review (`bd70594b...`), `sql/002`, live NOAA `USW00094728` weather spine, NOAA S3 DEM `/vsicurl/` clips, OKLab Sanborn colorizer, `MapLayerEngine.ts`, seasonal phenology, 6-era lighting, 6 historical moment presets, SHA-256 incremental tile rebuilder (`27/27` pytest) |
| `2e32347` | Reconstruction Policy v2.0 | Fixed global window-shader defect (Arch rendered with windows). Added `sql/003` dossiers, 17-class taxonomy, hard zero-window monument locks, exact surveyed DOITT hero footprints (`BIN 3347227`, `BIN 3029665`), multi-material glTF 2.0 + `VEC4 COLOR_1`, 16 `1024²` KTX2 PBR sets, 6 sculptural LoD3 landmarks, 7 window styles, static `shadowMap` caching (`31/31` pytest, `259/259` binary `.glb` pass) |

### Dual Zoomed-In Pilot Slices

1. **Pilot Zone A — South Bronx (`charlotte_st`, `1924–2026`)**
   - Bronx Tax Blocks `2965–2978` (showcase: `2966`, `2967`, `2977`) + Block `2939` Lot `45` (`BBL 2029390045` / `BIN 2009865`, P.S. 61 Francisco Oller, 1921, 5 fl Collegiate Gothic H-plan).
   - Multi-era transitions: `1940` tenements → `1977` hollow masonry ruin shells (NARA `NAID 176392`, zero windows locked) → `1985` Charlotte Gardens raised ranches (`HUD-3954`).
2. **Pilot Zone B — Brooklyn (`eastern_pkwy`, `1856–2026`)**
   - Brooklyn Tax Blocks `1171`, `1172`, `1179`, `1183`, `1184` (including `BBL 3011710001` `1 Grand Army Plaza` Richard Meier glass curtain wall, `BBL 3011720001` `35 Eastern Pkwy` 1961 6-story postwar brick co-op, `BBL 3011790047` `135 Eastern Pkwy` Turner Towers 1927 15-story Art Deco setback tower, `BBL 3011830002` `10 Grand Army Plaza` Central Library `BIN 3029665`).
   - Non-tax-lot Grand Army Plaza monuments (prefixed `bldg_bk_gap_*` to satisfy unmodified `sql/001` `CHECK`): Soldiers' & Sailors' Memorial Arch (`BIN 3347227`, `LP-00821`), Bailey Fountain (`1932`), McKim, Mead & White Columns & 2 Domed Pavilions (`1894–1901`), plus Mount Prospect Reservoir & Standpipe Tower (`1856–1940`).
   - Distant Prospect Park Zoo sheds sharing `BBL 3011830001` south of `lat 40.6705` are filtered out cleanly in `scripts/build_dual_slice_tilesets.py:138`.

### Verified Policy v2.0 Visual Baseline

![Pilot Zone B — Brooklyn Grand Army Plaza (2026 Cultural Spine, Policy v2.0, 205/250 draw calls, 0 console errors)](assets/pilot_b_grand_army_plaza_policy_v2.png)

*Pilot Zone B (`eastern_pkwy`, 2026): Soldiers' & Sailors' Memorial Arch dead-center on the oval with zero windows, open semicircular coffered vault, fluted Doric columns & verdigris Quadriga; Central Library blank curved limestone front with unoccluded 50-ft gilded-bronze portal screen & dark vertical wing slots; McKim Columns & domed pavilions (right); Bailey Fountain (bottom-left); 1 Grand Army Plaza white-enamel & reflective glass curtain wall (left); 35 Eastern Pkwy ribbon windows & 135 Eastern Pkwy Turner Towers stepped setbacks.*

![Pilot Zone A — South Bronx: Charlotte St & Crotona Park East (1977-10-05 Carter preset, 0 console errors)](assets/pilot_a_south_bronx_1977_policy_v2.png)

*Pilot Zone A (`charlotte_st`, 1977-10-05): hollow masonry ruin shell inside cyan NARA `NAID 176392` frustum, curved 1500 Boston Rd, P.S. 61 red-brick Collegiate Gothic H-plan, autumn photoperiod foliage, all 6 NOAA moment presets, and 1970s–80s historical context banner.*

### Verified Baseline Metrics (`RECEIPT_20261226_CHRONONYC_4D_POLICY_V2_RECONSTRUCTION.json`)

| Gate / Metric | Verified Value |
| :--- | :--- |
| **PostGIS `003` Dossiers** | `689` total (`597` South Bronx + `92` Brooklyn, `36` LPC-linked, `5` zero-window protected, **`0` violations**) |
| **Live Open Data Harvested** | `655` MapPLUTO (`64uk-42ks`), `22` LPC (`gpmc-yuvp` + `buis-pvji`), `177` DOB rollups (`ic3t-wcy2`), `2` surveyed DOITT hero BINs (`3347227`, `3029665`) |
| **NOAA Weather Spine (`USW00094728`)** | `57,693` daily rows (`1869-01-01..2026-12-16`), `474,389 B` `.json.gz` |
| **DEM Clips (2017 NOAA S3 HTTP 206)** | `be_NYC_030.tif` (`0.21 MB` Bronx), `be_NYC_020.tif` (`0.214 MB` Brooklyn) |
| **Policy v2.0 Strict Validator** | **`259/259` binary `.glb` tiles**, `5/5` zero-window protected structures, **`0` violations** |
| **Surveyed Hero Accuracy** | Arch (`BIN 3347227`): **`0.03 m`** offset, `4` mats, `max COLOR_1.a = 0.000`; Central Library (`BIN 3029665`): **`0.02 m`** offset, `5` mats |
| **Compiled `.glb` Tiles** | Pilot A: `183` (`2,227.1 KB`); Pilot B: `76` (`3,859.2 KB`); Central Library incremental rebuild: `0.0253 s` |
| **PBR KTX2 Library** | `16` `1024×1024` PBR sets + `4×4` interior atlas (`8.00 MB`, max single `.ktx2` = `847 KB`) |
| **`r2_dist` Budgets** | Pilot A: `4.19 MB` · Pilot B: `5.47 MB` · Shared: `8.01 MB` · **Active: `13.48 MB` (≤ `25 MB`)** · **Total: `17.67 MB` (≤ `45 MB`)** |
| **Wave 1–6 & Pytest Gates** | `22/22` Wave 1–5 · `5/5` schemas + `11/11` findings Wave 6 · **`31/31` pytest** (`3.86 s`) |
| **Viewer Build & Browser QA** | Vite build `1.74 s` (`0` errors) · **`0` console/WebGL/KTX2 errors** · Bronx `1986`: **`173/250` calls** (`63.9k` tris) · Brooklyn `2026`: **`205/250` calls** (`91.0k` tris) |
| **Program / Sampler Budget** | `1` shared `WebGLProgram` (`chrononyc_pbr_v3_F7_M1`) · **`8/16` fragment samplers** |

---

## 2. First 5 Minutes — Quick Bootstrap for Astra

```bash
# 1. Clone / sync repo
git clone https://github.com/andenick/chrononyc-4d.git && cd chrononyc-4d
# (or if already cloned: git fetch origin && git checkout main && git pull --ff-only)

# 2. Python virtual environment
python3 -m venv .venv && source .venv/bin/activate
pip install pytest jsonschema numpy opencv-python-headless scipy duckdb pyproj shapely "psycopg[binary]" requests pillow

# 3. Check external host dependencies required for KTX2 encoding & 3D geodesy
#    - KTX-Software v4.4.2 (ktx, toktx): on the origin VM installed at ~/.local/ktx/bin/
export PATH="${HOME}/.local/ktx/bin:${PATH}"
which ktx toktx || echo "Install KTX-Software v4.4.2 release binaries before running build_pbr_ktx2_materials.py / build_map_pyramids.py"
#    - NOAA GEOID18 grid (us_noaa_g2018u0.tif, ~16 MB): on the origin VM installed at ~/.local/share/proj/us_noaa_g2018u0.tif
ls -lh /usr/share/proj/us_noaa_g2018u0.tif "${HOME}/.local/share/proj/us_noaa_g2018u0.tif" 2>/dev/null || echo "Install NOAA GEOID18 grid before running EPSG:2263+6360 -> EPSG:4978 transforms"

# 4. Boot 3DCityDB v5.2.0 + PostGIS (127.0.0.1:5439, db=chrononyc_4d, user=chrononyc, pass=change_me_local_only)
docker compose -f infra/02_docker_compose_3dcitydb_postgis.yml up -d
# Apply migrations STRICTLY in order 001 -> 002 -> 003 (idempotent)
for f in \
  sql/001_chrononyc_4d_lineage_edtf.sql \
  sql/002_chrononyc_4d_hyperdetail_seasonal.sql \
  sql/003_chrononyc_4d_reconstruction_dossier.sql; do
  PGPASSWORD=change_me_local_only psql -h 127.0.0.1 -p 5439 -U chrononyc -d chrononyc_4d -v ON_ERROR_STOP=1 -f "$f"
done

# 5. Run all 4 mandatory verification gates BEFORE editing code
python3 scripts/validate_research.py --strict --status                                            # 22/22 PASS
python3 scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings # 5/5 + 11/11 PASS
PYTHONPATH=src python3 scripts/validate_reconstruction_policy.py --strict                         # 259/259 tiles, 0 violations
PYTHONPATH=src pytest -v tests/                                                                   # 31/31 PASS

# 6. Build & preview the viewer
cd viewer && npm install && npm run build && npm run preview -- --host 127.0.0.1 --port 4173
```

### Full Pipeline Rebuild DAG (Only When Refreshing Data or Geometry)

```bash
PYTHONPATH=src .venv/bin/python scripts/run_dual_slice_ingestion.py    # Socrata footprints, MapPLUTO, OTI orthos
PYTHONPATH=src .venv/bin/python scripts/run_sprint5_ingestion.py       # NOAA USW00094728 + NYPL IIIF + SQL 002
PYTHONPATH=src .venv/bin/python scripts/run_dossier_enrichment.py      # MapPLUTO rich + LPC + DOB + DOITT hero BINs -> SQL 003
PYTHONPATH=src .venv/bin/python scripts/build_clipped_lidar_terrain.py # NOAA S3 HTTP 206 DEM clips + reservoir/gardens deltas
PYTHONPATH=src .venv/bin/python scripts/build_map_pyramids.py          # Capped KTX2 ETC1S aerial pyramids + splatmaps
PYTHONPATH=src .venv/bin/python scripts/build_pbr_ktx2_materials.py    # 16x 1024^2 KTX2 PBR sets + 4x4 interior atlas
PYTHONPATH=src .venv/bin/python scripts/build_dual_slice_tilesets.py   # Policy v2.0 multi-mat .glb + tileset.json + viewer/public mirror
```

> **Tip**: Keep `data/raw/` `.gitignore`d; never commit `>10 MB` raw assets.

---

## 3. Non-Negotiable Invariants & Guardrails

### Protected Immutable Files (DO NOT MODIFY)
- `sql/001_chrononyc_4d_lineage_edtf.sql`
- `sql/002_chrononyc_4d_hyperdetail_seasonal.sql`
- `scripts/validate_research.py`
- `scripts/validate_wave6_schemas.py`
- `research/findings/`
- `research/wave6_hyperplan/schemas/`
- `research/wave6_hyperplan/catalogs/WS12_material_swatches.json`
- `infra/01_bootstrap_wsl2_rtx5090_blackwell.sh`

*(Note: Keep `WS12_material_swatches.json` and `WS16_iiif_mirrors_manifest.json` inside `research/wave6_hyperplan/catalogs/` so unmodified `validate_wave6_schemas.py --strict` passes `11/11` finding JSONs with 0 errors.)*

### Green / Amber / Red License & Weights Firewall (`src/chrononyc/license_firewall.py`, `ADR-001..ADR-020`)
- **RED (Strictly Blocked)**: `jinlinyi/PerspectiveFields` (use clean-room 3-VP Manhattan solver in `camera_calibration.py`), `LightGlue` `SuperPoint` weights (use `ALIKED` BSD-3 or `DISK` Apache-2.0), `zju3dv/EfficientLoFTR`, `DUSt3R`/`MASt3R`/`Splatt3R`/`VGGT`, `graphdeco-inria/gaussian-splatting` & `2d-gaussian-splatting`, `ColorMNet`/`DeOldify`/`BigColor` (use zero-weight OKLab chroma-only colorizer in `oklab_sanborn_colorizer.py`), source code from `jboolean/1940s.nyc` or `LibraryOfCongress/sanborn-navigator` (`license: null`), Princeton Sanborns (NJ-only), Richmond DSL Mapping Inequality GeoJSON (`CC-BY-NC`), living-photographer rasters (Vergara, Conzo `#8091`, Cooper, Rosenthal), Google 3D Tiles / Street View, and `HistoricAerials.com`.
- **AMBER (Gated / Non-Public)**:
  - `ENABLE_ADR019_DORIS_EXTRACTOR = False` in `src/chrononyc/iiif_nypl_allmaps_ingestor.py:24` — keep disabled (raises `PermissionError` if called).
  - `1939 WPA Guide to New York City` — tagged `copyrighted_reference_only`, *Feist* facts only, `export_allowed_public_tiles = false`.
  - DORIS `REC-0040` / `REC-0041` rasters — cold vault `vault/doris_amber` only, `export_allowed_public_tiles = false`.
  - `mfbonfigli/gotiler` (`AGPL-3.0`) — offline local CLI emitter on `hamtaro` only.
- **Sanborn Copyright Cutoff**: `<=1930` sheets are US Public Domain in 2026; `1931` enters US PD on `2027-01-01`. Post-1931 sheets permit *Feist* (`499 U.S. 340`) pure factual footprint/story vector extraction ONLY (zero raster redistribution).
- **Anti-Defamation Guard**: `chk_no_unattributed_arson` (`sql/002:121`) rejects unattributed `"arson"` tags on any BBL, address, or person.

### Reconstruction Policy v2.0 4-Layer Monument Zero-Window Lock
1. **PostgreSQL (`sql/003:60`)**: `chk_monument_zero_windows` rejects any row in `chrononyc_reconstruction_dossier` with `allow_shader_windows = true` or `fenestration_style != 0` for `monument_arch`, `monument_fountain`, `monument_colonnade`, `infrastructure_reservoir`, or `ruin_shell_fire_damaged`.
2. **Python (`src/chrononyc/reconstruction_policy.py`)**: `assert_policy_invariants` enforces the 17-class mapping at build time.
3. **Binary glTF 2.0 (`VEC4 COLOR_1`)**: `R` = party-wall scar mask, `G` = `(color_tier - 1)/3`, `B` = soot, **`A` = `fenestration_style / 10.0`** (`0.0` = strictly opaque masonry/metal/roof; `0.1..0.7` = Styles `1..7`). Never use `TEXCOORD_1`/`uv1` for metadata because Three.js reserves `uv1` for `aoMap`.
4. **WebGL2 GLSL (`PbrHistoricalMaterial.ts`)**: Single compiled program `CHRONO_PBR_CACHE_KEY = "chrononyc_pbr_v3_F7_M1"`, `8/16` fragment samplers, gating fenestration strictly on `uAllowWindows > 0.5 && faceWinStyle >= 0.5 && isRoof < 0.5 && partyScar < 0.35`. Enforced across all 259 `.glb` files by `scripts/validate_reconstruction_policy.py --strict` (Rules `P1–P4`).

### Storage & Deployment Rules
- **NO `Argon`-named directories** anywhere.
- **NO files `>64 MB`** inside Google Drive–synced directories (cold vault on `G:\Arcanum\projects\ChronoNYC_4D\vault\` on `hamtaro`).
- **NO tracked files `>10 MB`** in GitHub (`data/raw/` stays `.gitignore`d).
- **HOLD public Cloudflare Pages / R2 deploy** until human + community archive review sign-off.
- **NO Google Drive uploads** from cloud sessions unless requested.

---

## 4. Live PostGIS Inventory (12 Tables + 2 Views)

**DSN**: `postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d` (schema `citydb`, container `chrononyc_3dcitydb_v5`)

| Object | Migration | Live Row Count | Purpose |
| :--- | :---: | :---: | :--- |
| `chrononyc_building_state` | `001` | `690` | Temporal EDTF `daterange` building states (`^bldg_[a-z0-9_-]+$`, `chk_public_export_firewall`) |
| `chrononyc_parcel_lineage_edge` | `001` | `3` | Parcel split/merge/redevelopment lineage edges |
| `chrononyc_building_hyperdetail_state` | `002` | `10` | Curated LoD2.5/3 typologies with non-overlapping GiST exclusion |
| `chrononyc_historic_address_crosswalk` | `002` | `4` | Historic ↔ modern address / BBL crosswalk |
| `chrononyc_archival_source` | `002` | `9` | Cited source registry with license tier & verification status |
| `chrononyc_archival_claim` | `002` | `7` | Structured archival facts (`chk_no_unattributed_arson`) |
| `chrononyc_weather_daily` | `002` | `57,693` | Live NOAA `USW00094728` daily weather (`1869–2026`) + synthesized pre-1912 `SNWD` + `GDD_10C` |
| `chrononyc_tile_rebuild_queue` | `002` | `0` | Incremental SHA-256 leaf-tile rebuild queue |
| `chrononyc_reconstruction_dossier` | `003` | `689` | Policy v2.0 17-class dossiers (`597` Bronx + `92` Brooklyn, `36` LPC-linked, `5` zero-window, `0` violations) |
| `chrononyc_lpc_landmark_record` | `003` | `22` | NYC LPC Historic District (`gpmc-yuvp`) & Individual Landmark (`buis-pvji`) records |
| `chrononyc_dob_alteration_record` | `003` | `177` | NYC DOB `ic3t-wcy2` job rollups (**currently unjoined due to P0-1 5-digit `lot` bug**) |
| `chrononyc_monument_and_plaza_feature` | `003` | `4` | Non-tax-lot plaza monuments anchored to surveyed coordinates & yaw |
| `v_chrononyc_detail_readiness_score` | `002` | view | Per-building Detail Readiness Score (`0..100`) |
| `v_chrononyc_policy_compliance_audit` | `003` | view | Per-pilot compliance audit (`compliant_count`, `window_bleed_violations`, `lpc_linked_count`, `dob_enriched_count`) |

---

## 5. Complete File-by-File Codebase Map

| Area | Files | Role |
| :--- | :--- | :--- |
| **`src/chrononyc/`** (`17` `.py`) | `__init__.py`, `edtf_parser.py`, `license_firewall.py`, `camera_calibration.py`, `nyc_ingestor.py`, `dual_slice_pipeline.py`, `procedural_glb.py`, `tileset_packager.py`, `shader_library.py` | Wave 1–5 / Sprints 1–4 core: EDTF intervals, firewall, 3-VP calibration, Socrata/OTI ingestion, baseline `.glb` & 3D Tiles 1.1 packager |
| | `weather_ingestor.py`, `iiif_nypl_allmaps_ingestor.py`, `historic_address_crosswalk.py`, `oklab_sanborn_colorizer.py`, `architectural_grammars.py`, `hero_landmarks_lod3.py`, `incremental_tile_rebuilder.py`, `reconstruction_policy.py` | Sprints 5–10 & Policy v2.0: NOAA GHCN + pre-1912 snow synthesis, NYPL IIIF v3 (`ADR-019` disabled), crosswalk, zero-weight OKLab (`ΔL*=0`), 4-level multi-mat grammars, 6 LoD3 heroes, SHA-256 incremental rebuilder, 17-class dossier engine |
| **`scripts/`** (`10` `.py`) | `validate_research.py`, `validate_wave6_schemas.py`, `validate_reconstruction_policy.py` | Strict automated gates (do **not** modify Wave 1–6 validators) |
| | `run_dual_slice_ingestion.py`, `run_sprint5_ingestion.py`, `run_dossier_enrichment.py`, `build_clipped_lidar_terrain.py`, `build_map_pyramids.py`, `build_pbr_ktx2_materials.py`, `build_dual_slice_tilesets.py` | End-to-end CPU/GDAL/KTX2 build DAG |
| **`sql/`** (`3` `.sql`) | `001_chrononyc_4d_lineage_edtf.sql`, `002_chrononyc_4d_hyperdetail_seasonal.sql`, `003_chrononyc_4d_reconstruction_dossier.sql` | 3DCityDB v5.2.0 PostGIS companion schema (`001` & `002` immutable) |
| **`viewer/src/`** (`14` files) | `main.ts`, `types.ts`, `style.css` | App bootstrap, types, dark editorial HUD |
| | `scene/TilesViewport.ts`, `scene/PbrHistoricalMaterial.ts`, `scene/InteriorMappingChunk.glsl.ts`, `scene/ProjectiveShader.ts`, `scene/MapLayerEngine.ts`, `scene/InstancedOrnaments.ts`, `scene/UrbanPhenologyTrees.ts`, `scene/SeasonalWeatherEngine.ts`, `scene/MinimapPanel.ts` | Three.js + `3DTilesRendererJS` + `Spark.js` + `MapLibre` rendering, single-program PBR/7-style fenestration shader, capped aerial pyramids + `flipY` UV handler, weather/GDD phenology/6-era lighting |
| | `ui/ChronoClockControls.ts`, `ui/DetailReadinessHud.ts` | 3-axis clock, 6 historical moment presets, Detail Readiness & dual `T1–T4`/`C1–C4` provenance HUD |
| **`data/curated/`** | `pilot_architectural_dossiers.json` | Cited scholarly/HABS/LPC/HUD-3954 architectural dossiers for signature buildings & monuments |
| **`tests/`** (`7` files, `31` tests) | `test_wave4_pipeline.py`, `test_wave5_tileset_and_shaders.py`, `test_dual_slice_pipeline.py`, `test_wave6_hyperplan_schemas.py`, `test_wave6_10_adversarial_deliverables.py`, `test_sprints5_10_pipeline.py`, `test_reconstruction_policy.py` | Unit, PostGIS constraint, license firewall, OKLab `ΔL*=0`, hero bounds, and Policy v2.0 `.glb` binary tests |
| **`docs/`** | `ASTRA_AGENT_CONTINUATION_HANDOFF.md`, `ENGINEERING_LEARNINGS_AND_POSTMORTEMS.md`, `HAMTARO_GPU_HANDOFF.md`, `policy/SYSTEMATIC_RECONSTRUCTION_POLICY.md`, `ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md`, `handoff/*.json`, `assets/*.png` | Handoffs, post-mortems, Policy v2.0 spec, community review packet, receipts, reference screenshots |
| **`research/` & `infra/`** | `research/findings/` (`WS01..WS10`), `research/wave6_hyperplan/` (`WS11..WS18`, `schemas/`, `catalogs/`), `infra/01..04` | Locked research findings, JSON schemas, WSL2 RTX 5090 bootstrap, Docker Compose, R2 CORS |

---

## 6. Prioritized Continuation Roadmap for Astra (`P0` → `P3`)

### `P0-1`: Fix NYC DOB 5-Digit `lot` → 10-Digit BBL Join (`dob_enriched_count = 0`)
- **File & Lines**: `scripts/run_dossier_enrichment.py:176-177`
- **Root Cause**: Socrata NYC DOB `ic3t-wcy2` returns **5-digit** `lot` strings (e.g. `"00108"`). Calling `str(row.get("lot") or "").zfill(4)` produces **11-digit** `bbl_key` values (e.g. `30117900108`, `20296600084`) that never match standard **10-digit** MapPLUTO BBLs (`3011790108`, `2029660084`), leaving `dob_enriched_count = 0` in `v_chrononyc_policy_compliance_audit` despite `177` rows harvested in `chrononyc_dob_alteration_record`.
- **Fix**: Normalize `lot = str(row.get("lot") or "").strip()[-4:].zfill(4)` (verify `len(lot) == 4` and drop/guard any genuine 5-digit lot `>= 10000` if present), re-run `scripts/run_dossier_enrichment.py` + `scripts/build_dual_slice_tilesets.py`.
- **Acceptance Criteria**:
  - `SELECT pilot_slug, dob_enriched_count FROM citydb.v_chrononyc_policy_compliance_audit;` returns `> 0` for both `eastern_pkwy` and `charlotte_st`.
  - Add a regression test in `tests/test_reconstruction_policy.py` verifying 5-digit DOB `lot` strings (`"00108"`) normalize to 10-digit BBLs (`"3011790108"`).
  - All 4 gates (`validate_reconstruction_policy.py --strict`, `validate_research.py --strict`, `validate_wave6_schemas.py --strict`, `pytest`) pass.

### `P0-2`: Fix 3D Monument Raycast Picking & Add Curated Monuments to 2D Minimap
- **Files & Lines**: `viewer/src/scene/TilesViewport.ts:413-418`, `745-763` and `viewer/src/scene/MinimapPanel.ts:62-117`
- **Root Cause**: Automated browser QA clicks on the Soldiers' & Sailors' Arch / Central Library piers did not populate `#inspector-body`. Likely contributors:
  1. `tiles.group.matrix` holds a float32-inverted ~`6.37e6 m` ECEF root transform (`mInv`), which can degrade ray-triangle precision against narrow hero piers in `TilesViewport.ts:758`.
  2. `onPointerUp` enforces a `5 px` drag threshold (`moveDist > 5`) and tests raw `intersectObjects(pickable, false)` without fallback bounding-box proxy testing or double-checking world-space matrix updates when `tiles.group.matrixAutoUpdate = false`.
  3. `MinimapPanel.ts` only renders parcel footprints from Socrata/MapPLUTO GeoJSON, omitting non-tax-lot curated monuments (`bldg_bk_gap_arch_1892`, `bldg_bk_gap_fountain_1932`, `bldg_bk_gap_mckim_1913`, `bldg_bk_mt_prospect_reservoir_1856`) and checking `bldg_bk_central_library_1941`.
- **Fix**:
  1. Re-verify `matrixWorld` precision (consider centering tiles in ENU relative to pilot origin in double precision / JS `Matrix4` with `worldToLocal` ray transformation, or adding invisible per-building pick proxy boxes aligned directly in ENU space!).
  2. Emit curated monument features (exact surveyed WGS84 polygons/points with `building_uid`, `condition_state`, `year_built`) into the pilot minimap GeoJSON so `MinimapPanel.ts` renders and selects them cleanly.
- **Acceptance Criteria**: Headless browser QA verifies clicking Soldiers' & Sailors' Arch and Central Library (both on the 3D canvas AND on the 2D minimap) opens `#inspector-body` displaying `LP-00821` / `LP-01963`, `allow_shader_windows: false` (Arch), and Policy v2.0 dossier fields, with `0` console errors.

### `P1-1`: 360° Grand Army Plaza Enclosure & Surveyed 128-Vertex Central Library Footprint
- **Scope**:
  - Add Brooklyn Plaza Street West tax blocks **`1060`**, **`1064`**, **`1066`** (e.g., `1–47 Plaza St West`) to `scripts/run_dual_slice_ingestion.py`, `scripts/run_dossier_enrichment.py`, and `scripts/build_dual_slice_tilesets.py` so the western rim of Grand Army Plaza is enclosed in 3D.
  - Upgrade `build_central_library_lod3` (`src/chrononyc/hero_landmarks_lod3.py:189`) to extrude the library's limestone massing directly from its real `128`-vertex surveyed `BIN 3029665` polygon instead of a rotated parametric curve (preserving all 5 materials, blank concave front, unoccluded 50-ft gilded-bronze portal, and dark vertical wing slots).
- **Acceptance Criteria**: `validate_reconstruction_policy.py --strict` passes (`offset <= 0.5 m` for both heroes), steady-state draw calls stay `< 250` on Brooklyn `2026`, visual screenshot confirms full 360° plaza enclosure.

### `P1-2`: Scale Archival Hyperdetail & Per-Pilot Aerial GCP Rubber-Sheeting
- **Scope**:
  - Expand `chrononyc_building_hyperdetail_state` (`10 → 100+` rows) and `chrononyc_archival_claim` (`7 → 100+` rows) from LPC Designation Report PDFs (`LP-00821`, `LP-01963`, Prospect Heights HD), NYPL IIIF v3 Sanborn plates (`<=1930`; `1931` unlocks `2027-01-01`), and Columbia Real Estate Record (`1868–1922`). Keep `1939 WPA Guide` facts-only and `ADR-019` DORIS disabled.
  - Add per-pilot ground control point (GCP) affine/thin-plate rubber-sheet alignment for `1924` and `1951` aerial pyramids against MapPLUTO curb vectors (`WS18` `RT-01` residual fix; note prior `~35 m` Arch shadow residual noted in Sprints 5–10 receipt).
- **Acceptance Criteria**: Improved `Detail Readiness Score` across showcase blocks, zero unattributed `"arson"` claims, `max_delta_L == 0.0` preserved in OKLab colorization tests.

### `P1-3`: Showcase Streetscape & Facade Geometry Polish
- **Scope**: Add instanced 3D window sills/lintels, Bronx fire escapes on showcase blocks `2966/2967/2977`, pre-1951 trolley tracks along Eastern Parkway / Boston Road, and richer `1977` charred masonry ruin shells — strictly preserving **zero windows on ruins/monuments**, **`< 250` draw calls**, **`8/16` fragment samplers**, and **`r2_dist` budgets (`<= 25 MB` active / `<= 45 MB` total)**.

### `P2`: `hamtaro` RTX 5090 (`sm_120`) GPU & Cold-Vault Execution
- Follow [HAMTARO_GPU_HANDOFF.md](HAMTARO_GPU_HANDOFF.md):
  - WSL2 Ubuntu 24.04 official NVIDIA `cuda-toolkit-12-9` + `PyTorch >= 2.7.0+cu128` (`sm_120`).
  - Cold vault (`G:\Arcanum\projects\ChronoNYC_4D\vault\`): `DA_WISE_GML.zip`, 2017 LiDAR `7sc8-jtbz` target LAZ tiles, uncropped USGS EROS stereo frames (`1954–1980`), Amber DORIS staging.
  - `SamGeo` (`SAM 2`) + tiled Gemini VLM Sanborn vectorization (*Feist*-facts-only post-1931).
  - `MicMac v1.2.0` (`CeCILL-B`) `ReSampFid` + `Time-SIFT` multi-epoch roof/clearance DSMs.
  - `colmap 4.2.1+` (`ALIKED`/`DISK` only!) + standalone `gsplat >= 1.5.3` + offline `mfbonfigli/gotiler` (`AGPL-3.0`) → `Spark.js` `.spz` streaming.
  - Optional lazy `2048×2048` desktop PBR material tier (keep `1024²` default for mobile/web).

### `P3`: Community Archive Outreach & Public Deploy Gate
- Complete review outreach to **The Bronx County Historical Society**, **Hostos Community College Archives**, and **Banana Kelly CIA** using [SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md](ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md).
- Only after explicit user + community sign-off, apply `infra/03_cloudflare_r2_cors_policy.json`, upload `r2_dist/`, and deploy `viewer/dist/` to Cloudflare Pages.

---

## 7. Copy-Paste Starter Prompt for Astra

```text
You are continuing **ChronoNYC 4D** from public GitHub repo `https://github.com/andenick/chrononyc-4d` (`main`).

Read these 4 files FIRST before modifying anything:
1. `docs/ASTRA_AGENT_CONTINUATION_HANDOFF.md`
2. `docs/ENGINEERING_LEARNINGS_AND_POSTMORTEMS.md`
3. `docs/policy/SYSTEMATIC_RECONSTRUCTION_POLICY.md`
4. `docs/handoff/HANDOFF_20261226_CHRONONYC_4D_ASTRA_CONTINUATION.json`

Run all 4 baseline verification gates first (must pass: 22/22 research, 5/5+11/11 Wave 6, 259/259 Policy v2.0, 31/31 pytest).
Respect all protected immutable files (`sql/001`, `sql/002`, `validate_research.py`, `validate_wave6_schemas.py`, `research/findings/`, `research/wave6_hyperplan/schemas/`, `WS12_material_swatches.json`, `infra/01_bootstrap_wsl2_rtx5090_blackwell.sh`), the Green/Amber/Red license firewall (`ADR-019` DORIS disabled, `ColorMNet` blocked, Sanborn 1931 rollover, zero unattributed arson tags), and the Policy v2.0 zero-window monument lock (`COLOR_1.a == 0.0`).
Keep public Cloudflare Pages/R2 deployment HELD and make zero Google Drive uploads.

Start by executing `P0-1` (1-line DOB 5-digit `lot` -> 10-digit BBL join fix in `scripts/run_dossier_enrichment.py:176-177`) and `P0-2` (3D monument raycast picking + curated monuments on `MinimapPanel.ts`), verify in headless browser QA with 0 console errors, then proceed through `P1-1`..`P1-3`.
```
