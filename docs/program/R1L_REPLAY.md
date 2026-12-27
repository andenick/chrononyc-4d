# R1L · Private replay and recovery

**Keep every folder local and outside sync.** The [findings](R1L_EXECUTION.md) and nine-page Fieldbook are the reading guide. No public serving, cloud publication, model training, onward transfer or outreach is part of this procedure.

## Try the viewer

Extract Explore into a folder. From that folder run `python -m http.server 8791 --bind 127.0.0.1`. On the same computer open [the Arch](http://127.0.0.1:8791/Explore.html?street=1#eastern_pkwy), [Charlotte Street](http://127.0.0.1:8791/Explore.html?street=1#charlotte_st), [Union Square](http://127.0.0.1:8791/Explore.html?street=1#union_square) or [Astoria](http://127.0.0.1:8791/Explore.html?street=1#astoria_33_31) in a WebGL 2 browser. Ctrl+C stops the server. This requires no portal or account. A file on a computer’s loopback address is visible only on that computer.

- Choose the southwest print and flip **Test raised side groups**. Choose the northern print for a view through the passage. The adjusted parts should be hidden from this side.
- At the Bank of the Metropolis compare the 1910 model with the six visible fronts. Change to December 26, 2026 to compare the roofline at 41. Choose an earlier date to clear the option. Selecting a source never changes the model date.
- In the Bronx and Queens compare level and raised aims and try **Original test** with and without isolation. Scroll down on a narrow display for source and filing details. Close or press Escape to go back to plan, 3D, linked inspection or aerial alignment.
- Compact and Viewer have the same study at [the street route](http://127.0.0.1:8791/?street=1&review=eastern_pkwy). Serve Compact from its root or Viewer from its extracted viewer subfolder. The full build omits the optional 2K files in the handoff. It remains over the release budget.

## Verify and rebuild

Run `sha256sum -c ChronoNYC-R1L-SHA256SUMS.txt` beside the nine ZIPs and PDF. Extract each archive into a separate folder with its short label and verify `sha256sum -c SHA256SUMS` inside each. Set A to the absolute parent of those folders. Set O to a new absolute scratch path outside any checkout. Start in a repository with prerequisite `27dca5b9078bd0c0ea1ed452257642d34da7f6be`.

```sh
git bundle verify "$A/Evidence/ChronoNYC-R1L.bundle"
git fetch "$A/Evidence/ChronoNYC-R1L.bundle" refs/heads/p2-gpu-vault-pipeline
git worktree add --detach ../r1l-review FETCH_HEAD
cd ../r1l-review
export PYTHONPATH=src
export A O
bash "$A/Evidence/QA/rebuild.sh"
```

Use the local dependencies from [R1K](R1K_REPLAY.md), including Node 24, the viewer lockfile, TypeScript, Vite 8.4.6, Python 3.12, Shapely, pyproj, Pillow, NumPy, OpenCV, Playwright, system Chromium 156 and DejaVu Sans. The original full audit includes the optional local 2K materials in its file inventory. Rebuilding without those changes the full inventory digest. The desktop tier remains off. The script checks the regenerated GLB against the packaged bytes, compares the standalone HTML, and verifies every compact file. No cold vault is needed for this replay.

QA/source retains four hash-checked R1K manifests. The rebuild script restores those manifests over the review inputs, stages the unchanged private scans and independent Arch experiment, and compiles a clean review tree. The first replay lacked the full viewer’s ranch metadata. QA/rebuild.log preserves the failure. The corrected script also copies the full review folder from Viewer. QA/replay.log records the compact retry. That run copied a minified fifth manifest into the full tree. Its JSON was unchanged, but eight bytes differed. The final script restores just the four original manifests and preserves the full fifth file. QA/exact.log records 51 compact and 439 full file matches plus the standalone comparison. The authoritative C index digest is `e27561574d04b41b667620dc943b2735906d71660b64347734f12c068d62ef40`.

## Inspect the captures and challenge the app

```sh
mkdir -p "$O"/{captures,old}
cp -r "$A/Frames-West"/{charlotte_st,eastern_pkwy,audit.json} "$O/captures/"
cp -r "$A/Frames-East"/{astoria_33_31,union_square} "$O/captures/"
cmp "$A/Frames-East/audit.json" "$O/captures/audit.json"
cp -r "$O/captures/." "$O/old/"
cp -r "$A/Earlier/b/frames/." "$O/old/"
python scripts/r1l_visual.py "$O/old" "$O/captures" "$O/paired"
python research/r1/twelfth/atlas/check.py
python research/r1/twelfth/independent/check.py
python scripts/qa_r1l_street.py "$O/pack" "$O/fresh"
python scripts/qa_r1l_sizes.py "$O/pack" "$O/sizes"
python scripts/qa_r1l_sizes.py "$O/site" "$O/full-sizes"
python scripts/qa_r1l_sizes.py "$O/single" "$O/portable" --portable
```

Visual contains the original paired sheets. Frames hold native canvases and complete screens. Earlier holds only A and B file differences. Overlay the desired pack folder on a fresh copy of Compact and omit the added raised.glb for A. The old B and current C frame audits each bind 205 files to their exact browser run. Keep reproductions separate. GPU, viewport, browser version and interpolation can change pixel hashes.

Independent supplies CPU predictions, browser masks, ground inspection and variant reversions. Recreate the B browser folder by overlaying b on a copy of c. The [camera review](R1L_INDEPENDENT.md) lists the extra upstream curb inputs for the ground investigation. The [pilot](R1L_PILOTS.md) and [atlas](R1L_ATLAS.md) reports describe separate checks of the original response caches. Only approved print images, derived readings and source receipts travel with this handoff. Raw filing responses, complete archives, airborne point caches and restricted sources do not. QA/filings.py documents the live public queries with output folder L. Results may change. Use `r1l_street.counts` on an isolated cache with receipts and investigate any differences before replacing aggregates.

QA/c/early holds the first layout sweep. In the 320 px full viewer the first Astoria bottom capture was partly blank even though scroll coordinates were correct. The revised test checks the credit position and compares successive settled captures. QA/c/pack, site and portable are the full reruns. All 20 corresponding JPEGs matched. These tests use touch emulation only. QA/book.py records how the local PDF used the two capture trees. The final gates log requires local PostGIS and the earlier audit dependencies to reproduce. Leave the release and acceptance fields false.
