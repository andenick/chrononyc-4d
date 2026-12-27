# R1L independent perspective and obstruction checks

**Eight private inspection poses have an unobstructed target or a clear view through the Arch.** At the original test positions the Bank of the Metropolis and the northeast Astoria building vanish behind neighboring masses. Isolating the target restores them. Those are camera failures. The 1924 southeastern Astoria test, by contrast, stays empty even in isolation because construction-year uncertainty excludes its subject.

These results test projection, model visibility and record gating. None supplies a photograph match, verified sidewalk elevation or safe observation point. No reconstruction round, site visit, publication or acceptance follows from these tests.

## Method frozen before review

- The [method](../../research/r1/twelfth/independent/design.json) preceded footprint and visibility inspection. The [camera book](VISUAL_REVIEW.md) and [shot families](../../research/program/camera_plan.csv) define a horizontal field of 55°. Camera and target begin at z 1.65 m above an assumed level scene plane. The second pose leaves the camera fixed and raises the target to half the height of the modern model. This aim stays fixed across comparison dates.
- The [recipe probes](../../research/r1/twelfth/independent/recipes.json) use geodesic true bearings and radii relative to the center of the footprint envelope. Continuous WGS84 coordinates are mapped through each scene's native CRS and exact extent-to-box transform. [Measurements](../../research/r1/twelfth/independent/measures.json) retain the world coordinates, ground distance, nominal sight line and first model hit. No ellipsoid height, grade or dated access measurement exists for these poses. The scope excludes the unreconciled 1565 proxy.
- V-MN-02 supplies east and west stress directions. The two bank tests are analogues with modern subjects outside those historical reference years. V-QN-05 can refer to each footprint midpoint or their shared midpoint. Both interpretations are retained. In the shared version the southwest view hits the opposite building and the northeast observer lies inside BIN 4009006. The UI uses the per-building interpretation for its two explicit original tests.
- Surface screening used the [R1I clipped municipal overlays](R1I_STREETS.md) and [private 2024 aerials](R1B_TILES.md) from NYC OTI. Aerials are CC BY 4.0 and were cropped and projected. The municipal vectors have separate terms. The internal [review sheets](../../research/r1/twelfth/independent/surface.py) mark the eye and direction. The OTI planimetric compilation includes older material, and the R1I clipping boundary omits some surfaces. Sidewalk, plaza and curb proximity are indicators only.
- [First alternatives](../../research/r1/twelfth/independent/choices.json) were frozen after footprint review. The initial planning screen used the older 0.08 m plan lift and a 0.05 m near plane. The [wider candidates](../../research/r1/twelfth/independent/revisions.json) followed that screen. The retained measurements use the [street camera settings](../../research/r1/twelfth/street/design.json), a zero model base, near plane 0.10 m and far plane 2,000 m. All final views use a 3:2 aspect and a 960 × 640 backing buffer. The preliminary 120 × 80 estimates in measures.json use the unphased source meshes. The [full-resolution predictions](../../research/r1/twelfth/independent/predictions-c.json) use the applicable Arch and Library studies.
- [Eight selected poses](../../research/r1/twelfth/independent/poses.json) and [eight rejected controls](../../research/r1/twelfth/independent/rejected.json) precede the browser tests. The [render protocol](../../research/r1/twelfth/independent/render-plan.json) fixes the independent tolerances. App and checker share the pose choices and packaged inputs. Geometry extraction, rasterization, matrix reconstruction and visibility tests are separate implementations.

## Where the camera stands

Coordinates below are local scene metres. The last two percentages are predicted subject area in the full contemporary colorless silhouette, with surrounding masses included. The 1.65 m elevation is relative to the level comparison plane only.

