# Replaying the R1F investigation

[Read the findings and limits](R1F_EXECUTION.md) first. Use a new unsynced folder outside the checkout. The private ZIPs include internal SHA-256 lists. Keep `index.html` and `Native.html` together. If the browser blocks direct file access, serve that extracted folder on loopback only.

```sh
python -m http.server 8791 --bind 127.0.0.1
```

Open `http://127.0.0.1:8791/` in a WebGL 2 browser. Stop with Ctrl+C. The source reader requires Web Crypto. It is independent of WebGL. The gallery in `Cameras.html` is also self-contained. The swipe controls show two dates in Native and two renderings of one date in Cameras.

## Rebuild

Use the [R1E dependencies and cache setup](R1E_REPLAY.md). Run from the project root with the project Python environment, GDAL tools, OpenCV, PyProj and Playwright Chromium available. The two map inputs are the original verified USGS GeoTIFFs named CENTRAL and BROOKLYN. Recheck original OTI tile receipts as in [R1B](R1B_TILES.md). No transfer to a sync folder is needed. Use a new OUT path on each replay.

```sh
set -eu
export PYTHONPATH=src
OUT=/workspace/scratch/new-r1f
TILES=/workspace/scratch/r1b/tiles
MAPS=/workspace/scratch/r1-archives
mkdir -p "$OUT/QA" "$OUT/combined"
(cd viewer && npm ci && npm run build -- --mode review --outDir "$OUT/full")
python scripts/r1b_windows.py "$OUT/full" "$TILES" "$MAPS"
python scripts/r1d_stage.py "$OUT/full"
python scripts/r1e_stage.py "$OUT/full"
python scripts/r1f_native.py "$TILES" "$MAPS" "$OUT/source.json"
(
  cd viewer
  node build-review.mjs "$OUT/full" "$OUT/pack" --compact
  node build-review.mjs "$OUT/full" "$OUT/ChronoNYC-R1F.html"
  node build-review.mjs "$OUT/full" "$OUT/combined/index.html" --paired
  node build-native.mjs "$OUT/source.json" "$OUT/combined/Native.html"
)
python scripts/r1d_delivery.py "$OUT/full" "$OUT/pack" "$OUT/QA"
```

The native manifest contains original bytes. Keep it outside Git. Rebuild from trusted sources only. Compare output hashes to [review.json](../../research/r1/sixth/native/review.json). The source window CSV uses LF in the checkout. The initial private raw captures used the CSV writer's CRLF default. The two formats have identical fields.

## Independent source and camera checks

```sh
python scripts/qa_r1f_native.py "$OUT/combined" "$OUT/source.json" "$TILES" "$MAPS" "$OUT/native" pixels
python scripts/qa_r1f_native.py "$OUT/combined" "$OUT/source.json" "$TILES" "$MAPS" "$OUT/native" controls
python scripts/qa_r1e_views.py "$OUT/pack" "$OUT/paired" --paired-plans
python scripts/r1f_camera.py "$OUT/paired" "$OUT/native" "$OUT/challenge"
python scripts/qa_r1f_camera.py "$OUT/challenge/Cameras.html" "$OUT/reader"
(cd research/r1/sixth/atlas && OPENBLAS_NUM_THREADS=1 python -B camera_check.py "$TILES" "$OUT/paired" "$OUT/stricter.csv")
```

Same-device replay expects exact RGB matches for 257 readbacks and agreement along 372 overlap strips. The column and row address is zero-based in source pixels and letter/one-based in window labels. Negative window offsets are padding. USGS crops report source sheet pixels. The aerial probe reports mosaic position, XYZ tile and local pixel. The comparison browser tests all 36 pairs at both widths and the mode controls on a sample from each area.

Keep camera widths, two layout sizes and the 1924/1951 comparison intact. If a different browser, driver or screen yields different PNG digests, preserve both builds. Inspect the difference and establish its cause before changing receipts. The strict atlas replay checks the frozen shot hashes and requires the original captured frames. The [atlas](R1F_ATLAS.md) and [pilot](R1F_PILOTS.md) notes give the additional source prerequisites.

## Regression and release holds

```sh
python scripts/qa_r1_review.py "$OUT/pack" "$OUT/frames"
python scripts/r1_frame_check.py "$OUT/pack" "$OUT/frames" "$OUT/QA/transport.csv"
python scripts/r1_gallery.py "$OUT/frames" "$OUT/Review.html" --investigated
python scripts/qa_r1c_gallery.py "$OUT/Review.html" "$OUT/QA"
python scripts/qa_r1d_studies.py "$OUT/pack" "$OUT/studies"
python scripts/qa_r1c_app.py "$OUT/ChronoNYC-R1F.html" "$OUT/QA"
python scripts/qa_r1e_views.py "$OUT/pack" "$OUT/views"
python scripts/r1e_projection.py "$OUT/pack" "$OUT/views" "$OUT/QA/projection.csv"
python scripts/qa_r1e_transitions.py "$OUT/pack" "$OUT/after"
python scripts/qa_r1d_delivery.py "$OUT/full" "$OUT/delivery-full"
python scripts/qa_r1d_delivery.py "$OUT/pack" "$OUT/delivery-pack" --pinned --reference "$OUT/delivery-full/measurements.json"
python scripts/qa_r1e_mobile.py "$OUT/pack" "$OUT/mobile" --inventory
python scripts/qa_r1f_resilience.py "$OUT/pack" "$OUT/resilience"
python scripts/validate_research.py --strict --status
python scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings
python scripts/validate_reconstruction_policy.py --strict
pytest -q tests/
```

Policy validation uses the prepared local PostGIS database and KTX tools. The [graphics report](R1F_RESILIENCE.md) describes the intentional failures and baseline comparison. Release contents and private build budgets are distinct. No command here publishes a site, transfers a dataset, authorizes community review or changes rights.

The incremental `ChronoNYC-R1F.bundle` uses the [R1D restoration procedure](R1D_REPLAY.md) and requires commit `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. Verify and fetch into a separate local checkout containing the prerequisite, compare the head and tree IDs to QA/restore.log and check the worktree. The bundle contains the code and bounded research evidence. Obtain raw cache access separately.
