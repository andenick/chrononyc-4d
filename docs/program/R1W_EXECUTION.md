# R1W · Reading shadows

**R1 remains open. Zero of six rounds accepted.** This twenty-third investigation fixes a rendering ambiguity in the pilots and rejects an apparent historical calibration. [Replay](R1W_REPLAY.md) · [Brooklyn sources](R1W_BROOKLYN.md) · [Charlotte Street, Union Square and Astoria](R1W_AREAS.md) · [Independent geometry and visual review](R1W_VALIDATION.md).

## Is a dark area on the pavement evidence for the solar clock?

A photograph retains the light at exposure. The old map shader responded to the solar clock by changing global brightness. Although the mesh accepted shadows, its shader did not sample them. The [frozen test](../../research/r1/twentythird/receiver.json) uses a box and the released Arch with ordinary color and depth writes suppressed. A north-up camera sees only what reaches the ground. Use the 1924 map as a negative control. Never cast an additional historical shadow onto that image.

The new **Study simulated ground shadows** control replaces the picture with a neutral plane 18 cm below the local model datum. It shares the pilot grid and omits relief, street paint, aerial comparison and texture effects. Only loaded shadow casters within the light's finite bounds contribute. Buildings and ornaments may be partial. The plane remains light at night, when direct shadows disappear. An area switch exits the study. Returning to the aerial requires a new opt-in for estimated rails.

| Trial | What failed or changed | Result |
|---|---|---|
| A · legacy | Ground-only pixel pairs with and without the two casters | No detectable response at five daylight settings. Keep the photo fixed. |
| B · separate receiver | Three shadow lookup on the level mesh, raw single-sided test materials | False holes, including about 37% missed interior samples in the June box test. The app's building materials were already double-sided. |
| C · match the app | Use double-sided casters in the fixture. Keep resolution, frustum and bias fixed. | All interior points covered. 131 changed pixels across the ten daylight comparisons lay beyond the 1.5 m limit. |
| D · isolate filtering | Change the 1024 map's sampling radius from 1 to 0.15 only in study mode. Restore 1 on exit. | All interiors covered and zero changes beyond the outer limit. All deliberately shifted predictions failed. Midnight stayed clear. Each photo was restored byte for byte. |

The tolerance was frozen before viewing results. The fixed-precision triangle union and independent floating-point union used different inward buffers. A test initially assumed both had 81,425 interior samples. [Reconciliation](../../research/r1/twentythird/verification/compare.json) found zero mismatches for all five unbuffered Arch silhouettes and all five outer envelopes. Four inward buffers differ near fine model boundaries. The two denominators are 81,597 and 81,425. Both had zero missed core samples. The full edges still differ from mathematical silhouettes. At half contrast, overlap divided by union ranged from 0.970 to 0.998. None of those scores verifies a historical shadow.

## Source challenge

- **Eastern Parkway.** The Warren figure and podium are visible on the 1896 Parks report's printed page 35. The listed overall height is 17 ft 6 in. Its possible 4.99 m shadow and the Arch occupy one 1924 mosaic tile. Projecting from this independent candidate misses an earlier Arch tip by 2.19 m. Choosing a point two native rows south at Warren alone increases the miss to 6.54 m. Unknown ground slope, exposure, tip identity and registration remain decisive. The 1896 report describes northern track work. Its plaza plate shows a proposal. Neither establishes the eastern surface line.
- **Charlotte Street.** The 1924 school and court windows show multiple dark bands, with the school readings differing in direction by about nine degrees but overlapping under endpoint uncertainty. Later aerials alter the roof and pavement contrast. A story count cannot resolve historic roof height.
- **Union Square.** MN1 uses an apparent offset of about 15 m. Assigning 57 m to this vertical caster over level ground gives a solar declination of about 33°, physically inconsistent with seasonal limits. The 1910 image and modern filings describe different fabric. The bright seam in MN3 and MN4 remains visible.
- **Astoria.** Nearly parallel marks at 36th Street do not identify an exposure. The ambiguous southwest reading near 33rd Street is closest to a modern southeast outline. Avoid that automatic assignment. The elevated structure in QN4 is separate from the target junction.

No camera or model was shifted, no date was assigned to a flight, and no vertical or plan calibration was promoted. The Arch remains locked at zero window alpha.

## Built review and corrections

An initial reader failure came from conflicting SVG visibility settings. The missing marker was corrected and all 328 checks passed at 320, 390, 768 and 1360 px. After independent visual review, the final edition names the Warren endpoint explicitly, labels MN1's assumptions, shows full titles outside narrow selectors and rounds measured offsets. Reading ranges reflect endpoint choice alone. All 328 checks passed again. The 82 image captures at 390 px remained byte-identical across the wording change. They comprise 16 locations at three dates, 16 cue views, six historical pages and 12 simulation views. The three ambiguous single points have no invented second endpoint.

In full-pilot inspection the morning Arch shadow leaves the camera frame. Use the isolated north-up view for its extent. The normal angle does not show every caster. All ten state tests, keyboard exit and area reset passed. The eight pilot captures used 66, 66, 138, 165 and 187, 101, 125, 223 draws with no console or page errors. The two monument picks in 3D and on the minimap succeeded. The 49 optional textures loaded on demand. Forty rail pairs survived unchanged. All tests used software Chromium. The compact comparison reuses the 63 verified R1V files.

Research 22/22, Wave 6 5/5 plus 11/11, policy 279 tiles with five protected structures and no violations, and pytest 306 before and 312 after. Six independent geometry tests also passed. One Python dependency warning and the Vite chunk-size warning remain. Release data still measures 14.68 MB active and 19.01 MB total. The private full and compact trees weigh 81,060,146 and 47,080,313 bytes, respectively, and do not qualify for release.

## Replan within R1

1. **History and survey.** Find the original 1924 frame or flight strip, camera fiducials and acquisition log. Reserve independently surveyed pavement, plinth and staff controls. Challenge ground grade and caster identity before any solar fit. Seek the 1924 Union Square corner elevation, school section and Queens parcel history. Keep service changes, new paving and track removal separately dated.
2. **Implementation and review.** Inspect off-screen caster loss, contact with the level plane, partial geometry and low solar angles. Compare a grade-aware receiver against an independently surveyed test patch before changing the level model. Keep masks and physical-device results separate. Close the remaining building, chronology, registration, device, budget and community gates under the program before crediting a round.

R1T–W indexing now has 89 observations in 80 of 480 cells. All 480 are open. This index measures documented observations across these investigations only. Cloudflare deployment remains held. No Drive uploads, outside contact, GPU runs or cold-vault operations.
