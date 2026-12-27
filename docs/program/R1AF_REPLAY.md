# R1AF · Private access and reproduction

Check the delivery files with `sha256sum -c ChronoNYC-R1AF-SHA256SUMS.txt`. No account or external service is required for local inspection. Use a new private unsynced folder. Never serve the repository or QA tree.

## Explore

Put `ChronoNYC-R1AF-Compare.html` alone in a folder called `compare`. From its parent run `python -m http.server 8791 --bind 127.0.0.1 --directory compare`. Open [the field review](http://127.0.0.1:8791/ChronoNYC-R1AF-Compare.html) on that computer. It was tested offline after this initial load. Managed browsers may block direct file navigation. Stop the server with Ctrl+C before starting another.

* At Eastern Parkway choose **Compare seasons** under Right side. Keep the same camera and watch the surface around the Arch. In **Surface map**, red includes upward-facing ledges. **Aerial with models** preserves the original ground image. Compare these to the two archive entries. The entrance and the north-end landing are separate questions.
* At Charlotte Street compare the two addresses by changing Reference. Enlarge and pan for the printed block. Test the 2024 closer view as well as 1996. An image match cannot establish the footprint in 1916.
* At Union Square look for Lincoln on the west island. Switch to the 1894 photographs. The 1924 and 2026 choices refer to filters over a common aerial. The riders' move dates are still unknown.
* At Astoria compare the two held crossings to the separate 33-02 diagram. The test leaves both aerials unchanged. On narrow screens use Fit for the entire chart.
* Open the research register underneath any view. Change the period, topic and evidence filters. Open individual questions for limitations and next checks. Report names refer to the local Evidence archive. Filters do not change the scene date.

For live 3D extract Evidence to `Evidence`. Keep the two viewer ZIPs intact. Compact is unchanged from R1AD. Build the private 452-file default tree from their parent directory.

```sh
python Evidence/QA/assemble.py ChronoNYC-R1AD-Compact.zip ChronoNYC-R1AF-Pilot.zip --out local-viewer
python -m http.server 8791 --bind 127.0.0.1 --directory local-viewer
```

Open [the pilots](http://127.0.0.1:8791/?pilot=charlotte_st). Select Eastern Parkway, 2026 Cultural Spine and the 1996 aerial. Under Aerial imagery & terrain select **Compare aerial and scene**. Drag the handle, or use arrow keys, Page Up, Page Down, Home and End. Enable **Keep aerial under models**. Pick buildings on the right only. Press Escape on the handle to close. The four-area compact map is available through All four areas. The diagnostic views and register live in the separate comparison file.

## Reproduce the evidence

Extract Atlas-QA, Pilot-QA and Iterations into separate folders. Verify each archive manifest in its own folder. Merge only their `QA` subdirectories into `Evidence/QA`. Atlas-QA contains final field C, plans, ordinary pilot shots and mobile comparisons. Pilot-QA contains season tests, desktop splits and pick tests. Iterations contains superseded field A and B. `phone-review.json` preserves the interim report reviewed after the nine phone captures. The completed run is `small/report.json`.

In a fresh private clone with the project Python environment and base `27dca5b9078bd0c0ea1ed452257642d34da7f6be`, set `P` to the absolute parent of `Evidence`, `compare` and `local-viewer`.

```sh
Q="$P/Evidence/QA"
A="$P/replay"
mkdir "$A"
git bundle verify "$P/Evidence/ChronoNYC-R1AF.bundle"
git fetch "$P/Evidence/ChronoNYC-R1AF.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
export PYTHONPATH=scripts:src OPENBLAS_NUM_THREADS=1
R=research/r1/thirtysecond
python "$Q/audit.py" > "$A/verification.json"
cmp "$A/verification.json" "$R/verification.json"
python scripts/r1u_coverage.py "$A/registry" --surfaces
diff -r "$Q/registry" "$A/registry"
python scripts/r1af_field.py "$Q" "$A/field.html"
cmp "$P/compare/ChronoNYC-R1AF-Compare.html" "$A/field.html"
python "$Q/previous.py" "$P/local-viewer" "$A/prior"
rc=0
python scripts/r1af_surface.py "$A/prior" "$Q/pairs" "$A/scores.csv" || rc=$?
test "$rc" = 1
cmp "$R/scores.csv" "$A/scores.csv"
cmp "$R/scores.json" "$A/scores.json"
```

The expected nonzero status records 11 failures. Require both exact files to distinguish this from an error. Four earlier files restore the pre-overlay build. The delivered QA scripts use Chromium 156 with software WebGL and Playwright. New captures require revalidation and may differ with browser, font or renderer. Use fresh output directories.

```sh
python scripts/qa_r1ae_field.py "$A/field.html" "$A/field-c" --offline
python scripts/qa_r1af_pairs.py "$A/prior" "$A/pairs" BK BX reserve
python scripts/qa_r1af_overlay.py "$P/local-viewer" "$A/small" phone dense
python scripts/qa_r1af_overlay.py "$P/local-viewer" "$A/large" desktop hold
python scripts/qa_r1ae_pick.py "$P/local-viewer" "$A/pick" --models
```

The gates in `QA/gates.sh` require the database. The original local build script records the previously staged trees. It cannot bootstrap a cold vault. The standard pilot harness checks a separate 2K folder excluded from the default delivery. Research scripts may need the original private caches and manual readings. See [findings and limits](R1AF_EXECUTION.md).
