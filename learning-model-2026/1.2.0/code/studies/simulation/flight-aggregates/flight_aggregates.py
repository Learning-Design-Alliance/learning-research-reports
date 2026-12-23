#!/usr/bin/env python3
"""
flight_aggregates.py: the published copies of the three test flights' aggregate outputs, for release
learning-model-2026 (research/article/an-open-learning-model-specification.md, Sections 4.7 and 5.4, Table 6).

WHAT IT DOES. It copies each flight's committed aggregate output (the scorer's JSON, written once when the flight
was read), every arm included. Nothing is changed: no value is recomputed, rounded or renamed, and the order of keys is
kept, except that the two arms of flight 2's secondaries keyed E0 and E5 are removed from that file alone: David left
them out of version 1 (R0720, 29 Nov 2026, reversing R0716, which had unmasked the R0553 mask; learning-model-2026
corrections-8). Each output records the SHA-256 of the file it came from and the paths removed. In flight 1's, the
re-flight's and flight 2's primary outputs the key E0 names E3's prior-only arm, which is kept.

READS NO CORPUS. The inputs are aggregates already committed in this repository (per-fold and per-slice statistics
over at least several hundred learners); no learner row is read. The corpora behind them are the KDD Cup 2010 files
(data/data-sources.json: kddcup2010-bridge06, kddcup2010-algebra0607).

    python3 studies/simulation/flight-aggregates/flight_aggregates.py build    # writes out/*.json
    python3 studies/simulation/flight-aggregates/flight_aggregates.py verify   # rebuilds and compares byte for byte

Deterministic: json.dumps with indent 1 and the input's key order; two builds are byte-identical.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "out"
WM = "studies/simulation/whole-model/out"
F1 = "studies/measurement/flight1-bridge06/out"

# published name -> (source path, what it is)
FILES = {
    "flight1-bridge06.json": (f"{F1}/flight1.json", "flight 1, Bridge to Algebra 2006-07 (the first flight)"),
    "flight1-bridge06-harness.json": (f"{F1}/harness.json", "flight 1's harness counts (learners and rows read)"),
    "reflight-algebra0607-halfA.json": (f"{WM}/reflight-RESULT.json", "flight 1 re-flown on Algebra I 2006-07 half A"),
    "flight2-algebra0607-halfB.json": (f"{WM}/flight2-RESULT.json", "flight 2, Algebra I 2006-07 half B (primary)"),
    "flight2-algebra0607-halfB-secondaries.json": (f"{WM}/flight2-secondaries-RESULT.json",
                                                   "flight 2's secondary rivals (Table 6's rival rows)"),
}
# published name -> keys removed wherever they occur in that file (R0720)
MASKED: dict[str, set[str]] = {"flight2-algebra0607-halfB-secondaries.json": {"E0", "E5"}}


def strip(x, path, removed, masked):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k in masked:
                removed.append(f"{path}/{k}")
                continue
            out[k] = strip(v, f"{path}/{k}", removed, masked)
        return out
    if isinstance(x, list):
        return [strip(v, f"{path}[{i}]", removed, masked) for i, v in enumerate(x)]
    return x


def render(name: str) -> bytes:
    src, what = FILES[name]
    raw = (ROOT / src).read_bytes()
    removed: list[str] = []
    data = strip(json.loads(raw), "", removed, MASKED.get(name, set()))
    rec = {"about": what, "source_sha256": hashlib.sha256(raw).hexdigest(),
           "removed": removed, "result": data}
    return (json.dumps(rec, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    bad = []
    for name in FILES:
        b = render(name)
        if mode == "build":
            OUT.mkdir(exist_ok=True)
            (OUT / name).write_bytes(b)
        elif (OUT / name).read_bytes() != b:
            bad.append(name)
    print("VERIFY FAILS: " + ", ".join(bad) if bad else f"{mode.upper()} OK: {len(FILES)} files")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
