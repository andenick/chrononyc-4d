# R1V independent rail validation

**Keep these paths off by default and outside factual playback.** Both are an artist’s illustration painted onto terrain. Bronx service on Boston Road in 1916 is documented. The exact path through the bend is unresolved. At the Brooklyn plaza the available records place a surface operation on Flatbush and underground construction along Eastern Parkway. Nothing in the checks below establishes a turn east on the surface.

## Scope and independent checks

The [protocol](../../research/r1/twentysecond/verification/design.json) was frozen after reading the legacy shader and [transit ledger](R1_TRANSIT.md), before measuring geometry or testing builds. The first synthetic test failed on the missing implementation. Separate offline Chromium runs inspected the full app before and after the change. For the change tests I independently decoded the team’s captured shader pairs, using their supplied camera poses and image bytes. The independent full-app trace reads WebGL uniforms, while actual pixel measurements use the supplied orthographic pairs. No historical control trained a route correction.

The [original browser trace](../../research/r1/twentysecond/verification/legacy.json) records 28 terrain draws at 1120 × 725. A read-only hook sampled the actual indexed 96 × 96 grid on the viewport. Both ten-point GPU paths matched my local XY calculation with north negated for Three.js Z. Maximum absolute component difference was 0.0000146 m against rounded expected coordinates. The ordinary pilot loaded with the toggle off. Enabling it in 1924 on the default **1951** layer armed the shader. At 1899, 1951 and 2024 the year guard stopped the paint while the disabled checkbox remained checked and the uniform stayed true. Returning to 1916 restored the paint request without a new choice. Switching from Boston Road to Brooklyn yielded a checked control, year 1941 and the 1951 base, with the Brooklyn path armed. Zero page, console or network errors were recorded.

The [revised Chromium trace](../../research/r1/twentysecond/verification/revised.json) matched the same coordinate arrays across another 28 draws with no page, console or network errors. Only four explicitly requested states armed the uniform, on the 1924 image in each area at 1924 and 1916. Brooklyn entered 1941 on the 1951 image with the checkbox disabled and cleared, and the uniform false. The revised tests verify clearing on zero detail and staying clear as the year moves. Seven offline tests pass.

## Spatial evidence

[Geometry](../../research/r1/twentysecond/verification/geometry.json) uses terrain metadata bounds, with north at row zero and both grid axes divided by 1024. Substitution of fallback orthophoto bounds changes the vertices by up to 1.26 m in the Bronx and 0.60 m in Brooklyn. The finite polyline has nine straight segments. A fragment’s distance from the closest segment produces two imagined track axes at ±1.65 m and paint at ±0.9325 and ±2.3675 m. The 1.435 m spacing is a shader constant. It is not a measured gauge. The full-strength horizontal bands span ±55 mm around each center before visual smoothing.

| Area | Path length (m) | Within street data (m) | Within mapped roadbed (m) | +20 m east roadbed / covered (m) | Reflected roadbed / covered (m) |
|---|---:|---:|---:|---:|---:|
| BX | 824.39 | 258.57 | 258.57 | 163.76 / 238.23 | 59.85 / 328.48 |
| BK | 286.30 | 199.56 | 184.22 | 114.71 / 178.96 | No coverage |

[NYC OTI street layers](R1I_STREETS.md) cover 280 m squares near the school and library. Intersect the centerline, offset lines and paint bands only with their clipped union of roadbeds (i36f-5ih7), sidewalks (52n9-sdep) and curbs (5xvt-8cbk), preserving holes. The [control checks](../../research/r1/twentysecond/verification/controls.json) locate Brooklyn’s first 15.3458 m outside the mapped roadbed until curb 19225019619 at approximately (−8.75, −60.71) m. There was no mapped sidewalk overlap there. The older five selected Brooklyn curbs stop at least 64.94 m from the path. A blank result with that selection would have missed the issue. With open ends the supported paint covers 113.77 m² in BX, all on modern mapped roadbed, and 87.81 m² in BK with 80.92 m² on roadbed. Modern inventory can challenge plausibility. It cannot certify earlier paving or service.

