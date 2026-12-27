# R1B private comparison review

This review tests whether the app displays the replacement images, prior boundaries and recorded scan exclusions in their intended locations. The first two builds cover 1924 and 2024. The third adds the Union Square 1951 exclusion and a Fit adjustment. The checks establish no historical footprint, model date or registration. Public release and community acceptance remain on hold. See the [NYC OTI source notes and attribution](R1B_TILES.md) and [separate site investigation](R1_OUTLIERS.md).

## What was checked

I opened the built app in offline Chromium with SwiftShader and routed only `https://review.invalid/` requests to the local build directory. The [standard review harness](../../scripts/qa_r1_review.py) supplies the routing pattern. This independent pass used a separate Playwright driver, the rendered canvas and the source receipts. I did not call the staging code to compute the expected marks.

Each build has a desktop run at 1440 × 900 CSS pixels and a touch emulation at 390 × 844 with two device pixels per CSS pixel. For the first two builds each run captures 10 pairs across five areas and two years, followed by five first edge selections and three first damaged selections. This makes 56 frames per build. The smaller display is a browser emulation. Physical phone performance and assistive technology remain untested.

| Area | Records | Inside previous frame | Crossing | Outside | Intersect 1924 scan gaps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Charlotte Street | 183 | 164 | 5 | 14 | 6 |
| Eastern Parkway | 95 | 76 | 3 | 16 | 1 |
| Union Square | 313 | 249 | 64 | 0 | 54 |
| 33rd St and 31st Ave | 799 | 710 | 89 | 0 | 0 |
| Separate BIN 3029669 | 1 | 0 | 0 | 1 | 0 |

For the four main areas I classified each record's bounds, or its point, against the previous rectangle. All 1,390 classifications agreed. The separate window has a single current footprint outside the original Brooklyn image. The 61 damaged observations can overlap the 192 edge or outside observations. Adding the lists would double count some sites.

## Checks to repeat

1. Load each `?review=<slug>` URL. Choose 1924, photo and Fit. Capture the canvas, switch to Coverage and scan gaps, then capture again. Compare the prior frame in cyan and the outlined records against the table. Gold marks crossing or outside records. A scan intersection takes white priority. Orange highlights a selection. These records mix dates.
2. In coverage mode, start from the empty selector. Click `#damaged` where present and check the selected ID and warning. Clear the selection, click `#cycle` and verify the first edge ID. Repeat in 2024 and verify the gap button and warning disappear. Navigate Eastern Parkway → separate site → Eastern Parkway. Confirm BIN 3029669 has no 3D or massing controls.
3. In a separate pass, choose the last row of each list and invoke the matching button once per row plus one. Verify exact ID order and wraparound against the records in scene order. On a damaged record switch from 1924 to 2024 and back. Check that the warning disappears and returns.
4. Reconstruct each [source band](../../research/r1/second/tiles/review.json) from the [native XYZ18 grid](../../research/r1/second/tiles/receipts.json). Expand each end by one source pixel for bilinear sampling. With NW-origin global pixel coordinates `u,v`, use `k = 2π × 6378137 / 2²⁶`, `X = (u − 2²⁵) k`, `Y = (2²⁵ − v) k`. Transform EPSG:3857 to the declared scene CRS, convert the absolute extent to the local box, clip to the box and intersect the polygons with holes or points. Compare the resulting ID sets.
5. Project those source bands into the fitted plan canvas using 1.06 times the larger of the two box-to-canvas ratios. On each paired capture, subtract photo RGB from coverage RGB. Detect pink where the red change exceeds the green change by over 50 and the blue change exceeds the green change by over 20 in 8-bit channels. Across the central 56% of each band, take perpendicular samples every four device pixels. Compare the mean detected position within three device pixels of the predicted strip to its projected centerline. This checks rendering placement at fit scale. It cannot validate absolute geolocation, acquisition date or gaps outside the surveyed strips.

## Initial build

The first build used reviewer JavaScript SHA-256 prefix `3f4d09dd6c811147`. All 56 captures and all list traversals passed with no console or page errors. On the phone emulation the selected outline was easy to lose over high-contrast roofs. Eastern Parkway also had a singular count with plural wording. Both findings went to the viewer owner.

## Second build

