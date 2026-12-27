# Union Square • Can a demolition leave a facade and a merger leave two roofs?

**Keep both hypotheses open.** For MN03, municipal filings document temporary support for an existing historical facade as well as demolition and a new building. For MN13 and MN19 the single outline used by the current inventory masks two very different pre-merger heights. Neither case should be reconstructed by copying the current extrusion into earlier years. The viewer and assets are unchanged.

## What changed and where

**MN03 · block 843 lot 39.** The R1X scene calls current BIN 1091051 “14 EAST 16 STREET”. The reviewed files and point 5212040 instead reference 16 East 16th. The point lies inside former 1016077. Keep the alternate numbers visible with their source, without assuming identical entrances. In DOB legacy filings, two older NB 121206408 rows even have a seven-digit BIN in the BBL field. The block and lot query independently recovers the job. A strict ten-digit BBL-only search would lose that side of the transition.

| Date on file | NYC DOB evidence | What that can establish |
|---|---|---|
| 2019-10-10, 2020-06-02/03 | NB 121206408, documents 01, 02 and 03 | Pre-filing and separate foundation and excavation support descriptions. Document 03 appears under both BINs. |
| 2020-09-18 to 2023-12-06 | NOW M00400453-I1, structural bracing, LOC issued | Six existing and six proposed stories for this scope. The job explicitly describes temporary support for the remaining historical facade. Structural permit M00400453-I1-ST issued 2021-03-30 with later entries through 2023-05-08. Signoff cannot establish what survived to completion. |
| 2021-09-16 to 2023-05-19 | DM 123923102 | Permitted and signed off under 1016077. Keep the physical survival question separate. |
| 2022-01-12, 2022-05-25, 2022-09-22 | M00601680-I1, M00669170-I1, NB 121206408 | Temporary material hoist, temporary ramp and NB permit under 1091051. These are compatible with a work site in the 2022 layer. |
| 2023-12-04, 2024-02-05, 2024-12-20 | M00294911-I1, OTI, prior R1Y NOW CO | Structural work linked to the NB, former outline entered as Alteration and new address point created, then initial CO record. No exact roof date. |

In the 2016 and 2018 views the central dark roof and stepped setbacks are similar. In 2020, a grid of pale thin members and reddish surface at the north street frontage contrast with a dark central volume. The **2022** high-detail view has a pale broken interior, several radial lines toward the north edge and shadow along the eastern edge. Its appearance is consistent with major work. Those lines cannot identify specific braces or prove a facade still stands. In **2024** several straight raised edges, equipment and deep shadow interrupt the older roof pattern. The neighboring bright eastern roof with a circular fixture gives a useful orientation check. Do not issue a completed-state assertion from this image.

**MN13 and MN19 · block 847 lot 27.** A building-scale DM was not found in the bounded lot and BIN queries. A1 123502192 document 02 calls for structural changes across floors and document 01 cites use on floors 2 through 10. M08040228-I1 is explicit about construction and demolition modifications on floors 2, 3 and 8–10. It reports no use, egress or occupancy change. GC permit entries are dated 2023-02-22 and 2024-06-04, signoff 2025-01-30. Treating a text search for “demolition” as a removal would create a false endpoint. But treating this as purely clerical would also miss real work.

- The 2026 snapshot name “33 EAST 18 STREET” needs qualification. For 1080755 the new point query places 35 East 18th and 32 East 19th inside MN13, and 36 and 38 East 19th inside MN19. Number 34 East 19th lies nominally in MN13, only 0.12 m from MN19. These point assignments are spatial diagnostics. Number 33 has separate historical filing support below. All five records were modified on 2024-02-27, the paired Merged edit day. Numbers 32 and 36 were also created that day. This is one related municipal record chain.
- The two narrow strips abut a broad pale rectangular roof with a small central square to the southeast. The pair of tan disks on the eastern strip and a light rectangular structure farther north remain recognizable across 2020, 2022 and 2024. The western strip changes internally before the merge. A broad dark surface immediately west in 2016–18 gives way to a complex pale roof. Check **888 Broadway**, neighboring BIN 1016154, before assigning that work to the subjects. A2 122964738 covers roof and lower-floor work, signed 2020-10-20. A1 123502183 proposed a penthouse and vertical enlargement from 107 to 124 ft. These records cannot date either disputed strip.
- For 38 East 19th the same 1080755 has competing descriptions. A1 123502192 gives ten stories and 144 ft. M08040228-I1 gives ten and 120 ft. M01022950-I1 gives seven, structural modifications permitted May 2024. M01054489-I1 gives ten and 144 ft the following month. Differences can reflect scope, definitions or form errors. A single 151.26 ft OTI roof field cannot resolve them.

