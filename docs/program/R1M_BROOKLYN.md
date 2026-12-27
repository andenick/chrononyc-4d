# R1M · Two piers, an open passage and a displaced shadow

**Both packaged base shapes conflict with ground returns in both surveys.** In 2017, 189 ground returns are more than half a metre inside the lower section of the 1901 study. In 2013–14 there are 72. The outermost discrepancies approach 2.4 m. A pair of smaller end quadrilaterals gives zero such returns, but translating them four metres south still gives zero in 2017. Empty space in the point cloud cannot validate a proposed wall.

Keep BIN 3347227 fixed for comparison. Reject these shapes for survey-grade ground contact or a solved 1924 shadow. The evidence supports independent inspection of the two bases, the opening and the roof. No placement change, geometry approval, historic registration or public release follows.

## Geometry frozen for comparison

The [design](../../research/r1/thirteenth/brooklyn/design.json) preceded extraction. It carried forward the [R1D hand readings](R1D_BX_BK.md), [R1J caster test](R1J_PILOTS.md), [failed R1K texture transfer](R1K_INDEPENDENT.md) and [R1L Arch prints](R1L_PILOTS.md). Previous coverage of these sources makes this a development test. The first receipt check failed because results.json did not yet exist. The input is the [private R1L C](R1L_REPLAY.md) Brooklyn scene with SHA-256 prefix `578f6bf4`.

The [section decoder](../../research/r1/thirteenth/brooklyn/bases.py) verifies each GLB, converts (east, up, −north) to (east, north, up), intersects triangles with three horizontal planes, nodes closed segments and unions the resulting faces. The mesh has no downward cap triangles at exactly zero. Slice at 0.10 m above the model plane for a near-base proxy. Coordinates are stored in scene metres. Rounded vertices preserve comparability and make no claim of micron precision.

| Form | Combined area at 0.10 / 1.65 / 5 m, m² | Gap at 0.10 / 1.65 / 5 m, m | Entire vertical projection, m² |
|---|---|---|---:|
| Released mesh | 264.76 / 224.80 / 182.54 | 8.60 / 9.20 / 10.20 | 397.12 |
| 1892 and 1898 studies | 247.39 / 222.52 / 165.53 | 10.668 throughout | 408.32 |
| 1900 study | 247.39 / 222.52 / 171.23 | 10.668 throughout | 408.32 |
| 1901 study | 247.39 / 222.52 / 176.93 | 10.668 throughout | 408.32 |
| Optional raised groups | 247.39 / 222.52 / 179.86 | 10.668 throughout | 411.05 |

[Decoded outlines](../../research/r1/thirteenth/brooklyn/bases.json) have two separate parts at the low levels. The inspection point (−118.806, −55.941) lies inside the city inventory and in the open gap of every low cut. This is consistent with the [street camera test](R1L_INDEPENDENT.md). The larger roof projection bridges an opening below. The 147.95 m² inventory polygon also bridges it. The [end-only control](../../research/r1/thirteenth/brooklyn/ends.json) uses its zero-based ring indices 5,6,7,8 in the west and 0,1,2,11 in the east. Closing each quadrilateral drops 69.74 m² of web. Its 13.196 m gap is wider than the 35 ft opening reported by LP-0821 and Parks. The [generator](../../src/chrononyc/hero_landmarks_lod3.py) gives the study the published width but assumes a 14.2 m deep lower body with schematic pedestals. Neither geometry establishes a survey.

## Independent ground challenge

[NOAA EPT source ledger](../../research/r1/tenth/pilots/receipts.json) · [download-free decoder](../../research/r1/thirteenth/brooklyn/cloud.py) · [measurement code](../../research/r1/thirteenth/brooklyn/measure.py) · [full results](../../research/r1/thirteenth/brooklyn/results.json).

Use R1J's digest-pinned non-withheld points in EPSG 6347 and NAVD88 metres. Transform to EPSG 3857 and apply the stored extent-to-box transform. Count class 2 returns of any order strictly inside each negative buffer. The base here is the median of exterior ground samples out to 6 m, 42.98 m in 2017 and 42.97 m in 2013–14. The viewer uses an 8 m sample instead. Classifications may contain errors, especially at steps. These are return counts, not independent area samples. Two acquisitions may share mapping conventions and sampling gaps.

| Survey | Cut | Whole W / E | Inset 0.5 m | First returns in that inset | Inset 1.5 m | Deepest W / E, m |
|---|---|---|---|---|---|---|
| 2017 · 9306 | Released | 202 / 174 | 117 / 88 | 88 / 63 | 21 / 16 | 2.63 / 2.06 |
| 2017 | Study | 189 / 163 | 111 / 78 | 86 / 49 | 16 / 4 | 2.32 / 1.90 |
| 2013–14 · 4920 | Released | 64 / 65 | 33 / 33 | 28 / 25 | 9 / 2 | 2.48 / 1.94 |
| 2013–14 | Study | 61 / 61 | 36 / 36 | 32 / 28 | 6 / 2 | 2.42 / 2.03 |
| Both | End quadrilaterals | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | No evidence |

