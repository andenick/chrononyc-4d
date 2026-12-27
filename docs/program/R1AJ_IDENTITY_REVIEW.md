# Independent review of pilot aerial identity · R1AJ

**Scope frozen before visual and comparative pixel review.** I read MapLayerEngine.ts, aerialPins.json, the status labels, the swap driver and its preliminary reports. Verify every pin against both pilot builds, inspect paired desktop captures and shipped imagery, and independently compare the isolated canvas buffers against all eight shipped PNGs. Rank by counts of SIFT descriptor matches, grayscale, native dimensions, maximum 1,200 features per frame, L2 nearest distance below 75% of the second in the candidate source. No alignment or model fitting. Expect 2024 to lead in the earlier intercepted cases, 1996 on successful retry and fallback, 1924 on early-channel fallback, and no useful evidence in the error plane. A tie or weak lead remains ambiguous. Keep all frames, including failures. Compare summer diagnostic passes separately. No date, survey or appearance certification.

## Source identity and implementation

I checked SHA-256 on the files reached by the 20 distinct pins against both full builds in scratch, R1AF/a/full (index 41d90933…) and R1AJ/full (007e68fc…). All 40 comparisons matched. For each pilot this covers four 768 × 768 fallback PNGs, separate grayscale and illustrative KTX2 layers for 1924 and 1951, and one native KTX2 each for 1996 and 2024. Each maps manifest uses the expected pilot and tier 3 for the early pair or tier 1 for the later pair. The optional zoom patch and other data layers are outside these twenty slots.

The change in MapLayerEngine.ts checks the slot's constructed path and pin before cache access. It verifies the downloaded bytes before handing the *same* data to KTX2 parsing or a PNG Blob URL. A failed early channel withdraws the pair and uses one dated PNG for both channels. Both primary and 2024 comparison must succeed. A missing pair hides the surface. The old code accepted any decodable file under the requested name. On the old build the test registered two intercepts per pilot but actually needed only one, since the wrong KTX2 decoded. The initial harness expectation failed accordingly. Both reported old cases reproduced identical isolated canvas digests under different captions. On the revised build both substituted paths were requested.

## What was visible

I compared all eight full-build PNGs and both pairs of 1160 × 760 old desktop captures. I checked the 1941 Brooklyn and 1977 Bronx scene clocks separately from the aerial labels. The Brooklyn 1996 and 2024 buttons originally produced the same pale pointed library roof, dark tree masses and dark-edged Arch island. In the Bronx they showed the same bright school roof, multicolored yard and turning road behind the foreground junction. The captions incorrectly shifted by 28 years without changing the scene pixels. The canvas digest prefixes were 19a8b7d4 and c59543d5 respectively.

The corrected Brooklyn set shows a blank plane on double substitution, an explicit retry message, and a warmer 1996 retry with conspicuous hatched traffic markings near the Arch. The true 2024 image retains the earlier 2024 hash. Both the single texture error and the relabeled manifest show the same 1996 fallback with the unaligned PNG warning. The early channel test shows a light-toned plaza and dark rectangular reservoir beyond it, consistent with the 1924 source, distinct from the darker 1951 road pattern and changed reservoir area. The oblique eye means screen up is not map north.

All six corresponding Bronx captures show the same state sequence. The 1996 retry shows tan roofs, an open dark patch left of the turning road and a warmer school and yard. The 2024 image replaces those colors and roof cues. The early fallback shows the pale transverse opening and curving dark road against repeated buildings. In each pilot the two independent routes to the 1996 PNG give exactly matching canvas hashes. The error canvases are identical across the two pilots, with no stale aerial, the selected year button still indicating requested intent, and no year in the error status. I checked the four old and twelve new page JPEGs as contact sheets, read the labels against the saved state fields and verified all sixteen canvas PNG digests from the two reports. The corrected 8/8 fault scenarios passed in the supplied local Chromium run. No additional browser runs were used.

## Challenge and failure of blind matching

The predeclared SIFT test is **unreliable**. Among eight distinct nonblank buffers, only five gave the correct source the highest count. Counts below are in source order 1924, 1951, 1996, 2024. Matching uses OpenCV 5.1.0, SIFT_create with nfeatures=1200, native grayscale images and BFMatcher L2 knnMatch from screen to each source separately, k=2. No orientation or position check constrained false positives.

