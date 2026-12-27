# R1D • Charlotte Street and Eastern Parkway positioning tests

**Development evidence only.** The school proposal fits the site approximately. The park entrance study compresses the apparent sequence of four uprights. The Arch shadow remains unresolved. Preserve all existing holds, monument window locks and geometry. No accepted ground correspondence, solar solution, historical certification, publication or outreach.

## Error and decision register

| Check | Camera | Prior risk | Test | Observation | Residual risk | Decision | Next evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BX04 proposal | BX 07 | OCR misreads floor count | Read 1919 plan notice 470 | Five stories and two dimensions | Design may have changed | Proposal only | Signed section and acceptance minute |
| BX04 address | BX 07 | Label used as doorway | Intersect 2017724 with lot and school | 1.53 m inside footprint | Address is interior | Site association only | Dated entrance survey |
| BX04 roof | BX 07 | Raw roof mistaken for wall | Read north edge in four mosaics | Bearings within 1°, midpoint differences up to 12.90 m | Relief, shade, projection | No historical wall shift | Rectified stereo and independent wall toes |
| BK05 group | BK 05 | Single point drives four shafts | Compare four repeated dark forms to modeled centers | 83.58–85.52 m versus 36.00 m | Unknown contact and identity | Withhold current sequence | Plan tying four pedestals and two pavilions to curb |
| BK03 upright | BK 02 | Arch calibrates its own sun | Use only separate candidate uprights for shadow scale | Arch mismatches 2.42–9.48 m | Exposure, heights and receiving planes unknown | No solar adjustment | Same exposure and surveyed caster |
| BK04 labels | BK 03, 12 | Catalog point used as centroid | Compare Parks and Design Commission | 8.86 m separation | Different reference conventions possible | Keep surveyed outline | Original setting-out plan |
| BK03 atlas | BK 02 | Plate symbol treated as ground truth | Direct vectors from six legal block corners | 25.52–34.87 m discrepancy | Compass, generalization and corner changes | Reject direct transfer | Independent survey with dated street and monument ties |

## Charlotte Street

