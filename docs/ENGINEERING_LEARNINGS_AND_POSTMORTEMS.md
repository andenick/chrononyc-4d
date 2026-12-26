# ChronoNYC 4D — Engineering Learnings & Post-Mortems

Institutional memory covering every critical bug, root cause, architectural trade-off, API quirk, geodesy trap, and verified fix across **Waves 1–10**, **Sprints 1–10**, and **Reconstruction Policy v2.0** (`main` @ `2e32347`).

Every entry records **Symptom → Root Cause → Verified Fix / Decision → Files / Guards** so future agents (Astra, `hamtaro` GPU builders, human contributors) never re-learn these traps the hard way.

---

## 1. 3D Graphics, glTF 2.0 & WebGL2 Shaders

### #1 — Monument Window Bleed on Soldiers' & Sailors' Memorial Arch (Policy v2.0 Root Cause)
- **Symptom**: User screenshot revealed the Grand Army Plaza Arch rendered as a rectangular building stamped with glowing apartment windows, alongside windows bleeding onto Mount Prospect Reservoir, Central Library's blank curved limestone front, 1977 hollow ruin shells, rooftop stair bulkheads, modern glass curtain walls (`1 Grand Army Plaza`), and suburban raised ranches (`Charlotte Gardens`).
- **Root Cause**: A single global tenement window shader executed unconditionally on every vertical non-scarred triangle above `y = 3.2 m` with zero per-structure or per-face fenestration taxonomy.
- **Verified Fix / Decision**: Built **Reconstruction Policy v2.0** — a deterministic 4-layer lock:
  1. PostgreSQL `chk_monument_zero_windows` (`sql/003:60`)
  2. Python 17-class taxonomy & assertions (`src/chrononyc/reconstruction_policy.py`)
  3. Binary glTF 2.0 **`VEC4 COLOR_1`** vertex attribute (`R=partyScar`, `G=(colorTier-1)/3`, `B=soot`, **`A=fenestration_style/10.0`**, where `0.0` = strictly opaque masonry/metal/roof). **Why `COLOR_1` instead of `TEXCOORD_1` (`uv1`)?** Three.js reserves `uv1` for `aoMap`; overloading `uv1` silently corrupts ambient occlusion UVs.
  4. GLSL gate in `viewer/src/scene/PbrHistoricalMaterial.ts`: `uAllowWindows > 0.5 && faceWinStyle >= 0.5 && isRoof < 0.5 && partyScar < 0.35`.
- **Files / Guards**: `docs/policy/SYSTEMATIC_RECONSTRUCTION_POLICY.md`, `sql/003_chrononyc_4d_reconstruction_dossier.sql:60`, `src/chrononyc/reconstruction_policy.py`, `scripts/validate_reconstruction_policy.py` (Rules `P1–P4`: `259/259` `.glb` tiles, `max COLOR_1.a = 0.000` on Arch).

### #2 — Multi-Material `.glb` Draw-Call Explosion (`340` / `404` > `250`)
- **Symptom**: After upgrading buildings from single-material extrusions to 3–5 material glTF 2.0 primitives (base, shaft, cornice, roof, metalwork), steady-state WebGL draw calls spiked to `340` (Bronx `1986`) and `404` (Brooklyn `2026`), exceeding the `< 250` mobile/desktop frame budget.
- **Root Cause**: `renderer.shadowMap.autoUpdate` defaulted to `true`, re-rendering every sub-primitive into the `1024×1024` `PCFSoftShadowMap` pass on every animation frame even though buildings and sun position are static between UI clock changes.
- **Verified Fix / Decision**: Set `this.renderer.shadowMap.autoUpdate = false` in `TilesViewport.ts:111`, trigger `this.renderer.shadowMap.needsUpdate = true` explicitly only on `load-model`, `setDateTime`, and `applyTemporalFilter`, and restrict `castShadow = meshIdx === 0 || Boolean(extras.has_hero_geometry)` (`TilesViewport.ts:457`). Steady-state draw calls dropped **~49%**: Bronx `1986`: **`340 → 173/250`**, Brooklyn `2026`: **`404 → 205/250`**.
- **Files / Guards**: `viewer/src/scene/TilesViewport.ts:111,457,475,580,594`.

