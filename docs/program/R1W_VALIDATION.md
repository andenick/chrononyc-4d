# R1W independent Arch shadow validation

**Decision.** The private D probe reproduces the projected Arch on the neutral plane within the frozen pixel limits. The 1924 shadow remains unresolved. Keep calculated light separate from photographic evidence. Leave the Arch position, height, exposure and historical status unchanged.

The [independent design](../../research/r1/twentythird/verification/design.json) was frozen at base `f5e7c59` before measurement. The synthetic suite initially failed to import its missing implementation. After implementing projection and correcting one tilted-plane fixture to avoid intersections from below, all three synthetic checks passed. Three additional receipt checks protect the observed failures and their corrections. This review uses local R1V assets and the team's R1W captures, without starting another browser. Earlier constraints from [R1H](R1H_EXECUTION.md), [R1J](R1J_PILOTS.md) and [R1M](R1M_BROOKLYN.md) remain in force.

## Direction and caster

The R1V bundle `index-_r3bGzYJ.js` contains a terrain fragment shader with aerial, comparison and splat samplers. It multiplies brightness by global lighting and has no projected shadow lookup. Setting the mesh receiver flag alone leaves a photographed shadow fixed. This finding concerns that ground shader only. PBR buildings and the separate daylight study use different materials.

The released BIN 3347227 GLB has 712 triangles, 559 distinct vertices and a 29.60 m maximum, against the 27.80 m inventory height. All secondary color alphas are zero. The script uses the actual triangles for every projection. Substituting the inventory height alone would shorten the February preset translation by 2.88 m.

[Results and SHA-256 pins](../../research/r1/twentythird/verification/results.json) cover the GLB, shader, inputs and clock. Node evaluates the actual SolarClock and updates the Three r188 light matrices. A separate Python calculation uses mean solar longitude, two anomaly terms, obliquity and sidereal rotation at the supplied UTC, approximating UT1 and ignoring refraction. The UTC input is shared. The check cannot establish an acquisition time.

For leap-year days 32, 80, 167, 266 and 356 at apparent solar hours 09, 12 and 15, plus midnight and two presets, maximum angular disagreement was 0.008712° under a 0.10° limit. Adding 30 minutes produced at least 6.88°. Reversing east produced at least 80.88° on the morning and afternoon controls. Solar noon alone would miss that reversal. No clock or axis change is warranted.

For a sun vector S and plane normal N with plane equation N·X = h, each vertex P maps to P − S (N·P − h)/(N·S). East, north and up become Three x, −z and y. Shadow-map XY for the projected and original vertices agreed within 1 mm for all 17 daylight cases. All vertices and projections remained inside the 640 m directional-light frustum, near 20 and far 900 m, with the light 280 m away. No projection was attempted below the horizon. These are matrix checks. The 1024² shadow map samples a much coarser 0.625 m spacing.

## What the photograph can support

Distances below are metres east and north of inventory centroid (−118.805675, −55.922059) on the local plane at −0.18 m. Crown uses the northernmost projected highest vertices, averaging ties within 1 cm. The envelope uses all heights. The last columns compare crown with the old fixed R1M tip and separately with a vector measured from the apparent pier midpoint. The latter is a displacement sensitivity check with a different origin.

| Clock case | Azimuth / elevation ° | Crown E, N | Envelope north end E, N | Fixed gap m | Relative gap m |
|---|---|---|---|---:|---:|
| Ridge preset after initial Brooklyn load | 177.19 / 31.96 | −0.74, 48.65 | −0.02, 48.99 | 19.94 | 19.66 |
| June 15 summer preset | 222.63 / 68.05 | 9.73, 9.82 | 18.30, 15.06 | 20.40 | 21.04 |
| March 20 solar noon control | 180 / 49.25 | 1.60, 26.64 | 11.81, 28.50 | 5.35 | 2.47 |

Ridge inherits the initial day 32 and 11:50 apparent solar clock from the 1941 library event when only the year changes. A different prior clock can change this result. Summer uses 14:00 at UTC−04 converted to 13:04 apparent solar. March 20 was prescribed, never selected by best fit. That day's morning and afternoon crown eastings are −37.76 and +40.89 m. A ±1% northward grade perturbation changes top projections by up to 0.23 m at March noon and 4.04 m in the low winter sun.

