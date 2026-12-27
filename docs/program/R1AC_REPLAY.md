# R1AC • Local replay

Open **ChronoNYC-R1AC-Compare.html** in a current browser. Use the first two date buttons for a controlled 1924 comparison. Enlarge a capture or reference, then choose **Zoom in** and pan. The surrounding comparisons use captured frames. **Open the 3D Bronx roof study** starts the interactive viewer. The same tool is available separately in **ChronoNYC-R1AC-Roof.html**. At 1500 Boston Road, try **Low strip**, **Gap** and **West wing**. Use the sliders or tap either plan. The group checkbox locks the survey grid to 2017 for the earlier 23-cell challenge. The shifts move the tested group east. Without the checkbox they shift the full earlier grid. The cross section always retains the original samples.

Keep all artifacts private and outside synced folders. A file preview may block scripts. If necessary serve just the HTML files from a dedicated directory with `python -m http.server 8791 --bind 127.0.0.1` and navigate to the file name on loopback. Never expose the evidence directory. The links inside the detailed pilot use `roof.html` as their local name.

## Launch the full local app

Extract Evidence. Leave the R1AA Compact and R1AC Pilot archives zipped. Verify the supplied checksums for the files downloaded and `sha256sum -c SHA256SUMS` in Evidence. Run from their parent with Python 3.10 or newer. Choose a fresh directory.

```sh
python Evidence/QA/assemble.py ChronoNYC-R1AA-Compact.zip ChronoNYC-R1AC-Pilot.zip --out local-viewer
python -m http.server 8791 --bind 127.0.0.1 --directory local-viewer
```

Open http://127.0.0.1:8791/?pilot=charlotte_st and select the curved building right of the school, or expand **Building coverage** in the aerial controls. The atlas is available at http://127.0.0.1:8791/?review=astoria_33_31. The assembler verifies all 452 default files. Leave the optional local 2K tier off. Stop the server with Ctrl+C.

## Reproduce the study

Use a spare local clone with `27dca5b9078bd0c0ea1ed452257642d34da7f6be` and its history. Let `A` be the absolute directory containing the archives and `Q="$A/Evidence/QA"`. The incremental source bundle is in Evidence. Verify the two hashes against `QA/restore.log` in the extracted evidence.

```sh
git bundle verify "$A/Evidence/ChronoNYC-R1AC.bundle"
git fetch "$A/Evidence/ChronoNYC-R1AC.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Use the project Python and viewer dependencies including Playwright and Chromium. The verified study input is in Evidence. Its checksum is required by the builder. Use new output names.

```sh
cd viewer
npx --no-install tsc --noEmit
node build-roof.mjs "$Q/study/roof-b.json" "$A/rebuilt.html"
cd ..
python scripts/qa_r1ac.py "$A/rebuilt.html" "$A/repeat-roof"
python scripts/qa_r1ac_link.py "$A/local-viewer" "$A/repeat-link"
python scripts/qa_r1ac_atlas.py "$A/ChronoNYC-R1AC-Compare.html" "$A/repeat-book"
python scripts/r1u_coverage.py "$A/register" --roofs
```

To recreate the measurements from staged assets, point `BASE` at the R1AB private build containing `pack` and `full`, each with its original index. Run `python scripts/r1ac_roof.py "$BASE" "$Q/study/cells.json" "$A/repeat.json"` and compare to `QA/study/roof-b.json`. Run `python scripts/qa_r1ac_areas.py "$BASE/pack" "$A/repeat-areas"` to check the four-area captures. Replaying raw elevation processing requires the earlier lawful local EPT caches and is documented in [the pilot report](R1AC_PILOTS.md). No bulk archives are included.

The optional link is enabled by `VITE_ROOF_STUDY=1` only in the private review mode build. `QA/study/pilot.sh` records the working directories and asset reuse, with `AG` the R1AB scratch directory and `AH` the R1AC one. Add the verified `roof.html` before packaging. The comparison book builder uses the working cache names under `scripts/r1ac_atlas.py`. The four panel copies in Evidence are `study/bend.jpg`, `study/pavilion.jpg`, `study/washington.jpg` and `study/SignOrders.png`. Final reports are `QA/book-final`, `QA/final-areas`, `QA/link-d` and `QA/study/d`. Earlier trials include known display failures. None is a public release or an accepted round.
