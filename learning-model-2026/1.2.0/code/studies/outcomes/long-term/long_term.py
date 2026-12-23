"""
Which model of the learner's state, read at the end of practice, best predicts one later outcome, on ASSISTments
Longitudinal? LearnerSim's mechanism record cites the answer for the calibrated engine (worst of the state models tried).

THIS IS A CUT-DOWN COPY of one study's script. It computes that order for one of the study's outcomes and nothing else. The
other outcomes, the comparisons with other predictors, the study's checks and its registration were removed; the study
itself is not published. The order is an association in observational records, not an effect.

DATA. ASSISTments Longitudinal ($ASSIST_LONG): first attempts on original problems with a skill, and the column Enrolled as
the provider released it. No demographic column is read. The data may not be redistributed; only aggregates are written.
STATES, each fitted without the evaluated fold's learners and read after a learner's last answer: ENG the calibrated engine;
C2 a coupled Gaussian state; G its general level alone; S3 a skill-local state with a static general level; S3G that level.
SCORE. The Brier skill score of a logistic regression on the state, over five learner folds, against the base rate, with
learner-bootstrap intervals.

NEEDS the code of the program's release learning-graph-budget-2026 (version 1.0.1,
https://doi.org/10.5281/zenodo.23488368): set LGB_CODE to its code/ folder.

    python3 long_term.py           # out/order.json
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("LGB_CODE", HERE.parents[2]))
for p_ in (ROOT, ROOT / "studies/end-to-end/xes3g5m-build", *(ROOT / "studies/measurement" / x for x in (
        "engine-calibration", "graph-state", "state-timescales", "grey-box"))):
    sys.path.insert(0, str(p_))
import calibrate as C  # noqa: E402
import engine as E  # noqa: E402
import gstate as S  # noqa: E402
import state_timescales as ST  # noqa: E402
import tstate as T  # noqa: E402
import gbox as GB  # noqa: E402
import grey_box as S3M  # noqa: E402

OUT = HERE / "out"
CSV = os.environ.get("ASSIST_LONG", "")
USE = ["studentId", "skill", "problemId", "problemType", "startTime", "action_num", "correct", "original", "Enrolled"]
STATES = ("ENG", "C2", "G", "S3", "S3G")
MC_TYPES = {"radioquestion", "interfaceradioquestion1", "popupmenuquestion"}
RANK = 2
FOLDS = 5
BOOT = 1000
SEED = 20261002
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:.0f}s]", *a, flush=True)


def fold_of(uid) -> int:
    return int(hashlib.sha256(str(uid).encode()).hexdigest()[:8], 16) % FOLDS


class World:
    """Responses as a calibrate.Data, and the outcome for each learner."""

    def __init__(self, data, y):
        self.data, self.y = data, y
        self.K = int(data.df.k.max()) + 1
        self.fold = np.array([fold_of(u) for u in data.uid])


def load_real() -> World:
    d = pd.read_csv(CSV, usecols=USE, low_memory=False)
    per = d.drop_duplicates("studentId").set_index("studentId")
    d = d[(d.original == 1) & (d.skill != "noskill")]
    d = d.sort_values(["studentId", "startTime", "action_num"], kind="stable").drop_duplicates(["studentId", "problemId"])
    assert set(np.unique(d.correct)) <= {0, 1}
    li, uids = pd.factorize(d.studentId, sort=True)
    ii, pids = pd.factorize(d.problemId, sort=True)
    kk, _ = pd.factorize(d.skill, sort=True)
    pt = d.drop_duplicates("problemId").set_index("problemId").problemType.reindex(pids)
    is_mc = pt.isin(MC_TYPES).to_numpy()
    group = pd.factorize(pt)[0]
    data = C.Data(li, ii, kk, d.correct.to_numpy(float), d.startTime.to_numpy(float), np.arange(len(d)), is_mc,
                  np.where(is_mc, 4, 0), group, np.asarray(uids))
    return World(data, per.reindex(uids).Enrolled.to_numpy(float))


def probe_data(data, K):
    """data plus three rounds of probe attempts per learner (every skill, dummy item I, at the learner's
    last response time, after every real attempt)."""
    df = data.df
    nl = len(data.uid)
    tlast = df.groupby("l").t.max().reindex(np.arange(nl)).to_numpy()
    L_ = np.repeat(np.arange(nl), 3 * K)
    k_ = np.tile(np.arange(K), 3 * nl)
    rnd = np.tile(np.repeat([0, 1, 2], K), nl)
    o0 = int(df.o.max()) + 1
    order = o0 + np.arange(len(L_))
    I = data.I
    pdat = C.Data(np.r_[df.l.to_numpy(), L_], np.r_[df.i.to_numpy(), np.full(len(L_), I)], np.r_[df.k.to_numpy(), k_],
                  np.r_[df.y.to_numpy(), np.zeros(len(L_))], np.r_[df.t.to_numpy(), tlast[L_]], np.r_[df.o.to_numpy(), order],
                  np.r_[data.is_mc, False], np.r_[data.m, 0], np.r_[data.group, 0], data.uid)
    at = S.Attempts(pdat, np.ones(len(pdat.df), bool))
    is_probe = at.i == I
    po = at.o - o0
    rd = np.where(is_probe, rnd[np.clip(po, 0, len(rnd) - 1)], -1)
    return pdat, at, rd, tlast


def ext_items(items):
    a, b, c, d, beta = items
    return (np.r_[a, 1e-6], np.r_[b, 0.0], np.r_[c, 0.0], np.r_[d, 1.0], beta)


def fit_s3(data, K):
    """grey_box.base_fit's rank-1 prior and items (the M1 base), without its C0 and rank-0 parts."""
    train = data.rows("train")
    asy = C.fit_asymptotes(data, train)
    at_tr = S.Attempts(data, train)
    a, b, th, beta = S.static_items(at_tr, asy["c"], asy["d"], data.group, data.I, log=lambda *x: None)
    items1 = (a, b, asy["c"], asy["d"], beta)
    cl = S.cells(at_tr, th, a, b, asy["c"], asy["d"], K, beta)
    pr1, _ = S.fit_dense(cl, 1)
    del cl
    it1 = S3M.refit_grey(at_tr, pr1, items1, K, data.group, data.I)
    return {"s3_pr1": pr1, "s3_it1": it1}


