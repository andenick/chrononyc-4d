# Private replay · R1Y

**Review.html** is a self-contained, script-free contact book. Use the neighborhood links or expand **Jump to a record**. Start at BX01, BK01, MN19 and QN16. **Explore.html** is the standalone interactive comparison. Choose an area and **Inspect withheld outlines**. The two HTML files work independently. The book was checked in Chromium with the document loaded in memory. The app was served alone over loopback, with external requests blocked. Browser restrictions on downloaded HTML vary. A local fallback is to serve the isolated files with `python -m http.server 8791 --bind 127.0.0.1` from their private folder. Keep everything outside synced and public roots.

## Files and checks

Verify `sha256sum -c ChronoNYC-R1Y-SHA256SUMS.txt`. Extract each zip to its own path under a private directory `A` and run `sha256sum -c SHA256SUMS` inside each one.

- **Compact** contains the four study areas. Serve its root over loopback. For example, visit `http://127.0.0.1:8791/?review=union_square`. Append `&reader=1` for the map.
- **Pilot** adds the legacy viewer. Copy just Compact's `review` and `tilesets` to a new root and overlay the contents of `Pilot/viewer`. The reconstruction was checked against 451 default files. Optional 2K textures are local only. Do not serve the entire archive or Evidence.
- **Trials** contains `before` (R1X), `a/capture` (failed canvas check), `b/capture` (first repair) and `viewer/capture` (ledger revision). Earlier text and designations are superseded. The early Python server reset log occurred during deliberate corrupt-response cancellation.
- **Frames** contains `revised/capture` from the corrected build. The 137 JPEGs include 121 desktop states, 12 narrow layouts and four failed-image states. File numbers follow area order in the book. `report.json` pins frames, panel metadata and raw canvas hashes.
- **Evidence** includes reports, study logs, tests, sources by receipt, the incremental Git bundle and QA. `QA/single`, `QA/recheck`, `QA/book` and `QA/revised.csv` are corrected results. `QA/portable` and `QA/pilots` are previous runs. `pilots/final.csv` under research refers to the ledger revision. Its contents match the corrected CSV byte for byte. Raw municipal tiles, elevation packets, vault data and earlier caches are excluded.

Use a clean local clone with the specified base commit and its history. Compare both hashes with `QA/restore.log`. Set `A` and a fresh absolute output path `O` first.

```sh
bundle="$A/Evidence/ChronoNYC-R1Y.bundle"
git cat-file -e 27dca5b9078bd0c0ea1ed452257642d34da7f6be^{commit}
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
export PYTHONPATH=src
mkdir -p "$O/full"
cp -r "$A/Compact"/{review,tilesets} "$O/full/"
cp -r "$A/Pilot/viewer/." "$O/full/"
python scripts/qa_r1y_cases.py "$A/Compact" "$O/capture" revised
python scripts/qa_r1y_portable.py "$A/ChronoNYC-R1Y-Explore.html" "$O/standalone"
python scripts/qa_r1y_book.py "$A/Compact" "$A/ChronoNYC-R1Y-Review.html" "$O/book"
python scripts/r1u_coverage.py "$O/registry" --withheld
python -m pytest -q tests/test_r1y_cases.py
```

Use the project's Python, Chromium, Node and local database setup. For a fresh review build, copy the assembled root's data folders into a clean output root, run `npx --no-install tsc --noEmit` and `npx --no-install vite build --mode review --outDir "$O/new"` from viewer, then overlay the assembled `review` and `tilesets`. Run `node build-review.mjs "$O/new" "$O/pack" --compact` and `node build-review.mjs "$O/new" "$O/Explore.html"` from viewer. Run `python scripts/r1d_delivery.py "$O/new" "$O/pack" "$O/integrity"` at project root. The exact local build used Vite's programmatic equivalent with public copying disabled, reusing pinned R1X static assets including the MapLibre worker. Use locally generated 2K textures for the optional test in `QA/pilot.py`.

## Reproduce the source challenges

Use the frozen R1X Compact root for `X` and the R1B source tile cache for `T`, containing year directories with x_y.tile files. The [receipts](../../research/r1/second/tiles/receipts.json) include original URLs and SHA-256 digests. Changed originals need a new investigation. The delivery contains rendered comparisons for readers without the caches. See the [pilot](R1Y_PILOTS.md), [Manhattan](R1Y_MANHATTAN.md) and [Queens](R1Y_QUEENS.md) reports for their separate dependencies.

```sh
D=research/r1/twentyfifth
C="$A/Frames/revised/capture"
python scripts/r1y_cases.py "$X"
python scripts/r1y_sources.py "$A/Compact" "$T" "$C" "$O/raw.csv"
cmp "$D/raw.csv" "$O/raw.csv"
python scripts/r1y_book.py "$A/Compact" "$T" "$C" "$O/Review.html"
python -B "$D/pilots/pixels.py" "$X" "$C" "$O/strokes.csv"
cmp "$D/pilots/final.csv" "$O/strokes.csv"
bash "$A/Evidence/QA/gates.sh"
```

The replay check for the derived index initially compared integer mask years in memory against string keys in JSON. Normalizing them to strings fixed the comparison without altering serialized data. The book test also replaced an unsupported Playwright locator call before its successful run. These were test and replay issues. Browser digests depend on renderer and version. Preserve any new result separately and compare visible frames and controls. A passing rerun grants no historical approval.
