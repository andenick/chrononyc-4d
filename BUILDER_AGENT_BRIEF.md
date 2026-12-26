# BUILDER AGENT EXECUTION BRIEF — ChronoNYC 4D (`Waves 1–5 Drop-In Repository`)
**Date**: 2026-12-26 | **Target Host**: `hamtaro` (Windows 11 Pro + WSL2 Ubuntu 24.04 + Docker, NVIDIA RTX 5090 32 GB GDDR7 `sm_120`, 64 GB DDR5)
**Local Workspace Root**: `D:\Arcanum\Projects\ChronoNYC_4D\` (Druck layout: `Inputs\`, `Technical\`, `Outputs\`)
**Cold Storage Vault (`>64 MB` Raw Datasets)**: 20 TB USB G-DRIVE / `G:\Arcanum\projects\ChronoNYC_4D\` (**NEVER** sync `>64 MB` rasters, LiDAR, or CityGML into the `My Drive/Arcanum/` Google Drive Mirror!)

---

## 1. Mission & Current Verified Baseline
You are picking up a **fully researched, schema-validated, and unit-tested Waves 1–5 foundation (`chrononyc_4d_waves1_5_complete_repo.zip`)** for **ChronoNYC 4D**: an open-source-first, provenance-tracked 4D historical reconstruction engine for New York City launching with two dual-site vertical slices:
1. **Prototype 0 (South Bronx Fires & Rebuilding, 1940–2026)**: **Pilot Zone A — Charlotte Street & Crotona Park East (Bronx Tax Blocks 2966, 2967, 2977)**, capturing `1940` 6F New-Law tenements → `1975–1977` roofless masonry shells (NARA Oct 5, 1977 `NAID 176392`) → `1980` cleared lots & *Broken Promises* → `1984–1986` Mid-Bronx Desperadoes **Charlotte Gardens** (`89–90` `24×48 ft` raised-ranch homes on `6,000 sq ft` re-platted lots per `HUD-3954` & Pre-ACRIS `FT_2590000626359`) → `2026` modern massing.
2. **Brooklyn Cultural Spine (`1856–2026`)**: **Grand Army Plaza, Mount Prospect Ridge (`1856` Reservoir & `1893` Water Tower → `1940` Park), Central Library (`1912` shell → `Feb 1, 1941` Art Deco Open Book), Brooklyn Museum (`1897` + `1934` steps removal + `2004` Polshek + unbuilt Ghost wings), Botanic Garden (`1911`/`1915` Shiota Pond), and `1–41 Eastern Parkway` (highlighting `35 Eastern Parkway`, built `1961`, 6F, 70 units)**.

### Already Verified & Passing in This Repo (Do Not Regress!)
- `python3 scripts/validate_research.py --strict --status` → **PASS (`22/22` `WS01`–`WS10` Markdown reports + Draft 2020-12 JSON artifacts, including `ADR-001`..`ADR-010`)**.
- `PYTHONPATH=src pytest -v tests/` → **PASS (`9/9` unit & integration suites)** covering:
  - `src/chrononyc/edtf_parser.py` & `sql/001_chrononyc_4d_lineage_edtf.sql`: ISO 8601-2:2019 EDTF → half-open `[)` PostGIS `DATERANGE` with `CHECK (NOT lower_inf(valid_range))` guard.
  - `src/chrononyc/license_firewall.py`: Automated **Jan 1, 2027 `1931` Sanborn US public-domain rollover**, *Feist* (`499 U.S. 340`) factual-vector-only rule on post-1931 sheets, non-commercial ML weight blocker, and anti-defamation blocker rejecting unattributed `"arson"` labels.
  - `src/chrononyc/camera_calibration.py`: Clean-room **Hartley & Zisserman 3-VP Manhattan Orthocenter principal-point `[cx, cy]` + focal-length solver** (`<1e-4 px` error on cropped scans) + OpenCV `SOLVEPNP_SQPNP` quaternion pose solver.
  - `src/chrononyc/procedural_glb.py` & `src/chrononyc/tileset_packager.py`: Binary glTF 2.0 (`.glb`) LoD2 mesh generator (`intact`, `ruin` hollow 16-in brick perimeter shell, `rebuilt` gable ranch) with per-surface London Charter `COLOR_0` epistemic tiers, compiled into `r2_dist/pilot_zone_a_charlotte_st/tileset.json` (OGC 3D Tiles 1.1 with exact `EPSG:4978` ECEF 4×4 ENU root transform).
  - `src/chrononyc/shader_library.py` & `web/*.html`: Two-pass WebGL2 shadow-map depth-occluded projective photo shader + off-axis cropped `P_hist` matrix, plus 3 self-contained interactive browser apps (`prospect_heights_4d_time_machine.html`, `chrononyc_hitl_pose_studio.html`, `chrononyc_projective_shader_lab.html`).

---

## 2. Hard Architectural & Licensing Invariants (`ADR-001`..`ADR-010`)
1. **RTX 5090 Blackwell (`sm_120`) WSL2 Pinning**:
   - Run all C++/CUDA CV builds inside **WSL2 Ubuntu 24.04** (never Ubuntu's default `apt nvidia-cuda-toolkit`, which installs CUDA 12.0 and fails on `compute_120`). Use official NVIDIA **`cuda-toolkit-12-9`** + **`PyTorch >= 2.7.0+cu128`** (`TORCH_CUDA_ARCH_LIST="12.0"`, `CMAKE_CUDA_ARCHITECTURES="120"`).
   - Use **`colmap/colmap` `4.2.1+`** (which absorbed archived `colmap/glomap` as its built-in global mapper) and standalone **`nerfstudio-project/gsplat >= 1.5.3`** (Apache-2.0; do not install `nerfstudio==1.1.5` which pins pre-Blackwell `gsplat==1.4.0`).
2. **Zero Non-Commercial / Unlicensed Contamination**:
   - **NEVER** import or link: `jinlinyi/PerspectiveFields` (Adobe Non-Commercial + No-Redistribution `LICENSE`), `cvg/LightGlue` `SuperPoint` weights (NC; use **`ALIKED` BSD-3 or `DISK` Apache-2.0**), `zju3dv/EfficientLoFTR` (Sep 2026 `PRL v1.0`), `naver/dust3r` or `mast3r` (`CC BY-NC-SA 4.0`), `facebookresearch/vggt` (Custom NC), `graphdeco-inria/gaussian-splatting` or `hbb1/2d-gaussian-splatting` (Inria NC), or source code from `jboolean/1940s.nyc` / `LibraryOfCongress/sanborn-navigator` (`license: null`).
   - Run `mfbonfigli/gotiler` (`AGPL-3.0`) strictly as an **offline local CLI build step** on `hamtaro` when emitting `KHR_gaussian_splatting` + `SPZ` 3D Tiles.
   - Hold NYC DORIS `REC-0040`/`REC-0041` rasters and Richmond DSL Mapping Inequality GeoJSON (`CC-BY-NC`) in `tier_amber_municipal_nc/` (`export_allowed_public_tiles = false`); never scrape living photographers (Vergara, Conzo `#8091`, Cooper, Rosenthal), Google 3D Tiles/Street View, or `HistoricAerials.com`.
3. **3D Vertical Geodesy (`EPSG:2263+6360` → `EPSG:4978`)**:
   - Always ensure `us_noaa_g2018u0.tif` (`16 MB` NOAA GEOID18 grid) is installed in WSL2 PROJ and invoke 3D compound CRSes (`cs2cs EPSG:2263+6360 EPSG:4978`) so NAVD88 heights do not float ~31.4 m off the WGS84 ellipsoid.

---

## 3. Piece-by-Piece Execution Sprints for the Builder Agent

Work incrementally in small, terminal-verifiable steps:

### Sprint 1 — Local Druck Directory Unpack & WSL2 Blackwell Bootstrap
1. Scaffold Druck-compliant folders at `D:\Arcanum\Projects\ChronoNYC_4D\{Inputs,Technical,Outputs}` and cold storage at `G:\Arcanum\projects\ChronoNYC_4D\vault\{citygml,lidar_2017,usgs_aerials,doris_amber}`.
2. Unpack `chrononyc_4d_waves1_5_complete_repo.zip` into `D:\Arcanum\Projects\ChronoNYC_4D\Technical\repo\` and verify baseline green status:
   ```bash
   python3 scripts/validate_research.py --strict --status
   PYTHONPATH=src pytest -v tests/
   ```
3. Run `bash infra/01_bootstrap_wsl2_rtx5090_blackwell.sh` in WSL2 Ubuntu 24.04 and start `3DCityDB v5.2.0` + PostGIS (`docker compose -f infra/02_docker_compose_3dcitydb_postgis.yml up -d`), then apply `sql/001_chrononyc_4d_lineage_edtf.sql`.

### Sprint 2 — Live Dual-Slice Spatial Ingestion (Charlotte St + Eastern Pkwy)
1. Use `src/chrononyc/nyc_ingestor.py` + `DuckDB 2.0.0 LTS` Spatial to pull live Socrata `BUILDING` (`5zhs-2jue`) footprints, `MapPLUTO 26v3` parcels, and `DA_WISE_GML.zip` LoD2 clips (referencing `mkturkcan/valdrada` MIT tiling conventions) for:
   - **Bronx Blocks `2965–2978`** (Charlotte Gardens & Crotona Park East)
   - **Brooklyn Grand Army Plaza / Mount Prospect / Eastern Parkway Blocks (`1172`, `1183`, etc.)**
2. Harvest `maps.nyc.gov` CC BY 4.0 XYZ orthophotos (`1924`, `1951`, `1996`), `api.nyc.gov` (`2024`), LOC pre-1931/1931 Sanborn IIIF manifests via `Allmaps` CLI, and NARA Catalog `NAID 176392` + `EPA DOCUMERICA 542493` frames into `tier_green_pd_cc/`.

### Sprint 3 — Sanborn `SamGeo`+VLM Extraction, `MicMac Time-SIFT` DSM & Batch `.glb`/KTX2 Build
1. Run full-res `SamGeo` (`SAM 2`) polygon segmentation + tiled Gemini API VLM JSON extraction (`768×768` tiles) on historical Sanborn plates to populate pre-fire tenement story counts, materials, and `parcel_lineage_edge` transitions in PostGIS.
2. When USGS EROS stereo frames (`1954`, `1966`, `1974`, `1980`) are staged in `vault/usgs_aerials/`, run `MicMac ReSampFid` + joint multi-epoch `Time-SIFT` bundle adjustment (never pre-crop fiducial borders!) to extract true roof/clearance elevations.
3. Batch-compile KTX2 (`ETC1S` albedo / `UASTC` normal) `.glb` meshes and OGC 3D Tiles 1.1 `tileset.json` hierarchies via `tileset_packager.py` + `CesiumGS/3d-tiles-tools`.

### Sprint 4 — Production Vite + Three.js (`3DTilesRendererJS 0.5.5` + `Spark.js 2.0`) & Cloudflare R2 Deploy
1. Port the validated two-pass GLSL depth-occluded projective shader (`shader_library.py` / `web/chrononyc_projective_shader_lab.html`), 6-DoF HITL Studio (`web/chrononyc_hitl_pose_studio.html`), and 7-era neighborhood UX (`web/prospect_heights_4d_time_machine.html`) into a production Vite + TypeScript client streaming live R2 tilesets.
2. Apply `infra/03_cloudflare_r2_cors_policy.json` to the Cloudflare R2 bucket (verifying HTTP `206 Partial Content` Byte-Range headers for `.pmtiles` and `.spz`), deploy the static frontend to Cloudflare Pages (`<= 25 MiB` per Pages file, all tiles on R2), and emit a completion receipt to `From_Arcanum_PC/`.
