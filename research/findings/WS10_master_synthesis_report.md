# WS10 — Master Architectural Synthesis, `H1`–`H8` Verdicts, Cost Models & 90-Day Prototype 0 Plan

## 1. Final Falsifiable Hypothesis Verdicts (`H1`–`H8`)
| ID | Hypothesis | Final Verdict | Decisive Empirical Evidence |
| --- | --- | --- | --- |
| **`H1`** | 5-Tier 4D LOD Pyramid | **`VALIDATED`** | Precedents (`WS01`) & paradigm scores (`WS05`) confirm cartographic/DSM massing + selective `gsplat` + 6-DoF photo frustums is the only stack balancing 60 FPS, honesty, and scale. |
| **`H2`** | OGC 3D Tiles 2.0 + `KHR_gaussian_splatting` + `SPZ` + `PMTiles` | **`REFINED`** | `KHR_gaussian_splatting` (RC Feb 2026), `SPZ` (~10× compression), and `PMTiles` are production-ready, but 3D Tiles 2.0 remains Tech Preview without mature non-ion OSS tilers; lock **3D Tiles 1.1 + `gotiler` (`KHR_gaussian_splatting`/`SPZ`) + `PMTiles`**. |
| **`H3`** | Backward-Diff from 2014 NYC CityGML LoD2 | **`REFINED`** | Charlotte St interior blocks had >85% pre-fire tenement demolition (`Blocks 2966/2967/2977`), whereas Prospect Heights/Eastern Pkwy has >85% survival; adopt **Bidirectional Hybrid (`>=25%` survival = backward-diff; `<25%` = forward Sanborn + `Time-SIFT` DSM)**. |
| **`H4`** | Hybrid VLM + Classical CV Sanborn Vectorization | **`VALIDATED`** | Full-res `SamGeo` (`SAM 2`) + tiled Gemini VLM (`10,836` tokens = `$0.014–$0.040/plate`) resolves paste-overs and 5–6F Bronx numerals where 10%-downsampled SVM/Mask R-CNN (`AP = 0.72` on 1–2F) fails. |
| **`H5`** | Staged Cross-Era 6-DoF Pose Funnel | **`REFINED`** | Must prepend **`PerspectiveFields`** (40% cropped-pitch error reduction) before `GeoCalib` and add **`RoMa` dense matching against synthetic 3D clay renders** when 0 pre-fire facades survive. |
| **`H6`** | 4-Tier Epistemic Provenance Lens | **`VALIDATED & REFINED`** | Upgraded from whole-building to **per-surface** `EXT_structural_metadata` (London Charter v2.1 / Seville / Aparicio & Figueiredo 2014). |
| **`H7`** | Persistent `building_uid` Decoupled from NYC BBL | **`VALIDATED`** | Proven by Charlotte Gardens re-platting (`HUD-3954`, Pre-ACRIS `10/16/1985` merging tenement lots into 6,000 sq ft Class `A2` parcels). |
| **`H8`** | Three-Tier Green/Amber/Red Licensing Firewall | **`VALIDATED`** | Caught critical hidden traps: Mapping Inequality `CC-BY-NC`, >6,000 renewed post-1930 Sanborns, `LightGlue` `SuperPoint` NC weights, and `MASt3R`/`VGGT`/Inria 3DGS NC restrictions. |

## 2. Three-Scale Compute, Storage, Archival & Human HITL Cost Model
| Scale Tier | Cloud GPU / VLM API | USGS Scans & Storage / CDN | Human HITL Hours | Total External Cash |
| --- | --- | --- | --- | --- |
| **Scale 1: Prototype 0 (8–12 Blocks, Charlotte St + Eastern Pkwy Slice)** | **`$0` GPU** (local `hamtaro` RTX 5090 WSL2) + **`<$5` Gemini VLM API** | **`$0–$140`** (0–4 optional `$30` 3,600-dpi USGS frames) + **`$0.00/mo`** Cloudflare R2/Pages (`<10 GB`) | **~25–35 hrs** (georef QC, ~150 photo HITL poses, community review) | **`$5 – $145` one-time (`$0/mo` hosting)** |
| **Scale 2: South Bronx Fire Belt (500 Blocks, 1940–2026)** | **`$35–$75`** RunPod/Modal A100-80GB burst + **`~$25` VLM batch** | **`$350–$600`** targeted USGS film scans + **`~$3–$5/mo`** Cloudflare R2 (`~120 GB`) | **~160–240 hrs** (paste-over QA, ~1,500 hero photo poses, oral-history linking) | **`~$410 – $700` one-time (`<$5/mo` hosting)** |
| **Scale 3: 5-Borough NYC 4D MVP (10,000+ Blocks)** | **`$600–$1,400`** batch A100/H100 + **`~$350` VLM batch** | **`$1,500–$3,000`** archival scans + **`~$14–$16/mo`** Cloudflare R2 (`500 GB`, `$0` egress @ `2 TB/mo`) | **~1,200–2,000 hrs** (crowdsourced `Noter`/`Allmaps`-style contributor campaign) | **`~$2,450 – $4,750` build (`~$15/mo` hosting)** |

