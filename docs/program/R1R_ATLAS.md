# R1R · East 15th and 31st Avenue

**Keep the bank’s street return distinct from the low back leg.** A blanket step down after 125 ft would cut across measured high surfaces. The Queens records support modern numbering only. Keep the completion dates, south corner in 1924 and all doorway locations unresolved. No reconstruction accepted.

## Where the earlier bank lot ended

I inspected seven page scans in Columbia University Libraries’ *Real Estate Record and Builders’ Guide*. The [source ledger](../../research/r1/eighteenth/atlas/sources.json) contains scan and catalogue URLs, access dates and digests. Coordinates start at the upper left. Facts only from pre-1931 US publications.

* [May 6, 1871, p. 231](https://rerecord.library.columbia.edu/document.php?vol=ldpd_7031128_007&page=ldpd_7031128_007_00000224), middle column near (287,944). The alteration notice lists a one-and-a-half-story brick workshop, 25 feet wide, at **103 East Fifteenth**, with a proposed additional story. Franklin Savings Bank is named. The notice supplies neither a block number nor proof of execution. Do not assign that workshop to the Union Square institution.
* [January 20, 1917, p. 40](https://rerecord.library.columbia.edu/document.php?vol=ldpd_7031148_059&page=ldpd_7031148_059_00000898), right column near (461,258). A mortgage assignment lists **103 East 15th, section 3, block 871**. It mentions collateral on another street. This anchors the address to this block without documenting a sale, lot number or height.
* Reinspection of [Bromley 1912, plate 99](https://archive.org/download/atlasofboroughof00gwbr_3/page/n118.jpg), rectangle (10,2830)–(530,3190), puts the 25-foot parcel **6** at 103 east of the bank on 1. The bank street edge reads 125. The next parcel east reads 7, frontage 50. Its street numeral looks like 107. The [November 22, 1913 lease list, p. 954](https://rerecord.library.columbia.edu/document.php?vol=ldpd_7031148_052&page=ldpd_7031148_052_00001126), bottom right near (464,884), identifies the Swannanoa at 105. Avoid inferring a separate building from a soft numeral. Modern address point **1020380** at 105 lies in adjacent BIN 1017789 on lot 7. Bank point 1020371 is at **101**, with two others at 20 Union Square. No 103 appears in this bounded modern query.
* Four apparent matches fail. March 7, 1891 p. 354 bottom center puts a stable at 103 on **17th**. February 7, 1914 p. 58 right middle lists even numbers on **870**, across 15th. March 2, 1918 p. 263 top center describes five stories on the **26 × 125** site at 24 Union Square adjoining the bank. November 4, 1922 p. 402 upper left has 113 on **16th**. See CU1891scan, CU1914scan, CU589scan and CU1922scan.

**New spatial check.** NYC DOF [Digital Tax Map lot faces](https://data.cityofnewyork.us/resource/sif6-3bej.json) joined by exact endpoints to [lot polygons](https://data.cityofnewyork.us/resource/i38t-6if2.json). On 1008710001, positive unflagged face dimensions are **52, 125, 103.25 and 150 ft**. Both notched edges carry zero with error code 2. Exclude these as dimension evidence. Taking 150 minus 125 gives 25 ft, consistent with 103. Lot 7 shows 50 × 103.25 ft. This gives a parcel hypothesis for the adjacent site in [LP-1945](https://s-media.nyc.gov/agencies/lpc/lp/1945.pdf). Neither the modern lot nor the 1917 listing establishes the conveyance date or exact 1955 construction line.

The projected 103.25-foot edge measures **110.50 ft**. The projected L covers 9,940 square feet versus a nominal 9,081.25 from 52 × 125 plus 25 × 103.25. The assessment’s 52 × 120 building and five stories cannot be assigned to every surface. Await a dated alteration plan, recorded merger or section for ALT 718-1955. The public DOB occupancy series in CO starts in 2012, too late to close this question.

### Local elevation challenge

[Supplement design](../../research/r1/eighteenth/atlas/leg_design.json) fixed after viewing the lot and R1P results. Project the mapped notch perpendicularly onto the East 15th edge and divide the narrow strip at that notch parallel to the street. Clip regions to the building and inset 1.5 m. First returns in classes 1 and 6 above median class 2 elevation within 8 m outside the building, non-withheld.

| Region | 2013–14 median, n | 2017 median, n | Below 10 m, respective counts |
|---|---:|---:|---:|
| Main | 18.09 m, 901 | 18.09 m, 9,540 | 0, 15 |
| Narrow strip toward 15th | 18.185 m, 108 | 18.275 m, 1,028 | 0, 0 |
| Back leg | 6.11 m, 79 | 7.34 m, 804 | 79, 804 |

[Deciles and counts](../../research/r1/eighteenth/atlas/dimensions.json) support a low back region under this alternative partition. Both runs reuse R1P packets. Equipment, different sampling or construction could contribute. The break line is unresolved. Keep the full outline withheld through 1955.

## 31st Avenue

NYC DOF [final assessment records](https://data.cityofnewyork.us/resource/yjxr-fw8i.json) consistently pair all three BINs with the same BBL and dimensions in **nine fiscal years, 2010/11–2018/19**. The current [address points](https://data.cityofnewyork.us/resource/uf93-f8nk.json) fall inside their assigned footprints. Repeated assessments share lineage.

| Face | Lot / BIN | Current points | Entered lot / building (ft) | Footprint versus lot |
|---|---|---|---|---|
| North | 4006250108 / 4009053 | 357837 at 33-01, 11755 at 30-95 33 St | 19 × 100 / 19 × 80, two stories | 92.86% intersection over union |
| South | 4006230038 / 4008898 | 355007 at 33-02, 353127 and 11582 at 31-05 and 31-07 33 St | 20 × 85 / 20 × 70, three stories | 77.26%, with 121 ft² outside lot |

The south mapped edges measure about 21.6–21.8 × 89.3 ft. A record’s width is unsafe for placing a door or clipping the facade. The earlier directories remain address leads in [R1J](R1J_ATLAS.md) and [R1O](R1O_ATLAS.md). The bounded 1928–30 Queens title search found those editions again. No independent dated corner view emerged. The LOC catalogue request returned 403 and stopped. The 1900 field for the north and 1924 for the south remain uncertain. Keep the south withheld in 1924.

## Three camera stations

[Fixed test](../../research/r1/eighteenth/atlas/design.json) on R1Q D. Fit a plane in a 1–4 m ring around each eye XY using class 2 from 2013–14. Exclude withheld returns and modern building polygons. Check 2017 points within **1 m**, independently of the viewer’s broader sampling. Heights in metres NAVD88. Signed residual is return minus plane. The second flight was already known from earlier work. This checks sensitivity without blind acceptance.

| Station | Fit n / intercept | Check n / median | Signed median / absolute p90 | Range of 2017 1 m bin medians |
|---|---:|---:|---:|---:|
| bankcorner | 46 / 13.220 | 30 / 13.340 | +0.120 / 0.139 | 0.505 |
| north31 | 44 / 12.617 | **6** / 12.565 | −0.053 / 0.075 | 0.230 |
| south31 | 66 / 12.378 | 18 / 12.260 | −0.119 / 0.185 | 0.500 |

North fails the ten-point count here. [Raw bins](../../research/r1/eighteenth/atlas/results.json) use a ±1 m strip and require three returns per reported median. All three exceed the 0.15 m flatness veto. The bank’s last bin has only four returns and may touch steps. Removing it still leaves 0.32 m of range. South rises from 12.21 to 12.70 m. Plane extrapolation at the south target would rise only 0.107 m relative to the intercept, while the last two metres give +0.332 m. Avoid extending an eye-plane fit through the crossing. No physical access conclusion.

## Visual review of R1R A and B

I inspected the four desktop pages and all 16 level, survey, level-study and survey-study images at 2024-07-01 on [A](../../research/r1/eighteenth/atlas/visual.json). On [B](../../research/r1/eighteenth/atlas/visual-b.json) I reviewed the revised profiles and confirmed every corresponding color, ID, depth, map and trace PNG stayed byte-identical across 80 comparisons. Decoded RGB center IDs identify the intended BIN in every mode. All target bounds stay inside 720 × 480. The eye moves relative to a flat base. There is no visible terrain or curb to test staircase contact.

* **bankfront and bankcorner.** The survey eyes read 1.96 and 2.01 m relative to model zero. In the corner view the four columns sit left of the five grilles as on the [May 1907 Wurts plate](https://archive.org/download/the-new-york-architect_1907_15-16_plates/page/n84.jpg). The modeled return occupies more horizontal space than the colonnade. The plain tail after the last bay and uniform roof silhouette must not imply the 1907 rear or hidden leg height. The frontal study shows a continuous dark recess and simplified capitals. Neither resolves historic doors or sculpture. The aerial shows dark roof and shadow near the elbow. Survey mode changes 1,239 corner and 1,108 front target-mask pixels versus level.
* **north31.** Survey eye 1.71 m. The right neighbor masks the darker return. Hiding context reveals **12,853** target pixels, with the right bound moving from x469 to x535. The aerial trace runs toward the northeast, consistent with 33-01. No opening detail is recoverable. The profile ends before the aim dot. Blank end intervals should be labeled as unsampled where possible.
* **south31.** Survey eye 1.27 m. The long return at right stays visible beside the darker broad face. Isolation adds **one** pixel. The roof row and shadow across the avenue in the aerial support the corner order only. Changing eye height affects 1,319 target pixels versus 60 north. Keep traffic and tree occlusion unresolved.

**Final B.** Launcher d494f6eb. A’s survey-eye control now identifies 2017 and the header distinguishes 2024 model time. White 2013–14 rings and mint 2017 dots overlap without hiding the missing early samples. The bankfront profile reports insufficient early support both at the eye (five) and selected 13 m. Bankcorner shows 13.27 m in the older eye sample against 13.34 m in 2017. At 9 m along the north and south traces, the older medians are 12.540 and 12.610 m against 12.495 and 12.550 m. Equal rounded eye heights in Queens across the two flights should not imply longitudinal agreement. B’s horizontal warning is important. Keep it visible.

## Decision register

| ID | Test | Earlier risk | Evidence | Failure | Decision | Next check | Release |
|---|---|---|---|---|---|---|---|
| MN1 | Address | 103 confused with 105 | CU1917, AX, FACE | Missing transfer | Keep 103 candidate | Merger record | Held |
| MN2 | Rear | Entire strip lowered | Two flights | Street strip high | Reject simple split | ALT section | Held |
| MN3 | Pose | Full-height return assumed | Wurts and A | Unmatched angle | Diagnostic only | Independent oblique | Held |
| QN1 | North | Address equals age | VAL and AX | No dated occupation | Keep modern aliases | Numbered period view | Held |
| QN2 | South | Parcel equals facade | FACE, TAX | 121 ft² mismatch | No lot clipping | Survey tie | Held |
| G1 | Grade | Flat crossing | Flight comparison | Three vetoes | Retain both eyes | Cross sections | Held |

## Replay and provenance

The first replay failed because the analysis did not exist. An initial two-vertex assumption then failed on lot 7. Its northern face has an intermediate vertex. The check now uses actual face endpoints for chord distances. From the project with NumPy, Shapely 2.1+, pyproj, laspy with lazrs and Pillow, and the private caches, run

```sh
python research/r1/eighteenth/atlas/analysis.py /workspace/scratch
python research/r1/eighteenth/atlas/dimensions.py /workspace/scratch
python research/r1/eighteenth/atlas/visual.py /workspace/scratch/r1r
```

NYC DOF and OTI open-data facts, NYC OTI aerial CC BY 4.0 cropped and projected in the local viewer, Columbia University Libraries public journal scans and Internet Archive print sources for private inspection. NOAA Office for Coastal Management / OCM Partners [4920](https://www.fisheries.noaa.gov/inport/item/49891) and [9306](https://www.fisheries.noaa.gov/inport/item/64728), GEOID18. [Packet hashes](../../research/r1/sixteenth/atlas/receipts.json). EPSG:6347 and scene EPSG:32618 compared approximately. No public release, source redistribution, registration change or human sign-off.
