# R1K · Reading street crossings in Union Square and Astoria

**Private development check. Ground registration remains open in both scenes.** Of 84 historical crossings considered, 59 were interpretable, 25 were withheld. All 28 corresponding 2024 crossings were marked. These are fresh AI-assisted visual readings of existing NYC aerial mosaics. They share sources, street corridors and observer context across years. No new survey, human approval, historical acceptance, fit, displacement correction or release.

The clearest warning is on 31 Avenue in Queens. At 36 Street the apparent 1924 crossing is about **15.2 m east and 5.3 m south** of the 2024 reading. At 34 Street it is 10.1 m east and 0.5 m north. At 29 Street the east component is only 1.8 m. A single offset inferred at 36 Street would risk a large error farther west. In 1951 all nine readable Queens crossings lie north of their modern readings, by 1.8 to 7.3 m. Several share the same street. The apparent pattern could involve mosaic geometry, real changes in pavement, differing illumination or interpretation. There is no basis for transferring a measured shift to a particular building, doorway, track or parcel at 33 Street.

## Results in grid metres

Observed year minus 2024. Positive east and north. Each quadrant uses the **2024** point relative to the center of the full scene. The median and p95 refer to the radial distance. For these small counts the nearest-rank p95 equals the maximum.

| Scene | Year | Read / attempted | NW, NE, SW, SE visible | Mean east | Mean north | RMSE | Median | p95 and max |
|---|---|---:|---|---:|---:|---:|---:|---:|
| Union Square | 1924 | 11 / 18 | 0, 5, 3, 3 | +2.67 | −2.97 | 4.94 | 3.83 | 8.54 |
| Union Square | 1951 | 5 / 18 | 1, 1, 2, 1 | +2.55 | −0.78 | 3.94 | 4.04 | 5.63 |
| Union Square | 1996 | 18 / 18 | 4, 5, 5, 4 | +0.44 | −0.38 | 2.46 | 1.92 | 4.76 |
| Astoria | 1924 | 6 / 10 | 2, 1, 1, 2 | +6.82 | −3.54 | 9.14 | 6.88 | 16.09 |
| Astoria | 1951 | 9 / 10 | 4, 1, 1, 3 | −0.52 | +5.53 | 5.90 | 6.23 | 7.58 |
| Astoria | 1996 | 10 / 10 | 4, 2, 1, 3 | −0.07 | −1.71 | 2.20 | 1.85 | 3.42 |

The Manhattan 1924 and both early Queens diagnostics exceed the 4 m / 7 m context limits. Manhattan 1951 has just five observations. Its low RMSE depends in part on MN04, a wide, unevenly lit intersection with an apparent difference of only 0.72 m but a 7 m reading radius. The 1996 comparisons are useful negative checks for a gross error. None meets the 1 m / 2 m parcel limits. No area-year supplies 12 stable fit points and an additional eight independent blind checks spanning center, edges, quadrants and disjoint faces, as required by [G](VISUAL_REVIEW.md). No inferred block-face grouping, leave-one-out fit statistic or accuracy pass is warranted.

## What was read

[Design](../../research/r1/eleventh/atlas/design.json) fixed the search windows, visual rule, exclusions and diagnostic role before fine readings. The opening check failed with the points file absent. I located candidates using the existing [Manhattan](../../research/expansion/union_square.json) and [Queens](../../research/expansion/astoria_33_31.json) street intersections and 2024 overview. I took the midpoint of paired modern search locations for divided approaches. MN18 was added from the overview near the southeast edge. Modern names are locators only. I excluded the eight previous [curb check junctions](../../research/r1/aerial/curb_split.json) and used no R1B building edge, R1F midblock section or statue as a crossing. Earlier imagery and ground evidence have been seen. All records are development observations.

