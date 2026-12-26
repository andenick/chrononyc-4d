# WS18 — Master Adversarial Review Synthesis, Budget Proof & Sprint 5–10 Sign-Off

## 1. Executive Verdict: `APPROVE_WITH_REVISIONS` (Sprints 5–10 Cleared to Execute with 14 Binding Amendments)
Auditing the Wave 6–10 Hyperplan (`sha256: 4e511ea3...4a8f09e`) against `andenick/chrononyc-4d` (`fc04c02`) confirms that the 6-pillar architecture is sound and preserves `ADR-001`–`ADR-010`, **provided 14 concrete factual, legal, SQL, validator, and R2/VRAM math flaws caught during adversarial review are patched up front**.

## 2. Quantitative Cloudflare R2 (`<= 45 MB`) & GPU VRAM (`< 600 MB` Desktop / `< 250 MB` Mobile) Proof (`RT-11`)
At `40.75°N`, a `~0.60–0.75 km²` pilot zone covers `1,025` (Bronx) to `1,254` (Brooklyn) `256×256` XYZ tiles across `z=17..20` **per era**:
- **Why Naive `z=17..20 × 11 Eras` Fails**: `11,275–13,794` tiles × `12 KB` (`KTX2 ETC1S`) = **`132.1–161.7 MB`** (`220–269 MB` in `WebP q80`) — **2.9×–6.0× over** the `<= 45 MB` R2 budget! Similarly, 12 PBR material sets decoded from `WebP`/`PNG` at `2048²` (`RGBA8` + mipmaps) consume **`766.1 MB` GPU VRAM**, crashing `< 250 MB` mobile Safari.
- **Approved Tiered Budget (Passes Every Constraint)**:

| Subsystem | Cloudflare R2 Payload (Active Pilot) | Desktop GPU VRAM (`2K` PBR) | Mobile GPU VRAM (`1K` PBR) |
| :--- | ---: | ---: | ---: |
| Historical Orthos (`1924, 1951` @ `z=17..18`; `1996` @ `z=17..19`, `KTX2 ETC1S`) | `5.2–6.0 MB` | `18.0 MB` (1 active era) | `12.0 MB` |
| Modern Reference Ortho (`2024` @ `z=17..20`, HTTP 206 frustum-streamed) | `12.3–14.8 MB` (total stored; `~3.5 MB` active) | `26.0 MB` | `14.0 MB` |
| Procedural Streetscape Vector Splatmap + 1-ft Quantized Terrain & Deltas | `2.3–2.6 MB` | `14.0 MB` | `10.0 MB` |
| 12 Historic PBR Material Sets (`ETC1S` Albedo + `UASTC` Normal + Packed `UASTC` ORM) | `7.3 MB` (`1K` base) / `+19.1 MB` (`2K` lazy) | `159.6 MB` (`2048²`) | `39.9 MB` (`1024²`) |
| `4×4` KTX2 Interior Mapping Room Atlas + `PMREM` Sky + PCF Shadow Maps + Pass-1 Depth | `0.9 MB` | `22.4 MB` | `11.0 MB` |
| ~681 LoD2.5 Buildings + 4 Hero LoD3 Landmarks + Instanced Ornaments + Weather (`0.33 MB`) | `3.8 MB` | `28.0 MB` | `26.0 MB` |
| **TOTAL** | **`~23.0 MB` active (`<= 43.2 MB` stored)** | **`~268.0 MB` (`< 600 MB` PASS)** | **`~112.9 MB` (`< 250 MB` PASS)** |

