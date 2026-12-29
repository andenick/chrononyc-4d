# Does the year test reach the feature under review?

**Private R1 review · 29 December 2026 UTC · 40 dated comparisons in ten windows**

At Brownsville in 2024, omitting 1910 changes only 17 high-contrast pixels near the edge of the tilted image. In Manhattanville, omitting 1930 changes 3,465 pixels at that threshold and removes masses over two roofs visible in the 2024 aerial. A year shared by many records can suppress useful shapes. An unchanged central feature can simply be outside the affected area.

I inspected the aerial, 2× detail, plan, dated 3D view and omission view at each date. I also wrote the original Brooklyn observations, so BK1602 and BK1201 are repeat checks by the same reviewer. The other eight sites have a second reading. The [source ledger](../../research/citywide/block-sources.json) credits NYC OTI, NYS DOS and NYC for the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) mosaics. Enlargements and projected textures reuse the same photograph. No additional historical imagery was acquired for this check.

## How to reproduce the test

The initial HTML digest began with `20f1f761187b`. I replayed all 40 views in Chromium 156.0.8078.79 using the revised private HTML with SHA-256 `229d302b7e35735cbdb860911e8d3c437f54c5bc6c03543c9a80a28f65e5cbb4`. All 40 five-panel JPEG digests and capture fields matched the initial run. I observed no console or page errors or unexpected network requests. The [browser record](../../research/citywide/block-views.json) gives each JPEG digest, source links and exact replay fragment. For example, open `#MN0902/2024/orbit/dated/omit/1930`, restore all starts and compare with the aerial and plan.

**Volumes** gives the number raised before and after omitting a reported start year. **Pixels** counts locations where at least one 8-bit RGB channel changed by 32 or more in the 268 × 268 tilted panel. That threshold reduces the influence of faint antialiased edges. It is a display diagnostic. It measures neither square metres nor historical confidence. The six tests that omitted zero volumes had identical RGB values even without a threshold. All 34 tests that removed one or more volumes changed visible pixels.

For the same measurement use the [browser harness](../../scripts/qa_city_blocks.py) at its default viewport, camera and image smoothing. Immediately after `panel(4)`, before JPEG compression, record the following count alongside the returned year. The fourth and fifth panels begin at horizontal offsets 804 and 1072. Do not subtract adjacent panels in a decoded JPEG because their compression blocks are offset.

```js
const a = ctx.getImageData(3 * size, 0, size, size).data
const b = ctx.getImageData(4 * size, 0, size, size).data
let pixels = 0
for (let i = 0; i < a.length; i += 4) {
  if ([0, 1, 2].some(c => Math.abs(a[i + c] - b[i + c]) >= 32)) pixels++
}
```

Directions refer to the north-up photograph unless the note specifies the tilted view. Each proposed check remains open. Counts and colors alone cannot establish a construction interval, cause of change or height.

## BK1602 · Brownsville · Omit 1910

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 2 → 1 | 32 | The 2× view centers a pale rectangle between dense ranks of small roofs. Only two edge marks rise. The omission removes a tiny upper-left mark in tilt. | Use a contemporary lot plate on both sides of the pale rectangle. Trace the edge parcels separately from the intervening roofs. |
| 1951 | 24 → 23 | 27 | Repeated angled groups flank the cross street. The model raises a central block with a notch and leaves most of those groups flat. | Look for a dated site plan distinguishing open courts from roofs. Check the corner next to the notch against a second exposure. |
| 1996 | 78 → 77 | 28 | The model now shows two fields of crosses. The omission affects a few pixels along the frame edge. Registration of their arms against the darker roofs is hard to judge. | Match three outer corners and withhold a central cross. A systematic displacement there would challenge the fit. |
| 2024 | 104 → 103 | 17 | White roof arms surround a dark circle. Several outer shadows cut across the plan. A single missing edge record cannot explain the central agreement. | Compare 1996 and 2024 building IDs, wing joints and setbacks one by one before claiming the same structures survived. |

## BX0303 · Crotona Park East · Omit 1901

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 53 → 29 | 549 | A narrow bright streak crosses the eastern rows. The long raised comb west of the diagonal survives the test while small eastern pieces drop out. | Mask the streak and compare the comb ends against another flight. Do not place a wall on the bright line. |
| 1951 | 96 → 72 | 512 | A pale patch cuts into the wedge south of the junction. The tilt preserves the narrow row at its right while thinning the opposite side of the diagonal. | Register the fork and two cross streets locally. The [1950 map residual](CITY_BLOCK_BRONX.md) is too large for individual frontages. |
| 1996 | 249 → 225 | 525 | The dark rectangular yard inside the wedge is distinguishable from the open ground north of it. The omission changes modeled roofs beyond both. | Trace the wedge perimeter and the northern parcel in separate permit histories. Check any proposed join against the crossing street. |
| 2024 | 323 → 304 | 388 | A white serrated roof parallels the diagonal. Its continued presence in tilt says little about the five fewer records in the suppressed group. | Compare retired and active IDs on the far side of the diagonal. A boundary split could change the count without changing a roof. |

