# WS02 — Full Open-Source Repository & Toolchain Audit (35+ Repos)
## 1. Executive Audit Takeaways (Verified 2026-12-26)
- **Merged / Moved / Stale Repo Corrections**:
  1. **`colmap/glomap`** was **archived March 9, 2026** and merged directly into **`colmap/colmap` (`4.2.1`, `2026-09-29`)** as COLMAP's `"global"` mapper.
  2. **`veichta/GeoCalib`** moved to **`cvg/GeoCalib`** (Apache-2.0 code, CC BY 4.0 weights) and assumes a centered principal point—pair with **`jinlinyi/PerspectiveFields`** (MIT) to recover `[cx, cy]` on cropped historical prints.
  3. **`IGNF/micmac`** is 404; canonical repo is **`micmacIGN/micmac`** (`v1.2.0` `2026-06-10`, **CeCILL-B** license).
  4. **`nerlfield/wild-gaussian-splatting`** does not exist as canonical; verified active repo is **`jkulhanek/wild-gaussians`** (MIT, CTU/ETH Zurich; swap its rasterizer submodule to Apache-2.0 `gsplat`).
  5. **`nerfstudio==1.1.5`** pins `gsplat==1.4.0` (predates RTX 5090 Blackwell `sm_120`); install standalone **`nerfstudio-project/gsplat >= 1.5.3`** (Apache-2.0) built against `cu128`.
- **Code vs. Pretrained Weights Firewall**:
  - **Commercial-Clean Green Stack**: `COLMAP 4.2.1` (BSD-3) + `HLoc` (Apache-2.0) + `LightGlue` with **`ALIKED` (BSD-3) or `DISK` (Apache-2.0)** + `RoMa` (MIT + DINOv2 Apache-2.0) + `PerspectiveFields` (MIT) + `GeoCalib` (Apache-2.0 / CC BY 4.0) + `SAM 2` / `SamGeo` (Apache-2.0 / MIT) + `ASP 3.7.0` (Apache-2.0) + `MicMac 1.2.0` (CeCILL-B) + `gsplat >=1.5.3` (Apache-2.0) + `nianticlabs/spz` (MIT) + `Allmaps` (MIT/CC0) + `3DCityDB v5.2.0` (Apache-2.0) + `3d-tiles-tools` (Apache-2.0) + `3DTilesRendererJS 0.5.5` (Apache-2.0) + `Spark.js 2.0` (MIT) + `CesiumJS 1.148.1` (Apache-2.0) + `PMTiles`/`tippecanoe` (BSD).
  - **Quarantined Non-Commercial / Copyleft**: `LightGlue` **`SuperPoint` weights** (NC), `DUSt3R` & `MASt3R` (`CC BY-NC-SA 4.0`), `Splatt3R` (`CC BY-NC 4.0`), `VGGT` (Custom NC license, ~50% NC training sets), `graphdeco-inria/gaussian-splatting` & `hbb1/2d-gaussian-splatting` (Inria/MPII NC), and `mfbonfigli/gotiler` (**AGPL-3.0**—safe strictly as an offline local CLI emitter on `hamtaro`).
