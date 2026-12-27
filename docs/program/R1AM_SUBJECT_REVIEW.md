# R1AM · Independent review of the three pilot cameras

**All twelve focused views keep the selected building mesh inside the clear part of the viewport.** The previous elevated views still clip each subject. Framing passes for these captures only. The photographs, construction dates and ground contact remain separate questions.

I checked the six saved reports and their 72 PNG and 27 page JPEG hashes under `chrononyc-r1am/{focus,prior}-*`. The focused index begins `e396c9e36215`, the prior index `f268abb95ef6`. I reviewed the ordinary pages at both angles, start and return pages, the three previous controls and the six narrow diagnostic views. No new browser runs. The [design](../../research/r1/thirtyninth/design.json) pairs a 2026 scene on April 26 at 13:00 with the 1996 OTI mosaic. It does not propose a matched historical camera.

## Independent projection and color check

I read float positions from every GLB primitive using each buffer view's offset and stride. I projected the local positions directly with the saved ordinary view and projection matrices. The signed distance to a panel uses the greatest separating gap on its four sides. The smallest clearance includes all panels and canvas edges. Angles recovered from the third view row match the planned bearings and elevations. The desktop canvas is about 664 × 622 within the 1034 × 672 page. The 390 × 844 capture is an emulation.

For an additional edge-sensitive check, I included every exact red isolated pixel, including the boundary. The numerator requires exact red again in the complete coded pass and a center outside all listed UI rectangles. This deliberately differs from the project's eroded, color-tolerant metric. The paired values are first and other side, in that order.

| Subject | Width | Clearance in CSS px | Usable exact red | Draws per ordinary frame |
|---|---:|---:|---:|---:|
| Memorial Arch | 1034 | 16.70 / 28.71 | 99.947% / 99.986% | 64 / 24 |
| Memorial Arch | 390 | 16.48 / 24.74 | 99.948% / 100% | 60 / 24 |
| P.S. 61 | 1034 | 18.95 / 17.42 | 98.380% / 98.547% | 7 / 223 |
| P.S. 61 | 390 | 17.97 / 16.95 | 98.422% / 98.574% | 7 / 223 |
| BIN 2010282 | 1034 | 82.74 / 83.70 | 98.179% / 98.194% | 44 / 41 |
| BIN 2010282 | 390 | 60.02 / 60.64 | 98.248% / 98.264% | 41 / 41 |

* At 74° the Arch reaches y 643.34, the school starts at y −18.58 and 2010282 reaches x 666.55. Exact red usable fractions are 64.479%, 13.678% and 99.472% respectively. **The last fraction would falsely pass an edge-clipped building** because the isolated mask also cuts off at the edge. Retain the geometric check.
* None of the focused isolated red centers intersects a HUD rectangle or becomes exact blue. In the worst exact-red case, 2010282 desktop first, 56,720 of 57,772 remain. Another 798 turn terrain green and 254 are unclassified. Thin green cuts at the school wing bases and loss along the house base deserve a grade check. A mixed edge or an untagged ornament cannot be assigned to a neighbor from this test. The coded and isolated records have no ground matrix. Ordinary and repeat matrices and bytes agree, but intermediate matrix equality cannot be independently checked from those records.
* All six returns restore the starting canvas, view matrix and attached UID list. None restores the complete cache inventory. Desktop school loaded counts rise from 30 to 125, for example, with 26 attached at both ends. This is visible in the inventory HUD. A full-page identity claim would fail. Returning from the house focuses the first enabled button, P.S. 61, rather than the house button.

## Visual interpretation and hold checks

**Brooklyn.** The frontal opening is readable all the way to the bases. At 130° the near pier conceals much of the passage. The dark crown merges visually with the distant block, particularly at 390 px. That confusion persists without blue depth loss. The green blocks and gold rectangle are schematic. The 1894 Parks plate, rotated for reading, shows a bare crown and separate foreground shafts. The Eagle illustration and Rand oblique show paired panels between apparent shafts, with a separate return field and low dark gaps in Rand. The current plain return cannot evidence these details, door uses or exact depth. I checked R1AL archive cards `arch1894.jpg`, `eagle1893.jpg` and `rand1895.jpg`. The composite must remain unavailable during the bare-crown study.

**Bronx.** The school's high center and red wings are distinct. The narrow first view exposes a grid and a pale rectangular patch at the far terrain edge. The modeled roof does not reproduce the low southern projection measured in [R1I](R1I_HEIGHT.md). For 2010282, the similar opposing bands of black openings can make the camera change look ineffective. Context and measured bearings −43° and 137° confirm the reversal. A bearing label would help. Neither face establishes the entrance. R1AL Record and Guide cards `lease895`, `v107` and `bronx213` place the corner at 1510 Boston Road and the mortgage at 1500. They do not supply a precedent for the 1565 Charlotte Street mass or for the school on another block.

**Year boundaries.** The staged metadata starts in 1892, 1921 and 1985, respectively. [SubjectView](../../viewer/src/scene/SubjectView.ts) and [PilotHolds](../../viewer/src/scene/PilotHolds.ts) together restrict these detailed models to 1902, 1921 and 1986 onward through 2026. These are software limits. The original automated negatives at 1891, 1920 and 1984 would pass even without the extra hold logic. Explicitly test 1901 → 1902 and 1985 → 1986 in both directions, including a previously framed subject and its ornaments. The six reviewed reports store 2026 images only. The narrow page keeps the 30-year mismatch visible but omits the desktop inventory warning. Sparse background buildings or the blank grid cannot establish historical vacancies.

No historical or community sign-off, publication or deployment follows from this review.
