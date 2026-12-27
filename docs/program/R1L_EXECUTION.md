# R1L · What can we see from the street?

**Round 1 is open. Zero of six accepted.** The private viewer now puts eight street-level model studies beside dated images. The strongest new evidence is a pair of Brooklyn photographs published in 1905 and a six-building Union Square frontage published in 1910. They expose disagreements in the existing geometry and coverage. Both revisions are optional. The default model and public assets are unchanged.

[Open the viewer locally](R1L_REPLAY.md) · [Arch and school evidence](R1L_PILOTS.md) · [Six fronts and the Queens exclusions](R1L_ATLAS.md) · [Independent camera review](R1L_INDEPENDENT.md)

## Reading the comparison

Select **Compare street views**. The left panel shows one date in the model. Choose a different image at right. The dates are independent. The year on a published photograph is a bound on the exposure, and June 15 is a model sample. **Full page** exposes the surroundings and printed captions. The two publication years are not exact construction or photography dates.

Ochre marks the selected building. Teal marks simplified bronze masses. Gray includes other visible modeled buildings. **Isolate** removes those neighbors. **Silhouette** checks which subject pixels survive. **Original test** deliberately replays a camera that can lie inside another building. If the same target disappears in isolation, check its date and admission before inferring an empty lot. The fixed eye is 1.65 m above a flat test plane. No camera solves, street access, calibrated light or ground elevation follow.

The [reserved design](../../research/r1/twelfth/street/design.json) preceded the build. The [85 capture pairs](../../research/r1/twelfth/street/captures.json) span 31 subject dates at two aims, 16 original tests and seven additional archive or alternate views. I reviewed all [13 sheets](../../research/r1/twelfth/street/visual.json) and the separate full pages, mobile states and failure captures. **11 pairs use street prints, 74 use aerial locators**. The aerial count breaks down into 22 from 1924, 14 from 1951, two from 1996 and 36 from 2024. The overhead ring locates a study point. It cannot verify a façade. None of the outputs is certified historically correct.

## What changed after looking

| Subject | Reading in the built app | Decision and remaining disagreement |
|---|---|---|
| P.S. 61 · 2009865 | The 1924 and 1951 overhead views place a roof behind the yard. The farther study frames the projecting wings. | Exclude an earlier school with the same number at another site. Wing dates, yard fence and doors need direct evidence. |
| 1500 Boston Road · 2010278 | The 1924 date withholds the model. A curved street and corner are visible in 1996 and 2024. The first close eye filled the frame. | Move the eye opposite the short frontage. The top is still cropped. Check curved bays with a dated exterior and roof section. |
| Memorial Arch · 3347227 | B hid the passage in the southwest view and nearly buried the roof figures. C shows the opening and the raised groups on separate supports. | Increase camera distance, separate bronze visually and compare from both sides. The north pair stays identical. Its empty pedestals look low. Keep the study optional from 1905. |
| Central Library · 3029665 | January 31, 1941 withholds the subject. The next day shows the portal. The later aerial locates the broad wings but cannot date the portal. | The new eye reveals the portal and partial wings. Keep stairs, width and later work unresolved. |
| Union Square Savings Bank · 1017788 | The 1951 model omits the bank although a roof is visible. In 1956 the combined mass appears. | Separate the 1955 addition before admitting an earlier body. Keep the current combined geometry out of earlier years. |
| Bank of the Metropolis · 1078701 | In the 1910 print six fronts stand together. The filter withholds 37, 39 and 41. A background block appears through the gap. | The new sidewalk camera frames the row. The bank remains partly obscured. A caption names all three withheld records. Never infer demolition from the gap or from “vacant” on the print. |
| 33-02 31st Avenue · 4008898 | The southeast site is blank in the 1924 model, then visible in 1927. The aerial cannot fix which month the change occurred. | Keep the conservative filter. The first southwest sight line meets a neighbor. Use the opposite sidewalk. |
| 33-01 31st Avenue · 4009053 | The northeast mass is visible in 1924. The original eye is inside BIN 4009007. Isolation recovers the subject. | The new eye shows the short elevation. Keep the Astoria Extension station image out of this corner. No storefront or door count is resolved. |

The Arch’s alternative raises the south groups from 3.60–11.40 to 9.906–16.40 m. It adds 220 support triangles, changes 80 bronze vertices, and leaves roof geometry and every original stone vertex intact. The measured change affects 22,042 pixels in the new southwest comparison and zero in the north view. The print still suggests higher positions. The roof orientation and detailed sculpture remain open.

