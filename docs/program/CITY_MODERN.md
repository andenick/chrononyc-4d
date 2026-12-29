# Five boroughs in street and oblique photographs

The [private review register](../../research/citywide/modern.json) contains **104 individually inspected views**. A Commons file page identifies each photograph, date, author and license. The visual reading describes the inspected copy, with a separate reason for withholding stronger claims. No image in this register authorizes a public tile or a geometry change.

| Borough | Count | Example of evidence to test |
|---|---:|---|
| Manhattan | 27 | [1–15 Union Square West](https://commons.wikimedia.org/wiki/File:1-15_Union_Square_West.jpg) and the 2018 corner view give different angles on the stepped glass volume. The ground-floor returns are partly screened. |
| Bronx | 18 | [Charlotte Street](https://commons.wikimedia.org/wiki/File:CharlotteSt-Bronx.JPG) in 2014 shows individual walks and fenced lawns with a taller building behind. The street label cannot resolve individual parcels. |
| Brooklyn | 24 | [The Arch](https://commons.wikimedia.org/wiki/File:Brooklyn,_NYC_(2020)_-_30.jpg) shows the contrast between a lit side and shaded inner curve. The adjacent file is only 48 seconds later by the Commons timestamps. The pair does not solve the historic shadow residual. |
| Queens | 18 | [Brick Cafe corner](https://commons.wikimedia.org/wiki/File:Astoriaqueens33rdand31st.jpg) in 2008 shows red masonry, diamond accents and a projecting awning at 33rd Street and 31st Avenue. The 21st and 46th Street photos are deliberately separate controls. |
| Staten Island | 17 | At Great Kills the 1973 beach, marina and housing views document three distinct settings. No shared camera control ties a particular foundation to a finished home. |

## Sampling and limitations

I searched Wikimedia Commons categories for postwar NYC, especially [1973](https://commons.wikimedia.org/wiki/Category:1973_in_New_York_City), the four pilot areas, Grand Concourse, Midtown, St. George and Stapleton. I selected architecture, transport, public space, industrial landscapes and shorelines. I read the individual file pages and inspected labeled image sheets. Only dated, attributed files with an explicit public domain or open license statement were admitted. Earlier postcards and a floor plan with a recent digital date were excluded. The original LOC search hit an access challenge. No restricted access was attempted.

Forty files have US National Archives identifiers. The category year is an unreliable date filter. NAID 555796 shows construction on the North River in **April 1974** according to its item page. The other 39 in this group are dated 1973. Some historic Hunter’s Point captions also reference Jamaica Bay or JFK. The Queens assignment is coarse. Do not geocode those views to Long Island City from a name match. Another 64 files cover 2008–2024. The intervals 1946–1972 and 1975–2007 remain open in this register.

These are 104 distinct file digests, with multiple related exposures and close views. Common authorship, place or capture sequences can prevent independent confirmation. Some scans have strong color casts. Do not sample physical materials from the displayed colors.

## Use and verify

Keep the author, source link, license and license link with each private preview. For dual offers the register picks an available CC license. Catalog labels include 44 public domain, 15 CC0, 7 CC BY and 38 CC BY-SA. Preview eligibility is for private reference with attribution and the applicable terms. It does not confer clearance for derivatives, training, distribution or identity inference.

Run `python scripts/city_modern.py` against the original unsynced cache. For a fresh private cache, use `python scripts/city_modern.py --directory /path/outside/checkout --fetch`. The verifier checks exact byte digests and dimensions. If a provider regenerates thumbnails, review the changed manifestation before updating the record. Keep the record identifier stable even if a category’s result order changes.

## Follow-up to the offline audit

* The [Queens house photograph](https://commons.wikimedia.org/wiki/File:UNSEWERED_HOUSE_AT_HUNTER%27S_POINT,_ADJACENT_TO_THE_JOHN_F_KENNEDY_AIRPORT._THIS_COMMUNITY_SUFFERS_FROM_AGGRAVATED..._-_NARA_-_547988.jpg) in `mod-15-162` has National Archives ID **547988**. The earlier comparison to 547957 lacked corroboration and could misdirect a search. I removed that comparison. The source link and identifier were already correct. Keep this view, `mod-15-53` and `mod-15-71` at borough scale pending independent placement.
* The two May 1973 Lower Bronx views share a title and photographer. Search by `mod-18-2` (548424) or `mod-18-3` (548425) to distinguish the exposures. The Brooklyn Arch pair also needs a shared control. Commons gives 14:33:47 for `mod-31-8` and 14:34:35 for [`mod-31-9`](https://commons.wikimedia.org/wiki/File:Brooklyn,_NYC_(2020)_-_31.jpg). I corrected the rounded interval to 48 seconds. Clock accuracy remains unverified.
* All 104 records now explicitly set both `public_export` and `export_allowed_public_tiles` to false. The verifier checks both flags and compares the 40 National Archives identifiers with the source labels and both Commons locators. All 104 cached images passed digest and dimension checks under optimized Python. Fourteen negative checks rejected missing or malformed flags and conflicting identifiers. Author credits, source dates, URLs, licenses and source digests were unchanged.