| Screen | Bronx candidates | Brooklyn candidates |
|---|---|---|
| Bronx true 2024 and old substitution | 7, 2, 6, 13 | 4, 7, 6, 10 |
| Bronx retry 1996 | 17, 5, 23, 14 | 13, 11, 13, 25 |
| Bronx PNG 1996 | 17, 6, 24, 10 | 4, 6, 13, 14 |
| Bronx PNG 1924 | 11, 4, 4, 6 | 2, 3, 6, 4 |
| Brooklyn true 2024 and old substitution | 10, 9, 9, 10 | 5, 5, 11, 7 |
| Brooklyn retry 1996 | 9, 8, 13, 10 | 9, 5, 16, 13 |
| Brooklyn PNG 1996 | 13, 14, 11, 13 | 8, 8, 22, 12 |
| Brooklyn PNG 1924 | 7, 4, 7, 3 | 4, 8, 9, 15 |

Both blanks returned no descriptors. Do not identify the historical date, pilot or acquisition from a bag of unprojected features.

## Follow-up using camera geometry

I then made an exploratory forward projection, independent of the project's surface scores. I used the two default cameras in TilesViewport.ts, vertical field of view 46°, 790 × 710 canvas, and the terrain metadata and shader scale. The sampling grid is every second source pixel starting at (0,0). Sample the 129-square DEM at the pixel's normalized center. Include the 1977 delta for the Bronx. For height use −0.18 + 0.65 × (0.14 × DEM + delta). Project into the camera and bilinearly read the rendered grayscale image one pixel clear of the border. Compare by Pearson correlation with unwarped source luminance at those ground locations. This approximates the 96-segment terrain by direct DEM sampling, ignores mipmaps, source color correction and occlusions, and does not adjust any pose or source. The tuples below use the same date order.

| Render | Bronx, 55,805 samples | Brooklyn, 40,682 samples |
|---|---|---|
| Old mislabel and true 2024 | .074, .035, .252, **.907** | .135, .033, .459, **.928** |
| New native 1996 retry | .214, .085, **.899**, .275 | .069, .095, **.911**, .480 |
| Texture or manifest substitution, 1996 PNG | .213, .084, **.922**, .274 | .070, .094, **.934**, .481 |
| Color-channel substitution, 1924 PNG | **.979**, .164, .193, .067 | **.977**, −.161, .055, .119 |

Both error planes are constant, so Pearson correlation is undefined. This follow-up supports the on-screen identity change but was devised after the initial blind failure. It is neither a held-out metric nor a check on original flight attribution.

## Additional Brooklyn diagnostic

The separate probe uses a different camera and mixes a 2026-07-07 simulation at apparent noon with dated mosaics. I reviewed the six 1996 canvas PNGs (ordinary, tag, terrain, photoWithModels, repeat and image). Much of the frame is an opaque brick wall with rows of windows and a light projecting band. The tags render that face blue and its top edge red, leaving a wedge of green ground on the right. The terrain pass exposes the Arch road markings but also leaves small suspended dark fragments at the horizon. Call this a diagnostic with intercepted model draws suppressed. It is unsafe to treat it as the isolated source. The image pass removes those obstructions. The photoWithModels pass keeps the wall but lightens the road. Ordinary and repeat agree byte for byte.

I reused my forward projection with the recorded view matrix and inverse affine for each registered early candidate. Of 40,484 projected samples over the larger camera field, just 4,970 (12.3%) land inside the 3 × 3 pure green mask. My first attempt with the denser 1024-grid centers returned 8,702 of 67,580 (12.9%). I incorrectly described that attempt as the planned window. I had left the one-pixel screen margin in place. The corrected window below gives 6,737 of 63,129 (10.672%). All three fall short of 25%.

For the first denser grid with the wide margin, correlations against 1924, 1951, 1996 and 2024 are approximately −.208, .116, .019, −.071 for the ordinary 1996 screen. The wrong 1951 source wins. Even photoWithModels favors 1951 (.077 versus .026). On isolated image 1996 wins (.886 versus .465 for 2024) and the small green core of ordinary favors 1996 (.929). Preserve the negative result. A valid source can lose to a wrong year under occlusion, and excluding the wall changes the question.

## Limits and follow-up

* The test challenges a valid wrong asset, a changed URL, and one wrong early channel. It does not verify the field date printed by the provider, custody of the original negatives, accuracy of KTX2 registration, rooftop relief, true palette, or synchronization with roofs, vegetation, weather and lighting. The scene is draped on a reduced modern terrain model with estimated deltas. A mosaic can span multiple flights. Even an exact resource digest cannot supply a shadow time.
* Exercise a pending switch between pilots, a bad 2024 comparison with a valid primary, and an early grayscale-only failure with split and loupe. Successful verified memory-cache hits intentionally avoid a new download. A valid PNG fallback persists for the displayed selection until a layer change. Label it consistently even outside inspection, since some composite and secondary captions only say PNG.
* Validate manifest shapes before layer lookup. A same-pilot document missing the layers array could reach the unguarded find call, unlike the tested wrong URL inside a valid layer. Guard the asynchronous loading indicator on rejection. Include a no-Web-Crypto origin check. Without usable SubtleCrypto the current catch path rejects even clean images. Test deployments only under the existing release hold.
* Keep pin generation auditable outside runtime. The embedding bundle, pilot metadata, terrain, geometry and registration controls need their own integrity and lineage checks. The new pins cover the dated aerial resources used by this detailed pilot path only.

