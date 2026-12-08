"""
Flight 1 of the whole-learner model (model/flight.yaml, `next-answers`: next answers and short-gap retention) on
its held-out corpus, KDD Cup 2010 Bridge to Algebra 2006-07 (DataShop ds4524).
`--counts` reads no outcome: rows, learners, problems, steps, KCs, dates, short-gap positivity. The registration
(README.md, with Amendment 1: the independent review's 13 conditions) was committed before any outcome was read. The
run code below (harness, E3, floor, analysis) was committed before any job read an outcome (Amendment 1 C5). Order of
outcome reads: `--job harness:...` and `--harness` first (the baselines' pooled AUCs only); nothing else until the
main session starts it.

DATA: reads `kddcup2010-bridge06` (bridge_to_algebra_2006_2007_train.txt; DataShop terms: research use, no
redistribution) from $KDD_BRIDGE06, a copy the reader holds under DataShop's terms (the corpus is not registered in
this repository's data/data-sources.json, and is not redistributed). Raw rows never leave the scratch disk; only the
aggregate counts are written to $FLIGHT1_OUT/counts.json.

The outcome guard (the flight's rule: "Until the flight's pre-stated prediction is registered, no outcome in ds4524 is
read; only counts, for positivity and shape"). The outcome columns are Correct First Attempt, Incorrects, Hints, Corrects and the
times and durations that depend on correctness (Correct Transaction Time, Correct Step Duration, Error Step Duration).
Step Duration is left out as well (unneeded, and it is the sum of the other two). The file is streamed through
`cut -f <allowed fields>`, so the outcome fields never reach this process: no byte of them is read by Python. Before
streaming, the header is read and the allowed field numbers are checked against their names, the outcome names are
checked to be absent from the allowed set, and after loading the frame's columns are checked again (`guard()`).

Design of the counts (README.md "Counts"):
  - Gervet et al. (2020)'s preprocessing for bridge_algebra06 (prepare_data.py, prepare_kddcup10): item = Problem Name
    + ":" + Step Name; timestamp = First Transaction Time; drop rows with no KC(SubSkills); drop duplicate (learner,
    item, timestamp); drop learners with fewer than 10 rows; KC set from splitting KC(SubSkills) on "~~"; the unit of
    a row's state is its KC combination (the unique Q-matrix row). Gervet's `correct in {0,1}` filter needs the outcome
    and is applied at run time (the KDD format page defines it as 1 or 0, so it should drop nothing).
  - Short-gap positivity on the Gervet rows: a row's gap is the time since the learner's previous row on the same KC
    combination (primary) and, reported beside, on any of its KCs (the KC-level gap: the shortest over the row's KCs).
    Gap rows: 1-28 days. Bins 1-3, 3-7, 7-14, 14-28 days. Same-session rows: < 1 hour after the previous row on the
    unit. Then the retention statistic v3's own positivity (retention_v2.stat_v3, ported to KDD's row kinds as the
    registration states): learners and gap rows with a same-session row of the same learner in the same stratum.
Failures that shaped it: the header has 19 columns, not 21: this file has one KC model (SubSkills) and no
KTracedSkills pair, so "KCs under each KC model" is one count.

Run (Amendment 1; README "Run code"). Every job loads one row cache ($FLIGHT1_SCRATCH/rows-<variant>.npz, built once
by `--rows`, md5 in rows.json), so E3, the floor and the analysis read exactly the harness's rows, order and folds (C5).
Each job writes $FLIGHT1_SCRATCH/jobs/<job>.json and is skipped when present.
  - harness:<variant>:<model>:<fold>  variant main (Gervet rows) or no10 (no 10-row filter; report only); model IRT or
    Best-LR; kt_check.encode and kt_check.folds; C in {.1, 1, 10} by AUC on 20% inner learners (seed 100 + fold), on
    all rows; refit on the whole training set at the chosen C only (kt_check also refit at the other two to report
    their test AUCs, which decided nothing).
  - est:<variant>:<fold>  E3 (the accepted configuration) with E0/E1/E2 (variant cur), or E3 with the curve none / fast.
  - floor-world:<name>  a planted world (C4) and Best-LR (C = 1) on it, out of fold.
  - floor-est:<null>:<fold>  E3 calibrated and run on a null world's planted outcomes (C2).
  --harness: H1-H3 -> harness.json.  --floor --version V -> floor.json.  --analyse --version V -> flight1.json, all in
  $FLIGHT1_OUT ($FLIGHT1_SCRATCH/out by default).
Controls: the outcome guard of --counts (cut); the harness against Gervet's Table 4; the floor (a smoke check, same
author) with Best-LR and E3 nulls; U-strict beside U.

PORT (learning-simulator, 28 Nov 2026). This file is the registered script as flown, copied into the public
simulator so a reader can rerun flight 1 from the KDD Cup file alone. The registered logic and every verdict string
are unchanged, and so is E0, the prior-only arm of E3's model computed beside it (the component means and item
parameters of the same calibration, never updated by the learner's answers). What changed: (1) E3 is
model/estimator.py with the flown forgetting term installed (flown_forgetting.py), in place of the study code it was
first run from; the arithmetic is the same. (2) Paths: the
outputs go to $FLIGHT1_OUT (default $FLIGHT1_SCRATCH/out), not to the study's out/ folder. README.md in this folder
records the comparison with the source copy and the reproduction.

Usage:
    KDD_BRIDGE06=... python3 flight1_bridge06.py --counts     # writes counts.json; reads no outcome
    KDD_BRIDGE06=... FLIGHT1_SCRATCH=... python3 flight1_bridge06.py --rows
    FLIGHT1_SCRATCH=... python3 flight1_bridge06.py --job harness:main:Best-LR:0    (run_harness.sh queues all ten)
    FLIGHT1_SCRATCH=... python3 flight1_bridge06.py --harness
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from shared.paths import data_path  # noqa: E402

SCR = Path(os.environ.get("FLIGHT1_SCRATCH", "/tmp/flight1-bridge06"))
OUT = Path(os.environ.get("FLIGHT1_OUT", str(SCR / "out")))
JOBS = SCR / "jobs"
os.environ["KT_SCRATCH"] = str(SCR / "kt")      # set before dry_flight's import, which would default it
os.environ["DRY_SCRATCH"] = str(SCR / "dry")    # dry_flight is imported for its functions only
sys.path.insert(0, str(HERE.parent))            # model/: estimator.py (E3)
sys.path.insert(0, str(HERE))                   # model/flights/: kt_check, dry_flight, retention_v2

HEADER = ["Row", "Anon Student Id", "Problem Hierarchy", "Problem Name", "Problem View", "Step Name",
          "Step Start Time", "First Transaction Time", "Correct Transaction Time", "Step End Time",
          "Step Duration (sec)", "Correct Step Duration (sec)", "Error Step Duration (sec)", "Correct First Attempt",
          "Incorrects", "Hints", "Corrects", "KC(SubSkills)", "Opportunity(SubSkills)"]
OUTCOME = {"Correct First Attempt", "Incorrects", "Hints", "Corrects", "Correct Transaction Time",
           "Correct Step Duration (sec)", "Error Step Duration (sec)"}
NOT_NEEDED = {"Step Duration (sec)"}      # derived from the outcome-split durations; never read
ALLOWED = ["Row", "Anon Student Id", "Problem Hierarchy", "Problem Name", "Problem View", "Step Name",
           "Step Start Time", "First Transaction Time", "Step End Time", "KC(SubSkills)", "Opportunity(SubSkills)"]
DAY = 86400.0
GAP_LO, GAP_HI = 1.0, 28.0
GAP_BINS = [(1, 3), (3, 7), (7, 14), (14, 28.0001)]
SAME_MAX_DAYS = 1.0 / 24.0
MIN_ROWS = 10


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def guard(columns):
    bad = OUTCOME.intersection(columns) | NOT_NEEDED.intersection(columns)
    assert not bad, f"outcome column(s) loaded: {sorted(bad)} (the flight's rule forbids reading them before registration)"


def read_rows(path: Path) -> pd.DataFrame:
    """Stream only the allowed fields through `cut`; the outcome fields never reach Python."""
    assert not OUTCOME.intersection(ALLOWED) and not NOT_NEEDED.intersection(ALLOWED)
    with open(path, "r", encoding="utf-8", errors="strict") as fh:
        head = fh.readline().rstrip("\n").split("\t")
    assert head == HEADER, f"header differs from the 19-column KDD step format: {head}"
    fields = [head.index(c) + 1 for c in ALLOWED]
    assert all(head[f - 1] not in OUTCOME for f in fields)
    cmd = ["cut", "-f", ",".join(map(str, fields)), str(path)]
    log("streaming", " ".join(cmd[:3]), "(fields:", ", ".join(ALLOWED) + ")")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    df = pd.read_csv(io.TextIOWrapper(proc.stdout, encoding="utf-8"), sep="\t", dtype=str, quoting=3,
                     keep_default_na=False, na_values=[""])
    assert proc.wait() == 0
    assert list(df.columns) == ALLOWED, list(df.columns)
    guard(df.columns)
    return df


def quart(s):
    q = np.percentile(s, [0, 25, 50, 75, 100])
    return {"min": float(q[0]), "q1": float(q[1]), "median": float(q[2]), "q3": float(q[3]), "max": float(q[4]),
            "mean": round(float(np.mean(s)), 2)}


def counts():
    path = data_path("KDD_BRIDGE06")
    raw = read_rows(path)
    c = {"file": path.name, "header_columns": len(HEADER), "kc_models": ["KC(SubSkills)"],
         "fields_read": ALLOWED, "outcome_fields_never_read": sorted(OUTCOME | NOT_NEEDED)}
    c["raw"] = {"rows": len(raw), "learners": int(raw["Anon Student Id"].nunique()),
                "problems": int(raw["Problem Name"].nunique()),
                "units": int(raw["Problem Hierarchy"].str.split(",").str[0].nunique()),
                "sections": int(raw["Problem Hierarchy"].nunique()),
                "steps_problem_step": int((raw["Problem Name"] + ":" + raw["Step Name"]).nunique()),
                "rows_no_kc": int(raw["KC(SubSkills)"].isna().sum()),
                "rows_null_step_start_time": int(raw["Step Start Time"].isna().sum()),
                "rows_null_first_transaction_time": int(raw["First Transaction Time"].isna().sum()),
                "rows_problem_view_gt1": int((raw["Problem View"].astype(int) > 1).sum())}
    kcs = raw["KC(SubSkills)"].dropna()
    c["raw"]["kcs"] = int(len(set(k for s in kcs.unique() for k in s.split("~~"))))
    c["raw"]["kc_combinations"] = int(kcs.nunique())
    c["raw"]["rows_multi_kc"] = int(kcs.str.contains("~~", regex=False).sum())
    ft = pd.to_datetime(raw["First Transaction Time"])
    c["raw"]["date_range_first_transaction"] = [str(ft.min()), str(ft.max())]
    rpl = raw.groupby("Anon Student Id").size().values
    c["raw"]["rows_per_learner"] = quart(rpl)

    # ---- Gervet's preprocessing (prepare_kddcup10), outcome filter deferred to run time
    df = pd.DataFrame({"user": raw["Anon Student Id"].values,
                       "item": (raw["Problem Name"] + ":" + raw["Step Name"]).values,
                       "problem": raw["Problem Name"].values, "view": raw["Problem View"].astype(int).values,
                       "kc": raw["KC(SubSkills)"].values, "t": ft.values, "file_order": np.arange(len(raw))})
    del raw
    g = {"after_kc_notnull": None}
    df = df[df.kc.notna()]
    g["after_kc_notnull"] = len(df)
    df["ts"] = (df.t - ft.min()).dt.total_seconds().astype(np.int64)
    df = df.drop_duplicates(["user", "item", "ts"])
    g["after_dedup_user_item_time"] = len(df)
    n_u = df.groupby("user")["user"].transform("size")
    g["learners_dropped_lt10"] = int(df.user[n_u < MIN_ROWS].nunique())
    df = df[n_u >= MIN_ROWS].copy()
    g["after_min10"] = len(df)
    kc_set = sorted(set(k for s in df.kc.unique() for k in s.split("~~")))
    item_kcs = df.groupby("item")["kc"].agg(lambda s: frozenset(k for x in s.unique() for k in x.split("~~")))
    combo = {fs: i for i, fs in enumerate(sorted(set(item_kcs.values), key=lambda f: sorted(f)))}
    df["combo"] = df.item.map(item_kcs.map(combo)).astype(np.int64)
    df = df.sort_values(["user", "ts", "file_order"], kind="stable").reset_index(drop=True)
    ties = df.duplicated(["user", "ts"], keep=False)
    g.update(rows=len(df), learners=int(df.user.nunique()), items=int(df.item.nunique()),
             problems=int(df.problem.nunique()), kcs=len(kc_set), kc_combinations=len(combo),
             mean_kcs_per_item=round(float(item_kcs.map(len).mean()), 4),
             items_with_kc_set_varying_across_rows=int((df.groupby("item")["kc"].nunique() > 1).sum()),
             median_rows_per_learner=float(df.groupby("user").size().median()),
             rows_per_learner=quart(df.groupby("user").size().values),
             median_days_per_learner=float(df.groupby("user")["ts"].agg(lambda s: (s.max() - s.min()) / DAY).median()),
             median_learners_per_item=float(df.groupby("item")["user"].nunique().median()),
             rows_with_tied_timestamp_within_learner=int(ties.sum()),
             gervet_table2={"interactions": 1817476, "learners": 1146, "items": 129263, "kcs": 493,
                            "mean_kcs_per_item": 1.01, "median_learners_per_item": 4,
                            "median_days_per_learner": 162, "median_interactions_per_learner": 1373})
    c["gervet_rows"] = g
    log("gervet rows", {k: v for k, v in g.items() if not isinstance(v, dict)})

    # ---- short-gap positivity: gap since the previous row on the same unit
    t = df.ts.values.astype(np.float64)
    u = np.unique(df.user.values, return_inverse=True)[1].astype(np.int64)
    df["uid"] = u
    gc = df.groupby(["uid", "combo"], sort=False)
    gap_combo = (t - gc["ts"].shift(1).values) / DAY
    # KC-level: shortest gap over the row's KCs
    ex = df[["uid", "kc", "ts"]].assign(row=np.arange(len(df)))
    ex["k"] = ex.kc.str.split("~~")
    ex = ex.explode("k")
    ex = ex.sort_values(["uid", "k", "ts", "row"], kind="stable")
    ex["prev"] = ex.groupby(["uid", "k"], sort=False)["ts"].shift(1)
    ex["gap"] = (ex.ts - ex.prev) / DAY
    gap_kc = ex.groupby("row")["gap"].min().reindex(np.arange(len(df))).values  # NaN when every KC is new
    pos = {}
    for name, gap in (("kc_combination", gap_combo), ("kc_any", gap_kc)):
        gg = np.nan_to_num(gap, nan=-1.0)
        sel = (gg >= GAP_LO) & (gg <= GAP_HI)
        d = {"gap_rows_1_28": int(sel.sum()), "learners_with_gap_rows": int(len(np.unique(u[sel]))),
             "first_rows_on_unit": int(np.isnan(gap).sum()),
             "rows_gap_gt28": int((gg > GAP_HI).sum()),
             "same_session_rows_lt1h": int(((gg >= 0) & (gg < SAME_MAX_DAYS)).sum()), "bins": {}}
        for lo, hi in GAP_BINS:
            s = (gg >= lo) & (gg < hi)
            ln = np.bincount(u[s], minlength=u.max() + 1)
            d["bins"][f"{lo}-{round(hi)}"] = {"rows": int(s.sum()), "learners": int((ln > 0).sum()),
                                              "learners_with_5plus": int((ln >= 5).sum())}
        gl = np.bincount(u[sel], minlength=u.max() + 1)
        d["gap_rows_per_learner_among_returners"] = quart(gl[gl > 0])
        pos[name] = d
    c["short_gap_positivity"] = pos

    # ---- retention statistic v3's positivity on the primary unit (no outcome: row selections only)
    gg = np.nan_to_num(gap_combo, nan=-1.0)
    gap_rows = (gg >= GAP_LO) & (gg <= GAP_HI)
    same = (gg >= 0) & (gg < SAME_MAX_DAYS)
    K = int(df.combo.max()) + 1
    nl = int(u.max()) + 1
    pair_gap = np.zeros(nl * K, bool)
    pair_gap[u[gap_rows] * K + df.combo.values[gap_rows]] = True
    same_rows = same & pair_gap[u * K + df.combo.values]
    first_try = df.groupby(["uid", "item"], sort=False).cumcount().values == 0
    pv = df.groupby(["uid", "problem", "view"], sort=False).cumcount().values == 0   # first step row of a problem view
    kind = pv.astype(np.int64) * 2 + first_try.astype(np.int64)
    nk = 4
    key = u * nk + kind
    ng = np.bincount(key[gap_rows], minlength=nl * nk)
    ns = np.bincount(key[same_rows], minlength=nl * nk)
    ok = (ng > 0) & (ns > 0)
    W = np.where(ok, ng, 0).reshape(nl, nk).sum(1)
    c["retention_v3_positivity"] = {
        "strata": "(first step row of a problem view or not) x (first try on the item or not)",
        "gap_rows_by_stratum": {f"{a}x{b}": int((gap_rows & (kind == a * 2 + b)).sum()) for a in (0, 1) for b in (0, 1)},
        "same_rows_by_stratum": {f"{a}x{b}": int((same_rows & (kind == a * 2 + b)).sum()) for a in (0, 1) for b in (0, 1)},
        "learners_kept": int((W > 0).sum()), "gap_rows_kept": int(W.sum()),
        "same_rows_kept": int(np.where(ok, ns, 0).sum()),
        "v1_learners": int(((np.bincount(u[gap_rows], minlength=nl) > 0) & (np.bincount(u[same_rows], minlength=nl) > 0)).sum())}
    c["retention_v3_positivity"]["note_strata_labels"] = "first label: first step row of the view (1) or not (0); second: first try on item"
    OUT.mkdir(exist_ok=True)
    (OUT / "counts.json").write_text(json.dumps(c, indent=1))
    print(json.dumps(c, indent=1))


# ================================================================ run code (Amendment 1; committed before any outcome read)
RUN_FIELDS = ["Anon Student Id", "Problem Name", "Problem View", "Step Name", "First Transaction Time",
              "Correct First Attempt", "Incorrects", "Hints", "KC(SubSkills)"]
PRINTED = {"IRT": 0.749, "Best-LR": 0.803}
BAND = 0.010
CS = (0.1, 1.0, 10.0)
SEED = 0
FLOOR_WORLDS = {"null-a": (0.0, 101), "null-b": (0.0, 102), "null-c": (0.0, 103),
                "phi0.15": (0.15, 201), "phi0.3": (0.3, 301), "phi0.6": (0.6, 401)}
NULLS = ("null-a", "null-b", "null-c")
MAX_VERSIONS = 5
CLIP_MAX = 0.10
VARIANTS = ("cur", "none", "fast")


def build_rows():
    """Gervet's prepare_kddcup10 order: correct in {0,1}; KC not null; drop duplicate (user, item, time); 10-row filter
    (kept as a flag: variant no10 drops it). Stable sort by (user, time, file order). Writes $FLIGHT1_SCRATCH/rows.npz."""
    path = data_path("KDD_BRIDGE06")
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
    assert head == HEADER
    fields = [head.index(c) + 1 for c in RUN_FIELDS]
    proc = subprocess.Popen(["cut", "-f", ",".join(map(str, fields)), str(path)], stdout=subprocess.PIPE)
    raw = pd.read_csv(io.TextIOWrapper(proc.stdout, encoding="utf-8"), sep="\t", dtype=str, quoting=3,
                      keep_default_na=False, na_values=[""])
    assert proc.wait() == 0 and list(raw.columns) == RUN_FIELDS
    n0 = len(raw)
    cfa = pd.to_numeric(raw["Correct First Attempt"], errors="coerce")
    keep01 = cfa.isin([0, 1]).values
    h3_dropped = int((~keep01).sum())
    raw = raw[keep01].copy()
    raw = raw[raw["KC(SubSkills)"].notna()]
    ft = pd.to_datetime(raw["First Transaction Time"])
    df = pd.DataFrame({"user": raw["Anon Student Id"].values, "item": (raw["Problem Name"] + ":" + raw["Step Name"]).values,
                       "problem": raw["Problem Name"].values, "view": raw["Problem View"].astype(int).values,
                       "kcs": raw["KC(SubSkills)"].values,
                       "ts": ((ft - ft.min()).dt.total_seconds()).astype(np.int64).values,
                       "cfa": raw["Correct First Attempt"].astype(int).values,
                       "inc": raw["Incorrects"].astype(int).values, "hints": raw["Hints"].astype(int).values,
                       "file_order": raw.index.values.astype(np.int64)})
    del raw
    df = df.drop_duplicates(["user", "item", "ts"])
    n_u = df.groupby("user")["user"].transform("size").values
    df["keep10"] = n_u >= MIN_ROWS
    df = df.sort_values(["user", "ts", "file_order"], kind="stable").reset_index(drop=True)
    out = {"h3_dropped_correct_not01": h3_dropped, "raw_rows": n0}
    arrs = {}
    for v, mask in (("main", df.keep10.values), ("no10", np.ones(len(df), bool))):
        d = df[mask].reset_index(drop=True)
        uid = np.unique(d.user.values, return_inverse=True)[1].astype(np.int64)
        iid = np.unique(d.item.values, return_inverse=True)[1].astype(np.int64)
        kc_names = sorted(set(k for s in pd.unique(d.kcs) for k in s.split("~~")))
        kc_ix = {k: j for j, k in enumerate(kc_names)}
        n_items = int(iid.max()) + 1
        Q = np.zeros((n_items, len(kc_names)), np.int8)
        for i_, s_ in zip(iid, d.kcs.values):
            for k in s_.split("~~"):
                Q[i_, kc_ix[k]] = 1
        combo_of_item = np.unique(Q, axis=0, return_inverse=True)[1].ravel()
        combo = combo_of_item[iid].astype(np.int64)
        g = pd.DataFrame({"u": uid, "i": iid, "p": d.problem.values, "v": d.view.values, "k": combo, "t": d.ts.values})
        first_try = (g.groupby(["u", "i"], sort=False).cumcount().values == 0)
        first_step = (g.groupby(["u", "p", "v"], sort=False).cumcount().values == 0)
        opp = g.groupby(["u", "k"], sort=False).cumcount().values
        prev = g.groupby(["u", "k"], sort=False)["t"].shift(1).values
        gap_days = (g.t.values - prev) / DAY
        arrs[v] = dict(user_id=uid, item_id=iid, combo=combo, ts=d.ts.values.astype(np.int64),
                       cfa=d.cfa.values.astype(np.int8), inc=d.inc.values.astype(np.int16),
                       hints=d.hints.values.astype(np.int16), view1=(d.view.values == 1), first_try=first_try,
                       first_step=first_step, opp=opp.astype(np.int64), gap_days=gap_days, Q=Q)
        out[v] = {"rows": int(len(d)), "learners": int(uid.max()) + 1, "items": n_items, "kcs": len(kc_names),
                  "kc_combinations": int(combo_of_item.max()) + 1}
    SCR.mkdir(parents=True, exist_ok=True)
    for v, a in arrs.items():
        np.savez(SCR / f"rows-{v}.npz", **a)
    (SCR / "rows.json").write_text(json.dumps(out, indent=1))
    import hashlib
    out["md5"] = {v: hashlib.md5((SCR / f"rows-{v}.npz").read_bytes()).hexdigest() for v in arrs}
    (SCR / "rows.json").write_text(json.dumps(out, indent=1))
    log("rows", json.dumps({k: v for k, v in out.items()}))


_ROWS = {}


def rows(variant="main"):
    if variant not in _ROWS:
        z = np.load(SCR / f"rows-{variant}.npz")
        d = {k: z[k] for k in z.files}
        Q = d.pop("Q")
        df = pd.DataFrame(d)
        df["timestamp"] = df.ts
        df["correct"] = df.cfa.astype(np.int32)
        df["skill_id"] = df.combo
        # the names dry_flight / retention_v2 read
        df["kc"] = df.combo
        df["t"] = df.ts.astype(np.float64)
        df["original"] = df.first_step.astype(np.int8)   # stratum: first step row of a problem view (v3 port)
        df["mc"] = False
        hf = (df.cfa.values == 0) & (df.inc.values == 0) & (df.hints.values >= 1)
        df["help"] = hf.astype(np.int8)
        _ROWS[variant] = (df, Q)
    return _ROWS[variant]


def sets(df):
    """Scored sets. U: every row but a known hint-first step; U-strict: also drops CFA 0 with any hint."""
    c, i, h = df.cfa.values, df.inc.values, df.hints.values
    hint_first = (c == 0) & (i == 0) & (h >= 1)
    ambiguous = (c == 0) & (i >= 1) & (h >= 1)
    return {"all": np.ones(len(df), bool), "U": ~hint_first, "U-strict": ~((c == 0) & (h >= 1))}, hint_first, ambiguous


def kt():
    import kt_check as KT
    return KT


def DFm():
    import dry_flight as DF
    return DF


# ---------------------------------------------------------------- jobs
def job_harness(variant, model, fold):
    from sklearn.metrics import roc_auc_score
    KT = kt()
    df, Q = rows(variant)
    X = KT.encode(df, Q, model == "Best-LR")
    users = df.user_id.values
    y = df.correct.values
    groups = KT.folds(np.unique(users))
    test_users = groups[fold]
    te = np.isin(users, test_users)
    tr_users = np.setdiff1d(np.unique(users), test_users)
    rng = np.random.default_rng(SEED + 100 + fold)
    val_users = rng.choice(tr_users, size=int(round(0.2 * len(tr_users))), replace=False)
    va = np.isin(users, val_users)
    inner = ~te & ~va
    sel = {}
    for C in CS:
        p, it = KT.fit_predict(X[inner], y[inner], X[va], C)
        sel[str(C)] = {"val_auc": float(roc_auc_score(y[va], p)), "n_iter": it}
        log("harness", variant, model, fold, "inner C", C, sel[str(C)]["n_iter"])
    C_best = max(CS, key=lambda c: sel[str(c)]["val_auc"])
    p, it = KT.fit_predict(X[~te], y[~te], X[te], C_best)
    np.save(JOBS / f"harness-{variant}-{model}-f{fold}.npy", p)
    return {"variant": variant, "model": model, "fold": fold, "C": C_best, "n_iter": it, "n_test_rows": int(te.sum()),
            "n_test_learners": int(len(test_users)), "inner": sel}


def harness():
    """H1-H3 (README). Reads only the baselines' pooled AUC and RMSE on all rows."""
    from sklearn.metrics import roc_auc_score
    KT = kt()
    rj = json.loads((SCR / "rows.json").read_text())
    res = {"rule": "README.md, Harness check, and Amendment 1 C5/C13", "rows": rj, "variants": {}}
    for variant in ("main", "no10"):
        df, _ = rows(variant)
        users = df.user_id.values
        y = df.correct.values
        groups = KT.folds(np.unique(users))
        vr = {}
        for model in ("IRT", "Best-LR"):
            fps = [JOBS / f"harness-{variant}-{model}-f{f}.npy" for f in range(5)]
            if not all(fp.exists() for fp in fps):
                continue
            p = np.full(len(df), np.nan)
            meta = []
            for f, tu in enumerate(groups):
                p[np.isin(users, tu)] = np.load(fps[f])
                meta.append(json.loads((JOBS / f"harness-{variant}-{model}-f{f}.json").read_text()))
            assert np.isfinite(p).all()
            fa = [float(roc_auc_score(y[np.isin(users, tu)], p[np.isin(users, tu)])) for tu in groups]
            vr[model] = {"pooled_auc": float(roc_auc_score(y, p)), "fold_auc": fa, "fold_mean": float(np.mean(fa)),
                         "fold_sd": float(np.std(fa, ddof=1)), "rmse": float(np.sqrt(np.mean((p - y) ** 2))),
                         "C": [m["C"] for m in meta], "n_iter": [m["n_iter"] for m in meta]}
        res["variants"][variant] = vr
    m = res["variants"].get("main", {})
    if "IRT" in m and "Best-LR" in m:
        a_irt, a_blr = m["IRT"]["pooled_auc"], m["Best-LR"]["pooled_auc"]
        h1 = abs(a_irt - PRINTED["IRT"]) <= BAND and abs(a_blr - PRINTED["Best-LR"]) <= BAND
        h2 = a_blr - a_irt > 0
        h3 = rj["h3_dropped_correct_not01"] == 0
        res.update(H1=h1, H2=h2, H3=h3, best_lr_minus_printed=a_blr - PRINTED["Best-LR"],
                   irt_minus_printed=a_irt - PRINTED["IRT"], best_lr_minus_irt=a_blr - a_irt,
                   verdict="HARNESS PASS" if (h1 and h2 and h3) else
                   "HARNESS FAIL: " + "; ".join(k for k, v in (("H1", h1), ("H2", h2), ("H3", h3)) if not v))
    OUT.mkdir(exist_ok=True)
    (OUT / "harness.json").write_text(json.dumps(res, indent=1))
    log("harness", json.dumps({k: res.get(k) for k in ("verdict", "best_lr_minus_printed", "irt_minus_printed")}))


