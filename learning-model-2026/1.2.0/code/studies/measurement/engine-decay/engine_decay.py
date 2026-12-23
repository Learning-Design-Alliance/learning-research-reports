"""
Does forecasting need the engine's decay? The forecast half of the engine-decay study, which LearnerSim's mechanism record
cites for the decay of evidence ("DECAY IS RIGHT for forecasting").

THIS IS A CUT-DOWN COPY. The study also asked what the decay does to a second use of the engine's state; that half, its
arms, its data columns and its results are not published and were removed, with every reference to them. What is kept: the
engine as shipped and the two arms that take the decay away and change nothing else, the two forecast criteria, their
rules, and the simulated check of the instrument. The functions are the study's own; the fitting, fold and loading
functions were shortened to what these arms use.

DATA (none may be redistributed; aggregates only are written):
  long    ASSISTments Longitudinal ($ASSIST_LONG), five learner folds
  assist  ASSISTments 2012-13, xes  XES3G5M, eedi  Eedi (NeurIPS 2020): one learner split each, sampled by a hash

ARMS. Each replays the same update and item model and has its own item a, b:
  E0  as shipped: the stored Beta decays toward the prior between a skill's practices
  E1  no decay
  E3  the mean is kept and only the evidence mass decays
CRITERIA, held-out learners, as gains over E0 with learner-bootstrap intervals:
  (a) next answer: KEEP when the log-loss gain's lower bound > -TOL_A and calibration is not worse (ECE_MARGIN)
  (b) a skill last practised 30 days or more before, the state carried over the gap by the arm's own rule: KEEP when the
      log-loss gain's lower bound > -TOL_B and interval calibration is not worse (CE_MARGIN)
VERDICT over the four corpora: NO-MEAN-DECAY OK when E1 or E3 is KEEP on both everywhere, MEAN DECAY NEEDED otherwise.
CHECK on simulated answers: FORGET worlds must read MEAN DECAY NEEDED and STATIC worlds NO-MEAN-DECAY OK.

NEEDS the code of the program's release learning-graph-budget-2026 (version 1.0.1,
https://doi.org/10.5281/zenodo.23488368): set LGB_CODE to its code/ folder.

    python3 engine_decay.py floor                     # needs $ASSIST_LONG, for the learners' answer counts
    python3 engine_decay.py long | assist | xes | eedi
    python3 engine_decay.py summary
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("LGB_CODE", HERE.parents[2]))
for p_ in (ROOT, ROOT / "studies/end-to-end/xes3g5m-build", *(ROOT / "studies/measurement" / x for x in (
        "engine-calibration", "graph-state", "state-timescales", "filter-recheck", "grey-box"))):
    sys.path.insert(0, str(p_))
import calibrate as C  # noqa: E402
import engine as E  # noqa: E402
import gstate as S  # noqa: E402
import state_timescales as ST  # noqa: E402
import coupling as CP  # noqa: E402

OUT = HERE / "out"
CSV = os.environ.get("ASSIST_LONG", "")
USE = ["studentId", "skill", "problemId", "problemType", "startTime", "action_num", "correct", "original"]
MC_TYPES = {"radioquestion", "interfaceradioquestion1", "popupmenuquestion"}
FOLDS = 5
SEED = 20261003
BOOT_AB = 200
TOL_A, TOL_B = 0.001, 0.005
ECE_MARGIN, CE_MARGIN = 0.005, 0.02
LEVELS = (0.5, 0.8, 0.95)
H30 = 30 * S.DAY
WIN = CP.WIN
UPDATE_ARMS = ("E0", "E1", "E3")
AB_NAMES = UPDATE_ARMS + tuple(f"{a}|shared" for a in UPDATE_ARMS[1:])     # |shared: E0's a, b (sensitivity)
T0 = time.time()


def fold_of(uid) -> int:
    return int(hashlib.sha256(str(uid).encode()).hexdigest()[:8], 16) % FOLDS


def load_long():
    """First attempts on original problems with a skill. No outcome or demographic column is read."""
    d = pd.read_csv(CSV, usecols=USE, low_memory=False)
    d = d[(d.original == 1) & (d.skill != "noskill")]
    d = d.sort_values(["studentId", "startTime", "action_num"], kind="stable").drop_duplicates(["studentId", "problemId"])
    assert set(np.unique(d.correct)) <= {0, 1}
    li, uids = pd.factorize(d.studentId, sort=True)
    ii, pids = pd.factorize(d.problemId, sort=True)
    kk, skills = pd.factorize(d.skill, sort=True)
    pt = d.drop_duplicates("problemId").set_index("problemId").problemType.reindex(pids)
    is_mc = pt.isin(MC_TYPES).to_numpy()
    group = pd.factorize(pt)[0]
    data = C.Data(li, ii, kk, d.correct.to_numpy(float), d.startTime.to_numpy(float), np.arange(len(d)), is_mc,
                  np.where(is_mc, 4, 0), group, np.asarray(uids))
    return data, int(data.df.k.max()) + 1, np.array([fold_of(u) for u in uids])


def log(*a):
    gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
    print(f"[{time.time() - T0:7.0f}s {gb:4.1f}GB]", *a, flush=True)


def jdump(x):
    return json.dumps(x, indent=1, default=float) + "\n"


def arm_cfg(name, fit=None):
    cfg = {"E0": dict(start="j", decay="target", target="j", v=E.V0, dd=E.D0),
           "E1": dict(start="j", decay="none", v=0.0, dd=E.D0),
           "E3": dict(start="j", decay="mass", v=E.V0, dd=E.D0)}[name]
    cfg["n0"] = np.nan
    return cfg


def retention(dt, v, dd):
    dt = np.nan_to_num(dt, nan=0.0)
    if v <= 0:
        return np.ones_like(dt)
    return np.where(dt > 0, (1.0 + v * np.maximum(dt, 0) / E.DAY) ** (-dd), 1.0)


def decay_state(A, B, dt, cfg, Pt):
    """The arm's decay of a stored Beta over dt seconds. Pt: the A1 target p0 (used by target 'a1')."""
    if cfg["decay"] == "none":
        return A, B
    r = retention(dt, cfg["v"], cfg["dd"])
    if cfg["decay"] == "target":
        if cfg["target"] == "j":
            At, Bt = E.PRIOR, E.PRIOR
        else:
            At, Bt = cfg["n0"] * Pt, cfg["n0"] * (1 - Pt)
        return np.maximum(1e-9, r * A + (1 - r) * At), np.maximum(1e-9, r * B + (1 - r) * Bt)
    ns = 2 * E.PRIOR if cfg["start"] == "j" else cfg["n0"]
    n = A + B
    n2 = np.where(n > ns, ns + r * (n - ns), n)
    m = A / n
    return np.maximum(1e-9, m * n2), np.maximum(1e-9, (1 - m) * n2)


