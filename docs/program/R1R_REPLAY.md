# Replaying Street level

Private R1 research only. Keep the files local and unsynced. Public deployment and community outreach remain held. Extract each zip to its own directory under one local folder. Use the component names below. Check the separately supplied SHA256SUMS and each archive’s internal manifest.

## Compare without building

* **Street.html** contains the four-area comparison without WebGL. It opens on the library. Hold the slider at either edge to see a single render. The Queens isolation test removes neighboring buildings. Earlier dates change only the reference. If local HTML is disabled, serve its folder over loopback.
* **Explore** contains a single HTML viewer. In that folder, start `python -m http.server 8791 --bind 127.0.0.1`. Open `http://127.0.0.1:8791/Explore.html?sight=1&grade=1#eastern_pkwy`. Select 2017 eye. Try the study and level camera. Click Ground profile again to return to the ordinary control.
* **Compact** contains the served four-area comparisons and underlying scenes. Serve it instead and visit `http://127.0.0.1:8791/?sight=1&grade=1&review=charlotte_st`. The sidewalk station appears only with the profile open. Other area keys are `eastern_pkwy`, `union_square` and `astoria_33_31`. The historical year buttons close the profile. The bank photograph and the model have independent dates.
* **Pilot** extends Compact. Copy the Compact review and tilesets directories into a fresh local folder and overlay the contents of Pilot/viewer there. Serve this new folder to inspect the default pilot viewer. Optional local 2K textures are separate.
* **Evidence** contains the private Git bundle, controls, reports, QA images, logs and manifests. **Ground** contains numeric 2017 return subsets, scene-local XY, NAVD88 height, classification and return number. **Frames** contains original browser readbacks and a content-addressed PNG store. Its expanded copy includes diagnostic views of the model’s ID and depth alongside the aerial and study. Prior survey summaries live in the repository. Bulk raw archives and unlicensed scans are excluded.

## Restore the source

Use a separate clone containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. Let `A` point to the absolute folder containing the six extracted components and `O` to a new, separate output path. In the clone run

```sh
bundle="$A/Evidence/ChronoNYC-R1R.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Compare both IDs with Evidence/QA/restore.log. Install the project Python dependencies and the locked viewer dependencies. Use the repository verification environment with working PostGIS, Chromium, Playwright, NumPy, Shapely 2, pyproj and Pillow. Run from the repository root. The replay script creates its destination and checks 451 default files, 63 compact files and the standalone HTML.

```sh
export PYTHONPATH=src
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
python "$A/Frames/expand.py"
python scripts/r1r_section.py "$A/Compact" "$A/Ground/returns" "$O/profile.json"
cmp "$O/profile.json" research/r1/eighteenth/section/profile.json
python scripts/r1r_pair.py > "$O/earlier.json"
cmp "$O/earlier.json" research/r1/eighteenth/section/earlier.json
python scripts/r1r_book.py "$A/Frames/b" "$A/Frames/b" "$O/Street.html"
python scripts/qa_r1r_book.py "$O/Street.html" "$O/book"
```

To repeat the browser checks, use the fresh build. `qa_r1r_controls.py` expects the adjacent grades folder. The metrics script can compare the two supplied experiments and the regenerated street regression when its metadata matches R1Q. Byte comparisons depend on the browser version, software renderer and image codecs. Preserve any failure separately.

```sh
python scripts/qa_r1r_grade.py "$O/pack" "$O/grades"
python scripts/qa_r1r_controls.py "$O" "$O/controls"
python scripts/qa_r1q_context.py "$O/pack" "$O/frames"
python scripts/qa_r1q_controls.py "$O" "$O/street"
python scripts/r1r_check.py "$A/Frames" "$O" "$O/sheets"
python -m pytest -q research/r1/eighteenth/verification/test_profile.py
```

For the full 2017 extraction use the verified prior scratch cache in [inputs](../../research/r1/eighteenth/section/inputs.json) and the receipts referenced by `packet_sources`. With laspy and an LAZ backend installed, add `--extract /path/to/cache` to the section command and supply a **new** external return directory. The separate [review](R1R_VALIDATION.md) documents the independent two-flight reproduction. The SHA-256 checks cover the supplied local data. They do not establish that every source or date has been acquired.
