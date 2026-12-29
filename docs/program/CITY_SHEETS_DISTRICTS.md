# 1950 district descriptions and the NYC ledger

The [New York geographic index](https://nara-1950-census.s3.amazonaws.com/metadata/json/ny.json) has **20,306 rows and 20,305 distinct enumeration district IDs**. The repeated ID, Suffolk 52-290, lies outside NYC. All **10,844** NYC districts join exactly once to the [ledger](CITY_BLOCK_BRONX.md). All five county names, district prefixes, ledger source IDs, county map directories, file lists and original description image filenames agree after path normalization. Agreement with the index cannot establish that the description attached to an ID belongs there. Two printed corrections and seven additional suspect descriptions matter for place searches.

Only geographic descriptions, district identifiers and map and description references were compared. No individual schedules or personal data were consulted. This is an index audit. The printed corrections below rely on the earlier [page checks](CITY_BLOCK_BRONX.md). The seven additional cases still need visual inspection of the original entries.

| Borough | County | Prefix | Rows | Descriptive text | N/A | VOID |
|---|---|---|---:|---:|---:|---:|
| Bronx | Bronx | 3 | 2,105 | 2,098 | 7 | 0 |
| Brooklyn | Kings | 24 | 3,811 | 3,791 | 20 | 0 |
| Manhattan | New York | 31 | 2,445 | 2,439 | 4 | 2 |
| Queens | Queens | 41 | 2,193 | 2,162 | 31 | 0 |
| Staten Island | Richmond | 43 | 290 | 290 | 0 | 0 |
| **Total** | | | **10,844** | **10,780** | **62** | **2** |

Of 10,844 references, 32 link to inspected scans and 10,741 to listings only. Of the 71 unassigned, 70 lack an index image and one has a printed conflict. The 70 include 61 N/A, one VOID and eight Manhattan descriptions with text but no image (31-259, 260, 522, 523 and 2437–2440). Keep the image status separate from the text status. A checked page can cover several districts.

## Printed conflicts

Image numbers here are the four-digit JPEG suffixes, which can differ from pagination. For instance, [0031_0505](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0031/New_York-0031_0505.jpg) is New York printed page 499. Exactly two NYC entries have a different county prefix in the original image path. Both also have the wrong place at the beginning of the description.

- **31-1695** has Queens text and reference 0041_0592 in the index. The Manhattan entry appears between 31-1694 and 31-1696 on 0031_0505, around West 173rd and 174th streets. Use the printed Manhattan summary and retain the original reference for audit.
- **41-1695** has N/A. [0041_0592](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0041/New_York-0041_0592.jpg) prints 31-1695 under a Queens heading. Leave 41-1695 unresolved. Do not transfer the text solely by sequence.
- **43-30** has Sharon town text and reference 0047_0005. [0043_0010](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0043/New_York-0043_0010.jpg) prints Richmond 43-30, tract 91. Use that printed summary. Schoharie 48-30 has N/A between two Sharon entries, insufficient grounds to assign it any text.

## Seven additional descriptions to withhold from search

Keep the original index and ledger intact. A suspect entry can still be found by district ID. Withhold the descriptive text as a place match pending a comparison of the printed number, county heading, street sequence, tract and block numbers. AD means Assembly District.

| District | Reason for review | Geographic scans to check |
|---|---|---|
| 3-909 and 3-944 | Identical AD 2, tract 139, block 2 text between AD 7 records. Tract 139 fits the neighbors of 909 much better than those of 944. | Compare Bronx 0305 and 0317, including the AD digit, Washington Avenue and Gouverneur Place. |
| 3-1169 | AD 10, tract 236, image 0500 interrupts AD 9, tract 300 at 0398–0399. 3-1469 has N/A beside 3-1470 and 1471 on 0500. | Read Bronx 0398–0399 and 0500. Test both numbers independently. |
| 24-2181 | Exact repetition of 24-2101, AD 14, tract 491, blocks 1, 11 and 12. The surrounding 2180 and 2183 are AD 15, tract 563. | Compare Kings 0705 with 0732–0733 for McKibbin, Bushwick, Moore and Humboldt. |
| 24-2182 | Kings 1068 interrupts 0732–0733. Its AD 21, tract 510 fits 3181 and 3183, with 3182 recorded as N/A. | Check Kings 0732–0733 and 1068–1069 for both district numbers and the Regent Place boundary. |
| 41-445 | Repeats 41-253 and 254, AD 2, tract 25, Queensbridge Housing Project, between AD 3 records. | Compare Queens 0148–0149 to 0085. Check the printed place and tract as well as the map reference. |
| 43-35 | Despite a Richmond heading it describes Fort Tilden and Jacob Riis Park in Queens. AD 12 is unique among Richmond descriptions. Queens 41-2117 references the same tract 916 and block 92. | Check Richmond 0012 and the Queens entries around 41-2116A–D and 2117. Do not infer a transfer to any subdivision. |

## Additional checks and limits

- Keep **31-258** (VOID, 0733 between 0090 and 0091 among the available references) and **43-208** (0083 between 0085 and 0086) as weaker sequencing leads only. The latter shares tract 20 with 209. A jump alone does not prove a bad link. The second VOID, 31-521, lacks an image.
- Eight apparent spelling or transcription variants remain in the source. These are Broux at 3-927 and 3-2083, Manhattan horough at 31-453 and 31-976, Mahhattan at 31-1356, Menhattan at 31-2165 and 31-2227, and Manhatten at 31-2285. Use the county field for borough filtering.
- Excluding N/A and VOID, 59 distinct descriptions repeat across 237 NYC rows. Repetition alone is weak evidence. For example, multiple districts within 31-924–948 refer to parts of Stuyvesant Town.
- Outside NYC, Lewis 25-11 closely resembles Brooklyn 24-3786, tract 1222, and Rensselaer 42-18 closely resembles Queens 41-1509, tract 1551. Neither is an extra NYC district. Across the statewide file 386 nonempty description paths have numeric prefixes differing from their district prefix. This is a mechanical count, including grouped differences outside NYC. It does not establish 386 errors.

## Reproduction

Use the [geographic index builder](../../scripts/city_census_index.py) and [cache instructions](CITY_BLOCK_BRONX.md). The raw JSON SHA-256 was `0019260f3aa1f6d194f50e0b38a00f7341d01cf7212195ccec7e1edf40c0a044` and the CSV SHA-256 was `3e7766ffaf69fb36a8868bf6bb53200b58b81f2d10af0c8bd26c819110116831`.

1. Walk each county/city enumeration. Keep county name, ed, description, description_image and map_image. Retain district suffix letters. Check uniqueness before joining the five counties on ed. Compare the original file to index_description_file, separately from the working description_url.
2. Count literal N/A and VOID separately. Compare the opening borough name with the county crosswalk, using Richmond for Staten Island. Compare the numeric prefix after New_York- in each available description path to the first part of ed.
3. Group the remaining text by exact equality. Within counties sort district numbers numerically, inspect isolated AD changes and large image jumps, and compare separated duplicates against nearby tracts. Look for analogous text under other counties. Record any competing readings before changing a search match.
4. For a scan, substitute the zero-padded county prefix and image suffix in the linked example above. Verify the county header and the line for the requested ID. Preserve the source bytes and record the image digest, printed page and evidence for any correction. A district description cannot verify an individual building or a reconstruction.
