"""Machinery for unit-fade (fade.py holds the registration in its docstring). Reads XES3G5M (data/data-sources.json
`xes3g5m`, MIT; raw data stays outside the repo) through transfer-future's fcore and the transfer battery's core: TRAIN
learners only (sha256(uid)[:8] mod 5 != 0); TEST is never parsed. Answers come in as `y`, from core.responses() in the
reading or from simulate() in the floor.

  prepared()         transfer-future's distance-0 targets in band G1: an EVAL learner's first row per unit B in the
                     session after a gap of >= 24 h, on a single-unit item, B answered before the gap, >= 20 answers
                     before it (new items by construction). Timestamps and ids only.
  features(e, y, ep) fcore.features (n_sub 0; no map is needed at distance 0) plus local_features (X0L, g50) and the
                     age: days from B's last answer before the gap to the target.
  fit(F)             the logistic fade model with a learner-clustered sandwich covariance: beta (the weight of X0L at
                     the mean of f = 2^(-age/H_REF)) and delta (the weight's change with f, within learner).
  profile(F)         the exponential fade fitted directly over a grid of half-lives (the reported estimate h_hat).
  simulate(e, w, s)  fcore.simulate's world (g, item difficulty, growth, durable unit state, session-transient unit
                     state redrawn every local day) with the durable unit state's expression on a row multiplied by
                     2^(-age/h), age the time since the learner's previous answer on that unit (1 on a first answer).
                     h = inf is fcore.simulate's durable world. Not LearnerSim: decay_to's clock bug does not apply.
  decisions(...)     the reported decision count (review choice with and without fade) on the reading data.
"""
from __future__ import annotations

import importlib.util as _ilu
import math
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TF = ROOT / "studies/measurement/transfer-future"
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(TF))


def _load(name, path):
    spec = _ilu.spec_from_file_location(name, path)
    m = _ilu.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


FC = _load("fcore", TF / "fcore.py")
C = FC.C
DAY = 86400.0
W_LOCAL = 50               # rows in the learner's running level that centres each residual
Z = 1.959963984540054
_C: dict = {}


def prepared():
    if "ep" not in _C:
        e, ep = FC.prepared()
        met = e["fi"][ep["u"], ep["b"]] < ep["gap_row"]
        _C["e"], _C["ep"] = e, {k: v[met] for k, v in ep.items()}
    return _C["e"], _C["ep"]


def _nomap(e):
    return {"COVAR": np.full((e["n"], e["n"]), 99, np.int16), "covar_edges": 0}


# ================================================================================================ features
def local_features(e, y, ep) -> dict:
    """Per target, from answers strictly before the gap: X0L, the unit's deviation from the learner's level AT THE TIME
    (each residual minus the learner's mean residual over the previous W_LOCAL rows, shrunk by KAPPA pseudo-rows; then
    the unit's sum of these over (its answers + KAPPA)), and g50, the learner's mean residual over the last W_LOCAL rows
    before the gap. Centring on the running level keeps learner growth out of an old unit's deviation, a drift that
    lowers the weight of old units with no fade at all."""
    il = C.item_logit(e, y)
    res = y - 1 / (1 + np.exp(-il[e["Q"]]))
    U, RN = e["U"], e["RN"]
    start = np.r_[e["start"], len(U)]
    tu, tg, tb = ep["u"], ep["gap_row"], ep["b"]
    X0L, g50 = np.zeros(len(tu)), np.zeros(len(tu))
    learners, pos = np.unique(tu, return_index=True)
    ends = np.r_[pos[1:], len(tu)]
    for li, p0, p1 in zip(learners, pos, ends):
        a, z = start[li], start[li + 1]
        r = res[a:z]
        cr = np.r_[0.0, np.cumsum(r)]
        t = np.arange(len(r))
        lo = np.maximum(t - W_LOCAL, 0)
        cres = r - (cr[t] - cr[lo]) / (t - lo + C.KAPPA)
        rn = RN[a:z]
        gr = tg[p0:p1] - a
        B = tb[p0:p1]
        cnt = np.zeros((len(gr), 1))
        for c in range(3):
            ok = rn[:, c] >= 0
            hit = ok[None, :] & (rn[None, :, c] == B[:, None]) & (t[None, :] < gr[:, None])
            X0L[p0:p1] += (hit * cres[None, :]).sum(1)
            cnt[:, 0] += hit.sum(1)
        X0L[p0:p1] /= cnt[:, 0] + C.KAPPA
        lo_ = np.maximum(gr - W_LOCAL, 0)
        g50[p0:p1] = (cr[gr] - cr[lo_]) / (gr - lo_ + C.KAPPA)
    return {"X0L": X0L, "g50": g50}