## MN0401 · Chelsea-Hudson Yards · Omit 1900

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 28 → 19 | 478 | Fine lines fan out around a tapering strip, crossed by near-vertical bright streaks. The tilted test changes fringe shapes and leaves the fan exposed. | Check a dated yard diagram and the next crossing west. Test alignments on each side of both streaks before counting tracks. |
| 1951 | 39 → 30 | 416 | Bright bands curve together at the upper left and terminate at the right-hand street. Neither tilted panel resolves whether the bands are roofs. | Find a section through the street and compare covered spans with track spacing on a contemporary operating plan. |
| 1996 | 40 → 31 | 427 | The fan meets a broad pale apron at a stepped boundary. A dense dark band on the east could hide an edge. The omission largely affects the margins. | Use a second sun angle or oblique to test the apron edge against the apparent shadow. A deck can hide an active line. |
| 2024 | 47 → 44 | 76 | A triangular roof detail and setbacks show in the enlargement. Tall rectangular masses block much of the frame in both tilts. Only 47 of 48 outlines rise. | Orbit from the opposite side, inspect the flat record and compare a deck section before dating the loss of any track. |

## BX1004 · Co-op City · Omit 1969

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 0 → 0 | 0 | The broad bend at lower left has several possible connections to narrow winding marks at center. No dated shapes compete with those marks. | Trace the junctions on a dated tidal chart in sequence. The nearest pale branch need not be the same channel. |
| 1951 | 0 → 0 | 0 | A straight diagonal with parallel margins cuts across sinuous marks. The two empty 3D layers give no evidence for its height. | Check crossing plans for openings where branches approach the diagonal and test against a second tide state. |
| 1996 | 8 → 3 | 1424 | The long pink roof between parking rows is flat in both renders. Removing five volumes instead reveals a squarer roof beyond the diagonal. | Trace the long footprint in the full register. A valid pre-1996 occupancy record there would challenge the dated selection. |
| 2024 | 16 → 11 | 1212 | A bright elongated roof with a short side wing now carries a mass. It survives the test. Farther across the road, the square roof reappears when its mass drops. | Register the old pink and new white roof corners against the curb returns. Seek alteration and replacement records before carrying geometry forward. |

## SI0202 · New Dorp-Midland Beach · Omit 1925

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 0 → 0 | 0 | The bend and a thin vertical streak both appear in the enlargement. The stronger brightness step farther right falls outside it. Neither tilt shows a building. | Use overlapping frames to trace the channel through the step. The [earlier seam check](CITY_SURVEY_CHALLENGE.md) helps locate the suspect strip. |
| 1951 | 11 → 8 | 48 | A dark pocket lies just south of the hooked bend. The 2× view largely misses the tiny shapes along the road farther southwest. | Recenter on those exterior shapes and check the pocket against a second flight. Do not infer water depth from tone. |
| 1996 | 137 → 134 | 32 | The pocket appears pale, crossed by fine straight marks. A slender dark line bends toward the crossing. The omission leaves the northern rows intact. | Use dated drainage sections to test whether the marks are connected to the channel, then check the road and bank levels. |
| 2024 | 155 → 152 | 39 | A broad dark area west of the crossing narrows abruptly to its east. The model still places most candidates well away from this edge. | Compare acquisition dates, rainfall, water levels and grading plans before treating the dark outline as a permanent bank. |

## BK1201 · Sunset Park (East)-Borough Park (West) · Omit 1920

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 158 → 132 | 561 | The diagonal splits near a small triangular opening. Parallel marks continue behind the junction. The sparse central ground is a poor test of the denser western rows. | Check two crossings on a period transport plan. Resolve the [western roof leads](CITY_SURVEY_CHALLENGE.md) separately from the corridor. |
| 1951 | 414 → 388 | 457 | Dark rows now nearly close around the junction. The narrow triangle stays open when the 1920 cohort drops, while western rows break up. | Compare the point of the triangle to a dated street widening plan. Test the lot line at both ends of a broken row. |
| 1996 | 437 → 411 | 492 | A square orange mass remains near the upper edge of the tilted grid. Its pale neighbors make an individual roof match hard to read. | Select that retired outline and compare its side walls to a pre-retirement survey. Color alone cannot identify a building. |
| 2024 | 466 → 440 | 471 | Narrow white roofs meet the acute bend, and several thin lines continue behind them. The test changes the west more than the fork. | Recheck the 26 record IDs across the four dates. Equal totals can mask replacements or subdivisions. |

