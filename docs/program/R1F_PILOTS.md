# R1F · Independent ground challenges in the two pilots

**Registration remains open for both dates and both areas.** The most consequential result is a 1974 legal closure on Charlotte Street. The strongest new Brooklyn control is a historical survey account tied to the retaining wall just east of Central Library. Neither supports moving the imagery. No new calibration, publication or historical acceptance.

## Error and decision register

| Check | View | Prior risk | Test | Result | Unresolved | Decision | Next control |
|---|---|---|---|---|---|---|---|
| BX street | V-BX-01 | Continuous public right of way assumed | Read official plan 11901 and later photographs | Closing effective 1974, axis visible again by 1996 | Implementation and reopening | Split legal and visible histories | Vesting order and public works acceptance |
| BX curb | V-BX-01 | Claremont presumed fixed | Plan 11107 | Change effective 1940 | Field date | Reject | Pre/post setting-out survey |
| BX ground | V-BX-01 | Reuse previous curbs | Ten fresh DCP nodes | Both years exceed context limits | Northern half missing | Reject registration claim | Dated Crotona Park survey |
| BK station | V-BK-06 | Datum origin mistaken for accurate map pin | 1954 ties checked against 1952 account | 7.16 m interpretation spread | Reset post, altered terrain | No precision transfer | Recover original triangulation book |
| BK street | V-BK-01 | Legal axes assumed visible | Ten DCP nodes | Up to 17.40 m | Branches, shadows, seam | Reject precision | Street-grade plans and disjoint ground corners |
| BK structure | V-BK-06 | Single object inferred from tone | Survey notes and two dates | Tower reported razed in 1930 | Earlier library shell | Keep separate | Dated oblique and engineer’s marks |
| Native | Both | Secondary change evicts primary | Change comparison date four times | Defect reproduced and fixed | Other devices | Keep regression | Test user devices |
| G | Both | Fit points double as checks | Verify prior point separation | 20 distinct proxy sites, 0 sealed checks | No epoch-stable survey set | Hold | 12 fit + 8 blind per area and date |

## Charlotte Street

[DCP alteration CP22304](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp22304.pdf), Bronx President’s Bureau of Topography plan 11901 dated February 6, 1973, shows elimination, discontinuance and closing from East 170th Street to about 115 ft south of Boston Road, with a sewer easement. The lower right certificate records Board of Estimate adoption on January 10, 1974 and is stamped January 31. DCP’s **effective date is February 1, 1974**. The upper inset labels 565.03 and 535.57 ft along opposite sides, width 60 ft, and a bevel at Seabury. The lower diagram retains unequal ends of 121.755 and 115.260 ft toward Boston. Do not model a continuous public street in 1977 based solely on surviving alignment. Conversely a filing cannot prove pavement removal, when traffic stopped, or a vacant corridor.

Current DCP DCM still marks a 60 ft improved street. OTI roadbed 98924 gives 34 ft. These are different features. The full intersection-to-intersection chords are 234.38 and 232.90 m respectively. Read from north toward south, broad midpoints in the R1E windows give the following. The earlier curb calibration sampled nearby corners. This is a continuity check, outside the new proxy test.

| Year | Axis m | True bearing ° | Endpoint sensitivity in length m |
|---|---:|---:|---:|
|1924|234.71|163.90|8.60|
|1951|233.85|161.91|8.60|
|1996|236.23|162.24|4.30|
|2024|235.23|162.57|4.30|

The 1924 and 1951 images show long compact roof rows. Detached forms and planted setbacks flank the corridor in 1996 and 2024. Matching length cannot bridge the 45-year gap. Seek the legal remapping and civil works chronology before dating a reopening.

[DCP CP1106](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp1106.pdf) maps Claremont Parkway across the park to Crotona Park East at Wilkins, effective August 17, 1940. Keep it out of the stability set. [CP18133](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp18133.pdf) and [CP18134](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp18134.pdf) show elimination and closing of Stebbins from Jennings to Bristow, effective March 13, 1964. BX37 remained in the diagnostic denominator as a difficult junction with a changed southern approach. No in-frame NGS station appeared in the bounds query. KU4037 West Farms Schoolhouse is outside the area and references a flagpole base. It cannot locate PS 61.

