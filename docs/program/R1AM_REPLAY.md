# R1AM · Private replay and source recovery

Keep the files local, outside synced directories. A private portal account is unnecessary. A local browser can open the downloaded HTML documents with scripts enabled.

* **Compare** shows the 1924 aerial and a saved pilot view. Choose a subject and drag the slider. Select the previous year and Show scene to check the hold. The smaller image below uses 2026 records over 1996 imagery. Choose Above to see the clipping, then Framed and Other side. Tap to enlarge. The clock changes in the upper pair only.
* **Pages** pairs 62 documentary readings with the four 1924 app frames. Expand scans for the actual typography. Follow the companion links between OCR and printed pages. Printed and scan numbers can differ. Text-only sources have no reproduction.
* **Atlas** carries all 480 questions. Check Through 1810, filter to the unresolved gaps and compare the image and record years. None of the three files fetches the detailed 3D build.

## Run the new viewer

Place the two unchanged R1AL Viewer and Pilot ZIPs and all R1AM downloads in a new local folder. Set D to its absolute path. These instructions assume Python 3.10+, Bash, unzip, sha256sum and GNU tar with zstd. The update depends on both earlier packages. It applies nothing to existing directories.

```sh
cd "$D"
sha256sum -c ChronoNYC-R1AM-SHA256SUMS
unzip -q ChronoNYC-R1AM-Update.zip -d Update
(cd Update && sha256sum -c SHA256SUMS)
python Update/assemble.py "$D" "$D/apps"
python -m http.server 8161 --bind 127.0.0.1 --directory apps/viewer
```

Open http://127.0.0.1:8161/?review=union_square or substitute `astoria_33_31`, `eastern_pkwy` or `charlotte_st`. Add `&reader=1` for 2D. In a separate terminal from D run `python -m http.server 8162 --bind 127.0.0.1 --directory apps/pilot`. Use http://127.0.0.1:8162/?pilot=eastern_pkwy or `?pilot=charlotte_st`. At 2026, choose the subject, Other side and Previous view. The year limits govern eligibility. Stop the servers with Ctrl+C.

## Recover the tests and source

The four tar archives carry original capture files under QA. Their paths are disjoint. Evidence contains the reports, 18 comparison screenshots, verification scripts, research and an incremental Git bundle. Extract into a new directory.

```sh
cd "$D"
unzip -q ChronoNYC-R1AM-Evidence.zip -d Evidence
(cd Evidence && sha256sum -c SHA256SUMS)
for f in ChronoNYC-R1AM-*-QA.tar.zst; do tar --zstd -xf "$f" -C Evidence; done
```

Use a fresh local clone with commit `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. Run these commands in that checkout. No remote write is needed.

```sh
git bundle verify "$D/Evidence/ChronoNYC-R1AM.bundle"
git fetch "$D/Evidence/ChronoNYC-R1AM.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
export Q="$D/Evidence/QA" U="$D/apps" W="$D/rebuilt"
export A="$D/ChronoNYC-R1AM-Atlas.html" B="$D/ChronoNYC-R1AM-Pages.html" C="$D/ChronoNYC-R1AM-Compare.html"
python scripts/r1am_audit.py "$Q" "$U/viewer" "$U/pilot" "$U/old/pilot" "$A" "$B" "$C" > "$D/audit.json"
cmp "$D/audit.json" research/r1/thirtyninth/verification.json
```

Use ordinary Python with assertions enabled. With repository Python and viewer dependencies installed and a new W, `bash "$Q/replay.sh"` also rebuilds both apps, Atlas and Compare and regenerates the result tables. The audit checks the exact previous image digests, states and text in previous.json. To repeat the channel comparison set PREVIOUS to the restored R1AL QA/final/areas. To regenerate Pages from the original research cache set CACHE to its private root and OLD to the previous R1AL Pages file. Both additional comparisons ran here. Research caches and datasets are excluded from the package. The standalone reader embeds the cited scans. The rebuilt pilot reuses unchanged data from the restored prior pilot.

## What to examine

* QA/prior-* retains the clipped controls. QA/focus-* holds the camera checks. Compare the ordinary JPEG with its original canvas and coded and isolated PNGs. Color tags are browser-test instrumentation. QA/dates-* tests separate year boundaries.
* QA/book.log documents the initial timeout. QA/pages is the earlier caption. QA/read is the corrected book. QA/compare checks split and side views at two widths. The other compact groups cover the map, atlas, cards, routes, readers, pier studies and corrupt asset retry.
* For fresh captures, use `python scripts/qa_r1am_subjects.py "$U/pilot" NEW_OUTPUT eastern_pkwy 1034`. Repeat with 390, both areas, a new output each time and `--dates` at 1034. For comparison use the previous pilot with `--prior` at 1034. Use the installed Playwright browser environment. Fresh browser pixels can vary. Record any discrepancy and keep originals.
* QA/gates.log and QA/baseline.log document verification. QA/rebuild.log includes the private cache replay. QA/recovered.log covers recovery without the cache. Rebuilding locally does not grant publication rights.
