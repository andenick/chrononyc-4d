# WS14 — `MeshStandardMaterial.onBeforeCompile`, Interior Mapping, `002` DDL Critique & Incremental Recompiler

## 1. `TilesViewport.ts` (`three@0.188` + `3d-tiles-renderer@0.5.5`) PBR & Instancing Architecture (`RT-07`)
Direct audit of `viewer/src/scene/TilesViewport.ts` (`fc04c02`) identified four engineering requirements when replacing `createProjectiveBuildingMaterial` (`THREE.ShaderMaterial`) with `THREE.MeshStandardMaterial`:

1. **Zero-Stall Program Sharing (`customProgramCacheKey`)**:
   - Three.js defaults `customProgramCacheKey()` to `onBeforeCompile.toString()`. Creating per-tile closures across `183+91` streamed `.glb` tiles forces duplicate WebGL shader compilations (`200–800 ms` main-thread freeze).
   - **Rule**: Define a single module-level `onBeforeCompile` function and explicit `material.customProgramCacheKey = () => "chrononyc_pbr_v2_I1_P1"`. Pass all per-building attributes (`epistemic_tier`, `color_tier`, `soot_intensity`, `boardup_ratio`, `patina_age_years`, `vacancy_weight`) via vertex attributes (`_CHRONO_META`) or shared uniform buffers so **all streamed buildings share 1 compiled `WebGLProgram`**.
2. **`EXT_mesh_gpu_instancing` World-Space Transform Fix**:
   - In `onBeforeCompile`, `modelMatrix` alone omits `instanceMatrix`, breaking world-space historical photo projection (`uHistProj * uHistView * vec4(vWorldPos, 1.0)`) and upward-normal snow accumulation on instanced stoops, cornices, fire escapes, and trees:
     ```glsl
     vec4 chronoLocalPos = vec4( transformed, 1.0 );
     vec3 chronoLocalNormal = objectNormal;
     #ifdef USE_INSTANCING
       chronoLocalPos = instanceMatrix * chronoLocalPos;
       chronoLocalNormal = mat3( instanceMatrix ) * chronoLocalNormal;
     #endif
     vWorldPos = ( modelMatrix * chronoLocalPos ).xyz;
     vWorldNormal = normalize( mat3( modelMatrix ) * chronoLocalNormal );
     ```
   - Pass-1 historical depth occlusion (`this.depthOverrideMat`) must also swap or wrap `InstancedMesh` draws so instanced fire escapes/trees write depth accurately.
3. **WebGL2 iOS Safari `16`-Sampler Budget Enforcement**:
   - Mobile WebGL2 guarantees only `MAX_TEXTURE_IMAGE_UNITS = 16` in fragment shaders:
     `map` (`1`) + `normalMap` (`1`) + packed `ORM` shared across `aoMap`/`roughnessMap`/`metalnessMap` (`1`) + `envMap` PMREM (`1`) + `directionalShadowMap` (`1–2`) + `uHistPhotoTex` (`1`) + `uHistDepthTex` (`1`) + `uInteriorAtlasTex` (`1`) = **`9–10` samplers (`<= 16` PASS)**. Never attach terrain splatmaps to building materials.
4. **Tangent-Space Unit-Cube Parallax Interior Mapping + Lifecycle Cleanup**:
   - Pre-scale tangent-space view ray `rayDir` by room grid `(w, h, d)` so window pixels perform a branchless unit-cube slab test (`vec3 t = (step(0.0, rayDir) - uvRoom) / rayDir; float tHit = min(min(t.x, t.y), t.z);`) costing **`~20 ALU` ops + `1` `4×4` `KTX2` room-atlas fetch** (`0` interior triangles), modulated at night by census-tract occupancy `(1.0 - vacancy_rate) * (1.0 - is_ruin)`.
   - Hook `tilesRenderer.addEventListener("dispose-model", ...)` to dispose cloned materials/geometries, and reset `this.selectedUid = null` + clear `#inspector-body` on `loadPilot()` (fixing the Sprint 4 UI carryover bug).

## 2. Adversarial DDL Critique of `sql/001` & Delivered `sql/002` Patch
- **Bug Caught in `001_chrononyc_4d_lineage_edtf.sql`**: `chrononyc_building_state` declares `building_uid TEXT PRIMARY KEY`, making it impossible for a single immutable `building_uid` (e.g., `bldg_bx_b2966_2010278`) to hold multiple temporal states (`1933–1972 intact`, `1973–1985 party-wall scar`, `1986–2026 rehabilitated`) without minting fake UIDs.
- **Solution Delivered (`sql/002_chrononyc_4d_hyperdetail_seasonal.sql`)**: Keeps `001` intact (`13/13` existing tests pass) and adds `chrononyc_building_hyperdetail_state` with `state_pk BIGSERIAL PRIMARY KEY`, `UNIQUE (building_uid, state_id)`, **`EXCLUDE USING GIST (building_uid WITH =, valid_range WITH &&)`** (preventing overlapping date ranges on the same `building_uid`), `chk_hyper_bounded_valid_range`, `chk_hyper_public_export_firewall`, `chrononyc_historic_address_crosswalk`, `chrononyc_archival_claim` (with regex `chk_no_unattributed_arson`), `chrononyc_weather_daily`, `chrononyc_tile_rebuild_queue`, and `v_chrononyc_detail_readiness_score`.

## 3. Validator Bug Caught in `scripts/validate_wave6_schemas.py`
`infer_schema_for_file()` in `scripts/validate_wave6_schemas.py` returns `None` for `WS12_material_swatches.json` and `WS16_iiif_mirrors_manifest.json`, causing `--strict --check-findings` to abort with `Unrecognized Wave 6 JSON filename`. Keep `research/wave6_hyperplan/findings/` scoped strictly to the 5 core schemas and store catalog JSONs in `research/wave6_hyperplan/catalogs/` (or apply `patches/validate_wave6_schemas_catalog_support.patch`).
