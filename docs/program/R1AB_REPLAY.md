# R1AB • Replay the missing building

**Private and offline.** Keep the archives in an unsynced directory. Open `ChronoNYC-R1AB-Review.html` to inspect four selected historical comparisons and the delivery controls. The standalone four-area atlas is still `ChronoNYC-R1AA-Explore.html`. It contains the existing comparison tools. To run the revised detailed viewer use the two archives below.

## Local viewer

Check the external checksums for the files you downloaded. Extract `ChronoNYC-R1AB-Evidence.zip` to `Evidence` and check `sha256sum -c SHA256SUMS` inside it. Leave Compact and Pilot zipped. From the parent directory use Python 3.10 or newer and a new output directory. The assembly utility verifies every model and asset against the private full tree, taking 57 common files from Compact and 394 from Pilot. Compact scene descriptors have their own encodings and must not replace the full ones.

```sh
python Evidence/QA/assemble.py ChronoNYC-R1AA-Compact.zip ChronoNYC-R1AB-Pilot.zip --out local-viewer
python -m http.server 8791 --bind 127.0.0.1 --directory local-viewer
```

Open http://127.0.0.1:8791/?pilot=charlotte_st&audit=1 in a current browser on the same computer. Look for the curved building right of the school, then expand **Building coverage** under **Aerial imagery & terrain**. Refresh the cached models, switch **Inspect aerial only** on and off and compare the tallies. Changing size or view may change counts. The private verifier requires Web Crypto and a secure context such as loopback. The optional 2K pack is excluded. Keep 1K selected. Stop with Ctrl+C. Never serve the evidence directory.

## Source and QA

In a disposable clone with the P2 base commit, let `A` point to the absolute archive directory. Compare the resulting commit and tree IDs with `Evidence/QA/restore.log`. The bundle contains local work after the P2 base. No remote changes are needed.

```sh
git bundle verify "$A/Evidence/ChronoNYC-R1AB.bundle"
git fetch "$A/Evidence/ChronoNYC-R1AB.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Activate the project environment with Pillow, NumPy, SciPy, Playwright and Chromium. Use fresh output folders. Rebuild Vite in review mode against the pinned private assets. `QA/build.sh` records the workspace paths used, including a hard-linked private copy of the prior data trees. For local QA the assembled `local-viewer` already includes the built code. The reviewed and public trees are different. `r1ab_inventory.py` refuses a changed root and validates the full set against the committed inventory. Do not regenerate pins as a remedy for a failed download.

```sh
F="$A/local-viewer"
Q="$A/Evidence/QA"
python scripts/r1ab_inventory.py "$F"
python scripts/qa_r1ab.py "$F" "$A/repeat" clean loss switch root away
python scripts/r1ab_verify.py "$Q/old" "$A/repeat"
python scripts/r1u_coverage.py "$A/register" --gaps
python scripts/qa_r1aa.py "$F" "$A/winter" winter
python scripts/r1z_ground.py "$F" "$A/winter" "$A/winter.csv"
```

The last command intentionally returns 1 on the recorded winter losses. Compare with `research/r1/twentyeighth/winter.csv`. The injection checks intentionally generate console errors. Exact pixel checks are appropriate on the recorded rendering stack. Investigate differences on other stacks. The old baseline can be replayed with `PYTHONPATH=scripts:src python "$Q/old.py" "$OLD_FULL" "$A/old"` against the [previous staged viewer](R1AA_REPLAY.md). The book generator uses local research caches, including lawful source scans, and prior viewer frames. The assembled book is self-contained. `QA/book.py` checks its HTML bytes in Chromium.

`QA/A` and `QA/B` hold first and revised runs. `QA/old` holds pre-fix controls. `QA/registry` holds the observation matrix. `QA/first-run.log` preserves the Node harness failure, `QA/final.log` the corrected gates. The standard 2K check in `QA/pilot.py` requires the original local high-resolution set. No device or GPU execution is implied.
