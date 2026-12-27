# R1AL · Private replay

Keep the folder local and unsynced. All ZIPs include SHA256SUMS. Extract each into its own directory named for its suffix. From that directory run `sha256sum -c SHA256SUMS`. Copy the two HTML documents next to the extracted folders.

## Read without a portal

* **ChronoNYC-R1AL-Pages.html** contains the new batch. Select an area, observation and source. Use Enlarge and scroll to read dense scans. Use Enlarge map for the later 1924 capture, then Escape to return. A text locator has no image. Keep these accounts open pending further evidence.
* **ChronoNYC-R1AL-Atlas.html** contains the wider register. Open a study area, choose Through 1810, expand Lenape histories, then try Report only. Distinguish the filtered question count from citations on a single note.

Use a local browser capable of running standalone HTML. A preview pane may disable scripts. When local files are restricted, serve a folder containing just the two documents with `python -m http.server 8790 --bind 127.0.0.1`. Use the loopback address on the same computer.

## Launch and verify

Viewer is self-contained. Run `python -m http.server 8791 --bind 127.0.0.1 --directory Viewer/viewer` from the parent. Start at `http://127.0.0.1:8791/?review=union_square`. Other values are `astoria_33_31`, `charlotte_st` and `eastern_pkwy`. Append `&reader=1` for 2D. For detailed pilots, from the Pilot directory run `python complete_pilot.py ../Viewer/viewer pilot counter`, then `python -m http.server 8792 --bind 127.0.0.1 --directory pilot`. Use `http://127.0.0.1:8792/?pilot=eastern_pkwy` or `?pilot=charlotte_st`. Stop servers with Ctrl+C.

Evidence includes an incremental Git bundle. Use a fresh local checkout containing 27dca5b9078bd0c0ea1ed452257642d34da7f6be. Set D to the absolute parent directory of the extracted packages. Run these commands in the new checkout.

```sh
git bundle verify "$D/Evidence/ChronoNYC-R1AL.bundle"
git fetch "$D/Evidence/ChronoNYC-R1AL.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
export Q="$D/Evidence/QA" P="$D/Pilot" V="$D/Viewer/viewer"
export A="$D/ChronoNYC-R1AL-Atlas.html" B="$D/ChronoNYC-R1AL-Pages.html"
export W="$D/replay"
for part in Atlas-QA Arch-QA Pilot-QA Pages-QA Iterations;do
  cp -R "$D/$part/QA/." "$Q/"
done
python "$Q/restore_frames.py"
python "$Q/audit.py" "$V" "$A" "$B" > "$D/verification.json"
cmp "$D/verification.json" research/r1/thirtyeighth/verification.json
```

The receipt audit uses the Python standard library. To rebuild the compact app, regenerate the atlas and replay both detailed pilot controls, install the repository's Python and viewer dependencies, then use `bash "$Q/replay.sh"` in the checkout with the same variables and a fresh W. The script also works when repeated captures were already restored. It compares the assembled app and result tables byte for byte. Set CACHE to the private scratch root only when the original historical caches are available. It enables an additional Pages regeneration. The packaged Pages file already embeds the 32 reviewed scans. Research retrieval caches, contemporary web pages, large datasets and GPU assets are excluded. See the area reports for source-specific scripts.

## Which state to inspect

| Folder in QA | Role |
|---|---|
| Root compact groups | First layout, including the phone spacing and label problems |
| final | Corrected compact viewer and intermediate atlas B |
| atlasC | Current atlas, early, grid, reader and routes checks. Use final for the other compact groups |
| book, read | First and corrected standalone page comparisons |
| before, bk, bx | Stale Brooklyn control and intermediate two-area correction |
| meter-bk, meter-bx | Corrected counters on abbreviated paths |
| eastern_pkwy, charlotte_st | Current detailed full sequences |

The raw managed-browser file navigation failure is in pages.log. Browser checks used loopback and offline response fulfillment. Run the scripts from the repository root with fresh output paths. For example, `python scripts/qa_r1al_pages.py "$V" "$Q/final/areas" "$B" "$D/fresh-pages"`, `python scripts/qa_r1al_early.py "$V" "$A" "$D/fresh-early"` and `python scripts/qa_r1al_ground.py "$P/pilot" "$D/fresh-bx" charlotte_st --count`. Retain failed sequences and remeasure if browser, loading order or renderer changes. The [execution report](R1AL_EXECUTION.md) separates software checks from historical and physical-device acceptance.
