# R1Z • Three disputed pilot sites

All three remain open. The image evidence brackets a change on a school lot and rejects a shared Brooklyn translation. No dates, IDs, eligibility, geometry or rights have been promoted.

## Bronx • BIN 2117970

I inspected all 12 raw z18 windows and the three annotated strips in chronological order. The red interior tracks a long pale roof in 2018, exposed soil with a distinct perimeter in 2020 and painted play space in 2022 and 2024. The taller adjacent school BIN 2010273 remains visible in cyan. The separation is 9.046 m. Earlier 2017 returns in R1Y distinguish the lower roof. There is no visible reason here to remove the whole school.

|Control|Pixels|2018|2020|2022|2024|
|---|---:|---:|---:|---:|---:|
|2117970 pale %|4560|99.1|0.2|17.8|6.2|
|Adjacent school pale %|9259|97.6|91.3|94.5|45.6|
|West play area pale %|182|44.5|0|39.0|18.7|
|2117970 saturated %|4560|0|0|3.7|6.9|

Both buildings were inset one metre, with 61% of the school interior in frame. The yellow 6 m square 25 m west misses the school and also changes. Dark rectangular panels on the school in 2024 explain why a pale-pixel threshold alone would be unsafe. See frozen design for channel thresholds. Sample fractions in results divide whole pixel area by polygon area and can slightly exceed one at edges.

DOB ic3t-wcy2 job 201191575 on this BIN names PS 134X MINI lighting in 2014. Job 201202867 is a one-story DM filing on block 2965 lot 82 at 840 Jennings Street, prefiled and approved July 25 2019, fully permitted March 5 2020, no signoff or descriptive scope returned. The October 2019 excavation and sidewalk shed permits are ancillary. Current X134 schedules returned no matching demolition completion. The defensible bracket runs between the local exposures in the 2018 and 2020 mosaics. Neither exact exposure day nor physical removal day is resolved.

## Brooklyn • Offset test

The narrow end of the teardrop points northward in all four layers. Before overlay I picked the approximate dark sculpture core at (83,120) in each 256 px crop, from top left. Treat this as a repeated coarse pick with at least three pixels of reading uncertainty (about 1.36 m) plus unknown ortho error. The six-metre disks around Parks 70 and the trial nearly coincide. The red proxy disk falls in the tree belt and its yellow 20 m east control on the road. Distances to the pick are 0.81 m, 20.49 m and 40.35 m for Parks, proxy and east control. Translating the proxy centroid by the first three picks' median displacement (−20.204 east, +3.389 north) hits the repeated 2024 pick by construction of the coarse reading. Zero residual carries no precision claim. A sculpture point does not define the basin perimeter.

At BK02 narrow dark forms cast differently directed shadows across the plaza at all four dates. Several lie south of the cyan support centers. The magenta translated line misses those forms too. Never identify a base from a shadow tip. Test the six actual GLB ground sections west to east against present mapped roads. Original base 5 alone overlaps 4.006 m². Translated bases 1 and 5 overlap 5.704 and 7.661 m². The first R1I street extract truncated the western search, so I repeated road and curb checks with complete bounding queries. Ignore sparse sidewalk coverage. Using the R1Y NOAA 9306 procedure, zero first returns above local ground plus four metres occur at original outer interiors (293, 282 samples) or displaced ones (292, 287). No relevant packet missing. The inner four have only 5–8 occupied metre cells, below the ten-cell threshold. The shift fails transfer.

LP-00901 Prospect Park is designated November 25 1975. The returned scenic polygon gives zero area on these test supports and disks. A different legal site or a boundary issue remains possible. Three bounded structure queries returned empty lists. Neither Four Eagles point 289 nor these inventories establish six surveyed bases.

|Site|Test|Observation|Countercheck|Issue|Action|Next evidence|State|
|---|---|---|---|---|---|---|---|
|BX01|Removal|Roof disappears|Adjacent roof stays|Missing closeout|Keep bracket|School completion plan|Open|
|BK01|Center|Westward offset|East control on road|Point role|Keep proxy held|Basin survey|Open|
|BK02|Transfer|More road overlap|No high returns|Small bases|Reject shift|Measured plan|Open|

## Replay

Use repository Python with R1Y dependencies, existing private caches and original responses. Run from repository root. Missing raw layers require separately authorized retrieval. The acquisition scripts expose the exact requests. Civic responses can change. No private images are committed.

