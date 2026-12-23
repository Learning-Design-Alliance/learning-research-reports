"""
Dry flight 1 on assist17: a pipeline rehearsal and baseline of the whole-learner model's first flight (flight.yaml,
`next-answers`: next answers and short-gap retention), run end to end on a SPENT corpus. It is never flight 1's
verdict: flight 1 runs on ds4524 (R0137), which this script does not touch. The rule (predictions, metrics,
comparisons, what counts as a usable baseline and what each failure points to) is README.md, committed before any
outcome was read by this study.

DATA: reads `assist-longitudinal` (ASSISTments Longitudinal / 2017 competition full release, Gervet's assist17;
research use, no redistribution) from $ASSIST_LONG (data/data-sources.json). Outcomes are read: the corpus is spent
(ATLAS; R0137). Columns read: studentId, problemId, skill, startTime, correct (Gervet's five) plus the logged event
columns problemType (item format), original (main problem or scaffold), hint and bottomHint (help). No detector
column (AveKnow, RES_*, confidence(*), Ln, ...) is read: they are model outputs, not logged events (ATLAS). Raw rows
and per-row predictions stay in $DRY_SCRATCH; only aggregates are written to out/.

Design (README.md is the rule; this is how the code implements it):
  - rows, filters and order: kt_check.load(dedup=True) (Gervet's prepare_data.py), imported, not copied. This script
    re-reads the extra columns and joins them by asserting the same row order (assert on user, item, time, correct).
  - folds: kt_check.folds, the 5 learner-level folds of the pipeline check (seed 0).
  - baselines: kt_check.run_variant("dedup") itself (IRT, Best-LR with nested C), its per-fold test predictions read
    from its cache. Re-run here, not copied from the pipeline check's out/ (which holds AUCs only).
  - our estimator: estimator.py, configuration `accept-r0125` (R0125): engine "own", decay before read,
    first-encounter prior (3 answers), CR-only reference, no MC term, single-component answers (each assist17 row
    carries one `skill` tag; the item's component for calibration grouping is its modal tag). Calibrated on the
    fold's training learners only; run on its test learners. Arms from the same calibration: E3 (primary, the
    moment-matching filter), E0 (prior only), E1 (BKT), E2 (Elo).
  - the forgetting term: GS.retention, (1 + 0.1 t)^-0.5 with t in days, decays the filter's evidence. Variants
    `cur`, `none` (no decay) and `fast` (exponent 1.0) recalibrate and rerun E3 with the curve swapped
    (monkeypatched in the worker process). This is a sensitivity, not the cross-rival check: the memory rivals of
    traces/memory_ensemble.md (R1 power law without floor, R2 savings, R3 interference clock) live in world.py and
    the estimator has no switch for them (README).
Controls / smoke checks (same author: smoke checks, not an independent floor):
  - row alignment of the extra columns with kt_check.load (assert);
  - retention floor: a planted world on the real learners, items, timestamps and skill tags, 1PL + KC practice
    + a planted forgetting term -phi log(1 + gap days); the retention statistic (residual slope on log gap, Best-LR
    with no time features) must find phi = 0.3 with the right sign and read ~0 at phi = 0.
Failures that shaped it: two harness bugs crashed every job at once (gstate imported before estimator.py set the
path; kt_check.run_variant does not create its cache directory) and were fixed before any job finished. The
retention floor FAILED as pre-stated: its phi = 0 world gave a slope of -.010 [-.018, -.003], so the pooled residual
slope is confounded and the retention verdicts are uninterpretable.
Result (5 Nov 2026): USABLE BASELINE. E3 AUC .722 against Best-LR .713 and IRT .679; ECE .007; but on answers without
help E3 .654 against Best-LR .658, and E3 over-predicts after 1-28 day gaps by .026 whatever the decay curve
(README.md).
Usage (resumable; each job writes its own file in $DRY_SCRATCH/jobs and is skipped when present):
    python3 dry_flight.py --counts                  # counts only: rows, positivity of the gap rows (no outcome read)
    python3 dry_flight.py --job baselines           # IRT and Best-LR, 5 folds (one core, ~25 min)
    python3 dry_flight.py --job est:cur:0           # estimator, forgetting variant, fold
    python3 dry_flight.py --job floor               # retention floor (planted)
    python3 dry_flight.py --analyse                 # aggregates -> out/
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
SCR = Path(os.environ.get("DRY_SCRATCH", "/tmp/dry-flight-assist17"))
JOBS = SCR / "jobs"
os.environ.setdefault("KT_SCRATCH", str(SCR / "kt"))
sys.path.insert(0, str(ROOT / "studies/measurement/kt-pipeline-check"))
sys.path.insert(0, str(ROOT / "studies/simulation/whole-model"))
import kt_check as KT  # noqa: E402

DAY = 86400.0
MC_TYPES = {"radioquestion", "interfaceradioquestion1", "popupmenuquestion"}
GAP_LO, GAP_HI = 1.0, 28.0
GAP_BINS = [(1, 3), (3, 7), (7, 14), (14, 28.0001)]
OPP_BINS = [(0, 1), (1, 3), (3, 7), (7, 15), (15, 10 ** 9)]
CUT_P = 0.80          # mastery: reference CR success above .80 ...
CLAIM_P = 0.95        # ... with posterior probability >= .95
BOOT = 200
VARIANTS = ("cur", "none", "fast")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- data
def load():
    """kt_check.load(dedup=True) plus the extra logged columns, row-aligned; cached in $DRY_SCRATCH."""
    cache = SCR / "rows.pkl"
    if cache.exists():
        return pd.read_pickle(cache)
    df, Q, counts = KT.load(True)
    path = os.environ["ASSIST_LONG"]
    raw = pd.read_csv(path, encoding="ISO-8859-1",
                      usecols=["studentId", "problemId", "skill", "startTime", "correct", "problemType", "original",
                               "hint", "bottomHint"])
    # the same filters, encodings and order as KT.load, carrying the extra columns
    raw = raw.rename(columns={"startTime": "timestamp", "studentId": "user_id", "problemId": "item_id",
                              "skill": "skill_raw"})
    raw["timestamp"] = raw["timestamp"] - raw["timestamp"].min()
    raw = raw[raw["correct"].isin([0, 1])].copy()
    raw = raw[~raw["skill_raw"].isnull()]
    raw = raw.groupby("user_id").filter(lambda x: len(x) >= 10)
    for c in ("user_id", "item_id"):
        raw[c] = np.unique(raw[c], return_inverse=True)[1]
    raw["kc"] = np.unique(raw["skill_raw"], return_inverse=True)[1]
    raw = raw.drop_duplicates(["user_id", "timestamp"])
    raw["file_order"] = np.arange(len(raw))
    raw = raw.sort_values(["user_id", "timestamp", "file_order"], kind="stable").reset_index(drop=True)
    for c in ("user_id", "item_id", "timestamp", "correct"):
        assert np.array_equal(raw[c].values.astype(np.int64), df[c].values.astype(np.int64)), f"row order differs: {c}"
    out = df.copy()
    out["kc"] = raw["kc"].values.astype(np.int64)
    out["mc"] = raw["problemType"].isin(MC_TYPES).values
    out["original"] = raw["original"].values.astype(np.int8)
    out["help"] = np.where(raw["bottomHint"].values == 1, 2, np.where(raw["hint"].values == 1, 1, 0)).astype(np.int8)
    out["t"] = df["timestamp"].values.astype(np.float64)
    # gap since the learner's previous answer on the same skill tag (days; nan at the first)
    g = out.groupby(["user_id", "kc"], sort=False)
    out["opp"] = g.cumcount().values
    prev = g["t"].shift(1).values
    out["gap_days"] = (out["t"].values - prev) / DAY
    SCR.mkdir(parents=True, exist_ok=True)
    out.to_pickle(cache)
    (SCR / "counts.json").write_text(json.dumps(counts))
    return out


def folds(df):
    return KT.folds(np.unique(df.user_id.values))


def item_meta(df):
    I = int(df.item_id.max()) + 1
    K = int(df.kc.max()) + 1
    modal = df.groupby("item_id")["kc"].agg(lambda s: s.value_counts().index[0])
    item_comp = np.zeros(I, np.int64)
    item_comp[modal.index.values] = modal.values
    mc = df.groupby("item_id")["mc"].agg(lambda s: s.mean() > 0.5)
    item_mc = np.zeros(I, bool)
    item_mc[mc.index.values] = mc.values
    return I, K, item_comp, item_mc


# ---------------------------------------------------------------- jobs
def job_baselines():
    KT.CACHE.mkdir(parents=True, exist_ok=True)
    res = KT.run_variant("dedup", True)
    slim = {m: {k: v for k, v in r.items() if k != "folds"} | {"C": [f["C"] for f in r["folds"]]}
            for m, r in res["models"].items()}
    return {"counts": res["counts"], "models": slim}


def set_retention(variant):
    import estimator  # noqa: F401  (puts gstate, engine and fstep on the path)
    import gstate as GS
    import engine as E
    if variant == "cur":
        return
    if variant == "none":
        GS.retention = lambda dt: np.ones_like(np.nan_to_num(np.asarray(dt, float)))
    elif variant == "fast":
        def r(dt):
            dt = np.nan_to_num(dt, nan=0.0)
            return np.where(dt > 0, (1.0 + E.V0 * np.maximum(dt, 0) / GS.DAY) ** (-2 * E.D0), 1.0)
        GS.retention = r
    else:
        raise ValueError(variant)


def obs_of(df, rows):
    import estimator as ES
    d = df.iloc[rows] if rows is not None else df
    return ES.Obs(d.user_id.values.astype(np.int64), d.item_id.values.astype(np.int64), d.kc.values.astype(np.int64),
                  d.correct.values.astype(float), d.t.values, d.mc.values.astype(bool), d.help.values.astype(np.int8))


def job_est(variant, fold):
    set_retention(variant)
    import estimator as ES
    import gstate as GS
    from scipy.stats import norm
    df = load()
    I, K, item_comp, item_mc = item_meta(df)
    test_users = folds(df)[fold]
    te = np.isin(df.user_id.values, test_users)
    t0 = time.time()
    m = ES.calibrate(obs_of(df, np.flatnonzero(~te)), item_comp, item_mc, K, log=log, decay_read=True, engine="own",
                     first_encounter=3, ref_cr_only=True)
    t_cal = time.time() - t0
    rows = np.flatnonzero(te)
    at = ES.Att(obs_of(df, rows))
    # Att sorts by (learner, time); df is sorted by (user, time) with unique times after de-duplication
    assert np.array_equal(at.ob.t, df.t.values[rows]) and np.array_equal(at.ob.l, df.user_id.values[rows])
    o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
    a, b, c, d, beta = m.items()
    sx = o["m"] + beta * at.x
    sc = ES.ref_cut(m, np.full(at.n, math.log(CUT_P / (1 - CUT_P))), at.k)
    p_mast = norm.sf((sc - sx) / np.sqrt(np.maximum(o["v"], 1e-12)))
    out = {"rows": rows, "E3": o["P"], "E3_m": o["m"], "E3_v": o["v"], "E3_x": beta * at.x, "E3_mast": p_mast}
    if variant == "cur":
        W, D, mu = m.prior.W[:, 0], m.prior.D, m.prior.mu
        it = at.i
        out["E0"] = GS._probit_P(a[it], b[it], c[it], d[it], mu[at.k] + beta * at.x, W[at.k] ** 2 + D[at.k])
        bo = ES.run_bkt(at, m)
        out["E1"] = bo["P"]
        G, S_ = m.bkt[at.k, 2], m.bkt[at.k, 3]
        out["E1_known_pre"] = np.clip((bo["P"] - G) / np.maximum(1 - S_ - G, 1e-6), 0, 1)
        out["E2"] = ES.run_elo(at, m)["P"]
    np.savez_compressed(JOBS / f"est-{variant}-f{fold}.npz", **out)
    meta = {"variant": variant, "fold": fold, "calibration_seconds": round(t_cal), "beta": m.beta,
            "c_cr": m.c_cr, "d_cr": m.d_cr, "mc_c": m.meta["mc_c"], "mc_d": m.meta["mc_d"],
            "elo_c": m.elo_c, "clipped_sites": o["clipped"], "n_test_rows": int(len(rows)),
            "n_cal_answers": m.meta["n_cal_answers"]}
    return meta


def job_floor():
    """Planted retention world on the real rows (learners, items, times, skill tags); Best-LR without time features."""
    df = load()
    from sklearn.linear_model import LogisticRegression
    _, Q, _ = KT.load(True)
    rng = np.random.default_rng(11)
    nl, I = int(df.user_id.max()) + 1, int(df.item_id.max()) + 1
    res = {}
    for phi in (0.3, 0.0):
        alpha = rng.normal(0, 1, nl)
        delta = rng.normal(0, 1, I)
        gap = np.nan_to_num(df.gap_days.values, nan=0.0)
        logit = alpha[df.user_id.values] - delta[df.item_id.values] + 0.3 * np.log1p(df.opp.values) \
            - phi * np.log1p(np.maximum(gap, 0))
        sim = df[["user_id", "item_id", "timestamp", "skill_id"]].copy()
        sim["correct"] = (rng.random(len(sim)) < 1 / (1 + np.exp(-logit))).astype(np.int32)
        X = KT.encode(sim, Q, True)
        y = sim.correct.values
        pred = np.zeros(len(sim))
        users = sim.user_id.values
        for tu in folds(df):
            tem = np.isin(users, tu)
            mdl = LogisticRegression(solver="lbfgs", max_iter=1000, C=1.0).fit(X[~tem], y[~tem])
            pred[tem] = mdl.predict_proba(X[tem])[:, 1]
        st = retention_stat(y, pred, df.gap_days.values, users, rng=np.random.default_rng(5))
        res[f"phi={phi}"] = st
        log("floor", phi, st["slope"], st["slope_ci"])
    a, z = res["phi=0.3"], res["phi=0.0"]
    res["pass"] = bool(a["slope_ci"][1] < 0 and z["slope_ci"][0] <= 0 <= z["slope_ci"][1])
    res["note"] = "smoke check written and scored by the same agent; planted forgetting -phi log(1 + gap days)"
    return res


# ---------------------------------------------------------------- statistics
def auc(y, p):
    y = np.asarray(y, bool)
    n1 = y.sum()
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = pd.Series(p).rank().values
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def calib(y, p, bins=10):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    e = np.minimum((p * bins).astype(int), bins - 1)
    n = np.bincount(e, minlength=bins)
    mp = np.bincount(e, p, bins) / np.maximum(n, 1)
    oy = np.bincount(e, y, bins) / np.maximum(n, 1)
    ece = float((n * np.abs(mp - oy)).sum() / n.sum())
    # logistic recalibration: y ~ a + b logit(p), by Newton
    z = np.log(p / (1 - p))
    X = np.column_stack([np.ones_like(z), z])
    w = np.zeros(2)
    for _ in range(25):
        q = 1 / (1 + np.exp(-(X @ w)))
        H = (X * (q * (1 - q))[:, None]).T @ X
        w += np.linalg.solve(H + 1e-9 * np.eye(2), X.T @ (y - q))
    return {"brier": float(np.mean((p - y) ** 2)), "logloss": float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))),
            "ece": ece, "cal_intercept": float(w[0]), "cal_slope": float(w[1]),
            "mean_pred": float(p.mean()), "mean_obs": float(np.mean(y)),
            "reliability": [{"bin": [i / bins, (i + 1) / bins], "n": int(n[i]), "mean_pred": float(mp[i]),
                             "obs": float(oy[i])} for i in range(bins) if n[i]]}


def learner_boot(users, fn, B=BOOT, seed=3):
    """fn(row_index) -> float; resample learners (the unit the folds were assigned to)."""
    u, inv = np.unique(users, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    starts = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        pick = rng.integers(0, len(u), len(u))
        idx = np.concatenate([order[starts[j]:starts[j + 1]] for j in pick])
        vals.append(fn(idx))
    v = np.array(vals)
    return [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]


def retention_stat(y, p, gap, users, rng=None, B=BOOT):
    """On gap rows (1-28 days since the learner's last answer on the skill): observed minus predicted per gap bin, and
    the least-squares slope of the residual (y - p) on log(gap days), with a learner-bootstrap 95% CI."""
    sel = (gap >= GAP_LO) & (gap <= GAP_HI)
    ys, ps, gs, us = y[sel], p[sel], gap[sel], users[sel]
    lg = np.log(gs)

    def slope(ix):
        x, r = lg[ix], ys[ix] - ps[ix]
        x = x - x.mean()
        return float((x * (r - r.mean())).sum() / (x * x).sum())
    out = {"n": int(sel.sum()), "obs": float(ys.mean()), "pred": float(ps.mean()), "resid": float((ys - ps).mean()),
           "slope": slope(np.arange(len(ys)))}
    out["slope_ci"] = learner_boot(us, slope, B)
    out["resid_ci"] = learner_boot(us, lambda ix: float((ys[ix] - ps[ix]).mean()), B)
    out["bins"] = []
    for lo, hi in GAP_BINS:
        s = (gs >= lo) & (gs < hi)
        out["bins"].append({"days": [lo, round(hi)], "n": int(s.sum()), "obs": float(ys[s].mean()),
                            "pred": float(ps[s].mean()), "resid": float((ys[s] - ps[s]).mean())})
    return out


# ---------------------------------------------------------------- analysis
def analyse():
    df = load()
    y = df.correct.values.astype(float)
    users = df.user_id.values
    n = len(df)
    preds = {}
    kt_cache = Path(os.environ["KT_SCRATCH"]) / "cache"
    groups = folds(df)
    for mname in ("IRT", "Best-LR"):
        p = np.full(n, np.nan)
        for f, tu in enumerate(groups):
            p[np.isin(users, tu)] = np.load(kt_cache / f"dedup-{mname}-f{f}.npy")
        preds[mname] = p
    extra = {}
    est_meta = {}
    for v in VARIANTS:
        for f in range(5):
            fp = JOBS / f"est-{v}-f{f}.npz"
            if not fp.exists():
                continue
            z = np.load(fp)
            r = z["rows"]
            for key in z.files:
                if key == "rows":
                    continue
                name = key if v == "cur" else f"{key}@{v}"
                extra.setdefault(name, np.full(n, np.nan))[r] = z[key]
            est_meta[f"{v}-f{f}"] = json.loads((JOBS / f"est-{v}-f{f}.json").read_text())
    for name in ("E3", "E0", "E1", "E2", "E3@none", "E3@fast"):
        if name in extra and not np.isnan(extra[name]).any():
            preds[name] = extra[name]
    res = {"rule": "README.md (committed before any outcome was read by this study)", "n_rows": n,
           "n_learners": int(len(np.unique(users))), "models": {}, "estimator_jobs": est_meta}
    # 1. next-answer AUC and calibration, pooled over the 5 folds; per-fold AUCs beside
    for name, p in preds.items():
        r = {"auc": auc(y, p), **calib(y, p)}
        r["fold_auc"] = [auc(y[np.isin(users, tu)], p[np.isin(users, tu)]) for tu in groups]
        res["models"][name] = r
        log(name, round(r["auc"], 4), round(r["brier"], 4), round(r["ece"], 4))
    # paired learner-bootstrap differences against Best-LR and IRT
    res["paired"] = {}
    for ref in ("Best-LR", "IRT"):
        for name in preds:
            if name == ref:
                continue
            pa, pb = preds[name], preds[ref]
            d_auc = auc(y, pa) - auc(y, pb)
            d_br = float(np.mean((pa - y) ** 2) - np.mean((pb - y) ** 2))
            ci_auc = learner_boot(users, lambda ix: auc(y[ix], pa[ix]) - auc(y[ix], pb[ix]), B=100)
            ci_br = learner_boot(users, lambda ix: float(np.mean((pa[ix] - y[ix]) ** 2) - np.mean((pb[ix] - y[ix]) ** 2)), B=100)
            res["paired"][f"{name} - {ref}"] = {"d_auc": d_auc, "d_auc_ci": ci_auc, "d_brier": d_br, "d_brier_ci": ci_br}
    # 2. diagnostics by slice (which subsystem a gap implicates)
    opp = df.opp.values
    slices = {f"opp {lo + 1}-{hi if hi < 10 ** 8 else 'inf'}": (opp >= lo) & (opp < hi) for lo, hi in OPP_BINS}
    slices.update({"format MC": df.mc.values, "format CR": ~df.mc.values, "original": df.original.values == 1,
                   "scaffold": df.original.values == 0, "help none": df.help.values == 0,
                   "help hint": df.help.values == 1, "help bottom-out": df.help.values == 2,
                   "first answer of learner": df.groupby("user_id").cumcount().values == 0})
    res["slices"] = {}
    for sname, s in slices.items():
        res["slices"][sname] = {"n": int(s.sum()), "obs": float(y[s].mean())}
        for name, p in preds.items():
            res["slices"][sname][name] = {"auc": auc(y[s], p[s]), "brier": float(np.mean((p[s] - y[s]) ** 2)),
                                          "resid": float(np.mean(y[s] - p[s]))}
    # 3. short-gap retention
    gap = df.gap_days.values
    res["retention"] = {}
    for name, p in preds.items():
        st = retention_stat(y, p, gap, users)
        sel = (gap >= GAP_LO) & (gap <= GAP_HI)
        st["auc"] = auc(y[sel], p[sel])
        st["brier"] = float(np.mean((p[sel] - y[sel]) ** 2))
        res["retention"][name] = st
    same = (gap < 1 / 24)
    res["retention_context"] = {"n_gap_rows": int(((gap >= GAP_LO) & (gap <= GAP_HI)).sum()),
                                "obs_gap_rows": float(y[(gap >= GAP_LO) & (gap <= GAP_HI)].mean()),
                                "n_within_hour": int(same.sum()), "obs_within_hour": float(y[same].mean()),
                                "learners_with_gap_rows": int(len(np.unique(users[(gap >= GAP_LO) & (gap <= GAP_HI)])))}
    # 4. false mastery, slow and fast learners (cross-fitted split)
    res["false_mastery"] = false_mastery(df, y, preds, extra)
    # 5. forgetting-term sensitivity (cur / none / fast) on the gap rows and overall
    res["forgetting_sensitivity"] = {v: {"auc": res["models"].get(nm, {}).get("auc"),
                                         "brier": res["models"].get(nm, {}).get("brier"),
                                         "gap_resid": res["retention"].get(nm, {}).get("resid"),
                                         "gap_slope": res["retention"].get(nm, {}).get("slope"),
                                         "gap_slope_ci": res["retention"].get(nm, {}).get("slope_ci")}
                                     for v, nm in (("cur", "E3"), ("none", "E3@none"), ("fast", "E3@fast"))}
    floor = JOBS / "floor.json"
    res["floor"] = json.loads(floor.read_text()) if floor.exists() else None
    base = JOBS / "baselines.json"
    res["baselines_job"] = json.loads(base.read_text()) if base.exists() else None
    res["verdict"] = verdict(res)
    OUT.mkdir(exist_ok=True)
    (OUT / "dry_flight.json").write_text(json.dumps(res, indent=1))
    log("verdict", json.dumps(res["verdict"], indent=1))


def learning_rate_split(df, y, half):
    """Per learner: mean over its (learner, skill) pairs on skills of parity `half` of accuracy at opportunities 4-10
    minus accuracy at 1-3 (pairs with at least 6 answers). Slow = below the median of learners who have one."""
    s = (df.kc.values % 2 == half)
    d = pd.DataFrame({"u": df.user_id.values[s], "k": df.kc.values[s], "o": df.opp.values[s], "y": y[s]})
    early = d[d.o < 3].groupby(["u", "k"]).y.mean()
    late = d[(d.o >= 3) & (d.o < 10)].groupby(["u", "k"]).y.agg(["mean", "size"])
    late = late[late["size"] >= 3]["mean"]
    j = pd.concat([early.rename("e"), late.rename("l")], axis=1).dropna()
    lr = (j.l - j.e).groupby(level=0).mean()
    med = float(lr.median())
    return {int(u): ("slow" if v < med else "fast") for u, v in lr.items()}, med


def false_mastery(df, y, preds, extra):
    out = {"definition": "claim before the answer: P(s^ > logit(.80)) >= .95 (E3); P(known) >= .95 (E1); "
                         "false mastery = claimed and answered wrong; expected = the model's own mean 1 - P on those rows",
           "split": "learning rate cross-fitted: slow/fast from skills of the other parity than the claim's skill"}
    claims = {}
    if "E3_mast" in extra:
        claims["E3"] = (extra["E3_mast"] >= CLAIM_P, preds["E3"])
    if "E1_known_pre" in extra:
        claims["E1"] = (extra["E1_known_pre"] >= CLAIM_P, preds["E1"])
    groups = {}
    for half in (0, 1):
        lab, med = learning_rate_split(df, y, half)
        groups[half] = (lab, med)
    users = df.user_id.values
    par = df.kc.values % 2
    # the claim's skill has parity par; the learner's label comes from the other parity
    label = np.array(["none"] * len(df), dtype=object)
    for half in (0, 1):
        lab = groups[1 - half][0]
        s = par == half
        label[s] = [lab.get(int(u), "none") for u in users[s]]
    out["split_medians"] = {str(h): groups[h][1] for h in (0, 1)}
    for name, (cl, p) in claims.items():
        r = {}
        for grp in ("all", "slow", "fast"):
            s = cl & ((label == grp) if grp != "all" else True)
            nn = int(s.sum())
            r[grp] = {"claims": nn, "learners": int(len(np.unique(users[s]))),
                      "false_mastery": float(1 - y[s].mean()) if nn else None,
                      "expected": float(1 - p[s].mean()) if nn else None,
                      "too_few": nn < 30}
            if nn >= 30:
                r[grp]["excess"] = r[grp]["false_mastery"] - r[grp]["expected"]
                r[grp]["excess_ci"] = learner_boot(users[s], lambda ix, ys=y[s], ps=p[s]: float((ps[ix] - ys[ix]).mean()))
        if r["slow"]["claims"] >= 30 and r["fast"]["claims"] >= 30:
            r["slow_minus_fast"] = r["slow"]["false_mastery"] - r["fast"]["false_mastery"]
        out[name] = r
    return out


def verdict(res):
    """The pre-stated rule (README.md, 'Usable baseline')."""
    M = res["models"]
    if "E3" not in M:
        return {"verdict": "INCOMPLETE: estimator jobs missing"}
    e3, blr, irt = M["E3"], M["Best-LR"], M["IRT"]
    b1 = e3["auc"] >= blr["auc"] - 0.02
    b2 = e3["ece"] <= 0.02 and 0.9 <= e3["cal_slope"] <= 1.1
    b3 = e3["auc"] > irt["auc"]
    rt = res["retention"]["E3"]
    r1 = all(abs(b["resid"]) <= 0.03 for b in rt["bins"])
    r2 = rt["slope_ci"][0] <= 0 <= rt["slope_ci"][1]
    r3 = rt["brier"] <= res["retention"]["Best-LR"]["brier"]
    fm = res["false_mastery"].get("E3", {})
    f_all = fm.get("all", {})
    f1 = (not f_all.get("too_few", True)) and f_all["excess"] <= 0.05
    f2 = all((not fm.get(g, {}).get("too_few", True)) and fm[g]["excess"] <= 0.05 for g in ("slow", "fast"))
    failed = [k for k, v in {"B1 AUC within .02 of Best-LR": b1, "B2 calibrated (ECE <= .02, slope .9-1.1)": b2,
                             "B3 beats IRT": b3}.items() if not v]
    usable = b1 and b2 and b3
    return {"verdict": "USABLE BASELINE" if usable else "NOT A USABLE BASELINE: " + "; ".join(failed),
            "B1": b1, "B2": b2, "B3": b3,
            "retention": {"R1 |obs - pred| <= .03 in every gap bin": r1, "R2 residual slope CI covers 0": r2,
                          "R3 gap-row Brier <= Best-LR's": r3,
                          "verdict": "PREDICTS SHORT-GAP RETENTION" if (r1 and r2 and r3) else "DOES NOT PREDICT SHORT-GAP RETENTION"},
            "false_mastery": {"F1 excess <= .05 overall": f1, "F2 excess <= .05 in slow and in fast": f2,
                              "verdict": "FALSE MASTERY WITHIN TOLERANCE" if (f1 and f2) else "FALSE MASTERY OUT OF TOLERANCE OR TOO FEW"}}


def counts():
    """Counts only: rows, learners, gap rows by bin (positivity). Reads no outcome column into any statistic."""
    df = load()
    gap = df.gap_days.values
    c = {"rows": len(df), "learners": int(df.user_id.nunique()), "items": int(df.item_id.nunique()),
         "skills_raw": int(df.kc.nunique()), "mc_rows": int(df.mc.sum()), "scaffold_rows": int((df.original == 0).sum()),
         "help_rows": {str(h): int((df.help == h).sum()) for h in (0, 1, 2)},
         "gap_rows_1_28": int(((gap >= GAP_LO) & (gap <= GAP_HI)).sum()),
         "gap_bins": {f"{lo}-{round(hi)}": int(((gap >= lo) & (gap < hi)).sum()) for lo, hi in GAP_BINS},
         "learners_with_gap_rows": int(df.user_id[(gap >= GAP_LO) & (gap <= GAP_HI)].nunique()),
         "first_answers_on_skill": int(np.isnan(gap).sum())}
    OUT.mkdir(exist_ok=True)
    (OUT / "counts.json").write_text(json.dumps(c, indent=1))
    print(json.dumps(c, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--job")
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    JOBS.mkdir(parents=True, exist_ok=True)
    if a.counts:
        return counts()
    if a.analyse:
        return analyse()
    name = a.job.replace(":", "-")
    if a.job.startswith("est:"):
        _, v, f = a.job.split(":")
        name = f"est-{v}-f{f}"
    done = JOBS / f"{name}.json"
    if done.exists():
        log("skip, done", name)
        return
    t0 = time.time()
    if a.job == "baselines":
        r = job_baselines()
    elif a.job == "floor":
        r = job_floor()
    elif a.job.startswith("est:"):
        r = job_est(v, int(f))
    else:
        raise SystemExit(f"unknown job {a.job}")
    r["seconds"] = round(time.time() - t0)
    done.write_text(json.dumps(r, indent=1))
    log("done", name, r["seconds"], "s")


if __name__ == "__main__":
    main()
