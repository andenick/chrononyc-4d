# Mobile 3D handoff · R1AP

**R1 remains open, 0 of 6 rounds accepted.** This test covers rendering and interaction. It does not establish historical accuracy, complete source coverage, community consent or a public release. Keep public Pages and R2 on hold. No Drive uploads, archive invitations or GPU runs were part of this handoff.

## On a phone

Use the owner-only Site with the ChatGPT account that owns it. From either detailed pilot, tap **All four areas · Compare**. Choose an area and **3D**, drag with one finger to orbit, pinch to zoom, then tap **Fit**. Every area change returns to Plan. Tap **3D** again. The ChronoNYC wordmark returns to the pilot viewer.

| Area | Path relative to the private Site | Model |
| --- | --- | --- |
| Charlotte Street, Bronx | `/?review=charlotte_st` | Building volumes and landmark study |
| Eastern Parkway, Brooklyn | `/?review=eastern_pkwy` | Building volumes and landmark studies |
| Union Square, Manhattan | `/?review=union_square` | Building volumes |
| 33rd Street and 31st Avenue, Queens | `/?review=astoria_33_31` | Building volumes |

The full pilot renderer covers `?pilot=charlotte_st` and `?pilot=eastern_pkwy`. The comparison viewer starts with the 1924 aerial and records dated 2026-12-26. The caption distinguishes both dates. Modern shapes over an earlier image cannot establish which buildings were present then. Gaps do not establish vacancy.

## What was checked

* The owner-only URL reached the ChronoNYC sign-in prompt in a clean Pixel 5 browser profile. No owner credentials were supplied. An authenticated phone session, Safari, actual phone GPU limits and the hosted asset delivery path after login remain unverified.
* All 452 files in the local test build matched the published version 1 source by SHA-256 and the [R1AP pilot manifest](../../research/r1/fortysecond/verification.json) under `builds.pilot`. The private Site has its own source repository. Its deployment also includes the hosting manifest.
* Chromium 156 with touch emulation and SwiftShader, 390 × 844 and 360 × 800 CSS pixels, DPR 2. Both runs entered from the Brooklyn pilot. All eight area/size pairs passed with no console errors, page exceptions or HTTP error responses. Visually inspected each initial 3D view. A one-finger drag changed camera orientation, a two-finger spread increased projection scale by 2.194× and Fit restored the initial scale. Each action also changed the rendered pixels. [Results](../../research/r1/fortysecond/mobile-3d.json) include mean absolute RGB differences for the central scene and a separate count of curated landmark meshes. That count excludes ordinary extruded buildings.
* Research 22/22, Wave 6 schemas 5/5 and findings 11/11, policy 279 tiles and 5 protected structures with zero violations. Active 14.68 MB, total 19.01 MB. Pytest passed 428 tests with one dependency deprecation warning. TypeScript and the Vite review build passed with a chunk-size warning.

## Reproduce and continue

Continue from a fresh checkout of `origin/p2-gpu-vault-pipeline`. This public source snapshot excludes private review materials and their history. Do not push the earlier private branch history or publish the local review screenshots. Main remains separate. Preserve `[skip ci]` in commits.

Serve the verified private Site source's static `dist` directory on loopback. Alternatively restore the two private R1AL base ZIPs and R1AO Update with [these instructions](R1AO_REPLAY.md), then build the pilot bundle from this checkout. With viewer dependencies installed and the restored pilot in `$BASE/pilot`, use a new directory outside the source and any synced folder for `$OUT`.

```bash
set -eu
: "${BASE:?restored apps directory}" "${OUT:?new absolute output directory}"
mkdir "$OUT"
(
  cd viewer
  ./node_modules/.bin/tsc --noEmit
  VITE_ROOF_STUDY=1 node --input-type=module -e 'import {build} from "vite";await build({mode:"review",build:{outDir:process.argv[1],copyPublicDir:false}})' "$OUT"
  cp public/assets/maplibre-gl-worker.mjs "$OUT/assets/"
)
cp -a "$BASE/pilot"/{data,terrain,basis,review,tilesets,orthos,materials_ktx2_1k,labs,maps,roof.html} "$OUT/"
python -m http.server 8162 --bind 127.0.0.1 --directory "$OUT"
```

In a separate terminal with Pillow, Playwright and Chromium available, run `python scripts/qa_mobile_four_areas.py http://127.0.0.1:8162 /path/to/private-qa`. Keep the 32 screenshots local. Stop the loopback server after testing.

For the next review, check the owner session on physical Android and iOS and compare the displayed years against dated evidence before accepting any reconstruction. The [open questions](../../research/r1/fortysecond/priorities.csv), [pilot findings](R1AP_PILOTS.md), [Manhattan](R1AP_MANHATTAN.md), [Queens](R1AP_QUEENS.md) and [map review](R1AP_REVIEW_MAP.md) record remaining work. Keep the South Bronx review and [GPU and vault work](../HAMTARO_GPU_HANDOFF.md) separate.
