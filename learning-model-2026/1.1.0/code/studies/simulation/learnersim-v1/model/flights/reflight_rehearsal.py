"""M6 rehearsal (bundle pre-flight registration, Amendment 1 A1.6 (b)): the re-flight's exact loader and harness job
on SPENT Bridge to Algebra 2006-07, with a learner split applied the way the re-flight applies it and one half dropped
before any outcome column is parsed. A condition of the re-flight's registration, run before half A of Algebra I
2006-07 is opened; it never touches that corpus.

DATA: reads `kddcup2010-bridge06` ($KDD_BRIDGE06; DataShop terms, research use, no redistribution), SPENT by flight 1,
and flight 1's row cache and harness predictions ($FLIGHT1_SCRATCH, read only). Writes scratch caches under
$REHEARSAL_SCRATCH and one aggregate record, $REHEARSAL_SCRATCH/reflight-m6-rehearsal.json (counts, hashes, AUCs on
spent data). Ported to learning-simulator (28 Nov 2026) with paths only changed: records go to scratch, flight 1's
outputs are read from $FLIGHT1_OUT.

Steps (each checked; the record says PASS only when all hold):
  1 load-all   reflight_loader --keep all: rows-main.npz and rows-no10.npz equal flight 1's byte for byte (md5), so the
               loader's copy of build_rows is flight 1's.
  2 load-A     --keep A with the bridge06 rehearsal salt: rows reaching the parser = pass 1's kept rows, learners = the
               kept half (asserted inside the loader); then the cache equals flight 1's cache restricted to half A's
               learners, after re-indexing (user, item and KC-combination ids re-ranked, Q's columns restricted, ts
               shifted by one constant: flight 1 measured time from the whole file's first row, the half from its own).
               One expected difference, checked (compare_restricted): flight 1's Q gives an item the union of the KC
               labels on all learners' rows, so items whose extra label appears only on the other half's rows have a
               smaller KC set in the half (found on the first run, 6 Nov: the first comparison had assumed equality).
  3 poison     --keep A --poison dropped: every outcome field of every half-B row is overwritten with POISON upstream of
               the drop; the cache must be byte-identical to step 2's. So no half-B outcome byte is parsed.
  4 control    --keep A --poison kept1: one KEPT learner's outcomes poisoned; the load must fail or differ (it shows
               step 3 could have seen a leak).
  5 harness    flight 1's own harness job (flight1_bridge06.py --job harness:main:<model>:<fold>, unchanged code), on
               the step-1 cache (must reproduce flight 1's predictions bitwise and its pooled AUCs to 1e-9: the
               reproduction criterion the re-flight's registration names) and on the step-2 cache (half A's baseline
               AUCs through the new path; H2 Best-LR - IRT > 0, H3 the correct-in-{0,1} filter drops no row).

    KDD_BRIDGE06=... FLIGHT1_SCRATCH=... REHEARSAL_SCRATCH=... python3 reflight_rehearsal.py --loads
    FLIGHT1_SCRATCH=... REHEARSAL_SCRATCH=... python3 reflight_rehearsal.py --jobs [--workers 2]
    FLIGHT1_SCRATCH=... REHEARSAL_SCRATCH=... python3 reflight_rehearsal.py --report
    FLIGHT1_SCRATCH=... python3 reflight_rehearsal.py --n1-width 396 638   # N1 half-width, flight 1's spent E3
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FB_DIR = HERE                                         # flight1_bridge06.py sits beside this file
F1 = Path(os.environ.get("FLIGHT1_SCRATCH", "/tmp/flight1-bridge06"))
RS = Path(os.environ.get("REHEARSAL_SCRATCH", "/tmp/reflight-rehearsal"))
OUT = RS / "reflight-m6-rehearsal.json"
F1_OUT = Path(os.environ.get("FLIGHT1_OUT", str(F1 / "out")))   # flight 1's outputs (harness.json)
STEPS = {"all": ["--keep", "all"], "A": ["--keep", "A"], "A-poison": ["--keep", "A", "--poison", "dropped"],
         "A-control": ["--keep", "A", "--poison", "kept1"]}
MODELS = ("IRT", "Best-LR")


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def loads():
    for name, args in STEPS.items():
        d = RS / name
        if (d / "load.json").exists() or (d / "FAILED.txt").exists():
            print("skip", name)
            continue
        d.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, str(HERE.parent / "reflight_loader.py"), "--corpus", "bridge06", "--out", str(d)]
                           + args, capture_output=True, text=True,   # the loader imports reflight
                           env=dict(os.environ, PYTHONPATH=os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])))
        (d / "log.txt").write_text(r.stdout + r.stderr)
        if r.returncode != 0:
            (d / "FAILED.txt").write_text(r.stderr[-3000:])
        print(name, "exit", r.returncode)


def jobs(workers: int):
    todo = [(c, f"harness:main:{m}:{f}") for c in ("all", "A") for m in MODELS for f in range(5)]
    procs = []
    for c, j in todo:
        while sum(p.poll() is None for p in procs) >= workers:
            time.sleep(5)
        env = dict(os.environ, FLIGHT1_SCRATCH=str(RS / c))
        (RS / c / "logs").mkdir(exist_ok=True)
        lf = open(RS / c / "logs" / (j.replace(":", "-") + ".log"), "a")
        procs.append(subprocess.Popen([sys.executable, str(FB_DIR / "flight1_bridge06.py"), "--job", j],
                                      env=env, cwd=FB_DIR, stdout=lf, stderr=subprocess.STDOUT))
    for p in procs:
        p.wait()
    bad = [p.args[-1] for p in procs if p.returncode != 0]
    print("jobs done; failed:", bad)


def _restrict(full: dict, users_full: list, users_kept: set) -> dict:
    """Flight 1's cache restricted to the kept learners, re-indexed the way the loader indexes a subset."""
    keep_uid = np.array([u in users_kept for u in users_full])
    m = keep_uid[full["user_id"]]
    out = {}
    for k in ("cfa", "inc", "hints", "view1", "first_try", "first_step", "opp", "gap_days"):
        out[k] = full[k][m]
    for k in ("user_id", "item_id", "combo"):
        out[k] = np.unique(full[k][m], return_inverse=True)[1].astype(np.int64)
    items = np.unique(full["item_id"][m])
    Q = full["Q"][items]
    out["Q"] = Q[:, Q.any(axis=0)]
    out["ts"] = full["ts"][m]
    return out


