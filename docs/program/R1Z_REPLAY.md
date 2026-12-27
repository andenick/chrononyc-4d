# R1Z · Private replay

Keep all files outside sync folders and web roots. The three separate HTML files work independently. **Ground** shows 15 pairs including the original inversion and the two winter losses. **Review** shows all 44 withheld records, with extra images at nine records. **Explore** is the interactive four-area comparison. Choose **Inspect withheld outlines** and try record 8 at Union Square or 4 and 16 in Astoria. The detailed 3D pilot controls require the assembled viewer. No host or sign-in is required for the script-free books.

Use SHA-256 to verify the external list and the internal SHA256SUMS within each archive after extraction. Use separate private directories named Compact, Pilot, Evidence, Trials and Frames under an absolute directory `A`. Put the HTML files beside these directories with the original names. Set `O` to a new private output path. Use the project Python environment with NumPy, SciPy, Pillow, Playwright and Chromium. Restore the Git bundle in a disposable local clone with the original commit and history. Compare both Git hashes to `QA/restore.log`.

```sh
bundle="$A/Evidence/ChronoNYC-R1Z.bundle"
git cat-file -e 27dca5b9078bd0c0ea1ed452257642d34da7f6be^{commit}
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
export PYTHONPATH=src
mkdir -p "$O/full"
cp -r "$A/Compact"/{review,tilesets} "$O/full/"
cp -r "$A/Pilot/viewer/." "$O/full/"
python -m http.server 8791 --bind 127.0.0.1 --directory "$O/full"
```

Open http://127.0.0.1:8791/ on the same machine and stop the server with Ctrl+C. Never serve Evidence or the parent directory. The optional 2K files are excluded. The full default viewer has 451 files. `QA/full.json` also lists 50 optional entries. The optional texture run requires that separate cache.

## What to inspect

- **Trials** contains 84 captures plus seven reports and logs. The first probe in `before` missed a matrix. Use `prior` for the original scores. A is the first repair. B adds a delayed response and a retry. Paired uses B. Lens and snow use C. A diagnostic snow frame is an instrumented draw and is excluded from production evidence.
- **Frames** has 140 final captures under `c/capture`, including 124 desktop screens, 12 narrow layouts and four failure states. To reconstruct B's comparison images, copy C's captures to a new folder and overlay `b/capture`, including its report and 12 changed frames. Only the alternate year labels and their generated references changed between the two app builds.
- **Evidence** contains `QA`, reports, source receipts and the incremental Git bundle. `QA/earlier` retains the superseded caption strips and earlier capture manifest. `QA/book`, `QA/groundbook` and `QA/single` cover the final books and standalone app. `QA/checked.log` includes the fifth new regression test. The earlier runs contain fewer tests. `QA/registry` is the rolling question matrix. The historical source receipts describe separate caches. Bulk data and optional models are excluded.

## Recompute the checks

`QA/replay.py` verifies 33 unchanged source files, then makes local symlinks to replay the recorded camera and source checks with the original index hashes. It checks exact CSV agreement including failures. The index stubs are for replay only. They cannot launch the historical builds. Use the pinned environments for byte comparisons. Separate fresh captures from archived scores.

```sh
export OPENBLAS_NUM_THREADS=1
python "$A/Evidence/QA/replay.py" "$O/full" "$A/Trials" "$O/retest"
python scripts/r1z_pilot_book.py "$O/full" "$A/Trials" "$O/Ground.html"
python scripts/qa_r1z_ground_book.py "$A/ChronoNYC-R1Z-Ground.html" "$O/groundbook"
python scripts/qa_r1y_book.py "$A/Compact" "$A/ChronoNYC-R1Z-Review.html" "$O/book"
python scripts/qa_r1y_cases.py "$A/Compact" "$O/capture" z
python scripts/qa_r1y_portable.py "$A/ChronoNYC-R1Z-Explore.html" "$O/single"
python scripts/r1u_coverage.py "$O/registry" --transitions
bash "$A/Evidence/QA/gates.sh"
```

For new pilot observations run `python scripts/qa_r1z_pilots.py "$O/full" "$O/fresh" b` and `python scripts/r1z_ground.py "$O/full" "$O/fresh" "$O/fresh.csv"`. Repeat with separate output paths and stages `paired`, `lens` and `snow`. The scoring tool exits 1 if any control beats the source and writes all rows. Preserve those results. The archived full-frame, paired and snow series all contain losses.

For the outline challenge set `T` to the R1B cache of original OTI tiles and `X` to the frozen R1X comparison tree. The [previous guide](R1Y_REPLAY.md) lists the receipts. The extended book also uses individual study caches under `S`, with paths given in `scripts/r1z_book.py`. See the separate [pilot](R1Z_PILOTS.md), [Manhattan](R1Z_MANHATTAN.md) and [Queens](R1Z_QUEENS.md) reports.

```sh
D=research/r1/twentysixth
C="$A/Frames/c/capture"
python scripts/r1y_sources.py "$A/Compact" "$T" "$C" "$O/raw.csv"
cmp "$D/raw.csv" "$O/raw.csv"
PYTHONPATH=scripts:src python -B research/r1/twentyfifth/pilots/pixels.py "$X" "$C" "$O/strokes.csv"
cmp "$D/strokes.csv" "$O/strokes.csv"
python scripts/r1z_book.py "$A/Compact" "$T" "$C" "$S" "$O/Review.html"
```

A clean build or replay does not resolve historical gaps. [Open decisions and next work](R1Z_EXECUTION.md).
