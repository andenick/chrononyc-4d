# R1R independent ground check

**Keep the grade view in private review.** The earlier flight supports seven of nine observer positions. The two surveys agree within 7 cm at those seven. The Library plaza has a 31.5 cm discrepancy in a single 2 m window, and the result changes sharply under a half-metre displacement. Three camera eyes fall below the model base. No historical grade, entrance threshold, sightline, site access or release is approved.

![Independent ground medians on nine sightlines by survey, with school exclusions and the disputed Library window marked](../../research/r1/eighteenth/verification/profiles.png)

## Frozen trial and limits

The [protocol](../../research/r1/eighteenth/verification/design.json) preselected the original eight positions before receiving the new 2017 profiles. The [extension](../../research/r1/eighteenth/verification/extension.json) applied the same rules to bxWalk. The [2013–14 result](../../research/r1/eighteenth/verification/4920.json) was frozen at SHA-256 `63e91167ea1282f0dc3b1e2576bd7535a6d463684cc9d0eed59e6126df328346` before comparing the [2017 replay](../../research/r1/eighteenth/verification/9306.json) to the application. The holdout applies to the choice of R1R parameters. Earlier project work saw both surveys and shares these camera locations, projections and modern footprints.

* Read the original cached NOAA OCM GEOID18 EPT packets. The two linked results contain source URLs, digests and cache keys. The axis checks consumed 49 LAZ nodes plus six hierarchy files for 4920 and 68 plus five for 9306, with metadata for each flight. Traversal checked nodes intersecting native observer-to-aim bounding rectangles padded by 5 m, with node elevation bounds intersecting −10 to 120 m. Every required node was present and its point count agreed with the hierarchy. Class 2, finite, non-withheld samples only. Missing ground evidence still occurs in populated packets.
* Transform EPSG:6347 through longitude and latitude into the pinned scene rectangles, using EPSG:3857 for the pilots and EPSG:32618 elsewhere. Preserve NAVD88 metres (EPSG:5703) throughout. No flight-to-flight shift or vertical refit. The local PROJ transformation reports nominal 2 m accuracy for the NAD83(2011) to WGS84 operation. Its pipeline applies inverse GRS80 projection and angular conversion. That rating excludes scene registration, plan vintage and point classification error. Centimetre-level differences between sampled medians cannot establish centimetre-level location.
* Observer support requires at least six returns within 1.5 m, three occupied quadrants and p90 minus p10 at most 0.30 m. Secondary circles of 0.75 and 3 m and four shifts of 1 m along grid axes provide sensitivity checks only. Maximum supported shift spread was 0.080 m earlier and 0.115 m later. No substitution for a failed eye.
* Use complete 2 m windows ending at least 2 m before the horizontal aim. Along-axis intervals include the low edge and exclude the high edge. The middle strip extends 1 m on either side inclusive. The left and right strips cover the next 2 m each. Each strip requires four returns and the same 0.30 m spread limit. Preserve the unsampled remainder separately. No smoothing across gaps. Compare surveys at the same locations. Flag differences above 0.20 m for observer and segment medians, and above 0.30 m for terminal estimates and relative rise.
* The frozen terminal estimate uses supported centers in the last 8 m before the trimmed aim endpoint, with at least two required. The separate application check uses the last four eligible squares before the first target wall and takes the median of at least two supported ground medians. The two measures can differ. The nominal bxCorner terminal estimate is unavailable because the aim is well inside the footprint.

## What the surveys support

All grounds and terminal values below are NAVD88 metres. Parentheses give observer return counts. The model eye is the 2017 observer ground plus 1.65 m minus the model reference. Matched counts divide jointly supported centers by eligible squares after the footprint check. The last column gives the separate application terminal check in survey order. Digits preserve the calculation for replay.

| Station | 2013–14 ground | 2017 ground | Model eye | Matched | Terminal 4920 / 9306 |
|---|---:|---:|---:|---:|---:|
| bxFront | 28.84 (9) | 28.87 (60) | +1.47 | 20/27 | 28.445 / 28.445 |
| bxCorner | 26.42 (7) | 26.48 (60) | −0.92 | 11/14 | 26.955 / 26.980 |
| bxWalk | 28.53 (10) | 28.54 (49) | +1.14 | 5/9 | 28.460 / 28.455 |
| bkFront | 43.18 (12) | 43.22 (33) | −1.32 | 18/23 | 45.7725 / 46.330 |
| bkWing | unsupported (0) | 44.12 (38) | −0.42 | 23/26 | 44.8975 / 44.9325 |
| bankfront | unsupported (5) | 13.29 (50) | +1.96 | 5/13 | 12.860 / 12.915 |
| bankcorner | 13.27 (9) | 13.34 (66) | +2.01 | 8/18 | 13.035 / 13.075 |
| north31 | 12.59 (8) | 12.59 (17) | +1.71 | 6/8 | 12.510 / 12.4675 |
| south31 | 12.27 (12) | 12.27 (52) | +1.27 | 7/8 | 12.5625 / 12.5375 |

The [independent comparison](../../research/r1/eighteenth/verification/comparison.json) reproduced all nine 2017 eye support tests and all 152 center counts, support flags and available deciles to the application's rounding. Of 146 eligible squares, 144 qualified in 2017, 104 in 2013–14 and 103 in both. At those same along-axis positions each flank has 99 jointly supported comparisons with no difference above 20 cm. The full footprint exclusion applies to the center square. Flanks remain diagnostic.

