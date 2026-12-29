# ChronoNYC 4D · From two pilots to a city atlas

**[Citywide hyperplan and research grid](../program/CITYWIDE_HYPERPLAN.md)** extends the four-area program to every borough. All rounds remain open.

The [four-area program](../program/PROGRAM.md) supersedes this foundation plan for sequencing and acceptance.

**Original study decision**
Start with the four buildings around 33rd Street and 31st Avenue in Astoria and two contrasting scenes in Union Square. Build the park's 1930s changes and the Astoria street's recent changes as separate test cases for historical reconstruction. Keep the four-area experience private until evidence, rights, performance and community review pass together.

**What you can inspect now**
The new Field Atlas contains shaded building volumes, street and park geometry, historical footprint records and an evidence catalog. It works from a single local HTML document. It deliberately omits inferred windows, historic facades, live closures and unrestricted imagery. The original WebGL viewer still runs Charlotte Street and Eastern Parkway. A searchable study in the atlas has a lower evidentiary bar than a dated state in the 4D viewer.

## 1 · What the new areas contain

The December 26, 2026 survey used two working rectangles. Manhattan spans approximately 500 by 570 metres around Parks property M089. Queens spans approximately 485 by 535 metres around the shared point of four street segments. Coordinates are longitude, latitude in WGS84. Zoom out to read a district or search a BIN to inspect one structure.

| Inventory | Union Square | Astoria, 33rd St × 31st Ave |
|---|---:|---:|
| Anchor | -73.990412, 40.735834 | -73.921881, 40.763583 |
| Current building records with roof height | 280 | 754 |
| Distinct billing lots on those records | 260 | 666 |
| Buildings matched to a sampled PLUTO address | 240 | 702 |
| Unambiguous style matches | 120 | 0 |
| Current records missing a construction year | 2 | 6 |
| Prior footprints, all dates combined | 24 | 45 |
| Parks monument records | 9 | 0 |
| 2015 street tree rows | 249 | 340 |
| 2024 MTA entrance references | 12 | 0 |
| Private map features including multipart shapes | 467 | 840 |
| Observations replayed in the local database | 455 | 840 |

**How to read the gaps.** A zero means this query returned zero records. It cannot establish that an object never existed. The 92 missing PLUTO address matches warrant a second lookup by distinct billing BBL outside the coordinate filter. Separate the 2026 reference snapshot from the actual survey vintage, construction, demolition, occupancy, change of use and relocation dates.

### Astoria · build the crossing first

Use BIN search to open these nearest candidate footprints. The approximate distances measure the shortest plan distance from the crossing to an edge. PLUTO addresses belong to lots. Check the doorway before associating an address with a facade.

| Search | BIN | Billing BBL | Distance | Recorded year | Roof above grade |
|---|---|---|---:|---:|---:|
| 33-01 31 Avenue | 4009053 | 4006250108 | 16 m | 1900 | 7.71 m |
| 31-04 33 Street | 4008438 | 4006140046 | 16 m | 1928 | 12.26 m |
| 33-02 31 Avenue | 4008898 | 4006230038 | 16 m | 1924 | 10.86 m |
| 30-94 33 Street | 4430932 | 4006160072 | 19 m | 1910 | 11.60 m |

1. **Survey the block faces.** Keep Queens hyphens, address direction, parity, alias dates and storefront entrances. Match the four street segments in the casebook. Identify corner returns, blind sides and shared walls before generating retail bays. Treat the rows of small rear structures as separate objects until their use is verified.
2. **Test the 1927 view.** The NYPL record 1070-E7 identifies this crossing. It is a citation-only lead. Compare permitted 1924 and 1951 aerial control points, block dimensions and an independent directory or atlas before associating a church, camera or prewar facade. Keep the 31st Street elevated alignment separate.
3. **Separate three modern states.** Survey the pre-project street, the recorded 2024 Open Street sections and the 2025 physical changes. Use separate layers for pavement, planters, barriers, movable furniture and calendar events. One 2024 approval cannot predict the 2026 schedule. An unknown session is hidden.
4. **Exit test.** Inspect the four BINs from both map and scene. Require address evidence, matched party walls, approved or explicitly unknown facade material and a comparison at the same camera before and after a documented change. Verify that a weekday and a confirmed event can share geometry while differing only in temporary objects.

