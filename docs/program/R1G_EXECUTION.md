# R1G · Street trees, paving and what the camera can show

**Round 1 remains open. 0 of 6 accepted.** This is the seventh investigation inside R1. The [previous pass](R1F_EXECUTION.md) checked image transfer and revealed obstructions on small screens. This one revisits those obstructions and asks how much of the street furniture and vegetation has a defensible date. The [four-area inspection app](R1G_REPLAY.md) now lets a reviewer challenge a survey observation against five photographs of the same area. The original two 3D pilots have separate controls for dated census overlays and illustrative props. Manhattan and Queens remain comparison scenes.

## Try these four challenges

| Place | Test in Trees | Independent evidence | What stays unresolved |
|---|---|---|---|
| Charlotte Street | In 2015–16 select 475807 and compare crowns, pavement and the fork with Points hidden | In 1984 the city described block paving and bollards at both ends of the closed segment. Remapping was adopted in February 1984 and filed in August 1987 | Physical reopening and conditions in 1977. Do not erase the street surface on the legal closing date |
| Eastern Parkway | Locate 16542 at the plaza and compare road paint in 2014, 2016 and 2024 | The 2025 restoration account reports 194 native trees planted on the berms | Their locations and relationship to street trees. The last aerial predates the report |
| Union Square | Compare 63522, then 81403 and 73238. A crown changes at a corner and a roof gives way to a cleared site and later frontage | The 1976 study distinguishes existing radial paths from proposals. DOT dated paving on Union Square East to April 16–17, 2024 | Site work dates relative to photography, survival of individual trees and historic paths |
| 33rd St at 31st Ave | Compare 311315 and 440415. Inspect the sharp shadow boundaries before reading any absence | 31st Avenue milling in July 2024 preceded August paving. 33rd St work on the two sides came on different days in 2025 | Whether the 2024 photo shows the completed work. The later maple at 440415 cannot be identified in this series |

Read the [Bronx and Brooklyn source decisions](R1G_PILOTS.md) and [Manhattan and Queens source decisions](R1G_ATLAS.md) for primary links, contradictory evidence, work orders and all 44 visual notes. Independent area reviewers inspected **132 full-size built canvas crops** from 2014, 2016 and 2024. All matched separately assembled image bytes. Four Bronx and nine Manhattan or Queens planting records postdate the series. Another five records in the latter two areas need the actual 2024 flight date. Local patch comparisons vary with shadows, resurfacing, image offset and vegetation. No image established individual identity, planting or removal day, or justified a registration adjustment.

## Which observations are actually available

