# R1AK · Independent screen and projection review

**Eastern Parkway, existing obstructed orbit.** The visible ground estimate works as a warning for this camera. It cannot identify an image date or establish that the important feature in the picture is visible. The ordinary 1996 composite still matches 1951 more closely in the frozen projected window. The isolated image identifies 1996 among these four alternatives.

## What I checked

I read the [frozen design](../../research/r1/thirtyseventh/design.json), TilesViewport.sampleGround, MapLayerEngine's shader, the pilot status and QA interceptors. I verified all nine build pins in /workspace/scratch/r1ak/full and read the supplied browser evidence in /workspace/ChronoNYC-R1AK/QA/ground. I used my own numerical reconstruction from matrices, PNGs and terrain, without calling the application renderer, project scoring functions or another browser. The simulation is July 7, 2026 at apparent noon across four different mosaic selections. Its contemporaneous building inventory cannot authenticate a 1924 or 1951 view.

All four blocked check pages show the white projecting band on a brick facade across most of the frame and the same warning. On their tagged pages blue walls hide much of the possible terrain. A red strip marks the upward surface of the projection. Green occupies a wedge on the right. In the ordinary and photoWithModels views the wall persists in front of every layer. Comparing the four sets of terrain, alone and image buffers shows the compact dark island on a pale 1924 expanse, a light patch among dark 1951 roads, warm 1996 paving with hatched stripes and a dark 2024 perimeter. I also compared the six blocked 1996 PNGs common to R1AJ and R1AK. Every SHA-256 matches. The new alone pass has no R1AJ counterpart.

## Two different denominators

I used the isolated image's non-backdrop pixels as the available screen terrain. Count every RGB triple other than (13,28,39). Confirm independently with the alone pass excluding (143,178,214). Intersect this reference with exact green (0,255,0) from the full tagged image. Check that photoWithModels equals the isolated image on those pixels. This last test catches a tag painted on an occluded surface, though a coincidental color match is possible.

* All four 790 × 710 blocked pairs agree exactly on the available mask. **92,019 of 303,151** are pure green, or **30.354%**. No exact green lies outside the reference. All 92,019 agree with the isolated photo in the photoWithModels comparison on each date. In 1951 three additional non-green pixels have identical photo values.
* The actual button samples at 384 × 345 with no multisampling. It compares opaque magenta terrain in camera layer 2 with magenta at the same locations in layer 0. Each UI record gives **21,790 of 71,485**, or **30.482%**, displayed as **30.5%**. The 0.128 percentage point difference from the full-resolution exercise is consistent with the changed sample scale and antialiased edges. Both are below the half-visible threshold. These estimates concern the rendered canvas, excluding any HTML overlays.
* The fixed historical projection has **6,737 of 63,129** positions remaining after the eroded green mask, or **10.672%**. The full set maps to only 47,005 distinct rounded screen pixels, with 6,316 in the retained set. The test weights projected source locations in a narrower window. Do not substitute the larger percentage from the button.

## Projected identity

I decoded the 129 × 129 modern DEM as 256R + G across the published height range, bilinearly sampled its texel centers on the 97 × 97 rendered vertex grid and used the recorded exaggeration times 0.14. The delta uniform was zero. Interpolate across the bottom-left to top-right diagonal by linear barycentric weights. Apply the recorded model, view and projection matrices to source centers 24.5 to 998.5 in steps of two on each 1024 axis. Keep positive forward distance with 16 < x < 774 and 178 < y < 579 in image center coordinates. For the interior test take all nine pixels around each nearest integer screen point within eight per channel of pure green.

I bilinearly sampled Pillow luminance in the captured PNGs and the four original 768 × 768 pilot PNGs. I tested a vertical flip and four 20-unit axis translations before each selected inverse affine, as well as all three wrong years. I used Pearson correlation with the same source candidates in all six non-tag passes. The table reports the full projected window. The interior remained below the predeclared 25% support requirement in **all 24** blocked tests, including the four extra alone diagnostics. On the ordinary interior alone the selected correlations were .951, .963, .931 and .943 in date order. The support failures still stand.

| Aerial | Ordinary | Best alternative to ordinary | Photo with models | Terrain | Alone | Isolated |
|---|---:|---|---:|---:|---:|---:|
| 1924 | −.10174 | 1951 .02803 | −.06697 | .91995 | .92538 | .93904 |
| 1951 | .16356 | +20 y .12118 | .15725 | .90117 | .91959 | .92824 |
| 1996 | .00316 | 1951 .11295 | .01293 | .85482 | .87636 | .88433 |
| 2024 | −.06661 | 1951 .09880 | −.04440 | .85048 | .86399 | .88785 |