### Union Square · build the ground before the skyline

1. **Park, grade and circulation.** Separate M089, the historic site, roads, pedestrian plazas, subway entries, access paths and building lots. Collect an elevation section across the concourse and north end before fitting historical terrain. Keep 1924 and post-regrade surfaces separately addressable. Show an uncertainty mask wherever the grade change is unsupported.
2. **Monuments.** Start with Washington, Lincoln, Lafayette, the fountain and the flagstaff. Store a single object identity and multiple placement intervals. Use the NPS nomination and a dated plan or view for each move. Validate distinct pre- and post-reconstruction positions. Leave the uncertain interval blank. Every statue, plinth and non-habitable element has zero window channels.
3. **Perimeter architecture.** Start with the Century Building (LP-01539, BIN 1016130), Union Square Savings Bank (LP-01945, BIN 1017788) and Tammany Hall (LP-02490, BIN 1017839). Verify the facade under review against the designation report. At the Bank of the Metropolis lot 1008440017 the city reports two records with heights of 17.53 and 60.71 m. Keep them distinct. Resolve roof additions with dated permits and aerials.
4. **Public life.** Treat the Greenmarket as an independently scheduled event after its documented origin. Separate market layout, storage and vehicles from fixed structures. Do not persist recognizable people, vendor details or invented crowd densities. Use the dated market brief in the historical casebook.
5. **Exit test.** Walk the park perimeter and compare a 1924 anchor, the 1931–36 uncertainty band and a modern view. Current subway entries cannot leak into early scenes. Picking each moved object must show its evidence and date uncertainty. Verify terrain clearance and projected positions separately from material accuracy.

## 2 · Source to scene

The source register covers 116 records. **38** were measured in both windows, **25** are metadata checks including two data dictionaries, **36** are item-level or image-sampling records, **2** are collections and **15** are further leads. Individual records can represent different vintages of the same collection. Search by provider, record ID, topic, neighborhood or rights status. Original endpoint terms and item restrictions control reuse.

| Input family | First sources | Extraction and review rule | Consumer |
|---|---|---|---|
| Shape and age | 5zhs-2jue, ipkp-snf6, DA_WISE | Full geometry with holes. Preserve unknown years and conflicts. Roof height is relative to ground | Building state, collision, visibility |
| Lot, address and lineage | 64uk-42ks, qt5r-nqxp, uf93-f8nk, finance and ACRIS | Separate billing, physical and historic lots. Exclude parties. Resolve splits and consolidations | Labels, aliases, crosswalk |
| Alteration history | ic3t-wcy2, w9ak-ipjd, ipu4-2q9a, rbx6-tga4, occupancy certificates | Filter by borough and BIN/BBL. Reconcile job and document versions with completion evidence | Candidate state transitions |
| Architecture | gpmc-yuvp, buis-pvji, LPC reports, Columbia Record | Distinguish designation from design and actual completion. Review the elevation and material claim separately | Dossiers and material palettes |
| Street and transit | inkn-q76z, 5xvt-8cbk, 52n9-sdep, uiay-nctu, MTA | Join by segment and capture date. Rail height, service dates and structures require independent proof | Cross-sections, routes, event layer |
| Site objects | 6rrm-vxj9, Parks, Public Design Commission, seating, racks, ramps | Match exact object and location, reconcile dedications and moves. Separate symbols from models | Instanced props and unique art |
| Terrain and imagery | 7sc8-jtbz, NOAA, OTI, USGS EROS | Verify tile index, footprint and acquisition date. A DEM excludes roofs. Use measured controls | Terrain, orthos, height validation |
| Living landscape | 1995, 2005, 2015 tree censuses, Forestry, GHCN | Check tree continuity and park coverage. Station weather is a proxy. Separate observations from synthesis | Seasonal state, snow, shadows |
| Archival records | NPS, NYPL, USGS TopoView, GAHS, QPL, LOC | Save item, page, edition, source date, coverage and rights. Verify alternatives for disputed attributes | Evidence panel, sanctioned reconstructions |

