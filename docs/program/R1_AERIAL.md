# R1 · Union Square and Astoria orthophotos

**Private evidence only. No registration or reconstruction accepted.** All eight study windows are now available for inspection. Keep the native georeference as the baseline. Three trial translations reduced measured curb errors slightly, with gains smaller than the uncertainty in reading the source. Neither 1924 nor 1951 supports a corrected parcel overlay. The images cannot establish building identities, construction dates, facade heights or a street closure.

## What was acquired

The [OTI center probes](../../research/expansion/aerial.json) identify the NYC Office of Technology and Innovation [1924](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer), [1951](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer), [1996](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1996_Mosaic/MapServer) and [2024](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer) services. Credit NYC OTI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). ChronoNYC 4D cropped, reprojected and resampled each layer. Dates are source layer years. The assembly timestamp is separate and exact exposure days remain unknown. Public export remains held.

Each year uses 36 z18 tiles at Union Square and 30 at Astoria. All 264 decoded, with matching center hashes and no missing or transparent sampling support. This check cannot detect opaque gaps. Source bytes, unwarped mosaics, full resolution PNGs, JPEGs and world files stay under the local directory. The [receipts](../../research/r1/aerial/) contain URLs, hashes, dimensions and registration details. The four years per neighborhood retain separate receipts and files.

| Slug | West, south, east, north in local metres | Metres per pixel east, south |
| --- | --- | --- |
| union_square | −251.38, −289.73, 253.38, 287.69 | 0.49293, 0.56389 |
| astoria_33_31 | −245.41, −269.68, 246.49, 271.34 | 0.48037, 0.52834 |

The 1024 × 1024 grid is **non-square in ground units**. Use the full box edges, grid north up, on EPSG:32618 axes relative to the WGS84 anchor transformed to UTM. Zero-based pixel center (u,v) maps to local (west + (u + ½) dx, north − (v + ½) dy). Each target center is transformed to EPSG:3857 before bilinear sampling. World files encode absolute UTM centers and a negative vertical step. Assign EPSG:32618 explicitly.

## Inspection log

I inspected all eight native views at equal extents with a 50 px reference grid, then compared 2× crossing crops with 10 px ticks. This is a visual triage record. Human verification, scene renders and the [camera plan](../../research/program/camera_plan.csv) gates remain open. Coordinates below are approximate image pixels on their own year's grid.

| Window | Observed appearance | Consequence for review |
| --- | --- | --- |
| Union 1924 | The park has broad light radial paths around a round feature near (517,515). A bright stripe obscures northern paths near row 420. Another thin line runs near row 90. | Exclude both bands. For V-MN-01/05 compare unmasked sectors separately. Do not identify the round feature or interpolate paths across a gap. |
| Union 1951 | A light rectangular area and a transverse strip with small repeated dark marks span the north end near (600,375). A smaller dark point is visible near (538,497). A broad deep shadow crosses the south tip. | Compare north-end geometry against independently dated 1930s plans for V-MN-07. A change in paving, shadow or vegetation cannot measure a grade change. |
| Union 1996 | Dense green crowns hide many paths. South of E 14th between Broadway and Fourth Avenue, a large, relatively uniform pale quadrilateral around (517,844) contrasts with the broken roof textures in 1951 and 2024. | Preserve this block as a time-specific check. Check permits and construction imagery before assigning vacancy or demolition. |
| Union 2024 | Branches and darker ground are visible through the canopy. The north plaza near (600,326) shows a repeated light paving pattern. Round pale forms flank the southern arc. | V-MN-10/11 need field or dated ground views. Resolve seasonal canopy differences before proposing tree loss. Never infer market activity from stripes. |
| Astoria 1924 | At the target crossing near (538,515), relatively open dark strips extend north on both sides of 33rd. A bright bare-looking area lies near (458,750). A separate strong dark diagonal crosses 31st Avenue well west of the target. | Hold 33rd–34th's northern block face out of rowhouse modeling. The western corridor belongs in V-QN-04, separate from the 33rd Street corner. |
| Astoria 1951 | Long repeated roof rows occupy much of the earlier open pattern, including north of 31st Avenue between 33rd and 34th. Strong contrasts separate bright sidewalks from darker roadways. | V-QN-10 can test a broad infill interval. The layer cannot prove a specific lot, date, address or occupancy. |
| Astoria 1996 | Light and dark roof groups follow the long parallel blocks. Near (130,610) east of the western diagonal corridor a long light patterned strip is visible. | Compare this strip separately with later roof shapes, avoiding a claim about use. At (510,513) inspect all four approaches. |
| Astoria 2024 | Repeated bright roofs cover much of the same street grid. Crosswalk stripes appear near (508,512). The western corridor is still distinct. | V-QN-05/06/07 require separate address, curb and DOT records. A single exposure cannot show recurring Open Street hours or 2025 completion. |

**Source defect.** In Union 1924 the opaque white band spans rows 423–431 at u=0 and 406–421 at u=1023. The thin line runs from approximately (0,99) to (1023,79). The conservative exclusion mask marks 34,820 pixels, 3.32% of the frame. It includes safety margins. The native files preserve the defects. In each private `YEAR-exclude.png` white means exclude. A blank mask elsewhere means no manually identified band, without guaranteeing that every pixel is reliable.

