# R1Z · What year is the ground?

**R1 stays open. 0 of 6 rounds accepted.** This is investigation 26 within R1. The [program](PROGRAM.md) requires visual and historical review of the entire output. These results cover selected scenes, provisional outlines and controls. Follow the [replay guide](R1Z_REPLAY.md) for the private builds, paired comparisons, negative results and source records.

## What the viewer used to imply

The Charlotte Street scenes dated 1940 and 1977 both show the 1951 aerial. Eastern Parkway in 1856 shows 1924 imagery, 68 years later. The earlier pilot HUD left those dates implicit. In a partial texture failure the viewer could even flip the whole 1924 image vertically. The caption and controls now distinguish the clock, the image and the synthetic color.

| Scene year | Charlotte Street image | Eastern Parkway image |
|---|---|---|
|1856, 1892|—|1924|
|1924|1924|1924|
|1940, 1977|1951|—|
|1941, 1961|—|1951|
|1951|1951|—|
|1986|1996|—|
|2026|2024|2024|

A dash means no such preset in this test. Each image year identifies a mosaic. Local flight time and survey accuracy remain separate questions.

### The ground test

The [original design](../../research/r1/twentysixth/design.json) preceded the first captures at 25ec8d8. The first instrumentation read a matrix optimized out of the shader. The second read model, view and projection separately during the actual indexed terrain draw. We projected a fixed grid through the 96 × 96 terrain mesh, its DEM and dated displacements. The checker independently resamples the lower-resolution NYC OTI PNG mosaics. It uses the manifest's inverse transform on registered layers, with no fitted offset. The raw fallback has no such adjustment. The score is luminance correlation in a fixed interior including obstructions. Controls flip vertically, shift 20 pixels in four directions on the 1,024 grid and substitute three other years. This tests transfer from related sources. The ortho and the render are not independent evidence of historical position.

1. **Original failure.** With a valid grayscale texture, failed color texture and 100% color, the original 1924 fallback scored 0.01682 upright and 0.90030 inverted. The original shader applied a shared orientation to differently loaded images. A total loss also painted a dark plane.
2. **Correction.** Keep the two channels together on a single raw PNG if either compressed texture fails. Mark that downgrade, suppress unavailable ground, invalidate old requests and allow retries. Synchronize the color slider with the actual mix on startup. Do not report a source as ready while required images are pending. In B the same fallback scored 0.75491 upright and 0.02799 inverted. A late 1924 request did not displace a newer 1996 selection. Off, 1% opacity, shadow study, delayed and unavailable states issued no aerial draw. A successful retry restored it.
3. **Challenge.** Build A won 15 of 17 comparisons and B won 17 of 19. These counts include repeat controls. In both, the two whole-interior losses were Eastern Parkway in 2026 with the 2024 and 1996 images. The [independent reviewer](R1Z_PILOTS.md) also found that the original loupe position never sampled its inner image. Discard that as a lens test. In C we centered it, used the recorded uniform and removed a 0.012 UV guard band around both seams. The split had 27,277 primary and 22,948 comparison positions. The loupe had 26,924 and 21,674. All four regions beat the controls. Neighboring meshes can still arrive between captures. The reviewer found 435 affected samples. Wait for a stable inventory in the next test.

### Why the winter views stay open

The [paired design](../../research/r1/twentysixth/paired-design.json) selected pixels changing by more than 12 levels when the aerial was removed and by at most five on repeat. Over 56% remained in both winter views, above the 25% minimum. Both still lost. All three earlier controls and both June 24 views won. A time change also changes sunlight and other effects.

The [next experiment](../../research/r1/twentysixth/snow-design.json) changed only the terrain snow uniform during the draw in a diagnostic browser, immediately restoring it. Original snow was 1, rain and autumn inputs 0. The other recorded values including matrices, sun and clock held constant. Each unmodified screenshot after restoration matched its original SHA-256. The production viewer was unchanged by the experiment.

| 2026 Brooklyn aerial | Original | Paired winter | Paired summer | Snow off at original time | Strongest control with snow off |
|---|---:|---:|---:|---:|---:|
|2024|−0.21684|−0.08725|0.88757|0.12390|0.09790|
|1996|−0.07860|0.05214|0.89377|0.11558|0.12902|

**The prediction failed for 1996.** Snow reduces visible detail. Removing it alone cannot explain both losses. The gray winter field over the park becomes dark and the roads become easier to distinguish in both diagnostics. A large building still occupies the left side. Keep the failures, the original controls and the lighting question in the next plan. Do not use the summer view as a replacement.

## Four-area record review

The 2,101 inventory entries remain 1,390 primary records, a separate annex, 306 additional shapes, 392 metadata entries and 12 holds. Within the ordinary time filters, 44 records remain unavailable at every date. The separate inspection sheet shows their original disputed outlines. No identity, interval or asset was promoted.

