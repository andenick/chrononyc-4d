# R1AE · Private inspection and replay

Use a new, local, unsynced directory. Check the six supplied files with `sha256sum -c ChronoNYC-R1AE-SHA256SUMS.txt`. Keep the source and QA archives out of served directories. None of these operations needs a public endpoint.

## Compare first

Put only `ChronoNYC-R1AE-Compare.html` in a folder named `compare`. Run `python -m http.server 8791 --bind 127.0.0.1 --directory compare`. On that computer open [the comparison](http://127.0.0.1:8791/ChronoNYC-R1AE-Compare.html). Stop the server with Ctrl+C before serving a different folder. Managed browsers may block direct file navigation. The test loaded the page over loopback and then disabled network access.

1. At Eastern Parkway use Left only and Right only before dragging the line. Choose the second 1996 camera. Change Ground snow off back to Built scene to see what is lost.
2. At Charlotte Street switch from the pilot to the record filters. Open the reference and pan along the second entry. A mortgage extension provides an address and block, not the building outline.
3. At Union Square enlarge the plate. Washington is in the left photograph. Pan right for Lincoln. Look at the white gaps before interpreting the 1924 plan.
4. At Astoria compare both dates with the diagram. The dots are modern building centers. A light strip crossing one dot is insufficient to reconstruct a curb.

These are fixed views. For the live WebGL pilots extract Evidence into `Evidence`, leave both viewer ZIPs intact, then run from the parent directory.

```sh
python Evidence/QA/assemble.py ChronoNYC-R1AD-Compact.zip ChronoNYC-R1AE-Pilot.zip --out local-viewer
python -m http.server 8791 --bind 127.0.0.1 --directory local-viewer
```

Open [Charlotte Street](http://127.0.0.1:8791/?pilot=charlotte_st). Choose Eastern Parkway and 2026 Cultural Spine. Under Aerial imagery & terrain enable Compare aerial and scene. Drag the line or use arrows, Page Up, Page Down, Home, End and Escape. Only scene-side meshes can be picked. Use All four areas for the plan review. The compact ZIP is unchanged from R1AD. The assembly script checks the full 452-file default tree. The optional 2K folder is excluded.

## Reproduce the measurements

Extract Atlas-QA and Pilot-QA separately. Merge only their QA subdirectories into `Evidence/QA`. Keep each root manifest separate. The evidence ZIP includes the two pilot sheets, plan references, metadata, scripts, documents and incremental bundle. The comparison archive carries three companion runs, plan images and the winter tests. The pilot archive carries live app checks and the first failed picking capture.

Use a private clone containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. In a fresh checkout with no local edits, set `P` to the absolute parent of Evidence and local-viewer. Use a fresh working directory `$P/replay` and the project's Python environment.

```sh
Q="$P/Evidence/QA"
A="$P/replay"
mkdir "$A"
git bundle verify "$P/Evidence/ChronoNYC-R1AE.bundle"
git fetch "$P/Evidence/ChronoNYC-R1AE.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
export PYTHONPATH=scripts:src
R=research/r1/thirtyfirst
python "$Q/audit.py" > "$A/verification.json"
cmp "$A/verification.json" "$R/verification.json"
python scripts/r1u_coverage.py "$A/registry" --winter
diff -r "$Q/registry" "$A/registry"
python scripts/r1ae_field.py "$Q" "$Q" "$R/scores.csv" "$A/field.html"
cmp "$P/compare/ChronoNYC-R1AE-Compare.html" "$A/field.html"
python "$Q/previous.py" "$P/local-viewer" "$A/prior"
rc=0
OPENBLAS_NUM_THREADS=1 python scripts/r1ae_winter.py "$A/prior" "$Q/winter" "$A/scores.csv" || rc=$?
test "$rc" = 1
cmp "$R/scores.csv" "$A/scores.csv"
cmp "$R/scores.json" "$A/scores.json"
```

The expected nonzero status is a finding. Confirm both exact outputs. The five earlier files in `QA/prior` restore the pre-divider diagnostic build for testing, checked against `QA/previous.json`. The archived runs were Chromium 156 with software WebGL. For new captures use the same Python dependencies, Playwright and Chromium. Camera agreement, supported pixels and image checks must be retested if the renderer changes. Old report hashes apply only to the supplied evidence.

```sh
python scripts/qa_r1ae_field.py "$A/field.html" "$A/companion" --offline
python scripts/qa_r1ae_divider.py "$P/local-viewer" "$A/a" phone BK24
python scripts/qa_r1ae_divider.py "$P/local-viewer" "$A/more" dense BX BK96 BKnew
python scripts/qa_r1ae_pick.py "$P/local-viewer" "$A/pick"
python scripts/qa_r1ae_winter.py "$A/prior" "$A/winter" BK24 BK96 BX BKnew
```

The full gates in `QA/gates.sh` require the project database. The archived pilot regression also needs the separately staged 2K textures. The build script records the original local paths for the pre-staged review tree. It is not a cold-vault bootstrap. Newspaper readings and external archive checks may require the original private caches. Consult [the investigation](R1AE_EXECUTION.md) for the evidence limits and next steps.