| Site and BIN | Eye x, y | Aim x, y | Tilt aim z | Surface | Level | Tilt |
|---|---|---|---:|---|---:|---:|
| P.S. 61 · 2009865 | 61, 8 | 60, 57 | 13.25 | Sidewalk | 49.3% | 57.1% |
| Boston Road · 2010278 | −8, −14 | 3, −49 | 10.345 | Sidewalk | 33.0% | 47.5% |
| Arch · 3347227 | −105, −10 | −118.8063, −55.94095 | 14.8 | Plaza | 27.1% | 39.1% |
| Central Library · 3029665 | −34, −83 | 0, −114 | 14.65 | Sidewalk | 50.0% | 57.5% |
| Savings Bank · 1017788 | 36, −38 | 64.6, −45.9 | 9.34 | Sidewalk | 30.0% | 43.0% |
| Bank of the Metropolis · 1078701 | 6, 57 | −31.25, 94.34 | 30.355 | Sidewalk | 14.5% | 22.0% |
| SE Astoria · 4008898 | 17, 0.6 | 5.4375, −17.84865 | 5.43 | Sidewalk | 16.5% | 18.7% |
| NE Astoria · 4009053 | 4.5, −14 | 17.8539, 3.10045 | 3.855 | Sidewalk | 14.0% | 13.8% |

The wider positions expose more context. They do not promise whole-building framing. The Library wing reaches the left edge, the Boston Road upper edge can be clipped, and the 60.71 m tower cannot fit its full height in the selected close view. Each QN eye sits close to an opposite mass, with only 2.58 and 2.81 m of nearest footprint clearance. Vehicle lanes, tree canopy, poles, transit structures, curb ramps, sitework, private boundaries, railings and steps are not simulated. The 2024 overhead sheets show the school court between the eye and the school, heavy shade near the two bank sites and partial canopy around the Queens corner. No schoolyard or traffic-lane access is proposed.

## Error and decision ledger

| ID | Site | Concern | Evidence | Cause | Decision | Retest | Remaining limit |
|---|---|---|---|---|---|---|---|
| L01 | School | Original observer close to southern wall | Tilt fills all 614,400 pixels | Envelope midpoint and original radius | Retain as diagnostic, move recommended eye to mapped sidewalk | Tilt shows margin on four sides | Fences and entrance unmodeled |
| L02 | Boston Road | Limited surface evidence and clipped top | Original tilt fills frame | Camera near short frontage | Move across road and retarget | Tilt covers 47.5% | Curved bays unresolved |
| L03 | Arch | Eye-level ray should miss through passage | Both original and alternate center rays pass through | Pier envelope includes open space | Retain the level miss, inspect lintel separately | Tilt center hits masonry | Phase geometry schematic |
| L04 | Library | Original position practically against mass | Full frame at both aims | Envelope center is well behind portal | Move toward opposite edge of plaza | Entrance side and part of wings visible | Steps and blank front unverified |
| L05 | Savings Bank | Camera falls in roadway | Current OTI roadbed covers original point | Nominal offset ignores street width | Move to opposite sidewalk | Unobstructed | Rear addition withheld through 1955 |
| L06 | Metropolis | Target disappears in the original pose | Inside BIN 1016086, zero target pixels | Foreground neighbor encloses eye | Keep negative, inspect across park | Isolate reveals subject | Archive angle still partly obstructed |
| L07 | SE Astoria | Original center ray selects a different structure | 86,083 visible vs 393,577 isolated level pixels | End-on view with strong foreground occlusion | Aim at opposite short frontage | Direct hit and no lost silhouette | No door assertion |
| L08 | NE Astoria | Original eye lies in BIN 4009007 | Zero visible vs 401,376 isolated level pixels | Envelope pose intersects neighbor | Opposite sidewalk | Direct hit | Unverified grade and trees |

## Independent numeric test

The [CPU renderer](../../research/r1/twelfth/independent/project.py) clips triangles at the near plane, projects through an explicit right/up/forward basis and compares reciprocal depth at pixel centers. Both faces are eligible. [Dated model assembly](../../research/r1/twelfth/independent/models.py) checks actual private GLB hashes and decodes vertex and index buffers. It triangulates extruded polygons with holes independently of Three.js. The Arch uses the 1892 study on dedication day and the 1901 study in later probes. The Library uses the 1941 study after admission. There are no photographic pose solves or fitted parameters.

