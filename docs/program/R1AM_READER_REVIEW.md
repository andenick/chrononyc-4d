# R1AM · Independent reader and viewer check

**Use the corrected reader.** The first build described the 1924 map as a later view even on three Astoria observations from 2000 onward. I flagged the reversal after inspecting the mobile HPD card. The revised title and neutral map disclaimer resolve it. The decoded observations, citations, maps and images are identical across builds. All observations remain open.

| Private artifact | SHA-256 | Evidence checked |
|---|---|---|
| Pages.html | `9f065bec76b9991a0159b05d4801b8376f68e5cccbf29d33ed7340b01f7279be` | current/pages, before correction |
| Read.html | `eeb517893e35acc8fff0145991d7e78e0218e88b0d87293e8377f9fe954de337` | current/read, after correction |
| site/index.html | `e643df7a4d59a575191b197cf341a7a03551c2e4b967a85f9f8dddb8c989bbdb` | current/areas, reader, shelf, retry |

## Independent reconciliation

I parsed each HTML data object using Python JSONDecoder, decoded the JPEG data URLs, recomputed SHA-256 and compared the full observation key, report, limits, next check, open status and ordered citation records to the [R1AL](../../research/r1/thirtyeighth/) and [R1AM](../../research/r1/thirtyninth/) CSVs and the four index-pinned catalogs. Each additional page matched the corresponding private cache byte for byte. For each width, area, zero-based note and citation index I checked the saved screenshot digest and exact citation hash against the decoded record. Both reports passed, with 210 of 210 matching frames per build and empty error lists.

| Area | All catalog observations | Reader subset | New in reader | Citations | Text positions |
|---|---:|---:|---:|---:|---:|
| Charlotte Street | 118 | 9 | 3 | 16 | 0 |
| Eastern Parkway | 124 | 8 | 4 | 14 | 0 |
| Union Square | 205 | 10 | 3 | 32 | 5 |
| Astoria | 187 | 35 | 15 | 43 | 8 |
| Total | 634 | 62 | 25 | 105 | 13 |

The 92 scan positions resolve to 66 distinct page images, all used. Ten added page links point back to six OCR positions on five observations, using eight distinct pages. Each retains its exact earlier digest and edition. The remaining seven text positions are one regional account and six municipal lookups in Queens. No scan is implied for those. The separate live and offline archive filter counts agree in all 72 comparisons after translating the internal locator and trace filter names. I checked the 40 archive screenshot digests and paired source and label fields. The live and offline layouts differ.

## Page readings and limits

I visually inspected all eight distinct OCR companion pages. Riker p325 item 10 ties the Sunswick Creek mill account to the pre-Revolution move and records the death on 9 February 1818. The printed line supplies no operating log. The Council petition at VI p727 continues over the broken word onto p728 and ends with a referral. It does not name the grocer. VI p682 puts 25 by 100 feet on Delancey Street. VII p275 places the referral before the new October 12 meeting despite its running head. On p278 the dock widths occur above a separate lease and the Broadway and Bowery map report. VI p602 supplies Jackson's petition alone. Longworth p186 has two Dunham entries at 45 Broadway six years after the permit. A linked page can challenge an identification.

For the pilots I read the 1500 and 1510 Boston Road directory crops, inspected Jesup pp56–57, 59–60 and the intervening chart, the two Bedford maps and Brooklyn Parks pp6 and 18–19. The chart's printed survey attribution cannot date a later division. The 139 replacement trees fall under Eastern Parkway. Six basins appear in the separate Ocean Parkway discussion. Neither locates individual features at the Arch.

I visually sampled nine saved reader frames per build across all four areas. In the revised 320 px series I checked Queens 33-0 and 28-1, Manhattan 05-1, Bronx 08-1 and Brooklyn 06-0. At 1280 px I checked Queens 34-0, Manhattan 08-3, Bronx 03-1 and Brooklyn 07-0. The corrected warning appears on the current municipal records. Manhattan Text 2 points to scans 6 and 7, Queens Scan 2 back to Text 1. The directory needs enlargement. The saved phone frames are full-page captures, with sources below the first screen. The QA driver tested enlargement, keyboard citation switches, map expansion and focus return. I did not launch another browser or test physical touch.

## Camera continuity and negative controls

All four embedded area maps equal the matching 1924 imagery and 1924 record captures. Against R1AL final, all 20 area states and images and all 128 shelf states matched exactly. Seven shelf JPEGs differed. I inspected those seven, comprising Charlotte notes and direct view at 1280 plus two mobile zooms, two Brooklyn 1280 enlargements and one Manhattan 1280 enlargement. The notes difference was confined to x 1087–1104 and y 367–395. The enlarged references show the expected pages or photograph. I have no evidence of a changed geographic camera from these pixel differences.

All six Brooklyn retry captures matched the previous states and JPEGs. I inspected each and checked its separate PNG digest. At both 390 and 1280 widths the bad model produced an explicit warning, withheld selection and zero meshes. Retry showed one mesh with estimated piers. Switching back kept one mesh with the comparison off. Within each sequence the camera and 1924 aerial stayed fixed. The 1892 study and aerial remain 32 years apart. This tests a corrupt GLB, not recovery from a damaged offline reader file.

I challenged the Python binding functions in memory using the real Queens citation. A wrong OCR digest, changed edition and page bytes paired with a different digest were rejected. A **different valid page from the same edition** (p161 with its own URL and digest but p325's locator) passed the isolated edition check. This is a limit of automated checks. The actual reader uses p325 and its correct bytes. Keep visual page review and avoid treating matching edition IDs as proof of a passage, placement or historical acceptance.