## Frozen test and counterexamples

The 2024 visual context and prior filings were known. The design preceded the new tile and filing checks. Scores are one minus Pearson correlation of same-position luminance over each polygon eroded by two metres. Lower is more alike. Each site uses a fixed 256 px window at XYZ z18. Local UTM 18N points are spaced 0.5 m apart and sample the containing Web Mercator pixel. There is no fitted displacement. The comparison roof is the closest other current same-block polygon of at least 300 m², excluding the highest-overlap current candidate and breaking ties by UID. The combined polygon is eroded after union.

| Area | Samples | 2016–18 | 2018–20 | 2020–22 | 2022–24 |
|---|---:|---:|---:|---:|---:|
| MN03 | 2292 | .138 | .611 | .922 | .728 |
| Adjacent 1016076 | 1408 | .405 | .609 | .460 | .591 |
| MN13 | 1938 | .324 | .540 | .525 | .099 |
| Adjacent 1016148 | 1531 | .113 | .282 | .197 | .069 |
| MN19 | 870 | .117 | .935 | .272 | .155 |
| Adjacent 1016153 | 772 | .944 | .968 | 1.064 | .314 |
| MN13 ∪ MN19 | 3298 | .276 | .689 | .472 | .124 |

Both recent MN03 scores exceed its earlier scores and contemporaneous neighbor. Both merger components score below MN03 in both recent windows. **The score alone fails as an event detector.** MN19 in 2018–20 and its strongly shadowed neighbor in 2020–22 exceed the MN03 peak. Negative correlation produces values above one. The neighbor's mean intensity varies from 48 to 101. Flight geometry, illumination, image processing, partial shadow, adjacent work and occlusion remain uncontrolled. The samples are spatially dependent. No significance claim follows.

## Separate 2017 height challenge

Exploratory follow-up prompted by the conflicting seven and ten stories. I replayed the NOAA coastal LiDAR EPT 9306 packet method from R1N on these three footprints. The cross-check uses NAD83(2011) UTM 18N and NAVD88 metres, excludes withheld returns, limits elevations to −3 through 120 m and subtracts the six-metre exterior ring median of ground-class returns. This is an independent sensor family but uses the same historical masks. GPS flags and raw ranges disagree, so the 2017 collection label supplies the epoch, without an exact day.

| Former part | First returns 1.5 m inside | Height above local median, P10 / P50 / P90 m | Scene former / current m | Absolute median 4 m inside, m |
|---|---:|---|---|---:|
| MN03 | 11,349 | 4.81 / 21.48 / 22.84 | 21.34 / 31.39 | 33.64 |
| MN13 | 8,480 | 30.66 / 31.07 / 34.34 | 31.39 / 46.10 | 43.62 |
| MN19 | 4,022 | 44.15 / 44.65 / 46.97 | 46.02 / 46.10 | 56.89 |

**MN13 and MN19 differ by 13.27 m even in their deeper cores on the same vertical datum.** Local ground medians differ by only 0.30 m. A single 46.10 m extrusion backdated to 1900 is particularly weak over MN13. Keep the visible step as a 2017 comparison hypothesis. The low MN03 tail also argues against assuming a uniform roof. These are returns from all surfaces in the mask, including roof furniture and low sections. They cannot by themselves assign stories, wall planes or new effective dates.

## Local replay and rights

