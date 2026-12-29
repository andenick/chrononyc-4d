# Fourteen surveys of New York

For a byte-identical rebuild of this edition use revision `cf737fb3adaad661e7cbe9b4a0d4772f28b508a4`. The [later map comparison](CITY_SURVEY.md) adds six historical survey sheets.

**Private R1 comparison study. Zero of six rounds accepted.** The new edition has 2,002 location and survey combinations. It retains the [Field reader](CITY_FIELD.md) and its 297 searchable archive records. Sixteen windows now have fourteen surveys. The other 254 keep seven. A missing image still occupies a slot. Each local sample covers only part of its modern planning area.

## Inspect the differences

On a phone, start with the index of **New-York-from-Above.pdf**. Tap a period next to a location. Each row shows the aerial, dated outlines and a tilted 3D comparison rendered by the app. Tap the three images to open the aerial service, current footprint query and retired footprint query respectively. The first six before-and-after examples use those same links. Exact tile URLs, warnings, observations, hashes and replay fragments are in **Fourteen-surveys.csv**. Source links require a connection.

For 3D, extract the private handoff. In that folder run `python3 serve_phase_reader.py` and open the printed address on the same device in a browser with JavaScript, WebGL 2 and DecompressionStream. The Python launcher checks the reader digest and serves only that page on loopback. Stop it with Ctrl+C. The printed address will not work on another device. The managed Chromium session blocked direct file navigation. Phone file previewers can also disable scripts. Use the PDFs when a suitable browser and launcher are unavailable.

Select **Explore 14-date studies**, choose a site and press **3D**. Drag to orbit, pinch to zoom and tap a roof. Choose a second date and **Swap dates** to keep the same camera. **Before review** restores the source date filter and the solid roofs. **After review** restores the reviewed candidates. The current and retired registers remain available separately. Leaving a fourteen-date study for a site without that survey shows a fallback notice and selects 2024.

| Try after the filename | What to inspect | What stays unresolved |
|---|---|---|
| `#astoria_33_31/2012/orbit/dated` | Compare the southwest gap in 2010, the bright strip in 2012 and the outlined roof in 2014 | Completion date |
| `#union_square/2018/plan/dated` | Dense foliage hides paths in the earlier June flights. Compare against 2022 | Seasonal visibility and roof edges |
| `#charlotte_st/2012/plan/dated` | Yard markings beside the recessed northern block stay on the aerial | Earlier addresses and community interpretation |
| `#eastern_pkwy/2024/orbit/dated` | Compare across the plaza and inspect the Arch footprint in plan | Arch shadow and rail alignment. A solid extrusion would fill the opening |
| `#MN0902/2012/plan/dated` | Two curved bands emerge where a track once stood. The 2014 survey also supports comparing the wing outlines | Neither survey proves full heights, a low connector or the [disputed construction year](CITY_OVAL.md) |
| `#BK1061/1996/orbit/dated` | [Nine shapes crossing ball fields](CITY_DOUBLEDAY.md) disappear in two surveys. Four other 2006 shapes lose their heights | Phased construction and possible predecessor buildings |
| `#BX0491/2024/orbit/dated` | [Track and courts](CITY_DECK.md) remain visible on the upper surface. The 2010 aerial already shows the oval before the strict date filter admits the garage | Deck level, footprint and dates |
| `#QN0707/2012/orbit/dated` | [Municipal Lot 1](CITY_FLUSHING.md) has parking on a second level. Compare 2018 and 2020 without the projection | Height and boundaries during phased removal |
| `#QN8081/1951/orbit/dated` | The later airport arms and loop tower would obscure earlier apron and other surfaces | The 2008 tower and 2020 piers still need independent controls |
| `#QN8381/2006/orbit/dated` | The JFK wedge survives only in plan after earlier exclusions. Compare the [independent flight checks](CITY_TERMINALS.md) | Extent of each terminal phase |

## How the comparisons were checked

Seven added NYC aerial mosaics cover 2010, 2012, 2014, 2016, 2018, 2020 and 2022. The [input audit](CITY_PHASE_INPUTS.md) checks all 112 frames independently, including 49 half-pixel crops. The 483 references resolve to 462 distinct tiles. Earlier and later surveys have different foliage and lighting. A mosaic name cannot date a single exposure. Swinburne has a southern gap in all seven added mosaics. The [older input audit](CITY_INPUT_QA.md) remains in force. Do not use tile export settings as a release permission.

