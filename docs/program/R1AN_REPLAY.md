# R1AN · Private inspection and replay

Keep the files in a new local directory outside synced storage. Four standalone documents are independent of the 3D packages. JavaScript is required. For the verified path, serve only the four documents on the same computer with `python -m http.server 8160 --bind 127.0.0.1 --directory reading`. Open http://127.0.0.1:8160/ and select a file. Direct file navigation was blocked by the browser administrator here. The offline image verification needs a browser with Web Crypto support.

## Start with a contradiction

* **Corners** shows Perris's 1853 plan beside a crop of the current app. Select Detail and 18 / 16, then hide Guides. The ink continues straight past this tempting choice. Switch to Astoria and choose 2 m W. Compare the square centers with the broad overlap. Choose 1924 records to check the app without modern overlays on the right. The separate left panel tests an interpretation.
* **Pages** contains 83 readings with 141 citation links. Open Eastern Parkway, locate the 1895 Quadriga and choose its front view. The original print is sideways. The reader opens it upright and allows quarter turns. Enlarge to see the page, scroll within the source panel, then use Fit page. The map and scan are checked separately. A failed check withholds the affected image. This test detects inconsistent bytes inside the copy. Verify the whole download against the external checksums as well.
* **Atlas** carries the wider historical register and all 480 questions. Filter to the early periods and compare scopes.
* **Inquiries** lists the 102 early questions without any observations. Filter by area, period, proposed action or text. Open the rows for their limits and context report. The references are research leads. This file makes no new claims.

## Assemble the app

Keep `ChronoNYC-R1AL-Viewer.zip` and `ChronoNYC-R1AL-Pilot.zip` intact. These are the only two base downloads for the R1AN Update. R1AM Update is unnecessary. Python 3.10+ and a new target directory are required. Set D to the absolute parent of the downloads. Use a new directory on a filesystem supporting symlinks for the full research replay. Checksums cover the full required set. If using a subset, verify its entries separately.

```sh
cd "$D"
sha256sum -c ChronoNYC-R1AN-SHA256SUMS
unzip -q ChronoNYC-R1AN-Update.zip -d Update
(cd Update && sha256sum -c SHA256SUMS)
python Update/assemble.py "$D" "$D/apps"
python -m http.server 8161 --bind 127.0.0.1 --directory apps/viewer
```

Use http://127.0.0.1:8161/?review=union_square or `?review=astoria_33_31`, `?review=eastern_pkwy` or `?review=charlotte_st`. Append `&reader=1` for 2D. In another terminal from the same parent run `python -m http.server 8162 --bind 127.0.0.1 --directory apps/pilot` and open http://127.0.0.1:8162/?pilot=charlotte_st or `?pilot=eastern_pkwy`. Stop either server with Ctrl+C.

At 2026, choose Frame a building, Other side and Previous view by keyboard. Change the window width while a subject is selected. Try a manual zoom before changing width again. Check the building and the keyboard focus separately. At 1985, BIN 2010282 is withheld. At 1986 the app can show it. A later aerial may still display a roof in a held year. The date test checks the model and its controls.

## Restore the source and receipts

Download Evidence, the R1AN Changes, Records and Pilots QA archives and the unchanged **R1AM Atlas QA** archive. Evidence includes the Git bundle, reports, research, inquiry screens, original logs and replay scripts. The Changes archive includes the new corner screens. The earlier Atlas archive supplies 235 verified identical captures. Its other files must stay separate.

```sh
cd "$D"
unzip -q ChronoNYC-R1AN-Evidence.zip -d Evidence
(cd Evidence && sha256sum -c SHA256SUMS)
for f in ChronoNYC-R1AN-*-QA.tar.zst; do tar --zstd -xf "$f" -C Evidence; done
python Evidence/QA/reuse.py ChronoNYC-R1AM-Atlas-QA.tar.zst
```

In a fresh checkout containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be`, use the same absolute D. No remote write is needed. Use regular Python with assertions enabled. Recovery uses GNU tar and zstd.

```sh
git bundle verify "$D/Evidence/ChronoNYC-R1AN.bundle"
git fetch "$D/Evidence/ChronoNYC-R1AN.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
P="$D/ChronoNYC-R1AN"
python scripts/r1an_audit.py "$D/Evidence/QA" "$D/apps" "$P-Atlas.html" "$P-Pages.html" "$P-Corners.html" "$P-Inquiries.html" > "$D/audit.json"
cmp "$D/audit.json" research/r1/fortieth/verification.json
```

For the full build replay, install project Python and viewer dependencies and set `export D W="$D/fresh"` in the same shell. If the prior reader is available set `export OLD="$D/ChronoNYC-R1AM-Pages.html"` for additional byte comparison. Run `bash "$D/Evidence/QA/replay.sh"`. This rebuilds the compact and final pilot apps and comparison files, extracts 20 original page scans, and scores all six sequences. Raw acquisition caches are excluded. Use the area reports for the separate historical checks.

## Inspect intermediate failures

* `apps/old` holds the R1AM control builds. `apps/fit/pilot` is the first resize change at b7aec2e. `apps/pilot` is the corrected version. QA/before-*, after-* and final-* follow this order. The first pair used the runner from b7aec2e. For a fresh final sequence use `python scripts/qa_r1an_resize.py "$D/apps/pilot" NEW_OUTPUT charlotte_st --verify` and repeat with a separate directory and `eastern_pkwy`. Requires Playwright and local Chromium with WebGL. Archive fresh pixels separately.
* QA/read and fault retain the initial reader. QA/book and challenge add the orientation explanation. QA/source and guard are current. QA/file-restricted records the blocked first direct launch. QA/atlas, grid, reader, early, routes and areas concern the compact app and wider Atlas. Compare the image hashes and structured reports before interpreting geometry.
* QA/reuse.json records image sharing. QA/baseline.log and gates.log preserve the validation runs. The bundle and reports contain no authorization to redistribute source material, solicit participation, publish or deploy.
