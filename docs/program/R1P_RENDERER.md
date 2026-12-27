# R1P · Independent camera and depth review

**An encoded millimetre is a storage unit.** In the initial 103 station/date trials all object IDs agreed away from silhouette edges and every nonempty frame met the project's 50 mm depth test at the 95th percentile. The separate high-precision challenge failed in 58 of 76 nonempty frames. At a surface transition the two paths can report very different distances for the same building.

This is a private software test of isolated geometry. The outputs cannot verify a historic view, physical observer access, ground elevation, facade details or a photographer's position. The stepped 2017 roof alternatives have separate data and tests. No change to historical acceptance, community review or public delivery follows.

## Independent calculation

- [Test design](../../research/r1/sixteenth/verification/design.json) fixed the control records, input pins, primary thresholds and counterexamples before viewing the browser diagnostics. The first synthetic run stopped for the missing renderer. [Analytic tests](../../research/r1/sixteenth/verification/synthetic.py) now check metric perspective and plan scale, reversed winding, overlapping depths, a tilted plane, clipping, a hole through a roof, empty geometry and byte order. The [station checks](../../research/r1/sixteenth/verification/contract.json) supplement the [project agenda](../../research/r1/sixteenth/camera/design.json).
- The [source receipt](../../research/r1/sixteenth/verification/preflight.json) was produced before comparing the saved browser buffers. The checker loads R1O B compact scene hashes, checks the delivered diagnostic scenes against those rows and checks each GLB path and hash. The school uses 124 triangles, the Library 2,893 from its 1941 study. The prior checked accessor reader converts glTF vertices to east, north, up. Separate constrained Delaunay caps and wall triangles use packaged plan coordinates and dossier heights from zero for the Savings Bank and both Queens records. The school GLB top is 26.50 m against the dossier's 26.31 m. The supplied mesh is retained as the actual software input.
- [Camera reconstruction](../../research/r1/sixteenth/verification/camera.py) uses source bounds or the mean of the two individual Queens polygon centroids. R1L prescribed and alternative positions come from the earlier camera book in the source. The orbit radii and elevation angles give horizontal distance and upward displacement. The original matrix check rebuilds the inverse view, projection and quaternion-derived rotation, with a 0.001 m station threshold and 1e-8 matrix tolerance. It shares pose definitions with the viewer. It does not use returned matrices to cast rays.
- [A double-precision CPU pass](../../research/r1/sixteenth/verification/rays.py) casts through 720 × 480 pixel centers, using forward-axis distance and a 55° horizontal perspective or the declared orthographic width. Triangles are bounded in the image, intersected in camera space and tested from both sides. A ray with forward component one makes the first valid parameter the depth, including away from the optical axis. Near and far planes are 0.10 and 2,000 m. Zero means background. The checker verifies saved PNG hashes, decodes ID and rounded distance as big-endian 24-bit RGB and compares **all** pixels before any interior filtering.
- [Comparison](../../research/r1/sixteenth/verification/compare.py) scores the foreground where both implementations identify the same subject. The stable subset additionally requires a 3 × 3 neighborhood of one predicted ID with predicted depth spread at most one metre. The stricter test requires a stable 99th percentile ≤2 mm and maximum ≤10 mm. All primary scores use the original geometry and supplied camera. Repeated dates count separately when reporting software coverage. They are dependent tests. The app driver checked three stable outputs per mode. Only the saved representative image for each mode was available here.
- A station change can move a building outside the frustum while keeping the record eligible. I initially required one draw per eligible record. The Queens street cameras disproved that assumption. The revised check allows culling while requiring at least one draw per visible ID, then verifies the expected zero-support record directly in the mask. An excluded record and a visible record with zero projected area remain separate cases.

## Initial challenge

The Library is withheld on 1941-01-31 and admitted on 1941-02-01. The completed Savings Bank envelope includes a later rear extension, so the model remains absent through 1955. No substitute was constructed. All 27 deliberately withheld frames were empty. A blank study says nothing about vacancy. On the two Astoria pair bearings both subjects were tested together. Near the nominal 045° observer the northeast subject masks 10,556 of the southeast subject's 35,123 individually projected pixels in the CPU prediction. The real neighboring mass at that observer is excluded from this isolated test.

Of 11,301,776 common foreground samples in A, 3,486 differed by over 50 mm and 434 by over one metre. In the 10,423,238 stable samples, 1,236 still differed by over 50 mm, none by a metre. The largest stable discrepancy was 664 mm. The Library 330° orbit on 1941-02-01 and 1951-07-01 has a 50.909 m disagreement at pixel (320, 180), with the ray at 145.105 m and the browser at 94.196 m. Both identify the Library. A secondary search over neighboring predicted centers of the same ID found a value within 50 mm for 370 of the 434 metre-scale discrepancies. It left 64 unresolved. This does not replace the original sample.

In a [secondary precision experiment](../../research/r1/sixteenth/verification/sensitivity.json), I kept depth and camera fixed and tested rounding projected vertices to two reference grids on 24 distinct active pilot orbits. Across 3,346,413 stable samples, 659,509 exceeded 2 mm before rounding. The count fell to 749 at 1/16-pixel increments and rose to 661,571 at 1/256. This is evidence of sensitivity to raster precision in the tested environment. It does not identify a hardware rule, remove the remaining discrepancies or justify rounding the application geometry. Derivatives of a winning fragment cannot recover another surface behind the depth discontinuity.

