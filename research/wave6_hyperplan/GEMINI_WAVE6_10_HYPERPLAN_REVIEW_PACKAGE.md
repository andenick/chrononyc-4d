# GEMINI WAVE 6–10 HYPERPLAN & ADVERSARIAL REVIEW PACKAGE
## ChronoNYC 4D — Hyper-Detailed Maps, Realistic Color & PBR, LoD2/LoD3 Architecture, Deep Archival Extraction & 4D Seasonal Engine

---

## 0. ORCHESTRATOR ACTIVATION HEADER (Copy-Paste Start Prompt for Gemini)

> **ROLE & MANDATE**: You are the **Lead Principal Review & Research Architect** conducting an **independent, adversarial review and 3-wave, 8-agent parallel deep-research fan-out (`WS11`–`WS18`)** on the **ChronoNYC 4D Wave 6–10 Hyperplan**.
>
> **LIVE PUBLIC REPOSITORY TO AUDIT**:
> - GitHub Repository: `https://github.com/andenick/chrononyc-4d` (`main` @ `fc04c02`, public, clean baseline)
> - Raw Wave 6–10 Schemas: `https://raw.githubusercontent.com/andenick/chrononyc-4d/main/research/wave6_hyperplan/schemas/`
> - Locked Wave 1–5 ADRs (`ADR-001`–`ADR-010`): `https://github.com/andenick/chrononyc-4d/blob/main/research/findings/WS10_adrs.json`
> - Current Schema & Pipeline Code: `src/chrononyc/`, `sql/001_chrononyc_4d_lineage_edtf.sql`, `viewer/src/`, `docs/handoff/RECEIPT_20261226_CHRONONYC_4D_CLOUD_VM_SPRINTS1_4.json`
>
> **EXECUTION MODE**:
> 1. Run **Wave 1 (`WS11`, `WS12`, `WS15`, `WS16`)** in **parallel** to live-verify multi-era map/LiDAR pyramids, material-guided colorization model licenses, archival APIs/old books/directories, and non-LOC Sanborn IIIF mirrors + legal boundaries.
> 2. Feed Wave 1 outputs into **Wave 2 (`WS13`, `WS14`, `WS17`)** in **parallel** to engineer LoD2/LoD3 procedural NYC grammars, Interior Mapping & progressive `T3 -> T2 -> T1` refinement pipelines, and the NOAA `USW00094728` + GDD phenology + historical lighting engine.
> 3. Synthesize **all** Waves 1–2 findings in **Wave 3 (`WS18`)**: verify VRAM/FPS/draw-call budgets, resolve conflicts with `ADR-001`–`ADR-010`, assign final verdicts to hypotheses `H9`–`H16` and proposed `ADR-011`–`ADR-020`, answer **every** red-team question `RT-01`–`RT-12`, and emit a Go/No-Go sign-off for Sprints 5–10.
>
> **HARD RULES**:
> - **Zero guessing**: Every API endpoint, dataset ID, Socrata 4x4, IIIF manifest, book volume URL, paper DOI, SPDX license, model weight license, and GPU benchmark must cite a **live, verified primary source URL**. If unconfirmed, mark `"verification_status": "needs_verification"` and state how to verify it.
> - **Preserve `ADR-001`–`ADR-010`**: Do **not** re-introduce blocked Red-tier dependencies (`jinlinyi/PerspectiveFields`, `LightGlue` `SuperPoint` weights, `zju3dv/EfficientLoFTR` `PRL v1.0`, `DUSt3R`/`MASt3R`/`VGGT`/`Splatt3R`, `graphdeco-inria/gaussian-splatting`, `2d-gaussian-splatting`, `nerfstudio==1.1.5`, Google 3D Tiles/Street View, `HistoricAerials.com`, living-photographer rasters, or unattributed `"arson"` labels).
> - **Output contracts**: Return both Markdown reports (`WS11`–`WS18`) and schema-conformant JSON validated against `research/wave6_hyperplan/schemas/*.schema.json` using `python3 scripts/validate_wave6_schemas.py --strict --check-findings <dir>`.

---

## 1. Verified Current Baseline (`chrononyc-4d` Sprints 1–4 @ `fc04c02`)

Before proposing upgrades, Gemini must anchor every recommendation on what is **actually built, running, and tested** in the repository right now:

| Subsystem | Verified Current State (`fc04c02`) | Known Gap Addressed by Wave 6–10 |
| :--- | :--- | :--- |
| **Validation & Tests** | `22/22` strict Wave 1–5 research checks (`scripts/validate_research.py --strict --status`); `13/13` `pytest` pass (`0.87s`) | Wave 6–10 adds 5 Draft 2020-12 schemas + `validate_wave6_schemas.py` |
| **3D Geodesy (`PROJ`)** | `us_noaa_g2018u0.tif` (`16 MB` GEOID18) verified: `-31.409 m` undulation (Charlotte St), `-31.856 m` (35 Eastern Pkwy); `cs2cs EPSG:2263+6360 EPSG:4978` | Ground mesh is still flat `y=0` in local ENU; no 1-ft bare-earth DEM or historical cut/fill terrain deltas |
| **Spatio-Temporal DB** | Docker `chrononyc_3dcitydb_v5` (`3dcitydb/3dcitydb-pg:16-3.4-5.2.0` on `127.0.0.1:5439`); `681` live buildings, `6` curated historical states, `3` parcel lineage edges | Needs companion `sql/002_chrononyc_4d_hyperdetail_seasonal.sql` for architectural traits, claims, color provenance, phenology, and weather |
| **Pilot Zone A (Bronx)** | Blocks `2965–2978` (showcase `2966, 2967, 2977`): `593` Socrata buildings (`136` showcase), `583` MapPLUTO rows, `183` `.glb` meshes (`645.7 KB`) | Flat-colored polygons; no recessed windows, fire escapes, stoops, cornices, PBR maps, or interior parallax |
| **Pilot Zone B (Brooklyn)** | Blocks `1171, 1172, 1179, 1183, 1184` (showcase `1172, 1183`): `88` Socrata buildings (`37` showcase), `71` MapPLUTO rows, `91` `.glb` meshes (`813.9 KB`) | Iconic Central Library, Arch, Reservoir, and Turner Towers need LoD3 hero geometry, limestone PBR, and historic ridge grading |
| **Underlying Maps** | `8` stitched `768×768` PNGs (`9/9` tiles each at `z=17`) via keyless NYC OTI ArcGIS Online (`org yG5s3afENB5iO9fj`: `Ortho_1924_Mosaic`, `NYC_Orthos_1951`, `Ortho_1996_Mosaic`, `NYC_Orthos_2024`) | Low street-level zoom resolution (`z=17`); `1924`/`1951` are monochrome B&W; no draped Allmaps IIIF atlases or procedural pavement engine |
| **Sanborn Atlases** | `www.loc.gov/collections/sanborn-maps/` timed out (`18s`) then returned HTTP `520` for both boroughs (`0` PD sheets retained) | Must identify resilient IIIF mirrors (NYPL, Princeton, Rumsey, Internet Archive, Allmaps) and fallback strategy |
| **Web Viewer (`viewer/`)** | Vite `8.4.6` + TS `5.9.3` + Three.js `0.188.0` + `3d-tiles-renderer@0.5.5` + `@sparkjsdev/spark@2.5.0` + `maplibre-gl@6.23.1`; `r2_dist/` = `2.3 MB`; `viewer/dist/` = `16 MB`; `0` console errors | Uses `ShaderMaterial` flat tints + single-year 1D slider; needs `MeshStandardMaterial` PBR, `MapLayerEngine.ts`, seasonal/diurnal 3-axis time, and dynamic weather/sky |
| **Wave 5 Labs (`web/`)** | `chrononyc_hitl_pose_studio.html`, `chrononyc_projective_shader_lab.html`, `prospect_heights_4d_time_machine.html` | Keep untouched as interactive sandboxes; promote validated shader & pose modules into `viewer/src/` |