[Record and Guide, vol. 104, printed p. 300, schools column](https://archive.org/download/realestaterecord104newy/page/n309.jpg) identifies a **five-story** brick school, slag roof, Crotona Park East at the southeast corner of Charlotte Street, C. B. J. Snyder, no. 470. The 1919 notice gives 193.6 × 125.3. If the separator denotes feet and inches the dimensions are 193.50 × 125.25 ft. Decimal feet give 193.60 × 125.30 ft. Both exceed the current minimum rotated rectangle of 191.955 × 121.186 US survey ft by about 1.55–1.65 ft in length and 4.06–4.11 ft in depth. The ambiguity of the units alone cannot explain the gap. The notice omits the school number. See the [earlier bidding evidence](R1C_BX.md) for the PS 61 attribution. A footprint year of 1921 cannot establish the opening date.

NYC address point 2017724, 1550 Crotona Park in the selected address fields, falls inside BIN 2009865, DOITT 484278, and BBL 2029390045. Its nearest lot line lies 5.91 m away and the nearest building edge 1.53 m away. The city datasets may share lineage. They establish a modern join. The archives do not fix an entrance at that point.

The present north edge measures 58.517 m at 85.526° true. These are unregistered observations of the roof from west to east. Midpoint displacement runs from the present ground edge to each apparent roof edge.

| Mosaic | Length m | True bearing ° | East m | North m | Limit |
| --- | ---: | ---: | ---: | ---: | --- |
| 1924 | 64.406 | 85.987 | +0.522 | +3.361 | Broad low-contrast ends |
| 1951 | 54.865 | 86.232 | +6.630 | −11.061 | West edge in deep shade |
| 1996 | 66.634 | 86.510 | +3.916 | +0.882 | Includes orange west strip |
| 1996 alternate | 58.958 | 86.055 | +7.761 | +0.882 | Excludes strip at visible seam |
| 2024 | 58.991 | 85.618 | −0.383 | −0.244 | Excludes short roof projection |

The second reading of 1996 improves length agreement while almost doubling midpoint displacement. Both readings remain in the record. A constant camera correction or a dated extension inferred from this edge would be speculative.

## Eastern Parkway and Grand Army Plaza

**Four Eagles.** NYC Parks 289 describes four columns. Reading the broad ends of four similar dark streaks in order of increasing east coordinate gives these results. The 1951 view did not resolve the group.

| Mosaic | West to east span m | Three adjacent gaps m | Span bearing ° |
| --- | ---: | --- | ---: |
| 1924 | 85.518 | 31.559, 24.828, 31.823 | 80.573 |
| 1996 | 84.102 | 30.723, 24.828, 31.416 | 80.725 |
| 2024 | 83.582 | 30.723, 24.758, 31.011 | 80.981 |

The repetition makes this a useful contradiction to [existing base indices 1–4](../../research/r1/second/bx_bk/bases.json), which span 36.00 m. A translation cannot repair the difference if the four identifications are correct. These are possible images of the structures mixed with their shadows. The reading excludes the pavilions and supplies no approved replacement coordinates.

**Independent upright attempt.** The 1924 streaks point 1.69° to 3.59° east of north. Their componentwise median vector is (+0.454, +14.232) m. No Arch data enter that estimate. For the Arch itself, the midpoint of two dark ends to a narrow central tip gives (+2.721, +28.238) m. Neither ground contact nor the exact casting element is resolved. These measurements differ from the [earlier registered pier shadow test](../P2_CPU_REVIEW.md) in origin, target and coordinate treatment. Do not subtract one test from the other.

Under a flat common receiver and shared sun, divide the Arch caster height by the candidate column height and multiply the median vector by this ratio. Parks 1463 gives 80 ft total, 1632 gives a 25 ft quadriga and 289 gives 50 ft columns with a 9 ft 11 in large eagle and globe. Added-height cases are stress tests that may double count parts. The observed Arch vector minus the prediction gives the signed residual below.

| Arch ft | Column ft | East m | North m | Norm m | Endpoint sensitivity m |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 80 | 50 | +1.995 | +5.467 | 5.819 | 8.907 |
| 80 | 59.917 | +2.115 | +9.236 | 9.475 | 7.885 |
| 105 | 50 | +1.768 | −1.649 | 2.417 | 10.838 |
| 105 | 59.917 | +1.925 | +3.297 | 3.818 | 9.496 |

North changes sign across cases. There is no basis to select the smallest norm. The [city capture rules](https://github.com/CityOfNewYork/nyc-planimetrics/blob/master/Capture_Rules.md) classify subtype 300000 as spot elevation. The 26 such records within 65 m of Parks 1463 range from 136.37 to 144.73 ft. The nearest lies 22.93 m from the reference point. This cannot resolve the two local receiving slopes. A mosaic date supplies no common frame or clock time. Retain the open residual until surveyed bases, caster tops, receiver grades and flight evidence allow an independently checked prediction.

**Position checks.** The Public Design Commission Arch record in 2pg3-gcaa lies 4.51 m west and 7.63 m north of Parks 1463. Their distances from the current BIN 3347227 polygon centroid are 4.52 m and 4.54 m respectively. Do not average inventory points. Two failed geographic queries are recorded. The Grand Army location-name query recovered the Commission record.

[Hyde's 1911 atlas, plate 24](https://archive.org/download/ldpd_10827094_000/page/n29.jpg) depicts the Memorial Arch and an earlier fountain. The fountain predates Bailey and cannot identify the same fixture. At nominal 3 px/ft, the Arch symbol is approximately 87 × 23 ft against Parks' 80 × 50 ft. Two printed lot runs read 3.030 and 2.970 px/ft. A one percent scale change moves a 260 m vector by about 2.6 m. The plate compass and surviving block directions also disagree. The 1062 west front bears −156.21° versus −152.73° in today's tax geometry. The 1066 north front bears 115.49° versus 118.84°. No rotation was fitted.

To test direct transfer, normalize the printed arrow from tail to tip as north and rotate it clockwise for east. Project corner-to-symbol pixel differences on these axes and multiply by 0.3048/3. Compare with modern corner-to-footprint-centroid geodesic vectors. Plate NW, NE and SW corners correspond provisionally to northmost, eastmost and westmost vertices of the respective current block hulls. Six differences span 25.52–34.87 m. Five corners follow Eighth Avenue and are spatially correlated. The sixth is a clipped corner at Prospect Park West. None has established temporal stability. Reject direct symbol placement without attributing the discrepancies to movement of the Arch.

## Replay and limits

[Protocol](../../research/r1/fourth/bx_bk/protocol.json) · [Raw marks](../../research/r1/fourth/bx_bk/marks.json) · [Measurements](../../research/r1/fourth/bx_bk/measurements.json) · [URLs and verified input hashes](../../research/r1/fourth/bx_bk/receipts.json)

Run `python research/r1/fourth/bx_bk/replay.py` with NumPy and pyproj to check mark arithmetic offline. It does not independently identify objects or re-fetch the records. The school rectangle uses EPSG:2263, boundary distances use EPSG:32618 and all aerial vectors use WGS84 geodesics. Combine the listed zoom-18 global crop origins with local pixel indices and add half a pixel before inverse Web Mercator projection. A hypothetical three-pixel radial ambiguity per end gives about 1.37 m per midpoint and 2.73 m per edge vector. The Arch table allows 2.73 × (1 + √2 × height ratio) for componentwise median propagation. This is a perturbation test. It excludes relief, orientation, source selection and unknown origin errors. It supplies no confidence interval.

The 40 source tiles are credited to NYC Office of Technology and Innovation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only private diagnostic crops were inspected. These previously viewed mosaics and all disclosed points are development evidence. Keep them outside blind evaluation. No fitted adjustment, sealed-point lookup, raster export or historical acceptance.

## Independent review of the five integrated studies

I inspected 13 views at each of 1440 and 390 CSS pixels in the second, focus and final builds. The final sample comprises eight plan comparisons and five milestone views per size. I inspected the underlying four aerial crops at all four sites with the outlines removed, then with the study polygons drawn separately. All eight underlying aerial files for the two areas and five study assets retain their source hashes. The [review ledger](../../research/r1/fourth/bx_bk/views.json) records source, final and preceding focus-frame digests. Final central pixels match the focus build in **26/26** views. **12/26** complete images match pixel for pixel. The central regions are physical pixels x 285–789, y 180–809 for desktop and x 125–664, y 340–859 for mobile. The comparison covers rendering stability only.

**Labels and visibility.** In the second build a 27.8 m Arch record was described as model height even for the 23.6 m early structure. The same standard mislabeled the PS 61 dossier's 26.31 m against the asset's 26.5 m span. In the final build the records separate dossier heights from rendered spans. Both sizes show a distinct aerial year and a dated schematic study. The Library width warning no longer appears on Arch-only views. The 1892 result has a singular candidate count. All five targets remain inside the stage. The mobile comparison scrolls the top navigation out of view to show the controls. In the Library view the bottom toolbar comes close to a background Arch, clear of the selected portal. Low contrast against the uniform model material makes the small sculptural differences and grille hard to read on a phone.

| Subject | Final observations at both sizes | Evidence and limit |
| --- | --- | --- |
| PS 61 • 1924 and 1951 | The orange figure follows three rear projections. The north line runs through dark shade in 1951. | The 12.90 m midpoint difference is visible. The 1919 proposal and city join do not validate this as a registered elevation. |
| 1330 Bristow • 1996 and 2024 | An oblique roof gives way to courts and a path. Both views explicitly withhold the disputed geometry. | The older shape overlaps the courts in a separate diagnostic overlay. The two frames cannot date demolition. The dark lower margin is outside image coverage. |
| Arch • 1924 and 2024 | The earlier dark mass extends well above and right of the outline. Two bright end features are closer to it in the later image. | The 1924 shadow remains on the reference below the 3D study. It cannot validate the solar angle or the chosen state. |
| Library • 1924 and 1951 | The first shows a long structure along Flatbush and separate forms near the reservoir. The later concavity and wings are visible. | Correctly withholds the later Library outline in 1924. The 1951 southern and rear lines disagree with portions of the current outline. Keep the present extrusion separate from historic construction. |
| 1892 Arch | The study shows no modeled crown group or flanking groups. It spans 23.6 m vertically. | Parks 1463 dates the dedication to October 21. The 80 ft figure in [LP-0821](https://s-media.nyc.gov/agencies/lpc/lp/0821.pdf) equals 24.384 m. Exact datum and construction stage remain uncertain. |
| 1898 Arch | A roof group appears above two empty south bases. Vertical span rises to 29.6 m. | Parks 1632. The 6 m increase includes a schematic support and does not independently recover a 25 ft sculpture. |
| 1900 Arch | The viewer's left pedestal gains the first side marker. | Parks 52 places the Army on the south face, west pier. No precise installation date or bronze profile follows. |
| 1901 Arch | The right pedestal gains the second marker. Both flanks are occupied on the south view. | Parks 1090 places the Navy on the east pier. North bases remain an assumption. See [the separate north-side inspection](R1C_INDEPENDENT.md). |
| 1941 Library | The 1951 aerial is explicitly paired with a 1941 portal study. The stepped concave entrance faces the plaza. | The full-wing mass obscures distinctions among phases. The fifteen frames are easier to count in the independent close views. The final note appropriately limits the study to the portal. |

**Geometric cross-check.** Decode the private GLBs and compare sets of distinct position triples across consecutive years. Each Arch phase contains the previous positions. Added positions number 147, 16 and 16. For each group, take the center of its axis-aligned bounding box, drop to local grade and convert east, north, up through the source tileset matrix and EPSG:4978 to longitude and latitude. From these proxies to Parks 1632, 52 and 1090 the east/north differences are (+2.316, +0.988), (+1.435, +1.614) and (+0.783, +1.939) m. The sequence and sides agree. These inventory points have no documented tie to the geometric centers. All four Arch variants have zero window alpha throughout. In local plan the full mesh envelope including overhangs measures 26.8 × 17.2 m at 7.162° north of east versus the current outline's 23.501 × 7.589 m rectangle at 9.164°. Different horizontal sections and the schematic pedestals limit comparison. Preserve the surveyed outline and flag the approximately 2° difference for a surveyed plan.

**Library wings.** [LP-01963, pp. 5–7](https://s-media.nyc.gov/agencies/lpc/lp/1963.pdf) distinguishes the 1940 limestone Branch Distribution Room from upper work in the early 1990s and describes post-1941 changes at the loading area, garage and parking. The newer rounded shape alone cannot date that entire wing. The study uses one 20.5 m wall height around the perimeter and a 29.3 m roof projection. Counting style-bearing quads within 0.25 m of two long facade runs gives 15 along Eastern Parkway and 21 along Flatbush including the extension. The report documents 11 and 13 window sets respectively. The review's flat mass material obscures that difference. Generated strips are a proxy with different segmentation. Do not claim historically measured bays. Obtain period elevations and phase-specific plans before rebuilding these wings. Keep 1997 glazing separate from the 1941 screen and distinguish February 1 inspection, February 3 service and March 29 dedication.

**Repeat the app check.** Run `python research/r1/fourth/bx_bk/verify_views.py BUILD FRAMES --prior FOCUS` against a private packed build and two captures from `scripts/qa_r1d_studies.py`. Omit the last option for the geometry and caption checks alone. The old second-build captions fail the dossier-height requirement. Both final sizes pass the source and span checks. The diagnostics supply no blind points, artifact rights or historical approval.
