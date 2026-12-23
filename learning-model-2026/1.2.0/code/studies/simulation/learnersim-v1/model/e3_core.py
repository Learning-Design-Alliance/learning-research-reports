"""E3's calibration and filter step: the population prior, the item fits and the moment-matching update.

The functions E3 (estimator.py) calls for its three calibration stages and for each filter step, kept in one module
so that E3 imports nothing from outside this repository:

  static_items      stage 1: a static 4PL calibration (learner ability, per-item a and b) by joint maximum likelihood,
                    the items by a penalised fit (fit_ab_once, Fisher scoring)
  cells             stage 1: per (learner, component) Gaussian pseudo-measurements of the component state
  fit_dense         stage 2: the population prior theta = mu + W z + e by EM (heteroscedastic factor analysis with
                    missing cells)
  fit_items_filter  stage 3: per-item a, b (and the practice slope) refitted on the filter's predictive state
  step              the per-answer update quantities (score g, information J): the Laplace step at the point, or
                    the moment-matching (assumed-density) step of the probit-integrated 4PL
  _probit_P         the predictive probability of a correct answer, c + (d - c) sigmoid(a (m - b) / kappa)

The code is copied from the study code these were first written in (a graph-state study's estimators, an item
calibration study's penalised 4PL fit and a filter re-check's step), changed only in its module prefixes;
checks/EQUIVALENCE.md compares E3's readouts with the source. The forgetting term is not
here: E3's evidence discount is e3_forgetting_laws.py (D0016).
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

DAY = 86_400.0
TAU_W = 0.5            # loadings ~ N(mean loading, TAU_W^2)
D_PSEUDO = 10.0        # pseudo-cells pulling each D_k toward the median D
MIN_CELLS = 20         # a skill with fewer TRAIN cells keeps the prior (mean loading, median D)
MIN_J = 0.02           # a cell with less likelihood information is dropped
EM_ITERS = 40
D_LO, D_HI = 0.01, 25.0




def sigmoid(z):
    z = np.asarray(z, float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out

# ---------------------------------------------------------------- the penalised item fit (stage 1)
MIN_AB = 30                                   # an item with fewer rows sits at its group centre
SD_B, SD_LA = 1.0, 0.5                        # priors b ~ N(b_G, 1), log a ~ N(log a_G, 0.5^2)
LA_LO, LA_HI = math.log(0.2), math.log(4.0)   # log a bounds
SOLVER = "scoring"


def _ab_objective(w, theta, it, y, wt, c, d, I, bG, laG):
    """c, d per row."""
    b, la = w[:I], w[I:]
    a = np.exp(la)
    z = a[it] * (theta - b[it])
    L = sigmoid(z)
    span = d - c
    P = np.clip(c + span * L, 1e-9, 1 - 1e-9)
    ll = (wt * (y * np.log(P) + (1 - y) * np.log1p(-P))).sum()
    dP = wt * (y - P) / (P * (1 - P)) * span * L * (1 - L)
    gb = -np.bincount(it, dP * a[it], I) - (b - bG) / SD_B ** 2
    gla = np.bincount(it, dP * z, I) - (la - laG) / SD_LA ** 2
    lp = -((b - bG) ** 2).sum() / (2 * SD_B ** 2) - ((la - laG) ** 2).sum() / (2 * SD_LA ** 2)
    return -(ll + lp), -np.concatenate([gb, gla])


def _scoring(w, theta, it, y, wt, c, d, I, bG, laG, iters=100, tol=1e-7):
    """Fisher scoring for the same penalised objective, item by item (it is separable given the
    group centres): a 2 x 2 system per item, bincount-accumulated."""
    b, la = w[:I].copy(), w[I:].copy()
    span = d - c
    for _ in range(iters):
        a = np.exp(la)
        z = a[it] * (theta - b[it])
        L = sigmoid(z)
        P = np.clip(c + span * L, 1e-9, 1 - 1e-9)
        dPz = span * L * (1 - L)
        g = wt * (y - P) / (P * (1 - P)) * dPz
        fz = wt * dPz * dPz / (P * (1 - P))
        ar = a[it]
        gb = -np.bincount(it, g * ar, I) - (b - bG) / SD_B ** 2
        gl = np.bincount(it, g * z, I) - (la - laG) / SD_LA ** 2
        hbb = np.bincount(it, fz * ar * ar, I) + 1 / SD_B ** 2
        hll = np.bincount(it, fz * z * z, I) + 1 / SD_LA ** 2
        hbl = -np.bincount(it, fz * ar * z, I)
        det = hbb * hll - hbl * hbl
        sb = (hll * gb - hbl * gl) / det
        sl = (hbb * gl - hbl * gb) / det
        pinned = ((la <= LA_LO) & (sl < 0)) | ((la >= LA_HI) & (sl > 0))
        sb = np.where(pinned, gb / hbb, sb)
        sl = np.where(pinned, 0.0, sl)
        sb, sl = np.clip(sb, -1, 1), np.clip(sl, -0.5, 0.5)
        b += sb
        la = np.clip(la + sl, LA_LO, LA_HI)
        if max(np.abs(sb).max(), np.abs(sl).max()) < tol:
            break
    return np.concatenate([b, la])


def fit_ab_once(theta, it, y, wt, c, d, group, I, w0=None, solver=None):
    """c, d per row; group per item."""
    G = int(group.max()) + 1
    n = np.bincount(it, wt, I)
    ok = n >= MIN_AB
    bGg, laGg = np.zeros(G), np.zeros(G)
    w = np.zeros(2 * I) if w0 is None else w0.copy()
    bounds = [(None, None)] * I + [(LA_LO, LA_HI)] * I
    for _ in range(3):
        if (solver or SOLVER) == "scoring":
            w = _scoring(w, theta, it, y, wt, c, d, I, bGg[group], laGg[group])
        else:
            from scipy.optimize import minimize
            res = minimize(_ab_objective, w, args=(theta, it, y, wt, c, d, I, bGg[group], laGg[group]), jac=True,
                           method="L-BFGS-B", bounds=bounds, options={"maxiter": 300})
            w = res.x
        for g in range(G):
            sel = (group == g) & ok
            if sel.any():
                bGg[g], laGg[g] = w[:I][sel].mean(), w[I:][sel].mean()
    b, la = w[:I].copy(), w[I:].copy()
    b[~ok], la[~ok] = bGg[group][~ok], laGg[group][~ok]
    return b, np.exp(la), ok, n, {"b": bGg.tolist(), "a": np.exp(laGg).tolist()}, w


def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def static_items(at, c, d, group, I, rounds=4, log=print):
    """JML on TRAIN attempts: linear predictor a (theta_l + beta x - b), x the attempt's practice feature.
    theta_l ~ N(0, 2^2) per learner (then standardised: the scale anchor), one global practice slope
    beta, then per item a, b by the penalised fit (fit_ab_once), alternated `rounds` times. c, d
    fixed (E5's asymptotes). Unidimensional: the item sees the learner's ability, not the skill's."""
    if GRADE_LIK != "off":
        return _static_items_lik(at, c, d, group, I, rounds=rounds, log=log)
    it, y, l = at.i, at.y, at.l
    ci, di = c[it], d[it]
    p = (np.bincount(it, y, I) + 5 * y.mean()) / (np.bincount(it, None, I) + 5)
    a = np.ones(I)
    b = -_logit(np.clip((p - c) / np.maximum(d - c, 1e-3), 0.02, 0.98))
    th = np.zeros(at.nl)
    x = at.x
    beta = 0.0
    w0 = None
    for rd in range(rounds):
        for _ in range(6):
            z = a[it] * (th[l] + beta * x - b[it])
            L = sigmoid(z)
            P = np.clip(ci + (di - ci) * L, 1e-9, 1 - 1e-9)
            dP = (di - ci) * a[it] * L * (1 - L)
            g = np.bincount(l, (y - P) / (P * (1 - P)) * dP, at.nl) - th / 4.0
            h = np.bincount(l, dP * dP / (P * (1 - P)), at.nl) + 1 / 4.0
            th = th + np.clip(g / h, -2, 2)
        sd = max(th.std(), 1e-6)
        th, beta = (th - th.mean()) / sd, beta / sd       # anchors the scale (JML drifts otherwise)
        for _ in range(4):
            z = a[it] * (th[l] + beta * x - b[it])
            L = sigmoid(z)
            P = np.clip(ci + (di - ci) * L, 1e-9, 1 - 1e-9)
            dP = (di - ci) * a[it] * L * (1 - L) * x
            beta += float(((y - P) / (P * (1 - P)) * dP).sum() / max((dP * dP / (P * (1 - P))).sum(), 1e-9))
        b, a, ok, n, cent, w0 = fit_ab_once(th[l] + beta * x, it, y, np.ones(len(y)), ci, di, np.asarray(group), I, w0)
        log(f"   stage 1 round {rd + 1}: practice beta {beta:.3f}; items with own a, b {int(ok.sum()):,}; "
            f"median a {np.median(a[ok]) if ok.any() else float('nan'):.3f}")
    return a, b, th, beta


def cells(at, th, a, b, c, d, K, beta=0.0):
    """Per (learner, skill) cell of TRAIN attempts: a Gaussian pseudo-measurement (value y, precision J)
    of the cell's logit mastery theta_lk -- the cell's likelihood linearised at the learner's ability
    theta_l, as the filter linearises at its predictive mean: J = the Fisher information and
    y = theta_l + score / J, both at theta_l. A row of an attempt with nS skills has linear predictor
    a ((theta_lk + (nS - 1) theta_l) / nS - b): the other skills held at theta_l (the compensatory rule,
    slope a / nS). Cells with J < MIN_J are dropped."""
    if GRADE_LIK != "off":
        return _cells_lik(at, th, a, b, c, d, K, beta)
    M = at.M
    rows = np.nonzero(M.ravel())[0]
    ai = np.repeat(np.arange(at.n), M.shape[1])[rows]
    k = at.S.ravel()[rows]
    l = at.l[ai]
    nS = at.nS[ai]
    it = at.i[ai]
    y = at.y[ai]
    cid, cl = pd.factorize(l.astype(np.int64) * K + k)
    nc = len(cl)
    lc, kc = (cl // K).astype(np.int64), (cl % K).astype(np.int64)
    slope = a[it] / nS
    ci, di = c[it], d[it]
    L = sigmoid(a[it] * (th[l] + beta * at.x[ai] - b[it]))
    P = np.clip(ci + (di - ci) * L, 1e-9, 1 - 1e-9)
    dP = (di - ci) * L * (1 - L) * slope
    g = np.bincount(cid, (y - P) / (P * (1 - P)) * dP, nc)
    J = np.bincount(cid, dP * dP / (P * (1 - P)), nc)
    ok = J >= MIN_J
    yv = th[lc] + g / np.maximum(J, 1e-12)
    first_t = np.full(nc, np.inf)
    np.minimum.at(first_t, cid, at.t[ai])
    return {"l": lc[ok], "k": kc[ok], "y": yv[ok], "J": J[ok], "first_t": first_t[ok], "nl": at.nl, "K": K,
            "dropped": int((~ok).sum()), "n": int(ok.sum())}


# ---------------------------------------------------------------- item calibration under a grading likelihood (row 429)
# With GRADE_LIK on, every calibration stage that read a right/wrong Bernoulli reads the scheme's own likelihood
# instead (independent review, 26 Nov: the Bernoulli fit shifted b by the categories' mean cut and absorbed the binary
# flip channel into c and d). Each answer contributes its score s = d log L / d eta and information I = -d2 log L /
# d eta2 at its linear predictor eta, by central differences of log grade_lik; the stages then take the same Newton,
# L-BFGS and linearisation steps as the Bernoulli ones, with (y - P) dP / (P (1 - P)) replaced by s and
# dP^2 / (P (1 - P)) by I. Off, none of this is called.

_LIK_H = 1e-4


def lik_score_info(y, eta, c=None, d=None):
    """(s, I) per row: d/d eta and -d2/d eta2 of log grade_lik(GRADE_LIK) at eta; I floored at 1e-9."""
    y2 = np.asarray(y, float)[:, None]
    e = np.asarray(eta, float)[:, None] + np.array([-_LIK_H, 0.0, _LIK_H])[None, :]
    cc = None if c is None else np.asarray(c, float)[:, None]
    dd = None if d is None else np.asarray(d, float)[:, None]
    ll = np.log(np.maximum(grade_lik(GRADE_LIK, y2, e, GRADE_LIK_PAR, cc, dd), 1e-300))
    s = (ll[:, 2] - ll[:, 0]) / (2 * _LIK_H)
    info = _expected_info(np.asarray(eta, float), cc, dd)
    if info is None:   # scalar: no finite outcome set; the observed information, floored
        info = -(ll[:, 2] - 2 * ll[:, 1] + ll[:, 0]) / _LIK_H ** 2
    return s, np.maximum(info, 1e-9), ll[:, 1]


def _expected_info(eta, cc, dd):
    """Fisher information E[s^2] at eta, by summing over the scheme's outcomes (binary, categorical, partial), as the
    Bernoulli stages use the expected information; None for scalar."""
    if GRADE_LIK == "binary":
        outs = np.array([0.0, 1.0])
    elif GRADE_LIK == "categorical":
        C = int(GRADE_LIK_PAR.get("cats", 5))
        outs = np.arange(C) / (C - 1)
    elif GRADE_LIK == "partial":
        M = int(GRADE_LIK_PAR.get("points", 4))
        outs = np.arange(M + 1) / M
    else:
        return None
    e = eta[:, None] + np.array([-_LIK_H, 0.0, _LIK_H])[None, :]
    tot = np.zeros(len(eta))
    for o in outs:
        yo = np.full((len(eta), 1), o)
        L = np.maximum(grade_lik(GRADE_LIK, yo, e, GRADE_LIK_PAR, cc, dd), 1e-300)
        so = (np.log(L[:, 2]) - np.log(L[:, 0])) / (2 * _LIK_H)
        tot += L[:, 1] * so * so
    return tot


def _ab_objective_lik(w, theta, it, y, wt, c, d, I, bG, laG):
    b, la = w[:I], w[I:]
    a = np.exp(la)
    z = a[it] * (theta - b[it])
    sc, _, ll = lik_score_info(y, z, c, d)
    gb = -np.bincount(it, wt * sc * a[it], I) - (b - bG) / SD_B ** 2
    gla = np.bincount(it, wt * sc * z, I) - (la - laG) / SD_LA ** 2
    lp = -((b - bG) ** 2).sum() / (2 * SD_B ** 2) - ((la - laG) ** 2).sum() / (2 * SD_LA ** 2)
    return -((wt * ll).sum() + lp), -np.concatenate([gb, gla])


def _fit_ab_once_lik(theta, it, y, wt, c, d, group, I, w0=None):
    from scipy.optimize import minimize
    G = int(group.max()) + 1
    n = np.bincount(it, wt, I)
    ok = n >= MIN_AB
    bGg, laGg = np.zeros(G), np.zeros(G)
    w = np.zeros(2 * I) if w0 is None else w0.copy()
    bounds = [(None, None)] * I + [(LA_LO, LA_HI)] * I
    for _ in range(3):
        res = minimize(_ab_objective_lik, w, args=(theta, it, y, wt, c, d, I, bGg[group], laGg[group]), jac=True,
                       method="L-BFGS-B", bounds=bounds, options={"maxiter": 300})
        w = res.x
        for g in range(G):
            sel = (group == g) & ok
            if sel.any():
                bGg[g], laGg[g] = w[:I][sel].mean(), w[I:][sel].mean()
    b, la = w[:I].copy(), w[I:].copy()
    b[~ok], la[~ok] = bGg[group][~ok], laGg[group][~ok]
    return b, np.exp(la), ok, n, {"b": bGg.tolist(), "a": np.exp(laGg).tolist()}, w


def _static_items_lik(at, c, d, group, I, rounds=4, log=print):
    """static_items under GRADE_LIK: the same JML alternation (theta per learner, the practice slope, then a and b per
    item), each step on the scheme's likelihood. Start: b from the item's mean grade."""
    it, y, l = at.i, at.y, at.l
    ci, di = c[it], d[it]
    p = (np.bincount(it, y, I) + 5 * y.mean()) / (np.bincount(it, None, I) + 5)
    a = np.ones(I)
    if GRADE_LIK == "binary":   # the Bernoulli stage's start, through the asymptotes
        b = -_logit(np.clip((p - c) / np.maximum(d - c, 1e-3), 0.02, 0.98))
    else:
        b = -_logit(np.clip(p, 0.02, 0.98))
    th = np.zeros(at.nl)
    x = at.x
    beta = 0.0
    w0 = None
    for rd in range(rounds):
        for _ in range(6):
            z = a[it] * (th[l] + beta * x - b[it])
            sc, inf, _ = lik_score_info(y, z, ci, di)
            g = np.bincount(l, sc * a[it], at.nl) - th / 4.0
            h = np.bincount(l, inf * a[it] ** 2, at.nl) + 1 / 4.0
            th = th + np.clip(g / h, -2, 2)
        sd = max(th.std(), 1e-6)
        th, beta = (th - th.mean()) / sd, beta / sd
        for _ in range(4):
            z = a[it] * (th[l] + beta * x - b[it])
            sc, inf, _ = lik_score_info(y, z, ci, di)
            dz = a[it] * x
            beta += float((sc * dz).sum() / max((inf * dz * dz).sum(), 1e-9))
        b, a, ok, n, cent, w0 = _fit_ab_once_lik(th[l] + beta * x, it, y, np.ones(len(y)), ci, di, np.asarray(group),
                                                 I, w0)
        log(f"   stage 1 round {rd + 1} ({GRADE_LIK} likelihood): practice beta {beta:.3f}; items with own a, b "
            f"{int(ok.sum()):,}")
    return a, b, th, beta


def _cells_lik(at, th, a, b, c, d, K, beta=0.0):
    """cells under GRADE_LIK: the same linearisation at theta_l, with the scheme's score and information."""
    M = at.M
    rows = np.nonzero(M.ravel())[0]
    ai = np.repeat(np.arange(at.n), M.shape[1])[rows]
    k = at.S.ravel()[rows]
    l = at.l[ai]
    nS = at.nS[ai]
    it = at.i[ai]
    y = at.y[ai]
    cid, cl = pd.factorize(l.astype(np.int64) * K + k)
    nc = len(cl)
    lc, kc = (cl // K).astype(np.int64), (cl % K).astype(np.int64)
    slope = a[it] / nS
    sc, inf, _ = lik_score_info(y, a[it] * (th[l] + beta * at.x[ai] - b[it]), c[it], d[it])
    g = np.bincount(cid, sc * slope, nc)
    J = np.bincount(cid, inf * slope * slope, nc)
    ok = J >= MIN_J
    yv = th[lc] + g / np.maximum(J, 1e-12)
    first_t = np.full(nc, np.inf)
    np.minimum.at(first_t, cid, at.t[ai])
    return {"l": lc[ok], "k": kc[ok], "y": yv[ok], "J": J[ok], "first_t": first_t[ok], "nl": at.nl, "K": K,
            "dropped": int((~ok).sum()), "n": int(ok.sum())}


class Prior:
    """theta = mu + W z + e (kind 'dense', W: K x r) or theta = mu + lam0 z0 + lam z_grp + e ('arrow');
    z ~ N(0, I), e_k ~ N(0, D_k)."""

    def __init__(self, kind, mu, D, W=None, lam0=None, lam=None, grp=None, G=0, name=""):
        self.kind, self.mu, self.D, self.W = kind, mu, D, W
        self.lam0, self.lam, self.grp, self.G, self.name = lam0, lam, grp, G, name

    def diag(self):
        if self.kind == "dense":
            return self.D + (self.W ** 2).sum(1)
        return self.D + self.lam0 ** 2 + self.lam ** 2

    def as_dense(self):
        if self.kind == "dense":
            return self
        K = len(self.mu)
        W = np.zeros((K, 1 + self.G))
        W[:, 0] = self.lam0
        W[np.arange(K), 1 + self.grp] = self.lam
        return Prior("dense", self.mu, self.D, W=W, name=self.name)

    def cov(self, j, k):
        """Sigma entries for index arrays j, k."""
        if self.kind == "dense":
            return (self.W[j] * self.W[k]).sum(-1) + np.where(j == k, self.D[j], 0.0)
        return (self.lam0[j] * self.lam0[k] + np.where(self.grp[j] == self.grp[k], self.lam[j] * self.lam[k], 0.0)
                + np.where(j == k, self.D[j], 0.0))


def _estep_dense(cl, W, D, mu):
    """Per-learner factor posterior given the cells: A = I + sum phi w w^T, eta = sum psi w."""
    r = W.shape[1]
    nl = cl["nl"]
    v = 1.0 / cl["J"]
    phi = 1.0 / (D[cl["k"]] + v)
    res = cl["y"] - mu[cl["k"]]
    Wc = W[cl["k"]]
    A = np.zeros((nl, r, r))
    for a_ in range(r):
        for b_ in range(a_, r):
            s = np.bincount(cl["l"], phi * Wc[:, a_] * Wc[:, b_], nl)
            A[:, a_, b_] = s
            A[:, b_, a_] = s
    A += np.eye(r)
    eta = np.stack([np.bincount(cl["l"], phi * res * Wc[:, a_], nl) for a_ in range(r)], 1) if r else np.zeros((nl, 0))
    P = np.linalg.inv(A) if r else np.zeros((nl, 0, 0))
    m = np.einsum("nij,nj->ni", P, eta) if r else np.zeros((nl, 0))
    ll = -0.5 * (np.bincount(cl["l"], np.log(2 * np.pi / phi) + phi * res * res, nl)
                 + (np.linalg.slogdet(A)[1] if r else 0.0) - (np.einsum("ni,ni->n", eta, m) if r else 0.0))
    return m, P, float(ll.sum())


def quad(Wc, P, l):
    """w_c^T P_l w_c per cell without materialising P[l] (cells x r x r)."""
    out = np.zeros(len(l))
    r = Wc.shape[1]
    for a_ in range(r):
        for b_ in range(r):
            out += Wc[:, a_] * Wc[:, b_] * P[l, a_, b_]
    return out


def fit_dense(cl, r, iters=EM_ITERS, seed=0, log=None):
    """MAP-EM for mu, W (K x r), D from the cells; heteroscedastic noise 1 / J per cell."""
    K, k = cl["K"], cl["k"]
    rng = np.random.default_rng(seed)
    n_k = np.bincount(k, None, K)
    thin = n_k < MIN_CELLS
    wv = cl["J"] / (1 + cl["J"])
    mu = np.bincount(k, wv * cl["y"], K) / np.maximum(np.bincount(k, wv, K), 1e-9)
    var_tot = np.bincount(k, wv * (cl["y"] - mu[k]) ** 2, K) / np.maximum(np.bincount(k, wv, K), 1e-9)
    D = np.clip(np.full(K, np.median(var_tot[~thin]) if (~thin).any() else 1.0) * (0.5 if r else 1.0), D_LO, D_HI)
    W = np.zeros((K, r))
    if r:
        W[:, 0] = 0.7
        W[:, 1:] = rng.normal(0, 0.1, (K, r - 1))
    trace = []
    for itn in range(iters):
        m, P, ll = _estep_dense(cl, W, D, mu)
        trace.append(ll)
        mc = m[cl["l"]]
        # (mu_k, w_k): weighted least squares with E[x x^T], x = [1, z]
        v = 1.0 / cl["J"]
        om = 1.0 / (D[k] + v)
        q = r + 1
        Gm = np.zeros((K, q, q))
        h = np.zeros((K, q))
        Gm[:, 0, 0] = np.bincount(k, om, K)
        h[:, 0] = np.bincount(k, om * cl["y"], K)
        for a_ in range(r):
            s = np.bincount(k, om * mc[:, a_], K)
            Gm[:, 0, 1 + a_] = s
            Gm[:, 1 + a_, 0] = s
            h[:, 1 + a_] = np.bincount(k, om * cl["y"] * mc[:, a_], K)
            for b_ in range(a_, r):
                s = np.bincount(k, om * (mc[:, a_] * mc[:, b_] + P[cl["l"], a_, b_]), K)
                Gm[:, 1 + a_, 1 + b_] = s
                Gm[:, 1 + b_, 1 + a_] = s
        wbar = W[~thin].mean(0) if r and (~thin).any() else np.zeros(r)
        for a_ in range(r):
            Gm[:, 1 + a_, 1 + a_] += 1 / TAU_W ** 2
            h[:, 1 + a_] += wbar[a_] / TAU_W ** 2
        Gm[:, 0, 0] += 1e-6
        sol = np.linalg.solve(Gm, h[..., None])[..., 0]
        mu, W = sol[:, 0], sol[:, 1:]
        # D_k: Newton steps on log D with pseudo-cells at the median
        e2 = (cl["y"] - mu[k] - (W[k] * mc).sum(1)) ** 2 + quad(W[k], P, cl["l"])
        D = _update_D(D, k, v, e2, K, thin)
        if r:
            W[thin] = W[~thin].mean(0) if (~thin).any() else 0.0
        mu[thin] = np.median(mu[~thin]) if (~thin).any() else 0.0
        if log and (itn % 10 == 9 or itn == iters - 1):
            log(f"      EM r={r} iter {itn + 1}: marginal loglik {ll:,.1f}")
    return Prior("dense", mu, D, W=W, name=f"dense r={r}"), trace


def _update_D(D, k, v, e2, K, thin, steps=4):
    Dm = float(np.median(D[~thin])) if (~thin).any() else float(np.median(D))
    for _ in range(steps):
        s = D[k] + v
        g = np.bincount(k, -1 / s + e2 / s ** 2, K) + D_PSEUDO * (-1 / D + Dm / D ** 2)
        hh = np.bincount(k, 1 / s ** 2 - 2 * e2 / s ** 3, K) + D_PSEUDO * (1 / D ** 2 - 2 * Dm / D ** 3)
        gt = D * g
        ht = D * g + D * D * hh
        step = np.where(ht < 0, -gt / ht, np.sign(gt) * 0.5)
        D = np.clip(D * np.exp(np.clip(step, -1, 1)), D_LO, D_HI)
    D[thin] = Dm
    return D


def _probit_P(a, b, c, d, m, v):
    kap = np.sqrt(1 + math.pi * a * a * v / 8)
    return c + (d - c) * sigmoid(a * (m - b) / kap)


def fit_items_filter(m, v, x, it, y, wt, c, d, group, I, a0, b0, beta, iters=60, tol=1e-7, pool=None, marginal=False,
                     var0=None):
    """Per-item a, b for P = c + (d - c) sigmoid(a (m - b) / kappa), kappa = sqrt(1 + pi a^2 v / 8), given
    the filter's predictive m, v per attempt (m shifted by the practice term beta x, beta refitted by a
    Fisher step per sweep): the penalised objective of fit_ab_once (b ~ N(b_G, 1),
    log a ~ N(log a_G, 0.5^2), log a in [log 0.2, log 4], group centres re-estimated three times, items with
    < 30 weighted rows at their group centre), solved by Fisher scoring. dz/db = -a / kappa and
    dz/da = (m - b) / kappa^3.

    pool=None (the default) is the rule above, unchanged. pool=("eb", s): empirical-Bayes partial pooling
    (the sparse-item-pooling study): the prior widths (tau_b, tau_la) start at (SD_B, SD_LA) and
    after each outer pass take one Laplace-EM step over the items with >= 30 rows, tau^2 = mean[(est - centre)^2 +
    posterior variance], bounded to [0.05, 3]; the prior is N(centre, (s tau)^2) for every item, and no item is
    overwritten with its centre (an item with no rows sits there by itself). `ok` still means >= 30 rows.

    marginal=False (the default) is all of the above, unchanged. marginal=True (requires pool; sparse-item-pooling
    README Addendum 3): each row is scored under the item-marginal predictive, v replaced by v + max(0, V_b + mu^2 V_la
    - 2 mu C) with mu = m + beta x - b, the item's Laplace covariance of (b, log a) from the previous outer pass's last
    sweep, held fixed (with its mu) within a pass and recomputed between passes; var0 = (V_b, V_la, C) starts it (None:
    zero extra variance in the first pass)."""
    group = np.asarray(group)
    G = int(group.max()) + 1
    n = np.bincount(it, wt, I)
    ok = n >= MIN_AB
    b, la = b0.copy(), np.log(np.clip(a0, 0.2, 4.0))
    bG, laG = np.zeros(G), np.zeros(G)
    ci, di = c[it], d[it]
    span = di - ci
    if pool is not None:
        assert pool[0] == "eb", pool
        s_pool = float(pool[1])
        tau_b, tau_la = SD_B, SD_LA
        pool_trace = []
    assert not marginal or pool is not None, "marginal requires pool"
    v_base = v
    var = None if var0 is None else tuple(np.asarray(q, float).copy() for q in var0)
    for _ in range(4):
        if pool is not None:
            sdb, sdl = s_pool * tau_b, s_pool * tau_la
        else:
            sdb, sdl = SD_B, SD_LA
        if marginal and var is not None:
            # the item-marginal predictive's extra variance per row, held for this pass (Addendum 3)
            mu0 = m + beta * x - b[it]
            v = v_base + np.maximum(var[0][it] + mu0 * mu0 * var[1][it] - 2 * mu0 * var[2][it], 0.0)
        for _ in range(iters):
            a = np.exp(la)
            ar, br = a[it], b[it]
            kap = np.sqrt(1 + math.pi * ar * ar * v / 8)
            mm = m + beta * x
            z = ar * (mm - br) / kap
            L = sigmoid(z)
            P = np.clip(ci + span * L, 1e-9, 1 - 1e-9)
            dPz = span * L * (1 - L)
            gz = wt * (y - P) / (P * (1 - P)) * dPz
            fz = wt * dPz * dPz / (P * (1 - P))
            zb = -ar / kap
            zl = ar * (mm - br) / kap ** 3
            gb = np.bincount(it, gz * zb, I) - (b - bG[group]) / sdb ** 2
            gl = np.bincount(it, gz * zl, I) - (la - laG[group]) / sdl ** 2
            hbb = np.bincount(it, fz * zb * zb, I) + 1 / sdb ** 2
            hll = np.bincount(it, fz * zl * zl, I) + 1 / sdl ** 2
            hbl = np.bincount(it, fz * zb * zl, I)
            det = hbb * hll - hbl * hbl
            sb = (hll * gb - hbl * gl) / det
            sl = (hbb * gl - hbl * gb) / det
            pinned = ((la <= LA_LO) & (sl < 0)) | ((la >= LA_HI) & (sl > 0))
            sb = np.where(pinned, gb / hbb, sb)
            sl = np.where(pinned, 0.0, sl)
            sb, sl = np.clip(sb, -1, 1), np.clip(sl, -0.5, 0.5)
            b = b + sb
            la = np.clip(la + sl, LA_LO, LA_HI)
            if max(np.abs(sb).max(), np.abs(sl).max()) < tol:
                break
        for _ in range(5):      # the practice slope, items held (a joint step overshoots: beta x and b trade off)
            a = np.exp(la)
            ar, br = a[it], b[it]
            kap = np.sqrt(1 + math.pi * ar * ar * v / 8)
            L = sigmoid(ar * (m + beta * x - br) / kap)
            P = np.clip(ci + span * L, 1e-9, 1 - 1e-9)
            dPz = span * L * (1 - L)
            zx = ar * x / kap
            beta += float(np.clip((wt * (y - P) / (P * (1 - P)) * dPz * zx).sum()
                                  / max((wt * dPz * dPz / (P * (1 - P)) * zx * zx).sum(), 1e-9), -0.5, 0.5))
        for g in range(G):
            sel = (group == g) & ok
            if sel.any():
                bG[g], laG[g] = b[sel].mean(), la[sel].mean()
        if pool is not None and ok.any():
            # one Laplace-EM step for the prior widths, over the items with own data; posterior variances from the
            # last scoring sweep's 2 x 2 penalised information (hll / det for b, hbb / det for log a)
            vb, vl = (hll / det)[ok], (hbb / det)[ok]
            tau_b = float(np.clip(np.sqrt(np.mean((b[ok] - bG[group][ok]) ** 2 + vb)), 0.05, 3.0))
            tau_la = float(np.clip(np.sqrt(np.mean((la[ok] - laG[group][ok]) ** 2 + vl)), 0.05, 3.0))
            pool_trace.append((tau_b, tau_la))
        if marginal:
            var = (hll / det, hbb / det, -hbl / det)
    if pool is not None:
        fit_items_filter.last_pool = {"s": s_pool, "tau_b": tau_b, "tau_la": tau_la, "trace": pool_trace}
        # the Laplace posterior covariance of (b, log a) per item, from the last scoring sweep's penalised information
        # (read only by estimator.calibrate(item_unc=...); sparse-item-pooling README Addendum 2)
        fit_items_filter.last_post = {"V_b": hll / det, "V_la": hbb / det, "C_bl": -hbl / det}
        none = n <= 0   # no rows: the mode is the centre; the last pass fitted them to the centre before its update
        b[none], la[none] = bG[group][none], laG[group][none]
        return np.exp(la), b, beta, ok
    b[~ok], la[~ok] = bG[group][~ok], laG[group][~ok]
    return np.exp(la), b, beta, ok


# Grading noise as evidence weight (row 424; David, 25 Nov 2026): off by default, and off the step below is today's, byte for byte
# (checks/test_grading_identity.py). grading.install_e3 sets them from the observation mechanism's settings; their
# values are fitted in the final calibration pass, not here.
#   GRADE_EPS0, GRADE_EPS1  a binary grade's false-pass and false-fail rates: the step reads the graded answer through
#                           that channel, P_obs = eps0 + (1 - eps0 - eps1) P, i.e. c and d mapped the same way (exact
#                           for a flip independent of the state).
#   GRADE_VAR               the variance that assessment and grader error add to a graded (fractional) answer on
#                           [0, 1]: the step's score and information are scaled by w = P(1 - P) / (P(1 - P) + GRADE_VAR),
#                           the quasi-likelihood weight when the grade's variance is the Bernoulli's plus that error.
# The item calibration stages (static_items, fit_items_filter) are not weighted: they fit c and d on the graded
# answers, so a binary channel is partly absorbed there (within CR_GRID_C / GRID_D) before the step sees it.
GRADE_EPS0 = 0.0
GRADE_EPS1 = 0.0
GRADE_VAR = 0.0
GRADE_FLOOR = 0.0   # a wrong answer's mean graded score under the anchored graded schemes (0: none)
GRADE_CEIL = 1.0    # a right answer's mean graded score (1: full marks)


def set_grading(eps0=0.0, eps1=0.0, var=0.0, floor=0.0, ceil=1.0):
    """Install the evidence weight (no arguments: off, today's step). floor and ceil: a wrong and a right answer's
    mean graded score, so the expected grade is floor + (ceil - floor) P (anchored graded schemes; 0 and 1 for
    binary, where the flip channel does this job)."""
    global GRADE_EPS0, GRADE_EPS1, GRADE_VAR, GRADE_FLOOR, GRADE_CEIL
    if not (0 <= eps0 < 0.5 and 0 <= eps1 < 0.5 and var >= 0 and 0 <= floor < ceil <= 1):
        raise ValueError(f"grading weight out of range: eps0 {eps0}, eps1 {eps1}, var {var}, floor {floor}, "
                         f"ceil {ceil}")
    GRADE_EPS0, GRADE_EPS1, GRADE_VAR = float(eps0), float(eps1), float(var)
    GRADE_FLOOR, GRADE_CEIL = float(floor), float(ceil)


# Each grading scheme read with its own likelihood (row 427; David, 25 Nov 2026): off by default, and off step() is
# today's, byte for byte (checks/test_grading_lik_identity.py). grading.install_e3_lik sets it from the observation
# mechanism (grading.respond draws from these same models); the settings are fitted in the final calibration pass.
# eta = a (S - b) is the answer's state margin; u_A ~ N(0, sd_assess^2) shifts an answer's latent (shared by its
# graders and criteria), u_G ~ N(0, sd_grader^2) shifts each grading of it; the response's own noise is logistic.
#   binary       P = eps0 + (1 - eps0 - eps1) [c + (d - c) E sigmoid(eta + u_A)]: the 4PL, with the assessment shift
#                integrated out and the grader's false-pass / false-fail channel on top (row 424's channel at
#                sd_assess 0).
#   categorical  Samejima's graded response model (Samejima 1969, Psychometrika Monograph 17): ordered categories
#                from one latent cut at fixed points, P(level >= k) = E sigmoid(eta + u_A + u_G - tau_k), the top cut
#                tau at 0 so the top category is what a right/wrong scheme scores right. Chosen over the partial
#                credit family because a letter grade is one judgement placed on one ordered scale (a cumulative,
#                "difference" model), not a sequence of steps; noise enters as the latent shift it is.
#   partial      the binomial-trials model (Andrich 1978, Br J Math Stat Psychol 31, 84-98; Rasch's binomial model):
#                POINTS criteria, each met when eta + u_A + u_G,j + e_j > 0, independent given the answer's shared
#                assessment shift; P(points = k) = E_A Binomial(k; POINTS, E_G sigmoid(eta + u_A + u_G)). Chosen
#                because a point here is a criterion met (a unit test passed, a rubric line satisfied), which is what
#                the row 413 corpus's Score is (the fraction of unit tests passed); the shared shift gives the
#                overdispersion (a beta-binomial-like spread) that a test or rubric's common cause produces. Full
#                credit is every criterion met, so it is a different, stricter event than a categorical top grade.
#   scalar       a censored-normal (Tobit; Tobin 1958, Econometrica 26, 24-36) score on [0, 1]: x = clip(sigmoid(eta +
#                u_A) + e, 0, 1), e ~ N(0, sd0^2 + sd_grader^2), integrated over u_A. Chosen over the beta (Ferrari &
#                Cribari-Neto 2004) because percentages and model scores take the bounds 0 and 1 exactly (a perfect
#                score is common), which a beta density cannot hold; the mean is the success probability.
# The step is assumed-density filtering by quadrature: the Gaussian predictive on S is multiplied by the likelihood
# on 40 Gauss-Hermite nodes and moment-matched, and the site is returned in step()'s form (precision J, value
# Sm + g / J). Inner expectations over u_A and u_G use 16 nodes each. A graded answer arrives on [0, 1] (y) and is
# read back as its level (categorical: round(y (cats - 1))) or points (partial: round(y points)).
GRADE_LIK = "off"
GRADE_LIK_PAR: dict = {}
_GH_S = np.polynomial.hermite_e.hermegauss(40)
_GH_U = np.polynomial.hermite_e.hermegauss(16)


def set_grading_lik(scheme="off", **par):
    """Install a scheme's likelihood (no arguments: off, today's step)."""
    global GRADE_LIK, GRADE_LIK_PAR
    if scheme not in ("off", "binary", "categorical", "partial", "scalar"):
        raise ValueError(f"grading likelihood {scheme!r}")
    if scheme != "off" and (GRADE_EPS0 or GRADE_EPS1 or GRADE_VAR):
        raise ValueError("set_grading (row 424's weight) and set_grading_lik are alternatives; clear one first")
    for k in ("sd_assess", "sd_grader", "eps0", "eps1"):
        if par.get(k, 0.0) < 0:
            raise ValueError(f"{k} < 0")
    if scheme == "scalar" and float(par.get("sd0", 0.1)) ** 2 + float(par.get("sd_grader", 0.0)) ** 2 <= 0:
        raise ValueError("scalar likelihood needs sd0 > 0 or sd_grader > 0 (a zero spread divides by zero)")
    GRADE_LIK, GRADE_LIK_PAR = scheme, dict(par)


def _expect_u(f, z, sd):
    """E f(z + u), u ~ N(0, sd^2), on _GH_U's nodes; z (...), returns (...)."""
    if sd <= 0:
        return f(z)
    x, w = _GH_U
    return (f(z[..., None] + sd * x) * (w / w.sum())).sum(-1)


def grade_lik(scheme, y, eta, par, c=None, d=None):
    """The likelihood of graded answers y (n, 1) at margins eta (n, Q)."""
    sA = float(par.get("sd_assess", 0.0))
    sG = float(par.get("sd_grader", 0.0))
    bias = float(par.get("bias", 0.0))     # grader severity: on the margin (categorical, partial), in score units (scalar)
    if scheme == "binary":
        p = _expect_u(sigmoid, eta, sA)
        if c is not None:
            p = c + (d - c) * p
        e0, e1 = float(par.get("eps0", 0.0)), float(par.get("eps1", 0.0))
        P = e0 + (1 - e0 - e1) * p
        return np.where(y >= 0.5, P, 1 - P)
    if scheme == "categorical":
        C = int(par.get("cats", 5))
        tau = -float(par.get("cat_step", 1.0)) * np.arange(C - 2, -1, -1, dtype=float)
        sd = math.sqrt(sA * sA + sG * sG)
        G = _expect_u(sigmoid, eta[..., None] + bias - tau, sd)                   # (n, Q, C-1): P(level >= k), k = 1..C-1
        one = np.ones(eta.shape + (1,))
        G = np.concatenate([one, G, 0 * one], -1)                           # P(level >= 0..C)
        lev = np.clip(np.rint(y * (C - 1)).astype(np.int64), 0, C - 1)
        lev = np.broadcast_to(lev, eta.shape)[..., None]
        return np.take_along_axis(G, lev, -1)[..., 0] - np.take_along_axis(G, lev + 1, -1)[..., 0]
    if scheme == "partial":
        M = int(par.get("points", 4))
        k = np.clip(np.rint(y * M), 0, M)
        xa, wa = _GH_U
        zA = eta[..., None] + bias + (sA * xa if sA > 0 else np.zeros(1))
        pc = np.clip(_expect_u(sigmoid, zA, sG), 1e-12, 1 - 1e-12)            # (n, Q, A)
        from scipy.special import gammaln
        lc = gammaln(M + 1) - gammaln(k + 1) - gammaln(M - k + 1)
        kk = k[..., None]
        pm = np.exp(lc[..., None] + kk * np.log(pc) + (M - kk) * np.log1p(-pc))
        return (pm * (wa / wa.sum())).sum(-1) if sA > 0 else pm[..., 0]
    if scheme == "scalar":
        from scipy.special import ndtr
        sig = math.sqrt(float(par.get("sd0", 0.1)) ** 2 + sG * sG)
        xa, wa = _GH_U
        mu = sigmoid(eta[..., None] + (sA * xa if sA > 0 else np.zeros(1))) + bias  # (n, Q, A)
        yy = y[..., None]
        dens = np.exp(-0.5 * ((yy - mu) / sig) ** 2) / (sig * math.sqrt(2 * math.pi))
        L = np.where(yy <= 0.0, ndtr((0.0 - mu) / sig), np.where(yy >= 1.0, 1 - ndtr((1.0 - mu) / sig), dens))
        return (L * (wa / wa.sum())).sum(-1) if sA > 0 else L[..., 0]
    raise ValueError(scheme)


_DENSE_N = 4001


def _step_lik(ai, bi, ci, di, Sm, v, y):
    """The assumed-density step under GRADE_LIK's likelihood (quadrature on the predictive N(Sm, v))."""
    x, w = _GH_S
    w = w / w.sum()
    sd = np.sqrt(np.maximum(v, 1e-12))
    S = Sm[:, None] + sd[:, None] * x[None, :]
    eta = ai[:, None] * (S - bi[:, None])
    y2 = np.asarray(y, float)[:, None]
    cc = None if GRADE_LIK != "binary" else np.asarray(ci, float)[:, None]
    dd = None if GRADE_LIK != "binary" else np.asarray(di, float)[:, None]
    L = np.maximum(grade_lik(GRADE_LIK, y2, eta, GRADE_LIK_PAR, cc, dd), 1e-300)
    W = w[None, :] * L
    Z = W.sum(1)
    mp = (W * S).sum(1) / Z
    vp = (W * (S - mp[:, None]) ** 2).sum(1) / Z
    # A likelihood narrower than the node spacing puts the posterior on one or two nodes, and the moments collapse
    # (independent review, 26 Nov). Rows whose weights concentrate (effective nodes below 8) are redone on a dense
    # uniform grid over the predictive's +-8 SD, weighted by its density.
    ess = Z ** 2 / np.maximum((W ** 2).sum(1), 1e-300)
    bad = np.nonzero(ess < 8)[0]
    if bad.size:
        u = np.linspace(-8.0, 8.0, _DENSE_N)
        Sb = Sm[bad, None] + sd[bad, None] * u[None, :]
        eb = ai[bad, None] * (Sb - bi[bad, None])
        Lb = grade_lik(GRADE_LIK, y2[bad], eb, GRADE_LIK_PAR, None if cc is None else cc[bad],
                       None if dd is None else dd[bad])
        Wb = np.exp(-0.5 * u ** 2)[None, :] * np.maximum(Lb, 1e-300)
        Zb = Wb.sum(1)
        mp[bad] = (Wb * Sb).sum(1) / Zb
        vp[bad] = (Wb * (Sb - mp[bad, None]) ** 2).sum(1) / Zb
    vv = np.maximum(v, 1e-12)
    J = np.maximum(1.0 / np.maximum(vp, 1e-12) - 1.0 / vv, 1e-12)
    g = (mp - Sm) * (1.0 / vv + J)
    return g, J


def step(ai, bi, ci, di, Sm, v, y, adf):
    """(g, J): the pseudo-measurement of the linear predictor is precision J at value Sm + g / J.

    Laplace: score and Fisher information of the plain 4PL at the point Sm.
    Moment matching: score g_o and observed information J_o of the probit-integrated likelihood
    P = c + (d - c) sigmoid(a (Sm - b) / kappa), kappa = sqrt(1 + pi a^2 v / 8), in the predictive mean;
    J = J_o / (1 - v J_o) and g = g_o J / J_o, so the posterior of S is the moment-matched Gaussian
    (mean Sm + v g_o, variance v - v^2 J_o) and the value stays at Sm + g_o / J_o.

    With the grading weight on (GRADE_EPS0, GRADE_EPS1, GRADE_VAR above): the channel maps c and d first; the variance
    weight scales the score and the information (Laplace: of the fractional-Bernoulli score, whose y may be a graded
    fraction; moment matching: g_o and J_o before the moment-matching transform)."""
    if GRADE_LIK != "off":
        return _step_lik(ai, bi, ci, di, Sm, v, y)
    if GRADE_EPS0 or GRADE_EPS1 or GRADE_VAR or GRADE_FLOOR or GRADE_CEIL != 1.0:
        return _step_graded(ai, bi, ci, di, Sm, v, y, adf)
    if not adf:
        L0 = sigmoid(ai * (Sm - bi))
        P0 = np.clip(ci + (di - ci) * L0, 1e-9, 1 - 1e-9)
        dP = (di - ci) * ai * L0 * (1 - L0)
        g = np.where(y == 1, dP / P0, -dP / (1 - P0))
        J = dP * dP / (P0 * (1 - P0)) + 1e-12
        return g, J
    kap = np.sqrt(1 + math.pi * ai * ai * np.maximum(v, 0) / 8)
    kk = ai / kap
    L = sigmoid(ai * (Sm - bi) / kap)
    P = np.clip(ci + (di - ci) * L, 1e-9, 1 - 1e-9)
    dPdS = (di - ci) * L * (1 - L) * kk
    d2P = (di - ci) * L * (1 - L) * ((1 - L) - L) * kk * kk
    g_o = (y - P) / (P * (1 - P)) * dPdS
    Jo = dPdS * dPdS * (y / P ** 2 + (1 - y) / (1 - P) ** 2) - d2P * (y / P - (1 - y) / (1 - P))
    vv = np.maximum(v, 1e-12)
    Jo = np.clip(Jo, 1e-12, 0.95 / vv)
    J = Jo / (1 - vv * Jo)
    return g_o * J / Jo, J


def _step_graded(ai, bi, ci, di, Sm, v, y, adf):
    """step with the grading weight (row 424): the channel on c and d, then the variance weight on score and
    information. At eps 0 and var 0 it is the same arithmetic as step's but is never called there."""
    s_ = 1.0 - GRADE_EPS0 - GRADE_EPS1
    ci = GRADE_EPS0 + s_ * ci
    di = GRADE_EPS0 + s_ * di
    if GRADE_FLOOR or GRADE_CEIL != 1.0:   # E[grade] = floor + (ceil - floor) P: wrong and right answers' means
        ci = GRADE_FLOOR + (GRADE_CEIL - GRADE_FLOOR) * ci
        di = GRADE_FLOOR + (GRADE_CEIL - GRADE_FLOOR) * di
    y = np.asarray(y, float)
    if not adf:
        L0 = sigmoid(ai * (Sm - bi))
        P0 = np.clip(ci + (di - ci) * L0, 1e-9, 1 - 1e-9)
        dP = (di - ci) * ai * L0 * (1 - L0)
        wv = P0 * (1 - P0) / (P0 * (1 - P0) + GRADE_VAR)
        g = wv * (y - P0) / (P0 * (1 - P0)) * dP
        J = wv * dP * dP / (P0 * (1 - P0)) + 1e-12
        return g, J
    kap = np.sqrt(1 + math.pi * ai * ai * np.maximum(v, 0) / 8)
    kk = ai / kap
    L = sigmoid(ai * (Sm - bi) / kap)
    P = np.clip(ci + (di - ci) * L, 1e-9, 1 - 1e-9)
    dPdS = (di - ci) * L * (1 - L) * kk
    d2P = (di - ci) * L * (1 - L) * ((1 - L) - L) * kk * kk
    wv = P * (1 - P) / (P * (1 - P) + GRADE_VAR)
    g_o = wv * (y - P) / (P * (1 - P)) * dPdS
    Jo = wv * (dPdS * dPdS * (y / P ** 2 + (1 - y) / (1 - P) ** 2) - d2P * (y / P - (1 - y) / (1 - P)))
    vv = np.maximum(v, 1e-12)
    Jo = np.clip(Jo, 1e-12, 0.95 / vv)
    J = Jo / (1 - vv * Jo)
    return g_o * J / Jo, J
