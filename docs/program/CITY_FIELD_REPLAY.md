# Rebuild the private ChronoNYC Field reader

For the original digest, use revision `0d9663089793359ef1a551a27983197f5b0e5c8f`. For the expanded reader follow [Fourteen surveys](CITY_PHASES.md).

This offline recipe produces **ChronoNYC-Field.html** from two verified readers, 23 additional approved private image inputs and one USGS sheet. Use the original private files or rebuild either predecessor below. The Git history contains code, notes and digest records. It does not contain the private media. Preserve the source credits, missing frames, metadata-only records and release holds. Nothing here publishes or uploads files.

## 1. Prepare an isolated build

Run all selected blocks in one Bash shell from the repository root at the Field revision. Replace the absolute paths with equivalent local paths. Keep the temporary directory and caches on a private, unsynced volume outside the checkout. Use the original HTML bytes extracted from the earlier private handoffs. A saved browser page may have different bytes.

| Input | Expected SHA-256 |
|---|---|
| Four-date atlas · `ChronoNYC.html` | `6e6aed66129d5fba3a4b78110f52dddc20279e79f178ef32051ea22223a99be2` |
| Seven-date model · `ChronoNYC-3D.html` | `5a821e78b334efcbd68793c115a38fc080d59b378f55157b8295d50be25591ad` |

The reference VM used Linux, CPython 3.12.14, zlib 1.3.2, Pillow 13.0.0 with libwebp 1.6.0, NumPy 2.3.5, Shapely 2.2.0, requests 2.34.2, pyproj 3.8.0 with PROJ 9.8.1 and PyMuPDF 1.26.6. Use Node 24.22.3, npm 11.19.1 and the viewer lockfile (Vite 8.4.6, Rolldown 1.6.0, Three.js 0.188.0). For an offline Python installation use the wheelhouse instructions in [the atlas replay](CITY_REPLAY.md). Re-rendering the older island sheets additionally requires GDAL 3.10.3 with PDF support. Keep PROJ data consistent because the NAD27 transformation affects crop positions.

```bash
set -euo pipefail
umask 077
REPO="$(pwd -P)"
PY=/workspace/chrononyc-4d/.venv/bin/python
TILES=/tmp/codex-swift/nyc-city
ARCHIVE="$TILES/relocated"
SURVEY=/tmp/codex-swift/nyc-revisit
EXTRA=/tmp/codex-swift/nyc-triples
ATLAS="$TILES/ChronoNYC.html"
MODEL="$SURVEY/ChronoNYC-3D.html"
RUN="$(mktemp -d "${TMPDIR:-/tmp}/chrononyc-field.XXXXXXXX")"
export TMPDIR="$RUN" PYTHONDONTWRITEBYTECODE=1 PROJ_NETWORK=OFF
unset PYTHONOPTIMIZE
printf 'Private output directory %s\n' "$RUN"

# Use in a fresh temporary viewer directory only.
prepare_viewer() {
    if [[ -d "$REPO/viewer/node_modules" ]] &&
       cmp -s "$REPO/viewer/package-lock.json" package-lock.json; then
        ln -s "$REPO/viewer/node_modules" node_modules
    else
        npm ci --offline --no-audit --no-fund
    fi
}
```

Use an installed dependency tree matching the lockfile or a populated offline npm cache. If both HTMLs are available skip to step 4. The working tree stays on the Field revision throughout.

## 2. Optional recovery of the four-date atlas

Use the measured private tile cache with `nta.geojson`, `local.json`, `city.json`, zoom-16 `YEAR-X-Y.tile` files and zoom-13 files in `overview/`. The five directories under `ARCHIVE` are `nyc-early`, `nyc-federal`, `nyc-photo`, `nyc-midcentury` and `nyc-modern`. They supply 251 permitted previews. For unmeasured tiles see [the sampling and measurement steps](CITY_REPLAY.md) at this revision.

```bash
A="$RUN/atlas-src"
mkdir "$A"
git archive 4bdc9e347afb04eff00a11534a6a117460402d0c \
    scripts research/citywide viewer/citywide.html | tar -x -C "$A"
ATLAS="$RUN/ChronoNYC.html"
(
    cd "$A"
    cmp "$TILES/local.json" research/citywide/local.json
    cmp "$TILES/city.json" research/citywide/city.json
    "$PY" scripts/city_replay.py "$ARCHIVE"
    "$PY" scripts/city_atlas.py "$TILES" "$ATLAS" --cache "$ARCHIVE" --require-notes
)
```