The deepest western study conflicts are near (−129.02, −51.30) and (−129.14, −51.63). Both are first returns, heights 43.08 and 43.12 m, near the adjacent ground. The northern apron has many such observations. The complete inventory still includes 67 and five class 2 returns at the half-metre inset, even with none at either end.

**A secondary test challenges the smaller-control explanation.** The [follow-up plan](../../research/r1/thirteenth/brooklyn/alternative-plan.json) preceded two new [rectangular trials](../../research/r1/thirteenth/brooklyn/alternative.py). Preserve the 35 ft gap, axis joining end centers, their midpoint and 7.589 m average end depth. Apply either the inventory span of 23.501 m or the model width of 26.4 m. The [narrow trial](../../research/r1/thirteenth/brooklyn/alternative.json) gives four western and one eastern inset return in 2017, then one western and zero eastern in 2013–14. The wider trial gives 12 / 13 and 1 / 3. Reducing area removes opportunities for conflict and omits pedestals. A lower count alone cannot select a physical base.

The low-return requirement also failed. Inspect non-ground observations 0.30–3 m above base, within 4 m of each inventory end. Of 43 per end in 2017 no individual face has five within 0.50 m. In 2013–14 there are two per end and none within 0.50 m of a face. At 3–8 m only one western face passes in 2017 and none in the earlier survey. No location has the required two supported faces. The clipped 2017 and 2013–14 plans show an extensive ground-data gap to the south. Moving the ends 4 m north gives 30 / 24 and 16 / 13 inset returns, while moving them 4 m south gives 0 / 0 and 0 / 1. Keep that failed negative.

## Dated images and displacement

I read two features in each unmarked 120 × 108 crop at eightfold nearest-neighbour magnification, then examined the four overlays with fixed inventory ends. [Pixel readings](../../research/r1/thirteenth/brooklyn/marks.json) use zero-based centers, columns east and rows south. For a column i, position is left + (i + 0.5) × width / 1536. For row j, position is top − (j + 0.5) × height / 1287. I converted the two-axis offsets back to WGS84 and resolved geodesic distances into east and north. Each pixel spans approximately 0.65 m on the scene grid. The readings are approximate within a few pixels even before registration error. The OTI aerials are [private crops and reprojections](R1B_TILES.md), NYC Office of Technology and Innovation, CC BY 4.0. The 1947 schematic sheet was excluded.

| Layer | West mark Δ east, north, m | East mark Δ east, north, m | Apparent separation, m | Meaning |
|---|---|---|---:|---|
| 1924 | +5.87, +1.59 | +3.33, −0.04 | 15.64 | Lower shadow ends with a bright gap |
| 1951 | −8.42, +0.94 | −8.35, +1.25 | 18.47 | Two pale patches south of a blurred dark bar |
| 1996 | +1.32, −2.94 | +1.39, −3.28 | 18.36 | Paired likely elevated caps, dark central shape |
| 2024 | +0.02, +0.94 | +0.09, +1.25 | 18.47 | Bright rectangles inside a dark boundary during the [restoration period](R1G_PILOTS.md) |

Each mark uses its corresponding end centroid as a reference. The similar separation in the last three rows cannot establish at-grade contact. None met the required two unambiguous contacts on either pier. In 1996 the possible tip was 3.25 m east and 26.51 m north of the apparent midpoint, near a separate pavement edge. I withheld the 1951 and 2024 tips. No independent historical exposure or verified caster could support a historical solar solution. These marks are unsuitable for translating the viewer.

### The tip depends on which surface casts it

For 1924 the new apparent midpoint lies (+4.59, +0.75) m from the inventory centroid. The narrow northern feature lies (+5.89, +29.85) m from that fixed centroid or (+1.30, +29.10) m from the apparent midpoint. The earlier R1D reading is (+2.72, +28.24) m. Differences in origin and feature choice are large relative to the [prior residuals](R1J_PILOTS.md). The [older registered scan line test](../P2_CPU_REVIEW.md) used a different portion of the shadow under its own registration. It cannot be substituted into this test.

I retained R1D's four separate column vectors and R1J's heights above local receiving surfaces. Take the componentwise median of column vector divided by effective height. Apply it to each model vertex after adding the difference between the local base and R1J's estimated receiver elevation, 0.31 or 0.325 m. For each case report the mean of projected vertices within 0.01 m of the north extreme. The approximation uses one effective receiving plane and has no established common exposure. It never uses the Arch to infer the sun. The Arch receiver location was sampled by R1J using the apparent tip, so even this challenge is exploratory.