def age_days(ep, lrB) -> np.ndarray:
    """Days from the unit's last answer before the gap to the target: the gap plus the pre-gap recency."""
    return (ep["gap"] / 3600.0 + np.expm1(lrB)) / 24.0


def features(e, y, ep) -> dict:
    F = FC.features(e, y, _nomap(e), ep, n_sub=0)
    assert F["I0"].all()
    F.update(local_features(e, y, ep))
    F["age_days"] = age_days(ep, F["lrB"])
    return F


# ================================================================================================ the fade model
H_REF = 30.0               # days: the reference half-life of the fade-shaped term (chosen on spent seeds, fade.py)
TERMS = ("X0L", "X0L_f", "X0L_fbar", "X0L_lnB")


def shape(F, m, h_ref=None):
    """f = 2^(-age/h_ref) per target, and the learner's mean of f over their targets (the Mundlak term)."""
    f = np.exp2(-F["age_days"][m] / (H_REF if h_ref is None else h_ref))
    _, li = np.unique(F["u"][m], return_inverse=True)
    return f, (np.bincount(li, f) / np.bincount(li))[li]


def design(F, m=None, decay=True, h_ref=None):
    """[base | X0L, X0L x (f - mean f), X0L x (learner mean f - mean f), X0L x (log answers on B - mean)]; base =
    transfer-future's distance-0 base (1, g, item logit, log answers, log gap, log session position, log answers on B,
    log hours from B's last answer to the gap) plus g50. decay=False drops the X0L x f column. The coefficient of
    X0L x f is delta: positive when the weight is larger on recently practised units (fade), within learner."""
    m = np.ones(len(F["y"]), bool) if m is None else m
    base = np.column_stack([FC.base(F, m, True), F["g50"][m]])
    x0 = F["X0L"][m]
    f, fbar = shape(F, m, h_ref)
    f0 = f.mean()
    cols = [x0]
    if decay:
        cols.append(x0 * (f - f0))
    cols += [x0 * (fbar - f0), x0 * (F["lnB"][m] - F["lnB"][m].mean())]
    return np.column_stack([base] + cols), base.shape[1], f0


def sandwich(X, y, b, cl):
    """Learner-clustered sandwich covariance of a logistic fit (the score summed per cluster, small-sample G/(G-1))."""
    p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
    H = X.T @ (X * (p * (1 - p))[:, None])
    s = X * (y - p)[:, None]
    _, ci = np.unique(cl, return_inverse=True)
    S = np.zeros((ci.max() + 1, X.shape[1]))
    np.add.at(S, ci, s)
    Hi = np.linalg.inv(H)
    G = len(S)
    return (G / max(G - 1, 1)) * Hi @ (S.T @ S) @ Hi


def stats(r) -> dict:
    """The deciding statistics, signed: FADE passes when beta_lo > 0 and delta_lo > 0; delta_hi < 0 is a weight that
    rises with age (against fade)."""
    return {"beta_lo": r["beta_ci"][0], "delta_lo": r["delta_ci"][0], "delta_hi": r["delta_ci"][1]}


def fit(F, m=None, h_ref=None) -> dict:
    m = np.ones(len(F["y"]), bool) if m is None else m
    X, nb, f0 = design(F, m, h_ref=h_ref)
    y = F["y"][m].astype(float)
    b = C._logistic(X, y)
    V = sandwich(X, y, b, F["u"][m])
    ib, idl = nb, nb + 1
    beta, delta = float(b[ib]), float(b[idl])
    se_b, se_d = math.sqrt(V[ib, ib]), math.sqrt(V[idl, idl])
    out = {"n": int(m.sum()), "learners": int(len(np.unique(F["u"][m]))), "f_mean": float(f0),
           "age_days_quartiles": [float(x) for x in np.quantile(F["age_days"][m], [.25, .5, .75])],
           "beta": beta, "beta_ci": [beta - Z * se_b, beta + Z * se_b],
           "delta": delta, "delta_ci": [delta - Z * se_d, delta + Z * se_d],
           "coefs": {t: float(b[nb + i]) for i, t in enumerate(TERMS)}}
    out["stats"] = stats(out)
    return out


