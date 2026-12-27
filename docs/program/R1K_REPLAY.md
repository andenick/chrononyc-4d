# R1K · Open or reproduce the private aerial study

Start with the [findings](R1K_EXECUTION.md). Preserve local, unsynced copies. The fieldbook works without a portal, 3D renderer or network. Its first page links to the four areas. Tap **Index** on any other page to return. The book uses compressed copies of the browser canvases and vector circles for print.

## Interactive route

Extract Explore to a new folder. From that folder run `python -m http.server 8791 --bind 127.0.0.1`. Use a WebGL 2 browser on the same machine. Open [Charlotte](http://127.0.0.1:8791/Explore.html?ground=1#charlotte_st), [Eastern Parkway](http://127.0.0.1:8791/Explore.html?ground=1#eastern_pkwy), [Union Square](http://127.0.0.1:8791/Explore.html?ground=1#union_square) or [Astoria](http://127.0.0.1:8791/Explore.html?ground=1#astoria_33_31). Stop with Ctrl+C. QA/e/portable tested the exact filename at a temporary loopback port. Its 16 captures matched the standalone index build.

Switch areas at upper right. The date strip changes the left image. Both sides remain centered on the same 2024 coordinate. Choose a feature using the list, arrow buttons or small map. **View in 3D** centers the 2024 reference with the selected older aerial under the current model date. Check both dates. Panning clears the centering note. **Inspect aerial alignment** reopens the comparison. The separate disputed Brooklyn annex has no comparison control.

For Compact serve its extracted root. For Viewer serve the extracted `viewer` folder. Open [the comparison](http://127.0.0.1:8791/?ground=1&review=union_square). The full Viewer retains the two pilots on its default route and omits optional 2K materials. The app reads only local assets. No hosted service, upload or account required.

## Archive layout and source

Check `sha256sum -c ChronoNYC-R1K-SHA256SUMS.txt` beside the eight ZIPs and PDF. Extract each ZIP into a separate folder named with its short label. Check `sha256sum -c SHA256SUMS` in each. Set A to the absolute parent of these folders and W to an empty absolute scratch path outside any checkout. In a repository containing prerequisite `27dca5b9078bd0c0ea1ed452257642d34da7f6be`, use Bash.

```sh
git bundle verify "$A/Evidence/ChronoNYC-R1K.bundle"
git fetch "$A/Evidence/ChronoNYC-R1K.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../review-r1k FETCH_HEAD
cd ../review-r1k
export PYTHONPATH=src
mkdir -p "$W"/{frames,previous,site,single,qa}
cp -r "$A/Frames-West"/{charlotte_st,eastern_pkwy,audit.json} "$W/frames/"
cp -r "$A/Frames-East"/{astoria_33_31,union_square} "$W/frames/"
cmp "$A/Frames-West/audit.json" "$A/Frames-East/audit.json"
```

Use Python 3.12 with the project, GIS and QA dependencies including Shapely, pyproj, NumPy, Pillow, OpenCV, Playwright, ReportLab and DejaVu Sans. The original build used Node 24 with viewer lockfile dependencies, Vite 8.4.6 and system Chromium 156 with SwiftShader. Use local PostGIS and the prior private dependencies for the full policy suite. [R1J replay](R1J_REPLAY.md) describes upstream builds.

## Check the delivered captures

```sh
python scripts/r1k_pixels.py "$A/Compact" "$W/frames" "$W/visual"
cmp "$W/visual/transfer.json" research/r1/eleventh/ground/transfer.json
python scripts/r1k_book.py "$W/frames" "$A/Evidence/QA/e/report.json" "$W/Fieldbook.pdf"
python -m pytest -q tests/test_r1k_ground.py
```

The two frame sets contain 232 source canvases and 190 app captures. Each area has one JPG per older year and mark, a shared 2024 PNG per mark, and zoom, bare, jump and pair screens. Visual contains reduced sheets plus independent jump and pan captures. The PDF pages use 96 × 60 m windows. The 56 m zoom check is separate.

## Rebuild in fresh directories

Copy the compact source folders and restore the four previous manifests before staging. The full input needs the audited private R1J tile bounds. The full tree hash depends on optional local materials. Keep all writes outside the source tree.

```sh
cp -r "$A/Compact"/{review,tilesets} "$W/previous/"
cp -r "$A/Evidence/QA/source/"* "$W/previous/"
(cd viewer && npx --no-install tsc --noEmit && npx --no-install vite build --mode review --outDir "$W/site")
cp -r "$A/Viewer/viewer"/{tilesets,review} "$W/site/"
cp -r "$A/Evidence/QA/source/review" "$W/site/"
python scripts/r1k_ground.py "$W/previous" "$W/site" "$W/qa/report.json"
cmp "$W/qa/report.json" research/r1/eleventh/ground/report.json
(cd viewer && node build-review.mjs "$W/site" "$W/pack" --compact && node build-review.mjs "$W/site" "$W/single/index.html")
python scripts/r1d_delivery.py "$W/site" "$W/pack" "$W/qa"
python scripts/qa_r1k_ground.py "$W/pack" "$W/new-frames" matrix
python scripts/r1k_pixels.py "$W/pack" "$W/new-frames" "$W/inspection"
python scripts/qa_r1k_ground.py "$W/site" "$W/qa/site" full
python scripts/qa_r1k_ground.py "$W/single" "$W/qa/single" single
python scripts/qa_r1k_faults.py "$W/pack" "$W/qa/faults"
python scripts/qa_r1j_recovery.py "$W/pack" "$W/qa/linkfail" fail
```

Follow the [pilot](R1K_PILOTS.md), [atlas](R1K_ATLAS.md) and [independent](R1K_INDEPENDENT.md) procedures using the restored previous pack. The R1I curb data are separately required for raw gradient probe reconstruction. Metadata and cached result checks work without those files.

## Iteration record

Evidence/QA/e is authoritative. The compact index SHA-256 is `aecdd0cde8304b0be65d9881eb5294efc28f3a600db7fa73dd58758dbc2799fc`. Earlier contains page differences from this compact pack. Copy the corresponding version's pack folder over a private copy of Compact to reproduce it.

- Build a exercised compilation and packaging. Build b exposed the camera target and revealed blocked views and a failed overlay clear. It also used earlier pilot wording.
- Build c exposed a stale caption after panning. Build d used a steeper camera. Its interrupted Charlotte sweep retained visible rings on bare.jpg. Compare the matching zoom and bare captures in build e. The earlier runs are incomplete by design of the stop-on-error test.
- Build e resets the drawing buffers, uses CPU-friendly canvas readback and clears the message on pan. It passed the full rerun. New graphics versions may vary in interpolation. Keep new captures separate from the checksummed input inventory and review any mismatch.
