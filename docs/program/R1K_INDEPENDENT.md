# R1K independent image transfer and scene review

**Keep registration withheld in all four areas.** Signed synthetic shifts were recoverable on the packaged grids. Across the actual 28-year interval, 4/100 regular patches passed the frozen image test and 0/27 probes on recent city curb linework passed. All four apparently strong patches include buildings, yards or shadows. No offset here was applied to a scene, historical asset or observation.

## Design and input identity

The [frozen design](../../research/r1/eleventh/independent/design.json), SHA-256 `02ffca4172d72f8df3679189fb2b2429d7b18847162dc6312db71b3f681a12b3`, preceded matching, visual inspection in this pass and access to other R1K point sets. Earlier studies of these areas and their imagery were already known. This is an independent method check on development data. No sealed test observations were created.

The [summary](../../research/r1/eleventh/independent/summary.json) pins the R1J private release scene JSON, 2024 and 1996 WebP bytes and R1I vector hashes for each area. Credit NYC Office of Technology and Innovation for the [1996 and 2024 aerials](R1B_TILES.md), CC BY 4.0. The private rasters were cropped, projected and previously packaged for review. The [OTI curbs](R1I_STREETS.md) use separate city terms. Their recent compilation cannot date an older edge. No new source requests, distribution, deployment or approval.

The [transfer code](../../research/r1/eleventh/independent/transfer.py) uses the read-only R1J images directly. Signed coordinates run right and up in the local scene grid, from 2024 to 1996. Sampling uses pixel centers with the top-left outer edge at zero. Longitude and latitude from the R1I curb file first pass through the scene CRS, EPSG 3857 for BX and BK or 32618 for MN and QN, then the stored extent-to-local-box mapping. These metre estimates inherit projection and image limitations. No geodetic correction is inferred.

Each home target has a five-by-five lattice at 16 m spacing. For each lattice point in reading order, the nearest clipped curb location within 20 m contributes an additional probe if at least 10 m from all previously selected curb probes. Some windows only reach the edge of the earlier curb query. In particular the southernmost BX curb vertex is at y −65.88 m, while the target lies at −94.65 m. The westernmost BK curb vertex is at x −107.11 m, east of the Arch target at −118.81 m. BX and MN lack enough sampled curb probes to meet the three-quadrant rule even in principle. The absence of geometry here says nothing about the existence of a street edge.

## What the correlation measures

1. Convert to grayscale, blur with sigma one pixel, and compute signed x and y Sobel gradients. Slide the 2024 patch over 1996 using a normalized two-channel dot product. Use a square search radius of approximately 5 m and a 10 m template half-width, rounded to pixels using mean pitch. Integer peaks only.
2. Require forward and reverse scores of at least 0.50 and a lead of 0.10 over the best peak at least 2 m away. Reject flat patches below 0.01 gradient RMS and boundary peaks. Require the reverse search from the proposed location to return within 1 m of origin. This avoids treating a single sharp peak as proof.
3. Repeat forward matching at 6 m half-width. Require an interior peak scoring at least 0.40 within 1 m of the larger-patch result. One rejection suffices. The retained rows include failed peaks for diagnosis. None should be substituted for a missing reading.
4. Broad transfer required passing curb probes in at least three quadrants per area and no more than 5% false positives on the displaced negative. Every area failed the first condition. Overlap between neighboring patches and shared imagery precludes independent statistical confidence claims.

| Site and per-probe record | Pixel pitch x / y in m | Grid passes | Curb passes | Home score | Home interpretation |
|---|---:|---:|---:|---:|---|
| [Charlotte](../../research/r1/eleventh/independent/charlotte_st.json) | 0.538 / 0.536 | 2/25 | 0/2 | 0.288 | Boundary peak, reverse error 5.10 m |
| [Eastern Parkway](../../research/r1/eleventh/independent/eastern_pkwy.json) | 0.649 / 0.647 | 0/25 | 0/8 | 0.387 | Cycle closed but both scores failed |
| [Union Square](../../research/r1/eleventh/independent/union_square.json) | 0.448 / 0.456 | 0/25 | 0/1 | 0.423 | Zero nominal shift without adequate correlation |
| [Astoria](../../research/r1/eleventh/independent/astoria_33_31.json) | 0.447 / 0.457 | 2/25 | 0/16 | 0.189 | Lead just 0.003, scale change moved peak 5.50 m |

### Controls and adverse cases

On each of the 127 points, tests shifted the same 2024 image by (+3,+4) and (−3,−4) pixels. All 254 integer peaks were exact and passed. For (+2.4,−1.6) pixels with bilinear interpolation, all 127 integer peaks were within 0.722 pixel. BK G02 failed both ambiguity checks, leaving 126 screened fractional passes. This bound describes a controlled image copy with stable texture. It does not bound the error of an old aerial mark.

