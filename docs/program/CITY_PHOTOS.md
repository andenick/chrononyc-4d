# Citywide print photographs and illustrations

**87 illustrated pages from six US editions, 1895–1918.** The [private reference register](../../research/citywide/photos.json) records specific visual observations and limits, source and page, author or issuing body, scan contributor, edition year, display rotation and SHA-256 for each source PDF and rendered PNG. Capture dates remain unknown. Each page counts once, including collages, inset photographs and promotional illustrations. The tally does not count independent negatives, accepted placements or completed app comparisons.

| Catalog | Edition | Reviewed pages | Scope |
| --- | --- | ---: | --- |
| [Greater New York Album](https://archive.org/details/greaternewyorkal00rand) | Rand, McNally & Co., 1895 | 27 | Manhattan, Brooklyn, Staten Island |
| [Staten Island Illustrated](https://archive.org/details/SIMdc2023.53) | Staten Island Chamber of Commerce, 1911 | 14 | Housing, leisure, industry and waterfront |
| [Parks and Parkways in the Borough of the Bronx](https://archive.org/details/parksparkwaysinb1914maca) | George MacAdam and Bronx Board of Trade, 1914 | 16 | Pelham Bay, Bronx Park, Van Cortlandt Park |
| [New York, Illustrated](https://archive.org/details/newyorkillustrat00unse) | Success Postal Card Co., cataloged 1915 | 14 | Manhattan buildings and streets, East River views |
| [Illustrated Flushing and Vicinity](https://archive.org/details/illustratedflush00rich) | Darby Richardson, 1917 | 13 | Queens streets, schools, trees and water edges |
| [Historic Green Point](https://archive.org/details/historicgreenpoi00felt) | William L. Felter and Green Point Savings Bank, 1918 | 3 | Three separately captioned bank fronts |

First-pass review used labeled contact sheets with enlarged checks for selected captions and orientation. Manhattan has 31 pages, the Bronx 16, Staten Island 15, Queens 13 and Brooklyn 12. Borough labels identify a study subject. Cross-river views can include a second borough. The books largely reflect publishers, boosters and institutions. Their omissions cannot establish that places, residents or activity were absent.

## What to test in the viewer

* **Manhattan.** [Rand McNally, printed page 40, PDF page 46](https://archive.org/download/greaternewyorkal00rand/greaternewyorkal00rand.pdf#page=46) labels the view northwest from Fourth Avenue and Fourteenth Street. Washington’s equestrian statue appears in a fenced traffic island separated by roadway from the main park. Preserve this historical location challenge. Seek independent street controls before placing the camera. The album carries an 1894 copyright and an 1895 imprint. Neither dates the shutter.
* **Brooklyn.** Three Green Point plates distinguish a low bank front, temporary quarters and a corner building. A name alone cannot join these buildings. The arch on the 1895 album’s PDF page 43 is in Manhattan’s Washington Square. Reject it as a Brooklyn Grand Army Plaza comparator.
* **Bronx.** Two Orchard Beach scenes show boats, shallow water and crowds from different positions. Modern landfill geometry cannot fix this shore. The two plates share an editorial source.
* **Queens.** The Flushing booklet pairs street views, tree specimens and institutions. Never combine a printed montage into a common camera pose. None of these plates confirms the Astoria study corner.
* **Staten Island.** Distinguish American Dock waterfront and West New Brighton yard on PDF page 42. Elevated industrial illustrations on pages 42, 44 and 46 can guide a search for engineering drawings. They cannot serve as measured aerial photographs.

## Discovery and custody

Internet Archive advanced search used book records from 1880–1929 with title variants for Staten Island, Bronx or Westchester, Queens or Long Island or Flushing, Brooklyn, and New York pictorial publications. Credit the individual contributors via Internet Archive, including the Library of Congress, Staten Island Museum Archives, Columbia University Libraries and New York Botanical Garden’s LuEsther T. Mertz Library. The underlying US print editions predate 1931. This assessment is limited to private comparison. Hold complete pages out of public assets. Historical captions, promotional claims and language about people require contextual review.

Direct Library of Congress search and Wikimedia requests returned access checks. Those routes were stopped. The public books were independently located through Internet Archive. No DORIS, restricted NYPL, Princeton or Richmond mirror imagery was used. The recorded file paths identify disposable unsynced review storage outside Git.

## Replay

Run `python scripts/city_photos.py` for offline register checks. Each register URL identifies a PDF with a one-based page fragment. Place the six unaltered PDFs in an unsynced input folder using their existing archive filenames. Use PyMuPDF 1.26.6 and Pillow 13.0.0.

```bash
python scripts/city_photos.py --pdfs "$INPUT" --images "$PRIVATE_OUTPUT"
python scripts/city_photos.py --images "$PRIVATE_OUTPUT"
```

The script checks each PDF digest, renders whole pages at a nominal 1100-pixel long edge, applies recorded quarter turns without cropping and verifies all output hashes. It refuses drift and leaves existing files in place.
