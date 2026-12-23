"""
KT pipeline check: reproduce Gervet, Koedinger, Schneider & Mitchell (2020), JEDM 12(3), Table 7 (assistments17),
IRT 0.681 and Best-LR 0.714 next-answer AUC, with our own pipeline. Pre-flight check of the real-data harness (rig 3b
preparation, PLAYBOOK 5e). The rule (pass band, protocol, variants, prior) was committed before any model was fitted.

DATA: reads the `assist-longitudinal` corpus (ASSISTments Longitudinal / 2017 Data Mining Competition full release;
research use, no redistribution) from $ASSIST_LONG (data/data-sources.json). Outcomes (`correct`) are read: the
corpus is spent for P3 and this is a benchmark reproduction. Raw rows and per-row predictions stay in $KT_SCRATCH;
only per-fold AUCs and counts are written to out/.

Design (paper 4.2, Gervet's code where the paper is silent):
  - preprocessing = prepare_data.py (the repository's head when read, 5 Nov 2026) for assistments17: correct in {0,1}; drop null skill; drop
    learners with < 10 rows; Q-matrix from all remaining rows; drop_duplicates(user, startTime) keep first (primary
    variant only); stable sort by timestamp.
  - features = encode.py count branch. IRT `-i` (item one-hot; no learner term, it is never fitted under
    learner-level CV). Best-LR `-i -s -ic -sc -tc -w -a`: item one-hot, KC multi-hot, phi(prior attempts) and
    phi(prior wins) per KC of the current item, on the same item, and in total; phi(x) = log(1+x). No time windows.
  - 5-fold learner-level nested CV: C in {0.1, 1, 10} chosen by AUC on 20% of the training learners, refit on the
    whole training set; AUC over the pooled test predictions (the paper's estimand), plus per-fold AUCs.
Controls / smoke checks (same author, so smoke checks, not an independent floor):
  - encoder equivalence against a literal port of encode.py on 20 learners;
  - planted 1PL + KC-practice world on the real lengths and Q-matrix: IRT within .005 of the oracle item-only AUC,
    Best-LR - IRT > .01.
Failures that shaped it: the planted-world IRT clause failed as pre-stated (+0.013 vs oracle at gamma=0.3): sigma(-delta)
is not the item-only Bayes predictor once a KC practice term varies by item (INFERRED); kept as failed, not re-run.
Result (5 Nov 2026): IRT 0.679 vs 0.681, Best-LR 0.713 vs 0.714, both PASS (README.md).

Usage (one core; resumable: each (variant, fold, model, C) fit is cached in $KT_SCRATCH/cache):
    ASSIST_LONG=... python3 kt_check.py --smoke      # encoder equivalence + planted world
    ASSIST_LONG=... python3 kt_check.py              # both variants; writes out/auc.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).resolve().parent
SCRATCH = Path(os.environ.get("KT_SCRATCH", "/tmp/kt-pipeline-check"))
OUT = SCRATCH / "out"
CACHE = SCRATCH / "cache"
CS = (0.1, 1.0, 10.0)
PRINTED = {"IRT": 0.681, "Best-LR": 0.714}
BAND = 0.010
SEED = 0


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- preprocessing
def load(dedup: bool):
    path = os.environ.get("ASSIST_LONG")
    if not path or not Path(path).exists():
        sys.exit("set ASSIST_LONG to the assist-longitudinal full.csv (data/data_sources.py --fetch assist-longitudinal)")
    df = pd.read_csv(path, encoding="ISO-8859-1", usecols=["studentId", "problemId", "skill", "startTime", "correct"])
    counts = {"raw_rows": len(df), "raw_learners": int(df.studentId.nunique())}
    df = df.rename(columns={"startTime": "timestamp", "studentId": "user_id", "problemId": "item_id",
                            "skill": "skill_id"})
    df["timestamp"] = df["timestamp"] - df["timestamp"].min()
    df = df[df["correct"].isin([0, 1])].copy()
    df["correct"] = df["correct"].astype(np.int32)
    counts["after_correct01"] = len(df)
    df = df[~df["skill_id"].isnull()]
    counts["after_skill_notnull"] = len(df)
    df = df.groupby("user_id").filter(lambda x: len(x) >= 10)
    counts["after_min10"] = len(df)
    for c in ("user_id", "item_id", "skill_id"):
        df[c] = np.unique(df[c], return_inverse=True)[1]
    n_items, n_skills = df.item_id.nunique(), df.skill_id.nunique()
    Q = np.zeros((n_items, n_skills), dtype=np.int8)
    Q[df.item_id.values, df.skill_id.values] = 1
    if dedup:
        df = df.drop_duplicates(["user_id", "timestamp"])  # keep first in file order
    df["skill_id"] = np.unique(Q, axis=0, return_inverse=True)[1].ravel()[df.item_id.values]
    df["file_order"] = np.arange(len(df))
    df = df.sort_values(["user_id", "timestamp", "file_order"], kind="stable").reset_index(drop=True)
    counts.update(rows=len(df), learners=int(df.user_id.nunique()), items=int(n_items), skills=int(n_skills),
                  kc_combinations=int(df.skill_id.nunique()),
                  mean_kcs_per_item=round(float(Q.sum(1).mean()), 4),
                  median_rows_per_learner=float(df.groupby("user_id").size().median()),
                  correct_rate=None)  # not printed: not needed for the check
    counts.pop("correct_rate")
    return df[["user_id", "item_id", "timestamp", "correct", "skill_id"]], Q, counts


# ---------------------------------------------------------------- encoding (vectorised encode.py, count branch)
def encode(df, Q, best: bool):
    """Rows of df must be grouped by user and in time order within user. Returns csr X (no df columns)."""
    n = len(df)
    n_items, n_skills = Q.shape
    item = df.item_id.values
    y = df.correct.values.astype(np.float64)
    blocks = [sparse.csr_matrix((np.ones(n), (np.arange(n), item)), shape=(n, n_items))]
    if not best:
        return blocks[0].tocsr()
    # KC multi-hot and per-KC prior counts: explode rows over the item's KCs
    qi, qk = np.nonzero(Q)
    order = np.argsort(qi, kind="stable")
    qi, qk = qi[order], qk[order]
    starts = np.searchsorted(qi, np.arange(n_items))
    lens = np.bincount(qi, minlength=n_items)
    rep = lens[item]
    row = np.repeat(np.arange(n), rep)
    offs = np.arange(rep.sum()) - np.repeat(np.cumsum(rep) - rep, rep)
    kc = qk[np.repeat(starts[item], rep) + offs]
    ex = pd.DataFrame({"u": df.user_id.values[row], "k": kc, "y": y[row], "row": row})
    g = ex.groupby(["u", "k"], sort=False)
    prior_att = g.cumcount().values.astype(np.float64)
    prior_win = (g["y"].cumsum().values - ex.y.values)
    blocks.append(sparse.csr_matrix((np.ones(len(row)), (row, kc)), shape=(n, n_skills)))  # s
    gi = df.groupby(["user_id", "item_id"], sort=False)
    gu = df.groupby("user_id", sort=False)
    item_att = gi.cumcount().values.astype(np.float64)
    item_win = gi["correct"].cumsum().values - y
    tot_att = gu.cumcount().values.astype(np.float64)
    tot_win = gu["correct"].cumsum().values - y
    for per_kc, it, tot in ((prior_att, item_att, tot_att), (prior_win, item_win, tot_win)):  # a, then w
        m = sparse.csr_matrix((np.log1p(per_kc), (row, kc)), shape=(n, n_skills))
        extra = sparse.csr_matrix(np.column_stack([np.log1p(it), np.log1p(tot)]))
        blocks.append(sparse.hstack([m, extra]))
    return sparse.hstack(blocks).tocsr()


def encode_literal(df_user, Q):
    """Literal port of encode.py's count branch for one learner (features s, a, w with sc, ic, tc)."""
    n_skills = Q.shape[1]
    du = df_user[["user_id", "item_id", "timestamp", "correct", "skill_id"]].values
    n = du.shape[0]
    skills = Q[du[:, 1].astype(int)].astype(float)
    item_ids = du[:, 1].astype(int)
    labels = du[:, 3].reshape(-1, 1).astype(float)
    att = np.zeros((n, n_skills + 2))
    tmp = np.vstack((np.zeros(n_skills), skills))[:-1]
    att[:, :n_skills] = np.log1p(np.cumsum(tmp, 0) * skills)
    oh = np.eye(item_ids.max() + 1)[item_ids]
    tmp = np.vstack((np.zeros(oh.shape[1]), np.cumsum(oh, 0)))[:-1]
    att[:, -2] = np.log1p(tmp[np.arange(n), item_ids])
    att[:, -1] = np.log1p(np.arange(n))
    win = np.zeros((n, n_skills + 2))
    tmp = np.vstack((np.zeros(n_skills), skills))[:-1]
    corrects = np.hstack((np.array(0), du[:, 3])).reshape(-1, 1)[:-1]
    win[:, :n_skills] = np.log1p(np.cumsum(tmp * corrects, 0) * skills)
    tmp = np.vstack((np.zeros(oh.shape[1]), np.cumsum(oh * labels, 0)))[:-1]
    win[:, -2] = np.log1p(tmp[np.arange(n), item_ids])
    win[:, -1] = np.log1p(np.concatenate((np.zeros(1), np.cumsum(du[:, 3])[:-1])))
    return np.hstack([skills, att, win])


