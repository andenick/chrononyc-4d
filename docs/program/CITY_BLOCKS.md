# Block history across five boroughs

Rebuild this edition at `d3990874d3a8e1579fb31b350e22d9dd2373a43b`. Later versions share the stage with the [City atlas](CITY_SHEETS.md).

**Round one is open.** This private comparison follows [New York on the map](CITY_SURVEY.md). The four dates are 1924, 1951, 1996 and 2024. Each of 270 windows samples a limited extent within or around a modern planning area. The 20 close studies include all four pilots. The other 250 retain the earlier imagery and readings. The earlier reader still carries more aerial dates. No official building interval, use, height, attribution or monument has changed.

## Start with a question

How much of the reconstruction depends on a single reported construction year? Open **Twenty-blocks.html**, choose South Ozone Park, 1924 and **3D**. Set **Reported start year** to 1920. **Hide year** leaves one of 96 outline candidates. **Only year** brings back the other 95. Return to **All**. Switch to **Aerial** and tap the rows to magnify. Switch to **Outlines** to inspect a footprint at the same crop. **Fit** restores the full window. **Focus** jumps to a selected detail where one is defined.

- **Block-history.pdf** has a linked index and 40 comparison pages. Each pair of pages follows one site across the four dates. Open a source from the page or read the observations offline.
- **ChronoNYC-Blocks.html** adds the rest of the citywide sample, the earlier archive and navigation. On the plan or aerial, **Sources** lets you compare the Brooklyn Navy Yard or Charlotte Street with a federal record. Pick the comparison year explicitly. Use 1924 for NH 117794 and 1951 for NH 93235. Both selectors stay under your control. Use the full linked scan for fine print.
- A script-blocking file preview may only show an empty shell. Extract the handoff or mobile ZIP and run `python3 serve_phase_reader.py --blocks` or `python3 serve_phase_reader.py --twenty` in its own folder. On Windows use `py -3`. Use the printed address on that device in a browser with WebGL 2 and DecompressionStream. Close with Ctrl+C. Link fragments such as `#QN1001/1924/orbit/dated/omit/1920` reopen the selection with the default camera.
- **Block-review.csv** provides the four-date inventory, source IDs, tile links, older readings, browser flags, model counts and replay fragments. The 80 close comparisons include a second observation and a screenshot digest. Read a blank detail field as outside that review. **1950-districts.csv** is a separate [finding aid](CITY_BLOCK_BRONX.md) for district descriptions and maps. Search by borough and district. A listing only establishes that the object exists.

## Why the year matters

Among 32,946 dated outline occurrences in the sampled 1924 views, 10,972 report a 1920 start. In 67 windows this single year covers at least half of the dated candidates. Eleven of those windows lose every candidate when it is hidden. Only count nonempty selections when computing these thresholds. Overlap, edge clipping and shared parcel dates preclude interpreting the sum as a count of unique city buildings. The 63 windows with zero dated outlines cannot establish vacant land.

| Borough | Windows | Dated outlines | Report 1920 | At least half | All | Empty |
|---|---:|---:|---:|---:|---:|---:|
| Bronx | 53 | 3,275 | 1,011 | 9 | 1 | 10 |
| Brooklyn | 70 | 14,465 | 4,512 | 17 | 1 | 12 |
| Manhattan | 39 | 6,382 | 839 | 1 | 0 | 3 |
| Queens | 83 | 7,478 | 4,188 | 33 | 9 | 27 |
| Staten Island | 25 | 1,346 | 422 | 7 | 0 | 11 |
| **Sum** | **270** | **32,946** | **10,972** | **67** | **11** | **63** |

Filter the CSV to `aerial=1924` and group by borough. Sum `outlines` and `reported_1920`. Count rows with positive outlines and twice the latter at least the former. For “All” require equality of the two original counts. The default test year may differ. It uses the most common start in the first nonempty selection, breaking ties toward the earliest year. Astoria, BK1201, SI0202 and MN0902 use explicit choices to inspect earlier questions. Empty series default to 1920. The selector also includes dates outside the displayed exposure. A zero-effect test can mean the disputed feature was never touched.

## Checks against the imagery and source records

