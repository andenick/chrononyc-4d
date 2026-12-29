# Seven aerial dates and 3D building records

**R1 is open. Zero of six rounds accepted.** This private companion to the [five-borough atlas](CITY_ATLAS.md) lets a reviewer look for buildings that are missing, misplaced, too tall or shown too early. The production viewer, its tiles and its protected structures are unchanged. The reader contains a local sample for each 2020 NYC planning area, four original pilot details and four island details. It does not provide continuous NYC coverage or establish historical placements.

## Start with a disagreement

Open the downloaded `ChronoNYC-3D.html` in a browser with WebGL 2. For an offline desktop check, keep only that file in a private directory, run `python -m http.server 8090 --bind 127.0.0.1` there and open `http://127.0.0.1:8090/ChronoNYC-3D.html`. Following a source link leaves the reader. Phone file previewers may disable scripts. The two PDFs work without WebGL.

1. Pick **Astoria · 33rd St & 31st Ave**, choose **1924** and inspect **Aerial**. Look near the lower center for the pale area with paths.
2. Choose **Date candidates · both registers** and compare **Outlines**. Two rows cross the pale area. Tap an outline to read the record. Some report construction in 1921.
3. Choose **3D**, drag to orbit, pinch to zoom, tap a volume and use **Fit** to reset. The selected buildings rise above the tract. Try to disprove this placement with a period lot map and a separately dated flight.
4. At **Charlotte Street** in 1924 the error runs in the opposite direction. Six solids leave visible roof rows unmodeled. At **Union Square** look southeast of the park in 1951. At **Eastern Parkway** check the apparent construction site at 1 Grand Army Plaza in 2008 before accepting the full tower.

The first page of `Eight-Places.pdf` explains the views. The next 56 pages compare actual browser captures for [Union Square and Astoria](CITY_PILOT_MN_QN.md), [Charlotte Street and Eastern Parkway](CITY_PILOT_BX_BK.md) and [four islands](CITY_ISLAND_REVIEW.md). In `Neighborhoods.pdf` use the borough bookmarks to locate any of the 262 samples. Each page compares three early-2000s images and a 2024 reference. Select an image to inspect its source. Page 143 shows why the 2001–02 Randall's Island frame is unusable.

## Two parcel checks

[Astoria block 623](CITY_ASTORIA.md) has eight pairs of front and rear records with the same reported year. Two of the tested rows are neighbors, each with its own shorter rear counterpart. A lot-level date cannot establish their separate histories. On [Charlotte Street](CITY_CHARLOTTE.md), the 1920 text describes three 40-foot frontages. The 1924 strip repeats at roughly that distance. None of the intersecting current records predates 1985. The exploratory strip used the known dimensions to choose the search and cannot serve as an independent test. Both checks are reproducible from the [pinned data](../../research/citywide/1924-checks.json).

## Evidence accounting

| Coverage | Verification | Remaining uncertainty |
|---|---|---|
| 270 windows × 7 dates | [1,890 aerial checks](../../research/citywide/model-sweep.json) across 1924, 1951, 1996, 2001–02, 2006, 2008 and 2024 | Nine missing, one opaque white blank and seven partial frames. White scan marks can occur elsewhere. |
| 262 planning samples × 7 dates | 1,048 earlier four-date slots and 786 intermediate slots with comparative readings | Observations span dates. These are about 460 m samples, sometimes mostly outside a modern boundary. |
| 8 details × 7 dates | 56 visual comparisons of aerial, plan and 3D. All 168 captured scenes matched before and after the interface revision. | A copied source, a map revision and repeated renders cannot serve as independent controls. |
| 540 building queries | [Input replay](CITY_INPUT_QA.md) checked responses, clipping and 731,035 projected interior coordinate pairs | Results may overlap across windows. Clipped parts, dates, holes, heights and missing records need separate review. |
| 270 3D scenes | 249 windows have current volumes, one has only retired volumes and 20 have neither. Browser traversal checked current and 1951 candidate volume counts. | The full 1,890-frame sweep checks aerial display. Only the eight detailed sites have three-view visual readings on all seven dates. |

In `Review-index.csv` each row names its survey, observation, counts and next check. Planning samples link to image and building questions in the [31,440-question grid](CITYWIDE_HYPERPLAN.md). The 56 detail cases have their own IDs. All rows remain open. Preserve the different levels of review.