**Refresh policy.** Check job filings, programs and notices weekly while a scene is being developed. Compare monthly source timestamps for street, address and footprint layers. Refresh PLUTO, orthos, LiDAR and census inputs by named release. Recheck archival rights at import and again before use. Treat HTTP 403, missing fields, changed schemas, truncation and empty results as distinct outcomes. Respect provider throttling and cache only permitted responses. The current survey stops at the row cap. A future large query must page by stable key under a pinned version and reconcile the result with an independent total.

**Evidence ladder.** Give each observation a locator, retrieval receipt, source tier and valid-time precision. A claim cites one or more observations, records the conflicting alternatives and names its reviewer. A reviewed state has an entity ID, explicit bounded interval, geometry version, separate T1–T4 and C1–C4 scores, parent evidence and export decision. Asset recipes pin state, generator, materials, neighborhood context and coordinate frame. Indexes and manifests point to immutable outputs. Withdrawing an image right invalidates dependent outputs before rebuilding them.

## 3 · Standard production line

Use one factory with a registry for all areas. Keep a new scene out of the active catalog until it passes all gates. No hard-coded default for a borough, shader, crisis adjustment, survey station, era, transit path, frustum or landmark.

| Step | Work product | Stop condition |
|---|---|---|
| Register | Slug, version, anchor evidence, bounds, CRS, aliases, owner, study question, dates and reference views | Wrong borough or ambiguous crossing |
| Extract | Bounded job, column allowlist, receipt, checksums, tool versions, reject log | Missing rights, incomplete geometry, private fields |
| Align | WGS84 input → metric working coordinates → local ENU and ECEF where required | Unknown vertical reference, missing GEOID18 or unchecked transforms |
| Reconcile | Source key → observation → parcel lineage → time state → claims | Multiple unresolved matches never become an automatic join |
| Classify | Approved policy category or a held exception | No general tenement fallback for an unknown civic, religious or elevated structure |
| Construct | Blockout, contextual mass, facade grammar, handcrafted hero, instanced props | Invalid solids, overlapping time ranges, broken shared walls |
| Bake | Indexed GLB, KTX2, collision proxy, metadata, thumbnails | Restricted dependency, invalid channels or unsupported textures |
| Package | Versioned tile tree, spatial index, search data, attribution ledger, changed-asset manifest | Missing parent, mismatched checksum, stale cache, over-budget release |
| Inspect | Map, minimap, building, evidence and timeline selection share one key | Wrong selection, impossible date, lost attribution, visible discontinuity |
| Promote | Signed candidate manifest, restore test, explicit permissions | Human or community review outstanding, even when engineering is green |

### Buildings and other assets

- **Terrain.** Fit independent ground controls across the frame. Reserve check points before solving, log residuals and inspect edge seams. Compare DEM versus building bases in the same vertical datum. For the existing city pipeline retain EPSG:2263+6360 → 4979/4978 with GEOID18. The atlas uses relative EPSG:32618 XY only. Never use its heights as absolute elevation.
- **Buildings.** Preserve real perimeters and courtyards. Resolve adjacencies at each date with the policy's 0.45 m wall test. Identify street, rear and party edges. Build base, entry, shaft and roof in separate named primitives. Lock party walls, mechanical faces, roofs, monuments and ruins. Scar treatment needs dated removal evidence. Validate GLB accessors and the shader together.
- **Facades.** Prefer measured bay counts, then evidence-backed typologies. Store dimensions in metres, orientation, facing direction and material reference per surface. Use 1K albedo, normal and ORM triples by default. Desktop 2K stays lazy, opt-in and outside the default budget. Preserve raw grayscale and derived color separately with the luminance lock.
- **Public works.** Align curb, ramp and island edges before lane paint, seating, hydrants and poles. Keep a shared local pivot, dimensions, orientation, footprint, clearances, permitted era, seasonal behavior and lower-detail proxy for each prop. Batch by material and cell. Do not put a tree or vendor stall through a ramp. No default public art model without rights review.
- **Rail, street and airspace.** Keep surface, elevated, subway and access structures distinct. Use station entry points for inspection only until stair direction, curb and date are checked. Do not extrude unclassified infrastructure into a viaduct.
- **Vegetation and weather.** Stable instance ID, provenance, dated species, canopy range, condition and planting evidence. Preserve unknown species, never assign a planting year from trunk size alone. Use local civil time and historical UTC offsets. Label synthetic snow, sun and occupancy. Separate terrain lighting from evidence colors.
- **Photogrammetry.** Defer camera reconstruction, dense surfaces and splats until rights, control, compute and real input scans are available. Inspect held-out views and registration against independent landmarks. Prefer the surveyed mesh where reprojection fails. Retain a mesh-only fallback and offline CLI boundaries. No GPU output was created by this expansion.