## BX1071 · Hart Island · Omit 1912

Limit this comparison to institutional building outlines and visible roads. Exclude burial locations and identities from any follow-up.

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 3 → 0 | 34 | Pale transverse bands sit among trees in the upper part. The three marks are clipped by the opposite edge. Removing them leaves the bands unresolved. | Use a dated institutional building plan and the road fork. Extend the southern crop before matching any wall. |
| 1951 | 3 → 0 | 39 | Bright longitudinal strips follow the upper right shoreline. The 2× view clips them. The omission changes only a sliver near the lower edge. | Check another exposure for saturation and fit the path bend independently of the variable waterline. |
| 1996 | 3 → 0 | 40 | Small angular pale marks flank a narrow path. Both tilted panels show the same central clearing despite removal of all three candidates. | Compare an oblique and a roof plan for vertical edges. Flat pads can have similar outlines from above. |
| 2024 | 3 → 0 | 41 | The dotted plan boundary falls offshore at left. The northern pale marks remain visible after all three edge masses disappear. | Separate the administrative line from a surveyed shoreline. Compare only documented building footprints, using a dated site plan. |

## BX0491 · Yankee Stadium-Macombs Dam Park · Omit 1902

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 1 → 0 | 83 | The oval below the sweeping line and the curved stand farther down both stay flat. The single change is at the far upper edge of the tilt. | Compare a dated park plan with the [edge candidate](CITY_SURVEY_CHALLENGE.md). Test the oval and stand as separate features. |
| 1951 | 3 → 2 | 72 | A loop and bands crossing a rectangular patch interrupt very bright ground. The 2× panel cuts off much of the stand. The changed mass is again remote. | Use a second exposure to test the stripes and match the stand’s inner and outer edges against a contemporary plan. |
| 1996 | 4 → 3 | 84 | Two pale diamonds lie just below the crossing. The lower-right stand remains a photograph in both tilted views. The omission misses the seating bowl. | Extend the frame to the full stadium and test its ring against a dated seating plan before assigning any tier height. |
| 2024 | 11 → 10 | 80 | The red oval stays legible beneath a plan polygon and in both tilts. The pale block across the road survives the test as well. | Check the [garage hypothesis](CITY_DECK.md) with a section and surveyed elevations. A visible track cannot exclude a structure underneath. |

## MN0902 · Manhattanville-West Harlem · Omit 1930

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 47 → 47 | 0 | A path curves around a small circle among trees. Raised rows line the opposite side of the road. Both tilts are identical. | Treat this as a control for a later start year. Use a campus plan to separate paths, tree crowns and roof edges. |
| 1951 | 86 → 63 | 2182 | The eastern curve loses a row of orange shapes. Twenty-five outlines carry 1930 but only 23 of those rise. The central field remains visible. | Inspect the two flat records and test the edge row on an independent dated block plan. Check each address before changing its interval. |
| 1996 | 97 → 74 | 2192 | The red oval is intact before and after omission. The [three disputed records](CITY_OVAL.md) are already absent in the dated view. | Switch to the current register to recover the western overlap. Compare the later track removal and building phases separately. |
| 2024 | 86 → 75 | 3465 | Both curved roof bands are visible in the photograph. The test removes their masses. The enlargement truncates the east side of the complex. | Check each wing against its own turnover documents. The connector needs a separate section. Dropping all 1930 records loses supported modern forms. |

## SI0291 · Freshkills Park (North) · Omit 1955

| Mosaic | Volumes | Pixels | What the comparison leaves unresolved | Next check |
|---|---:|---:|---|---|
| 1924 | 0 → 0 | 0 | A broad river bend lies below narrower winding traces. The detail shows a short pale mark near the bank. Both tilted surfaces are flat. | Compare the bend with a chart at a known water level. A line touching the bank alone cannot locate a crossing. |
| 1951 | 0 → 0 | 0 | The interior is almost white. Several dark parallel strips at the far western edge fall outside most of the enlarged view. Neither model provides a height. | Seek an overlapping exposure with midtones and a site plan. Verify the western strips before calling them buildings or assigning 1955. |
| 1996 | 8 → 0 | 375 | A diagonal crossing meets a divided approach beside a narrow pond. Removing all eight masses exposes western roofs and leaves the crossing flat. | Check bridge sections and opening records apart from the western site history. A road on the texture supplies no deck elevation. |
| 2024 | 8 → 0 | 384 | The loop encloses a dark patch where light parking rows were visible. The diagonal crossing persists. Omission again exposes the western roof group. | Compare the two roof sequences against maintenance or replacement records and test the former pond outline using matched seasonal images. |