All ordinary repeats agree. Three dates each fail the whole-window identity test on ordinary, repeat and photoWithModels. The 1951 source wins all nine wrong selections. Each isolated, alone and terrain source leads the alternatives. All twelve incorrect year substitutions in the isolated test therefore lose to the selected source, as intended. A source with a correct digest can fail this screen test when the camera is obstructed.

## Hidden fragments

The terrain pass suppresses only the instrumented building draws. In the 1996 case the count was 591 over three requested animation frames, including occluded submissions. The draw log still contains three line-array submissions of 184 vertices, nine 36-index instanced submissions and three 120-index instanced submissions. Those counts cover the sequence of frames, not a census of visible objects. The alone interceptor also skips those families. Both retain sky clear color and simulated shading. Only the aerial-inspection path supplies the separate photo reference.

I observed suspended dark details above the horizon in terrain, absent in alone. I compared exact RGB in the two 1996 passes. Of **46,632** changed pixels, 12,891 are outside the isolated terrain. To challenge the identification of the remaining draws, I projected the GridHelper's 46 lines each way at 20 m intervals from −450 to +450, y = −2.2, and the 2026 attached ornament anchors from the shipped Brooklyn ornaments.json. The line count matches 184 vertices. The 680 trim pieces, five summer awnings and 49 chimneys use 36-index boxes. The 25 towers use 120-index ten-sided cylinders. I applied mesh offsets, awning rotation, scale, yaw and translation per InstancedOrnaments, then tested pixel centers inside projected convex silhouettes with a one-pixel square halo. I clipped the grid segments at 0.5 m camera distance and tested distances up to 1.05 px to their projected finite segments.

Of the changed 1996 pixels, **310** lack either proximity match, including **21** outside the isolated terrain. As a direct high-sky check 816 of 832 changed pixels above row 295 lie within the ornament halo. A close projected match supports the candidate mechanism. It cannot resolve every subpixel edge or attribute a hidden object definitively. The line and ornament controls overlap, and the color difference also includes grid detail seen through the regular 96% opacity terrain. Keep the observed disagreement and unassigned pixels. Do not use the terrain diagnostic as a clean photographic reference.

## Limits of the new action

The code refuses missing primary, inspection, source divider, lost context and reference support below 100 samples. It restores the renderer target, background, layers, mask and shadow update flag in a finally block. I did not exercise exceptions, mobile devices or faulty GPU readbacks. A failed second read returning all zero could look like a valid zero-visible case. An opaque magenta non-terrain surface inside the reference could yield false visibility. The warning concerns the active model mix and opaque terrain geometry, independent of the true ground contribution under blending.

The caption says “Last check”. Controls change events and a disabled check clear it. A resize changes the projection directly, and mesh attachments and some time-slider updates can change occlusion without changing the camera. Invalidate or timestamp the reading when that happens. This is a source-level risk, without a new browser reproduction.

## Above control and subject-specific challenge

The saved 1996 camera matrices place the eye at (−275.629, 49.987, 52.259) for the blocked view and (−93.915, 262.185, 62.182) above, in the renderer's X, up, Z frame. Relative to target (−24,18,66), both distances round to 254.026 m and both azimuths to −93.126° from +Z toward +X. Elevation changes from 7.234° to **74.000°**. Both list 57 loaded and 53 date-eligible, but attached inventory changes from 53 to 20. Raising the camera changes the actual set of participating models.

The elevated 1996 check reports **99,676 of 132,480**, displayed as **75.2%** without the low warning. All 560,900 full-resolution pixels have terrain behind them. The 421,122 pure green pixels give **75.080%**, 0.159 percentage point below the offscreen reading, and all match the isolated photo in photoWithModels. The fixed central window keeps **13,294 of 18,050** positions or 73.651%. Here all rounded sample locations are distinct. There are 37,073 changed pixels from terrain to alone. Repeating the projected-grid and ornament test leaves two changed pixels outside both tolerances. Removing model draws alone is still insufficient.

**A better score does not ensure a good Arch view.** The high-angle page shows two prominent roof groups and a large area of the junction with road markings. The lower edge cuts across the Arch. To test this observation after seeing the frames, I used the existing static GLB decoder in scripts/r1_pilots_bounds.py. I projected the actual packaged Arch (SHA-256 d46e2353ea1a245a5c635a2de56b5831c48a50366cd14891ad7b52b97ce1b457) and all other GLB triangles listed in each 1996 attached inventory. I used renderer coordinates, the recorded camera matrices, both faces and the nearest positive depth from reciprocal-depth interpolation at pixel centers. The comparison excludes ornament instancing, terrain, subpixel multisampling, material discards and DOM overlays. The tag pass distinguishes slope classes only. It cannot independently identify the BIN.

