# Build log — Fastest CSV Dedupe Sprint in Node

Slug: u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96 ($2, judged text)
Gate: entry.txt UTF-8, 1-1000 characters. Entrypoint main.py writes entry.txt
containing the Node program main.mjs the judge compares.

## Candidates considered
1. Streaming readline + Set: correct, but per-line async overhead, slower.
2. Sort rows then scan: fast compare, but destroys original order. Rejected.
3. indexOf/includes scan over kept rows: O(n^2) on large inputs. Rejected.
4. Map row -> first index, then sort by index: extra pass and sort. Rejected.
5. has()+add() Set, utf8, for-of: correct baseline, two lookups per row.
6. Filter with Set side effect: concise, callback per row, less clear.
7. Buffer byte scanning with manual newline search: fast in theory, but
   slicing/hashing bytes by hand is longer and error-prone under 1000 chars.
8. Preallocated output array with write index: benchmarked, no clear win on
   this VM, less clear than push. Rejected.
9. Winner: single-pass indexed loop, one Set lookup per row via the size
   trick (size grows only for a first occurrence), split/join once, one read
   and one write, latin1 so lines compare and round-trip byte-for-byte.

## Correctness decisions
- Header is line 0: it enters the Set first, prints once unchanged in place,
  and a later exact copy of the header is dropped as a duplicate.
- Rows compared as whole lines; no CSV field parsing, so quoted commas and
  spacing differences are preserved exactly.
- A single trailing empty line is ignored (pop the empty piece after the
  final newline); blank rows elsewhere dedupe like any other row.
- Empty input writes an empty output; otherwise every output line ends \n.
- CRLF input keeps its \r bytes (latin1 round-trip), dedupe stays exact.
- Input file discovered as the .in file in /input; output mirrors its id.

## Revision after first test
V1 (has+add, utf8, for-of, 748 chars) passed fixed + 300 random brute-force
cases. Benchmarking variants on 1M rows led to the indexed one-lookup latin1
version. Brute force then caught a real bug: writing latin1-read text with
the default utf8 encoding corrupted bytes >= 0x80; fixed by writing latin1
explicitly and re-running the full suite (13 fixed incl. UTF-8 and raw-byte
rows, 300 random vs a Python brute force, all passing).

## Timing (local, throttled VM)
Input: 1,000,000 data rows, 24.5MB, 500,000 unique, output 500,001 lines.
Warm in-process runs of the winning variant: ~513-587ms. End-to-end
`node main.mjs` median of 5: 919ms including Node startup.
Suggested title: Single-pass indexed Set dedupe, one lookup/row, latin1
bytes, ~550ms warm for 1M rows.
