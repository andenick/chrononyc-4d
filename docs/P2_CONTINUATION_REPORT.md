# ChronoNYC 4D — P2 Continuation Report

**Date**: 2026-12-26  
**Baseline Commit**: `55f82318959ba3549483713366ca0d55c6616741` (local `main` & `origin/main`, parent `1e24ee69caeadf3663e6333a689863d0c1130791`)  
**P2 Branch**: `p2-gpu-vault-pipeline` (local only — **NOT pushed** to `origin`)  
**Release Status**: **HELD** — Public Cloudflare Pages / R2 deployment remains **HELD** pending human and South Bronx community archive review. Zero Google Drive uploads performed.

---

## 1. Handoff Verification & Repository Sync

All files in Google Drive folder `My Drive/Arcanum/Projects/ChronoNYC_4D/Technical/Antigravity_55f8231/` were downloaded to scratch and verified via `sha256sum -c SHA256SUMS.txt`:

- `00_START_HERE.md`: **OK**
- `Browser-QA.zip`: **OK**
- `CONTINUATION_QA.md`: **OK**
- `ChronoNYC-4D-55f8231.zip`: **OK**
- `Green-evidence.json`: **OK**
- `chrononyc-4d-p0-p1.bundle`: **OK** (`git bundle verify` passed; head `55f82318959ba3549483713366ca0d55c6616741`)
- `chrononyc-4d.patch`: **OK**

`origin/main` was confirmed at `55f82318959ba3549483713366ca0d55c6616741`; local `main` fast-forwarded cleanly with **304 changed files** vs `1e24ee6` and **zero diffs** across all 8 protected immutable files:

- `sql/001_chrononyc_4d_lineage_edtf.sql`
- `sql/002_chrononyc_4d_hyperdetail_seasonal.sql`
- `scripts/validate_research.py`
- `scripts/validate_wave6_schemas.py`
- `research/findings/`
- `research/wave6_hyperplan/schemas/`
- `research/wave6_hyperplan/catalogs/WS12_material_swatches.json`
- `infra/01_bootstrap_wsl2_rtx5090_blackwell.sh`

---

## 2. Independent QA Review of `55f8231`

### Environment Recreated on `devbox`
- Python 3.12 `.venv`: `shapely 2.2.0`, `duckdb 2.0.1`, `pyproj 3.8.0`, `psycopg[binary]`, `pytest`, `jsonschema`, `numpy`, `opencv-python-headless`, `scipy`, `requests`, `pillow`.
- NOAA `GEOID18`: `~/.local/share/proj/us_noaa_g2018u0.tif` (`16 MB`; Charlotte St undulation verified at `-31.409 m`).
- KTX-Software: `v4.4.2` (`~/.local/ktx/bin/toktx`, `ktx`).
- 3DCityDB v5.2.0 + PostGIS 3.4.3 (`chrononyc_3dcitydb_v5`, `127.0.0.1:5439`): migrations `sql/001 → 002 → 003` applied cleanly; `001` seeded from tracked GeoJSON (`787` live + `8` curated + `3` lineage edges), `002` seeded from Wave 6 findings (`4` crosswalk, `9` archival sources, `7` claims, `10` hyperdetail), and `scripts/run_dossier_enrichment.py` run with zero drift in `data/processed/tier_green_pd_cc/`.

