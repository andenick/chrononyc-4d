# R1AD · What survives a change of date?

**R1 remains open. Zero of six rounds accepted.** This thirtieth investigation began at `4603437`. The [design](../../research/r1/thirtieth/design.json) and [old frame hashes](../../research/r1/thirtieth/before.sha256) were frozen at `20dd836`. App and research work are in `df3d8f7`. See [how to open the private viewer](R1AD_REPLAY.md), [verification](../../research/r1/thirtieth/verification.json) and [next investigation](../../research/r1/thirtieth/replan.json).

## Four decisions

| Site | Evidence we examined | What the app now shows | Why the case remains open |
| --- | --- | --- | --- |
| [Charlotte Street](R1AD_PILOTS.md) | May 1920 Real Estate Record, block 2966, 1500 Boston Road. A term refers back to 1916. The nearby Charlotte sequence agrees with three nominal lots. | The address predates the 1933 model. In the roof study, compare the model with unshifted survey markers and two displaced alternatives. | No predecessor identity, door location, historical roof section or reliable evidence of a 1977 recess. |
| [Eastern Parkway](R1AC_PILOTS.md) | The east and west pavilion samples behave differently in the two laser collections. The west is confounded by canopy. | Disputed pavilion outlines stay hidden at either filter. The detail explains the sampling problem. | This investigation reproduced the view and retained the earlier finding. No new independent pavilion footing, rail alignment or Arch shadow control was recovered. |
| [Union Square](R1AD_MANHATTAN.md) | Photographs in the Shepps’ 1894 volume, corroborated by street descriptions. In 1929, some Tammany offices were already occupied on Jan 2, before the Jan 8 cornerstone and July 4 dedication. | The comparison distinguishes the monument inventory of Dec 26, 2026 from July 1. The photo panel shows the earlier corners. | Exposure dates and the monument transfers are unresolved. A ceremony cannot date every part of a building. |
| [Astoria](R1AD_QUEENS.md) | The center of a pale band lies roughly 10 m east of the modern road center at the target and farther down the street. The band crosses 69.6% of the tested outline of 33-02 and misses 33-04. | The selected outline is withheld against 1924 records. The 2026 comparison labels the 102-year gap. The diagram shows a two-metre challenge. | Possible registration error and historical road changes remain entangled. The area-wide 12.748 m road-axis RMSE is a different statistic. No historical curb or construction day is established. |

The Bronx pilot reviewer also found seven nearby 1995 tree entries at three positions, including four planting spaces. Do not place seven trees. The Manhattan and Queens panels are embedded in the private standalone edition only. The compact comparison and detailed pilots keep the same date logic.

## A biased sample can make the roof look better

The [support table](../../research/r1/thirtieth/support.json) uses absolute height differences from the already inspected 2017 field. R1AC centered each surface by its median to check relief. Its 1.4461 m model error answers a different question. R1AD reproduces the old data byte for byte and removes the centering step for these new measurements.

| Population | Cells | Model MAE | Flat 20.69 m alternative | Earlier survey MAE on observed subset | Missing earlier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared with earlier survey and +4 m control | 487 | 1.7420 m | 1.5164 m | 0.8402 m | 0 |
| Excluded from shared set | 129 | 7.3610 m | 6.9637 m | 0.3257 m | 59 |
| Full interior | 616 | 2.9187 m | 2.6571 m | 0.7755 m | 59 |
| Interior at or below 16.69 m in 2017 | 82 | 17.7113 m | 16.5018 m | 4.6576 m | 41 |
| One-metre interior edge band | 101 | 6.2048 m | 6.1398 m | 2.5450 m | 9 |
| Model beyond current footprint | 44 | 9.5684 m | 9.2055 m | 4.2296 m | 3 |

Among the 59 missing earlier cells, 40 have no return and 19 have one. Assigning each missing cell a loss anywhere from zero to the predeclared 25 m truncation bound yields **0.7012–3.0957 m** for the earlier survey over all 616 cells. The model's 2.9187 m lies inside. These are bounds on a capped loss. They are neither confidence intervals nor assumptions about ground height. The 20.69 m comparison removes both the solid crown and raised box, so its advantage cannot be attributed to the crown alone. A simple low detector also scores 23/23 twenty metres away. It cannot locate a roof.

The rendered model closes the low strip in both views. Survey markers leave a break. Changing the earlier sample by +2 m changes the selected 2.18 m value to 16.00 m and +4 m to 21.05 m. The survey gap stays a gap. Shifting the earlier low group 2 m east improves its match to the later field from 18 to 19 out of 23. Independent ground and pulse tests remain unstable. No model, outline, historical claim or material was promoted.