GRID = (1, 2, 3.5, 5, 7, 10, 15, 21, 30, 45, 60, 90, 120, 180, 270, 365, 730, float("inf"))


def profile(F, m=None, grid=GRID) -> dict:
    """The exponential fade fitted directly: X0L x 2^(-age/h) in place of X0L and X0L x log age (the nuisance
    interactions kept), profiled over a grid of h (days). Each grid point's log-likelihood and the maximiser h_hat."""
    m = np.ones(len(F["y"]), bool) if m is None else m
    X, nb, _ = design(F, m, decay=False)
    y = F["y"][m].astype(float)
    age = F["age_days"][m]
    # the Mundlak and log-answers terms stay as built on the reference shape; only X0L's own column is reshaped
    lls = []
    for h in grid:
        Xh = X.copy()
        if math.isfinite(h):
            Xh[:, nb] = X[:, nb] * np.exp2(-age / h)
        lls.append(float(C._ll(Xh, C._logistic(Xh, y), y).sum()))
    return {"grid": [str(g) for g in grid], "ll": lls, "h_hat": float(grid[int(np.argmax(lls))])}


def wlogistic(X, y, w, ridge=1e-4, iters=30):
    """Weighted logistic regression (Newton), for the learner bootstrap (w: each row's learner's multinomial count)."""
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        st = np.linalg.solve(X.T @ (X * (w * p * (1 - p))[:, None]) + ridge * np.eye(X.shape[1]), X.T @ (w * (y - p)))
        b += st
        if np.abs(st).max() < 1e-9:
            break
    return b


def profile_boot(F, boot: int, seed: int, grid=GRID, workers: int = 4) -> dict:
    """Learner bootstrap of the profiled half-life h_hat (B draws, multinomial learner weights)."""
    from concurrent.futures import ProcessPoolExecutor
    X, nb, _ = design(F, None, decay=False)
    y = F["y"].astype(float)
    _, li = np.unique(F["u"], return_inverse=True)
    nl = li.max() + 1
    rng = np.random.default_rng(seed)
    W = rng.multinomial(nl, np.full(nl, 1 / nl), size=boot).astype(float)
    Xs = []
    for h in grid:
        Xh = X.copy()
        if math.isfinite(h):
            Xh[:, nb] = X[:, nb] * np.exp2(-F["age_days"] / h)
        Xs.append(Xh)
    _C["boot"] = (Xs, y, li, W)
    with ProcessPoolExecutor(workers) as ex:
        hs = list(ex.map(_boot_one, range(boot)))
    hs = np.array(hs)
    return {"B": boot, "h_hat_draws_quantiles": {q: float(np.quantile(hs, q)) for q in (.025, .05, .25, .5, .75, .95,
                                                                                         .975)},
            "share_inf": float(np.isinf(hs).mean())}


def _boot_one(i):
    Xs, y, li, W = _C["boot"]
    w = W[i][li]
    lls = []
    for Xh in Xs:
        b = wlogistic(Xh, y, w)
        lls.append(float((w * C._ll(Xh, b, y)).sum()))
    return GRID[int(np.argmax(lls))]


def gain_ll(F) -> dict:
    """Reported: cross-fitted (EVAL inner folds) per-target log-likelihood gain of the X0L x log age term, nats."""
    X1, _, _ = design(F, None, decay=True)
    X0, _, _ = design(F, None, decay=False)
    y = F["y"].astype(float)
    fo = F["fold"]
    g = np.zeros(len(y))
    for f in (0, 1):
        tr, te = fo != f, fo == f
        g[te] = C._ll(X1[te], C._logistic(X1[tr], y[tr]), y[te]) - C._ll(X0[te], C._logistic(X0[tr], y[tr]), y[te])
    return {"gain": float(g.mean())}