> **Delivery & Privacy Boundary**: Code lives on public GitHub (`https://github.com/andenick/chrononyc-4d`). Heavy raw datasets (`>64 MB`) and Amber municipal rasters stay strictly off git and off Google Drive sync (`vault/` on `hamtaro`). Do not deploy Cloudflare Pages/R2 until Sprint 5+ review sign-off.

---

## 2. Focused Dual Pilot Scope & Expanded Temporal Keyframes

We are deliberately **deepening our two existing pilot districts to museum-grade fidelity** before expanding to additional NYC blocks.

### 2.1 Pilot Zone A — South Bronx: Charlotte Street & Crotona Park East (`1893–2026`)
- **Spatial Core**: Bronx Tax Blocks `2965–2978` (showcase: `2966`, `2967`, `2977`), bounded by Crotona Park East, Boston Road, Seabury Place, and East 170th / Jennings St.
- **Expanded Keyframes**: `1893` (rural-to-suburban annex/Crotona Park layout), `1915` (pre-WWI trolley & tenement buildout), `1924` (first aerial baseline), `1940` (WPA baseline), `1951` (peak pre-fire density), `1968` (pre-fire dense fabric post-Cross Bronx Expressway), `1977-10-05` (Carter walk, NARA `NAID 176392`), `1980` (hollow shells, cleared lots, People's Convention), `1986` (`HUD-3954` Charlotte Gardens raised-ranch rebuilding), `1996` (full ranch neighborhood + vacant lots), `2026` (modern infill).
- **Mandatory Landmarks & Anchors**: Crotona Park & Indian Lake (water freeze/thaw & tree canopy), Boston Road surface trolley corridor (pre-mid-century rails/Belgian block → asphalt), `1500 Boston Road` (`BIN 2010278`, curved corner block `2966`), `1565 Charlotte Street` (curated transition chain), P.S. 61 (`Charlotte St`), and Charlotte Gardens `24×48 ft` raised-ranch parcels.

### 2.2 Pilot Zone B — Brooklyn: Grand Army Plaza / Mount Prospect Ridge / 35 Eastern Parkway (`1856–2026`)
- **Spatial Core**: Brooklyn Tax Blocks `1171`, `1172`, `1179`, `1183`, `1184` (showcase: `1172`, `1183`), covering Grand Army Plaza oval, Flatbush Ave/Eastern Pkwy/Vanderbilt Ave junction, Mt. Prospect Park, and Prospect Heights edge.
- **Expanded Keyframes**: `1856` (Mount Prospect Reservoir & pre-park ridge), `1874` (Olmsted & Vaux Eastern Parkway triple-allée opening), `1892` (Soldiers' & Sailors' Memorial Arch dedication), `1910` (rowhouse & Beaux-Arts buildout), `1924` (aerial with intact reservoir basin), `1935` (reservoir decommissioning & grading), `1941-02-01` (Central Library opening), `1951` (post-war full library + plaza), `1977` (urban disinvestment/lighting era), `1996` (color aerial baseline), `2026` (modern restored plaza & library).
- **Mandatory Landmarks & Anchors**: Mount Prospect Reservoir & Standpipe Tower (massive terrain cut/fill delta!), Soldiers' & Sailors' Memorial Arch (granite + bronze quadriga), Bailey Fountain (`1932`, seasonal water plume), Olmsted triple-allée Eastern Parkway (elm/London plane canopy history), Brooklyn Public Library Central Library (curved Indiana limestone façade, gilded bronze portal), `35` / `125` / `135` Eastern Parkway (Turner Towers Art Deco limestone/brick), and Prospect Heights brownstone/limestone rowhouse rows.

---

## 3. The 6-Pillar Technical Hyperplan Blueprint

### Pillar 1 (`WS11`) — Hyper-Detailed Multi-Era Underlying Map & 3D Terrain Engine
**Goal**: Eliminate the flat, low-res `z=17` ground sheet and replace it with a **true 3D, multi-zoom, GPU-composited terrain and map engine** that lets users inspect crisp ground surfaces at sidewalk eye level in *any* era.

1. **Bare-Earth 3D Terrain + Historical Cut/Fill Deltas**:
   - Base DEM: NYC 2017 1-ft LiDAR bare-earth DEM (`7sc8-jtbz`, `needs_verification` of direct clipped GeoTIFF/LAZ fetch endpoint for the two pilot bounding boxes vs. `vault/` bulk pull), projected `EPSG:2263+6360 -> EPSG:4978` via `us_noaa_g2018u0.tif` (`GEOID18`).
   - Temporal Terrain Delta Meshes (`terrain_deltas` in `map_era_layer_manifest.schema.json`):
     - `td_bk_mt_prospect_reservoir_1856_1935`: Raised earthen embankment + sunken rectangular water basin replaced by flat park lawn post-1935.
     - `td_bk_eastern_pkwy_subway_cut_1915_2026`: Portal/grade transitions where applicable (`needs_verification` against 1915–1920 IRT Eastern Pkwy engineering plates).
     - `td_bx_charlotte_rubble_grading_1975_1985`: Undulating debris mounds/cellar depressions transitioning to graded `HUD-3954` suburban lawns.
   - Exported as compact quantized-mesh or displaced glTF terrain tiles (`< 1.5 MB` per pilot).
2. **`MapLayerEngine.ts` Composable GPU Ground Shader** (4 layer classes + interactive inspection):
   - **Class A — Multi-Zoom Aerial Ortho Pyramids (`z=17..20`)**: Audit *every* available historical year inside NYC OTI ArcGIS Online (`org yG5s3afENB5iO9fj` — check `1924`, `1951`, `1996`, `2004`, `2006`, `2008`, `2010`, `2012`, `2014`, `2016`, `2018`, `2020`, `2022`, `2024`, plus exact max zoom per service!) and unwatermarked **USGS EarthExplorer** (`1954`, `1966`, `1974`, `1980`). Encode pyramids as `KTX2 ETC1S` / `WebP` tile bundles served via R2 HTTP 206.
   - **Class B — Allmaps IIIF Warped Historical Atlases**: Non-destructive live warping or cached low-zoom overlays for **Sanborn (`<=1930` PD; `1931` enters US PD on `2027-01-01`!)**, **Bromley**, **Hyde (Brooklyn)**, **Robinson**, and **Viele (`1865`/`1874`)** water/topography maps. Zero raster duplication where Allmaps W3C Georeference Annotations exist.
   - **Class C — Procedural Vector Streetscape Splatmap Engine**: Solves blurry street-level pixels in `1856–1974` eras! Vector polygons (streetbeds, sidewalks, medians, trolley right-of-way, building lots, courtyards, park lawns, bridle paths) rasterized to a compact mask/PMTiles texture drive crisp world-space PBR tiling materials:
     - `1856–1899`: crushed macadam, Belgian block cobble, granite curb, bluestone sidewalk flags, packed earth paths, embedded steel streetcar tracks.
     - `1900–1949`: sheet asphalt + worn Belgian block strips along trolley corridors, scored concrete/bluestone flags.
     - `1950–1986`: cracked asphalt, crosswalk thermoplastic paint, concrete slabs, chain-link perimeter strips, rubble/crushed-brick vacant-lot splats.
     - `1987–2026`: resurfaced asphalt, modern ADA tactile curb ramps, bike lanes (Grand Army Plaza), asphaltic/concrete paving.
   - **Class D — Policy, Risk & Demographic Overlays**: Official Census/NHGIS tract choropleths, FDNY station/company closure radii (`1974–1976`), and **public-domain NARA `RG 195` (1938 HOLC) scans** re-digitized cleanly in-house (do **not** use Richmond DSL Mapping Inequality `CC-BY-NC` GeoJSON on public R2 tiles!).
   - **Compositor UX**: Smooth alpha crossfade, **draggable split-screen swipe**, **circular spotlight lens** (reveal 1924 Reservoir or 1951 Bronx tenements beneath 2026), and terrain height-exaggeration slider.

---

### Pillar 2 (`WS12`) — Historically Grounded Photorealistic Colorization & PBR Material Physics
**Goal**: Render *everything* in cohesive, museum-honest **realistic color**—never arbitrary cartoon saturation or opaque AI hallucinations.

1. **`C1`–`C4` Chromatic Provenance Scale** (parallel to `ADR-008`'s `T1`–`T4` geometry tiers):
   - **`C1` Direct Color Evidence**: Native color aerial (`1996–2024`), Kodachrome/Ektachrome PD slide (e.g., EPA DOCUMERICA / Carter Oct 5, 1977 `NAID 176392`), or extant surviving material sampled on-site / calibrated swatch.
   - **`C2` Documented Textual / Swatch Spec**: Primary building spec, LPC designation report color description (e.g., "buff-colored Roman brick with Indiana limestone trim"), *Real Estate Record*, or cataloged historic paint chart.
   - **`C3` Material-Guided Colorized**: B&W archival aerial or facade plate colorized *conditioned strictly on* Sanborn construction material codes (`pink=brick`, `yellow=wood frame`, `blue=stone`, `gray=fireproof/concrete`, `green=park`) + era palette priors.
   - **`C4` Typological Palette Inference**: Inferred period neighborhood palette (e.g., dark olive-brown trim, oxidized copper green, red-brown Hudson River brick) where zero color record survives.
2. **Instant Viewer Toggles**:
   - **Archival B&W ↔ Realistic Color** crossfade slider (honest transparency!).
   - **`C1`–`C4` Color Provenance Lens** (separate toggle from `T1`–`T4` geometry lens so scholars can audit color confidence per surface).
3. **Archival Colorization Model Audit (`WS12` Must Live-Verify Licenses)**:
   - Audit **`DDColor`** (Apache-2.0 — verify *exact* model weights license on Hugging Face/ModelScope!), **`DeOldify`** (MIT — verify checkpoint license & non-hallucination stability across tiled aerials), and **`ColorMNet` / `BigColor` / `InstColorization`** (check NC restrictions!).
   - Specify **tiled overlap blending + Lab-space chroma-only transfer** (keeping archival luminance `L*` untouched so zero fake windows/buildings are invented during colorization!) conditioned on Sanborn + NYC Parks land-cover masks.
4. **Three.js PBR Rendering Upgrade**:
   - Replace flat `ShaderMaterial` in `viewer/src/scene/TilesViewport.ts` with **`THREE.MeshStandardMaterial` extended via `onBeforeCompile`** (retaining two-pass historical depth-occluded projective photo blending, `T1`–`T4` / `C1`–`C4` lens mix, soot/patina, and wet/snow weather masks!).
   - Shared trim/material **KTX2 (`ETC1S` albedo, `UASTC` normal/ORM)** atlases (`albedo`, `roughness`, `metallic`, `normal`, `AO`):
     - Hudson River red brick, Bronx buff/ochre tapestry brick, Flemish/common bond mortar, Newark/Belleville brownstone, Indiana limestone, glazed terracotta, pressed galvanized tin cornice (painted & weathered), slate/tar-and-gravel roofs, oxidized bronze/copper, weathered plywood/tin board-ups, crushed brick rubble.
   - **Physical Lighting**: `PMREM` sky environment map (dynamic atmospheric scattering), `ACESFilmicToneMapping`, PCF soft shadow maps, subtle contact/AO darkening, linear-workflow color management.

---

### Pillar 3 (`WS13` & `WS14`) — Hyper-Detailed LoD2/LoD3 Building Engine & Progressive Temporal Evolution
**Goal**: Upgrade every building across both pilots from extruded blocks to **architecturally expressive NYC structures** with recessed windows, fire escapes, cornices, stoops, storefronts, roof clutter, soot/aging, and an automated pipeline that keeps getting sharper over time.

1. **6 Parametric NYC Architectural Typology Grammars (`WS13`)**:
   - **Grammar 1 — Old-Law Tenement (`1879–1901`)**: `25×85–100 ft` dumbbell/narrow airshaft plan, `5–6` stories, pressed-tin bracketed cornice, rusticated brownstone ground story, cast-iron storefronts on avenues (Boston Rd / Flatbush Ave), `2-over-2` wood double-hung sash, front wrought-iron fire escapes.
   - **Grammar 2 — New-Law Tenement & Courtyard Apartment (`1901–1929`)**: Wide `50–100 ft` corner/courtyard U/H plans (matching South Bronx blocks `2966–2977`), tapestry/ochre brick, limestone beltcourses & keystoned lintels, `1-over-1` or `6-over-6` sash, parapet walls, rooftop bulkheads, skylights, brick chimneys, cedar water towers on steel trestles (for `6+` stories / tanks).
   - **Grammar 3 — Prospect Heights Brownstone / Limestone Rowhouse (`1870–1910`)**: High or box stoops with cast-iron balustrades, bay/angled oriels, deep bracketed cornices, parlor-floor tall French/double-hung sash, rusticated English basement, rear wooden/iron porches.
   - **Grammar 4 — Grand 1920s–30s Elevator Apartment (`35/125/135 Eastern Pkwy`)**: `12–16` stories, setbacks, Art Deco / Neo-Classical terracotta crowns, recessed lobby marquees, steel casement/multi-pane sash, rooftop elevator penthouses & twin water towers.
   - **Grammar 5 — South Bronx Crisis / Ruin / Charlotte Gardens Infill (`1968–2026`)**:
     - *Damaged/Ruin Shells*: Real **punched-window hollow `0.40 m` brick perimeters** (sky visible straight through broken bays!), charred upper-lintel soot plumes, sagging/collapsed jagged parapets, tin/plywood board-up ratios per building, interior brick/timber rubble mounds.
     - *Newly Exposed Party-Wall Scars*: When adjacent row/tenement building `A` is demolished while `B` survives, automatically expose **ghost chimney flues, plaster outlines, tarred waterproof patches, and painted brick ad-wall textures** on `B`'s formerly blind party wall!
     - *Charlotte Gardens Raised Ranches (`1984–1986`)*: Exact `HUD-3954` `24×48 ft` footprint, pitched gable asphalt-shingle roof, vinyl siding variants, recessed garage/basement door, chain-link/picket lot fences, front lawn setback.
   - **Grammar 6 — 4 Bespoke Hero LoD3 Landmarks (`Blender` / `Python glTF` clean-room)**:
     1. **Brooklyn Public Library Central Library (`1941`)** — curved Flatbush/Eastern Pkwy concave wing, stepped podium, 15 bronze-framed relief portals, carved gilded screen, vertical fluted limestone piers.
     2. **Soldiers' & Sailors' Memorial Arch (`1892`)** — granite triumphal arch, vaulted coffered barrel opening, stepped attic, bronze quadriga & side sculptural plinth silhouettes (`T1`–`T2` HABS/HAER-verified dimensions where PD!).
     3. **Mount Prospect Reservoir & Standpipe Tower (`1856–1935`)** — trapezoidal riprap/masonry embankment, iron perimeter fence, water basin plane, octagonal/cylindrical brick & stone water tower.
     4. **P.S. 61 (`1550 Crotona Park East`, Bronx)** — Collegiate Gothic brick/limestone wings, gabled slate roofs, tall multi-pane classroom bays (`needs_verification` of exact build year & LPC/archival plates).
2. **Real Fenestration, Interior Mapping & Instancing Budget**:
   - Real inset window jambs (`0.12–0.22 m` reveal depth) + separate mullion/sill/lintel trim geometry on foreground LoD2.5/3 meshes.
   - **Parallax Interior Mapping Shader** (1 quad per window bay or shader grid on atlas): fakes 3D furnished rooms (warm parlors, hallway transoms, retail shelves, gutted black cavities on ruins) with zero extra interior polygons and dynamic night lighting!
   - **`EXT_mesh_gpu_instancing` / `THREE.InstancedMesh`**: Reuse shared fire-escape flights, water towers, chimneys, stoops, street lamps, hydrants, striped awnings, and trees to stay under draw-call budgets.
3. **Continuous Temporal Aging & Closed-Loop Progressive Refinement (`WS14`)**:
   - Continuous GPU uniforms interpolated from `t = year`: brick/mortar patina age, roof tar fade, upper-lintel soot intensity, board-up ratio, paint fade, renovation reset (`year_altered`).
   - Companion PostgreSQL schema `sql/002_chrononyc_4d_hyperdetail_seasonal.sql`: stores architectural grammar assignments, per-building claims, material/color provenance (`C1`–`C4`), weather cache, and phenology profiles while preserving `001`'s `chk_public_export_firewall` and `chk_bounded_valid_range`.
   - **Incremental Leaf-Tile Rebuild Pipeline**: When a new archival photo, LPC PDF fact, or HITL 4-point alignment promotes a building surface from `T3 -> T2 -> T1` (or `C4 -> C2 -> C1`), compute a SHA-256 content hash per `building_uid` and recompile *only* the affected `.glb` leaf tile + parent bounding-volume metadata (`tileset.json` untouched elsewhere). Track citywide/pilot **Detail Readiness Score** (`%` buildings with verified stories, facade material, color tier `<= C2`, window grammar, and 6-DoF photo coverage).

---

### Pillar 4 (`WS15` & `WS16`) — Exhaustive Archival Records, Old Books, Directories & Visual Extraction
**Goal**: Extract *every legal, factual drop of architectural, visual, material, signage, landscape, and policy detail* from municipal APIs, digitized books, city directories, newspapers, and resilient photo/map archives—strictly inside `ADR-009`.

| Source Class | Specific Target (`WS15`/`WS16` Must Live-Verify URLs, APIs & Licenses) | Extractable High-Value Data | Firewall Status |
| :--- | :--- | :--- | :--- |
| **Municipal APIs** | **NYC DOB** Job Filings / Permits / Certificates of Occupancy (`ic3t-wcy2`, `rbx6-tga4`, `bs8b-p36w` — verify live 4x4s!), **HPD** Registrations/Violations, **ACRIS** Deeds/Foreclosures, **NYC Parks Forestry Street Trees** (`hn5i-inap`), **LPC** Map/Reports | Alteration dates, stories, structural class, storefront conversions, ownership/foreclosure timelines, exact tree species/DBH/planting sites, landmark stone/brick colors | Green (`open_gov_terms`) |
| **LPC Designation Reports** | *Prospect Heights Historic District* (2009), *Grand Army Plaza* / *Central Library* (1997) / *Soldiers' & Sailors' Arch*, *Park Slope* edge, Bronx landmarks near Crotona Park | **Goldmine** of per-building architect, build year, exact facade brick/brownstone/limestone colors, cornice style, stoop removals, alterations, bays | Audit PDF reuse (`open_gov_terms` facts; extract JSON, cite PDF URL) |
| **Old Books & Trade Journals** | *Real Estate Record & Builders' Guide* (`1868–1922`, Columbia Univ. PD), *Annual Reports of the Brooklyn Park Commissioners* (`1861–1898`, PD), *Report of the Brooklyn Water Works / Board of Water Supply* (Mount Prospect), *King's Handbook of New York City* (`1892`, PD), *WPA Guide to New York City* (`1939`, PD — verify copyright renewal!), *I.N. Phelps Stokes Iconography* (verify PD status) | Permit filings with material/cost/architect before DOB digital era, Olmsted/Vaux tree species lists, exact reservoir engineering slopes/fencing, neighborhood character | Green (`<=1930` PD; verify `1939` WPA renewal status!) |
| **City Directories** | *Trow's* (NYC/Bronx) & *Lain's / Upington's* (Brooklyn) directories (`<=1930` PD on Internet Archive / NYPL Digital / HathiTrust) | Ground-floor storefront tenant names, trades (bakery, pharmacy, tailor, saloon, theater), authentic period painted awning/transom signage! | Green (`<=1930` PD) |
| **Historical Newspapers** | *Brooklyn Daily Eagle* (`1841–1955`, BPL/Newspapers.com? — verify PD/CC0 vs ToS!), *Bronx Home News*, *New York Tribune* (Chronicling America `<=1928` PD), *NYT* API (facts only, no redistribution) | Openings, cornice fires, facade renovations, snowstorms (1888 Blizzard, 1947 Blizzard), streetcar openings/removals, **official-source-only** policy events | Mixed — Chronicling America Green; post-1930 *Feist* facts only |
| **Policy & Crisis Records** | **FDNY** / **RAND** fire company closure reports (`1974–1976`), **HUD-3954** (`1984`, Charlotte Gardens specs), **NHGIS** Census Tract housing/vacancy (`1940–2020`), **NARA `RG 195`** HOLC (`1938` PD scans — re-digitize directly!) | Vacancy rates (drives night window illumination!), exact `HUD-3954` house specs, fire station response shifts (**ZERO unattributed `"arson"` tags!**) | Green (federal PD) — block Richmond `CC-BY-NC` |
| **Resilient Sanborn & Map Mirrors** | **NYPL Digital Collections** IIIF, **Princeton University Library** Maps, **David Rumsey Map Collection**, **Internet Archive**, **Allmaps** API, **Library of Congress** (retry when HTTP `520` clears) | Bypass `www.loc.gov` HTTP `520` throttling; `<=1930` PD raster draping (`1931` unlocks `2027-01-01`!); post-1931 *Feist* factual vector-only (`stories`, `material`, `footprints`, `use`) | Strict `1931` cutoff (`2027-01-01`) |
| **Visual Archives** | **NARA** (`NAID 176392`, EPA DOCUMERICA `542493`), **LOC `HABS`/`HAER`/`HALS`** (measured drawings & large-format photos of Grand Army Plaza / Arch / Library!), **NYPL** PD/CC0 street scenes, **USGS** `1954/1966/1974/1980` aerials | True `T1`/`C1` facade textures, measured architectural dimensions, rooftop details, authentic street lamps & awnings | Green (`PD`/`CC0`) |
| **Offline Amber DORIS *Feist* Audit** | `REC-0040` (`1939–41`) & `REC-0041` (`1980s`) municipal tax photos (strictly offline in `hamtaro` `vault/doris_amber`) | Legal question for `WS16`: May local offline CV extract **non-expressive factual integers/enums** (`window_bay_count`, `stoop_present`, `awning_present`, `cornice_type`, `fire_escape_present`, `boardup_bool`) into JSON **with zero pixels/crops exported and zero public raster redistribution**? | **Amber — requires `WS16` legal ruling before executing!** |

---

### Pillar 5 (`WS17`) — 4D Seasonal Fluctuation, Historical Weather, Urban Phenology & Diurnal Lighting
**Goal**: Turn ChronoNYC 4D from a timeless static diorama into a **living historical world** where **exact date, season, historic storm, foliage, water, and period street lighting** transform both boroughs accurately.

1. **3-Axis Spatio-Temporal Clock**: `t = (year, day_of_year, solar_hour)` + **one-click Historical Moment Presets**:
   - `1888-03-13 09:00 EST` — Great Blizzard of 1888 (Mount Prospect Reservoir deep snowdrifts, coal smoke plumes, bare elms).
   - `1924-06-15 14:00 EDT` — Peak Summer Pre-Library Plaza (full canopy, open reservoir water, striped awnings, bright June sun).
   - `1941-02-01 12:00 EST` — Central Library Opening Day (crisp winter bare oaks, cold pale sun, pristine new limestone).
   - `1977-07-13 21:34 EDT` — NYC Blackout Night (optional dramatic preset: dark grid transitioning from sodium orange!).
   - `1977-10-05 11:30 EDT` — Carter Charlotte St Walk (`NAID 176392` exact solar angle & NOAA weather!).
   - `1996-10-20 15:30 EDT` — Peak Autumn Charlotte Gardens & Eastern Pkwy foliage.
2. **Real Historical Weather Spine (`USW00094728`)**:
   - **NOAA NCEI GHCN-Daily Central Park Observatory (`USW00094728`, `1869–2026`, federal PD)** — compact JSON/Parquet rollup driving:
     - World-space **upward-normal snow accumulation** (`snwd_mm` / `snow_mm`) on roofs, cornices, window sills, stoop steps, lawns, and plowed streetbank mounds.
     - **Rain / wetness shader** (`prcp_mm`): lowers asphalt/cobble/roof roughness (`0.85 -> 0.12`), creates puddle mirror reflections, darkens brick/brownstone albedo.
     - **Atmospheric haze / turbidity** (coal-smoke winter era bias pre-1960 vs. cleaner post-1970 air + winter chimney steam plumes!).
3. **Botanical Urban Phenology (GDD-Driven Trees & Parks)**:
   - Anchor modern tree inventory to **NYC Parks Forestry (`hn5i-inap`)** and historical planting palettes to **Olmsted & Vaux Brooklyn Park Commissioners Reports** (American Elm, London Plane, Pin Oak, Red Maple, Gingko, Norway Maple, Honey Locust).
   - Growing Degree Days (`GDD`, base `10°C`) from `USW00094728` temperatures compute exact **winter bare branch skeletons → spring budburst/flower → lush summer canopy → species-specific autumn peak RGB (`#c2410c` / `#eab308` / `#991b1b`) → fallen leaf litter decals**.
   - **Seasonal Micro-Props**: Retractable striped summer awnings (`May–Sep`), winter chimney steam (`< 4°C`), curb snowbanks (`snwd > 50 mm`), Bailey Fountain water plume (`Apr–Oct`, dry/tarped winter), Crotona Indian Lake & Mount Prospect Reservoir freeze/ice sheet (`<= 0°C` sustained).
4. **Solar Ephemeris & 6-Era NYC Street Lighting Evolution**:
   - Exact **NOAA Solar Position** (`azimuth`, `elevation`) for `(40.8357°N, 73.8935°W)` and `(40.6735°N, 73.9685°W)` — authentic building shadows and golden-hour facades!
   - **Period Streetlights** (lamps + emissive night halos): Gas mantle (`~1856–1905`, `2100K` soft amber) → Carbon arc (`1880s–1910s`, `4500K` crisp blue-white) → Incandescent tungsten (`1910s–1950s`, `2700K`) → Mercury vapor (`1950s–1970s`, `4000K` cool teal-white) → High-Pressure Sodium (`HPS`, `1970s–2013`, iconic `2100K` NYC orange glow!) → LED cobrahead (`2014–2026`, `3000K–4000K`).
   - **Census/Vacancy-Weighted Night Window Glow**: Interior Mapping room emissive density scales automatically down for documented `1974–1982` high-vacancy Bronx blocks and completely off (`0.0`) on ruined/boarded bays!

---

### Pillar 6 (`WS18`) — Performance Budgets, Compute Planes & Sprints 5–10 Roadmap
**Target Hardware Budgets (Per Active Pilot Slice)**:
- Desktop (`RTX / M-series / modern iGPU`): `60 FPS` @ `1440p`; **peak VRAM `< 600 MB`**; **draw calls `< 250`** (via `InstancedMesh` + merged KTX2 trim atlases).
- Mobile (`modern iOS/Android WebGL2`): `30+ FPS` @ `1080p`; **VRAM `< 250 MB`**; automatic lower LOD/shadow/interior-mapping tier.
- **Cloudflare Pages Static Bundle**: `<= 25 MiB` (viewer JS/CSS/WASM). **Cloudflare R2 Per-Pilot Payload**: target `<= 45 MB` total (`KTX2` orthos + LoD2.5/3 `.glb` + terrain + weather rollup), loaded progressively via HTTP 206 byte-range requests.

**Dual-Plane Compute Split & Proposed Sprints 5–10**:
| Sprint | Plane | Scope | Exit Stage Gate |
| :--- | :--- | :--- | :--- |
| **Sprint 5** | Cloud VM (CPU) | Apply `sql/002_chrononyc_4d_hyperdetail_seasonal.sql`; ingest `USW00094728` weather, `hn5i-inap` trees, `DOB`/`HPD`/`ACRIS`, LPC reports, & resilient Sanborn/HABS catalogs | Populated `002` DB + validated `archival_knowledge_extraction` JSONs (`0` firewall errors) |
| **Sprint 6** | Hybrid (`Cloud VM` + `hamtaro` vault) | Build 3D LiDAR terrain + cut/fill deltas (`Reservoir`, `Charlotte rubble`); multi-zoom `z=17..20` ortho pyramids; `MapLayerEngine.ts` (swipe/lens + procedural streetscape splatmap) | Sidewalk-zoom crisp ground + working swipe lens across `1924/1951/1996/2024` |
| **Sprint 7** | `hamtaro` RTX 5090 + Cloud VM | Material-guided aerial/plate colorization (`Lab` chroma transfer, `C1`–`C4` masks); KTX2 `ETC1S`/`UASTC` PBR atlases; `MeshStandardMaterial` + `onBeforeCompile` upgrade | B&W ↔ Color toggle + `C1`–`C4` lens live; `0` fake-geometry artifacts |
| **Sprint 8** | Hybrid (Blender/Python) | 6 NYC typology grammars + recessed fenestration + Interior Mapping + party-wall scars + 4 hero LoD3 landmarks (`Central Library`, `Arch`, `Reservoir`, `P.S. 61`) | `< 250` draw calls, `< 600 MB` VRAM, `60 FPS` desktop check |
| **Sprint 9** | Cloud VM (CPU) | 3-axis clock `(year, day, hour)`, NOAA weather snow/rain/fog, GDD tree phenology, lake freeze, 6-era street lamps, vacancy-weighted night windows, micro-props | All 6 historical moment presets verified visually in headless browser |
| **Sprint 10** | Hybrid | Incremental `T3->T2->T1` rebuild daemon + Detail Readiness Score HUD + optional `hamtaro` `gsplat`/`SPZ` hero plug-in + full Cloudflare Pages/R2 staging audit | Full regression (`validate_research` + `validate_wave6_schemas` + `pytest` + browser QA) |

---

## 4. Falsifiable Architectural Hypotheses (`H9`–`H16`)

Gemini must mark each hypothesis **`VALIDATED`**, **`REFINED`**, **`REFUTED`**, or **`INCONCLUSIVE`** with live evidence URLs:

- **`H9` — Hybrid Multi-Zoom Aerial + Procedural Vector Streetscape Ground**: Combining `z=17..20` historical aerials with world-space procedural PBR vector splatmaps eliminates blurry street-level ground artifacts across `1856–1974` eras while staying under `<= 25 MB` R2 payload per pilot.
- **`H10` — Sanborn-Conditioned Lab Chroma-Only Colorization (`C1`–`C4`)**: Restricting neural colorization strictly to `a*b*` chrominance channels guided by Sanborn/land-cover priors achieves realistic period color with zero hallucinated geometry vs. unconstrained end-to-end colorization.
- **`H11` — Procedural LoD2.5 Grammars + Parallax Interior Mapping**: Combining 6 parametric NYC grammars, instanced ornaments (`EXT_mesh_gpu_instancing`), and shader-based Interior Mapping delivers crisp multi-story window depth across ~700 buildings at `60 FPS` desktop / `< 600 MB` VRAM without unique baked meshes per building.
- **`H12` — Automated Archival Extraction (`LPC` + *Real Estate Record* + `DOB`)**: Structured LLM/OCR extraction over LPC designation PDFs, PD *Real Estate Record* scans (`1868–1922`), and NYC DOB APIs yields `>= 85%` factual precision on build year, stories, facade material, and cornice type per pilot building.
- **`H13` — Resilient Non-LOC Sanborn IIIF Coverage**: NYPL, Princeton, David Rumsey, Internet Archive, and Allmaps collectively supply accessible `<=1930` PD Sanborn/Bromley/Hyde plates covering 100% of both pilot zones without depending on `www.loc.gov` API uptime.
- **`H14` — Offline Amber DORIS *Feist* Factual Trait Extraction**: Extracting strictly non-expressive factual attributes (`bay_count`, `stoop_bool`, `fire_escape_bool`, `boardup_ratio`) offline on `hamtaro` from municipal tax photos while exporting zero pixels/embeddings satisfies US copyright (*Feist*, `499 U.S. 340`) and DORIS terms (`needs_verification` by legal review / terms text!).
- **`H15` — NOAA `USW00094728` + GDD Urban Phenology Coupling**: Driving snow depth, rainfall wetness, solar angle, and species-specific GDD leaf curves from Central Park Observatory (`1869–2026`) produces historically accurate seasonal states across all 6 curated moments within a `< 5 MB` client bundle.
- **`H16` — Content-Hashed Incremental Leaf-Tile Compilation**: Recompiling only SHA-256-dirty `building_uid` `.glb` leaf tiles on post-ingestion evidence updates takes `< 5 s` per building and prevents full tileset churn across Cloudflare R2 caches.

---

## 5. Proposed ADRs (`ADR-011`–`ADR-020`) for Gemini Scoring

Score each ADR (`accept` / `amend` / `reject` / `defer`) with a `1..5` weighted check and preserve `ADR-001`–`ADR-010`:

- **`ADR-011`**: 2017 1-ft LiDAR DEM (`EPSG:2263+6360 -> EPSG:4978` `GEOID18`) + Era-Keyed Cut/Fill Terrain Delta Meshes (Reservoir, Rubble, Grading).
- **`ADR-012`**: `MapLayerEngine.ts` 4-Class GPU Ground Compositor (Aerial Pyramids + Allmaps IIIF + Procedural Vector Streetscape Splatmap + PD-only Policy Overlays).
- **`ADR-013`**: `C1`–`C4` Chromatic Provenance Scale + Instant `Archival B&W <-> Realistic Color` Crossfade + Material-Guided `Lab` Chroma-Only Colorization.
- **`ADR-014`**: Three.js `MeshStandardMaterial` + `onBeforeCompile` PBR Upgrade (replacing flat `ShaderMaterial`) with KTX2 `ETC1S`/`UASTC` Trim Atlases & `ACESFilmicToneMapping`.
- **`ADR-015`**: 6 Parametric NYC Architectural Grammars + 4 Bespoke Hero LoD3 Landmarks + Real Punched-Window Ruins & Auto-Exposed Party-Wall Scars.
- **`ADR-016`**: Parallax Interior Mapping Shader + `EXT_mesh_gpu_instancing` Ornament Reuse for `< 250` Draw Calls / `< 600 MB` VRAM.
- **`ADR-017`**: `sql/002_chrononyc_4d_hyperdetail_seasonal.sql` Companion Schema + Closed-Loop SHA-256 Incremental Leaf-Tile Recompiler & Detail Readiness Score.
- **`ADR-018`**: Multi-Source Archival Extraction Stack (`DOB`/`HPD`/`ACRIS`/`LPC`/`hn5i-inap` + PD Books/Directories + Chronicling America + Resilient Non-LOC Sanborn IIIF) with Official-Source-Only Policy Guardrail.
- **`ADR-019`**: Strict *Feist* Integer/Enum-Only Policy for Offline Amber DORIS Feature Extraction (Default: **Disabled** until `WS16` verifies live NYCMA terms!).
- **`ADR-020`**: 3-Axis Clock `(year, day_of_year, solar_hour)` Driven by NOAA `USW00094728`, GDD Tree Phenology, Hydrography Freeze/Thaw, and 6-Era NYC Street Lighting Temperatures.

---

## 6. 3-Wave, 8-Agent Gemini Fan-Out Plan (`WS11`–`WS18`)

| Wave | Workstream | Mission | Expected Deliverables |
| :--- | :--- | :--- | :--- |
| **Wave 1** | **`WS11`** | Terrain, LiDAR (`7sc8-jtbz`), NYC OTI ArcGIS max zoom per year, USGS unwatermarked aerials, procedural streetscape vector sources | `WS11_map_terrain_report.md` + `WS11_map_layers_*.json` (`map_era_layer_manifest.schema.json`) |
| **Wave 1** | **`WS12`** | Colorization models (`DDColor`, `DeOldify`, alternatives) weight-license audit, `C1`–`C4` Munsell/sRGB NYC brick/stone/roof swatch chart, KTX2 PBR pipeline | `WS12_colorization_pbr_report.md` + `WS12_material_swatches.json` |
| **Wave 1** | **`WS15`** | Live audit of `DOB`/`HPD`/`ACRIS`/`LPC`/`hn5i-inap` APIs, *Real Estate Record*, *Brooklyn Park Commissioners*, *Trow's/Lain's*, *WPA Guide* PD check, *Brooklyn Daily Eagle*, FDNY/HUD/NHGIS | `WS15_archival_books_report.md` + `WS15_extractions_*.json` (`archival_knowledge_extraction.schema.json`) |
| **Wave 1** | **`WS16`** | Resilient non-LOC Sanborn/Bromley/Hyde/Viele IIIF mirrors (`NYPL`/`Princeton`/`Rumsey`/`IA`/`Allmaps`), `HABS`/`HAER` Brooklyn/Bronx pulls, **strict DORIS *Feist* legal audit** | `WS16_iiif_mirrors_legal_report.md` + updated mirror manifest JSON |
| **Wave 2** | **`WS13`** | Exact parametric rules for 6 NYC grammars + 4 hero LoD3 landmarks (`Central Library`, `Arch`, `Reservoir`, `P.S. 61`), punched-window ruin spec, party-wall scars | `WS13_architectural_grammars_report.md` + `WS13_buildings_*.json` (`building_architectural_detail.schema.json`) |
| **Wave 2** | **`WS14`** | `sql/002_chrononyc_4d_hyperdetail_seasonal.sql` DDL critique, `MeshStandardMaterial.onBeforeCompile` architecture, Interior Mapping shader, SHA-256 incremental rebuild loop | `WS14_progressive_pipeline_report.md` + DDL patch notes |
| **Wave 2** | **`WS17`** | NOAA `USW00094728` API/CSV fetch spec, exact historical values for the 6 moment presets, GDD species phenology constants, 6-era NYC streetlight dates/Kelvin, freeze/thaw rules | `WS17_seasonal_weather_report.md` + `WS17_seasonal_phenology.json` (`seasonal_phenology_weather.schema.json`) |
| **Wave 3** | **`WS18`** | Adversarial synthesis: VRAM/FPS/R2 audit, resolve conflicts with `ADR-001`–`ADR-010`, finalize `H9`–`H16`, `ADR-011`–`ADR-020`, `RT-01`–`RT-12`, and Sprint 5–10 Go/No-Go | `WS18_review_synthesis.md` + `WS18_gemini_review_response.json` (`gemini_hyperplan_review_response.schema.json`) |

---

## 7. Validation Contracts & Handoff Protocol

All 5 Draft 2020-12 JSON schemas live in the public repository:
- `research/wave6_hyperplan/schemas/map_era_layer_manifest.schema.json`
- `research/wave6_hyperplan/schemas/building_architectural_detail.schema.json`
- `research/wave6_hyperplan/schemas/archival_knowledge_extraction.schema.json`
- `research/wave6_hyperplan/schemas/seasonal_phenology_weather.schema.json`
- `research/wave6_hyperplan/schemas/gemini_hyperplan_review_response.schema.json`

Once Gemini produces its JSON deliverables, validate them locally with:
```bash
python3 scripts/validate_research.py --strict --status
python3 scripts/validate_wave6_schemas.py --strict --check-findings path/to/gemini_wave6_outputs/
```
Every object carrying `"export_allowed_public_tiles": true` **MUST** have `"license_tier"` in `{"public_domain_cc0", "open_gov_terms"}`; any violation fails CI automatically.

---

## 8. Adversarial Red-Team Checklist (`RT-01`–`RT-12`)

Gemini **MUST** explicitly answer every question below inside `WS18_gemini_review_response.json` (`red_team_answers`) before Sprint 5 engineering starts:

- **`RT-01` (NYC OTI Aerial Completeness & Max Zoom)**: Which exact historical years exist under ArcGIS Online org `yG5s3afENB5iO9fj`, what is each service's native `maxZoom` (does `1924`/`1951` go past `z=17` cleanly?), and are any services restricted, misaligned, or subject to seams over Charlotte St / Grand Army Plaza?
- **`RT-02` (Colorization Weight Licenses)**: Are the *actual downloadable pretrained weights* (not just GitHub code!) of `DDColor` and `DeOldify` permissively licensed for public web redistribution of derived colorized historical aerial tiles, and what measurable guard stops fake window/roof hallucinations?
- **`RT-03` (2017 LiDAR Clipped Access Without 180 GB Bulk Pull)**: Can `7sc8-jtbz` (or USGS 3DEP / NYS Ortho/LiDAR) deliver clipped pilot-area bare-earth DEM GeoTIFFs/LAZ tiles via REST/S3 range requests on CPU, or does it strictly require bulk `hamtaro` vault download?
- **`RT-04` (Resilient Non-LOC Sanborn & Atlas Mirrors)**: Given `www.loc.gov` HTTP `520` throttling, which exact live IIIF/download endpoints (NYPL, Princeton, David Rumsey, Internet Archive, Allmaps) reliably serve `<=1930` PD Bronx Vol. 13–14 / Brooklyn Vol. 6–8 plates (plus post-1931 *Feist*-only facts and `1931` PD rollover on `2027-01-01`)?
- **`RT-05` (*WPA Guide* `1939` & *Brooklyn Daily Eagle* Copyright)**: Did the `1939` Federal Writers' Project *WPA Guide to New York City* or `1928–1955` *Brooklyn Daily Eagle* issues enter US public domain, or are any components still under copyright renewal requiring *Feist* facts-only handling?
- **`RT-06` (Offline Amber DORIS *Feist* Boundary)**: Under current NYCMA `REC-0040`/`REC-0041` terms of use, is offline local feature extraction of purely factual enums/counts (zero exported pixels, zero derived neural weights/embeddings) legally defensible—or must `ADR-019` remain **blocked** pending written municipal clearance?
- **`RT-07` (`3d-tiles-renderer@0.5.5` + `MeshStandardMaterial` + `onBeforeCompile`)**: Does swapping custom `ShaderMaterial` to `MeshStandardMaterial.onBeforeCompile` (for PBR + two-pass historical depth-occluded photo projection + snow/rain + Interior Mapping) work cleanly across WebGL2 iOS Safari, Chrome, and `EXT_mesh_gpu_instancing` without shader-program compilation stalls or `3d-tiles-renderer` material-cloning bugs?
- **`RT-08` (Historical Weather Data Availability & Access)**: What is the exact live keyless endpoint/format for NOAA NCEI GHCN-Daily `USW00094728` (`1869–2026`), how far back are `SNOW` / `SNWD` populated (missing values pre-1888?), and what is the compressed size of a 157-year daily JSON/Parquet rollup?
- **`RT-09` (Party-Wall Scars & Ruin Geometry Without Visual Clutter)**: How should the procedural engine distinguish genuine blind-wall ghost flues/ad-walls on surviving neighbors (`1977–1995`) from active windowed walls—and prevent z-fighting or excessive triangle counts on jagged hollow ruin shells?
- **`RT-10` (LPC & *Real Estate Record* Entity Linking Accuracy)**: How do we reliably join historic street-number changes (especially pre-1920 Bronx/Brooklyn renumbering!) and old block/lot IDs from *Real Estate Record* & *Trow's/Lain's* directories onto immutable `building_uid` keys without false matches?
- **`RT-11` (Per-Pilot Payload, VRAM & Mobile FPS Reality Check)**: With `z=17..20` multi-era KTX2 orthos, 1-ft DEM, KTX2 PBR trim atlases, Interior Mapping, shadows, and 700 LoD2.5/3 buildings, will Pilot Zone A realistically stay under `< 600 MB` VRAM desktop, `< 250 MB` mobile, and `<= 45 MB` R2 payload—or what must be trimmed/streamed per LOD?
- **`RT-12` (Defamation, Community Sensitivity & Attribution Integrity)**: Beyond blocking unattributed `"arson"` labels, what exact UX disclaimers, historical-uncertainty notices, and South Bronx institutional consultation steps (e.g., Bronx Historical Society, Hostos, Banana Kelly) must accompany `1974–1986` fire/vacancy visualizations, night-window vacancy dimming, and `C3`/`C4` colorized archival plates?