Mapped center tags from the R1I municipal plan layers and supplementary R1Q layers yield 30/34 matched sidewalk centers (maximum absolute difference 0.125 m), 40/71 roadbed (0.145 m), 12/17 plaza (0.315 m) and 21/24 untagged (0.085 m). A center tag does not establish that a whole square is on one surface. The R1Q NYC OTI 2024 reference views show the park-to-school direction, Library plaza, street crossing to the Savings Bank and Astoria crossing. These overhead views cannot supply grade or permissions. Keep the playground and school observers virtual. The two Queens observers sit roughly 0.44 and 0.40 m from mapped curbs. A 1.5 m radius can sample multiple surfaces even when medians agree exactly.

A [secondary diagnostic](../../research/r1/eighteenth/verification/sensitivity.json) recomputed exterior 6 m ring medians. The 2013–14 to 2017 pairs were 28.99 → 29.05 at P.S. 61, 46.085 → 46.19 at the Library, 12.88 → 12.98 at the Savings Bank, 12.54 → 12.53 at 33-01 and 12.66 → 12.65 at 33-02. All five 2017 medians match model references. The Library ring and the plaza's approach grade differ substantially. Treat the ring as a reference for a level model only.

## Challenges and visual replay

**School corner.** [A](../../research/r1/eighteenth/verification/first.json) let the 28–30 m square pass because the sightline reaches the wall at 30.05723 m. Its off-axis corner intersects 0.06935 m² of footprint. The [independent rectangle test](../../research/r1/eighteenth/verification/walls.json) found zero in-footprint points among seven earlier and 24 later returns there. The geometric defect still invalidates that square. B excludes it, changes the 2017 terminal from 27.075 to 26.980 m, and reduces the jointly supported count by one. This is the only changed inclusion across all 152 squares.

**Library.** At 43 m the earlier center has four points exactly at the 0.300 m spread limit, median 46.015 m. The later center has 27 with spread 0.284 m, median 46.330 m. Both flanks fail support in both flights. At 41 m only the earlier flight qualifies. The terminal comparison therefore differs by 0.5575 m, or 0.315 m restricting it to jointly supported windows. The frozen relative rises are 2.5925 and 3.110 m. Moving the aperture forward by 0.5 m for diagnosis alone yields 46.345 and 46.360 m. This variation leaves a step edge, sampling and registration unresolved. Retain the original measurements and withhold any inference about construction or change.

I read all nine desktop chart captures in both private builds under `/workspace/scratch/r1r/{a,b}/grades`, plus the complete school corner and Library front screenshots in both. A had a line across the corner eye label and an index slider visibly displaced from the orange 9 m cursor in Queens. B separates the label, aligns the slider, distinguishes the 2017 and 2024 dates, adds the older observations as rings and labels both unsupported earlier eyes. The school corner now displays six exclusions. The Library focuses the 43 m discrepancy on the map and chart and retains the 2017 gaps at 13 and 41 m. The mass models still show exposed bases and artificial gaps. These are visible errors in spatial representation. The warnings remain necessary. This review covers saved desktop screenshots and numerical records only.

| Issue | Input | Expected | Observed | Cause or uncertainty | Action | Replay | Status |
|---|---|---|---|---|---|---|---|
| Corner | 29 m | Clear square | 0.06935 m² overlap | Centerline only | Exclude square | Six crosses in B | Fixed |
| Display | Eye and slider | Aligned labels | Strike and offset | Positioning | Align with graph | BX and QN charts | Fixed |
| Wing | Earlier circle | Six points | Zero, two at 3 m | Sparse returns | Keep null | B shows n=0 | Open |
| West bank | Earlier circle | Three quadrants | Five points in two | 3 m spread 0.37 m | Keep null | B shows n=5 | Open |
| Plaza | 43 m | Within 20 cm | 31.5 cm | Aperture sensitivity | Flag and hold | B focuses 43 m | Open |
| Bases | Three negative eyes | Continuous ground | Exposed underside | No terrain mesh | Retain failure | BX and BK screens | Open |
| Astoria | Curb position | Single surface | Radius crosses edge | Registration and mixing | Withhold curb grade | Both crossings | Open |

## Offline replay

Start at repository root with NumPy, Shapely 2, pyproj, laspy with lazrs, matplotlib and pytest. Seven checks run from the stored summaries alone. The initial synthetic suite failed to import the absent implementation. Three analytic checks now exercise boundaries, reversed slope, datum invariance, missing samples and flight/source mismatch. Four additional checks verify the locked inputs, all older values and nulls sent to B, the single A-to-B exclusion and the disputed window.

```sh
d=research/r1/eighteenth/verification
python -B -m pytest -q -p no:cacheprovider "$d/test_profile.py"
```

The full replay also needs the private R1P C scenes, R1I and R1Q plan caches and the EPT files plus receipt sidecars listed in the two survey results. Use the original scratch tree structure. A missing node means incomplete coverage. Never fill it with another flight.

```sh
cache=/workspace/scratch
out=$(mktemp -d)
for flight in 4920 9306
do
  python -B "$d/profile4920.py" "$cache" "$flight" "$out/$flight.json"
  cmp "$out/$flight.json" "$d/$flight.json"
done
python -B "$d/walls.py" "$cache" "$out/walls.json"
python -B "$d/compare.py" "$cache" "$out/first.json" first.json
python -B "$d/compare.py" "$cache" "$out/comparison.json"
for trial in walls first comparison
do
  cmp "$out/$trial.json" "$d/$trial.json"
done
MPLCONFIGDIR="$out/mpl" python -B "$d/plot.py" "$out/profiles.png"
```

The comparison reads the locked survey summaries and verifies the projection against the pinned scenes. PROJ library differences may change operation metadata. Review any discrepancy before reusing the result. Public delivery remains held.
