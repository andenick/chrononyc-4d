# Replay the private citywide atlas

Run these Bash commands from the repository root. The deliverable is a self-contained HTML comparison viewer for four aerial mosaics and a source archive. The [research grid](CITYWIDE_HYPERPLAN.md) remains open. This procedure has no deployment or upload step. Keep every cache, HTML file, CSV and screenshot in private unsynced storage outside the checkout.

## Environment

The review VM used CPython 3.12.14, Pillow 13.0.0 with libwebp 1.6.0, NumPy 2.3.5, opencv-python-headless 5.1.0.95, pyproj 3.8.0, Shapely 2.2.0, requests 2.34.2, PyMuPDF 1.26.6, pytest 9.2.0 and Playwright 1.62.0. Both browser checks used system Chromium 156.0.8078.79 on Debian 13. Install those packages in a dedicated environment if recreating the VM. Both browser scripts prefer `chromium` on PATH, falling back to Playwright's installed Chromium. Keep Python assertions enabled.

For a clean offline setup with a compatible local wheelhouse, set `WHEELHOUSE` to its directory and create an environment outside the checkout. Include transitive dependencies in the wheelhouse and provision Chromium separately.

```bash
python3.12 -m venv "$HOME/.venvs/chrononyc-replay"
"$HOME/.venvs/chrononyc-replay/bin/python" -m pip install --no-index --find-links "$WHEELHOUSE" \
    Pillow==13.0.0 numpy==2.3.5 opencv-python-headless==5.1.0.95 pyproj==3.8.0 \
    Shapely==2.2.0 requests==2.34.2 PyMuPDF==1.26.6 pytest==9.2.0 playwright==1.62.0
chromium --version
```

These paths select the review VM's existing caches. On another host replace the first three assignments with the local interpreter, private aerial directory and parent of the five private archive directories. A clean checkout contains only manifests and notes for these images.

```bash
set -euo pipefail
umask 077
PY=/workspace/chrononyc-4d/.venv/bin/python
TILES=/tmp/codex-swift/nyc-city
CACHE="$TILES/relocated"
RUN="$(mktemp -d "${TMPDIR:-/tmp}/chrononyc-replay.XXXXXXXX")"
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$RUN"
unset PYTHONOPTIMIZE
echo "$RUN"
"$PY" -m pytest -q -p no:cacheprovider tests/test_city_atlas.py tests/test_city_queue.py
```

## Recompute the aerial measurements

The offline path uses the pinned `nta.geojson` and raw `YEAR-X-Y.tile` files from both levels. Rebuild in a fresh directory because the sampling scripts rewrite their logs. The overview covers 98 zoom-13 positions. The local comparison samples one zoom-16 position for each of 262 current Neighborhood Tabulation Areas (NTAs). Both levels use 1924, 1951, 1996 and 2024.

```bash
BUILD="$RUN/aerial"
mkdir -p "$BUILD/overview"
cp "$TILES/nta.geojson" "$TILES"/*.tile "$BUILD/"
cp "$TILES/overview/"*.tile "$BUILD/overview/"
"$PY" scripts/city_sample.py "$BUILD"
"$PY" scripts/city_overview.py "$BUILD"
"$PY" scripts/city_measure.py "$BUILD"
cmp "$BUILD/local.json" research/citywide/local.json
cmp "$BUILD/city.json" research/citywide/city.json
```

For an existing measured tree that already matches both snapshots, set `BUILD="$TILES"` instead. The packer checks equality again. If either comparison fails, inspect boundary version, missing or changed tiles, quality flags and library versions before using the readings. Preserve transparency and keep all original manifests.

## Verify and pack offline

```bash
"$PY" scripts/city_replay.py "$CACHE"
"$PY" scripts/city_early.py
"$PY" scripts/city_photos.py --images "$CACHE/nyc-photo"
"$PY" scripts/city_modern.py --directory "$CACHE/nyc-modern"
"$PY" scripts/city_queue.py "$BUILD" "$RUN/queue.csv"
HTML="$RUN/ChronoNYC.html"
"$PY" scripts/city_atlas.py "$BUILD" "$HTML" --cache "$CACHE" --require-notes
sha256sum "$HTML" "$RUN/queue.csv"
```

Expect 251 verified previews and 12 withheld entries across 263 catalog records. Their directories contain 31 early images, 6 federal images, 87 illustrated pages, 23 midcentury images and 104 modern photographs. The portable check uses only the manifest basename inside each family directory. The standalone early check above validates metadata. Only the original research cache can run `"$PY" scripts/city_early.py --original /path/to/original/nyc-early` with all 41 source images and cached catalog responses. The queue contains 31,440 open questions and 1,048 sample checks. Do not treat a sampled tile or a publication year as evidence of a building's state.

## Test the packed HTML

```bash
"$PY" scripts/qa_city_atlas.py "$HTML" "$RUN/interaction"
"$PY" scripts/qa_city_full.py "$HTML" "$RUN/full"
"$PY" - "$RUN" <<'PY'
from pathlib import Path
import hashlib, json, sys
run = Path(sys.argv[1])
digest = hashlib.sha256((run / "ChronoNYC.html").read_bytes()).hexdigest()
interaction, full = [json.loads((run / d / "report.json").read_text())
                     for d in ("interaction", "full")]
assert digest == interaction["html"] == full["html_sha256"]
assert full["passed"] and not full["errors"]
assert (full["areas"], full["year_pairs"], full["records"], full["previews"]) == (262, 1048, 263, 251)
assert len(full["withheld"]) == 12
print(digest)
PY
```

Keep the reports in separate directories. Review the interaction screenshots at 390 × 844 touch and 1360 × 900 desktop, including slider movement, missing imagery, archive credits and search. The full desktop sweep should report 2,082 decoded sides, 14 empty sides and 6 partial sides. It tests both sides of the slider. There are seven empty and three partially transparent local source tiles. A browser pass does not establish physical phone access or historical accuracy.

## Restore missing inputs only with explicit network access

For a fresh private cache use a new external `BUILD` and `CACHE`. Run the following instead of copying tiles and sampling offline, then resume at `city_measure.py` and the snapshot comparisons.

```bash
"$PY" scripts/city_sample.py "$BUILD" --fetch
"$PY" scripts/city_overview.py "$BUILD" --fetch
"$PY" scripts/city_replay.py "$CACHE" --fetch
```

Archive recovery checks private preview permissions and exact digests. It may need the six source editions to reproduce page images. For local copies use `"$PY" scripts/city_photos.py --pdfs "$BOOKS" --images "$CACHE/nyc-photo"` with `BOOKS` pointing at the private edition directory. If a mirror changes, an item is unavailable or rendering differs, retain the old cache and resolve the discrepancy before rebuilding. Keep withheld records metadata-only.

## Produce mobile PDF reading copies

With ReportLab 4.4.9, PyMuPDF 1.26.6 and the Debian DejaVu fonts installed, run the following against the exact tested HTML. The packer checks the full QA digest before embedding any image. Each page preserves source links. PDF previews are recompressed for file size. The regional and five borough volumes partition 525 records, including citations without pixels. The eight-page sampler repeats selected pages.

```bash
"$PY" scripts/city_books.py "$HTML" "$RUN/books"
"$PY" scripts/qa_city_books.py "$HTML" "$RUN/books"
```
