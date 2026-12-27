# R1AK · Reading the piers and checking the view

**R1 remains open. 0 of 6 accepted.** This is the thirty-seventh investigation inside R1. The [plan and frozen prior results](../../research/r1/thirtyseventh/design.json) extend the failed R1AJ summer control. [Inspect locally and replay](R1AK_REPLAY.md). No production data, public deployment, external contact or Drive transfer.

## What changed at each site

The question register still contains 120 open questions per site. It grew from 539 to 572 observations, from 287 to 288 questions with an observation and from 288 to 395 observations with a direct locator. There are 491 citations, up from 331. Researchers attached 60 locators to 33 new observations and 100 to 74 older ones. New evidence for a rejected interpretation can fill a cell without resolving it. The total number of possible historical sources remains unknown.

| Area and primary investigation | Questions with notes | Observations | With locator | What the built viewer can support |
|---|---:|---:|---:|---|
| [Charlotte Street](R1AK_PILOTS.md) | 57 | 109 | 60 | The 1911 guide puts Boston Road 1500 at Wilkins and 1530 at Charlotte. Its reverse listing is the same witness. The 2026 outline crosses roof tones on the 1924 aerial. Keep the earlier shop and historic entrance unplaced. |
| [Eastern Parkway](R1AK_PILOTS.md) | 71 | 116 | 74 | The new oblique print separates the left outside wall from the wall inside the passage at right. Test the front count on a plain crown. The roof datum, wall recesses and date remain unresolved. |
| [Union Square](R1AK_MANHATTAN.md) | 94 | 195 | 143 | The $551 tenant award and $451.10 net warrant imply $99.90 in deductions. The accounts supply no scaled line. The 1974 circulation observations and the spring 1975 survey of 400 shoppers are distinct. Neither moves a statue. |
| [33rd Street at 31st Avenue](R1AK_QUEENS.md) | 66 | 152 | 118 | Separate 30-95 on 33rd Street from 30-95 on 34th. Modern fiscal records and contemporary numbering leave the 1924 light band crossing the 33-02 outline unresolved. Proposed construction does not date a door. |

In all four areas I compared the 1924 plan with both clocks and the 1951, 1996 and 2024 aerials with the modern record clock. The earlier selection is withheld at all four sites. The Queens and Bronx overlays appear on switching the clock. Later imagery sharpens the building edges but cannot resolve the early addresses. The plaza approaches change near the Brooklyn circle. Trees, shadows and the white strip on the Union Square mosaic limit comparisons there. See the independent [pilot](R1AK_PILOT_REVIEW.md) and [expansion](R1AK_EXPANSION_REVIEW.md) readings. No parcel, rail, statue, phase or height was promoted.

## Inspect, correct and rerender

* **First build, QA root.** Add the Rand print, paired filters for scope and citation availability, keyboard stops in six sources and phase buttons on all three Brooklyn Arch references. The original single tall strip on each front pier disagrees with the repeated arrangement in the prints. The superseded Manhattan note still carried a misleading rationale.
* **Second build, QA/revised.** Add the comparison switch, clarify the old rationale and correct the singular in the reader. Independent reviewers inspected this build while it was called QA/final. Read the build hashes in the reviews. A reviewer caught “pedestrian count”, where the cited lines report observations.
* **Third build, QA/final.** Narrow the phrase to “pedestrian observations”. Only the Union Square catalog and the entry page that pins it changed in the compact viewer. Rebuild and recapture all four areas, including the offline atlas. Both 320-pixel readers now show the [erratum](../../research/r1/thirtyseventh/corrections.json) above the crossed-out historical wording. Preserve prior reports and original keys for audit.

The final compact pass has 522 images after 454 and 522 in the earlier passes. It exercises 30 reference routes, 144 scope and citation combinations, 1,408 grid cell checks, 38 reading positions and the two correction screens. All 20 plan states and dossiers match R1AJ after accounting for the new off-state indicator. The [central plan comparisons](../../research/r1/thirtyseventh/map-diff.csv) against the second build have zero channel difference. The [offline display check](../../research/r1/thirtyseventh/display.csv) verifies 366 source identities across 122 screens and samples 186 visible regions. Minimum correlations are 0.99594 left, 0.99285 right and 0.94547 on the plates. [Sixteen Queens strips](../../research/r1/thirtyseventh/strips.csv) probe small type separately. These comparisons test image presentation. They cannot certify a historical interpretation.

## What the count comparison establishes

The [Rand plate](../../research/r1/thirtyseventh/rand.json) has an 1894 copyright and an 1895 catalog date. Reprints in 1901 and 1907 do not provide two more exposure dates. The +30° view exposes the two walls seen in the print. The reverse view exposes the opposite walls. The opening ratio and roof slope fail as camera controls. Frontal samples from all three sources' buttons reproduce the [same original aperture test](../../research/r1/thirtyseventh/facade-results.json), including 30 rejected scan lines out of 90. None of those frontal samples measures the new alternate.

In the optional variant the two front groups each have three shafts and two roundels. Their depth, spacing and shaft heights are estimates. The upper fields change too. The original base regenerates byte for byte. Both meshes have zero window alpha, identical bounds and unchanged placement and vault. The rendered 23.6 m height conflicts with 24.4 m in the dossier and 27.8 m in tile metadata. The alternate cannot be used with the composite or another dated phase.