The [receipts](../../research/r1/seventh/trees/receipts.json) pin NYC Parks [1995](https://data.cityofnewyork.us/d/kyad-zm4j), [2005](https://data.cityofnewyork.us/d/29bw-z7pj) and [2015](https://data.cityofnewyork.us/d/uvpi-gqnh) censuses and NYC OTI imagery. The denominators below are rows / distinct projected locations **within each bounded query**. A location may represent multiple addresses or observations. Compare the [machine summary](../../research/r1/seventh/trees/summary.json) to the 12 independent count queries. All results were below the 5,000 row limit. Status definitions, coverage and location methods vary. Changes in counts cannot measure canopy change.

| Area | 1995–96 | 2005–06 | 2015–16 | Later planting warnings | Enlarged views |
|---|---:|---:|---:|---:|---:|
| Charlotte Street | 251 / 121 | 302 / 150 | 785 / 785 | 8 | 27 |
| Eastern Parkway | 707 / 356 | 1,078 / 573 | 1,127 / 1,125 | 1 | 6 |
| Union Square | 544 / 251 | 498 / 256 | 527 / 527 | 20 | 60 |
| Astoria | 636 / 315 | 505 / 185 | 480 / 480 | 13 | 39 |
| Total | 2,138 / 1,043 | 2,383 / 1,164 | 2,919 / 2,917 | 42 | 132 |

Earlier pilot assets carried 440 census records without observation dates or status, a generic 1955 planting field, a rendering category in the common-name field and clamped or rounded diameters. The prior renderer already suppressed the 1955 date for these records. It still used the start of 2015 for every record. Of 2,919 records in that edition across the larger windows, 174 were collected in 2016. The new importer preserves the recorded name and observation day and keeps planting unknown. It separates a palette used for illustration from the species. The private staging step matched all 440 legacy IDs, positions at the published precision and raw names. It changed 359 stored diameter values including rounding changes. The shapes and seasonal colors remain generic.

Only the two pilots contain the 3D overlays. The optional observation layer includes the 211 and 212 rows marked alive in the respective samples, beginning on each observation day. Twelve stumps and five dead trees retain records without living canopies. The separate illustration switch handles 74 speculative trees and 57 lamps. Both switches start off. The 2015 layer can be displayed on a later date as a historical reference. The record does not establish survival. The app warns at 42 selected census IDs of 45 later planting records within 1 m. The two area teams used different candidate filters documented in their reports. Exclusion from these warnings confers no assurance. The other two close-up locations test palette substitutions for 194624 and 189700.

## Failure, revision and replay

| Check | Camera | Risk | Test | Observation | Residual | Decision | Next source |
|---|---|---|---|---|---|---|---|
| Marker priority | Four areas, 512 px crops | Another pin covers a selection | Select every ID twice across builds | 594 of 7,440 first-pass centers obscured, zero on replay after selected point drawn last | Up to 31 observations share one point | Group and cycle, no offsets invented | Field cards and address maps |
| Photo transfer | 20 native mosaics | Shifted tile, crop or origin | Recompute 3857 with PyProj, compare Pillow to browser | All 76,021,760 RGB pixels matched across 1,160 tiles | Source offset and shadows | Keep photo dates separate | Flight sheets and independent ground control |
| Pilot layer | Two 3D defaults | Counts mistaken for visible trees | Compare rendered on and off states | Brooklyn default showed no visible census difference after streaming | Selection is spatially biased | Inspect wider view separately | Survey more blocks |
| Phone | Arch, alley, map | Caption covers target or paused drawing | Compare overlay-free masks at 100% and 150% | All eight initial flows failed a check, revised eight passed | Small clearance over Arch | Preserve label and full drawing buffer | Real phone rotation |
| Recovery | Portrait close-ups | New layout shifts restored mesh | Force context interruption and compare exact samples | Two failures in intermediate version, 12/12 passed after revision | Device GPU untested | Keep original tolerance | Physical device trace |

The [browser receipts](../../research/r1/seventh/trees/review.json) pin both tree readers, the individual test CSVs, camera images and the [132 panel measurements](../../research/r1/seventh/trees/panels.csv). The test checks selection and rendering for every row. The team visually reviewed the 20 aerial overviews, 12 census overviews, 16 close-up layouts, 132 challenge panels and pilot comparisons. No one has individually adjudicated 7,440 historical claims. At narrow widths some option text is truncated in the picker, with the full name in the card. All four areas returned to the built scene and reopened the reader. Desktop, portrait and rotated checks recorded zero unexpected requests, page or console errors.

The pilot before and after views show the removal of unsupported vegetation and poles by default. The antialiased geometry and dated image underneath remain visibly schematic. Several distant blocks end in open grid, and the date of the ground imagery can differ from the selected year. Eight after views took 66, 66, 138, 165, 187, 101, 125 and 223 draws. LP-00821 and LP-01963 were picked in 3D and on the minimap without console or page errors. The date and switch test recorded 16 states with 12 images. In Brooklyn the early default capture was missing streamed buildings, so raw image inequality alone could have concealed a failed visibility test.

A second test zoomed out on the final build. It switched the census off, on and off at a fixed calendar day. We masked the HUD and required both off captures to agree to within three channel values at each tested pixel. The green response appeared and disappeared at 4,618 pixels in the Bronx and 5,885 in Brooklyn. The Brooklyn sample is concentrated on the approach streets. The Bronx pattern follows the curving streets even where the underlying historical photo is inconsistent with the modern context. A local variable collision interrupted the first attempt after the Bronx. The corrected driver repeated both sites. No unexpected requests, console errors or page errors occurred. These masks test visible response only. They cannot count trees, register trunks or measure survival.

## What the other cameras showed

The same 2,101 inventory entries remain accounted for across the program. The 1,391 ordinary entries include a separate Brooklyn case. Another 306 have modern-only shapes, 392 have metadata only and 12 entrance records remain withheld. The trees are an overlapping survey population with separate keys. Never add those rows to building counts.

The 104 general and 62 plan or inventory frames preceded the final phone close-up CSS revision. The final compact build has the same 44 non-entry files. The 40 scene comparisons scored at least 0.96062. The gallery timed out during the first concurrent load. Its unchanged rerun opened all 80 findings and 48 camera links at both widths with zero errors. The 62 camera projections scored at least 0.99810. The final revision ran the 38 study captures, 24 timeline witnesses with 136 checks and [62 mobile, graphics and delivery flows](R1G_MOBILE.md). Additional QA evidence keeps those versions separate.

The visual survey covered those 228 frames by contact sheet. At close range in the 1924 and 1951 photos, building edges soften into the road, especially at 33rd Street and near the Arch. The 1924 Union Square scan contains an obvious white stripe. Some 1951 Queens transition views have dark padding beyond the mosaic. A clear status label marks withheld shapes. The 1947 edition generalizes streets. Keep the image border, shifted street axis, monument shadow and building footprint separate. The desktop study shows the Arch silhouette changed between 1892 and 1898. Its sculpture is schematic. No new independent historical control of that silhouette or shadow emerged here.

## Verification and handoff

The source cache replay rebuilt the full and compact trees, paired entry point, standalone scene and tree reader byte for byte. The compact build totals 35,199,135 bytes. The full private build excluding optional materials is 69,220,012 bytes and exceeds the public limit. Public assets and the release tree are unchanged. All eight protected paths match the main baseline.

The strict gates passed 22 research artifacts, five schemas and 11 findings, 279 tiles and all five zero-window protections with zero violations. Release assets remain at 14.68 MB active and 19.01 MB total. The final suite passed 191 tests with one dependency deprecation warning. TypeScript and Vite passed, with large bundle warnings. The comparison artifacts are private and remain outside both the release assets and Git. See [the replay guide](R1G_REPLAY.md).

## Next investigation inside R1

1. **Charlotte Street.** Seek the opening or works acceptance docket and a dated view from each end of the segment. If a clear 1977 photograph contradicts the later condition, open a separate dated state. Test the detached-house sequence at the lot level. Resolve lighting against commissioning logs.
2. **Eastern Parkway.** Find the berm planting and lighting layout and compare the locations to the conflicting observation at 16542. Seek a setting-out survey for the Arch, a second dated shadow reference and independently dated track plans for both Class C alignments. Keep the courtyard, roadway and berm records separate.
3. **Union Square.** Match the existing paths in the 1976 report to a same-period aerial or survey independent of the proposal. Establish the construction interval at 81403 and 73238 with demolition and completion records. Retest the 1924 scan against a different acquisition.
4. **Astoria.** Check curb and corner returns against independent setting-out records. Find actual flight dates and the 2025 works layout before assigning a pavement or tree change to the intersection. Verify street and rail axes separately.
5. **Cross-area audit.** Reserve 12 fit points and eight unseen controls per area and date. Seek independent dated ground-level views of each feature, including the unreviewed survey observations. Record negative results and withheld cases. Expand the camera coverage past the test fixtures, inspect each output, correct, rerender and request independent decisions. Keep all 48 camera families open.
6. **Operational limits.** Verify handsets, text scaling and recovery on physical hardware. Complete the GPU and vault run on authorized equipment. Finish the community process with human oversight before any release action. The public deployment hold, no contact and zero Drive uploads continue. Remain in R1 until the [acceptance ledger](PROGRAM.md) permits promotion.