The [R1M marks](../../research/r1/thirteenth/brooklyn/marks.json) on the 1536 × 1287 review image use west (514,622), east (538,620) and tip (528,576), zero based. See [NYC OTI attribution](R1B_TILES.md). Pixel-center transfer through Web Mercator, the 1024² pixel affine from the pilot map manifest and the terrain ENU rectangle changes the nominal fixed tip from (5.888,29.849) to (7.147,33.089), about 3.48 m. Pier midpoint to tip changes from (1.299,29.098) to (0.727,28.558). These are transformed coordinates of old readings. The 16 controls and earlier leave-one-out RMSE of 1.54 m provide no independent confirmation of a physical caster.

Using R1M's alternate column slopes and receiver deltas gives the following challenges to the released GLB. The fixed mark lies outside both projected triangle unions. Neither transfer establishes that the column and Arch were photographed together.

| Later survey supplying heights | Receiver m | Crown gap fixed m | Crown gap relative m | Fixed tip beyond boundary m |
|---|---:|---:|---:|---:|
| 9306 | −0.310 | 5.253 | 3.346 | 2.694 |
| 4920 | −0.325 | 4.607 | 2.572 | 2.015 |

## Captured masks

The team's [receiver protocol](../../research/r1/twentythird/receiver.json) defines the tolerance. The independent script verifies the probe, scene GLB, source and return hashes, and every PNG. It projects the 10 × 10 × 20 m box by convex hull and the Arch by triangle union. Samples are 640² pixel centers at 0.25 m, north up about (−118.79, −43.941). Casters have color and depth writes disabled. Any RGB difference from the empty receiver counts. Sample centers inside the silhouette eroded by 1.5 m form a mandatory nonempty core with at least 94% recall. No changes may extend outside the silhouette expanded by 1.5 m. A 20 m east shift is the wrong-location control.

| Probe | Missing core pixels of 81,425 | Worst recall | Outside occurrences | Verdict |
|---|---:|---:|---:|---|
| B original probe material | 7,355 | 63.27% | 129 | Fail |
| C double-sided | 0 | 100% | 131 | Fail |
| D double-sided, filter radius 0.15 | 0 | 100% | 0 | Pass all ten |

Six B masks missed some core pixels. A post-failure [face test](../../research/r1/twentythird/verification/faces.json) uses triangle orientation and a nominal 0.44 m along-ray bias derived from the depth range. At June noon the box silhouette gives 2,600 centers, reduced to 960 with back-face casting and bias, against 1,054 observed at half darkness. The Arch similarly goes from 8,470 to 3,225 against 3,057 observed. Filtering and quantization remain outside this simplified test. The pilot's PbrHistoricalMaterial already uses DoubleSide. B's default material was a mismatch in the probe.

D half-dark intersection over union ranges from 0.969702 to 0.997921. The shifted core recovered at most 54.22%. No brightening, midnight shadow, altered photographic comparison or failed return occurred. Stress and original plane hashes agree. On the D contact sheet the long winter trace and short June trace show the expected opening, the flanking projections switch sides and the night column stays blank. These are isolated geometry controls. They cannot certify a crowd of real casters, uneven streets, flight metadata or historical reconstruction.

## Decision log

| ID | Exposure | Expected | Observation | Cause or uncertainty | Action | Retest | Hold |
|---|---|---|---|---|---|---|---|
| W1 | Aerial | Preserve pixels | Static painted trace | Custom shader | Separate receiver | A–D exact returns | Exposure unknown |
| W2 | Direction | Within 0.10° | 0.008712° | Shared UTC | Keep clock | Sign and time controls fail as intended | No date claim |
| W3 | B | ≥94% core | 63.27% worst | Face selection and bias | Match pilot sides | C full core | Filter |
| W4 | C | Zero exterior | 131 occurrences | Filter spread | Radius 0.15 | D zero | Local test only |
| W5 | Arch | Independent control | Tip outside both transfers | Ambiguous marks and grid | Preserve alternatives | Seek synchronized control | Historical hold |

