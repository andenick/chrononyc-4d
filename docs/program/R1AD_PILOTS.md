# R1AD · When does 1500 Boston Road appear in print?

**1500 Boston Road appears on block 2966 by May 1920.** The journal cites a term starting in 1916. The comparison record for BIN 2010278 starts January 1933. Keep its date gate and distinguish the older address from any identified building. There is still no defensible date or plan for cutting the recess. [Frozen checks](../../research/r1/thirtieth/pilots/design.json) · [Open observations](../../research/r1/thirtieth/pilots/review.csv).

## Printed evidence and private illustration

I checked scan headers, print and adjacent entries after searching the R1C text caches. [Page receipts](../../research/r1/thirtieth/pilots/pages.json) include adjacent leaves and indexes. These US issues were published before 1931. Private reference only, with no third-party scans in the repository.

* [Record and Guide, May 29 1920, p.671](https://archive.org/details/realestaterecord105newy/page/n674), right column at y1667 of 3382. “Boston rd, 1500 (11:2966), str” precedes a term from August 22 1916 and a May 18 1920 date. Read “str” cautiously as a store. This is evidence about an address and likely use. Neither a 1916 completion nor a front door can be inferred.
* [March 19 1921, p.214](https://archive.org/details/realestaterecord108newy/page/n219), left at y1474, again gives the address and block in a financial entry referencing 1915. Publication is later. Dating a specific structure to 1915 from that parenthesis would be unsafe. Both entries come from the same serial.
* **Suggested private illustration** [July 17 1920, p.46](https://archive.org/details/realestaterecord106newy/page/n51), source 106-51, pixels x100–824 and y740–893 at 2425 × 3381. Caption “Charlotte Street west side, July 1920. The journal describes three five-story brick tenements and gives lot dimensions. Walls and entrances remain unlocated.” The entries place 1519, 1521 and 1523 at 340, 380 and 420 feet north of 170th, each 40 × 100 ft. Those starts agree with the nominal lots 37, 36 and 35 in [R1AB](R1AB_PILOTS.md). This is independent text supporting the frontage sequence. Lot depths cannot supply building depths. Keep 1565 unresolved.
* [Bromley 1912, plate 127](https://archive.org/details/atlasofboroughof00gwbr/page/n140), pixels x706–1207 and y1234–1817. The curved lot marked 17 has an unfilled field and a 111.76 dimension by Charlotte Street. The adjacent yellow marble and slate works marked 31 and the pink row farther along are poor substitutes for the corner. No current outline can be recovered from the blank field. The lot 1 versus 17 issue remains. The printed names contribute to the previously uncited BX/E06/T01 only as trade usage. The store lead for T06 adds no access geometry. No additional reliable 1924 planting or Brooklyn livelihood tie was established.

## Challenging the section

[Results](../../research/r1/thirtieth/pilots/results.json) preserve NOAA packet hashes, fixed 23-cell tests and pooled means. No packets missing. R1AC saw both flights. This sensitivity test reuses them, with no new discovery mask. At each 1 m cell subtract the median ground elevation in an exterior ring from the first-return median. Low means at most 16.69 m, four metres below the inventory value. Compass halves split at the footprint centroid. The reference is local, never a footing elevation.

| Survey | Class 2 median 0–8 m | 0–4 / 4–8 / 8–12 m | South to north half | First returns as bad reference | Split first returns |
|---|---|---|---|---|---|
| 2013–14 | 23.45 | 23.415 / 23.52 / 23.75 | 22.71 to 24.28 | 24.75 | 14.3% |
| 2017 | 23.50 | 23.57 / 23.43 / 23.90 | 22.78 to 24.29 | 25.41 | 31.2% |

Ground alternatives give 21–23 low cells earlier and 17–19 later at count ≥2. Substituting all first returns in the main reference increases the interior low count from 54 to 56 earlier and 82 to 91 later. Trees, roof edges and differences in acquisition can all affect splitting. Centering each grid by its own median cancels scalar reference changes on an unchanged sample.

| Test | Risk | Control | Earlier | Later | Interpretation | Decision | Next |
|---|---|---|---|---|---|---|---|
| Fixed | Sparse | ≥2 | 23/23 | 18/23 | Repeated depression | Retain warning | Survey section |
| Fixed | Thin samples | ≥8 | 6/6 | 10/15 | Lost support | Show coverage | Check individual pulses |
| East 2 m | Wrong alignment | ≥2 | 11/14 | 19/23 | Better later | No registration | Survey targets |
| East 2 m | Split pulses | Single only ≥2 | 11/14 | 21/23 | False agreement persists | No fitting | Ground control |
| East 20 m | Wrong site | ≥2 | 22/22 | 23/23 | Low alone fails | Reject detector | Identify surfaces |
| East 20 m | Canopy | Single only ≥2 | 4/4 | 18/18 | Loss of support | Keep gaps | Leaf-off image |

Fractions show low over eligible out of 23. I checked R1AC QA study/d start, gap, group2 and 1924 against the survey. The selected model reads 21.41 m at (4,−72), versus 2.18 m from two samples and 2.17 from seven. The earlier gap at (1,−65) stays empty while the later three samples give −0.46 m, possible against a sloping reference. The west control gives 20.87 and 20.83 m. The +2 frame shows 19 low. In final-areas the matched 1924 view withholds selection, while the mixed 2026 record traces the bend over blurred tones. No historic roof boundary is measurable there.

Replay from checkout with R1AC environment and preserved scratch caches. The optional pages.py takes the scratch directory and leaf keys in pages.json for reacquisition. Changed bytes require review.

```sh
d=research/r1/thirtieth/pilots
s=/workspace/scratch/r1ad-pilots
export PYTHONPATH=/workspace/scratch/r1h-atlas/lib:scripts:src PROJ_NETWORK=OFF
.venv/bin/python -B "$d/sensitivity.py" "$s"
cmp "$s/results.json" "$d/results.json"
```

## Additional historical planting check

This exploratory test followed the frozen work. It addresses previously uncited BX/E09/T10 and does not modify the threshold or explain away the low measurements. I projected the [three municipal census extracts](../../research/r1/third/bx/receipts.json) from R1C into the plan, keeping every record up to 12 m from the current building polygon, the furthest ring. The [diagnostic](../../research/r1/thirtieth/pilots/tree_check.json) has no tree identifiers, and the original private-only restrictions remain.

* In 1995 the seven nearby records occupy three reported locations. Four refer to planting spaces. At (−5.245, −34.981) a little-leaf linden shares its position with two such spaces. Both honeylocust entries share another location. These are all beyond 10 m. I cannot resolve individual trees in the narrow strip by the bend in R1AC study/d/1996.jpg. The light apron between roof and street and the west displacement of the outline complicate any comparison.
* No 2005 row passes the same 12 m cut. In 2015 one American elm marked alive falls 4.25 m outside the building near (−5.873, −43.988). This is a plausible local contributor to mixed returns. It supplies neither a crown radius nor a species attribution for anything in the survey. Treat the east-side excess in split returns as unexplained. No planting, removal or absence follows from the counts.

After replay also compare the private tree_check.json against the tracked diagnostic. Keep field-sheet verification open.

## Independent review of candidate B

**Signed by the storage review agent, 2026-12-27 UTC, index b231659f.** I inspected all 24 clocks-b captures at widths 320, 390 and 1280 and all 20 areas-b captures, verifying 44 image hashes. The 20 decoded RGB regions x[0,864), y[224,700) match R1AC final-areas pixel for pixel. The small screens show both switches and the warning. Matched 1924 suppresses the orange selection. Switching records exposes the bend and Astoria corner with a 102-year warning, though the latter visibly crosses the photographed street. Brooklyn’s combined asset and Washington stay withheld. The Union Square scan gap persists. Clarify that Boston Road’s date restriction concerns this model, since the address appeared in 1920, and specify Washington’s snapshot day. These are static views. They establish neither live interaction nor registration.

## Independent review of candidate C

**Signed by the storage review agent, 2026-12-27 UTC, index 77dc5b7b.** I verified all 44 C image hashes and inspected the revised clock captions and explanations across the same widths and areas. The 20 areas-c central crops defined above still match B exactly. At 390 px the Bronx map is shorter (303 versus 405 CSS px) with separate rows for the date and controls. The selected bend stays clear. C identifies July 1 as the records date and December 26 as Washington’s point date. “Outside model dates” and the May 1920 address note now distinguish the 1933 model start. An earlier or separate building is still unproven. At 320 px some longer source notes run below the first screen, although the warning and dates remain visible. No historical approval follows.

I independently rebuilt the [support table](../../research/r1/thirtieth/support.json) with R1AC study/cells.json keyed by integer XY, retaining medians with at least two returns. I used roof-b.json for the mesh heights and ring, eroded the polygon 1 m at cell centers and translated earlier dictionary keys east by each signed offset. All 180 combinations matched the reported counts, signed and absolute means and clipped bounds to four decimals. Of 616 interior cells, 2017 covers all and the earlier survey lacks sufficient support at 59 (40 empty, 19 single). Requiring the +4 m control reduces common support to 487. Assigning each missing loss anywhere from 0 to 25 m gives an unshifted earlier range of 0.7012–3.0957 m over 616, spanning the mesh score of 2.9187 m. The observed earlier advantage is therefore sensitive to missing data. These are bounds on a capped error, not a confidence interval.
