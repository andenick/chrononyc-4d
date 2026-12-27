# R1Q · Independent neighborhood visibility

**The old 045° Astoria observer is inside a neighboring building.** The 2024 model puts that eye 1.066 m inside 33-03 31 Avenue, BIN 4009006. Looking through the model from there yields its inside wall across all 345,600 pixels. The new north-facing observer clears that mass. It sees all 54,154 projected pixels of the 33-01 frontage, even though the same neighbor obscures two side faces.

These are private software tests. The planes have one level datum, no vegetation, people, cars or surface detail, and only the buildings present in each bounded study. An unobstructed ray in this model cannot establish a walkable path, a photographed view, the location of a door or the existence of a particular wall at a historical date. Community, historical and release approvals remain open.

## Inputs and tests

The [frozen design](../../research/r1/seventeenth/verification/design.json) fixes the four R1P C source hashes, the exclusions and all thresholds. Before seeing the R1Q buffers, the independent [reference calculation](../../research/r1/seventeenth/verification/context.py) generated [52 predictions](../../research/r1/seventeenth/verification/predictions.json). These use the original five eyes from R1P C, [four new pilot views](../../research/r1/seventeenth/pilots/poses.json) and [four new Manhattan and Queens views](../../research/r1/seventeenth/atlas/poses.json). Each station runs on July 1 of 1924, 1951, 1996 and 2024. The reference shares input records and specified poses with the viewer. It reads no rendered matrices or pixel values when casting the rays.

1. Use the scene hash and original one-based record position together. Repeated BINs, empty BINs and records from other dates cannot be resolved by BIN alone. The Python admission function supports just the four specified dates. Pilot start and stop are inclusive. Annual construction must predate the year, with any former shape surviving past that year. Apply disputed-record and timeline holds, including the combined Savings Bank envelope through 1955. Require a positive height and footprint.
2. At the 1.65 m eye, find the nearest footprint whose vertical slab includes it. A negative distance gives penetration, zero means contact. Report older, later and withheld volumes separately. Independently intersect a continuous 2 km optical ray with plan polygons, subtract holes, then intersect the horizontal distance intervals with the base and roof limits. First contact in an occupied volume is zero. The two-sided image sees the exit wall farther away.
3. Triangulate each footprint with holes and extrude from zero to its recorded height. The [R1P two-sided ray checker](../../research/r1/sixteenth/verification/rays.py) samples 720 × 480 pixel centers in double precision at a 55° horizontal field, with 0.10 and 2,000 m clipping. The first positive hit gives the record and rounded forward depth in mm. R1Q uses the extruded footprints even for the two pilots. R1P's isolated special meshes can give different silhouettes from the same position.
4. Cast each target alone and with every admitted neighboring building. Count the first other record in front of each hidden target pixel. Repeat with [distinct wall identifiers](../../research/r1/seventeenth/verification/faces.py) on the eight new stations. A wall key like 0/13 means outer ring, edge from vertex 13 to 14, zero-based in source order. Occupancy is visible area divided by 345,600 pixels. The isolated counts already exclude portions beyond the camera. Contact with the viewport edge is reported explicitly.

The first execution of [analytic tests](../../research/r1/seventeenth/verification/test_context.py) stopped on the missing context implementation. It now checks the inside, outside and boundary of a volume, an eye in a courtyard, sight behind a blocker, overflight, near clipping, date holds, duplicate and incorrect identity, and malformed depth. An initial synthetic fault changed the background along with the surface. The checker rejected that image before scoring, so the bias test now changes only positive depths.

## Predicted 2024 framing

All eight new centerlines hit their intended record in the 2024 test. Clearance is to the nearest admitted footprint at eye height, which can be a different building from the first axial hit. The last column counts viewport-edge pixels on the isolated target. Measurements below are from independent rays.

| Station | Nearest clearance m | Axial hit m | Target alone px | Target in context px | Occupancy | Edge px |
|---|---:|---:|---:|---:|---:|---:|
| P.S. 61 front | 55.993 | 58.314 | 209,419 | 209,419 | 60.60% | 343 |
| P.S. 61 corner | 29.745 | 30.604 | 240,940 | 240,940 | 69.72% | 391 |
| Library portal | 47.525 | 50.744 | 280,377 | 280,377 | 81.13% | 1,150 |
| Library wing | 4.233 | 55.773 | 252,764 | 252,764 | 73.14% | 728 |
| Savings Bank west | 21.819 | 30.080 | 158,994 | 149,328 | 43.21% | 0 |
| Savings Bank corner | 7.900 | 40.489 | 123,809 | 123,809 | 35.82% | 0 |
| 33-01 north side | 5.328 | 20.115 | 67,004 | 54,154 | 15.67% | 0 |
| 33-02 south side | 6.340 | 19.332 | 94,974 | 94,974 | 27.48% | 0 |