```sh
export PYTHONPATH=/workspace/scratch/r1h-atlas/lib:scripts:src PROJ_NETWORK=OFF
d=research/r1/twentysixth/pilots
base=/workspace/scratch
s=$base/r1z-pilots
pack=$base/r1x/viewer/pack
python -B "$d/collect.py" "$pack" "$base" "$s"
python -B "$d/check.py" "$pack" "$base" "$s"
cmp "$s/results.json" "$d/results.json"
```

See epochs.json for source URLs and hashes. The four Bronx crops match R1B. Two 2024 tiles were read twice due to a separate earlier cache index. Their hashes agree. The frozen scene projection is retained without fitting. civic.json records municipal query results by digest. The three JPEG strips are inspection aids only.

The replay also verifies the selected municipal records in findings.json. Existing heights on the 2014 lighting and 2019 demolition filings disagree (11 and 15) despite matching BIN and lot. I did not adopt either for a mesh. The wider planimetry checks used 58 curb rows and 26 roadbeds, both within the 120-row limit. Area overlap is a conflict screen against the published snapshot, with no correction for registration or road reconfiguration.

## Independent challenge of the private pilot display

Scope is the five prior and 21 A pilot JPEGs under `/workspace/scratch/r1z/{prior,a}/pilot`, plus six B comparison JPEGs under `b/capture`. All inspected image hashes matched the corresponding reports. SHA-256 prefixes for report.json are 3b3e055b, fb0ec357 and e359d56b respectively. These are comparisons of saved renders, with no new browser action. See [prior scores](../../research/r1/twentysixth/prior.csv) and [A scores](../../research/r1/twentysixth/a.csv).

The prior fallback visibly puts the curved road and dense building rows on opposite sides from the expected projection. A puts the 1924 road bend back by the curved building and labels the image as an unaligned PNG 53 years earlier than the 1977 clock. The prior missing image gives a nearly black plane. A gives an unobscured grid with an unavailable and retry message. Off and low show the grid, while the separate shadow study shows a light surface. The red and white school differs between the prior and A 1940 captures. Model loading can vary independently of the background.

A shows the year offsets for 1940 over 1951, 1977 over 1951 and 1856 and 1892 over 1924. That last ground image contains an Arch-shaped shadow even without the modeled Arch. Historic viewer dates can expose later objects through imagery alone. In the shot named BK1996 the clock remains 2026 and the chosen aerial is 1996. In BK2026 the clock is 2026 with the 2024 aerial. Tall foreground structures, muted ground under snow and a broad dark facade are conspicuous in both. Full-field brightness correlations are negative and **both failures stand**. A visual inspection cannot apportion causality between structures, surface treatment and image content.

### Local contrast challenge

I retained the exact projection, sampling window, source transform and alternatives of `scripts/r1z_ground.py` and changed the statistic. For each sampled point use its east and south partners six pixels away on the 1024 grid if retained. Compare signs of the two bilinearly sampled grayscale differences, observed and expected. Average their products with ties contributing zero, combining both directions. This needs no model mask. Reproduce the pairs by joining rounded integer coordinates `(2048*u,2048*v)` to offsets (12,0) and (0,12). I used the A full assets for both series. This test shares camera, terrain and source assumptions and was designed after seeing the failed brightness test.

|Capture|Pairs|Fixed|Vertical flip|Best 20 px shift|Best wrong year|
|---|---:|---:|---:|---:|---:|
|Prior fallback|104765|−0.00297|0.82319|0.01133|0.01777|
|A fallback|104765|0.83147|−0.00356|0.01299|0.02109|
|A BK1941|123628|0.41455|0.00539|0.03891|0.05771|
|A BK1961|123628|0.34577|0.00368|0.02997|0.05174|
|A BK2026|123628|0.21845|0.00751|0.00798|0.05182|
|A BK1996|123628|0.24654|0.00894|0.01835|0.06589|

The fixed source wins in all 15 single-image A cases, including the comparison-only frame. The other three prior single-image cases also prefer the fixed source. The signs indicate surviving detail at the predicted orientation even in Brooklyn's weak scenes. They cannot certify registration, geometry or chronology. Pairs share pixels. The number of pairs is not an independent sample size.

