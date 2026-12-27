# R1AP · Astoria school, mill passage and two competing street matches

**Keep the corner and all early structures unassigned.** The 1916 municipal table separates two contracts that could easily produce a false match for Fourth Avenue at Jamaica. The three previously blank early evidence questions gain exclusions only. There is still no 1721 roof specification, documented buried drain at the 1753 mill, or verified 1784–1810 crossing interruption.

## Tests against the prior record

The [design](../../research/r1/fortysecond/queens/design.json) reserved competing school sites and later alterations, boat passage versus buried drainage, and weather versus actual ferry service before the page search. I read the retained JPEGs and checked the following earlier print controls. The [trace](../../research/r1/fortysecond/queens/trace.csv) gives page links, locators and digests for each new reading. All eight readings stay open, with three district observations and five exclusions.

**School, QN/E02/T05.** In *History of Queens County* (Munsell, 1882), p284, read the bottom left before the top right. The May 20, 1721 deed places an existing school on the premises. “Perhaps about 1845” qualifies the later sale and the text describes kitchen reuse. The small school built in 1734 on another donated site is a separate entry. Kelsey (1896) p70 mentions annexation to a dwelling roughly fifty years before publication. Both accounts invoke Riker. Riker’s 1852 p154 already reports kitchen reuse in its footnote. The later estimates do not narrow the sale to a single year or establish that a roof survived unchanged. Thirty by twenty feet concerns the premises. An old school roof still requires a specifically identified construction or repair account. The Kelsey Internet Archive selector 67 displays printed p70, while selector 70 actually displays p73 and a much later Fifth Ward school.

**Mill, QN/E02/T09.** Munsell p271 describes a channel with a gate at either end for people passing by boat when the dam obstructed navigation. The reasoning and sequence closely follow Riker p160, including uncertainty over the bolting apparatus. Allow one historical account pending an independent section or grant. The 1914 Queens borough report supplies a genuine counterexample to matching on “Sunswick.” Page 99 introduces assessment maps and lists forwarded to the Board of Assessors. On p100 the sixth entry is a First Ward sewer from Wilbur Avenue to North Jane Street on **Sunswick Street**, $1,257.10. A street assessment 161 years later cannot establish the alignment, burial, construction date or continued use of a channel on **Sunswick Creek**. Nor does the text preclude a later drain.

**Weather, QN/E03/T12.** Onderdonk’s *Queens County in Olden Times* (1865), p86, includes a July 19, 1796 entry on rain and harvest conditions. The October 6 sale notice in the other column describes two different roads, one from Newtown to the Hell-Gate ferry, the other to Flushing Bay. This identifies how a destination was advertised, without a sailing log, contemporary timetable or reported cancellation. The twenty-acre property with a piazza and green before the door cannot furnish an entrance to the 230-acre property advertised in 1794. Keep the 1782 notice, the 1801 regulations and this weather passage separate. A crossing log or dated suspension naming the route remains necessary.

## Fourth Avenue and a false match within one ward

The [1916 heading and first 29 entries](https://archive.org/download/annualreportofpr1916quee/page/24_w820.jpg) and [eight continuing entries](https://archive.org/download/annualreportofpr1916quee/page/25_w820.jpg) describe completed street assessment contracts. I transcribed all 37 amounts in cents, stopping before the separate repaving heading. They sum to the printed **$280,295.58**. This tests the transcription and list boundary. The alignments require the printed lines themselves.

| First Ward row on p25 | Limits as printed | Amount |
|---|---|---:|
| Fourth Avenue, row 2 | Jackson Avenue to Washington Street | $11,471.77 |
| Ninth Avenue, row 6 | Broadway to Jamaica Avenue | $6,899.04 |

Joining the street from the first with the limits from the second would incorrectly supply a 1916 completion for the study segment. The separate Third Ward Fourth Avenue repaving group below the total also fails. Keep the 1920 Fourth Avenue completion and map 696 inquiry from R1AG distinct. These limits do not reverse the 1908 Fourth and Jamaica directory entry to a side, doorway or modern address. A 1907 Trow text request returned HTTP 500. The 1898 alternate directory OCR led back to Fourth and Washington. No dual-numbered frontage emerged.

I inspected all five recovered R1AO views of 33rd Street and 31st Avenue, index `9c96f50f77bededc79d96d0d5605cfaaf98aa5121d82dbd40a8e4bbbc70493e9`. The 1924 pairing withholds 33-02. The 102-year comparison places the orange strip over a pale band. The 1951 image puts most of that outline in dark tones. The 1996 and 2024 views show elongated light roofs, intervening dark bands and a more legible crossing in 2024. A roof outline and pavement tone cannot choose the historical entry face. No ground-level doorway or dated renumbering evidence is present in these views.

## Use and replay

The eight unchanged JPEGs are US public domain print editions issued before 1931, for private comparison. Retain attribution to Internet Archive and the credited collections. Columbia supplied Munsell, Allen County Public Library the Kelsey volume, Cornell the Onderdonk volume and University of Illinois Urbana-Champaign the borough reports. The [receipts](../../research/r1/fortysecond/queens/receipts.json) separate retained pages from metadata, discovery texts and rejected probes. Use only the retained list. No community authority, property, deployment or reconstruction decision changes.

**Display warning** for Onderdonk p86, SHA-256 `a98f86f9c271df46e7a84512eca7c9a0bc1a24498f36b7cccb7603023f610528`. Unrelated entries include an apprentice pursuit notice, racial terminology and a fatal assault. Contextualize this page and avoid decorative use.

```sh
python research/r1/fortysecond/queens/replay.py /dev/shm/ap-queens /dev/shm/chrononyc-r1ap/Evidence/QA
```

The offline replay verified 3,212,779 bytes in eight JPEGs, 11 links, eight observation keys, five area images with expected selection states, the three prior blank questions and the contract total. Page interpretation remains manual.