| 1996 view | Nominal Arch screen bounds in px | Projected union in canvas | Nominal Arch center samples in canvas | First hit among attached GLBs |
|---|---|---:|---:|---|
| Blocked | x 324.4–425.7, y 355.9–533.6 | 100% | 13,625 | BIN 3024627 on all 13,625 |
| Above | x 342.4–414.3, y 632.5–749.0 | 67.05% | 3,965 | Arch on all 3,965 |

The minimum forward depth advantage of the nearer wall over the Arch is 115.5 m on the blocked silhouette. Raising the camera reveals part of the Arch but puts its entire projected silhouette **outside** the 178–579 px scoring window. A successful elevated score cannot validate the Arch's placement, dimensions or dated imagery. A separate subject-centered control would need to measure clipping and first hits as well as scene coverage. The earlier [pier conflict](R1M_BROOKLYN.md) and [shadow uncertainties](R1W_VALIDATION.md) remain.

### Elevated replay

I independently read the elevated check pages, model and tag images, simulated terrain, alone, photoWithModels and aerial-only buffers. The Library-area footprint and road junction occupy more of the image. The tag image makes the clipped Arch especially clear at the bottom. In the elevated 1951 isolated layer the curved light paths stand out against dark wide roads. The tinted model view masks much of this detail. The 2024 isolation resolves a different intersection treatment, with a small dark triangular patch where the 1996 image has bright hatching. These comparisons assess rendering only. The source imagery on both sides of each comparison comes from the same mosaic family.

| Elevated selection | Ordinary | Best ordinary alternative | Ordinary interior | Photo with models | Terrain | Alone | Isolated |
|---|---:|---|---:|---:|---:|---:|---:|
| 1996 | .40808 | 2024 .24840 | .94724 | .54097 | .94616 | .95161 | .97564 |
| 1951 | .51440 | 1996 .22733 | .96968 | .67393 | .96138 | .96497 | .99757 |
| 2024 | .38136 | +20 y .22096 | .94511 | .47673 | .93915 | .94241 | .98350 |

At the seven-set checkpoint (interim report cd6ab4c25c9a7983165df3edff0ef877b384a2cafcd0488e58ffae86aa7f8a25) I verified all 49 canvas hashes and 28 page hashes. Counts and tag digests were constant within each pose. The elevated rows above beat all eight alternative projections on both populations across every mode, including the diagnostic alone mode. All nine held wrong dates on those three isolated images lose. This is a successful challenge of an obstruction warning on these two poses. The app does not evaluate historical identity.

As a post hoc sensitivity check, widening the 1996 exact green test to a channel tolerance of eight changed neither count. Raising it to 127 promoted 229 mixed pixels in the blocked view and 828 above, yielding 30.430% and 75.227%. Every promoted pixel disagreed with the isolated photo in photoWithModels. Keep the stricter check. The two action thresholds are insensitive here, without a measured error bound for a view near 50%.

At the 16:44 UTC independent review cutoff the last complete group I could verify was elevated 2024. The seven-set report had no logged browser errors and was still in progress. Elevated 1924 and return-to-obstructed 1996 are outside this signed scope. Do not count a completed round from this review.

## Completed review and return defect

I reopened the final report (SHA-256 d329f3a5478d1fae8604183d319a546157ba914e485115d4c751e4810bef2c30). All 63 canvas and 36 page hashes matched the receipts. The driver completed with no recorded errors. This indicates a completed capture. **The 1996 ordinary return failed exact image identity.** The following observations extend the earlier checkpoint.

* I inspected both remaining check pages and all fourteen corresponding canvas images. Elevated 1924 shows pale roads and a dark island near the lower edge. The 2026 roof masks obscure part of the historical blocks, particularly the upper right. The earlier shooting angle returns with the projecting white band and foreground wall in the same positions. The dark suspended details remain visible in terrain, absent in alone.
* Elevated 1924 reproduced 421,122 / 560,900 at native resolution and 99,676 / 132,480 on the button. The same 13,294 of 18,050 projected positions survive the interior filter. Ordinary and repeat scored .67871 against the selected image, ahead of the strongest alternative (−20 y, .27613). Ordinary interior scored .97240. PhotoWithModels, terrain, alone and isolated scored .72406, .97008, .97156 and .99413 over the full window. The selected source leads the alternatives in both populations for all six. All four elevated dates pass the image comparison. That success cannot resolve the clipped Arch.
* The 1996 return restores both ground fractions, all camera matrices, the attached set, the weather, the recorded terrain uniforms and the earlier correlation results at five decimal places. The whole ordinary window still selects 1951. The low support failure persists. The two 1996 tags, terrain, alone and aerial-only pairs match exactly. But all, repeat and photoWithModels each change the **same 15 pixels** in exactly the same 43 color channels, all brighter or unchanged, maximum increase 11/255. Within each visit the ordinary frame and repeat match. The 15 original colors persisted across all four obstructed mosaic dates before raising the camera.

