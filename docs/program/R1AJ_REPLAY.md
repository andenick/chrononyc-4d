# R1AJ · Private review and replay

Keep the files in an unsynced folder. Verify `sha256sum -c ChronoNYC-R1AJ-SHA256SUMS.txt` in the download directory and `sha256sum -c SHA256SUMS` in each separately extracted ZIP. Do not merge the start pages or checksum files.

## View the work

The standalone Atlas HTML includes the four-area map comparisons and archive. Open locally in a browser. If local HTML is restricted, serve just the containing folder on loopback. Select **Historical coverage** and filter by a scope. A number is a count of questions. Follow a nonzero cell to read individual observations.

Extract Viewer and Pilot into folders named `Viewer` and `Pilot`. The four-area archive needs only Viewer. Start either server from their parent directory. Stop it with Ctrl+C.

```sh
python -m http.server 8791 --bind 127.0.0.1 --directory Viewer/viewer
```

Open [Eastern Parkway](http://127.0.0.1:8791/?review=eastern_pkwy). In **View archive** choose **1894 · Arch skyline**, then **1892 study**. Change the reference to **1893 · Eagle illustration**. To compare the later crown, return to the 1894 reference and choose **1901 study**. Read the different dates of the scene, aerial and print. In [Astoria](http://127.0.0.1:8791/?review=astoria_33_31), inspect the four strips from the paving entry. In [Charlotte Street](http://127.0.0.1:8791/?review=charlotte_st) try “1510” in the 120 questions. In [Union Square](http://127.0.0.1:8791/?review=union_square), try “Spingler”. Append `&reader=1` for the 2D reader.

The two detailed pilots use a separate build. The helper checks all 452 files and fills 57 shared paths from Viewer. Use loopback so Web Crypto is available.

```sh
python Pilot/complete_pilot.py Viewer/viewer Pilot/pilot
python -m http.server 8792 --bind 127.0.0.1 --directory Pilot/pilot
```

Open [Brooklyn](http://127.0.0.1:8792/?pilot=eastern_pkwy) or [Bronx](http://127.0.0.1:8792/?pilot=charlotte_st) and inspect the aerial separately from the model. The optional 2K tier is omitted. These pilots are from `4022d2a`, before the compact archive changes. The 1K pilot includes the same private data and held tiles used for QA. Rebuilding the JS at that commit with `VITE_ROOF_STUDY=1`, Vite review mode and `copyPublicDir:false` reproduced the index and all seven generated assets. The worker comes from viewer/public/assets. See [build pins](../../research/r1/thirtysixth/build.json).

## Recover the code and replay

Extract Evidence, Atlas-QA, Pilot-QA and Iterations separately. Copy just the three QA subtrees into Evidence/QA. Use absolute paths for `E` (Evidence), `V` (Viewer/viewer), `A` (Atlas HTML), `F` (Pilot/pilot) and `W` (new empty path that does not yet exist, outside the repository). In a checkout containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be` use the local bundle. No network is required for the Git steps.

```sh
git bundle verify "$E/ChronoNYC-R1AJ.bundle"
git fetch "$E/ChronoNYC-R1AJ.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../r1aj-review FETCH_HEAD
cd ../r1aj-review
export V E A F W
bash "$E/QA/replay.sh"
bash "$E/QA/gates.sh"
```

Use the project Python environment, viewer lockfile dependencies and configured local PostGIS for the gates. The replay restores 324 byte-identical captures, checks all 772 receipts and regenerates the corrected catalog, viewer, atlas, displays, measurements and score table. The summer scorer returns 1 for the 29 expected discrepancies. Replay requires the full output to match byte for byte. Local prior data is needed for the earlier map-difference calculation and source-specific replays. See the three research reports. Sensitive, restricted and bulk source caches are excluded.

## New captures

Use a fresh external path `X`. The viewer tests use Python Playwright, system Chromium, SwiftShader and loopback. Capture timing, graphics and browser versions can change hashes.

```sh
mkdir "$X"
bash "$E/QA/browser.sh" "$V" "$X" "$X/fresh.html"
python scripts/qa_r1ah_shelf.py "$V" "$X/shelf"
python scripts/qa_r1ai_arch.py "$V" "$X/arch"
python scripts/qa_r1ai_arch.py "$V" "$X/facade" --front
python scripts/qa_r1ai_arch.py "$V" "$X/eagle" --front --eagle
python scripts/qa_r1aj_identity.py "$F" "$X/after" after
python scripts/qa_r1aj_day.py "$F" "$X/probe"
python scripts/r1aj_day.py "$F" "$X/probe" "$E/QA/previous.json" "$X/scores.csv"
```

The older pilot fault reproduction needs the original `41d90933…` build from R1AF. Run `qa_r1aj_identity.py` with that build, a new output path and `before`. The first two-area harness attempt in `QA/initial` incorrectly required PNG fallback to be used on the vulnerable build. The corrected baseline is `QA/before`. The first compact build used the superseded caption in `QA/draft`. The corrected captures are in `QA/final`. Keep the initial evidence separate from the final review.