For each design seed I inspected a 140 × 140 **native** pixel window in the full R1J review WebP for each year at 2× nearest-neighbor scale. Outside the frame was blank. I used local grayscale contrast stretch, grid ticks every ten native pixels and lifted shadows for ambiguity checks. I read the intersection of the apparent pavement axes through the opposing approaches separately in each date, allowing judgment about corner setbacks, dividers and illumination. A junction axis is an inferred location. Pavement widths, channelization, street use and pedestrian areas may all change. A 2024 mark is a comparator with uncertainty. Painted boxes and zebra bars can help locate an approach but are not persistent landmarks.

I revisited all 112 panels with the original colors, crosshairs on retained positions, and unmarked views of the 2024 location for exclusions. MN18 in 1951 initially read (1304.5, 1403). The dark longitudinal band could still be an elevated structure as in 1924, so I withdrew it before scoring. No coordinate was optimized against the observed differences. The [ledger](../../research/r1/eleventh/atlas/points.json) records every candidate, explicit missing years and a single conservative visual reading radius for its least legible retained year. These subjective radii of 5 to 7.5 m do not bound registration error or define a confidence distribution. The half-pixel recording increment describes pointer placement only.

## Decisions and tests to run next

| ID | Target | Failure | Control | Decision | Unresolved | Next evidence | Status |
|---|---|---|---|---|---|---|---|
| K-A1 | MN01–04 Fifth Ave | West side hidden | 1924 seam at MN02 and deep shade elsewhere | No 1924 NW sample | West edge bias | Alternate exposure with lit corners | Held |
| K-A2 | MN06 Broadway at E 18 | Largest Manhattan difference | 1924 +4.03 E, −7.53 N, modern narrower pavement | Keep diagnostic only | Width change vs misregistration | Dated paving sections and stable baselines | Open |
| K-A3 | MN09 / MN12 park corners | Plaza merged with road | Early northeast and southwest park corners differ | Withhold MN12 in 1924 and both in 1951 | Park edge geometry | Dated pre-renovation survey | Held |
| K-A4 | MN18 Third Ave | Elevated corridor mistaken for street | Dark band through both early crossings | Withhold early pair | Ground beneath | Unobstructed survey | Held |
| K-A5 | QN01 / QN02 north | Incomplete approaches | Possible T in 1924 and short north edge | Preserve nulls | Opening history | Wider neighboring sheets | Held |
| K-A6 | QN07 / QN08 eastern 31 Ave | Local displacement transferred to 33 St | QN04 and QN05 west comparisons | No global or local correction | Systematic distortion vs pavement change | Independent dated monuments east and west | Open |
| K-A7 | QN06 / QN09 | Dark area or clipped approach | 1924 windows | No 1924 estimate | Central block control gap | Additional uncropped exposure | Held |
| K-A8 | Queens 1951 | Consistent northward differences treated as calibration | Nine readings, six along 31 Ave | Preserve raw evidence | Shared corridor and observer bias | Independent checker on disjoint surveyed faces | Open |

## Replay

Use the original private R1J pack, Python with Pillow and Shapely and a separate writable scratch folder outside the repository. From the checkout root run the following with assertions enabled. Omitting the final directory skips the optional private diagnostic sheets.

```sh
d=research/r1/eleventh/atlas
python -B "$d/audit.py" "$PACK/review" "$PRIVATE_SCRATCH" > "$PRIVATE_SCRATCH/metrics.json"
cmp "$PRIVATE_SCRATCH/metrics.json" "$d/metrics.json"
```

[Audit](../../research/r1/eleventh/atlas/audit.py) checks the original scene source receipt, image file and decoded RGB hashes, bounds, layer years, masks and row identities. All eight WebPs matched. Each Union Square layer uses 42 tiles and each Astoria layer uses 36. The [source receipts](../../research/r1/second/tiles/receipts.json) attribute NYC Office of Technology and Innovation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are reprojected mosaics with layer labels. Exposure times are unresolved. The private inspection adds crops, contrast and markers, with no edits to the mosaics.