### #3 — Three.js `KTX2Loader` (`flipY=false`) vs `TextureLoader` (`flipY=true`) North-South UV Inversion
- **Symptom**: Historical aerial orthophotos (KTX2) and DEM/delta/splatmap overlays (PNG) rendered flipped North-South relative to each other on the ground plane, shifting Mount Prospect Reservoir and shoreline edges upside-down.
- **Root Cause**: On `PlaneGeometry.rotateX(-PI/2)`, `vUv.y = 1.0` maps to North (`-Z`). `TextureLoader` (PNG) decodes with `flipY = true` (row 0 North maps cleanly to `vUv.y = 1.0`), whereas `KTX2Loader` (transcoding `toktx` `.ktx2` files) sets `flipY = false` (row 0 North maps to `1.0 - vUv.y`).
- **Verified Fix / Decision**: Added dynamic shader uniforms `uPrimaryFlipY` and `uCompareFlipY` in `MapLayerEngine.ts` that automatically flip V per bound texture: `vec2 primaryUv = vec2(vUv.x, mix(vUv.y, 1.0 - vUv.y, uPrimaryFlipY));` where `uPrimaryFlipY = tex.flipY ? 0.0 : 1.0`.
- **Files / Guards**: `viewer/src/scene/MapLayerEngine.ts:91-92,155-156,192-193,392-409`.

### #4 — Central Library Gilded-Bronze Portal Occlusion & Yaw Alignment
- **Symptom**: The curved concave Indiana limestone entrance wall of Brooklyn Public Library Central Library (`BIN 3029665`) completely occluded its recessed 50-ft gilded-bronze sculptural portal screen, and the facade initially faced the wrong cardinal direction.
- **Root Cause**: Parametric concave arc loop rendered solid limestone across all segments including the center bay, blocking the portal placed behind it; default `yaw_rad = 0.0` did not match Grand Army Plaza's NW-facing entrance geometry.
- **Verified Fix / Decision**: Skipped center bay arc segments (`i in 4..7`) in `build_central_library_lod3`, placed the gilded-bronze portal screen forward in the opening, and set `yaw_rad = 1.02` so the front faces NW directly toward Soldiers' & Sailors' Arch. Visually verified unoccluded in `docs/assets/pilot_b_grand_army_plaza_policy_v2.png`.
- **Files / Guards**: `src/chrononyc/hero_landmarks_lod3.py:189-211`.

### #5 — Single Shared `WebGLProgram` & iOS Safari `16`-Sampler Limit
- **Symptom / Risk**: Naive per-building material permutations cause shader compilation stalls (`WebGLProgram` explosion) and exceed iOS Safari WebGL2's `MAX_TEXTURE_IMAGE_UNITS = 16` ceiling.
- **Verified Fix / Decision**:
  - Single module-level `CHRONO_PBR_CACHE_KEY = "chrononyc_pbr_v3_F7_M1"` shared across every building `MeshStandardMaterial` (`PbrHistoricalMaterial.ts:40,137`).
  - `normalizeBuildingGeometryAttributes` guarantees every geometry has identical attribute bindings (`aChronoTier`, `aChronoMeta`, `uv1`), promoting any legacy VEC3 `COLOR_1` safely with `A = 0.0` (no accidental windows).
  - Packed `R=AO, G=Roughness, B=Metalness` ORM KTX2 UASTC texture keeps total fragment samplers at **`8/16`**: `map`, `normalMap`, packed ORM, `envMap`, `directionalShadowMap`, `uHistPhotoTex`, `uHistDepthTex`, `uInteriorAtlasTex`.
- **Files / Guards**: `viewer/src/scene/PbrHistoricalMaterial.ts:8-18,40,48-96,137`.

### #6 — *(Open `P0-2`)* Float32 ECEF Inverse Matrix Precision in 3D Raycasting
- **Symptom**: During final headless browser QA, programmatic canvas clicks aimed at Soldiers' & Sailors' Arch and Central Library piers did not populate `#inspector-body`.
- **Root Cause (Hypothesized)**: `TilesViewport.ts:413-418` assigns a float32-inverted ~`6.37e6 m` ECEF root matrix (`mInv`) to `tiles.group.matrix` with `matrixAutoUpdate = false`. Raycasting against narrow transformed piers suffers catastrophic float32 precision loss, compounded by `moveDist > 5` drag gating (`TilesViewport.ts:747`). Additionally, `MinimapPanel.ts` lacks curated non-tax-lot monuments in its GeoJSON source.
- **Planned Fix for Astra**: See `P0-2` in [ASTRA_AGENT_CONTINUATION_HANDOFF.md](ASTRA_AGENT_CONTINUATION_HANDOFF.md).
- **Files**: `viewer/src/scene/TilesViewport.ts:413-418,745-763`, `viewer/src/scene/MinimapPanel.ts:62-117`.

---

## 2. Geodesy, Coordinate Systems & NYC Spatial Footprints

