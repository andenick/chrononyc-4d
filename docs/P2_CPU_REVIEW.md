# P2 cloud verification and South Bronx review

Base revision `27dca5b9078bd0c0ea1ed452257642d34da7f6be` on `p2-gpu-vault-pipeline`. **Public Cloudflare Pages and R2 remain HELD.** No Drive uploads, outreach or community approval. The [review packet](ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md) pairs four screenshots with questions for residents and archivists. The [internal log](ethics/P3_REVIEW_LOG.md) tracks invitations, unresolved questions and release conditions.

## What ran

| Check | Result |
| --- | --- |
| Strict research and Wave 6 | 22/22, 5/5 schemas and 11/11 findings |
| Reconstruction Policy v2.0 | 279/279 tiles, five zero-window locks, zero violations. Active 14.68 MB, total 19.01 MB |
| pytest | 55 passed, including six additional tests. One AnyIO deprecation warning |
| Viewer | TypeScript and Vite production build passed with a chunk-size warning. Chromium with SwiftShader at 1440 × 900 reported zero console or page errors |
| Draw calls | Bronx 1977, 1940, 1986, 2026 recorded 72, 74, 170, 205. Brooklyn 2026, 1924, west, overview recorded 197, 113, 135, 225 |
| Interaction | LP-00821 and LP-01963 picked in 3D and on the minimap. LP-00821 showed LOCKED OFF and false for shader windows |
| Desktop materials | KTX validation passed for 49 local 2048² textures, 16 sets plus atlas. No 2K requests at startup, all 49 on demand, switch back to 1K passed. The optional pack is ignored by Git and excluded from R2 budgets |
| Preflight | **Blocked** on the cloud CPU. No mounted vault, RTX 5090, Gemini key, mm3d, PDAL, COLMAP or gotiler. A test transform used the GEOID18 grid `us_noaa_g2018u0.tif` |

Use the [handoff](HAMTARO_GPU_HANDOFF.md) for preflight and the optional local texture build. Run `npm run build` and `npm run preview` in `viewer/`, then `python scripts/qa_viewer.py --check-2k` from the root against the loopback preview. Omit the flag for a default-only build.

## Bounded data checks

Both previous NOAA 8483 raster URLs returned HTTP 404. The [NOAA 9307 bare-earth product](https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/be_NYC_030.tif) matched the existing terrain manifests. Ran the planner's GDAL commands with range reads and full transformed bounding boxes. GDAL reported 100% valid cells for each native-resolution clip and a separate 257 × 257 bilinear check.

| Pilot | Tile | Native pixels | Native band min–max |
| --- | --- | --- | --- |
| Charlotte Street | be_NYC_030 | 2283 × 2274 | 42.27–129.26 |
| Eastern Parkway | be_NYC_020 | 2286 × 2278 | 95.09–199.65 |

These local files are terrain rasters. They cannot supply roof heights, raw LAZ points or historical elevation change. No bulk vault ingestion occurred.

The [LOC collection](https://www.loc.gov/collections/sanborn-maps/?fo=json) returned HTTP 403. [NYPL Bronx volume 14, plate 39](https://api-collections.nypl.org/manifests/1cdfd490-c5fc-012f-d90e-58d385a7bc34) returned HTTP 200. The 1901 dry run planned nine example crops and extracted zero records. The 1931 preflight examples exercise policy only. Raster eligibility begins 2027-01-01 for 1931. Live processing requires actual plate metadata. SamGeo2's mask-to-vector interface was tested with a stand-in. No imagery was sent to Gemini.

## Arch and transit evidence

Run `PYTHONPATH=src python scripts/check_p2_alignment.py` for the [recorded measurements](handoff/P2_ALIGNMENT_CHECK.json). The repeat download reproduced the report. The script checks the hash of the unwarped 1024-pixel [NYC OTI 1924 aerial mosaic](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer) assembled from 36 zoom-18 tiles, then queries [NYC Street Centerline](https://data.cityofnewyork.us/d/inkn-q76z). The image and street datasets can change.

**Soldiers’ and Sailors’ Arch.** Across six scan lines and four thresholds the midpoint between the two pier shadows fell 6.84–6.97 m east and 10.04 m north of the bounding-box center of surveyed BIN 3347227 after registration. This measures shadow displacement. The test uses the existing registration and lacks an independent solar direction, capture time and identified casting height. Placement error remains unknown. Retain the surveyed footprint and all registration controls. A dated flight log or a measured shadow of a nearby object with known height in that same exposure would permit a separate test.

**Rail illustrations.** Each modeled alignment was sampled at 101 equally spaced points including both endpoints against present-day named road centerlines in EPSG:32618.

| Route | Length | Median distance | 90th percentile | Maximum |
| --- | --- | --- | --- | --- |
| Boston Road | 826.1 m | 1.86 m | 3.74 m | 5.89 m |
| Eastern Parkway | 286.7 m | 3.39 m | 9.50 m | 11.07 m |

The [Bronx streetcar list](https://en.wikipedia.org/wiki/List_of_streetcar_lines_in_the_Bronx) and [Bx21 history](https://en.wikipedia.org/wiki/List_of_bus_routes_in_the_Bronx) offer leads for 1892 and bus replacement on August 21, 1948. These secondary references share a publisher and cannot date rail removal. [LPC LP-2314, printed page 11](https://s-media.nyc.gov/agencies/lpc/lp/2314.pdf) documents early electrification on Flatbush Avenue. It does not establish a track along the illustrated section of Eastern Parkway.

Keep both Class C overlays off by default. The 1900–1950 illustration window is a modeling choice. Confirm street-level alignment, opening, last service and removal separately with dated route sheets, engineering plans or photographs. Neither geometry nor dates were promoted to verified evidence.

## Before GPU execution

- Stage the actual DA_WISE archive, target raw LiDAR and intact stereo frames in the physical vault. Validate the quarantine and source terms. Topology alone cannot certify contents.
- MicMac needs per-pilot Appuis.xml, SaisieAppuis.xml, measured fiducials and at least two uncropped TIFFs for each of 1954, 1966, 1974 and 1980. Check ReSampFid outputs against downstream filenames and validate separate, aligned DSM products for each epoch. A joint Malt plan alone cannot establish a clearance delta.
- Confirm installed COLMAP 4.2.1+ and standalone gsplat 1.5.3+ versions, supply licensed images, and bridge ALIKED/DISK features and matches into the COLMAP database. Verify the trainer entry point, PLY export and offline gotiler CLI support for a standalone SPZ. The generated commands have untested handoffs. A manifest template is insufficient evidence of a usable splat.
- Keep ADR-019 disabled, Red models blocked and Amber sources quarantined. No public assets or attribution claims were added by these checks.
