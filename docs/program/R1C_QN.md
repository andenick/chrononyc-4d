# R1C · Astoria, 33 Street at 31 Avenue

**Private evidence review.** These 13 P1/P2 [queue](../../research/r1/followup/queue.csv) findings refine the chronology and locate survey observations. No building perimeter, historic entrance, track placement, public program attendance or community approval has been established. Preserve the [P0 exclusions](R1B_MN_QN.md) and [third-build edge review](R1B_FINAL_QN.md).

The [decision list](../../research/r1/third/qn/decisions.json) links each check to [receipts](../../research/r1/third/qn/receipts.json). Short keys below omit `QNC-`. The [control data](../../research/r1/third/qn/controls.json) includes offsets, sidewalk tests, dated fixtures and 24 local-time boundary cases. Review date in the run environment was 27 December 2026 UTC. The AI reviewer inspected public records and the private comparison images. Human verification remains open.

## Three distinct address returns

Match address-point IDs and DOB jobs by BIN first. Compare the base lot separately. The address ranges of physical IDs 9130, 9131, 24511 and 190748 support present street sides. A coordinate on a footprint does not identify an opening.

| BIN and base BBL | AddressPoint aliases and IDs | Corroboration and limit |
| --- | --- | --- |
| 4009053 · 4006250108 | 33-01 31 Ave (357837), 30-95 33 St (11755) | Legacy job 400369114 at 33-01 signed off 23 April 1993. Job 402437742 at 30-95 approved 11 August 2006. Two labels on the north side of the avenue. |
| 4008898 · 4006230038 | 33-02 31 Ave (355007), 31-05 and 31-07 33 St (353127 and 11582) | DOB NOW filings identify 33-02 on 19 December 2023 and 15 November 2024 and 31-05 on 21 February 2024. Keep 31-07 as an address-point lead. This is the opposing south side. |
| 4008438 · 4006140046 | 31-04 33 St (11073), 32-18 31 Ave (11072) | Job 421053433 signed off 28 September 2015 at 31-04. Address 32-18 has source code 4. Preserve its different source and the west side of 33 Street. |

**Row ends and passages, QN06-02.** I inspected the four OTI [source layers and attribution](R1B_TILES.md) in the third private build. The comparison window starts at (599,581) and spans 275 × 248 pixels in the 1323 × 1331 images. The mapped junctions at 33 and 34 fall near (662,667) and (814,757). South of 31 Avenue the 1924 view has a largely open wedge with narrow pale paths. In 1951 repeated dark roof-like masses run along the south side with a break toward 34th. On the north side, light forms and irregular gaps are already visible in 1924. By 1996 and 2024 both sides contain roof rows with variable shade and returns. No passage width or lot-by-lot occupancy follows from that pattern. The early road checks remain outside accepted registration. Do not draw every south-side 1924 attribute as present in the 1924 exposure.

The 33-17 and 33-20 certificates are alterations. Job 421592011 has a temporary and final certificate in 2019 for 4436882 at 33-17. Two other BINs share lot 4006250001 there. Job 420235310 has a final certificate in 2012 for 4008904 at 33-20. Neither proves initial construction. The former-footprint rectangle returned three rows, including 4436885 on lot 4006250084. Its 2016 end field cannot supply a successor on lot 1.

## What changes along 31 Avenue