## 3. Optional recovery of the seven-date model

Use the [seven-date build](CITY_MODEL.md) at its original revision. It reads the [Manhattan and Queens](CITY_PILOT_MN_QN.md), [Bronx and Brooklyn](CITY_PILOT_BX_BK.md) and [island](CITY_ISLAND_REVIEW.md) review tables directly. Later edits to these tables or the viewer can change the digest.

The shortest route uses the original `SURVEY/all/{manifest,payload}.json` and ten approved island previews in `SURVEY/islands/`. To regenerate the staged files, use the original `TILES` boundary and zoom-16 tiles plus `SURVEY/aerial/`, `SURVEY/roofs/` and `SURVEY/retired/`. Preserve the original retrieval logs and the 32 unavailable responses described in the [input audit](CITY_INPUT_QA.md). Use the original six PDFs and four permitted photographs in `SURVEY/islands/` for island regeneration.

```bash
M="$RUN/model-src"
mkdir "$M"
git archive 21de74efed453abe7d719489ab3958eac9c8e4db \
    scripts research/citywide research/expansion/areas.json \
    docs/program/CITY_PILOT_MN_QN.md docs/program/CITY_PILOT_BX_BK.md \
    docs/program/CITY_ISLAND_REVIEW.md viewer/public/data/pilots_manifest.json \
    viewer/package.json viewer/package-lock.json viewer/build-city.mjs \
    viewer/city-compare.html viewer/city-compare.js | tar -x -C "$M"
MODEL="$RUN/ChronoNYC-3D.html"
STAGE="$SURVEY/all"
(
    cd "$M"
    # If rebuilding from raw caches, uncomment all three lines.
    # STAGE="$RUN/rebuilt/all"
    # "$PY" scripts/city_model.py stage "$SURVEY" "$TILES" "$STAGE"
    # "$PY" scripts/city_island_replay.py "$SURVEY/islands" "$RUN/rebuilt/islands"
    cmp "$STAGE/manifest.json" research/citywide/frame-sources.json
    (cd viewer && prepare_viewer && node build-city.mjs "$RUN/model.js")
    "$PY" scripts/city_model.py render "$STAGE" "$RUN/model.js" "$MODEL"
)
```

The renderer expects `islands/` beside the staging directory and validates the staged payload and preview hashes. Keep the complete stage. A geometry-only stage cannot replace it.

## 4. Verify the pinned readers and supplemental images

Under `EXTRA`, provide the four approved [earlier files](../../research/citywide/areas-early.json) in `historic/`, the 19 approved [postwar files](../../research/citywide/areas-postwar.json) in `modern/` and the [USGS source PDF](../../research/citywide/harbor-1898.json) at `early/255388.pdf`. The names and hashes come from the registers. The commands copy only the required originals into a fresh directory, verify them and independently render six map details. See [the 1898 controls](CITY_1898.md) for their limits.

```bash
cd "$REPO"
INPUT="$RUN/inputs"
"$PY" - "$ATLAS" "$MODEL" "$EXTRA" "$INPUT" <<'PY'
import hashlib, json, pathlib, shutil, sys
atlas, model, cache, target = map(pathlib.Path, sys.argv[1:])
reg = pathlib.Path("research/citywide")
def read(stem):
    return json.loads((reg / (stem + ".json")).read_bytes())
for path, expected in [(atlas, read("qa-full")["html_sha256"]),
                       (model, read("model-sweep")["html"])]:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit(f"Reader mismatch {path} {actual}")
    print(path.name, actual)
for name, folder in [("areas-early", "historic"), ("areas-postwar", "modern")]:
    (target / folder).mkdir(parents=True)
    for record in read(name):
        if record["preview_ok"] is True and record["public_export"] is False:
            file = record["file"]
            if pathlib.Path(file).name != file:
                raise ValueError(file)
            shutil.copyfile(cache / folder / file, target / folder / file)
(target / "early").mkdir()
shutil.copyfile(cache / "early/255388.pdf", target / "early/255388.pdf")
PY
"$PY" scripts/city_source_replay.py "$INPUT"
```

Expect 23 images and six map details checked. A missing file, changed digest or crop mismatch requires investigation against the original acquisition. Keep prior receipts and rights decisions intact. Source URLs are recorded for provenance. These steps make no source requests.

## 5. Produce the final private reader

Use the current viewer and all four `research/citywide/scenes-*.txt` files. The final build requires all 262 seven-date sample readings. The eight detailed windows already carry their readings in the pinned model.

