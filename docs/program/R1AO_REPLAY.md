# R1AO · Reproduce a private study

Use a local unsynced directory. Do not run the publication workflows. The Atlas and Pages downloads are independent. Serve them from loopback for Web Crypto and local browser policy. The Atlas contains the four-area review. Pages contains the R1AO supplement only. For earlier scans keep the R1AN Pages download separately. All dates in the interface distinguish scene or administrative records from imagery. Access to a scan implies no right to publish the reconstruction.

## Applications

Keep the R1AL Viewer and Pilot ZIPs intact. The R1AO Update is self-contained relative to those two original bases. There is no dependency on intervening updates. In a fresh directory containing the downloads, verify the external SHA-256 file before extracting. The examples assume GNU tar with zstd and a POSIX shell.

```sh
export D="$PWD"
sha256sum -c ChronoNYC-R1AO-SHA256SUMS
unzip -q ChronoNYC-R1AO-Update.zip -d Update
(cd Update && sha256sum -c SHA256SUMS)
python Update/assemble.py "$D" "$D/apps"
mkdir html
cp ChronoNYC-R1AO-{Atlas,Pages}.html html/
python -m http.server 8160 --bind 127.0.0.1 --directory html
```

Serve the separate apps in their own terminals from the download directory.

```sh
python -m http.server 8161 --bind 127.0.0.1 --directory apps/viewer
python -m http.server 8162 --bind 127.0.0.1 --directory apps/pilot
```

* `http://127.0.0.1:8160/ChronoNYC-R1AO-Pages.html` and `http://127.0.0.1:8160/ChronoNYC-R1AO-Atlas.html`
* `http://127.0.0.1:8161/?review=union_square`. Additional values are `astoria_33_31`, `charlotte_st` and `eastern_pkwy`.
* `http://127.0.0.1:8162/?pilot=charlotte_st` or `?pilot=eastern_pkwy`. The detailed pilots cover these two areas only.
* `apps/old` is the R1AN baseline. `apps/draft/viewer` is the first R1AO compact comparison. Keep all these separate.

## Evidence and source

```sh
unzip -q ChronoNYC-R1AO-Evidence.zip -d Evidence
(cd Evidence && sha256sum -c SHA256SUMS)
for part in Atlas Studies; do
  tar --zstd -xf "ChronoNYC-R1AO-$part-QA.tar.zst" -C Evidence
done
```

Use a separate clone with the full base `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. From that clone, with D still pointing at the downloads, use the bundle locally.

```sh
git bundle verify "$D/Evidence/ChronoNYC-R1AO.bundle"
git fetch "$D/Evidence/ChronoNYC-R1AO.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
```

Use the existing project Python environment, Chromium, Playwright and locked viewer dependencies. The replay builds into a new directory. The original page tests and map comparisons can be rescored entirely offline. The optional `PREVIOUS` variable names the full unpacked R1AN recovery root from [the previous replay](R1AN_REPLAY.md), including its QA images. This enables the three additional lane replays against their original controls.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
W="$D/replay" bash "$D/Evidence/QA/replay.sh"
bash "$D/Evidence/QA/gates.sh"
```

To create new private Chromium comparisons use fresh destinations. Keep the old report and new report distinct. Different browser and graphics versions can alter pixels and timings. Investigate changes before reusing any baseline.

```sh
mkdir "$D/fresh"
for area in charlotte_st eastern_pkwy; do
  python scripts/qa_r1ao_return.py "$D/apps/pilot" "$D/fresh/$area" "$area"
  python scripts/r1ao_return.py "$D/apps/pilot" "$D/fresh/$area" "$D/Evidence/QA/selection.json"
done
python scripts/qa_r1ao_plain.py "$D/apps/pilot" "$D/fresh/plain"
python scripts/qa_r1ac_areas.py "$D/apps/viewer" "$D/fresh/areas"
python scripts/qa_r1al_pages.py "$D/apps/viewer" "$D/fresh/areas" "$D/ChronoNYC-R1AO-Pages.html" "$D/fresh/book" --periods
python scripts/qa_r1ae_field.py "$D/ChronoNYC-R1AO-Atlas.html" "$D/fresh/atlas" --offline
for pair in "r1ai_coverage grid" "r1ak_reader reader" "r1al_early early" "r1ah_routes routes"; do
  read -r test group <<< "$pair"
  python "scripts/qa_$test.py" "$D/apps/viewer" "$D/ChronoNYC-R1AO-Atlas.html" "$D/fresh/$group"
done
```

See `QA/checks/queue.csv` for 266 open work items. These are 119 missing direct locators and 147 questions with no note. The remaining cited observations require their own verification as well. See `QA/draft` and `QA/trial-*` for the rejected results. `QA/selection.json` pins the initial return. `QA/check-*/scores.json` records the three diagnostic comparisons.