def obs_from(df, y):
    import estimator as ES
    return ES.Obs(df.user_id.values.astype(np.int64), df.item_id.values.astype(np.int64),
                  df.combo.values.astype(np.int64), np.asarray(y, float), df.t.values, df.mc.values.astype(bool),
                  df.help.values.astype(np.int8))


def item_meta(df):
    I = int(df.item_id.max()) + 1
    K = int(df.combo.max()) + 1
    item_comp = np.zeros(I, np.int64)
    modal = df.groupby("item_id")["combo"].agg(lambda s: s.value_counts().index[0])
    item_comp[modal.index.values] = modal.values
    return I, K, item_comp, np.zeros(I, bool)


def run_e3(df, y, fold, variant, arms):
    """dry_flight.job_est's body on the KDD rows; y is the real CFA or a planted world's outcomes."""
    DF = DFm()
    DF.set_retention(variant)
    import estimator as ES
    import e3_core as GS
    from scipy.stats import norm
    KT = kt()
    I, K, item_comp, item_mc = item_meta(df)
    test_users = KT.folds(np.unique(df.user_id.values))[fold]
    te = np.isin(df.user_id.values, test_users)
    ob = obs_from(df, y)
    t0 = time.time()
    m = ES.calibrate(ob.subset(~te), item_comp, item_mc, K, log=log, decay_read=True, engine="own",
                     first_encounter=3, ref_cr_only=True)
    t_cal = time.time() - t0
    rws = np.flatnonzero(te)
    at = ES.Att(ob.subset(te))
    assert np.array_equal(at.ob.t, df.t.values[rws]) and np.array_equal(at.ob.l, df.user_id.values[rws])
    o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
    a, b, c, d, beta = m.items()
    sx = o["m"] + beta * at.x
    sc = ES.ref_cut(m, np.full(at.n, math.log(DF.CUT_P / (1 - DF.CUT_P))), at.k)
    out = {"rows": rws, "E3": o["P"], "E3_mast": norm.sf((sc - sx) / np.sqrt(np.maximum(o["v"], 1e-12)))}
    if arms:
        W, D, mu = m.prior.W[:, 0], m.prior.D, m.prior.mu
        it = at.i
        out["E0"] = GS._probit_P(a[it], b[it], c[it], d[it], mu[at.k] + beta * at.x, W[at.k] ** 2 + D[at.k])
        bo = ES.run_bkt(at, m)
        out["E1"] = bo["P"]
        G, S_ = m.bkt[at.k, 2], m.bkt[at.k, 3]
        out["E1_known_pre"] = np.clip((bo["P"] - G) / np.maximum(1 - S_ - G, 1e-6), 0, 1)
        out["E2"] = ES.run_elo(at, m)["P"]
    meta = {"variant": variant, "fold": fold, "calibration_seconds": round(t_cal), "beta": m.beta,
            "c_cr": m.c_cr, "d_cr": m.d_cr, "elo_c": m.elo_c, "clipped_sites": o["clipped"],
            "n_test_rows": int(len(rws)), "clipped_share": o["clipped"] / max(len(rws), 1),
            "all_finite": bool(all(np.isfinite(v).all() for k, v in out.items() if k != "rows"))}
    return out, meta