def compare_restricted(variant: str) -> dict:
    """Step 2: the half's cache against flight 1's cache restricted to the half's learners.

    One difference is expected and is checked, not waived. Flight 1's Q makes an item's KC set the union of the KC
    labels on ALL learners' rows of that item, so in the full file a few items carry a KC that only some learners'
    rows name. The half's loader builds Q from the half's rows alone, as it must (half A's state units may not depend
    on half B). So: every per-row field that does not depend on Q must be equal; the half's Q must be a subset of the
    restricted Q (only labels seen through the other half missing), and the items where it is smaller are counted;
    combo, opp and gap_days must agree on every (learner, KC-combination) group that holds no row of such an item."""
    full = dict(np.load(F1 / f"rows-{variant}.npz"))
    users_full = (RS / "all" / f"users-{variant}.txt").read_text().splitlines()   # = flight 1's uid order (step 1)
    users_a = (RS / "A" / f"users-{variant}.txt").read_text().splitlines()
    new = dict(np.load(RS / "A" / f"rows-{variant}.npz"))
    exp = _restrict(full, users_full, set(users_a))
    res = {}
    for k in ("cfa", "inc", "hints", "view1", "first_try", "first_step", "user_id", "item_id"):
        res[k] = bool(exp[k].shape == new[k].shape and exp[k].dtype == new[k].dtype and np.array_equal(exp[k], new[k]))
    dlt = new["ts"].astype(np.int64) - exp["ts"].astype(np.int64)
    res["ts"] = bool(len(dlt) and np.all(dlt == dlt[0]))
    res["ts_shift_seconds"] = int(-dlt[0])
    # Q: drop the columns only the other half's labels use (one at a time, the column whose removal fits best)
    Qr, Qn = exp["Q"].astype(np.int8), new["Q"].astype(np.int8)
    dropped_cols = 0
    while Qr.shape[1] > Qn.shape[1]:
        j = min(range(Qr.shape[1]), key=lambda c: int((np.delete(Qr, c, 1) < Qn).sum() * 10**6
                                                     + (np.delete(Qr, c, 1) != Qn).any(1).sum()))
        Qr = np.delete(Qr, j, 1)
        dropped_cols += 1
    res["Q_subset_of_flight1"] = bool(Qr.shape == Qn.shape and (Qn <= Qr).all())
    aff_items = np.where((Qr != Qn).any(1) | (exp["Q"].astype(np.int8).sum(1) != Qr.sum(1)))[0]
    res["Q_kc_labels_only_in_other_half"] = dropped_cols
    res["Q_items_with_smaller_kc_set"] = int(len(aff_items))
    res["Q_items"] = int(Qn.shape[0])
    aff_row = np.isin(new["item_id"], aff_items)
    res["rows_on_those_items"] = int(aff_row.sum())
    res["rows"] = int(len(aff_row))
    u = new["user_id"]
    def touched(combo):
        key = u.astype(np.int64) * 100000 + combo
        return np.isin(key, np.unique(key[aff_row]))
    clean = ~(touched(new["combo"]) | touched(exp["combo"]))
    pairs = np.unique(np.c_[exp["combo"][clean], new["combo"][clean]], axis=0)
    res["combo_one_to_one_on_clean_groups"] = bool(len(np.unique(pairs[:, 0])) == len(pairs) == len(np.unique(pairs[:, 1])))
    res["opp_equal_on_clean_groups"] = bool(np.array_equal(exp["opp"][clean], new["opp"][clean]))
    g0, g1 = exp["gap_days"][clean], new["gap_days"][clean]
    res["gap_days_equal_on_clean_groups"] = bool(np.array_equal(np.isnan(g0), np.isnan(g1))
                                                 and np.array_equal(g0[~np.isnan(g0)], g1[~np.isnan(g1)]))
    res["rows_in_touched_groups"] = int((~clean).sum())
    res["all_equal"] = all(v for k, v in res.items() if isinstance(v, bool))
    return res


