# R1AP · Independent review of the Smith and Hyde readings

**No new placement or acceptance is justified.** The nine open Manhattan readings have 17 exact links to nine different JPEGs. I inspected all nine, compared the east frontage to the earlier Bromley plate, tested the survey arithmetic and repeated the bank comparison on the five recovered plan images. The strongest positive result is the arrangement of named premises on a published 1912 block plan. Its street figures remain unsuitable for setting scene grade.

## Smith and the rival gate

- The New-York Historical Society title says “for the year 1897” and the imprint reads MDCCCXCVIII. On printed p192, Liber 23 p494 is between the mariner’s entry and Cooley’s. Smith directs sale of his shop stock. The house interests involving Leonard Regular and John Finlis are both at Golden Hill. I found no Bowery roof inventory in this abstract.
- The abstract and Stokes VI p141 agree on September 28, 1758, November 6, 1762, the reference to p494 and James Duane. Finlis and Finglas are distinct readings. The printed will lists more executors than the later transfer names. Treat the match as a documentary link and verify the original before inferring the legal authority of individuals.
- Stokes reports the Brevoort transfer as unlocated in the record and known by recital. His top entry gives January 29, 1762, while the bottom of the Spingler paragraph has January 29, 30. January 1762 is the safe level of precision here. The March 1, 1788 description starts on the west side of a highway. It cannot place an entrance at the boundary origin.
- The George Tippett entry starts low on p101 in Westchester. The next page continues the 30-acre call through a gate, brook and two black oaks. It also contains other tenures. Follow the entry across the page break before assigning any feature. On p103 the adjustable hay covering appears in a signed editorial note after the probate information. It cannot provide the design of Smith’s dwelling.

**Unadjusted arithmetic check.** I transcribed the p141 legs independently as 26.57, 9.31, 25.13 and 8.42 chains at clockwise azimuths 289.5°, 12°, 112° and 181.5°. Summing length times sine eastward and cosine northward gives an endpoint of (−0.03061, +0.14482) chains relative to the start. The 0.14802-chain gap is 2.98 m on a 66-foot chain. Joining that endpoint directly back to the origin gives 22.312 acres against 22.05625 implied by 22 acres and nine square perches. This reproduces the [R1AI discrepancy](R1AI_MANHATTAN.md). Even allowing half a link per length at the printed bearings could explain at most 0.020 chains in total. Bearing precision, rounding conventions, copying and the underlying survey all remain open. No adjustment was made.

## Two names at the theatre corner

The 1912 Hyde title and p3 index support p112 for 845 and 870–872. With leaf n145 turned 90° counterclockwise, the hotel in block 870 faces the savings bank in 871 across East 15th. Hotel America appears to the east of the Union Square Hotel. Farther east the corner theatre fronts Irving Place. The 36.7 figure is across Irving by Consolidated Gas. The [Bromley comparison](R1AO_MANHATTAN.md) shows 41.2 at the hotel and bank crossing and 38.8 at Irving. The earlier label reads Amberg Theatre. Hyde reads Irving Place Theatre. A similar corner and different name do not establish replacement, continuity or a measured level change. I verified the earlier printed plate against SHA-256 `d127f29a31d9bd96881603f99b5a44f04b08fe122455b39d5b97f4f6a781ce42`.

The 48-pixel short leg at the hotel and diagonal of about 394 pixels in the supplied Hyde picks give 10.85%. I also checked the diagonal at high magnification along the line from (1019,1150) to (1248,1471), reading the interior divisions from the turn toward 14th. The band between two dividers roughly 260 and 306 pixels from the turn has a midpoint near (1183,1380). Its station is about 75% of the entire broken frontage including the short leg. This is near the earlier 73–74% comparison at number 6, but the small street numerals and bands do not yield a secure door identity. This is a post hoc check only. Do not register the maps on it.

## Independent bank edge challenge

I examined all five restored Union Square captures. The matched 1924 view has a white gap at the upper edge. With later records enabled there are more perimeter lines, including the bank edge on the east. The road in 1951 is very dark. The 1996 bank roof is bright, while deep shade and bluish surfaces occur in 2024. Washington stays withheld in all five. No image proves survival of the 1912 frontage.

I replayed the published vertical search, then changed the sampling direction to the unit normal (−64,121.4) divided by its length. Use 19 evenly spaced interior points from (741.3,463.0) to (862.7,527.0). At each, sample integer pixel indices by truncating the coordinates for offsets −2 through +2 along the normal. A hit has the lesser of green and blue above red by at least the threshold. Repeat 15 pixels to either side along that normal. Counts below give center, minus 15, plus 15.

| Image and records | 18 levels | 24 levels | 30 levels |
|---|---:|---:|---:|
| 1924 and 1924 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 1924 and 2026 | 19 / 0 / 0 | 19 / 0 / 0 | 19 / 0 / 0 |
| 1951 and 2026 | 19 / 0 / 0 | 19 / 0 / 0 | 19 / 0 / 0 |
| 1996 and 2026 | 4 / 0 / 0 | 3 / 0 / 0 | 0 / 0 / 0 |
| 2024 and 2026 | 19 / 14 / 17 | 19 / 7 / 4 | 18 / 0 / 0 |

The 2024 positive-side count at threshold 24 shifts from five vertically to four normally. A looser threshold yields 17 false matches out of 19 on that side. Tightening it erases the 1996 response. This diagnoses the color test’s limits. A renderer mask could test the outline directly, still without validating the historical geometry.

## Custody

The [Manhattan replay](../../research/r1/fortysecond/manhattan/replay.py) verified 1,860,104 JPEG bytes and the R1AO controls under area index `9c96f50f77bededc79d96d0d5605cfaaf98aa5121d82dbd40a8e4bbbc70493e9`. I found **no display warning hashes among the nine retained leaves**. The off-topic Stokes p81 mentioned in the original report is outside the retained set. Keep it excluded. This was a read-only check of private material, with no new rights clearance, registration or state change.
