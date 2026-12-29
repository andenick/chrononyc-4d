# Read the five boroughs in 3D

**Round one remains open. No rounds accepted.** This is a private comparison of aerial photographs and candidate buildings. It covers seven dates in a local window for each of 262 planning areas, plus eight details. The [longer historical program](CITYWIDE_HYPERPLAN.md) still has 31,440 open research questions. A neighborhood sample cannot stand for all its streets or past residents.

## Try a comparison

Open the downloaded `ChronoNYC-Field.html` in a current WebGL 2 browser. File previewers on phones may disable JavaScript. The borough PDFs provide the same aerial, plan and 3D comparisons in a vertically scrollable format without JavaScript. Pick a bookmark and zoom into a row. Tapping the left, middle or right image opens the aerial tile, current register or retired register respectively. Those links require an internet connection. The private study works offline.

Use **Map** to choose a planning area, a red detail point or a list entry. The ring marks the open window. Narrow the list by borough, image gaps, scan warnings, absent heights or local sources. The eight red points overlap at some scales, so use the list for small islands. A single appearance on this map is a location index. Boundaries represent NYC Planning's 2020 units and cannot establish earlier coastlines, municipal borders or ownership.

**Aerial** shows the photograph. **Outlines** adds recorded footprints. **3D** uses provisional heights. Drag, pinch or scroll, then tap a building to see the underlying row. Use **Fit** for the standard camera. Choose **Date candidates** for the cases in the guides. The two unfiltered registers include rows from other dates. The date filter, strict composite-year handling and protected Arch override follow [the seven-date study](CITY_MODEL.md). A [documented exception at City College](CITY_OVAL.md) excludes three current records from earlier dates. The review panel breaks down excluded rows and identifies missing heights. The map flags 12 windows with image gaps and separately lists 19 windows with fully opaque frames requiring scan checks. A window can appear in both filters.

Click **Reopen this view at the default camera** to set a local fragment. Reopening the same reader with the fragment replays the place, date, visualization and register. It resets the arbitrary tilt and selected building. Examples follow.

| Fragment after the file name | What to challenge |
|---|---|
| `#astoria_33_31/1924/orbit/dated` | [Front and rear structures on adjoining lots](CITY_ASTORIA.md) rise over a pale tract. |
| `#charlotte_st/1924/plan/dated` | [A 1920 property record](CITY_CHARLOTTE.md) supports a frontage sequence absent from the six modeled volumes. |
| `#union_square/1951/photo/dated` | Compare the southeast wedge with [the historical and modern register gaps](CITY_PILOT_MN_QN.md). |
| `#eastern_pkwy/2008/orbit/dated` | [Check the tower site](CITY_PILOT_BX_BK.md) before accepting its final height at the time of exposure. |
| `#MN0902/1996/orbit/dated` | Compare the corrected track with the all-dates register. The western science building stood over the track in the initial render. |
| `#BK1091/1924/plan/dated` | Compare the diagonal and marsh pattern with the [1898 Staten Island quadrangle](CITY_1898.md). |
| `#MN1191/2001/photo/now` | The 2001–02 source is white. It cannot be used to infer land use. |
| `#SI9591-2/1996/plan/old` | A register can have data while [the photograph is unavailable](CITY_ISLAND_REVIEW.md). |

## What is in the archive

The **Archive** tab searches 297 records with 280 reduced previews and 17 metadata-only records. It brings the [earlier 263 records](CITY_ATLAS.md) into the reader, adds six map details from a single 1898 sheet and 28 other distinct records. The island panels also retain the eleven earlier [paired-island references](CITY_ISLANDS.md). These counts include maps, illustrations and secondary views. Multiple reproductions, crops or related exposures are not independent evidence.

* [Seven earlier items](../../research/citywide/areas-early.json) include a plan, an illustration and photographs. The Hoffman hospital view shows staggered hipped roofs. The island aerial also shows rows of buildings, but it cannot identify each roof from this angle. Broad Channel photographs are wider Jamaica Bay context. Three records remain metadata only.
* [Twenty-two later leads](../../research/citywide/areas-postwar.json) include a duplicate of NAID 547922. Twenty-one enter the archive, including two metadata-only records. A Navy image shows intersecting paved strips at Floyd Bennett Field. A 1973 series shows a crane, carts and a working edge at the Staten Island landfill. Moving machines do not fix a contour or facility footprint. A photograph of barges belongs to the citywide transport record. Its destination cannot locate the camera. Breezy Point photographs show apartment shells in different conditions. Do not infer that two photographs show the same structure.
* The **Land** tab keeps regional Indigenous histories, stewardship and environmental references separate. It retains the [publisher, subject, scope and limits](../../research/citywide/landscape.csv). No precontact building, settlement or sensitive site is placed by the reader.

