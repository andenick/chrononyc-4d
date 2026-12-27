# R1AG · Charlotte corner and the reservoir approach

**1510 Boston Road now has four printed corner dimensions. Keep the 1500 building gate and Brooklyn pavilion hold.** The reservoir plate is useful for distinguishing two entrances. Neither comparison yields coordinates for new models.

[Frozen design](../../research/r1/thirtythird/pilots/design.json) · [Open questions](../../research/r1/thirtythird/pilots/review.csv) · [Source per observation](../../research/r1/thirtythird/pilots/trace.csv) · [Receipts](../../research/r1/thirtythird/pilots/receipts.json) · [Calculations](../../research/r1/thirtythird/pilots/results.json)

## Bronx • A stronger corner link

The [August 9 1919 Record and Guide p.102](https://archive.org/details/realestaterecord104newy/page/n107) names **1533–5 Charlotte Street and 1510 Boston Road in the same entry** on block 2966. The west side starts 575 feet north of 170th. In feet and inches the calls run 111′9″ to Boston, 54′3″, 107′3″ and 54′. The entry describes five stories, brick, tenement and stores. For the private reader use v107 at original xywh 59,664,360,45. The page date is a publication date. The [July 19 entry on p.51](https://archive.org/details/realestaterecord104newy/page/n56) mentions store 4, complementing the 1916 list in [R1AF](R1AF_PILOTS.md). No count of actual doorways follows.

The four calls reverse the smaller [1915 description on p.246](https://archive.org/details/realestaterecord95newy/page/n271), retaining the same origin. This resolves the missing dimensional comparison for the **1510 tract**. It does not identify a recorded instrument uniquely. Reject block 2939 and a same-number address on Charlotte rather than Boston. The [1916 numbered 1506 description](https://archive.org/details/realestaterecord98newy/page/n233) and [1915 loan](https://archive.org/details/realestaterecord95newy/page/n272) agree with the unnumbered April 1921 [p.262](https://archive.org/details/realestaterecord108newy/page/n267) and [p.295](https://archive.org/details/realestaterecord108newy/page/n300) descriptions. The latter prints a $40,000 satisfaction with the June 1915 date. The 1921 descriptions repeat one journal family's evidence.

* **Chain test.** Assume one continuous Wilkins/Boston edge from the east side of Wilkins at 170th. The [parent](https://archive.org/details/realestaterecord95newy/page/n267) reports 276′3″ for the combined west and southwest frontage. Page 246 gives the south end at 550 ft. The 1506 start of 701′10″ minus 550 ft leaves 151′10″. Adding the 1506 frontage of 70′2″ and 1510 frontage of 54′3″ gives exactly 276′3″. Reading all lengths as decimal feet instead gives a 0.70 ft shortfall. The sum cannot assign the remainder to 1500 or rule out a further subdivision, overlap or intervening gap.
* **Direction test.** For 1506 assume orthogonal local cardinal directions and straight segments. Taking SE and SW literally at 45° misses closure by 36.96 ft. Solving for the diagonal bearings with the 43 ft southeast leg, 47′8″ south, 50 ft east, 107′3″ north and 70′2″ southwest gives 66.42° south of east and 16.71° south of west. Replacing the printed 50 with the erroneous 30 in OCR T108 line 122330 also permits closure, at 40.60° and 26.77°. The image decides that transcription. Under a similar rectangular assumption the 1510 road chord is 0.063 ft shorter than its printed length. Neither sketch supplies street curvature, absolute bearings or an approved outline. The shared 107′3″ is consistent with a common side.

## Brooklyn • A distinct gate

The Board of Water Commissioners' 1867 *Brooklyn Water Works and Sewers* [plate 51](https://archive.org/details/brooklynwaterwor00broo/page/n294) shows the Flatbush diagonal, Underhill Avenue and the inset Mount Prospect gate house. Use w294, original xywh 196,328,950,800. The two street labels and diagonal approach belong to a reservoir. The sheet has no demonstrated registration to the reader's aerial and cannot locate the later Plaza shelters. [Plate 54](https://archive.org/details/brooklynwaterwor00broo/page/n300) sections that gate house. The engine house elevation on [leaf 290](https://archive.org/details/brooklynwaterwor00broo/page/n290) is another building.

[Page 45](https://archive.org/details/brooklynwaterwor00broo/page/n78) gives 11.08 acres for the grounds, roughly three quarters occupied by works, 20 ft water depth and 198 ft high water above tide. No transfer to NAVD88 or modern grade is justified. [Page 46](https://archive.org/details/brooklynwaterwor00broo/page/n79) explicitly places the beginning of separate service in the December 1864 account. [Page 47](https://archive.org/details/brooklynwaterwor00broo/page/n80) describes the surrounding fence, gateway and stairs on Flatbush. Three previously unreferenced questions in 1811–1864 now have open leads. Only the service paragraph gives an explicit month. The surrounding descriptions are retrospective and the access construction date is unresolved.

## Check against the running build's saved views

I compared ten R1AF areas-c images and the two 1280 field-c sets for records, 1951, 1996, 2024, new card, new and prior zoom and register. The 1924 Charlotte control withholds the selection. Switching records to 2026 adds an orange curved polygon across blurred divisions. Dark edges in 1951 and the more distinct light recessed roofs in 1996 and 2024 cannot identify the earlier lot split. The enlarged 1916 lease sits among dense columns and is harder to pick out than the 1921 extension. Center the new crop on Charlotte and keep the 1500/1510 distinction visible.

All five Brooklyn plans withhold the pavilion selection. The 1924 divided entrance and later treed approaches frame the park south of the Arch. The earlier printed photo shows the raised reservoir behind the columns, and the later reader excerpt describes a north-end trolley landing. None of these places the Flatbush gateway on that park walk. No third shelter photograph, measured entrance tie, independent solar instant, ground snow observation, or service dates delimiting the actual eastern rails emerged from these pages. Do not promote a winter or transit reconstruction. No reserve imagery was used for tuning or visual matching.

## Offline replay

From the checkout with the original private caches present, run

```sh
d=research/r1/thirtythird/pilots
python -B "$d/replay.py" /workspace/scratch/r1ag-pilots | diff - "$d/results.json"
```

The check pins 70 field and ten plan captures, including ten reserve hashes solely for integrity. It verifies the source bytes and exact observation-to-source joins. Manual readings still require the pages. All locators refer to original image pixels with top-left origin. Receipts include unused adjacent leaves and lookup indexes. No raster or personal names are reproduced here. US historical public-domain print sources are retained for private review only. All ten observations remain open.

| Case | Era | Risk | Test | Observation | Limitation | Decision | Next check |
|---|---|---|---|---|---|---|---|
| 1510 | 1915–19 | Address substitution | Reverse calls | Four lengths agree | One serial | Retain corner link | Deed |
| 1506 | 1921 | OCR digit | Compare page | East 50 | Both parses can close | Reject 30 | Bearings |
| 1500 | 1915–21 | Infer title from remainder | Sum frontage | Exact to printed units | Same baseline assumed | Withhold | Subdivision map |
| Reservoir | 1864–67 | Wrong gateway | Read plate and text | Flatbush stairs | Access date unknown | Distinguish uses | Survey |
| Source trace | R1AG | Citation drift | Reverse rows and swap one digest separately in memory | Both rejected | Matching bytes cannot verify interpretation | Preserve page locators | Independent transcription |
