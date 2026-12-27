# Replaying the nine approaches

Keep this work private and unsynced. Public deployment is held. No historical acceptance is attached to this checkpoint.

## Quick inspection

**Approaches.html** is a self-contained split comparison that needs no WebGL. For the interactive 3D study, extract **Explore** and serve its folder privately with `python -m http.server 8791 --bind 127.0.0.1`. Open `http://127.0.0.1:8791/Explore.html?sight=1&grade=1#eastern_pkwy` and turn on Terrain test. **Compact** serves the four comparison areas at `http://127.0.0.1:8791/?sight=1&grade=1&review=charlotte_st`. Use the area menu to switch. Visit the 2024 model to enable the profile. Ground is optional and is removed from earlier scenes.

**Pilot** overlays the review and tilesets folders from Compact with Pilot/viewer for a local full viewer. Optional 2K materials are excluded. **Evidence** holds the source bundle after `27dca5b9078bd0c0ea1ed452257642d34da7f6be`, study reports, receipts and QA. **Frames** holds primary passes from A, B and C. **Controls** carries the R1R comparison and earlier references needed for this experiment. **Ground** holds derived non-withheld 2017 return subsets, with a separate spatial mask defined in the new generator.

## Restore and verify

Check the external SHA256SUMS and the internal manifest in each zip. Extract into seven sibling folders named as above. Set A to their absolute parent path and O to a new external working directory. Use a separate checkout containing the base commit. No push is needed.

```sh
bundle="$A/Evidence/ChronoNYC-R1S.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Verify the two IDs against Evidence/QA/restore.log. Use the project Python environment plus NumPy, Shapely 2, pyproj, Pillow and Playwright with Chromium. Install the viewer dependencies from the lockfile. Policy validation requires the local PostGIS setup. From the repository root run

```sh
export PYTHONPATH=src
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
python "$A/Frames/expand.py"
python scripts/r1s_terrain.py "$A/Compact" "$A/Ground/returns" "$O/fits"
for k in a b audit
do
  cmp "$O/fits/$k.json" "research/r1/nineteenth/terrain/$k.json"
done
python scripts/r1s_check.py "$A/Frames" "$A/Controls/grades" "$O/sheets"
cmp "$O/sheets/metrics.json" research/r1/nineteenth/terrain/metrics.json
python scripts/r1s_occlusion.py "$A/Frames" "$A/Controls/grades" "$O/overlap"
python scripts/r1s_book.py "$A/Frames" "$A/Controls" "$A/Controls" "$O/Approaches.html"
python scripts/qa_r1s_book.py "$O/Approaches.html" "$O/book"
python scripts/qa_r1s_ground.py "$O/pack" "$O/terrain" c
python scripts/qa_r1s_ui.py "$O" "$O/ui"
python -m pytest -q tests/ research/r1/nineteenth/verification/test_surfaces.py
```

Compare the reports with the supplied QA. Codec, renderer and browser differences can affect pixels. Use a fresh output location for each attempt.

Read [the independent test](R1S_VALIDATION.md) for the earlier flight and [the R1R extraction procedure](R1R_REPLAY.md) for raw node receipts. The full source archives are not bundled. [Execution](R1S_EXECUTION.md) records the experiments that failed and the decisions that remain open.