def end_states(w: World, fit, at, rd, tlast):
    data, K = w.data, w.K
    nl = len(data.uid)
    l_, k_ = at.l, np.where(at.M[:, 0], at.S[:, 0], 0)
    r1, r2, r3 = rd == 0, rd == 1, rd == 2
    out = {}
    # ENG: stored Beta before the first probe round, decayed by the engine's curve to the last response
    c0 = fit["c0"]
    prm = c0.replace(a=np.r_[c0.a, 1.0], b=np.r_[c0.b, 0.0], c=np.r_[c0.c, 0.0], d=np.r_[c0.d, 1.0])
    rb = S.run_beta(at, prm, K, record=True)
    A0, B0 = np.full((nl, K), E.PRIOR), np.full((nl, K), E.PRIOR)
    A0[l_[r1], k_[r1]], B0[l_[r1], k_[r1]] = rb["alpha"][r1], rb["beta"][r1]
    df = data.df
    last = df.groupby(["l", "k"]).t.max()
    Tk = np.full((nl, K), np.nan)
    Tk[last.index.get_level_values(0), last.index.get_level_values(1)] = last.to_numpy()
    dt = np.nan_to_num(tlast[:, None] - Tk, nan=0.0)
    A1, B1 = E.decay(A0, B0, dt, c0.v, c0.dd, c0.toward)
    p = np.clip(A1 / (A1 + B1), 1e-6, 1 - 1e-6)
    out["ENG"] = np.log(p / (1 - p))
    # C2: posterior means at the second round (every skill decayed to the last response by round one)
    g2 = S.run_gauss(at, fit["pr2"], ext_items(fit["it2"]), K)
    M2 = np.zeros((nl, K))
    M2[l_[r2], k_[r2]] = g2["m"][r2]
    M3 = np.zeros((nl, K))
    M3[l_[r3], k_[r3]] = g2["m"][r3]
    out["C2"] = M2
    # G: the general factor before the first round-two probe
    jg = T.run_joint(at, fit["prg"], ext_items(fit["itg"]), K, record_g=True)
    first2 = np.zeros(nl, int)
    idx2 = np.nonzero(r2)[0]
    first2[l_[idx2[::-1]]] = idx2[::-1]
    out["G"] = jg["g"][first2][:, None]
    # round three repeats round two after the decay is applied, so any change is information a probe added
    # S3's model: grey_box's M1, run_grey with moment matching and read-decay, its own items
    o3 = GB.run_grey(at, fit["s3_pr1"], ext_items(fit["s3_it1"]), K, record=True)
    S2m = np.zeros((nl, K))
    S2m[l_[r2], k_[r2]] = o3["m"][r2]
    S3m = np.zeros((nl, K))
    S3m[l_[r3], k_[r3]] = o3["m"][r3]
    out["S3"] = S2m
    out["S3G"] = o3["g"][first2][:, None]
    out["_probe_check"] = {"max_abs_round3_minus_round2": float(max(np.abs(M3 - M2).max(), np.abs(S3m - S2m).max()))}
    return out