def run_arm(at: S.Attempts, prm: E.Params, K: int, cfg, P0=None, record=False):
    """The engine's update (gstate.run_beta without propagation) with the arm's start Beta, lazy decay
    and target. P0 (n, smax): the A1 p0 of each attempt's skill slots, frozen at the pair's first attempt
    (state_timescales.first_touch_P0). Returns P per attempt; with record, the stored Beta of every slot
    before the attempt (rA, rB), each slot's target p0 (rP), and the final A, B, T, Pt per (learner,
    skill)."""
    nl = at.nl
    A = np.full((nl, K), np.nan)
    B = np.full((nl, K), np.nan)
    Tm = np.full((nl, K), np.nan)
    Pt = np.full((nl, K), np.nan)
    P_out = np.empty(at.n)
    if record:
        rA, rB, rP = (np.full(at.S.shape, np.nan) for _ in range(3))
    a_i, b_i, c_i, d_i = prm.a[at.i], prm.b[at.i], prm.c[at.i], prm.d[at.i]
    watt = E.LAMBDA ** np.maximum(0, at.att - 1)
    n0 = cfg["n0"]
    for idx in at.steps:
        l = at.l[idx]
        Sk, M = at.S[idx], at.M[idx]
        Sc = np.where(M, Sk, 0)
        L2 = np.broadcast_to(l[:, None], Sk.shape)
        new = M & np.isnan(Tm[L2, Sc])
        p0 = np.where(M, 0.5 if P0 is None else P0[idx], 0.5)
        if new.any():
            rr, cc = np.nonzero(new)
            lv, kv = l[rr], Sk[rr, cc]
            pv = p0[rr, cc]
            Pt[lv, kv] = pv
            if cfg["start"] == "j":
                A[lv, kv], B[lv, kv] = E.PRIOR, E.PRIOR
            else:
                A[lv, kv], B[lv, kv] = n0 * pv, n0 * (1 - pv)
        a0, b0 = A[L2, Sc], B[L2, Sc]
        a0, b0 = np.where(M, a0, E.PRIOR), np.where(M, b0, E.PRIOR)
        ai, bi, ci, di = (x[idx][:, None] for x in (a_i, b_i, c_i, d_i))
        _, Lk, Pp, info = E.item_model(a0, b0, ai, bi, ci, di, prm.mode)
        Mass = E.K * watt[idx][:, None] * (E.MASS_FLOOR + info)
        y = at.y[idx][:, None]
        if prm.mode == "raw":
            s_ = np.broadcast_to(y, Pp.shape)
        else:
            s_ = np.where(y == 1, di * Lk / np.maximum(Pp, E.EPS), (1 - di) * Lk / np.maximum(1 - Pp, E.EPS))
        s_ = np.clip(s_, 0.0, 1.0)
        da, db = Mass * s_, Mass * (1 - s_)
        tot = da + db
        sc = np.where(tot > E.MAX_EVIDENCE_MASS, E.MAX_EVIDENCE_MASS / np.maximum(tot, E.EPS), 1.0)
        da, db = da * sc, db * sc
        P_out[idx] = (Pp * M).sum(1) / at.nS[idx]
        if record:
            rA[idx], rB[idx] = np.where(M, a0, np.nan), np.where(M, b0, np.nan)
            rP[idx] = np.where(M, Pt[L2, Sc], np.nan)
        t = at.t[idx]
        for j in range(Sk.shape[1]):
            v_ = M[:, j]
            if not v_.any():
                continue
            lv, kv, tv = l[v_], Sk[v_, j], t[v_]
            dt = np.nan_to_num(tv - Tm[lv, kv], nan=0.0)
            a1, b1 = decay_state(A[lv, kv], B[lv, kv], dt, cfg, Pt[lv, kv])
            A[lv, kv] = np.maximum(1e-9, a1 + da[v_, j])
            B[lv, kv] = np.maximum(1e-9, b1 + db[v_, j])
            Tm[lv, kv] = tv
    out = {"P": P_out}
    if record:
        out.update(rA=rA, rB=rB, rP=rP, A=A, B=B, T=Tm, Pt=Pt)
    return out


