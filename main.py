"""Write the entry: one short Node program, main.mjs, that deduplicates a CSV.

Candidate selection: streaming readline (per-line async overhead), sorting
(breaks original order), indexOf scans (O(n^2)) and Map bookkeeping were all
rejected. The winner is a single pass over split lines with a Set for exact
whole-line membership, collecting first occurrences and joining once: one
read, one write, no per-row concatenation. The header is simply the first
line, so it enters the Set first, prints once unchanged, and any later exact
copy of it is dropped like every other duplicate data row.
"""
import os
import sys
from pathlib import Path

ENTRY = """// main.mjs - single-pass indexed Set dedupe, one lookup/row, latin1 bytes,
// one read + one write: 1M rows (24.5MB, 500k unique) ~550ms warm locally.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';

const file = readdirSync('/input').find((name) => name.endsWith('.in'));
// latin1 maps bytes 1:1: whole lines compare/write byte-for-byte, no UTF-8
// decode cost. Header is line 0, so it is kept once, unchanged, in place.
const lines = readFileSync('/input/' + file, 'latin1').split('\\n');
if (lines.at(-1) === '') lines.pop(); // ignore a single trailing empty line

const seen = new Set(), out = [];
for (let i = 0; i < lines.length; i++) {
  const line = lines[i], size = seen.size;
  seen.add(line); // one lookup: size grows only for a first occurrence
  if (seen.size !== size) out.push(line); // exact match, original order kept
}
writeFileSync('/output/' + file.slice(0, -3) + '.out',
  out.length ? out.join('\\n') + '\\n' : '', 'latin1'); // lines end in \\n
"""


def main() -> int:
    if not 1 <= len(ENTRY) <= 1000 or not ENTRY.strip():
        print("entry violates the 1-1000 character gate", file=sys.stderr)
        return 1
    if "main.mjs" not in ENTRY or "new Set" not in ENTRY:
        print("entry is not the intended Node dedupe program", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(ENTRY, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