def job_est(variant, fold):
    df, _ = rows("main")
    try:
        out, meta = run_e3(df, df.correct.values, fold, variant, arms=(variant == "cur"))
    except Exception as e:  # C7: an error in calibration or the filter makes the run invalid; recorded, not retried
        return {"variant": variant, "fold": fold, "error": repr(e), "valid": False}
    meta["valid"] = bool(meta["all_finite"] and meta["clipped_share"] <= CLIP_MAX)
    np.savez_compressed(JOBS / f"est-{variant}-f{fold}.npz", **out)
    return meta


def planted_world(df, name):
    phi, seed = FLOOR_WORLDS[name]
    rng = np.random.default_rng(seed)
    nl, I = int(df.user_id.max()) + 1, int(df.item_id.max()) + 1
    alpha = rng.normal(0, 1, nl)
    delta = rng.normal(0, 1, I)
    gap = np.nan_to_num(df.gap_days.values, nan=0.0)
    base = alpha[df.user_id.values] - delta[df.item_id.values] + 0.3 * np.log1p(df.opp.values)
    logit = base - phi * np.log1p(np.maximum(gap, 0))
    y = (rng.random(len(df)) < 1 / (1 + np.exp(-logit))).astype(np.int32)
    return y, 1 / (1 + np.exp(-logit)), 1 / (1 + np.exp(-base)), phi


