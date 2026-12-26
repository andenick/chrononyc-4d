# `hamtaro` RTX 5090 GPU & Local Vault Handoff Guide

Everything CPU-runnable for **ChronoNYC 4D Sprints 1–10 and Reconstruction Policy v2.0** has already been built, verified, and pushed from the cloud Linux VM (see [ASTRA_AGENT_CONTINUATION_HANDOFF.md](ASTRA_AGENT_CONTINUATION_HANDOFF.md) and `docs/handoff/RECEIPT_20261226_CHRONONYC_4D_POLICY_V2_RECONSTRUCTION.json`). This guide contains exact copy-paste commands to continue the **RTX 5090 (`sm_120`) GPU**, **cold vault (`>64 MB`)**, and **optional Cloudflare R2/Pages deploy** stages locally on `hamtaro`.

---

## 1. Local Storage Topology (Windows 11 Pro PowerShell)

> **HARD RULE**: Never store files `>64 MB` inside any Google Drive–synced folder (`My Drive/Arcanum/`). Never create `Argon`-named directories.

```powershell
# Hot Druck workspace (clone repo here)
New-Item -ItemType Directory -Force -Path `
  "D:\Arcanum\Projects\ChronoNYC_4D\Inputs", `
  "D:\Arcanum\Projects\ChronoNYC_4D\Technical", `
  "D:\Arcanum\Projects\ChronoNYC_4D\Outputs"

# Cold vault on 20 TB USB G-DRIVE (>64 MB archives & Amber DORIS rasters)
New-Item -ItemType Directory -Force -Path `
  "G:\Arcanum\projects\ChronoNYC_4D\vault\citygml", `
  "G:\Arcanum\projects\ChronoNYC_4D\vault\lidar_2017", `
  "G:\Arcanum\projects\ChronoNYC_4D\vault\usgs_aerials", `
  "G:\Arcanum\projects\ChronoNYC_4D\vault\doris_amber"

# Clone the verified public repo pushed from the cloud VM
git clone https://github.com/andenick/chrononyc-4d.git "D:\Arcanum\Projects\ChronoNYC_4D\Technical\repo"
```

---

## 2. WSL2 Ubuntu 24.04 Blackwell (`sm_120`) Bootstrap & PostGIS

```bash
cd /mnt/d/Arcanum/Projects/ChronoNYC_4D/Technical/repo

# Runs NVIDIA CUDA 12.9 (NEVER Ubuntu apt CUDA 12.0!), GEOID18 grid, PyTorch >=2.7+cu128,
# standalone gsplat >=1.5.3 (Apache-2.0), SamGeo (SAM 2), ALIKED/LightGlue, HLoc, GeoCalib
bash infra/01_bootstrap_wsl2_rtx5090_blackwell.sh

source "${HOME}/chrononyc_4d_env/.venv/bin/activate"
pip install pytest jsonschema numpy opencv-python-headless scipy duckdb pyproj shapely "psycopg[binary]" requests pillow

# Verify gates on hamtaro
python3 scripts/validate_research.py --strict --status
python3 scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings
PYTHONPATH=src python3 scripts/validate_reconstruction_policy.py --strict
PYTHONPATH=src pytest -v tests/

# Boot local 3DCityDB v5.2.0 + PostGIS on 127.0.0.1:5439 and apply schemas 001 -> 002 -> 003
docker compose -f infra/02_docker_compose_3dcitydb_postgis.yml up -d
for f in \
  sql/001_chrononyc_4d_lineage_edtf.sql \
  sql/002_chrononyc_4d_hyperdetail_seasonal.sql \
  sql/003_chrononyc_4d_reconstruction_dossier.sql; do
  PGPASSWORD=change_me_local_only psql -h 127.0.0.1 -p 5439 -U chrononyc -d chrononyc_4d -v ON_ERROR_STOP=1 -f "$f"
done

# Re-run live dual-slice Green-tier ingestion, weather/dossier enrichment & compile tilesets
PYTHONPATH=src python3 scripts/run_dual_slice_ingestion.py
PYTHONPATH=src python3 scripts/run_sprint5_ingestion.py
PYTHONPATH=src python3 scripts/run_dossier_enrichment.py
PYTHONPATH=src python3 scripts/build_dual_slice_tilesets.py
```

---

## 3. Deferred GPU & Heavy Cold-Vault Stages

1. **Cold-Vault `>64 MB` Downloads (`G:\Arcanum\projects\ChronoNYC_4D\vault\`)**:
   - `vault/citygml/`: `DA_WISE_GML.zip` (~916 MB) — clip Bronx Blocks `2965–2978` and Brooklyn Blocks `1171–1184` referencing `mkturkcan/valdrada` (MIT, formerly `boundless-nyc`).
   - `vault/lidar_2017/`: NYC 2017 Topobathymetric LiDAR (`7sc8-jtbz`, ~180 GB full city — download target LAZ tiles only).
   - `vault/usgs_aerials/`: USGS EROS analog stereo frame scans (`1954`, `1966`, `1974`, `1980`) with intact fiducial borders (**never pre-crop fiducials!**).
   - `vault/doris_amber/`: NYC DORIS `REC-0040`/`REC-0041` rasters and Richmond DSL Mapping Inequality GeoJSON (`CC-BY-NC`) — **keep `export_allowed_public_tiles = false`**.
2. **Sanborn `SamGeo` (`SAM 2`) + Tiled Gemini VLM Extraction**:
   - Re-query LOC Sanborn IIIF manifests (`https://www.loc.gov/collections/sanborn-maps/`) once LOC HTTP 520/503 clears, ingest `<=1930` PD sheets (`1931` enters US PD on `2027-01-01`).
   - Run `SamGeo` (`SAM 2`) polygon segmentation + `768×768` tiled Gemini VLM JSON extraction for story counts, construction material, and *Feist* (`499 U.S. 340`) pure factual footprint vectors on post-1931 sheets (**zero raster redistribution**).