The legacy splat red channel exceeds 127 at every centerline sample spaced 25 cm apart, including 559 Brooklyn samples where its alpha also exceeds 127. The [generator](../../scripts/build_map_pyramids.py) assigns high red to otherwise unclassified ground. Its old rectangular reservoir mask is suppressed in Brooklyn. Neither channel verifies a track. No water or rail inference follows from their overlap.

### Nearby assets and dates

All 279 private GLBs were decoded and their projected non-degenerate triangles unioned regardless of elevation. The per-building footprints, projected meshes and comparison records have zero intersections with the full-strength bands. The Brooklyn comparison omits the separately reviewed 3029669. Within six metres of the bands, only two held 1565 proxies approach the line. The tenement comes within 4.73 m in projected triangles versus 5.20 m in plan. Neither proxy can be used to validate an alignment. The ornament inventories have no dedicated rail family. Surveying inventory presence does not check physical clearances or every rendered depth sample.

| June 15 inventory after date and hold rules | 1899 | 1900 | 1916 | 1924 | 1948 | 1950 | 1951 | 2024 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BX | 2 | 2 | 15 | 20 | 32 | 32 | 32 | 177 |
| BK | 2 | 3 | 29 | 54 | 83 | 83 | 83 | 92 |

These are date-eligible records before view culling. The nearest of the 29 and 28 illustrative lamp centers are 2.55 m and 1.57 m from the paint. In Brooklyn, illustrative tree index 262 (zero-based, model year 1940) sits about 0.20 m from the nearest band under the actual tree placement formula. Its scaled trunk radius is about 0.39 m. This is a **plan conflict if both illustrations are enabled**. It does not identify a historical tree or prove solid intersection at the displaced terrain’s elevation. Index 245 also falls within 0.27 m of the route axis. Keep vegetation hypotheses separate from transit evidence.

### Historical image challenge

I inspected the unmarked 1924 and 2024 review mosaics from [NYC OTI under CC BY 4.0](R1B_TILES.md) alongside a private projected path diagnostic and the shader pairs. In BX the line approximates the dark curved corridor, but its sharp turn near the school disagrees with the smoother bands. Those bands cannot establish rail count, gauge or a surveyed path. At BK the eastward line runs along a light strip with darker marks between carriageways. Its western end stops well east of the plaza center. No reliable surface turnout is identifiable. The paths also appear broadly road-like on the 2024 imagery, exposing why visual coincidence alone cannot date them.

I repeated the [older grouped curb challenge](R1_PILOTS.md) using the three nearest distinct curb IDs to each route, three of sixteen existing control observations per area. Fit image-to-ENU affine relationships on the remaining thirteen. At 1924 the held RMSE was 2.18 m BX and 1.75 m BK, with maxima 3.08 and 2.80 m. At 1951 it was 2.07 m BX and 1.41 m BK. These reuse the application's control family. The historical data cannot resolve a 1.435 m gauge by this test. No revised alignment was applied.

## From exposure to bounded paint

The independent checker recomputes projected distances at each orthographic pixel center from the two ten-point arrays and terrain rectangle. It compares RGB in all 20 pairs per pilot per trial. One screen pixel spans 0.40625 m BX and 0.46875 m BK. Under orthographic projection the expected outer paint radius around each head is 0.055 m plus pixel pitch divided by √2. This analytic estimate differs slightly from the GPU. Across all pairs the largest excess is 6.993 mm or less, at one RGB level. I retained every exceedance in the receipts. Counts of state violations use the exact year, imagery, comparison shape and reset rules independently of the subpixel estimate.

| Trial | Cases with forbidden pixels / 40 | Forbidden pixel occurrences | 1924 BX / BK changed pixels | 1924 BK behind start |
|---|---:|---:|---:|---:|
| [A](../../research/r1/twentysecond/verification/a.json) | 20 | 55,964 | 4,402 / 2,101 | 40 |
| [B](../../research/r1/twentysecond/verification/b.json) | 0 | 0 | 4,402 / 2,101 | 40 |
| [C](../../research/r1/twentysecond/verification/c.json) | 0 | 0 | 4,402 / 2,061 | 0 |

