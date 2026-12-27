# R1AP · Independent minimap check

**Separate visibility from chronology.** The rebuilt Bronx map brings the former clipped house into view and outlines the correct neighbor. Withholding works for the sampled date boundaries. The first repaired desktop package still misses the Arch when the tap falls on a painted edge. That miss is reproducible from the geographic data and the captured click point.

## What the original and first repair show

I inspected the saved 1034 × 672 and 390 × 844 pages and map rasters. I matched every saved page and map image in `before`, `desktop` and `phone` to its own report. Original index starts `cf154a7e`, first repair `897d7b9e`. The corrected map widths in CSS pixels are 324 and 355, both 194 high. I used the recovered pilot GeoJSON from `apps/pilot/data`.

- Charlotte SHA-256 `2092a48a374e9a83db27b802fcd872d3d629a314c60272efb704b44f27945745`
- Eastern Parkway SHA-256 `236cf074d02f1a7111ea35fe1a0426cbf89efa889860f3fa950824896cdc0116`

For each exterior and hole I transformed WGS84 XY to EPSG:3857 with pyproj, subtracted the projected map center, scaled metres by 512 × 2^zoom / (2π × 6378137), reversed Y and added the canvas midpoint. I used the manifest Charlotte center and zoom 16 before, 15.66 after. Brooklyn uses (−73.9689, 40.6728), zoom 15.05. This checks projected raw geometry independently of MapLibre tile quantization.

**Clipping and transfer.** In the original 324 px wide map the 2010282 footprint extends from row 192.7 to 211.3, leaving just two interior pixel centers on screen. Its test point is on row 201. In the Brooklyn failure frame the main scene has already changed while the minimap retains the Charlotte school and wedge. All 1,575 original bright cyan fill pixels and 765 muted blue pixels of those two fill colors persist in place. The failed response also produces a JSON error. Both repaired failure images instead have a uniform canvas (12,20,37), a visible unavailable message and a retry button.

**Visibility in the first repair.** Both adjacent homes now fit. The white outline, dark border, selected ID and clear control distinguish the selected home from the original cyan and gold fills. Counting pixels with all channels above 225 gives 87 for 2010281 and 88 for 2010282 at either width. Desktop near and direct 3D neighbor picks produce identical minimap hashes. Clearing restores the initial PNG on both layouts. The phone's final return to Charlotte restores the same map too. On mobile the full provenance panel extends below the visible page. The tiny shapes still benefit from zoom. The starting crop shows only part of the inventory.

**Chronology.** Both adjacent homes have a raw start of January 1985. The pilot separately suppresses the 2010282 study until 1986. On the unselected 1985 maps, 2010281 has 90/90 desktop and 89/89 phone interior centers painted. The neighbor 2010282 has 0/90 and 0/91. In 1986 both are filled. For this test a center must lie inside the polygon and have a maximum channel over 40. I excluded map edges. The 1996 image underneath the 3D view is labeled as later in both years. This is a display rule, without evidence that construction first occurred in 1986.

In the 1901 Brooklyn phone frame the empty map is expected. The reservoir, columns and Arch have overlapping raw intervals here but the first two are withheld and the composite Arch is restricted to 1902 onward. All 48 interior centers at the Arch are unpainted in 1901 and painted in 1902. The library is absent in both, as expected for its 1941 start. The 1951 image remains visible beneath the 3D view and is marked later. The 2026 library selection outlines its irregular green plan in white.

## Edge failure

For the desktop Arch the expected outline spans x106.55–120.48 and y81.30–87.74. The integer QA target (113,83) is **0.04 px outside** the projected polygon despite landing on a gold edge (239,159,19). Its map hash matches the previous unselected Brooklyn frame. The inspector is empty and the test correctly stops. On phone the corresponding target (128,83) falls 0.12 px outside the raw polygon but selects successfully. Raster coverage, rounded test positions and feature hit testing are distinct. Only the Arch intersects a two-pixel box around these points in Brooklyn. The retry map already contains the correct feature in both cases. This rules out a missing record as the explanation.

The revised picker tries the precise hit first, then queries a two-pixel box only after an empty hit. Multiple IDs are rejected. Use separate tests for ambiguous edges, interior points and small touch targets. The captured two-house picks and Arch test do not certify all shared boundaries.

## Alternate locations

The selected 1565 Charlotte Street outline is distinguishable from the older ranch proxy sharing that address. The GeoJSON centroid separation is approximately 104 m (Mercator distance × cos 40.8357°). The inspector cautions that earlier proxies differ by more than 100 m. Using max channel above 80 for this exclusion test, I found zero painted centers in the old outline for 1985, 1986 and the 2026 house selection at both widths. The old shape occupies 91 desktop and 78 phone interior centers. This rules out the stale 1565 proxy at that spot, without validating the current shape's date.

The first phone Brooklyn maps leave the contested columns blank at 320 interior centers and the old reservoir blank at 1,728 centers for both 1901 and 1902. In 2026 the disputed fountain also stays blank at all 169 phone centers and 156 desktop centers. These checks concern the minimap, separate from any objects visible in the aerial texture or from the source date.

Only 26 of 181 Bronx polygons with raw intervals covering 2026 fit fully inside either starting canvas. Of 95 such Brooklyn polygons, 38 fit the desktop and 40 the phone. These numbers precede explicit holds and count surfaces in the starting crop. Navigation and a visible indication of which period is being compared remain important. A click outside these captures and the condition of any offscreen asset remain unverified.

## Recheck of the widened edge query

For the next index `4c57b52f2aa9ef3f55c977d7c08a361c45f71127a4eb3dc4b1eb71d15e559e6b`, all eight Bronx desktop pairs and six corresponding phone pairs match the first repair byte for byte. This includes the 1985/86 interval and neighbor selection. The phone failure canvas now includes text and the retry button within the map crop. The white text pixels must not be counted as selected geometry. Recovery restores the same unselected Brooklyn map. The edge pick at (128,83) again selects the Arch.

Review is limited to saved captures, code and source geometry. The narrow layout is an emulated viewport. The screenshots do not test coarse physical touch, offscreen interactions, every camera or architectural authenticity. Source and capture changes remain independent of this review.

**Retest result.** The revised desktop `wide/arch.png` now visibly outlines the small Arch in white at the same edge test that formerly failed. Its preceding unselected map has the initial repaired Brooklyn hash. The paired phone `narrow/arch-center.png` shows the Arch highlighted in isolation following the 1901/1902 change. Phone threshold images match the earlier run and the library selection is present in the new log. These observations resolve the visual edge failure. The final wide sequence was still running at inspection, so this review makes no blanket assertion about that run.
