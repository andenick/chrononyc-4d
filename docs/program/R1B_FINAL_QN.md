# R1B third build · independent Astoria edge review

**All 356 Queens comparisons were inspected. All 89 records remain open for historical review.** The principal risk is mistaking an outline that fits the image for proof of which building stood there. Three former geometries overlap a current outline by more than 92% of their own area. In one case the two source records even share a BIN.

## What I checked

I read the private `/workspace/scratch/r1b/pairs3/` set for `astoria_33_31` against the third build. Files are `astoria_33_31-NNN-YYYY.png`, with 000–088 in scene edge order and 1924, 1951, 1996 and 2024 in separate columns. I inspected both halves of all pairs on nine labeled contact sheets reduced to 113 pixels per half. I reopened 53 pairs at 224 pixels per half in groups as follows.

| Indices | Years |
| --- | --- |
| 001, 005, 080, 083, 086, 087, 088 | 1996, 2024 |
| 002, 003, 033, 041, 078 | 1924, 1996, 2024 |
| 052, 065, 068, 069, 084, 085 | 1996, 2024 |
| 011, 018, 020, 057 | 1924, 1951, 2024 |

The left half independently samples the [NYC OTI imagery](R1B_TILES.md). The right is the rendered mixed-date coverage view. These share the underlying aerial. Orange selects one record, gold marks other edge records, and cyan is the previous image boundary. The contact sheets and enlarged views are for qualitative inspection. Numerical checks used the original PNGs.

I verified 356 distinct file hashes against `pairs.json`, all four dates for each ID, 448 × 224 dimensions, all IDs and BINs against the 89 edge records in `pass3/review/astoria_33_31/scene.json`, and every orange count and median discrepancy. The scene has 83 current and six former edge records. None is flagged for a known scan band. This review excludes the other 710 interior records, including any possible counterpart outside this subset.

* Scene SHA-256 is `d8e61cc4eb1d8e794dcbb149439cc7ec714c686806da1b1636d25e4e471c69b9`.
* From the private comparison directory, `sha256sum astoria_33_31-*.png | sha256sum` in filename order yields `eff0ef9fbd0c34ec6f820fec7f21da4a8defb883a016c8b39f26342cd549fd56`.

## Cases that can mislead an observer

I compared polygon unions in local scene metres, retaining interior holes. The first percentage is intersection area divided by former area. IoU divides the intersection by the union. Direction denotes the two inventory classes only. It does not establish succession.

| Former → current | Former area covered | IoU | Visual evidence and decision |
| --- | ---: | ---: | --- |
| 083 → 080, both BIN 4008493 | 92.3% | 54.4% | Both selections cover a dark patch in 1996 and a bright narrow roof in 2024. Both carry 1910, and 083 has end year 2003. The larger modern outline extends farther across the roof. Check footprint revision history and dated alterations before inferring demolition or continuity. Retain both source IDs. |
| 086 → 001, BIN 4009868 → 4538650 | 94.6% | 66.1% | A narrow light strip amid darker neighbors in 1996 becomes harder to separate within a pale row in 2024. The former record ends in 2008 and the current one lacks a build year. Check permits and lot history at 31-34 37 Street. Leave the transition undated. |
| 087 → 005, BIN 4007094 → 4625229 | 96.0% | 42.7% | Same lot 4005780038. The 2024 view contains small contrasting roof surfaces under both outlines. The wider record carries 2026 and the former ends in 2025. No image in this set covers either event. Exclude the 2026 mass from a 2024 reconstruction. |

**Counterexamples and priorities**

* **084, 085 and 088.** In 084 and 085 adjacent pale strips in 1996 give way to a mottled brown area and dark shadow in 2024. The former polygons are about 0.99 m apart. Neither the shared 2017 end year nor the appearance of a single gap proves one replacement. Check both removal records separately. In 088 a pale form is still visible in the 2024 layer, the same year as the recorded end. The exposure date and within-year event order are unknown.
* **002 and 003.** The long 002 outline spans a field with crossing pale lines in 1924, rows of small vehicle-like shapes in 1996 and a long light roof in 2024. In 003 a paved-looking 1996 area gives way to a recessed pale roof by 2024. These are strong leads for intermediate orthos and dated plans. They cannot establish the recorded 2016 and 2020 years, or assign the 1924 lines to rail infrastructure.
* **033 and 041.** In 033 the selected inner ring surrounds a dark rectangle within a bright roof in 2024. In 041 a dark rectangular patch occurs inside a perimeter without a comparable selected inner ring. Shadow or rooftop equipment could create such contrast. Require independent ground or plan evidence before cutting a courtyard.
* **065/068 and 052/069.** These touching neighbors have centroid separations of 5.71 and 5.68 m respectively. Pale roof surfaces span the first pair in 2024. The latter pair selects consecutive narrow strips between a light roof and a street. Repeated bays and the selection stroke make adjacent records easy to confuse. Keep lot boundaries independent of roof tone.
* **011/018 and 020/057.** The interlocking recessed forms in 011 and 018 are clearer in 2024 than in the blurred early imagery. At 020 and 057 the narrow dark strip beside the broader dark roof can be mistaken for one surface. Withhold partitions, entrances and precise recesses in the earlier scenes. At 078 the entire selected feature is only 8.207 m across at maximum. Do not assign its use from the tiny pale patch.

## Rendering limits

Using the [capture script](../../scripts/qa_r1b_edges.py) thresholds, candidate orange counts ranged from 217 to 1,488 pixels. The per-frame median of the maximum absolute RGB channel discrepancy on valid image pixels was 1 for 180 frames, 2 for 132, 3 for 42, 4 for one and 5 for one. Both high cases were 002, with 4 in 2024 and 5 in 1996. Its 97.225 m maximum dimension fits the enlarged 121.647 m field. Wider sampling and linework still limit detail. These image statistics are unrelated to metre-scale registration error.

I initially included the off-plane margin in a median check. Excluding the dark reference padding RGB (18,32,43) reproduced every manifest value. That padding occurs in 028, 031, 033 and 066 across all four dates and occupies up to 7.1% of a half-frame. Ignore it when tracing. I saw no compelling new full-width scan defect in this edge sample. Local blur, foliage, shadow, parallax and boundaries hidden by strokes remain unresolved. No geometry, historical date, human approval or public release changed.
