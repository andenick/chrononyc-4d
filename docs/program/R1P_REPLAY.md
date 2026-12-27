# R1P · Private review and replay

**R1 is open.** Keep these local and outside sync services. No deployment, redistribution or archive contact. Use [the findings](R1P_EXECUTION.md) to interpret the evidence.

## View the comparisons

- **ChronoNYC-R1P-Inspect.html** is the self-contained camera book. Save and open it in a browser that permits local scripts. Try Charlotte Street, plan, 2017. Compare the original, survey and ledge variants. For a side view choose a 90° orbit. Tap the model or focus it and use arrow keys. Identity and depth come from the same camera. Explore the Wurts plate for Manhattan. The book requires no WebGL. Testing here used local HTTP because the managed browser disallows direct file navigation.
- **Explore** is the interactive single-file viewer with WebGL. Extract it and open `Explore.html?camera=1#charlotte_st`. For loopback use `python -m http.server 8791 --bind 127.0.0.1` from the extracted folder and go to `http://127.0.0.1:8791/Explore.html?camera=1#charlotte_st`. Use `eastern_pkwy`, `union_square` or `astoria_33_31` for the other places. Stop with Ctrl+C.
- **Compact** is the 63-file review build. Serve as above and open `http://127.0.0.1:8791/?review=charlotte_st&camera=1`. **Pilot** adds the detailed viewer. Copy Compact's review and tilesets folders into a fresh directory and overlay the contents of Pilot/viewer, replacing duplicate files. Serve the result and open the root URL. Optional 2K textures remain outside the distribution.
- **Frames** contains the unmodified C captures, reference panes, earlier sidecars and normalized NOAA samples. **Evidence** contains the branch bundle, source notes, manifests, screenshots, scripts and test logs. Open QA/sheets/index.json for the keys to the six overview sheets. QA/candidate.json pins the input and output trees, QA/review.json pins observations, QA/disposition.json records the decision. QA/restore.log is an independent source check. The source tree does not include raw bulk archives.

## Reproduce offline

Verify the download hashes with `sha256sum -c ChronoNYC-R1P-SHA256SUMS.txt` in the downloads directory. Extract the five ZIPs to Explore, Compact, Pilot, Frames and Evidence. Set A to their absolute parent, O to a fresh absolute directory path outside the checkout. Use a disposable clone at base 27dca5b9078bd0c0ea1ed452257642d34da7f6be and run from its root. Use the project's Python environment with Shapely 2.1, laspy, pyproj, NumPy, Pillow, pytest and Playwright, local Chromium and the viewer lockfile dependencies. Keep the review data external.

```bash
set -euo pipefail
for item in Explore Compact Pilot Frames Evidence; do
  (cd "$A/$item" && sha256sum -c SHA256SUMS)
done
git bundle verify "$A/Evidence/ChronoNYC-R1P.bundle"
git fetch "$A/Evidence/ChronoNYC-R1P.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
export PYTHONPATH=src
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
A="$A" O="$O/book" bash "$A/Evidence/QA/frames.sh"
cmp "$O/book/Inspect.html" "$A/ChronoNYC-R1P-Inspect.html"
python scripts/qa_r1p_ledger.py "$O/book" "$O/check-book"
python scripts/qa_r1p_camera.py "$O/pack" "$O/fresh/frames"
python scripts/qa_r1p_motion.py "$O" "$O/motion"
python -m pytest -q tests/test_r1p_camera.py
```

The build script restores pre-study pilot scenes, regenerates the pinned zones, stages both changes, compiles the three builds and compares default file inventories and standalone bytes. QA/frames.sh expects a fresh extraction. It links Compact into the frame tree and restores earlier copies via symlinks only after matching original sidecar digests, then compares the book inputs, roof results, image checks and ledge report. These links verify preserved bytes. They do not produce independent new A or B renders. Fresh GPU output can vary with browser and rasterizer. Retain any differences for inspection. See [independent test method](R1P_RENDERER.md) for analyst controls and their original scratch-layout dependencies.