| Local artifact | SHA-256 |
| --- | --- |
| `assets/HistoricalReview-C0ySQlwb.js` | `55858a1db26d33c910d67115a30025d836b20d1a2c0a3f12d21c62f633177844` |
| `review/coverage.json` | `d4135ea86b809d9a74f98d99a724f8b1e558aabfbf219c51c98b5bc5ae729642` |

All 56 second-build frames passed. There were 1–8 draw calls per frame and zero page errors, console errors, unhandled requests or horizontal overflow failures. Both desktop and touch runs navigated the separate-site links successfully in both directions. The evidence remains local in `/workspace/scratch/r1b-ind-final/`. Its frame index `summary.json` has SHA-256 `446c0176705e0dcafd10b17b52eabfd70254cae06327e0c4850237af9c6c6feb`. No images were published or added to the repository.

The selected outline now has a dark backing and an orange center. In the phone emulation the first Eastern Parkway damaged selection, BIN 3029667, remained legible across the pink line and the bright roof. Using an orange pixel proxy on that canvas, the count rose from 1,298 to 6,119 at the same framing. The proxy uses red minus green over 70 and green minus blue over 22. This visibility check covers one paired capture. A full accessibility evaluation remains open. The revised count wording also handles a single intersection.

The button stress run completed the 191 edge or outside IDs in the four main areas and all 61 damaged IDs, including wraparound. The subsequent navigation to the separate case exceeded the 15-second harness timeout after 90 synchronous Astoria clicks while another browser was rendering. I retried the separate case in a new browser with a 45-second timeout. The remaining ID and wraparound passed. Treat the burst-navigation timeout as an unresolved performance observation. The selection loops compare ID order, with visual review limited to sample selections.

### 1924 mask placement

All 61 recomputed intersections matched by ID. Pink appeared at every predicted sample across 1,100 transects. The 1924 Charlotte Street mark follows the vertical streak. Both Brooklyn marks follow horizontal lines across the former reservoir area and parkland. Both Union Square marks retain the slight tilt visible in the reprojected image. The 2024 pairs showed zero detected pink pixels in all five windows. The same was true in the unmarked 1924 Astoria and separate-site pairs.

| Source strip in native pixels | Desktop samples | Desktop p95 error in CSS px | Phone samples | Phone p95 error in CSS px |
| --- | ---: | ---: | ---: | ---: |
| Charlotte Street x [1604,1615) | 111 | 0.53 | 107 | 0.27 |
| Eastern Parkway y [1522,1532) | 132 | 0.05 | 104 | 0.52 |
| Eastern Parkway y [1921,1939) | 132 | 0.02 | 104 | 0.60 |
| Union Square y [482,505) | 104 | 0.75 | 101 | 0.86 |
| Union Square y [891,919) | 104 | 0.69 | 101 | 0.73 |

### Remaining visual issue

The floating controls cover part of the prior boundary at Fit. I sampled the predicted lower edge within one CSS pixel and counted paired pixels where green and blue both increased relative to red by more than 22. The cyan signal occupied about 6% of the Union Square lower edge on mobile, 14% in Astoria and 21% on Charlotte Street. On desktop Astoria retained 58%. These percentages describe visibility against the underlying image and controls. Pan to inspect the hidden portion. A future Fit mode should reserve space for the toolbar and badges, then repeat the paired captures and mask measurements.

## Third build

### Source check for the extra 1951 exclusion

I verified the six Union Square tiles at XYZ18 row 98537, columns 77191–77196, against the receipts. Across their combined 1,536-pixel width, the two largest mean absolute changes in 8-bit luminance between adjacent rows occurred at native mosaic rows 543 and 544. The values were 24.13 and 13.23, versus 4.71 at 542 and 4.86 at 545. This ranks all 255 row transitions in those tiles. The discontinuity is strongest at 543 on the western four tiles and 544 on the eastern two. It can evade a search for bright strips. The supplemental [540,547) exclusion in [the staging script](../../scripts/r1b_windows.py) covers both transitions. The original source review preserves its earlier empty 1951 list.

Independent reprojection and intersection reproduced the 21 affected 1951 IDs. Twelve also intersect a 1924 strip. Across the two years Union Square has 63 distinct affected records. A coverage flag on a modern outline indicates where the scan cannot serve as control. It conveys no historic identity or occupancy.

