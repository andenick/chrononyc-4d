# ChronoNYC 4D — Systematic Reconstruction Policy (v2.0)

**Scope**: Pilot Zone A (South Bronx: Charlotte St / Crotona Park East, Blocks `2965–2978` + `2939/45`) and Pilot Zone B (Brooklyn: Grand Army Plaza / Mount Prospect Ridge / `1–135` Eastern Parkway, Blocks `1171, 1172, 1179, 1183, 1184` + non-tax-lot Grand Army Plaza monuments).

## Why Policy v2.0 Exists
In v1.x (Sprints 5–10), a single global tenement window shader ran unconditionally across every vertical non-scarred triangle above `y = 3.2 m`. That stamped apartment windows onto non-habitable monuments (**Soldiers' & Sailors' Memorial Arch**), **Mount Prospect Reservoir**, **Central Library's blank curved limestone wall**, **1977 hollow ruin shells**, rooftop stair bulkheads, modern glass curtain walls (`1 Grand Army Plaza`), and suburban raised ranches (`Charlotte Gardens`).

Policy v2.0 replaces ad-hoc shader heuristics with a **deterministic, database-backed, per-face reconstruction contract** enforced in PostgreSQL (`sql/003`), Python (`reconstruction_policy.py`), binary `.glb` vertices (`COLOR_1.a`), WebGL2 GLSL (`PbrHistoricalMaterial.ts`), and automated validation (`validate_reconstruction_policy.py`).

---

## The 7-Stage Reconstruction Pipeline

### Stage 1 — Multi-Source Open Data & Archival Harvest
Every building, civic structure, and non-tax-lot monument is enriched from Green-tier open government and cited archival sources only:
1. **NYC DOITT Building Footprints (`5zhs-2jue`)** — exact surveyed polygon vertices, `heightroof`, `cnstrct_yr`, `bin`, `mappluto_bbl` (including non-tax-lot monument `BIN 3347227` for Soldiers' & Sailors' Arch and `BIN 3029665` for Central Library).
2. **NYC DCP MapPLUTO (`64uk-42ks`)** — `bldgclass`, `landuse`, `yearbuilt`, `yearalter1`, `yearalter2`, `numfloors`, `unitsres`, `unitstotal`, `lotfront`, `lotdepth`, `bldgfront`, `bldgdepth`, `ext`, `proxcode`, `lottype`, `histdist`, `landmark`.
3. **NYC LPC Landmarks & Historic Districts (`gpmc-yuvp` & `buis-pvji`)** — designation numbers (`LP-00821`, `LP-01963`), primary/secondary style, materials, architect/builder, report PDF URLs.
4. **NYC DOB Job Application Filings (`ic3t-wcy2`)** — alteration counts, facade/enlargement scopes, post-2000 modernization flags.
5. **Curated Architectural Dossiers (`data/curated/pilot_architectural_dossiers.json`)** — cited scholarly/HABS/LPC/HUD-3954/Real Estate Record facts for signature buildings and plaza monuments.

### Stage 2 — 17-Class Taxonomic Classification & Hard Monument Zero-Window Isolation
Every structure maps to exactly **one** of 17 `structure_category` classes:

| Category | `allow_shader_windows` | `fenestration_style` | Examples |
| :--- | :---: | :---: | :--- |
| `monument_arch` | **false (LOCKED)** | **0 (NONE)** | Soldiers' & Sailors' Memorial Arch (`BIN 3347227`) |
| `monument_fountain` | **false (LOCKED)** | **0 (NONE)** | Bailey Fountain (`1932`) |
| `monument_colonnade` | **false (LOCKED)** | **0 (NONE)** | McKim, Mead & White Columns & Pavilions (`1894–1901`) |
| `infrastructure_reservoir` | **false (LOCKED)** | **0 (NONE)** | Mount Prospect Reservoir & Standpipe Tower (`1856–1940`) |
| `ruin_shell_fire_damaged` | **false (LOCKED)** | **0 (NONE)** | Charlotte St `1977` hollow masonry ruin shells |
| `civic_art_moderne_monumental` | selective per-face | `0` front/plaza, `6` wings | Brooklyn Public Library Central Library (`LP-01963`) |
| `civic_collegiate_gothic` | true | `6` (Civic vertical) | P.S. 61 Francisco Oller (`BIN 2009865`) |
| `civic_neoclassical_temple` | true | `6` (Civic vertical) | 17 Eastern Pkwy — Union Temple of Brooklyn |
| `modern_glass_curtain_wall` | true | `4` (Glass curtain wall) | 1 Grand Army Plaza (Richard Meier & Partners) |
| `art_deco_setback_tower` | true | `1` (Classic pre-war) | 135 Eastern Pkwy — Turner Towers |
| `postwar_brick_coop` | true | `3` (Postwar ribbon) | 35 Eastern Pkwy (`1961`, 6 fl) |
| `elevator_apartment` | true | `1` (Classic pre-war) | 25 Eastern Pkwy (`1925`, 6 fl) |
| `corner_curved_apartment` | true | `1` shaft / `7` storefront | 1500 Boston Rd (`BIN 2010278`) |
| `old_law_tenement` | true | `1` shaft / `7` storefront | Pre-1902 Bronx tenements |
| `new_law_tenement` | true | `1` shaft / `7` storefront | 1902–1940 masonry walk-ups |
| `brownstone_rowhouse` | true | `2` (Brownstone bays) | St. Johns Pl / Underhill Ave rowhouses |
| `ranch_infill_suburban` | true (upper only) | `5` (Suburban sparse) | Charlotte Gardens HUD-3954 raised ranches |

