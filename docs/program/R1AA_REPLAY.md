# R1AA · Local replay

Keep these files private and unsynced. Open **ChronoNYC-R1AA-Review.html** for four neighborhood investigations and 15 camera comparisons. **Outlines.html** compares 44 disputed records against historical aerials. Both books are script-free. **Explore.html** is the interactive four-area comparison. In Union Square choose **Inspect withheld outlines**, record 3, **1904 photo & 1912 atlas**. The panel needs WebGL 2 for the surrounding viewer and a browser with Web Crypto. If downloaded HTML is restricted, serve the standalone file by itself on a private loopback address.

The detailed 3D pilots require **Compact** and **Pilot** together. Extract each archive to a separate private folder of its short name under an absolute path `A`. Put the HTML files next to them with their complete filenames. Verify the outer checksums with `sha256sum -c ChronoNYC-R1AA-SHA256SUMS.txt`. Verify `sha256sum -c SHA256SUMS` from within each extracted folder. Set `O` to a new private output path. Do not expose the evidence folders.

```sh
mkdir -p "$O/full"
cp -r "$A/Compact"/{review,tilesets} "$O/full/"
cp -r "$A/Pilot/viewer/." "$O/full/"
python -m http.server 8791 --bind 127.0.0.1 --directory "$O/full"
```

Open http://127.0.0.1:8791/?pilot=eastern_pkwy and choose 2026, then the 1996 aerial. In **Aerial imagery & terrain**, check **Inspect aerial only**. Uncheck it to return. Try the 1951 layer in Charlotte Street with the split slider at 50% and the circular loupe. Stop the server with Ctrl+C. The optional 2K tier is local only and excluded from these archives.

## Restore code and replay captures

In a disposable local clone containing the original P2 commit and its history, compare the two Git hashes to `Evidence/QA/restore.log`. Activate the project Python environment. The pixel checks use NumPy, SciPy and Pillow. Browser checks require Playwright and Chromium. Use a filesystem supporting directory symlinks for the recorded replay.

```sh
bundle="$A/Evidence/ChronoNYC-R1AA.bundle"
git cat-file -e 27dca5b9078bd0c0ea1ed452257642d34da7f6be^{commit}
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
python scripts/r1aa_replay.py "$O/full" "$A/Trials" "$O/rescore"
python scripts/r1u_coverage.py "$O/registry" --frontage
bash "$A/Evidence/QA/gates.sh"
```

The numerical replay uses the recorded matrices and checks all source hashes required from the assembled viewer. It expects losses in the matrix, winter and reserved trials. The index stubs in Trials are for score replay only. The tests assert that failures remain visible in the original rows. A fresh run should preserve any new observations separately.

```sh
python scripts/qa_r1aa.py "$O/full" "$O/matrix" matrix
python scripts/qa_r1aa_frontage.py "$A/Compact" "$O/front"
python scripts/qa_r1aa_frontage.py "$A/ChronoNYC-R1AA-Explore.html" "$O/standalone"
python scripts/qa_r1aa_review.py "$A/ChronoNYC-R1AA-Review.html" "$O/book"
python scripts/qa_r1y_cases.py "$A/Compact" "$O/capture" z
python scripts/qa_r1y_book.py "$A/Compact" "$A/ChronoNYC-R1AA-Outlines.html" "$O/outlines"
```

Other stages for `qa_r1aa.py` are `delay`, `controls`, `winter`, `reserve`, `lens` and `both`. Use fresh directories. A score command such as `python scripts/r1z_ground.py "$O/full" "$O/matrix" "$O/matrix.csv"` returns 1 on a failed comparison. Investigate every loss. The old and current loader waits and stats must be interpreted separately.

## Evidence map

- **Frames** holds the D captures, standalone QA and the four earlier C frames and report that differ. Copy `d/capture` and overlay `c/capture` to recover the earlier set. D supersedes the C Q16 wording.
- **Trials** includes the old and delayed captures, A pilot measurements, the two pre-final historical panels, the C reserved zoom and the prior R1Z lens pair. The complete build trees A–C are not included. Use the verified D viewer for fresh tests. The full-build verifier ran against those working trees during development.
- **Evidence** includes the source bundle, research receipts, independent reports, verification logs and illustrated controls. `QA/verified.log` records the corrected checks. `QA/change.log` and `QA/verify.log` are earlier failed assertions. `QA/first-standalone.log` is the superseded reader selector. `QA/single` is the C app. Frames contains the final D standalone run. `QA/registry` contains the 480 open questions. Use `QA/proof` for the project diagrams and city crops. Separate source caches are required to repeat the city tile and point-cloud research. The [R1Z replay](R1Z_REPLAY.md) lists the original OTI panel inputs.
- The supplied 1904 photograph derives from the [plate receipt](../../research/r1/twentyseventh/manhattan/plates.json). Its 2,102 × 2,678 page was scaled in full to 600 × 764 WebP at quality 78. The atlas canvas reads a 1,070 × 790 rectangle from (250, 2400) of the previously pinned 1912 plate. The independent source review concerns the publication and address evidence. Grayscale equality checks refer to the delivered derivative and decoded atlas crop.

See the [execution report](R1AA_EXECUTION.md) for the unresolved ordinary views, delivery budget and remaining gates.