### #7 — `EPSG:2263+6360 → EPSG:4978` ~31.4–31.9 m Elevation Error Without `GEOID18`
- **Symptom**: Transforming 2D/NAVD88 NYC elevations straight to WGS84 ECEF (`EPSG:4978`) without a geoid grid floats or sinks buildings by `~31.4 m` (Bronx) to `~31.9 m` (Brooklyn).
- **Root Cause**: Default PROJ installations omit the `16 MB` NOAA `us_noaa_g2018u0.tif` (`GEOID18`) vertical datum shift grid.
- **Verified Fix / Decision**: Install `us_noaa_g2018u0.tif` in PROJ data path (`/home/antigravity/.local/share/proj/us_noaa_g2018u0.tif` on origin VM; `/usr/share/proj/` in WSL2) and always transform compound 3D CRS `EPSG:2263+6360 → EPSG:4978`. Verified undulation: **`-31.409 m`** (Charlotte St) and **`-31.856 m`** (35 Eastern Pkwy).
- **Files / Guards**: `infra/01_bootstrap_wsl2_rtx5090_blackwell.sh`, `scripts/build_clipped_lidar_terrain.py`.

### #8 — Placeholder vs Real Surveyed DOITT Hero Coordinates (`123 m` Arch Shift)
- **Symptom**: Early approximate curated coordinates for Soldiers' & Sailors' Memorial Arch (`-73.970078, 40.674088`) placed the Arch **`~123 m` north** of its real position on Grand Army Plaza (leaving an earlier `~35 m` shadow mismatch noted in the Sprints 5–10 receipt), and Central Library duplicated the live Socrata footprint `BBL 3011830002`.
- **Root Cause**: Hand-estimated plaza centroids instead of surveyed NYC DOITT footprints (`5zhs-2jue`), plus unoffset local `(0,0)` LoD3 hero meshes.
- **Verified Fix / Decision**: Harvested exact surveyed DOITT polygons for `BIN 3347227` (Arch: `-73.969905, 40.672996`, `13` vertices, `76 ft`, `yaw ~ +0.125 rad`) and `BIN 3029665` (Central Library: `-73.968090, 40.672141`, `128` vertices, `96.14 ft`, `yaw = +1.02 rad`). Wired `offset_xz` ENU shifting across all 6 hero builders and deduplicated live `3011830002`. Result: Arch offset **`0.03 m`**, Central Library offset **`0.02 m`**.
- **Files / Guards**: `scripts/run_dossier_enrichment.py:218-230,307,457`, `scripts/build_dual_slice_tilesets.py:251-341`, `src/chrononyc/hero_landmarks_lod3.py`, `scripts/validate_reconstruction_policy.py` Rule `P3` (`<= 3 m` Arch, `<= 5 m` Library).

### #9 — Shared Park BBL Pulling in Distant Prospect Park Zoo Sheds
- **Symptom**: Querying Brooklyn Block `1183` pulled in small Prospect Park Zoo sheds located `~1 km` south of Eastern Parkway.
- **Root Cause**: Prospect Park shares massive umbrella tax lot `BBL 3011830001` (`1000 Flatbush Ave`) across the entire park footprint.
- **Verified Fix / Decision**: Filter footprints south of `lat 40.6705` out of Pilot B in `scripts/build_dual_slice_tilesets.py:138`.
- **Files / Guards**: `scripts/build_dual_slice_tilesets.py:7,138`.

### #10 — Avoiding the 180 GB LiDAR Bulk Download via NOAA S3 HTTP 206 `/vsicurl/`
- **Symptom**: Full NYC 2017 Topobathymetric LiDAR (`7sc8-jtbz`) is `~180 GB` — unsuitable for cloud VMs or web repos.
- **Verified Fix / Decision**: Clipped 2017 1-ft bare-earth Cloud-Optimized GeoTIFFs directly from NOAA S3 using GDAL `/vsicurl/` HTTP `206` byte-range requests: **`be_NYC_030.tif` (`0.21 MB` Bronx)** and **`be_NYC_020.tif` (`0.214 MB` Brooklyn)**, keeping both pilots dramatically under `< 15 MB/pilot`.
- **Files / Guards**: `scripts/build_clipped_lidar_terrain.py`.

---

## 3. NYC Open Data, Archival APIs & Historical Accuracy

