# R1O · Private archive, replay and size limits

**Keep full delivery held.** Lossless transport brings the four-area review package below 45 MiB. The complete viewer with the pilot assets remains over the limit even when compressed as one file. Keep both builds labeled. The smaller package has no detailed pilot viewport, lab collection or full material library.

This is an independent private budget exercise on staged outputs. [Policy P4](../policy/SYSTEMATIC_RECONSTRUCTION_POLICY.md) applies to `r2_dist`. This measurement neither changes that tree nor redefines its tests. We use 47,185,920 and 26,214,400 bytes for the aggregate and active comparisons. The private builder uses a conservative 10,000,000-byte file cap. All sizes below count bytes rather than allocated disk blocks. Deployment, public access, historical verification and community consent remain separate decisions.

## What counts

1. **Original** counts every source path, except the entire top-level `materials_ktx2_2k/` tier. That exception removes 50 files and 26,712,566 bytes from the full build. It cannot remove an unreferenced sidecar, a fallback PNG or an optional module. The complete comparison inventory includes the detached Empire Boulevard record.
2. **HTTP bodies** assume one successful full GET of each URL with gzip accepted. HTTP headers, retries, range fragments and disk allocation are outside the total. A duplicate under another URL contributes again. These are transport sizes. They cannot predict first paint, memory residency or simultaneous GPU usage.
3. **Archive** counts one copy per distinct stored body plus the actual manifest bytes. Exact equality of the decompressed bytes is required. Shared bodies retain separate URL entries. Existing station gzip content remains an application payload through HTTP negotiation.
4. **Active routes** are conservative request sets calculated from scene and pilot inventories, scripts, entry points and lazy asset references. They are independent of browser timings. The separate **area plus shared** allocation charges every file in the complete tree to one area or to shared. It deliberately includes dormant and unassigned files. It exposes what happens if a client preloads all of a district's modes and the entire shared bundle.

[Design and receipts](../../research/r1/fifteenth/storage/) distinguish the R1N C baseline, R1O A, and the final candidate. The negative test initially stopped for missing evidence, then the transport suite failed on its missing module before implementation. Every experiment now deliberately removes a mesh, substitutes a valid neighboring date strip, damages a compressed byte and attempts a parent path in memory. All four checks must reject the defects. Inputs are read-only throughout.

## Evidence and accounting

The R1N C baseline had 450 default paths and 80,122,255 original bytes. Ordinary gzip where smaller gave 65,759,956 bytes across the URLs. The 448-blob archive including the index totaled **65,616,523**. The 62-path compact source had 46,146,198 original bytes and its archive totaled **43,153,275**. The first R1O builds measured 65,620,918 and 43,158,165 archive bytes respectively. All 512 GET results for A were decoded and compared with their individual input files.

### Redundancy and the remaining gap

- Two pairs are byte-identical. The Basis transcoder JS and WASM under `basis/` have hashed copies under `assets/`. They account for 584,862 original bytes and 259,616 transport bytes of aliases. URL deletion would break assumptions about the loader. Content addressing retains all four URLs.
- The five compact `scene.json` files are semantically equivalent to full scenes. Reserialization changes their source lengths by 2, 8, 20 or 40 bytes, totaling 72. Independent manifest pins matter. Every other non-index compact body compares byte-for-byte against full at the same relative path.
- The 279 pilot GLBs contribute 2,479,564 Charlotte bytes and 5,008,256 Eastern Parkway bytes. Charlotte's embedded pilot manifest advertises 2,297,712, short by 181,852 after the private ranch rebuild. Use the actual leaf bytes. Refresh the **staged** metadata alongside a future full rebuild. The 1K material payload matches 8,393,332 bytes excluding its manifest.
- A direct walk of the local entry, review scenes, nested `path` and `mesh` fields with hashes, pilot manifest, terrain, maps, lights, trees, tilesets and material URLs resolves all compact paths. Ten additional full-tree diagnostics total 93,263 original bytes. They cover IIIF resolution metadata, three review proofs and two sets of tile build sidecars. They remain in the archive. A static walk cannot prove that a code branch will execute.
- **Conditional floor.** The final 57 JPEG, WebP and PNG files alone require 50,271,606 bytes under the smallest independently restorable representation tested for each file. Even zero-cost code and all other assets would leave 3,085,686 bytes over budget. Including 63 KTX2 files raises this to 61,568,290 bytes, **14,382,370 over** with every remaining asset priced at zero. This is a conditional bound within the tested method and exact-byte contract. Other lossless codecs could change it. The whole-stream experiment below permits cross-file compression.

