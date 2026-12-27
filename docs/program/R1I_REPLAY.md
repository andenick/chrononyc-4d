# R1I · Reproduce the private sightline study

**Use a private, unsynced folder.** Read the [findings and limits](R1I_EXECUTION.md). The four JPG guides in Visual work without a GPU. For the interactive study, extract Sightlines into a folder of its own. Run `python -m http.server 8791 --bind 127.0.0.1` inside that folder and open [Union Square](http://127.0.0.1:8791/Sightlines.html#union_square), [Astoria](http://127.0.0.1:8791/Sightlines.html#astoria_33_31), [Charlotte Street](http://127.0.0.1:8791/Sightlines.html#charlotte_st) or [Eastern Parkway](http://127.0.0.1:8791/Sightlines.html#eastern_pkwy) in a WebGL 2 browser on the same computer. Stop with Ctrl+C. No account, remote tiles or API key needed. Direct file URLs are blocked on the managed browser. QA/packaged.log covers the loopback route.

## Recover the branch and inputs

From the folder containing all archives, check `sha256sum -c ChronoNYC-R1I-SHA256SUMS.txt`. Extract each ZIP separately. Inside each folder run `sha256sum -c SHA256SUMS` before copying data. Preserve separate manifests. The Evidence bundle uses `27dca5b9078bd0c0ea1ed452257642d34da7f6be` as a prerequisite. In a repository containing that object use a new detached worktree.

```sh
git bundle verify /path/to/ChronoNYC-R1I.bundle
git fetch /path/to/ChronoNYC-R1I.bundle refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../review-r1i FETCH_HEAD
cd ../review-r1i
```

Use Node 24.22.3, locked viewer dependencies, Python 3.12 with NumPy 2.3.5, SciPy 1.17.0, Shapely 2.2.0, pyproj 3.8.0, Pillow 13.0.0, Playwright 1.62.0 and DejaVu Sans. Chromium 156.0.8078.79 with SwiftShader produced the captures. The baseline gates also require the [existing pilot stack](R1H_REPLAY.md), local PostGIS and KTX utilities. Avoid reinstalling dependencies in a shared checkout.

Set S to a new absolute directory outside Git. From Replay-Scenes copy r1h to S. From Replay-Local copy r1i-height, r1i-streets and r1h-atlas alongside it. These are the bounded derived inputs needed here. For earlier processing use the [height](R1I_HEIGHT.md), [plan](R1I_STREETS.md), [sightline](R1I_SIGHTLINES.md) and [four-area survey](R1H_ATLAS.md) instructions. Regional raw archives, certificates, proprietary photographs and unlicensed rasters are excluded. Keep the original captures in a separate directory called CAPTURES. Combine the four area subfolders from Frames-BX, Frames-BK, Frames-QN and Frames-MN there. Copy the 33 additional PNGs from Frames-MN-Spots/union_square into CAPTURES/union_square. Use the following commands from the repo root.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src
D="$S/r1i"
R=research/r1/ninth/view
python scripts/r1i_sightlines.py "$S/r1h" "$S/r1h-atlas" "$S/r1i-height" "$S/r1i-streets" "$D/out" --study "$S/r1i-height/solids.json"
cmp "$R/inputs.json" "$D/out/inputs.json"
(cd viewer && npx --no-install tsc --noEmit && node build-sightlines.mjs "$D/out")
sha256sum "$D/out/Sightlines.html"
python scripts/r1i_measure.py "$D/out" "$CAPTURES" "$S/r1h" "$D/replay"
cmp "$R/checks.json" "$D/replay/checks.json"
cmp "$R/surfaces.csv" "$D/replay/surfaces.csv"
python research/r1/ninth/height/screen.py "$S/r1i-height/solids.json" "$CAPTURES"
```

The delivered HTML digest is `472346d2d544dc1dc754f6b1810e493208492ea702bade29ac66e4d8728cf45a`. The packet digest is `765436cfa0033c2824c3cbaf70b75d853850674d58c37d3d92b07c48bd022898`. QA/replay.log records a clean rebuild from the two input ZIPs and exact comparison to the extracted app and measurement files. The exploratory preview switch skips survey evidence and cannot pass final measurement.

## Capture the next candidate

```sh
python scripts/qa_r1i_sightlines.py "$D/out" "$D/test" eastern_pkwy charlotte_st union_square astoria_33_31
python scripts/qa_r1i_sightlines.py "$D/out" "$D/test" --touch-only
python scripts/r1i_measure.py "$D/out" "$D/test" "$S/r1h" "$D/measured"
python scripts/r1i_sheets.py "$D/test" "$D/visual"
diff -u "$R/surfaces.csv" "$D/measured/surfaces.csv"
diff -u "$R/checks.json" "$D/measured/checks.json"
python scripts/validate_research.py --strict --status
python scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings
python scripts/validate_reconstruction_policy.py --strict
python -m pytest -q tests/
```

Never overwrite the delivered indexes to make a new result pass. Browser differences can change hashes. Inspect any change at full size, compare with the original dated inputs and repeat the independent controls. The tests for static receipts in pytest supplement the browser run. Arbitrary angles between fixed views use the local grid. A clear center ray establishes neither a clear visual field nor access.

**Earlier iterations.** Drafts contains two groups of 20 early interface images. QA/duplicate.log is the aborted Brooklyn selection pass. QA/touch-initial.log and opacity-error.log describe the initial overlay failure. To reconstruct the older complete run, copy CAPTURES into a new directory at D/opacity/test, then apply the Before archive's four subfolders over that copy only. Its 115 PNGs plus eight JSON files replace exactly the changed files. To replay the independent overlay comparisons set D/test to the final verified captures, then run `python research/r1/ninth/streets/opacity.py "$D"` and `python research/r1/ninth/sightlines/opacity.py "$D"`. Compare each JSON result to the corresponding opacity.json. Other workstream acquisition and history checks require additional privately held inputs. Do not promote these comparison packages into the public viewer.