Run from the checkout with the pinned private input directories. Reused R1B tiles and the 20 new z18 and 96 z20 files are indexed by the manifests in the private cache. Receipts include each tile path, URL, center and hash. The six zoomed views are additional renderings of the same mosaics and contribute no extra dates.

```sh
D=research/r1/twentysixth/manhattan
S=/workspace/scratch
python "$D/challenge.py" "$S"
python "$D/survey.py" "$S"
python "$D/inspect_window.py" "$S" MN03 2022 20 | display -
python "$D/inspect_window.py" "$S" MN1319 2024 20 --outline | display -
```

The inspection command emits a private PNG to stdout. Use 18 for the five even years 2016–24 or 20 for 2020, 2022 and 2024. Yellow is former and cyan is adjacent comparison. At z20 the 720 px windows center on global XYZ pixels (79045304,100903096) and (79047224,100901868). The local scene never shifts to improve agreement. The 1924 and 1951 seams stayed out of all measurements.

NYC OTI ArcGIS item metadata cites [city terms](https://www.nyc.gov/home/terms-of-use.page). The 2016 capture range is March 26 to April 5, 2018 April 14 to May 2, and the 2020 metadata cites the NY State Orthoimagery Program. No precise parcel flight dates are established. The 48-result OTI catalog query found no later matching 2025 or 2026 map service. Treat imagery as private comparisons only. The two key current DOB data sets are [NOW jobs](https://data.cityofnewyork.us/resource/w9ak-ipjd.json) and [permits](https://data.cityofnewyork.us/resource/rbx6-tga4.json), with bounded non-applicant fields and the public city records pinned in receipts.json. The [NOAA EPT](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/9306/ept.json) packet hashes and URLs are in survey.json. No imagery or point data are committed.

**Address countercheck.** The initial numeric BIN wildcard query failed (HTTP 400, retained). A corrected numeric range query returns 12, 16 and 18 East 16th and 35 and 37 East 18th, with neither 14 nor 33 in these point results. However, legacy filing query streetjobs gives 120734278, 120794462 and 120808126 at **33 East 18th** in 2011 under former 1080754, and 103947348 and 121035897 at **35** in 2004 and 2012 under the same former BIN. Preserve 33 as a filing alias for MN13, without labeling the entire merged volume a continuous 33. For 14 versus 16, only 16 surfaced in the bounded application search.

The replay matched 159 source and input hashes and 42 survey packet or metadata entries. All four coverage rows loaded open. No approved drawing pages were obtained. Next inspect the stamped facade bracing and foundation sections, and commission no height change until independent post-work roof measurements distinguish the two strips. No outreach or release.

## Independent browser-frame challenge • build B

I inspected all 13 supplied Union Square JPEGs for MN03, MN08, MN13 and MN19 in `r1z/b/capture` against the scene footprints and the source findings above. Pack index SHA-256 is `7ed586511d88f692c3a6322c89b8f1d6ef69d7d4053ad5cffbc1f84256344183`. The 52 panels comprise 16 clean views, 16 former outlines, 16 largest intersections and four alternate views. The 13 image hashes match the browser report. I independently repeated the R1Y screenshot stroke test on these 36 overlaid panels. Each of 20,516 in-frame boundary samples had the expected gold or teal within three pixels. This checks the selected polygon and placement only, with the same threshold limitations as R1Y.

- **MN03.** The 1924 hatched band is below the outlined subject. The 2024 stepped and shadowed site agrees visually with the larger OTI window. The statement about bracing and the warning against full-clearance inference are supported by M00400453-I1. The work description is on the filing linked to the permit. There is no confirmation of the finished facade. Recomputed current coverage 99.794% and IoU 89.539% agree with the card.
- **MN08.** The alternate correctly occupies the southeast cutout of the larger teal comparison. For BIN 1087083, footprint 1295940, coverage is 20.662% and IoU 20.637%. For 1009217 the corresponding values are 79.243% and 79.224%. The rounded percentages on the screen reproduce. Both scene components carry the address 842 Broadway. NB 101247312 instead names 140 Fourth Avenue for the alternate. The 1996 smooth pale area cuts across both present-day shapes. The same-lot DM number is accurate, but its unprinted September 1995 signoff precedes the 1996 start and cannot supply the missing end. Preserve that caveat when reading this card.
- **MN13 and MN19.** The two gold geometries and one larger teal outline are correct. The wider MN13 frame shows the whole comparison and both early seam exclusions. MN19 clips 6.584% of the teal shape, correctly reported as 6.58%. Shared fractions of 66.718% and 33.282% are plan areas. They say nothing about a common roof elevation. The 2023 filing referenced on MN13 uses 1080755 and 38 East 19th on the shared lot, so the selected-floor work cannot be localized to former 1080754 from this evidence. The filing describes modifications on specified floors. “Interior” is a plausible reading, not an explicit scope exclusion for all exterior work.

No switched traces or materially incorrect overlap figures were found. The four browser epochs omit the 2017 survey and the 2020–22 work sequence. Those remain separate controls, with the historical intervals unresolved.

## Independent review of C and the additional evidence strips

I compared the supplied C captures with the private book and the source mosaics. Explore index SHA-256 `f27535615ade5324961dd3a7ee66eea6c001cf68dcb0b0ba93b95b7d13d7444e` agrees in both browser reports. Across all 19 Manhattan records the 228 individual canvas hashes (57 groups of four, including MN08 alternate) are unchanged from B. This comparison concerns the panels only. Labels and surrounding controls do change.

**MN08.** The desktop alternate button and the scrolled narrow view both now identify the teal outline as 2026 BIN 1087083. The southeast part remains in the same place across all four images. In the book the large comparison and alternate are separate, with no apparent transfer of the entire 1996 pale surface into the alternate. The mobile footer names both UIDs and percentages. The book's statement that the same-lot demolition predates the recorded start is supported by the 1995 signoff. The Explore card still requires looking up that timing separately. Keep the 2026 reference date distinct from a construction or occupancy date.

**Six distinct late aerial images.** MN03 has the expected dark center, work exposure, then a broken pattern of raised edges. MN13 and MN19 share the same window with the paired tan disks and the broad pale southeastern neighbor. Their repeated strip contributes one sequence. The enlargement does not label individual roof sections. In the small main card views the gold and teal overlays remain useful to orient the reader, especially since the MN19 main window cuts off 6.58% of the teal comparison. Reading the later images alone cannot assign the permitted work to one side.

I tested the nine rendered strip positions against all three z20 years for the corresponding site. For each 1104 × 516 JPEG, take 351 px squares at x = 19, 378, 737 and y = 81 (80 for MN13). Convert the original 720 px window to grayscale and resize to 351 px with Lanczos. Remove ten pixels at each edge of both grayscale images before comparing. Pearson correlations with the labeled years were 0.9975–0.9987. The strongest wrong-year comparison was 0.9098. No panel was reversed or transposed. This test checks the exported image sequence only. It does not register an aerial to a historical building.

**Caption check.** In book HTML hash `6410415e34e014aaa286c8ebc3e8adcdb77dd01b8866c0fe8d380e26135294a7`, the statement following three MN03 filing numbers about different street numbers could imply disagreement among those filings. All three use 16 East 16th. The divergent 14 is the scene label. M00400453-I1 identifies the filing, with -ST on its structural permit. The MN13/19 captions describe interior work. The record explicitly specifies selected floors under a general construction permit, without separately certifying the extent of exterior work. These distinctions were flagged during review.

**Open priorities, in order.** Obtain the stamped support detail, facade sections and a dated completion view at 16 East 16th before modeling partial retention. For 847, compare an independent post-work survey of both roof planes to the 2017 cores and locate the selected floors on the approved plans. For MN08, use a contemporaneous block plan and closeout documents to test the 1995 demolition against the 1996 new-building filing and the Fourth Avenue alias. None of the image comparisons closes those questions.

**Follow-up.** I read the revised strings in `scripts/r1z_book.py` after reporting the caption issue. MN03 now separates the three filings from the scene address, while MN13 and MN19 refer to selected floors. These revisions match the evidence. My screenshot and image-order checks refer to the earlier book hash above. The refreshed book frames were not present when I finished this review.