Coordinates are continuous from the upper-left **outer edge**. For scene bounds (left, bottom, right, top) and dimensions (w,h), use x = left + col × (right − left) / w, y = top − row × (top − bottom) / h. Both grids are local horizontal EPSG:32618 offsets. Native spacing east and down in metres is 0.447695 and 0.456336 for 1460 × 1520 Manhattan, 0.447209 and 0.456514 for 1323 × 1331 Queens. No extra half-pixel shift. Scene-mask distances exceed the reading radius for every retained historical point. Absence of a mask does not establish absence of damage.

[Metrics](../../research/r1/eleventh/atlas/metrics.json) retains source identities, individual east, north and radial distances, and all quadrant denominators. An independent comparison against the initial `scripts/r1k_ground.py` analysis agreed on all 84 presence states and signed offsets where present, and all 30 overall or quadrant summaries within output rounding. This checks computation only. All public and community gates remain held.

## Independent inspection of the assembled app

Reviewed the compact private **e** build. Both the local `pack/index.html` and the completed `frames/audit.json` identify SHA-256 `aecdd0cde8304b0be65d9881eb5294efc28f3a600db7fa73dd58758dbc2799fc`. The interrupted **d** run is excluded. I verified the area file digests, reviewed all 54 Manhattan and 30 Queens desktop comparison screenshots on contact sheets grouped by crossing and year, and reopened MN02/1924, MN06/1924, MN18/1951, QN02/1951 and QN08/1924 at the full 1360 × 850 capture size. I also examined both sets of zoom, hidden, 3D jump and linked-pair screenshots. This is an AI review of the captured app. It covers neither the physical device nor human visual approval.

- MN02 has a near-horizontal white line across the crossing. No amber point is shown. At MN06 the 1924 line runs well above the marked crossing. The orange ring appears below and to the right of the mint reference, consistent with +4.0 east and −7.5 north. The 1951 break remains visible with the reading withheld. MN18/1951 retains the broad corridor and no numeric match. The later 1996 case shows the open box.
- At QN08/1924 the orange center sits at the pavement intersection while the mint center falls back along the diagonal roadway. The 16.1 m displacement is apparent in the full view. The enlarged overview vector extends into the margin because of its 8× display factor. QN07 also shifts eastward. All nine readable 1951 Queens pairs show an upward component. These comparisons remain too uncertain to position specific entrances.
- Dark margins at MN04 and QN02, QN04 and QN09 are consistent across panes with the edges of the source windows. At QN02 the upper margin covers about a quarter of both panes. The early cases show a withheld reading. An explicit source-boundary label would make the margins easier to interpret.
- The 56 m zoom and hidden frames at MN18 and QN10 retain the same crossing. Hiding markers clears both large panels, including the scale bars. The width remains visible and the mint key still appears below. The 3D jump shows the corresponding 1996 aerial under the separate 2026 records filter. Opening the linked comparison returns to the 2024 Washington plinth or southeast corner study. These are separate scene selections.

I compared all 84 logged labels and displayed offsets or withheld statements to the point ledger and independent metrics. Numeric differences fit one-decimal display rounding. I checked for mint and amber pixels near the expected projected centers in the screenshots and saw no missing expected markers or stale historical overlays in the withheld views.

For a separate image check, use the **unmarked** 640 × 400 canvas PNGs captured by [the QA runner](../../scripts/qa_r1k_ground.py). Take output columns and rows starting at 1 with stride 3. For each mark, sample the original R1J WebP using bilinear RGB interpolation at zero-based source center indices `ref_col + (col + 0.5 − 320) × 0.15 / sx − 0.5` and `ref_row + (row + 0.5 − 200) × 0.15 / sy − 0.5`. Here sx and sy are the per-axis metre spacings in the metrics file. Use the 2024 reference as the crop center in every year. Keep only indices ≥1 and strictly below the corresponding dimension minus 2. Across 112 PNGs, including one shared 2024 reference per crossing, this samples 3,073,548 RGB pixels. The largest per-crop mean absolute channel error was 1.0184 levels out of 255 at MN10/1996, rounded upward. The largest per-crop 99th percentile was 5.652. This supports correct sampling of the supplied mosaics. It cannot verify their historical registration.