### Exact PostGIS Parity vs `Green-evidence.json`
| Metric / View | `Green-evidence.json` | Recreated Local PostGIS |
| :--- | ---: | ---: |
| `chrononyc_building_hyperdetail_state` | 246 | 246 (246 exportable) |
| `chrononyc_archival_claim` (exportable / total) | 115 / 116 | 115 / 116 (0 `"arson"` tags) |
| `charlotte_st` readiness (buildings / T1–T2 / C1–C2 / LoD2.5–3) | 137 / 100.0% / 91.2% / 100.0% | 137 / 100.0% / 91.2% / 100.0% |
| `eastern_pkwy` readiness (buildings / T1–T2 / C1–C2 / LoD2.5–3) | 104 / 100.0% / 99.0% / 99.0% | 104 / 100.0% / 99.0% / 99.0% |
| `charlotte_st` Policy audit (dossiers / compliant / DOB / zero-win / violations) | 597 / 597 / 100 / 1 / 0 | 597 / 597 / 100 / 1 / 0 |
| `eastern_pkwy` Policy audit (dossiers / compliant / LPC / DOB / zero-win / violations) | 197 / 197 / 121 / 163 / 4 / 0 | 197 / 197 / 121 / 163 / 4 / 0 |

### Gates & Headless Chromium QA (Baseline `55f8231`)
- `validate_research.py --strict --status`: **22/22 PASS**
- `validate_wave6_schemas.py --strict --check-findings`: **5/5 schemas + 11/11 findings PASS**
- `validate_reconstruction_policy.py --strict`: **279/279 tiles, 5/5 zero-window protected, 0 violations** (`Arch BIN 3347227`: `0.03 m`, `max_win_a=0.000`; `Central Library BIN 3029665`: `0.02 m`; `pilot_a=4.33 MB`, `pilot_b=6.67 MB`, `shared=8.01 MB`, `active=14.68 MB <= 25 MB`, `total=19.01 MB <= 45 MB`).
- `pytest -v tests/`: **40/40 PASS** (`4.50 s`).
- Viewer production build (`tsc --noEmit && vite build`): **0 errors** (`1.75 s`).
- `scripts/qa_viewer.py` (1440×900 headless Chromium, SwiftShader): **0 console or page errors**; 3D canvas and 2D minimap clicks both resolved `LP-00821` (`LOCKED OFF`, `allow_shader_windows = false`, `v2.0`) and `LP-01963` (`v2.0`).

| Camera | `CONTINUATION_QA.md` | Fresh `55f8231` QA | Rebuilt P2 QA |
| :--- | ---: | ---: | ---: |
| Bronx 1977 / 1940 / 1986 / 2026 | 72 / 74 / 170 / 205 | 72 / 74 / 170 / 205 | 72 / 74 / 170 / 205 |
| Brooklyn 2026 / 1924 | 197 / 113 | 197 / 113 | 197 / 113 |
| Brooklyn west / overview | 131 / 225 | 135 / 225 | 131 / 225 |

### Visual Review of `Browser-QA.zip` (9 Captures) & Known Residuals
All 9 captures (`bronx-1940.png`, `bronx-1977.png`, `bronx-1986.png`, `bronx-2026.png`, `brooklyn-1924.png`, `brooklyn-2026.png`, `brooklyn-overview.png`, `brooklyn-west.png`, `brooklyn-stress-228.png`) were inspected directly:
- **Verified strengths**: Zero window bleed on Soldiers' & Sailors' Arch, Bailey Fountain, McKim columns/pavilions, Mount Prospect Reservoir, and 1977 Charlotte St hollow ruin shell; Central Library displays the surveyed 128-vertex blank concave limestone front, unoccluded bronze portal, and selective wing slots; Plaza Street West blocks (`1060`, `1062`, `1064`, `1066`, `1169`, `1170`) enclose Grand Army Plaza visually; Bronx 1977 ruin shell sits inside the cyan frustum alongside P.S. 61 and 1500 Boston Rd; wide 1200×740 stress test stays at `228/250` draws.
- **Honest residuals carried forward from `CONTINUATION_QA.md`**:
  - The 1924/1951 affine curb registration lowered leave-one-out RMSE (`Bronx`: `4.71 → 3.56 m` / `3.81 → 3.32 m`; `Brooklyn`: `4.44 → 1.54 m` / `4.94 → 2.02 m`), but the earlier Arch **shadow** discrepancy still lacks an independent shadow control.
  - Boston Road and Eastern Parkway rail pairs (1900–1950) remain Class C estimates; individual service dates and alignments are unverified.
  - The study area omits outer back streets beyond the configured plaza-rim and showcase blocks.
  - New `survey_2026` states cover 2026 only and do not prove historic facade colors for every individual parcel.