At 1280 and 390 pixels the three angles each restore the exact control canvas after switching back. In the [middle half of the frontal frames](../../research/r1/thirtyseventh/front.json) the change touches 9,978 and 1,863 pixels respectively. At a red-minus-blue threshold of eight, the frontal binary silhouettes match. At 24, shading changes hundreds of classifications. The silhouette test is exploratory. A corrupt GLB is withheld on both widths. Switching to the control recovers the model. The separate Retry path remains untested.

The standalone **Compare** file pairs the three scans with exact crops of these desktop canvases. The archive is on the left or, on a narrow screen, above the model. I checked all three sources in both states at widths 320 and 1280. Chromium policy prevented direct file navigation in this workspace. The 12 successful checks loaded the HTML bytes into a network-disabled page. The four-area atlas used loopback then offline operation. This does not establish physical handset access.

## How much of the ground is visible?

The detailed 1K pilot now offers a visibility check and a reversible 74° elevation. The readout divides ground samples still visible around the models by ground samples visible with the terrain alone. The larger mask dimension is 384 pixels. Below one half the viewer suggests another view. Camera movement clears the reading. It describes the last sample, so repeat after resize or inventory changes. The independent [visibility and geometry review](R1AK_GROUND_REVIEW.md) measures full-resolution masks separately.

| Brooklyn view | Ground on screen | Clean samples inside projected window | Decisions agreeing with expectation |
|---|---:|---:|---:|
| [Obstructed](../../research/r1/thirtyseventh/blocked.csv) | 21,790 / 71,485 | 6,737 / 63,129 | 23 / 52 |
| [Elevated](../../research/r1/thirtyseventh/above.csv) | 99,676 / 132,480 | 13,294 / 18,050 | 52 / 52 |

The weather and lighting are a July 7, 2026 simulation at noon over four different aerial dates. The low orbit exactly repeats all 24 earlier buffers, including the misleading 1996 scene that favors 1951. All 29 failures remain. After raising the camera, the roadway, median and crossings appear between roofs. All four dates beat the inversion, shifts and alternative dates on both sampled populations. All 12 wrong-year challenges per pose were rejected. The new view changes both the visible inventory and sampled footprint. The Arch is completely occluded at the low angle. The high view crops about a third of it and misses it entirely in the scoring window.

In [additional diagnostic draws](../../research/r1/thirtyseventh/visibility.json), removing the remaining line and instanced draws after suppressing the historic buildings changes 46,632 pixels in the low 1996 view and 37,073 overhead. These include the grid and isolated fragments. Draw signatures cannot identify each object. The diagnostic is outside the 52 decisions per view.

## Why 15 pixels changed

The 1996 round trip restored the same camera matrices, inventory, tagged colors, isolated terrain and aerial bytes. The ordinary frame, its repeat and the aerial with models differed from their initial state on 15 of 560,900 pixels, at x427–432 and y317–320. The peak channel difference was 11. The independent ray test places 12 centers on BIN 3029629 and the remaining three at edges. The light-space calculation supports a change in filtered self-shadow on reattachment. There is no historical shadow measurement here.

With automatic shadow updates off, loading or disposing a model invalidated the shadow cache but changing the visibility of an already loaded tile did not. The updated viewer invalidates the shadow and historical depth passes on visibility changes. The follow-up keeps 1996 selected throughout. It visits the original view, raises the camera, refreshes the same clock, returns, then refreshes the same clock again. Each stop has two ordinary draws.

The original build reproduces the same 15-pixel difference. The updated one matches the initial PNG exactly on return. [Refreshing the same clock](../../research/r1/thirtyseventh/return.json) corrects those same 15 pixels on the earlier build and changes none on the new build. This is consistent with stale shadow data. The two invalidation flags were not tested separately. Both reproduce the same 1996 low and elevated starting frames. This follow-up isolates a rendering defect. It cannot determine the source date, measure the Arch shadow, or validate the other three aerial years on the changed pilot.

## Audit and next work

The [verification index](../../research/r1/thirtyseventh/verification.json) reconciles 1,649 capture receipts including 865 exact duplicates. The successful browser suites recorded no console or page errors. The three area investigations include query records, failures, evidence restrictions and local replays. The [open work queue](../../research/r1/thirtyseventh/queue.csv) separately identifies the 192 empty questions and 177 individual notes without a locator. Empty questions cluster early, with 48 before 1609, 42 in 1609–1783 and 37 in 1784–1810. Suggested inquiries are search leads. Applicability must be assessed in period, including whether a modern topic makes any sense there. No early period cell supplies evidence of absence.

The four baseline gates passed with 386 tests before these changes. Afterward the strict validator passed 10 reports and 12 JSON artifacts, Wave 6 passed five schemas and eleven findings, policy passed 279 tiles and all five zero-window structures with no violations, and 393 tests passed with one dependency warning. The 14.68 MB active and 19.01 MB total are the existing policy budgets. They exclude the private review packages. TypeScript and both viewer builds passed. The 3D study and detailed pilot are separate builds. The compact reader uses the same original shapes unless the alternate is requested.

Keep the 2,101 records, 44 holds and 48 open camera families. Full search, full visual comparison of every output, independent historical approval, physical device performance, rights decisions, GPU and cold-vault work and South Bronx community review remain open. Browser viewport sizes and selected pixel comparisons cannot complete those gates. Keep Cloudflare Pages and R2 held. No outreach, uploads, publishing or expansion of source permissions.

[Next investigation](../../research/r1/thirtyseventh/replan.json) · [Local replay](R1AK_REPLAY.md) · [Receipt index](../../research/r1/thirtyseventh/verification.json)