# ---------------------------------------------------------------- CV
def folds(users):
    rng = np.random.default_rng(SEED)
    u = rng.permutation(users)
    return np.array_split(u, 5)


def fit_predict(Xtr, ytr, Xte, C):
    m = LogisticRegression(solver="lbfgs", max_iter=1000, C=C)
    m.fit(Xtr, ytr)
    return m.predict_proba(Xte)[:, 1], int(m.n_iter_[0])


def run_variant(name, dedup):
    df, Q, counts = load(dedup)
    log(name, counts)
    users = df.user_id.values
    y = df.correct.values
    groups = folds(np.unique(users))
    res = {"counts": counts, "models": {}}
    for model, best in (("IRT", False), ("Best-LR", True)):
        X = encode(df, Q, best)
        log(name, model, "X", X.shape, X.nnz)
        pooled_pred = np.zeros(len(df))
        fold_rows = []
        for f, test_users in enumerate(groups):
            key = CACHE / f"{name}-{model}-f{f}.json"
            pred_file = CACHE / f"{name}-{model}-f{f}.npy"
            te = np.isin(users, test_users)
            if key.exists() and pred_file.exists():
                rec = json.loads(key.read_text())
                pooled_pred[te] = np.load(pred_file)
                fold_rows.append(rec)
                log(name, model, f, "cached", rec["auc"])
                continue
            tr_users = np.setdiff1d(np.unique(users), test_users)
            rng = np.random.default_rng(SEED + 100 + f)
            val_users = rng.choice(tr_users, size=int(round(0.2 * len(tr_users))), replace=False)
            tr = ~te
            va = np.isin(users, val_users)
            inner = tr & ~va
            sel = {}
            for C in CS:
                p, it = fit_predict(X[inner], y[inner], X[va], C)
                sel[str(C)] = {"val_auc": float(roc_auc_score(y[va], p)), "n_iter": it}
                log(name, model, f, "inner C", C, sel[str(C)])
            C_best = max(CS, key=lambda c: sel[str(c)]["val_auc"])
            test_by_C = {}
            for C in CS:  # refit on whole training set; test AUC at every C reported, the chosen one judged
                p, it = fit_predict(X[tr], y[tr], X[te], C)
                test_by_C[str(C)] = float(roc_auc_score(y[te], p))
                if C == C_best:
                    pbest = p
            rec = {"fold": f, "n_test_learners": int(len(test_users)), "n_test_rows": int(te.sum()),
                   "C": C_best, "auc": test_by_C[str(C_best)], "test_auc_by_C": test_by_C, "inner": sel}
            np.save(pred_file, pbest)
            key.write_text(json.dumps(rec))
            pooled_pred[te] = pbest
            fold_rows.append(rec)
            log(name, model, f, "test", rec["auc"], "C", C_best)
        aucs = np.array([r["auc"] for r in fold_rows])
        pooled = float(roc_auc_score(y, pooled_pred))
        res["models"][model] = {"pooled_auc": pooled, "fold_mean_auc": float(aucs.mean()),
                                "fold_sd_auc": float(aucs.std(ddof=1)), "folds": fold_rows}
        del X
    return res


