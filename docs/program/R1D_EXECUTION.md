# Four-area comparisons and delivery checks

**R1 remains open. No rounds accepted out of six.** This is the fourth investigation within [R1](PROGRAM.md). The change from [R1C](R1C_EXECUTION.md) is a set of seven guided questions, five opt-in landmark models in the built comparison viewer, a reference slider and a smaller private package. The historical, ethical and field gates remain open.

## A short tour

* In **ChronoNYC-R1D.html**, select a neighborhood and scroll to **Study a change**. Each pair sets the image, record date, plan camera and selected record together. Disputed geometry stays off. The ordinary date controls remain independent.
* At Eastern Parkway choose **3D** and a milestone. Compare the Arch from 1892 to 1901, then the 1941 library portal. Read the image date separately. The original pilot still combines phases. These study models are deliberately schematic.
* In **Pairs.html** select a site, year and capture layout. Slide right for the app and left for the image alone. The source side is the same clipped image independently reprojected into the camera. The two views are not independent historical witnesses. Choose **Source and method** for the credit and digest.
* **Review.html** links the general 104-frame gallery and 80 earlier follow-ups. Those dispositions do not close the historical search. None of these tools sends decisions, images or requests to a review service.

## What to trust

| Site and comparison | Visible change or mismatch | Consequence |
| --- | --- | --- |
| Charlotte Street, P.S. 61, 1924 and 1951 | School roof and north edge remain legible. The facsimile corrects an OCR floor count. | The 1919 proposal specified five stories. Neither construction acceptance nor surveyed wall positions follow. |
| Bristow and Jennings, 1996 and 2024 | A roof gives way to courts in the newer image. | Keep the building hidden. Recover the last occupied and first cleared observations separately. |
| Eastern Parkway, Arch, 1924 and 2024 | The dark projection extends well past the bases. Independent shadow hypotheses still miss by 2.42–9.48 m. | Do not translate the building to match its shadow. The four upright candidates span 83.58–85.52 m versus a 36 m modeled group. Keep that group withheld. |
| Central Library, 1924 and 1951 | The wedge has changed use and the 1951 roof follows much of the present perimeter. | The 1941 study tests only the portal. Recent upper work and uncertain wing heights preclude a whole-building claim. |
| 20 Union Square, 1951 and 1996 | The earlier roof and later rear extension cannot share a certified perimeter. | Keep the combined footprint out through 1955. Seek ALT 718-1955 and earlier sections. |
| 33-02 31st Avenue, 1924 and 1951 | The later row is visible. A same-year field cannot order construction and flight. | Preserve the 1924 exclusion. An address is insufficient to place an entrance. |
| Across 31st Avenue, 1947 and 2024 | The enlarged street pattern is displaced. CP 417 records a grade of 39.7 on its own datum. | Neighborhood context only. Do not place curbs, transit or surveyed elevations from these symbols. |

The [Bronx and Brooklyn file](R1D_BX_BK.md) documents the facsimile, vector tests, independent geometry measurements, source receipts and all 26 focused app views. The [Manhattan and Queens file](R1D_MN_QN.md) covers 38 USGS symbol readings, two different datum treatments, city plans and 12 final focused views. In-window street RMSE was 25.24 m at Union Square and 21.97 m in Astoria. Even the alternate NOAA grid treatment left 14.83 m and 12.87 m respectively. No ground registration or placement was changed. The [delivery file](R1D_DELIVERY.md) covers failures, retries, asset integrity, timing and byte counts.

## Defects, corrections and replay

