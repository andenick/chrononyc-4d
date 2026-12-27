# R1 · Four-area investigation and Brooklyn landmark studies

**R1 remains open. 0/6 rounds accepted.** This third batch within the [reconstruction program](PROGRAM.md) continues [R1B](R1B_EXECUTION.md). It replaces the comparison app and evidence gallery for this review. R1B's separate Sites and Footprints tools are still useful for their original questions. Their screenshots do not certify this revision.

## Start with a disagreement

1. In **Sections.html**, switch between the existing Arch and the 1892 study. Look through the base and above the roof. Advance to 1898 and press **Roof**, then compare 1900 and 1901 from south and north. Select **Central Library** and alternate between the earlier entrance and the study. Check the number of panels, the size of the doors and the position of the grille. The studies use the project mesh builders at zero yaw in their local frames. They do not place a revised building into the geographic pilot.
2. In **ChronoNYC-R1C.html**, select Union Square, footprint outlines and 1951. Press **Aerial year** to set the independent record filter. Find BIN 1017788. The combined footprint is withheld because the current survey includes a 1955 addition. Repeat for 1996. It returns as a candidate. Choosing only the aerial leaves the record date unchanged. For the 1947 map, **Photo year** uses the corresponding underlying acquisition. The pilot at the root of the separate Viewer package still shows the original detailed models.
3. In **Review.html**, search **Find a historical check** by BIN, subject, evidence or assignment ID. Try F-BK10-01, F-MN09-01, F-BX14-01 and F-QN13-01. Open a result to jump to the area, first associated camera and disposition. The original request and decision rule remain next to the evidence. New source notes give the host and receipt context. Source links require network access only when deliberately opened. A note downloads locally. No note can approve a camera.

## Research coverage

The team worked all 39 P1 and nine P2 assignments after the earlier 32 P0 dispositions. The [original queue](../../research/r1/followup/queue.csv) remains unchanged. All 80 have a research response and all 48 camera families remain open. A recorded negative search, a catalog hit and a visible building are different outcomes. The total number of surviving sources, inaccessible collections and historical states is unknown, so a percentage of historical completeness cannot be reported.

| Area | Newly examined assignments | Receipts | Without a body digest | Finding that changes interpretation |
|---|---:|---:|---:|---|
| [Charlotte Street](R1C_BX.md) | 9 | 237 | 56 | The HUD example on Boston Road is outside the 80-lot agreement. The NARA record lacks a street. |
| [Eastern Parkway](R1C_BK.md) | 13 | 47 | 0 | The 1911 atlas locates blocks 1172, 1179 and 1183. Distinguish two fountains, four Arch phases and three library events. |
| [Union Square](R1C_MN.md) | 13 | 78 | 8 | The bank's current polygon is 45.45% larger than the nominal original rectangle. Six subway entrance rows conflict with the station register. |
| [Astoria at 33rd and 31st](R1C_QN.md) | 13 | 137 | 26 | The DOT corridor completion field and three bicycle class changes coincide on 2025-09-23. A 2024 aerial cannot verify the later paint. |

There are 499 receipt rows including reused and failed requests, with 399 distinct non-null digests. A digest identifies a payload, never its independence as evidence. The [third investigation files](../../research/r1/third/) retain the source assignments by borough. Some reports summarize other earlier evidence, including the original [archive work](R1_ARCHIVES.md). No answer authorizes public export.

## Changes after inspection

| ID | Domain | Observed failure | Repair | Constraint | Test | Pass | Remaining issue |
|---|---|---|---|---|---|---|---|
| C11 | Arch | 8.60 m base gap, later groups already in 1892 | Study with 10.668 m gap and separate bronze milestones | Keep alpha zero | Binary vertices and south and north images | 1 | No section datum |
| C12 | Arch | Gap between pier top and entablature | Bring study piers up 0.20 m | Preserve baseline | Front and oblique | 2 | Schematic capitals |
| C13 | Portal | Original 16 m screen, then top grille consumed panel height | Place grille above the 40 ft grid, frame 15 recesses | No copied reliefs | LPC images 15–16, grid vertices | 2 | Width inferred from squares |
| C14 | Arch | North pedestals omitted, roof zoom cut off group | Add assumed empty bases and focus 1898 zoom on roof | Keep assumption visible | Independent 52-view retest | 3 | Support profile unresolved |
| C15 | Time | Modern whole bank footprint in older overlay | Suppress composite through 1955 | No invented original vertices | 1951 and 1996 screenshots plus boundary dates | 1 | Needs original surveys |
| C16 | Mobile | Era buttons partly covered | Keep dates below canvas | Preserve layer and record date distinction | Tap and Enter | 1 | Emulation only |
| C17 | Keyboard | Reverse focus behind date strip | Adjust scroll after focus | Preserve short-screen flow | 22 stops at two widths | 2 | Assistive technology untested |
| C18 | Label | 1947 layer called aerial | Distinguish sheet and imagery | Preserve photo year and edition | Cycle 1947–1951–1947 | 2 | No map registration |
| C19 | Queens | Neighboring outlines mistaken for same-year buildings | Check compiled strict year predicate and warn about mixed dates | No polygon edit | 271 eligible vs 340 inclusive in 1924 | 1 | Open avenue-frontage checks |

