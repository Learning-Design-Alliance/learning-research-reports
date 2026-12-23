"""Compare a flight output rerun from this folder with the published aggregate of the flown run.

The release of the learning model (version 1) publishes each flight's aggregate output as a file {about,
source_sha256, removed, result}, where `result` is the flown output less the `removed` paths (none for flight 1, the
re-flight and flight 2's primary output, whose E0 is E3's prior-only arm and is published; in flight 2's secondaries,
the two rivals the release does not publish). A rerun's output should equal `result` leaf for leaf, except for the
fields that record the run rather than its result:

  seconds, calibration_seconds, scored_at, run_utc   wall-clock times and dates of the run
  code_sha256, code_sha256_start                     the hashes of the code that ran (this repository's files)
  gate, H0_basis, unpinned_modules                   the re-flight's gate reasons, which name the programme's git
                                                     records in the flown run and "spent corpus (reproduction)" here

Every other leaf is compared exactly (floats by value, NaN equal to NaN). The exit code is 0 only when nothing else
differs.

    python3 compare_aggregate.py <rerun.json> <published aggregate.json>
"""
from __future__ import annotations

import json
import math
import sys

RUN_FIELDS = {"seconds", "calibration_seconds", "scored_at", "run_utc", "code_sha256", "code_sha256_start", "gate",
              "H0_basis", "unpinned_modules"}


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in RUN_FIELDS:
                continue
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}/{i}")
    else:
        yield path, x


def same(a, b):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return type(a) is type(b) and a == b


def compare(rerun, published) -> dict:
    ref = published["result"] if "result" in published and "removed" in published else published
    a, b = dict(leaves(rerun)), dict(leaves(ref))
    only_rerun = sorted(set(a) - set(b))
    only_pub = sorted(set(b) - set(a))
    differ = sorted(p for p in set(a) & set(b) if not same(a[p], b[p]))
    return {"leaves_compared": len(set(a) & set(b)), "differ": differ, "only_in_rerun": only_rerun,
            "only_in_published": only_pub, "equal": not (differ or only_rerun or only_pub)}


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    rerun, pub = (json.loads(open(p).read()) for p in argv[1:])
    r = compare(rerun, pub)
    for k in ("differ", "only_in_rerun", "only_in_published"):
        for p in r[k][:20]:
            print(f"{k}: {p}")
    print(f"{r['leaves_compared']} leaves compared; " + ("EQUAL" if r["equal"] else
          f"NOT EQUAL ({len(r['differ'])} differ, {len(r['only_in_rerun'])} only in the rerun, "
          f"{len(r['only_in_published'])} only in the published file)"))
    return 0 if r["equal"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
