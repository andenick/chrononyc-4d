# R1 · Four close-range challenges

**The final comparison frames preserve the broad scene changes. None of the four close-range claims below clears historical acceptance.** The strongest positive evidence is a repeated school roof pattern in the Bronx. The most consequential omission is the possibility of an earlier structure on the Brooklyn library site. A missing orange or cyan polygon cannot establish that land was vacant.

## Independent reading

I read eight shuffled, undated, unlabeled image patches before opening the pairing key. Each covers approximately 80 m square at original sampling. The pilot sources were the 1024 px NYC OTI mosaics before project registration. Manhattan and Queens used the unwarped z18 tile mosaics. Source credit goes to NYC Office of Technology and Innovation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The local inspection crops were enlarged with nearest-neighbor sampling. Enlarging pixels supplies no new resolution.

The [visual observations](../../research/r1/challenge/observations.json) were recorded before revealing the [patch identities](../../research/r1/challenge/key.json). This masking hid the date, model and labels during the patch reading. I had previously reviewed the wider scenes and knew the four study locations. The same imagery appears in the viewer. This exercise tests visual interpretation and identification errors. It cannot substitute for a fresh independent observer, a sealed ground survey or a human decision.

I then inspected the corresponding image-only and outline pairs in the final desktop frames. The review module was `HistoricalReview-CLCb6xOl.js`, SHA-256 `622d5390e7ba6378d8b9212e868f0f5da91dd6e1560b88f6a52d72329cb37332`. All 104 desktop and mobile frame hashes matched their inspection ledger. The close visual checks used 16 desktop captures, eight source crops and four distinct locations. Coordinates below are top-left-origin pixels on the 1440 × 900 captures. No additional browser run or external retrieval was required.

| Pair, 1924 then 1951 | Screen center | Detail at stake | Decision |
| --- | --- | --- | --- |
| D, E · Charlotte Street | 540, 394 | P.S. 61, BIN 2009865, southern projection and two end returns | Repeated pattern visible. Reject an exact unchanged footprint or a measured height. |
| F, H · Eastern Parkway | 651, 627 | Western side of Central Library, BIN 3029665, before and after its modeled opening | Reject a vacant 1924 wedge and a precise construction sequence from this pair. |
| G, B · Union Square | 601, 383 | North pavilion, BIN 1016108, and a nearby former footprint | Reject the smaller historic placement and an exact 1929 build date from these images. |
| A, C · Astoria | 603, 563 | 33-18 31 Avenue, BIN 4008931, and the row toward 34th Street | Broad infill is plausible. Reject an exact bay assignment and an inferred same-year completion. |

## Where a plausible overlay fails

### Bronx · V-BX-07

The two anonymous patches both show a long light crossbar, shorter returns at each end and a central projection toward the pale yard. This is stronger evidence for the gross plan than a single generic school symbol on a generalized map. The cyan outline remains fixed while the apparent northern roof edge changes position.

I sampled four three-column strips in the final image-only frames. In rows 365–395 I located the largest positive grayscale step moving down each strip. The first cyan row in the companion outline frames came from a green-minus-red threshold of 20 in rows 360–406.

| Desktop column | 533 | 539 | 545 | 551 |
| --- | ---: | ---: | ---: | ---: |
| First cyan pixel, both years | 374 | 374 | 374 | 373 |
| Apparent light edge, 1924 | 371 | 371 | 370 | 370 |
| Apparent light edge, 1951 | 386 | 386 | 386 | 385 |

The 15–16 px difference across dates could include roof displacement, shadow, changed fabric and registration. These strips sample one edge and are correlated. They cannot measure ground movement. Obtain an original floor or foundation plan and tie two exterior wall bases to independent ground corners. Keep the displayed 26.31 m height separate from this roof-pattern observation.

### Brooklyn · V-BK-06

The 1924 source contains a long bright diagonal slab-like form with a dark edge and a notch. It remains visible through the unoutlined 1924 comparison. In 1951 a curved light boundary and a darker interruption appear near the elbow of the cyan plan. The raw patches distinguish these forms without resolving whether the earlier feature was a complete building, an unfinished structure or another surface. The 1940 photography underlying the Brooklyn quadrangle predates the modeled 1941 opening. Its 1947 edition date cannot validate a completed library in 1940.

Maintain an unresolved predecessor state. Obtain dated works photographs, permit drawings and an independently anchored entrance return before connecting the two shapes. An opening date alone cannot decide when a physical shell first occupied the site.

### Manhattan · V-MN-07 and V-MN-11

The 1924 patch contains rounded dark shapes and an opaque white band below them. The small amber outline at the upper left lies away from the band, over a smooth light area. The 1951 crop shows a broad pale rectangle below a dark bar and repeated small marks above. Its cyan outline is near the bar. Shadow and blur prevent an identification of those marks or an exact return.

The former record `ipkp-snf6-222613-dd64edd6b90073b1-0` has an approximately 7.41 × 7.27 m minimum oriented rectangle. The [1924 road-axis diagnostic](R1_AERIAL.md) has 7.44 m RMSE. The pavilion's own narrow dimension is about 9.86 m. These area-wide diagnostics cannot locate a specific object and are a warning against fine identification. Obtain a dated north-end site plan or a permitted oblique with independent fixed anchors. Do not use the 1800–2008 interval on the tiny former polygon as proof of a continuously standing object.

### Queens · V-QN-05 and V-QN-10

The anonymous 1924 view shows an irregular tract and a thin forked streak. Repeated bands occur toward the lower edge. A cyan 1922 candidate appears on the dark lower patch in the rendered frame. The 1951 source has a repeated row along the upper frontage. Several cyan divisions cross indistinct dark patches. The imagery distinguishes a broad pattern change, without dividing that row into specific premises.

The present 33-18 outline has a minimum oriented rectangle approximately 21.29 × 6.19 m. The early road-axis RMSE values are 12.75 m and 6.32 m. Even a single present bay is narrower than either diagnostic. The 1924 filter omits the same-year 33-18 record. That omission proves neither vacancy nor construction timing. The lower 1922 candidate is 31-10 34 Street, BIN 4008905, a separate location. Verify original lot boundaries and completion documents before assigning any opening or doorway.

## Replay

Run the [offline checker](../../research/r1/challenge/replay.py) from this checkout with the private source directory present. The optional second argument writes two contact sheets outside the repository. Each row shows the raw crop, final image and final outline in that order. The key stores half-open raw crop bounds and source hashes. These are context crops, with no additional warp or fitted correction.

```sh
python research/r1/challenge/replay.py /workspace/scratch /workspace/scratch/r1-challenge
```

The [Bronx and Brooklyn review](R1_VISUAL_BX_BK.md), [Manhattan and Queens review](R1_VISUAL_MN_QN.md) and [registration rules](VISUAL_REVIEW.md) remain in effect. No new historical state, release authorization or public image export follows from these checks.