[Wall counts](../../research/r1/seventeenth/verification/faces.json) distinguish a clipped model from an occluded one. Both pilot pairs touch image boundaries but retain their in-frame target pixels. The bank's west view loses 9,666 pixels of edge 2 to 32 Union Square, BIN 1080796, while all 149,122 pixels of edge 13 survive. At 33-01, BIN 4009006 hides 11,282 pixels on edge 0 and 1,568 on edge 4. The front edge 1 survives. These sides share walls with neighbors. Removing those neighbors would misstate what could be seen from outside.

| Dated model | Charlotte St | Eastern Parkway | Union Square | Astoria |
|---|---:|---:|---:|---:|
| 1924 admitted records | 20 | 54 | 207 | 267 |
| 1951 | 32 | 83 | 235 | 652 |
| 1996 | 153 | 86 | 266 | 716 |
| 2024 | 177 | 92 | 276 | 747 |

On the prescribed 045° ray in 1924 the neighbor's 1927 date field excludes it. The eye intersects no admitted solid and the first hit is 33-01 at 4.569 m. The 1924 field also excludes 33-02 in that year. In all three later tests both projected subjects disappear behind 4009006. The prescribed 225° eye clears the nearest eligible volume by 1.174 m in 2024 and sees both sides. In the Library wing view the entire 1924 frame is blank. The bank's 1924 and 1951 west views instead look past the omitted modern envelope into background buildings. Neither result establishes vacancy.

## Browser comparison

[Capture A](../../research/r1/seventeenth/verification/a.json) uses app SHA-256 `b4750c75abf4d775be21182df6d31e77c1233175c640870dbf549f196a4d1c39`. The [checker](../../research/r1/seventeenth/verification/score.py) validated all 52 captures and all five PNGs per capture. It verified the supplied camera against the separate pose list, reconstructed the view and projection matrices and orientation, and confirmed the complete admitted record list. The largest matrix or rotation element error was below 6.4 × 10⁻¹⁴. The white eye and aim marks were present where the declared map projection predicted. This checks marker placement within the map image only. It cannot prove geographic registration or independent aerial provenance. The color check covers byte integrity only.

All 51 nonempty frames and the empty control met the project test. All interior ID pixels agreed. Maximum per-frame 95th percentile depth discrepancy was 42 mm over matching foreground pixels. Maximum per-target 95th percentile was 7 mm. For each of the 42 visible subject/frame pairs, IoU was at least 0.99979. These counts include repeats across dates. There were 30 distinct pairs of predicted ID and depth buffers.

| Area | Frames | Edge ID disagreements | Max frame p95 mm | Max visible target p95 mm | Strict depth failures | Large-mask failures |
|---|---:|---:|---:|---:|---:|---:|
| Bronx | 12 | 183 | 4 | 4 | 8 | 0 |
| Brooklyn | 12 | 158 | 42 | 1 | 5 | 0 |
| Manhattan | 12 | 506 | 9 | 7 | 12 | 5 |
| Queens | 16 | 444 | 8 | 5 | 12 | 16 |

The view supplies the ID read back at pixel (360, 240). All 52 agreed with their predicted pixel, with the four central pixels collectively, and with the continuous axis ID. The maximum depth difference between that sample and its matching CPU sample was 3 mm. The ideal ray lies between pixel centers. In the 2024 inside-volume control the first occupied point is the eye itself while the actual center pixel shows the inside surface 4.555 m forward. In the 225° control the highlighted 33-02 is present, but the centerline reaches 33-01. Across the eight new eyes and four dates, 25 intended shapes were admitted and reached by the center ray. Seven were withheld.

### Remaining precision failures

The stricter stress tests intentionally retain disagreements. All 1,291 ID errors touch a predicted eight-neighbor boundary. Of 249 record/frame masks covering at least 256 pixels in either pass, 21 neighboring masks missed IoU 0.995. Another 224 had smaller positive support. Six tiny cases disagreed about presence. At shared IDs, 8,154 of 11,427,392 pixels differed by over 50 mm and 227 by over one metre. Restricting to neighborhoods of one predicted ID with at most one metre of depth variation leaves 11,136,573 matching samples. Six differ by over 50 mm, with a maximum of 575 mm. **37 of 51 nonempty frames failed** the 2 mm stable p99 or 10 mm maximum test. The four-pixel shift and 250 mm bias were detected on each nonempty frame. A deliberately empty frame cannot respond to either perturbation.

An [additional ray probe](../../research/r1/seventeenth/verification/edges.py) investigates two outliers after the primary scores were frozen. The [offset results](../../research/r1/seventeenth/verification/edges.json) retain the original sample and report four additional rays at ±1/16 pixel horizontally and vertically. They illustrate sensitivity without changing any camera, geometry or score.

- The Manhattan 2024 control sees 125 East 15 Street in just one predicted pixel column, x = 711, y = 181–246. The projected end of its shared wall with 127 East 15 Street is x = 711.52395. Chromium places the 66 samples on a neighboring building in 45 cases, a third building in 20, and the background in one. At (711, 225) moving the independent ray 1/16 pixel right switches the predicted BIN from 1017796 to 1017797. Thus selecting a thin silhouette can name a different property even where membership and center picks agree.
- Brooklyn 1924 portal view pixel (273, 308) has a 74.857 m depth disagreement on a background building, BIN 3029667. The independent sample is at 482.134 m and the browser at 407.277 m. Moving just 1/16 pixel left keeps the same BIN and changes the ray to 407.262 m. This is an intra-building surface transition. The Library is withheld at this date.

