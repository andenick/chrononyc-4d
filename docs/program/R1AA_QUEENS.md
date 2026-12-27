# R1AA · Which part of the roof, which side of the lot?

**Keep all three former outlines withheld.** The two surveys support a stepped upper surface at Q12. They cannot fix a construction date. Three current street numbers on 37 Street recur in separate record systems, but two are still in dispute when attached to physical lots. Keep both current Q16 alternatives and omit door positions.

The [design](../../research/r1/twentyseventh/queens/design.json) froze the tests, negative controls and app pins before this comparison. [R1Z](R1Z_QUEENS.md) had already examined the overall LiDAR distributions, lots and imagery. These are new predictions by half and by point source using previously seen acquisitions. Seven [program observations](../../research/r1/twentyseventh/queens/review.csv) remain open. No change to historical eligibility or release authority.

## Q12 · 30 Drive and 31 Street

[Job records](../../research/r1/twentyseventh/queens/jobs.csv) and [initial permits](../../research/r1/twentyseventh/queens/permits.csv) distinguish three different quantities.

* At 30-16, block 591 lot 9, DOB 400088472 proposes 17 ft and one story, close to the former footprint field of 16 ft. The recorded approval on December 24, 1991 falls **after** alteration permit 162823 on April 15 and plumbing permit 187944 on June 14. An administrative date sequence cannot establish the day of construction.
* At 30-14 on the same lot, job 410028189 proposed five stories and 70 ft in 2007, signed off October 7, 2010. Job 410202392 at 30-16 lists two existing stories and 55 ft in 2008. In February and March 2013 jobs 420810091 and 420816371 at 30-16 report six stories at 54 ft and five at 70 ft respectively. HPD building 416511 lists two legal stories. Differences in scope or stale fields are possible. Neither [inspection events](../../research/r1/twentyseventh/queens/visits.csv) nor an elevator status date identifies the main roof.
* For BIN 4007600, use the former/current shared polygon inset 1 m and divide first returns about the current centroid on the axis (0.514, 0.8578) east/north. Follow the [R1Z packet reader](../../research/r1/twentysixth/queens/measure.py) with classes 1 and 6, excluding withheld points, NAVD88 heights minus the median class 2 ground within 8 m outside the current footprint. Approximate EPSG 6347 to 32618 scene mapping remains unadjusted. No horizontal fit.

|Sample|SSW / NNE counts|SSW / NNE medians, m|
|---|---:|---:|
|2014 NOAA layer 4920, fit|168 / 167|21.89 / 18.54|
|2017 NOAA layer 9306, check|1,463 / 1,441|21.88 / 18.59|
|2017 median per 1 m grid cell|90 / 89|21.89 / 18.59|

[Mean absolute errors](../../research/r1/twentyseventh/queens/sections.csv) in metres on the 2017 observations are 16.127 for the retired 16 ft field, 2.579 for the current 60.81 ft field, 1.766 for the 70 ft proposal, 1.640 for one fitted median, **1.316 for the two fitted halves** and 2.905 for reversed halves. All five point source IDs pass 30 observations per side and favor the same split, with errors of 1.239–1.532 m. Median cells give 1.242 versus 1.546 for one fitted level. These are overlapping samples. Mixed returns through 25.58 m and four below the 15–27 m plot range remain in the 2017 score. A prespecified split is useful for testing the mass, but an actual step edge, mechanical units, grade, parapet and main roof require a surveyed section.

## Q14 and Q16 · 37 Street

Compare 2011 ACRIS MAPS 2010123001046002 with [HPD registrations](../../research/r1/twentyseventh/queens/registrations.csv) by BIN. Physical lots come from R1Z majority footprint intersections. All three HPD rows use billing lot 7501, confirmed by [DOF condominium 772](../../research/r1/twentyseventh/queens/condo.csv).

|Physical lot|BIN|2011 index|HPD number and 2026 registration|2008 new building job and filed lot|
|---|---|---|---|---|
|55|4538649|31-34|31-34 · Sep 11|402662016 · 55|
|56|4538648|31-36|31-38 · Aug 14|402662034 · 157|
|157|4538650|31-38|31-36 · Sep 12|402662025 · 55|

All three jobs signed off in May 2010. March 4, 2009 plumbing permits 615634 and 615633 also give 157 and 55 for the disputed pair. No lot 56 appears in the bounded initial permit and job document 01 extracts for 55/56/57/157. HPD inactive 425262 associates former 4009867 with 31-36 and 55. Another active 31-34 on **33 Street** is 4538214, block 614 lot 54. Reject joining on the house number alone. Fire inspection events in 2014 and 2019 supply no door location. Inspect original numbered exhibits before choosing between renumbering, differing lot conventions and an index error.