def fit_ab_arm(at, prm: E.Params, K, cfg, P0, group, passes=2):
    """calibrate.fit_ab (step 3: a, b on the structure's own theta, two passes) with the arm's own replay."""
    cur = prm.replace(a=np.ones_like(prm.a), b=np.zeros_like(prm.b))
    rows, cols = np.nonzero(at.M)
    wt = 1.0 / at.nS[rows]
    it, y = at.i[rows], at.y[rows]
    w0 = None
    for _ in range(passes):
        o = run_arm(at, cur, K, cfg, P0, record=True)
        A_, B_ = o["rA"][rows, cols], o["rB"][rows, cols]
        p = np.clip(A_ / np.maximum(A_ + B_, E.EPS), E.EPS, 1 - E.EPS)
        th = np.log(p / (1 - p))
        b, a, ok, n, cent, w0 = C.fit_ab_once(th, it, y, wt, prm.c[it], prm.d[it], np.asarray(group), len(prm.a), w0)
        cur = cur.replace(a=a, b=b)
    return cur


def fit_split(data: C.Data, K):
    """From the training learners of data.test_l: E0's items (C0), then each arm's own a, b."""
    train = data.rows("train")
    asy = C.fit_asymptotes(data, train)
    base = E.engine_params(data.is_mc, data.m).replace(c=asy["c"], d=asy["d"], mode="know", eff="post")
    c0 = C.fit_ab(data.events(train), base, data.group).replace(name="E0")
    at_tr = S.Attempts(data, train)
    fit = {"K": K, "c0": c0, "items": {"E0": c0}}
    for arm in UPDATE_ARMS[1:]:
        fit["items"][arm] = fit_ab_arm(at_tr, c0, K, arm_cfg(arm), None, data.group).replace(name=arm)
    return fit


def h30_mask(at):
    return at.warm & (at.gap_min >= H30)


