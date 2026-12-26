# South Bronx Community Archive Review Packet — ChronoNYC 4D (Pilot Zone A)

**Status**: `HOLD_PUBLIC_CLOUDFLARE_DEPLOY_UNTIL_COMMUNITY_REVIEW`  
**Pilot Area**: South Bronx — Charlotte Street & Crotona Park East (Bronx Tax Blocks `2965–2978`, plus `P.S. 061 Francisco Oller` on Block `2939` Lot `45`)  
**Repository**: https://github.com/andenick/chrononyc-4d

## 1. Purpose & Invitation for Pre-Launch Review

Prior to publishing ChronoNYC 4D publicly on Cloudflare Pages/R2, we invite local historians, archivists, educators, and longtime residents to review the historical framing, visual accuracy, causal language, and attribution standards of Pilot Zone A (`1893–2026`).

### Invited Institutional Reviewers
- **The Bronx County Historical Society (BCHS)** — 3313 Bainbridge Ave, Bronx, NY 10467 (`librarian@bronxhistoricalsociety.org`)
- **Hostos Community College Archives / Center for Bronx Nonprofits**
- **Banana Kelly Community Improvement Association (CIA)**

## 2. Four Mandatory Ethical & Editorial Safeguards Built Into Code

1. **Zero Unattributed `"arson"` Attribution (`sql/002_chrononyc_4d_hyperdetail_seasonal.sql`)**: Database constraint `chk_no_unattributed_arson` rejects any archival claim containing `"arson"` unless backed by an explicit official government/judicial finding document reference (`official_causal_finding_doc_ref`).
2. **Structural Context Banner (`1970s–1980s South Bronx`)**: Displayed automatically in the viewer whenever viewing Charlotte St between `1970` and `1988`, explaining municipal disinvestment, federal redlining (re-digitized from public-domain NARA `RG 195`, excluding `CC-BY-NC` data), FDNY company closures, and community-led rebuilding (`Mid-Bronx Desperadoes` / `HUD-3954` Charlotte Gardens).
3. **Dual Provenance Transparency (`T1–T4` Geometry & `C1–C4` Color)**: Viewers can independently inspect whether building geometry (`T1–T4`) or surface color (`C1–C4`) reflects direct archival evidence, documented specifications, OKLab luminance-locked (`ΔL* = 0.0`) Sanborn-guided colorization, or typological inference—and switch instantly to archival black-and-white.
4. **Living-Photographer & Municipal Archive Firewall (`ADR-009` / `ADR-019`)**: Zero unauthorized copyrighted photographs (Vergara, Conzo, Cooper, Rosenthal) are redistributed on public tiles; offline `ADR-019` DORIS (`REC-0040`/`REC-0041`) automated feature extraction remains **disabled** pending written municipal authorization.

## 3. Specific Review Questions for Community Feedback
- Are street-corner landmarks, storefront eras, and rebuilding timelines along **Charlotte Street**, **Boston Road**, and **Crotona Park East** represented accurately and respectfully?
- Are there public-domain oral-history transcripts, community newsletters, or officially cleared photographs that should be credited alongside NARA `NAID 176392`, EPA DOCUMERICA `542493`, and `HUD-3954`?
- Does the historical context banner accurately communicate the agency of South Bronx residents and grassroots organizations (People's Convention, MBD, Banana Kelly) during the `1977–1986` rebuilding era?
- Are `1974–1983` vacancy-weighted night-window dimming levels clear as statistical census approximations rather than individual parcel judgments?
