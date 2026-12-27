# Foundation W1–W6 · engineering checks

These checkpoints earn zero reconstruction rounds. The [program](../program/PROGRAM.md) defines acceptance across all four areas.

All milestones are local. The W0 starting branch and tag preserve 9f87b06. The [baseline](BASELINE.md) records six failing contract checks. Use `python scripts/check_expansion.py --wave N` for cumulative offline checks. Promotion runs those tests before writing any higher floor. The focused tests and browser checks listed below add independent evidence.

## W1 · Locate the sites

**Failure and decision.** A street-name search alone returned 140 Queens segments. Use the intersection of two line unions and validate against street topology. Use the centroid of Parks property M089 for Manhattan. The study rectangles are local choices. They are neither legal boundaries nor exhaustive neighborhood coverage.

**Execution.** The spatial survey returned 38 sources × 2 boxes. Three queries failed transiently with HTTP 500. Added bounded retries. Repeated with exact cached responses and obtained all 76 values. The independently bounded street query found precisely 9130, 9131, 24511 and 190748 at the Astoria anchor. Rechecked M089 against the bounded Parks polygon. E01 green.

**Review and replan.** 280 and 754 current footprint rows are more than a hero-block demonstration. Plan separate survey and curated tiers. There are 24 and 45 historic rows, far too few to reconstruct whole earlier eras automatically. Label raw row counts and separate source availability from rights.

## W2 · Check sources and conditions

**Failure and decision.** A list of agencies did not establish availability, coverage or reuse. Record the catalog ID, role, temporal qualifier, access status, rights tier, exclusion and dated verification. Keep export off independently of tier. Review targets and active layers separately.

**Execution.** E02 passed with 80 source records. 61 NYC/State catalog records have field metadata, including 38 bounded queries. Four NYC OTI layers each returned a decodable, nonconstant 256 × 256 center tile in both boxes. Eight tile URLs, intensity ranges and hashes are recorded. No remote raster is bundled. LOC rights page returned HTTP 403. Leave access unresolved. DORIS remains disabled.

**Review and replan.** A time-series bus stop table yielded 4,444 rows in Manhattan. Counting these as objects would fabricate thousands of poles. Separate observed row counts from distinct features. Use surveyed roof heights above ground, not absolute elevations. Filter out placeholder BINs before joining. No implicit mapping of current PLUTO attributes onto demolished structures.

## W3 · Normalize building and street observations

**Failure and decision.** The first feature check failed again after import. Historic rows reused ID 446850 in Manhattan and zero in Queens. A BIN alone also collapses observations. Use source ID, record identifier, historical record digest and part number. A fingerprint identifies an observation in this snapshot. Reconcile persistent identities independently.

**Execution.** E03 passed after removing ambiguous joins and excluding zero placeholders. Current shapes number 280 and 754, matched lot addresses 240 and 702, missing construction years 2 and 6. Manhattan has 120 unambiguous LPC styles, Queens zero. Both independent city filters confirm the anchor labels. The 36 historical citations include the 1927 Sperr record for the exact crossing. No rights-restricted image was retrieved for this atlas.

**Review and replan.** 1,307 parts are distinct. One park has two parts, and 74 Manhattan street records expand to 78 lines. Never equate part counts with buildings. Preserve 12 MTA entrance points as private reference only and exclude them from Green staging. Test a real 1,295-part database round trip with rollback.

## W4 · Rehearse storage and independent controls

**Failure and decision.** The original database rejected both slugs. An initial draft accepted borough placeholder BINs and a building misattributed to a Parks source. Added specific tests to reproduce both defects. A skip could also appear green when the database was offline. The promotion gate now inspects the test report for skips.

**Execution.** E04 and all six independent PostGIS checks passed. Loaded 455 Manhattan and 840 Queens observations, joined them back to source receipts, confirmed null validity until review, then rolled back. Invalid geometry, mismatched provenance and window overrides were exercised independently. No live pilot data changed.

**Review and replan.** The schema validates source and geometry class. It cannot verify a sculpture’s historical position or authorize publication. Expose selection and archival links, retain uncertainty labels and ship a local read-only study requiring no database on the phone.

## W5 · Make the evidence inspectable

