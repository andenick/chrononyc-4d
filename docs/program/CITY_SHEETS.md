# Map pairs and a five-borough 3D reader

**R1 stays open.** All five boroughs are represented by samples. The 55 reviewed map comparisons cover 47 windows. A match between two views can suggest a test. It cannot supply a construction year, a wall position or community consent.

## Start with the evidence

- [Five boroughs](CITY_SHEETS_QUICK.md) opens directly in 3D at Union Square. Switch to 33rd Street at 31st Avenue, Charlotte Street, Eastern Parkway or Snug Harbor. Tap the 1950 map to compare the census detail with the 1951 photograph. The early USGS map has its own control.
- **Map-pairs.html** contains 57 windows, all 55 pairs and all 20 close studies. Use **Sheet** to locate the crop and **Zoom** for the actual detail. Switch the adjacent view between aerial, outlines and orbit. Some screens stack these views. Each of the 55 cards includes its own reading, original scan link, comparison date and limits.
- **City-atlas.html** carries 270 windows from [Block history](CITY_BLOCKS.md). The four main years are 1924, 1951, 1996 and 2024. For 15 of the 20 close studies, the 1996 source is the coarser mosaic from [New York on the map](CITY_SURVEY.md) with identical bounds. The four pilots and QN8492 retain their detailed 1996 frames. All 55 default comparisons retain the previous resolution. The smaller readers have fewer tools and locations.
- **Maps-and-aerials.pdf** works without WebGL. The four contents pages lead to 55 map, aerial and model comparisons. The model and aerial panels share the same photographic exposure. A change of camera gives no independent confirmation. Zoom in on the original before transcribing a label.
- **Pair-index.csv** contains the 220 map and date settings, including 188 distinct window and date combinations. Append the photo or orbit fragment to the reader address. The plan warning applies to that row. Only the 55 default rows have an orbit warning field populated when needed, and a capture hash. Other volume counts come from the same dated model register. Two dates have no imagery, 16 plan settings show scan lines and 54 have zero volumes. Tile links identify requests, including misses. The original geography, footprints, attribution and limits travel with each row.

## What the comparisons support

| Group | Map source | Default aerial | Main limitation |
|---|---|---|---|
| [Manhattan and Queens](CITY_SHEETS_NORTH.md) | 18 federal sheets | 1951 except Breezy Point in 1996 | [Independent checks](CITY_SHEETS_REVIEW_NORTH.md) found a missing waterfront shadow and strong dependence on one reported year |
| [Bronx, Brooklyn and Staten Island](CITY_SHEETS_SOUTH.md) | 23 federal sheets | 1951 | [Orbit tests](CITY_SHEETS_REVIEW_SOUTH.md) distinguish very small models from no models. The Charlotte control errors still exceed wall scale |
| [Coast Survey](CITY_SHEETS_EARLY.md) | Four charts from 1848 to 1861 | 1924 | Fourteen crops share four source histories. Eleven provide context and one is an index |

The 41 census sheets include 13 additional readings after the previous 28. Thirty allow a local comparison and eleven supply wider context. The census reference year is 1950. Several copies postdate the census. Across both groups, 32 cards are local, 22 contextual and one an index. There are 17 flat default scenes, including seven of the chart comparisons. Four default aerials have conspicuous bright lines. Leaving them visible makes the breaks in evidence easier to inspect.

### Independent Coast Survey review

I checked each chart crop beside the default 1924 aerial and rendered oblique view in the [browser receipt](../../research/citywide/sheets-views.json). The later census-search fixes left all 55 image hashes unchanged.

| Pair | What the built comparison shows | Test still needed |
|---|---|---|
| C01 North Brother | A tilted perimeter and two west projections are visible. The flat model misses the dark roof pattern. | An independently surveyed island plan, without inferring occupants or dates |
| C02 Randall’s and Wards | Dark diagonal behind a thin light strip. The crop includes too little shore to establish a connection. | Dated channel cross sections and fill limits |
| C03 Astoria river edge | The fan of paths at a bank corner is visible. Raised candidates concentrate on the opposite edge. | A dated park plan or earlier bank survey |
| C04 Flushing Bay | Dense roofs meet a diagonal near the center. The tidal edge needed for comparison lies outside. | Recenter a second frame on a surveyed creek bend |
| C05 Governors Island | The ring and square court survive the white break. Raised walls leave the surrounding earthwork flat. | [Hilton plan and redraw audit](CITY_SHEETS_ISLANDS.md), then new withheld points away from both fit centers |
| C06 Wallabout | Long parallel strips and a dark slip dominate the aerial. Most volumes sit below them. | Identify each slip independently with a yard plan |
| C07 Fresh Kills | A broad bend and thinner winding trace. The flat aerial does not identify a branch. | An intermediate survey with a distinctive tributary junction |
| C08 Western Jamaica Bay | The white edge rotates with the image. Thin winding marks cannot identify an island. | Overlap beyond the seam plus tidal stage |
| C09 Fort Hamilton | A branching road and two light roofs, no matching raised model. | Georeferenced fort plan with road controls |
| C10 Narrows | The angular enclosure above the white line and buildings below it are distinct. | Test alignment separately on the two sides |
| C11 Rikers | A dark angle cuts through two light areas. No complete outline. | A dated perimeter before any area estimate |
| C12 Coney Island | Parallel bands, one raised strip and a sharp vertical break. | Resolve the break and inlet location separately |
| C13 Lower Manhattan | Courtyards and towers over a block pattern. The chart patch supplies an index only. | Block-scale independent evidence |
| C14 Hunts Point | A diagonal crosses relatively open rectangles. Most raised records lie toward one edge. | A local plan covering both junctions and the missing shoreline |

