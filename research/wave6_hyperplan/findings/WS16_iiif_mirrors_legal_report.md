# WS16 — Resilient Non-LOC IIIF Atlas Mirrors, HABS/HAER & DORIS Legal Boundary

## 1. Resilient Non-LOC IIIF Failover Stack (`RT-04`)
Because `www.loc.gov/collections/sanborn-maps/` timed out (`18s`) and returned `HTTP 520` during Sprint 3, we live-probed all proposed mirrors:

| Priority | Provider & Live Endpoint | Live Audit Result & Pilot Volume Coverage | Status |
| :---: | :--- | :--- | :--- |
| **1** | **NYPL Digital Collections IIIF v3** (`https://api-collections.nypl.org/manifests/{uuid}`) | **`HTTP 200` LIVE** (`http://iiif.io/api/presentation/3/context.json`). Verified on **Bronx 1901 Sanborn Vol. 14, Plate 39** (`1cdfd490-c5fc-012f-d90e-58d385a7bc34`; also Plates 41, 42, 61 covering Crotona Park East & 1915 Vol. 15) and **Brooklyn 1888/1904 Sanborn Vol. 7, Plate 68** (`f4c91a30-c5fd-012f-7b21-58d385a7bc34`, Eastern Pkwy) across 794 Bronx + 949 Brooklyn plates. | **PRIMARY** |
| **2** | **Allmaps W3C Georeference Server** (`https://annotations.allmaps.org`) | **`HTTP 200` LIVE**; warps NYPL & Rumsey IIIF canvases on-the-fly in WebGL2 with zero raster re-hosting. | **PRIMARY** |
| **3** | **Wikimedia Commons NYPL TIFF Mirror** (`Category:Sanborn_maps_of_the_Bronx_published_in_1901` & `_1915`) | **`HTTP 200` LIVE**; full-resolution archival TIFF backups of NYPL `Atlas 52 (Vol. 14)` and `Atlas 53.1 (Vol. 15)`. | **SECONDARY** |
| **4** | **David Rumsey Map Collection IIIF** (`davidrumsey.com/luna/servlet/iiif/...`) | **`HTTP 200` LIVE**; hosts Egbert L. Viele's **`1874` *Topographical Atlas of NYC Including the Annexed Territory*** (`RUMSEY~8~1~37621~1210616`, 5 sheets covering Bronx streams/marshes) & `1865` map. | **PRIMARY (TOPO)** |
| **5** | **Library of Congress (`loc.gov`)** | Retry with exponential backoff for **Brooklyn 1926 Sanborn Vol. 6** (Prospect Heights, also held at BPL Brooklyn Collection) & Grand Army Plaza prints (`2010645628`, `00694279`). **HABS Trap Caught**: Filter `state="NY"` strictly — naive `"Soldiers' and Sailors'"` queries return **Ohio Veterans' Home (`HABS OH-2360`)**! | **FALLBACK** |
| **—** | **Princeton Univ. Library (`maps.princeton.edu`)** | **FALSE PREMISE CAUGHT**: Princeton's digitized Sanborn collection covers **New Jersey municipalities ONLY** (Newark, Camden, Oranges, Dover). Zero NYC coverage. | **EXCLUDED** |

- **Sanborn `1931` PD Rollover Gate**: Retained in `license_firewall.py` — `<= 1930` sheets are `public_domain_cc0` today; `1931` sheets automatically unlock for raster draping on **`2027-01-01`** (5 days from review date); `>= 1932` sheets remain restricted to *Feist* factual vectors due to `1950–1969` Sanborn copyright renewals (`> 6,000` maps renewed).

## 2. Adversarial Legal Ruling on Offline Amber DORIS (`REC-0040` / `REC-0041`) *Feist* Extraction (`RT-06` / `ADR-019`)
1. **Copyright Analysis**: Under *Feist Publications, Inc. v. Rural Telephone Service Co.*, `499 U.S. 340, 361` (1991), non-expressive architectural facts (`window_bay_count = 5`, `stoop_present = true`, `fire_escape_present = true`) are uncopyrightable. However, intermediate copying of entire photographs to extract facts relies on fair use (*Sega v. Accolade*, *Authors Guild v. Google*), which both the Third Circuit (*Thomson Reuters v. ROSS*, 2025) and the U.S. Copyright Office (*Copyright and AI Part 3: Generative AI Training Report*, May 2025) constrain where intermediate copying is merely for convenience rather than strict necessity (and here, DOB, MapPLUTO, LPC reports, Sanborn atlases, and PD street photos already supply Green alternatives).
2. **Contract / Portal Anti-Scraping Risk**: NYC municipal web portals and the NYC Municipal Archives Luna Digital Gallery (`REC-0040` ~720k 1940s nitrate scans; `REC-0041` 1980s tax photos) operate outside NYC Open Data's unrestricted API license and prohibit automated scraping/bot harvesting and unauthorized commercial/public republication without Municipal Archives clearance.
3. **Binding Ruling (`ADR-019` = `DEFER` / `DISABLED`)**: Keep `ADR-019` **DISABLED by default** (`ENABLE_AMBER_DORIS_FEIST_EXTRACTOR = False`, `export_allowed_public_tiles = False`) until written confirmation is obtained from NYC DORIS / Municipal Archives.

## 3. South Bronx Community Archive Consultation & Attribution Protocol (`RT-12`)
Before any public Cloudflare Pages/R2 launch, submit the South Bronx `1974–1986` visualization & provenance packet for community archival review to:
- **The Bronx County Historical Society & The Bronx County Archives** (`3309 / 3313 Bainbridge Ave, Bronx, NY 10467`; `librarian@bronxhistoricalsociety.org`, `(718) 881-8900 x105` — holds `75,000+` Bronx still images, `145` atlases, and the full *Bronx Home News* `1907–1948`),
- ** Eugenio María de Hostos Community College Archives** & **Bronx Documentary Center (BDC)**,
- **Banana Kelly Community Improvement Association** & **MBD Community Housing Corporation** (direct stewards of the post-1977 South Bronx community rebuilding movement).