**Failure and decision.** Opening a local server had previously passed QA even though the owner could not enter the private portal. A missing atlas reproduced the baseline gap. The first mobile view clipped source controls and record stepping started on the edge. A visible roof click exposed an absent record ID. Add tests for real selections, nearest-first stepping, reset, controls and source links.

**Execution.** E05 passed. Built the standalone survey for 116 records. Verified both areas with Chromium offline at 390 × 844 touch and 1440 × 900 desktop. Used rendered roof pixels to choose targets, tested pinch and keyboard input, clicked through to source records, and found BIN 4008898 at 33-02 31 Avenue. Both runs had zero subrequests, console errors and page errors. No external portal account is needed to run the HTML.

**Review and replan.** Mobile emulation cannot establish Android download handling. The view uses shaded masses with compressed visual height and approximate street widths. It cannot validate historical facades or replace the main 3D viewer. Add release isolation, negative tests for altered receipts and product-level recovery instructions.

**Repeat check.** A rapid synthetic reset sometimes left Astoria at 2.6× after a pinch. Captured the numeric view transform as well as exact canvas output, enabled touch manipulation for buttons, and allowed 400 ms after confirming all touch points were released before retargeting. Both views passed. A physical phone and immediate post-pinch taps remain a separate accessibility check.

## W6 · Lock, reproduce and hand off

**Failure and decision.** Fourteen additional adversarial checks initially failed. An altered snapshot could be embedded without review, including an unauthorized owner field. Limit accepted feature keys, area specs, sources, hosts and flags. Require reviewed digest parity as a separate check. The digest list protects against accidental drift in the committed survey. It cannot override source permissions.

**Execution.** E06 passed with the six floors at 1, zero epsilon, no overrides. The cumulative gate ran 32 expansion tests without skips plus both browser sizes. Independent full regression passed 87 tests, strict 22 research items, 5 Wave 6 schemas and 11 findings. The existing policy audit retained 279 tiles, five protected structures, zero violations, 14.68 MB active and 19.01 MB total. The original viewer compiled. AnyIO reports a future pytest API removal and Vite reports a chunk-size warning.

**Review and replan.** Future updates require a new candidate folder, rights diff, schema and anchor checks, area-version bump, reviewed digest set, isolated replay, offline QA and signed review. Target the seven primary buildings before scaling to all 1,034. No public release, hardware claim, outreach, Drive transfer or merge to main.

## Improvement register

| ID | Domain | Gap | Decision | Rail | Track | Wave | Pass condition |
|---|---|---|---|---|---|---|---|
| E01 | Geography | Ambiguous street | Match two independent spatial selections | E01 | Geography | 1 | Four matching segments, one property |
| E02 | Research | Provider inventory lacks local coverage | Scoped counts and rights status | E02 | Sources | 2 | 76 measured values and explicit exclusions |
| E03 | Geometry | Historical keys collide | Observation and part IDs | E03 | Assets | 3 | 1,307 unique features within area namespaces |
| E04 | Storage | Two-pilot checks | Isolated schema and frozen evidence | E04 | Storage | 4 | 1,295 loaded, zero persistent rows |
| E05 | UI | Portal dependence and weak smoke tests | Single-file atlas and interaction QA | E05 | Frontend | 5 | Two widths, both areas, zero subrequests and errors |
| E06 | Release | Changed source could enter output | Reviewed inputs and negative tests | E06 | Release | 6 | 14 isolation test cases pass, zero public flags |

### Local checkpoints

Use prefix `checkpoint/` for preservation branches and `milestone-` for annotated tags. Suffixes are `w0-expansion-base`, `w1-expansion-survey`, `w2-expansion-catalog`, `w3-expansion-evidence`, `w4-expansion-postgis`, `w5-expansion-atlas` and `w6-expansion-review`. Each new commit includes the CI skip marker. The project-specific Python checker implements the Kaizen floor checks from the protocol. No VV build scripts or external agent services are required.

### Legacy viewer replay

The eight original views used 72, 74, 170 and 205 draw calls in the Bronx and 197, 113, 135 and 225 in Brooklyn. Both 3D and minimap checks selected LP-00821 and LP-01963. The optional texture test fetched all 49 assets only after activation and restored 1K. The run reported zero console or page errors. These numbers cover the existing WebGL scenes. The new atlas uses a separate 2D canvas with shaded heights.
