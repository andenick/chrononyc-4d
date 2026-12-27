# R1D · Union Square and Astoria map controls

**Keep the 1947 map at neighborhood scale.** A reader using the printed intersection to position the 33rd Street corner would land about 28 m from the corresponding city map centerline crossing. At Irving Place and East 16th Street the separation is about 30 m. Both measure map disagreement, not physical displacement of streets. The comparison supplies no correction to an aerial photograph, ground mesh or building.

## Test and decision

I read the two original 1:24,000 USGS scans independently of the DCP intersection calculations. I froze [38 symbol readings](../../research/r1/fourth/mn_qn/reads.csv) before computing positions. All are diagnostic checks. None trained a transformation. These are two cartographic families, federal historical symbols and NYC's digitized mapped street lines. They are not certified independent surveys. Some locations overlap prior OTI checks, and the older work informed recognition of the grid. Do not reuse any of these 38 as blind acceptance points.

[Brooklyn 123124](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/NY_Brooklyn_123124_1947_24000_geo.tif) covers Manhattan with 1940 photography and 1942 roads. [Central Park 122894](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/NY_Central%20Park_122894_1947_24000_geo.tif) covers Queens with 1941 photography and 1943 roads. Both are 1947 editions. The [DCP centerline layer](https://data.cityofnewyork.us/d/g6zj-tzgn) is a reference for mapped streets. Its catalog warns that updates are paused. Mapped lines can differ from street use, built curbs and historical alignments.

| Sample by DCP crossing | n | Default mean east, north (m) | Default RMSE / p95 (m) | NOAA grids RMSE / p95 (m) | Decision |
|---|---:|---:|---:|---:|---|
| Union Square window | 11 | +6.88, −23.41 | 25.24 / 30.27 | 14.83 / 19.06 | Hold |
| Union Square with collar | 16 | +7.87, −21.37 | 23.93 / 30.27 | 14.09 / 19.06 | Hold |
| Astoria window | 14 | +8.27, −18.76 | 21.97 / 27.63 | 12.87 / 17.62 | Hold |
| Astoria with collar | 22 | +7.94, −17.43 | 21.09 / 27.27 | 12.59 / 16.56 | Hold |

Window membership uses the city crossing inside the expanded R1C map extent. Totals include that sample and nearby context, without duplicating a crossing. p95 is the nearest rank of radial distance. [Residuals](../../research/r1/fourth/mn_qn/residuals.csv) give every measured coordinate in east/north metres, including an intentionally incorrect 20 m east shift. That negative control worsens total RMSE to 35.88 m and 34.09 m respectively. [Group statistics](../../research/r1/fourth/mn_qn/groups.csv) include median, maximum, four quadrants and sampled corridors. Adjacent symbols share linework and errors. No confidence interval assumes independent junctions.

![Diagnostic vectors from the city map crossings, numbered by sample. Displacements doubled for readability.](../../research/r1/fourth/mn_qn/arrows.svg)

### What was measured

- For each sheet inspect a 500 × 500 native pixel crop at twice size. Upper-left source offsets are (850,850) for Brooklyn and (3650,6200) for Central Park. Trace the apparent center of each crossing using both continuations of the street. The O-shaped print over Queens, dark hachures on 31 Street, wide white paths and the Union Square type obscure individual edges. These are approximate symbol readings. Keep the ambiguous readings in the test to expose the risk.
- Add half the enlarged image coordinates to those offsets, in continuous pixel-edge coordinates from upper left. Transform the embedded 2.032 m raster grid using its own NAD27 transverse Mercator definition. Intersect mapped street polylines by name and type in EPSG:32618. Subtract each city crossing from the corresponding transformed symbol. The stored decimals preserve calculation repeatability. They do not imply survey precision.
- The R1C GDAL default reproduces NAD27 to WGS 84 (4). All 38 direct GDAL checks agree with the stored operation to under 0.001 m. The two regenerated 768 × 768 PNGs matched the built bytes exactly. The initial replay with the earlier 1924 window failed to match. The correct comparison uses each scene's expanded 1947 extent. [Replay receipts](../../research/r1/fourth/mn_qn/replay.json) retain those extents and digests.
- The second run uses the official [CONUS](https://cdn.proj.org/us_noaa_conus.tif) and [New York](https://cdn.proj.org/us_noaa_nyhpgn.tif) grids, explicitly NAD27 to NAD83 (1) and NAD83 to WGS 84 (31). PROJ warns that a different Canadian grid is absent. Neither tested pipeline depends on it. The two tested operations move the same marks by up to 11.34 m in Manhattan and 11.35 m in Queens. Those shifts isolate datum sensitivity. They cannot remove map generalization, prior georeferencing error, changing alignments or reading error.
- Even granting a hypothetical 9 m improvement in every reading, the better total p95 would remain at least 10.06 m and 7.56 m. This stress test spans about three native pixels per axis and does not establish an error bound. No fitted points, leave-one-out fit or orthophoto transfer exist. The comparison falls short of the [ground protocol](VISUAL_REVIEW.md) even as a context test.

## Two city plans and four spacing checks

**Queens.** [CP417](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp417.pdf), upper band at 31 Avenue, shows red 39.7 at 33 Street and 41.7 at 34 Street. At the first junction follow the line marked 70 through to 33 Street and the 80-wide avenue. Reference numbers 14795, 14782 and 14775 surround the first crossing. The lower legend assigns grades to centerline intersections unless otherwise indicated and places the datum 2.725 above the US Coast & Geodetic Survey datum. The lower-right certification states adoption on 1943-05-06 and is dated 1947-09-05. The [DCP alteration index](https://data.cityofnewyork.us/d/anjb-e5db) lists 1947-09-06 as the effective date. Red superseding plan figures do not supply an as-built elevation. Preserve the original notation. No NAVD88, ellipsoid or mesh height follows.

**Manhattan.** [CP22301](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp22301.pdf) eliminates the lines of an Irving Place extension south of East 14th to Fourth Avenue. The dashed lines mark elimination. They cannot establish a previously open road or a physical demolition. The drawing is dated 1973-02-26, with DCP effective date 1985-03-26. At the Third Avenue side the new 206.50 feet replaces struck 206.57 feet on each of the two blocks. This cross-check lies on the eastern approach and does not certify the park interior. CP5178 and CP13967 depict Washington Square and are excluded.

| Axis interval | Plan spacing (ft) | Plan (m) | DCP geodesic (m) | DCP minus plan (m) |
|---|---:|---:|---:|---:|
| Third Avenue, East 12th to 13th | 266.50 | 81.229 | 81.258 | +0.029 |
| Third Avenue, East 13th to 14th | 286.50 | 87.325 | 87.453 | +0.127 |
| 31 Avenue, 32nd to 33rd | 260.24 | 79.321 | 79.157 | −0.165 |
| 31 Avenue, 33rd to 34th | 260.24 | 79.321 | 79.318 | −0.004 |

[Interval calculations](../../research/r1/fourth/mn_qn/intervals.json) use frontage plus half of each crossing width. Third Avenue uses 60/60/100 feet. In Queens use north-side 195.24 feet and 60/70/60 widths. The southeast block shows 194.66 feet on the other side, a 0.58 ft difference that precludes treating the block as an exact rectangle. Use 1200/3937 m per foot and a WGS84 geodesic between DCP intersections. These close dimensions test **internal agreement in the same city map family**. An entire plan could translate without changing any interval. Neither map supplies occupied building corners or a door location.

## Decision register

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
|---|---|---|---|---|---|---|---|
| MN-D1 | Ground | Irving corridor mismatch | Hold map correction | Truth | Ground | R1D | Window p95 30.27 m exceeds 7 m |
| QN-D1 | Ground | Corner uncertainty | No curb or rail placement | Truth | Ground | R1D | Window p95 27.63 m exceeds 7 m |
| D2 | Projection | Grid sensitivity | Pin operation before another run | Evidence | CRS | R1D | 2/2 baseline PNGs identical, 0/2 alternatives meet context limits |
| MN-D3 | Street | Eliminated mapped extension | Keep separate from built history | Truth | Plan | R1D | 2 intervals, 0 construction records |
| QN-D3 | Height | Local legal grade | Obtain datum tie and completion survey | Truth | Datum | R1D | 0 verified vertical ties |
| D4 | Promotion | No blind survey controls | Reserve disjoint faces and untouched points per area | Review | Ground | R1D | Need ≥12 fit + ≥8 blind, context RMSE ≤4 m and p95 ≤7 m, parcel ≤1 m and ≤2 m |

## Replay and custody

The test initially failed on missing residuals. It now passes arithmetic, denominators, negative controls and hold checks. Run from [the diagnostic folder](../../research/r1/fourth/mn_qn/) with Python, NumPy, pyproj, Shapely 2.1+ and GDAL. The first input folder contains [receipt-keyed files](../../research/r1/fourth/mn_qn/receipts.json) other than BROOKLYN and CENTRAL. Put those two in the second folder. Use the R1C review directory for the optional rendered-byte check. These commands regenerate local numeric reports.

```sh
python probe.py "$INPUTS" "$SHEETS"
python compare.py "$SHEETS" "$REVIEW" > local-replay.json && diff replay.json local-replay.json
python groups.py
python verify.py
```

Only numerical observations, diagnostics and source metadata belong here. Source bytes remain outside the repository. No human sign-off, public export, upload or change to the viewer or source transforms.

## Independent display review

I compared all [48 capture records](../../research/r1/fourth/mn_qn/frames.csv) against the packaged source layers. This covers six plan views at 1440 × 900 and 390 × 844 CSS pixels, repeated in four revisions. I visually inspected all 24 distinct screenshots and the corresponding source crops without model lines. Exact duplicates inherit the same visual observations. These are saved Chromium views. They do not exercise touch gestures, 3D viewing or screen readers.

| Target | Source comparison | Disposition |
|---|---|---|
| Union Square 1017788, 1951 → 1996 | The earlier crop has a building and a dark elongated roof feature even though the selected line is absent. In 1996 the bright roof and dark rectangle are clear. The orange L-shaped perimeter returns along the rear, beside another light roof. | Correct to withhold the combined geometry in 1951. The absence of orange cannot mean vacancy. The 1955 date rests on LP-1945. Neither overhead view isolates the historic rear wall or proves its height. |
| Astoria 4008898, 1924 → 1951 | The southeast corner shows uneven dark ground and a pale track-like curve in the first image. The later image has a row of rectangular roof tones. Highlight and neighboring outlines approach those roofs but do not isolate an exact frontage. | Keep the line off for the recorded construction year. The 1951 overlay is a candidate. No completion date, vacant-lot finding, entrance or precise facade follows. |
| Astoria 4009053, 1947 edition → 2024 | The tight initial view placed the narrow outline across a pale USGS symbol. Zoom 1.8 makes the large printed oval, shifted black blocks and west-side hachures visible. The modern source shows the much wider elevated corridor west of the selected corner. | The map placement warning is necessary. QN-11 measures street-symbol mismatch at the junction. It does not measure this building's displacement. The CP417 grade is separate from the USGS layer. The filter uses 1941 records and the map includes 1943 roads. No rail or doorway at 33rd Street is established. |

**Revision review.** The initial close map view risked confusing the selected building with a printed road. The wider paired view, explicit omissions for 1924 and 1951, and map warning address that. The longer warning initially extended under the phone compass. The narrowed caption in the focus revision wraps cleanly on the three affected phone shots. Packaged screenshots match all 12 focus digests. Both study areas' entire review source folders also match between those builds. In some phone captures scrolled to the study buttons the fixed date bar intersects the first visible line of the record panel. Preserve the current map warning and consider keeping the selected address beside the study buttons to avoid scrolling back for identity. CP417 dates appear on desktop. The phone captures end before that note and cannot verify its visibility further down.

**Numerical display check.** [The replay](../../research/r1/fourth/mn_qn/frames.py) uses the private source files, scene box, target bounds and nominal camera settings. There is no search for a better alignment. It samples the middle 28–78% of stage height every third column, retaining any model lines, and compares grayscale values to the independently projected source and a vertically reversed control. Final correlations ranged from 0.954 to 0.996 versus at most 0.260 for the inverted control. Four withheld frames had zero pixels matching the orange selection color. All 3,698 projected perimeter pixels across eight displayed selections had matching orange within three device pixels. These test rendering and source choice only. A visibly misplaced map can be rendered faithfully.

For the optional full replay, run `python frames.py "$R1D"` with OpenCV and NumPy. Keep the local build and capture directories paired as test3/second-views, lean/studies, compact-final/focus and pack/verified-studies. Run `python verify.py` to check the retained numeric records without any private images. The frame checks failed before capture records were generated and now pass. No human or community approval is implied.