Use interior picks and inspect the building identifier. At silhouettes or depth jumps, show the alternatives before using the result to measure or attribute a feature. A millimetre-encoded depth does not establish millimetre accuracy.

## Decision log

| Case | Prediction | Observation | Evidence | Interpretation | Action | Retest | Status |
|---|---|---|---|---|---|---|---|
| 045° old eye | Occupied after 1927 | Entire wall, no target | 1951, 1996, 2024 ID 472 | Camera inside neighbor | Keep blocked control | Eye, center and volume agree | Invalid viewpoint |
| 225° old eye | Hits north subject first | 33-02 highlighted, 33-01 centered | 2024 center 315 | Pair target differs from center | Keep labels separate | Continuous ray agrees | Diagnostic |
| New frontages | Eight intended center hits | All eight in 2024 | Predicted and observed IDs | Clear in bounded prisms | Qualify grade and access | Check on site separately | Model only |
| Withheld dates | Historical evidence gaps | Seven absent in 32 new views | 1924 and 1951 | Missing or disputed shape | Preserve holds | Dated list agrees | Historical question open |
| Tiny property sliver | Stable subject support | Six presence differences | Manhattan old eye | Subpixel boundary | Flag edge picks | ±1/16 pixel | Open |
| Depth precision | Stable p99 ≤2 mm, maximum ≤10 mm | 37 failures | Whole-neighborhood passes | Raster sensitivity, largest at depth jumps | Avoid measurement at jumps | Offset probes | Open |

## Reproduction

The repository-only tests cover analytic fixtures and checked-in receipts. Recomputing the rays needs R1P C, its original frame JSONs and the project Python environment including NumPy, SciPy, Shapely with constrained Delaunay support and OpenCV. The last two scripts use the private R1Q A capture directory including its pack, run manifest, frame JSON and five PNGs per pose. Leave assertions enabled.

```sh
p=.venv/bin/python
d=research/r1/seventeenth/verification
s=/workspace/scratch
o=$s/r1q-verification
root=$s/r1p/c/pack
"$p" -B -m pytest -q -p no:cacheprovider "$d/test_context.py"
"$p" -B "$d/context.py" "$root" "$o"
cmp "$o/predictions.json" "$d/predictions.json"
"$p" -B "$d/faces.py" "$root" "$o"
cmp "$o/faces.json" "$d/faces.json"
"$p" -B "$d/score.py" "$s/r1q/a/frames" "$o" "$o/a.json"
cmp "$o/a.json" "$d/a.json"
"$p" -B "$d/edges.py" "$s/r1q/a/frames" "$o"
cmp "$o/edges.json" "$d/edges.json"
```

## B · Queens isolation and baseline retention

The [B comparison](../../research/r1/seventeenth/verification/b.json) validated all 52 records against A and checked hashes of the actual images in both packages. All 156 baseline ID, depth and color PNGs were byte-identical. An initial equality check stopped on a changed map box. The revised test separately checks the expanded aerial coverage. Ten positions changed width across all four dates, affecting 40 aerials and their traces. The map centers stayed fixed, the eye and aim marks appeared at the expected locations, and all 13 positions retained the same box through time. The smallest target-to-map margin was 3.033 m.

[Independent isolation](../../research/r1/seventeenth/verification/isolation.py) tests only the four 2024 Queens studies. With neighbors hidden, the model contains exactly one prism. The center can hit sky even when much of that prism is visible.

| Pose | Target BIN | Browser with context px | Browser alone px | CPU alone px | Center after isolation | Depth p95 mm |
|---|---|---:|---:|---:|---|---:|
| North | 4009053 | 54,153 | 67,007 | 67,004 | 4009053 | 4 |
| South | 4008898 | 94,962 | 94,962 | 94,974 | 4008898 | 5 |
| 045° | 4009053 | 0 | 194,538 | 194,538 | 4009053 | 1 |
| 225° | 4008898 | 160,320 | 160,320 | 160,320 | Background | 1 |

All 207,392 newly exposed browser target pixels previously showed BIN 4009006. Every retained target pixel kept the same depth. The 045° observer remains physically inside the omitted neighbor in the context model. At 225°, the outgoing center ray previously hit 4009053, so isolating 4008898 clears the center. All four studies passed the primary checks with 31 boundary discrepancies and zero interior ID errors. The north and south studies missed the strict 2 mm stable p99 target at 5 and 6 mm respectively. The 045° and 225° isolated masks agreed exactly.

Replay with the variables above and both private captures.

```sh
"$p" -B "$d/isolation.py" "$s/r1q/a" "$s/r1q/b" "$o/b.json"
cmp "$o/b.json" "$d/b.json"
```