## Offline replay

Use the project Python environment with NumPy, SciPy, Shapely 2, pyproj and Pillow, plus Node and installed viewer dependencies. Retain the private input directories and the original A report. Run from the repository root. The three captured receipts and two geometric receipts should compare byte for byte in this environment. The six tests also run without the private captures.

```bash
set -e
d=research/r1/twentythird/verification
f=/workspace/scratch/r1v/d/full
s=/workspace/scratch/r1w-check
mkdir -p "$s"
export OPENBLAS_NUM_THREADS=1 PROJ_NETWORK=OFF
python -B -m pytest -q -p no:cacheprovider "$d/test_sun.py"
python -B "$d/solar_check.py" "$f" > "$s/replay.json"
cmp "$s/replay.json" "$d/results.json"
python -B "$d/faces.py" "$f" /workspace/scratch/r1w/b/capture > "$s/faces-replay.json"
cmp "$s/faces-replay.json" "$d/faces.json"
for v in b c d; do
  python -B "$d/pixels.py" "$f" "/workspace/scratch/r1w/$v/capture" "$s" > "$s/$v-replay.json"
  cmp "$s/$v-replay.json" "$d/$v.json"
done
```

## Full pilot review at 18f9960

I inspected all eight 1200 × 900 JPEGs under `/workspace/ChronoNYC-R1W/QA/state/`, with original-scale checks on the Brooklyn morning and noon caster, Bronx school and study controls. The local report matches [pilots.json](../../research/r1/twentythird/pilots.json) byte for byte (SHA-256 `76fb3f6aea95fcde9261badb77f414cbc9c7a90eaf03ff4e16f36e569127d81e`). Its index hash matches `/workspace/scratch/r1w/viewer/full/index.html`. The ten recorded states have no logged page, console or off-host request errors. This was an independent reading of saved captures.

* Brooklyn's aerial and return show the same painted trace. Decoded RGB is identical over x = 0–819 and y = 144–839 inclusive in those JPEGs. The whole screenshots differ, including focus and draw counters. On the neutral receiver, the morning silhouette runs toward the lower edge, the noon shadow exposes light through the span, and the afternoon shadow extends upper left. The badge and light readout agree for each state. At midnight the ground stays light and the cast silhouette disappears. The Arch remains unlit by shader windows. The Bronx views show the school on the aerial and a short leftward shadow in study mode.
* **Framing limitation.** The 09:00 shadow crosses the bottom edge. The full pilot frame cannot establish the location of that tip. For a complete extent use the uncropped north-up D diagnostic. The oblique full scene also contains other buildings and the far edge of the level grid. Its camera cannot serve as a registered map.
* In the diff from `f5e7c59`, `main.ts` clears the rail checkbox on study changes, disables five ortho buttons plus opacity, swipe, street detail and loupe, and resets the study when switching pilots. The hue mix remains available because it also controls building color. `MapLayerEngine.ts` separately refuses rails in study mode and draws the receiver even at zero map opacity. `TilesViewport.ts` switches the filter radius from 1 to 0.15 and requests a fresh shadow map. The recorded Space-key exit restored controls with rails unchecked. Enabling from imagery Off and switching pilots have state evidence only. The switch row reports zero loaded tiles during transition.
* For 1924-03-20 I read every staged tileset root child, applied the inclusive ISO bounds and ran the source `pilotHold(uid,1924)` predicate. Brooklyn has 96 records, 57 within date and 54 after suppressing 3029669, the reservoir and McKim columns. The Bronx has 183 records, 21 within date and 20 after suppressing the 1565 tenement. The respective surviving hero records are the Arch and P.S. 61. All hero meshes cast, while ordinary detailed records use the first mesh and can switch to a simplified overview. These filters were unchanged. During study the counters read 48 loaded / 23 visible in Brooklyn and 25 / 2 in the Bronx. Those are partial loaded-scene counts. They cannot certify every eligible caster or imply vacancy.

The pilot audit covers desktop stills at one selected day. It leaves mobile layout, tile eviction during movement, every seasonal transition and quantitative mask accuracy outside the isolated lab untested. The separate static archive reader is outside this full-app capture set.