**Lens coverage gap.** Of 53,359 retained positions in A, 24,490 use the comparison side of the 50% split. The loupe follows comparison-only with the slider still at zero. Its closest tested position is 0.23306 UV units from (0,0.5), outside radius 0.19. The reported loupe score therefore checks only the primary. Repeat at 50% for 24,116 potential comparison samples in this same camera, derive the center from the recorded uniform and test inside and outside separately with a margin around the seam. A label alone cannot verify a lens. The split seam is visibly blue in A.

### B withheld comparison

For BX01, BK01 and BK02 the four labeled panels in each clean and held view agree exactly with the R1Y revised captures after JPEG decoding and cropping at the B panel rectangles. All 24 RGB comparisons had zero differing pixels. The 1996 roof and 2024 courts remain clear in the Bronx. The B text describes the intervening 2018–22 observations, which are outside these four panels. The fountain cue remains west of the square. The caption's roughly 9 m outside the edge uses a different origin than the centroid distance. The columns box still spans paths and thin shadows and the record retains the disputed designation warning. The 2017 support test is summarized in text. The display does not expose six individual surveyed placements.

### Centered lens C and paired ground B

I checked all 23 stored image digests, both index digests and the images themselves. Private reports under `r1z/lens/pilot` and `r1z/paired/pilot` have SHA-256 prefixes 4e983d11 and 485aa597. The C split and circle now clearly show both epochs. At a common slider value of 0.5 the split follows a straight ground line and the circle projects as an ellipse behind the school. The [four region scores](../../research/r1/twentysixth/lens.csv) all favor the designated year after excluding a 0.012 UV seam margin. The split retains 27,277 primary and 22,948 comparison samples. The lens retains 26,924 and 21,674. Its interior remains the weakest at 0.43488 versus 0.14920 for the best wrong image.

A separate check compares split and lens JPEG brightness at identical projected positions, retaining points outside both seam margins. Differences above 12 levels occur at 6,969 of 11,189 positions switching from primary to comparison and 8,752 of 12,307 switching the other way. None of the 13,391 common primary positions differ that much. Among 8,721 common comparison positions, 435 exceed 12. All 435 lie in screenshot columns 704–774 and rows 293–342. Direct inspection shows a high-rise and small houses in the lens frame where the split frame lacks those meshes. Aerial readiness and four animation frames do not guarantee stable neighboring tiles. Lock or await a stable mesh inventory before interpreting a changed pixel as a ground change.

**Winter confound.** The [paired check](../../research/r1/twentysixth/paired.csv) keeps positions changing by more than 12 levels when the aerial is removed and by at most five when repeated. All three earlier controls pass. Both 2026 winter views still fail (−0.08725 for 2024 and 0.05214 for 1996), although the same images pass on June 24 (0.88757 and 0.89377). The 2026 scene appears washed out over the park but visibly darker along roads in winter. Building occlusion alone cannot explain that contrast.

Central Park station USW00094728 on February 1 gives 152 mm depth, with synthesis flag zero, versus zero depth June 24. These are scene dates, unrelated to the flight weather. SeasonalWeatherEngine caps the snow input at depth divided by 120 mm. MapLayerEngine mixes pale snow into the ground by `0.88 × snowCover × (1 − 0.42 × wRoad)` before solar shading. The red street mask in the tested projection ranges from 25/255 to 220/255. At full snow the original pre-snow color weight therefore ranges from about 16% off-road to 44% on-road. This illustrates road clearing without a local observation.

I sampled the red PNG channel without gamma conversion at source coordinates (u × width − 0.5, v × height − 0.5), using bilinear interpolation and the same retained positions as the paired check. Its correlations with displayed intensity are −0.9384 and −0.9201 in winter versus +0.2909 and +0.2119 in summer for 2024 and 1996. On 34,366 positions common to all four selections, the displayed 2024 minus 1996 difference still correlates with the corresponding original image difference at 0.7220 in winter and 0.8608 in summer. Mean absolute displayed differences across images fall from 17.74 to 1.96 levels at road weight below 0.10 and from 19.85 to 5.74 above 0.85. The high cutoff was lowered from 0.90 after finding no samples there. These descriptive checks support strong suppression of aerial detail by the road-dependent snow simulation. A date switch also changes lighting. A same-clock test toggling only the snow contribution is the stronger causal check.
