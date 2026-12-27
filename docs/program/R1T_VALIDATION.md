# Independent test of shared terrain

**Use the C geometry with the D rendering guard for private diagnostics.** Every observer now has a fitted surface directly underneath, and the school views use the same absolute elevations where they overlap. The revised grid still leaves the school corner detached from the building. At one newly tested Bronx square the terrain is 45 cm below a withheld ground return. Neither the old nor the new fit establishes walkability, curb or doorway levels, historical grade or public access.

## Design and comparators

The [protocol](../../research/r1/twentieth/verification/design.json) was frozen before viewing R1T meshes. It reuses the [R1S evidence](R1S_VALIDATION.md) and R1R SHA-pinned NOAA OCM 9306 class 2 returns. Preserve absolute NAVD88 metres, original scene axes and nine virtual poses. The test intersects the two triangles analytically at exact sample XY. Hits disagreeing by over 1 mm at shared edges are ambiguous. No gaps are filled. The first three synthetic tests failed to collect before the verifier existed. Seven tests now pass, including negative coordinates, missing predictions, seams and a boundary regression.

* **X** reserves local eastings for which `floor(2*x) mod 5 = 0`. The original test counts 2,353 pose and sample pairs from 2,252 distinct returns, with 101 shared school observations. The original corridors run from the eye to twice the R1R window count in metres, with 3 m each side. Both axes use half-open intervals.
* **Y** reserves local northings for which `floor(2*y) mod 5 = 2`, outside the union of original corridors and excluding all X. This new group was unused for R1S terrain fitting and scoring. Earlier datum work saw the same surveys. Of 5,453 reserved Y returns in the source arrays, 710 lie in the widened 6 m half-width corridors. The widened X comparison counts 3,077 distinct rows. These denominators stay fixed in all trials.
* The [third trial](../../research/r1/twentieth/verification/extension.json) extends the grid 4 m behind the observers and uses the same NOAA packets with a [3 m extraction guard](../../research/r1/twentieth/verification/c_geometry.json). Exact XYZ multisets match for all 20,039 class 2 returns in the overlapping crops. Another 18,299 in the new arrays lie outside the original crop. The guard limits edge clipping. It cannot establish complete survey coverage. Apply X and Y to new observations before fitting and score them separately.

[The verifier](../../research/r1/twentieth/verification/verify_grid.py) independently rebuilds the rectangle union, 4 m line and 7 m target buffers, clipping bounds, class split and half-open training populations. It checks every candidate cell against the active R1S 2024 building index, minimum four training observations and p90 minus p10 at most 30 cm. It also verifies the full exclusion maps of B and C. The building inventory is shared with the app. This tests one grid per area in local scene coordinates.

## Availability and error

| Trial | Fitted cells | Observer XY | X original | X widened | Y widened | Unequal shared edges |
|---|---:|---:|---:|---:|---:|---:|
| [A](../../research/r1/twentieth/verification/a.json) | 564 | 1/9 | 2,152 | 2,664 | 510 | 119/919 |
| [B](../../research/r1/twentieth/verification/b.json) | 378 | 2/9 | 2,000 | 2,108 | 148 | 73/563 |
| [C](../../research/r1/twentieth/verification/c.json) | 674 | 9/9 | 2,244 | 2,812 | 574 | 159/1,113 |

A extends 233.20 m² beyond the R1R crop across 187 incomplete cells. Of those, 49 have less than half their area within source coverage. The worst Bronx square has only 14.26%. [A to B](../../research/r1/twentieth/verification/paired.json) removed those 187 squares and gained one in Manhattan. The bank corner at (24, −62) lies exactly on the starting edge. An acceleration step in Shapely changed a polygon coverage result at a distance of 5.92 × 10⁻¹⁶ m. The square centered at (25, −61) contains 26 training returns. All four corners satisfy the analytic axis bounds. B and C recover it using tolerance only on the widened union. The A receipt records the single exception explicitly.

B loses 362 of the 510 Y predictions including all four A errors over 20 cm. On the remaining 148, neither A nor B exceeded the cutoff. [B to C](../../research/r1/twentieth/verification/bc.json) keeps every B observation, gaining 244 original X, 704 widened X and 426 widened Y. Of the 148 common Y cases none exceed 20 cm. The seven new Y errors all occur in Brooklyn.