```bash
mkdir -p "$RUN/field-src/viewer"
cp viewer/{package.json,package-lock.json,build-city.mjs,city-compare.js,city-field.js} "$RUN/field-src/viewer/"
(cd "$RUN/field-src/viewer" && prepare_viewer && node build-city.mjs "$RUN/field.js")
FIELD="$RUN/ChronoNYC-Field.html"
"$PY" scripts/city_field.py "$ATLAS" "$MODEL" "$INPUT" "$RUN/field.js" "$FIELD"
sha256sum "$FIELD"
```

Expect 297 references, 262 sample areas and an HTML file below 63,900,000 bytes. The archive has 280 previews and 17 metadata-only entries. A duplicate is excluded. Save the printed digest alongside the private file. See [the Field guide](CITY_FIELD.md) for usage. R1 remains open and public release stays held.

## 6. Recover a private QA stage directly from the handoff

If you only have the Field handoff, skip steps 2–5. Use the restored Git branch, the environment from step 1, the extracted reader and a new output directory. The reader hash is pinned in [the UI receipt](../../research/citywide/scene-ui.json). Neither a browser session nor raw datasets are necessary for recovery.

```bash
# Set FIELD to the extracted reader if you skipped step 5.
"$PY" scripts/city_field_recover.py "$FIELD" "$RUN/all"
sha256sum "$RUN/all/payload.json"
```

The recovered file matched the private baseline byte for byte. Expect `427a949972698bc8b929ad2f84cd76c4873818d979575eda846a9a1fcb377b7f`. This restores the reduced, staged inputs, including the unedited campus source records. The original scans and high-resolution photographs remain separate.

## 7. Replay the comparisons

Use Chromium with WebGL 2 and Playwright, the DejaVu fonts, Pillow, ReportLab and PyMuPDF. Chromium 156.0.8078.79 used SwiftShader for these checks. Use private folders outside the repository. The browser serves the file over loopback and records unexpected requests. Do not bypass checks for support, missing sources or changed input hashes.

```bash
S="$RUN/all"
"$PY" scripts/qa_city_field.py "$FIELD" "$RUN/ui"
"$PY" scripts/qa_city_traverse.py "$FIELD" "$S" "$RUN/sweep.json" --field
"$PY" scripts/qa_city_pick.py "$FIELD" "$RUN/touch"
"$PY" scripts/qa_city_compare.py "$FIELD" "$RUN/details"
"$PY" scripts/city_proof.py "$FIELD" "$RUN/details" "$RUN/Eight-Places.pdf"
"$PY" scripts/qa_city_scenes.py "$FIELD" "$S" "$RUN/campus" --campus
"$PY" scripts/qa_city_scenes.py "$FIELD" "$S" "$RUN/views" --field
"$PY" scripts/city_scene_books.py "$S" "$RUN/views" "$RUN/books" --campus "$RUN/campus"
"$PY" scripts/qa_city_scene_books.py "$S" "$RUN/books" "$FIELD" "$RUN/views" "$RUN/qa-books.json" --campus "$RUN/campus"
```

For the original sequence, substitute the following two commands for the full `--field` capture and use the same guide commands. The one-page study also needs the initial reader's captures. It requires exact matching baseline and revised camera logs.

```bash
"$PY" scripts/qa_city_scenes.py "$MODEL" "$S" "$RUN/before"
"$PY" scripts/city_campus_proof.py "$RUN/before" "$RUN/campus" "$RUN/City-College.pdf"
# Set the second argument of city_scene_books.py and the fourth of
# qa_city_scene_books.py to "$RUN/before" instead of "$RUN/views".
```

The original logs include the Chromium version, input hashes, per-case counts, camera and pixel digests. The revised reader only changes the dated candidates at MN0902. Its seven new captures replace those seven baseline rows in the five books. Each remaining row uses the original 3D reader capture. The Field edition carries the same 270 source windows and exposes all 1,890 annotations. Compare receipts at the same browser and raster scale. Across browser versions verify registration and decoding before drawing any inference from a changed pixel digest. The screen captures include the browser's subpixel positioning of the scene. The three-canvas strips omit controls.

The comparison table uses year 2001 for the 2001–02 composite. Its hash column identifies the planning-area strips. For the eight details, use the three per-date screen hashes in [the detail log](../../research/citywide/scene-details.json). Crops, photos and renders are not interchangeable. Private copies remain subject to item-level credits, terms and withholding decisions.
