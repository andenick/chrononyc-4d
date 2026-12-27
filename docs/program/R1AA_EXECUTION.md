# R1AA · Which parts of the view come from the aerial?

**0 of 6 accepted. R1 investigation 27.** The [previous investigation](R1Z_EXECUTION.md) left two Brooklyn winter failures and 435 unexpected changes between the split and loupe. The [design](../../research/r1/twentyseventh/design.json) froze those challenges before implementation. Four historical investigations ran alongside the pilot repair. The scope remains a partial review of a 2,101-entry inventory. [Private replay](R1AA_REPLAY.md) describes the reader, viewer, independent checks, source packet and captured failures.

## First findings

- **An aerial can be ready before the neighboring buildings.** The original delayed image and the released image have the same aerial label. The audit now records loaded identifiers, date-eligible identifiers and those attached to the tiles group. With a Charlotte mesh held back, it rejected readiness at 1.8 seconds. Releasing 2010271 increased loaded tiles from 34 to 35. Eight were eligible both times. This test detects a pending request even when the obstructing building is outside that date. Attached records are candidates for drawing. They do not prove rasterized coverage, and a permanently missing tile still needs its own check.
- **The source can be inspected separately.** The detailed pilot panel now has an **Inspect aerial only** control. It isolates the terrain in the same camera. It uses the early grayscale or later native layer, converts linear samples to display color, suppresses procedural streets, weather, shadows, added color, lighting and building geometry, and renders the aerial at full opacity. The HUD retains the model year, NYC OTI mosaic year, early alignment or fallback and flight-time caveat. Split and loupe still work. The terrain retains its existing elevation assumptions. This is a projected image, never a survey or an assertion about conditions on the scene date.
- **Source identification and final scene readability remain separate.** All 14 isolated [preset and manual checks](../../research/r1/twentyseventh/matrix.csv) led the original controls. Twelve ordinary views did. The two winter losses persisted before and after isolation. Across the fixed image interiors, all 14 returned views had zero grayscale change. That statement concerns pixels in the measured interiors, excluding the changing controls.

| Brooklyn 2026 | Ordinary | Aerial only | Return | Strongest isolated control |
|---|---:|---:|---:|---:|
|2024|−0.21684|0.95687|−0.21684|0.48502|
|1996|−0.07860|0.94242|−0.07860|0.50266|
|1996, reserved zoom|−0.09356|0.94334|−0.09356|0.50396|

These are luminance correlations against projected NYC OTI sources. The first two views cover 62,666 positions each. The [reserved camera](../../research/r1/twentyseventh/reserve.csv) has 60,285. The older [snow-only diagnostic](../../research/r1/twentysixth/snow.csv) still lost the 1996 test. Isolation changes several factors together. It supports inspecting the source, without resolving exactly how much each effect suppresses the ordinary image.

### Timing, masking and negative controls

The read-only audit activates with `?audit=1`. The test waits for at least three consecutive frames and 300 ms with identical ID sets and an idle tile loader. It checks the inventory again after the screenshot. A rejected load and a failed response can both produce an incomplete model. Never interpret a blank as vacancy.

Reprojection used the same DEM, recorded draw matrices, fixed sampling grid, inverse transforms, four 20-pixel displacements, a vertical flip and three wrong years as R1Z. These alternate sources test fidelity to the selected layer. They share acquisition parents with the display. No separate historical survey accuracy is claimed.

The [independent pilot comparison](R1AA_PILOTS.md) localized the old changes to the right edge of the view. A tower and neighboring houses had appeared between screenshots. On the common 2024 side, 435 of 8,721 positions previously differed by over 12 levels. With stable inventories the count fell to zero in both ordinary and isolated modes. The 13,391 common 1951 positions also stayed within tolerance. The regions switching years visibly changed in each direction. The centered split and loupe passed all four regional tests in each mode. See [sample counts](../../research/r1/twentyseventh/repeats.json).

The fallback 1924 image led the controls at 0.99460. Corrupting both forms of 1996 withheld the ground, a retry recovered it and Off and shadow study removed inspection. Area switching restored the ordinary Brooklyn mode. The early-year disclosure was visible at 320 and 390 CSS px. Those widths are emulated. The prior narrow view crowded the ground with overlapping information. The new layout shortens the HUD and preserves context in the ordinary view. The standalone photo test initially waited for the reader map on the 3D route. It was corrected to wait for the 3D scene. The same image pair passed there and on the compact route.

## What the four teams learned

