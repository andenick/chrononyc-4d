# Nine terrain strips under independent review

**Use B for private inspection with terrain initially off.** Sharing corners reduces small gaps and improves the pooled 2017 test. It also increases the number of held errors over 20 cm from eight to nine. All nine are on the Brooklyn Public Library approach. The terrain patches stop short of buildings and can disagree at the same coordinates. They do not establish an entrance level, accessible path, historical surface or continuous neighborhood terrain.

![Strip coverage and absolute error for every earlier comparison at the nine observers](../../research/r1/nineteenth/verification/coverage.png)

## What was independent

The [design](../../research/r1/nineteenth/verification/design.json), SHA-256 `4244cf5063f3822232309debb35f7390445fb22eea4d96cabfd8377a18244960`, preceded inspection of either mesh or its code. The R1R analysts had seen both surveys. The 2013–14 flight is an external comparison for interpolation. The interleaved 2017 subset tests prediction within a survey already used to choose the sites, model zero and observer heights. Neither test supplies independent control over the horizontal datum. See [R1R](R1R_VALIDATION.md) for retrieval, projection limits and support decisions.

The verifier reads the SHA-pinned R1R class 2 arrays from NOAA OCM 9306 and the earlier NOAA OCM 4920 medians. It transforms local XY into each sightline's forward and left directions and intersects vertical rays with all candidate triangles. Each 2 m square has two triangles sharing its first-to-third corner diagonal. The test handles either winding and works in NAVD88 metres. It keeps a gap if neither face intersects and reports ambiguity if multiple hits differ by more than 1 mm. No held return landed on an ambiguous seam.

Both fits exclude class 2 observations where `floor(2 * local_easting) mod 5 = 0`. These are 0.5 m strips separated by 2 m training strips. **8,982 of 45,754** local ground returns were set aside. Of those, 2,252 distinct cloud rows intersect the nine nominal sightline strips, including 101 rows appearing in two Bronx corridors. The primary score counts the 2,353 observer and return combinations. Both candidates cover 2,304 of them. The 49 missing predictions remain missing. Training and test counts use half-open square intervals along both local axes.

All 429 admitted square training counts and A medians reproduced from training data. The verifier checked 1,716 B corner values independently against the published rule. At a vertex, directly touching neighbors belong to a component. An opposite diagonal enters it only through a present neighbor. Components spanning at most 150 mm take the rounded mean of their A heights. Larger spans retain original heights. This check does not independently reconstruct the municipal building inventory.

## Measured errors

[A observations](../../research/r1/nineteenth/verification/a.json), [B observations](../../research/r1/nineteenth/verification/b.json) and [paired results](../../research/r1/nineteenth/verification/paired.json) retain every station. Signed errors use predicted minus reference elevation. The tables give absolute errors in centimetres. Decimals preserve calculations without implying survey accuracy.

| Observer | Eligible squares rendered | Test hits / candidates | A p95 | B p95 | B maximum | A → B unequal shared edges |
|---|---:|---:|---:|---:|---:|---:|
| bxFront | 81/81 | 446/446 | 6.00 | 6.54 | 16.98 | 122 → 20 |
| bxCorner | 42/42 | 239/257 | 7.00 | 5.58 | 11.96 | 60 → 8 |
| bxWalk | 27/27 | 118/118 | 7.08 | 8.07 | 12.53 | 41 → 4 |
| bkFront | 63/69 | 252/281 | 16.00 | 16.19 | 40.50 | 85 → 17 |
| bkWing | 77/78 | 315/317 | 9.00 | 7.09 | 14.07 | 118 → 25 |
| bankfront | 39/39 | 267/267 | 8.00 | 6.20 | 10.19 | 55 → 4 |
| bankcorner | 54/54 | 452/452 | 6.00 | 4.59 | 14.20 | 82 → 0 |
| north31 | 22/24 | 77/77 | 7.00 | 6.48 | 8.90 | 29 → 0 |
| south31 | 24/24 | 138/138 | 9.50 | 9.00 | 15.48 | 35 → 4 |

For covered predictions, the median absolute error falls from **2.00 to 1.72 cm** and p95 from **8.00 to 6.72 cm**. Absolute error decreases at 1,332 observations, increases at 951 and remains unchanged at 21. Mean absolute error falls 0.48 cm. The combined result conceals p95 increases for bxFront, bxWalk and bkFront. Pooled B p95 values by area are 6.51 cm in the Bronx, 9.28 cm in Brooklyn, 5.52 cm in Manhattan and 7.95 cm in Queens.

At the Library, both versions exceed 20 cm for one center and one right sample in the 23 m row, two right samples at 41 m and four right samples at 43 m. B increases one right error at 19 m from 20.00 to 20.26 cm, slightly above the strict cutoff. The worst error remains **+40.5 cm** at the start of the 43 m row. The evidence leaves edge placement and sample mixing unresolved.

### Earlier-flight challenge

All 152 original axis rows were checked at the center and 2 m left and right. The six excluded school rows remain recorded. Each of the three strips has 146 eligible positions under the R1R center-footprint rule. A flank may still be empty. A separate aperture test takes 16 regularly spaced subcell midpoints and requires 12 predictions. All cells here yielded either 16 or zero.