## 3. Summary of All 14 Binding Adversarial Revisions
1. **Validator Fix (`validate_wave6_schemas.py`)**: Keep `findings/` pure for the 5 core Draft 2020-12 schemas and store `WS12_material_swatches.json` & `WS16_iiif_mirrors_manifest.json` in `catalogs/` (plus optional schema extension patch).
2. **Root-Object Schema Compliance (`WS13_buildings_*.json`)**: Emit root `object` instances per `building_architectural_detail.schema.json` (not top-level arrays).
3. **PostGIS `002` Multi-State GiST Exclusion DDL**: Resolve `001`'s single-row `building_uid PRIMARY KEY` bottleneck via `chrononyc_building_hyperdetail_state` (`EXCLUDE USING GIST (building_uid WITH =, valid_range WITH &&)`).
4. **Brooklyn `35` vs. `135 Eastern Parkway` Fix**: Reclassify `35 Eastern Pkwy` (`BBL 3011720001`, Block `1172`, **built `1961`, 6 stories**) out of Art Deco Grammar 4; promote actual **Turner Towers (`135 Eastern Pkwy`, `BBL 3011790047`, Block `1179`, built `1926–27`, 15 stories, Sugarman & Berger)** to showcase Grammar 4.
5. **Bronx P.S. 61 (`1550 Crotona Park East`) Block `2939` Fix**: Add `BBL 2029390045` (`BIN 2009865`, Block `2939`, built `1921`, 5 stories) to Pilot A ingestion and avoid conflating Manhattan's 1913 P.S. 61 (`610 E 12th St`).
6. **Clipped NOAA S3 LiDAR (`< 15 MB`) & Drop IRT Open Portal**: Pull `be_NYC_020.tif` / `be_NYC_030.tif` via HTTP 206 `/vsicurl/`; drop permanent subway portal delta in Blocks `1171–1184` (underground 2-level tunnel opened `1920-10-10`); model `HUD-3954` ranches with full brick-veneer basements.
7. **Tiered Aerial Zoom Caps (`RT-01`)**: Cap `1924`/`1951` at `z=17..18`, `1996` at `z=17..19`, `2024` at `z=17..20`, and transcode `1951` PNGs to `KTX2 ETC1S`.
8. **Remove Princeton Mirror (`RT-04`)**: Exclude Princeton (NJ-only Sanborn plates); use live NYPL IIIF v3 (`api-collections.nypl.org/manifests/{uuid}`) + Wikimedia Commons TIFFs + Allmaps + David Rumsey.
9. **Zero-Weight `OKLab` Luminance-Locked Colorization (`RT-02`)**: Hard-block `ColorMNet` (`CC BY-NC-SA 4.0`); make zero-weight Sanborn-masked `OKLab` chroma transfer primary (`ΔL* = 0`), with `Apache-2.0` `DDColor` optional offline only.
10. **1939 *WPA Guide* & *Brooklyn Daily Eagle* Guardrails (`RT-05`)**: Tag 1939 *New York City Guide* (`Guilds' Committee` copyright) `copyrighted_reference_only` (`feist_facts_only=true`, `export_allowed_public_tiles=false`) pending CCE renewal lookup; never scrape `bklyn.newspapers.com`.
11. **Keep `ADR-019` Amber DORIS Extractor `DISABLED` (`RT-06`)**: Hold offline `REC-0040`/`REC-0041` trait extraction disabled pending written NYC DORIS / Municipal Archives authorization.
12. **NOAA Pre-1912 `SNWD` Snowpack Synthesizer & Preset Fixes (`RT-08`)**: Synthesize pre-1912 snow depth (`SNWD` is missing pre-1912 except `1888-03-12`); correct 1977 blackout preset to **`21:36 EDT`** (`20:37` first strike); render `51 mm` snow on `1941-02-01` and `3.8 mm` rain wetness on `1996-10-20`.
13. **WebGL2 `customProgramCacheKey` + `USE_INSTANCING` + `<=10/16` Packed-`ORM` Samplers (`RT-07`)**: Enforce single-program sharing, `instanceMatrix` world transforms, iOS Safari `16`-sampler compliance, and pilot-switch `#inspector-body` reset.
14. **South Bronx Community Review & Anti-Defamation Gate (`RT-12`)**: Enforce SQL `chk_no_unattributed_arson`, dual `T1–T4`/`C1–C4` provenance HUD + B&W toggle, and pre-launch review with Bronx County Historical Society (`librarian@bronxhistoricalsociety.org`), Hostos, and Banana Kelly.
