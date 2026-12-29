# Offline archive audit

I checked the three [citywide registers](../../research/citywide/) against the private image cache and inspected the packaging and reader code. All 232 records had a distinct ID, source URL and image SHA-256. All image digests, 41 saved map catalog digests and six source PDF digests matched. All 104 modern entries agreed with the cached metadata extracts on author, source URL, date and an offered license. These checks establish file identity. They do not independently establish capture dates, legal clearance or geographic control.

| Register | Records | Private previews | Date interpretation |
|---|---:|---:|---|
| Early | 41 | 31 | Publication, copied plan, survey or illustrated event. Read the limit. |
| Illustrated editions | 87 | 87 | All six books have edition dates. All 87 capture dates are unknown. |
| Modern | 104 | 104 | Catalog precision is day for 62, month for 41 and year for one. |

## Cases to preserve in regression tests

1. **Identity.** Searching “Aerial view of lower bronx” must return both `mod-18-2` and `mod-18-3`. Title, author, borough and month coincide. The source identifiers are NARA 548424 and 548425 and the images differ. The strip currently labels both buttons with the same title. Include the record ID in each accessible label. Never count this pair as two independent date controls.
2. **Time.** Keep `map-036` as a withheld 1893 illustration with 1807 in its title and 1811 in its filename. Preserve the range on `map-001` separately from the 1862 facsimile. Show “Edition 1895” for `ph-ny46` even in thumbnail navigation. Reject synthetic January dates for `mod-18-4` and retain April 1974 for `mod-15-50` despite its 1973 discovery category.
3. **Location.** Treat borough filters as primary catalog tags. `map-042` spans Brooklyn and Queens, and `mod-15-68` covers both sides of the Harlem River. Neither places a building inside the selected neighborhood. Hold `mod-15-53`, `mod-15-71` and `mod-15-162` at Queens level because Hunter’s Point captions also reference Jamaica Bay or JFK. Searching 547957 hits a comparison in the last record’s limit. Its own source is **547988**. Test exact source IDs independently of full-text hits.
4. **Subject.** Keep the two sites in `ph-ny95` and the inset in `ph-ny35` separate when assigning camera positions. For Astoria, `mod-23-2` names 33rd Street and 31st Avenue. `mod-23-1` and `mod-23-3` show other intersections. Do not infer shared frontage. Keep the contributor’s chimney caption in `mod-15-73` separate from any causal claim.
5. **Credits.** All 13 Queens print entries inherit a truncated catalog title ending “third wa”. [The printed title page](https://archive.org/download/illustratedflush00rich/illustratedflush00rich.pdf#page=3) confirms *Illustrated Flushing and Vicinity* and identifies Darby Richardson as compiler, editor and publisher. Use the short title for display and preserve the raw catalog text. Credit books separately from unknown photographers. Check that a disconnected viewer shows Emilymc25, CC BY-SA 3.0, a source link, license link and resizing notice on `mod-23-2`. A reduced WebP differs from its source, so label the displayed digest “Source SHA-256”.
6. **Containment.** At audit time `scripts/city_atlas.py` checks only that `public_export` is not true. The 104 modern records instead declare `export_allowed_public_tiles: false`. Require the appropriate flag to be explicitly false for each register, reject conflicting or missing flags, and test with Python optimization enabled so assertions cannot silently remove the gate. Expect 222 eligible images and ten metadata-only records, including no hidden strip images for withheld IDs. Repack with the cache relocated and the original temporary paths unavailable. The current packer opens absolute `file` paths. Resolve each basename against an explicit private cache root and verify the digest before conversion.

The tests above are proposed reader and packaging checks. No public release, parcel assignment or historical reconstruction follows from this audit.

## Follow-up after the first audit

The [newer atlas report](CITY_ATLAS.md) supersedes the counts above. The packaging and reader issues were retested on the larger inventory. The uncertainty about subject, date and location remains. The printed volume headings expand two filename-like titles for readability while the registers retain their source strings.
