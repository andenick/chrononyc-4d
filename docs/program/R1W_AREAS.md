# R1W · Three tests of apparent shadows in 1924

**No shadow in these windows qualifies as a solar or registration control.** The strongest rejection is at Union Square West. Treating an apparent edge there as a level-ground shadow of the 57 m scene proxy requires the Sun to reach a declination beyond the Earth's seasonal range. The Bronx school yields two superficially plausible vectors, but they start at apparent roof corners. At 33 Street the apparent roof can even be matched to the wrong corner.

## What was measured

The [design](../../research/r1/twentythird/areas/design.json) preceded inspection. I examined three entire 1924 images followed by magnified details and locked [14 candidate readings](../../research/r1/twentythird/areas/picks.json) before querying scene heights or modern job records. Prior work already described the school and its 26.31 m height, so the school was never blind. Each endpoint is measured continuously from the NW outer pixel edge, column then row. A missing second point records a failed identification. I then compared the same seven windows with 1951 and 2024. R1V d/replay supplies the private scene coordinates, records and NYC OTI mosaics. The [replay output](../../research/r1/twentythird/areas/checks.json) records scene hashes, date layers, competing BINs and the actual horizon tests.

| Image case | Apparent length m | Bearing clockwise from grid N | Proxy m | June noon length m | Implied solar declination ° with reading bounds |
|---|---:|---:|---:|---:|---:|
| BX1 · school NW | 34.18 | 42.57 | 26.31 | 8.40 | −2.45 [−6.19, 0.85] |
| BX2 · school NE | 39.00 | 51.82 | 26.31 | 8.40 | −1.26 [−4.58, 1.85] |
| BX3 · east court SE | 18.23 | 42.73 | — | — | — |
| BX4 · east court NE | 23.07 | 35.65 | — | — | — |
| MN1 · south of 15th, north end | 14.68 | 62.20 | 57.00 | 18.19 | **33.08 [30.09, 36.11]** |
| MN2 · same block, south end | 18.09 | 62.99 | 36.32 | 11.59 | 25.74 [21.50, 30.27] |
| MN3 · north of 15th, south return | 21.34 | 67.36 | 45.00 | 14.36 | 27.91 [24.36, 31.66] |
| MN4 · adjacent corner | 22.53 | 66.10 | 45.00 | 14.36 | 26.72 [23.24, 30.41] |
| QN1 · light row NW | 15.42 | 39.66 | 10.10 | 3.22 | −7.18 [−16.63, −0.54] |
| QN2 · light row NE | 14.78 | 39.45 | 10.18 | 3.25 | −6.11 [−15.54, 0.73] |
| QN3 · corner challenge | 19.49 | 45.35 | 10.86 | 3.47 | −8.12 [−16.00, −2.35] |

The frozen June 15 noon example (41° N, declination 23.3°) would point approximately north. Every measured pair has an east component exceeding the reading tolerance. This excludes interpreting those exact offsets as noon ground shadows. It cannot date the exposures.

I added a physical challenge after marking. For an upright of height H casting on level ground, a ground vector (E,N) would give the Sun direction proportional to (−E,−N,H). Its dot product with Earth's axis gives sin δ = (H sin φ − N cos φ) / √(H² + E² + N²). I project local offsets using the individual scene scales and rotate grid north to true north. An initial uniform UTM assumption returned an impossible Bronx latitude and was discarded. The code now checks NYC bounds and uses the Bronx Web Mercator extent to locate the origin and the local metre box for distances. MN and QN use UTM 18N.

Bounds propagate ±3 px per coordinate on each endpoint, using conservative numerator and denominator ranges independently. I screened against a round ±24° envelope wider than actual solar extrema. That extra test is exploratory. No allowance covers wrong identity, unmeasured view angle, altered height or terrain. The intervals are deterministic reading sensitivities, without 95% confidence. Two corners of one roof do not provide two independent controls.

## Independent challenges by area

### Charlotte Street