For each of the sixteen selected windows, compare aerial, candidate plan and WebGL at each available survey. The private evidence archive contains the 224 three-panel captures, earlier views for all 32 changed cases and 32 contact sheets. Readings are split into [pilots](../../research/citywide/phases-pilots.txt), [islands](../../research/citywide/phases-islands.txt), [challenged sites](../../research/citywide/phases-sites.txt) and [controls](../../research/citywide/phases-controls.txt). Each line starts with the location ID, followed by the seven additional dates in order. Revised captions for earlier dates and the comparison decisions live in [the reader builder](../../scripts/city_phases.py). These overrides apply only to this private edition. The underlying registers and production viewer tiles are unchanged.

The review distinguishes 45 omitted footprint instances, nine further outlines with heights withheld and fourteen rooftop projections. These counts repeat the same features across multiple surveys. They compare with the original date filter, including the previous campus correction. The two rooftop tests map the cropped aerial to the upper faces of specific ID and BIN pairs only. The Bronx garage uses the 2012 through 2024 surveys. The Queens garage uses 2001–02 through 2016. The projected pixels come from the same background image and add no independent evidence for height. They help locate survey and building-record conflicts.

The [citywide traversal](../../research/citywide/phase-sweep.json) compares all 2,002 readings and aerial states, then checks both registers and a 1951 3D sample for every window. It finds nine missing aerials, one white scan and fourteen partially covered slots. There are 249 windows with current volumes, one with retired volumes only and twenty without either. A tilted plane may be the only available view. The [224 detailed replay records](../../research/citywide/phase-views.json) carry image digests, source links and counts. The other 254 locations retain prior readings. A full visual reinspection of all their historical details remains open.

The [1898 USGS sheet](CITY_EARLY_MAP.md) covers Union Square and the Brooklyn pilot. The other two windows are outside its bounds and appear only at 1924 in the separate booklet. Its printed controls and the visual map comparisons warrant different confidence levels. It supplies no new dated extrusion, no independent Arch shadow measurement and no new archive record in the app.

## Replay from ChronoNYC-Phases.html alone

Use the matching Git revision, the original private HTML bytes and the [Field replay environment](CITY_FIELD_REPLAY.md) from steps 1 and 7. Start at the repository root with offline dependencies and an unsynced temporary volume outside the checkout. No earlier reader, source cache or external requests are needed. The browser checks use local loopback and WebGL 2.

```bash
set -euo pipefail
umask 077
PY=/workspace/chrononyc-4d/.venv/bin/python
READER=/private/path/ChronoNYC-Phases.html
RUN="$(mktemp -d "${TMPDIR:-/tmp}/chrononyc-phases.XXXXXXXX")"
export TMPDIR="$RUN" PYTHONDONTWRITEBYTECODE=1 PROJ_NETWORK=OFF
unset PYTHONOPTIMIZE
"$PY" scripts/city_field_recover.py --phases "$READER" "$RUN/all"
cmp "$RUN/all/manifest.json" research/citywide/frame-sources.json
sha256sum "$RUN/all/payload.json"
"$PY" scripts/qa_city_field.py "$READER" "$RUN/ui"
"$PY" scripts/qa_city_traverse.py "$READER" "$RUN/all" "$RUN/sweep.json" --field --phases
"$PY" scripts/qa_city_phases.py "$READER" "$RUN/all" "$RUN/views"
```

Recovery checks the HTML against [the phase receipt](../../research/citywide/phase-views.json), separates the 112 additional frames in memory and verifies their metadata and combined photo digest. It checks all 270 original windows and the seven-date payload SHA-256 of `427a949972698bc8b929ad2f84cd76c4873818d979575eda846a9a1fcb377b7f` before writing a new private stage. The HTML keeps all 2,002 views. The replay reads the additional frames directly from it and tests the 16 expanded windows across 14 dates. This recovers reduced QA inputs only. Original tiles, high-resolution scans and approval decisions remain separate. Keep the recovered files and screenshots private.

