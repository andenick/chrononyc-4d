# Archival work remaining after R1 inspection

[The follow-up queue](../../research/r1/followup/queue.csv) expands all 64 [earlier inquiries](../../research/program/search_queue.csv) into **80 pending or held checks** linked to all 48 [camera families](../../research/program/camera_plan.csv). It contains 20 Charlotte Street, 22 Eastern Parkway, 19 Union Square and 19 Astoria checks. These are archival dependencies only. Historical claims, cameras, phone review, community review and deployment have separate gates. No round closes here.

## Reading the queue

Each row has one parent disposition and one or more space-separated camera IDs. The first receipt gives the starting reference. Other keys identify cross-checks. Unprefixed keys point to [archive receipts](../../research/r1/archives/receipts.json). Keys beginning with `t:` point to [transit receipts](../../research/r1/transit/receipts.json) after dropping that prefix. Empty starting URLs are intentional on the two disabled routes. Source URLs are provenance, never a batch download list.

The 107 distinct keys were checked against the saved receipts. Every linked network receipt had a successful response. The 107 include two local hold keys with no network request. A successful response can be a discovery guide, a failed search with zero results, or even an application shell. For example, the three NARA item pages had identical hashes. No new holdings, publication rights or personal testimony are claimed. A requested plan, certificate or timetable remains a search target until an item-level record is verified.

`prior_outcome` carries forward the [earlier decision](../../research/r1/archives/decisions.json). Observed means a relevant fact was found, including when the larger issue is still open. In particular, BX06 and BK08 retain their earlier unresolved status while their new checks account for the [transit supplement](R1_TRANSIT.md). `prior_rights` is the original route’s restriction. Check each additional source independently and retain the more restrictive handling for combined work.

## Critical sequence

**P0 contains 32 checks.** Resolve identity, grounds for withholding objects, registration and protected access first. P1 contains 39 phase, operating and architectural checks. P2 contains nine secondary context checks. These priorities are local to this queue. A blocked priority does not prevent independent work elsewhere.

| Start | Order and deciding evidence | What stays out |
| --- | --- | --- |
| Charlotte Street | F-BX13-01 plus F-BX02-01 establish a parcel chain and address sequence. F-BX07-01 tests independent registration. F-BX13-02 then compares three proxies against historical curbs. F-BX09-01 needs a separately verified camera. | Keep all three 1565 proxies hidden. The ACRIS agreement cannot establish title or a 1977 camera. Retain the unsupported 1940 date hold on BIN 2127567. |
| Eastern Parkway | F-BK03-01 seals junction controls. F-BK02-01 and F-BK03-03 reconcile historic cross sections with mapped walls before rebuilding the basin. Run F-BK05-01 through 03 separately for foundations, scenic designation and the fountain. | Keep the reservoir group, column group and fountain group hidden. A park point cannot anchor six foundations. Do not fit the 1924 sun to the Arch under test. |
| Union Square | F-MN05-01 precedes any roof comparison. F-MN06-01 resolves grade and F-MN07-01 through 03 separate sculpture moves, dedication conflicts and flagstaff identity. F-MN10-01 tests the two building records on block 844 lot 17. | Hold exact move days and measured historical grades. A corrected viewer angle and one lot address do not establish original fabric. |
| Astoria | F-QN02-01 checks four street approaches. F-QN05-01 excludes the neighboring titles. F-QN06-01 seals ground controls. F-QN07-01 tests the two buildings sharing lot 4006160072. | Keep 1070-E7 citation-only and 30-94 separate from 30-98. A street address cannot establish which door opened. |

For transit, keep route evidence distinct from physical alignment. PSC case 2121 documents Boston Road operation in 1916. Order 107, a company reply and a later account of the same proceeding cannot establish the August 1948 conversion. On Flatbush, complaint 55 and the 1918 Eagle directions do not establish an eastward surface turn. Route 12 section 2 documents a subway. Retain both Class C limits.

## Access and handoff

* **73 pending checks.** Public checks compare permitted facts. Catalog checks locate editions or accession IDs. Records checks seek specific public filings or plans. Frame checks must identify permitted, dated coverage before any measurement. Reading-room checks require authorized human access for unavailable holdings. Negative checks preserve known mismatches as regression inputs. Pending status grants no access rights.
* **Seven held checks.** Four require rights review, two have disabled sources and one requires community consent. Do not access NYPL imagery, reopen the denied Queens portal, enable DORIS, contact custodians or infer consent. Keep Sanborn 1931 raster handling behind the January 1, 2027 cutoff and edition review. Preserve the [South Bronx review log](../ethics/P3_REVIEW_LOG.md).
* **Return evidence separately.** Record the follow-up ID, original item and collection, page or frame, access basis, observation date, publication date, precision, competing readings, decision, reviewer and retrieval digest. Keep denied requests and unlocated items explicit. Omit household details. Distinguish the intended design, physical installation and operating interval.
* **Reopen cameras individually.** Use [visual review](VISUAL_REVIEW.md) controls, with separate ground and camera holdouts. Report source coverage, rejected points and displacement tests. Keep the original [pilot holds](R1_PILOTS.md) in effect until independent checks support changing them. No geometry, derived imagery or public tile export is authorized by this queue.
