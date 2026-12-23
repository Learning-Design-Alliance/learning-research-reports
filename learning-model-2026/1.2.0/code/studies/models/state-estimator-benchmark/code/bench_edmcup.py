"""The EDM Cup 2023 adapter for the state-estimator benchmark (DESIGN section 2.3, "EDM Cup 2023"; section 12
condition 2; BUILD-PLAN-2026-11-10.md piece 6).

Written 10 Nov 2026 (bench build). READS A CORPUS when run for real: `edmcup2023` (ASSISTments Data Terms of Use,
2020: non-commercial; cite ASSISTments and doi 10.17605/OSF.IO/YRWUH; every outcome public; no redistribution), only on
a rented machine that fetched it from OSF yrwuh itself (LICENCES.md; DESIGN 9.1). Its row table and per-row outputs
never leave that machine's volume. In this build it ran on a synthetic fixture only: no EDM Cup file was opened.

Inputs (field names from data/data-sources.json's edmcup2023 codebook and the columns
studies/outcomes/mastery-specific/prep.py asserts):
- action_logs.csv: assignment_log_id, timestamp (UNIX seconds, fractional), problem_id, action (+ other columns,
  ignored);
- assignment_details.csv: assignment_log_id -> student_id (the learner);
- problem_details.csv: problem_id -> problem_skill_code (the KC).

The rules, each as section 2.3 writes them, with what this code had to decide marked DECIDED:
- **Problem log** = (assignment_log_id, problem_id). DECIDED: the same problem in two assignment logs of one learner is
  two problem logs (a re-encounter), each scored.
- **Order.** Actions within a problem log are ordered by timestamp in milliseconds (round(timestamp x 1000)), ties
  broken by file order. A problem log whose file order disagrees with that time order is OUT OF ORDER; their share is
  reported, and `drop_out_of_order=True` is the sensitivity run that drops them. A learner's problem logs are ordered by
  their first action's time (ms), ties by file order.
- **First attempt.** One scored row per problem log. The first action is the first of the RESPONSE actions
  (correct_response, wrong_response, open_response) and HELP actions (hint_requested, answer_requested,
  explanation_requested, skill_related_video_requested, live_tutor_requested) in that order; other actions
  (problem_started, problem_finished, ...) are not attempts. y = 1 only if it is correct_response. DECIDED (DESIGN 17
  R-3's wording, cross-family code check 10 Nov 2026): a problem log whose first RESPONSE is open_response is ungraded
  and excluded (counted), whether or not a help request came before it; one with no response or help action is
  excluded (counted). prep.py excluded only a log whose first attempt action was the open response, which kept a
  help-then-open log as an incorrect row: an ungraded problem entered the table only when help came first, always as 0.
- **U.** A row is unassisted when no hint, answer or explanation request precedes the first response. A row whose
  first action is a help request is scored incorrect and is not in U. DECIDED, and flagged for the reviewer: a video
  or live-tutor request before the first response is not one of section 2.3's three request types, so such a row is in
  U as written; it is scored incorrect, and its count is reported (`u_after_video_or_tutor`).
- **Units.** item = problem id; KC = the problem's skill code; several codes (separated by ',' or ';', DECIDED: the
  codebook gives one "main skill" code, and multi-KC is UNVERIFIED) form the sorted tuple, and the number of multi-code
  problems is reported. A problem with no code takes the KC `NO_SKILL_CODE` (counted).
- **Filters.** Exact duplicate action lines (every field equal) are dropped, with their count. DECIDED: section 2.3's
  "exact duplicate (learner, problem log) rows" cannot arise once one row is built per problem log, so the duplicate
  rule is applied to the action lines that build it. Learners with fewer than 10 rows are dropped (Gervet's rule).
- Memory: the duplicate check keeps a 16-byte digest per action line, and the problem logs keep (ms, line, action)
  per line: about 4 GB for EDM Cup's 23.9M lines, within the s-8vcpu-32gb machine of DESIGN 9.3.
- Each learner's first row stays in the table; bench_score drops it from scoring (DESIGN 2.3, "every corpus").
- **Scorer types** (added 6 Dec 2026, ledger item edmcup-uor-correctness; studies/measurement/edmcup-uor-correctness).
  problem_details types 46,984 problems "Ungraded Open Response": ASSISTments logs their submission as correct_response
  without judging it, so their 0/1 says "submitted without tutoring", not "correct". The rule above excluded an open
  response only when it was logged as open_response, so these rows entered the table (all runs to date, including
  every registered benchmark run, whose code bundle predates this). `build` now EXCLUDES them by default (counted:
  `excluded_ungraded_type`); `keep_uor=True` rebuilds the older table. It needs the problem types (`load_types`), and
  refuses to run without them unless keep_uor is set. Each kept row carries `scorer`: 0 exact key (Number, Multiple
  Choice, Exact Match, Check All That Apply, Ordering), 1 equivalence rule (Algebraic Expression, Numeric Expression,
  Exact Fraction: the platform judges equivalence by a rule, a scorer type of its own), 2 ungraded (kept only with
  keep_uor), 3 type unknown.

    python3 bench_edmcup.py --selftest
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys

import numpy as np

RESPONSE = ("correct_response", "wrong_response", "open_response")
HELP_U = ("hint_requested", "answer_requested", "explanation_requested")          # section 2.3's three
HELP_OTHER = ("skill_related_video_requested", "live_tutor_requested")
ATTEMPT = set(RESPONSE) | set(HELP_U) | set(HELP_OTHER)
MIN_ROWS = 10
NO_SKILL = "NO_SKILL_CODE"
ACTION_COLS = ("assignment_log_id", "timestamp", "problem_id", "action")
UOR = "Ungraded Open Response"
EQUIV_TYPES = ("Algebraic Expression", "Numeric Expression", "Exact Fraction")


def scorer_type(ptype: str | None) -> int:
    """0 exact key, 1 equivalence rule, 2 ungraded (credit on submission), 3 unknown type."""
    if not ptype:
        return 3
    return 2 if ptype == UOR else 1 if ptype in EQUIV_TYPES else 0


def _reader(f):
    r = csv.reader(f)
    head = next(r)
    return head, r


def load_maps(assignment_details, problem_details) -> tuple[dict, dict]:
    head, r = _reader(assignment_details)
    ia, isd = head.index("assignment_log_id"), head.index("student_id")
    a2s = {row[ia]: row[isd] for row in r}
    head, r = _reader(problem_details)
    ip, ik = head.index("problem_id"), head.index("problem_skill_code")
    p2k = {row[ip]: row[ik] for row in r}
    return a2s, p2k


def load_types(problem_details) -> dict:
    head, r = _reader(problem_details)
    ip, it = head.index("problem_id"), head.index("problem_type")
    return {row[ip]: row[it] for row in r}


def kc_of(code: str) -> tuple:
    parts = [c.strip() for c in code.replace(";", ",").split(",") if c.strip()]
    return tuple(sorted(set(parts))) or (NO_SKILL,)


def build(action_logs, a2s: dict, p2k: dict, drop_out_of_order: bool = False, p2type: dict | None = None,
          keep_uor: bool = False) -> tuple[dict, dict]:
    """(row table as arrays, aggregate report). action_logs: a text file object of action_logs.csv. p2type (load_types)
    is required unless keep_uor: the ungraded-type exclusion needs the problem types."""
    if p2type is None and not keep_uor:
        raise ValueError("pass p2type=load_types(problem_details) (or keep_uor=True to rebuild the pre-6-Dec table)")
    p2type = p2type or {}
    head, r = _reader(action_logs)
    missing = [c for c in ACTION_COLS if c not in head]
    if missing:
        raise ValueError(f"action_logs.csv lacks {missing}")
    ix = [head.index(c) for c in ACTION_COLS]
    logs: dict = {}           # (log, problem) -> [(ms, file order, action)]
    seen_lines, dup, n_lines = set(), 0, 0
    for k, row in enumerate(r):
        n_lines += 1
        t = hashlib.blake2b("\x1f".join(row).encode(), digest_size=16).digest()   # 16 bytes a line, not the line
        if t in seen_lines:
            dup += 1
            continue
        seen_lines.add(t)
        a, ts, p, act = (row[i] for i in ix)
        if not p:
            continue
        logs.setdefault((a, p), []).append((int(round(float(ts) * 1000)), k, act))
    rows, rep = [], {"action_lines": n_lines, "duplicate_action_lines_dropped": dup, "problem_logs": len(logs),
                     "out_of_order_logs": 0, "excluded_open_response_first": 0, "excluded_open_after_help": 0, "excluded_no_attempt": 0,
                     "excluded_unknown_learner": 0, "help_first_rows": 0, "u_after_video_or_tutor": 0,
                     "excluded_ungraded_type": 0, "keep_uor": keep_uor}
    for (a, p), acts in logs.items():
        order = sorted(acts, key=lambda x: (x[0], x[1]))
        ooo = [x[1] for x in order] != sorted(x[1] for x in acts) or any(
            acts[i][0] > acts[i + 1][0] for i in range(len(acts) - 1))
        rep["out_of_order_logs"] += int(ooo)
        if ooo and drop_out_of_order:
            continue
        att = [x for x in order if x[2] in ATTEMPT]
        if not att:
            rep["excluded_no_attempt"] += 1
            continue
        first = att[0][2]
        first_response = next((x[2] for x in att if x[2] in RESPONSE), None)
        if first_response == "open_response":        # ungraded: excluded whatever help came before (R-3)
            rep["excluded_open_response_first"] += 1
            rep["excluded_open_after_help"] += int(first != "open_response")
            continue
        if not keep_uor and p2type.get(p) == UOR:   # credit on submission, not correctness
            rep["excluded_ungraded_type"] += 1
            continue
        if a not in a2s:
            rep["excluded_unknown_learner"] += 1
            continue
        before = []
        for x in att:
            if x[2] in RESPONSE:
                break
            before.append(x[2])
        in_u = not any(b in HELP_U for b in before)
        if first in HELP_U:
            rep["help_first_rows"] += 1
        if in_u and before:
            rep["u_after_video_or_tutor"] += 1
        rows.append({"learner": a2s[a], "log": a, "problem": p, "t_ms": order[0][0], "first_line": order[0][1],
                     "y": int(first == "correct_response"), "u": in_u, "ooo": ooo,
                     "kc": kc_of(p2k.get(p, "")), "scorer": scorer_type(p2type.get(p))})
    by_learner: dict = {}
    for x in rows:
        by_learner.setdefault(x["learner"], []).append(x)
    kept = {u: sorted(v, key=lambda x: (x["t_ms"], x["first_line"])) for u, v in by_learner.items() if len(v) >= MIN_ROWS}
    rep["learners_dropped_under_10"] = len(by_learner) - len(kept)
    learners = sorted(kept)
    table = [x for u in learners for x in kept[u]]
    lid = {u: i for i, u in enumerate(learners)}
    pid = {p: i for i, p in enumerate(sorted({x["problem"] for x in table}))}
    combos = sorted({x["kc"] for x in table})
    cid = {c: i for i, c in enumerate(combos)}
    probs = {x["problem"]: x["kc"] for x in table}
    rep.update({"rows": len(table), "learners": len(learners), "items": len(pid), "kc_combinations": len(combos),
                "multi_code_problems": sum(1 for k in probs.values() if len(k) > 1),
                "no_code_problems": sum(1 for k in probs.values() if k == (NO_SKILL,)),
                "out_of_order_share": rep["out_of_order_logs"] / max(1, rep["problem_logs"]),
                "drop_out_of_order": drop_out_of_order})
    arr = {"row_id": np.arange(len(table), dtype=np.int64),
           "learner": np.array([lid[x["learner"]] for x in table], dtype=np.int64),
           "item": np.array([pid[x["problem"]] for x in table], dtype=np.int64),
           "combo": np.array([cid[x["kc"]] for x in table], dtype=np.int64),
           "y": np.array([x["y"] for x in table], dtype=np.int8),
           "u": np.array([x["u"] for x in table], dtype=bool),
           "t_ms": np.array([x["t_ms"] for x in table], dtype=np.int64),
           "out_of_order": np.array([x["ooo"] for x in table], dtype=bool),
           "scorer": np.array([x["scorer"] for x in table], dtype=np.int8)}
    rep["rows_by_scorer"] = {n: int((arr["scorer"] == j).sum())
                             for j, n in enumerate(("exact_key", "equivalence_rule", "ungraded", "unknown_type"))}
    return arr, rep


# ---------------------------------------------------------------- synthetic fixture with hand-computed expectations
def fixture() -> tuple[str, str, str, dict]:
    """Learner S1 (12 problem logs), S2 (11), S3 (3: dropped under 10). Each S1 log is built to hit one rule."""
    H = "assignment_log_id,timestamp,problem_id,max_attempts,available_core_tutoring,score_viewable," \
        "continuous_score_viewable,action,hint_id,explanation_id"
    L = [H]

    def act(log, ts, p, a):
        L.append(f"{log},{ts},{p},3,hint,1,1,{a},,")
    # S1, log A1: p1 correct first; p2 hint then correct (help first: y 0, not U); p3 wrong (y 0, U)
    act("A1", "100.000", "p1", "problem_started"); act("A1", "101.500", "p1", "correct_response")
    act("A1", "110.000", "p2", "problem_started"); act("A1", "111.000", "p2", "hint_requested")
    act("A1", "112.000", "p2", "correct_response")
    act("A1", "120.000", "p3", "problem_started"); act("A1", "121.000", "p3", "wrong_response")
    # p4: out of order in the file (the correct line comes before the wrong line in the file but later in time)
    act("A1", "130.000", "p4", "problem_started"); act("A1", "132.000", "p4", "correct_response")
    act("A1", "131.000", "p4", "wrong_response")
    # p5: a tie at the same ms: file order decides (wrong first) -> y 0
    act("A1", "140.000", "p5", "problem_started"); act("A1", "141.000", "p5", "wrong_response")
    act("A1", "141.000", "p5", "correct_response")
    # p6: open response first -> excluded; p7: no attempt -> excluded
    act("A1", "150.000", "p6", "problem_started"); act("A1", "151.000", "p6", "open_response")
    act("A1", "160.000", "p7", "problem_started")
    # p8: a video request then correct -> y 0, in U as written (counted u_after_video_or_tutor)
    act("A1", "170.000", "p8", "problem_started"); act("A1", "171.000", "p8", "skill_related_video_requested")
    act("A1", "172.000", "p8", "correct_response")
    # p9: an exact duplicate line (dropped once)
    act("A1", "180.000", "p9", "problem_started"); act("A1", "181.000", "p9", "correct_response")
    act("A1", "181.000", "p9", "correct_response")
    # p15: a hint, then an open response; p16: a video, then an open response -> both excluded (first response open)
    act("A1", "190.000", "p15", "problem_started"); act("A1", "190.500", "p15", "hint_requested")
    act("A1", "191.000", "p15", "open_response")
    act("A1", "195.000", "p16", "problem_started"); act("A1", "195.500", "p16", "skill_related_video_requested")
    act("A1", "196.000", "p16", "open_response")
    # p17: an Ungraded Open Response problem whose submission is logged correct_response -> excluded by type
    act("A1", "197.000", "p17", "problem_started"); act("A1", "198.000", "p17", "correct_response")
    # log A2 (S1): p1 again (a re-encounter: a second problem log), p10 multi-code, p11 no code, p12, p13, p14
    for i, p in enumerate(["p1", "p10", "p11", "p12", "p13", "p14"]):
        act("A2", f"{200 + 10 * i}.000", p, "problem_started")
        act("A2", f"{201 + 10 * i}.000", p, "correct_response" if i % 2 == 0 else "wrong_response")
    # S2: 11 logs on A3, all correct, plain
    for i in range(11):
        act("A3", f"{50 + i}.000", f"p{i + 1}", "problem_started")
        act("A3", f"{50 + i}.250", f"p{i + 1}", "correct_response")
    # S3: 3 logs only
    for i in range(3):
        act("A4", f"{10 + i}.000", f"p{i + 1}", "problem_started")
        act("A4", f"{10 + i}.500", f"p{i + 1}", "correct_response")
    ad = "assignment_log_id,student_id,class_id\nA1,S1,C1\nA2,S1,C1\nA3,S2,C1\nA4,S3,C1\n"
    pd = "problem_id,problem_skill_code,problem_type\n" + "".join(
        f"p{i},{'"7.EE.A.1, 6.EE.B.5"' if i == 10 else ('' if i == 11 else f'{i % 3}.NF.A.1')},mc\n" for i in range(1, 17)) + "p17,1.NF.A.1,Ungraded Open Response\n"
    expect = {
        # S1 rows: p1 p2 p3 p4 p5 p8 p9 (A1: 7, p6 p7 p15 p16 excluded) + 6 on A2 = 13; S2 11; S3 dropped
        "rows": 24, "learners": 2, "learners_dropped_under_10": 1, "duplicate_action_lines_dropped": 1,
        "excluded_open_response_first": 3, "excluded_open_after_help": 2, "excluded_no_attempt": 1, "out_of_order_logs": 1, "help_first_rows": 1,
        "u_after_video_or_tutor": 1, "multi_code_problems": 1, "no_code_problems": 1, "excluded_ungraded_type": 1,
        "S1_y": [1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0],   # p1 p2 p3 p4 p5 p8 p9 | A2: p1 p10 p11 p12 p13 p14
        "S1_u": [True, False, True, True, True, True, True] + [True] * 6,
    }
    return "\n".join(L) + "\n", ad, pd, expect


def selftest() -> dict:
    al, ad, pd, ex = fixture()
    a2s, p2k = load_maps(io.StringIO(ad), io.StringIO(pd))
    p2t = load_types(io.StringIO(pd))
    arr, rep = build(io.StringIO(al), a2s, p2k, p2type=p2t)
    res = {k: rep[k] == ex[k] for k in ("rows", "learners", "learners_dropped_under_10", "excluded_ungraded_type",
                                         "duplicate_action_lines_dropped", "excluded_open_response_first",
                                         "excluded_open_after_help",
                                         "excluded_no_attempt", "out_of_order_logs", "help_first_rows",
                                         "u_after_video_or_tutor", "multi_code_problems", "no_code_problems")}
    s1 = arr["learner"] == 0          # learners sorted: S1 then S2
    res["S1_labels_in_order"] = arr["y"][s1].tolist() == ex["S1_y"]
    res["S1_unassisted"] = arr["u"][s1].tolist() == ex["S1_u"]
    res["time_order_within_learner"] = bool(all(np.all(np.diff(arr["t_ms"][arr["learner"] == u]) >= 0)
                                                for u in np.unique(arr["learner"])))
    res["reencounter_is_a_second_row"] = int(np.sum(arr["item"][s1] == arr["item"][s1][0])) == 2
    res["ms_unit"] = int(arr["t_ms"][s1][0]) == 100000
    arr3, rep3 = build(io.StringIO(al), a2s, p2k, keep_uor=True)
    res["keep_uor_restores_the_row"] = rep3["rows"] == rep["rows"] + 1 and rep3["excluded_ungraded_type"] == 0
    try:
        build(io.StringIO(al), a2s, p2k)
        res["types_required"] = False
    except ValueError:
        res["types_required"] = True
    res["scorer_column"] = set(arr["scorer"].tolist()) <= {0, 1, 3}
    arr2, rep2 = build(io.StringIO(al), a2s, p2k, drop_out_of_order=True, p2type=p2t)
    res["sensitivity_drops_out_of_order"] = rep2["rows"] == rep["rows"] - 1 and not arr2["out_of_order"].any()
    try:
        build(io.StringIO("assignment_log_id,problem_id\n"), a2s, p2k, p2type=p2t)
        res["missing_columns_refused"] = False
    except ValueError:
        res["missing_columns_refused"] = True
    res["report_is_counts_only"] = all(isinstance(v, (int, float, bool)) or (isinstance(v, dict) and all(
        isinstance(x, int) for x in v.values())) for v in rep.values())
    failed = [k for k, v in res.items() if not v]
    res["ok"] = not failed
    if failed:
        res["report"] = rep
    return res


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        r = selftest()
        print(json.dumps(r, indent=1))
        sys.exit(0 if r["ok"] else 1)
    raise SystemExit(__doc__)
