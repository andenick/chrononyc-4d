# R1B first-pass edge review • Bronx and Brooklyn

I inspected 162 pairs from the initial private `r1b/pairs` run of `scripts/qa_r1b_edges.py` against `r1b/wide`. The [record notes](../../research/r1/second/edge_bx_bk/records.csv) cover 25 Bronx, 19 Brooklyn and one separate Brooklyn site. The [frame ledger](../../research/r1/second/edge_bx_bk/frames.csv) identifies the exact first-pass images by digest. Six Bronx interiors received a 1924 damage check only. The other 39 targets each received 1924, 1951, 1996 and 2024 comparisons. Later UI and framing passes require their own checks.

## Findings for the next reviewer

- **BX21 • 1330 Bristow Street, BIN 2117970.** The selected rectangle crosses painted playing surfaces in 2024. A long light roof is visible there in 1996. Hold any present-day building assertion. Compare dated footprint revisions and school site or removal records. Two images cannot supply a removal date.
- **BK01 and EX00.** The initial center crops include only 90.083% and 57.11% of polygon area respectively. Retain both wings at 186 Eastern Parkway and the entire return at BIN 3029669 in wider comparisons. Keep the latter site separate. The 1924 stripe intersects 5.78% of BK01 including the round feature. BX00–05 have 0.91% to 22.06% mask overlap. Seek alternate exposures before tracing.
- **BX19 and the attached rows.** Fine red strokes merge with neighboring amber boundaries. Isolate the selected outline before inferring any divisions. Keep both BINs at 159 Eastern Parkway distinct. For BK00 the [city inventory](../../research/r1/outliers/nyc.json) lists 1926 for DOITT 109341 against the modeled 1927 start. Reconcile construction and occupancy separately.

## Scope and checks

I reviewed contact sheets at 224 pixels per side per half and doubled BX21, BX19, BK01 and EX00 for inspection. The left half samples NYC OTI imagery. The right half adds WebGL overlays with model masses hidden. Both use the same underlying imagery. Small median differences (1–5) check rendering consistency only. Shadow, roof displacement, source seams and padding can obscure outlines.

I matched all pair digests, dimensions, IDs, dates and orange pixel counts to the capture index, then intersected each footprint with the source bounds, centered square of the recorded span and year mask. All fit the expanded source. Orange counts include neighboring strokes and cannot certify visibility.

The primary dispositions are 14 shared boundaries, 11 plausible later outlines, six mask impacts, six ambiguous views, five possible changes, two cropped targets and one conflict. All 45 remain open for historical review. No imagery is included and no public or community approval is inferred.

## Third pass compared with the first

**The selected outlines are now distinguishable and fully framed in all 162 comparisons. Historical certification remains held for all 45 records.** I compared each first WebGL panel with the third reference and third WebGL panel together, then enlarged BX19, BX21, BK01, BK02, BK16 and EX00 for a second look. This was AI-assisted visual triage of private desktop audit views. The [third-pass ledger](../../research/r1/second/edge_bx_bk/third.csv) joins to the initial ledger by tag, ID and year. The per-image hashes distinguish the two runs even where filenames match.

- **Framing.** Only BK01 and EX00 changed span. At 193.463 m, BK01 includes both wings, the square court and the stripe crossing the round feature. At 45.843 m, EX00 now exposes the entire crossbar and stem, clear against the 1996 and 2024 warm roof but indistinct in both earlier years. The selected polygons clear the 224 px square by at least 19.72 px in all captures. BX21 and BK02 still show bottom padding (19 and 52 rows respectively) outside the target. Avoid using those strips for matching.
- **Contrast.** The dark rim separates the orange selection from neighboring amber strokes, notably across BX08–11, BX19 and the adjacent 338 Lincoln sections BK06/BK08. The inner courts remain readable. Ink can still cover fine details on narrow BX19. Consult the unmarked half for surface evidence. In BK16 the heavy 2024 shadow leaves much of the roof unresolved despite the clear outline.
- **Evidence holds.** Prioritize BX21. The [separate epoch review](R1B_EPOCHS_REVIEW.md) narrows the transition and identifies a demolition permit. The 2024 courts still contradict a present-day mass. No completion date follows from these captures. Keep all seven damaged 1924 targets excluded from tracing. The BK02 stripe sits above the target. Preserve uncertainty about BK00 dates and attached-building boundaries. No new registration, reconstruction, public release or community approval follows.

### Independent overlay check

I verified both sets of PNG digests, unchanged selected geometry, BIN, year, damage flag and open status. For each span I projected all footprint rings to the centered 224 px square (origin 111.5, inverted northing), rounded vertices and drew one-pixel closed OpenCV lines. The line fraction counts rasterized line pixels within one pixel in each axis of a changed orange pixel, using the thresholds in `qa_r1b_edges.py`. On the initial crops this measures only the visible line. The separate clearance test checks the full geometry.

The median fraction rose from 70.72% to 100%, improving in every pair. As a negative control I shifted the expected third-pass line four pixels right and separately four pixels down, keeping the higher fraction. The median fell to 63.08% and the highest was 82.16%. This tests whether selection ink follows the supplied geometry. Actual imagery can disagree with that geometry. The padding field counts exact RGB (18, 32, 43) matches in the reference.