The controls cover 58 initially requested view/date combinations, 16 rejected recipe combinations and seven additional combinations for the 1905 and 1910 comparison years. Each has a contextual and an isolated mask. The 1905 Arch archive and reverse angles preserve the full target silhouette. The first 1910 tower archive angle projects 142,168 isolated pixels, of which only 59,328 survive in context. The center ray hits record 5zhs-2jue-387126-0. It and 5zhs-2jue-773128-0 conceal 53,921 and 28,919 pixels respectively. The source angle is a comparison, independent of any photographer's known station.

The [browser check](../../research/r1/twelfth/independent/validate.py) uses a loopback-only server and reads the native 960 × 640 canvas. It tests returned world and projection matrices on a 3 × 3 grid of world points at the intended aim range. It separately compares the thresholded rendered masks against CPU predictions at intersection over union of 0.99 or better, with exact empty agreement required. A half-metre lateral camera displacement and a four-pixel circular shift of each mask are negative controls. The camera perturbation exceeded the 1 px limit in all trials. The mask shift lowered overlap on all 126 nonuniform masks but only 106 fell below 0.99. A broad uniform façade can conceal a small translation under this area metric. Constant masks cannot detect it at all.

The [initial browser receipt](../../research/r1/twelfth/independent/first.json) for HTML `9f1decf7` passed 162/162 comparisons. Minimum overlap was 0.993852 on the 1910 archive angle. Maximum matrix discrepancy was below 0.000001 backing pixel. All pixel differences lay within one eight-connected edge pixel. This measures software consistency under the synthetic camera, with no corresponding physical accuracy bound. Of the 28 empty masks, 24 are withheld-date cases and four are fully obscured targets that reappear in isolation.

## Independent review after revisions

The [three sets of comparison coordinates](../../research/r1/twelfth/independent/witness.json) keep the main eye and tilt poses fixed. These are additional study angles. No camera was adjusted against the WebGL result. Each pass used Chromium 156.0.8078.79 at 1440 × 900 with a fixed native render buffer. All three returned zero browser errors.

| Build | Comparison pose changed | Mask result | Minimum IoU | Disagreement beyond 1 px |
|---|---|---:|---:|---:|
| [A · 9f1decf7](../../research/r1/twelfth/independent/first.json) | First trial | 162/162 | 0.993852 | 0 |
| [B · 4975077a](../../research/r1/twelfth/independent/b.json) | Tower | 162/162 | 0.992981 | 0 |
| [C · e2756157](../../research/r1/twelfth/independent/final.json) | Both Arch comparisons | 162/162 | 0.992981 | 0 |

- **Tower in B and C.** The [revised calculation](../../research/r1/twelfth/independent/predictions.json) moves the eye from (74.5, 98) on the mapped roadway to (80, 107) on the sidewalk and aims at (−21, 115, 29). The eye is 1.05 m from the roadbed and 4.72 m from the nearest included footprint. Of 139,918 projected pixels only 55,886 remain. The same foreground records block 53,520 and 30,512 pixels. Even with this move, 60.1% of the modeled tower stays hidden in the 1910 comparison. The visible strips at the sides and top do not establish its face, setbacks or a shared roofline.
- **Arch in C.** The new southwest and north eyes are (−143, −122) and (−130, 33), both aimed at (−118.806, −55.94, 13.5). Neither has verified ground coverage in the clipped street vectors. On the 2024 OTI overhead overlay, the previous southwest eye lies in traffic, the new one on a broad paved area. The north eye is near the fountain, with trees along the line of sight. The corresponding model omits these obstructions. The 1905 southwest and north CPU projections retain 113,469 and 57,940 pixels in both contextual and isolated tests. The southwest center ray hits the arch and the northern one passes through the opening. The framing exposes both crown and piers.
- **Color inspection.** I inspected the 81 B color frames by contact sheet, then all eight changed C frames and the two C Arch comparisons and the 1910 tower at native size. The other 73 PNGs are byte-identical. The school study exposes the central recess, while the Boston Road, bank and Queens blocks show mass and little façade information. The Library opening reads as a grid. The Queens northeast control is entirely gray. Shadows and diagonal shading bands are synthetic, and none of these frames confirms windows, doors, stone types, precise grade or original color.