def verdicts(res):
    v = {}
    for m, p in PRINTED.items():
        r = res["models"][m]
        v[m] = {"printed": p, "band": [round(p - BAND, 3), round(p + BAND, 3)],
                "pooled": r["pooled_auc"], "pooled_minus_printed": r["pooled_auc"] - p,
                "verdict": "PASS" if abs(r["pooled_auc"] - p) <= BAND else "MISS",
                "fold_mean": r["fold_mean_auc"],
                "fold_mean_verdict": "PASS" if abs(r["fold_mean_auc"] - p) <= BAND else "MISS"}
    d = res["models"]["Best-LR"]["pooled_auc"] - res["models"]["IRT"]["pooled_auc"]
    v["direction"] = {"best_minus_irt": d, "printed": 0.714 - 0.681, "verdict": "PASS" if d > 0 else "MISS"}
    return v


# ---------------------------------------------------------------- smoke checks
def smoke():
    df, Q, counts = load(True)
    out = {"counts": counts}
    # 1. encoder equivalence
    X = encode(df, Q, True).tocsr()
    n_items = Q.shape[0]
    rng = np.random.default_rng(1)
    users = rng.choice(df.user_id.unique(), 20, replace=False)
    maxdiff = 0.0
    for u in users:
        idx = np.nonzero(df.user_id.values == u)[0]
        mine = X[idx][:, n_items:].toarray()
        lit = encode_literal(df.iloc[idx], Q)
        maxdiff = max(maxdiff, float(np.abs(mine - lit).max()))
        assert (X[idx][:, :n_items].toarray().argmax(1) == df.item_id.values[idx]).all()
    out["encoder_max_abs_diff_20_learners"] = maxdiff
    out["encoder_equivalent"] = maxdiff < 1e-9
    log("encoder max diff", maxdiff)
    # 2. planted world on the real lengths and Q-matrix
    lengths = df.groupby("user_id").size().values
    worlds = {}
    for gamma in (0.3, 0.0):
        r = np.random.default_rng(7)
        alpha = r.normal(0, 1, len(lengths))
        delta = r.normal(0, 1, n_items)
        rows = []
        for u, L in enumerate(lengths):
            rows.append(np.column_stack([np.full(L, u), r.integers(0, n_items, L), np.arange(L)]))
        sim = pd.DataFrame(np.vstack(rows), columns=["user_id", "item_id", "timestamp"])
        # planted KC practice: logit += gamma * mean over the item's KCs of log(1 + prior attempts on that KC)
        qi, qk = np.nonzero(Q)
        tmp = pd.DataFrame({"item_id": qi, "k": qk}).merge(sim.reset_index(), on="item_id")
        tmp = tmp.sort_values(["user_id", "timestamp", "k"], kind="stable")
        tmp["prior"] = tmp.groupby(["user_id", "k"]).cumcount()
        tmp["lp"] = np.log1p(tmp["prior"].values)
        prac = tmp.groupby("index")["lp"].mean().reindex(sim.index).values
        logit = alpha[sim.user_id.values] - delta[sim.item_id.values] + gamma * prac
        sim["correct"] = (r.random(len(sim)) < 1 / (1 + np.exp(-logit))).astype(np.int32)
        sim["skill_id"] = 0
        y = sim.correct.values
        oracle_item = float(roc_auc_score(y, -delta[sim.item_id.values]))
        users = sim.user_id.values
        groups = folds(np.unique(users))
        res = {}
        for model, best in (("IRT", False), ("Best-LR", True)):
            Xs = encode(sim, Q, best)
            pred = np.zeros(len(sim))
            for test_users in groups:
                te = np.isin(users, test_users)
                pred[te], _ = fit_predict(Xs[~te], y[~te], Xs[te], 1.0)
            res[model] = float(roc_auc_score(y, pred))
        worlds[f"gamma={gamma}"] = {"oracle_item_auc": oracle_item, **res,
                                    "irt_minus_oracle": res["IRT"] - oracle_item,
                                    "best_minus_irt": res["Best-LR"] - res["IRT"]}
        log("planted", gamma, worlds[f"gamma={gamma}"])
    out["planted"] = worlds
    w = worlds["gamma=0.3"]
    out["planted_pass"] = abs(w["irt_minus_oracle"]) < 0.005 and w["best_minus_irt"] > 0.01
    out["note"] = ("smoke checks written and scored by the same agent; gamma=0 world reported, not a null "
                   "(prior-correct counts stand in for the unfitted ability)")
    (OUT / "smoke.json").write_text(json.dumps(out, indent=1))
    log("smoke", out["encoder_equivalent"], out["planted_pass"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--variant", choices=["dedup", "nodedup", "both"], default="both")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    if a.smoke:
        return smoke()
    result_path = OUT / "auc.json"
    result = json.loads(result_path.read_text()) if result_path.exists() else {}
    result.update({"source": "Gervet et al. 2020 JEDM 12(3) Table 7, assistments17", "printed": PRINTED,
                   "band": BAND, "estimand": "AUC over pooled test predictions of 5 learner-level folds",
                   "rule": "README.md (committed before any fit)"})
    for name, dedup in (("dedup", True), ("nodedup", False)):
        if a.variant not in (name, "both"):
            continue
        res = run_variant(name, dedup)
        res["verdicts"] = verdicts(res)
        res["judged"] = name == "dedup"
        result[name] = res
        result_path.write_text(json.dumps(result, indent=1))
        log(name, json.dumps(res["verdicts"]))


if __name__ == "__main__":
    main()
