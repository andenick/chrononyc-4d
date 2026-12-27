# Replay the private four-area atlas

**R1 open · private local review only.** Keep files outside sync folders. No uploads, publishing or outreach. For a quick look open the Fieldbook PDF. The ZIP files serve different purposes.

- **Explore** contains one self-contained HTML document. Extract it, enter the folder and run `python -m http.server 8791 --bind 127.0.0.1`. On that machine use `http://127.0.0.1:8791/Explore.html?reader=1#charlotte_st`. Switch areas from the top menu. WebGL 2 users can choose the full comparison. Stop with Ctrl+C. Direct opening from disk depends on browser policy and was blocked on the test VM.
- **Compact** contains a local web root with 63 app files. Use the same command from that folder and visit `http://127.0.0.1:8791/?review=astoria_33_31&reader=1`. Omit the reader parameter for the 3D comparison. Historical plates and other areas load on demand.
- **Pilot** extends Compact for the original detailed Bronx and Brooklyn views. Copy only Compact’s review and tilesets folders to a fresh directory, then copy the contents of Pilot/viewer over them, replacing duplicates. Serve that directory and open the root URL. The optional 2K tier is excluded.
- **Evidence** contains the incremental Git bundle, reports, records, build and review hashes, comparison images, loopback logs and a rebuild script. In QA/a/reader and QA/b/reader compare filenames ending in raster-expected, raster and lines in that order. These JPEG copies aid review. The PNG digests refer to the original browser captures before JPEG encoding. QA/b/stability.json records a further run. QA/candidate.json, QA/review.json and QA/disposition.json link the four-area app inventories, observations and open decision. See [scope and limits](R1O_EXECUTION.md).

## Restore the source and reproduce the build

Check the supplied SHA256SUMS for the downloads, then each extracted folder. Set A to the absolute parent of the extracted Explore, Compact, Pilot and Evidence folders. Set O to a new absolute output directory outside the checkout. From a disposable clone with base 27dca5b9078bd0c0ea1ed452257642d34da7f6be present, use the project Python environment and viewer dependencies from the lockfile. The incremental bundle includes all local branch changes after that base.

```bash
git bundle verify "$A/Evidence/ChronoNYC-R1O.bundle"
git fetch "$A/Evidence/ChronoNYC-R1O.bundle" refs/heads/p2-gpu-vault-pipeline
git switch --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree}
A="$A" O="$O" bash "$A/Evidence/QA/rebuild.sh"
```

Compare the Git outputs with QA/restore.log. The rebuild uses the retained R1N scene, the unchanged 1907 JPEG, the other audited scene assets and the two recompiled viewers. This tests reproducibility from staged inputs. For earlier source extraction see [R1N](R1N_REPLAY.md). QA/pins.txt contains the expected archive digests. Use a trusted copy of those pins.

```bash
export PYTHONPATH=src
python scripts/qa_r1o_reader.py "$O/pack" "$O/coded" "$O/reader"
python scripts/qa_r1o_inputs.py "$O" "$O/inputs"
python scripts/qa_r1o_inputs.py "$O" "$O/inputs" --measure
python scripts/qa_r1n_portable.py "$O/pack" "$O/standalone" "$O/site" "$O/portable"
python scripts/r1o_delivery.py serve "$O/coded" --port 8791 --pin 604ea07c91abf20c72d450930cac10bec4f39326d9b5f4739bd2434d338224d7
```

Playwright needs the chromium executable on PATH and local sockets. The last command runs until stopped. Use the Compact route. The archive server validates the manifest at startup and rechecks the requested body before serving. For full use "$O/full" and the full digest from QA/pins.txt. Loopback is for trusted local use. It has no account login or portal. For original pilot QA serve the full viewer and run `python scripts/qa_viewer.py --url http://127.0.0.1:8791/ --screenshots "$O/pilots"` in another shell. The optional 2K test used a separate development tree containing the desktop pack.

[Storage tests](R1O_STORAGE.md), [pilot controls](R1O_PILOTS.md) and [bank and courtyard evidence](R1O_ATLAS.md) describe independent checks and upstream sources. Historical and public acceptance remain withheld.
