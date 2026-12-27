# R1E private replay

Use an unsynced output directory outside the checkout. Read [scope and limits](R1E_EXECUTION.md) first. Keep the receipts, source images, cameras and output versions together. The CLI expects the project environment, Shapely 2.1+, pyproj and the required vertical grids, the pinned viewer dependencies, Playwright and Chromium. Local policy validation uses the prepared PostGIS database and KTX tools. No external storage or credentials are used by these replay commands.

## Assemble from the source caches

See [R1D](R1D_REPLAY.md) for the earlier staging order and [pilot](R1E_PILOTS.md) and [atlas](R1E_ATLAS.md) for the raw cache checks. Preserve the 22 original atlas bodies and the OTI tile receipts when reproducing independently. Those raw caches are outside Git. The frozen inventory is sufficient to stage the additional comparison data.

```sh
set -eu
export PYTHONPATH=src
OUT=/workspace/scratch/new-r1e
mkdir -p "$OUT/QA"
(cd viewer && npm ci && npm run build -- --mode review --outDir "$OUT/full")
python scripts/r1b_windows.py "$OUT/full" /workspace/scratch/r1b/tiles /workspace/scratch/r1-archives
python scripts/r1d_stage.py "$OUT/full"
python scripts/r1e_stage.py "$OUT/full"
(cd viewer && node build-review.mjs "$OUT/full" "$OUT/pack" --compact)
(cd viewer && node build-review.mjs "$OUT/full" "$OUT/ChronoNYC-R1E.html")
python scripts/r1d_delivery.py "$OUT/full" "$OUT/pack" "$OUT/QA"
python research/r1/fifth/pilots/check_scene.py "$OUT/pack"
python research/r1/fifth/atlas/verify.py
```

Serve the compact directory with `python -m http.server 8791 --bind 127.0.0.1` inside that directory. The compact root opens Union Square. Use the four navigation links. WebGL 2 and a secure context for digest verification are necessary. The all-in-one file can also be served from its own local directory if a browser prevents direct file navigation.

## Rebuild matched outputs

Set PRIOR to the earlier comparison pack with the original year predicate. The delivered before set used the first experimental R1E UI prior to the dated holds. Replaying the R1D comparison pack at 69ebea1 can test the earlier predicate, with different UI pixels. Alternatively extract the previous captures from the Timeline archive under the before directory and omit the prior browser run. The final runs require no prior checkout.

```sh
python scripts/qa_r1e_views.py "$OUT/pack" "$OUT/views"
python scripts/r1e_projection.py "$OUT/pack" "$OUT/views" "$OUT/QA/projected.csv"
python scripts/qa_r1e_transitions.py "$PRIOR" "$OUT/before" --before
python scripts/qa_r1e_transitions.py "$OUT/pack" "$OUT/after"
python scripts/r1e_desk.py "$OUT/pack" "$OUT/views" "$OUT/before" "$OUT/after" "$OUT/Inspection.html"
python scripts/qa_r1e_desk.py "$OUT/Inspection.html" "$OUT/QA/desk"
python scripts/qa_r1e_inventory.py "$OUT/pack" "$OUT/inventory"
python scripts/r1e_inventory.py "$OUT/pack" "$OUT/inventory" "$OUT/Inventory.html"
python scripts/qa_r1e_catalog.py "$OUT/Inventory.html" "$OUT/QA/catalog"
python scripts/qa_r1e_mobile.py "$OUT/pack" "$OUT/mobile" --inventory
python scripts/qa_r1d_delivery.py "$OUT/full" "$OUT/delivery-full"
python scripts/qa_r1d_delivery.py "$OUT/pack" "$OUT/delivery-pack" --pinned --reference "$OUT/delivery-full/measurements.json"
```

Replay the normal gallery, studies and checks from [R1D](R1D_REPLAY.md), substituting ChronoNYC-R1E.html for the app filename. For the focused 28-image panel use `python scripts/r1d_pairs.py "$OUT/pack" "$OUT/studies" "$OUT"` and test it with `python scripts/qa_r1d_pairs.py "$OUT/Pairs.html" "$OUT/QA/pairs"`. The clean local rebuild used the installed dependency tree. Before comparing hashes on another host, check font files, Chromium version, rendering backend and PROJ grid versions.

## Read the measurements

* Plan cameras report XYZ, quaternion in x/y/z/w order, clip distances and a column-major orthographic matrix. The local Z is a virtual plane. Its geodetic height is deliberately null. Horizontal camera distances are reconstructed from the scene frame, a centered WGS84 geodesic and the target. No elevation claim follows from a 1,400 m virtual offset.
* For the projection check, omit UI at the top and bottom of the frame, exclude expected strokes from grayscale comparisons, project the known image without optimization and compare an inverted and 24-pixel-shifted control. The desktop and mobile heights differ. Coverage gaps remain visible. This does not replace native-pixel tiling or independent ground witnesses.
* The separate exhaustive inventory pass selects every row through the built control. It uses a half-size canvas copy before presentation and samples the projected line against orange pixels. Correlation and the two-pixel line test use pre-JPEG pixels. The paired display images are stored as equal-size strips. The offline viewer restores the corresponding aspect ratio in CSS. Historical truth cannot be inferred from their visual agreement.
* Preserve all failed cases in the [mobile replay notes](R1E_MOBILE.md) and the earlier predicate results. The only intended browser resource diagnostics are the missing resources in the fault-injection suite.
* For repository recovery use the [incremental bundle procedure](R1D_REPLAY.md) with ChronoNYC-R1E.bundle and the same prerequisite 27dca5b9078bd0c0ea1ed452257642d34da7f6be. The bundle contains code and receipts, not the large source caches.