| Area | Register observations | Referenced questions of 120 | Disputed records kept outside chronology |
|---|---:|---:|---:|
|Charlotte Street|54|39|6|
|Eastern Parkway|47|37|3|
|Union Square|48|32|19|
|Astoria|46|28|16|

**Charlotte Street.** The [school and address review](R1AA_PILOTS.md) connects a 1997 job description to the main school and a metal-sided MINI. In eight aerial windows the long pale surface becomes exposed ground between the 2018 and 2020 layers. Painted courts are visible by 2022. The main school roof persists. This cannot date physical removal. The 1565 proxies still miss the current lot.

**Eastern Parkway.** The 2014 and 2016 fountain border appears west of the modeled square. Four persistent marks near the park entrance miss the six proposed support sections. Shifting by the basin displacement worsens total road intersection. The image is inconclusive about bases. Keep all disputed placements and the separate Arch shadow, rail alignment and service questions open.

**Union Square.** The [archive review](R1AA_MANHATTAN.md) connects the 1892 directory, 1904 publication and 1912 Bromley atlas. They support a shared frontage at 14 and 16 East 16th Street. Case 3 now opens the publication's exterior photograph next to the atlas detail. Two gabled portals and the paired numbers are visible. The historical text describes a restaurant entrance. No observed portal has been assigned a modern identity. A reviewer corrected the credit to exterior plate n10. Both sources pass digest checks before display. The atlas crop and delivered photo matched both decoded grayscale arrays exactly. The 1904 scan was reduced for the viewer, and the atlas numbers are small on phones.

**Astoria.** The [survey review](R1AA_QUEENS.md) used the earlier height bands to predict 2017 returns. Mean absolute error was 1.316 m, compared with 1.640 m for a fitted constant and 2.905 m when the bands were swapped. This does not determine the step edge. HPD and the 2011 index disagree on 37th Street for lots 56 and 157. Both agree on 31-34 for lot 55. The reviewer flagged ambiguity in the C caption. D names the lots explicitly. The alternatives remain available at Q16. These findings concern nearby study blocks, leaving the exact 33rd Street and 31st Avenue doorway open.

The rolling register grew from 156 observations on 106 questions to 195 on 136. This adds 39 observations and reaches 30 previously unreferenced cells. All 480 are open, including 344 without a cross-reference in this register. The total historical search denominator remains unknown. All 48 camera families need full review.

## Inspection and engineering disposition

I reviewed the four sections of the 76-image book and 15 camera comparisons, the 44 withheld sheets, nine additional strips, all alternatives, narrow layouts, simulated failures, split and loupe, the standalone panels and the eight detailed regression views. Aerial-only ground retains the original acquisition shadows. In the ordinary Brooklyn winter views, the model and pale street simulation obscure ground contrast. Early scan gaps in Manhattan remain hatched. The four source panels in the outlines view preserve their own dates.

The corrected C and D outlines yielded identical source and line measurements. The 496 displayed panels kept their raw canvas digests from R1Z. The new MN03 button changed screen centering by just under 12 CSS px, so I resampled the actual displayed rectangles. Minimum retention was 0.848221 and minimum source correlation 0.988898. Worst P95 for 320 outline traces was 0.607 CSS px, compared with at least 16.02 px for shifted controls. Four C-to-D screenshots changed, all in the Q16 explanation area. The verifier originally assumed metadata equality and a fixed 400 px sidebar boundary. It now checks the specific note and placement changes and compares the changed rectangle to the actual panel boundary.

The baseline had 322 passing tests. The final suite passed 326 with one deprecation warning. Research passed 22/22, Wave 6 passed 5/5 plus 11/11 and Policy v2.0 passed 279 tiles and five zero-window structures with zero violations. Asset budgets were 14.68 MB active and 19.01 MB total. Viewer types and private builds passed with a Vite chunk-size warning. The C regression recorded 66, 66, 135 and 162 draws in Charlotte Street and 183, 101, 121 and 222 in Brooklyn. Both monument picks worked on both surfaces. The 49-texture 1K–2K–1K check passed. Completed browser checks reported no page or console errors. Audit A and regression C are separate receipts. Against final build D, all 501 files per build were verified, with changes confined to the comparison module and generated references. Final D received new four-area comparison captures, source checks and standalone tests.

Compact is 47,172,923 bytes, 12,997 below 45 MiB. Full is 81,158,409 bytes by default and 107,870,975 with 2K. Full remains over the aggregate target. The two private archives reconstructed all 451 default paths. The optional tier, real-device lab, GPU host and cold vault are outside this package. No public deployment, Drive upload, outreach or historical approval. [Next investigation](../../research/r1/twentyseventh/replan.json).
