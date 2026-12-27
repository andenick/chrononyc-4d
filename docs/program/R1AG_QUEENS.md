# R1AG · Fourth Avenue at Jamaica, Queens

**The borough reported sheet asphalt paving completed in 1920 on the segment beside present block 623.** Look for assessment map **696**, L.P. **1257**, between Broadway and Jamaica Avenue. Keep the 1924 house, junction surfacing and exact curb lines withheld. The record does not locate any doorway or confirm either modern parcel existed separately then.

[Design](../../research/r1/thirtythird/queens/design.json) at bdf27a7 separated the two corners and reserved both road crossings before this replay. This is a source and sensitivity study with familiar images. All [11 observations](../../research/r1/thirtythird/queens/review.csv) stay open. Grading, approaches, underground mapping and municipal services add four previously unreferenced E06 questions. The [page index](../../research/r1/thirtythird/queens/trace.csv) keys each observation by its exact text plus cell, with the primary item's URL, locator and SHA-256.

## Follow both sides of the block

On [DCP CP417](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp417.pdf), I reread the strip x1690–2940 y430–6680 on the 6480 × 7159 raster, rotated clockwise to follow the letters. Read alongside [R1AE](R1AE_QUEENS.md). The west and east boundaries carry the paired Fourth/Rapelje and Fifth/Briell names along present 33 and 34 Streets. Broadway and Jamaica (Patterson, now 31 Avenue) give two independent endpoints for searching across time. The Section 316 drawing dates to May 1938 and took effect 6 September 1947. The distributed lettering alone cannot establish which section used which name in 1917.

The same pair of numbered avenues occurs in the First Ward municipal records with the same limits, with an explicit east side on Fourth. This favors the west edge of today's **623**. On the [modern DOF control](../../research/r1/thirtythird/queens/modern.csv) that block falls to the southeast. Block 616 lies northwest and 625 northeast. Lot 38 at the corner starts about +9.9 m across 33 Street and lot 39 starts +16.5 m. Lot 37 lies farther south. No assertion of tax continuity. Extract the extreme corners by maximizing each diagonal projection on axes rotated toward 34 Street and 30 Avenue. The modern polygon chords north, east, south and west measure 198.31, 934.59, 196.41 and 932.62 grid feet. The CP417 red dimensions read 194.66, 928.28, 194.97 and 928.34 ft. Excesses of 3.65, 6.31, 1.44 and 4.28 ft preclude using this overlay as a survey. The short front sum of nominal modern lot dimensions was much closer in R1AE.

## Official annual reports, visually checked

University of Illinois Urbana-Champaign scans of the *Annual report of the President of the Borough of Queens*, Internet Archive annualreportofpr{year}quee, 1916–18 and 1920. The four item records explicitly identify public domain publication before 1928. Use the page images over OCR. [Retrieval receipts](../../research/r1/thirtythird/queens/receipts.json) include metadata, unsuccessful searches and exact page bytes by digest. No scans in this directory.

| Printed page | Observation and challenge |
|---|---|
| 1917 pp 29–30 | Fifth paving bid $8,556.25. Fourth E.S. RGC&F bid $1,862.75. Both Broadway to Jamaica, Ward 1. Bids cannot date completion. |
| 1917 pp 70–71 | Fifth appears among paved additions to street cleaning. The snow schedule separates railway company work from the Bureau by ward. Neither warrants sweeping, tracks or snow on Fourth at a specific time. |
| [1918 p17](https://archive.org/download/annualreportofpr1918quee/page/17_w1300.jpg), pp 19, 21 | Fourth E.S. **RG&F** completed at $1,825.98. The C from the bid is absent. Separate assessment entries for Fifth $8,981.44 and Fourth C&F $2,017.14 do not give a matching amount or establish a particular curb or accessible approach. |
| [1920 p19](https://archive.org/download/annualreportofpr1920quee/page/19_w1300.jpg) | Third entry under paving completed. Follow the ditto signs up to Sheet Asph. Fourth, Ward 1, $22,149.95. At 2458 × 3798 inspect x218–2200 y220–785, retaining heading and preceding rows. |
| [1920 p20](https://archive.org/download/annualreportofpr1920quee/page/20_w1300.jpg) | At 2489 × 3790 inspect x304–2268 y1710–2390. The fourth assessment row matches the street, limits and exact amount, code GCFP. The railroad table above also has Broadway to Jamaica but on Main St in Ward 3. Reject this apparent rail match. These tables share a reporting authority. |

The 1916 p91 numbering discussion fails to locate this house. In 1918 p45 the village of Jamaica and Richmond Hill assignments cannot date an Astoria number. Underground mapping was still geographically limited to Long Island City, without proof of a survey on Fourth. The modern DEP hphy-6g7m extract repeats two Queens permits seven and eight times on lots 37 and 75 respectively. Neither belongs to 38 or 39. The alternate 4k4u-823g excerpt has no Queens row. Two candidate property metadata requests returned proxy errors. No first instrument or early plat was recovered. Next seek the original map 696 and accompanying assessment schedule, then match the numbered parcels against a dated First Ward index.

## Rejected affine adjustment

[Residuals](../../research/r1/thirtythird/queens/errors.csv) use the R1K axes and R1AF approximate centre against 2024. Fit displacement by least squares with intercept and east and north in units of 100 m, excluding QN00 and Broadway QN10 throughout. For other points remove each in turn. No roof observations or image edits.

| Epoch | Omitted-point RMS m, raw / mean / inverse squared distance / affine | Affine errors at QN00 / QN10 m |
|---|---|---|
| 1924 | 9.46 / 6.70 / 5.40 / 275.43 | 3.62 / 10.66 |
| 1951 | 5.89 / 2.27 / 2.64 / 3.65 | 3.67 / 1.56 |
| 1996 | 2.27 / 1.59 / 1.90 / 1.98 | 3.20 / 0.75 |

Removing QN03 in 1924 leaves four nearly aligned training points. Rank still reaches three, but the condition number rises to 199.4. The 615.79 m error is a failed extrapolation. The apparent 0.68 m improvement over inverse distance at the centre falls well inside the approximate 6 m reading uncertainty. Seek independent marks off the corridor before any fit.

I compared the five pinned R1AF areas-c frames. In 1924 the period case withholds the target. The contemporary outline overlays a pale strip leading along the street. A paved approach is plausible, but the strip cannot identify a wall. Contrast obscures the edge in 1951. The 1996 roof is slightly offset and the 2024 crossing has visible markings. Neither dates the earlier edge. In field-c the 1280 card correctly shows the two crossing challenge. The 320 enlargement shows 13.4, 5.9 and 4.3 m at 31 Avenue for 1924, while the Broadway check and parts of the caution need panning or Fit. Retain both controls.

Run from repository root with the private cache, R1AF QA and Python with NumPy and pyproj. The script verifies hashes and output CSV contents. The optional public.py takes the same scratch root for retrieval into a fresh cache. Live services and generated JPEG bytes may change.

```
OMP_THREAD_LIMIT=1 python -B research/r1/thirtythird/queens/replay.py /workspace/scratch
```
