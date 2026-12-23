"""Stream EDM Cup 2023's action_logs.csv (1.44 GB) through a filter; nothing large is stored.

Packaged copy: it builds the table of graded first practice responses that valign.py reads. The unit-test counts
the study it was written for also took, which do not touch that table, are left out.

    curl -sSL https://osf.io/download/6zcnf/ | python3 studies/measurement/valign-v1/edmcup_practice.py

Reads stdin (the official release, osf.io/yrwuh, file 6zcnf; or `unzip -p` of a local zip), hashes
the bytes as they pass and checks them against the OSF md5/sha256, and keeps only:

  PRACTICE  one row per (in-unit assignment log, problem): the FIRST encounter's problem_started time,
            its available_core_tutoring, and its first-response outcome under the unit test's own
            scoring rule (codebook, unit_test_scores.csv score: "1 when the student ... submitted the
            correct answer on their first attempt without any tutoring, and 0 otherwize"):
              first action after problem_started among the response / tutoring actions is
              correct_response -> 1; wrong_response, hint_requested, answer_requested,
              explanation_requested, skill_related_video_requested, live_tutor_requested -> 0;
              open_response -> excluded (ungraded); a problem with no such action -> excluded.
            Only logs listed as in_unit_assignment_log_id in assignment_relationships.csv are kept.

Writes $EDMCUP_DIR/mspec_practice.npz (integer-coded; ids in parallel string arrays) and
$EDMCUP_DIR/mspec_prep.json (row counts, action tallies, hashes). Columns read: assignment_log_id,
timestamp, problem_id, available_core_tutoring, action. Not read: max_attempts, score_viewable,
continuous_score_viewable, hint_id, explanation_id.

Data handling: ASSISTments Data Terms of Use (analysis only, no redistribution). The stream is never
written to disk; the filtered intermediate stays in the scratchpad, outside the repo.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from shared.paths import data_path  # noqa: E402

MD5 = "45337b05f945ef6249c3768770468961"
SHA256 = "db6b0cd4875488d0847d9d9ba2896552f4ad1015f3e2388995222dd4a178443d"
BYTES = 1438057277
ZERO = {"wrong_response", "hint_requested", "answer_requested", "explanation_requested",
        "skill_related_video_requested", "live_tutor_requested"}
TUT = {"hint": 0, "explanation": 1, "answer": 2, "no_tutoring": 3, "": 4}


class Hashing(io.RawIOBase):
    def __init__(self, raw):
        self.raw, self.md5, self.sha, self.n = raw, hashlib.md5(), hashlib.sha256(), 0

    def readable(self):
        return True

    def readinto(self, b):
        chunk = self.raw.read(len(b))
        if not chunk:
            return 0
        self.md5.update(chunk)
        self.sha.update(chunk)
        self.n += len(chunk)
        b[:len(chunk)] = chunk
        return len(chunk)


def main():
    D = data_path("EDMCUP_DIR")
    in_unit, tests = set(), set()
    with open(D / "assignment_relationships.csv") as f:
        r = csv.reader(f)
        next(r)
        for t, i in r:
            tests.add(t)
            in_unit.add(i)
    print(f"in-unit logs {len(in_unit):,}; unit-test logs {len(tests):,}", flush=True)

    src = Hashing(sys.stdin.buffer)
    txt = io.TextIOWrapper(io.BufferedReader(src, 1 << 20), encoding="utf-8", newline="")
    r = csv.reader(txt)
    head = next(r)
    assert head[:5] == ["assignment_log_id", "timestamp", "problem_id", "max_attempts", "available_core_tutoring"], head
    assert head[7] == "action", head
    tally, n_rows, other_logs = {}, 0, 0
    lidx = {x: j for j, x in enumerate(sorted(in_unit))}
    logs = sorted(in_unit)
    pidx, probs = {}, []
    seen = {}               # log * 2^22 + problem -> slot
    from array import array
    A_l, A_p, A_t, A_tut, A_y = array("i"), array("i"), array("d"), array("b"), array("b")
    T0 = time.time()
    for row in r:
        n_rows += 1
        a, p, act = row[0], row[2], row[7]
        tally[act] = tally.get(act, 0) + 1
        if n_rows % 5_000_000 == 0:
            print(f"  {n_rows:,} rows, {src.n / 1e9:.2f} GB, {time.time() - T0:.0f}s, kept {len(seen):,}", flush=True)
        j = lidx.get(a)
        if j is None:
            if a not in tests:
                other_logs += 1
            continue
        if not p:
            continue
        q = pidx.get(p)
        if q is None:
            q = pidx[p] = len(probs)
            probs.append(p)
        key = (j << 22) | q
        if act == "problem_started":
            if key not in seen:
                seen[key] = len(A_y)
                A_l.append(j); A_p.append(q); A_t.append(float(row[1])); A_tut.append(TUT.get(row[4], 4)); A_y.append(-2)
            continue
        s = seen.get(key)
        if s is None or A_y[s] != -2:
            continue
        if act == "correct_response":
            A_y[s] = 1
        elif act in ZERO:
            A_y[s] = 0
        elif act == "open_response":
            A_y[s] = -1
    txt.read()
    assert len(probs) < (1 << 22)
    md5, sha = src.md5.hexdigest(), src.sha.hexdigest()
    print(f"stream done: {n_rows:,} rows, {src.n:,} bytes, md5 {md5}", flush=True)
    ok = md5 == MD5 and sha == SHA256 and src.n == BYTES
    y = np.frombuffer(A_y, np.int8)
    g = (y == 0) | (y == 1)
    out = D / "mspec_practice.npz"
    np.savez_compressed(out, log=np.frombuffer(A_l, np.int32)[g], problem=np.frombuffer(A_p, np.int32)[g],
                        t=np.frombuffer(A_t, np.float64)[g], tutoring=np.frombuffer(A_tut, np.int8)[g], y=y[g],
                        log_ids=np.array(logs), problem_ids=np.array(probs))
    info = {"rows": n_rows, "bytes": src.n, "md5": md5, "sha256": sha, "hash_ok": ok,
            "action_tally": tally, "rows_on_other_logs": other_logs,
            "practice_encounters": int(len(y)), "practice_graded_kept": int(g.sum()),
            "practice_open_response": int((y == -1).sum()), "practice_no_response": int((y == -2).sum()),
            "practice_logs_with_graded": int(len(np.unique(np.frombuffer(A_l, np.int32)[g]))),
            "practice_problems": len(probs),
            "tutoring_codes": TUT}
    (D / "mspec_prep.json").write_text(json.dumps(info, indent=1))
    print(json.dumps({k: v for k, v in info.items() if k != "action_tally"}, indent=1))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")
    if not ok:
        sys.exit("HASH MISMATCH against the official OSF record -- do not use this intermediate")


if __name__ == "__main__":
    main()