### Fit retest

| Local artifact | SHA-256 |
| --- | --- |
| `assets/HistoricalReview-CwNjer4I.js` | `b347c55274bf0e73523cdf0eb5fe16f85d22563a1f072d9fc72c957f6c1dd86a` |
| `review/coverage.json` | `05849842c9163e77790517308066807c1f988ff1f23f922ec8c8e33f880d66d0` |

Coverage Fit applies a zoom of `max(0.6, 1 − 150 / canvas.clientHeight)`, about 0.82 on desktop and 0.63 in the phone emulation. I divided the earlier world-units-per-pixel ratio by this zoom. I captured an unselected audit frame, selected an edge record, pressed Fit, then switched to Aerial only with the selection retained. This preserves the audit zoom for pixel subtraction. I compared the renderer's horizontal image endpoints and cropped each canvas at its own scroll position. The unadjusted photo Fit would have given a different scale. An initial driver attempted to clear a hidden selector. I restarted with the selector cleared after returning to the visible coverage controls.

The lower boundary is now consistently visible on mobile. I measured the same cyan signal within one CSS pixel of the projected line, then separately compared the entire image rectangle with the actual DOM bounds of the badges and controls. The separate site has no prior boundary in view. On the phone it also cleared both controls by at least 8.47 CSS pixels.

| Phone Fit at 1924 | Earlier lower edge detected | Revised lower edge detected | Image to top badges, CSS px | Image to toolbar, CSS px |
| --- | ---: | ---: | ---: | ---: |
| Charlotte Street | 21% | 99.8% | 8.47 | 16.27 |
| Eastern Parkway | 100% | 100% | 32.10 | 39.90 |
| Union Square | 6% | 100% | 8.47 | 16.27 |
| 33rd St and 31st Ave | 14% | 100% | 9.80 | 17.60 |

On desktop the lower 1924 line tested at 97.8% in the Bronx, 100% in Brooklyn, 99.4% in Union Square and 98.7% in Astoria, up from 58% in Astoria. All five image rectangles cleared the top badges by 4.53 CSS pixels and the bottom toolbar by 22.33. These checks cover initial Fit in both years plus Union Square 1951.

### Third-build mask and interaction results

| Source strip | Desktop detected | Desktop p95 error in CSS px | Phone detected | Phone p95 error in CSS px |
| --- | ---: | ---: | ---: | ---: |
| Charlotte Street 1924 x [1604,1615) | 91/91 | 0.53 | 68/68 | 0.21 |
| Eastern Parkway 1924 y [1522,1532) | 109/109 | 0.17 | 65/65 | 0.65 |
| Eastern Parkway 1924 y [1921,1939) | 109/109 | 0.30 | 65/65 | 0.61 |
| Union Square 1924 y [482,505) | 86/86 | 0.71 | 64/64 | 0.96 |
| Union Square 1924 y [891,919) | 86/86 | 0.54 | 64/64 | 0.74 |
| Union Square 1951 y [540,547) | 86/86 | 0.65 | 63/64 | 0.82 |

The original threshold detected 956 of 957 transects. The one below threshold crosses a white outline at phone canvas column 383 in device pixels. A pale pink sample remained there at RGB (229, 188, 208). A sensitivity check lowering the paired channel thresholds from 50 and 20 to 30 and 12 detected the remaining sample. The table keeps the original thresholds and computes p95 on detected positions. No 2024 pair showed any strict pink pixels. All 61 earlier 1924 intersections still matched.

The single replay yielded 64 verified captures with 1–8 draw calls. All first selections, warnings, 2024 clearing checks and links between Brooklyn and the separate case passed. There were zero console or page errors, unexpected requests, horizontal overflow failures or mismatched horizontal image endpoints. This pass excludes burst navigation. The local evidence index `/workspace/scratch/r1b-ind-pass3/summary.json` has SHA-256 `f15e31d66bd55091d5e0d6b8e2e0944d27b1cc30d091b89a69e92a1aa6dc8996`.

The smaller overview leaves less room to read individual roofs and outlines. Use a record selection or zoom for detailed inspection. The review covers the two tested viewport sizes at initial Fit. Recheck after rotation, live resizing and on smaller screens.
