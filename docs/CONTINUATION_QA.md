# ChronoNYC 4D continuation QA

Local work on main at `1e24ee69caeadf3663e6333a689863d0c1130791`, 26 December 2026. Cloudflare Pages and R2 deployment remain held. No Google Drive uploads.

## Verification

The four baseline checks ran before source edits. The first pair of fixes also passed headless Chromium selection checks before the P1 work began.

| Gate | Baseline | Rebuilt |
| --- | ---: | ---: |
| Research reports and artifacts | 22/22 | 22/22 |
| Wave 6 schemas and findings | 5/5 + 11/11 | 5/5 + 11/11 |
| Strict Policy v2.0 | 259/259 | 279/279 |
| pytest | 31/31 | 40/40 |

The Arch and Central Library placement offsets were 0.03 m and 0.02 m. All five protected structures had zero window violations. The Arch's inspector reported `allow_shader_windows = false`. The independent GLB regression checks all 128 Library survey coordinates, five materials and selective style 6 on the wings. The protected files have no diff against the base revision.

The production build passed eight views in 1440 × 900 headless Chromium with zero console or page errors. Mouse clicks on both the canvas and minimap resolved LP-00821 and LP-01963. The inspector showed Policy v2.0 in all four checks.

| Camera | Settled draw calls |
| --- | ---: |
| Bronx 1977, 1940, 1986, 2026 | 72, 74, 170, 205 |
| Brooklyn 2026, 1924 | 197, 113 |
| Brooklyn west, overview | 131, 225 |

[Western frontage](assets/plaza_west_2026.png) · [Plaza overview with 95 active buildings](assets/plaza_overview_2026.png)

## Geometry and selection

- The renderer updates attached scene transforms for picking, excludes hidden geometry and samples a three-pixel margin after a miss. Both views use the same IDs and inclusive ISO dates. A minimap selection can resolve a building outside the current camera view.
- The Brooklyn survey includes blocks 1060, 1064 and 1066, plus 1062 for 25 Plaza Street West and 1169 and 1170 for the eastern frontage. The renderer adds 20 frontage and corner buildings. The overview shows the built rim and open park approaches. The study area omits back streets and surrounding neighborhoods.
- The Library uses the DOITT BIN 3029665 ring. LP-01963 distinguishes the 50-foot entrance from the 40-foot screen. The model has 15 bronze-framed panels. Heights and ornament placement remain reconstructions.
- Street-facing geometry has 824 Bronx and 740 Brooklyn sill and lintel instances and 56 fire escape landings across Bronx blocks 2966, 2967 and 2977. The ruin shell has broken masonry edges and exposed floor bands. The Boston Road and Eastern Parkway rail pairs are Class C estimates shown from 1900 through 1950. Individual service dates and alignments remain unverified.
- The building shader retains its eight fragment samplers. The viewer reserves 32 draws for other scene elements. When building passes would exceed 218 it combines distant ordinary building primitives under the primary material, preserving triangles and per-face policy data. Selected buildings, landmarks and ruins keep their materials. A 1200 × 740 overview dropped from 281 to 228 draws for the same 89 visible tiles. These figures measure settled views in Chromium with SwiftShader.
- Local payloads measured 14.68 MB active and 19.01 MB total. Both pilots' local tiles, map files and terrain match their viewer copies byte for byte.

## Evidence and limits

NYC DOB produced 266 ten-digit rollups. The policy audit counts 100 enriched Bronx dossiers and 163 Brooklyn dossiers. Blank, zero, malformed and genuinely oversized lots are excluded. The 003 enrichment runner also loads cited facts into the existing 002 tables.

The local database has 246 detail states and 116 claims. The expansion adds 236 current survey states, 101 LPC inventory matches on both BIN and BBL, and eight facts from LPC reports, the NYPL 1901 Sanborn plate and Columbia's 1919 Real Estate Record. See [source locators](../data/curated/archival_evidence.json). Block-level evidence stays at block level. The new survey states cover 2026 only and skip overlapping curated timelines. Model tiers follow the existing building grammar and survey classifications. They do not establish the historic color of every individual facade.

| PostGIS readiness view | Distinct buildings | T1–T2 facade | C1–C2 color | LoD2.5–3 |
| --- | ---: | ---: | ---: | ---: |
| Bronx before | 2 | 100% | 100% | 100% |
| Bronx after | 137 | 100% | 91.2% | 100% |
| Brooklyn before | 3 | 100% | 100% | 66.7% |
| Brooklyn after | 104 | 100% | 99% | 99% |

Coverage grew while the color percentages fell in the larger sample. The streamed tile sample is separate. Its Brooklyn C1–C2 share grew from 68.4% to 70.8% and the Bronx stayed at 86.9%.

DORIS remains disabled under ADR-019. ColorMNet is blocked. The 1931 Sanborn raster cutoff stays at 1 January 2027. The archival claims contain zero arson tags. The new evidence records contain facts and source links only.

## Aerial registration

[Control points](../data/curated/aerial_gcps.json) pair manually identified pixels with 16 NYC Planimetric Curbs features per pilot. MapPLUTO identifies the tax lots. NYC dataset 5xvt-8cbk supplies the actual curb geometry. All four historical mosaics had 36 of 36 zoom-18 tiles. The registration uses inverse affine sampling, with a leave-one-out check against the uncorrected images.

| Pilot | 1924 RMSE in m | 1951 RMSE in m |
| --- | ---: | ---: |
| Bronx | 4.71 → 3.56 | 3.81 → 3.32 |
| Brooklyn | 4.44 → 1.54 | 4.94 → 2.02 |

These errors measure curb alignment. The earlier Arch shadow discrepancy has no independent shadow control. All four colorizations retained `max_delta_L = 0.0` before KTX2 encoding. The modern imagery is unchanged.

## Reproduction

Use the [handoff setup](ASTRA_AGENT_CONTINUATION_HANDOFF.md) with the NOAA GEOID18 grid, Shapely 2.1 or later, KTX-Software 4.4.2 on PATH, and local PostGIS migrations 001–003. A new database also needs the Wave 6 findings loaded as in the handoff. Enrichment and database tests use the populated pilot database. For a live refresh with existing orthophotos, use the following commands from the repository root.

```bash
source .venv/bin/activate
export PYTHONPATH=src
python scripts/run_dual_slice_ingestion.py --buildings-only
python scripts/run_dossier_enrichment.py
python scripts/build_map_pyramids.py
python scripts/build_dual_slice_tilesets.py
python scripts/validate_research.py --strict --status
python scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings
python scripts/validate_reconstruction_policy.py --strict
pytest -q tests/
(cd viewer && npm ci && npm run build && npm run preview)
```

From a second terminal with Python Playwright and Chromium installed, run `python3 scripts/qa_viewer.py --screenshots /tmp/chrononyc-qa`. It checks the real inspector after mouse clicks on the Arch and Library in each view, the draw budget at eight camera and date combinations, and console and page errors. The Vite build emits a chunk size warning and the local AnyIO pytest plugin emits a deprecation warning.
