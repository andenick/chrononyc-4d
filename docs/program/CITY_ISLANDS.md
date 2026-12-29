# Aerial checks for two island pairs

**Hoffman is the stronger match for the Staten Island frame. An offshore light north of South Brother is a plausible explanation for the Bronx bright point.** Keep both as hypotheses. The [source register](../../research/citywide/islands.json) separates what the record says, what is visible and what remains uncertain. It contains six map details and five historical or later views. Ten are available for attributed private comparison. One contradictory plate is withheld.

## SI9591 · Hoffman and Swinburne

The 1951 aerial shows a west-facing T landing above a pointed southern end. The [1955 Narrows sheet](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NY/24000/NY_The%20Narrows_139985_1955_24000_geo.pdf) shows a T on **each** island. Hoffman is longer, roughly north–south, with the landing above its midpoint. Swinburne lies southeast, shorter and more diagonal. The 1947 issue, based on earlier photography, shows two short projections on Hoffman. The atlas 1924 frame also has paired projections. Neither source dates the change to the T.

| Visual check | Approximate ground separation |
|---|---:|
| 1951 outer landing midpoint to Hoffman landing on the 1955 sheet | 33 m |
| 1951 southern tip to Hoffman tip on the same sheet | 39 m |
| Same 1951 landing to Swinburne landing on the same sheet | 1,482 m |

The obliques raise a separate problem. The [Bain negative](https://commons.wikimedia.org/wiki/File:Hoffman_Isl%27d._LCCN2014689774.jpg) names Hoffman. Its long arched facade and elevated tank resemble the middle panel of the [1902 halftone](https://lccn.loc.gov/96506912), labeled Swinburn. The lower caption is cropped. The upper panel shows Ellis Island. Preserve the discrepancy and withhold the composite. Obtain a complete edition and an independent dated plan before assigning a facade. Neither oblique proves which landing appears in 1951.

The 2024 image has extensive tree cover. The 1998 sheet used 1976 planimetry and a later photo inspection. Omitted building symbols cannot establish demolition dates or supply the missing 1996 view.

## BX0291 · North and South Brother

The 1924 streak trails a moving object. Exclude it. The 1951, 1996 and 2024 frames show a small bright point near the lower edge, beyond the curved shore in the upper left. The [1956 Central Park sheet](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NY/24000/NY_Central%20Park_122895_1956_24000_geo.pdf) distinguishes a light on North Brother’s southern tip from one offshore north of South Brother.

| Aerial point and comparison sheet | Offshore symbol | North Brother shore symbol |
|---|---:|---:|
| 1951 versus 1947 Army issue | 37 m | 227 m |
| 1951 versus 1956 USGS | 8 m | 235 m |
| 1996 and 2024 versus 1956 USGS, same rounded pick | 17 m | 226 m |
| 1996 versus 1995 USGS | 11 m | 227 m |

The 1995 edition uses 1966 hydrography. Repeated marks may share a source. The [undated Coast Guard view](https://commons.wikimedia.org/wiki/File:Northbrother.JPG) shows a structure on a walled shore. It gives no date or independent identification of the offshore feature. The 2012 and 2014 waterfront photographs show stacks, timber piles and a metal frame from different angles. Both exclude South Brother. Neither a shoreline installation nor a passing vessel should anchor the spot. Seek contemporary Coast and Geodetic Survey chart editions and change notices, plus a dated oblique showing **both** shores, before assigning a marker or a service interval.

## Measurement and reuse limits

All eight original local tile hashes matched the atlas index, including the blank. I compared the native 256-pixel tiles with details of the georeferenced federal sheets and checked the printed margins. For a rough distance screen I transformed hand-picked map pixels with GDAL 3.10.3 from the embedded reference system to EPSG:3857, compared them with level-16 XYZ tile pixels and multiplied planar distance by the cosine of local latitude. No fitted shift or warp was applied. The coarse numbers rank alternatives. Picking uncertainty, tidal exposure, generalization, datum transformation and aerial registration remain unmeasured. An 8 m separation does not establish survey accuracy.

- The [USGS rights statement](https://www.usgs.gov/faqs/are-usgs-topographic-maps-copyrighted) covers these historical federal sheets. These are topographical maps with nautical information, unsuitable for navigation. Dates index issues. Read each margin qualification.
- Each map record’s source link downloads its GeoPDF. Its remote preview is the full-sheet thumbnail. The local PNG shows the inspected detail. To reproduce the pixels, render the source with GDAL at 300 dpi and take the recorded left, top, width and height window. GDAL’s PNM output followed by a Pillow crop was used for most sheets. The two Army details were exported directly to PNG.
- Image credits, file-page links, license URLs and hashes accompany each view. Keep the CC BY 2.0 photographer credits and license links on any private preview. Commons supplied the photographs. Library of Congress pages were unavailable for independent confirmation. An additional NASA-attributed crop was excluded because the upstream page lacked a verifiable source. No 1924 screenshot was counted as independent evidence.
- Basenames resolve in the private, temporary island cache. The main digest identifies the local preview. Map records carry separate source and thumbnail digests. No media in Git, public export, model update, completed round or new app verification follows from this comparison.