* **By 14 September 2023.** DOT's [workshop](https://www.nyc.gov/html/dot/downloads/pdf/31-ave-vernon-blvd-51-st-sep2023.pdf) page 9 shows a painted extension and bike corral at **34 Street**. Page 16 lists **33 Street** among intersections receiving comments. Permits Q012022160C91 and Q012022255D19 cover curb work on nearby approaches in 2022. Both have delinquent confirmation status. The temporary art registry dates *Kaleidoscope* at 34th to 8 June 2023 through 8 May 2024. This is an artwork interval. It cannot date the curb installation. The same registry lists *Drawn from Astoria* over 32nd–35th from 20 April 2026. Keep the works distinct and exclude artwork from assets.
* **2024.** [June proposal](https://www.nyc.gov/html/dot/downloads/pdf/31-ave-vernon-blvd-51-st-jun2024.pdf) pages 25 and 27 show different concepts on either side of 33rd. West shows contraflow and a shared lane. East shows chicanes. The separate [DOT checklist](https://www.nyc.gov/html/dot/downloads/pdf/31-ave-31-st-steinway-ph3-street-design-checklist.pdf) records corridor-level design considerations before implementation. The [May 2026 presentation](https://www.nyc.gov/html/dot/downloads/pdf/31-ave-phase-ii-steinway-st-51-st-may2026.pdf) PDF page 11, printed page 12, still discusses planned loading changes on the 33rd–35th stretch. Do not scale either drawing or infer a signed installation.
* **Permitted operation.** Rows 214 and 215 describe one 33rd–35th weekend program over segments 0067781 and 0067896. With inclusive dates and a half-open daily interval in America/New_York, 12:00 and 19:59 qualify on 6 April and 29 December 2024. The 11:59 and 20:00 cases fail on both days. All four tests fail on Monday 8 April and Monday 30 December and on the two later-year Saturdays tested. No cancellation ledger was located. Neither weekend use since 2020 nor corridor construction supplies event activity.
* **23 September 2025.** [DOT operational projects](https://data.cityofnewyork.us/d/if4c-w48d) record this end date for Phase 3, 31 Street to Steinway. Segment 0067779 spans 32nd–33rd, 0067781 spans 33rd–34th and 0067896 spans 34th–35th. Retired class III rows start 14 October 2016. All three end when class II begins. Use half-open inventory intervals with one class per segment. The three old and new line geometries match and all fit a 1 cm tolerance around the project line in projected metres. This is shared digital geometry. The July 2025 announcement, project end and inventory date do not establish paint or acceptance dates.

## Ramps, racks and lighting

I projected points to EPSG:32618 relative to the shared street node at (−73.921881438181, 40.763582638591). Positive x points east and positive y north. Corners are named by position on the rotated street grid. Two March 2018 survey days account for all eight ramps. Each pair lies inside a distinct sidewalk polygon, 0.66–1.06 m from its nearest edge.

| Corner | Side of junction | 33 St ramp | 31 Ave ramp | Sidewalk source ID |
| --- | --- | --- | --- | --- |
| 1039164 | west | 37719 | 37721 | 10380001567 |
| 1039165 | north | 37798 | 37793 | 10380001787 |
| 1039166 | east | 37740 | 37741 | 10380001682 |
| 1039167 | south | 37801 | 37805 | 10380001561 |

All eight source lengths are negative. Do not take absolute values, infer construction dates or assess accessibility from these fields. The survey predates recent street work. The sidewalk tests use the nearest polygon boundary, which may be an inner edge.

The 11 corral points dated 25 June 2025 fall 1.04–3.19 m outside sidewalk polygons. BC1111–1114 and BC1116 have two site IDs each. BC1115 has one. BC1113 and BC1114 are on the south side of the 33rd–34th block and BC1115 is on the north. Retain per-rack IDs and group them for inspection. Of 22 small hoops, four are just outside the polygons, by 0.01–0.31 m. Avoid snapping. BB2-2013-0527 is a separate fixed bench dated 11 June 2013. An approved CITY telecommunications pole reservation 27457 lacks an installation date. It cannot anchor a lamp, beam or night scene. Fifty live trees and one stump describe the 2015 sample only.

## Map dates and limits

The USGS quadrangle lookup gives Harlem bounds [−74,40.75,−73.75,41] and Central Park [−74,40.75,−73.875,40.875]. All six inspected GeoTIFFs contain the junction. Their embedded coordinates use NAD27. The printed evidence must be read separately.

* **Harlem 1:62,500.** Files 129718, 129719, 129720 and 129722 are variants of an 1897 map. The inspected margins record partial shoreline revision in 1924 and later printing marks in 1967, 1964, 1960 and 1956 respectively. Survey notes on 129718 and 129722 say 1888–89 and 1897. Astoria and Steinway district labels and a generalized grid offer no defensible numbered pier control.
* **Central Park 1:24,000.** Map 122894, published 1947, uses 1941 photography and 1943 roads. Its dark block pattern and line symbols west of the corner can be compared with 137165, where station symbols and three tracks are indicated on the 31 Street corridor. The 1995 date is a photoinspection. Its margin identifies 1966 topography and control, imagery taken in 1977 and other sources, 1999 boundary updates and dashed NAD83 corner ticks. Do not assign all features to 1995.
* **Modern distance check.** The nearest sampled line, 10241001055, is 153.77 m away. The closest sampled structure polygon, 10214000298, is 269.90 m away. The samples represent different feature types. Neither establishes a pier at 33 Street. Withhold elevation and stationing pending structure drawings.

## Decision and error register

Each ID below is prefixed by `F-QN`. Gates describe what would change the decision. The private working directory is `/workspace/scratch/r1c-qn`.

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01-01 | Atlas | Rumsey returned 1873 and 2012 distractors | Retain discovery only | Provenance | Archive | R1C | 2 indexed editions and 2 stable ties each |
| 03-01 | Directory | Weak OCR and Brooklyn-only 1931 titles | Hold institution | Identity | Archive | R1C | 2 dated local sources with certified address |
| 06-02 | Row ends | 1924 attributes conflict with open ground | Keep interval only | Truth | Survey | R1C | 2 block faces checked, 0 original dates from alterations |
| 07-02 | Returns | Alias may be mistaken for entrance | Retain BIN and lot | Lineage | GIS | R1C | 3 elevations with opening schedules |
| 08-01 | Rail | Structure and line offsets differ | Exclude corner viaduct | Evidence | Transit | R1C | 2 tied pier numbers and 1 vertical datum |
| 09-01 | Press | Oregon title and inaccessible catalogs | Hold milestone | Provenance | Archive | R1C | 1 Queens issue plus 1 independent local record |
| 10-01 | Maps | Edition interpreted as exposure | Separate inspection, print and source dates | Time | Survey | R1C | 6 of 6 extents checked, 0 pier controls accepted |
| 11-01 | Curb | Art date conflated with acceptance | Bound by 2023 workshop only | Truth | DOT | R1C | 1 dated acceptance tied to 34th |
| 12-01 | Markings | Two concepts lack stations | No scaling | Evidence | DOT | R1C | 2 signed segment plans and final dimensions |
| 13-01 | Routes | Retirement and start coincide | Switch class once | Time | GIS | R1C | 3 of 3 line pairs checked, 0 dual-active labels |
| 15-01 | Closures | Approval could imply attendance | Separate schedule and observations | Truth | Events | R1C | 24 boundary tests, 0 assumed renewals |
| 16-01 | Fixtures | Negative lengths and mixed vintages | Preserve points, withhold clearance | Safety | Survey | R1C | 8 ramps and 6 groups checked, 0 negative lengths modeled |
| 16-02 | Lighting | Reservation could imply a lamp | Keep hypothetical | Evidence | Lighting | R1C | 1 measured fixture schedule and 2 seasonal checks |

**Search limits.** The directory OCR inspections used public Brooklyn Public Library 1924 and two 1927 files. The weak Presbyterian matches cannot establish a local institution. Four 1931 title results identified Brooklyn. Newspaper catalog errors and zero-result searches are inconclusive. No household details, restricted NYPL media, community contact or archive portal retries were used. The receipts record 120 bounded requests, including 94 returned bodies and 26 failures. Map-view endpoint errors led to queries against the public parent datasets. The pole lookup required text coordinate fields. A capped 300-row permit result was superseded by a specific 23-row 2022 query. Thirteen earlier cached responses and four private derivatives were rehashed, along with all 144 underlying OTI tile bodies. Public release stays held.

## Cross-check against the 26 captured Queens views

I inspected all 13 third-build images at each width in `/workspace/scratch/r1b/pass3-qa` and verified each PNG digest in `frames.json`. These include the raw and outline views of 1924, 1947, 1951, 1996 and 2024, plus massing, selection and swipe. The two widths are 390 and 1440 CSS pixels. All 26 manifest entries have `accepted=false` and 1–3 draw calls. This was an independent read of the saved frames.

**Correction to my initial visual reading.** I initially attributed nearby cyan boundaries in the 1924 panel to the ten present-day south-side records 33-02 through 33-20. The compiled third-build eligibility rule uses `built < year`. Replaying that test on the scene yields exactly the 271 candidates displayed, versus 340 with an inclusive start. All ten carry 1924 and are excluded in the matched 1924 outline. BIN 4008898 appears selected on the 1924 image in the separate **26 December 2026 record** comparison. The mass and selected screenshots label the two dates independently. Keep the strict filter. An optional larger mixed-date label could reduce misreading when the mobile record panel lies below the fold.

* **QN01, 03, 06, 07 and 09.** The early aerial shows the open pattern, the 1951 comparison shows intervening infill, and the 1996 and 2024 comparisons show dense paired roof rows. The swipe separates source layers. No institution, signage or historical door follows. Reprojecting the separately queried FP polygons to EPSG:32618 and restoring the scene origin from `extent` and `box` produced maximum Hausdorff differences of 0.000049 m (4008898), 0.000052 m (4009053) and 0.000065 m (4008438), rounded. All three intersection-over-union ratios exceed 0.99998. This tests coordinate transfer within one city dataset. The image panel reports road mismatches of 12.748, 6.317, 1.414 and 0.928 m across the four aerial epochs. **No polygon move, split or merge is justified.**
* **QN08 and 10.** The map panel explicitly uses the 1947 edition and 1941 record filter. The 1943 roads and generalized dark blocks cannot locate parcel edges. The large oval in the map belongs to the printed sheet and cannot be traced as a structure. The western rail corridor remains separate from the target corner.
* **QN11, 12, 13, 15 and 16.** The 2024 aerial precedes the dated 2025 racks and class transitions. It cannot validate later paint or installation. No measured curb mesh, active event, lamp schedule or seasonal canopy model appears in these frames. The comparison screenshots do not test the live behavior of those unimplemented layers. There is no visual basis to change any of the corresponding holds.