- [Queens](CITY_BLOCK_QUEENS.md) found 107 lots with one candidate building and one candidate garage in three windows. Every pair shares a reported year. The two Lefferts Boulevard targets are garages. Separate the frontage, rear structure and lot history before changing either interval.
- [Charlotte Street](CITY_BLOCK_BRONX.md) has a printed 1950 reference to 1519. Even the more favorable street fit misses by more than a frontage. Keep it as address evidence only. The 1950 inventory covers 10,844 district IDs, with 10,773 assigned and 71 unresolved after two checked corrections. The frozen inventory records direct inspection of 11 description scans and seven county maps among 3,600 and 41 linked objects respectively. Later map checks are separate from those access flags. No schedules or household records were collected.
- [Wallabout](CITY_BLOCK_BROOKLYN.md) has evidence of two different roof patterns. The 1918 and 1944 obliques give withheld errors of 8.6 and 5.0 m against different mosaics. The checks support looking for rows around the basin but cannot assign individual market sheds. Preserve the conflict between the catalog date and the printed 1925 plan.
- The [pilot and Navy Yard challenges](CITY_BLOCK_CHALLENGE_PILOTS.md), [eastern review](CITY_BLOCK_CHALLENGE_EAST.md) and [ten other sites](CITY_BLOCK_CHALLENGE_OTHER.md) document limitations at each date.
- [Manhattan and Queens](CITY_BLOCK_MAPS_NORTH.md) and [Brooklyn and Staten Island](CITY_BLOCK_MAPS_SOUTH.md) extend the Bronx map review. In total, 28 of the 41 county sheets received a visual screening across the studies. The six-page **District-maps.pdf** pairs selected details with 1951 aerial and model captures. The smaller Bronx crop in the app is centered differently. Tap a scan for the public federal original. The left aerial links to its catalog and the model links to the current footprint query. Each page also links directly to the current and retired queries. These administrative maps locate streets, district limits and geographic conflicts. They cannot date roofs.
- [Six further comparisons](CITY_BLOCK_OUTLIERS.md) test the three biggest local 1920 groups in Queens, Brooklyn and the Bronx. Soundview revealed a bright stripe across 19 candidate outlines. Seven overlap it by at least half. The previous release candidate had no warning for that window. The [bright-line check](CITY_BLOCK_BANDS.md) screens for rows or columns with at least 75% of pixels at grayscale and alpha values of 245 or above. The CSV keeps original counts in `source_white_rows` and `source_white_columns` where available. The separate `bright_rows` and `bright_columns` give inclusive, zero-based coordinates in the decoded preview, which may differ from native tile coordinates. A high score can come from real bright surfaces. Do not automatically delete a record or mark a plot vacant.

## What changed after inspection

The initial version used `20f1f761187b`. Version `229d302b7e35` distinguished unavailable island tiles. Version `2ae3438c3fd8` clarified the Flatlands volume change, two Charlotte pages, Navy Yard comparisons and ground marks. Preview screening found 85 flagged frames, all in 1924, including 66 without a prior warning. Version `ca339a233af0` adds these alerts to the full reader. The compact version is `88eef013d4e7`. The 80 five-panel images match the reviewed draft. Source captions distinguish the page 274 crop from the full page and direct the reader to 1951 for the second Navy Yard fit. In narrow browsers the native selectors may shorten names. Check the full headings.

An independent reading of Astoria confirms a short dark row beside the pale ground south of the crossing in 1924. Long roof bands occupy the block in 1951. The 36 volumes removed in the 1921 test also interrupt clearly visible rows in 1996 and 2024. In Brownsville, compare the white rectangle and adjoining short blocks in 1924 with the two broad blocks of angled roofs in 1951. In the latter year most of that array is still flat. By 1996 and 2024 many cross-shaped volumes rise around the courts. A single edge omission does not address this discrepancy. In BK1201, compare the pale breaks west of the junction in 1924 with the dense bands in 1951. The orange cap in 1996 is model coloring. The parallel bands beside the narrow triangle remain exposed in 2024. Test that right of way separately.

## Acquisition, verification and recovery