[Street census controls](../../research/r1/twentyseventh/queens/trees.csv) from October 10, 2015 give 307270, 307269 and 307268 the corresponding HPD numbers in table order, within 5.21 m of the matching footprint among four candidates. Estimated addresses and potentially shared geocoding prevent independent doorway confirmation. First returns over 2 m above median local ground within 1.5 m of each point rise from 40/61, 42/74 and 26/71 in 2014 to 136/136, 137/141 and 142/144 in 2017. Ground requires 30 class 2 points within 5 m. Possible obstructions warrant a street view check. Acquisition conditions, registration and other objects confound any growth or survival inference. The 1995 census gives odd addresses 382274 and 382275 and dead tree 218726 on 31 Street. Eight 2006 rows share the same coordinates for 31-18 and 31-20. Reject isolated historical tree placement from these points.

## Visual challenge and replay

I rechecked the actual R1Z C captures in `r1z/c/capture/astoria_33_31-{12,14,16}-{clean,held,current}.jpg` plus 16-alternate. The R1AA B pack's Queens scene has the same SHA-256 as the frozen scene. This checks the pictured geometry in the earlier app, without claiming an interaction test on the new build.

* Q12 shows a dark, bounded rectangle with scattered bright objects in 1996. The 2024 crop shows an irregular bright top with a dark recess and conspicuous shadow toward the junction. Both outlines cover much of the same 1996 rectangle. Neither the bright line in 1951 nor blurred 1924 tones identify the date, orientation or width of a roof step. The two-survey chart adds information unavailable in plan.
* Q14 shows a short pale strip surrounded by darker texture in 1996. The larger current outline runs beyond the strip. In 2024 a much more continuous light roof row spans the site. There is no readable number or secure party wall in either view.
* In Q16 the alternate moves southwest along the row. The former notched outline bridges the present division. The 1924 light/dark edge continues across neighboring sites and the 1951 tones obscure the frontage. The 1996 dark surfaces and repeated pale units in 2024 cannot adjudicate 31-36 versus 31-38. The original diagram shows the links explicitly without drawing an entrance.

[Receipts](../../research/r1/twentyseventh/queens/public.json) pin the bounded public queries and status codes. Sources include NYC Open Data DOB ic3t-wcy2 and ipu4-2q9a, HPD tesw-yqqr and kj4p-ruqc, DOF p8u6-a6it and tree censuses kyad-zm4j, 29bw-z7pj and uvpi-gqnh. Both Archive.org metadata queries returned zero hits, both Commons geosearches returned 403 and one metadata probe returned 404. No new licensed street photograph resulted. No restricted imagery copied. [Illustrations](../../research/r1/twentyseventh/queens/illustrations.json) are original diagrams of public factual data for private review only. I inspected both rendered PNGs. The lot labels identify majority lots, with boundaries drawn from footprints.

From the checkout with retained R1Y, R1Z and municipal caches, run the following. The optional public.py query generator writes only to scratch and requires a fresh empty cache to refresh. Live data changes can break receipt equality. Preserve the pinned cache.

```sh
D=research/r1/twentyseventh/queens
S=/workspace/scratch
export PYTHONPATH="$S/r1h-atlas/lib"
.venv/bin/python -B "$D/replay.py" "$S"
.venv/bin/python -B "$D/draw.py" "$S"
for f in "$D"/*.csv; do
  [ "$(basename "$f")" = review.csv ] || cmp "$f" "$S/r1aa-queens/$(basename "$f")"
done
sha256sum "$S"/r1aa-queens/QN*.png
```

Offline replay matched the nine measurement CSVs. The registry loader accepted seven open rows after this report was present. No dated geometry, entrance, tree or public release approved.

## Corrected build C · independent capture review

I inspected all seven Q12 and Q16 desktop captures under `r1aa/c/capture` for app SHA-256 `42603a79acc7160b51b787a21182b20b9b932377217e03f38787ec520f9d787a`. The 60 m north-up window and four dated mosaics remain fixed within each case. The clean views have no traced outline. Gold shows the retired geometry and teal names the 2026 comparison BIN, including the selected alternate. No visible clipping or stale outline in these frames.

**Q12.** The legend distinguishes 16 and 60.81 ft on file from a 70 ft proposal. The reported improvement from two bands agrees with all five 2017 source groups. A single fitted height still predicts many returns closely. The visual fit of the gold chamfer to the 1996 dark rectangle and the bright 2024 roof detail cannot establish where a step begins. The 89.8% overlap and repeated BIN could invite a continuity reading. Keep the identity warning and treat 2010–11 as database years only.

**Q16.** The teal comparison changes from 4538649 to the adjacent southwest strip 4538648 in every epoch. The notched gold predecessor crosses their division. Both remain plausible against dark 1996 texture and neither assigns an entrance. The 50.4% and 47.3% overlap figures and reversal under the specified 0.5 m shift agree with R1Z. That displacement tests sensitivity only. One wording risk remains. The housing/index disagreement concerns physical lots **56 and 157**, inferred by joining registrations to current footprints. The leading comparison on lot **55** actually agrees at 31-34, while the other disputed BIN 4538650 is outside this pair of alternatives. Prefer “Lot 55 agrees. A nearby address conflict affects the alternate on lot 56.” No evidence warrants choosing a replacement or moving the historical outline.