[Current](https://data.cityofnewyork.us/d/5zhs-2jue) and [retired](https://data.cityofnewyork.us/d/ipkp-snf6) layers span all reported dates. Cyan identifies current, orange retired. The date filter requires construction strictly before the mosaic and demolition strictly after its end for retired entries. It excludes unknown years and same-year boundaries. Both years of the 2001–02 composite must fit. A record may describe a later alteration. The height is the reported roof height over a flat base. Missing heights stay in plan. The Arch stays in plan only to avoid a false solid across the archway. No window, facade, terrain or material is inferred.

The [island register](CITY_ISLANDS.md) adds six USGS details, four photo previews and one withheld plate. The 1951 landing is closer to the 1955 Hoffman symbol than to Swinburne's. A second T-shaped landing exists. The bright point north of South Brother could be an offshore light. Both identifications remain tentative. The [gap investigation](CITY_GAPS.md) and [intermediate surveys](CITY_INTERVENING.md) preserve unresolved exposures, survey dates and rights limits. Keep imagery, comparisons and exports private. Preserve item credits. Do not publish, mirror to Drive, enable restricted extractors or treat the reader as release approval.

## Rebuild outside the repository

Use the Python and Chromium environment in [the atlas replay](CITY_REPLAY.md), ReportLab 4.4.9, DejaVu fonts, GDAL 3.10.3 with PDF support, Node and the viewer lockfile. From the repository root, set ZZ to the original unsynced tile directory and RV to the private comparison cache. Use absolute paths. For a new private acquisition, create both directories and run this block only with authorized source access. Preserve first retrieval receipts, especially the 32 HTTP 404 responses. Public registers can change. Stop and resolve mismatches before using a new snapshot.

```bash
python scripts/city_sample.py "$ZZ" --fetch
python scripts/city_frames.py "$RV" "$ZZ" --fetch
python scripts/city_frames.py "$RV" "$ZZ" --retired --fetch
python scripts/city_island_replay.py "$RV/islands" "$RV/islands" --fetch
```

With original inputs, retrieval logs and installed viewer dependencies, start here for offline reproduction. Use fresh output directories on a second run. The dated table rows in the three review reports supply the reader's visual notes. A change to a review can change the HTML digest.

```bash
set -e
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
python scripts/city_model.py stage "$RV" "$ZZ" "$RV/all"
cmp "$RV/all/manifest.json" research/citywide/frame-sources.json
python scripts/qa_city_inputs.py "$RV/all" "$RV" "$ZZ" "$RV/qa-inputs.json"
(cd viewer && node build-city.mjs "$RV/bundle.js")
python scripts/city_model.py render "$RV/all" "$RV/bundle.js" "$RV/ChronoNYC-3D.html"
python scripts/qa_city_compare.py "$RV/ChronoNYC-3D.html" "$RV/verified"
python scripts/qa_city_traverse.py "$RV/ChronoNYC-3D.html" "$RV/all" "$RV/sweep.json"
python scripts/qa_city_pick.py "$RV/ChronoNYC-3D.html" "$RV/final-picks"
python scripts/city_proof.py "$RV/ChronoNYC-3D.html" "$RV/verified" "$RV/Eight-Places.pdf"
python scripts/city_review_index.py "$RV/all" "$RV/Review-index.csv"
python scripts/city_interim_book.py "$RV/all" "$RV/Neighborhoods.pdf"
python scripts/qa_city_interim.py "$RV/all" "$RV/Review-index.csv" "$RV/Neighborhoods.pdf"
python scripts/city_1924.py "$RV" > "$RV/1924.json"
cmp "$RV/1924.json" research/citywide/1924-checks.json
```

The [field guide audit](../../research/citywide/field-guide-qa.json) reconciled 1,048 image links, 524 terms links and 1,047 embedded images against the staged data. One unusable white image appears as a labeled gap. The largest mean absolute RGB channel error after PDF compression was 4.35 on a 0–255 scale. Cross-review corrected a shape and color interpretation at QN0103 and a courtyard inference at BK0201. The study book now has eight destinations, return navigation, survey credits and dated comparison links for the island maps. Zoom in to read warnings inside the screen captures.

Tested HTML SHA-256 `5a821e78b334efcbd68793c115a38fc080d59b378f55157b8295d50be25591ad`. Compare the [first](../../research/citywide/model-before-review.json) and [final](../../research/citywide/model-interactions.json) captures and the [360 px touch report](../../research/citywide/model-touch.json). Chromium emulated touch at 360 and 390 px and desktop at 1360 px. Physical phone access and hosting remain unverified.

Project gates passed with 22 research artifacts, 5 schemas, 11 findings, 279 tiles, 5 protected structures, zero policy violations, 480 pytest passes and a clean TypeScript check. One AnyIO deprecation warning remains. Deployment is held. No historical approval or community sign-off follows from these checks.
