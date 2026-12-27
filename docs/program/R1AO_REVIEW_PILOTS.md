# R1AO · Independent check of Charlotte Street and Eastern Parkway

**All 12 questions stay open.** I read the 13 retained scans against the [pilot register](../../research/r1/fortyfirst/pilots/review.csv), then visually compared both generations of area images. The evidence supports chronology, district context and several exclusions. I found no surveyed tie to either camera, historical lighting calibration or reason to remove a hold. The main visual hazard is a bright horizontal line already in the Brooklyn 1924 image.

## Historical cross-check

The [trace table](../../research/r1/fortyfirst/pilots/trace.csv) gives the source URL, page and SHA-256 for each link. I matched all 24 links to JPEG bytes and checked their observation keys against both registers. There are five district readings, four rejected inferences, two unresolved readings and one proposal. Repeated leaves and reprinted accounts cannot each count as independent witnesses.

| Questions | What I could verify on the leaves | Limits on the interpretation |
|---|---|---|
| BX/E02/T10 and BX/E03/T03 | Leggett and Hatfield p18 ends with the twelve-lot agreement. Page 19 continues the boundary calls, gives 1,096 acres and sets out supplementation from other land subject to exceptions. | The 104-acre difference from twelve lots of 100 acres each is arithmetic. It does not identify deficient lots, prove how the clause was applied, or date any later deed. A named tree is a survey call. Its planting date is unknown. |
| BX/E02/T07 | Scharf p452 reads across the column break. The two crossings are near the mill and three miles above it. The identification of the latter is bracketed. | This is a 1776 comparison. Neither the distance nor Young’s later account of rising ground below a bridge identifies a bank or a position on Charlotte Street. |
| BX/E02/T05 and T12 | Davis p158 dates Young’s letter to January 25, 1814. The wording on p164 recurs in Bolton p442, which places the incident in winter 1779. The upper story is explicit on Davis p164. Bolton’s selected page ends mid-sentence before that detail. | Preserve **by** two in the morning, within a mile. This is a bound on the approach. It cannot time the event itself or determine weather. The account mentions prior knowledge of a height but supplies no number. |
| BK/E02/T04 and T05 | Onderdonk p128 separates the house at z, mill at 4 and Flatbush Pass at 5. The 1869 narrative p165 distinguishes a ridge work from a lower, abandoned one near the village. | The latter page uses **Valley Grove pass**. Equating its ridge work precisely with entry 5 is a hypothesis. The house materials cannot be assigned to either work. Keep the district reading and require a separate surveyed tie. |
| BK/E02/T10 and T12 | The oak at entry 5 can be compared with the lane obstruction and wider felled timber on p166 of the 1869 account. Page 129 of Onderdonk describes daybreak at the pass in the sequence following August 26 and labels the morning routes supposed. | August 27 follows from narrative context. The different visibility in opposite directions in the ridge account has no matching hour. Neither a measured woodland edge nor a date-specific sun or fog state follows. |
| BK/E03/T03, T07 and T11 | Stiles p380 introduces material dated 1800. The seven districts on p381 are in the historian’s footnote, including distinct entries 3 and 4. On p391 the incorporation, village paving on Main and Old Ferry streets, and June 29 Jamaica proposal are separate. | Do not assign the footnote to a surveyor in 1800 or project the company name onto the plaza. A rejection here concerns the transfer of paving to the hill. It does not dispute the village paving account. |

Two source presentation cautions apply. Leggett and Hatfield p18 contains dehumanizing discussion of enslavement above the agreement. Stiles p381 opens with a passage minimizing enslavement above the relevant footnote. Retain context and warnings for both in private study. Avoid using either as a promotional illustration. Dates and editions here follow the pilot receipts. I checked the retained pages, without a new rights review or outside retrieval.

I rechecked the revised registers after the first reading. BX/E02/T12 now retains “by,” BK/E02/T04 explicitly distinguishes Valley Grove and Flatbush, and the p381 locator flags the passage above the footnote. All 24 revised links still matched the scanned bytes and their observation keys. This checks the table text only.

## App comparison

I compared all five fresh 1280 × 840 plan captures per area in `pack/QA/areas` with their recovered `Evidence/QA/areas` counterparts under `/dev/shm/chrononyc-r1ao`. All ten pairs match byte for byte, despite different build index hashes. The new report has no recorded errors. Its per-frame hashes and selection states agree with the images. This tests these ten states only.

- **Charlotte Street.** The 1924 pairing withholds 1500 Boston Road. With 2026 records, the orange wedge spans multiple blurred tones and the 102-year offset is explicit. In 1951 the wedge spans very dark and pale bands. The orange perimeter and bright roof edges separate visibly in 1996, especially on the right. The correspondence looks closer in 2024. The outline stays fixed while the aerial changes. None of these differences establishes a 1776 bridge, an earlier footprint or even the cause of the offset. Four modern-record comparisons show the outline.
- **Eastern Parkway.** All five frames withhold the disputed columns and pavilions. The teal island feature is distinct from the withheld selection. The 1924 road fan and dark silhouette persist when neighboring outlines change. The dark 1951 roads, visible 1996 lane markings and 2024 crossing layout provide later comparisons. There is no defensible identification of an earlier ridge work, oak or turnpike from those shapes.

## Excluding the pale line in the Brooklyn frame

A straight stripe crosses trees, streets and the large dark rectangular area in the full supplied 1924 image. In both 1924 desktop frames its row 767 is conspicuously bright. I sampled the left and right map bands, excluding the central toolbar, using zero-based half-open column ranges 24–300 and 632–908. For each column subtract the mean brightness at rows 763 and 771 from the grayscale value at row 767. The mean difference over 552 samples is **+36.5** on the 0–255 scale in both 1924 frames. The corresponding 1951, 1996 and 2024 differences are +1.0, −2.9 and −1.4.

The camera and scene bounds independently place that pixel center in the supplied source. Using viewport height 776, center row 452, projection element 5 and target northing from the captured state gives `y = −124.3705 − (767.5 − 452) × 2 / (776 × 0.00680162800207325)`. This is −243.922 scene meters. The scene’s north and south limits 346.708 and −485.502 map it to row 913.4 of the 1,287-row WebP. Applying the same four-row test across all 1,536 columns at source row 913 yields **+72.47**. A second stripe is visible well below the frame near source row 1196. These are image features to exclude from road, line-of-sight and shadow controls. This comparison cannot establish at which production stage the stripes originated.

## Verification anchors

- Pilot replay with default private paths returned 12 readings, 24 links, 13 leaves, 1,877,838 JPEG bytes and six original frame checks. My comparison added the intermediate years and the new captures.
- Fresh area index SHA-256 `5baad644e24d0807e2d0b070e740857d79a928b81b698f832e3effd4daab5bc0`
- Recovered area index SHA-256 `623b622a927d12591e7a6ef56ce4aa377b4554cf5ea1738b16b3b4b7b3d6877e`
- `site/review/eastern_pkwy/1924.webp` SHA-256 `d334126dd2274cba916668c2b0b62da636a26b90c77ce1152f7e5bf0f43ed2d8`

Independent review by the archives lane. No source, camera or viewer changes.
