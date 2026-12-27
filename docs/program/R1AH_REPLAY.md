# R1AH · Inspect and reproduce privately

Use an unsynced local folder. Keep the materials private. Neither tool needs a public portal. Check `sha256sum -c ChronoNYC-R1AH-SHA256SUMS.txt` in the delivery folder and check `SHA256SUMS` inside each extracted archive.

## Explore

Extract Viewer, open a terminal in the directory containing `viewer`, and serve only that directory.

```sh
python -m http.server 8791 --bind 127.0.0.1 --directory viewer
```

Visit [Union Square](http://127.0.0.1:8791/?review=union_square), [Astoria](http://127.0.0.1:8791/?review=astoria_33_31), [Charlotte Street](http://127.0.0.1:8791/?review=charlotte_st) or [Eastern Parkway](http://127.0.0.1:8791/?review=eastern_pkwy). Append `&reader=1` for 2D. Close the server with Ctrl+C.

- Choose 3D and open **View archive**. The building records and image year are independent. Try 1924 with the current records, then change the records to 1924. A withheld model cannot establish vacancy.
- In Astoria, compare the 1920 paving record with the two crossing diagrams. Search for “asphalt” in the questions. Only an attached reference can open inside the page. Other locators identify supporting records.
- To use the standalone plan atlas, place **only** `ChronoNYC-R1AH-Atlas.html` in a separate empty folder and serve that folder on port 8792 with the same loopback command. Visit [the atlas](http://127.0.0.1:8792/ChronoNYC-R1AH-Atlas.html). The single file works without a connection after loading. Direct file navigation was blocked on the test browser. Try **Search all areas**, then **Needs a source**. The slider compares captures with the same camera. The atlas contains no live 3D or weather engine.

## Restore and compare

Extract Evidence, Atlas-QA, Pilot-QA and Iterations into separate directories. Copy only the QA trees from the latter three into Evidence/QA. Keep all four original checksum files separate. The 642 recorded images include early failures and repeated frames. Four additional prior controls in QA/prior come from R1AG. The incremental Git bundle needs `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. Set `E` to the absolute Evidence folder, `V` to the served viewer directory, `A` to the atlas file and `W` to a fresh private work folder outside Git.

```sh
git bundle verify "$E/ChronoNYC-R1AH.bundle"
git fetch "$E/ChronoNYC-R1AH.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../r1ah-review FETCH_HEAD
```

From that checkout with the project's Python environment, Playwright, Chromium, local PostGIS and viewer dependencies available, run the following. The verification files are deterministic for the supplied captures.

```sh
set -eu
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
R=research/r1/thirtyfourth
mkdir -p "$W"
python "$E/QA/audit.py" "$V" "$A" > "$W/audit.json"
cmp "$R/verification.json" "$W/audit.json"
python scripts/r1ah_catalog.py "$V" "$W/rebuild"
diff -qr "$W/rebuild/registry" "$E/QA/registry"
(cd viewer && ./node_modules/.bin/tsc --noEmit && node build-review.mjs "$V" "$W/rebuild/viewer" --compact "$W/rebuild/catalog")
diff -qr "$V" "$W/rebuild/viewer"
python scripts/r1ah_atlas.py "$V" "$E/QA/areas" "$W/atlas.html"
cmp "$W/atlas.html" "$A"
python scripts/r1ah_display.py "$V" "$E/QA" "$W"
cmp "$R/display.csv" "$W/display.csv"
bash "$E/QA/gates.sh"
```

To repeat the map difference, supply the earlier R1AG `QA/areas-c` directory as the final argument to `r1ah_display.py`. To capture fresh screens, use `qa_r1ah_shelf.py` and `qa_r1ac_areas.py` with the viewer directory and separate fresh output folders. Use `qa_r1ae_field.py "$A" "$W/atlas-run" --offline` and `qa_r1ah_routes.py "$V" "$A" "$W/routes"` under `scripts/`. Compare new results independently across environments.

## Diagnostic weather

Set `F` to the previous full private pilot per [R1AG recovery](R1AG_REPLAY.md). Its index must match `design.json`. The compact viewer is a separate build. The scoring scripts must report the retained failures and exit 1. Require all three exact comparisons.

```sh
python scripts/r1ah_light.py "$F" "$E/QA/light" "$E/QA/prior" "$W/light.csv" || test "$?" = 1
cmp "$W/light.csv" "$R/light.csv"
cmp "$W/light.json" "$R/light.json"
python scripts/r1ah_challenge.py "$F" "$E/QA" > "$W/results.json" || test "$?" = 1
cmp "$W/results.json" "$R/results.json"
```

Run `qa_r1ah_light.py` and `qa_r1ah_challenge.py` with `"$F" "$W/light"` and `"$F" "$W/challenge"` respectively to reacquire. Diagnostic shaders run only during capture. The independent source scripts require lawful original caches. Collection receipts and observations are included. Restricted archival material and bulk inputs are excluded.