| C observer area | Fitted | Widened X | Widened Y | X / Y flags over 20 cm | Largest edge difference |
|---|---:|---:|---:|---:|---:|
| P.S. 61 | 223 | 942/1,008 | 208/254 | 0 / 0 | 31 cm |
| Library | 229 | 718/820 | 160/195 | 11 / 7 | 52 cm |
| Savings Bank | 151 | 912/980 | 168/213 | 0 / 0 | 18 cm |
| Astoria | 71 | 240/269 | 38/48 | 0 / 0 | 16 cm |

**Common support matters.** The R1S comparator resolves 2,304 original X samples. C loses 85 and gains 25. On the 2,219 common positions median absolute error improves from 1.69 to 1.52 cm while p95 rises from 6.59 to 6.79 cm and errors over 20 cm increase from four to seven. The count on all available observations falls from nine to seven because five earlier failures are missing. C still has 109 original X gaps. Within widened X its p95 is 6.88 cm with maximum 33.46 cm. Within widened Y p95 is 6.53 cm with maximum 27.05 cm.

### School check

C fits the three observer positions at 28.879, 26.4885 and 28.545 m NAVD88 for bxFront, bxCorner and bxWalk. Relative to R1S, the front loses one earlier prediction, the corner gains nine and the walk loses six. Of the 101 overlapping rows, both cameras receive the same elevation at 100 and the same void at one. The largest absolute error on those 100 is 13.94 cm. The new shared grid eliminates the earlier 10.16 cm disagreement between local patches at identical XY. It preserves a hole. Seventeen school cells intersect active footprints and one lacks training support.

### Additional reserved returns

Only the additional cloud rows inside the enlarged grid enter this separate diagnostic. X gives 534 predictions from 1,379 candidates and Y gives 422 from 1,082. Each has five errors over 20 cm. The original held scores above cannot reveal these cases.

| Local square center in metres | Signed model minus measured elevation |
|---|---|
| School (13, 103) | −24.6 cm |
| School (1, 101) | −45.1 and −26.1 cm |
| Library (−19, −91) | +49, +46 and +45 cm |
| Library (−15, −93) | −42.7 cm |
| Library (39, −47) | +21.1 cm |
| Bank (37, −63) | −21.1 and −22.1 cm |

These errors identify neighborhoods of uncertain interpolation. A cell's inclusion does not make every training or held sample representative of one horizontal surface. Preserve the original split for comparison and seek separate checks before interpreting streets, grade breaks or entries.

## Independent rendering check

The [screen protocol](../../research/r1/twentieth/verification/screen_design.json) fixes a 20 mm rejection threshold for reconstructed XY outside the encoded square or elevation off its triangle plane. It uses the recorded 720 × 480 terrain ID and forward depth pixels, a 55° horizontal camera, the source eye and aim and each target's R1R reference. The viewer renders the same absolute elevation with a target-specific local origin. A separate SVG test probes expected desktop plan colors at square centers over 2 m from the white sightline or endpoints. It allows one pixel of rounding and three intensity levels per channel. The plan test omits potentially obscured centers. The terrain test examines every visible terrain-coded pixel. Neither proves that unobserved cells are visible or reachable.

| Version | Captures | Terrain pixels | Maximum XY beyond cell | Maximum plane residual | Plan probes matched |
|---|---:|---:|---:|---:|---:|
| [A](../../research/r1/twentieth/verification/screens_a.json) | 18 | 426,065 | 8.65 mm | 2.22 mm | 2,090/2,090 |
| [B](../../research/r1/twentieth/verification/screens_b.json) | 18 | 310,832 | 7.48 mm | 2.32 mm | 2,400/2,400 |
| [C](../../research/r1/twentieth/verification/screens_c.json) | 18 | 472,388 | 638.05 mm | 2.46 mm | 2,706/2,706 |
| [D](../../research/r1/twentieth/verification/screens_d.json) | 18 | 472,376 | 6.66 mm | 2.32 mm | 2,706/2,706 |

Read all 54 color frames on contact sheets, the school plans at native size across revisions and the C school corner mass at 720 × 480. The corner still exposes the underside. B narrows the visible surface in front of the school and Library. C expands the checkerboard and restores the three school observer locations. The corner aim crosses purple excluded building squares. Both Queens sides still show gaps near the wall.

### Six distinct edge failures in C

Both school corner scenes give the same six offending pixel positions at the left screen edge. All other C terrain pixels meet both thresholds. In the five pixels on row 408, the indicated square is (63, 97), ID 10152. The final pixel at (2, 411) reports (57, 99), ID 10090. For each square the nearer projected triangle uses vertices 0, 2 and 3. Its unrounded and 1/256-pixel-snapped areas are respectively 2.635013 and 2.678200 square pixels for the first square and 18.056075 and 18.055588 for the second.

