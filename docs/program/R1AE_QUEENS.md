# R1AE · The two sides of 31 Avenue

**Keep 33-02 withheld for 1924.** The light strip reappears roughly ten metres east of modern 33 Street north of the intersection. The opposite axis also disagrees with the photograph. The most useful archival lead is **Rapelje Avenue** paired with Fourth Avenue on the numbered 33 Street axis. The strongest independent physical check concerns the **rise toward 34 Street**. No doorway or 1924 curb position follows.

[Design](../../research/r1/thirtyfirst/queens/design.json) at 6e4246f separates new stations from the known R1AD south strip. Earlier photographs and captures were familiar. This is an automated research review with visual observations. All [twelve questions](../../research/r1/thirtyfirst/queens/review.csv) remain open.

## Follow the whole sheet, beyond the corner

I followed the continuous lines on [DCP alteration CP417](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp417.pdf), Section 316, beyond the corner enlargement used in [R1D](R1D_MN_QN.md). The title block (x 50–1970 y 6310–7020) dates the drawing 17 May 1938. The street plan was adopted 6 May 1943, certified 5 September 1947 and effective 6 September 1947. The street plan does not certify property boundaries. Native 6480 × 7159 scan coordinates below start at upper left.

| Read along | Source regions, x and y in pixels | What the sheet supports |
|---|---|---|
| 31 Avenue | x 430–1420 y 750–1020, x 1480–3660 y 740–1190, x 3640–5990 y 820–1200 | Follow 31ST to JAMAICA then (PATTERSON and AVE.) AVE. along the same line. Marks 14782 and 14775 bracket the east side of the crossing. |
| 33 Street | x 1430–1935 y 4280–6690, x 1560–1967 y 165–4735, read upward | 33RD and (4TH continue by PIERCE toward RAPELJE, AVE. and AVE.) ST. The direction change at Broadway and the distributed lettering make it unsafe to infer the extent of either name in any earlier year. |
| Standards | x 1300–6440 y 110–410 | A handwritten note mentions conversion of Long Island City standard to US standard, adding .023 ft per 100 ft. The exception warns that some blocks do not hold this standard correction. No automatic rescaling. |

