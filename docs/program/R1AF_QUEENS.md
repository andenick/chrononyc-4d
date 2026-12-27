# R1AF · Which Rapelje Avenue parcel?

**Keep 33-02 withheld in 1924.** New printed records link Jamaica Avenue, Rapelje Avenue and Lathrop Street by 1895. Their measurements point well up the block on the opposite side of the avenue and street from 33-02. The 1924 image mismatch varies substantially over a few blocks. A shift calculated from other crossings improves the fit here but fails to establish the position of the curb.

[Predeclared tests](../../research/r1/thirtysecond/queens/design.json) at 0a3f174. The [ten observations](../../research/r1/thirtysecond/queens/review.csv) remain open. This agent review supplies no historical approval or change to the scene.

## Reading the property abstracts

I inspected the printed pages of *Record and Guide* in Columbia University Libraries’ [Real Estate Record collection](https://rerecord.library.columbia.edu/). These are pre-1931 US publications in the US public domain. [Receipts](../../research/r1/thirtysecond/queens/receipts.json) give full image URLs, UTC and SHA-256. The table abbreviates each file key by removing the common prefix `ldpd_7031148_`. Locations refer to the retrieved JPEGs from top left. The entries are period reports, several related to each other. None substitutes for an original survey or title instrument. No scans or personal details are included in the repository.

| Issue and locator | What can be read | What could go wrong |
|---|---|---|
| 9 Feb 1895 p 242 · 015_00000276 · x235–453 y815–870 | Lathrop St south side 720.7 NE Jamaica, 97.7 × 125, followed by Rapelje Ave NW side 670 NE Jamaica, Long Island City | Reading only one of the two clauses loses the cross-block clue. |
| 18 Apr 1896 p 684 · 017_00000730 · x31–262 y729–863 and x455–685 y150–239 | Related descriptions in conveyances and mortgages. From Rapelje NW side 670.8 NE Jamaica to Lathrop, then NE 150, SE 97.7, NE 25, SE 97.7 to Rapelje, SW 175 in Fourth Ward, Long Island City. The mortgage entries start on opposite streets. | The long NW leg is hard to read and OCR suggests 105.2. It would fail to close by roughly 90 ft. Preserve that conflict. Fourth Ward is not Fourth Avenue. |
| 9 Apr 1898 p 688 · 021_00000722 · x455–674 y355–414 | Foreclosure entry on Lathrop south side, apparently 845.8 NE Jamaica, 50 × 97.7, Astoria | 670.8 plus 175 gives 845.8 under either unit convention. Adjacency is plausible, with no demonstrated ownership continuity. |
| 1 Jan 1910 · 045_00000074 · lower right x445–675 y767–845 | Queens assessment notice lists grading, curbing, flagging and crosswalks along Pleasure Avenue from Lawrence to Rapelje | Different crossing. Do not import paving dates. |
| 14 Jun 1913 p 1265 · 051_00001469 · upper left | Rapelje Avenue proposal for two engine sheds, tin roof, New York Connecting Railroad right of way | No evidence the work occurred at this intersection or that the proposed material was installed. |

[CP417](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp417.pdf) connects Lathrop to 32 Street. Follow 32ND and (3RD to LATHROP along the street either side of 35 Avenue, toward the ST. AVE.) ST. lettering at 31 Avenue. The adjoining 33 Street and 31 Avenue labels were followed in [R1AE](R1AE_QUEENS.md). The plan drawn May 1938, adopted 1943 and effective September 1947 cannot certify the earlier lots or prove which years each alias was used. I did not find an earlier adopted sheet or pre-1925 assessment roll for block 623. Catalog searches and a PDF exceeding the retrieval ceiling provide no evidence of absence. A null receipt hash means no payload retained.

**Test the wrong parcel explicitly.** Twice 97 feet 7 inches gives 195 ft 2 in, about 0.073 ft short of CP417’s 195.24 ft between 32 and 33 on the north side of 31 Avenue. Decimal interpretation gives 195.40, 0.16 ft long. Neither resolves the blurred leg. Assume the later 80 ft nominal avenue width and the NW side of Rapelje. Starting 670 ft 8 in from the north margin, a 175 ft extent would run about 217–270 m northeast from the crossing along 33 Street. A rectangular search between 35 and 230.24 ft west of the 33 Street axis there includes ten current first-ring vertex means, all on **block 616**, among them 30-24 33 St and 30-33 32 St. This rough district filter ignores the jog and any historic street changes. It cannot assign a current lot. It rejects a direct match to 33-02 (623) or 33-01 (625) even before metre-scale registration issues. Seek the ward plat and instruments covering both named frontages.

## Two crossings withheld

R1K supplied [ten approximate road axes](../../research/r1/eleventh/atlas/points.json) including Broadway. The central intersection was missing. I added a [manual reading](../../research/r1/thirtysecond/queens/center.json) on native crops before calculating offsets. The 1924 pale lanes meet near a small dark object. The 1951 bright bands have lost edge detail. I interpolated axes from either side of the crossing and allow roughly 6 m of reading uncertainty at centre. This allowance is judgmental. Neither surveyed accuracy nor independence from earlier visual inspection can be assumed.

Hold out both 33 Street crossings. Use historical minus 2024 in scene metres for every other available pair. Predict the discrepancy by an unweighted mean or by inverse squared distance to each 2024 point. Compare the residual length, including the wrong sign as a challenge. [All 28 comparisons](../../research/r1/thirtysecond/queens/checks.csv) include the remaining points each predicted from their peers. No corrections were applied.

| Year | Check | Untouched m | Mean m | Local m | Reversed local m |
|---|---|---:|---:|---:|---:|
| 1924 | 31 Avenue | 13.36 | 5.90 | 4.30 | 22.73 |
| | Broadway | 7.36 | 2.11 | 3.18 | 15.77 |
| | Leave-one-out RMS, 5 | 9.46 | 6.71 | 5.40 | 17.31 |
| 1951 | 31 Avenue | 8.86 | 3.48 | 3.14 | 14.67 |
| | Broadway | 6.01 | 2.18 | 2.07 | 11.24 |
| | Leave-one-out RMS, 8 | 5.89 | 2.27 | 2.64 | 10.92 |
| 1996 | 31 Avenue | 1.44 | 3.18 | 3.26 | 0.63 |
| | Broadway | 1.45 | 1.12 | 1.08 | 3.17 |
| | Leave-one-out RMS, 9 | 2.27 | 1.59 | 1.90 | 3.93 |

In 1924 the centre discrepancy projects 12.76 m toward 34 Street, consistent within the reading allowance with the R1AE pale strip at +9.74 m. That strip and this crossing share an exposure. At Broadway the mean beats the local fit. Along 31 Avenue only four training points remain for 1924 plus one distant point on 30 Avenue. Leave-one-out residual at 36 Street still exceeds 8 m. In 1996 even the reversed sign beats the intended correction at centre.

A further sensitivity check fixes the 2024 anchor and moves only the earlier reading along the predicted vector until local and untouched distances tie. The minimum change is 8.47 m in 1924, 5.87 in 1951 and 2.31 in 1996. Only the first exceeds the 6 m allowance. This excludes errors in the modern anchor, training points and road history. Independent surveyed ground marks remain necessary before any shift.

## Reader check and replay

I inspected the pinned R1AE areas-c frames at 1924/1924 and 1924, 1951, 1996 and 2024 against the 2026 record filter. The held view omits the selected outline. The later outline crosses the light band on the older photograph. Bright edges in 1951 still fail to identify the wall. In 1996 and 2024 the row of narrow roofs resolves beside the road. At 320 px field-d records identifies a single photograph with two filters. Its zoom view centers 33-02 and shows 33-04 outside the orange band, with text cut at the edges while enlarged. Return and Fit are visible. Keep the diagram’s axis scale separate from a parcel survey.

Run in the original private workspace with Pillow and DejaVu Sans. The first command verifies stored hashes and recomputes the CSV. The second builds an original local figure from measurements, using NYC OTI aerials under CC BY 4.0. The optional public.py script replays the limited public requests against the cache. Search pages may change and should not replace pinned evidence.

```sh
R=research/r1/thirtysecond/queens
.venv/bin/python "$R/replay.py" /workspace/scratch
.venv/bin/python "$R/chart.py" /workspace/scratch
```

The checked 1350 × 900 figure `r1af-queens/cross.png` has SHA-256 `5509ae6ca879602ff5412f111820eb9c315870d5714af6564abd113ba28ea9d2`. No archival pixels are embedded.