def fit_predict(Xtr, ytr, Xte, seed):
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GridSearchCV, StratifiedKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    est = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    grid = {"logisticregression__C": np.logspace(-4, 3, 15)}
    cv = StratifiedKFold(5, shuffle=True, random_state=seed)
    gs = GridSearchCV(est, grid, cv=cv, scoring="neg_log_loss")
    gs.fit(Xtr, ytr)
    return gs.predict_proba(Xte)[:, 1]


def _ci(x):
    return {"est": float(x[0]), "lo": float(np.nanpercentile(x[1:], 2.5)), "hi": float(np.nanpercentile(x[1:], 97.5))}


def cross_fit(w):
    """Both stages fitted without the evaluated fold: each state's out-of-fold prediction, and the base rate's."""
    data, nl = w.data, len(w.data.uid)
    _, at, rd, tlast = probe_data(data, w.K)
    preds, nullp = {m: np.full(nl, np.nan) for m in STATES}, np.full(nl, np.nan)
    for f in range(FOLDS):
        hold = w.fold == f
        data.test_l = hold
        fit = ST._fit_base(ST.Corpus(f"fold {f}", data, rank=RANK, synthetic=True))
        fit.update(fit_s3(data, w.K))
        F = end_states(w, fit, at, rd, tlast)
        assert F.pop("_probe_check")["max_abs_round3_minus_round2"] < 1e-4
        ok = np.isfinite(w.y)
        tr, te = ok & ~hold, ok & hold
        nullp[te] = w.y[tr].mean()
        for m in STATES:
            preds[m][te] = fit_predict(F[m][tr], w.y[tr], F[m][te], SEED + f)
        log(f"fold {f} done")
    return preds, nullp


def scores(w, preds, nullp):
    rng = np.random.default_rng(SEED + 7)
    idx = np.nonzero(np.isfinite(w.y))[0]
    n, y, nv = len(idx), w.y[idx], nullp[idx]
    out = {m: [] for m in STATES}
    for dr in [np.arange(n)] + [rng.integers(0, n, n) for _ in range(BOOT)]:
        sse0 = ((y[dr] - nv[dr]) ** 2).sum()
        for m in STATES:
            out[m].append(1 - ((y[dr] - preds[m][idx][dr]) ** 2).sum() / sse0)
    return {m: _ci(np.asarray(v)) for m, v in out.items()}


def main():
    w = load_real()
    sc = scores(w, *cross_fit(w))
    order = sorted(STATES, key=lambda m: -sc[m]["est"])
    OUT.mkdir(exist_ok=True)
    (OUT / "order.json").write_text(json.dumps({"brier_skill": sc, "best_to_worst": order}, indent=1) + "\n")
    log("best to worst:", order)


if __name__ == "__main__":
    main()