## Grand Army Plaza and the reservoir

The NGS bounds query returned three vertical stations. Their NAD83(1986) horizontal positions are scaled, approximately ±180 m in State Plane. A precise leveled height cannot repair this. [KU1296](https://geodesy.noaa.gov/cgi-bin/ds_mark.prl?PidBox=KU1296) documents a 1952 mark in the north face of the library, 5 ft west of the center of a basement staff entrance and 0.8 ft above entrance curbing. [KU1298](https://geodesy.noaa.gov/cgi-bin/ds_mark.prl?PidBox=KU1298) records the museum entrance, later altered. None authorizes a modern doorway placement.

[KU1297](https://geodesy.noaa.gov/cgi-bin/ds_mark.prl?PidBox=KU1297), designation 22, provides an independent timeline. The 1932 account describes the former water tower site and survey origin. The 1954 recovery records tower razing in 1930, a replacement reference in December 1931, resetting **8 ft lower** after landscaping in 1937, checking in 1939 and plate correction in December 1953. The current 54.794 m NAVD88 height belongs to the mark. It cannot be carried back as a constant ground elevation. The associated [KU3532](https://geodesy.noaa.gov/cgi-bin/ds_mark.prl?PidBox=KU3532) search returned unpublished codes XX and NN. No usable horizontal solution followed.

The [station protocol](../../research/r1/sixth/pilots/station_protocol.json) fixed three interpretations before numerical comparison. The 1954 reference is 38 ft east of a point 80 ft south of the wall’s north end. The single current NYC retaining wall in the query is s2pi-ccum 19400000191. Test against 1952 approximate ties to the south curb (109 ft), wall (40 ft) and southeast return of the library’s east wing (67 ft). Distances below are horizontal US survey feet, measured in a local WGS84 azimuthal equidistant frame centered at the wall end. Use current nearest curb 19225007315 and BIN 3029665 exterior vertex 1. The recovery notes belong to one station family. The city layers share planimetric lineage.

| Reading | Curb | Wall | Wing | Curb slant minus 109 ft if rise is 35 ft |
|---|---:|---:|---:|---:|
| Literal south then east |101.41|57.71|79.29|−1.72|
| Along wall then east |103.64|36.66|58.81|+0.39|
| Along wall then perpendicular |113.67|38.00|62.63|+9.94|

The station estimates span 7.16 m. Choosing a convention after seeing a favorable residual would improperly turn the check into a fit. In C3 the 1924 image shows an angular pale structure and dark projection by the reservoir, separate from a long form along Flatbush. The 1951 image shows the library wing, terrace and oval ground pattern. The disk cannot be picked from either view. The 1954 report identifies exact next records, the Brooklyn Bureau of Highways and Sewers reference cuts in the retaining wall and 1939 station checks. Seek those ties plus independent absolute survey coordinates. Keep the unresolved earlier library form separate from the tower.

## Fresh street-axis challenge

The [frozen assignments](../../research/r1/sixth/pilots/frozen.json) were recorded before measuring errors. All 20 DCP intersections are development checks. No points fit a transform. No new point coincides with the original 16 curb ties per area. Minimum separation is 65.99 m in the Bronx and 49.05 m in Brooklyn. The DCP legal lines have separate institutional provenance from the original curb picks but may share base mapping. The closest OTI roadbed node differs by up to 3.65 m. DCM updates on this data endpoint are paused. A nearby node alone does not prove identical street geometry.

One reader estimated the two pavement mid-axes on 60 date-hidden shuffled crops without target overlays. The reader knew both neighborhoods and had seen the DCP diagram. Color reveals modern imagery. The 128 px windows have randomized center shifts and are enlarged 2×. In readings.txt the first two fields are screen positions on a 4 × 3 board of 256 × 276 cells. Third is the assumed uncertainty radius in original review pixels (2, 4 or 8), approximately 1.1–4.3 m in the Bronx and 1.3–5.2 m in Brooklyn. These are sensitivity assumptions, with larger possible biases at forks, grade separations, heavy shade and scan damage. Retain every attempted point, including poor guesses. Descriptions such as “elevated deck” reflect an initial anonymous visual impression only.

Use R1E’s expanded unregistered imagery, continuous pixel edges from upper left, positive x right and y down. Map through its EPSG:3857 extent, invert to longitude/latitude and take the WGS84 geodesic from DCP to observed, positive east and north. [Numerical results](../../research/r1/sixth/pilots/results.json) and [all point residuals](../../research/r1/sixth/pilots/residuals.csv) include per-quadrant breakdown and individual crossing identifiers. Nearest-rank p95 equals maximum for ten points.

| Window | Mean E m | Mean N m | Median m | RMSE m | p95 m |
|---|---:|---:|---:|---:|---:|
| BX 1924 |−2.27|+2.35|6.34|7.45|12.94|
| BX 1951 |−4.29|+0.72|6.37|7.12|13.07|
| BX 2024 |−2.00|+1.92|4.68|4.87|7.30|
| BK 1924 |+3.36|−0.09|4.96|7.77|17.36|
| BK 1951 |−2.45|+0.07|5.17|8.25|17.40|
| BK 2024 |−1.47|+4.60|4.65|6.10|11.66|

Both modern baseline checks exceed the 4 m RMSE and 7 m p95 context limits. The method itself is too weak to isolate aerial error. BX37 and BX27 are difficult changed or splayed approaches. BK67 presents a skewed fork and BK57 has a diagonal connection across a deep shadow. BX coverage is six southwest and four southeast with no northern nodes. BK has five northeast, one northwest, one southeast and three southwest. No stable street-face partition is established. Mirror and +20 m east negatives exceed p95 limits throughout. No improvement versus original, full coverage, leave-one-out or fold claim is made. G remains short **12 confirmed fit controls and eight sealed checks per area and date**. Parcel limits of 1 m RMSE and 2 m p95 also remain unmet.

## Native inspection and replay

Reviewed 82 native windows in private contact sheets for 1924 and 1951. Bronx D windows expose the vertical 1924 band. Brooklyn rows 4–5 expose horizontal damage. Dark outer margins are padding. Do not trace through these bands. On Chromium desktop 1440 × 900 at 1:1, derive XYZ directly from each longitude and latitude. The Charlotte/Boston corner falls at B2 (529,586), the illustrative wall/east station at C3 (480,412). All 48 probes matched the mosaic coordinates, tile ID, local pixel, hash prefix and RGB channels from a separate tile decode. This verifies addressing, without validating the candidate ground features.

Direct file navigation was blocked in this environment. The original test used local request interception and the fixed test served the same private file path on loopback. [Before](../../research/r1/sixth/pilots/native_before.json), the right side 1951 → 2024 → 1996 → 1951 → Off failed on the second and fourth changes. FIFO eviction removed the active 1924 primary image. [After](../../research/r1/sixth/pilots/native_after.json), all five changes remained ready with no page errors. Repeating the full test on final be3ae8c1 reproduced the 48 readings from corrected candidate 33f1d5e9 exactly.

Use the project Python environment. The [retrieval register](../../research/r1/sixth/pilots/receipts.json) includes failed probes, metadata and source hashes. Only the small numerical axis inputs are included for replay. Keep original tiles, plans, diagnostic plots and screenshots private. No NGS photographs were downloaded. No external publication or imagery transfer is authorized.

```sh
P=research/r1/sixth/pilots
python "$P/challenge.py" /workspace/scratch/r1e/pack/review
python "$P/challenge.py" /workspace/scratch/r1e/pack/review --raw /workspace/scratch/r1f-pilots --diagnostics "$NEW_PRIVATE_PLOTS"
python "$P/native.py" /workspace/ChronoNYC-R1F/Native.html /workspace/scratch/r1b/tiles "$NEW_PRIVATE_SHOTS"
```

The optional plots use blue starts, orange ends and 4× vector exaggeration. Supply separate, unused output directories outside the checkout.