## Wider framing and final results

[B](../../research/r1/sixteenth/verification/b.json) kept [A](../../research/r1/sixteenth/verification/a.json) intact. All [309 original PNGs](../../research/r1/sixteenth/verification/retained.json) matched by SHA-256 across color, ID and depth. The new run adds 2017-07-01 conventional meshes for both pilots and [wider views](../../research/r1/sixteenth/verification/wide.json) across all areas. The additional 54 stepped-roof cases are outside this check. Only the surveyRoof entry changed in the underlying scene files. The ordinary GLB inputs still matched. The 235 records yield 99 distinct combinations of geometry, pose and ID/depth hashes. There are 47 empty controls and 188 active frames. All 82 active wider views, including the new 126 m Queens plan, clear the frame boundary. In comparison, 90 of 106 active standard views touch an edge.

| B active views | Frames | Touch edge | Minimum mask IoU | ID errors | Maximum of depth p95, mm | Strict depth passes |
|---|---:|---:|---:|---:|---:|---:|
| P.S. 61 | 81 | 36 | 0.99961 | 1,455 | 20 | 6 |
| Central Library | 81 | 42 | 0.99953 | 1,269 | 23 | 0 |
| Savings Bank | 10 | 4 | 0.99976 | 64 | 8 | 4 |
| Astoria pair | 16 | 8 | 0.99865 | 144 | 7 | 12 |

The 2,932 ID differences all touch a predicted ID boundary, with zero interior errors in 17,199,340 stable samples. Neighborhoods at an image edge use the available viewport pixels only. Each frame met the 99% interior and 50 mm common-foreground p95 requirements. The maximum individual distance error remained 50.909 m. Among 19,767,528 agreed foreground samples, 8,794 exceeded 50 mm and 1,053 exceeded one metre. Of the latter, 273 had no nearby same-ID match within 50 mm. The strict depth challenge failed in 166 active frames. Its stable samples include 2,649 errors over 50 mm with maximum 685 mm. Discarding silhouette errors alone cannot guarantee precise depths.

The extended [48-orbit experiment](../../research/r1/sixteenth/verification/grids-b.json) had 786,829 stable discrepancies over 2 mm in 4,085,331 observations. The two sensitivity settings yielded 3,230 at 1/16 pixel and 790,084 at 1/256. No correction was applied. Use a mesh-ray query for a numerical distance, flag competing surfaces and edge pixels and retain the raw diagnostic image for viewing. The underlying geometry remains approximate.

**Station convention matters.** The declared subject-centered convergence test failed at the two Manhattan wide bearings on all six dates, including the four withheld dates. The maximum displacement of 1.292 mm exceeded 1 mm, as predicted before seeing B. With the app's fixed area-origin convergence, all 235 station differences are under 0.007 mm. Maximum matrix element error was 2.1 × 10⁻¹³. This distinguishes the geographic bearing reference from the consistency of the supplied transform. No eye or vertex was fitted to the buffers.

Every active frame in A and B detected a four-pixel shift in the observed ID map, reversed RGB packing for ID and distance, and a 250 mm bias with p95 at least 250 mm. All four areas rejected early admission, a wrong object code and a wrong path. These are simulated faults. The shift is applied to the ID mask only. Color images are checked for retention and integrity only.

## Decision log

| Case | Expected | Observed | Evidence | Likely cause | Action | Retest | Status |
|---|---|---|---|---|---|---|---|
| Queens street | Draw per admission | Off-frustum second mass | Individual support | Culling | Separate admission and sight | IDs and draw bounds | Resolved in checker |
| Pilot framing | Both envelopes contained | Original close views crop | A 64 active frames touch | Station distance | Retain close view and offer wide | B 82 active additions clear | Wide only |
| Library transition | Depth within 10 mm | 50.909 m maximum on common foreground | 330° pixel | Competing surfaces | Retain raw error and avoid metric inference | B repeated | Open |
| Stable interiors | p99 ≤2 mm and max ≤10 mm | 166 active B failures | Grid diagnostics | Raster precision sensitivity | Separate metric ray test | No fitted correction | Open |
| Manhattan bearing | ≤1 mm eye difference | 1.292 mm | Wide 245° and 315° | Convergence origin | State area reference | Under 0.007 mm at origin | Subject test fails |

## Reproduction

From the checkout use the project Python environment with NumPy, SciPy, pyproj, Shapely with constrained Delaunay support and OpenCV. The first two checks work without the private browser captures. For a full replay keep both staged packs and their original manifests, frame metadata and PNGs in the local scratch paths. Leave Python assertions enabled. The receipt check verifies that recorded failures remain visible.

```sh
d=research/r1/sixteenth/verification
s=/workspace/scratch
p=.venv/bin/python
"$p" -B "$d/synthetic.py"
"$p" -B "$d/check.py"
o="$s/r1p-verification/replay"
mkdir -p "$o"
root="$s/r1o/b/pack"
"$p" -B "$d/camera.py" "$root" "$o"
cmp "$o/preflight.json" "$d/preflight.json"
for v in a b; do
  "$p" -B "$d/compare.py" "$root" "$s/r1p/$v/frames" "$o/$v" "$v"
  "$p" -B "$d/grids.py" "$root" "$s/r1p/$v/frames" "$o/$v"
done
"$p" -B "$d/check.py" "$o" "$s/r1p"
```
