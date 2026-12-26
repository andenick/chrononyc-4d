# ChronoNYC 4D

Open-source, provenance-tracked **4D historical reconstruction engine for New York City**, verified from Waves 1–5 research through Sprints 1–4 CPU/PostGIS/3D Tiles/Web Viewer execution.

## Dual Pilot Vertical Slices

1. **Pilot Zone A — South Bronx: Charlotte Street & Crotona Park East (1924–2026)**
   - Bronx Tax Blocks `2965–2978` (showcase: `2966`, `2967`, `2977`)
   - Live Socrata `BUILDING` (`5zhs-2jue`) + `MapPLUTO` (`64uk-42ks`) footprints joined in DuckDB 2.0 & PostGIS (`3DCityDB v5.2.0`), plus curated multi-era transitions (`1940` tenement → `1977` hollow masonry shell per NARA `NAID 176392` → `1985` Charlotte Gardens raised ranch per `HUD-3954`).
2. **Pilot Zone B — Brooklyn: Grand Army Plaza / Mount Prospect Ridge / 35 Eastern Parkway (1856–2026)**
   - Brooklyn Tax Blocks `1171`, `1172`, `1179`, `1183`, `1184` (showcase: `1172`, `1183`)
   - Live Socrata footprints + curated Mount Prospect Reservoir (`1856–1935`), Soldiers' & Sailors' Memorial Arch (`1892–2026`), and Brooklyn Public Library Central Library (`1941–2026`).

## Quick Start (Local CPU / Docker)

```bash
# 1. Python environment & verification gates
python3 -m venv .venv && source .venv/bin/activate
pip install pytest jsonschema numpy opencv-python-headless scipy duckdb pyproj shapely "psycopg[binary]" requests pillow
python3 scripts/validate_research.py --strict --status   # 22/22 PASS
PYTHONPATH=src pytest -v tests/                          # 13/13 PASS

# 2. Boot 3DCityDB v5.2.0 + PostGIS (port 5439) & apply lineage/EDTF schema
docker compose -f infra/02_docker_compose_3dcitydb_postgis.yml up -d
PGPASSWORD=change_me_local_only psql -h 127.0.0.1 -p 5439 -U chrononyc -d chrononyc_4d -v ON_ERROR_STOP=1 -f sql/001_chrononyc_4d_lineage_edtf.sql

# 3. Live Green-tier dual-slice ingestion (Socrata, NYC OTI ArcGIS Online orthos 1924/1951/1996/2024, LOC PD Sanborns)
PYTHONPATH=src python3 scripts/run_dual_slice_ingestion.py

# 4. Compile OGC 3D Tiles 1.1 packages & mirror assets into viewer/public/
PYTHONPATH=src python3 scripts/build_dual_slice_tilesets.py

# 5. Run production Vite + Three.js (3DTilesRendererJS 0.5.5 + Spark.js 2.x + MapLibre) viewer
cd viewer && npm install && npm run build && npm run preview -- --host 127.0.0.1 --port 4173
```

## Key Technical & Licensing Invariants (`ADR-001`..`ADR-010`)

- **3D Vertical Geodesy (`EPSG:2263+6360` → `EPSG:4978`)**: Always install NOAA `us_noaa_g2018u0.tif` (`GEOID18`) in PROJ (`-31.409 m` undulation verified at Charlotte St, `-31.856 m` at 35 Eastern Pkwy).
- **Strict Green/Amber/Red Firewall (`src/chrononyc/license_firewall.py`)**: Blocks NC/PRL weights (`SuperPoint`, `PerspectiveFields`, `EfficientLoFTR`, `DUSt3R`/`MASt3R`, `VGGT`, INRIA `gaussian-splatting`), enforces the `1931` US Sanborn PD rollover (`2027-01-01`) + *Feist* factual-vector-only rule post-1931, holds DORIS `REC-0040`/`REC-0041` in Amber staging, and blocks unattributed `"arson"` claims.
- **Orthophoto Note**: Legacy `maps.nyc.gov/xyz/1.0.0/photo/...` endpoints now return an HTTP 200 moved-service banner. `src/chrononyc/dual_slice_pipeline.py` uses NYC OTI's official keyless ArcGIS Online tile services (`Ortho_1924_Mosaic`, `NYC_Orthos_1951`, `Ortho_1996_Mosaic`, `NYC_Orthos_2024`) with strict `Content-Type` / magic-byte validation.
- **GPU Continuation on `hamtaro` (RTX 5090 `sm_120`)**: See [docs/HAMTARO_GPU_HANDOFF.md](docs/HAMTARO_GPU_HANDOFF.md) and [BUILDER_AGENT_BRIEF.md](BUILDER_AGENT_BRIEF.md).

## Repository Layout

- `src/chrononyc/` — Core Python modules (`edtf_parser`, `license_firewall`, `camera_calibration`, `procedural_glb`, `tileset_packager`, `shader_library`, `nyc_ingestor`, `dual_slice_pipeline`)
- `scripts/` — `validate_research.py`, `run_dual_slice_ingestion.py`, `build_dual_slice_tilesets.py`
- `sql/001_chrononyc_4d_lineage_edtf.sql` — 3DCityDB v5.2.0 companion schema (`valid_range`, `chk_public_export_firewall`, GiST index)
- `infra/` — WSL2 RTX 5090 bootstrap script, Docker Compose, Cloudflare R2 CORS policy
- `r2_dist/` — Firewall-verified OGC 3D Tiles 1.1 dual-slice packages ready for Cloudflare R2
- `viewer/` — Production Vite + TypeScript + Three.js + `3DTilesRendererJS 0.5.5` + `Spark.js 2.x` + `MapLibre GL` web viewer (plus Wave 5 standalone HTML labs under `viewer/public/labs/`)
- `research/` — Validated `WS01`–`WS10` reports, JSON schemas, and `ADR-001`..`ADR-010`
- `tests/` — 13 unit & integration tests