def job_floor_world(name):
    from sklearn.linear_model import LogisticRegression
    KT = kt()
    df, Q = rows("main")
    y, pt, pn, phi = planted_world(df, name)
    sim = df[["user_id", "item_id", "timestamp", "skill_id"]].copy()
    sim["correct"] = y
    X = KT.encode(sim, Q, True)
    pred = np.zeros(len(sim))
    users = sim.user_id.values
    for tu in KT.folds(np.unique(users)):
        tem = np.isin(users, tu)
        pred[tem] = LogisticRegression(solver="lbfgs", max_iter=1000, C=1.0).fit(X[~tem], y[~tem]).predict_proba(X[tem])[:, 1]
    np.savez_compressed(JOBS / f"floor-world-{name}.npz", y=y, pred=pred, p_true=pt, p_noforget=pn, phi=phi)
    return {"world": name, "phi": phi}


def job_floor_est(name, fold):
    assert name in NULLS
    df, _ = rows("main")
    y, _, _, _ = planted_world(df, name)
    out, meta = run_e3(df, y, fold, "cur", arms=False)
    np.savez_compressed(JOBS / f"floor-est-{name}-f{fold}.npz", rows=out["rows"], E3=out["E3"])
    return meta


# ---------------------------------------------------------------- retention statistic (v3 ported; versions)
def ctx_for(df, mask=None):
    import retention_v2 as RV
    c = RV.Ctx(df)
    if mask is not None:
        c.gap_rows = c.gap_rows & mask
        c.same_rows = c.same_rows & mask
    return c


