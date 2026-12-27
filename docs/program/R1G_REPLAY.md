# Reproduce the R1G private investigation

Read [the results and open questions](R1G_EXECUTION.md). Use a local unsynced folder. In the Combined package, extract both pages side by side. Start at `index.html`, select a main area and choose Inspect street tree censuses. If local file restrictions apply, serve just those two files on loopback.

```sh
python -m http.server 8791 --bind 127.0.0.1
```

Open `http://127.0.0.1:8791/`. WebGL 2 is required in the comparison scene. The standalone Trees package works without it. Try a search for 81403 in Union Square in 2015–16. Select Close-up and hide points to inspect the street across different aerials. Change to 2005–06 and cycle through multiple records at a shared location. The photo and survey buttons refer to distinct dates. The map shows the survey even when the list is filtered. The 3D pilot controls require the Viewer package, served from its extracted viewer folder. Keep that folder private. Stop the local server with Ctrl+C.

## Build from the original caches

Use the [R1F prerequisites](R1F_REPLAY.md) and the R1B verified tile and epoch caches. Run from the repo root with the project environment activated, Node, Chromium, Playwright, GDAL, NumPy, Pillow and PyProj. Set OUT to a fresh private directory outside the repo. PRIOR contains tiles and epochs. MAPS contains the original USGS rasters. CACHE contains only private R1G survey results, control counts, metadata and supplemental tiles. For first acquisition add `--fetch` to the sources command after checking access and terms. Subsequent replay is offline. New response bytes or reordered results require a new investigation. Never regenerate pins to clear a failing check.

```sh
set -eu
export PYTHONPATH=src
OUT=/workspace/scratch/new-r1g
CACHE=/workspace/scratch/r1g/cache
PRIOR=/workspace/scratch/r1b
MAPS=/workspace/scratch/r1-archives
mkdir -p "$OUT/QA" "$OUT/combined"
python scripts/r1g_sources.py "$CACHE" "$PRIOR"
(cd viewer && npm ci && npm run build -- --mode review --outDir "$OUT/full")
python scripts/r1b_windows.py "$OUT/full" "$PRIOR/tiles" "$MAPS"
python scripts/r1d_stage.py "$OUT/full"
python scripts/r1e_stage.py "$OUT/full"
python scripts/r1g_forest.py "$CACHE" "$PRIOR" "$OUT" --full "$OUT/full"
python scripts/r1g_notes.py "$OUT/forest.json" "$OUT/notes.json"
for key in summary notes
do
  cmp "$OUT/$key.json" "research/r1/seventh/trees/$key.json"
done
(
  cd viewer
  node build-review.mjs "$OUT/full" "$OUT/pack" --compact
  node build-review.mjs "$OUT/full" "$OUT/ChronoNYC-R1G.html"
  node build-review.mjs "$OUT/full" "$OUT/combined/index.html" --trees
  node build-trees.mjs "$OUT/forest.json" "$OUT/combined/Trees.html"
)
python scripts/r1d_delivery.py "$OUT/full" "$OUT/pack" "$OUT/QA"
```

The forest step matches the tracked pilot sample by ID, raw taxon and rounded coordinate before replacing two files only in private output. A standard Vite build alone retains undated public data. The updated renderer withholds undated census canopies. The sampling function for a fresh API request can return a different set. Preserve the pinned sample for comparison.

## Review and repeat

```sh
for action in pixels controls panels
do
  python scripts/qa_r1g_trees.py "$OUT/combined" "$CACHE" "$PRIOR" "$OUT/tested" "$action"
done
python scripts/qa_r1g_objects.py "$OUT/full" "$OUT/objects"
python scripts/qa_r1g_objects.py "$OUT/full" "$OUT/wide" --wide
python scripts/qa_r1_review.py "$OUT/pack" "$OUT/frames"
python scripts/r1_frame_check.py "$OUT/pack" "$OUT/frames" "$OUT/QA/transport.csv"
python scripts/r1_gallery.py "$OUT/frames" "$OUT/Review.html" --investigated
python scripts/qa_r1c_gallery.py "$OUT/Review.html" "$OUT/QA"
```

Run the [mobile, delivery, interruption and study checks](R1G_MOBILE.md) and the [timeline checks](R1F_REPLAY.md). Serve full on loopback to run `python scripts/qa_viewer.py --url http://127.0.0.1:8791/ --screenshots "$OUT/pilot"`. Allow a long run on software rendering. Run the baseline gates in [the continuation QA guide](../CONTINUATION_QA.md) with local PostGIS and KTX tools available.

Compare the first two columns of [the receipt](../../research/r1/seventh/trees/panels.csv) and each hash with the new readbacks. Each PNG is a 512 × 512 raw canvas crop without a pin. The center is at pixel 256,256. Preserved edge padding is dark green. Group by ID within each area, left to right 2014, 2016, 2024. Inspect at native size before inferring any feature. Check other corners of the block and visible offsets across layers. Do not infer a tree removal from a patch of pavement, dark shadow or an empty pit in one image. Record a challenge separately for each incompatible date, identity or location. Keep acceptance false.

## Restore the branch

The incremental bundle requires commit `27dca5b9078bd0c0ea1ed452257642d34da7f6be` and its history. Use an independent repository containing that base, verify the supplied SHA-256 and run the commands below. No checkout of main or remote write is required.

```sh
git bundle verify "$BUNDLE"
git fetch "$BUNDLE" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
git status --short
```

Compare both IDs to QA/restore.log in Evidence. Keep the restored checkout, the evidence and the source caches outside the viewer root and any sync folder.
