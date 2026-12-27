# R1AK · Private review and replay

Keep the files in an unsynced folder. Verify `sha256sum -c ChronoNYC-R1AK-SHA256SUMS.txt` in the download directory and `sha256sum -c SHA256SUMS` in each separately extracted ZIP. Do not merge the start pages or checksum files.

## View the work

Open Compare HTML to toggle between the actual viewer captures alongside the three Brooklyn publications. It is a fixed set of views. The standalone Atlas HTML includes the four-area map comparisons and archive. Open locally in a browser. If local HTML is restricted, serve just the containing folder on loopback. Select **Historical coverage** and filter by a scope. A number is a count of questions. Follow a nonzero cell to read individual observations.

Extract Viewer and Pilot into folders named `Viewer` and `Pilot`. The four-area archive needs only Viewer. Start either server from their parent directory. Stop it with Ctrl+C.

```sh
python -m http.server 8791 --bind 127.0.0.1 --directory Viewer/viewer
```

Open [Eastern Parkway](http://127.0.0.1:8791/?review=eastern_pkwy). Choose **View archive** and **1895 · Arch at an angle**. Select **1892 study** to inspect the plain crown. Compare the short shafts and circular details in the print with the **Toggle pier study** model. Toggle again without changing the angle. Compare the 1893 and 1894 plates and try the 1901 crown. Read all three clocks for the image, model and publication. In [Astoria](http://127.0.0.1:8791/?review=astoria_33_31) compare the crossing diagram with the light band. In [Charlotte Street](http://127.0.0.1:8791/?review=charlotte_st) enlarge the newspaper entries and try the named stops. In [Union Square](http://127.0.0.1:8791/?review=union_square) find “1974 shopper” under **120 questions**. Append `&reader=1` for 2D.

The detailed pilots load separately. The first command completes the 452-file pre-fix pilot from 395 unique files and 57 verified copies. The second combines that pilot with five changed files. Keep the directories separate. Loopback allows local Web Crypto verification.

```sh
python Pilot/complete_pilot.py Viewer/viewer Pilot/pilot
python Pilot/complete_pilot.py Pilot/pilot Pilot/fixed --fixed
python -m http.server 8792 --bind 127.0.0.1 --directory Pilot/fixed
```

Open [Brooklyn](http://127.0.0.1:8792/?pilot=eastern_pkwy) or [Bronx](http://127.0.0.1:8792/?pilot=charlotte_st). With models and aerial together, choose **Check visibility**, then **View from above** and check again. A readout describes a sampled frame. Recheck after resizing or changing the scene. Compare the image alone. The ground readings cannot certify dates. The original detailed build uses [f921489](../../research/r1/thirtyseventh/build.json). The [updated build](../../research/r1/thirtyseventh/fixed.json) includes the visibility-event change. Both use the same private 1K assets. The optional 2K tier and the large cold vault are excluded.

## Recover the code and replay

Extract Evidence, Atlas-QA, Arch-QA, Pilot-QA, Return-QA and Iterations separately. Copy just the five QA subtrees into Evidence/QA. Use absolute paths for `E` (Evidence), `V` (Viewer/viewer), `A` (Atlas HTML), `C` (Compare HTML), `F` (Pilot/pilot) `T` (Pilot/fixed) and `W` (new empty path that does not yet exist, outside the repository). In a checkout containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be` use the local bundle. No network is required for the Git steps.

```sh
git bundle verify "$E/ChronoNYC-R1AK.bundle"
git fetch "$E/ChronoNYC-R1AK.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../r1ak-review FETCH_HEAD
cd ../r1ak-review
export V E A C F T W
bash "$E/QA/replay.sh"
bash "$E/QA/gates.sh"
```

Use the project Python environment, viewer lockfile dependencies and configured local PostGIS for the gates. The replay restores repeated images from their recorded byte matches, verifies all 1,649 capture receipts, rebuilds the compact viewer and standalone atlas and checks the diagnostic results byte for byte. Preserved failures are part of the expected record. The [source investigations](R1AK_EXECUTION.md) have additional local cache requirements. Raw archival downloads, the prior workspace and restricted data are excluded.

## New captures

Use a fresh external path `X`. The viewer tests use Python Playwright, system Chromium, SwiftShader and loopback. Capture timing, graphics and browser versions can change hashes.

```sh
mkdir "$X"
bash "$E/QA/browser.sh" "$V" "$X" "$X/fresh.html"
python scripts/qa_r1ah_shelf.py "$V" "$X/shelf"
python scripts/qa_r1ai_arch.py "$V" "$X/arch"
python scripts/qa_r1ai_arch.py "$V" "$X/facade" --front
python scripts/qa_r1ai_arch.py "$V" "$X/eagle" --front --eagle
python scripts/qa_r1ak_oblique.py "$V" "$X"
python scripts/qa_r1ak_reader.py "$V" "$X/fresh.html" "$X/reader"
python scripts/qa_r1ak_pier.py "$V" "$X/pier"
python scripts/qa_r1ak_inspect.py "$C" "$X/inspect"
python scripts/qa_r1ak_ground.py "$F" "$X/ground"
python scripts/r1ak_ground.py "$F" "$X/ground" "$E/QA/previous.json" "$X"
python scripts/qa_r1ak_return.py "$F" "$X/full"
python scripts/qa_r1ak_return.py "$T" "$X/fixed"
python scripts/r1ak_return.py "$X"
```

Only the supplied earlier build belongs in the original ground replay. The changed pilot receives a separate controlled test. The capture commands never contact a public service.