Each URL was independently encoded as identity, gzip level 9, Brotli quality 9 with a 22-bit window and Zstandard level 16 with checksum, and decoded back to the original bytes. In the mixed archive each unique digest stores its smallest tested body once, with a four-byte header length and compressed JSON lookup table. A second test sorts by extension and name, writes name and payload lengths plus every path and body including aliases, then compresses the whole stream with Zstandard level 19. A successful complete parse must recover the input mapping. This second representation sacrifices independent URL reads. Neither experiment replaces the implemented gzip server.

## Private server behavior

[The command-line tool](../../scripts/r1o_delivery.py) builds into a new or empty local destination outside the checkout. It stages data beside the destination and verifies every stored and decoded hash before moving it into place. Source symlinks, unsafe names, invalid sizes, nested destinations and reuse of an existing archive fail. The caller supplies an independently retained manifest SHA-256. Recomputing a new pin on a suspect copy would defeat the comparison. The pin attests to the supplied bytes, without certifying authorship, permissions or historical accuracy.

The server binds IPv4 loopback, never changes the working directory, serves only exact indexed paths and maps `/` to `/index.html`. App query strings remain usable. It rejects foreign Host, foreign Origin and cross-site requests. It does not expose its manifest, enumerate the archive or fetch missing content externally. This is a trusted-machine tool with no user accounts. Do not expose it through a reverse proxy, external preview or network share.

A fresh pin check and blob verification precede each successful response, HEAD and conditional response. Per-representation ETags, `Vary: Accept-Encoding` and private mandatory revalidation prevent a plain response from validating a gzip body. A supported single byte range addresses the decoded representation. A malformed, multiple or unsatisfiable range returns 416. Missing paths return 404 and changed content returns 500. This is a small loopback implementation, with complete files bounded and verified in memory for each request. Do not use it for multi-gigabyte data services.


## Final B verification

The final [archive inspection](../../research/r1/fifteenth/storage/final-reach.json) compared the staged `full/` and `coded/` archives against every source byte and the prior QA inventories. I rebuilt both independently in temporary directories. Both manifest hashes matched the supplied archives. [All 514 loopback GETs](../../research/r1/fifteenth/storage/final-loopback.json) returned bodies that decoded exactly to their input files. No browser cache was used. This includes the on-demand 805,999-byte Union Square Wurts plate. The plate alone transfers as 790,895 bytes when gzip is accepted.

| Package | URLs / blobs | Original | HTTP bodies | Manifest | Archive | Relative to 45 MiB |
|---|---:|---:|---:|---:|---:|---:|
| Full | 451 / 449 | 80,944,110 | 66,555,954 | 116,418 | 66,412,756 | 19,226,836 over |
| Compact | 63 / 63 | 46,967,843 | 43,934,733 | 15,356 | 43,950,089 | 3,235,831 under |

Of the full responses, 424 used gzip and 27 identity. The compact split was 38 and 25. Compact original headroom is only **218,077 bytes**. Check source size again before adding further assets. The full [mixed-codec experiment](../../research/r1/fifteenth/storage/final.json) took 65,654,019 bytes including 26,594 bytes of framing. The single Zstandard stream was smallest at 64,943,341 bytes, still **17,757,421 over**. Neither alternative can satisfy the cap for the unchanged full package. Avoid promising the deficit can be closed by further gzip tuning. Keep full source available for private use, keep optional reviews demand-loaded, and require a separate decision about any future change to coverage, asset format or release size limits.

### Active sets

All counts are bytes in the full build. The review column includes entry code, area record, every dated image, and all local studies, diagrams, linked meshes and plates for that route. The last two columns assign the detached record to Brooklyn, include both pilots' ordinary and optional features in their own areas and charge all 76 shared or unassigned paths to each area. Consequently they include costs a review-only visit can avoid.

| Area | Review only | Review HTTP | Area + shared | Area + shared HTTP |
|---|---:|---:|---:|---:|
| Charlotte Street | 13,190,704 | 11,271,481 | 35,289,339 | 27,492,320 |
| Eastern Parkway | 14,490,110 | 11,306,511 | 39,082,982 | 28,272,840 |
| Union Square | 16,334,098 | 14,523,152 | 30,041,255 | 25,103,861 |
| Astoria | 10,504,996 | 8,607,914 | 24,212,153 | 19,188,623 |
| Empire Boulevard alone | 2,536,407 | 934,714 | Included above | Included above |

