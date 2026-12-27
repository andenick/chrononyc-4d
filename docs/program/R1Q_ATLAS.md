# R1Q · Four street cameras with context

**All four stations clear the surrounding building footprints in the 2024 scene.** Grade, trees, objects on the street and historical access remain unresolved. Two 1905 reports give substantially different bank dimensions. Neither one warrants using the present L in a historical scene. This is private diagnostic evidence, with no approvals.

## Two different proposals at the corner

Columbia University Libraries' [1905 second-half index](https://rerecord.library.columbia.edu/volume.php?vol=ldpd_7031148_036) separates the dates and pages combined in note 14 of [LPC LP-1945](https://s-media.nyc.gov/agencies/lpc/lp/1945.pdf). I used OCR to locate the passages and checked the printed page headers, page numbers and both entries visually.

|Record and Guide, vol. 76|Scan position in 705 × 1100 px|Description|Implication|
|---|---|---|---|
|[No. 1960, October 7, p. 534](https://rerecord.library.columbia.edu/document.php?vollist=1&vol=ldpd_7031148_036&page=ldpd_7031148_036_00000576), “New Union Square Bank”|45,356–349,455|20 Union Square, Henry Bacon, 25 × 100 ft, one or two stories, marble facade, about $150,000, bank alone|An announcement of intended work for spring|
|[No. 1969, December 9, p. 938](https://rerecord.library.columbia.edu/document.php?vollist=1&vol=ldpd_7031148_036&page=ldpd_7031148_036_00000980), projected building 1686|365,282–672,310|20–22 Union Square, Henry Bacon, 52 × 125 ft, one and four stories, brick and stone, tile roof, $275,000, bank and apartments|Project number agrees with the LPC citation to NB 1686-1905|

October 7 covers pages 529–568. The quoted title is on 534. An initial trial at 538 failed. The literal bank-name search missed the October article, while architect and square searches recovered it. Additional 1909 Architectural Record OCR did not establish its form. The 1907 Bankers Magazine volume 75 hit supplied a name only and volume 74 OCR was unavailable. [Dated retrieval receipts](../../research/r1/seventeenth/atlas/sources.json) include the queries, raw hashes and failure. These pre-1931 US publications were used for private research. No scans or OCR are redistributed here.

Edge 14→13 of municipal footprint 170387 spans 15.5292 m. The printed widths are 7.6200 and 15.8496 m. Their differences from the present edge are +7.9092 and −0.3204 m respectively. I extended each reported depth along the direction of edge 9→8 starting at vertex 13 as a **hypothetical** sightline diagnostic. At eye height, the two end points project to columns 542.1 and 574.1 in the corner camera. Vertex 13 lies forward of the street line. The starting point, measurement convention and whether either width refers to the whole property are unresolved. A scope change, incomplete initial reporting and different inclusion of ancillary uses all remain plausible.

The [December 1905 drawing and May 1907 Wurts photograph](R1P_ATLAS.md) show four prominent columns on the left and five tall openings receding right. A lamp in the drawing cannot be confirmed in the photograph. Neighboring forms differ. A model with this order alone cannot validate the cornice silhouette, historical camera, or phase of the low rear. Preserve the predecessor and pre-extension holds.

## Independent camera tests

The [poses](../../research/r1/seventeenth/atlas/poses.json) and [criteria](../../research/r1/seventeenth/atlas/design.json) preceded inspection of the new renders. The two scene hashes in R1P C match the earlier R1O B inputs. I retained the two screened Queens stations from [R1P](R1P_ATLAS.md). For the bank I searched integer positions in local X 8–61 and Y −95 to −23, on mapped sidewalks inset 0.55 m, with 29–49 m nearest tested vertex distance and at most 47° total span. I favored a nearly normal front view and a separate view with a similar apparent width of both street segments. These are 2024 model checks. Aerial dates, historical publications and contemporary scene eligibility are distinct.

For each span I projected 101 interior points at eye height, half height and 10 cm below the roof using the 55° horizontal perspective, 720 × 480, 1.65 m eye. Every one of 1,515 points stayed in frame with no intercept before the face, testing every modern prism within 55 m, including other faces of the subject. No tested line was long enough to reach an omitted prism. Infinite-height blockers are conservative. This test does not count ground contacts, address plaques or doors.

|Pose|True heading|Sidewalk inset|Nearest mapped building|Expected horizontal columns at eye height|Eye-level row|
|---|---:|---:|---|---|---:|
|bankfront|119.25°|2.390 m|1090084 at 21.819 m|169–549 front|414|
|bankcorner|80.61°|1.195 m|1090084 at 7.900 m|141–312 front and 360–547 street segment|359|
|north31|14.00°|0.438 m|4008899 at 5.328 m|261–469, 33-01 BIN 4009053|316|
|south31|196.00°|0.404 m|4009053 at 6.340 m|255–475, 33-02 BIN 4008898|371|

All five widths exceed the predeclared 130 pixels. The 48 px between projected bank spans is occupied by intervening footprint edges. Both Queens headings look across the avenue. Keep the 31 Avenue faces separate from the 33 Street aliases and the rear elevation change documented in [R1M](R1M_ATLAS.md).

## Grade and object challenge

I used NOAA 4920 (2013–14) and 9306 (2017) [original cache records](../../research/r1/sixteenth/atlas/receipts.json). Compare their non-withheld returns with the EPSG:32618 scene only approximately. Horizontal flight coordinates are EPSG:6347, heights NAVD88. Medians use ground class 2 within 4 m. I counted non-ground classes 1 and 3–6 in 0.5 m radius tubes ending 1 m before the aim point, once horizontal from the eye and separately uphill toward the target. Counts are in flight order. All hits were unclassified. None identify a permanent structure.

|Pose|Grade medians m|Level hits|Aimed hits|2017 grade P10–P90 at 2 m|Nearest 2015 street-tree record to axis|
|---|---|---|---|---|---|
|bankfront|13.20 / 13.30|3 / 8|0 / 7|13.24–13.36|521707, 2.74 m|
|bankcorner|13.24 / 13.33|4 / 0|1 / 0|13.26–13.36|521707, 20.57 m|
|north31|12.64 / 12.62|0 / 4|1 / 3|12.52–12.65|259776, 6.98 m|
|south31|12.37 / 12.36|0 / 20|0 / 0|12.20–12.37|259776, 11.80 m|

The sole return within the first 3 m was on bankfront's early horizontal line, 1.136 m away. The western station has 1.32 m of 2017 class 2 interdecile spread in a 4 m circle. A [follow-up](../../research/r1/seventeenth/atlas/supplement.json) at 2 m reduces this to 0.12 m. The north31 1 m radius yields only six points, too few to estimate. Both Queens insets are smaller than the tube radius. Treat all physical station locations as provisional.

On the 2024 OTI plan both bank eyes fall along the park side of the road, the west view close to dark canopy and the corner view on lighter paving. The north31 eye falls under shadow and south31 is beside dark and red patches at the corner. No roof clearly contains any eye. Vehicles or furniture cannot be excluded. The [2015 census](R1G_ATLAS.md) screen uses living street-tree points at survey time and planar distance to each sightline. It excludes neither park canopy nor new trees. No dataset establishes unobstructed pedestrian access.

## Replay

Run `python research/r1/seventeenth/atlas/poses.py /workspace/scratch` with NumPy, Shapely 2.1+, pyproj and laspy with lazrs. The script uses pinned local caches only. Its first replay exposed a Python tuple versus JSON list mismatch in eye coordinates. Normalizing the tuple reproduced the same saved values. The [results](../../research/r1/seventeenth/atlas/results.json) record station grades, horizontal and vertical projections, blockers, nearest census point and source hashes. Flight coverage, datum limits and credits follow R1P. Credit NYC OTI for the aerials, CC BY 4.0, cropped for private comparison. Neither publication nor a model change is authorized.

### Frozen street-level detail challenge

I checked Wurts Bros., *Architecture*, May 1907, plate XLI, 2820 × 3808 pixels, source hash in the bankcorner result. In the uncropped coordinate system at about row 2450 the four shafts read left to right near x 480, 730, 1010, 1315 (about ±15 px). The rusticated corner changes tone and course direction near x 1600. Five street opening centers follow near x 1770, 1965, 2130, 2270, 2390 (about ±20 px). The opening on the left of those five has a conspicuous grid. The remaining four are much darker. At row 2900 the four bases remain distinct. A narrow object and a standing person obscure part of the street-side pavement. The front shaft intervals widen toward the corner and the far openings appear more tightly spaced. Shadow, cropping, perspective and uncertain true spacings forbid transferring these intervals to a model. The app should preserve the broad ordering of both planes, and must not present these features as observed at any other date.

## Build A · observed results

I reviewed all 28 sets at four dates, comparing street color, traced and clean aerials, false-colored IDs, packed depth and both desktop UI captures. Launcher SHA-256 was `b4750c75abf4d775be21182df6d31e77c1233175c640870dbf549f196a4d1c39`. [Independent checks](../../research/r1/seventeenth/atlas/render.py) verified all 140 file digests via their pinned sidecars, plus the poses and dates of the four new views. The [measurements](../../research/r1/seventeenth/atlas/render.json) replay with Pillow and `python research/r1/seventeenth/atlas/render.py /workspace/scratch/r1q/a`. Across the seven poses per epoch, the 28 clean aerials differ by 0.494–0.510 gray levels on average from bilinear crops of the supplied originals, versus at least 35.58 with either dimension reflected. This confirms image selection and orientation only. No live interaction or physical viewpoint has been verified by this screen review.

I sampled 101 interior *screen* positions along each projected test segment. All 3,939 admitted positions had the intended subject ID. All 2,121 withheld positions lacked it. There were 1,515 correct positive samples in 2024. Colors and IDs agree on the main visible masses. Raw depth exhibits the expected wrapping bands, separate from visible surface shading. The encoded center depths below measure camera-forward model depth only.

|View|2024 subject pixels|Center depth m|Main observed limitation|
|---|---:|---:|---|
|bankfront|149,334|30.074|West facade entirely plain. Lower edge nearly touches the frame.|
|bankcorner|123,795|40.522|West front left, street return right, and a narrow intervening step as expected. 1907 columns, openings, cornice and flag absent.|
|north31|54,153|20.108|Adjacent taller form immediately on right. The target's east return is no longer exposed.|
|south31|94,962|19.326|Dark south-side facade, lighter return to the right. No entrance detail or low rear separation.|

The street views do not establish those model surfaces at other dates. The bank is absent in 1924 and 1951, despite evidence of an earlier building on the site in both aerials. The camera rays continue through the held volume to 105 East 15 Street (1017789, front) and 32 Union Square (1080796, corner and control). These are context hits, never substitute addresses. The 1996 and 2024 bank silhouettes repeat even where aerial shadow and roof detail differ. The older bank control still clips the front and roof.

In Queens, 1924 omits 33-02 and its direct center hits nothing. At 33-01 the extra gold return in 1924 accounts for the increase to 67,007 subject pixels. The 1927 inventory year for neighboring 33-03 explains that *model* change. The 1924 north outline appears over pale roadway, and in 1951 its street-facing tip crosses a light band. Neither supports a dated facade registration. EYE 045 in 1951, 1996 and 2024 shows only gray walls from inside BIN 4009006 with an explicit block. Its center depth of 4.555 m also occurs in 1924 with the blocker removed. Depth alone cannot identify the building. EYE 225 consistently centers 33-01 across the avenue even when 33-02 fills the right side. Retain the warning.

**Actionable framing issue.** Both opening UI screenshots show correct labels, but all four new traced maps crop portions of their target. Under the existing eye-to-target midpoint rule, the following widths cover the bounding boxes with at least three metres on each edge. Keep map widths fixed across years for each pose and avoid introducing historical outlines to calculate them.

|Pose|A width m|Measured overflow m|Suggested minimum m|
|---|---:|---|---:|
|bankfront|106|11.47 east and 1.02 south|135|
|bankcorner|144|0.63 east|152|
|north31|94|5.81 north|121|
|south31|94|1.55 south|108|

The bank front caption “2024 envelope” describes the selected modern subject even in years when it is withheld. Prefer a year-aware note explaining why the earlier mass is unavailable. Preserve separate model and capture dates.

## Build B · Wurts comparison and neighbor removal

I inspected Wurts.jpg against the original plate, all seven 2024 paired model studies, and all 28 footprint overlays. The [offline comparison](../../research/r1/seventeenth/atlas/study.py) rechecked the base captures and all seven extra five-pass sets against launcher `0dc47cf7411a4e8354af59ce4ad417ea9bda144918200a1c2d75cadd1146a0e5`. All four study footprints now fit the aerial. Widths of 135, 152, 121 and 108 m match the earlier recommendations for bankfront, bankcorner, north31 and south31. All seven poses keep the same respective width across dates. The default active outlines clear all map boundaries by at least 3 m. Raw crop errors average 0.494–0.516 gray levels versus at least 38.18 under a single flip. Registration remains provisional.

### What the bank study actually shows

The UI identifies 2024, an estimated study and a 1907 publication with unknown camera. The color view has four distinct tapering shafts under capitals on the left and five recessed apertures on the right. The original control still crops both extremities. The Wurts print has more nearly vertical uprights, a broader colonnade relative to the street wall, conspicuous metalwork in the first side opening and finer detail above the capitals. Steps, lettering, joints and ornamental shapes are unresolved. The full-page reproduction is small alongside the model. A reversible crop of the plate's photographic field would make these differences easier to inspect while preserving credit.

I used the [frozen cross-section](../../research/r1/seventeenth/atlas/plate_design.json) at source row 2450, then sampled render rows 290, 300 and 310 where all shafts and openings were clear. I back-projected the forward-depth pixels into local coordinates and tested their distance to the programmed taper within 15 mm. This identifies candidate shaft pixels for this render only. The five dark runs on the street face were measured separately from the lit surrounds. The three scanlines agree on counts.

|Comparison|Outer shaft-center span|Outer aperture-center span|Ratio|
|---|---:|---:|---:|
|Wurts original photo, row 2450|835 px|620 px|1.347|
|Corner study, row 300|119.5 px|170 px|0.703|

The photo's manual pick bounds imply 1.220–1.491. Render rows range from 0.703 to 0.704. The modeled front is substantially tighter in this image. The frontal view has four visible shaft widths of 31, 31, 31 and 32 px at row 300. In the corner view they are 22, 22, 24 and **13 px**. Part of the last shaft merges with the corner pier. Its visible center spacing flattens where the photo keeps widening. Aperture spacing decreases toward the right in both views. A thin dark vertical line near column 348 around row 245 has the bank's ID and a forward depth of 40.970 m. The same effect near column 43 in the control suggests checking the interface between the first dark inset and its pier before interpreting it as detail.

Changing only the plan viewpoint can strongly alter this ratio. Projecting ideal shaft and bay axes at level without masking gives 0.746 at (24, −62), and 1.313 at (29, −55), with the same plan aim at vertex 9. The latter was screened after seeing the print. It is a suggestion for a separate sensitivity frame, with neither a verified public eye nor a matched photograph. Preserve the original control. Do not resize the architecture to chase one photo ratio. Measured depth changes above 50 mm affect 125,305 common front pixels and 63,019 corner pixels. The study changes the geometry but leaves the disputed rear mass unresolved.

### Queens isolation

|2024 pose|Context subject px|Isolated subject px|Finding|
|---|---:|---:|---|
|north31|54,153|67,007|12,854 return pixels replace 4009006. The isolated count matches the 1924 context count.|
|south31|94,962|94,962|Removing context leaves the subject unchanged.|
|EYE 045|0|194,538|Every newly visible pixel replaces 4009006. The observer remains inside that omitted volume.|
|EYE 225|160,320|160,320|The 33-01 center hit becomes background, even though 33-02 remains visible to the right.|

The experiment distinguishes a blocked sightline from a changed target. Isolation must not be read as 1924 physical evidence. [Results](../../research/r1/seventeenth/atlas/study.json) replay with `python research/r1/seventeenth/atlas/study.py /workspace/scratch/r1q/b`. No photo alignment, public release, grade, elevation detail or physical access is accepted.

## Builds C and D · height and angle challenge

I checked the ten Manhattan study sets across B, C and D, including all four 2024 D poses at 720 × 480, against their capture hashes and the unchanged original Wurts plate. D launcher SHA-256 is `27fc4908fe6c62cc7b814d96bf77c768d383034eefc09a085dc4e0058ecdeadb`. The added sensitivity view occurs only in 2024 among these captures. The UI capture Wurts.jpg pairs the original corner eye with the plate. The changed eye was assessed separately from its native frame.

**Opening height.** I revisited the 2820 × 3808 photo at the five earlier horizontal positions. The [manual vertical marks](../../research/r1/seventeenth/atlas/plate_heights.json) were picked after seeing these versions. For each opening I divided the apparent height from head to sill by the apparent height between parapet and pavement at that column. These are descriptive ratios. A ±20 px edge-reading envelope and the uncertain base in shadow make differences of a few percentage points inconclusive.

|Source or view|First to fifth height fractions|Mean absolute difference from photo|
|---|---|---:|
|Wurts XLI|.323, .316, .311, .309, .307|—|
|B corner|.443, .444, .444, .445, .438|12.94 percentage points|
|C and D corner|.319, .325, .326, .318, .322|1.05 points|
|D sensitivity|.322, .314, .318, .317, .289|0.74 points|

B exceeds even the upper reading bounds in all five bays. Both latest views are inside those bounds. The visible recess in the D corner reaches around Z 3.10–9.15 m, consistent with a 3.05 m modeled sill partly hiding the bottom. The **height correction is already present in C**. The old seam probe at x 348 from rows 200–279 has 75 dark pixels in B, 25 in C and zero in D. The first grille now reads distinctly. The far openings compress into very narrow slots in the sensitivity view. Repetition of an identical bar pattern across all five has insufficient photographic support.

**Camera and occlusion.** [Screening criteria](../../research/r1/seventeenth/atlas/terminal_design.json) allow fluting over 96–100% of the shaft radius plus the original ±15 mm numerical tolerance. The return measurement excludes the outer 4 cm near each jamb, so B differs slightly from the earlier color-only check. All four D poses show the following.

- **Front.** Shaft widths at row 300 are 31, 31, 31 and 32 px. Four bases, capitals, fluting and the cornice edge are legible. Neither entrance depth nor decorative style is validated.
- **Corner.** The near shaft grows from 13 to 18 visible pixels between B and C and stays at 18 in D. The outer shaft-to-aperture span ratio at row 300 moves from .701 to .719 and remains there. Some near-pier masking persists.
- **Sensitivity.** At (29, −55, 1.65) the shafts are 26, 27, 27 and 25 px wide. Their centers are spaced 51.5, 57 and 61 px apart. The outer span ratio reaches **1.270** at row 300 and **1.272** at 310, within the earlier photo envelope 1.220–1.491. At 290 the last opening has not started. Its visible dark interval at 300 is only three pixels. The wider front improves the column comparison while sacrificing side detail. Retain both views. This angle was chosen using the same photo, so this is a sensitivity result.
- **Original eye.** The near two side openings still run out of the top of frame, the fifth inset is obscured and the front remains outside the view. Reject any proportional reading from it.

The new station points at true bearing 90.73°, 0.71 m inside the sidewalk polygon, 4.90 m from BIN 1090084. All 606 analytical face probes clear neighboring prisms. The trace crosses shadow and traffic. Grade medians are 13.19 and 13.30 m in the two flights. The optical tubes contain 2 and 10 unclassified hits respectively. No physical access or unobstructed historical view follows. [Independent replay](../../research/r1/seventeenth/atlas/terminal.py) reproduced the [measurements](../../research/r1/seventeenth/atlas/terminal.json) using `python research/r1/seventeenth/atlas/terminal.py /workspace/scratch/r1q`. Keep reconstruction and release holds.
