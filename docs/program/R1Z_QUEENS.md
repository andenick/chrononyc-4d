# R1Z · Two roof levels and two competing addresses

**Keep all three Astoria predecessors withheld.** Q12 had a tall stepped surface by the 2014 acquisition. The lower level fits the present city height field much better than the median does. On 37 Street, two government record systems disagree about which of two lots goes with 31-36 and 31-38. Both Q16 comparisons deserve equal visibility.

The [design](../../research/r1/twentysixth/queens/design.json) froze the sites, negative controls, perturbations and tests before measuring either new airborne sample. Prior knowledge includes [R1Y](R1Y_QUEENS.md) imagery and DOB dates. Q12, Q14 and Q16 mean the Queens records in that ledger. The [R1X eligibility audit](../../research/r1/twentyfourth/verification/revised.csv) admits the current Q12 proxy from 2011 and the three current 37 Street outlines on the snapshot date only. This study supplies no more precise start or end date for those polygons.

## The 37 Street assignment changes with the source

I joined [ACRIS legals](https://data.cityofnewyork.us/d/8h5j-fqxa) to [document metadata](https://data.cityofnewyork.us/d/bnx9-e6tj) by document ID. The Queens block 649 declaration CDEC **2010123001046001** dated September 20, 2010 and MAPS **2010123001046002** dated December 21, 2010 were recorded February 3, 2011. Both [indexes](../../research/r1/twentysixth/queens/addresses.csv) give the same three pairings. They belong to one filing sequence. This is index evidence only. I have not inspected the map sheet, door numbers or unit exhibits.

I intersected each shape, without its address label, with current [DOF Digital Tax Map](https://data.cityofnewyork.us/d/i38t-6if2) polygons. All three have a condominium flag and effective tax year 2010–11. The last column joins the winning current outline by BIN to [city address points](https://data.cityofnewyork.us/d/uf93-f8nk).

|Lot|Number in both indexes|Current BIN with majority area on lot|Share of that BIN's footprint|Number by address point|
|---|---|---|---:|---|
|55|31-34|4538649|100.00%|31-34|
|56|31-36|4538648|94.71%|31-38|
|157|31-38|4538650|98.09%|31-36|

The [intersection ledger](../../research/r1/twentysixth/queens/parcels.csv) agrees with current OTI physical lot fields. The common billing BBL 4006497501 cannot distinguish them. The six-lot query found neither a separate geometry for that billing number nor a current lot 57. The bounded PLUTO change query for year, area, building count and floors returned zero rows. These are limited negatives. The legal index records carry a July 31, 2015 good-through date. A numbering change, differing identification conventions and a transposition remain possible. Reject automatic relabeling. Seek the recorded numbered plan and a pre-development lot survey.

Q14 (former 4009868, lot 57) lies 97.11% within today's 157. Q16 (former 4009867) splits 56.32% / 43.68% between lots 55 / 56. In the footprint test Q16 overlaps 4538649 by 63.72 m² and 4538648 by 59.86 m². [Shifting](../../research/r1/twentysixth/queens/shift.csv) only the old polygon 0.50 m perpendicular to the shared edge toward the southwest changes this to 55.67 / 67.91 m². The opposite shift gives 71.76 / 51.80. This demonstrates sensitivity, without estimating registration error or choosing a correction.

For Q12, AGMT indexes 2007110900604003 and 2010100601221001 both list 30-16 30 Drive, block 591 lot 9. The number persisted across the apparent surface change. DOB job 410028189 lists 30-14 and a proposed 70 ft. Neither document identifies the old roof or confirms the year of physical removal.

## Two airborne tests

I used 50 NOAA packets, 17 from layer 4920 and 33 from 9306. Of these, 32 were newly fetched. The first sample and the reserved second acquisition use identical masks. They share distribution and geographic conventions. I approximated scene XY by subtracting the EPSG:32618 scene origin from EPSG:6347 coordinates without fitting. Absolute z is NAVD88 metres. The comparison lacks a local surveyed tie. Adjusted GPS seconds indicate April 6, 2014 and May 4 and 11, 2017 for shared interiors. Treat days as indicative given prior time-flag ambiguity. No occupation, construction or removal dates follow from these observations.

I excluded withheld returns and measured classes 1 or 6, first returns, within the former/current intersection inset 1 m. Heights subtract median class 2 elevation within 8 m outside the current footprint. The sample minimum was 30. [Distributions, swaths and controls](../../research/r1/twentysixth/queens/height.csv) retain the insufficient samples.

|Site and comparison BIN|Old / current OTI m|2014 / 2017 samples|2014 / 2017 height medians m|2017 middle 80% m|
|---|---:|---:|---:|---:|
|Q12 · 4007600|4.88 / 18.54|335 / 2,904|21.85 / 21.85|18.39–23.35|
|Q14 · 4538650|8.53 / 12.47|105 / 1,067|13.20 / 14.00|9.63–15.49|
|Q16 · 4538649|9.45 / 12.27|55 / 515|12.93 / 12.90|10.73–15.52|
|Q16 · 4538648|9.45 / 12.49|48 / 491|13.41 / 12.93|9.65–15.65|

Both acquisitions put every shared median closer to the current field than to the old one. The two Q16 medians differed by 0.475 and 0.03 m, within the frozen 1 m ambiguity criterion. Increasing the inset to 1.5 m changed the 2017 difference to 1.41 m. That sensitivity argues against choosing an identity by height. The 2014 smaller region for 4538649 has only 24 samples. Across the entire current polygons inset 1 m, Q16's 2017 medians return to 12.86 and 12.88 m.

The median first returns in the two 2.5 m exterior disks were within 0.13 m of nearby grade. The 2017 90th percentiles nevertheless reached 3.77 and 4.03 m. The separate disk ground estimates in 2014 have only 21 and 15 class 2 points and fail the sample floor. In 2017 both exceed 130 and change the inferred heights by at most 0.07 m. These checks cannot rule out a common ground bias.

## What the imagery and points show

I inspected eight north-up return panels, each with one former and one competing current outline, and the [pinned R1Y aerial crops](../../research/r1/twentyfifth/queens/panels.csv) for 1996, 2006, 2008, 2010 and 2024. The following [2 m profiles](../../research/r1/twentysixth/queens/bands.csv) and [1 m cell test](../../research/r1/twentysixth/queens/paired.csv) are exploratory. They follow inspection of the original medians.

* **Q12.** Pale 2006 surface, crosshatched texture in 2008, then a divided light perimeter around darker parts in 2010. Both cloud panels show a lower strip at the east end and a higher southwest side. The 8–10 m east-southeast band from the modern centroid measures 18.40 and 18.42 m. The 2–4 m south-southwest band measures 21.87 m twice. The whole median is 0.51 m above the proposed 70 ft. In 163 shared occupied metre cells, zero are within 1 m of the retired height in both samples, 55 near the present field and 57 near the proposal. Use distinct height comparisons. A flat 21.85 m replacement would obscure the lower band.
* **Q14 and Q16.** Two offset views show the same tan disturbance in 2008 and the same divided pale row in 2010. In 2017 the three southwest-to-northeast properties have a high interior band near 15.5 m and lower eastern strips around 9.6–9.9 m. A current edge runs into low returns at Q14. Neither old outline follows one discrete roof component. Q14's aggregate median differs by 0.80 m between flights, yet the median absolute change across 47 matched occupied cells is 0.06 m. Differing sampling of several surfaces can change the aggregate. A vertical extension is unproven. Q16 has only 27 and 18 paired occupied cells, too few for a strong spatial conclusion.
* With identifiers hidden, the stepped Q12 profile and divided 37 Street surface remain visible. A lot number, a party wall and a door assignment cannot be read from them. The elevated corridor and roof equipment complicate edge reading. Ground registration, unsurveyed roof features and all timeline decisions remain open.

## Receipts and replay

[Node receipts](../../research/r1/twentysixth/queens/nodes.json) pin all packets, hierarchy responses and agency XML. Credit OCM Partners via NOAA Office for Coastal Management, [USGS CMGP Post Sandy NYC](https://www.fisheries.noaa.gov/inport/item/49891) and [NYC Topobathy](https://www.fisheries.noaa.gov/inport/item/64728), accessed December 27, 2026 UTC. Public airborne data, temporal accuracy caveats apply. [Municipal receipts](../../research/r1/twentysixth/queens/municipal.json) pin the tax polygons and non-personal index queries under [NYC Open Data terms](https://opendata.cityofnewyork.us/overview/#termsofuse). I joined 53 legal rows to a bounded lookup of 14 distinct 2006–12 document IDs. The independent checks cover only public factual fields. OTI imagery and return panels stay in private storage.

From the repository, replay with the private R1H through R1Z caches. The measurement and section scripts verify hashes. Existing raw inputs remain unchanged. The network entry points are optional for missing samples only. Reissued records require a separate audit.

```sh
set -e
S=/workspace/scratch
R=research/r1/twentysixth/queens
export PYTHONPATH="$S/r1h-atlas/lib"
P=.venv/bin/python
"$P" -B "$R/nodes.py" "$S"
cmp "$R/nodes.json" "$S/r1z-qn/nodes.json"
"$P" -B "$R/measure.py" "$S"
"$P" -B "$R/sections.py" "$S" --panels
for f in addresses bands paired height parcels shift; do
  cmp "$R/$f.csv" "$S/r1z-qn/$f.csv"
done
```

## Build A data check

The R1Z A packet at `/workspace/scratch/r1z/a/full/review/astoria_33_31/scene.json` has SHA-256 `25bad3db2087e2639ec1ad93b35eb01a08e66c4515070909fb94351f92fe9222`. Its parsed JSON equals the pinned R1Y scene, including the seven relevant polygon and height records. The [viewer labels](../../viewer/src/scene/IdentityNotes.ts) use address points, separately from the shared lot name. That evidence supports a modern lookup, with the recorded address discrepancy retained for earlier comparisons. This check covers the source packet and labels only.

```sh
.venv/bin/python -B -c 'import json,sys; a,b=map(lambda p:json.load(open(p)),sys.argv[1:]); assert a==b' \
  "$S/r1y/viewer/pack/review/astoria_33_31/scene.json" \
  "$S/r1z/a/full/review/astoria_33_31/scene.json"
```

## Independent browser review of build B

I verified the private **pack** index SHA-256 `7ed586511d88f692c3a6322c89b8f1d6ef69d7d4053ad5cffbc1f84256344183` against `r1z/b/capture/report.json`. The Queens scene matches the original R1X data byte for byte. I checked the 14 desktop JPEG hashes and inspected all 56 panels for Q04, Q12, Q14 and Q16, including both alternate selections. The selector, count, card BIN, source IDs, status, raw years, edit date, base lot and same-lot filing numbers agree with the R1Y ledger. Missing starts remain question marks. The four years read 1924, 1951, 1996 and 2024. Each 60 m square stays centered on the retired polygon's bounding box, north up on the scene grid.

|Record|Largest BIN · retired share / IoU|Alternate BIN · retired share / IoU|What changed on screen and what the evidence supports|
|---|---|---|---|
|Q04 · 4007584|4007584 · 80.3% / 58.3%|4530092 · 19.7% / 10.3%|The smaller overlap moves the teal line southwest across the adjoining roof. Lot 11 and its two listed DM filings apply to the held card. The alternate is on lot 111. The reversed 2004 → 2003 stays visible.|
|Q12 · 4007600|4007600 · 89.8% / 82.3%|None|The gold clipped corner becomes a straight teal end. The same BIN hides a large vertical discrepancy. The 16 and 60.81 ft fields, 70 ft proposal and variation in measured heights are supported. The survey contrast occurs across the roof. The median stayed level across flights.|
|Q14 · 4009868|4538650 · 94.6% / 66.1%|None|The stepped gold rear extends into the dark part of the 1996 image. The longer teal outline follows a different span of the divided row in 2024. The cross-reference to 16 and the block-level numbering caution are warranted.|
|Q16 · 4009867|4538649 · 50.4% / 35.6%|4538648 · 47.3% / 28.9%|The teal selection moves southwest to the neighboring strip. Both cross part of the same stepped predecessor. The 0.5 m reversal is a test toward the southwest. The displayed outlines remain at their original coordinates. The numbering conflict concerns the block, especially lots 56 and 157. Lot 55 itself agrees on 31-34.|

I recomputed both percentages from polygon intersections. All twelve values round as shown. To check the rendered images independently of the reported trace IDs, I bilinearly sampled the R1X rasters at the corresponding 391 px windows, converted to grayscale and reduced the center 270 px to 80 px. The minimum correlation over 16 clean panels was 0.99987 or better. I then sampled each expected perimeter every 5 cm, projected into the screenshot and measured distances to changed colored pixels. I required RGB distance above 45 from the corresponding clean panel and either gold (R−B > 37, G−B > 25) or teal (G−R > 30, B−R > 22). The worst panel's 95th percentile distance was 0.61 px or less across 40 outlines. Deliberately comparing each Q04 and Q16 teal selection to the opposite candidate gave at least 31.83 px. This distinguishes the two controls well. Neither image agreement nor stroke placement validates the historical registration.

The selected control and status text distinguish gold, current teal and alternate teal across bright and dark imagery. Nominal stylesheet text contrast was 10.36:1 for selected gold, 11.34:1 for selected teal and 9.02:1 for the idle alternate button. These ratios do not measure local stroke contrast over every aerial pixel. Two presentation limits remain. **Alternate omits the 2026 snapshot year** shown for Current. The Q16 footer's final line falls below the initial 1376 × 1000 view, although the case warning and identity disclaimer are visible. The 320, 390 and 768 px captures show Q01 only. They cannot confirm either alternate control at narrow widths, scrolling or keyboard behavior. No new historical interval is justified.

## Final check of build C and the review book

**The missing year is fixed.** The Q04 and Q16 alternate buttons and legends now show 2026 with BIN 4530092 and 4538648 respectively, on desktop and in the 320 × 740 captures. The retired card retains its own BIN and years. The Q16 desktop footer still extends past the initial 1376 × 1000 view. On both 320 px cases the scrolled captures reach the complete warning, percentages, source IDs and final line. The phone selector is partly offscreen at the captured scroll position. The narrow book example and the generic 320/390/768 px viewer captures show Q01. They do not test Q04 or Q16 keyboard navigation, other phone widths or a physical device.

I checked pack index `f27535615ade5324961dd3a7ee66eea6c001cf68dcb0b0ba93b95b7d13d7444e` and Review HTML `6410415e34e014aaa286c8ebc3e8adcdb77dd01b8866c0fe8d380e26135294a7` against the capture reports. All 64 book frame hashes match. Repeating the build B measurement on the four sites gave the same desktop bounds for correct and swapped candidates. For each of the eight 140 px phone panels I sampled the two projected outlines independently and searched for teal pixels (green minus red > 29, blue minus red > 23). The selected alternate's worst 95th percentile distance was 1.62 px or less, versus at least 11.97 px for the larger candidate. Q04 over 1996 was the least distinct. Thin lines against the pale roofs warrant inspecting the desktop panel before interpreting a shared edge.

I compared the book's Q04, Q12, Q14 and Q16 panels to the photographs and viewer. Q04 includes the separate alternate. The other three each add 2006, 2008, 2010 and 2012. All 12 added images matched the expected year most closely among the nine pinned R1Y crops for that site (minimum grayscale correlation 0.981 after resizing to 180 px and comparing the central 140 px square). The crosshatched corner in 2008 and the disturbed strip across Q14 and Q16 are visible. The 21.85 and 18.4 m Q12 measurements come from the later 2014 and 2017 airborne samples, outside the pictured strip dates. The Q14 number reversal describes a disagreement between records. No date of physical renumbering or evidence of door placement follows. Q16's 3.86 m² lead and all ten shifted or original percentages agree with the test ledger. The teal panels retain the original coordinates. All historical holds remain in effect.