Zero of 127 same-image translations 24 pixels east and zero of 127 distractors 90 m east in 1996 passed. A flat input failed the texture check. Periodic stripes reached score 1.0 with zero peak separation in score, correctly failing. Among actual year pairs 119 failed the forward score, 92 failed its ambiguity criterion, 33 peaked on the search edge, 40 failed cycle closure and 68 failed support consistency. These failure counts overlap.

### Visual counterexamples

Private [inspection sheets](../../research/r1/eleventh/independent/inspect_patches.py) use a nominal cross at the same grid position in both images. The 100 m views show different street tones and yard surfaces at Charlotte, changing shadow and traffic paint near the Arch, changing canopy and bright paving near Washington, and crossing stripes visible principally in the later Astoria frame. A uniform translation cannot restore missing content.

| Probe | Peak x, y in m | Score | Decision after looking at the pair |
|---|---:|---:|---|
| BX G15 | +0.538, −0.536 | 0.511 | Yard, path and house edge share the patch. No isolated ground mark. |
| BX G24 | 0, 0 | 0.597 | Strong roof and path lines remain. The roof tone and neighboring yard differ. |
| QN G11 | −3.578, −0.457 | 0.515 | A bright building margin borders deep shade. An exact curb correspondence is unclear. |
| QN G24 | −3.130, +2.283 | 0.682 | Long roof edges contribute substantial contrast. Adjacent curb C13 finds the same vector but its lead is only 0.030 and the smaller patch differs by 5.24 m. |

The two QN vectors differ by about 2.78 m. Neither supplies a scene displacement. The top-scoring curb in each area was also inspected. BX C01 lies amid varying path edges, BK C01 beside altered traffic markings with a boundary peak, MN C01 in substantially altered paving and QN C13 within shadow. A camera view, parcel date or third-party inventory cannot convert these into unchanged ground monuments.

## Secondary comparison with the manual readings

The [secondary plan](../../research/r1/eleventh/independent/manual-plan.json) followed the primary pass and preceded reading the manual results. It kept the same search and rejection rules. The [secondary receipt](../../research/r1/eleventh/independent/manual.json) compares both supplied point files using signed scene-grid metres. It includes all 58 submitted marks. BX11 and BX12 had no 1996 reading. BX04 and QN02 were too close to an edge for the primary support plus a full reverse search. Of the remaining 54, **one passed**. This is a deliberately stringent texture screen. A failed patch does not establish that a human located the wrong road.

BK04, the center of the teardrop basin, scored 0.692 with 0.417 separation from the next sufficiently distant peak. Its estimated displacement was (0, −0.647) m, 0.458 m from the manual (+0.325, −0.323) m vector. The 6 m and 10 m supports agreed. Both aerials show a similar oval edge tapering toward the north. The fill, tone and contrast differ substantially. This is a visual correspondence at a feature with some apparent persistence. Water, shadows, curved boundaries, construction changes and camera perspective prevent treating the center as a surveyed ground position. The manual reading radius is 4 m. The same source images and chosen center are shared, and the 1924 shape differs. No earlier coordinate was inferred.

## Independent camera challenge

The [first browser receipt](../../research/r1/eleventh/independent/jump-before.json) exposed a failure in the private `32d95ebc` build. The 3D action correctly targeted the 2024 mark, but the initial line of sight to MN01 at Fifth Avenue and East 18th Street hit the roof of `5zhs-2jue-776919-0` at rendered z 47.13 m. The target was hidden on both the 1996 and 1924 comparison. A correct camera target alone is insufficient.

The [angle test](../../research/r1/eleventh/independent/occlusion.py) used the existing R1J CPU ray and mesh decoder, ordinary unphased 3D assets and the 26 Dec 2026 filter. It used the same reference coordinates in every trial. All five looks preserve the bearing. The camera offset starts at (420, −940, 890) m, then divides its horizontal components by 2, 3, 4 or 5. The table measures a single ray to each reference, independent of image-match status. The [initial](../../research/r1/eleventh/independent/occlusion-before.json) and [revised](../../research/r1/eleventh/independent/occlusion.json) scene sweeps agreed.

| Horizontal divisor | Bronx blocked | Brooklyn blocked | Manhattan blocked | Queens blocked | Total blocked |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 14 | 0 | 16/58 |
| 2 | 0 | 1 | 9 | 0 | 10/58 |
| 3 | 0 | 0 | 4 | 0 | 4/58 |
| 4 | 0 | 0 | 0 | 0 | 0/58 |
| 5 | 0 | 0 | 0 | 0 | 0/58 |

