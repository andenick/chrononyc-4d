# WS05 — SOTA 3D/4D Reconstruction Pipelines & Paradigm Scoring
## 1. Scoring the 5 Reconstruction Paradigms (1–5 Scale)

| Paradigm | Geom. Acc. | Realism | Sparse-Photo Robust. | Provenance Honesty | Automation | Compute Cost | Borough Scale | Role in ChronoNYC 4D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **P1: Sanborn VLM/SAM2 + Tenement Grammar + Projected Tax Photos** | 4 | 3 | **5** | **5** | 4 | **5** | **5** | **Core Backbone (Tiers 1–3)** |
| **P2: Single-Photo Neural Facade Parsing (`SAM 2` + Parametric Rules)** | 4 | 4 | 4 | 4 | 3 | 4 | 4 | **Hero Intact Street Frontages** |
| **P3: Commercial-Clean 3DGS (`gsplat >=1.5.3` + `WildGaussians`)** | 4 | **5** | 2 | 4 | 4 | 3 | 2 | **Multi-View Newsreel / Intersection Nodes Only** |
| **P4: Historical Aerial `Time-SIFT` (`MicMac` / `ASP`) Stereo DSM** | **5** | 2 | **5** | **5** | 4 | 4 | 4 | **True Metric Roof Heights & Clearance Diffs** |
| **P5: Generative Diffusion / `GaussianCity` Priors** | 1 | 4 | 5 | 1 | 5 | 2 | 2 | **Quarantined (Excluded from Default View)** |

## 2. Verified Engineering Benchmarks
- **Historical Aerial `Time-SIFT` (`MicMac ReSampFid`, Feurer & Vinatier 2018)**: Joint multi-epoch SfM across 1971–2001 analog aerials achieves **`0.64 px` block RMSE** and **`2.1 m` DEM-of-Difference (DoD) accuracy** (vs. `25.0 m` when epochs are processed separately; *p* = `7.8e-13`). **Critical warning**: Never crop fiducial borders prior to `ReSampFid` (cropping degrades fine DEM error from `2.5 m` to `39.1 m`).
- **Hybrid `SAM 2` + Tiled Gemini VLM Sanborn Extraction**: A `4000 × 5000 px` plate tiles into `6 × 7 = 42` (`768×768`) vision patches = **`10,836` input tokens**, costing **`$0.014–$0.040/plate` total** (including 1,500 JSON output tokens across Flash / 3.1 Pro)—retaining full resolution for paste-over slips and 5–6 story Bronx numerals where Lin et al.'s (2023) 10%-downsampled SVM/Mask R-CNN (`story AP = 0.72` on 1–2F) fails.
- **NYC Tenement & Non-Rectilinear Fire-Damage Grammar**: Parameterize **1879 Old-Law tenements** (`25 × 100 ft` lots, pinched dumbbell airshafts, `<=6` stories) and **1901 New-Law tenements** (`50 ft` typical frontages, enforceable `70%` max lot coverage, `16-in` brick party walls, mandatory open courts) alongside deterministic damage transitions (`damaged` boarded/charred window inserts → `ruin` roofless 4-wall brick perimeter shell + interior rubble cone → `vacant_lot` rough ground mesh), tagged `Tier 3` unless backed by stereo DSM or oblique photography.
