# R1T · Locating the two 31 Avenue faces in 1950

**Finding.** The 1950 US Census locates the crossing of 33 Street and 31 Avenue in Queens. Both present camera targets lie on the correct side of the avenue and east of the cross street. The evidence operates at the scale of a census block. Neither the two frontage numbers nor the date of either building is resolved by this map.

## Reading the original

The [Bureau of the Census sheet](https://nara-1950-census.s3.us-east-2.amazonaws.com/1950census-maps/New_York/Queens/16-a2-025-04453d.jpg) reads Borough of Queens, Queens County, New York, page 4 of 14. I examined the full 6504 × 7492 scan, legend at upper left and neighborhood at (2370,2900)–(3860,4350). It marks enumeration districts (EDs) in orange and prefixes every number with 41. Dark circled numbers mark tracts. The target junction is approximately column 2927, row 3453 from the top left. The line weight and handwritten boundaries warrant at least an eight-pixel search margin per axis. Sheet A at Little Neck fails the neighborhood test. Headers of J through N do not resolve the hatched subareas.

The scan alone fails the [two street names test](../../research/r1/twentieth/atlas/design.json). I read the [federal ED descriptions](https://nara-1950-census.s3.us-east-2.amazonaws.com/metadata/html/ny.html) alongside it. EDs 41-64 and 41-105 bound the same pair of streets between 30 Avenue and Broadway with a break at 31 Avenue. The two divided eastern blocks have separate EDs where they meet that avenue. The crossing of 34 Street instead meets 41-67 and 41-102 on its east side. These descriptions and the sheet belong to one federal series. They do not supply independent surveyed positions.

| Side by street grid | 1950 ED at avenue | Tract | Census block | Check |
|---|---|---|---|---|
| Northwest | 41-64 | 63 | 6 | 32 to 33 Streets |
| Northeast | 41-66 | 63 | Part of 5 | 33 to 34 Streets, opposite end 41-65 |
| Southwest | 41-105 | 61 | 6 | 32 to 33 Streets |
| Southeast | 41-103 | 61 | Part of 5 | 33 to 34 Streets, opposite end 41-104 |

Do not read the hatched blocks as lots or the orange digits as street numbers. The 33 Street house numbers used to distinguish partial EDs describe boundaries farther along the block. The earlier [Jamaica and Patterson leads](R1S_ATLAS.md) still need an official renumbering chain. A separate Manhattan index check places the bank corner north of E 15 Street at Union Square East in 31-71 (tract 50, blocks 10–12). Across E 15 is 31-72 (blocks 13–16). It resolves neither the bank's rear dividing line nor the grade.

## Camera test and counterexample

The printed 0 to 1200 ft bar spans about 372 px. On 31 Avenue the orange 32→33→34→35 intersections give nominal intervals 89.9, 78.9 and 72.0 m. Contemporary NYC DCP [Digital City Map](https://data.cityofnewyork.us/resource/g6zj-tzgn) line intersections give 79.1, 79.3 and 79.2 m in EPSG:32618. The apparent 0.4 m agreement at block 5 is misleading. Adjacent intervals differ by +10.8 and −7.2 m. Keep the image unregistered.

For the 2024 scene I measured signed offsets from the 33 Street tangent to the north at the DCP crossing and the 32–34 chord along 31 Avenue. Positive offsets mean grid east and north respectively. The crossing is (0.119, −0.915) m in the scene. The camera stations occupy the roadway or its vicinity, where ED assignment to a person would be meaningless.

| View | Eye offsets m | Target offsets m | Test |
|---|---|---|---|
| north31 | +19.23, −6.20 | +13.11, +12.76 | From south toward the 41-66 side, BIN 4009053 |
| south31 | +8.13, +6.62 | +13.30, −11.59 | From north toward the 41-103 side, BIN 4008898 |

Swapping the targets would reverse the avenue test. Both assignments are consistent with the 1950 layout. Keep 33-01 and 33-02 linked to modern building records only. Neither a façade nor an individual door is drawn on the census sheet.

## Capture challenge

I inspected all 24 survey and survey-study color frames across A (ec0483b1), B (53f7d15a) and C (0ec637cd), then C's aerials and grids. Each frame is a July 1, 2024 scene selection. The census sheet constrains orientation alone. The contemporary overhead layer shows the oblique avenue and closely spaced roofs, while the 1950 sheet supplies block divisions. Neither independently verifies the street-view masses.

| Station | Terrain pixels A → B → C | Visible C cells / total | C gap below target, px | Interior gaps, px |
|---|---|---:|---:|---:|
| bankfront | 4377 → 2712 → 4402 | 19 / 151 | 9 | 1 |
| bankcorner | 38349 → 22849 → 39772 | 85 / 151 | 4 | 0 |
| north31 | 40563 → 38182 → 47924 | 30 / 71 | 25 | 0 |
| south31 | 16794 → 16256 → 22478 | 22 / 71 | 15 | 0 |

Counts decode RGB IDs ≥10000 at 720 × 480. Gaps at x360 count pixels from the last target to first ground and missing pixels between first and last ground, respectively. Values agree across modes. All 24 center picks hit the intended building. Each focus mask matches the [R1R](R1R_ATLAS.md) equivalent in full. The 25 lost bank pixels in R1S do not recur.

* **Queens.** The C grid shows the north ray extending up and right, south down and left. Both stop beyond supported ground. In context a taller neighbor hides the north target's right return, exposed in isolation. The south building retains the narrow bright flank and the street recedes at right. C adds support at left in both views, but the dark hole left of center in the north foreground and open band under the façade remain. Do not depict the gap as a stair or the isolated face as an open yard.
* **Manhattan.** C restores much of the oblique foreground trimmed in B. The frontal ground consists of small disconnected patches at the bottom. Its one-pixel internal gap persists. The four shafts and five openings seen obliquely are still legible. Two disconnected support bands in plan leave the threshold and most of the far return unsupported. Neither a continuous curb nor a historical footprint should be inferred.

| ID | Test | Evidence | Failure mode | Result | Limit | Next check | Status |
|---|---|---|---|---|---|---|---|
| T1 | Crossing | QN-D + QNINDEX | Adjacent block | District ring agrees | Names from text | Dated lot map | Block only |
| T2 | Address | 41-65/66 and 103/104 | Split ED as lot | Rejected | No frontage | Address schedule | Held |
| T3 | Scale | DCP vs sheet | One interval matches | Adjacent mismatch | Scan and pencil | Survey control | Held |
| T4 | Bank | MNINDEX | Cross E 15 | 31-71 | Multiple blocks | Tax sheet | Held |
| T5 | Surface | A/B/C | Target clipping | No losses | Ground gaps | Curb section | Held |

[Source receipts](../../research/r1/twentieth/atlas/sources.json) record URLs, UTC, hashes and inclusive byte ranges. [NARA](https://www.archives.gov/research/census/1950/ed-maps) describes the annotations. The [dataset registry](https://registry.opendata.aws/nara-1950-census/) labels the federal work US Government work. Underlying map rights remain separate. No household returns used, no imagery redistributed, no publication or reconstruction approval. Credit NYC DCP, NYC OTI and the [R1S elevation sources](R1S_ATLAS.md).

Replay with NumPy, Pillow, pyproj, Shapely and the original private caches via `python research/r1/twentieth/atlas/replay.py /workspace/scratch`. It checks cached reference hashes, boundary names, camera positions and native frame IDs against [results](../../research/r1/twentieth/atlas/results.json). Rejected or header-only probes marked cache_full false are receipt-only. Manual pixel readings remain interpretations.