### District search and timeline

The [geography audit](CITY_SHEETS_DISTRICTS.md) covers 10,844 NYC identifiers. The [county register](../../scripts/city_sheet_register.py) changes only map review status in the finding aid. It retains 10,773 page links, 71 unassigned entries and two printed corrections. The old state index text still said Queens and Sharon on those two corrected records. I rechecked both page images. Search now uses bounded summaries of [Manhattan page 499](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0031/New_York-0031_0505.jpg) and [Richmond page 10](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0043/New_York-0043_0010.jpg). The reader suppresses seven additional suspect descriptions pending print checks. Their original page leads remain marked. District 41-1695 has no assigned page. No person schedules enter this reader.

**Timeline** exposes 31,440 open questions across 262 modern planning units, ten eras and twelve tracks. Eight extra locations stay separate from that count. Of 297 archive entries, 291 have an unambiguous year label for navigation. Six stay outside the era filter. Publication, survey and exposure can differ. Regional records do not establish local coverage. Before 1609 the reader foregrounds regional texts and permissions. No speculative sensitive locations are added.

## Replay, rebuild and inspect

Use the same Python environment as [Block history](CITY_BLOCKS.md), Chromium, Playwright, Pillow, PyMuPDF, ReportLab and the locked viewer dependencies. Keep all imagery and generated readers outside the working tree. Extract the two reader ZIPs and the QA ZIP separately. Set R to the full handoff, M to mobile, Q to QA and RUN to a new private working folder. Run from the checkout. The packaged launcher also runs from each extracted reader directory.

```sh
python scripts/serve_phase_reader.py --five "$M/Five-boroughs.html"
python scripts/serve_phase_reader.py --pairs "$M/Map-pairs.html"
python scripts/serve_phase_reader.py --atlas "$R/City-atlas.html"
```

Run one launcher at a time and press Ctrl+C to close. The launcher verifies the reviewed HTML and serves only that reader to the local device. A file preview that blocks JavaScript cannot run 3D. The temporary Cloud route is separate and requires the owner's authenticated session. A rebuild of the dev server or loss of temporary storage can remove it. No public deployment is required.

```sh
mkdir -p "$RUN"
(cd viewer && node build-city.mjs "$RUN/reader.js" --sheets && node build-city.mjs "$RUN/quick.js" --quick)
python scripts/city_sheet_index.py "$R/City-atlas.html" "$M/Map-pairs.html" "$RUN/Pair-index.csv" --rebuild "$RUN/reader.js"
cmp "$RUN/Pair-index.csv" "$R/Pair-index.csv"
python scripts/city_sheet_quick.py "$M/Map-pairs.html" "$RUN/quick.js" "$RUN/Five-boroughs.html"
cmp "$RUN/Five-boroughs.html" "$M/Five-boroughs.html"
python scripts/qa_sheet_quick.py "$RUN/Five-boroughs.html" "$RUN/quick"
python scripts/qa_city_sheets.py "$R/City-atlas.html" "$RUN/captures"
python scripts/qa_sheet_controls.py "$R/City-atlas.html" "$RUN/controls"
python scripts/qa_sheet_controls.py "$M/Map-pairs.html" "$RUN/pocket"
python scripts/qa_sheets_north.py "$R/City-atlas.html" "$RUN/north"
python scripts/qa_sheets_south.py "$R/City-atlas.html" "$RUN/south"
python scripts/city_sheet_book.py "$Q/captures" "$RUN/book"
```

The packaged payloads rebuild byte for byte with the checked engine. Rasterization can vary with browser and GPU. Compare differences before replacing any receipt. For source processing use the prior [Blocks](CITY_BLOCKS.md) and [Survey](CITY_SURVEY.md) releases. Keep their build revisions fixed. Set BLOCKS and SURVEY to their extracted directories, NY to the pinned geographic index, and cache the [41 county images](../../research/citywide/census-index.json) under RUN/maps and [four early charts](../../research/citywide/sheets-coast.json) under RUN/early. Use the file names and SHA-256 values in the record files. Do not use population schedules.

```sh
python scripts/city_sheet_register.py "$RUN/maps" "$BLOCKS/1950-districts.csv" "$RUN/register"
python scripts/city_sheets.py images "$RUN"
python scripts/city_sheets.py reader "$BLOCKS/ChronoNYC-Blocks.html" "$SURVEY/ChronoNYC-Survey.html" "$RUN" "$NY" "$BLOCKS/1950-districts.csv" "$R/Queue.csv" "$RUN/reader.js" "$RUN/City-atlas.html"
```

Repeat the last command with a different output name and `--compact`. The [source receipts](../../research/citywide/sheets-images.json) check both reduced images and the full source hashes. A new scan or changed crop needs visual review.

## What passed

The [390 and 1,366 px tests](../../research/citywide/sheets-controls.json) and [360 px tests](../../research/citywide/sheets-pocket.json) covered the four pilot selections, calendar, gap and correction searches, maps, links and 3D. The timeline originally compressed all ten labels together on mobile. The corrected row scrolls, and each label is tested for fit. Both readers passed 220 date settings with identical plan counts and warnings. Independent year tests and sparse-volume selection appear in the two regional reviews. All 55 primary comparisons and all 59 guide pages received visual review. No browser errors appeared in the passing tests. Physical devices, user authentication, full historical coverage and independent acceptance remain outstanding.

Research 22/22, Wave 6 5/5 and 11/11, Policy 279/279 with five locks and zero violations, 573 tests passed and TypeScript passed. No change to the public viewer assets, restricted source controls or protected files. Keep public Pages and R2 held. The current work advances [R1](CITYWIDE_HYPERPLAN.md) with zero of six rounds accepted.
