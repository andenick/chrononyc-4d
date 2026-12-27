# R1C replay

Read the [findings](R1C_EXECUTION.md) before interpreting any screenshot. All generated outputs are for private inspection in an unsynced working folder. No script below deploys a site. Use a clean checkout with the P2 Python dependencies, the locked viewer dependencies, ImageMagick, Chromium and Playwright. Verify the prerequisite before applying the incremental bundle. Keep the input caches from the [expanded window study](R1B_REPLAY.md). The public archives do not belong in Git.

## Build and test

The paths below assume the cloud workspace layout. Pick a new output folder for each run. The study generator refuses to overwrite a directory. Only the first command group needs a working copy of the repository and no historical raster cache.

```sh
set -eu
export PYTHONPATH=src
OUT=/workspace/scratch/private-r1c-replay
mkdir -p "$OUT/QA"
(cd viewer && npm ci)
python scripts/r1c_landmarks.py "$OUT/models"
(cd viewer && node build-sections.mjs "$OUT/models" "$OUT/Sections.html")
python scripts/qa_r1c_sections.py "$OUT/Sections.html" "$OUT/sections"
python -m pytest -q tests/test_r1c_evidence.py
python research/r1/third/mn/check.py
```

Rebuild the comparison viewer and the source gallery. The gallery reuses the exact 104 frame manifest. The app checker serves just the one HTML file at a temporary loopback address with external requests blocked.

```sh
(cd viewer && npm run build -- --mode review --outDir "$OUT/build")
python scripts/r1b_windows.py "$OUT/build" /workspace/scratch/r1b/tiles /workspace/scratch/r1-archives
python scripts/r1_candidate_audit.py "$OUT/build" "$OUT/QA/final-tree.json"
(cd viewer && node build-review.mjs "$OUT/build" "$OUT/ChronoNYC-R1C.html")
python scripts/qa_r1c_app.py "$OUT/ChronoNYC-R1C.html" "$OUT/QA"
python scripts/qa_r1_review.py "$OUT/build" "$OUT/frames"
python scripts/r1_frame_check.py "$OUT/build" "$OUT/frames" "$OUT/QA/final-transport.csv"
python scripts/r1_gallery.py "$OUT/frames" "$OUT/Review.html" --investigated
python scripts/qa_r1c_gallery.py "$OUT/Review.html" "$OUT/QA"
```

The second R1C build reused the first R1C build's already staged private review directory and pilot tiles. The full tree comparison shows unchanged data hashes. A replay can regenerate both with the window recipe above. Use the release gates from the project README, including the local PostGIS audit, before any further handoff. The public tree is unchanged. The previously optional R1B 2K archive matches the corresponding paths in this tree.

## Reading the QA evidence

* The **Evidence** archive has the bundle, observations, seven study models, source manifests, controller screenshots and QA logs. The Git bundle also contains earlier reports and scripts. Raw source scans remain separate. Digest and identifier checks establish record identity only.
* **Pilots-frames** and **Expansion-frames** contain the 104 final four-area comparison frames in lossless PNG. Match them against QA/final-frames.json. The overview labels and independent camera dates are deliberate. Do not count these as the 48 commissioned camera families.
* **Landmark-frames** contains 52 PNGs per iteration. Only pass3 corresponds to the current Sections.html. See [independent review](R1C_INDEPENDENT.md). No source photographs or facade texture extractions are packaged.
* **App** is the standalone four-area inspection. **Studies** contains Sections.html and Review.html. **Viewer** contains the server-based build with optional textures excluded. This build does not meet public release size constraints.

A newer acquisition, label, filter, model or release tree needs a new replay. Preserve the preceding manifests for comparison. No approval follows automatically from passing any of these checks.