| Pixel (column,row) | Distance to triangle in pixels | Distance after 1/256 snap | Recovered XY overrun | Forward depth |
|---|---:|---:|---:|---:|
| 0,408 | 0.021836 | 0.020954 | 638.05 mm | 49,072 mm |
| 1,408 | 0.009831 | 0.009030 | 488.42 mm | 49,235 mm |
| 2,408 | 0 | 0 | 336.75 mm | 49,400 mm |
| 3,408 | 0 | 0 | 185.33 mm | 49,565 mm |
| 4,408 | 0 | 0 | 31.87 mm | 49,732 mm |
| 2,411 | 0 | 0 | 22.94 mm | 44,408 mm |

An additional numerical test projected unrounded vertices with integer pixel centers. Perspective-correct reciprocal depth at each of these six centers matches the recorded value exactly after rounding the original projected vertices to 1/16 pixel and rounding the interpolated depth to millimetres. Separately, clipping at column −0.5 before the same 1/16 rounding puts all six centers inside the resulting coverage polygons. The first two would be outside even after 1/256 rounding. This reproduces the observations under one rasterization hypothesis. It cannot establish browser or hardware internals. All vertices, areas and comparisons are retained in the C screen receipt.

### D fragment guard

D uses the same C triangles and rejects fragments when the recovered local position differs by over 1.01 m from the grid center along either axis. The [C versus D comparison](../../research/r1/twentieth/verification/edges.json) shows a change at exactly the six failed positions in both school corner views in each of the ID, depth and color passes. All 472,376 visible D terrain pixels meet the frozen 20 mm bounds. The first five rejected fragments expose ID 162 at forward depths of roughly 310 m. The final fragment becomes background. These distant readings reinforce the need for caution at silhouette edges.

Map and trace pixels match throughout. Four of the 18 plan screenshots differ at some pixels. Only three pixels across the set differ by more than eight levels in any channel. All 2,706 unobscured plan-center probes pass. This validation covers recorded desktop renders only, with original holdouts and historical review status unchanged.

## Decision register

| Case | Input | Test | Failure | Mechanism | Decision | Replay evidence | Status |
|---|---|---|---|---|---|---|---|
| School overlap | 101 common rows | One absolute elevation | One shared void | Full-square admission | Keep void | C repeat scores | Open |
| Source cut | A squares | Full containment | 187 partially outside | 4 m extraction | Require B coverage and recover C | A partial fractions | Corrected |
| Bank boundary | (25, −61) | Include 26 samples | A excluded | Prepared geometry precision | Apply tolerance to corridor only | Analytic corner test | Corrected |
| Y availability | B holdout | Preserve test set | 362 predictions lost | Smaller footprint | Keep original denominator | Paired A and B | Documented |
| Library | Original X | ≤20 cm | Seven C failures | Local survey variation | Reject threshold inference | Common comparison | Open |
| Additional returns | C school cells | ≤20 cm | Up to 45 cm | Sparse or mixed returns possible | Retain outliers | C recovery flags | Open |
| Projection | C left edge | XY within 20 mm | Six positions per variant | Sensitive grazing triangles | Reject outside fragments in D | Saved C probes | Corrected in D |

## Reproduction

Run from the repository root. Python needs NumPy, Shapely 2, pytest and Pillow for the desktop probes. The raw replay reads the original private R1R and wider R1T arrays plus the R1S B scene inventory. The screen replay uses saved desktop captures under each trial. Compare output to the stored files before relying on results. The summary keys `all_a` and `all_b` in a single version denote the old R1S B and current candidate. In the paired files they denote the earlier and later candidate.

```sh
d=research/r1/twentieth/verification
cache=/workspace/scratch
out=$(mktemp -d)
python -B -m pytest -q -p no:cacheprovider "$d/test_grid.py"
for v in a b c
do
  python -B "$d/verify_grid.py" "$cache" "$v" "$out/$v.json"
  cmp "$d/$v.json" "$out/$v.json"
done
python -B "$d/compare_grids.py" "$cache" "$out/paired.json"
python -B "$d/compare_grids.py" "$cache" "$out/bc.json" c
cmp "$d/paired.json" "$out/paired.json"
cmp "$d/bc.json" "$out/bc.json"
for v in a b c d
do
  python -B "$d/screens.py" "$cache/r1t/$v/terrain" "$v" "$out/screens_$v.json"
  cmp "$d/screens_$v.json" "$out/screens_$v.json"
done
python -B "$d/replay_edges.py" "$cache/r1t" "$out/edges.json"
cmp "$d/edges.json" "$out/edges.json"
```