Only records with specific context links have a related-view button. Even those links do not register the camera. A photo's title can describe a route, a whole island, or an archive assignment. Preserve historical labels, variants, issue dates, authors, credits and item-specific restrictions. Keep all generated guides, captures and readers private and outside the public tree.

## What was checked

The [replay guide](CITY_FIELD_REPLAY.md) covers both a rebuild from separately held evidence and recovery from the reader alone. The latter reproduced the original 270-window study stage byte for byte. A seven-date repeat at SI9591 from recovered data also matched the original canvas strips exactly.

* [Planning areas](../../research/citywide/scene-strips.json) cover 262 windows × 7 dates × 3 canvases. Four review assignments produced 1,834 short notes on reduced contact sheets. The team compared north-up source imagery, filtered outlines and the tilted model. These are visual leads at the displayed resolution. The [campus replay](../../research/citywide/scene-campus.json) supersedes the seven original MN0902 captures for the final guide.
* [Detailed comparisons](../../research/citywide/scene-details.json) add 8 windows × 7 dates × 3 views. For each pilot, touch emulation exercised rotation, zoom and camera reset. The [narrow screen test](../../research/citywide/scene-touch.json) selected records on the plan and in 3D in each original area. The reader uses simplified footprint extrusions. Production assets remain separate. No historic detail can be inferred from a model's flat cap. The studies do not establish physical phone performance or remote access.
* [Reader traversal](../../research/citywide/scene-sweep.json) verified all 1,890 dates, notes and replay links, plus current and 1951 volume counts at every window. The count of 86,144 unfiltered current volumes counts appearances, including clipped and potentially repeated shapes. Of 270 windows, 249 have current volumes, one has only retired heights and 20 have no usable heights. Nine frames lack imagery, one opaque white frame is hidden and seven have partial opacity. Rendered coverage is not a guarantee of historical accuracy.
* [Archive and navigation](../../research/citywide/scene-ui.json) passed in Chromium at 360, 390 and 1,360 pixels with no page or console errors. [Book checks](../../research/citywide/scene-books-qa.json) covered 262 pages, seven dated strips per page and 6,026 links. The checks compare the link target and its position. They cannot guarantee future availability of an external server. The largest per-strip mean absolute RGB difference between the reduced aerial capture and the independently resized staged image was 4.1603 on a 0–255 scale. This measures resampling error. Geographic error requires survey control.
* The research gate passed 22 checks. Wave 6 passed five schema checks and eleven findings. Reconstruction Policy v2.0 passed 279 tiles and all five protected structures with zero violations. Active and total material loads remained 14.68 and 19.01 MB. TypeScript passed. The Python suite passed 488 tests with a pytest deprecation warning from AnyIO.

## Where to start on a phone

Open the one-page City College comparison or the eight-place guide. In the borough PDFs, bookmarks lead to the following readings.

| Guide | Page | Question |
|---|---:|---|
| Manhattan | 19 | How did [the later science buildings](CITY_OVAL.md) end up on the running track? |
| Brooklyn | 38 | Why do [housing outlines](CITY_BK1061.md) cross a playing field? |
| Bronx | 50 | Is [the park surface](CITY_BX0491.md) also the roof of a garage? |
| Queens | 43 | Which [terminal generation](CITY_AIRPORTS.md) belongs over the 1951 apron? |
| Staten Island | 4 | How did [the Fresh Kills channel and crossing](CITY_1898.md) change? |

The [independent checks](CITY_CROSSCHECK.md) include missing heights, a year boundary, a blank source and unmodeled infrastructure. They sample the results. There is no second reviewer for every individual reading yet. The [next investigation](CITYWIDE_HYPERPLAN.md#next-investigation-after-the-field-reader) retains the publication hold and the open historical questions.
