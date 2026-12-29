# New York on the map

For a byte-for-byte rebuild of the Survey edition use commit `6b3495a5d33d0d3eb86436a2b0c6213314cfea5b`. The shared reader has since changed for [Block history](CITY_BLOCKS.md).

**Private R1 study. Zero of six rounds accepted.** The [survey reader](../../scripts/city_survey.py) adds six USGS sheets to the [fourteen-survey edition](CITY_PHASES.md). The 270 windows include all 262 modern planning areas, four pilot windows and four island details. Inclusion means one selected area of ground, often only a few hundred metres across. Gaps in source coverage, geography and date remain substantial.

## Read on a phone

Start with **Four-pilots.pdf** or use the five borough buttons in **New-York-on-the-map.pdf**. Tap a site to see the early map and 1924 aerial at the same extent. Below them are the wider map, dated outlines and a tilted 3D view. Tap the sheet name for the USGS scan, the aerial for the central source tile, and the two right-hand lower panels for the current and retired register queries. External links need a connection. The full CSV supplies every tile URL. The borough label returns to the corresponding index page.

**Four-pilots.html** contains all 56 pilot aerial dates and four early maps in a smaller copy of the reader. Use the place selector, tap **3D**, drag to orbit and pinch to zoom. Tap a roof to inspect its record. Tap **Early map** to return to 1924 in split view. Move the slider or choose Map, Split, 1924 or Wider map. In the wider view the white box marks the smaller comparison. A year button replaces the aerial. The written map observation always refers to 1924. The archive, other windows and replay links are available in **ChronoNYC-Survey.html**.

The downloadable HTML requires WebGL 2, DecompressionStream and a browser that runs scripts. Some phone file previews prevent this. The supplied Python launcher checks the receipt and serves only the requested page on the same device. Extract the handoff and run `python3 serve_phase_reader.py --pilots` or `python3 serve_phase_reader.py --survey`. Open the printed loopback address there. The launcher provides no shared URL. Tests used Chromium touch emulation, with no signed-in handset or physical phone test.

## Evidence and limits

| Source | Use | Limit |
|---|---|---|
| [Harlem 1891](CITY_NORTH_MAP.md) | Astoria and Charlotte Street | Surveyed 1888–89. Contours, route marks and broad groups cannot date a dwelling. |
| [Brooklyn 1898](CITY_EARLY_MAP.md) | Union Square and Eastern Parkway | Surveyed 1888–89 and 1897. Park marks and later aerial marks can differ by 49–71 m. |
| [Staten Island and Paterson](CITY_WEST_MAP.md) | Western coverage and Hudson joins | Review the neatlines and the underlying survey dates separately for each sheet. |
| [Hempstead and Oyster Bay](CITY_EAST_MAP.md) | Eastern and coastal Queens | Compare unresolved edges with an independent shoreline. Exclude later shoreline revisions. |
| [1924 and later imagery](CITY_PHASES.md) | Mosaics and cropped reference views with active and retired footprints | Layer years may cover several flights. The 3D comparison uses filtered records and a flat base. It cannot supply independent evidence of height or demolition. |

The [map manifest](../../research/citywide/early-sources.json) records the USGS URLs, publication and survey dates, SHA-256 digests, embedded registration and coverage by window. These six public-domain US sheets were cropped and reprojected. The [source builder](../../scripts/city_early_sources.py) checks bytes, XML constraints and projection fields before sampling. It projects a four-by-four mesh through the specified WGS84 to NAD27 transformation and each sheet’s polyconic grid. Samples outside the embedded neatline are excluded. Each 352-pixel context is reduced to 176 pixels. The central half spans the aerial. Enlarging the small map cannot resolve new detail.

Twenty-three wider views include seams. Nine focused windows use two sheets. No unfilled cells or shared pixels occurred at this sampling resolution. The [independent registration check](CITY_SURVEY_REGISTRATION.md) tested 295 stored center positions, the coverage masks and shifted and mirrored raster controls. The two implementations agree closely on digital coordinates. Printed corner differences reach 14.5 m. Neither test supplies independent ground control.

The [270 browser records](../../research/citywide/early-views.json) preserve the exact image hashes, source URLs, warnings and readings. One 1924 view, QN8492, has no usable image. In the first run the empty aerial used a colored fill in one canvas and transparency in the other. Both now clear to transparency so the missing-image pattern remains visible. Eleven other cases flag bright lines and one flags broad white areas. Within the 269 opaque frames, 62 show no raised volumes. At BK1801 the stripe described as a seam should be read as a candidate scan artifact. Its origin remains uncertain.

