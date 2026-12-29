# Bright line audit · 29 December 2026 UTC

**The warnings agree with the decoded previews.** I compared two full private editions by SHA-256.

| Edition | ChronoNYC-Blocks.html |
|---|---|
| Earlier | `2ae3438c3fd85bacbbc8082c8c2f0f57ccba397aa8b16c7984517a1757ac75dc` |
| Audited | `ca339a233af0c35e8a5db9bd217293bec2ccc647099f0af3b2f3be1a241e509c` |

The HTML bytes before and after the embedded `anomalies` array matched exactly. Companion JSON checks matched for 270 windows after excluding the HTML digest. Anomaly entries increased from 36 to 98. Of the 36 retained, 15 changed only in axis flags. Comparing JSON types matters because Python treats `1` and `True` as equal.

## Independent replay

Read the embedded JSON payload, decode each base64 image as RGBA and compute Pillow 8-bit grayscale. Count a sample only if **both grayscale and alpha are at least 245**. For each row, compare four times its count to three times the full width, accepting equality. Repeat for columns with the full height. Transparent pixels still contribute to the denominator. A separate 12 × 8 synthetic PNG test of [the detector](../../scripts/city_block_lines.py) accepted 9 horizontal and 6 vertical qualifying samples, rejected 8 and 5, rejected gray or alpha 244 and ignored fully transparent white.

- The new check covers 250 windows across four years. Of 1,000 frames, 993 had images. I found 37 with rows alone, 36 with columns alone and four with both. All 77 were in 1924. All flags matched. Of these, 62 gained entries and five existing entries gained a line indicator. One of the five already carried a higher-priority white-area message. The browser sweep shows 66 new visible warnings.
- The 20 detailed windows retain their [source-tile rule](../../scripts/city_block_frames.py). Of 80 frames, 78 had images. Independent preview screening agreed on the eight flagged frames and their axes. Agreement here does not establish equivalence of the two thresholds.

**Use the browser array as indicators only.** Ten existing positive numeric counts became Boolean true. Consult [frame-qa.json](../../research/citywide/frame-qa.json) for the original `white_rows` and `white_columns`. Keep these counts separate from the inclusive preview ranges `bright_rows` and `bright_columns` in `Block-review.csv`. I independently reproduced all 1,080 pairs of preview ranges in the CSV. For 1924, BK1893 has seven source rows and preview rows 67–76. QN1103 has eight source columns and preview columns 93–104.

## Visual checks

I inspected ten decoded 256 × 256 previews. These 1924 coordinates are inclusive and zero-based.

| Windows | Visible evidence |
|---|---|
| BK0402 and MN0203 | Row 61 crosses a diagonal in Brooklyn. Rows 158–160 cross multiple street edges in Manhattan. |
| BK0703 and BK5693 | Bright lines meet near the lower right at rows 241–245 and columns 237–245 in the first. In the second a broad white strip descends from the top band. |
| BX0202 and SI0301 | Columns 182–187 extend below printed matter in the Bronx. A thin stripe at rows 77–78 crosses the lighter field in Staten Island. |
| QN1091, QN8381 and QN1301 | The first two have both axes flagged. Their brightest rows reach just 201 and 193 qualifying samples of 256. The last has a thin vertical stripe at columns 111–112. |
| SI9591 | The 54 qualifying columns mostly occupy a wide pale margin around the dark curved image edge. Counting 54 physical seams would be unjustified. |

Treat a line as a prompt for inspection. A diagonal, short or dim obstruction can evade this test. The audit establishes no cause for the bands and grants no historical approval.