Hard SQL constraint `chk_monument_zero_windows` (in `sql/003`) and Python runtime assertions reject any violation.

### Stage 3 — Spatial Street-vs-Party-Wall Edge Analysis
For every footprint polygon edge, `classify_facade_edges(...)` evaluates neighbor adjacency in ENU meters:
- **`party_wall`** (`distance <= 0.45 m` to adjacent footprint or attached `proxcode` blind side): strictly `fenestration_style = 0`. If the adjacent parcel transitioned to demolished/vacant post-1973, `party_wall_scar = 1.0`.
- **`street_front`** (unobstructed front edge): receives ground-floor retail `fenestration_style = 7` when `has_ground_storefront = true`, plus primary shaft fenestration above.
- **`side_rear`** (courtyard / rear / detached side): receives primary shaft fenestration without retail storefronts.

### Stage 4 — 4-Level Vertical Architectural Decomposition
Every LoD2.5/LoD3 mesh explicitly models four vertical tiers:
1. **Level 0 — Base / Plinth / Storefront (`0..base_h`)**: Cast-iron storefront piers + display glazing (`style=7`), rusticated brownstone/limestone plinth (`style=0`), or full Hudson River red-brick basement + recessed garage bay (`style=0`) for HUD-3954 raised ranches.
2. **Level 1 — Parlor / Ceremonial Entry**: Projecting stone stoops on brownstones, projecting entry porches/steps on ranches, horizontal 3D stone belt courses above plinths, and sculptural monumental entries (e.g., Central Library gilded-bronze portal screen).
3. **Level 2 — Shaft & Setbacks**: Typology-accurate `floor_to_floor_m` and `bay_spacing_m`; stepped upper setbacks & twin turrets for `art_deco_setback_tower` (`135 Eastern Pkwy`) and `civic_neoclassical_temple` (`17 Eastern Pkwy`); 3D projecting white aluminum balcony/floor-slab bands around glass glazing for `modern_glass_curtain_wall` (`1 Grand Army Plaza`).
4. **Level 3 — Crown / Cornice / Roof / Bulkhead**: Overhanging pressed-tin or limestone cornices (`style=0`), pitched asphalt-shingle gable roofs on ranches (`style=0`), flat triangulated roofs (`style=0`), and non-windowed rooftop stair bulkheads (`style=0`).

### Stage 5 — Multi-Material KTX2 PBR Assignment
Each `.glb` embeds multiple named glTF 2.0 primitives (`gltf["materials"][i]["name"]`), mapped directly to **`16` `1024×1024` KTX2 PBR material sets** (ETC1S albedo + UASTC normal + UASTC packed `R=AO, G=Roughness, B=Metalness` ORM): the 12 core `WS12` materials plus `mat_meier_white_enamel_panel`, `mat_curtain_wall_architectural_glass`, `mat_asphalt_shingle_roof`, and `mat_cast_iron_storefront_dark`.

### Stage 6 — Per-Face Shader Fenestration Contract
Every vertex carries `COLOR_1` as `VEC4`:
- `R` = `party_wall_scar_mask` (`0..1`)
- `G` = `(color_epistemic_tier - 1) / 3.0`
- `B` = `soot_intensity` (`0..1`)
- `A` = `fenestration_style / 10.0` (`0.0` = strictly opaque masonry/metal/roof; `0.1..0.7` = Styles `1..7`)

`PbrHistoricalMaterial.ts` keeps **one single compiled WebGL program** (`chrononyc_pbr_v3_F7_M1`) and **`8/16` fragment samplers**, gating `sampleChronoFenestration(...)` strictly on:
`uAllowWindows > 0.5 && faceWinStyle >= 0.5 && isRoof < 0.5 && partyScar < 0.35`.

### Stage 7 — Automated Compliance Gate (Rules P1–P4)
Enforced by `scripts/validate_reconstruction_policy.py --strict` on every compiled `.glb` and PostGIS table:
- **Rule P1**: Zero vertices with `COLOR_1.a > 0` on ANY `monument_*`, `infrastructure_reservoir`, or `ruin_shell_fire_damaged` `.glb`.
- **Rule P2**: `100%` of showcase buildings & monuments carry valid dossiers (`policy_compliant = true`); PostGIS `chk_monument_zero_windows` rejects violations.
- **Rule P3**: Soldiers' & Sailors' Arch centroid within `<= 3 m` of surveyed `BIN 3347227` (`-73.969905, 40.672996`); Central Library within `<= 5 m` of surveyed `BIN 3029665` (`-73.968090, 40.672141`).
- **Rule P4**: `r2_dist` total `<= 45 MB`, active pilot + shared `<= 25 MB`, `0` files `> 10 MB`.
