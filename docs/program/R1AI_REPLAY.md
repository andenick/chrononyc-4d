# R1AI · Private inspection and recovery

Keep the files in an unsynced local folder. From the delivery directory check `sha256sum -c ChronoNYC-R1AI-SHA256SUMS.txt`. Check each extracted archive against its own `SHA256SUMS` before merging anything. These materials are for local study only.

## See the comparison

Extract Viewer. From the directory containing `viewer` run the following.

```sh
python -m http.server 8791 --bind 127.0.0.1 --directory viewer
```

Open [Eastern Parkway](http://127.0.0.1:8791/?review=eastern_pkwy). Choose **View archive → 1894 · Arch skyline**. Switch from the 1892 study to 1901 and back. Read the separate mosaic date and record date. The photograph does not register the model. In [Astoria](http://127.0.0.1:8791/?review=astoria_33_31), expand **Read the Fourth Avenue entry**. In [Charlotte Street](http://127.0.0.1:8791/?review=charlotte_st) search the 120 questions for “1510”. In [Union Square](http://127.0.0.1:8791/?review=union_square), try “Spingler”. Use `&reader=1` to force the 2D reader. Stop with Ctrl+C.

For the single-file atlas, put only `ChronoNYC-R1AI-Atlas.html` in a new local folder. Serve that folder on port 8792 using the same loopback command. Visit [the plan atlas](http://127.0.0.1:8792/ChronoNYC-R1AI-Atlas.html). It works offline after loading. Choose **Coverage**, select a period or topic grouping, and open a number to read the exact questions. Use **Back to coverage** to compare areas. The atlas uses captured plans. Only the live viewer can switch 3D phases.

## Check the work

Set absolute paths `E` to extracted Evidence, `V` to the served viewer folder, `A` to the standalone atlas and `W` to a fresh working directory outside Git. Extract Atlas-QA, Pilot-QA and Iterations separately. Merge only their QA trees into `$E/QA`. Restore repeated images with the script below. It checks the source digest before writing each copy and refuses to overwrite differing bytes.

```sh
python "$E/QA/restore_frames.py"
git bundle verify "$E/ChronoNYC-R1AI.bundle"
git fetch "$E/ChronoNYC-R1AI.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../r1ai-review FETCH_HEAD
```

The incremental bundle requires `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. From the recovered checkout, with the project's Python environment, browser and viewer dependencies and local PostGIS available, run these checks.

```sh
set -eu
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
R=research/r1/thirtyfifth
mkdir -p "$W"
python "$E/QA/audit.py" "$V" "$A" > "$W/verification.json"
cmp "$R/verification.json" "$W/verification.json"
python scripts/r1ah_catalog.py "$V" "$W/rebuild" --orbit
diff -qr "$W/rebuild/registry" "$E/QA/registry"
(cd viewer && ./node_modules/.bin/tsc --noEmit && node build-review.mjs "$V" "$W/site" --compact "$W/rebuild/catalog")
diff -qr "$V" "$W/site"
python scripts/r1ah_atlas.py "$V" "$E/QA/areas" "$W/rebuilt.html" --coverage
cmp "$A" "$W/rebuilt.html"
python scripts/r1ah_display.py "$V" "$E/QA" "$W"
python scripts/r1ai_strips.py "$V" "$E/QA/grid" "$W/strips.csv"
python scripts/r1ai_facade.py "$V" "$E/QA/facade" > "$W/facade-results.json"
for f in display.csv strips.csv facade-results.json; do cmp "$W/$f" "$R/$f"; done
bash "$E/QA/gates.sh"
```

For the optional map difference, append the prior R1AH `QA/areas` directory to the display command. To recapture, use fresh output paths. The browser script needs an empty destination folder and a new HTML path.

```sh
mkdir "$W/screens"
bash "$E/QA/browser.sh" "$V" "$W/screens" "$W/fresh.html"
python scripts/qa_r1ah_shelf.py "$V" "$W/screens/shelf"
python scripts/qa_r1ai_arch.py "$V" "$W/screens/arch"
python scripts/qa_r1ai_arch.py "$V" "$W/screens/facade" --front
```

The pilot test needs the separate previous private full pilot folder `F` per [R1AG recovery](R1AG_REPLAY.md). Reproduce the retained failure and compare both outputs. The independent replay checks the supplied frames without reusing the main projection or scoring functions.

```sh
python scripts/r1ai_surface.py "$F" "$E/QA/probe" "$E/QA/previous.json" "$W/scores.csv" || test "$?" = 1
cmp "$R/scores.csv" "$W/scores.csv"
cmp "$R/scores.json" "$W/scores.json"
python "$E/QA/independent.py" "$F"
```

For a new capture use `python scripts/qa_r1ai_surface.py "$F" "$W/probe"`. Evaluate browser and renderer differences independently. The 775 recorded files include 290 final viewer and atlas screens or canvases, 39 pilot images and 446 earlier captures. The early images are for comparison only. No unrestricted archive caches, personal credentials or cold-vault inputs are bundled. Source-specific replays require the original lawful caches.
