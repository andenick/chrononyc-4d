# R1AI · Four areas, 503 observations and a new Arch comparison

**Zero of six rounds accepted.** This is the thirty-fifth investigation within R1. The largest change in coverage came from finding records for nearby places. Of the 41 questions with a first reference, 25 have only a new context label. No new building shape, time interval or camera registration is approved.

[Launch privately and reproduce](R1AI_REPLAY.md) · [Predeclared experiment](../../research/r1/thirtyfifth/design.json) · [Audit](../../research/r1/thirtyfifth/verification.json) · [Next investigation](../../research/r1/thirtyfifth/replan.json)

## Evidence decisions

|Source work|Questions with a reference / 120|Still empty|Observations|With exact locators|Citations|
|---|---:|---:|---:|---:|---:|
|[Charlotte Street](R1AI_PILOTS.md)|56|64|100|34|37|
|[Eastern Parkway](R1AI_PILOTS.md)|71|49|108|56|60|
|[Union Square](R1AI_MANHATTAN.md)|91|29|164|65|72|
|[Astoria](R1AI_QUEENS.md)|66|54|131|70|76|
|Total|284|196|503|225|245|

The three research teams added 63 observations with 66 citations and supplied 77 citations for 68 older notes. All 480 questions remain open. The 164 questions with at least one direct locator overlap the 181 with report-only notes in 61 cases. The atlas shows the actual questions behind each count. The new context flag covers 35 observations. Earlier notes have not undergone the same scope review. An unflagged observation can still document an unsuccessful identification.

- The Crotona Play Center, pond and Claremont access records describe the district. They cannot fill the Charlotte Street block or establish Boston Road track geometry. Keep 1500 and 1510 distinct.
- The 1894 Parks report distinguishes the Arch, Flatbush works and plaza catch basins. The later library documentation distinguishes February 1941 access and the March dedication. A station improvement does not establish an eastbound surface railway. No independent shadow time was found.
- The 1788 Spingler traverse misses closure by 2.98 m. The adjoining survey differs by 11.70 m. Do not force closure. The positions in the 1939 guide still cannot date either statue transfer.
- In Queens the reported 1849 opening lacks a Rapelje limit. Curb sign orders for the target block distinguish north and south schedules, with the recorded window shrinking from three hours to 90 minutes by 1998. The street opening and curb orders cannot supply a 1924 doorway. Retain the hold on 33-02.

## The Arch · what survives a change of viewpoint?

In the private viewer choose Eastern Parkway, open the archive, choose **1894 · Arch skyline**, then switch between the **1892 study** and **1901 study**. The original plate is attributed to the Brooklyn Department of Parks, printed in 1895 and captioned 1894. The viewer rotates the verified original for reading. It offers the full page and an Arch detail. The publication does not establish the exposure time or exact viewpoint. Source rights and the plate locator are in the pilot report. Private comparison only.

The bare skyline on the plate agrees qualitatively with the early variant. Two capped shafts frame the scene. A later duplicate proposal cannot be used to infer four completed shafts from this view. The massing studies simplify the paired columns, inscription, banding and sculpture. The modeled aerial background remains 1924. The same Arch identity, selection, record date, orbit and visibility checks passed on the return from 1901 to 1892 at both widths.

[Proportion protocol](../../research/r1/thirtyfifth/facade.json) · [All edge readings](../../research/r1/thirtyfifth/facade-results.json)

The diagnostic uses the model normal at 0.125 radians and the viewer's 7.2° minimum elevation. Five lines across the shaft at nominal mid-plane heights of 5–9 m avoid the spring and plinth. The orthographic view is not a calibrated match to the historical lens. Both readers used the same upright scan row, so this is a repeat reading of one source.

|Reading|Opening / outside width|Ratio|
|---|---|---:|
|Plate, first reading|267 / 629 px|.4245|
|Plate, independent|265 / 629 px|.4213|
|Model section|10.668 / 24 m|.4445|
|1280 CSS px screen|132 / 296 px|.4459|
|390 CSS px screen|54 / 124 px|.4355|