Three successive landmark builds each produced 52 captures across two layouts. The [independent review](R1C_INDEPENDENT.md) challenged the second and third sets. The independent checks are AI reviews. The 1941 glazing, portal depth, column profiles, artistic details and the Arch's shadow remain unresolved. The reported 1997 glazing change is separate from original construction. The original Arch and Library builders produced byte-identical zero-yaw outputs against the prior checkout. The study variants require explicit opt-in.

## What was tested

The verification log records 22 research artifacts, five schemas and 11 findings, 279 release tiles and five zero-window cases with zero violations, and 140 passing Python tests. The initial PostGIS attempt lacked socket access. The complete replay used the existing local service. The Python dependency deprecation warning and Vite large bundle warning remain. Both the normal build and private TypeScript builds passed.

The standalone comparison app was served from loopback with external requests blocked. It passed 390 × 844 touch emulation and 1440 × 900 desktop checks, including five bank dates at each width. The rebuilt private tree has 478 files including optional 2K textures. 473 have exactly the R1B hashes. Only application bundles, styling and the entry document differ. The combined default tree is **64.92 MiB** and exceeds the 45 MiB public limit. The unchanged release tree remains 19.01 MiB. The eight detailed geographic pilot captures belong to R1B and were not rescored as R1C. A separate host, physical devices, assistive technologies and human/community acceptance are still required.

Both R1C four-area builds captured 104 views at 390 and 1440 CSS pixels with zero browser errors. Each passed all 40 original-versus-negative image checks, minimum correlation 0.96062. The final application used 1–3 draws in these comparison captures. Visual contact sheets and the pixel-difference rectangles show that the 11 changed screenshots differ only in the eight map selector labels and three narrow desktop control regions. Scene pixels remained unchanged between the two R1C captures. The source gallery replay tested all 80 jumps, 48 new source panels, image decoding and private note export at both widths. The [replay guide](R1C_REPLAY.md) gives the commands and limits.

## Next review in R1

* **Bronx** — Reserve a second source for 1505 Boston Road and block 2939 before any parcel fitting. Resolve the nine-block planning scope against the five-block agreement. Keep the school yard surface and wall repair phase distinct. Require a surveyed Boston Road track plan and separate service and removal evidence.
* **Brooklyn** — Establish independent controls for the adjoining Hyde sheets. Test the clipped basin, gateway and arm of Flatbush separately. Look for a vertical section and an upright tied to the same exposure as the Arch. Keep the eastbound surface track, gates and lamp locations unresolved.
* **Manhattan** — Recover ALT 718-1955 and earlier plan dimensions. Segment the bank only after the pre-extension boundary is independently confirmed. Crosswalk the six conflicting portal records using original station plans. Preserve the north plaza grade and monument controls for blind review.
* **Queens** — Separate the permit, project, work acceptance and on-street dates. Verify the ten south-side addresses against earlier certificates, access passages and storefront evidence. Obtain independent acquisition times for shadows and leaf state.
* **Delivery** — Keep the public hold. Verify per-area payloads against the active budget with network failures, keyboard and screen-reader flows and a cold restore on another host. Review every changed object with new source controls before requesting any round decision.

No Cloudflare Pages or R2 deployment, Drive uploads, outreach, GPU execution or cold-vault transfer. ADR-019 remains disabled, Red-tier models remain excluded, and the Sanborn rollover, attribution safeguards, protected files and zero-window rules remain in force.
