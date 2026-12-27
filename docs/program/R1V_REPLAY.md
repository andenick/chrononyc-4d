# Replay the private transit investigation

Open **ChronoNYC-R1V-Transit.html** in a browser with JavaScript. It is a self-contained, resized research edition. Select each neighborhood. The full aerial button reveals the complete comparison image. The divider and date buttons still work. In the two pilots, compare terrain only, hypothetical rails and changed pixels. The last view isolates the faint changes. The 1924 terrain examples are rendered with simulated light and color. The primary map stack uses archival images. No simulated tracks are drawn on those references.

If local file execution is restricted, use a fresh unsynced directory containing only the HTML. Run `python -m http.server 8791 --bind 127.0.0.1` there and open `http://127.0.0.1:8791/ChronoNYC-R1V-Transit.html`. Stop the server after review. The offline Chromium test uses in-memory HTML, not a mobile file manager or a hosted portal.

## Viewer and source

Verify the SHA256SUMS file and each archive's internal checksums. Extract the four archives into adjacent private directories named `Evidence`, `Compact`, `Pilot` and `Frames` with the HTML beside them. Compact is byte-identical to the R1U compact archive. Do not extract Pilot into Compact. To try the four-area comparison directly, serve Compact on loopback and visit `/?review=charlotte_st&sight=1&grade=1`. To try the two full pilots copy the `review` and `tilesets` trees from Compact into a new directory, overlay the contents of `Pilot/viewer`, then serve only that directory. Optional 2K materials are excluded. Select a 1924 preset to enable the Class C demonstration.

Use an existing clean clone containing `27dca5b9078bd0c0ea1ed452257642d34da7f6be`. Set `A` to the absolute path containing those extracted folders. Set `O` to a new external output path. Work in a disposable checkout. No remote or credential is necessary.

```sh
bundle="$A/Evidence/ChronoNYC-R1V.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
```

Compare both IDs with `Evidence/QA/restore.log`. Use the project Python environment, locked viewer dependencies, Playwright and Chromium. Use the project PostGIS fixture and KTX tools for the complete gates. Build and check with the same versions for byte equality.

```sh
export PYTHONPATH=src
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
python scripts/qa_r1v_book.py "$O/Transit.html" "$O/qa/book"
python scripts/qa_r1v_rails.py "$O/stage" "$O/probe"
cmp "$O/probe/report.json" research/r1/twentysecond/trial/c.json
python scripts/qa_r1v_state.py "$O/full" "$O/qa/state" --strict
python scripts/qa_r1t_grid.py "$O/pack" "$O/terrain" d
python -m pytest -q research/r1/twentysecond/verification/test_rail.py
bash "$A/Evidence/QA/gates.sh"
```

The full pilot walk used `PYTHONPATH=scripts:src python "$A/Evidence/QA/pilot.py" "$O/full" "$O/qa/pilots"` with locally generated 2K textures. Without them, run `scripts/qa_viewer.py` against the loopback URL without `--check-2k`. Do not enable external asset loads. No GPU or cold storage execution is part of this test.

## Audit trail

- `Evidence/QA/{candidate,review,disposition}.json` bind the build, receipts and holds. `QA/book` is the initial comparison, `QA/book-b` the corrected version. `QA/state-a`, `state-c` and `state-d` show legacy, guarded and final behavior. `QA/pilots-d` is the final walkthrough. `QA/coverage` is the R1T–V index, not an acceptance register.
- `Frames/frames` stores the unique lossless results by digest. `Frames/trials` supplies the three row indexes. `Frames/maps` has the pinned survey crops and research prints. The [prior study](R1U_REPLAY.md) describes original sheet acquisition and projection. `Frames/terrain` contains the compact viewer captures. Read [the geometry report](R1V_VALIDATION.md) for the independent controls. Pixel counts are specific to this view, resolution and software renderer.
- Use `2dfee6e` for the uncorrected rail probe, `de5e5ce` for the comparison guard, `4130666` after endpoint clipping and `6b54bb1` for the final pilot controls. Rerun the compiled probe with the corresponding source in a fresh directory each time. `--prior` compares B to A in the original separate frame directories. C intentionally differs from B at one endpoint. Use `scripts/r1v_pairs.py` for the three-way test. The initial 38-pair run predates the 64% split.
- [Pilot](R1V_PILOTS.md) and [atlas](R1V_ATLAS.md) receipts describe reference scans and the private caches needed for source replay. External archives, OCR inputs and modern transit extracts are not redistributed. A receipt without an inspected image does not establish geometry. R1 remains open.
