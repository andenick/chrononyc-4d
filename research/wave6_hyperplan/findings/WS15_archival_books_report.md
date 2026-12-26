# WS15 — Municipal APIs, Old Books, City Directories, Newspapers & Historic Entity Linking

## 1. Live NYC Open Data Socrata 4x4 Audit (Verified Dec 2026)
| Agency / Dataset | Live `4x4` | Verified Coverage & Crucial Temporal Caveat | Firewall Tier |
| :--- | :--- | :--- | :--- |
| **DOB Job Application Filings (BIS)** | `ic3t-wcy2` | `3.09M` rows, 95 cols (`bin__`, `block`, `lot`, `job_type`, `building_type`); **post-`2000-01-01` BIS filings only** | Green (`open_gov_terms`) |
| **DOB NOW: Build – Job Filings** | `w9ak-ipjd` | Active Dec 2026; modern filings (add HTTP 503 exponential backoff) | Green (`open_gov_terms`) |
| **DOB NOW: Build – Approved Permits** | `rbx6-tga4` | `1.05M` rows, 46 cols; permits **2016–2026** | Green (`open_gov_terms`) |
| **DOB Certificates of Occupancy** | `bs8b-p36w` | COs issued **`2012-07-12` to `2021-03`** (`ex_dwelling_unit`, `pr_dwelling_unit`) | Green (`open_gov_terms`) |
| **HPD Multiple Dwelling Registrations** | `tesw-yqqr` | Active Dec 2026 (join contacts `feu5-w2e2`) | Green (`open_gov_terms`) |
| **HPD Housing Maintenance Violations** | `wvxf-dwi5` | `11.5M+` rows (`ViolationID`) | Green (`open_gov_terms`) |
| **ACRIS Real Property Master & Legals** | `bnx9-e6tj` / `8h5j-fqxa` | Deeds, mortgages, foreclosures (`1966–2026` digitized + earlier indexes) joined by BBL | Green (`open_gov_terms`) |
| **NYC Parks 2015 Tree Census & ForMS 2.0** | `uvpi-gqnh` / `hn5i-inap` | `592,130` census trees + live Dec 2026 Forestry Tree Points (`StumpDiameter`, species) | Green (`open_gov_terms`) |
| **LPC Landmark & Historic District DB** | `gpmc-yuvp` / `7mgd-s57w` | Building-level architect, `own_devel`, style, build date & designation report links | Green (`open_gov_terms`) |

## 2. Old Books, Trade Journals, Directories & Newspapers Copyright Audit (`RT-05`)
1. **1939 *New York City Guide* (*WPA Guide to New York City*) — CAUTION / NOT PURE FEDERAL PD**:
   - Inspection of the 1939 Random House first edition (`archive.org/details/newyorkcityguide00federich`) reveals a private copyright notice: **`COPYRIGHT 1939 BY THE GUILDS' COMMITTEE FOR FEDERAL WRITERS' PUBLICATIONS, INC.`** (reprinted 1982 by Pantheon Books). Because non-federal third-party sponsors held copyright on commercially published WPA guides, it is **not** automatically public domain under `17 U.S.C. § 105`.
   - **Rule**: Tag `license_tier = "copyrighted_reference_only"`, `feist_facts_only = true`, `export_allowed_public_tiles = false` until a direct USCO CPRS / Stanford Renewal DB search confirms non-renewal in `1966/1967`.
2. **Columbia *Real Estate Record and Builders' Guide* (`1868–1922`)**: `100%` US public domain (`<= 1930`). Pre-DOB goldmine of new-building filings (brick/stone spec, story count, cost, owner, architect) via Columbia Avery Library & Internet Archive.
3. ***Brooklyn Daily Eagle* (`1841–1955`)**:
   - Issues `<= 1930` are `100%` US PD (`1931` enters PD on **`2027-01-01`**).
   - **UPenn CCE First Periodical Renewals Index** explicitly records **`no issue renewals found in CCE or CPRS`** for `1931–1955` *Brooklyn Daily Eagle* issues. Caveat: syndicated wire dispatches (AP/UPI) and separately copyrighted photos remain protected, and **BPL's `bklyn.newspapers.com` portal is subject to Newspapers.com anti-scraping ToS** — never bulk-scrape `newspapers.com`; extract *Feist* facts or use PD Chronicling America / microfilm scans.
4. ***Trow's* (NYC/Bronx) & *Lain's / Upington's* (Brooklyn) Directories (`<= 1930`)** and **I.N. Phelps Stokes *Iconography of Manhattan Island* (`1915–1928`, 6 vols.)**: `100%` US PD; green-lit for ground-floor trade & awning signage extraction.
5. **Policy & Crisis Sources**: **HUD-3954 (`1984`)**, **NARA `RG 195` (`1938` HOLC raw scans — re-digitized cleanly in-house, zero Richmond `CC-BY-NC` GeoJSON)**, **NHGIS Census Tract vacancy (`1940–2020`)**, and **FDNY/RAND `1974–1976` fire-company response data** (`sql/002` enforces `chk_no_unattributed_arson`).

## 3. Deterministic Historic Address & Renumbering Entity Linking (`RT-10`)
West Bronx (`Morrisania`, `West Farms`, `Kingsbridge`) joined NYC from Westchester in **`1874`**, East Bronx in **`1895`**, Brooklyn consolidated **`1898-01-01`**, and Bronx County separated in **`1914`**, accompanied by sweeping street renamings and house renumberings. Direct string joins on modern house numbers produce false positives. Sprint 5 implements `chrononyc_historic_address_crosswalk`:
1. Normalize `(year, borough/town/ward, historic_street_alias)` against era street directories;
2. Interpolate house-number ranges along georeferenced Sanborn/Bromley block-faces (`EPSG:2263`);
3. Spatially intersect and traverse `chrononyc_parcel_lineage_edge` to immutable `building_uid`, holding matches with `match_confidence < 0.85` in HITL review.
