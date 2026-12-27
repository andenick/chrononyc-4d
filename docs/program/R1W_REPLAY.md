# Replay the shadow study

Open **ChronoNYC-R1W-Shadows.html** locally with JavaScript enabled. The small reader contains all comparison pictures, with no server, GPU, external requests or login required. Select one of four areas, a window and an aerial. The cue is available on 1924 only. In the Arch simulation, the box is the control and the object itself is hidden. The Parks archive contains six credited extracts. If the device restricts downloaded HTML, put just the HTML in a private directory, run `python -m http.server 8791 --bind 127.0.0.1` there, and open `http://127.0.0.1:8791/ChronoNYC-R1W-Shadows.html`. The automated reader test used in-memory HTML in Chromium.

## Interactive pilots

Keep the archives off synced storage. Verify `ChronoNYC-R1W-SHA256SUMS.txt`, then extract the four zip files to separate folders named `Compact`, `Pilot`, `Evidence` and `Frames` beside the original files. Verify each internal SHA256SUMS file. Copy Compact's `review` and `tilesets` trees into a new empty directory. Overlay the contents of `Pilot/viewer` into that directory. Only serve this assembled viewer on loopback. Choose Brooklyn, then 1924 Ridge & Park. Turn on **Study simulated ground shadows** under the solar clock. Change the time, then uncheck the study to return to the imagery. The 1924 preset's day and time are scene settings. They do not identify a flight.

Serve Compact separately to inspect the four-area comparison at `/?review=charlotte_st&sight=1&grade=1`. Compact is unchanged from R1V. This handoff excludes optional 2K textures and the raw research caches. None of these files are approved for public hosting.

## Source and QA replay

Set `A` to the absolute archive directory, including the zip files, extracted folders and reader. Set `O` to a new working directory outside the repository. Use a disposable local checkout with the base commit `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. Verify the two final IDs against `Evidence/QA/restore.log`.

```sh
bundle="$A/Evidence/ChronoNYC-R1W.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Use the project Python environment, Chromium with Playwright and locked viewer dependencies. Keep the same encoder and renderer versions when comparing hashes. For complete baseline checks use the local PostGIS fixture and KTX tools. These steps rebuild the reader from the archives and compare the historical pin set, projected masks and compiled browser fixture.

```sh
export PYTHONPATH=src:scripts
mkdir "$O"
python "$A/Evidence/QA/replay.py" "$A"
python scripts/qa_r1w_reader.py "$A/ChronoNYC-R1W-Shadows.html" "$O/reader"
python scripts/r1u_coverage.py "$O/coverage" --shadows
(cd viewer && npx --no-install tsc --noEmit && npx --no-install vite build --mode review --outDir "$O/full")
cp -r "$A/Compact"/{tilesets,review} "$O/full/"
cp -r "$A/Pilot/viewer"/{tilesets,review} "$O/full/"
(cd viewer && node qa/build-shadow-probe.mjs "$O/full/probe.html")
python scripts/qa_r1w_shadow.py "$O/full" "$O/masks" --prior research/r1/twentythird/a.json
cmp "$O/masks/report.json" research/r1/twentythird/d.json
python scripts/r1w_receiver.py "$O/full" "$O/masks"
python scripts/qa_r1w_state.py "$O/full" "$O/controls"
python -m pytest -q research/r1/twentythird/verification/test_sun.py
python research/r1/twentythird/verification/compare.py "$O/full"
bash "$A/Evidence/QA/gates.sh"
```

Use `scripts/qa_viewer.py` on the local server for picking and draw checks. The recorded `QA/pilot.py` run additionally required locally generated 2K textures. The comparison payload supplies the Arch, shared with both viewers. A first archive check looked for that mesh in Pilot. The corrected replay reads it from Compact.

[Geometry checks](R1W_VALIDATION.md) distinguish the projection and the independent orbital estimate. The legacy comparison uses R1V, with probe stages A at `ef34500`, B at `ab0177b`, C at `cf1a772` and D at `18f9960`. `Frames/frames` contains deduplicated lossless captures referenced by the four report indexes. Original OCR, LiDAR and research caches used for [Brooklyn](R1W_BROOKLYN.md) and [three other areas](R1W_AREAS.md) are not required for the packaged reader or included as a bulk archive. Their acquisition checks require the retained source caches. The final browser and archive checks are in `Evidence/QA`.
