# R1AG · Private review and reproduction

## Inspect four areas

The single **ChronoNYC-R1AG-Compare.html** contains the images and register. Put it alone in a new unsynced folder named `compare`. From the parent folder run

```sh
python -m http.server 8791 --bind 127.0.0.1 --directory compare
```

Open http://127.0.0.1:8791/ChronoNYC-R1AG-Compare.html on this computer. Stop with Ctrl+C. Do not expose the repository, evidence, caches or a public listener. No cloud portal is required.

- Choose **Search all areas**. Try `1510`, `asphalt`, `Mounted figure` or `gate house`. Open a question and select its ID to inspect the area. Clear resets the current area. The question link can be bookmarked.
- Choose a study area and its first reference. **Inspect reference** opens the full page. **Enlarge** positions the crop. Pan to inspect context. **Read the source notes** selects only matching page receipts. Other cards have supporting reports in Evidence.
- In Eastern Parkway, try **Snow · 152 mm · 1996 aerial**. Compare **No snow**, **Ground only**, **Upward faces only** and **All snow** with the same source. Open **Compare all nine scores**. Slide the divider or use arrow keys. The 51 mm tests include a separate orbit over 2024.
- Manhattan and Queens have aligned plan comparisons with independently dated records. The other two sites also have pilot scene captures. To orbit a live pilot use the private files below.

## Recover the work

Check `ChronoNYC-R1AG-SHA256SUMS.txt` from its directory. Extract Evidence to `Evidence`. For full replay, extract Atlas-QA, Pilot-QA and Iterations separately and merge only each `QA` subtree into `Evidence/QA`. Each archive has its own checksum file. B and C have identical field images. Only C is packed. The auditor checks both reports against those bytes. The earlier R1AF pairs are included. Archive caches and restricted data are excluded.

The incremental bundle needs the Git base `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. From a repository with that object, using an absolute unsynced path for `E`, verify and restore to a new worktree.

```sh
git bundle verify "$E/ChronoNYC-R1AG.bundle"
git fetch "$E/ChronoNYC-R1AG.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../r1ag-review FETCH_HEAD
```

Use the existing private Compact and Pilot archives. This command validates their internal checksums and all 452 default files. Place the resulting folder outside the checkout. From the folder containing the two ZIP files run

```sh
python "$E/QA/assemble.py" ChronoNYC-R1AD-Compact.zip ChronoNYC-R1AF-Pilot.zip --out local-viewer
python -m http.server 8791 --bind 127.0.0.1 --directory local-viewer
```

Open http://127.0.0.1:8791/?pilot=eastern_pkwy or http://127.0.0.1:8791/?pilot=charlotte_st on that computer. The live viewer does not contain the test shader overrides. Optional 2K assets are excluded.

## Recompute the controls

From the restored checkout set `F` to the absolute local-viewer path and `W` to an empty private scratch directory outside Git. Use the project Python environment with NumPy, Pillow, SciPy, Playwright and Chromium. QA scripts expect loopback access and software WebGL. The four baseline gates also require the local database.

```sh
export PYTHONPATH=scripts:src OPENBLAS_NUM_THREADS=1
R=research/r1/thirtythird
python "$E/QA/audit.py" > "$W/audit.json"
cmp "$W/audit.json" "$R/verification.json"
python scripts/r1u_coverage.py "$W/registry" --snow
diff -r "$W/registry" "$E/QA/registry"
python scripts/r1ag_snow.py "$F" "$E/QA/snow" "$W/scores.csv" || test "$?" = 1
cmp "$W/scores.csv" "$R/scores.csv"
cmp "$W/scores.json" "$R/scores.json"
python scripts/r1ag_display.py "$E/QA" "$W/display.csv"
cmp "$W/display.csv" "$R/display.csv"
python scripts/r1ag_field.py "$E/QA" "$W/compare.html"
python scripts/qa_r1ag_field.py "$W/compare.html" "$W/links"
python scripts/qa_r1ae_field.py "$W/compare.html" "$W/field" --offline
bash "$E/QA/gates.sh"
```

The score command deliberately exits 1 for the 18 failed checks. Require both file comparisons. To repeat live acquisition, run `python scripts/qa_r1ag_snow.py "$F" "$W/snow"` and place a copy of `QA/pairs/report.json` at `$W/pairs/report.json` for the cross-build comparison. Use fresh outputs for new scores. Validate new captures independently if the browser, operating system or renderer differs. See [findings](R1AG_EXECUTION.md) for the rejected first attempt. Source-specific replays in the area reports require the original lawful caches.
