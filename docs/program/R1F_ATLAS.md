# R1F · Ground evidence for Union Square and Astoria

**Keep both years on the original grid.** The independent federal search found one survey target in either image window, a clock-tower lamp above the street. No eligible ground mark survives. The new road tests show why a small apparent discrepancy on one block cannot certify the next block. No image, mesh or acceptance flag has changed.

## Survey screen

[NOAA National Geodetic Survey](https://geodesy.noaa.gov/datasheets/) supplied two bounded position lists and eleven individual station histories. [Private receipts](../../research/r1/sixth/atlas/receipts.json) retain exact URLs, timestamps, byte counts and hashes. Queries ran on December 27 UTC, December 26 EST. The successful bounds requests replace two failed radial-unit trials. The search includes roughly a kilometre around each center. It does not establish an absence of municipal or unpublished survey data. For each returned PID I checked the Coast and Geodetic Survey history against the federal coordinate record. Copies of a station in a list and its individual record count once.

- **Manhattan**. [KU3594](https://geodesy.noaa.gov/cgi-bin/ds_mark.prl?PidBox=KU3594) is the tip of the gold lamp on the Consolidated Gas and Electric clock tower at East 14th Street and Irving Place. CGS first observed it in 1932. Recoveries in 1994 and 2005 report good condition. The other four targets are off-frame. Even KU3585, a triangulation disk, is affixed to a roof. The nominal position of KU3594 falls near pixel (1092,1206) on the assembled R1E image. The 1924 view shows a much lower-looking rectangular mass with no identifiable tip. The 1951 view has strong dark relief and a bright edge, with neither the tip nor a reliably related ground corner discernible. An observation year cannot date the building work.
- **Queens**. KU3920 was first observed in 1932 and describes a stack. Its history gives no additional physical description. All five other records are bench disks monumented in **1952**. Each sheet explicitly gives map-scaled horizontal coordinates with estimated ±6 arcseconds. The corresponding corner of a two-axis error box is about 232.5 m away, a sensitivity calculation with no confidence level. [KU1062](https://geodesy.noaa.gov/cgi-bin/ds_mark.prl?PidBox=KU1062), nominally 439 m outside the image, describes the granite foundation of P.S. 126 near **21st Street and 31st Drive**. The adjusted NAVD88 height of 3.537 m concerns that disk. It cannot establish grade at 33rd Street and 31st Avenue. Even this closest disk remains off-frame in that error-box stress test.

[Station audit](../../research/r1/sixth/atlas/marks.csv). Six adjusted horizontal records use NAD83(1996), five scaled records use NAD83(1986). Reprojecting the published angular values on GRS80 into UTM 18 reproduces the six listed UTM pairs within 0.00063 m. All eleven numerical inverse round trips are below 0.001 m. These test transcription and projection arithmetic. For **screening only**, compare the numeric NAD83 UTM pairs directly to the R1E WGS84 UTM window. This deliberately assumes zero datum difference at a coarse scale. No epoch transformation or vertical conversion is certified. No NAD83 mark becomes a WGS84 control.

## Midblock challenge

The [frozen plan](../../research/r1/sixth/atlas/plan.json) reserved no fit or blind acceptance points. It specified 40 [stations](../../research/r1/sixth/atlas/stations.csv) and 80 development checks using the 1924 and 1951 [NYC OTI mosaics](R1B_TILES.md). Derived images credit NYC OTI under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Digital [DCP mapped streets](https://data.cityofnewyork.us/d/g6zj-tzgn) and [CP417](R1D_MN_QN.md) belong to the same municipal map family. CP417 supports the nominal 70 ft and 80 ft street widths at 33rd and 31st. It took effect in 1947. A 1924 comparison tests whether later geometry can be carried backward. It cannot establish the earlier legal or built width.

At each midblock, sample across the segment perpendicular to the chord between named crossings. Conceal the nominal axis with a deterministic offset and optional reversal. Read local columns at panel row 60 on the 301 × 121 resampling at 5 px/m. Use a longer view along the street where necessary to assess continuity. [Readings and exclusions](../../research/r1/sixth/atlas/reads.csv) were frozen before computing signed distances. The team had already seen imagery and other observations on these streets. This is a partially masked diagnostic, never a fresh blind test. One apparent pavement edge can instead be a shadow, shoulder or unbuilt strip. Keep rough readings separate.

| Area and year | Clearer + rough / attempts | Combined normal RMS, m | Median / p95 absolute, m | Clearer only RMS, m | +20 m error RMS, m |
|---|---:|---:|---:|---:|---:|
| Manhattan 1924 | 0 + 3 / 20 | 1.40 | 1.50 / 1.80 | — | 20.15 |
| Manhattan 1951 | 0 + 3 / 20 | 4.35 | 4.20 / 4.80 | — | 15.67 |
| Queens 1924 | 3 + 6 / 20 | 8.91 | 7.30 / 16.10 | 8.53 | 19.35 |
| Queens 1951 | 6 + 4 / 20 | 6.71 | 6.80 / 8.50 | 6.46 | 26.57 |

![Only the estimated component across each street is drawn.](../../research/r1/sixth/atlas/vectors.svg)

[Distances](../../research/r1/sixth/atlas/distances.csv) use zero-based R1E pixel centers. Positive means left looking from the named start toward the end. East and north fields resolve that single normal component and leave the along-street error unknown. [Groups](../../research/r1/sixth/atlas/groups.csv) retain missing quadrants and nearest-rank p95. The maximum equals p95 here because of small counts. The deliberately wrong 20 m normal offset worsens every combined group, although individual disagreements can cancel. Neighboring observations are correlated.

In 1924, QN11 and QN17 on 33rd Street show apparent pavement midpoints **10.4 and 8.8 m right** of the mapped axis when looking from Broadway toward 30th Avenue. The opposite outer edges overrun a nominal centered 70 ft corridor by 5.33 and 3.53 m. Allowing 2 m favorable error at either edge still leaves 3.33 and 1.53 m. Four Queens 1924 readings breach that conditional test. The one 1951 overrun after the allowance is 0.008 m, below sampling precision. On 31st Avenue in 1951, QN04 and QN05 show midpoints 6.1 and 7.2 m left of the city axis heading east. A common line shift is not established. The 2 m allowance is hypothetical and cannot bound unknown edge identity.

Manhattan had no clearer readings in either year. The apparently low 1924 error excludes 17 of 20 stations, including shaded Fifth Avenue and damaged strips. **All four cases fail [G](VISUAL_REVIEW.md).** Each lacks 12 stable fit and eight independent check points, dated ground identity, full quadrant coverage and certified survey transformations. No fitted model or leave-one-out result exists. Retire these observations as potential acceptance controls. Seek independently archived construction survey ties on disjoint faces before attempting a new solve.

## Native viewer challenge

I ran the packaged `Native.html` (SHA-256 `be3ae8c1e242b23118ff02f3e06dbfbf01618bee60022c6dd8d4d950f1db5cee`) on ephemeral loopback after Chromium blocked direct file navigation. All test imagery remained private. I used 1440 × 990 DPR 1 and 390 × 844 DPR 2 in Chromium with actual pixels enabled. Each 640 × 640 source canvas occupied 640 device pixels per side. This was a desktop browser and an emulated mobile layout. No physical handset or human approvals are implied.

- **Navigation replay.** At both widths, opening the page without a fragment selected Union Square 1924 B3. Changing the fragment in place to `#astoria_33_31/1951/B2` reloaded the requested Astoria window. Both initial raster buffers matched direct cell selection byte for byte. The 42 desktop grayscale canvas exports and both measurement logs matched the prior review exactly.
- **84 windows.** All 42 distinct cells across 1924 and 1951 at both widths had zero grayscale difference on every in-bounds pixel against the original separately decoded [R1B tiles](R1B_TILES.md). I also checked all 42 desktop canvases against the separate capture pass, with identical grayscale output. I inspected the four sets as contact sheets, then enlarged key cells. No page or console errors or document width overflow. [Measurements](../../research/r1/sixth/atlas/windows.csv) test the raster buffer. They cannot establish color management, historical ground truth or physical tap accuracy.
- **240 pointer events.** I transformed the 40 mapped axes and KU3594 into XYZ18 pixel addresses independently, then dispatched pointer events at pixel centers on every covering cell. The 164 distinct target, date and layout combinations include repeat views at overlaps. [All displayed tile, local pixel and checksum prefixes](../../research/r1/sixth/atlas/pixels.csv) matched. Eight events correctly flagged the two 1924 damaged-band stations MN01 and MN18, each viewed twice per width. The sample card lies below the mobile fold. Scroll for the complete citation.
- **Union Square**. B2 crosses the northern approach and both white 1924 scan defects. Use B3 to compare radial paths and the south end. C3 and C4 overlap at the KU3594 nominal position (1116,1446), tile 77195/98540 local (92,166). The 1951 shadow and brightness transition prevent an unambiguous lamp observation. This XYZ mosaic origin differs from the resampled R1E image origin.
- **Queens**. B2 shows the 1924 open wedge beside the intersection and the contrasting closely spaced 1951 roofs. QN04 and QN05 map to mosaic (625,800) and (773,894). QN11 at (520,1137) appears in A3 and B3. QN17 at (894,531) appears in B1 and B2. The long straight strips are useful for detecting disagreement. They do not resolve individual historic doorways or the cause of displacement.

## Decision register

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
|---|---|---|---|---|---|---|---|
| AF1 | Ground | Elevated or late targets | Exclude all returned marks | Truth | Survey | R1F | 0 of 11 eligible |
| AF2 | Ground | Midblock ambiguity | Separate clearer and rough readings | Truth | G | R1F | 25 of 80 measurable, 0 accepted |
| AF3 | Registration | No blind geometry | Retain native grid | Review | G | R1F | 0 of 4 epoch-area combinations accepted |
| AF4 | Viewer | Native addressing | Verify rasters and overlap | Delivery | Source | R1F | 84 of 84 windows and 240 of 240 pointers |
| AF5 | Review | Device and local workflow | Retest physically under approved access | Access | Human | R1F | 0 physical devices certified |

## Replay

Run in [the atlas directory](../../research/r1/sixth/atlas). The first check needs only Python and the checkout. For a full private replay provide the R1D directory with AXISMN and AXISQN, the R1E review folder, the NGS response packet folder named by receipt keys, the R1B tile cache and the native HTML. Use a private OUT directory outside the checkout. Replaying uses NumPy, OpenCV, pyproj, Shapely, Playwright and Chromium. No internet service is required.

```sh
python -B verify.py
python -B sections.py "$DCP" "$REVIEW" "$OUT"
cmp stations.csv "$OUT/stations.csv"
python -B observations.py "$NGS" "$REVIEW"
python -B vectors.py
python -B native.py "$TILES" "$APP" "$OUT"
cmp windows.csv "$OUT/windows.csv"
cmp pixels.csv "$OUT/pixels.csv"
```

## Independent camera mask challenge across all four areas

[The replay](../../research/r1/sixth/atlas/camera_check.py) decoded the receipt-pinned original OTI tiles directly and reproduced every metric in the [36 camera comparisons](../../research/r1/sixth/native/camera.csv). It shares the declared geodesic projection and initial scoring functions with the camera test. I inspected all 36 reference, app and amplified-difference panels. Fine differences are most visible around high-contrast edges and the Arch shadow. The original app-background filter removed 26,008 sample occurrences, confined to the left edge of the 700 m Eastern Parkway view. The two dates had identical support in every pair.

I tested whether wrapping shifted controls across an edge or using the app's own background color to exclude errors could change the result. The stricter pass takes the strip from 28% to 76% of image height. It intersects the valid source pixels across the original, other year, vertical flip and four 24-pixel displacements. It removes wrapped pixels and the seam neighborhoods at every displacement. The stricter mask uses no observed app color.

[All 36 results](../../research/r1/sixth/atlas/stricter.csv) favored the correct date and pose. Minimum common support was 229,116 pixels and minimum grayscale correlation was 0.997997. The closest competing control was a 24 px upward displacement in the 1951 Eastern Parkway 85 m view at 1440 px. It scored 0.929167 against 0.999727, a margin of 0.070560. The two pipelines show the same source acquisition. This test checks central raster display and navigation to the intended view. It cannot establish historical ground truth or certify the omitted borders.

Run in the atlas directory with the R1B tile cache, the exact private R1F paired capture directory containing `captures.json` and PNGs, and an existing private scratch directory. In addition to the numerical packages above, shared modules import Pillow and requests. No browser, source downloads or image exports are needed.

```sh
OPENBLAS_NUM_THREADS=1 python -B camera_check.py "$TILES" "$PAIRED" "$OUT/stricter.csv"
cmp stricter.csv "$OUT/stricter.csv"
```