## 3. 90-Day (12-Week) Prototype 0 Execution Plan & Stage Gates
- **Weeks 1–2 (Infra & Spine Lock)**: Bootstrap `hamtaro` WSL2 (`cuda-toolkit-12-9`, PyTorch `2.7+cu128`, `3DCityDB v5.2.0`, `DuckDB 2.0`, `us_noaa_g2018u0.tif`), ingest `DA_WISE_GML`, `BUILDING` (`5zhs-2jue`), `MapPLUTO 26v3`, `maps.nyc.gov` 1924/1951/1996/2024 orthos, and USGS M2M frames for Blocks `2965–2978`. *Gate 1: `<0.5 m` XY / `<0.8 m` Z control-point alignment on Crotona Park East perimeter.*
- **Weeks 3–5 (Sanborn VLM+SAM2 & `Time-SIFT` Aerial DSM)**: Georeference pre-1932 Sanborns via `Allmaps`, run *Feist* factual polygon/story extraction + `MicMac ReSampFid` `Time-SIFT` stereo DSMs across 1951–1980 aerials, and populate `building_uid` + `parcel_lineage_edge` in PostGIS. *Gate 2: `>=92%` footprint IoU and `100%` lineage continuity across 1983–1985 Charlotte Gardens re-platting.*
- **Weeks 6–8 (Procedural Grammars, 6-DoF Pose Funnel & HITL)**: Generate Blender Geometry Nodes LoD2 meshes (Old-Law, New-Law, hollow masonry ruins, 1984 `24×48 ft` raised ranches), run `PerspectiveFields` + `GeoCalib` + `RoMa` clay-render PnP + browser HITL on NARA `NAID 176392` and `EPA DOCUMERICA` frames, and compress KTX2/`SPZ` tiles. *Gate 3: `>=50` oriented Green-tier photos with `<2.5 px` median reprojection error.*
- **Weeks 9–12 (WebGL2 Viewer, Shaders, Community Review & R2 Launch)**: Ship `Three.js + 3DTilesRendererJS 0.5.5 + Spark 2.0` viewer on Cloudflare Pages + R2 with depth-occluded projective photo shaders, per-surface Provenance Lens, RAND/Wallace/HUD policy layers, and review session with Bronx archival/community stakeholders. *Gate 4: `>=60 FPS` desktop / `>=30 FPS` mobile, `0` Red/Amber leaks in `validate_research.py --strict`.*

## 4. First 5 Executable Commands for Antigravity on `hamtaro`
1. `wsl -d Ubuntu-24.04 -- bash /mnt/d/Arcanum/Projects/ChronoNYC_4D/infra/01_bootstrap_wsl2_rtx5090_blackwell.sh`
2. `docker compose -f D:\Arcanum\Projects\ChronoNYC_4D\infra\02_docker_compose_3dcitydb_postgis.yml up -d`
3. `python3 D:\Arcanum\Projects\ChronoNYC_4D\scripts\validate_research.py --strict --status`
4. `duckdb -c "INSTALL spatial; LOAD spatial; SELECT count(*) FROM st_read('https://data.cityofnewyork.us/resource/5zhs-2jue.geojson?$where=base_bbl%20like%20%27202966%25%27%20OR%20base_bbl%20like%20%27202977%25%27');"`
5. `npx wrangler r2 bucket cors set chrononyc-4d-tiles --file D:\Arcanum\Projects\ChronoNYC_4D\infra\03_cloudflare_r2_cors_policy.json`