These names strengthen the search terms in [R1S](R1S_ATLAS.md). [Trow's 1898 Queens directory OCR](https://archive.org/download/trowsbusinessres00unse/trowsbusinessres00unse_djvu.txt), lines 8161 and 50251, includes Rapelje Avenue in Long Island City and a Shore Road corner. Neither occurrence identifies Jamaica at Fourth. Do not redirect a historic address or assume the same name applied throughout the street.

**Tax-roll search failed the date test.** The [DOF archive](https://www.nyc.gov/site/finance/property/property-assessment-roll-archives.page) states that its online final rolls go back to FY2002. The [city block polygon index](https://data.cityofnewyork.us/d/akq4-haa2) provides a concrete current lookup, borough 4, block 623, **section 4, volume 3**. This is distinct from street plan section 316. The two public catalog queries through 1925 returned no identified block roll. NYC dataset avcv-kcyf covers Brooklyn. r9ca-6t4q returned no matching lot within a limited manufacturing vacancy program. Queens topography and the DCM landing page were inaccessible. No absence or construction inference. Seek the earlier ward-to-block concordance and original rolls before using the modern index historically.

## Parcel test and neighbors

[DOF face records](../../research/r1/thirtyfirst/queens/faces.csv) along the two block fronts yield [these sums](../../research/r1/thirtyfirst/queens/fronts.csv). Use only the cross-street-facing frontage between 33 and 34, with block-face flag 1 and error code 0. The first pass encountered a missing source field on another record. Blank attributes remain missing. COGIS denotes the city's recorded dimension field. Projected length uses the geometry separately.

| Side | Modern lots west to east | CP417 ft | COGIS total ft | Projected ft |
|---|---|---:|---:|---:|
| 623 south | 38, 39, 139, 40, 41, 42, 142, 43, 143, 44 | 194.66 | 194.64 | 198.309 |
| 625 north | 108, 8, 7, 4, 1 | 195.24 | 195.24 | 197.632 |

These nominal sums support the identification of the **block faces**. They leave the ages of each subdivision open. The projected difference reverses which side looks longer. Even the hypothetical .023 per 100 correction would be only about .045 ft. The geometry and annotations can share municipal lineage.

Lots 38 and 39 have frontage fields of 20 and 19.33 ft versus projected 21.785 and 20.015 ft. Their common projected edge falls at about +16.50 m across 33 Street, outside the apparent +15 m edge by only 1.5 m. [Current OTI outlines](../../research/r1/thirtyfirst/queens/footprints.csv) extend 11.242 and 0.519 square metres beyond their respective digital lots. This is a layer disagreement, no finding of encroachment. The R1AD stress test already showed a 2 m east shift intersecting the neighbor. No wall should be snapped to the lot or inferred from the image.

## Two new aerial transects

Before computing offsets I read [whole-metre marks](../../research/r1/thirtyfirst/queens/marks.csv) on the unchanged R1AD axes, nearest source pixels at 8 display pixels per metre. Compare the inner gray band and the thin brighter rims separately with NYC OTI Roadbed 2022. The basis rotates EPSG 32618 about the R1AD scene origin. The NAD83 to current scene horizontal comparison is approximate, without a local survey tie. Each [signed offset](../../research/r1/thirtyfirst/queens/streets.csv) is the mean of two apparent edges less the modern polygon midpoint at that station.

| Profile | Inner marks | Rim marks |
|---|---|---|
| 33 Street north, −20 to −100 m, source 10350004002 | 15 pairs, median 9.74 m east, range 9.12–10.70 | 12 pairs, median 9.23 m east |
| 31 Avenue east, +20 to +65 m, source 10350002502 | Only 2 pairs, about 4.95 m north | 10 pairs, median 4.39 m north |

West-edge interference near −45 m and bright patches across the north margin of the avenue make the incomplete readings material. Quantization and common image error preclude interpreting the decimals as accuracy. The north result corroborates the local appearance south of the crossing. The transverse result is weaker. These are neither a fitted 2D correction nor a proven road move.

I compared all four source grids and all five R1AD areas-c Astoria captures. In 1924 a faint diagonal trace runs southeast from the pale junction. It never resolves a doorway at 33-04. The 1924 filter hides 33-02 while the 2026 overlay intersects the band. In 1951 a broad white margin runs along the north frontage beside deep shadow. No steps or reliable grade follow from it. In 1996 the roof series and curbside vehicles help distinguish the two axes. The 2024 crossing markings and roof row clarify orientation without fixing the earlier division. The standalone 320 px enlarged plate correctly separates the two centers, at (161,349) and (237,304). Keep the curb uncertainty.

## Vertical challenge and controls

The federal [NGS radial query](../../research/r1/thirtyfirst/queens/control.csv) returned eleven marks, none in the window. A second query returned identical bytes. Closest KU1062, roughly 774 m away, is a scaled horizontal position. Its 1952 description places the disk on PS 126 at 21 Street and **31 Drive**, not 31 Avenue. KU1065 was not found in 2006. The 1903 survey of KU3930 used a flagpole on PS 84 with scaffold clearance over rooftop structures, recovered in 1932. Its reference KU3991 has only truncated coordinates with codes XX and NN, reported destroyed and no geodetic control. Reject them all for the corner.

**A relative rise survives the challenge.** The red CP417 centerline grades 39.7 and 41.7 imply +0.610 m. I compared [median rises](../../research/r1/thirtyfirst/queens/rise.csv) from non-withheld class 2 [NOAA OCM returns](../../research/r1/thirteenth/atlas/nodes.json) within 3, 4 and 5 m of the scene crossing and the next axis 79.32 m east. Series 4920 gives +0.64 m at all radii. Series 9306 gives +0.61, +0.60 and +0.60 m. A post hoc challenge sampling 10 m east and 4.5 m north instead gives +0.745 to +0.765 m. At 4 m the original samples contain 67/57 and 360/43 returns. Different slopes, shadowed ground samples and traffic limit this comparison. No absolute datum transformation or construction date inferred.

The [city grade dataset](https://data.cityofnewyork.us/d/bsin-59hv) uses 2022 footprints. Floor minus lowest grade yields 0.173 m at 33-02 and 0.105 m at 33-04. Both subgrade flags are N, meaning no space was observed. Neither measurement locates a threshold. The 5th percentile of [class 2 observations](../../research/r1/thirtyfirst/queens/laser.csv) up to 2 m outside 33-04 is 1.46–1.60 m lower than its published grade. Adjacent depressions and misclassification are alternatives. Never reconstruct a step or cellar from these centroids.

## Replay

[Source ledger](../../research/r1/thirtyfirst/queens/receipts.json) includes 51 requests with status, time and response digests when available. The municipal and federal observations are factual extracts. Preserve private-only visual review of CP417 and OTI. No new imagery included. From the checkout, with the R1AD, R1D, R1S and R1M caches mounted, public.py reuses cached responses. A live refresh can return changed bytes. Replay fails on receipt mismatch.

```sh
R=research/r1/thirtyfirst/queens
S=/workspace/scratch
.venv/bin/python -B "$R/public.py" "$S"
.venv/bin/python -B "$R/trace.py" "$S"
PYTHONPATH="$S/r1h-atlas/lib" .venv/bin/python -B "$R/replay.py" "$S"
for n in faces fronts footprints control rise laser streets; do cmp "$R/$n.csv" "$S/r1ae-queens/$n.csv"; done
```