The largest compact comparison route is Union Square at 14,992,560 original bytes. The two regular pilot sets cover all 1K materials, weather, terrain, trees, lights, maps, ornaments, worker, transcoder, metadata and every pilot mesh across years. Individually these take 16,680,656 and 18,978,742 bytes. Including fallback PNGs and the listed high-zoom patch gives 20,482,286 and 22,955,876 bytes. Optional Spark code and duplicate Basis paths raise the latter to 26,378,345. Both ordinary pilots together have 23,643,634 distinct URL bytes. Adding the entire corresponding review to each ordinary pilot separately raises the two sets to 27,761,831 and 31,030,279 bytes. Keep these navigation modes separate when preloading. The conservative all-content plus shared comparison fails for three areas on original bytes, and two areas on transport bytes. Even compressed, Brooklyn exceeds 25 MiB by 2,058,440 bytes.

### Error and decision log

| ID | Scope | Challenge | Expected | Observed | Decision | Check | Remaining risk |
|---|---|---|---|---|---|---|---|
| O1 | Charlotte | Legacy mesh total | 183 actual leaves | 181,852 bytes understated | Count real files | Leaf URI walk | Stale source metadata |
| O2 | Five scenes | Equal scene hashes | Verify both pins | Lengths differ, JSON equal | Keep separate files | Parsed data and SHA | Reformatting invalidates pins |
| O3 | Date strips | Swap two valid images | Reject | Rejected | Retain image pins | In-memory substitution | Does not date exposure |
| O4 | URL map | Missing mesh or traversal | Reject | Rejected | Exact inventory | Negative controls | Inputs must be independently audited |
| O5 | Storage | Corrupt body or manifest | Reject even before 304 | 500 | Reload trusted copy | Loopback tests | Local trust boundary |
| O6 | Cache | Gzip tag on identity | Return requested body | 200 | Distinct ETags | Header tests | No shared proxy validation |
| O7 | Area | All modes in one preload | Compare with active limit | Brooklyn exceeds it | Keep lazy selection | Route walk | No memory estimate |
| O8 | Full archive | Lossless 45 MiB | Retain every URL | Exceeds limit | Keep held | Mixed and solid experiments | No release approval |

## Reproduction

Use an audited private build, a new output directory and a trusted pin. The local server needs standard Python only. The examples use the retained B paths. Either archive can be rebuilt via the same command by choosing `site` or `pack`. Only the compact B pin matches the following example.

```bash
set -e
p=.venv/bin/python
s=/workspace/scratch/r1o/b
dest=$(mktemp -d)
pin=$("$p" -B scripts/r1o_delivery.py build "$s/pack" "$dest")
test "$pin" = 604ea07c91abf20c72d450930cac10bec4f39326d9b5f4739bd2434d338224d7
"$p" -B scripts/r1o_delivery.py serve "$dest" --port 8091 --pin "$pin"
```

For the retained full B archive the independent pin is `f5b77244c17a513c611aefbbfa04060ee61f47ea7344806ac35e003648b08270`. Deterministic encoding uses gzip level 9, zero timestamp and normalized OS byte. Use a matching Python and zlib environment for byte-level reproduction. The supplied server permits only loopback access. Stop it when review ends.

The first command below after the variable assignments checks saved numerical receipts offline. The optional replay also needs pytest, local socket support, Python zstandard and the system libbrotli encoder and decoder. The two archive arguments to `reach.py` are optional. Omit both to build temporary archives. The final loopback step independently rebuilds one archive at a time and compares every response to the corresponding source file.

```bash
set -e
p=.venv/bin/python
d=research/r1/fifteenth/storage
s=/workspace/scratch/r1o/b
q=/workspace/ChronoNYC-R1O/QA/b
"$p" -B "$d/check.py"
"$p" -B -m pytest -p no:cacheprovider -q tests/test_r1o_delivery.py
o=$(mktemp -d)
"$p" -B "$d/trial.py" "$s" "$q" "$o"
"$p" -B "$d/reach.py" "$s" "$q" "$o" "$s/full" "$s/coded"
"$p" -B "$d/loopback.py" "$s" "$o"
"$p" -B "$d/check.py" "$o"
```

All 15 synthetic tests passed in the local socket-enabled run. The comparison script is expected to confirm an over-budget full delivery and an under-budget compact delivery. A passing audit means the measurements are internally consistent. It grants no release or historical sign-off.