def stat(version, ctx, r):
    import retention_v2 as RV
    if version == 1:
        return RV.stat_v3(ctx, r)   # v3 ported: strata (first step row of a problem view) x (first try on the item)
    if version == 2:
        # Version 2 (README "Floor iterations"; written after v1 failed N, from the null worlds only): v1's strata
        # crossed with the opportunity on the KC combination (0-2, 3-9, 10-29, 30+). Gap rows sit early in a
        # combination's history (median opportunity 8) and same-session rows late (median 27); in the nulls Best-LR's
        # gap-row residual at opportunity 0-2 is -.010 (null-a) against about 0 later. Same weighting as v3.
        import copy
        c2 = copy.copy(ctx)
        ob = np.digitize(np.asarray(ctx.opp), [3, 10, 30])
        c2.kind = np.asarray(ctx.kind) * 4 + ob
        return RV.stat_v3(c2, r)
    raise SystemExit(f"version {version} not written (Amendment 1 C4: commit it with its reason before it runs)")


def summarise(D, meta):
    import retention_v2 as RV
    return RV.summarise(D, meta, seed=3)


def floor(version):
    """Amendment 1 C2 and C4. Planted outcomes only; with U available (after the harness) also re-scored on U (C3,
    report only)."""
    assert 1 <= version <= MAX_VERSIONS
    df, _ = rows("main")
    masks = {"all": None}
    if (JOBS / "harness-main-Best-LR-f0.npy").exists():
        masks["U (report only)"] = sets(df)[0]["U"]
    res = {}
    for mname, mask in masks.items():
        ctx = ctx_for(df, mask)
        w = {}
        for name in FLOOR_WORLDS:
            z = np.load(JOBS / f"floor-world-{name}.npz")
            D, meta = stat(version, ctx, z["y"] - z["pred"])
            r = summarise(D, meta)
            Dt, _ = stat(version, ctx, z["p_true"] - z["p_noforget"])
            r.update(truth=float(Dt.mean()), phi=float(z["phi"]))
            if name in NULLS and all((JOBS / f"floor-est-{name}-f{f}.npz").exists() for f in range(5)):
                p = np.full(len(df), np.nan)
                for f in range(5):
                    e = np.load(JOBS / f"floor-est-{name}-f{f}.npz")
                    p[e["rows"]] = e["E3"]
                De, me = stat(version, ctx, z["y"] - p)
                r["E3"] = summarise(De, me)
            w[name] = r
        nm = float(np.mean([w[n]["T"] for n in NULLS]))
        N = all(w[n]["ci"][0] <= 0 <= w[n]["ci"][1] for n in NULLS) and abs(nm) <= 0.005
        S = w["phi0.3"]["ci"][1] < 0
        K = (w["phi0.15"]["ci"][1] < 0 and w["phi0.6"]["ci"][1] < 0
             and w["phi0.6"]["T"] < w["phi0.3"]["T"] < w["phi0.15"]["T"])
        e3 = [w[n].get("E3") for n in NULLS]
        e3_ok = None
        if all(e3):
            e3_mean = float(np.mean([e["T"] for e in e3]))
            e3_ok = all(e["ci"][0] <= 0 <= e["ci"][1] for e in e3) and abs(e3_mean) <= 0.01
        res[mname] = {"worlds": w, "null_mean": nm, "N": N, "S": S, "K": K, "pass": bool(N and S and K),
                      "E3_null_pass": e3_ok}
    out = json.loads((OUT / "floor.json").read_text()) if (OUT / "floor.json").exists() else {
        "rule": "README.md Amendment 1 C2, C4", "versions": {}}
    out["versions"][str(version)] = {"scored_at": time.strftime("%Y-%m-%d %H:%M"), **res}
    OUT.mkdir(exist_ok=True)
    (OUT / "floor.json").write_text(json.dumps(out, indent=1))
    log("floor", version, json.dumps({k: {x: v[x] for x in ("N", "S", "K", "pass", "E3_null_pass")}
                                      for k, v in res.items()}))