---

## 3. P2 Deliverables Implemented & Verified (`p2-gpu-vault-pipeline`)

Because this cloud VM (`devbox`, 4 vCPU, 15 GiB RAM, **no NVIDIA GPU**, no Windows `G:\` cold vault) cannot run RTX 5090 `sm_120` CUDA training or download 180 GB bulk cold-vault archives, **zero GPU or cold-vault runs were mocked**. Every CPU-runnable safeguard, DAG generator, parser, test, optional desktop 2K PBR encoder, and viewer hook is built and verified:

| Area | Files | Verified Capability |
| :--- | :--- | :--- |
| **Cold Vault, CityGML, LiDAR, Fiducials & DORIS Quarantine** | `src/chrononyc/p2_vault_pipeline.py`, `scripts/run_p2_vault_stage.py` | Rejects `Argon` path segments & `>64 MB` Drive-synced files; verifies `ENABLE_ADR019_DORIS_EXTRACTOR is False` & zero SHA-256/symlink leaks from `doris_amber/` into `r2_dist/`/`viewer/public/`; parses NYC `DA_WISE` CityGML XML/ZIP (`EPSG:2263+6360 → EPSG:4979/4978` with `GEOID18`); emits bounded `be_NYC_030`/`be_NYC_020` LiDAR clip plans avoiding 180 GB downloads; validates uncropped 4-edge USGS EROS fiducial borders. |
| **Sanborn `SamGeo2` + `768×768` Gemini VLM *Feist* Pipeline** | `src/chrononyc/p2_sanborn_vectorize.py`, `scripts/run_p2_sanborn_vectorize.py` | Enforces 1931 PD rollover (`2026-12-31` blocked → `2027-01-01` unlocked); blocks `1935+` rasters while permitting *Feist* factual vectors only & stripping image crops; blocks Princeton/Richmond mirrors & unattributed `"arson"` text; deterministic `768×768` overlapping tiling; graceful LOC HTTP 520/503 probe; lazy `SamGeo2` CUDA check & env-only `GEMINI_API_KEY`. |
| **`MicMac v1.2.0` (`CeCILL-B`) `ReSampFid` + `Time-SIFT` DSM** | `src/chrononyc/p2_micmac_timesift.py`, `scripts/run_p2_micmac_timesift.py` | Verifies local `us_noaa_g2018u0.tif` grid; generates ordered `ReSampFid → Tapioca → Tapas → GCPBascule → Campari → Malt UrbanMNE → Nuage2Ply → EPSG:4978` DAG gated on uncropped fiducials; includes CPU per-parcel DSM elevation clearance delta analyzer (`cleared` / `built_or_raised` / `unchanged`, strictly neutral labels with `causal_label = None`). |
| **`COLMAP 4.2.1+` + `gsplat >=1.5.3` + Offline `gotiler` → `.spz`** | `src/chrononyc/p2_splat_pipeline.py`, `scripts/run_p2_splat_pipeline.py` | Permits **only** `ALIKED`/`DISK` features, `colmap_global` (`>=4.2.1`), standalone `gsplat >=1.5.3`, and `gotiler` `offline_local_cli` (`AGPL-3.0`); explicitly rejects `SuperPoint`, `PerspectiveFields`, `EfficientLoFTR`, `DUSt3R`/`MASt3R`/`VGGT`, `ColorMNet`, INRIA 3DGS, archived standalone `glomap`, `nerfstudio==1.1.5`/`gsplat==1.4.0`, and SaaS `gotiler`; validates `.spz` manifest `<= 10 MB`. |
| **Optional Lazy `2048×2048` Desktop PBR & Splat Hardening** | `scripts/build_pbr_ktx2_materials.py`, `viewer/src/scene/TilesViewport.ts`, `viewer/src/main.ts`, `viewer/index.html` | Auto-discovers `toktx` and adds `--tier {1k,2k}`, `--out-dir`, `--materials`, `--sync-viewer-2k` (`2k` defaults to `.gitignore`d `data/raw/materials_ktx2_2k/`; smoke-tested 2 sets + 4×4 interior atlas = `2.57 MB` with real `toktx v4.4.2`, leaving `r2_dist` unchanged). Adds lazy `setPbrTier()` (zero 2K fetches at startup, same `CHRONO_PBR_CACHE_KEY` & `8/16` samplers, full texture disposal), accessible toggle (`aria-pressed="false"`, `aria-live="polite"`), `?pbr=2k`, `?splat_enu=x,y,z`, and `disposeSplat()` cleanup on swap/pilot switch/dispose. |
| **Unified Orchestrator, Tests & Docs** | `scripts/run_p2_hamtaro_orchestrator.py`, `tests/test_p2_gpu_vault_pipeline.py`, `docs/HAMTARO_GPU_HANDOFF.md` | Preflight receipt verified (`overall_status: ok`, `execution_mode: cpu_only`, `adr019_doris_extractor_enabled: false`, `colormnet_blocked: true`, `sanborn_1931_raster_allowed_as_of: false`, `cloudflare_public_deploy_status: HELD`). Added 9 P2 tests; full suite **49/49 PASS** (`37.66 s`). |

### Final Verification Summary (`p2-gpu-vault-pipeline`)
- `validate_research.py --strict --status`: **22/22 PASS**
- `validate_wave6_schemas.py --strict --check-findings`: **5/5 + 11/11 PASS**
- `validate_reconstruction_policy.py --strict`: **279/279 tiles, 5/5 protected, 0 violations** (`active=14.68 MB`, `total=19.01 MB`)
- `pytest -v tests/`: **49/49 PASS** (`37.66 s`)
- `viewer` build (`tsc --noEmit && vite build`): **0 errors** (`1.50 s`)
- Rebuilt P2 Chromium `qa_viewer.py`: **0 console or page errors**, all 8 views `< 250` draws, all 4 picking assertions passed.
- Invariants: **0 diffs** on all 8 protected immutable files vs `1e24ee6`; **0 files > 10 MB**; **0 `Argon` dirs**; `r2_dist/`, `viewer/public/`, and `infra/03_cloudflare_r2_cors_policy.json` untouched.

---

## 4. Hardware Boundary & Next Commands on `hamtaro` (RTX 5090 `sm_120`)

Tasks requiring `hamtaro` hardware / `G:\` cold vault (not executed on CPU-only `devbox`):
1. Bulk cold-vault staging into `G:\Arcanum\projects\ChronoNYC_4D\vault\` (`DA_WISE_GML.zip`, target `7sc8-jtbz` LiDAR LAZ tiles, uncropped USGS EROS 1954–1980 stereo scans, Amber DORIS staging).
2. `SamGeo2` (`SAM 2`) GPU inference + live `GEMINI_API_KEY` tiled VLM Sanborn vectorization.
3. `MicMac v1.2.0` (`mm3d`) multi-epoch `ReSampFid` + `Time-SIFT` stereo DSM generation.
4. `COLMAP 4.2.1+` (`ALIKED`/`DISK`) + standalone `gsplat >= 1.5.3` (`TORCH_CUDA_ARCH_LIST=12.0`) training + offline `gotiler` `.spz` packaging.
5. Full 16-set `2048×2048` desktop PBR pack build (`--tier 2k --sync-viewer-2k`) if desired for local desktop inspection.

See [HAMTARO_GPU_HANDOFF.md](HAMTARO_GPU_HANDOFF.md) for the exact copy-paste `hamtaro` WSL2 command sequence.