| Height source | Projected northern edge of highest vertices, E/N m | New apparent minus prediction | Fixed-origin minus prediction | Furthest north over all vertices |
|---|---|---|---|---|
| 2017 | +2.39, +25.93 | −1.09, +3.16 | +3.50, +3.91 | +12.43, +27.96 |
| 2013–14 | +2.44, +26.79 | −1.14, +2.31 | +3.45, +3.06 | +12.48, +28.65 |

The highest vertices reach 29.6 m. The most northerly projected point lies farther east on the roof geometry. Matching the greatest north coordinate alone would confuse a roof edge with a narrow central feature. Both released and 1901 models and the raised southern groups produce the same extrema. There is no evidence to tune those supports from this shadow.

## Error and decision ledger

| ID | Test | Failure | Exposure | Evidence | Decision | Retest | Remaining need |
|---|---|---|---|---|---|---|---|
| M-BK01 | Inventory contact | Web closes the opening | Both surveys | 67 and five inset ground returns | Separate end controls | Verify open center in decoded cuts | Dimensioned plan |
| M-BK02 | West study pier | Deep ground conflict | Both | 2.32 and 2.42 m depth | Withhold registration | 1.5 m inset still gives 16 and six returns | Apron elevations |
| M-BK03 | East study pier | North edge conflict | Both | 1.90 and 2.03 m depth | Withhold registration | Four and two remain after 1.5 m inset | Same-date surface control |
| M-BK04 | Smaller ends | Zero can survive a bad placement | 2017 | 4 m south, no hits | Do not fit voids | Count four directions separately | Independent lower faces |
| M-BK05 | 35 ft alternative | Narrow form still intersects ground | 2017 | Four plus one inset | Retain diagnostic | Wider case yields 25 | Actual pier widths |
| M-BK06 | Image registration | Contact unclear on both ends | All four dates | 1951 shifts both 8 m west | Exclude as controls | Review enlarged images independently | Dated lower-corner ties |
| M-BK07 | Shadow | Wrong point can appear to match | 1924 | East roof edge extends north of apex | Keep unresolved | Preserve both predictions | Flight identity and caster |
| M-BK08 | Interaction | Profile blocked plan checkbox | First desktop build | Profile intercepted clicks | Request canvas positioning fix | Recheck clicks and narrow layout | Device verification |

## Browser buffers and control visibility

The [independent test](../../research/r1/thirteenth/brooklyn/view-plan.json) covers both surveys, all three plan modes, both profile axes, the four aerial years and a separate Library comparison. I served the private package on loopback and blocked nonlocal requests. The [packet check](../../research/r1/thirteenth/brooklyn/packet.py) replays the R1J source subset through an independent multiset comparison against the compact viewer. The [browser driver](../../research/r1/thirteenth/brooklyn/inspect_view.py) obtains 800 × 800 canvas buffers and separately tests which rendered element actually receives pointer events.

- [A](../../research/r1/thirteenth/brooklyn/browser-a.json) exposed a real failure. Clicking Survey dots timed out after 30 seconds at 1440 × 900. The elevation canvas inherited absolute positioning and covered the entire dialog. Keyboard activation allowed the native comparison to proceed. Element checks detected the profile atop the checkbox on four of four attempts. The first color detector also mistook antialiased text at y=30 for the highest piece of the model. Discard A's `visible_top_px` field. I excluded the top 100 rows containing labels in the next test. All actual geometry starts at y ≥ 130.
- [B](../../research/r1/thirteenth/brooklyn/browser-b.json) restored normal flow and all four clicks worked. The three desktop canvases now occupy distinct 439 px squares. At 390 × 844, after scrolling each target into view, all three 366 px squares, the axis selector and the checkbox received hits on their own centers. This was a desktop Chromium resize test. Physical touch targets, zoom and screen readers remain separate tests.
- The [R1M sampling protocol](../../research/r1/thirteenth/survey/design.json) uses the class 2 exterior ground median within 8 m and highest class 1 or 6 first return per 25 cm cell inside the inventory footprint. The packed 2017 and 2013–14 Arch sets match 3,535 and 1,216 ground hits within 10 m plus 988 and 350 thinned first returns. The cm-rounded 2017 western counts without margins are 191 for the study and 204 for the original, both two above the unrounded observations. All half-metre counts agree. The 2013–14 viewer grade is 42.96 m, 0.01 m lower than in the 6 m calculation. No physical sub-centimetre claim follows.
- The 72 m plan and image frames share the inventory envelope center. I sampled each decoded perimeter at 0.03 m intervals. Across twelve rendered perimeters, 16,638 of 16,648 sample centers were green. All were within two native pixels. Offsetting east four metres retained just 635 exact hits. The six plans yielded 13,708/13,708 center hits on cyan points clear of the green strokes by at least 0.27 m. Of all 14,253 possible center hits, 402 lacked the cyan color. The green lines are drawn over points near edges. A point hidden under a line is not a missing measurement.
- Aerial comparisons use bilinear resampling from the original WebPs and exclude a 0.5 m margin around the inventory line plus four outer columns. The unshifted absolute mean channel errors range from 0.51 to 0.75 on a 0–255 scale. Both ±4 px shifts exceed 2.25 in each year. The 1924 tip is in frame. The 1951 bar appears much farther west. This tests transfer only.
- I collapsed all triangles of each dated GLB to the chosen horizontal axis and height, and compared the polygon union to brown pixels away from the labels, dots and dashed height line. The 1901 Arch occupies 28.39 m east–west and 19.96 m north–south. The inventory spans 24.41 and 11.23 m. In the east view the portal shows through. The north view compresses both pillars into one elevation. The Arch's 27.8 m line is visible at all sampled dash centers. Its actual peak is 29.6 m. The minimum silhouette intersection over union is 0.99845 for the Arch and 0.99689 for the 1941 Library. Shifting by four metres reduces every comparison below 0.901. The first visible model row lies within 0.61 px of the projected top in all eight trials. All 108,898 first-return center samples coincide with cyan profile pixels. Overlapping sample marks cannot prove distinct point identity, so this supplements the independent packet comparison for the Arch.