# ---------------------------------------------------------------- analysis (once)
def next_answer_verdict(DF, y, preds, users, S, all_rows_cal):
    e, b, i = preds["E3"], preds["Best-LR"], preds["IRT"]
    ys, us = y[S], users[S]
    es, bs, is_ = e[S], b[S], i[S]
    d_b = DF.auc(ys, es) - DF.auc(ys, bs)
    d_i = DF.auc(ys, es) - DF.auc(ys, is_)
    ci_b = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3)
    ci_i = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], is_[ix]), B=200, seed=3)
    n1, n2 = ci_b[0] >= -0.02, ci_i[0] > 0
    n3 = all_rows_cal["ece"] <= 0.02 and 0.9 <= all_rows_cal["cal_slope"] <= 1.1
    failed = [k for k, v in (("N1", n1), ("N2", n2), ("N3", n3)) if not v]
    return {"E3-Best-LR": d_b, "E3-Best-LR_ci": ci_b, "E3-IRT": d_i, "E3-IRT_ci": ci_i, "N1": n1, "N2": n2, "N3": n3,
            "string": "FLIGHT 1 NEXT ANSWERS: PASS" if not failed else "FLIGHT 1 NEXT ANSWERS: FAIL: " + ", ".join(failed)}


def retention_on(df, y, preds, mask, version):
    ctx = ctx_for(df, mask)
    out = {}
    Ds = {}
    for m, p in preds.items():
        D, meta = stat(version, ctx, y - p)
        Ds[m] = D
        r = summarise(D, meta)
        lo, hi = r["ci"]
        r["reading"] = ("MISSES SHORT-GAP FORGETTING" if hi < 0 else "OVER-PREDICTS FORGETTING" if lo > 0
                        else "NO SHORT-GAP CONTRAST DETECTED")
        out[m] = r
    if "E3" in Ds and "Best-LR" in Ds:
        out["E3-Best-LR"] = summarise(Ds["E3"] - Ds["Best-LR"], {})
    return out


