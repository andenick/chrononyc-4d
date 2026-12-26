# WS07 — Historical Photo Geocoding, 6-DoF Pose Funnel & HITL Alignment
## 1. Six-Stage Cross-Era Localization Funnel & 500-Photo Bronx Yield Model
1. **Stage 1 — VLM Sign, Address, Street-Furniture & Car-Era Extraction**: Gemini VLM extracts house numbers, store awnings, street signs, and vehicle year bounds, cross-checked against historical street gazetteers (`nyc-historical-streets` / `MapPLUTO` / `REC-0048`).
2. **Stage 2 — BBL Frontage-Normal Prior**: For `REC-0040` / `REC-0041` tax photos, initialize camera `12–16 m` off the parcel curb line along the street centerline normal at `1.55 m` eye height.
3. **Stage 3 — Crop-Safe Intrinsics (`PerspectiveFields` → `GeoCalib`)**: Run `jinlinyi/PerspectiveFields` (MIT) first to recover off-center crop principal point `[cx, cy]` (**40% pitch error reduction** on cropped prints), then refine radial distortion `k1, k2` and gravity roll/pitch with `cvg/GeoCalib`.
4. **Stage 4 — Dual-Path Cross-Era Matching**:
   - *Surviving perimeter anchors (e.g., P.S. 61, Crotona Park East, Eastern Pkwy)*: `ALIKED + LightGlue` via `HLoc`.
   - *Demolished tenement blocks*: **`RoMa` (DINOv2 dense matcher)** matching historical B&W photos directly against **synthetic 3D clay/ambient-occlusion renders** of the Sanborn+aerial DSM massing!
5. **Stage 5 — `pycolmap` PnP + LO-RANSAC + Temporal Decay Constraint**: Enforce monotonic structural state ordering (`intact <= damaged <= ruin <= vacant_lot <= rebuilt`) to tighten fuzzy `"c. 1975"` dates.
6. **Stage 6 — `<= 3.5-Min` Browser HITL Alignment UI**: Lightweight TypeScript 2-vanishing-point (`fSpy` math) + 4-corner 2D-to-3D click solver.

- **Expected Yield on 500 Mixed Bronx Photos**: ~`85%` parcel-geocoded automatically (Stages 1–2); ~`35–45%` lock metric 6-DoF automatically (`reproj_rmse < 2.5 px`, `inliers >= 25`) on surviving edges/tax normals; remaining `55–65%` enter the pre-positioned HITL UI (`~15–18` human hours total for 300 HITL frames).
- **6 Failure-Mode Flags**: `OFF_CENTER_CROP_SHIFT`, `ZERO_SURVIVING_ANCHORS`, `REPEATED_TENEMENT_SYMMETRY_ALIAS`, `INTERLACED_LASERDISC_BLUR`, `BBL_LOT_MERGER_MISMATCH`, `EXTREME_WIDE_OR_TELEPHOTO_FOV`. *(Two schema-valid illustrative `OrientedHistoricalPhoto` records are provided in `WS08_sample_entities.json`.)*