| ID | Target | Failure or risk | Change | Check | Observed result | Remaining limit | Next test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D08 | Landmark selection | Orange paint masks masonry | Neutral study clay and plaza-facing camera | Inspect at two widths | Passage clear, crown then side markers visible | Schematic proxy shapes | Surveyed front and reverse |
| D09 | Portal | Library warning appeared on Arch alone | Scope label to visible portal and name later additions | Exercise five dates | Only 1941 shows width warning | Full-height extruded wings | Plans and separate sections |
| D10 | Timeline | Warning below phone fold | Add schematic status beside record date | 390 and 1440 captures | Study and source dates visible together | Day of installation unknown | Bound each install interval |
| D11 | Heights | Dossier 27.8 m shown as Arch model height | Measure loaded vertical span, keep dossier separate | Independent GLB decoding and UI assertions | 23.6 m then 29.6 m, library 29.3 m | Not a surveyed height | Independent elevation controls |
| D12 | Map | Extreme crop obscured street pattern and warning touched compass | Widen both paired views, constrain caption | Rerender and compare crossings | Wider context and separate labels | 1:24,000 generalization | Larger-scale mapped features |
| D13 | Mobile | Sticky dates obscure upper record lines at some scroll positions | Retain focus clearance and record the failure | Review touch simulation | Record readable after scrolling | Partial occlusion still open | Reproduce at intermediate scroll offsets on hardware |
| D14 | Comparison | Axis reversal or wrong image could pass casual inspection | Reproject without optimizing pose and challenge with vertical flip | 28 plan frames | Correlation 0.93332–0.99995, flipped at most 0.25529 | Measures display only | Independent ground evidence |
| D15 | Delivery | Full distribution too large | Extract only the referenced comparison graph | Inventory and hash both trees | 45 files, 34,993,345 bytes | Full default 68,962,513 bytes | Separate pilot dependencies without hiding data |

D01–D07 and the injected failures are in [delivery](R1D_DELIVERY.md). The 17 deliberately broken loads across two builds recovered in one retry. Two rapid request changes kept only the final response. Both builds emitted expected browser network diagnostics for injected HTTP failures. Clean flows had zero console or page errors. Transfer across four independent cold starts fell from 41,285,526 to 7,346,154 bytes in the compact build. A switch to an unloaded year can take longer. The single HTML copy embeds its data and has no comparable transfer saving.

## Verification boundaries

* 22 research artifacts, five schemas, 11 findings, 279 policy tiles, five protected zero-window cases, zero policy violations and 150 tests passed. One external pytest deprecation warning remains. Policy budgets of 14.68 and 19.01 MB describe the unchanged release assets. The compact package is a separate private viewer.
* The ordinary matrix ran twice with 104 captures per pass and 40/40 source projection checks each time. Minimum correlation was 0.96062. Center regions were pixel identical between both passes and the prior R1C captures. Desktop used x 80–1011, y 305–599. Phone used x 50–729, y 310–629 in physical pixels. The one changed screenshot between the two R1D passes was the desktop Charlotte selected record. The height wording changed.
* The final focused run added 28 plan captures and 10 oblique milestone captures. Maximum draws were three for the ordinary comparison and five for the focused set. Both sizes passed the area, milestone, filter, keyboard and gallery checks. The standalone app passed on loopback. The unpacked comparison server opened all areas and the 1901 model with zero external requests. Direct file navigation is disabled in the test browser. The slider page was checked as disconnected HTML, including 56 slider endpoints.
* Contact sheets support visual triage. Independent investigators inspected the focused frames. Neither contact sheets nor reprojection validate every historic output. No physical phone, calibrated field camera, cold vault, RTX or human/community sign-off. The [full program](PROGRAM.md) still requires every prescribed family, epoch, intermediate transition and output to pass. No new public sources were republished in these packages. The existing licensed aerial clips and USGS map layers stay private.
* The eight immutable paths, released assets, DORIS disablement, Red-tier exclusions, 1931 raster cutoff, attribution rules and zero-window lock remain in force. No public deployment, Drive upload or outreach.

## Next R1 investigation

1. Freeze the current scene revisions, all 48 R1 camera families and unreviewed transitions. Cross-reference the 1,391 served records to the original inventories, especially the 414 Bronx and 101 Brooklyn untiled dossiers. Keep every missing or conflicting interval visible in the review register.
2. Work backward from demolition, occupancy and acceptance records in the Bronx. Recover independent receiver planes in Brooklyn, explicit extension plans at Union Square and dated returns at all four Astoria corners. Keep each witness family separate from its derivatives. Reserve held-out controls before any new fit.
3. Challenge the sticky record panel at fractional scroll positions and with enlarged text. Add loss and recovery tests for local graphics contexts. Recheck image delivery, attribution and every affected render. Move from simulated layouts to device evidence only when hardware is available.
4. Continue the private P3 review packet without outreach. Require receipts from independent reviewers and actual devices. Reopen every dependent visual or rights check after a relevant change. Do not advance to R2 until all R1 gates pass.

[Rebuild and repeat the checks](R1D_REPLAY.md)