## Inspection and correction history

1. A held the image but wrapped the warning over a third line in Brooklyn at 320 px. Canvas height fell from 205 to 188.90625 CSS pixels. The matrix test failed. A also established that a stalled partial HTTP body previously stayed pending beyond 23 s with no retry.
2. B shortened the warning and stabilized the map. Three independent agents inspected the captures. They found an ambiguous model date and inventory day, the 390 px toolbar over the southern approach, and the Astoria caveat below the initial controls.
3. C named the model and snapshot constraints, surfaced each site's evidence and moved the toolbar clear of the map at phone widths. The same reviewers revisited the images. The 20 central map regions matched the previous build exactly in decoded RGB at x [0,864), y [224,700). C passed 24 keyboard captures across three sizes with reduced motion. The July filters preserve the camera. The 1947 map uses separate source notes. The 2024 aerial with 1924 records checks the opposite direction.
4. C's first automated standalone checks encountered a 30 s interception timeout, a managed-browser file navigation denial and a selector that also matched a hidden print sheet. The loopback harness now targets the open dialog. The two-width run produced 38 frames with no off-site request or reported error. At 320 px the enlarged Astoria diagram opened well west of the target.
5. D changed only the standalone wrapper. It centers the enlargement around the point of interest, tightens the narrow card and identifies 1894 as publication. All 38 captures were repeated. The Queens reviewer saw the 33-02 dot at approximately (161,349) with 33-04 visible and the caution readable. The Manhattan reviewer saw Washington, horse and plinth immediately, close to the right edge. Fit retains the entire image, and reading the small credits requires enlargement and panning on a phone. Direct file launch remains unverified.

The four-date inspection of all 44 held sites produced 137 captures. All 484 underlying canvas hashes agreed with the R1Y reference run, including 176 unmarked panels, 176 disputed overlays and 132 alternative overlays. These matches verify continuity. No independent historical approval is claimed for those panels.

## Delivery and review scope

A single 20 s timer covers response headers and the complete body in private pilot builds. The test server withheld the headers, then in a separate case sent a successful response with only 18 bytes. C displayed the retriable loss at about 22.6 and 22.9 s including presentation and capture time. Keyboard retry restored the actual drawn building with the first response still held. Each failed transfer intentionally produced renderer diagnostics. B also exercised cancellation, a damaged index, a 503, truncation, substitution, checksum failure, a hidden tile and repeated retry. The clean and switch controls reported zero errors. Both pilot links opened the pinned study.

C's normal pilot run recorded 66, 66, 135, 162 calls in the Bronx and 183, 101, 121, 222 in Brooklyn. Both protected picks worked on the model and minimap. The optional texture switch requested 49 textures and returned to 1K. No console or page errors in that run. Synthetic Chromium viewports are not physical devices.

The compact comparison occupies 47,176,421 bytes, with 9,499 bytes left below 45 MiB. The single-file review copy occupies 63,958,607 bytes and is outside that delivery budget. The complete default pilot tree is 82,407,520 bytes. The staged optional tier brings it to 109,120,086 bytes. Only the default files ship in the split archives. The separate Policy v2.0 payload measure remains 14.68 MB active and 19.01 MB total.

The gates passed 22/22 research artifacts, 5/5 schemas plus 11/11 findings, 279/279 policy tiles including five zero-window locks and 338 tests (333 before, one dependency warning). The register grew from 260 to 292 observations and from 176 to 191 referenced questions. All 480 questions and 48 camera families remain open. Inventory remains 2,101 records. The 44 holds still apply. No real-device, GPU, bulk-vault, independent human or community acceptance was obtained. Deployment remains held. No Drive upload or outreach.

### Winter remained a failed control

In [the six-frame winter sequence](../../research/r1/thirtieth/winter.csv) the Brooklyn camera stays fixed. The 2024 orthophoto alone scores 0.95687 against its source. The normal scene scores −0.21684 before and after isolation. The corresponding 1996 scores are 0.94242 and −0.07860. Wrong-year controls beat the normal scene both times. Visually the isolated frames show roads and different site surfaces, while the ordinary scene is gray and contains a foreground model over the plaza. This test does not isolate the causes. Both normal pairs fail. Treat the isolated layer as the source view and keep the composed view under investigation. The scoring command exited 1 as designed.