BINS = ((1, 3), (3, 7), (7, 14), (14, 30), (30, 90), (90, 100000))


def binned(F) -> dict:
    """Reported: the weight of X0L per age band (days from B's last answer to the target), one model with X0L x band
    indicators in place of X0L, and the same nuisances."""
    X, nb, _ = design(F, None, decay=False)
    ag = F["age_days"]
    x0 = F["X0L"]
    bands = [x0 * np.logical_and(ag >= lo, ag < hi) for lo, hi in BINS]
    X = np.column_stack([X[:, :nb]] + bands + [X[:, nb + 1:]])
    y = F["y"].astype(float)
    b = C._logistic(X, y)
    V = sandwich(X, y, b, F["u"])
    out = {}
    for i, (lo, hi) in enumerate(BINS):
        j = nb + i
        se = math.sqrt(V[j, j])
        out[f"{lo}-{hi}d"] = {"beta": float(b[j]), "ci": [float(b[j] - Z * se), float(b[j] + Z * se)],
                              "n": int(np.logical_and(ag >= lo, ag < hi).sum())}
    return out


def early_weight(F) -> float:
    """transfer-future's B17-D0 coefficient (gap 24-168 h; its distance-0 base plus its X0, mean of the two folds): the
    statistic the unit-state size is calibrated to (.675 on the real data, transfer-future out/result.json)."""
    _, coef = FC.contrast_ll(F, F["gap"] < 7 * DAY if "gap" in F else ~F["g7"], "X0")
    return float(coef)


# ================================================================================================ floor worlds
def unit_age(e) -> np.ndarray:
    """(rows, 3) seconds since the learner's previous answer on the unit in each slot of RN; -1 on a first answer or an
    empty slot."""
    RN, U, T = e["RN"], e["U"], FC.P.times(e)
    rows, slots = np.nonzero(RN >= 0)
    unit = RN[rows, slots]
    o = np.lexsort((rows, unit, U[rows]))
    r_o, u_o, k_o = rows[o], unit[o], U[rows][o]
    same = np.r_[False, np.logical_and(k_o[1:] == k_o[:-1], u_o[1:] == u_o[:-1])]
    age_o = np.full(len(o), -1.0)
    idx = np.flatnonzero(same)
    age_o[idx] = T[r_o[idx]] - T[r_o[idx - 1]]
    out = np.full(RN.shape, -1.0)
    out[rows[o], slots[o]] = age_o
    return out


def learner_gap_z(e) -> np.ndarray:
    """Per learner, the standardised log of their median gap of >= 12 h between answers (timestamps only): HET's driver."""
    T, U = FC.P.times(e), e["U"]
    start = np.r_[e["start"], len(U)]
    v = np.full(e["nu"], np.nan)
    for li in range(e["nu"]):
        d = np.diff(T[start[li]:start[li + 1]])
        d = d[d >= 3600 * 12]
        if len(d):
            v[li] = np.log(np.median(d))
    v = np.where(np.isnan(v), np.nanmedian(v), v)
    return (v - v.mean()) / v.std()


def _cached(e, k, f):
    if k not in _C:
        _C[k] = f(e)
    return _C[k]


def _hash_normal(a, b, seed) -> np.ndarray:
    """A standard normal that is a deterministic function of (a, b, seed), so equal (learner-day, unit) pairs share it
    without fcore's dense (learner-days x units) table."""
    with np.errstate(over="ignore"):
        x = (a.astype(np.uint64) * np.uint64(1_000_003) + b.astype(np.uint64) * np.uint64(7919)
             + np.uint64(seed % (2 ** 31)) * np.uint64(2_654_435_761))
        x ^= x >> np.uint64(33)
        x *= np.uint64(0xFF51AFD7ED558CCD)
        x ^= x >> np.uint64(33)
        x *= np.uint64(0xC4CEB9FE1A85EC53)
        x ^= x >> np.uint64(33)
        u1 = ((x >> np.uint64(11)).astype(np.float64) + .5) / 2.0 ** 53
        x2 = x * np.uint64(0x9E3779B97F4A7C15)
        x2 ^= x2 >> np.uint64(29)
        u2 = ((x2 >> np.uint64(11)).astype(np.float64) + .5) / 2.0 ** 53
    return np.sqrt(-2 * np.log(u1)) * np.cos(2 * np.pi * u2)


