# R1AN · Independent scan and scene review

**All 12 new observations in the Bronx, Brooklyn and Queens remain open.** I found no page swap in the 20 citation positions. Several pages supply conflicting accounts or explain another page. Counting those links as independent confirmations would overstate the evidence.

I checked the [pilot](../../research/r1/fortieth/pilots/trace.csv) and [Queens](../../research/r1/fortieth/queens/trace.csv) links against local JPEGs and the restored private build. This review covers the three areas outside my Union Square investigation. It uses saved QA and local bytes only.

| Area | Reader note indices, zero-based | Open notes | Citation positions | Distinct scans |
|---|---|---:|---:|---:|
| Charlotte Street | 09–11 | 3 | 5 | 2 |
| Eastern Parkway | 05–07, 09, 12–13 | 6 | 9 | 5 |
| Astoria | 32–34 | 3 | 6 | 5 |

## What the printed pages show

I viewed all 12 pages, using whole-page previews plus details of dates, columns, amounts and the front plate. The short hashes below identify the cited bytes.

* **Bronx.** Record and Guide p56 (`7e2606`, Jan 14, 1922), right column above Valentine, says plans in progress, southeast, five stories, 127 × 92 and $180,000. P93 (`7c254f`, Jan 21), Bronx middle column, reads “s w c”, six stories, 127.6 × 97.4, $280,000 and (95). Both concern apartments. The second scan on reader note 09 is the conflicting account. Jan 21 is demonstrably the publication date. The exact filing day needs the original docket. A precise corner in a filing does not establish construction, nor can either set the wings of P.S. 61.
* **Brooklyn.** The 1895 account on p12 (`4946ec`) distinguishes reshaped posts from a future chain, installed interior reliefs from official acceptance, and the Quadriga from its eventual casting. Rotating `b6c8ab` 90° counterclockwise reveals four horse heads and the raised wreath over a central shield, with the future-tense caption. This instruction applies to the raw file. The reader already rotates it upright, so following the locator again could confuse a reader. The east plate on p15 (`769a66`) gives an oblique profile, with no Arch support or placement scale. The text below reports both evening displays, with color specified for the fountain offer. The block bounds at foot continue onto p16 (`dc5d01`) with difficult grading, clay and boulders at the East Side Lands. Do not transfer that grade to the Arch. P69 (`9ec5ef`) separates the Dec 22 repairs ($525 and $25) from Dec 29 railroad paving ($231.08 and $166.33). The picture below says Ridgewood Park. No Plaza track alignment follows.
* **Queens.** The key (`e276c8`) separates lowercase n for near from N for North, and expands c as corner. On p51 (`f93532`) the left-column K entry says “4th av n Bway”. On p54 (`e6d5c9`) the right-column J grocery entry reads “4th av c Washn av”. The different trade on p112 (`03b947`) repeats that Washington crossing immediately after a College Point entry. Title leaf `27e180` explicitly says 1904, vol. VI, also in its copyright line, a stronger edition control than the reported 1898 catalog label. I did not recheck the catalog or independently establish the first volume’s title from these five images. No listing fixes a quadrant or the Jamaica Avenue site. The two QN/E06/T07 notes require the observation text to disambiguate them.

## Built views and historical limits

I inspected the 15 area frames in `pack/QA/areas` in contact sheets. At each site these pair 1924 imagery with 1924 records, then 1924, 1951, 1996 and 2024 imagery with 2026 records. All 15 saved JPEGs and complete state dictionaries, including camera, match their R1AM controls in `Evidence/QA/areas` exactly. I compared both sets by digest and inspected each distinct view once. The area reports identify site indices `623b622a927d12591e7a6ef56ce4aa377b4554cf5ea1738b16b3b4b7b3d6877e` and `e643df7a4d59a575191b197cf341a7a03551c2e4b967a85f9f8dddb8c989bbdb`, respectively.

The Bronx plan selects **1500 Boston Road** and the Brooklyn plan selects **columns and pavilions**, withheld in all five Brooklyn frames. Neither is a location pin for the apartment or Quadriga. In Queens the 33-02 outline is absent for matched 1924. The mixed-date outline crosses the pale strip and the 1951 view is largely in shadow. Later roofs cannot resolve the directory crossing. Keep the area-only map warning.

I also inspected the R1AM 1034-wide focus controls (first and other PNGs) for 2009865 and 1892, and the previous and first date JPEGs for each. School wings and the dark block-like crown are visible from two sides. The crown merges with dark ground or windows behind it, and neither angle resolves the wreath or wings seen on the plate. On the 1924 background, school visibility changes from 1920 to 1921 and the Arch from 1901 to 1902. The dark Arch-shaped patch persists in the 1901 control. It cannot date an exposure to 1901. These are visibility rules, not measured construction thresholds.

## Reader binding and failure cases

For private `Pages.html` SHA-256 `586d4f2e11f38e6a3a81f5f439139f0477ed2c9104a35c1af35ff8933ca2fd2e`, I parsed the JSON data after `const {areas,images}=`, base64-decoded all 86 JPEGs and compared their SHA-256 to their keys. I matched each new scan to its exact file under `/workspace/scratch/an-{pilots,queens}`. For every note above I joined on (id, observation), verified the review and scope fields plus the ordered URL, locator and digest array against the respective CSV rows and the index-pinned private area catalog, then checked each reader map against that area’s matched 1924 frame. All matched.

I checked the citation and screenshot hashes of the 40 corresponding frames in `pack/QA/read` and visually compared all 40 in contact sheets at 320 and 1280 widths. The selected pages and relative order agree, including the rotated front, the repeated abbreviation key, and the later title page. The directory requires enlargement. Full-page phone captures include content below the first screen. I read small text on the original scans.

**One visible failure survives the automated fault checks.** I verified all 14 screenshot hashes in `pack/QA/fault` and reviewed their images. At both widths a missing, invalid or substituted page gives a clear warning, the valid front returns upright and a swapped map is withheld. But the native crop of `390-wrong-map.jpg` at x 16–374, y 621–660 has a gray rectangle and broken image icon with nearly invisible fallback text. At 1280 the message is legible. The automated check reads the alt string and disabled state. Add an explicit visible map warning outside the disabled control and check it on a narrow screen. This defect affects the error explanation. I saw no incorrect map presented as valid.

I did not run a browser, test gestures, retrieve new records or approve historical claims. This audit applies to the exact build hashes above.
