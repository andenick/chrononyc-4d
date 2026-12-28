# ChronoNYC 4D · Engineering closeout and continuation

**Continue from the public branch `p2-gpu-vault-pipeline` in a fresh checkout.** The tested source snapshot is `558aae4d2ebd989fa2a0777c7b3efbe796fcaa60`. Use the current branch for subsequent notes. Public Pages and R2 remain on hold pending human and South Bronx community review. Source availability grants no license to publish the reconstruction.

## Read in this order

1. [Mobile verification and reproduction](MOBILE_3D_HANDOFF.md) covers the private build, touch tests and differences between the two viewers.
2. [R1AP map review](R1AP_REVIEW_MAP.md), [pilot studies](R1AP_PILOTS.md), [Manhattan](R1AP_MANHATTAN.md) and [Queens](R1AP_QUEENS.md) explain what remains uncertain. Read the independent [Manhattan](R1AP_REVIEW_MN.md) and [Queens](R1AP_REVIEW_QN.md) reviews before promoting evidence.
3. [Engineering postmortems](../ENGINEERING_LEARNINGS_AND_POSTMORTEMS.md) and the [reconstruction policy](../policy/SYSTEMATIC_RECONSTRUCTION_POLICY.md) govern changes. Use [P2](../P2_CONTINUATION_REPORT.md), the [GPU handoff](../HAMTARO_GPU_HANDOFF.md) and [continuation QA](../CONTINUATION_QA.md) as dated records. Older branch names, release instructions and test counts may have been superseded.
4. [The program](PROGRAM.md) and [R1AP priorities](../../research/r1/fortysecond/priorities.csv) describe the work still open. Preserve a record of contradictory readings and missing sources.

## Lessons from the mobile release

**A successful HTTP response can hide a broken route.** A sleeping VM discarded a temporary build. Its server stayed reachable and returned the old index via the single-page fallback. Verify the returned index digest, JavaScript bundle and one scene-specific resource after a cold restart. Keep the authoritative source and build instructions outside temporary storage. A workspace port is suitable for short tests. The owner-only Site hosts the reviewed build independently.

**Separate access, delivery and interaction checks.** A clean mobile browser reached the correct sign-in prompt. This confirms routing through the identity gate only. Browser QA used a local build whose 452 files matched the deployed Site source. Only an authenticated physical-device test can confirm the full owner experience. Leave the Site owner-only while checking. Avoid copied session cookies, access tokens in reports or public workarounds.

**The four-area viewer and two detailed pilots have different capabilities.** The area selector opens Plan on each switch. Tap 3D again. Test Charlotte Street, Eastern Parkway, Union Square and 33rd Street at 31st Avenue separately. Ordinary building volumes come from extrusions. A zero count of individually modeled landmarks can be correct. An early test incorrectly waited for a positive landmark count at Union Square. Verify the selected area, ready state, actual draw calls, projected image and camera movement. A changed image alone can be an animation. Check camera orientation after a drag and projection scale after pinch and Fit.

**A date is attached to each layer.** In the reviewed default comparison the background is a 1924 mosaic and the volumes use 2026 records. A visually persuasive overlap cannot date a wall, demonstrate occupancy or establish historical vacancy. Photograph, map edition, survey, administrative record and inferred effective interval need separate provenance. Unknown geometry stays withheld. A withdrawn selection must clear the inspector and remain withheld across resize, date changes and camera operations.

**Use two kinds of verification.** Technical checks covered two phone widths, the pilot and comparison views, the four comparison areas and 428 repository tests at the snapshot. Evidence review must separately compare source images, geometry and historical claims. The technical result does not complete R1. All six rounds remain unaccepted.

## Findings that prevent repeat mistakes