def durable_eta(e, th, h) -> np.ndarray:
    """Per row: the mean over the row's units k of th[u, k] x 2^(-age/h) (age in unit_age; 1 on a first answer or
    when h is infinite)."""
    RN, U = e["RN"], e["U"]
    nn = (RN >= 0).sum(1)
    age = _cached(e, "age", unit_age) if math.isfinite(h) else None
    out = np.zeros(len(U))
    for c in range(3):
        ok = RN[:, c] >= 0
        val = th[U, np.maximum(RN[:, c], 0)]
        if age is not None:
            ag = age[:, c]
            val = val * np.where(ag >= 0, np.exp2(-np.maximum(ag, 0) / (h * DAY)), 1.0)
        out += np.where(ok, val, 0.0)
    return out / nn


def simulate(e, w: dict, seed: int) -> np.ndarray:
    """eta = g_u + growth log(1 + prior) - b_item + mean over the row's units of (durable[u, k] x s_u x 2^(-age/h)
    + transient[u, k, day]); age as in unit_age (expression 1 on a learner's first answer on the unit); s_u =
    exp(-het z_u) normalised to mean square 1 (1 when het is 0); transient iid N(0, tr_sd) per learner, local day and
    unit."""
    rng = np.random.default_rng(seed)
    n, nu = e["n"], e["nu"]
    g = rng.normal(0, w.get("g_sd", 1.0), nu)
    b = rng.normal(-1.4, 1.0, e["nq"])
    RN, U, D = e["RN"], e["U"], e["D"]
    nn = (RN >= 0).sum(1)
    eta = g[U] - b[e["Q"]] + w.get("g_growth", 0.1) * np.log1p(e["prior"])
    if w.get("dur_sd", 0):
        th = rng.normal(size=(nu, n)) * w["dur_sd"]
        if w.get("het", 0):
            s = np.exp(-w["het"] * _cached(e, "gapz", learner_gap_z))
            th *= (s / np.sqrt(np.mean(s ** 2)))[:, None]
        eta += durable_eta(e, th, w.get("h", float("inf")))
    if w.get("tr_sd", 0):
        key = U.astype(np.int64) * 100000 + (D - D.min())
        _, kix = np.unique(key, return_inverse=True)
        tr = np.zeros(len(U))
        for c in range(3):
            ok = RN[:, c] >= 0
            tr += np.where(ok, _hash_normal(kix, np.maximum(RN[:, c], 0), seed), 0.0)
        eta += w["tr_sd"] * tr / nn
    return (rng.random(len(U)) < 1 / (1 + np.exp(-eta))).astype(np.int8)


TR_RATIO = 1.5             # transient sd / durable sd in every world with unit state
HET = .5
LADDER = (7, 15, 30, 60, 120)


def world_spec(arm: str, s_dur: float) -> dict:
    if arm == "NULL-G":
        return {}
    w = dict(dur_sd=s_dur, tr_sd=TR_RATIO * s_dur)
    if arm == "NODECAY":
        return w
    if arm == "HET":
        return dict(w, het=HET)
    if arm.startswith("DECAY-"):
        return dict(w, h=float(arm.split("-")[1]))
    raise KeyError(arm)


def run_world(e, ep, arm, seed, s_dur) -> dict:
    y = simulate(e, world_spec(arm, s_dur), seed + 1)
    F = features(e, y, ep)
    F["gap"] = ep["gap"]
    r = fit(F)
    r["early_weight"] = early_weight(F)
    r["h_hat"] = profile(F)["h_hat"]
    r.update(arm=arm, seed=seed, s_dur=s_dur)
    return r


