# `hamtaro` RTX 5090 GPU & Local Vault Handoff Guide

Start with the [CPU review and limits](P2_CPU_REVIEW.md). The cloud run tested the planning tools and local 2K tier. GPU execution and the physical vault remain unverified. Cloudflare Pages and R2 are **HELD**. Keep datasets off Drive.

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

# Clone P2. Apply the local CPU review bundle if the remote still points to 27dca5b.
git clone --branch p2-gpu-vault-pipeline https://github.com/andenick/chrononyc-4d.git "D:\Arcanum\Projects\ChronoNYC_4D\Technical\repo"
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
   - Run `SamGeo` (`SAM 2`) polygon segmentation + `768×768` tiled Gemini VLM JSON extraction for story counts, construction material, and *Feist* (`499 U.S. 340`) pure factual footprint vectors on sheets beyond the active cutoff (**zero raster redistribution**).
3. **`MicMac v1.2.0` (`CeCILL-B`) `ReSampFid` + Joint Multi-Epoch `Time-SIFT` DSM**:
   - Run on uncropped USGS EROS stereo frames (`1954`→`1966`→`1974`→`1980`) to extract true roof and lot-clearance elevations (`EPSG:2263+6360` → `EPSG:4978`).
4. **`colmap 4.2.1+` + Standalone `gsplat >= 1.5.3` + Offline `gotiler` (`AGPL-3.0`)**:
   - Use **ONLY** `ALIKED` (BSD-3) / `DISK` (Apache-2.0) features — **never** `SuperPoint`, `PerspectiveFields`, `EfficientLoFTR`, `DUSt3R`/`MASt3R`, `VGGT`, or INRIA `gaussian-splatting`.
   - Train selective hero-block splats with `gsplat >= 1.5.3` (`TORCH_CUDA_ARCH_LIST="12.0"`), package offline with `mfbonfigli/gotiler` (`AGPL-3.0` local CLI only) into `KHR_gaussian_splatting` + `.spz`, and drop `.spz` files into `viewer/` (via `?splat=<url>&splat_enu=x,y,z` or **Load Local .spz / .ply** button).

### P2 preflight and planning commands

Read `overall_status` and `missing_prerequisites` in the receipt. A successful planning command can report `blocked`. The orchestrator validates topology and plans Sanborn tiles. It does not download the archive or extract plates. The following MicMac and splat commands generate plans only. Resolve the [integration gaps](P2_CPU_REVIEW.md#before-gpu-execution) before attempting execution.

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
python3 scripts/run_p2_sanborn_vectorize.py --pilot charlotte_st --backend cpu_dry_run --probe-loc
# Actual extraction requires a verified, north-up georeferenced image and matching provenance.
# Supply --image, --plate-id, --source-url, --pub-year and --bounds-wgs84 WEST SOUTH EAST NORTH.
# SamGeo2 writes local mask vectors for review. Gemini is a separate external request.
# Send crops only when permitted by the source terms and project owner.

# 4. MicMac v1.2.0 (CeCILL-B) ReSampFid + Time-SIFT multi-epoch DSM (uncropped USGS frames required)
python3 scripts/run_p2_micmac_timesift.py --pilot charlotte_st \
  --vault-usgs /mnt/g/Arcanum/projects/ChronoNYC_4D/vault/usgs_aerials/charlotte_st --plan-only

# 5. COLMAP 4.2.1+ (ALIKED/DISK) + standalone gsplat >=1.5.3 + offline gotiler -> Spark.js .spz
python3 scripts/run_p2_splat_pipeline.py --pilot charlotte_st --hero-block 2966 \
  --feature-extractor aliked --plan-only

# 6. Optional lazy 2048x2048 desktop PBR pack (stays outside r2_dist; opt-in local viewer copy only)
python3 scripts/build_pbr_ktx2_materials.py --tier 2k --sync-viewer-2k
# Open viewer with ?pbr=2k or click "Desktop 2K PBR (Lazy)" in the shader panel (1K remains default)
```

---

## 4. Release held

Keep public Cloudflare Pages and R2 deployment **HELD** through [community review and explicit human sign-off](ethics/P3_REVIEW_LOG.md#release-gate). A local viewer build with the optional 2K pack includes that directory in `dist`. Keep the pack out of any future default distribution and recheck its budget independently.