At **41 Union Square West**, the neighboring building at the right, choose the 2026 snapshot and test the split roof. The modern inventory uses 60.45 m all the way to the street. The 2017 profile supports 42.6 m near the street. On 943 independent interior returns from 2013–14 the split lowers mean absolute error from 14.005 to 1.708 m. Across 1,270 edge returns the residual is still 15.808 m. Keep this out of historical dates. Modern elevation does not reconstruct the missing 1910 fronts.

## Filing evidence

[Six NYC Open Data responses](../../research/r1/twelfth/street/filings.json) pair each record pull with an independent grouped row count. They cover HPD registered buildings (kj4p-ruqc), DOB legacy jobs (ic3t-wcy2) and DOB NOW (w9ak-ipjd). Each query is limited to the eight BINs. A count mismatch or byte change rejects the local input. Positive existing values are retained without averaging. A single job can have several filings. The counts are rows, not independent observations.

| Subject | HPD / legacy / NOW rows | Stories reported | Existing feet reported |
|---|---|---|---|
| School | 0 / 53 / 11 | 5 | 55, 83 |
| Boston Road | 1 / 12 / 5 | 6 | 60, 65, 70, 80 |
| Arch | 0 / 0 / 0 | — | — |
| Library | 1 / 102 / 62 | 4, 5 | 45, 62 |
| Savings Bank | 0 / 41 / 44 | 4 | 49, 50 |
| Metropolis | 0 / 72 / 51 | 16 | 146, 160, 165 |
| Southeast | 1 / 8 / 3 | 3 | 30 |
| Northeast | 1 / 18 / 0 | 2 | 20 |

The 486 rows provide checks on plausibility. They do not resolve surveyed heights, different building portions, exact roof details or original construction. The viewer includes aggregate values only. The [Brooklyn](../../research/r1/twelfth/pilots/plates.json) and [Manhattan](../../research/r1/twelfth/atlas/plates.json) manifests record the private U.S. public-domain rationale, exact JPEG digest, URL, credit, crop and orientation. No external image fetch occurs in the app.

## Retest and limits

- A tested poses before the corrections. B added the reversible geometry and moved the Manhattan observer off the road. C moved both Arch observers, separated bronze colors, and clarified the missing Manhattan records. B and C each recorded 85 pairs and 205 files. Ten model buffers changed, all for the Arch. All 12 withheld captures remain recorded.
- Independent CPU projection and depth tests checked 81 poses in context and isolation. C passed 162 masks with minimum intersection over union 0.992981 and no disagreement beyond the one-pixel rim. Both optional studies restored their original pixels. The checks use shared geometry and cannot certify a historical pose.
- Chromium 156 exercised date changes, retries after corrupted JPEG and GLB responses, context loss and recovery, Escape, reopen and area navigation with zero console or page errors. An early 320 px Astoria screenshot showed an incompletely painted lower panel after scrolling. Waiting for repeated identical frames showed all controls and credits. The three packages then matched for all 20 captures each. Some closed selects truncate long labels at 320 px. No physical handset was available.
- Strict research 22/22, Wave 6 5/5 and 11/11, policy 279 tiles and five zero-window locks with zero violations, and 234 tests passed. The [51-file comparison](../../research/r1/twelfth/street/compact.json) uses 39,196,579 bytes. The full default review tree is 73,172,687 bytes and remains above 45 MiB. Public Cloudflare Pages and R2 remain HELD. No Drive upload, outreach, GPU run or community decision occurred.

## Next work inside R1

1. Reserve independent exposures and written site identities before fitting the six unverified street subjects. Prioritize the original school address, Library construction and corner-store views in Queens. Record unsuccessful searches and item-level restrictions.
2. Separate the east bank’s rear addition and trace each 37–41 west-side identity through directories, demolition records, plans and dated prints. Test a holdout profile including ledges and roof edges. Keep unknown phases absent.
3. Compare the Arch against an independent dated section, undistorted front and side views and a timed shadow control. Check northern supports and sculpture orientation separately. Do not shift the site to match an image.
4. Rebuild and repeat the relevant historical, camera and device challenges after each change. Carry forward ground registration, transit, source completeness, physical phones, performance, restoration, vault and ethical review gates in the [program](PROGRAM.md). The new study closes none of those larger gates.
