# Queens terminal phases · independent aerial checks

The three [airport challenges](CITY_AIRPORTS.md) remain open. **Withhold the complete forms in the earlier scenes below.** Keep the date-candidate overlays available for comparison. These checks do not authorize new geometry or exact opening dates.

## LaGuardia · QN8081

* **925082, retired.** The two projecting arms and curved band are visible on the July 2006 and July 2011 federal images. On the 2017 image the two narrow arms still separate groups of aircraft. In the 1951 app scene aircraft occupy part of this pattern. Keep the later paired arms out of a 1951 reconstruction. The Port Authority's two Terminal B dedication dates do not locate individual gates.
* **1216851, current.** In July 2006 the road loop south of the curved terminal encloses a textured patch beside two circular ramps. In July 2011 a northeast-oriented pale block and round southwest end sit within that loop with a conspicuous shadow to the left. A second round feature appears on the western passenger arm in both views. Do not confuse it with the loop feature. The 2017 loop is flanked by a wide western roof and an eastern construction grid. Withhold the finished tower in 1951, 1996, 2001–02 and 2006. The 2008 patch cannot establish how far construction had progressed. The 2010 commissioning report and this interval agree broadly. The height discrepancy remains unresolved.

## JFK · QN8381

**929257, current.** In the [8 April 1994 USGS orthophoto as cataloged by Commons](https://commons.wikimedia.org/wiki/File:JFK_Airport_-_USGS_8_April_1994.jpg), inspect the eastern terminal cluster near (1040,570) on the 1700 × 1300 JPEG. Narrow spokes and a small radial end face aircraft and open paving. The broad continuous arc is absent there. The older distribution link was not independently verified. Check the 1996 and 2001–02 app scenes against this pattern.

In July 2006 the eastern arm already has a straight, light section. The intervening curved band looks broken and much of the center is rough. Saturated white areas defeat a roofing test. In July 2011 and June 2013 a continuous dark arc joins a bright wedge with repeated bays. In 2022 separate paths run from the faceted western roof to the arc. **Withhold the complete wedge through 2006.** Do not remove the separate western form **1267626** on this evidence or assign all portions of the wedge a single 2008 date.

## Source windows

I read the USGS US Topo imagery layers against the seven-date app comparisons. The dates below refer to the NAIP imagery credit in the map margin. At 600 dpi select PDF layers `Images,Images.Orthoimage` in GDAL. Each window lists left, top and side in pixels. White western sheet margins at LaGuardia provide no ground evidence.

| Federal map | Imagery | Window | SHA-256 prefix |
|---|---|---|---|
| [Flushing 2010](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/NY/NY_Flushing_20100330_TM_geo.pdf) | July 2006 | 1120, 12043, 456 | 5698abc8d7518ce5 |
| [Flushing 2013](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/NY/NY_Flushing_20130328_TM_geo.pdf) | July 2011 | 1790, 12274, 456 | 5dc8c2ddeb647e3a |
| [Jamaica 2010](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/NY/NY_Jamaica_20100428_TM_geo.pdf) | July 2006 | 9339, 12489, 457 | dcc338ccdc87308e |
| [Jamaica 2013](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/NY/NY_Jamaica_20130322_TM_geo.pdf) | July 2011 | 10009, 12720, 457 | 118bbafba4ce4354 |
| [Jamaica 2016](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/NY/NY_Jamaica_20160824_TM_geo.pdf) | June 2013 | 9634, 12720, 457 | 44dfdc7ce2bdf075 |

### Later georeferenced checks

Use RGB bands 1–3, zero-based native pixels from the upper left. The TIFF filenames supply the nominal days. The catalog dates and mosaics cannot establish per-pixel exposure times.

* [USDA NAIP 2017 via Commons](https://commons.wikimedia.org/wiki/File:M_4007310_sw_18_1_20170809.tif), 9 August, window (139,4379,463,463), digest prefix `80eb367276e513ca`. Picks (278,139) and (414,137) inside this crop fall about 12 m and 4 m inside 925082. The loop's round end at (344,335) maps to (237,233) in the app comparison and lands essentially on 1216851's edge. Edge placement is inconclusive.
* [USDA NAIP 2022 via Commons](https://commons.wikimedia.org/wiki/File:2022_USDA_NAIP_4-Band_8_Bit_Imagery,_New_York_%E2%80%93_m_4007318_se_18_060_20220915.tif), 15 September, window (5211,7826,773,773), digest prefix `1f2808d4ab29364f`. Arc (356,280) and arm (626,263) lie about 40 m and 10 m inside 929257. Western roof (121,272) falls about 14 m inside 1267626.

Transform pixel centers by the TIFF geotransform and CRS to WGS84. Normalize longitude west to east and latitude north to south against [the pinned frame bounds](../../research/citywide/frame-sources.json), then scale to 10,000 units per side. Distances use the staged polygon boundary and frame width. They test broad association only. Roof lean, resolution and registration can move an apparent edge. Later US Topo editions can repackage the same imagery. Do not count copies as separate observations.

USGS and USDA federal imagery, US public domain for the identified layers. Commons labels the three source files as US government works. [USGS map reuse guidance](https://www.usgs.gov/faqs/are-usgs-topographic-maps-copyrighted) distinguishes other material in US Topo products. Private review only. No media, redistribution, BIN match approval or phase promotion.