| Against 2013–14 | Paired / eligible | A median abs | B median abs | A p95 | B p95 | B maximum |
|---|---:|---:|---:|---:|---:|---:|
| Center midpoint | 103/146 | 2.50 | 3.00 | 9.95 | 9.25 | 21.50 |
| Left midpoint | 99/146 | 3.00 | 2.85 | 10.00 | 10.74 | 13.50 |
| Right midpoint | 99/146 | 3.00 | 3.50 | 9.50 | 10.00 | 13.50 |
| Center aperture | 103/146 | 2.50 | 2.83 | 9.95 | 9.32 | 21.50 |
| Left aperture | 99/146 | 3.00 | 2.75 | 10.00 | 10.70 | 13.25 |
| Right aperture | 99/146 | 3.00 | 3.55 | 9.50 | 10.26 | 13.34 |
| Right minus left | 75/146 | 2.00 | 3.45 | 8.30 | 9.21 | 17.00 |

The older 43 m Library center median is 46.015 m. Both candidates yield 46.230 m, the one paired midpoint discrepancy over 20 cm. Its aperture comparison also fails. The R1R full 2017 median there was 46.330 m, 10 cm higher than the withheld fit. Full-survey 9306 medians overlap training data. The receipts provide these diagnostics separately. They cannot validate the interpolation.

All nine observer XY positions intersect the leading edge of a square. Seven earlier observer medians meet R1R support, with maximum discrepancy 8.5 cm for A and 8.0 cm for B. The earlier Library wing and Savings Bank front observers remain unsupported. Each observer has only two resolved probes out of four at ±1 m along grid axes. The largest available B range including the observer is 6.45 cm at the Library wing. The empty half behind the camera limits any inference.

## Continuity and limitations

The [secondary check](../../research/r1/nineteenth/verification/extension.json) followed inspection of A. Of 677 shared edges, 627 had unequal endpoint heights in A and 82 in B. Seventeen still have a maximum endpoint difference over 15 cm. The largest remains 85 cm at the Library. Even where two fitted strips overlap, they can disagree. At the 101 common Bronx observations, the median difference between two predictions for the same XY drops from 3.00 to 1.14 cm. The maximum drops from 13.00 to 10.16 cm. Preserve view identity with every surface. A merged ground model would need a new common grid and validation.

## Screen review and unresolved errors

Inspected all 36 desktop color frames as contact sheets for 2024-07-01 across A and B, with 9 observers × 2 building variants per candidate. The teal strips in B lose many of A's transverse slits. The school walk and Library wing show this most clearly. Neither version bridges the school corner to the facade. The Library approach remains broken across the width. Bank and Queens surfaces are small in the forward views, especially the bank front.

Checked the nine original B oblique charts at native size and [probed the fill colors](../../research/r1/nineteenth/verification/strips.json) of the two variants at every predicted triangle centroid, using a 3 × 3 pixel neighborhood. The projection follows the SVG viewBox and desktop CSS in `SurveyGround.ts` and `street-context.css`. The test compares broad center versus flank colors. It cannot distinguish two overlapping triangles of the same color or prove a working click target.

Both variants resolve 857 of 858 expected fills. The Library left cell at 41 m loses one centroid to the higher center cell at 43 m. Both projected triangles cover (956.74, 85.70) in the chart. The center draws last. Use the record list to inspect the lower cell. Eight of nine chart pairs are pixel-identical. At the school corner 3,302 pixels differ, mostly along edges, with all 84 interior probes passing in each version. The school front and walk diagrams also have visible wedges despite complete square coverage. A dark wedge can indicate a vertical break between adjacent cells. It does not always imply absent XY data.

| Case | Source | Expected | Observed | Interpretation | Decision | Replay | State |
|---|---|---|---|---|---|---|---|
| Library 43 m | 4920 | ≤20 cm | +21.5 cm | Center disputed | Preserve hold | B center and aperture | Open |
| Library 19 m | Reserved 9306 | ≤20 cm | 20.26 cm | B crosses cutoff | Keep current test partition | Right flank | Open |
| Step discontinuity | Adjacent vertices | Shared surface | Up to 85 cm | Height break | Keep explicit seams | Both fits | Open |
| School corner | 28–30 m | Wall clearance | Square omitted | R1R intersection | Preserve stop | Six missing rows | Expected |
| Overlapping strips | 101 Bronx rows | Shared XY elevation | Up to 10.16 cm in B | Observer dependence | Keep patches separate | Paired summary | Open |
| Chart | B Library | Visible flank | One covered centroid | Oblique overlap | Retain list selection | Both variants | Open |
| Earlier observers | 4920 | Nine checks | Seven usable | Sparse support | Keep nulls | Wing and bank front | Open |

## Offline replay

The first four analytic tests failed to collect before the verifier existed. All six tests now pass, including the shared-vertex oracle and locked numerical results. NumPy and pytest suffice for the stored checks. Full replay uses the retained R1R arrays and their input receipt. The chart checks also need Pillow and private B captures from the original desktop layout. The figure uses matplotlib. A text or layout revision can change the screenshot hashes.

```sh
d=research/r1/nineteenth/verification
out=$(mktemp -d)
python -B -m pytest -q -p no:cacheprovider "$d/test_surfaces.py"
for k in a b
do
  python -B "$d/evaluate_ground.py" /workspace/scratch/r1r/returns "$k" "$out/$k.json"
  cmp "$out/$k.json" "$d/$k.json"
done
python -B "$d/paired.py" /workspace/scratch/r1r/returns "$out/paired.json"
cmp "$out/paired.json" "$d/paired.json"
python -B "$d/strip_check.py" /workspace/scratch/r1s/b/terrain "$out/strips.json"
cmp "$out/strips.json" "$d/strips.json"
MPLCONFIGDIR="$out/mpl" python -B "$d/plot.py" "$out/coverage.png"
```

The assessment covers private data and saved desktop images. No historical approval, physical route recommendation or public release follows from it.