| Area | Withheld | Register observations | Questions touched out of 120 | Historical finding and next control |
|---|---:|---:|---:|---|
|[Charlotte Street](R1Z_PILOTS.md)|6|40|26|At BX01 the pale roof gives way to exposed ground between the 2018 and 2020 layers. Play courts appear by 2022. An adjacent school roof remains. Obtain an independent completion record or dated view before changing the endpoint.|
|[Eastern Parkway](R1Z_PILOTS.md)|3|41|32|The fountain proxy center lies about 20.5 m from the observed core. Applying its shift to the columns worsens road overlap from 4.0 to 13.4 m². Resolve the basin and bases separately.|
|[Union Square](R1Z_MANHATTAN.md)|19|36|25|At MN03 temporary façade support and demolition both appear on file. The three jobs give 16 East 16th, the scene gives 14. MN13 and MN19 differ by 13.27 m in 2017 roof medians. Seek a dated street view and elevations for each roof.|
|[Astoria](R1Z_QUEENS.md)|16|39|23|At QN16 a 0.5 m southwest perturbation reverses the leading overlap. The 2011 and current street numbers disagree. At QN12 the two surveys agree near 21.85 m with a lower band. Use independent entrances and roof sections before assigning a predecessor.|

The rolling R1T–R1Z register grew from 140 observations on 105 questions to 156 on 106 of 480. All 480 are open. The 374 with no cross-reference in this register are not an estimate of missing historical sources. The complete search denominator remains unknown. All 48 camera families remain open.

### Screen and source inspection

Three records now allow toggling a second 2026 footprint covering at least 10% of the retired outline. The app keeps the original coordinates. In B the alternate control lacked its snapshot year. C names 2026 on the button and the caption. All 501 full build files were checked across B and C. Only those strings and generated chunk references changed. Only the controls changed visually in 12 desktop frames across MN08, QN04 and QN16. All 496 image panel digests, positions and orientations held. All 484 panels carried from R1Y also retained their canvas digests.

- Source checks used original pinned NYC OTI tile pixels, the [R1Y controls](R1Y_EXECUTION.md) and all 176 clean, 176 disputed, 132 largest and 12 alternate views. Minimum retained fraction 0.8482, minimum correlation 0.988898. Minimum advantages over displaced and wrong-year controls were 0.084618 and 0.259654. The independent line check covered all 320 outlines. Worst P95 distance 0.607 CSS px, smallest displaced P95 16.02 px. Roof lean, source gaps and date conflicts remain visible.
- I inspected the 44 comparison sheets, nine additional aerial strips, alternative outlines, narrow and scrolled layouts, failure states, standalone views, pilot comparisons, paired and diagnostic frames. The strips add 33 panels. MN13 and MN19 intentionally repeat a window. In the 1924 Manhattan mosaic, pink hatching crosses several outlines. The 1951 panels and subsequent color views must remain separate readings. Blank panels during forced failures carry no historical meaning.
- Three reviewers checked pilot evidence, Manhattan and Queens separately. Their reports include unresolved discrepancies. The final contact book now separates the scene number from the three filings and qualifies the selected-floor work. I rechecked the revised captions and the affected neighboring frames. At 320 CSS px all 44 disclosures were reachable. Longer entries including QN16 still require scrolling. The first ground book overflowed the phone layout. Wrapping the captions and allowing the figures to shrink fixed that check. These are emulated widths.

## Engineering decision

Tests grew from 317 to 322 passing, with one deprecation warning. Research 22/22, Wave 6 5/5 plus 11/11, policy 279 tiles and five protected structures with zero violations. Policy active and total are 14.68 and 19.01 MB. The viewer type check and private build passed. On B, the eight draw counts were 66, 66, 135, 162 and 183, 101, 121, 222. Both picks worked in 3D and on the minimap. The optional texture test traversed 1K, 2K and 1K with 49 lazy textures. No console or page errors in the completed QA. C retained the pilot code after normalizing chunk references and received direct lens and winter captures. The eight-view run is a B receipt.

Compact is 47,107,030 bytes, only 78,890 bytes under 45 MiB. Full is 81,089,128 bytes by default and 107,801,694 with optional 2K. The full delivery misses the aggregate target. Assembly from the two private archives reproduced all 451 default file hashes. The app's file sizes and policy's asset budgets count different things.

The [next plan](../../research/r1/twentysixth/replan.json) keeps the original winter views, historical controls and dated identity disputes. The Arch shadow, rail alignment and operating dates, study grades, entrances, mesh completeness, source coverage, real-device runs, hardware and vault stages, independent historical approval and owner and community review remain open. No public Cloudflare Pages or R2 deployment, Drive upload or outreach.