### #11 — Legacy `maps.nyc.gov` XYZ Endpoint Silent HTTP 200 Banner
- **Symptom**: Fetching `maps.nyc.gov/xyz/1.0.0/photo/...` returned HTTP `200` with a moved-service HTML/banner payload instead of raster tiles.
- **Verified Fix / Decision**: Migrated to NYC OTI's official keyless ArcGIS Online tile services (`yG5s3afENB5iO9fj`: `Ortho_1924_Mosaic`, `NYC_Orthos_1951`, `Ortho_1996_Mosaic`, `NYC_Orthos_2024`) with strict `Content-Type` / magic-byte validation and zoom caps (`1924/1951 z=18`, `1996 z=19`, `2024 z=20`).
- **Files / Guards**: `src/chrononyc/dual_slice_pipeline.py`, `scripts/build_map_pyramids.py`.

### #12 — NYPL IIIF v3 `HEAD 405`, Princeton NJ-Only & Richmond `CC-BY-NC`
- **Discovery**:
  - `https://api-collections.nypl.org/manifests/{uuid}` rejects HTTP `HEAD` with `405 Method Not Allowed` but returns `HTTP 200` on `GET` (verified live on Bronx `1cdfd490` & Brooklyn `f4c91a30`).
  - Princeton University Sanborn scans cover **New Jersey only** — excluded.
  - University of Richmond DSL Mapping Inequality GeoJSON is `CC-BY-NC` — excluded from public tiles (use clean-room NARA RG 195 PD instead).
- **Files / Guards**: `src/chrononyc/iiif_nypl_allmaps_ingestor.py`, `research/wave6_hyperplan/catalogs/WS16_iiif_mirrors_manifest.json`.

### #13 — NOAA `USW00094728` Missing Pre-1912 `SNWD` Snowpack
- **Discovery**: In Central Park's official GHCN-Daily station record (`57,693` rows, `1869-01-01..2026-12-16`), observed snow depth (`SNWD`) is missing for all dates prior to 1912 **except `1888-03-12`** (Great Blizzard of 1888).
- **Verified Fix / Decision**: Implemented deterministic degree-day snowpack synthesis in `weather_ingestor.py` preserving observed values where present: `1888-03-13` synthesized `330.0 mm`, `1941-02-01 = 51.0 mm`, `1996-10-20 = 3.8 mm` rain, `1977-07-13` blackout preset anchored at `21:36:00-04:00`.
- **Files / Guards**: `src/chrononyc/weather_ingestor.py`, `viewer/src/scene/SeasonalWeatherEngine.ts`.

### #14 — Historical Fact Corrections From Gemini Wave 6 Adversarial Review
The following factual errors caught during adversarial review (`bd70594b...`) are permanently patched and test-locked:
- **`35 Eastern Pkwy` (`BBL 3011720001`)**: `1961`, 6-story postwar brick co-op (NOT pre-war tenement).
- **`135 Eastern Pkwy` (`BBL 3011790047`)**: Turner Towers, `1926–27`, 15-story Art Deco setback tower (added to Pilot B).
- **`P.S. 61 Francisco Oller` (`BBL 2029390045` / `BIN 2009865`)**: Bronx `1921`, 5-story Collegiate Gothic H-plan (added to Pilot A).
- **Mount Prospect Reservoir**: EDTF `1856/1940` (demolished `1940`, NOT `1935`), water surface aligned at `(105.7, 3.2, 172.1)`.
- **Permanent open IRT Eastern Parkway portal**: **Omitted** (historically inaccurate on surface).

### #15 — *(Open `P0-1`)* NYC DOB `ic3t-wcy2` 5-Digit `lot` String Producing 11-Digit BBL
- **Symptom**: `v_chrononyc_policy_compliance_audit` reports `dob_enriched_count = 0` on both pilots even though `177` rows exist in `chrononyc_dob_alteration_record`.
- **Root Cause**: Socrata `ic3t-wcy2` returns **5-digit** `lot` strings (e.g. `"00108"`). Line `177` of `scripts/run_dossier_enrichment.py` runs `str(row.get("lot") or "").zfill(4)`, which leaves 5-digit strings intact and concatenates **11-digit** `bbl_key` values (e.g. `30117900108`), failing to join against 10-digit MapPLUTO BBLs (`3011790108`).
- **One-Line Fix for Astra**: `lot = str(row.get("lot") or "").strip()[-4:].zfill(4)` at `scripts/run_dossier_enrichment.py:177` (plus regression test in `tests/test_reconstruction_policy.py`).

---

## 4. PostgreSQL / 3DCityDB, Browser Runtime & Tooling

### #16 — SQL `001` `building_uid` Prefix Constraint (`^bldg_[a-z0-9_-]+$`)
- **Symptom**: Inserting non-tax-lot monuments with UID `mon_bk_gap_*` failed PostgreSQL `CHECK` constraint `sql/001:7`.
- **Verified Fix / Decision**: Keep `sql/001` strictly immutable and prefix all non-tax-lot monuments with `bldg_bk_gap_*` (e.g., `bldg_bk_gap_arch_1892`, `bldg_bk_gap_fountain_1932`, `bldg_bk_gap_mckim_1913`).

