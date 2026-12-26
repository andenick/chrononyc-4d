# WS06 — 4D Web Rendering, Streaming Standards & Shader Architecture
## 1. Scoring the 4 Rendering Engines (1–5 Scale)

| Engine Stack | 4D Filtering | 3D Tiles / Splats | Custom Photo Shaders | Geo Precision | Mobile FPS | OSS Freedom | Dev Velocity | Total / 35 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Three.js + `3DTilesRendererJS 0.5.5` + `Spark.js 2.0`** | **5** | **5** | **5** | 4 | **5** | **5** | 4 | **33 / 35 (Primary)** |
| **CesiumJS `1.148.1`** | 4 | **5** | 3 | **5** | 4 | **5** | **5** | **31 / 35 (Globe Co-Target)** |
| **MapLibre GL JS + Deck.gl (`Tile3DLayer`)** | 4 | 3 | 2 | 4 | **5** | **5** | **5** | **28 / 35 (2D PMTiles Minimap)** |
| **Unreal Engine 5 + Cesium for Unreal `2.32`** | 4 | 4 | **5** | **5** | 1 | 3 | 3 | **25 / 35 (Documentary Offline Render)** |

## 2. Temporal Tiling, Shaders & Hard Frame Budgets
- **Refinement of `H2`**: Khronos released the `KHR_gaussian_splatting` RC on `2026-02-03`, and `CesiumJS 1.148.1` supports 3D Tiles 1.1, 2.0 (Tech Preview), and `KHR_gaussian_splatting` + `SPZ`. Because open-source 3D Tiles 2.0 emitters remain incomplete outside Cesium ion, lock **OGC 3D Tiles 1.1 (Hybrid Static Spine + Per-Era Delta Tilesets + `EXT_structural_metadata`) + `gotiler` (`KHR_gaussian_splatting`/`SPZ`) + `PMTiles`**. *(Note: in CesiumJS `1.140+`, `EXT_structural_metadata` `UINT` properties no longer implicitly cast to `int` in GLSL.)*
- **Two-Pass Depth-Occluded Projective Photo Shader ("Step Inside the Photo")**:
  1. Render scene depth from historical pose `(V_hist, P_hist)` into offscreen `histDepthTex`.
  2. In main fragment shader, compute `clip = P_hist * V_hist * vec4(P_world, 1.0)`, `ndc = clip.xyz / clip.w`, `uv = 0.5 * ndc.xy + 0.5`, and WebGL2 depth `z_frag = 0.5 * ndc.z + 0.5` (omit `0.5*z+0.5` in WebGPU `[0,1]` clip space!). Project archival texture **only when** `z_frag <= texture(histDepthTex, uv).r + bias` and `dot(N_world, -histFwd) > 0.15`—preventing facade bleed onto rear buildings.
- **Concrete Browser Budgets (60 FPS Desktop / 30 FPS Mobile)**:
  - **Textures**: Mandatory **glTF KTX2 (`BasisU`)**—`ETC1S` (`0.5 B/px`, **8× VRAM reduction**) for albedo/AO, `UASTC` (`1.0 B/px`, **4× VRAM reduction**) for normals (`17 MB` vs. `90 MB` uncompressed RGBA8 per four `2048²` maps).
  - **Splats**: `.spz` (~10× smaller than `.ply`) paged via `Spark 2.0` 64K-splat chunks; cap active splats at **`<= 750K` mobile / `<= 2.5M` desktop** and batched mesh draw calls at **`< 250`**.
