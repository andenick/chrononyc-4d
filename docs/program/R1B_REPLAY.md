# Replaying the expanded-window investigation

The [R1B report](R1B_EXECUTION.md) explains what was measured. The [original R1 guide](R1_EXECUTION.md) describes the dependencies and USGS filenames. Work in a fresh unsynced directory. The primary input and inspection directories are private. Code, measurements and source receipts belong in the checkout. Nothing in this replay authorizes outreach, deployment or a public export.

## Inputs

* Start from the tracked P2 branch and the locked viewer dependencies. The inspection machine used Chromium with software WebGL and the project's Python environment. The original reference package is separate from the Git bundle.
* The two original USGS TIFFs are named `CENTRAL` and `BROOKLYN`. See [the sheet guide](R1_VISUAL_BX_BK.md) and the pinned hashes in `scripts/r1_review.py`.
* Use the [OTI window recipe](R1B_TILES.md). The default cache root is `/workspace/scratch/r1b/tiles`. Place its original 936 payloads and receipts there. The read-only local replay uses `python scripts/r1b_tiles.py`. Where a cache is absent, its explicit `--fetch` option is bounded to those tiled city services. It rejects mismatches against the reviewed payloads.
* The separate [site sequences](../../research/r1/second/epochs/epochs.json) require their saved ArcGIS catalog response in `EPOCHS/catalog` and missing small site tiles. The acquisition script permits only the 14 named layers, four records and ≤4 z18 tiles per site per year. The live catalog can change. If its byte digest changes, retain the old response and assess the new snapshot as a new acquisition. The local run reproduces the old images without network access.
* No restricted archive raster is required to build the inspection tool. Some historical claims still require lawful access or an independent reviewer. Never bulk fetch source references from the queue.

## Build and review

Set the four variables at the top to absolute private paths. The staging scripts reject an existing review directory. The source scripts never write back into public viewer assets. A new comparison candidate requires new figures. Captures of the old build remain useful as regression evidence.

```sh
set -eu
export PYTHONPATH=src
RUN=/workspace/scratch/new-inspection
TILES=/workspace/scratch/r1b/tiles
ARCHIVES=/workspace/scratch/r1-archives
EPOCHS=/workspace/scratch/r1b/epochs
mkdir -p "$RUN/QA"
(cd viewer && npm ci && npm run build -- --mode review --outDir "$RUN/build")
python scripts/r1b_windows.py "$RUN/build" "$TILES" "$ARCHIVES"
python scripts/r1_candidate_audit.py "$RUN/build" "$RUN/QA/pass3-tree.json"
(cd viewer && node build-review.mjs "$RUN/build" "$RUN/ChronoNYC-R1B.html")
python scripts/r1b_epochs.py "$RUN/build" "$EPOCHS" "$TILES" --html "$RUN/Sites.html"
python scripts/qa_r1_review.py "$RUN/build" "$RUN/frames"
python scripts/r1_frame_check.py "$RUN/build" "$RUN/frames" "$RUN/QA/pass3-transport.csv"
python scripts/r1_gallery.py "$RUN/frames" "$RUN/Review.html" --expanded
python scripts/qa_r1b_edges.py "$RUN/build" "$TILES" "$RUN/pairs"
python scripts/r1b_inspection.py "$RUN/build" "$RUN/pairs" "$RUN/Footprints.html"
python scripts/qa_r1b_portable.py "$RUN"
```

For the detailed pilot QA, serve only the local build on loopback. With the server running on local port 8791 use `python scripts/qa_viewer.py --url http://127.0.0.1:8791/ --screenshots "$RUN/pilots"`. For a standalone app check that avoids repeated large payloads over browser automation, run `python /path/to/evidence/QA/loopback.py "$RUN"` from the checkout. The inspection run used the same module's `run` function in headless Chromium with SwiftShader at 1440 × 900. The older P2 desktop 2K directory is an optional local dependency. The 1K checks require zero 2K requests. The separate 2K pack is outside the default payload.

## Audit denominators

* **104 comparison frames** — four main windows × two layouts × 13 states. The source-to-screen test compares 40 central image samples against flipped and shifted controls. It does not measure historic ground placement.
* **64 independent screen checks** — coverage, first edge and damaged selection, separate Brooklyn case and return, 1924 and 2024 across both layouts, plus Union Square 1951. See [independent measurements](R1B_INDEPENDENT.md).
* **838 per-record comparisons** — see [the review scope](R1B_EXECUTION.md). Left halves come directly from the cached OTI tiles. Right halves use the actual rendered canvas, with all dates visible in coverage mode. A frame hash is for the entire original PNG. The gallery copies are smaller WebP encodings. Only the lossless PNGs and original source tiles are suitable for numerical work.
* **56 small context images** — 14 dates over four 256-pixel windows. These are independent samples of city mosaic services, with overlap to the main viewer. They cannot be counted as 56 independent acquisitions corroborating one thing.
* **Eight pilot views** — four per detailed pilot. The final QA log also records picking on both surfaces for the Arch and Library. Physical devices, a fresh host and human review remain outstanding.

The handoff's QA folder preserves the three software passes as `initial`, `revision` and `pass3` frame and pair manifests. Earlier logs without a suffix or with `-final` refer to the first and second passes. Only `pass3` identifies the current private tree. No capture receives historical approval from these scripts.