## 4 · Frontend and interaction design

**Entry.** One searchable area index with a clear state for each area. Charlotte Street and Eastern Parkway open in the existing viewer. Union Square and Astoria open as survey studies. Hide disabled features and say which evidence is pending. The first view needs the place, year or observation status, one primary gesture and a source button. Browse with no upload, GPS permission or account in the offline edition.

**Screen flow.** Area → map → building or object → source → dated claim → compare. Preserve position, zoom, heading, date and selected ID when returning. Carry the area version in saved links. When a feature does not exist at the other date show its disposition or “unknown” instead of selecting a current neighbor. Search should normalize Queens punctuation while showing the original address. Shareable links must omit reviewer data and private vault paths.

| Surface | Desktop | Phone and assistive use |
|---|---|---|
| Map | Left evidence column, large pan/zoom canvas, keyboard controls, persistent scale | Two area buttons, pinch, explicit zoom/reset, search alternative to precise tapping |
| Time | Separate model year, base image, observation interval and weather time | Presets above detailed sliders, support reduced motion, show missing years |
| Inspection | Surface-level T/C evidence, dates, source and rights | Stacked sheet, focus visible, close returns to selection, larger targets and no hover-only hints |
| Comparison | Locked-camera split with independently labeled dates | A/B switch at fixed heading, optional motion, accessible text diff |
| Reliability | Cancel stale loads on area change, handle missing tiles and context loss | Default 1K, cap DPR and cache, restore after suspend, offer lightweight atlas after WebGL failure |
| Review | Filter by coverage and rights, issue tied to entity/version/date | Save local correction draft, separate consent, private feedback path only after approval |

**Refactor order.** Introduce `AreaManifestV2` behind an adapter to `PilotManifest`. Each version owns center, geoid, coverage polygon, approved layers, presets, dates, camera, feature classes, credits, content hashes and budgets. Unknown capabilities default off. Generate switcher controls rather than adding a third binary conditional. Move defaults from `viewer/src/main.ts`, camera and proxy choices from `TilesViewport.ts`, rail routes from `MapLayerEngine.ts`, lamp and weather assumptions from `SeasonalWeatherEngine.ts`, and minimap positions from `MinimapPanel.ts` into the manifest. Decouple the Python registry, terrain source index, map fitting, archive probes, dossier selectors, builders and validation loops in the same order. Keep compatibility snapshots for A/B until exact behavior is equivalent.

**Acceptance.** A→C→B→D→A with delayed tile loads must not leave ghost layers, old legends or a Brooklyn camera in Queens. Verify roof and minimap picks agree. Measure main-thread frame times, transfer bytes and resident textures separately. Target 44 CSS pixel touch areas, WCAG AA contrast, keyboard-only inspection and non-color provenance labels. Test 320/390/768/1440 px, rotation, interruption, offline, and context loss on real Android and iOS before mobile sign-off. Only the documented emulated sizes have run here.

## 5 · Data storage and service boundaries

| Boundary | Implementation and policy | Owner |
|---|---|---|
| Version control | Recipes, small reviewed facts, source receipts, tests, SQL and decisions. No tracked object over 10 MB | Release engineer |
| Private acquisition | `vault/{collection}/{vintage}/{area}/{sha256}/` on approved storage. Retain immutable responses only where permitted. Keep ADR-019 off and the existing physical quarantine separate | Data steward |
| Local work | `data/raw/expansion/{run}/` for permitted transient inputs, repairs, rejected rows and logs. Keep out of sync folders. Never put private inputs under static roots | Pipeline engineer |
| Analytical store | Partitioned GeoParquet by collection, borough and vintage. DuckDB for profiling, anti-joins, replay reports and three-way diffs | Data engineer |
| Authority | PostGIS for topology, temporal exclusion, identity, privileges, claims and provenance. SQL 004 is an isolated rehearsal. Keep legacy production migration separate | Database owner |
| Build registry | Content-addressed texture, vector and tile outputs with spatial cells and dependency edges. Register code and schema revisions, inputs, build environment and bytes | Asset lead |
| Viewer delivery | One immutable reviewed bundle per version. Serve only allowlisted objects. Root manifest is the switching point. Never serve a repository root | Frontend owner |
| Private human feedback | Restricted notes, correction IDs, attribution preferences, quote permission, expiry and withdrawal records. No personal correspondence in Git | Community lead |