def aucs(cache: Path) -> dict:
    from sklearn.metrics import roc_auc_score
    sys.path.insert(0, str(HERE))
    import kt_check as KT
    z = np.load(cache / "rows-main.npz")
    users, y = z["user_id"], z["cfa"].astype(np.int32)
    groups = KT.folds(np.unique(users))
    out = {}
    for m in MODELS:
        fps = [cache / "jobs" / f"harness-main-{m}-f{f}.npy" for f in range(5)]
        if not all(fp.exists() for fp in fps):
            out[m] = None
            continue
        p = np.full(len(users), np.nan)
        for f, tu in enumerate(groups):
            p[np.isin(users, tu)] = np.load(fps[f])
        assert np.isfinite(p).all()
        meta = [json.loads((cache / "jobs" / f"harness-main-{m}-f{f}.json").read_text()) for f in range(5)]
        out[m] = {"pooled_auc": float(roc_auc_score(y, p)),
                  "fold_auc": [float(roc_auc_score(y[np.isin(users, tu)], p[np.isin(users, tu)])) for tu in groups],
                  "C": [x["C"] for x in meta], "n_iter": [x["n_iter"] for x in meta],
                  "n_test_learners": [x["n_test_learners"] for x in meta]}
    return out


def n1_width(n_learners: int, reps: int = 5, seed: int = 11) -> dict:
    """N1's 95% CI half-width at `n_learners` learners, for FLIGHT 1's own E3 (the accepted configuration; spent, read),
    from bridge06 learner subsets. Copied from score_preflight2.n1_width_at (which reads the sealed flying E3, so it
    is not called here): same subsets (seed 11), same learner bootstrap (200, seed 3), on U. Reported, not judged; the
    re-flight's registration states the flying E3's width from the pre-flight's M7 once that is read."""
    os.environ.setdefault("FLIGHT1_SCRATCH", str(F1))
    sys.path.insert(0, str(FB_DIR))
    import flight1_bridge06 as FB
    DF, KT = FB.DFm(), FB.kt()
    df, _ = FB.rows("main")
    y = df.correct.values.astype(float)
    users = df.user_id.values
    S = FB.sets(df)[0]["U"]
    e = np.full(len(df), np.nan)
    for f in range(5):
        z = np.load(F1 / "jobs" / f"est-cur-f{f}.npz")
        e[z["rows"]] = z["E3"]
    assert np.isfinite(e).all()
    b = np.full(len(df), np.nan)
    for f, tu in enumerate(KT.folds(np.unique(users))):
        b[np.isin(users, tu)] = np.load(F1 / "jobs" / f"harness-main-Best-LR-f{f}.npy")
    rng = np.random.default_rng(seed)
    w = []
    for _ in range(reps):
        pick = rng.choice(np.unique(users), n_learners, replace=False)
        s = S & np.isin(users, pick)
        ys, es, bs, us = y[s], e[s], b[s], users[s]
        ci = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3)
        w.append((ci[1] - ci[0]) / 2)
    full = DF.learner_boot(users[S], lambda ix: DF.auc(y[S][ix], e[S][ix]) - DF.auc(y[S][ix], b[S][ix]), B=200, seed=3)
    return {"e3": "flight 1, the accepted configuration (spent)", "n_learners": int(n_learners), "reps": reps,
            "half_width_mean": float(np.mean(w)), "half_widths": [float(x) for x in w],
            "full_bridge06_learners": int(len(np.unique(users))), "full_half_width": float((full[1] - full[0]) / 2)}