The supplementary [color check](../../research/r1/twelfth/independent/color.py) compared both sides of each rendered mask after excluding a two-pixel rim. [B](../../research/r1/twelfth/independent/colors.json) had 15,251,136 warm target and 34,100,400 non-warm context pixels, all consistent with its palette. In [C](../../research/r1/twelfth/independent/colors-c.json) the B rule missed 23,224 target pixels across five Arch views after the introduction of a second tint. I retained the failures under `missed`. A supplemental test used the 1901 GLB primitive material IDs, projected independently with the rest of the scene occluding them. Excluding a two-pixel rim around material boundaries as well, all 20,861 bronze pixels had green and blue each more than 15 counts above red, and all 14,955,865 remaining core pixels had red above green above blue by more than four counts each. None of the 34,375,568 background core pixels had the warm tint. The cool test alone also matches much of the sky and background. It has meaning only inside an independently identified subject. The material split is a diagnostic added after observing C, separate from the preregistered masks.

### Optional forms

The [toggle test](../../research/r1/twelfth/independent/variants.py) projects the changed GLB or replacement foreground pieces using the packaged optional geometry and independently rasterized masks. Both [B](../../research/r1/twelfth/independent/variants.json) and [C](../../research/r1/twelfth/independent/variants-c.json) restored the original PNG byte for byte when the change was undone. Switching dates disabled the choice and cleared the revision. This checks controls and visibility. The proposed geometry remains subject to evidence review.

| C case | Pixels with channel change >8 | Predicted silhouette change | Revised IoU | Suppressed on |
|---|---:|---:|---:|---|
| Arch · 1905, raised groups | 20,114 | 949 | 0.997846 | 1892-10-21 |
| Tower · 2026, foreground roof split | 22,646 | 855 | 0.992588 | 1910-06-15 |

The raised blocks are visibly higher on the piers. The roof split changes a neighboring mass but leaves the tower substantially hidden. No figure anatomy, dated construction detail or historical roof profile was established.

## Replay and private images

From the repository root, `python research/r1/twelfth/independent/check.py` checks the three stored result sets using the standard library. Regeneration needs the R1K bundle, R1I vector clips, the matching R1L app, the local scientific Python environment and Chromium. These commands write only to a fresh private scratch destination.

```sh
d=research/r1/twelfth/independent
p=.venv/bin/python
k=/workspace/scratch/r1k/e/pack
v=/workspace/scratch/r1i-streets
app=/workspace/scratch/r1l/c/pack
o=/workspace/scratch/r1l-independent/replay
$p -B "$d/check.py"
$p -B "$d/poses.py" "$k" "$v" "$o"
$p -B "$d/project.py" "$k" "$v" "$o"
$p -B "$d/surface.py" "$k" "$o/surface"
$p -B "$d/models.py" "$k" "$o/masks" c
$p -B "$d/validate.py" "$app" "$o/masks" "$o/c" --version c --color
$p -B "$d/color.py" "$o/c" "$k" > "$o/colors-c.json"
$p -B "$d/variants.py" "$app" "$o/variants-c" c
$p -B "$d/check.py" "$o/c/result.json"
```

For A or B, match the package folder and version argument to `a` or `b` and use separate output paths. A recorded mask tests only. B used the single-color test without the final source-root argument to `color.py`. The check on a new browser result uses the stored supplementary color and revision receipts. Compare regenerated supplementary files separately.

The private image root is `/workspace/scratch/r1l-independent/`. Original browser masks are in `first/`, `b/` and `c/`. Native captures use `BIN-YYYY-MM-DD-view-color.png` in the latter two. CPU masks are in `masks/`, `masks-b/` and `masks-c/`. See `surface/arch-compare.jpg` for the two Arch observer pairs, `frame0.jpg` through `frame3.jpg` for the B contact sheets and `changed.jpg` for C differences. `variants/` and `variants-c/` hold before, after and reverted frames. These local files remain outside Git and public delivery.