### Locating the 15 pixels

I magnified the native crop x 417–445, y 308–328 using nearest neighbors. The difference lies on the light blue-gray lower facade just right of the foreground brick edge at the horizon, x 427–432 and y 317–320 inclusive, with zero at top left. All 15 pixels are solid backdrop in both ground-only controls. The procedural terrain diagnostic has blue grid lines here but its pixels are identical on return. No date-dependent aerial pixels explain the change.

Using the same GLB projection and reciprocal-depth test as above, 12 changed center rays meet **BIN 3029629**, exported as bldg_bk_b1179_3029629, on primitive 0 triangles 38, 40 and 41. The wall triangles span y 0–2.4 m. Hits are 586.88–598.76 m forward from the camera and x 307.60–319.30 m in scene space. Three centers narrowly miss. An illustrative four-sample test using pixel offsets (−1,−3), (3,−1), (−3,1), (1,3) in eighths finds two, one and one samples on the same building at (431,319), (432,319) and (428,320) respectively. This is an edge sensitivity test, without a measured GPU sample pattern. No Arch hit occurs in the changed patch.

### Shadow cache hypothesis

**Likely cause, pending a forced-refresh test.** The renderer disables automatic shadow-map updates. setDateTime marks shadows dirty. The driver sets the clock *before* pressing Return, while only the 20 elevated models are attached. That set omits BIN 3029629. The original tile-visibility-change handler updates ornaments without requesting a new shadow map. Reattaching an already loaded building need not trigger load-model. A stale map could therefore omit its own caster even after the geometry returns. No map readback accompanies these frames.

I tested this mechanism post hoc with an independent CPU calculation. No other first-primitive caster along the exact sun ray explains the 12 center hits. I also sampled the **filtered** depth field. For recorded solar unit vector S, use shadow axes (1,0,0), (0,Sz,−Sy), S, with 0.625 m texels across the 640 m field. Project the first primitive of each of the 53 attached building GLBs, both faces. Retain the largest depth toward the sun at each queried texel center. The recorded setup uses a −0.0005 bias across the 880 m depth range, giving a 0.44 m comparison offset. I evaluated the installed Three shadow shader's five Vogel disk positions with its screen-coordinate interleaved gradient noise, radius one, four bilinearly weighted comparisons per position. The local Three implementation maps PCFSoftShadowMap to PCFShadowMap.

Every darkening tap in those 12 samples came from **3029629 itself**. The predicted shadow fraction averages .217 and correlates .962 with the observed return-minus-original red increase. Collapsing the disk radius to zero reduces that correlation to .740. In a wider, exploratory x 392–443, y 290–321 rectangle, 285 center rays first hit that BIN. Of the 273 unchanged centers one has predicted shadow fraction above .01 (about .031 at 427,320). This is a numerical consistency check with nearby controls. It omits other mesh primitives, ornaments and GPU rasterization details. It does not prove the shadow map contents or predict the precise output colors.

Test a same-clock refresh while holding the returned camera fixed. Then invalidate shadows when the attached set changes and repeat the exact orbit and 1996 controls. Record the original failure, keep a no-op camera control and require an actual pixel match before calling the discrepancy resolved. No change to historical dates, locations or meshes is justified here.

### Independent follow-up on the visibility fix

**The patched 1996 return now matches the initial canvas byte for byte.** I independently hashed the nine pinned build files per variant and all 16 canvas PNGs and 16 page JPEGs for reserve, above, refresh and return in QA/full and QA/fixed. Every file matched its receipt. Each ordinary PNG matched its own repeat. The first view agreed across builds (SHA-256 prefix 5c0a678a272a), as did the elevated view and its same-clock refresh (de0efc363599). The unpatched return reproduced the earlier failure exactly (9199f31bd142, 15 changed pixels, peak 11). The patched return restored 5c0a678a272a. The ground uniforms, attached inventory and visibility figures returned to the original values in both variants.

I checked TilesViewport and both emitted entry bundles. The fixed tile-visibility-change listener now invalidates the shadow map and depth pass on attachment changes. The older listener only updated ornaments. This controlled result supports the stale-shadow explanation. It does not isolate the two flags or verify a depth texture directly. This scope covers one desktop orbit with a 2026 simulation over 1996 imagery and excludes the later settled clock refresh. No historical or subject-level approval follows.