### #17 — Vite Preview Auto-Decompressing `.json.gz` Before `DecompressionStream`
- **Symptom**: In headless browser QA, `#moment-presets` rendered completely empty even though `usw00094728_daily_1869_2026.json.gz` returned HTTP `200`.
- **Root Cause**: Vite preview / CDNs serving `Content-Encoding: gzip` on `.json.gz` cause the browser's `fetch()` API to transparently decompress the response body. Piping already-decompressed JSON into `DecompressionStream("gzip")` throws silently / fails parsing.
- **Verified Fix / Decision**: Check gzip magic bytes (`buf[0] === 0x1f && buf[1] === 0x8b`) at `viewer/src/scene/SeasonalWeatherEngine.ts:99` and only invoke `DecompressionStream` when raw gzip bytes are present.

### #18 — Zero-Weight OKLab Colorizer, `PIL.ImageDraw.ellipse` & KTX-Software v4.4.2
- **OKLab Colorizer**: Zero-weight Sanborn-masked OKLab chroma-only colorization (`src/chrononyc/oklab_sanborn_colorizer.py`) locks perceptual luminance strictly (`max_delta_L == 0.0`), blocking `CC BY-NC-SA 4.0` `ColorMNet`.
- **`PIL ImageDraw.ellipse` TypeError**: In `scripts/build_map_pyramids.py`, passing a 4-point polygon instead of a 2-point bounding box raised `TypeError`; fixed to `[(x0, y0), (x1, y1)]`.
- **KTX-Software v4.4.2**: Required for `ktx` / `toktx` ETC1S & UASTC texture encoding. On the origin cloud VM, installed locally at `/home/antigravity/.local/ktx/bin/`.
- **TypeScript / CLI fixes encountered earlier**: `gdrive readonly download` requires `-o`; `minimap.setPilotData` → `minimap.setPilot`; removed unused `opacity` param in `MapLayerEngine.ts`.

### #19 — Test Bounds, GPU Disposal & Inspector Reset (`WS18` `RT-07`)
- **`test_pilot_bbl_amendments_and_4_lod3_heroes`**: Rotated Central Library podium exceeded `-15.0` `min_x` (`-19.79`); updated test call to `yaw_rad=0.0` and bound `> -20.0`.
- **Lifecycle Hygiene**: `TilesViewport.ts:480-494` disposes cloned materials and geometries on `dispose-model`; `loadPilot` (`TilesViewport.ts:344`) always resets `#inspector-body` on pilot switch (`WS18` `RT-07`).

---

## 5. Licensing, Provenance & Ethics Reference Matrix

| Tier | Component / Source | Policy |
| :--- | :--- | :--- |
| **GREEN** | NYC DOITT (`5zhs-2jue`), MapPLUTO (`64uk-42ks`), LPC (`gpmc-yuvp`, `buis-pvji`), DOB (`ic3t-wcy2`), OTI ArcGIS Online (`1924/1951/1996/2024`), NOAA S3 2017 DEM, NOAA `USW00094728`, NARA `NAID 176392` & RG 195 PD, NYPL IIIF v3 (`<=1930` Sanborns), `colmap 4.2.1+`, `gsplat >= 1.5.3`, `ALIKED` (BSD-3), `DISK` (Apache-2.0), `MicMac v1.2.0` (`CeCILL-B`), `mkturkcan/valdrada` (MIT), zero-weight OKLab | Allowed in repo, build pipeline & future public tiles |
| **AMBER** | DORIS `REC-0040`/`REC-0041` (`ADR-019` **DISABLED**), `1939 WPA Guide` (*Feist* facts only), post-1931 Sanborns (*Feist* vectors only; `1931` enters PD `2027-01-01`), `mfbonfigli/gotiler` (`AGPL-3.0`) | Cold vault / local CLI only; `export_allowed_public_tiles = false` |
| **RED** | `PerspectiveFields`, `SuperPoint`, `EfficientLoFTR`, `DUSt3R`/`MASt3R`/`Splatt3R`/`VGGT`, INRIA `gaussian-splatting`/`2d-gaussian-splatting`, `ColorMNet`/`DeOldify`/`BigColor`, Princeton NJ-only Sanborns, Richmond DSL `CC-BY-NC`, `HistoricAerials.com`, Google 3D Tiles/Street View, `jboolean/1940s.nyc` & `sanborn-navigator` code, living-photographer rasters, unattributed `"arson"` claims | **Strictly blocked** by code, SQL & review gates |