The rendered silhouette used a red-minus-blue cutoff of 16 over a monochrome mosaic. At 8, the desktop result falls to .4411. At 24 every scan has extra edges, hence no unique four-edge reading. All 30 ambiguous cases are retained. The reviewer's ±3 px interval is .408–.435. Allowing ±6 px on the first reading admits the modeled ratio. This is a discrepancy worth testing with another photograph or survey. Do not resize the opening or move the Arch.

## Brooklyn · does the year survive the renderer?

At `be425f4` the camera, three image years and tests were fixed before capture. Simulated 14 February 2026 noon uses 51 mm at Central Park. Snow cover is .425. There is no claim about snow at exposure. The new pose differs from all 24 preceding events. Its three tag buffers agree. All 27 native buffers and 12 page captures were inspected. The sun, inventory and projection remain fixed.

[48 decisions](../../research/r1/thirtyfifth/scores.csv) · [Correlations and decomposition](../../research/r1/thirtyfifth/scores.json)

|Aerial|Ordinary lead, whole|Strongest alternative|Isolated correlation|With tagged models suppressed|
|---|---:|---|---:|---:|
|1996|+.00979|2024|.97919|.82716|
|1951|+.13265|North shift|.99668|.88272|
|2024|+.00733|West shift|.98450|.84961|

**One of 48 failed.** With snow disabled on both tagged surfaces, the complete 1996 frame scores .27393 against .29314 for 2024 on 37,709 projected samples. The 22,923 interior ground samples score .95534 against .48631. Decomposing the complete gap gives +.085742 within classes and −.104947 between their means. Ordinary scenes had no losing year here, so the narrower planned prediction about ordinary losses is untested. The independent replay reproduced all terms to within 5 × 10⁻¹⁰. The loss survives three shifted sampling grids and exclusion of unknown tags.

The ordinary 1996 advantage disappears when the reviewer removes the non-upward model class. That is a post hoc sensitivity check. Suppressing 438 tagged draw calls over three frames increases the lead over 1951 from .05444 to .62095. Untagged objects remain near the left edge. Forcing native color changes only 1951. All three isolated sources pass. Whole-scene correlation cannot identify which image loaded on its own. Preserve the earlier 11 failures and this new one separately.

## Finish, inspect, correct, replay

1. Rechecked all six R1AH files, 642 captures, 56 planned and 24 follow-up controls with their original failures. Baseline 370 tests. Reproduced the clipped Queens record and the heading crop caused by centering the entry body in QA.
2. Added the interactive coverage table, report-only filter, contextual labels and the four original Queens reading strips. The paving column preserves both rows of ditto marks. Verified all 16 [strip samples](../../research/r1/thirtyfifth/strips.csv) at two widths in both readers, minimum r=.98427. All 528 table cells across two widths were checked against the catalogs, including exact records returned by every enabled cell.
3. Cross-area reviewers found a fused label, focus collision and an unsupported claim of a walking path in the 1867 reservoir plan. Corrected the spacing and the **Connecting pipe** interpretation, rerendered and rechecked. After a stale three-reference instruction was found, the standalone atlas was rebuilt and recaptured again. Long mortgage and trolley text can still require zoom and panning.
4. All 26 reference round trips and recovery from rejected bytes passed. [20 plan views](../../research/r1/thirtyfifth/map-diff.csv) preserve earlier state, text and all channels in the tested map crop. [330 decoded inputs and 174 measured regions](../../research/r1/thirtyfifth/display.csv) matched expected sources, with minimum correlations .99594 left, .99285 right and .94547 for reference crops. The upright Arch crop scored .99932 and .99742. Final browser reports contain zero console or page errors. Screens are Chromium emulations, not physical-device tests.
5. The private viewer is 54,777,167 bytes and the offline atlas 16,507,889. The policy budget applies to the pilot tiles, active 14.68 MB and total 19.01 MB. The separate full pilot still exceeds the delivery budget. All four project gates passed, including 376 tests, 22 research artifacts, 5 schemas, 11 findings, 279 tiles and five protected structures with zero violations.

The 2,101 records, 44 holds and 48 open camera families remain unchanged. Hardware, vault, physical-device, rights, historical review and community gates remain open. No public deployment, outreach, push or Drive uploads.