# ================================================================================================ decision count
def decisions(e, y, ep, h: float) -> dict:
    """On each return episode (a gap_row of the D0 targets), over the units the learner met before the gap, standing X_A
    as X0L is built (residuals centred on the running level): the weakest unit by X_A (no fade) and by X_A x
    2^(-age_A/h) (fade; age from A's last answer to the return). Counts episodes whose weakest-unit choice changes, and
    (episode, unit) review flags (standing in the lowest quartile of all no-fade standings) that flip."""
    il = C.item_logit(e, y)
    res = y - 1 / (1 + np.exp(-il[e["Q"]]))
    U, RN, T = e["U"], e["RN"], FC.P.times(e)
    start = np.r_[e["start"], len(U)]
    n = e["n"]
    gr_all = np.unique(ep["gap_row"])
    li_all = U[gr_all]
    Xs, Ages = [], []
    for li in np.unique(li_all):
        a, z = start[li], start[li + 1]
        r = res[a:z]
        cr = np.r_[0.0, np.cumsum(r)]
        t = np.arange(len(r))
        lo = np.maximum(t - W_LOCAL, 0)
        cres = r - (cr[t] - cr[lo]) / (t - lo + C.KAPPA)
        rn = RN[a:z]
        oh_n = np.zeros((len(r), n), np.float32)
        oh_s = np.zeros((len(r), n), np.float32)
        for c in range(3):
            ok = rn[:, c] >= 0
            oh_n[np.flatnonzero(ok), rn[ok, c]] = 1
            oh_s[np.flatnonzero(ok), rn[ok, c]] = cres[ok]
        cn, cs = np.cumsum(oh_n, 0), np.cumsum(oh_s, 0)
        last = np.maximum.accumulate(np.where(oh_n > 0, t[:, None], -1), 0)
        for gr in gr_all[li_all == li] - a:
            Nb, Sb, Lb = cn[gr - 1], cs[gr - 1], last[gr - 1]
            met = Nb > 0
            if met.sum() < 2:
                continue
            Xs.append((Sb / (Nb + C.KAPPA))[met])
            Ages.append((T[a + gr] - T[a + Lb[met]]) / DAY)
    epi = np.concatenate([np.full(len(x), i) for i, x in enumerate(Xs)])
    X, age = np.concatenate(Xs), np.concatenate(Ages)
    Xd = X * np.exp2(-age / h) if math.isfinite(h) else X
    o0, o1 = np.lexsort((X, epi)), np.lexsort((Xd, epi))
    f0 = np.r_[0, np.flatnonzero(np.diff(epi[o0])) + 1]
    f1 = np.r_[0, np.flatnonzero(np.diff(epi[o1])) + 1]
    changed = int((o0[f0] != o1[f1]).sum())
    tau = float(np.quantile(X, .25))
    fl0, fl1 = X <= tau, Xd <= tau
    return {"h_days": h, "episodes": len(Xs), "weakest_unit_changed": changed, "share_changed": changed / len(Xs),
            "pairs": int(len(X)), "flag_tau": tau, "flags_no_fade": int(fl0.sum()),
            "flags_flipped": int((fl0 != fl1).sum()), "share_flags_flipped": float((fl0 != fl1).mean())}


# ================================================================================================ the wider target set
def targets_ug(e) -> dict:
    """UNIT-GAP targets (timestamps and ids only): an EVAL learner's row on a single-unit item whose unit B the learner
    last answered >= 24 h earlier (any slot; so it is B's first row of its day), with >= MIN_PRIOR answers before it and
    both timestamps after 2015-01-01. A new item by construction (XES3G5M holds no repeated items once flattened). The
    snapshot is every answer before the row (gap_row = the row); `gap` is the learner's own gap before the row.
    transfer-future's distance-0 G1 targets are nearly a subset: those whose learner gap is >= 24 h."""
    T = FC.P.times(e)
    age = _cached(e, "age", unit_age)
    U, Q, RN = e["U"], e["Q"], e["RN"]
    single = e["QN"][Q, 1] < 0
    start = np.r_[e["start"], len(U)]
    pos = np.arange(len(U)) - start[U]
    prevT = np.r_[T[0], T[:-1]]
    conds = [e["eval"][U], single, age[:, 0] >= 24 * 3600, pos >= C.MIN_PRIOR, T >= FC.P.T_MIN,
             T - age[:, 0] >= FC.P.T_MIN]
    r = np.flatnonzero(np.logical_and.reduce(conds))
    return {"u": U[r].astype(np.int64), "row": r, "gap_row": r, "b": RN[r, 0].astype(np.int64),
            "gap": (T[r] - prevT[r]).astype(np.int64)}