Read [the ten challenges](CITY_SURVEY_CHALLENGE.md) and [coverage audit](CITY_SURVEY_GAPS.md) before acting on the notes. An apparent gap in Charlotte Street’s 1924 model and questionable rows across pale ground in Astoria need different evidence. The same caution applies to Brownsville and South Ozone Park. Do not promote these readings to factual dates. The Arch, historic transit and community decisions remain open.

## Reproduce the review

Use the matching commit, private files outside the repository and the dependencies from [Field replay](CITY_FIELD_REPLAY.md). Use a new unsynced directory with space for the images. For a fresh map build supply the six exact GeoPDFs in `$RUN/sources/<USGS ID>.pdf` using the manifest URLs. PyMuPDF, PyProj, NumPy, Shapely, Pillow and DejaVu fonts are needed. For a map rendering replay without the original scans, begin with the pinned full reader and skip the first four commands. The independent sheet check requires the scans, SciPy and GDAL with PDF support.

```bash
python scripts/city_early_sources.py "$RUN"
python scripts/check_early_registration.py "$RUN" > "$RUN/registration.json"
(cd viewer && node build-city.mjs "$RUN/compiled.js")
python scripts/city_survey.py "$PHASES" "$RUN" "$RUN/compiled.js" "$READER"

python scripts/city_survey_pilots.py "$READER" "$RUN/Four-pilots.html"
python scripts/city_field_recover.py --survey "$READER" "$RUN/all"
python scripts/city_phase_index.py --survey "$READER" "$RUN/Citywide-review.csv"
python scripts/qa_city_early.py "$READER" "$RUN/verified"
python scripts/qa_survey_ui.py "$READER" "$RUN/ui"
python scripts/qa_city_pick.py "$READER" "$RUN/touch"
python scripts/qa_city_field.py "$READER" "$RUN/parent"
python scripts/qa_city_traverse.py "$READER" "$RUN/all" "$RUN/sweep.json" --field --phases
python scripts/qa_phase_launcher.py "$READER" "$RUN/launcher" --survey
python scripts/qa_survey_pilots.py "$RUN/Four-pilots.html" "$RUN/pocket"
python scripts/qa_city_pick.py "$RUN/Four-pilots.html" "$RUN/pocket-picks"
python scripts/city_survey_book.py "$RUN/Citywide-review.csv" "$RUN/verified" "$RUN/books"
```

Set RUN, PHASES and READER to absolute paths beforehand. PHASES points to the preceding private HTML. The full reader is 63,859,572 bytes. Do not expand it in place. Partition subsequent work by geography and date, preserve the manifests and recheck storage budgets. The final [book receipt](../../research/citywide/early-book.json) requires the matching browser version and captures. Reinspect browser output differences before accepting changed pins.

## Recorded checks

- All 270 final five-panel strips matched the inspected drafts, including the five rerun after the missing-image correction. All 270 readings and contributor links were checked in the app. The [1924 comparison](../../research/citywide/early-views.json) is separate from the [2,002 aerial slots](../../research/citywide/early-sweep.json). The original seven-date payload and complete chronology CSV were recovered byte for byte.
- At 360, 390 and 1360 pixels, the [survey controls](../../research/citywide/early-ui.json) and [previous features](../../research/citywide/early-parent.json) passed. [Plan and 3D selections](../../research/citywide/early-touch.json) passed at all four pilots. The [loopback launcher](../../research/citywide/early-launcher.json) opened the reader and rejected unrelated paths and host names. Nineteen offline scenes matched the previous edition’s inner pixels.
- The compact edition omits the archive and duplicate menus. The first narrow layout clipped the end of the Astoria label. Moving Early map to the header freed the full selector width. [All 60 central regions](../../research/citywide/early-layout.json) matched after this change, excluding badges and controls. The [compact run](../../research/citywide/early-pilots.json) compared all 56 3D counts to the prior detailed records and checked four early map notes. [Touch picking](../../research/citywide/early-pilot-picks.json) passed in both modes.
- The 288-page atlas and five-page phone excerpt were rendered and checked for images, references, text bounds and reachable pages. The first covers 270 windows, with 17 borough index pages and a front page. The books contain reduced browser captures. They do not replace the scans.
- Research 22/22, Wave 6 5/5 and 11/11, Policy v2.0 279/279 with five protected structures and zero violations, TypeScript and 527 tests passed. One third-party deprecation warning remained. Production budgets remain 14.68 MB active and 19.01 MB total. No public release or new Drive dataset.