At divisor 4, two of eight neighboring samples 1 m around MN10 still hit foreground geometry. At divisor 5 all 464 neighboring rays cleared. The revised camera uses (84, −188, 890) m. This numerical check is specific to these 58 positions and one massing date. It cannot guarantee visibility after orbiting or elsewhere in the scene.

### Browser evidence and decision log

The [desktop](../../research/r1/eleventh/independent/desktop.json) and [phone](../../research/r1/eleventh/independent/phone.json) runs used private HTML `aecdd0cde8304b0be65d9881eb5294efc28f3a600db7fa73dd58758dbc2799fc`, loopback-only Chromium 156.0.8078.79, 1440 × 900 and touch-emulated 390 × 844. Each run entered with an existing linked selection. The 1996 tests used BX02, BK04, MN01 and QN06 at 96 m span. The 1924 tests used the first mark per area at 56 m span, deliberately selecting unavailable matches. All 16 jumps showed the requested photo, retained the 2026-12-26 record date, cleared prior linked state and exposed the 2024 reference at canvas center. Target differences below 0.00001 m only measure numerical agreement within this application.

| ID | Site | Failure or hazard | Observation | Cause | Action | Retest | Limit |
|---|---|---|---|---|---|---|---|
| K01 | All | Synthetic success could be mistaken for real precision | 254 exact integer shifts but only 4 of 100 grid passes | The copies preserve all texture | Retain the real-image gate | No qualifying curb probes | Unknown true shift |
| K02 | Queens | Strong peak beside roof | C13 changed by 5.24 m under smaller support | Different features influence the patch | Reject by frozen criteria | G24 remains a patch hypothesis | No survey inference |
| K03 | Manhattan | Correct target hidden behind massing | Both MN01 jumps hit a roof | Shallow oblique sight line | Steeper angle only | New shots expose the street | Partial view elsewhere remains possible |
| K04 | All | Missing older readings could look marked | Earlier build showed a mint circle in the old pane | Reference drawn on both crops | Clear old overlay on missing readings | 8/8 sampled old overlays empty, reference retained | No claim about every sequence of rapid changes |
| K05 | All | Pan retained the mark caption | [Earlier pan receipt](../../research/r1/eleventh/independent/pan-before.json) retained 8/8 captions after moving 4.77–9.13 m | Internal state changed ahead of visible text | Clear the label as controls start | 8/8 updated on desktop | Touch panning not tested here |
| K06 | Phone | Narrow controls could obstruct comparison | Two crops and a study chooser share limited height | Stacked mobile dialog | Measure overflow and target reach | Four area switches, zero horizontal overflow, action bottom at y 738.78 on 844 px screen | One simulated device |

No console or page errors appeared. Contact sheets covered all 40 revised captures, including the 8 post-pan desktop shots, plus earlier blocked and transitional frames. In the corrected MN01 the street slopes through a gap between masses. The old BX01 crop remains blurred. Showing that area at a reference location does not create a 1924 correspondence. The browser sample tests navigation, status and obstruction. It does not independently audit the rest of the app.

## Offline replay

Run from the checkout root with Python assertions enabled. Dependencies used here were OpenCV 5.1.0, NumPy 2.3.5, Shapely 2.2.0, pyproj 3.8.0, SciPy 1.17.0 and Playwright with Chromium. The first command checks stored receipts without the private builds. Use a fresh private output directory. The earlier inputs remain read-only. The R1J QA modules supply the browser harness and camera helpers. Browser screenshot hashes can vary with rasterization.

```bash
d=research/r1/eleventh/independent
p=.venv/bin/python
r=/workspace/scratch/r1j/release/pack/review
c=/workspace/scratch/r1i-streets
app=/workspace/scratch/r1k/e/pack
out=/workspace/scratch/r1k-independent/replay
$p -B "$d/check.py"
$p -B "$d/transfer.py" "$r" "$c" "$out"
$p -B "$d/inspect_patches.py" "$r" "$c" "$out"
$p -B "$d/manual.py" "$r" "$c" "$out"
$p -B "$d/occlusion.py" "$app" > "$out/occlusion.json"
$p -B "$d/jump.py" "$app" "$out/desktop"
$p -B "$d/jump.py" "$app" "$out/phone" --mobile
cp "$out/desktop/jump.json" "$out/desktop.json"
cp "$out/phone/jump.json" "$out/phone.json"
$p -B "$d/check.py" "$out"
```

The original screen-offset and stale-caption failures are retained in the two older receipts. The current jump script requires the newer zoom, navigation and overlay contracts.
