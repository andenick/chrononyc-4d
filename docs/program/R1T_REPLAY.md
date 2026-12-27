# Shared ground • private replay

**Start with `ChronoNYC-R1T-SharedGround.html`.** Open it locally in a browser with JavaScript. No server, login or WebGL is needed. Pick an area and viewpoint. Move the split and switch the building study. Change the reference date independently of the 2024 street model. The earlier aerial at the close school viewpoint uses the front overview. Selecting a ground square shows its corner range and training count. On the wider fit, coral squares have additional held-out errors above 20 cm. Select one to read the signed errors. The aerial always shows the wider coverage. The grid diagram and street comparison change with the fit.

For the interactive 3D viewer, extract **Explore** privately. Run `python -m http.server 8791 --bind 127.0.0.1` in its directory. Open `http://127.0.0.1:8791/Explore.html?sight=1&grade=1#charlotte_st` on the same machine and select **Shared grid**. With **Compact** served instead, open `http://127.0.0.1:8791/?sight=1&grade=1&review=eastern_pkwy`. Use the area selector and the 2024 street view. Selecting terrain from the model, diagram or record list identifies the same local square. Study geometry is schematic. Avoid using any pose as evidence for a public path or access.

## Restore the experiment

Keep the files unsynced. Check the external SHA256SUMS and each zip's internal manifest. Extract **Evidence**, **Frames**, **Ground**, **Controls**, **Compact**, **Pilot** and **Explore** into seven sibling directories with those names. Place the separate book beside them. Set `A` to this absolute parent path and `O` to a new absolute temporary directory path outside the checkout. Allow space for uncompressed files. From a separate checkout containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be` run

```sh
bundle="$A/Evidence/ChronoNYC-R1T.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Match the two IDs to `Evidence/QA/restore.log`. Use the Python project environment with NumPy, pyproj, Shapely 2, Pillow and Playwright. For viewer checks use Chromium and the locked viewer dependencies. Use the project PostGIS and KTX prerequisites for the baseline gates. From this restored root run

```sh
export PYTHONPATH=src
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
A="$A" O="$O/analysis" bash "$A/Evidence/QA/replay.sh"
python -m pytest -q research/r1/twentieth/verification/test_grid.py
python scripts/qa_r1t_book.py "$O/analysis/SharedGround.html" "$O/book"
python scripts/qa_r1t_grid.py "$O/pack" "$O/terrain" d
python scripts/qa_r1t_ui.py "$O" "$O/views"
bash "$A/Evidence/QA/gates.sh"
```

* `rebuild.sh` builds the viewer, overlays the Compact and Pilot payloads, and compares 451 full files, 63 compact files and Explore HTML. The optional 2K materials used by the separate pilot smoke test are excluded. Browser raster results can vary with graphics stack. Compare versions, matrices, pixels and picks before interpreting any difference.
* `replay.sh` expands 360 hashed passes in Frames. Treat the expanded PNGs as read-only because identical files can share storage. Controls supplies the older grade renders, aerials and 1907 plate. Ground supplies reduced arrays for the original and wider 2017 cuts. The script compares the seven regenerated fit files, screen metrics, offline book and ten independent reports. It maps the earlier scene path to Compact because the same scene digests are required. The [independent method](R1T_VALIDATION.md) records original cache paths.
* Raw federal survey packets and restricted archival objects are excluded. See [R1R](R1R_REPLAY.md) for original extraction and `scripts/r1t_recover.py --help` for the wider crop. The [pilot](R1T_PILOTS.md) and [atlas](R1T_ATLAS.md) studies have their own input requirements. Embedded facts and receipts do not grant permission to reuse scans.
* `Evidence/QA/sheets` contains the four trials and earlier controls. `candidate.json` in QA pins the build and predictions. `review.json` binds the observations and reports to it. `disposition.json` records the hold. Read [the decision](R1T_EXECUTION.md) before using any results. No upload or publication step is part of this replay.