- The [tile register](../../research/citywide/block-sources.json) records 1,502 distinct OTI addresses for 80 close comparisons. Of these, 234 match previous receipts, 1,252 additional requests have hashes and 16 record 404 at QN8492 in 1951. Its 1924 tiles were transparent. Compare 78 usable images, four pilot crops at zoom 19 in 1924 and all others at zoom 18. A larger tile level can resample the same source. Where a reference exists, mean luminance error on shared support beats a horizontal shift, vertical shift and reflection. This checks pixel registration to the same mosaic. It provides no independent ground control.
- The [reference list](../../research/citywide/block-archive.json) records originals, authorship, repository, date qualifications, checksums and rights for 12 Navy Yard records and 15 Bronx records. Four selected details and 23 reduced scans are identified in the UI. Other sheets can give regional context outside the aerial. Compare the source and aerial separately. No automatic image-to-footprint links or public export permissions follow.
- Full [browser sweep](../../research/citywide/block-sweep.json) covers the plan, year filters and restored selection for all 1,080 slots. It also checks 1924 3D at every site against the prior ledger. There are 1,067 full, four partial and nine missing images. Six missing windows contain transparent tiles and three include unavailable requests. Full coverage measures opacity only.
- [Detailed captures](../../research/citywide/block-views.json) compare 80 window dates in five panels, including real WebGL renders of the model with and without the selected year. [Six supplemental captures](../../research/citywide/block-outliers.json) have their own hash column. The [full controls](../../research/citywide/block-ui.json) were tested at widths 360, 390 and 1360. [Compact](../../research/citywide/block-pocket-ui.json) was tested at 360. Both used local Chromium and emulated touch with zero page or console errors. The controls tests checked all 27 archival selections, including labels and links, offline after the initial page load. No physical handset, authenticated remote link, RTX 5090 or cold vault was used.
- Regression covers 22 research checks, 5 schemas and 11 findings, 279 policy tiles, five zero-window structures and TypeScript. All 560 tests passed with one third-party deprecation warning. The active and total production budgets remain 14.68 MB and 19.01 MB. Public deployment stays held. The review artifacts and raw sources stay outside Git.

From this commit use the project Python environment and viewer dependencies. Keep **PRIVATE** outside the checkout. Use a new folder for **cache**. The full HTML restores the two sets of reduced images, with original source hashes checked separately. For a rebuild retain the previous [Survey](CITY_SURVEY.md) HTML. For the catalog and parcel audits follow the Bronx and Queens reports. The PDF map generator expects six original JPEGs at their federal filenames under **maps**. Source URLs, rectangles and required digests are in [the generator](../../scripts/city_block_maps.py).

```sh
export PYTHONPATH=src
python scripts/city_block_index.py "$PRIVATE/ChronoNYC-Blocks.html" "$PRIVATE/check.csv" --recover "$PRIVATE/cache"
cmp "$PRIVATE/Block-review.csv" "$PRIVATE/check.csv"
(cd viewer && node build-city.mjs "$PRIVATE/engine.js")
python scripts/city_blocks.py "$SURVEY/ChronoNYC-Survey.html" "$PRIVATE/cache" "$PRIVATE/engine.js" "$PRIVATE/full.html"
python scripts/city_blocks.py "$SURVEY/ChronoNYC-Survey.html" "$PRIVATE/cache" "$PRIVATE/engine.js" "$PRIVATE/small.html" --compact
python scripts/qa_block_sweep.py "$PRIVATE/full.html" "$PRIVATE/Citywide-review.csv" "$PRIVATE/sweep.json"
python scripts/qa_block_controls.py "$PRIVATE/full.html" "$PRIVATE/controls"
python scripts/qa_block_controls.py "$PRIVATE/small.html" "$PRIVATE/mobile" --widths 360
python scripts/qa_city_blocks.py "$PRIVATE/full.html" "$PRIVATE/strips"
python scripts/city_block_book.py "$PRIVATE/strips" "$PRIVATE/book"
python scripts/city_block_maps.py "$PRIVATE/maps" "$PRIVATE/strips" "$PRIVATE/guide"
```

The book builders require the exact reviewed capture receipt. To reproduce the recorded books, use the **checked** directory in **Blocks-QA.zip** as the shots input. Chromium or font changes require separate inspection before accepting a new digest. The full handoff also carries the older 2,002-slot ledger and the 31,440-question queue. Keep the study branch separate from production. The six rounds and human and community approvals remain open.