A direct file test returned `ERR_BLOCKED_BY_ADMINISTRATOR` in managed Chromium. The separate `scripts/qa_phase_file.py --memory` test loads the identical HTML into an offline, touch-emulated page. It checks all four pilots and four other windows across 19 rendered states. Keep this separate from device access and the packaged launcher test. The private QA archive retains both the original failure and the results of the independent checks.

```bash
"$PY" scripts/qa_phase_launcher.py "$READER" "$RUN/launcher"
"$PY" scripts/qa_phase_file.py "$READER" "$RUN/memory" --memory
"$PY" scripts/city_phase_index.py "$READER" "$RUN/Citywide-review.csv"
```

For touch picking run `scripts/qa_city_pick.py "$READER" "$RUN/touch"` via the same Python interpreter. The linked book requires the pinned stage and browser report. Build it with `scripts/city_phase_book.py "$RUN/all" "$RUN/views" "$RUN/book"`. A different browser version may produce different JPEG bytes. Investigate differences before accepting any new pin. ReportLab, DejaVu fonts and PyMuPDF are required for the book.

## Rebuild from the previous edition

For an exact Field rebuild use revision `0d9663089793359ef1a551a27983197f5b0e5c8f` in a separate worktree. Return to this edition for these commands. Set FIELD to the private, byte-identical Field reader. Set CACHE to the private phase cache. When obtaining the sources for the first time, pass `--fetch` once to the acquisition script. The cache includes untracked tiles, metadata and reduced images. Keep it outside the repository.

```bash
"$PY" scripts/city_phase_sources.py "$CACHE"
cmp "$CACHE/phase-sources.json" research/citywide/phase-sources.json
"$PY" scripts/qa_city_phase_inputs.py "$CACHE" "$RUN/phase-qa.json"
cmp "$RUN/phase-qa.json" research/citywide/phase-qa.json
(cd viewer && node build-city.mjs "$RUN/viewer.js")
"$PY" scripts/city_phases.py "$FIELD" "$CACHE" "$RUN/viewer.js" "$RUN/rebuilt.html"
cmp "$READER" "$RUN/rebuilt.html"
```

No raw sources, generated readers, thumbnails or browser captures belong in Git. Hold Cloudflare Pages, R2 and Drive datasets. All geographical, rights, historical, policy, review and community gates in the [citywide program](CITYWIDE_HYPERPLAN.md) still apply.

## Acceptance record for this build

- [Mobile and desktop checks](../../research/citywide/phase-ui.json) exercised 360, 390 and 1,360 CSS pixels. At 360 pixels both [plan and 3D taps](../../research/citywide/phase-touch.json) found records at each original pilot.
- The first inspection found a clipped survey selector, a misleading field caption and an island with an unlabeled flat plane in the initial viewport. The final UI stacks filters, puts the location code first on non-pilot entries, explains the withheld rows and shows zero volumes on the canvas. [Capture comparison](../../research/citywide/phase-diff.json) verified that all 224 reviewed canvases and 32 register baselines survived the UI revision unchanged. Two earlier West Harlem and seven Flushing strips changed deliberately after the initial draft.
- The [private launcher](../../scripts/serve_phase_reader.py) served the pinned HTML on IPv4 loopback. It rejected an unexpected host name and data paths. After the browser loaded the page, network access was disabled. All 19 [launcher scenes](../../research/citywide/phase-launcher.json) matched the corresponding [in-memory checks](../../research/citywide/phase-offline.json) on the inner image region. This tests emulation. A physical phone, public site access and signed-in user routing remain untested here.
- The [book check](../../research/citywide/phase-book.json) covers 36 rendered pages, 224 comparison strips, six examples, links, page destinations and visible text bounds. To replay the supplementary historical booklet, obtain the [pinned USGS source](CITY_EARLY_MAP.md) and run `scripts/city_early_plate.py 139309_1898.pdf "$RUN/views" "$RUN/Brooklyn-1898.pdf"` with the same interpreter.
- Research passed 22/22, Wave 6 passed 5/5 and 11/11, reconstruction policy passed 279/279 with five zero-window locks and no violations. All 508 pytest cases passed with one third-party deprecation warning. The TypeScript check passed. Private comparisons have no effect on the production budgets of 14.68 MB active and 19.01 MB total.