3. **`MicMac v1.2.0` (`CeCILL-B`) `ReSampFid` + Joint Multi-Epoch `Time-SIFT` DSM**:
   - Run on uncropped USGS EROS stereo frames (`1954`→`1966`→`1974`→`1980`) to extract true roof and lot-clearance elevations (`EPSG:2263+6360` → `EPSG:4978`).
4. **`colmap 4.2.1+` + Standalone `gsplat >= 1.5.3` + Offline `gotiler` (`AGPL-3.0`)**:
   - Use **ONLY** `ALIKED` (BSD-3) / `DISK` (Apache-2.0) features — **never** `SuperPoint`, `PerspectiveFields`, `EfficientLoFTR`, `DUSt3R`/`MASt3R`, `VGGT`, or INRIA `gaussian-splatting`.
   - Train selective hero-block splats with `gsplat >= 1.5.3` (`TORCH_CUDA_ARCH_LIST="12.0"`), package offline with `mfbonfigli/gotiler` (`AGPL-3.0` local CLI only) into `KHR_gaussian_splatting` + `.spz`, and drop `.spz` files into `viewer/` (via `?splat=<url>&splat_enu=x,y,z` or **Load Local .spz / .ply** button).

### Turnkey P2 Orchestrator & Stage CLIs (Added on Branch `p2-gpu-vault-pipeline`)

All CPU-verifiable guardrails, license firewalls, DAG generators, and the optional `2048×2048` desktop PBR tier are implemented and tested in `tests/test_p2_gpu_vault_pipeline.py` (see [P2_CONTINUATION_REPORT.md](P2_CONTINUATION_REPORT.md)). On `hamtaro` WSL2:

```bash
export PYTHONPATH=src
export PATH="${HOME}/.local/ktx/bin:${PATH}"

# 1. Unified preflight (checks RTX 5090 sm_120, GEOID18, ADR-019/ColorMNet/Sanborn 1931 guards, binaries)
python3 scripts/run_p2_hamtaro_orchestrator.py --preflight --dry-run \
  --vault-root /mnt/g/Arcanum/projects/ChronoNYC_4D/vault

# 2. Cold-vault validation, CityGML pilot clip, LiDAR plan & USGS fiducial check
python3 scripts/run_p2_vault_stage.py --vault-root /mnt/g/Arcanum/projects/ChronoNYC_4D/vault \
  --pilot eastern_pkwy --clip-citygml /mnt/g/Arcanum/projects/ChronoNYC_4D/vault/citygml/DA_WISE_GML.zip

# 3. Sanborn SamGeo (SAM 2) + 768x768 Gemini VLM Feist vectorization (GEMINI_API_KEY from env only)
python3 scripts/run_p2_sanborn_vectorize.py --pilot charlotte_st --pub-year 1931 --backend samgeo2 --probe-loc

# 4. MicMac v1.2.0 (CeCILL-B) ReSampFid + Time-SIFT multi-epoch DSM (uncropped USGS frames required)
python3 scripts/run_p2_micmac_timesift.py --pilot charlotte_st \
  --vault-usgs /mnt/g/Arcanum/projects/ChronoNYC_4D/vault/usgs_aerials/charlotte_st --execute

# 5. COLMAP 4.2.1+ (ALIKED/DISK) + standalone gsplat >=1.5.3 + offline gotiler -> Spark.js .spz
python3 scripts/run_p2_splat_pipeline.py --pilot charlotte_st --hero-block 2966 \
  --feature-extractor aliked --execute

# 6. Optional lazy 2048x2048 desktop PBR pack (stays outside r2_dist; opt-in local viewer copy only)
python3 scripts/build_pbr_ktx2_materials.py --tier 2k --sync-viewer-2k
# Open viewer with ?pbr=2k or click "Desktop 2K PBR (Lazy)" in the shader panel (1K remains default)
```

---

## 4. Optional Cloudflare R2 + Pages Production Deploy (HELD Pending User & Community Review)

1. Apply `infra/03_cloudflare_r2_cors_policy.json` to your Cloudflare R2 bucket and upload `r2_dist/pilot_zone_a_charlotte_st/` and `r2_dist/pilot_zone_b_eastern_pkwy/`.
2. Confirm HTTP `206 Partial Content` Byte-Range headers return cleanly for `.pmtiles` and `.spz`.
3. Build and deploy `viewer/dist/` to Cloudflare Pages (every file in `viewer/dist/` is already verified `< 5 MB`, well under the `25 MiB` Pages limit).
