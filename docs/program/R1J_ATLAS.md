# R1J · The equestrian monument and the four corners

**Washington can have a modern, selectable base study. The former island remains unplaced.** An independent flight supports the approximate long axis and height of the pedestal. Two nineteenth-century engravings support an earlier setting outside the park fence. In Queens, I verified a printed 1927 listing for 31-05 33d. It narrows the address history without establishing a 1924 building, a storefront or a door. All coordinates and comparisons below are private review controls. No historical placement or reconstruction round is accepted.

## One identity, separate placements

[NYC Parks](https://data.cityofnewyork.us/d/6rrm-vxj9) record 1676, system M089-MNM-0004, places George Washington at the south end of Union Square, longitude −73.9907027299876 and latitude 40.735369461101264. Its dedication field is July 4, 1856. PDC reference 4211 is shared by several works. [R1B](R1B_MN_QN.md) explains why a name or that reference alone cannot identify an object. The [current local anchor](../../research/r1/tenth/atlas/anchors.json) is (−23.9894, −51.8855) m east, north of the Union Square inventory origin, in UTM 18N.

- **1860.** Winslow Homer, [Scene in Union Square, New York, on a March Day](https://clevelandart.org/art/1942.1233), accession 1942.1233. In the 1149 × 893 wood engraving, x20–226 and y9–257 show a mounted silhouette, a raised foreleg and a long base at upper left. Fence bars lower in the foreground and a lamp are visible. The scene is a caricature. It provides neither a camera calibration nor a surveyed ironwork profile.
- **1863.** Homer, [Great Sumter Meeting in Union Square, New York, April 11, 1863](https://clevelandart.org/art/1942.1471), accession 1942.1471. In the 1263 × 860 engraving the rider at x467–560 and y284–527 stands above a light pedestal with a dark long face, in front of the tree-lined park fence. A streetcar appears lower in the frame. The disposition is consistent with a separate traffic island. The date is part of the printed title. It does not establish the event day or lens position. Both works are from The Cleveland Museum of Art, Purchase from the J. H. Wade Fund. Its two official collection APIs mark the web images CC0. See [image and catalog hashes](../../research/r1/tenth/atlas/receipts.json) CMA1 and CMA2. The Met object 16881 API returned isPublicDomain false, so I excluded the image.
- **1924 to 1936.** [NPS](https://npgallery.nps.gov/GetAsset/302e65da-7340-4c19-afbc-8209c2d12b19) text lines 179–194 place the earlier statue on the island later associated with the war memorial. Lines 287–290 put a memorial dedicated in 1934 at the southeast island. Line 1069 labels the war differently. A dedication is insufficient evidence of a removal date, exact reuse of the foundation or the intervening location. Keep the change within the documented 1931–36 redesign as an unresolved interval. Do not animate a move, duplicate an object or pin the old site to a current monument point.
- **Aerial check.** I inspected four [NYC OTI](R1B_TILES.md) frames in the R1H private review scenes. In Union Square the modern anchor maps near pixel (635.6,901.8), top-left origin, within crop (513,810)–(855,1106). In 1924 it falls on a pale patch, with a separate dark spot southeast beyond the path. In 1951 the candidate falls beside a dark mark on a bright strip with extensive shadow toward the roadway. Neither mark identifies a monument. In 1996 and 2024 a circular enclosure surrounds a compact central feature on that sightline. Surface appearance changes substantially. These are uncorrected image comparisons. Reserve exact selectable geometry for the modern study.

## Check of the proposed boxes

The Parks dimensions convert to a plinth 2.9718 × 5.1816 × 0.254 m and pedestal 2.3622 × 4.572 × 3.7084 m. Together their top is 3.9624 m. The stated 4.1148 m figure would yield 8.0772 m overall, 0.0508 m higher than the separate 8.0264 m overall field. Retain the conflict. No geometry of the rider, horse, facing or molding is implied.

[Design](../../research/r1/tenth/atlas/design.json) preceded point inspection. I chose 28° clockwise from grid north, modulo 180°, using principal axes of the 2017 middle and upper bands. I [froze](../../research/r1/tenth/atlas/freeze.json) the center, bands and angle before retrieving new 4920 packets, then [registered the proposed boxes and rejection thresholds](../../research/r1/tenth/atlas/box.json) after transport and before reading any of the earlier site returns. Data are from NOAA Office for Coastal Management, [NYC Topobathy](https://www.fisheries.noaa.gov/inport/item/64728) and [USGS Post Sandy](https://www.fisheries.noaa.gov/inport/item/49891). The 28 Entwine point packets include 19 reused from R1H and nine new packets. No flight day is inferred. Compare [R1H](R1H_ATLAS.md) for survey provenance.

| Survey | Class 2 ground n / median m NAVD88 | 3.2–4.3 m band n / axis | Hits in upper / lower rectangle | Median height / median absolute top error m | Above 5 m n / axis / peak m |
|---|---|---|---|---|---|
| 2017 training | 2,001 / 14.53 | 58 / 29.79° | 49 / 58 | 3.700 / 0.2624 | 82 / 26.88° / 7.86 |
| 2013–14 held out | 249 / 14.48 | 6 / 32.43° | 6 / 6 | 3.705 / 0.2574 | 4 / 29.83° / 7.30 |

The local origin passes through WGS84 to EPSG 6347. The near-site frame assumes the same projected offset for Parks and LiDAR. Each survey uses a separate class 2 median in the 4–10 m annulus. Heights use non-withheld class 1 first returns in a 4 m disk. Nine training points overrun the upper box by up to 0.201 m. The six earlier pedestal returns span just 0.58 m across and 3.62 m along the box. They cannot verify its full width. The median overrun of zero and 0.2574 m median vertical error avoid the predeclared 0.5 m rejection limits. This is a weak check of a diagrammatic envelope. The lower ledge, absolute grade and vertical walls remain unresolved.

The 2017 peak in the 6 m east control is 12.32 m and to the west 8.60 m. The earlier peaks are 9.93 and 6.77 m. Those disks partly overlap the target disk. High returns alone can select adjacent vegetation or equipment. Do not recenter on the tallest return or assign a facing from an unsigned axis.

## Astoria address chronology

The [four corner controls and the fifth same-lot building](../../research/r1/tenth/atlas/anchors.json) use the current polygons. Each centroid falls inside its own footprint. Coordinates are local UTM metres relative to the Astoria origin. See [R1C Queens](R1C_QN.md) for address point IDs.

| Side | BIN and BBL | Center east, north | Present control | Historical limitation |
|---|---|---|---|---|
| SE | 4008898 · 4006230038 | −1.2692, −28.9135 | HPD 417204, 33-02 31 Avenue, 3 legal stories | 1924 lot field. Hold through 1924. Address leads 31-05 and 31-07 33 Street do not locate doors. |
| NE | 4009053 · 4006250108 | 25.5529, 16.0109 | HPD 417203, 33-01 31 Avenue, 2 | Keep 30-95 33 Street on this side. |
| SW | 4008438 · 4006140046 | −25.5350, −14.0654 | HPD 420566, 31-04 33 Street, 3 | Earlier number and 1928 lot field conflict. Hold through 1928. |
| NW | 4430932 · 4006160072 | −1.8262, 24.7255 | Address points 32-17 31 Avenue and 30-98 33 Street | No matching HPD row in the query. Never import the lot address as a door. |
| North of NW | 4430931 · 4006160072 | 7.4514, 40.2944 | HPD 420565, 30-94 33 Street, 3 | Separate footprint and BIN on the same lot. |

### Primary printed witnesses

I searched the public New York Telephone Company *Brooklyn, Queens, Staten Island* directory OCR. The positive page searches use exact numeral groups, a hyphen or space, and “33d”. I verified text offsets against page indices, then used targeted hOCR ranges and inspected only address fields in the scans. Image coordinates below start at upper left. The [receipts](../../research/r1/tenth/atlas/receipts.json) include hashes of the full source pages. No subscriber identity, phone number or page image is included.

| Edition and scan | Address pixels, left top right bottom | Reading | Constraint |
|---|---|---|---|
| [Summer 1927, n187](https://archive.org/details/brooklynqueensst1927newy/page/n187) | 3293 1888 3479 1913 | 31-05 33d, RAV prefix | The exchange text is consistent with Ravenswood. This is a strong candidate for the street address by this edition. |
| [Winter 1927, n278](https://archive.org/details/brooklynqueenss1927newy_0/page/n278) | 4061 319 4174 340 | Probable 31-04 33d | The last digit is soft. The OCR confidence for the street token is just 17. |
| [Summer 1928, n297](https://archive.org/details/brooklynqueensst1928newy/page/n297) | 1238 2145 1385 2168 | Probable 31-04 33d | Another impression, same publisher. Weak independent confirmation. |

A 1927 address can precede the present southwest structure, reflect a lot-year error or refer to another place. The two southwest entries do not contain a positive geospatial tie within the checked fields. Keep the year hold. I found no exact south corner numeral match in the 1924 and 1926 OCR pass. Negative text search cannot establish vacancy. These directories are public-domain publications with CC BY 4.0 Archive.org metadata. For reinspection, use the listed editions, not interpolated house numbers.

### Modern address witnesses and traps

[DCWP archived inspections](https://data.cityofnewyork.us/d/kwss-yksz) yielded 62 rows for the five requested BINs. For 4008898 there are 49 rows with literal 3302 31ST AVE, earliest 00759323-1-ENFO on 1999-04-27, and three with 3105 33RD ST, earliest 9802-2018-CMPL on 2018-07-13. For 4009053 there are nine with 3095 33RD ST and one with 3301 31ST AVE. These are source associations. A current BIN can be attached retrospectively. No event outcome, business identity or uninterrupted occupancy is inferred.

[Fire Prevention historical inspections](https://data.cityofnewyork.us/d/ssq6-fkht) distinguish 443880 at 31-05 33 ST, 4008898, 2017-03-06, from 444008 at 30-95 33 ST, 4009053, 2015-03-02. [HPD buildings](https://data.cityofnewyork.us/d/kj4p-ruqc) distinguish four of the five candidates. Counted legal stories do not assign exterior courses or window rows.

- [State premises records](https://data.ny.gov/d/9s3h-dpkz) 0340-22-106640 explicitly pair 33-01 and 30-95. The row lacks a BIN. Treat it as an address cross-check.
- [DOF storefront records](https://data.cityofnewyork.us/d/92iy-9c3n) link 4009053 to a compound 2019 and 2020 field containing “41ST A VE” while the structured field reads 31 AVENUE. Six entries for 4008898 truncate the number to 33. The BBL and BIN queries return identical results. Reject street substitution and do not double count them.
- Historic land-use metadata limits that sample to selected 2009 manufacturing lots. Its zero result does not support a historical inference. No Sanborn imagery was used.
- In the OTI crop (517,525)–(808,788), the modern southeast center falls near (659.4,730.7) in a shifted street-like band in 1924. The dark open wedge with a pale path lies to its east. The 1951 view shows repeated forms to the southeast but cannot isolate a threshold. Both 1996 and 2024 show a narrower street-front return and a row of roof divisions. None verifies numbering or a surviving door.

## Built comparison

I inspected private candidate `456a563522a3477eeef140c01f61d912663000d2603bbe152f26c67fcda59201`. I checked the hashes for 32 JPGs per area and 26 Manhattan and 24 Queens map PNGs, reviewed all JPGs on contact sheets, reopened selected full shots and inspected both five-row transfer sheets. The prior and recovered views match visually. The transfer checks peak at zero shift in each of the ten source comparisons. This tests browser reproduction only.

[Independent screen check](../../research/r1/tenth/atlas/screen.py) uses the exact RGB 255,173,96 outline color on the 720 × 480 plan and the recorded window, without reading the drawing code. Across 1924, 1947, 1951, 1996 and 2024 the modern selection stroke is pixel-identical within each site. The 1,134 Manhattan pixels center within 0.001 m of the intended anchor and yield a long axis of 27.85°. The 1,602 Queens pixels center 0.031 m from the current polygon centroid. These are internal rendering residuals. Evidence registration remains open.

- **Manhattan.** The modern record over 1924 in 002 can be mistaken for a period reconstruction if the record date is missed. Frames 012–025 show the box only on the December 26, 2026 inventory in either time direction. The 1951 dark mark is visibly offset. The wide gold disk to the southwest coincides with plaque point 2070. Its apparent size cannot identify a second statue. Frames 026 and 027 show complete engravings, distinct marks and the relevant rights lines. In 028 and 031 the plinth remains visible at phone widths, while the evidence detail needs scrolling.
- **Queens.** Frames 001–005 preserve the corner order, split the two buildings sharing lot 72 and apply the correct address labels. Selecting one replaces the previous highlight. The 1947 sheet in 008 carries a large printed symbol across the study area, unsuitable for reading a parcel. Frames 016–027 show the southeast candidate withheld at July 1924 in both directions, then available from the 1925 test. The photograph stays fixed. The software threshold is not a completion date. No view resolves a historic house entrance.

### Revised phone layout and private build

I compared [first](../../research/r1/tenth/atlas/first.json) and [final](../../research/r1/tenth/atlas/final.json) receipts. The final hash is `bab725ae04faefe2559dcda3690e0c963091e64a21ecf68964d149c7b28cf803`. I inspected all 62 changed JPGs in contact sheets and the 320, 390, 844 and touch cases at capture size. All 50 map PNGs and both transfer sheets match the prior build byte for byte. The plinth remains a two-tier box with a separate plaque marker. Revised wording identifies the plaque and explains the uncertain 1927 link. The phone toolbar sits below the scene in portrait, keeping the selected geometry visible. In landscape at 844 px the gold disk meets the edge of the toolbar, but the plinth remains clear. The narrow views require scrolling to reach all source notes. On the 390 px touch captures, the plinth disappears in both views at January 1, 2026. Queens retains the selected candidate at July 1951 while showing a separately labeled 2024 aerial. No new date or ID mismatch surfaced. The review used browser captures. Physical phones remain untested.

## Decision register

| ID | Target | Failure | Control | Decision | Unresolved | Next evidence | Status |
|---|---|---|---|---|---|---|---|
| J-A1 | Former island | Moving modern symbol backward | CMA and NPS | No historic point | Move day | Works log, surveyed plan | Held |
| J-A2 | Plinth | False orientation precision | Six held pedestal returns | Modern boxes only | Edges and grade | Ground survey | Study |
| J-A3 | Equestrian | Peak used as identity | Two taller adjacent peaks | No rider or facing | Silhouette | Licensed dimensional photographs | Held |
| J-A4 | SE | Lot year read as opening | 1927 print and DCWP | Keep 1924 exclusion | First numbering | Borough certificate | Held |
| J-A5 | SW | 1927 listing predates field | Two scans | Preserve conflict | Predecessor | Deeds and permit history | Held |
| J-A6 | NW | Lot conflates buildings | HPD 420565 | Split identities | Corner entrances | Surveyed frontage | Open |
| J-A7 | NE | Wrong street | Conflicting storefront field | Exclude alias | Source correction | Dated address record | Held |
| J-A8 | Viewer | Accurate pixels imply history | Ten transfer checks | No registration claim | Early offsets | Independent controls | Open |

## Reproduction

Run from [research/r1/tenth/atlas](../../research/r1/tenth/atlas/). The first check failed before anchor data existed. The replay uses Python 3.12 with NumPy, pyproj, Shapely, laspy and lazrs. It verifies private source digests except for the three scans inspected in memory. The hOCR snippets remain verifiable without copying subscriber lists. CACHE is the private r1j-atlas directory alongside the prior caches named in the receipts. SCREEN and TRANSFER name the private capture and transfer folders. Pillow is required for the final command.

```sh
python -B check.py
python -B replay.py "$CACHE" | cmp - anchors.json
python -B screen.py "$SCREEN" "$TRANSFER" | cmp - final.json
```

The signed-off counts remain zero. NYC OTI imagery is used under CC BY 4.0 for private comparison. NOAA and NYC and New York State agency data are used for factual checks only. Denied catalog requests are recorded as failures. Raw images, address listings and points remain outside the checkout.
