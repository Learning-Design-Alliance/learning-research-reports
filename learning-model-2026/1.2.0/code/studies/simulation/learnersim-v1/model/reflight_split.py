"""The re-flight corpus split: KDD Cup Algebra I 2006-07 train into sealed halves A and B (PROCESS 39 (4)).

Written 6 Nov 2026 from registry metadata only (data/ATLAS.md "Shared by David": the file name
`algebra_2006_2007_train.txt` and its size, 546,631,752 bytes; the KDD Cup development-file schema, which names
`Anon Student Id` as the learner column). The file has NOT been fetched, opened or listed by this programme; no row,
count, learner id or outcome of it has been read. This module opens no file at all: it maps a learner id string to a
half, and states the procedure by which the ids will be read when the re-flight's registration is approved.

THE RULE (version 1, frozen with this commit; any change is a new version written before the corpus is opened):
    half(id) = "A" if sha256(SALT + "\\x00" + id).digest()[0] is even, else "B"
with id the `Anon Student Id` field exactly as stored (UTF-8 bytes, no trimming or case change) and SALT below. A
learner is in exactly one half; every row of a learner goes with that learner. Half A is reserved for the next flight
(the re-flight of `next-answers`); half B stays untouched for a later flight. Each half is spent independently: reading
half A's outcomes spends half A only.

A STRUCTURE-ONLY COUNT before the re-flight (allowed by the maintainer, 6 Nov; registration s11 C4 and Amendment 1
m8): steps 1-3 below may run as a pre-flight input, reading the learner column only; the counts it gives are a
report-only input and never re-shape the H worlds already sealed (re-drawn worlds would be an extra, report-only
rehearsal). Outcome columns are never parsed before the re-flight's own registration is reviewed.

PROCEDURE (steps 1-3: the structure count; step 4 only when the re-flight is approved):
  1. Fetch the file to a working copy and check its byte count (546,631,752) and MD5, registering it in
     data/data-sources.json in the same commit that first reads it (CLAUDE.md).
  2. Check the header against the KDD Cup development schema; stream ONLY the learner column (`cut -f2`, after the
     header check confirms field 2 is `Anon Student Id`), so no outcome byte reaches Python.
  3. `python3 reflight_split.py --assign <ids-file>` (the header line is skipped) writes the id -> half map to scratch and prints counts only
     (learners and rows per half). Those counts are structure, not outcomes, and are committed as the split record.
  4. The re-flight's run code reads half A's rows only; half B's rows are dropped by the loader before any outcome
     column is parsed.
Balance is not tuned: the halves are whatever the hash gives (expected 50/50 of learners, binomial spread).

    python3 reflight_split.py --selftest          # determinism, golden values, balance on synthetic ids
    python3 reflight_split.py --assign ids.txt    # (at the re-flight only) counts per half; ids from cut -f2
"""
from __future__ import annotations

import hashlib
import sys
from collections import Counter

VERSION = "1"
SALT = "lda-wholemodel-reflight-kddcup2010-algebra_2006_2007-v1"
CORPUS_STEM = "algebra_2006_2007_train"
GOLDEN = {"stu_000000": "A", "stu_000001": "A", "stu_000002": "B", "": "A"}   # synthetic ids; version 1's values
# (the golden set recorded on 6 Nov held one real corpus id for its B value; a synthetic id replaces it, same rule)
HEADER = "Anon Student Id"
RESERVED = {"A": "next flight (re-flight of next-answers; reviews/2026-11-06-bundle-preflight-registration.md)",
            "B": "untouched; a later flight"}


def half(learner_id: str) -> str:
    h = hashlib.sha256((SALT + "\x00" + learner_id).encode("utf-8")).digest()
    return "A" if h[0] % 2 == 0 else "B"


def selftest() -> int:
    ids = [f"stu_{i:06x}" for i in range(20000)]
    a = sum(half(x) == "A" for x in ids)
    assert all(half(x) == half(x) for x in ids[:100]), "not deterministic"
    sd = (len(ids) * 0.25) ** 0.5
    assert abs(a - len(ids) / 2) < 4 * sd, ("unbalanced", a)
    golden = {x: half(x) for x in GOLDEN}
    assert golden == GOLDEN, ("golden values changed: SALT or rule moved", golden)   # m8 (a)
    assert a == 9920, ("synthetic-id count changed", a)
    print("selftest PASS", {"n": len(ids), "A": a, "B": len(ids) - a, "golden": golden})
    return 0


def assign(path: str) -> int:
    rows = Counter()
    learners = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            x = line.rstrip("\n")
            if x == HEADER:   # m8 (b): `cut -f2` keeps the header line; it is not a learner
                continue
            h = learners.setdefault(x, half(x))
            rows[h] += 1
    print({"version": VERSION, "learners": dict(Counter(learners.values())), "rows": dict(rows)})
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]:
        sys.exit(selftest())
    if sys.argv[1:2] == ["--assign"] and len(sys.argv) == 3:
        sys.exit(assign(sys.argv[2]))
    print(__doc__)
    sys.exit(2)
