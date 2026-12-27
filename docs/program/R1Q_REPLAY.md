# R1Q · Reopen a comparison or replay the evidence

Keep the files in a private local folder outside sync services. No account, remote service or publication is needed. Read the [findings and unresolved tests](R1Q_EXECUTION.md).

## View

**ChronoNYC-R1Q-Sightlines.html** is the smallest download. Open it in a browser that allows local scripts. The book includes 67 model views and the full Wurts photograph. It needs no WebGL. For the interactive viewer extract **Explore** and open Explore.html, choose a place, then **Check street sightlines**. To jump straight to the bank, serve that directory locally with `python -m http.server 8791 --bind 127.0.0.1` and use `http://127.0.0.1:8791/Explore.html?sight=1#union_square`. Stop with Ctrl+C. The managed browser tests used loopback HTTP.

- At Union Square select 2024, **East 15th · two faces**, **Test colonnade**, then **1907 photo**. Compare with **East 15th · second angle**. The colonnade is an interpretation shown in the modern survey context.
- At Astoria choose **Control · Eye · 45°** and toggle **Hide neighbors**. Compare with both 31 Avenue faces. Avoid using the selected point as a navigation instruction.
- In the Bronx and Brooklyn use **Compare pilot mesh** to compare an earlier GLB with a one-height municipal volume. Neither certifies the historical scene. Choose an earlier year to return to the footprint model.
- In the viewer tap a building to select it, or choose one from the list. The reference map marks its footprint in teal. In the book, use the year buttons and position list to compare the saved captures.

**Compact** also works on its own via loopback at `/?sight=1&review=union_square`. The other slugs are `charlotte_st`, `eastern_pkwy` and `astoria_33_31`. For the detailed default viewer copy Compact's review and tilesets folders into an empty folder and overlay Pilot/viewer, replacing duplicates. Serve that new folder locally. The optional 2K tier is excluded.

## Recover the source and inspect saved captures

Verify `sha256sum -c ChronoNYC-R1Q-SHA256SUMS.txt` in the download directory. For a full replay extract each archive to a folder named after its suffix, e.g. Frames. Use their absolute parent as A. Use a new external workspace for O. Do not extract over an existing tree. The incremental Git bundle needs base 27dca5b9078bd0c0ea1ed452257642d34da7f6be. Use a disposable clone with that base, the project Python environment including NumPy, Pillow with WebP, Playwright and pytest, local Chromium, and viewer dependencies from the lockfile.

```bash
set -euo pipefail
for p in Compact Explore Pilot Frames Prior Controls Evidence; do
  (cd "$A/$p" && sha256sum -c SHA256SUMS)
done
git bundle verify "$A/Evidence/ChronoNYC-R1Q.bundle"
git fetch "$A/Evidence/ChronoNYC-R1Q.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
export PYTHONPATH=src
mkdir "$O"
python "$A/Frames/expand.py" "$A" "$O/captures" --all
python scripts/r1q_check.py "$O/captures" "$O/check.json"
cmp research/r1/seventeenth/street/review.json "$O/check.json"
mkdir "$O/book"
python scripts/r1q_book.py "$O/captures/d" "$O/book/Sightlines.html"
cmp "$A/ChronoNYC-R1Q-Sightlines.html" "$O/book/Sightlines.html"
python scripts/qa_r1q_book.py "$O/book" "$O/qa-book"
```

**Frames + Compact** suffice for the final capture tree. Omit `--all` and the four-build check when only using these two archives. The expansion script checks SHA-256 before linking identical images. Treat the extracted sources as read-only. **Prior** holds C differences. **Controls** adds A and B. Original images are deduplicated by digest, with all sidecars preserved. Evidence contains the build and observation hashes, ten sheets of five columns (surface, clean aerial, outline, recolored ID, depth), source notes and the branch bundle. Earlier research scripts may also require the original private survey caches and geospatial libraries.

## Fresh viewer test

```bash
A="$A" O="$O/viewer" bash "$A/Evidence/QA/rebuild.sh"
python scripts/qa_r1q_context.py "$O/viewer/pack" "$O/viewer/frames"
python scripts/qa_r1q_controls.py "$O/viewer" "$O/controls"
python -m pytest -q tests/test_r1q_street.py research/r1/seventeenth/verification/test_context.py
```

The build check compares all default and compact bytes and the single HTML. The browser checks use three consecutive reads per image. GPU and canvas sampling can vary. Preserve fresh results separately. The full policy gate needs the prepared loopback PostGIS database. The earlier loopback, selector, overlay sampling, staging and extraction failures remain in Evidence alongside the successful test logs. See QA/final.log, QA/mobile/controls.json, QA/rebuild.log, QA/replay-final.log and QA/restore.log.