In C, every predicted interior full-strength 1924 sample changed outside the end caps on the plain view, 744 BX and 247 BK. Changing the prediction by 20 m east retains only a fraction of the changed pixels. Reversing north and south retains even fewer. Comparison seams may hide body samples near the boundary. No comparison pixels changed in B or C.

In A and B the scalar distance to a finite segment curls around its endpoint. I saw two small false returns west of the Brooklyn start at (−24.0965, −60.7113) m. The C guard tests dot products against the start and end directions. [Direct B to C comparison](../../research/r1/twentysecond/verification/bc.json) confirms 40/40 off frames byte-identical. Eight Brooklyn on frames each changed exactly 40 pixels, all beyond the start, all restored to the unpainted RGB. Every other pixel was unchanged. These two views cover the Brooklyn start. Other ends were checked analytically only.

| ID | Source | Challenge | Observation | Consequence | Action | Replay | State |
|---|---|---|---|---|---|---|---|
| V1 | Original pilot | Change date and area | Armed request crossed to Brooklyn | Unrequested route | Clear on switches | uniform.py | Cleared |
| V2 | A shader | Change image, swipe, loupe, year | Paint leaked onto modern imagery | False history | Restrict to 1924 side | screen.py | C clean |
| V3 | BK endpoint | Probe signed extent | Two invented returns | False topology | Stop at section ends | difference.py | C clean in frame |
| V4 | BK plan and tree | Compare modern curb and illustration | 15.35 m off roadbed, one potential trunk overlap | Misleading placement | Keep layers explicitly illustrative | controls.py | Held |
| V5 | Both corridors | Compare historic imagery | Meter-scale residuals and inconclusive bands | Unsupported rail alignment | Seek dated installation sheets and track-removal records | rails.py | Held |

## Replay

Use the pre-change full pack and private reference caches. The test runs on stored numerical receipts. The optional Chromium script serves local files only via Playwright route fulfillment. Use the same Python environment as the pilot checks with Shapely 2.1+, NumPy, pyproj, Pillow and Playwright.

```sh
d=research/r1/twentysecond/verification
s=/workspace/scratch/r1v-check
f=/workspace/scratch/r1u/viewer/full
r=/workspace/scratch/r1v
mkdir -p "$s"
export OPENBLAS_NUM_THREADS=1 PROJ_NETWORK=OFF
python -B -m pytest -q -p no:cacheprovider "$d/test_rail.py"
for command in rails controls; do
  python -B "$d/$command.py" "$f" /workspace/scratch/r1i-streets "$s" > "$s/$command-replay.json"
done
cmp "$s/rails-replay.json" "$d/geometry.json"
cmp "$s/controls-replay.json" "$d/controls.json"
for v in a b c; do
  python -B "$d/screen.py" "$r/$v/probe" "$s" > "$s/$v-replay.json"
  cmp "$s/$v-replay.json" "$d/$v.json"
done
python -B "$d/difference.py" "$r" > "$s/bc-replay.json"
cmp "$s/bc-replay.json" "$d/bc.json"
python -B "$d/uniform.py" "$f" > "$s/original-uniforms.json"
python -B "$d/uniform.py" "$r/viewer/full" > "$s/new-uniforms.json"
```

## D controls follow-up

I reviewed the changes since `4130666` and checked the 19 recorded states against the expected checkbox, availability and badge values. The index hash matches the D full app. No errors were logged. In `QA/state-d/tree.jpg` the Brooklyn 1940 view uses the 1924 image at 96% opacity. The sidebar shows 52 illustrative trees and 28 lamps. The rail option is visibly unchecked, its active badge is absent and the note explains the conflict. The log confirms it was disabled. Turning off the illustrations or restoring opacity after the 1% test reopened the option without reselecting it. The source note distinguishes partial subway service from the surface hypothesis.

The D check uses the supplied log and screenshots, without another browser or shader run. The guard applies to the entire Brooklyn illustration layer, including years before tree 262’s model start. The warning describes a conflict between models. It does not prove that a tree intersected a track on the selected date. The [prior spatial measurements](../../research/r1/twentysecond/verification/controls.json) and historical holds stand. SHA-256 prefixes for the state report and tree screenshot are `86115c9e7e465a7b` and `1ecad0ddc290505f`.