I re-read [Record and Guide, October 18, 1919, printed p. 300](https://archive.org/download/realestaterecord104newy/page/n309.jpg). Lower right under Schools and Colleges, Crotona Park East at Charlotte, plan 470, specifies a five-story brick school with slag roof. The new NYC DOB NOW return X00679970-I1 filed February 15, 2022 on 2009865 gives 1550 Crotona Park East, five stories and existing height 83 (25.30 m if feet). The scene gives 26.31 m. An original proposal, a lot start field of 1921 and a component filing a century later cannot prove opening day, height datum or continuous roof fabric. See the [2013–17 wing returns](R1I_HEIGHT.md).

BX1 and BX2 bracket a long pale front and dark offset across the road toward park vegetation. Apparent roof span between the picked corners is about 63.6 m, longer than either reading of the 1919 plan's 193.6 ft notation (about 59 m). The two displacement vectors differ by about 7.6 m. In 1951 the dark boundary on the west wraps much farther down the building. The rear center projection and wings are more distinct. In 2024 painted courts and a pale continuous strip are visible, with shade crossing the northern street. BX3 and BX4 at the eastern edge of the adjacent court have no served building within 35 m at their initial points. An elongated dark eastern strip in 1924 gives way to very different lower masses and open space by 2024. Do not substitute Boston Road modern buildings or infer uniform grade.

### Union Square

**A dated frontage conflict.** De Leeuw Riehl, *Both Sides of Broadway*, New York, 1910, [p. 306, n307](https://archive.org/download/bothsidesofbroad00dele/page/n307.jpg) shows 1 through 15 Union Square at 15th. On the right-hand corner a ground shop and four upper tiers with large arches reach a projecting cornice. A higher rectangular mass is visible to the left. [Page 308, n309](https://archive.org/download/bothsidesofbroad00dele/page/n309.jpg) separately shows the 17–29 block. The corner at 17 has an upper setback and a narrow taller neighbor beside it. The [1912 Bromley plate 100, n119](https://archive.org/download/atlasofboroughof00gwbr_3/page/n119.jpg), scan window (875,2410)–(1830,3830), distinguishes the 11–15 corner lot 26 from the Spingler and Lincoln buildings to the south. Across the street 17 and 19 occupy narrow separate divisions. These publication dates do not establish 1924 survival.

* MN1 originates near 1016065. The inventory year 1900 cannot imply its current 57 m silhouette in 1910. DOB NOW M00477103-I1 (2021) and M00772013-I1 (2022) both report 12 stories at 15 Union Square West, with existing heights 184 and 185. Under the conditional geometry, even maximizing the norm and north offset separately over the reading rectangle, **a height above 36.41 m fails**. I solved H sin φ − Nmax cos φ = sin(24°) √(H² + Lmax²) by bisection. Both modern filings would fail in feet converted to metres. This rules out that combination of caster, endpoints and level surface. It cannot date an addition or establish the correct height.
* MN2 near 1016063 on the same block is less restrictive. The southern end is brighter than the continuous neighboring roofs in 1924. In 1951 the northern strip is narrow and dark on both sides. In 2024 the eastern face includes bright offsets and a substantially different roof. MN3/4 both approach BIN 1016074, with 1087304 nearly as close at MN4. M00874928-I1 at 17 in 2023 reports 120 and M00484072-I1 at 19 in 2021 reports 144, both 12 stories under 1016074. The conditional cap for MN3 is 44.01 m. At 144 ft (43.89 m) the upper-bound test no longer rejects the pair. The result is sensitive to the height definition. A white scan gap just north makes extrapolation especially unsafe.
* MN5 at (731,1039) is a dark spot in the south island area with adjacent small fuzzy marks. No independent foot and tip are discernible. In 1951 a large forked shadow covers the approach, and in 2024 the paved layout and separations have changed. [Washington's modern dimensions](R1J_ATLAS.md) cannot be assigned here.

### Astoria

* QN1/2 sit at one edge of a light row near 36 Street. Their nearly identical lengths and directions look persuasive. Yet the nearest modern shapes are **opposite addresses**, 31-18 and 31-17 36 Street (4009803 and 4009860), with lot years 1921. The dark feature could include another roof. The adjacent open area intersected by pale tracks changes to repetitive roof rows in 1951 and 2024. No pair of independent dated casters follows.
* QN3 marks an apparent roof southwest of the 33 Street crossing in the image. Its nearest modern polygon instead belongs to southeast 4008898, 9.69 m away. The 1924 southeast wedge contains pale paths in open ground, while the 1951 and 2024 sheets show rows. DOB Q01006601-I1 at 31-05 33 Street (2024) reports three stories and 30 under 4008898. Neither this nor the 10.86 m proxy validates the dark wedge. Preserve the [1924 exclusion](R1M_ATLAS.md). QN4, two street intervals west, lacks a separate base and tip. The [1917 operating evidence](R1V_ATLAS.md) helps identify the corridor, while the broad dark 1951 deck and sharper 2024 view do not fix a 1924 pier.
* QN5 near 31-63/69 33 Street has a large dark irregular mass and narrow pale returns in 1924. The smaller adjacent gaps in 1951 and continuous 2024 row prevent a clean pairing. New York Telephone Company, [1928 Brooklyn, Queens, Staten Island directory n400](https://archive.org/download/brooklynqueensst1928newy/page/n400.jpg), original address crop (3735,2461)–(4020,2495), gives 31-6? 33d and RAV. OCR at character 9642444 suggests 31-69. The final digit is too soft for confirmation. DOB NOW has an address-only hit for the test on 4008878 without a usable existing height. Treat a nearby address as a lead only. The 1928 n75 search for 31-20 36th did not yield a verified visual match. Two later OCR range requests also timed out. The 1927 n302 scan exceeded the retrieval cap and its OCR for 31-15 had confidence 6. No subscriber details are reported.

## Receipts and reproducibility

[Receipts](../../research/r1/twentythird/areas/receipts.json) record private caches, URLs, times and digests. The US books and notices were published before 1931, public domain in the US. New York Telephone Company directory scans via Internet Archive carry CC BY 4.0. The OTI aerials are NYC imagery under CC BY 4.0, cropped and reprojected for private inspection. Modern NYC Open Data building facts are from DOB NOW w9ak-ipjd (188 filings over the 16-BIN filter) and historical footprints ipkp-snf6 (zero rows with these BINs, no negative claim). No uploaded media, new imagery in source control, resident data or geometry edits. See the [open ledger](../../research/r1/twentythird/areas/review.csv).

Run from the checkout with Pillow, Shapely and pyproj against the original private scratch directory. Append an existing private folder after the scratch argument to emit the seven side-by-side sheets, 1924 picks at left, then 1951 and 2024. Replay matched all seven original inspection sheet hashes.

```sh
d=research/r1/twentythird/areas
python "$d/check.py" /workspace/scratch | cmp - "$d/checks.json"
```

| Case | Error risk | Test | Evidence | Finding | Decision | Limit | Next |
|---|---|---|---|---|---|---|---|
| BX | Wrong projection | Origin check | EPSG:3857 | UTM assumption failed | Corrected and repeated | Scene scale | Survey |
| MN1 | Modern height transfer | Seasonal bound | 1910 front + DOB | Infeasible combination | Reject transfer | Off-nadir lean | Frame calibration |
| MN3 | Single height | Same BIN filings | 120 and 144 | Address-sensitive | Hold | Datum | Filed elevations |
| QN1/2 | Parallel equals independent | Compare nearest addresses | 36 Street | Opposite sides | Hold | Registration | Ground points |
| QN3 | Corner swap | Four-way comparison | 1951 infill | Different modern side | Hold | Surface unclear | Dated parcel plan |

## Corrected reader B · independent inspection

I compared all 56 supplied BX, MN and QN frames (1924 plain and marked, 1951, 2024) and three 390 px page captures to the original plates. The reader digest `d0fde551605fce14950ddfde60ba9eda91a6a7bfff38c54e8ef628aac8f068a0` matches the QA report. The 42 embedded 176 × 176 images match the R1V source rectangles pixel for pixel. All pick coordinates match the outer-edge convention. At 352 px display width the color centroids within 9 px of all 25 expected marker centers were within 1.52 display pixels, a rendering check only. The three single points MN5, QN4 and QN5 have no spurious tip. No marks appear on the later frames.

* BX1–2 begin at pale roof margins. The nominal 9.25° difference is correct but their reading ranges overlap. BX3–4 show the neighboring court. Grade change remains possible and unmeasured.
* MN1's 33° contradiction assumes a vertical caster and level receiver. The 1910 corner photo cannot date the 1924 structure. MN3–4 retain the conspicuous white gap. The mobile MN1 selector truncates the last word. Put the case ID first and identify MN1 explicitly in the area-wide note.
* QN1–2 follow the same dark patch. QN3 marks the southwest cue but does not establish its caster. Keep the warning about crossing sides. The diagonal structure at QN4 is distinct from the QN3 intersection.

Lengths to hundredths reproduce the arithmetic. A visible range or approximate value would better convey reading error, for example **MN1 about 15 m, roughly 11–18 m from endpoint choice alone**. No new calibration follows.