## Audit boundaries and reproduction

The reports reviewed under /workspace/ChronoNYC-R1AJ/QA are before/report.json (SHA-256 e153ddaf9aaf77a2026911810de36d18f79002c66b8f84504dfe19ca3a0ac3f2) and after/report.json (4f702dffa5564dec94b5c5bbff3fe95070854eaedc514bc103e90fed2e3f9498). The two page images compared for 1996 summer were reserve-all.jpg and reserve-image.jpg. Both display 2026 and a 30-year image offset. The normal view lists 57 loaded / 53 date eligible. The synthetic sky and horizon remain in the terrain diagnostic after all 591 intercepted draws are suppressed. In the ordinary view, a small isolated gray strip near the right edge floats over horizontal bands. Reproduce against the uninstrumented scene and inspect far geometry and terrain boundaries before relying on this angle for skyline comparisons. No particular object identity follows from that strip.

For the default pose comparison, construct orthonormal camera vectors using the eye and target in TilesViewport.loadPilot, right = normalized forward cross world up, up = right cross forward. Dot the eye-relative position with those vectors to obtain horizontal X, vertical Y and positive forward D. Use f = 355 / tan(23°) and canvas centers (394.5 + f X/D, 354.5 − f Y/D). Require D > 0, both screen coordinates above 1 and below 788 and 708 respectively. Use OpenCV grayscale and remap INTER_LINEAR at those coordinates. For the narrower summer check, transform by the recorded view matrix, flip forward sign and keep 16 < x < 774 and 178 < y < 579. Green mask means all RGB components within 8 of (0,255,0), eroded 3 × 3 then read at rounded centers. In both analyses the samples count projected ground positions, not unique screen pixels or independent observations.

At the 16:12 UTC review cutoff I also inspected the 1951 earlier-all and earlier-tag pages, full-resolution ordinary and terrain buffers and photoWithModels buffer. The label says 75 years earlier and illustrative color. The ordinary scene retains the dominant wall, darker avenue and pale converging edges on the right. Terrain again shows suspended fragments. The 1951 and 1996 tag buffers are byte-identical. The ordinary 1951 frame favors 1951 on the first denser grid with the wide margin (about .174 unmasked and .959 on the small green core). These readings do not cover the remaining summer passes or certify the ongoing four-date diagnostic.

## Completed summer inspection and independent replay

I inspected all 24 canvas PNGs and 12 desktop JPEGs in QA/probe across the four aerial dates after completion. I verified all 36 hashes against report.json. In all four six-pass sets the same brick foreground and the same blue/red wall mask obscure the island. All terrain passes leave dark floating fragments. In the aerial-only pages 1924 shows a dark compact shape on a pale expanse, 1951 a pale island among much darker roads, 1996 warm pavement and hatched striping, and 2024 a dark perimeter and different crossing markings. The two historical isolated views are grayscale, the contemporary ones native color. Page offsets read 102, 75, 30 and 2 years respectively. The simulated clock stays in 2026.

I independently rebuilt the projection without importing the project scorer. I sampled 97 × 97 terrain vertices and interpolated the plane triangles with barycentric weights at 1024-grid centers from 24.5 through 998.5 every two units. The corrected strict screen bounds above retain **63,129 projected positions**, of which **6,737** survive the green erosion. I used bilinear SciPy sampling on Pillow luminance for both screen and source. I reapplied the early affine matrices after flipping or shifting the queries. This reproduced all 52 technical decisions with a maximum absolute difference below 0.00000007 in selected-minus-best-rival correlation.

The **29 failed expectations** comprise all 20 positive interior tests on inadequate support and nine whole-window tests. Ordinary, repeat and photoWithModels each favor 1951 for 1924, 1996 and 2024. In the corrected 1996 ordinary window the selected correlation is .00316 versus .11295 for 1951. All five whole-window 1951 modes passed. Across all dates the four isolated images and four terrain passes each lead their alternatives. All twelve deliberately wrong isolated labels fail the test as intended, so they count as successful challenges. There are 11 successful positive tests and 12 successful negatives. The nine visible failures include repeats and the 20 support failures reuse one mask. Treat this as evidence about a single obstructed viewpoint, without generalizing a rate across scenes.