### API and compute

Use the static atlas today. Add authenticated APIs only for private collaborative review, controlled edits, or when a bounded flat file exceeds its mobile target. Serve the published viewer from a versioned static index. Geographic data processing and large binary transfers stay off request handlers.

| Proposed endpoint or job | Contract and failure behavior |
|---|---|
| GET /v1/areas | Public-safe summaries only after approval. Private studies use a distinct authorized catalog |
| GET /review/v1/areas/{slug}/versions/{v}/features | Bounded box and one time mode, typed layer filters, 500-row page plus stable cursor, no-store. Details in storage spec |
| GET /review/v1/claims/{id} | Resolve source, authorized excerpt, policy, conflict group and relevant date precision. Suppress restricted imagery |
| POST /review/v1/issues | Future owner-approved workflow. Validate entity/version, rate limit and deduplicate. Consent and contact data isolated. No anonymous automatic promotion |
| POST /internal/builds | Authenticated service only. Key on area, snapshot digests, policy revision, assets, renderer and generator version. Retries must be idempotent |
| Build worker | Lease work with heartbeat, retry transient errors with backoff, quarantine invalid inputs. Never treat an empty or stale output as a successful run |
| Promote / roll back | Privileged manual operation. Reconcile complete inventories, rights and signed approvals. Change one version pointer. Retain previous release until restored and smoke-tested |

**Invalidation.** A changed lot queues its structures, party-wall neighbors and scene indexes. A terrain adjustment also invalidates anchors and dependent cameras. A changed material rebuilds its atlas bindings. A source withdrawal traverses every affected claim, texture, splat, thumbnail, cached response and offline distribution. Never claim that an already downloaded copy can be revoked. Record how to notify recipients if permission allows.

### Hosting and operations

| Mode | Use | Gate |
|---|---|---|
| Local HTML | Current surveys and evidence review | No runtime network requests. File-handling support varies by mobile client |
| Private environment | Owner-only preview for current WebGL pilots | Test the owner's account and device separately from HTTP checks. An authorization denial cannot be fixed by changing shaders |
| Private team staging | Future SSO-protected web root and object store, private PostGIS network | Explicit access decision. Test unauthorized denial, reviewer separation, recovery and revocation before inviting anyone |
| Public Pages and R2 | **HELD** | Explicit human and community sign-off, release-specific rights and separate deployment authorization |

For a future release, use a dedicated asset origin, content-derived immutable names and short-lived, revalidated manifest responses. Set correct GLB, KTX2, WASM, PMTiles and SPZ MIME types. Require 206 range responses, content length, ETag, content range and narrow CORS. Never rewrite a missing binary to index.html. Keep CI builders free of public credentials. Keep DB and job queues off the public network. Redact query strings and precise user paths from logs. Alert on rights failures, rejected rows, unexpected zero feeds, draw regressions, conversion crashes, stale versions and recovery failures.

**Budget model.** Preserve the A/B policy gate at 25 MB active and 45 MB total under the current accounting. Its existing 19.01 MB leaves 25.99 MB aggregate headroom under that same accounting. The shared 8.01 MB leaves 16.99 MB per active area. Propose 10 MB per new area initially, plus a 5.99 MB aggregate reserve. This does not predict actual generated size. Check compressed bytes, uncompressed memory, application bundles, optional packs, archive storage and thumbnails independently. The existing draw limit is under 250. Maintain an asset inventory and a separate transfer ledger. Monthly origin traffic ≈ visits × mean cold bytes × cache miss fraction plus misses on repeat visits. Storage ≈ retained source vintages + current and prior deployable builds + backup replicas and logs. Recalculate with observed usage and current vendor terms before buying capacity.

