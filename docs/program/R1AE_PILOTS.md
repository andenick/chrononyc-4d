# R1AE · Four columns, two shelters and a divided tract

**Retain the Brooklyn hold and Bronx model dates.** Two photographs challenge the straight assembly. A 1915 property account distinguishes the corner tract from one of its financed parts. No measured pavilion plan or documented predecessor outline was recovered. [Design](../../research/r1/thirtyfirst/pilots/design.json) · [Additional geometric test](../../research/r1/thirtyfirst/pilots/columns.json) · [Receipts](../../research/r1/thirtyfirst/pilots/receipts.json) · [Open questions](../../research/r1/thirtyfirst/pilots/review.csv).

## What can be seen

1. Brooklyn Parks for 1896, printed 1897. [Frontispiece](https://archive.org/details/annualreportofde1896broo/page/n5) rotated clockwise shows four uncrowned shafts, an open polygonal shelter projected between the left pair and part of another at far right. [Page 32](https://archive.org/details/annualreportofde1896broo/page/n37) reports the Quadriga and bronze eagles still unfinished. Early summer is a forecast. [Page 29](https://archive.org/details/annualreportofde1896broo/page/n34) reports electric operation on both sides of Park Plaza, excepts the main entrance from the surrounding service description, and distinctly describes applications for switches near Union and track on east Plaza street between Douglass and Vanderbilt. It does not document completion of either application or confirm the legacy Eastern Parkway surface alignment. The names attest municipal usage only.
2. **Preferred private illustration** from the Municipal Club, [Brooklyn, the Home Borough, p.10](https://archive.org/details/brooklynhomeboro00muni/page/n13), file bk13, crop x411–1688 y343–1370. Caption “Prospect Park main entrance, published circa 1912. Four crowned columns, open shelters, a curved street edge and the raised reservoir background. Camera and construction dates unknown.” The volume carries 1912 catalog dating and 1911 statistics. Poles in the foreground do not identify service or wires. The [Maryland Monument view](https://archive.org/details/brooklynhomeboro00muni/page/n68) is a different setting. Do not transfer its path.
3. [McKim, Mead & White monograph I](https://archive.org/details/gri_33125006526145/page/n2), printed copyright 1915 despite catalog 1914. [Plate 20](https://archive.org/details/gri_33125006526145/page/n48), bottom image on the 2001 × 3000 receipt mk48, names the Eastern Parkway entrance. A faceted eave, tiled-looking shallow roof, finial, round shafts, low sunburst screens, urns with pointed leaves, steps and a small women's toilet sign at left by the gate are visible. A tree partly covers the right side. The top square shelter belongs to Coney Island Avenue. [Plate 21](https://archive.org/details/gri_33125006526145/page/n50) labels another pergola at 15th Street. Do not reflect the detail onto both sides, assign a restroom interior, species or accessibility, or treat the printed project range as an exposure date.

## Why a translated model still fails

The [measurements](../../research/r1/thirtyfirst/pilots/results.json) decode the six held GLB bases using R1Y. The upright centers are at 8.5, 19, 34 and 44.5 m along a 53 m straight line. For four collinear points the horizontal image cross ratio AC × BD / (AD × BC) survives ideal perspective. The model gives 1.2042 and equal spacing gives 1.3333. I estimated x at cap and pedestal separately in the rotated 3313 px 1896 scan and used the Municipal Club image as a secondary check. Brackets span 16 sign combinations, with no statistical confidence claim.

| View | Mark | Pixel stress | Ratio | Span | Model | Alternative | Decision |
|---|---|---|---|---|---|---|---|
| 1896 | Cap | ±6 | 1.487 | 1.464–1.511 | Outside | Equal outside | Reject straight fit |
| 1896 | Pedestal | ±12 | 1.482 | 1.439–1.530 | Outside | Equal outside | Same |
| Circa 1912 | Cap | ±6 | 1.361 | 1.306–1.426 | Outside | Equal inside | No unique fit |
| Circa 1912 | Base | ±12 | 1.365 | 1.260–1.505 | Outside | Equal inside | No unique fit |

Even the cap bands disagree across views. Curvature, unequal grades or heights, changed features, perspective on the base faces, retouching and distortion can violate the test. The two exploratory R1AB shelter marks are 83.96 m apart, leaving at least 15.48 m worst endpoint error under any rigid move of the modeled 53 m pair **if the marks correspond**. Western canopy still confounds identification. No new coordinates follow.

## Which Boston Road property?

* On June 12 1915 the [Record and Guide p.242](https://archive.org/details/realestaterecord95newy/page/n267), left at y1414, reports a **vacant** Charlotte tract, section 11 block 2966, west side 575 ft north of 170th, extending 111 ft 9 in north to Boston, then west and southwest 276 ft 3 in to Wilkins, east 100, north 25, east 100. This is consistent with a blank 1912 corner and the Charlotte dimension 111.76 in [R1AD](R1AD_PILOTS.md), within 0.01 ft numerically if the map uses decimal feet. That arithmetic is no measure of positional accuracy.
* [Page 246](https://archive.org/details/realestaterecord95newy/page/n271) right at y689–875 gives three mortgages aggregating $170,000. The smaller Charlotte corner description runs west 54 ft, north 107 ft 3 in, northeast 54 ft 3 in to Charlotte and south 111 ft 9 in, with a $55,000 building loan. [Page 247](https://archive.org/details/realestaterecord95newy/page/n272) top center gives a $40,000 building loan on a different description starting 701 ft 10 in from 170th along the Wilkins/Boston side. The arithmetic remainder is $75,000. Neither arithmetic nor dollar amounts prove which lot became 1500.
* [July 1 1916 p.10](https://archive.org/details/realestaterecord98newy/page/n15) repeats the **larger** southwest corner boundaries and $170,000 prior mortgage. Search-text leads in volume 97 line 357729 identify **1510** and three stores at the southwest corner. Volume 98 line 107386 associates 1506 with the 701 ft 10 in description. Both leads await page verification. The 1505 entry on block 2939 fails the block test.
* [March 19 1921 p.213](https://archive.org/details/realestaterecord108newy/page/n218) top left records extension of a $75,000 mortgage against 1500 on 2966 to March 1 1926. [Page 214](https://archive.org/details/realestaterecord108newy/page/n219) cites June 1915. Financial continuity is plausible. Without the mortgage descriptions tied to separate instruments and approved plans, do not equate tract, store address, current polygon and building.

In R1AD areas-c the 2026 selection overlays a blurred 1924 bend and a recessed 2024 roof. The matched 1924 filter withholds it. The Brooklyn pavilions remain disputed, with no orange overlay at either date. The Arch is visible above the main entrance and a scan seam crosses the lower 1924 view. Neither view supplies exposure time, contemporaneous ground grade, a surveyed track or surveyed pavilion centers.

## Replay

Run from checkout against the private caches. The checker compares 22 Bronx and Brooklyn hashes and states from the two R1AD reports and checks cached source digests. It does not automate caption reading. The 44 receipts include metadata, three initial proxy failures, a 500 for the Municipal Club OCR XML and a 500 for volume 96. Journal OCR was read in memory without saving text. The public-domain US print sources were examined for facts, with no grant on modern scans or further distribution. March 1921 and June 1915 are from the same periodical. No approvals or uploads.

```sh
d=research/r1/thirtyfirst/pilots
s=/workspace/scratch/r1ae-pilots
export PYTHONPATH=/workspace/scratch/r1h-atlas/lib:scripts:src PROJ_NETWORK=OFF
.venv/bin/python -B "$d/challenge.py" "$s" | cmp - "$d/results.json"
```

The optional retrieval scripts are separate. request.py accepts the cache and key=archive-path arguments or key=?catalog-query recorded in receipts.json. record.py accepts the cache followed by volume numbers. folio.py verifies the responding journal text hashes and prints selected legal descriptions and nearby print markers for local inspection.

## Independent visual and quantitative check of candidate A

**Signed by the storage review agent, 2026-12-27 UTC.** I inspected the two pilot views in QA/a, 390 px comparison in QA/more and the 36 winter diagnostics. The report hashes start 0d1cd3c5, 4fd19d0d and 9bbdd9bb respectively. Both files in QA/references matched the original bk13 and bronx213 digests. This checks the raw source leaves only. For any new illustration avoid personal names below the first line at 1500 Boston.

* At 25%, 50% and 75% the source on the left and modeled scene on the right meet on the same camera. At half width in Brooklyn the pale junction meets the snow-muted road, with the Library and Arch to its right. At 75% the Arch is sliced by the divider. Moving the grip reveals the footprint on the left. At 320 px the grip covers part of the bend when dragged right. The flight-time warning and 2026/2024 distinction are readable. A centered grip blocks local visual comparison right at the seam. Compare at more than one position.
* I measured decoded canvas RGB against normal and aerial PNGs separately at **every row** and across both sides except an eight CSS pixel guard each way. Nine split and three return frames matched with zero channel difference. Matrices matched normal. Desktop is 790 × 710, phone 320 × 264 and dense 780 × 736 backing pixels at DPR 2. The frozen central vertical interval is empty on the 264 px phone. The supplied test falls back to all rows there. Report that exception explicitly. The numeric canvas test excludes the DOM grip and labels.
* The 1996 and 2024 Brooklyn winter scenes are nearly indistinguishable in ordinary mode. The former source-only view has warmer pavement and a different plaza center. The white/black control isolates a large ground area, while blanking the surface leaves the Library, Arch and context over the grid. Turning fog or streets off leaves the pale cast. Turning snow off reveals the underlying surface, but even that fails 1996 across the whole region. The Bronx source exposes the roof beneath the solid modeled bend. No winter camera shows the 1915 party lines or dates the recess.

I reused the R1Z projected sample coordinates, independently interpolated luminance for every image and all years, then recomputed the two masks and correlation rankings. All 54 rows of two.csv (b4a3b1d0) reproduced to five decimals. BX adds 53,359 samples outside that CSV. The first four measurements use the whole projected population. The last three use the visibility mask. Results are descriptive and no years were selected to improve a score.

| Ordinary 2026 with | Requested | 1924 | 1951 | Aerial alone at requested year | Ordinary visible only | Visible wrong 1951 | Visible snow off |
|---|---|---|---|---|---|---|---|
| BK 2024 | −.21684 | −.24641 | .08520 | .95687 | −.08498 | .24352 | .92522 |
| BK 1996 | −.07860 | −.24845 | .09121 | .94242 | .05743 | .29628 | .91703 |
| BX 2024 | .56673 | .07891 | .08081 | .96174 | .93108 | .08647 | .93108 |

**Both Brooklyn ordinary scenes favor 1951** even under either mask. Snow off over all Brooklyn 1996 samples gives .11558 against .12902 for 1951. Visible and blank-based masks disagree on 2,614 and 2,626 samples out of 62,666 for 2024 and 1996. A shaded simulation remains unsuitable for recovering the acquisition year. Snow removal and relighting are diagnostic interventions only. The 1924 source is an independent wrong-year control here, with known scan defects. No historical or alignment approval follows. The frozen winter report at the time of this check contained 36 images. Additional wheel-pose captures began afterward. That separate holdout, physical devices and interaction recovery are outside this sign-off.

Replay with `.venv/bin/python -B "$d/screens.py"` using the same environment and private QA and scratch paths. The comparison reads saved data only.

### Appendix • Independent follow-up on the reserved pose

Storage agent reviewed the 24 BX and BKnew diagnostic JPEGs in `QA/winter` (report digest prefix c82dc881), then all 18 BX, BK96 and BKnew canvas PNGs and three midpoint screenshots in `QA/more` (d6dea890). The latter label BX 2026-10-05 with OTI 2024 and both Brooklyn views 2026-02-01 with OTI 1996, flight times unknown. BX is an autumn control. Brooklyn shows Central Park snow depth of 152 mm. The wheel step +173 at (357,392) changed only view-matrix element 14 by −23.572 m, widening the view of the Arch and Library at the same heading. Ground matrices matched between builds for each pose. All nine splits matched the left aerial and right simulation exactly in 790 × 710 RGB buffers outside an eight-pixel guard on each side. All three returns matched normal. This excludes the overlaid grip and captions.

On 67,186 projected BKnew samples the ordinary scene still favored 1951 (.07398) over 1996 (−.04791). This reversed on the aerial alone (.13167 vs .94129). Visible and blank-based masks both retained the ordinary failure, with 1996 scores .06185 and .05690 rising to .91750 and .86068 with snow disabled. The Bronx school and curved road remained legible on either side. BX 2024 beat all wrong-year, shift and flip controls on all three ordinary populations. Saved desktop observations only. Historical alignment, acquisition date and physical device behavior remain unverified.