* **Bronx.** A route described as open by an author may follow an earlier direction to open it. Track the event dates separately. A school or highway name cannot locate the historical building. Test the footprint against its neighbors and time interval. A clipped outline, a withheld model and an absent record have different causes.
* **Brooklyn.** The historical meeting date and the construction interval can differ by years. A distant boring cannot fix the grade at the Arch. The first repaired minimap missed a tap on a painted edge. The revised map passed that specific edge test. Preserve a failing case and rerun it after changes to projection, hit tolerance or scaling.
* **Manhattan.** Rotating a keyed plate can identify the correct block while leaving a frontage turn uncertain. The 1912 first-reach estimate varied from 9.52% to 12.18% under a six-pixel perturbation. A close ratio does not identify the historical corner or justify a roof, grade or gate.
* **Queens.** Separate contracts with similar street names can refer to different localities. The canal account explains gates used for boats without proving a buried drain. Preserve rejected matches alongside favorable ones so a later reviewer can see why a feature is absent.

R1AP logged 31 observations against open questions, including 17 rejected scope matches. Its 52 trace links point to 33 distinct source images. Across the combined register, 352 of 480 open questions have observations, with 716 observations in total. A link or a second mention is not independent corroboration. Record source ancestry and the limits of each comparison.

## Release discipline

The public GitHub history separates the release snapshot from earlier private work. Start with a clean clone of the public branch. Never merge the old private lineage wholesale. Review the complete outgoing history for internal drafts, reviewer information, restricted evidence and superseded images. Deleting a file only from the tip leaves it in prior commits. Push only reviewed paths with `[skip ci]`, a normal fast-forward and a remote ref check. Keep the project branch separate from main unless a merge is requested.

To test a release, use a Git checkout. The offline pack test reads Git metadata and failed in an extracted source tarball. A clean single-branch clone passed. Verify the review build against `builds.pilot` in [the manifest](../../research/r1/fortysecond/verification.json). Keep private base ZIPs in unsynced storage. A clone contains source and instructions, while the private review payload is assembled separately.

Before release, rerun research, Wave 6, reconstruction policy, pytest, TypeScript, Vite and mobile QA. The reference gates are 22 research checks, 5 schemas and 11 findings, 279 tiles and 5 protected structures with zero violations. Active assets measured 14.68 MB against 25 MB and total assets 19.01 MB against 45 MB. A Vite chunk warning and one dependency deprecation warning remain. Record warnings separately from failed tests.

Keep SQL 001 and 002, both research validators, research findings, Wave 6 schemas, the WS12 material swatches and the Blackwell bootstrap immutable. Verify every protected path against `27dca5b`. Keep monument and ruin window alpha at zero. Keep ADR-019 disabled, Amber evidence quarantined and Red models blocked, including ColorMNet, SuperPoint, PerspectiveFields, EfficientLoFTR, DUSt3R, MASt3R, VGGT and INRIA 3DGS. The 1931 Sanborn raster threshold is 2027-01-01. Verify edition and source rights even after the date changes. Keep unsupported arson claims at zero. No Argon directories, tracked files over 10 MB or synced files over 64 MB.

## Next operator

1. Use a physical phone with the owning account. Repeat all four routes over mobile data and Wi-Fi. Check touch gestures, rotation, backgrounding and recovery after a context loss. Capture only the app surface and redact account information.
2. For each new claim, identify one explicit question, the source edition, page or frame and its independent control. Record what would disprove the reading. Inspect before and after in the built app. Keep an unresolved result open.
3. Resolve the Arch shadow residual with independent control. Verify Boston Road and Eastern Parkway transit alignment and dates before promoting provisional tracks. Recheck frontage and landmark conflicts at Union Square and Astoria. Keep uncertain structures and historical phases withheld.
4. Recheck hardware and vault availability before running the GPU checklist. A dry run, plan or generated command graph does not prove the stage ran. Preserve the original vault and isolate any derived artifacts by rights tier.
5. Obtain separate authorization for outreach. Record reviewer consent, corrections and withdrawals separately from source code. Public release still requires explicit human and community sign-off.