def h30_windows(at):
    """5 consecutive single-skill attempts on one skill, the first an h30 attempt."""
    single = np.nonzero(at.nS == 1)[0]
    l, k, r, gp = at.l[single], at.S[single, 0], at.R[single, 0], at.gap[single, 0]
    o = np.lexsort((r, k, l))
    single, l, k, r, gp = single[o], l[o], k[o], r[o], gp[o]
    n = len(single)
    start = np.nonzero((r > 0) & (gp >= H30))[0]
    start = start[start + WIN - 1 < n]
    ok = np.ones(len(start), bool)
    for j in range(1, WIN):
        q = start + j
        ok &= (l[q] == l[start]) & (k[q] == k[start]) & (r[q] == r[start] + j)
    start = start[ok]
    return single[start[:, None] + np.arange(WIN)[None]]


def carried(at, rec, cfg, prm):
    """(b): each slot's stored Beta carried over its gap by the arm's own decay; P per attempt and the
    carried (alpha, beta) of the first slot."""
    A2, B2 = decay_state(rec["rA"], rec["rB"], at.gap, cfg, rec["rP"])
    A2, B2 = np.where(at.M, A2, E.PRIOR), np.where(at.M, B2, E.PRIOR)
    ai, bi, ci, di = (x[at.i][:, None] for x in (prm.a, prm.b, prm.c, prm.d))
    _, _, Pp, _ = E.item_model(A2, B2, ai, bi, ci, di, prm.mode)
    return (Pp * at.M).sum(1) / at.nS, A2[:, 0], B2[:, 0]


class Cov:
    """Per-learner window sums: coverage at each level and the calibration error, as a val(w) for ST.Boot."""

    def __init__(self, u, wl, nl):
        self.den = np.bincount(wl, None, nl).astype(float)
        self.num = {q: np.bincount(wl, (np.abs(u - 0.5) <= q / 2).astype(float), nl) for q in LEVELS}

    def val(self, w):
        d = max(w @ self.den, 1e-12)
        cv = {f"cov_{q}": float(w @ self.num[q] / d) for q in LEVELS}
        cv["ce"] = float(np.mean([abs(cv[f"cov_{q}"] - q) for q in LEVELS]))
        return cv


def arm_preds(at, fit, K):
    """Every arm on `at` with its own a, b (and, as '<arm>|shared', with E0's): P, carried P, window inputs."""
    c0, out = fit["c0"], {}
    for arm in UPDATE_ARMS:
        cfg = arm_cfg(arm)
        for nm, prm in ((arm, fit["items"][arm]), (f"{arm}|shared", c0)):
            if nm == "E0|shared":
                continue
            o = run_arm(at, prm, K, cfg, None, record=True)
            Pb, Aw, Bw = carried(at, o, cfg, prm)
            out[nm] = {"P": o["P"], "Pb": Pb, "Aw": Aw, "Bw": Bw, "prm": prm}
    e0 = float(np.abs(out["E0"]["P"] - S.run_beta(at, c0, K)["P_own"]).max())
    assert e0 < 1e-9, e0
    return out


def window_pit(at, windows, o):
    """Randomised PIT of each window's count under the arm's carried Beta at the window start."""
    pr = o["prm"]
    return CP.pit(at, windows, "beta", (o["Aw"], o["Bw"]), (pr.a, pr.b, pr.c, pr.d, 0.0))


def eval_ab(at, P, Pb, windows, U, seed):
    """ST.Boot over (a), (b) and the window coverage. P, Pb: {arm: per-attempt P}; U: {arm: window PITs}."""
    nl, y, g = at.nl, at.y, at.l
    ev = ST.Boot(nl, seed)
    allm = np.ones(at.n, bool)
    h30 = h30_mask(at)
    wl = at.l[windows[:, 0]]
    for arm in P:
        ev.add(f"a|{arm}", ST.Mx(P[arm], y, g, nl, allm, full=True))
        ev.add(f"b|{arm}", ST.Mx(Pb[arm], y, g, nl, h30, full=True))
        ev.add(f"b-lazy|{arm}", ST.Mx(P[arm], y, g, nl, h30, full=True))
        ev.add(f"w|{arm}", Cov(U[arm], wl, nl))
    return ev, {"attempts": int(at.n), "learners": int(nl), "h30_attempts": int(h30.sum()), "windows": int(len(windows))}


