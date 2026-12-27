# R1J · Reproduce the four-area comparison

Keep every package in a private, unsynced folder. Read the [results and limits](R1J_EXECUTION.md). No remote viewer account or API key is needed. Loopback works on the test computer. Direct file opening can be restricted by browser policy.

## Open the app

Extract **Explore**. From the folder that contains `Explore.html` run `python -m http.server 8791 --bind 127.0.0.1`. On that computer use a WebGL 2 browser to open [Charlotte](http://127.0.0.1:8791/Explore.html?pair=1#charlotte_st), [Eastern Parkway](http://127.0.0.1:8791/Explore.html?pair=1#eastern_pkwy), [Union Square](http://127.0.0.1:8791/Explore.html?pair=1#union_square) or [Astoria](http://127.0.0.1:8791/Explore.html?pair=1#astoria_33_31). Stop with Ctrl+C. The exact filename and all four routes were tested on a random loopback port. See `QA/portable`.

**Compact** loads assets as needed. Run the same server from its extracted root. For **Viewer**, use its `viewer` subfolder. Both support [the paired view](http://127.0.0.1:8791/?review=union_square&pair=1). Viewer also includes the two original pilots at the root. It excludes the 50 optional desktop material files. Compact checksums and counts refer to the 47 app files, excluding archive instructions and checksums.

**Visual** opens without a GPU. Start with Four-areas.jpg, then the four sheets in transfer/. **Frames** holds the exact final browser captures and per-area hashes. **Earlier** holds superseded screens, page code and baseline Union Square scene manifests. **Evidence** contains reports, QA, an incremental Git bundle and research receipts. The historic atlas scans, subscriber directories and raw laser packets are excluded. Inspect each archive's START-HERE.txt for attribution. Do not distribute the private assets or transfer them to a shared drive.

## Restore

Run `sha256sum -c ChronoNYC-R1J-SHA256SUMS.txt` beside all seven ZIPs. Extract into seven folders named after the short labels above. Run `sha256sum -c SHA256SUMS` in each. From a clone with prerequisite `27dca5b9078bd0c0ea1ed452257642d34da7f6be`, set A to the absolute parent of those folders and W to a new absolute scratch directory outside the checkout.

```sh
git bundle verify "$A/Evidence/ChronoNYC-R1J.bundle"
git fetch "$A/Evidence/ChronoNYC-R1J.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../review-r1j FETCH_HEAD
cd ../review-r1j
export PYTHONPATH=src
mkdir -p "$W"/{images,site,single,qa}
```

Use Bash, Python 3.12 with the project, GIS and QA dependencies (including Shapely, pyproj, NumPy, Pillow, OpenCV, Playwright), DejaVu Sans, Node 24 with viewer lockfile dependencies, and Chromium on PATH. Original run used Chromium 156, SwiftShader and Vite 8.4.6. Use an isolated checkout with the same private inputs and local PostGIS configuration for the broader policy suite. See [prior replay](R1I_REPLAY.md). A Git bundle alone does not contain the local database or ignored assets.

## Rebuild and inspect

The following uses the supplied, audited R1H-derived private tiles. For rebuilding those upstream inputs see [R1H](R1H_REPLAY.md). The full audit covers the local Vite tree. The optional 2K input changes its inventory and hash. The review-only area comparisons do not use that tier.

```sh
(cd viewer && npx --no-install tsc --noEmit && npx --no-install vite build --mode review --outDir "$W/site")
cp -r "$A/Viewer/viewer/tilesets" "$A/Viewer/viewer/review" "$W/site/"
cp "$A/Earlier/r1h/full/review/union_square/scene.json" "$W/site/review/union_square/"
cp "$A/Compact/review/union_square/1942.1233.jpg" "$W/images/CMA1.jpg"
cp "$A/Compact/review/union_square/1942.1471.jpg" "$W/images/CMA2.jpg"
python scripts/r1j_stage.py "$W/images" "$W/site"
(cd viewer && node build-review.mjs "$W/site" "$W/pack" --compact && node build-review.mjs "$W/site" "$W/single/index.html")
python scripts/r1d_delivery.py "$W/site" "$W/pack" "$W/qa"
python scripts/qa_r1j_link.py "$W/pack" "$W/frames" --mode matrix
python scripts/r1j_pixels.py "$W/pack" "$W/frames" "$W/qa"
python scripts/qa_r1j_recovery.py "$W/pack" "$W/qa/fault" fail
python scripts/qa_r1j_recovery.py "$W/site" "$W/qa/site" full
python scripts/qa_r1j_recovery.py "$W/single" "$W/qa/single" single
python -m pytest -q tests/test_r1j_link.py
```

For an offline check without building, run the pixel verifier with `"$A/Compact" "$A/Frames" "$W/qa"`. For the archived final comparison, copy the unchanged PNGs from Frames to a scratch copy of Earlier/frames.

```sh
cp -r "$A/Earlier/frames" "$W/prior"
for site in charlotte_st eastern_pkwy union_square astoria_33_31
do
  cp "$A/Frames/$site/"*.png "$W/prior/$site/"
done
python scripts/r1j_review.py "$W/prior" "$A/Frames" "$W/visual"
cmp "$W/visual/delta.json" research/r1/tenth/link/delta.json
```

## Version map

| Index SHA-256 prefix | Earlier page | Recorded screens | Assets |
|---|---|---|---|
| a0123e7f | r1h/pack | before | R1H compact |
| ac0df025 | compact | first | R1H compact |
| 456a5635 | pack | test | Current compact |
| bab725ae | final | frames | Current compact |
| 7f977573 | Current Compact | Frames | Current compact |

To recover R1H compact assets, copy Compact/review and Compact/tilesets to a fresh directory if present, omit the two new JPEGs, and use Earlier/r1h/pack/review/union_square/scene.json instead of the current scene file. Include any other asset folders listed in the compact manifest. Add the desired index.html to a scratch copy. Use `--mode before` on the baseline. Earlier/test also reuses the identical PNGs in Frames. Archive names indicate chronology within this investigation only. The authoritative run is QA/release. QA/build.log and QA/compare-initial.log preserve two failed checks discussed in the report. New browser versions may yield different pixels, layout and timing. Review mismatches before changing any tolerance.

[Independent browser procedures](R1J_INDEPENDENT.md) · [Pilot controls](R1J_PILOTS.md) · [Manhattan and Queens procedures](R1J_ATLAS.md)
