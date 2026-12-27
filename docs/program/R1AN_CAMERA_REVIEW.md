# R1AN · Independent check of the Brooklyn subject camera

**The Arch now clears the desktop legend by 28.711 CSS pixels after returning from 320 px. The previous camera left 5.379 px, below the 8 px requirement.** Both runs retain every measured interior pixel. The camera fix does not resolve keyboard visibility at 320 px.

## Frozen comparison

I read the [design](../../research/r1/fortieth/design.json), the [capture code](../../scripts/qa_r1an_resize.py), the viewer controls and the two eastern_pkwy reports in the private R1AN QA package. I checked only the sequence through `1892-desktop`. The earlier index starts `e396c9e36215`, the revised index `c7f5f49e42c8`. I verified 30 canvas PNG and 12 page JPEG digests and inspected all 12 pages. No fresh browser run. The subject key includes 1892, but the scene is April 26, 2026, at 13:00 with the 1996 aerial. The earlier [74° clipping result](R1AM_SUBJECT_REVIEW.md) remains a separate failure.

I decoded all 1,488 position rows in four primitives from the pinned local Arch GLB, SHA-256 `d46e2353ea1a245a5c635a2de56b5831c48a50366cd14891ad7b52b97ce1b457`. I used each accessor and buffer-view offset and stride, applied recorded view and projection matrices to local positions and divided by homogeneous depth. All vertices passed the near and far test. The minimum gap includes viewport edges and the recorded panel rectangles in canvas-relative CSS pixels. For each panel I took the largest of the four axis separation distances from the subject box.

| Step and page width | Earlier gap | Revised gap | Earlier → revised core pixels | Ordinary submissions per frame |
|---|---:|---:|---:|---:|
| Start, 1034 | 46.024 | 46.024 | No mask | 175 |
| Front, 1034 | 16.701 | 16.701 | No mask | 64 |
| Resize front, 390 | 31.436 | 16.483 | 29,716 → 37,018 | 60 |
| Request front again, 390 | 16.483 | 16.483 | No mask | 60 |
| Alternate, 320 | 21.174 | 23.055 | 16,506 → 15,056 | 24 |
| Return alternate, 1034 | **5.379** | **28.711** | 66,355 → 54,683 | 24 |

At 390 the earlier camera stayed at the desktop eye until another explicit request. The revised resize and explicit request match in canvas bytes, page bytes, matrices, inventory and panels. At 1034 the returning alternate's earlier projected box was (183.99, 201.84) through (461.93, 580.29). Its lower edge nearly touched the legend beginning at 585.67. The revised box is (198.80, 215.58) through (451.03, 556.96). The smaller subject gains room around the plinth.

**Diagnostic check.** In all six masked groups the view and projection arrays match exactly across ordinary, coded, isolated and repeat passes. Full inventory lists match within each group and include the subject among attached models. The ordinary and repeat PNGs are identical. I used a three-by-three isolated red neighborhood within eight channel levels of the target and excluded the outer image edge. Every retained center remains red in the coded image, with none inside a measured panel. Each diagnostic reports twelve subject submissions across three frames. Draws here refer to the settled ordinary foreground. The new probe reads ground uniforms before diagnostic early returns. This verifies the recorded ground camera, without individually proving every model's shader matrices or counting untagged ornament silhouettes.

## Visual and interaction limits

* **Observed at 320 × 740.** Both alternate records name `subject-reverse` as the active element. The full page cuts off inside the Memorial Arch button. The focused Other side button and its outline are below the visible sidebar. At 390 × 844 the subject outline and both actions are visible, but the last-request note continues past the bottom. Test the focused element's rectangle against both the scrolling panel and the window, then bring it into the nearest visible position after a layout change. DOM focus alone misses this failure.
* The opening and both bases remain readable from the front. The alternate compresses the passage and puts the dark crown against a window grid. The return gains bottom margin without separating the crown from this background. See [the measured contrast check](R1AN_PILOTS.md). Geometry clearance does not imply historical or perceptual accuracy.
* **Source inspection only.** [SubjectView](../../viewer/src/scene/SubjectView.ts) combines raw year availability and pilot holds. [TilesViewport](../../viewer/src/scene/TilesViewport.ts) defers a requested resize while above or withheld. A pending fit can run on reopening. The resize observer watches the canvas parent. A panel can change height or appear without resizing that parent. In [main.ts](../../viewer/src/main.ts) the 1970–88 Bronx banner updates after the date setter. Recheck clearance after toggling that banner at fixed desktop width, including 1985 → 1986. Also test a status line wrapping or the aerial-only overlay disappearing. These are risks outside the measured Brooklyn sequence.
* Previous view targets the last enabled subject, with fallback to another enabled subject or the era slider. The use of `preventScroll` can leave a fallback outside the visible panel. Try Previous while all subjects are disabled, then reopen the model. A plain click or tap can trigger OrbitControls' start event before any drag. The current handler releases automatic fitting on start. Compare a tap followed by resize with a real drag followed by resize. Neither interaction was judged from the through-desktop captures.

This review covers two saved Brooklyn sequences through the first desktop return. It makes no pass claim for subsequent year changes, manual motion, Bronx controls, physical devices or historical reconstruction.
