# Replay the eight construction histories

[Read the findings](R1N_EXECUTION.md) · [Independent review](R1N_INDEPENDENT.md) · [Pilot evidence](R1N_PILOTS.md) · [Union Square and Astoria](R1N_ATLAS.md)

**Private local use only.** Keep the files in unsynced storage. Check the outer SHA256SUMS list beside the nine ZIPs and fieldbook. Each ZIP contains a separate SHA256SUMS file to check after extraction. Use distinct folders for each component.

## View or compare

- **Explore** is enough for the study. In the extracted folder run `python -m http.server 8791 --bind 127.0.0.1`. Open `http://127.0.0.1:8791/Explore.html?changes=1#charlotte_st` in a WebGL 2 browser. Stop with Ctrl+C. Use the area menu for Eastern Parkway, Union Square or 33rd Street at 31st Avenue.
- **Compact** contains the same study in a file tree. Serve its folder using the same command and open `http://127.0.0.1:8791/?changes=1&review=union_square`.
- **Pilot** extends Compact with the full default app. Copy the Compact review and tilesets folders into a fresh private directory. Overlay the contents of Pilot/viewer there, replacing matching files. Serve this combined folder. The root opens the usual pilot mode. The same Compact query opens the construction comparison. The optional 2K tier is excluded.
- **Visual** gives A, B and C sheets and screens. Each row on the sheets runs left to right. Panels 1–14 compare a survey with the model, panel 15 samples 2002 on the composite and panel 16 adds the modern outline on 2012. The pinned reference at left in the actual viewer is also retained in the raw screen receipts.
- **Frames-1** and **Frames-2** supply complementary files under c/frames. Merge these directories, keeping one archive-level checksum list per original extraction. **Earlier** supplies changed files only. For each of A and B separately, overlay its frames on a copy of c/frames and its pack on a copy of Compact. Use only files named by the corresponding audit. The index files differ even when the datasets match.
- **Sources** contains the bounded aerial inputs, catalog, tile index and preceding four scene manifests. **Evidence** includes the code bundle, notes and QA. With Z pointing to the directory of unopened ZIPs, `python Evidence/QA/inspect.py "$Z"` checks all three frame inventories and comparison sheets without extracting the frames. It also compares the 27 mobile screens inside their margins.

## Restore source and rebuild without network access

Set A to the absolute parent of the extracted Explore, Compact, Pilot, Sources and Evidence directories. Use a disposable checkout with base 27dca5b9078bd0c0ea1ed452257642d34da7f6be present. Use the project Python environment and installed viewer dependencies from the lockfile. Keep assertions on. O must be a fresh absolute path outside the checkout.

```bash
git bundle verify "$A/Evidence/ChronoNYC-R1N.bundle"
git fetch "$A/Evidence/ChronoNYC-R1N.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
```

Compare HEAD and tree with QA/restore.log. QA/rebuild.sh recovers all 112 raw crops and the eight WebP grids from the 392 tiles, compares the receipts and checks the staged scenes. It runs TypeScript and Vite, uses the supplied earlier assets, replaces only the four input manifests, stages the new grids, builds both package variants and reconciles the outputs. QA/rebuild.log records an exact match. The test covers the inherited assets as inputs. It does not regenerate the original 3D models or every earlier archival study.

For a fresh Chromium run, use Playwright with the chromium executable on PATH and a loopback-enabled environment. Software WebGL can take several minutes. The reference uses Chromium 156.0.8078.79. Check a new output path to avoid mixing captures.

```bash
export PYTHONPATH=src
python scripts/qa_r1n_dates.py "$O/pack" "$O/new-frames"
python scripts/r1n_compare.py "$O/new-frames" "$O/new-sheets"
python scripts/qa_r1n_portable.py "$O/pack" "$A/Explore" "$O/site" "$O/new-layout"
python research/r1/fourteenth/independent/check.py
python -m pytest -q tests/test_r1n_dates.py
```

To compare archived runs, apply the frames overlays above and pass `--prior /path/to/b/frames` to r1n_compare.py when reviewing C. Use `python "$A/Evidence/QA/red.py" /path/to/{a,b,c}/frames` in Bash for the whole-view orange test. The independent checker uses its own center crop. The two counts use different thresholds.

The archived summaries, viewer replay and crop checks work offline. Repeating all municipal joins and LiDAR sampling from source requires the earlier private caches and optional laspy/lazrs. Their receipts and scripts are in the area chapters. The previous 2K pilot regression likewise needs the optional local tier. Do not substitute a different flight, lot, scan or job in a pinned run. Keep unresolved observations separate from approved history.