def report():
    f1rows = json.loads((F1 / "rows.json").read_text())
    rec = {"rule": "registration Amendment 1 A1.6 (b) (M6); reflight_loader.py; reflight_rehearsal.py docstring",
           "corpus": "kddcup2010-bridge06 (SPENT, flight 1)", "loads": {}, "checks": {}}
    for name in STEPS:
        d = RS / name
        if (d / "load.json").exists():
            lj = json.loads((d / "load.json").read_text())
            rec["loads"][name] = {"pass1": lj["pass1"], "pass2": lj["pass2"], "rows": lj["rows"],
                                  "poisoned_learners": lj.get("poisoned_learners"), "pass2_command": lj["pass2_command"]}
        elif (d / "FAILED.txt").exists():
            rec["loads"][name] = {"failed": (d / "FAILED.txt").read_text().strip().splitlines()[-1][:300]}
    L = rec["loads"]
    c = rec["checks"]
    c["1_all_equals_flight1_bytes"] = all(md5(RS / "all" / f"rows-{v}.npz") == f1rows["md5"][v]
                                          for v in ("main", "no10")) if "rows" in L.get("all", {}) else False
    c["2_A_parser_saw_only_half_A"] = ("pass2" in L.get("A", {}) and
                                       L["A"]["pass2"]["rows_parsed"] == L["A"]["pass1"]["kept_rows"])
    c["2_A_equals_flight1_restricted"] = {v: compare_restricted(v) for v in ("main", "no10")} if c[
        "1_all_equals_flight1_bytes"] and "rows" in L.get("A", {}) else None
    c["3_poisoned_half_B_cache_identical"] = ("rows" in L.get("A-poison", {}) and "rows" in L.get("A", {}) and all(
        md5(RS / "A-poison" / f"rows-{v}.npz") == md5(RS / "A" / f"rows-{v}.npz") for v in ("main", "no10")))
    ctl = L.get("A-control", {})
    c["4_control_poisoned_kept_learner_detected"] = bool("failed" in ctl or (
        "rows" in ctl and any(md5(RS / "A-control" / f"rows-{v}.npz") != md5(RS / "A" / f"rows-{v}.npz")
                              for v in ("main", "no10"))))
    c["4_control_how"] = ctl.get("failed") or ("cache differs" if "rows" in ctl else None)
    f1h = json.loads((F1_OUT / "harness.json").read_text())["variants"]["main"]
    h_all, h_a = aucs(RS / "all"), aucs(RS / "A")
    rec["harness"] = {"all": h_all, "A": h_a,
                      "flight1_recorded": {m: f1h[m]["pooled_auc"] for m in MODELS}}
    if all(h_all.get(m) for m in MODELS):
        c["5_all_predictions_bitwise_flight1"] = all(
            np.array_equal(np.load(RS / "all" / "jobs" / f"harness-main-{m}-f{f}.npy"),
                           np.load(F1 / "jobs" / f"harness-main-{m}-f{f}.npy")) for m in MODELS for f in range(5))
        c["5_all_pooled_auc_within_1e-9"] = all(abs(h_all[m]["pooled_auc"] - f1h[m]["pooled_auc"]) <= 1e-9
                                                for m in MODELS)
    if all(h_a.get(m) for m in MODELS):
        c["5_A_H2_bestlr_minus_irt_positive"] = h_a["Best-LR"]["pooled_auc"] - h_a["IRT"]["pooled_auc"] > 0
        c["5_A_H3_filter_drops_no_row"] = L["A"]["rows"]["h3_dropped_correct_not01"] == 0
    flat = [v for k, v in c.items() if k.startswith(("1", "2", "3", "5")) and isinstance(v, bool)]
    r2 = c.get("2_A_equals_flight1_restricted") or {}
    flat += [r2[v]["all_equal"] for v in r2]
    flat.append(c["4_control_poisoned_kept_learner_detected"])
    need = {"1_all_equals_flight1_bytes", "2_A_parser_saw_only_half_A", "3_poisoned_half_B_cache_identical",
            "5_all_predictions_bitwise_flight1", "5_all_pooled_auc_within_1e-9", "5_A_H2_bestlr_minus_irt_positive",
            "5_A_H3_filter_drops_no_row"}
    complete = need.issubset(c) and bool(r2)
    rec["verdict"] = ("M6 REHEARSAL: PASS" if complete and all(flat) else
                      "M6 REHEARSAL: INCOMPLETE" if not complete else "M6 REHEARSAL: FAIL")
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"verdict": rec["verdict"], "checks": c, "harness": rec["harness"]}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--loads", action="store_true")
    ap.add_argument("--jobs", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--n1-width", type=int, nargs="+", help="learner counts; writes out/reflight-n1-width.json")
    a = ap.parse_args()
    if a.loads:
        loads()
    if a.jobs:
        jobs(a.workers)
    if a.report:
        report()
    if a.n1_width:
        r = {"rule": "reflight_rehearsal.n1_width (copied from score_preflight2.n1_width_at; flight 1's E3)",
             "widths": [n1_width(n) for n in a.n1_width]}
        (RS / "reflight-n1-width.json").write_text(json.dumps(r, indent=1) + "\n")
        print(json.dumps(r, indent=1))
