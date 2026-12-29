# Reading the early harbor and borough maps

**41 distinct image files inspected, 31 available for private comparison, zero public exports.** The [image register](../../research/citywide/early.json) records the source page, rendering URL, attribution, date expression, thumbnail dimensions, two digests, visual observation and a limitation for every record. These are maps, military drawings, publications and perspectives. They do not provide archaeological control or contemporary photographs of precontact landscapes.

## How to read the evidence

| Search area | Files | Private views | What the plates show | Next check |
| --- | ---: | ---: | --- | --- |
| Manhattan | 5 | 1 | On the [Castello Plan](https://commons.wikimedia.org/wiki/File:Stad_Amsterdam_in_Nieuw_Nederland_%28City_Amsterdam_in_New_Netherland%29_Castello_Plan_1660.jpg) a narrow channel cuts into the plots and an angular work occupies one end of the settlement. | Compare the water entrance, barrier and fort independently against a different survey. Separate the 1660 survey context from copy dates. |
| Bronx | 6 | 4 | The 1778 and 1812 drawings show roads gathering near a cross-river passage. The 1874 survey distinguishes dense strips and branching routes. | Resolve crossings against period bridge plans and the later channel works. The 1778 and 1812 sheets include Manhattan. Neither alone locates a modern Bronx street. |
| Brooklyn | 9 | 8 | The 1870 Prospect Park plan shows an oval at the narrow end of the park. The 1879 Brooklyn view already depicts a bridge crossing. | Compare park design with as-built surveys. Compare the bridge picture with its 1883 opening to test premature rendering. Keep the Arch chronology separate. |
| Queens | 7 | 6 | A long island and differently grouped grids recur on the [1874](https://commons.wikimedia.org/wiki/File:Map_of_Long_Island_City,_Queens_Co._N.Y._-_showing_farm_lines_etc._etc._-_reduced_from_Commissioners_new_city_map._LOC_2003630668.jpg) and [1876](https://commons.wikimedia.org/wiki/File:Map_of_Long_Island_City,_Queens_Co.,_N.Y._LOC_2003630669.jpg) Long Island City plans. | Test shared surveying ancestry and verify street renumbering before using either at 33rd Street and 31st Avenue. Hitchcock's West Flushing advertisement supplies a deliberate wrong-location check. |
| Staten Island | 6 | 6 | The 1779 Richmond drawing has three enclosures and a rotated north arrow. In 1847 the plan bends streets along the north shore. A separate 1858 sheet isolates shoals. | Hold the three features separately. Test a local survey traverse, a harborfront plat and a water-level datum. Do not infer construction or occupation from the street plan. |
| Multiple or uncertain shores | 8 | 6 | The 1776 Narrows sheet marks a passage between Staten Island and Long Island. The diagram of the works opposite Hell Gate lacks a surrounding shore. | Check channel change and compass orientation on a hydrographic survey. The unscaled structure outline remains unlocated. |

The borough tag routes review under modern names. It does not assert complete geographic coverage. The regional category includes a military outline with unresolved bank. The dated material ranges from the 17th century through 1899, with a 1912 retrospective used as a control. The Nicolls entry retains its manuscript range and the later facsimile date in the title. No exact year can be assigned to the century-only French chart. Do not infer a capture date from the Commons upload clock.

### Independent checks and holds

* The two Coney Island sheets, `map-052` and `map-055`, share distinctive parcel patterns and inlet shapes. They may derive from common work. Count at most one observation family until the originals are reconciled.
* `map-036` is an 1893 publication with 1807 on the illustration and 1811 in the filename. A claimed adoption date needs legal records. `map-189` is undated with an attributed year. Preserve both conflicts.
* `map-028` and `map-031` use a Commons presumption by age with an unknown death date. Withhold both from preview. Hold the 1912 Simcoe-derived military illustration for a culturally informed review. The copy, title and source perspective cannot establish community history or place casualties.
* Original scale examples range from 1:480 at Richmond to 1:24,000 on the long Grant sheet. The preview pixels are arbitrarily resampled. A nominal printed scale cannot convert them to world coordinates. No plate has independent survey residuals in this pass.

## Acquisition and replay

On 2026-12-29 UTC I queried the [old map categories](https://commons.wikimedia.org/wiki/Category:Old_maps_of_New_York_City) by century, decade and borough using an identifying research user agent. The Library of Congress search endpoint returned 403. I used Commons file records for public-domain material, including Library of Congress and National Archives sources credited there. These are secondary delivery pages. A source link is not a second visual check of the original. I screened 69 file pages, selected 41 image files, and viewed all 41 on five labeled contact sheets. I reviewed catalog text and inspected the drawings at overview scale. Do not use small labels, individual plot lines or map colors as measured evidence. The sample deliberately omits restricted sources. It is neither exhaustive nor independently reviewed.

Run from the source root with Pillow and Requests available.

```sh
python scripts/city_early.py
python scripts/city_early.py --original /tmp/codex-swift/nyc-early
python scripts/city_early.py --fetch /path/to/private-unsynced-cache
```

The first command checks metadata only. The second checks the original private cache including all catalog hashes while that cache exists. The third is optional and checks only preview-approved images. It reuses matching local files, blocks redirects and fails on changed bytes. Recheck rights before any later retrieval. Numeric file names preserve the acquisition ordinal, with content detected by signature. No raw media is part of the Git repository. A missing cache or changed thumbnail must reopen visual verification. No observation has been promoted into a model or an accepted historical round.