**Recovery.** For future retained databases propose a 24-hour recovery-point objective and four-hour restore objective, subject to a measured drill. Encrypt backups, segregate keys, take a backup before schema changes and validate restores quarterly. Rehydrate a disposable environment, compare snapshot hashes and feature counts, execute the release gates, then switch a private pointer back. Record elapsed time. Today's rollback rehearsal proves transaction isolation only.

## 6 · Delivery order and next review

Priority order follows dependency and evidence. Effort ranges below are planning estimates in engineering days for one contributor. Archive approvals, fieldwork and unavailable hardware have separate lead times.

| Priority | Owner and size | Build next | Pass condition and fallback |
|---|---|---|---|
| P0 | Platform · 3–5 | Registry, capability adapter and negative fixtures | Both existing scenes identical after switching. Unrecognized areas stay in review |
| P0 | Data · 2–4 | Complete outside-box BBL lookups and DOB change histories for the four corners and three Manhattan targets | All seven targets accounted for. Conflicts and nulls have reasons |
| P0 | Geospatial · 3–6 | Ground control, terrain and aerial coverage for both boxes | At least six well-distributed control points and three independent checks per candidate layer. Provisional holdout gate median ≤2 m and max ≤5 m for block use. Qualify facades separately or hold |
| P1 | Asset lead · 4–8 | One accurate Astoria corner, three surrounding context buildings, curb and event states | One selectable composition with dated changes and no false tower, entrance or lighting |
| P1 | Architecture · 5–10 | Two park grades, one moved monument, Savings Bank and a context block | Dated control, blocked uncertainty interval, zero windows and no ground penetration |
| P1 | UI · 3–5 | Camera matching, evidence drawer, accessible date comparison and source correction draft | Same object from both views, no wrong-year labels, real phone usability check |
| P1 | Delivery · 2–4 | Private catalog, backup restore and reproducible manifests | Signed inventory, negative access checks, previous version recovered without touching public infrastructure |
| P2 | Research · gated | Additional city areas, dense reconstruction, stereo and optional splats | Add only after precision, rights, staffing and mobile budgets pass. Mesh fallback always works |

**Further areas.** Evaluate a Queens continuation along 31st Avenue to the elevated structure, the Union Square–Broadway corridor, a Staten Island ferry waterfront study, and another community-selected area. These are unmeasured candidates. Rank each on a 0–5 scale for rights-cleared historical evidence (30%), distinctive change over time (25%), community interest and review capacity (20%), reuse of existing assets (15%) and data/build feasibility (10%). Do not fabricate scores. A failed rights or community gate prevents release regardless of ranking.

**Block-level practice.** Repeat the same review pattern on one block at a time. Lock the data contract, prove alignment, build a small physical scene, inspect evidence against primary sources, test on the target phone, then rehearse storage and recovery. Reopen a prior decision when new evidence contradicts it. A quiet error log alone does not establish historical fidelity.

## 7 · Reproduce and extend

From the repo root use Python 3.12, requests, pyproj, Shapely 2.1+, psycopg 3, pytest and Playwright with Chromium. The DB rehearsal needs the local PostGIS setup and btree_gist. The offline build reads only committed files. Work from a clean local branch and compare each new survey to its pinned predecessor.

```sh
export PYTHONPATH=src
python scripts/build_expansion_review.py ../ChronoNYC-Expansion
python scripts/check_expansion.py --wave 6
python web/expansion/qa_atlas.py ../ChronoNYC-Expansion/ChronoNYC-Field-Atlas.html
# Optional fresh public survey in a new staging folder. A fresh run can differ.
python scripts/survey_expansion.py data/raw/expansion/v2/responses
python scripts/assemble_expansion.py data/raw/expansion/v2/responses data/raw/expansion/v2/candidate
```

**Change control.** Check every source and field definition, compare independent counts, inspect vertex and date changes, replay PostGIS and review new rights before accepting another version. The review lock stores SHA-256 of sorted compact JSON with Python's ASCII escapes. This detects unintended content changes. It does not sign the contents or grant permission. Do not auto-update it from live feeds. On an approved revision, increment area versions, update fixtures, rebuild the lock under review and re-run all checks. Restricted assets, raw vault datasets and personal correspondence stay out of this handoff.

**Reference files.** The historical casebook, storage design, baseline, foundation review and machine-readable catalogs accompany the atlas. The existing South Bronx community review remains open. No new area inherits permission from another.