def verdict_ab(ev, arms):
    res = {}
    for arm in arms:
        ga = ev.gain("a|E0", f"a|{arm}")
        de = ev.gain("a|E0", f"a|{arm}", "ece", -1)          # ECE(arm) - ECE(E0)
        gb = ev.gain("b|E0", f"b|{arm}")
        dc = ev.gain("w|E0", f"w|{arm}", "ce", -1)           # CE(arm) - CE(E0)
        keep_a = ga["lo"] > -TOL_A and not de["lo"] > ECE_MARGIN
        keep_b = gb["lo"] > -TOL_B and not dc["lo"] > CE_MARGIN
        res[arm] = {"a": "KEEP" if keep_a else "REJECT", "b": "KEEP" if keep_b else "REJECT",
                    "a_logloss_gain": ga, "a_ece_change": de, "a_auc_gain": ev.gain("a|E0", f"a|{arm}", "auc", -1),
                    "b_logloss_gain": gb, "b_auc_gain": ev.gain("b|E0", f"b|{arm}", "auc", -1), "b_ce_change": dc,
                    "b_lazy_logloss_gain": ev.gain("b-lazy|E0", f"b-lazy|{arm}"),
                    "b_coverage": {q: ev.pt[f"w|{arm}"][f"cov_{q}"] for q in LEVELS}, "b_ce": ev.pt[f"w|{arm}"]["ce"],
                    "a_point": ev.pt[f"a|{arm}"], "b_point": ev.pt[f"b|{arm}"]}
    return res


def run_folds(data: C.Data, K, fold):
    """Five learner folds; the predictions are pooled out of fold."""
    at = S.Attempts(data, np.ones(len(data.df), bool))
    win = h30_windows(at)
    whold = fold[at.l[win[:, 0]]]
    P = {a: np.full(at.n, np.nan) for a in AB_NAMES}
    Pb = {a: np.full(at.n, np.nan) for a in AB_NAMES}
    U = {a: np.full(len(win), np.nan) for a in AB_NAMES}
    for f in range(FOLDS):
        hold = fold == f
        data.test_l = hold
        ao = arm_preds(at, fit_split(data, K), K)
        ha, wf = hold[at.l], whold == f
        for a in AB_NAMES:
            P[a][ha], Pb[a][ha] = ao[a]["P"][ha], ao[a]["Pb"][ha]
            if wf.any():
                U[a][wf] = window_pit(at, win[wf], ao[a])
    assert all(np.isfinite(P[a]).all() and np.isfinite(U[a]).all() for a in AB_NAMES)
    ev, counts = eval_ab(at, P, Pb, win, U, SEED)
    return {"counts": counts, "ab": verdict_ab(ev, AB_NAMES)}


def run_split(data: C.Data):
    """The three large corpora: one learner split."""
    K = int(data.df.k.max()) + 1
    fit = fit_split(data, K)
    at = S.Attempts(data, data.rows("test"))
    ao = arm_preds(at, fit, K)
    win = h30_windows(at)
    U = {a: window_pit(at, win, ao[a]) for a in AB_NAMES}
    ev, counts = eval_ab(at, {a: ao[a]["P"] for a in AB_NAMES}, {a: ao[a]["Pb"] for a in AB_NAMES}, win, U, SEED)
    return {"counts": counts, "ab": verdict_ab(ev, AB_NAMES)}


def forecast_need(ab_by_corpus):
    keep = {a: all(ab[a]["a"] == "KEEP" and ab[a]["b"] == "KEEP" for ab in ab_by_corpus.values()) for a in ("E1", "E3")}
    return "NO-MEAN-DECAY OK" if any(keep.values()) else "MEAN DECAY NEEDED"