def retention_steps(r):
    """Amendment 1 C1 steps 2-4 on one set; returns (string or None for pass, detail)."""
    blr, e3, d = r["Best-LR"], r["E3"], r["E3-Best-LR"]
    if blr["reading"] != "MISSES SHORT-GAP FORGETTING":
        return "RETENTION UNINFORMATIVE: NO CONTRAST IN CORPUS"
    if blr["ci"][0] <= 0 <= blr["ci"][1] and -0.03 <= blr["ci"][0] and blr["ci"][1] <= 0.03:
        return "RETENTION UNINFORMATIVE: BAND DOES NOT SEPARATE"
    band = e3["ci"][0] <= 0 <= e3["ci"][1] and -0.03 <= e3["ci"][0] and e3["ci"][1] <= 0.03
    if band and d["ci"][0] > 0:
        return None
    return (f"FLIGHT 1 RETENTION: FAIL: {e3['reading']}, T {e3['T']:+.3f} [{e3['ci'][0]:+.3f}, {e3['ci'][1]:+.3f}], "
            f"E3 - Best-LR {d['T']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}]")


def prediction_region(r):
    e3, d = r["E3"], r["E3-Best-LR"]
    if d["T"] >= 0.015:
        return "(f) against: E3 removes >= .015 of Best-LR's contrast"
    if e3["reading"] == "NO SHORT-GAP CONTRAST DETECTED":
        return "(b) against: no short-gap contrast for E3"
    if e3["reading"] == "OVER-PREDICTS FORGETTING":
        return "(c) against: E3 over-predicts forgetting"
    if e3["T"] < -0.07:
        return "(d) against: a larger miss than predicted"
    if e3["T"] > -0.01:
        return "(e) against: a smaller miss than predicted"
    return "(a) confirmed: E3 misses short-gap forgetting as predicted"