### Final C · 93ea7ecb

The [C receipt](../../research/r1/thirteenth/brooklyn/browser-c.json) uses the revised horizontal fit around both the inventory and the mesh. B used inventory coordinates only. A first read of C with the older prescription gave 0.99626 overlap for the 2017 east Arch. Switching the independent projection to the new fit raised that reading to 0.99943. Both C captures produced identical hashes for all 30 saved PNGs. The eight profiles, six plans, two dot-free controls and four aerial buffers were inspected together with the desktop and phone views. The accuracy measures above hold for C. Both corrected builds returned no browser errors or blocked desktop checkbox clicks. The final legend identifies the fixed 1901 elevation, green-line obstruction and side-view disappearance of the opening.

**Library comparison added after B.** Taller points project near the drum, raising a question about the label. The 1941 mesh's highest vertices above 29.29 m enclose a 198.77 m² convex polygon centered on (28.57, −128.37). In the 2013–14 packet, 443 displayed first returns in that polygon have a median of 15.77 m and maximum of 15.86 m. In 2017, 1,383 give 15.71 and 15.81 m. A 1.5 m inset retains the same four statistics. This supports the localized conflict stated in C. The other high points in the elevation have different horizontal positions. This does not date the drum or establish its historical position. No replacement form is authorized.

## Replay

Run from the repository root with Python assertions enabled. The [receipt checker](../../research/r1/thirteenth/brooklyn/check.py) needs only the standard library. Full replay uses NumPy, OpenCV, laspy, lazrs, Shapely, SciPy, pyproj, Playwright, local Chromium and the private files shown below. No command acquires source data. Use a separate output directory outside the repository. The four JSON measurements reproduced byte for byte in an independent local replay. The 0.10 m section area is cross-checked against the box widths and pedestal overhangs in the generator.

```sh
d=research/r1/thirteenth/brooklyn
p=.venv/bin/python
s=/workspace/scratch
k=$s/r1l/c/pack
o=$s/r1m-brooklyn/replay
export PYTHONPATH=$s/r1h-atlas/lib
$p -B "$d/check.py"
$p -B "$d/bases.py" "$k" "$o"
$p -B "$d/cloud.py" "$s/r1j-pilots" "$k" "$o"
$p -B "$d/measure.py" "$k" "$o"
$p -B "$d/alternative.py" "$k" "$o"
for f in bases ends results alternative
do
    cmp "$d/$f.json" "$o/$f.json" || exit 1
done
$p -B "$d/packet.py" "$k" "$o" "$s/r1m/cloud"
$p -B "$d/inspect_view.py" "$s/r1m/c/pack" "$k" "$o" "$o/c"
```

Images remain private outside Git at `/workspace/scratch/r1m-brooklyn/`. The files named by year are first unmarked graticules. The `-read` suffix adds orange observations and green end controls. The `9306-*` and `4920-*` plans show low returns in cyan and class 2 in gray with inset conflicts in red. The thin outlined circles identify later returns. `a2/4920-ui.png` captures the original obstruction and `b/` contains the corrected screenshots, eight profile buffers, eight plan buffers and four aerials. The C captures are in `final/` and the identical first run with contact sheet in `c/`. Records do not convey permission to publish data, to certify a historical reconstruction, or to lift the deployment hold.