def synth(kind, seed, counts, K, L=None):
    """FORGET: practice gains that are forgotten between sittings. STATIC: neither gain nor forgetting. Each learner's
    number of answers is drawn from `counts`."""
    rng = np.random.default_rng(SEED + 1000 * seed + (0 if kind == "FORGET" else 500))
    assert kind in ("FORGET", "STATIC")
    L = L or len(counts)
    per = 14
    beta_k = rng.normal(-0.6, 0.6, K)
    I = K * per
    skill_of = np.repeat(np.arange(K), per)
    b = beta_k[skill_of] + rng.normal(0, 0.7, I)
    a = np.exp(rng.normal(0, 0.25, I))
    is_mc = rng.random(I) < 0.5
    c = np.where(is_mc, rng.uniform(0.1, 0.3, I), rng.uniform(0.02, 0.08, I))
    dd = 1 - rng.uniform(0, 0.04, I)
    lam = rng.normal(0.85, 0.1, K)
    items_of = [np.nonzero(skill_of == k)[0] for k in range(K)]
    n_l = rng.choice(counts, L, replace=True)
    g = rng.normal(size=L)
    gam = 0.0 if kind == "STATIC" else 0.35
    rows = {k_: [] for k_ in ("u", "i", "k", "y", "t")}
    cur = np.zeros(L)
    for u in range(L):
        z0 = lam * g[u] + rng.normal(0, math.sqrt(0.48), K)
        G = np.zeros(K)
        last = np.full(K, -1.0)
        order, nxt, seen = rng.permutation(K), 0, []
        t, done = 0.0, 0
        while done < n_l[u]:
            t += math.exp(rng.uniform(math.log(86400), math.log(100 * 86400)))
            for _ in range(int(rng.integers(1, 3))):
                if done >= n_l[u]:
                    break
                if nxt < K and (not seen or rng.random() < 0.4):
                    k = int(order[nxt])
                    nxt += 1
                    seen.append(k)
                else:
                    k = int(rng.choice(seen))
                for _ in range(int(rng.integers(3, 9))):
                    if done >= n_l[u]:
                        break
                    t += rng.uniform(20, 120)
                    if kind == "FORGET" and last[k] >= 0:
                        G[k] *= (1 + 0.3 * (t - last[k]) / 86400) ** (-0.5)
                    i = int(rng.choice(items_of[k]))
                    P = c[i] + (dd[i] - c[i]) / (1 + math.exp(-a[i] * (z0[k] + G[k] - b[i])))
                    yv = int(rng.random() < P)
                    G[k] += gam * (1 - G[k] / 3)
                    last[k] = t
                    for key, val in zip(rows, (u, i, k, yv, t)):
                        rows[key].append(val)
                    done += 1
        Gend = G.copy()
        if kind == "FORGET":
            ok = last >= 0
            Gend[ok] = G[ok] * (1 + 0.3 * (t - last[ok]) / 86400) ** (-0.5)
        cur[u] = float(np.mean(z0 + Gend))
    ar = {k_: np.asarray(v_) for k_, v_ in rows.items()}
    data = C.Data(ar["u"], ar["i"], ar["k"], ar["y"].astype(float), ar["t"], np.arange(len(ar["u"])), is_mc,
                  np.where(is_mc, 4, 0), np.where(is_mc, 0, 1), np.array([f"ed{kind}{seed}-{u}" for u in range(L)]))

    return data, np.array([fold_of(u) for u in data.uid]), K


def floor():
    data, K, _ = load_long()
    counts = np.bincount(data.df.drop_duplicates("attempt").l.to_numpy())
    rec = []
    for kind, want in (("FORGET", "MEAN DECAY NEEDED"), ("STATIC", "NO-MEAN-DECAY OK")):
        for sd in (0, 1):
            w, fold, k = synth(kind, sd, counts, K)
            res = run_folds(w, k, fold)
            got = forecast_need({"world": res["ab"]})
            rec.append({"dynamics": kind, "seed": sd, "reads": got, "passes": got == want, "result": res})
            log(kind, sd, got)
    OUT.mkdir(exist_ok=True)
    (OUT / "floor.json").write_text(jdump({"worlds": rec, "passes": all(x["passes"] for x in rec)}))


def real(name):
    if name == "long":
        data, K, fold = load_long()
        res = run_folds(data, K, fold)
    else:
        import variants as V
        data, _ = {"assist": V.load_assist, "xes": V.load_xes, "eedi": V.load_eedi}[name]()
        if name != "assist":
            data = CP.subsample(data, np.array([ST.hsh(u, {"xes": 4, "eedi": 2}[name], "gs") == 0 for u in data.uid]))
        res = run_split(data)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.json").write_text(jdump(res))


def summary():
    ab = {n: json.loads((OUT / f"{n}.json").read_text())["ab"] for n in ("long", "assist", "xes", "eedi")}
    log("FORECAST NEED:", forecast_need(ab))
    (OUT / "verdict.json").write_text(jdump({"forecast_need": forecast_need(ab), "ab": ab}))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"floor": floor, "summary": summary}.get(cmd, lambda: real(cmd))()
