# R1AD private viewer and verification

The R1AD HTML contains the interactive four-area viewer, two image panels and a separate 3D roof study. It has no portal dependency. The detailed 3D pilot, compact build and evidence archives are separate. Keep all artifacts private, outside synchronized directories. Public deployment stays held.

## Open a single file

Use a recent desktop WebGL 2 browser. Put only `ChronoNYC-R1AD-Explore.html` in a fresh folder. The managed browser denied direct file navigation. The tested path is a local server. From that folder run

```sh
python -m http.server 8791 --bind 127.0.0.1
```

Go to [the local viewer](http://127.0.0.1:8791/ChronoNYC-R1AD-Explore.html#union_square). Stop with Ctrl+C. Do not point the server at Evidence or the workspace.

1. Start at Union Square. Compare July 1 of 1924 with July 1 of 2026 over the same aerial. Both hold the current Washington inventory point. Examine the two photographs published in 1894. Enlarge to read the signage, then pan across to Lincoln. Fit restores the captions and credit.
2. At 33rd St & 31st Ave, alternate between record years and open the alignment diagram. The outline around 33-02 in the later record overlaps a pale band. Look at 33-04 as a control. The two-metre sensitivity matters.
3. At Charlotte Street, inspect the print evidence note, then open the 3D study. Compare the model with both surveys. Try the +2 m and +4 m early samples from above and in oblique view. The 3D and grid switches are independent. Choose the same offset in both to synchronize the two displays. The cross section and aerial always stay fixed. Check the gap example before interpreting the differences.
4. At Eastern Parkway, look for the disputed pavilions. The record filter keeps them out. Inspect the 1947 map separately. It has mixed source dates, so the shortcut disappears. Use the withheld viewer for the other disputed shapes.

## Reassemble the private pilot

From the directory with the archives, extract Evidence into `Evidence`. The Atlas-QA and Pilot-QA archives can be extracted into that same directory to add the browser captures alongside their reports. Check SHA256SUMS in each archive separately as the common manifest and start filenames repeat. Leave Compact and Pilot zipped. Set `A` to this directory's absolute path. Run

```sh
python Evidence/QA/assemble.py ChronoNYC-R1AD-Compact.zip ChronoNYC-R1AD-Pilot.zip --out local-viewer
python -m http.server 8791 --bind 127.0.0.1 --directory local-viewer
```

Open [the Bronx pilot](http://127.0.0.1:8791/?pilot=charlotte_st) or [the Brooklyn pilot](http://127.0.0.1:8791/?pilot=eastern_pkwy). Use default 1K. The optional local 2K textures were tested from the staged build and excluded from handoff. The 452 default files include the separate roof viewer. Only the single HTML has both embedded image panels.

## Reproduce from the source bundle

Use a private spare clone with the original `27dca5b9078bd0c0ea1ed452257642d34da7f6be` base and its history. Keep generated outputs outside the repository. Compare the restored hashes to `QA/restore.log`.

```sh
Q="$A/Evidence/QA"
git bundle verify "$A/Evidence/ChronoNYC-R1AD.bundle"
git fetch "$A/Evidence/ChronoNYC-R1AD.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
export PYTHONPATH=src
python scripts/r1ad_support.py "$Q/study/roof-b.json" > "$A/support.json"
cmp "$A/support.json" research/r1/thirtieth/support.json
python scripts/r1u_coverage.py "$A/registry" --dating
bash "$Q/gates.sh"
```

The gates require the project Python environment and prepared local PostGIS. The R1AC raw input replay still requires the pinned prior indexes in R1AB. See [the earlier procedure](R1AC_REPLAY.md). Its verified payload and cells are included. The current assets use unchanged mesh and imagery. All input files to the standalone builder are pinned. With the locked viewer dependencies installed, use the reconstructed default viewer tree and a fresh output folder.

```sh
mkdir "$A/replay"
cd viewer
npx --no-install tsc --noEmit
node build-roof.mjs "$Q/study/roof-b.json" "$A/replay/roof.html"
cmp "$A/replay/roof.html" "$A/local-viewer/roof.html"
node build-review.mjs "$A/local-viewer" "$A/replay/Explore.html" --roof "$Q/comparison.jpg" "$Q/Street.png"
node build-review.mjs "$A/local-viewer" "$A/replay/pack" --compact
cd ..
python scripts/qa_r1ad_trial.py "$A/replay/Explore.html" "$A/book"
python scripts/qa_r1ad_dates.py "$A/replay/pack" "$A/clocks" 320 390 1280
python scripts/qa_r1ac_areas.py "$A/replay/pack" "$A/areas"
python scripts/qa_r1y_cases.py "$A/replay/pack" "$A/holds" after
python scripts/qa_r1ac.py "$A/replay/roof.html" "$A/roof"
python scripts/qa_r1ac_link.py "$A/local-viewer" "$A/link"
python scripts/qa_r1ad_stall.py "$A/local-viewer" "$A/http" headers body
python scripts/qa_r1ab.py "$A/local-viewer" "$A/requests" clean switch root away loss
python scripts/qa_r1aa.py "$A/local-viewer" "$A/winter" winter
OPENBLAS_NUM_THREADS=1 python scripts/r1z_ground.py "$A/local-viewer" "$A/winter" "$A/winter.csv"
```

Run the final line separately. It intentionally exits nonzero for any failed directional control. The timeout and delivery tests also intentionally provoke renderer errors. Check for recovered state and absence of uncaught page errors. `QA/build.sh` and `QA/private.py` are records of the author's staging paths only. Source imagery, city records and publication rights are identified in the [investigation](R1AD_EXECUTION.md) and the three local reports. No cold-vault execution, physical-device test or community acceptance is implied.
