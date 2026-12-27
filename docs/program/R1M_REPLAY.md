# Replay the private site sections

**R1 remains open.** Keep the archives in unsynced local storage. No upload, service credentials, public bucket or external server is needed to use the viewer. [Read the findings](R1M_EXECUTION.md) before interpreting the geometry.

## View

Verify the outer SHA256SUMS list beside the archives. Extract **Explore** for a single local HTML document, **Compact** for the four-area review tree, or **Viewer** for the full app including the earlier pilot. The full archive leaves out the optional 2K tier. Use a WebGL 2 browser. From the directory containing the HTML, run `python -m http.server 8791 --bind 127.0.0.1`. Stop with Ctrl+C.

- Explore opens at `http://127.0.0.1:8791/Explore.html?section=1#charlotte_st`.
- Compact and Viewer (serve the latter from its viewer directory) open at `http://127.0.0.1:8791/?review=union_square&section=1`.
- Use the area picker for `charlotte_st`, `eastern_pkwy`, `union_square` or `astoria_33_31`. Return to the main review to see the other studies. Try both flights, the different profile axes and the 1924 gap control. The 1912 plates are available for the Bronx and Manhattan only.

**Visual** contains 23 reduced sheets. **Frames-Bronx** and **Frames-Other** carry the actual C screens and three canvases per row with identical files shared. **Earlier** contains patches and the failed A screen. Restore A or B into a separate copy of Compact with the matching a/pack or b/pack overlay. In A remove review/union_square/Bromley-n119.jpg after applying the patch. Use A’s darker n121 solely to reproduce the failure. Restore only the B files in B's audit, substituting Earlier/b/frames where present. **Evidence** contains the bundle, field notes, QA receipts, independent Brooklyn captures, previous manifests, encoded survey display points and rebuild scripts. Use the ZIP checksums inside each extracted directory before overlaying anything.

## Recover and rebuild

Use a disposable checkout with commit 27dca5b9078bd0c0ea1ed452257642d34da7f6be already available. Set A to the absolute directory containing extracted subdirectories named Evidence, Viewer, Explore and Compact, and O to a new path outside the checkout. Use the project Python environment, viewer lockfile and local build dependencies. The bundle carries the local branch on top of the specified base.

```bash
git bundle verify "$A/Evidence/ChronoNYC-R1M.bundle"
git fetch "$A/Evidence/ChronoNYC-R1M.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
```

Compare HEAD and tree with QA/restore.log. The rebuild uses the R1L compact input manifests for the four sections, the bundled image and mesh inputs and the verified 872,553-byte QA/cloud.json. It runs TypeScript, Vite, both packagers, the delivery checks and all seven mutations. The first attempt also replaced the full separate_3029669 scene with its compact copy, yielding one checksum error. QA/first-replay.log preserves that failure. Restoring only the four study scenes now gives an identical standalone HTML, 54 compact files and 442 archived viewer files (QA/exact.log). This test rebuilds code and staging from cached inputs. It does not recreate every inherited model from original source data.

## Inspect the original frames or capture new ones

Use Z for the directory containing the original ZIPs. With the project Python stack including OpenCV, Pillow and DejaVu Sans, the following reproduced all sheets and the visual index byte for byte.

```bash
python "$A/Evidence/QA/checkframes.py" "$Z" "$O/frames"
python scripts/r1m_compare.py "$O/pack" "$O/frames/b" "$O/frames/c" "$O/sheets"
diff -qr "$A/Evidence/QA/visual" "$O/sheets"
```

For fresh QA use Playwright with Chromium on PATH, loopback access and software WebGL. The recorded version was 156.0.8078.79. Other rasterizers can change pixel hashes. Keep new observations separate.

```bash
python scripts/qa_r1m_sections.py "$O/pack" "$O/fresh"
python scripts/r1m_compare.py "$O/pack" "$O/frames/b" "$O/fresh" "$O/new-sheets"
python scripts/qa_r1m_controls.py "$O/pack" "$O/new-ui" "$A/Explore" "$O/site"
python research/r1/thirteenth/brooklyn/check.py
```

## Optional survey reconstruction

The cached raw LAZ packets stay outside all packages. With requests, laspy 2.7, lazrs, NumPy, Shapely 2.1 and pyproj, populate the bounded cache from NOAA Digital Coast or pass local receipt directories after the cache path and omit --fetch. Keep assertions enabled. The observed repeat run used the original local cache. Its three products matched exactly (QA/repeat.log).

```bash
s=research/r1/thirteenth/survey
python "$s/packets.py" "$O/raw" --fetch
python "$s/measure.py" "$O/previous" "$O/raw" "$O/points"
python "$s/ridges.py" "$O/previous" "$O/raw" > "$O/points/pitch-out.json"
cmp "$O/points/cloud.json" "$A/Evidence/QA/cloud.json"
cmp "$O/points/readings.json" "$s/readings.json"
cmp "$O/points/pitch-out.json" "$s/pitch-out.json"
```

Read [Bronx](R1M_BRONX.md), [Brooklyn](R1M_BROOKLYN.md) and [Manhattan and Queens](R1M_ATLAS.md) for their separate source ledgers and additional inputs. Unbundled archive searches or independent studies can require earlier caches. A changed archive, hash failure or denied item requires a new review. Do not silently substitute an edition or promote a locator to evidence of historic shape.