def analyse(version):
    DF = DFm()
    KT = kt()
    out_fp = OUT / "flight1.json"
    if out_fp.exists():
        raise SystemExit(f"{out_fp} exists: the analysis runs once (Amendment 1 C5)")
    hz = json.loads((OUT / "harness.json").read_text())
    if hz.get("verdict") != "HARNESS PASS":
        raise SystemExit("FLIGHT 1 NOT READ: HARNESS")
    df, _ = rows("main")
    y = df.correct.values.astype(float)
    users = df.user_id.values
    n = len(df)
    groups = KT.folds(np.unique(users))
    S, hint_first, ambiguous = sets(df)
    preds = {}
    for m in ("IRT", "Best-LR"):
        p = np.full(n, np.nan)
        for f, tu in enumerate(groups):
            p[np.isin(users, tu)] = np.load(JOBS / f"harness-main-{m}-f{f}.npy")
        preds[m] = p
    extra, est_meta, valid = {}, {}, True
    for v in VARIANTS:
        for f in range(5):
            meta = json.loads((JOBS / f"est-{v}-f{f}.json").read_text())
            est_meta[f"{v}-f{f}"] = meta
            if v == "cur" and not meta.get("valid"):
                valid = False
            fp = JOBS / f"est-{v}-f{f}.npz"
            if not fp.exists():
                continue
            z = np.load(fp)
            for key in z.files:
                if key != "rows":
                    extra.setdefault(key if v == "cur" else f"{key}@{v}", np.full(n, np.nan))[z["rows"]] = z[key]
    for name in ("E3", "E0", "E1", "E2", "E3@none", "E3@fast"):
        if name in extra and np.isfinite(extra[name]).all():
            preds[name] = extra[name]
    valid = valid and "E3" in preds
    res = {"rule": "README.md with Amendment 1", "version": version, "n_rows": n, "estimator_jobs": est_meta,
           "valid_e3_run": valid, "harness": {k: hz[k] for k in ("verdict", "best_lr_minus_printed")},
           "help_counts": {"hint_first": int(hint_first.sum()), "ambiguous": int(ambiguous.sum()),
                           "cfa0": int((y == 0).sum()),
                           "ambiguous_share_of_cfa0": float(ambiguous.sum() / max((y == 0).sum(), 1)),
                           "cfa0_no_inc_no_hint": int(((y == 0) & (df.inc.values == 0) & (df.hints.values == 0)).sum())},
           "models": {}}
    for sname, s in S.items():
        res["models"][sname] = {}
        for m, p in preds.items():
            res["models"][sname][m] = {"auc": DF.auc(y[s], p[s]), **DF.calib(y[s], p[s]),
                                       "fold_auc": [DF.auc(y[s & np.isin(users, tu)], p[s & np.isin(users, tu)])
                                                    for tu in groups]}
    # next answers
    if not valid:
        na = {"U": {"string": "FLIGHT 1 NEXT ANSWERS: FAIL: NOT A VALID E3 RUN"}}
    else:
        cal_all = res["models"]["all"]["E3"]
        na = {k: next_answer_verdict(DF, y, preds, users, S[k], cal_all) for k in ("U", "U-strict", "all")}
        if na["U-strict"]["string"] != na["U"]["string"]:
            na["U"]["string"] += " (U-STRICT: " + na["U-strict"]["string"].replace("FLIGHT 1 NEXT ANSWERS: ", "") + ")"
    na["best_lr_minus_printed"] = hz["best_lr_minus_printed"]
    na["N1_wording"] = ("a pass on N1 means E3 is within .02 AUC of Best-LR, the range of the published sequence models "
                        "on bridge06 (SAKT -.019, DKT -.013); never matching Best-LR or the state of the art")
    res["next_answers"] = na
    # forgetting-curve sensitivity (judged on U)
    sens = {}
    for sname in ("U", "all"):
        s = S[sname]
        base = res["models"][sname].get("E3", {})
        sens[sname] = {v: {"auc": res["models"][sname].get(nm, {}).get("auc"), "brier": res["models"][sname].get(nm, {}).get("brier")}
                       for v, nm in (("cur", "E3"), ("none", "E3@none"), ("fast", "E3@fast"))}
        a = [x["auc"] for x in sens[sname].values() if x["auc"] is not None]
        b_ = [x["brier"] for x in sens[sname].values() if x["brier"] is not None]
        sens[sname]["spread_auc"] = float(max(a) - min(a)) if len(a) == 3 else None
        sens[sname]["spread_brier"] = float(max(b_) - min(b_)) if len(b_) == 3 else None
    su = sens["U"]
    sens["reading"] = (None if su["spread_auc"] is None else
                       "next answers do not depend on the forgetting form" if su["spread_auc"] <= 0.005 and su["spread_brier"] <= 0.002
                       else "next answers DEPEND on the forgetting form")
    res["forgetting_sensitivity"] = sens
    # retention
    fl = json.loads((OUT / "floor.json").read_text())["versions"][str(version)]["all"]
    ret_preds = {m: preds[m] for m in ("E3", "Best-LR", "IRT", "E2", "E3@none", "E3@fast") if m in preds}
    rt = {"U": retention_on(df, y, ret_preds, S["U"], version), "all": retention_on(df, y, ret_preds, None, version)}
    if not fl["pass"]:
        rstr = "RETENTION NOT READ: FLOOR"
    elif not fl.get("E3_null_pass"):
        rstr = "RETENTION NOT READ: FLOOR (E3)"
    elif not valid:
        rstr = "RETENTION NOT JUDGED: NOT A VALID E3 RUN"
    else:
        rstr = None
        for sname in ("U", "all"):
            st = retention_steps(rt[sname])
            if st is not None:
                rstr = f"{st} ({'U' if sname == 'U' else 'ALL ROWS'})"
                break
        rstr = rstr or "FLIGHT 1 RETENTION: PASS"
    rt["string"] = rstr
    rt["prediction_region_U"] = (prediction_region(rt["U"]) if rstr and "NOT" not in rstr.split(":")[0] else
                                 "untested: retention not read")
    # stratum shares of help rows on gap and same-session rows (C3)
    ctx = ctx_for(df)
    shares = {}
    for nm_, sel in (("gap", ctx.gap_rows), ("same", ctx.same_rows)):
        for k in range(4):
            s = sel & (ctx.kind == k)
            shares[f"{nm_}-{k >> 1}x{k & 1}"] = {"n": int(s.sum()), "hint_first": float(hint_first[s].mean()) if s.any() else None,
                                                 "ambiguous": float(ambiguous[s].mean()) if s.any() else None}
    rt["help_shares_by_stratum"] = shares
    res["retention"] = rt
    # false mastery (C6): CI upper bound, all rows
    fm = DF.false_mastery(df, y, preds, extra)
    e = fm.get("E3", {})
    ok = valid and all((not e.get(g, {}).get("too_few", True)) and e[g]["excess_ci"][1] <= 0.05 for g in ("all", "slow", "fast"))
    fm["string"] = ("FALSE MASTERY NOT JUDGED: NOT A VALID E3 RUN" if not valid else
                    "FALSE MASTERY WITHIN TOLERANCE" if ok else "FALSE MASTERY OUT OF TOLERANCE OR TOO FEW")
    fm_u = DF.false_mastery(df.iloc[np.flatnonzero(S["U"])].reset_index(drop=True), y[S["U"]],
                            {k: v[S["U"]] for k, v in preds.items()}, {k: v[S["U"]] for k, v in extra.items()})
    res["false_mastery"] = {"all_rows": fm, "U_report_only": fm_u}
    # slices (report only)
    opp = df.opp.values
    sl = {f"opp {lo + 1}-{hi if hi < 10 ** 8 else 'inf'}": (opp >= lo) & (opp < hi) for lo, hi in DF.OPP_BINS}
    sl.update({"first step of a problem view": df.first_step.values, "later step": ~df.first_step.values,
               "problem view 1": df.view1.values, "problem view 2+": ~df.view1.values})
    res["slices_U"] = {k: {"n": int((s & S["U"]).sum()), **{m: DF.auc(y[s & S["U"]], p[s & S["U"]]) for m, p in preds.items()}}
                       for k, s in sl.items()}
    # flight string (C9)
    nas = na["U"]["string"]
    suffix = nas[nas.index(" (U-STRICT"):] if " (U-STRICT" in nas else ""
    if not valid:
        flight = "FLIGHT 1: FAILED: NOT A VALID E3 RUN"
    elif nas.startswith("FLIGHT 1 NEXT ANSWERS: PASS") and fm["string"] == "FALSE MASTERY WITHIN TOLERANCE":
        if rstr == "FLIGHT 1 RETENTION: PASS":
            flight = "FLIGHT 1: PASSED" + suffix
        else:
            state = "FAIL" if "FAIL" in rstr else "NOT READ" if "NOT READ" in rstr else "UNINFORMATIVE"
            flight = f"FLIGHT 1: NEXT ANSWERS PASSED; RETENTION {state}" + suffix
    else:
        cl = []
        if not nas.startswith("FLIGHT 1 NEXT ANSWERS: PASS"):
            cl.append(nas.replace("FLIGHT 1 ", ""))
        if fm["string"] != "FALSE MASTERY WITHIN TOLERANCE":
            cl.append(fm["string"])
        if rstr != "FLIGHT 1 RETENTION: PASS":
            cl.append(rstr.replace("FLIGHT 1 ", ""))
        flight = "FLIGHT 1: FAILED: " + "; ".join(cl)
    res["flight"] = flight
    OUT.mkdir(exist_ok=True)
    out_fp.write_text(json.dumps(res, indent=1, default=float))
    log("flight", flight)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--rows", action="store_true")
    ap.add_argument("--job")
    ap.add_argument("--harness", action="store_true")
    ap.add_argument("--floor", action="store_true")
    ap.add_argument("--analyse", action="store_true")
    ap.add_argument("--version", type=int, default=1)
    a = ap.parse_args()
    if a.counts:
        return counts()
    if a.rows:
        return build_rows()
    if a.harness:
        return harness()
    if a.floor:
        return floor(a.version)
    if a.analyse:
        return analyse(a.version)
    if not a.job:
        ap.print_help()
        return
    JOBS.mkdir(parents=True, exist_ok=True)
    parts = a.job.split(":")
    name = "-".join(parts[:1] + [p for p in parts[1:]])
    if parts[0] == "est":
        name = f"est-{parts[1]}-f{parts[2]}"
    elif parts[0] == "harness":
        name = f"harness-{parts[1]}-{parts[2]}-f{parts[3]}"
    elif parts[0] == "floor-est":
        name = f"floor-est-{parts[1]}-f{parts[2]}"
    done = JOBS / f"{name}.json"
    if done.exists():
        log("skip, done", name)
        return
    t0 = time.time()
    if parts[0] == "harness":
        r = job_harness(parts[1], parts[2], int(parts[3]))
    elif parts[0] == "est":
        r = job_est(parts[1], int(parts[2]))
    elif parts[0] == "floor-world":
        r = job_floor_world(parts[1])
    elif parts[0] == "floor-est":
        r = job_floor_est(parts[1], int(parts[2]))
    else:
        raise SystemExit(f"unknown job {a.job}")
    r["seconds"] = round(time.time() - t0)
    done.write_text(json.dumps(r, indent=1, default=float))
    log("done", name, r["seconds"], "s")


if __name__ == "__main__":
    main()
