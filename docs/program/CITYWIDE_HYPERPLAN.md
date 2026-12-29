# ChronoNYC 4D · Citywide investigation and build plan

[Seven-date 3D study](CITY_MODEL.md) · [Field reader](CITY_FIELD.md) · [Fourteen surveys](CITY_PHASES.md) · [Early map comparison](CITY_SURVEY.md) · [Next investigation](#after-the-early-map-comparison)

**Active goal. R1 open. Zero of six rounds accepted.** Continue the [existing program](PROGRAM.md) across five boroughs. Keep the original four areas and their historical tests intact. An archive count, new feature or flawless browser test cannot close a round. Public Cloudflare Pages and R2 deployment remain held pending human and community review.

## Denominators and spatial scale

The first citywide index uses the NYC Department of City Planning [2020 Neighborhood Tabulation Areas](https://data.cityofnewyork.us/d/9nt8-h7nd). Preserve the vintage and the boundary payload digest in [the acquisition code](../../scripts/city_sample.py). The snapshot has 197 type 0 areas and 65 other units. Keep parks, islands, industrial land, cemeteries and airports visible. These units are modern search anchors. They are not community endorsements or historical footprints. Rebuild a historical jurisdiction and place-name table separately, including western Queens before Nassau County, the successive Bronx annexations, Richmond County, older Brooklyn towns and shifting harbor edges. Distinguish original source wording from preferred contemporary place names.

| Borough | Planning areas | Local image slots | At least some pixels |
|---|---:|---:|---:|
| Bronx | 50 | 200 | 200 |
| Brooklyn | 69 | 276 | 276 |
| Manhattan | 38 | 152 | 152 |
| Queens | 82 | 328 | 324 |
| Staten Island | 23 | 92 | 89 |
| **Total** | **262** | **1,048** | **1,041** |

Group by DCP borough name. Rikers Island carries planning code QN0151 and Queens district QN01, but its borough is the Bronx, county FIPS 005. Retain both fields in the study.

One roughly 460 m window per unit is a screening pass. Expand toward complete footprints with clipped tile grids, not extrapolation from a center point. Maintain two other levels of work. The city context grid contains 98 wider cells per mosaic, and address studies need parcel, facade, camera and survey controls. For every study preserve direct area overlap, centroid, frame bounds, boundary version and any disputed names. Add shorelines, water infrastructure, ferry routes and locations outside the modern land mask through distinct historic polygons. A modern mask must never truncate an earlier settlement silently.

The [queue generator](../../scripts/city_queue.py) crosses 262 areas with the program's ten periods and twelve tracks. Queue 31,440 open research cells including pre-1609, 1609–1783, 1784–1810, 1811–1864, 1865–1897, 1898–1923, 1924–1945, 1946–1969, 1970–1999 and 2000 to the actual capture date. Do not collapse geologic time, precontact histories, the contact period or living Indigenous stewardship into a generic historic layer. Subdivide before 1609 by the precision of dated deposits, shoreline reconstructions, published community knowledge and explicit permissions. Keep present-day relationships visible across all subsequent periods.

## Parallel work and the Kaizen loop

Use every available agent slot where the work is independent. Reassign completed lanes to cross-check other work. During a four-worker pass, one integrator owns the app, failure ledger and tests. Three researchers divide early documents, historic photographic material and modern imagery. Then rotate them across spatially disjoint borough groups, followed by independent review, queue generation and browser QA. Add more workers when capacity permits by splitting at source-family and geographic boundaries. Only the integrator changes shared schemas and acceptance status. Record whose work and which files each test examined. Parallelism does not override archive rate limits, access controls, financial authorization or data rights.

Run the [Kaizen procedure](PROGRAM.md#run-the-kaizen-loop-to-a-decision) for every batch. Freeze the baseline, reserve unseen sources, trace evidence forward and backward independently, record a specific disproof test, build the smallest falsifiable revision, capture the app, inspect differences, correct and retest. Keep the first broken case alongside the repair. Reviewers should try to disprove a placement with another edition, angle, date, control point or source family. Move unresolved cases back to the search queue. Prioritize safety and rights defects, falsely certain placements, blank evidence cells, then contradictions and underrepresented streets. Do not reward the number of downloads or repeated derivatives of one negative.

## Six passes, each with the full acceptance gate

1. **Sources and contradictions.** Search each cell, including inaccessible collections and independent alternatives. Cite catalog, edition, scan, frame, rights, date kind, crop, confidence and conflicting interpretations. Record what was searched when evidence is absent. Retain dates at original precision. Make current gaps inspectable in the app.
2. **Terrain and historical control.** Pair dated maps with independent surveys, shorelines and geodetic control, reserving holdouts. Separate horizontal and vertical error, scene placement and mosaic displacement. Check outliers and seams visually. Reject unsupported warps. Test historic grade changes in each borough.
3. **Parcels, buildings and chronology.** Resolve block, lot, historical address, building and parcel splits separately. Model demolition, infill and additions only to supported intervals. Test withheld geometries just before, at and after each boundary. Check all four original sites plus new Staten Island controls.
4. **Streets, structures and materials.** Compare transport, bridge stages, industrial infrastructure, parks, planting, facade openings, monuments and street furniture with independent images from street and elevated viewpoints. No hidden windows on ruins or protected monuments. Separate true color, monochrome and illustrative inference.
5. **Public life and uncertainty.** Review testimony, representations, visibility, movement, lighting, weather and occupation with rights and community review. Keep sensitive sites and identities private. Test conflicting narratives, absent data and alternate dates. Never infer social causes from imagery.
6. **Independent replay and readiness.** Reconstruct from pinned inputs, reproduce the build and repeat the blind visual audit, invalidation, hardware, bandwidth, touch and accessibility tests. Reconcile every cell and preserve withheld cases and their limits. A technical pass cannot authorize release.

Each round requires the existing acceptance ledger plus a per-cell decision, independent reviewer, retained original and derivative hashes, actual camera-matched app captures at the tested dates, uncertainty and source-control residuals, visual review of every output, corrected failures, regression results, and a signed next plan. Check desktop and phones, including real hardware. One image cannot certify an entire borough. A blocked source, withheld model or historic gap stays explicit. Never substitute a planned comparison or a screenshot of a source reader for a comparison to the 3D reconstruction.

## Acquisition and review matrix

For each source record the exact query and failures, aliases, item link, file hash, catalog and capture dates separately, creator, license, permitted use, geography, observation, limitations and independent check. Use catalog-only routes where pixel access is restricted. Freeze the source before analysis. Store permitted imagery in a private cache, separate from the Git tree, public tiles and Drive. Keep ADR-019 extraction disabled, Amber quarantined, Red models blocked, Sanborn 1931 raster cutoff at 2027-01-01 with edition review, unsupported arson claims at zero, monument and ruin window alpha at zero. See [rights and source operations](ARCHIVE_OPERATIONS.md) for restrictions.

| Period focus | First investigation | Disproof or follow-up |
|---|---|---|
| Before 1609 | [Community and landscape research](CITY_LANDSCAPE.md), published environmental studies and accessible archaeological summaries | Check independent dating, spatial resolution and authority. No invented photographs or publication of sensitive coordinates. |
| 1609–1783 | [Harbor plans and colonial views](CITY_EARLY.md) | Distinguish surveys from reconstructions, military intent and copied plates. |
| 1784–1810 | [Early republic images](CITY_FEDERAL.md) | Check publication year, shoreline and street perspectives against plans, town records and title history. |
| 1811–1864 | Engineering plans, ferry and fort views, coastal surveys and earliest photographs | Compare planned versus opened streets with surviving monuments. |
| 1865–1897 | Fire atlases under rights review, elevated rail documentation and [illustrated editions](CITY_PHOTOS.md) | Test page date against actual camera date, street names and reused negatives. |
| 1898–1923 | Transit sections, bridge reports, park albums and street directories | Check montage boundaries, changing borough names and address reuse. |
| 1924–1945 | 1924 OTI, [newspaper and street photographs](CITY_MIDCENTURY.md), permitted maps and permits | Do not convert halftone marks, pasted revisions or white scan lines into structures. |
| 1946–1969 | 1951 OTI, public works, postwar street photography and USGS flight catalogs | Check blank margins, flight year, parallax and fiducials. |
| 1970–1999 | [DOCUMERICA and city views](CITY_MODERN.md), 1996 OTI and housing records | Reconcile photographer, date and identifier, solicit review only with authorization. |
| 2000–capture date | Recent photos, orthos, LiDAR, footprints, terrain, transit, DOB and PLUTO | Match survey vintage, parcel version, view orientation and the actual date of each claim. |

Next reserve a source that the builders have not seen in every borough. Retest the conflicting Queens labels and the two similarly titled Bronx frames from the [audit](CITY_INDEPENDENT.md). Add gap-specific targets for the Rockaways and Staten Island and secondary windows for small, multipart and coastal units. Keep all four original pilots in regression. The next technical increment should connect an evidence record to a dated 3D camera only after matching geometry, rights, dates, uncertainty and independent control. Do not automatically assign borough-tagged images to every NTA.

## Next work after the seven-date study

The [3D study](CITY_MODEL.md) added four island details and the four pilot windows, retained all 262 local samples and compared seven dates. The first table above remains the four-date baseline. The new sweep records ten unusable and seven partial frames among 1,890. Preserve the distinction between source readings, in-app comparisons and independent historical confirmation.

* Split the 1,834 planning-area cases by borough and date. Capture matching plan, aerial and 3D states and require a visual reading in each case. Start with the 20 windows lacking heights, the sole retired-only window, boundary spillovers and the ten unusable aerials. Record discrepancies even where numeric counts agree. Assign different reviewers to the first reading and the challenge.
* Seek unseen dated evidence for the Astoria tract, Charlotte Street roof rows, Union Square southeast corner and 1 Grand Army Plaza works. Check permit milestones, exposure dates and plan revisions. Use the two island pairs to stress-test shoreline offsets, ambiguous captions and small offshore structures. A gap stays open until a valid independent source resolves it.
* Continue pre-1924 work in parallel. Retain the ten-period queue and work outward from period-specific place names and coastlines. Keep precontact research under the community authority and sensitive-location rules. Aerials from later years cannot discharge earlier historical questions.
* Keep the first failing case, document a proposed correction and rerun the relevant captures, controls and all project gates after each build. Maintain the six-round acceptance rules. Neither the private reader nor its PDFs constitute acceptance or permission to deploy.

## Next investigation after the Field reader

The [Field edition](CITY_FIELD.md) completes the first visual reading of all 1,834 planning-area survey combinations, alongside the 56 detailed combinations. A reading can document a blank source. All 1,890 remain open. A single aerial location per 2020 unit is a sampling strategy. It cannot support complete neighborhood histories. Keep the 31,440 area, period and topic questions open until their own evidence gates pass.

The first actionable failure was a present-day pair of science centers with a recorded 1930 date. [City College](CITY_OVAL.md) now has a dated-view exclusion with an independent check and a before/after plate. Preserve that test as the negative control for campus dates. The next pass should also test whether an apparent building is really a deck. Do not apply this correction to entire campuses or all open spaces.

| Parallel assignment | Retained challenge | Required next observation |
|---|---|---|
| Brooklyn · building chronology | [Fort Hamilton](CITY_BK1061.md) and [eight other checks](CITY_CROSSCHECK.md) | Match Doubleday Lane outlines to dated housing contracts, completion stages, recorded site plans and a held-back exposure. Resolve what stands on each lot before and after redevelopment. |
| Bronx · vertical control | [Macombs Dam Park](CITY_BX0491.md) | Tie garage sections to surveyed deck and field elevations. Render the actual upper surface before deciding whether to remove a volume. |
| Queens · airport phases | [LaGuardia and JFK](CITY_AIRPORTS.md) | Obtain dated terminal plans, gate diagrams and tower coordinates. Match arms and additions separately, then reserve an independent aircraft-free image. |
| Staten Island and harbor · geodesy | [Hoffmann and Dix](CITY_1898.md) and the ambiguous 1902 caption | Reserve a different survey family and chart edition. Use stable common points. Check shoreline change independently of image registration. |
| Manhattan · reported dates | Science centers and the [1951 waterfront](CITY_CROSSCHECK.md) | Check the original plans, construction photographs and occupancy records. Test the first visible phase separately from completion. |
| Original areas · regression | [Bronx and Brooklyn](CITY_PILOT_BX_BK.md) and [Union Square and Astoria](CITY_PILOT_MN_QN.md) | Replay all 28 dates and both registers. Keep historic rail alignment, Arch shadow control, missing predecessors and finer lot splits open. |
| Earlier eras · research continuity | Regional stewardship, archival maps, harbor surveys, views and written sources | Assign each borough an alias list and an independent collection. Log searched dates and missing coverage, including periods without photography. Keep sensitive places out of public coordinates. |

At each allocation, fill available slots first with independent investigation, then rotate reviewers onto another team's comparisons. For each proposed change preserve the raw record, its reported interval and the contradictory observation. Seek an independent date and a second camera position before editing an interval. Reject the change when the survey can also be explained by missing pixels, grade, overlap, a mistaken caption or a later addition. Run regression at every available date, compare the unchanged controls, publish a private failure ledger and choose the next failed test. The next decision is still inside round one. None of this waives the six acceptance gates.

## Next investigation after the fourteen-survey comparison

[Fourteen surveys](CITY_PHASES.md) revisits all four original areas, both airports, the campus, two decks, the ball fields, four islands and two additional park controls. The review found a second failure mode. A roof polygon over an apparent outdoor use may mark a real structure. Independently test elevation before removing it. Conversely a plausible footprint and a register year can obscure a visible earlier use. Keep the recorded, proposed and unresolved states separately inspectable.

**Round one remains open across all five boroughs.** Preserve all 31,440 area, period and topic questions. The 2,002 comparisons are observations tied to specific image windows. A photography gap cannot resolve a land-use question. All six review rounds still require their original evidence, historical, device, community and visual gates.

| Allocate concurrently | Obtain and test next | Hold back for challenge |
|---|---|---|
| Indigenous histories and early landscapes | Check named source communities, public permissions, jurisdiction changes, hydrology and landforms before suggesting any locations | Independent place-name review and community authority. Do not publish sensitive coordinates |
| Pre-1924 cartography | Extend the [Brooklyn sheet](CITY_EARLY_MAP.md) north to separate sheets covering Astoria and Charlotte Street. Compare printed ticks, original survey dates and revision notes | A street atlas or survey from another source family, with withheld intersections outside the fitted set |
| Five-borough photographs | In each borough sample a deindustrialized edge, a residential street and a park. Pair a dated view with its contact sheet, address history, camera direction and permitted derivative | An independent second view. Challenge duplicate prints, seasonal foliage, incorrect captions and changed addresses |
| Building and transit chronology | Recheck the Astoria gap, west Harlem construction, the Bronx track, Flushing demolition phases, Doubleday Lane lots and airport arms. Keep Arch shadow control and Boston Road and Eastern Parkway rail alignment open | Plans, permits, surveyed vertical sections and a second image per interval. Require distinct supports for construction and use |
| Infrastructure and storage | Recheck usage per edition before extending the added years to the other 254 windows. Partition private downloads by borough and source family, preserve stable cache keys and byte limits | Independent input and rights replay. Validate all gaps, blank scans and point intersections before accepting extensions |
| Viewer and access | Retain replay fragments, new-year fallback and same-camera swap tests. Check a real mobile browser on an authorized private host, including low-memory behavior and loss of WebGL | Test an authenticated viewer session separately from unauthenticated routing. Compare rendered pixels against the recorded evidence |

Use all available independent investigation and implementation slots, then rotate the people or agents who challenge the results. Keep an unaltered comparison for every correction. A second crop, zoom level, rendering or database derived from the first source is never a second witness. Log rejected and inconclusive cases before expanding coverage. Continue the existing R1 gates until each area and period has a reviewable decision. No release follows automatically.

## After the early map comparison

**R1 remains open.** Six USGS sheets now supply a map comparison across all 270 study windows. Preserve [the initial readings](CITY_SURVEY.md), [adversarial review](CITY_SURVEY_CHALLENGE.md), [coverage audit](CITY_SURVEY_GAPS.md) and [projection challenge](CITY_SURVEY_REGISTRATION.md). An apparent roof, a registry candidate and a specific historical building have separate evidence requirements. Keep the 31,440 research questions open. For every new claim save site, time range, source identifier, rights decision, location uncertainty, view parameters, rejected alternatives, reviewer and unresolved evidence.

| Parallel work | Next evidence to reserve | Failure that blocks acceptance |
|---|---|---|
| Original four pilots | Seek an independently dated Union Square southeast frontage, Astoria tract plan, Charlotte Street roof and vacancy sequence, and Grand Army Plaza ground and shadow control. Check the two rail questions separately. | A modern inventory date, matching shape or map symbol without an independent witness |
| Bronx and Manhattan | Pair earlier fire insurance or tax plans with period street names and unshared control points around Charlotte Street and the central park spaces. Include shoreline and rail corridors. | A feature chosen to fit the registration reused to test it |
| Queens and Brooklyn | Test Brownsville, South Ozone Park, Auburndale and Flatlands using lot records, independently dated photos and the original 1924 scan edges. Prioritize QN8492 for the missing aerial. | A repeated construction year treated as individual permits, or a blank, caption or stripe treated as ground evidence |
| Staten Island and harbor | Match fort plans and coastal surveys with water level, datum and exposure metadata. Challenge every edge-only sheet and keep rejected revised editions in the log. | A later shoreline used to assign the earlier land extent |
| Earlier eras | Work by waterway and period name from precontact through 1864. Check community authority before locating sensitive material. Separate contemporary artifacts from later illustrations. | Present-day areas or an empty source field used as evidence of absence |
| Recent eras and verification | Follow the seven- and fourteen-survey queues, expose coverage by period and source family, and seek larger-scale permitted views. Assign a new reviewer for controls. Repeat the compact and full browser checks. | The same imagery reused as corroboration, or emulation substituted for signed-in physical-device testing |

Use every available parallel slot for distinct acquisition, implementation and independent challenge work. Rotate who reviews each borough and preserve rejected inputs. Stop an individual acquisition when access or rights are unresolved and move to another permitted record. Keep all ages of every location visible in the queue. No round advances from a more complete sample alone. After each build inspect the rendered comparison, document the gaps, replan, test the revisions and retain both states under [the six-round program](PROGRAM.md). Human and community review is still required.

## After Block history

[Block history](CITY_BLOCKS.md) tests reported construction years across four dates in 270 windows. It preserves 80 detailed comparisons and [six stronger tests](CITY_BLOCK_OUTLIERS.md). In 67 views at least half the 1924 outlines depend on one reported year, 1920. Removing the entire group conceals convincing rows as well as doubtful geometry. Preserve both selections. Use the borough counts to choose the next investigation. The district index still has 71 unresolved references and 13 of its 41 county sheets still await visual screening.

Run separate teams for each work stream when available. Rotate each new interpretation to a reviewer who did not produce it. Maintain the complete 31,440-question matrix from precontact through the present, including sparse eras and boroughs. Record source family, per-image rights, exact crop, uncertainty, rejected explanations, before and after app captures and the next decisive record. Treat geography, skin, height, use and dates as separate claims.

| Next allocation | Build and challenge | Keep open until |
|---|---|---|
| Community and early landscapes | Work with the South Bronx packet and community-approved public landscape sources. Map permissions and naming conflicts before locating sensitive features. Seek dated water and grade evidence independent of the USGS editions. | Named human and community reviewers approve scope and interpretation. |
| Historic plots and roofs | In Queens Village, East Flatbush and Soundview inspect contrasting parcels inside each 1920 cohort. Check overlapping exposures for the bright band before interpreting the seven heavily affected Soundview outlines. Match historical house numbers and rear structures separately. | An independent address chain and two dated views distinguish structure, replacement and omission. |
| Borough maps and waterfront | Inspect the remaining Manhattan and Queens sheets. Resolve the two Fort Wadsworth references and obtain a dated fort plan. Compare Wallabout piers with a separately surveyed yard plan. | Withheld ground controls resolve adjacent structures, grade and shoreline uncertainty. |
| Four pilots and wider field | Revisit the 14th Street triangle, the Astoria garage pairs, 1519 Charlotte and the Eastern Parkway tower. Keep the Arch shadow test and both rail alignments open. Continue street and park photography in every borough. | Geometry and dates pass independent comparison in the built app with blank and partial imagery labeled. |
| Viewer and storage | Compare the production viewer and the private reader on actual touch devices. Recheck content digests, renderer budgets, storage isolation, band detection and access control. Split further editions before hitting the size budget. | The user can open and interact with the private preview. No public rollout without explicit release approval. |

These investigations remain in R1. Completion requires the full six-round [program](PROGRAM.md), including independent visual and historical acceptance. Preserve failed checks and release holds at every handoff.

## After the five-borough atlas

[Map pairs](CITY_SHEETS.md) completes initial visual screening of the 41 federal county sheets. Fifty-five comparisons now have a chart or census image, an aerial, a rendered view and a written limitation. A local comparison is still a hypothesis. The timeline exposes all 31,440 open questions, including eras for which only regional sources exist. R1 remains open and all six acceptance decisions remain outstanding.

Keep parallel assignments independent. Rotate source readers, implementation, historical challenges and browser review. On each pass freeze the inputs, capture a baseline, test an alternative against withheld evidence, inspect the actual rendered change, preserve rejected cases, and select the next tests. New work should follow the largest remaining evidence gaps.

1. Seek prints and adjacent pages for the seven [district anomalies](CITY_SHEETS_DISTRICTS.md). Keep the two weaker leads separate. Recheck county and printed numbers before changing any link. Resolve 41-1695 independently.
2. Use an independent harbor or fort survey at North Brother and Governors Island. Challenge both a local and a wider comparison with controls outside the fitted area. Repeat on the Narrows and the 1924 Wallabout slips. Treat related Hilton drawings as a single source history.
3. Seek independent dated permits, certification, plans or clear street photographs for QN07 and QN10. Compare the UN waterfront 1951 shadow with contemporary sectional plans. Never drop a whole reported-year cohort based on one ambiguous date.
4. Revisit each of the five [mobile windows](CITY_SHEETS_QUICK.md). Preserve the Arch opening, Charlotte junction residual, Astoria garage questions and Union Square seam. Test the grounds at Snug Harbor separately from the institutional district. Continue seeking verified rail dates and independent Arch shadow controls.
5. Preserve the early landscape and community review lanes, including the South Bronx review packet, date uncertainty, consent and restrictions. No outreach, dissemination or sensitive location reconstruction follows automatically from a period search.
6. Recheck mobile usability on physical devices, especially small targets around Hart Island and Ferry Point. Verify owner access independently of renderer success, retain a portable recovery path and keep development preview files separate from any public release.

Apply the original round gates to the entire geography and period matrix. No area, time, license or device gap is waived by sample counts.