## Independent diagnostics and rejected corrections

The first pass compared visually estimated road axes with [CSCL](https://data.cityofnewyork.us/d/inkn-q76z) vertices. Eight crossings per layer, 64 readings total, with no fit. The reference grid was visible. These readings are exploratory and cannot serve as sealed curb checks. Nearest-rank p95 equals the maximum at n=8. Signed vectors, per-feature references, quadrants and a +20 m east negative are in `review-YEAR.json`. All eight negatives exceed 4 m RMSE and 7 m p95. On the residual images yellow marks the CSCL reference and red the estimated crossing.

For the second pass, [the spatial split](../../research/r1/aerial/curb_split.json) was frozen before fitting. Four crossings and two opposite curb bends per crossing were reserved in each area. The request to [NYC Planimetric Curbs](https://data.cityofnewyork.us/d/5xvt-8cbk) returned 180 Manhattan and 99 Queens rows. The [curb observations](../../research/r1/aerial/curb_observations.json) were recorded on unshifted crops before solving. No guesses fill unreadable bends. These records use a different vector layer from CSCL and spatially separated fit and check regions. Both vectors and imagery come from OTI. The checks share the prior inspection of the full frames and are neither an independent survey nor a sealed human review.

The translation fit samples modern curb normals at up to one pixel spacing, excluding points within 160 px of any check bend and the 50 px border. Each integer sampling offset up to ±40 px per axis is scored by summed squared grayscale gradient along the normals divided by squared gradient magnitude plus 64. The fixed detector ignores contrast polarity and can lock onto parked cars, roofs, rail shadows or changed edges. The signed sampling offset tells the renderer where to sample in the native grid. Subtract it from each observed pixel before measuring post-fit errors. No orientation, scale or local warp was fit. The three complete candidates were resampled directly from the original tile collar. All baseline images are unchanged.

| Window | CSCL RMSE / p95 m | Visible bends / 8 | Sampling offset u,v px | Curb RMSE before → after m | Curb p95 before → after m | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| Union 1924 | 7.44 / 12.32 | 1 | −5, −5 | 3.14 → 1.51 | 3.14 → 1.51 | Hold, seven unreadable |
| Union 1951 | 6.60 / 8.34 | 0 | 20, −3 | — | — | Hold, no checks |
| Union 1996 | 2.53 / 3.10 | 8 | 0, −1 | 2.58 → 2.16 | 3.12 → 2.83 | Trial only |
| Union 2024 | 0.80 / 1.40 | 0 | −6, −29 | — | — | Reject large implausible shift, dark crossings |
| Astoria 1924 | 12.75 / 17.26 | 4 | 16, 14 | 12.08 → 10.00 | 14.12 → 11.20 | Hold, four unreadable and outside tolerance |
| Astoria 1951 | 6.32 / 8.73 | 8 | −15, −27 | 6.48 → 10.52 | 8.64 → 11.96 | Reject regression |
| Astoria 1996 | 1.41 / 2.67 | 8 | 0, −3 | 2.50 → 2.19 | 4.82 → 4.10 | Trial only |
| Astoria 2024 | 0.93 / 1.27 | 8 | −1, −2 | 1.65 → 1.43 | 2.81 → 2.42 | Trial only |

The 3 numerical improvements are 0.22–0.41 m. A single source-grid pixel is approximately 0.5 m. Reading a broad, rounded curb manually can vary by several pixels. Keep every trial out of the default scene. Red and cyan arrows on `YEAR-check.png` show before and after errors. The [full point ledger](../../research/r1/aerial/) includes all missing observations and the failed Queens fit.

**Remaining G requirements.** None of the eight epochs has 12 individually verified stable fit points or eight independently surveyed and sealed historical check points. Dense gradient samples are correlated. Two ends of a crossing also share conditions. Those counts cannot stand in for independent landmarks. For a new attempt, obtain higher-resolution same-year exposures, dated curb or utility plans and independent surveyed corners outside the inspected windows. Resolve post-redesign and shadowed faces separately. Preserve new holdouts before any parameter choices, report leave-one-out fit errors and validate full-frame seams and disjoint faces using [the registration protocol](VISUAL_REVIEW.md). Do not recycle these checks to tune a second solver.

## Reproduce privately

Run from the checkout with NumPy, OpenCV, Pillow, pyproj, requests and pytest. The initial run fetches only the registered OTI windows and two NYC Open Data extracts. Cached reruns use pinned sources. Keep the output outside the repository and sync folders.

```sh
python scripts/r1_aerial.py /workspace/scratch/r1-aerial
python scripts/r1_aerial_review.py /workspace/scratch/r1-aerial
python scripts/r1_aerial_align.py /workspace/scratch/r1-aerial
python -m pytest -q tests/test_r1_aerial.py
```

The optional `--record` switch writes only metadata to the checkout. Per-slug local names use `YEAR.png`, `YEAR.jpg`, `YEAR.pgw`, `YEAR.jgw`, `YEAR.json`, `YEAR-residuals.png`, `YEAR-exclude.png`, `YEAR-check.png` and, where eligible, `YEAR-candidate.jpg`. A candidate uses the same target extent as its native image. The private `raw/YEAR/` directory retains source tiles and unwarped mosaics. No publication, outreach, Drive transfer or public export is part of this process.
