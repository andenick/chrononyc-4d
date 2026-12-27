# R1AC • Does the modeled roof match the surveys?

**R1 stays open at 0/6.** This is investigation 29, starting at `09c7bad`. Read the [frozen design](../../research/r1/twentyninth/design.json), [results](../../research/r1/twentyninth/results.json), [verification record](../../research/r1/twentyninth/verification.json), [private replay](R1AC_REPLAY.md) and [next brief](../../research/r1/twentyninth/replan.json).

## Finding and decision

The delivered 1500 Boston Road roof conflicts with the elevation data near the inside of the bend. At scene coordinates 4.5 m east and −71.5 m north, the mesh reads **21.41 m**. The 2013–14 and 2017 surveys give **2.18 and 2.17 m** above their local ground references. A second example at 1.5, −64.5 m has no early returns. The later median there is −0.46 m. No inference to a basement or open yard is warranted. The two examples were selected after looking at the pattern.

Keep the existing model under review. Do not backdate a recess to 1977. The new inspection tool shows the actual mesh in neutral materials and two measured fields with no interpolated walls. The detailed viewer now warns at selection and links from both the inspector and Building coverage when built with the optional study.

The ray test uses all 480 triangles in the reviewed GLB. The generator's solid crown is 0.72 m above the 20.69 m nominal roof. Of 761 sampled cell centers under the model, 741 hit that cap and 20 hit the 23.64 m box. All 717 city footprint centers are covered, plus 44 beyond the city outline. The overhang means the city polygon and projected roof area differ. A full mesh is not evidence of a continuous roof. The viewer’s plan and laser measurements are approximate in the local frame. The mesh uses a zero base, while first-return heights are relative to each flight's exterior class 2 ground median. No absolute datum agreement was established.

## Two different tests

| Predictor of the 2017 relief | Mean absolute error | Mean signed residual |
| --- | ---: | ---: |
| Delivered model | 1.4461 m | +1.0486 m |
| Earlier survey | 0.8160 m | −0.2301 m |
| Earlier survey translated 4 m east | 4.5983 m | −2.6098 m |

For each surface subtract its median on identical support, then compare predicted minus observed relief. All 487 centers lie one metre or more inside the plan with at least two first returns per measured cell, including the displaced comparison. The earlier survey beats both alternatives by the prespecified 0.50 m margin. Coverage bias matters. Only 38 of the 82 low 2017 cells survive this test. The comparison measures relief on shared cells. It cannot prove a common footprint, validate corners or certify absolute height.

The [independent pilot test](R1AC_PILOTS.md) instead used a connected group of 23 low cells in the earlier flight. Eighteen are low again. Shifting that group two metres east gives 19. The off-site check scores 23 but shows more split returns. This prevents a precise cut. Both the shifted and fixed positions are explorable on the 2017 grid. The +4 m full-field error and two-metre group experiment have different denominators.

## Four-area evidence review

The combined file pairs the live roof tool with verified captures. Four 1924 controls use July 1924 records. Sixteen additional captures use July 2026 records over four aerial years. The compact app is byte-identical to R1AB. All frames came from a new browser run. The aerial is independent of the record date.

- **Charlotte Street**. The modern outline appears over the 1924 bend only in the mixed-date control. The dark 1951 curve cannot count floors. Later roof features and the laser field challenge the solid cap. The curated lot 1 versus recent lot 17 conflict stays visible.
- **Eastern Parkway**. The combined columns and pavilion model remains withheld on both clocks. Survey returns support an elevated eastern candidate. Tree cover may affect the west. The reference panel uses the earlier four-image disputed outline, with the original mask. No footing, independent Arch shadow or railroad chronology was certified.
- **[Union Square](R1AC_MANHATTAN.md)**. Washington was described southeast in 1923 and inside the park by the 1939 guide. Neither the relocation date nor pole identity is settled. The inventory point remains withheld. The bright 1924 seam corresponds to a source gap. The comparison includes the 1923 public-domain plates and factual findings from the 1939 guide.
- **[Astoria](R1AC_QUEENS.md)**. The 1924 control holds BIN 4008898. The present outline overlaps apparent roadway in the other 1924 view. Registration remains uncertain. The sign-order reference line changes, and the adjusted positions do not establish a door. The first retrieved explicit 33-02 record from 1983 does not date first use.

## Correction history and residuals

A rendered the model and both surveys. Independent inspection checked 2,688 cells and 13 frames. B introduced a 12 m section zoom, a low-group overlay and a camera that accommodates corner selections. Inspection then caught an oversized clipped scale label caused by restoring the canvas font. C fixed it and added measured text checks. A second reviewer caught the northeast ring touching the edge. D scales only the marker near edges, retaining the selected coordinate. Twenty D captures cover four aerial dates, comparison shifts, keyboard and pointer input, no-WebGL fallback, zoom and widths down to 320. The final combined file also adds zoom and pan to the captured images. All 60 date and area combinations across 320, 390 and 1370 px, both enlargement paths and the embedded roof passed. Chromium used software rendering. The combined HTML was tested from its bytes using Playwright. File handling on a physical handset remains untested.

The eight standard pilot views recorded 66, 66, 135, 162 and 183, 101, 125, 222 calls. The west view varied by four calls from R1AB. Both protected picks worked in 3D and on the minimap. The optional 49 desktop textures loaded on demand and returned to 1K. The standard run exercised the final pilot code. The final link run separately exercised both routes to D and the return. Healthy tests recorded zero console or page errors. The two prior winter failures reproduced on the original build. See the retained scores. The simulated winter views still lose while the isolated aerials pass.

The baseline passed 329 tests. Final gates passed 22/22 research, 5/5 schemas plus 11/11 findings, 279 tiles with five protected zero-window structures and 333 tests with one dependency warning. Compact remains at 47,172,923 bytes. The full default tree is 82,403,246 bytes and exceeds the 45 MiB target. The research matrix has 260 observations covering 176 of 480 questions. All 480 and all 48 camera families remain open. Keep real devices, GPU/vault, wider delivery testing, independent historical verification and community acceptance outstanding. No deployment, uploads, outreach or change to protected files.
