# Reproduce the private R1D comparisons

Start with the [results and limits](R1D_EXECUTION.md). Use a fresh unsynced folder outside the checkout. Use the project Python environment, Chromium and Playwright, a current Node toolchain, the staged project inputs and the correct PROJ grids including GEOID18. Follow [R1B](R1B_REPLAY.md) for the local source cache. A Git bundle carries code and receipts, not the private inputs. No cloud deployment, network tile fetch or external credentials are part of these commands.

## Generate the same comparison inputs

Run at the repository root. Replace the cache paths if necessary. Keep the tiles in their original layout, including receipts.json. Rebuild study models after staging the expanded scenes. A missing mesh pin is an error in the new network loader.

```sh
set -eu
export PYTHONPATH=src
OUT=/workspace/scratch/new-private-r1d
mkdir -p "$OUT/QA"
(cd viewer && npm ci && npm run build -- --mode review --outDir "$OUT/full")
python scripts/r1b_windows.py "$OUT/full" /workspace/scratch/r1b/tiles /workspace/scratch/r1-archives
python scripts/r1d_stage.py "$OUT/full"
(cd viewer && node build-review.mjs "$OUT/full" "$OUT/pack" --compact)
(cd viewer && node build-review.mjs "$OUT/full" "$OUT/ChronoNYC-R1D.html")
python scripts/r1d_delivery.py "$OUT/full" "$OUT/pack" "$OUT/QA"
```

The successful rerun rebuilt the full tree, comparison tree and self-contained HTML identically from the cached inputs. It used the already installed dependencies. The original Arch and Library binaries must reproduce before the optional studies are emitted. The loader checks each requested payload against its local SHA-256 digest. The compact shell additionally pins the scene documents. This protects a local comparison from mixed files. The shell itself still needs an independently retained trusted digest.

Serve the extracted compact folder with the following command. Use the loopback URL in a WebGL 2 browser. Web Crypto requires a secure context. Use the root or the query parameter `?review=astoria_33_31`. Stop with Ctrl+C.

```sh
(cd "$OUT/pack" && python -m http.server 8791 --bind 127.0.0.1)
```

## Replay the output and negative controls

```sh
python scripts/qa_r1_review.py "$OUT/pack" "$OUT/frames"
python scripts/r1_frame_check.py "$OUT/pack" "$OUT/frames" "$OUT/QA/transport.csv"
python scripts/r1_gallery.py "$OUT/frames" "$OUT/Review.html" --investigated
python scripts/qa_r1c_gallery.py "$OUT/Review.html" "$OUT/QA"
python scripts/qa_r1c_app.py "$OUT/ChronoNYC-R1D.html" "$OUT/QA"
python scripts/qa_r1d_studies.py "$OUT/pack" "$OUT/studies"
python scripts/r1d_pairs.py "$OUT/pack" "$OUT/studies" "$OUT"
python scripts/qa_r1d_pairs.py "$OUT/Pairs.html" "$OUT/QA/pairs"
python scripts/qa_r1d_delivery.py "$OUT/full" "$OUT/fault-full"
python scripts/qa_r1d_delivery.py "$OUT/pack" "$OUT/fault-pack" --pinned --reference "$OUT/fault-full/measurements.json"
python scripts/validate_research.py --strict --status
python scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings
python scripts/validate_reconstruction_policy.py --strict
python -m pytest -q tests/
```

The policy validator uses the prepared local PostGIS database. Keep KTX tools on PATH. Check [delivery](R1D_DELIVERY.md) for intentional error responses. Inspect the original PNGs, not just display copies. Compare the geographic checks in [BX and BK](R1D_BX_BK.md) and [MN and QN](R1D_MN_QN.md) before considering any movement or new dates. Superseded captures for those investigators were named second-views, studies and focus. The final capture folder in the handoff is verified-studies. The generic replay above makes only the final version.

## Restore from the incremental bundle

In a separate private checkout containing the base commit, restore detached. No remote updates are needed.

```sh
git cat-file -e 27dca5b9078bd0c0ea1ed452257642d34da7f6be^{commit}
git bundle verify /workspace/ChronoNYC-R1D/ChronoNYC-R1D.bundle
git fetch /workspace/ChronoNYC-R1D/ChronoNYC-R1D.bundle refs/heads/p2-gpu-vault-pipeline
git checkout --detach FETCH_HEAD
git status --short
```
