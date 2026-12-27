# R1X private replay

## Inspect a case

Download **ChronoNYC-R1X-Review.html** and open in a browser with JavaScript. There is no account step. Pick a building ID. **Prior build** and **Revised** use the same aerial and record date. **Snapshot** switches to the 2024 aerial with the December 26, 2026 inventory. **Full size** centers the captured site. Pan within the image to read the inspector. The controls pictured inside the image are part of the screenshot.

For a live map and 3D comparison, open **ChronoNYC-R1X-Explore.html** instead. Choose the area, **Footprint outlines**, then search for the BIN. Set the record date independently of the aerial. Expand **Where are the records?** for date holds and coverage counts. **Compare map & 3D** opens the linked case. The lightweight 2D map is available when WebGL is unavailable. To reproduce the linked views use the 1924 image and change only the date selector.

The static reader was tested with the HTML loaded in memory. The standalone app was tested as a single isolated file on loopback. Local download handling varies. If a browser restricts downloaded scripts, put the HTML files alone in a private folder, run `python -m http.server 8791 --bind 127.0.0.1` there and open `http://127.0.0.1:8791/ChronoNYC-R1X-Explore.html`. The archived data is for local review only. Keep everything off synced storage.

## Inspect the builds

Check `ChronoNYC-R1X-SHA256SUMS.txt` and verify each zip's internal SHA256SUMS after extracting into separate Compact, Pilot, Frames and Evidence directories. For detailed pilots, copy Compact's review and tilesets directories into an empty directory, then overlay the contents of Pilot/viewer. Serve the assembled directory on loopback. The optional local 2K textures are excluded. Compact can also be served on its own for the four-area comparison. The other two archives contain internal evidence. Never serve those folders.

Frames contains three sequences. Use `before` for the R1W baseline, `a/capture` for the intermediate R1X run and `viewer/capture` for the revision. Only the comparison pack was used in the intermediate run. The final full viewer includes the missing worker caught by pilot QA. Evidence/QA/linked holds the standalone 3D trials. Evidence/QA/centered contains the last reader trial. Earlier QA failures are preserved under separate names.

## Recover source

Set `A` to the absolute archive directory, `O` to a new private working directory outside the checkout. Begin in a disposable checkout containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be`.

```sh
bundle="$A/Evidence/ChronoNYC-R1X.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Compare both hashes with `Evidence/QA/restore.log`. Use the project Python and Node environments. The following replays use the private packed assets instead of reacquiring source imagery. Keep any existing build output separate. For the pilot QA with `--check-2k`, the locally generated 2K materials also need to be present.

```sh
export PYTHONPATH=src
mkdir -p "$O"
(cd viewer && npx --no-install tsc --noEmit && npx --no-install vite build --mode review --outDir "$O/full")
cp -r "$A/Compact"/{review,tilesets} "$O/full/"
cp -r "$A/Pilot/viewer"/{review,tilesets} "$O/full/"
(cd viewer && node build-review.mjs "$O/full" "$O/pack" --compact && node build-review.mjs "$O/full" "$O/Explore.html")
python scripts/r1d_delivery.py "$O/full" "$O/pack" "$O/integrity"
python scripts/qa_r1x_dates.py "$O/pack" "$O/capture" final
python scripts/qa_r1x_portable.py "$O/Explore.html" "$O/linked"
python scripts/r1x_review.py "$A/Frames/before" "$A/Frames/viewer/capture" "$O/Review.html"
python scripts/qa_r1x_review.py "$O/Review.html" "$A/Frames/before" "$A/Frames/viewer/capture" "$O/reader"
python scripts/r1u_coverage.py "$O/registry" --inventory
python -m pytest -q research/r1/twentyfourth/verification/test_qa.py
```

Use the [independent audit](R1X_VALIDATION.md) and area reports for additional replays. Fresh municipal requests, prior private builds and uncopied research caches are external dependencies. No GPU or cold-vault work is represented by this replay.
