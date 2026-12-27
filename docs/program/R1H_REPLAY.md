# Replay the R1H daylight and weather checks

Use a private unsynced directory. Read [what changed and the open questions](R1H_EXECUTION.md). The evidence package includes the branch history since `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. From a checkout containing that commit, verify the bundle and restore into a separate worktree.

```sh
git bundle verify /path/to/ChronoNYC-R1H.bundle
git fetch /path/to/ChronoNYC-R1H.bundle refs/heads/p2-gpu-vault-pipeline
git worktree add --detach /path/to/private-replay FETCH_HEAD
```

## Inspect without rebuilding

Extract one package at a time. Run the following command in the extracted folder with the HTML file. For Viewer and Compact, use the nested viewer folder. Stop with Ctrl+C.

```sh
python -m http.server 8791 --bind 127.0.0.1
```

| Package | Local entry | Check |
|---|---|---|
| Reader | http://127.0.0.1:8791/Compare.html | Use the keyboard or drag the divider. Try the earlier school and pavilion studies. No WebGL required. |
| Combined | http://127.0.0.1:8791/ | Open a main area, then Explore sunlight and seasons. Use Scene to return. Both pages must remain side by side. WebGL 2 and a secure context such as loopback are required. |
| Combined | http://127.0.0.1:8791/Light.html?paired=1#eastern_pkwy | Start on the Library. Select 1951 as the aerial and cycle the 1941 dates. If snow hides the image, switch to Dry control. |
| Viewer | http://127.0.0.1:8791/ | Two pilots, solar clock, station and blackout events. The optional 2K tier is excluded. |
| Compact | http://127.0.0.1:8791/ | Smaller multi-file comparison. No daylight or pilot clock page. |

The four Frames archives contain individual WebGL PNGs, one frames.json per area, a browser receipt, opening, interruption and emulated layout captures. Extract each in its own folder. Copy their area folders into a shared frames directory to replay verification. Preserve each internal manifest separately. The Comparisons package contains native mosaic, unshaded browser output and absolute difference strips, plus reduced inspection sheets. Use the indexed PNGs for measurement. Pilots contains eight scene tests and 20 clock cases. The V2 packages preserve the pre-correction Bronx example for [the independent geometry check](R1H_WEATHER.md). Earlier intermediate files called final or release in engineering logs refer to candidates three and four respectively. Use **candidate-matrix.log**, **pilots-revised.log**, **pilot.log**, **compare.log**, **pilot-clock.log** and **gates.log** for delivered results.

## Rebuild from verified inputs

Run from the repository root, with the project environment and the [R1G prerequisites](R1G_REPLAY.md). Use Node with installed viewer dependencies, Chromium and Playwright, Shapely 2.1 with constrained triangulation, PyProj, NumPy, OpenCV, Pillow and Astral 3.2. The solar verifier uses Astral only for comparison. Use the pinned [NOAA raw station](R1H_WEATHER.md), [R1F native XYZ windows](R1F_REPLAY.md), R1B tiles and R1G private survey cache. These caches are not included in Git. The delivered build reused verified scene and pilot geometry files from the R1G review tree then reran the forest stage. To regenerate those files from scratch follow R1G through r1g_forest.py, using this checkout, and retain the generated full tree and forest.json in OUT. If upstream bytes change, keep a new dated investigation separate. Do not overwrite the pinned evidence.

```sh
set -eu
export PYTHONPATH=src
OUT=/workspace/scratch/replay-r1h
RAW=/workspace/scratch/r1h-weather/USW00094728.csv.gz
WINDOWS=/workspace/scratch/r1f/native
L=research/r1/eighth/light
mkdir -p "$OUT/qa" "$OUT/candidate"
python scripts/r1h_light.py "$OUT/full" "$OUT/forest.json" "$RAW" "$OUT/candidate"
cmp "$L/observations.json" "$OUT/candidate/observations.json"
(
  cd viewer
  npx --no-install tsc --noEmit
  node build-review.mjs "$OUT/full" "$OUT/pack" --compact
  node build-review.mjs "$OUT/full" "$OUT/candidate/index.html" --solar
  node build-light.mjs "$OUT/candidate/light.json" "$OUT/candidate/Light.html"
)
python scripts/r1d_delivery.py "$OUT/full" "$OUT/pack" "$OUT/qa"
node scripts/qa_r1h_holds.cjs > "$OUT/holds.json"
cmp "$L/holds.json" "$OUT/holds.json"
python scripts/qa_r1h_light.py "$OUT/candidate" "$OUT/frames"
python scripts/r1h_verify.py "$OUT/full" "$OUT/candidate" "$OUT/frames" "$WINDOWS" "$OUT/paired"
cmp "$L/checks.json" "$OUT/paired/checks.json"
python scripts/r1h_reader.py "$OUT/frames" "$OUT/Compare.html"
python scripts/qa_r1h_reader.py "$OUT/Compare.html" "$OUT/frames" "$OUT/reader"
python scripts/qa_r1h_weather_browser.py "$OUT/full" "$OUT/clock"
python scripts/qa_r1h_weather_browser.py "$OUT/full" "$OUT/clock" --verify-only
```

The supplied Compare.html is compiled from the captured final frames. The template in viewer is source only. The build requires pinned frame indexes. On a different browser or graphics stack exact pixel hashes can drift. Keep new captures separate, compare the poses, source transfers, residuals and actual photos and review any new differences. Do not repin solely to obtain a pass. For the supplied results, recover the archived earlier pixel samples from Evidence/QA/previous and use the delivered frame folders as FRAMES.

```sh
python scripts/r1h_artifacts.py "$PREVIOUS" "$FRAMES" > "$OUT/artifacts.json"
cmp "$L/artifacts.json" "$OUT/artifacts.json"
```

With the full pilot on loopback run the following from the repo. Use the local PostGIS database and KTX tools for the baseline gates. The [pilot archive](R1H_PILOTS.md) and [roof and crossing archive](R1H_ATLAS.md) explain the separate historical audits, raw cache limits and prior challenge controls.

```sh
python scripts/qa_viewer.py --url http://127.0.0.1:8791/ --screenshots "$OUT/pilots"
python scripts/validate_research.py --strict --status
python scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings
python scripts/validate_reconstruction_policy.py --strict
pytest -q tests/
```

**Interpretation.** The frame comparison establishes transport and a reproducible simulation. A shadow on the photograph can disagree with a simulated shadow cast over it. The March 1888 pilot can retain a 1924 image. A model held on a date can remain visible in a later source underneath. Check both dates and the underlying photograph. Keep historical, device, community and deployment gates closed.
