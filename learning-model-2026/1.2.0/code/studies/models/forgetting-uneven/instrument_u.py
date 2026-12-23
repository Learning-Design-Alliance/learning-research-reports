"""
The instrument and the planted worlds of forgetting-uneven (the registration is uneven.py's docstring).

Builds on forgetting-timescales (studies/models/forgetting-timescales/instrument.py): its gap bins, corpus designs,
fixed-effect sums (Gaure 2013 alternating projections), learner-group bootstrap and its TWO trace are reused
unchanged. What is new: per driver Z (a 0/1 split of the rows), the driver's logit-scale divergence over the gap,
read with learner-by-gap-band and item fixed effects, so a learner's own forgetting rate cannot pass for a driver's.
No file is written here.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "forgetting-timescales"))
import instrument as I  # noqa: E402

DAY = I.DAY
BAND_OF_BIN = np.array([0, 1, 1, 1, 1, 1, 2, 2, 3, 3, 4, 4])     # B0 60-200 s | B1 200 s-0.7 d | B2 0.7-7 d |
NBAND = 5                                                         # B3 7-69 d | B4 69-694 d (not read)
FIRST_BIN = {0: 0, 1: 1, 2: 6, 3: 8, 4: 10}
READ_BAND = 3
M = 0.15            # logit margin (registered; basis in uneven.py)
K_RATE = 4.0        # planted rate world: the Z = 1 side's gap counts 4x (time constants a quarter)
LAM = -0.3          # planted level effect of a driver (logit)
LNP_COEF = 0.25    # planted log prior-count effect (forgetting-timescales)
UNITS = 20          # identifiability screen units (10 learner groups each)
B = 200
MIN_ROWS, MIN_LEARNERS = 300, 30

DRIVERS = {"duolingo": ["DIFF", "PRAC", "LEXLEN", "POSV"],
           "xes3g5m": ["DIFF", "PRAC", "TYPE"],
           "bridge06": ["DIFF", "PRAC", "EFFORT"],
           "assist17": ["DIFF", "PRAC", "TYPE", "EFFORT"]}
ITEM_LEVEL = {"DIFF", "TYPE", "LEXLEN", "POSV"}
Z1_SIDE = {"DIFF": "harder items", "PRAC": "less practised components", "TYPE": "selected-response items",
           "LEXLEN": "longer words", "POSV": "verbs (against nouns)", "EFFORT": "slower (more effortful) encoding"}


def lgt(p):
    return I.lgt(p)


# ------------------------------------------------------------------------------------------------ drivers
def _wmedian(v):
    v = v[np.isfinite(v)]
    return float(np.median(v)) if len(v) else np.nan


def drivers(C, y, grp, which):
    """Z per driver on every row: 1, 0 or NaN. DIFF is cross-fitted (item means from the other half of learner
    groups), so a row's own outcome never sets its own split. Medians are taken over the read rows (C.P)."""
    D = C.D
    P = C.P
    Z = {}
    for d in which:
        if d == "DIFF":
            half = grp % 2
            item = D["item"]
            ni = int(item.max()) + 1
            z = np.full(len(item), np.nan)
            # undelayed rows only (first attempts, rows outside the gap bins, band 0): an item met mostly after long
            # gaps would otherwise look hard because of forgetting, and DIFF would borrow another driver's rate
            # (RATE:PRAC read DIFF at +.13 on xes3g5m, 12 Dec, before this)
            und = (C.gb < 0) | (BAND_OF_BIN[np.maximum(C.gb, 0)] == 0)
            for h in (0, 1):
                o = (half != h) & und
                s = np.bincount(item[o], weights=y[o], minlength=ni)
                c = np.bincount(item[o], minlength=ni).astype(float)
                mu = np.where(c >= 20, s / np.maximum(c, 1), np.nan)
                z[half == h] = mu[item[half == h]]
            med = _wmedian(z[P])
            Z[d] = np.where(np.isfinite(z), (z < med).astype(float), np.nan)
        elif d == "PRAC":
            med = float(np.median(D["npri"][P]))
            Z[d] = (D["npri"] < med).astype(float)
        elif d == "TYPE":
            Z[d] = D["type"].astype(float)
        elif d == "POSV":
            Z[d] = D["posv"].astype(float)
        elif d == "LEXLEN":
            z = np.full(len(P), np.nan)
            L = D["lexlen"].astype(float)
            for g in np.unique(D["lang"]):
                m = D["lang"] == g
                med = np.median(L[m & P])
                z[m] = (L[m] > med).astype(float)
            Z[d] = z
        elif d == "EFFORT":
            dur = D["dur"].astype(float)
            prev = D["prev"].astype(np.int64)
            ld = np.where(dur > 0, np.log(np.maximum(dur, 1e-3)), np.nan)
            item = D["item"]
            ni = int(item.max()) + 1
            ok = np.isfinite(ld)
            # item median of log time, by sorting (exact)
            med = np.full(ni, np.nan)
            o = np.lexsort((ld[ok], item[ok]))
            it, vv = item[ok][o], ld[ok][o]
            cuts = np.flatnonzero(np.r_[True, it[1:] != it[:-1], True])
            for a, b in zip(cuts[:-1], cuts[1:]):
                med[it[a]] = vv[(a + b - 1) // 2] if (b - a) % 2 else 0.5 * (vv[(a + b) // 2 - 1] + vv[(a + b) // 2])
            has = (prev >= 0)
            pp = np.maximum(prev, 0)
            rel = np.where(has & ok[pp], ld[pp] - med[item[pp]], np.nan)
            Z[d] = np.where(np.isfinite(rel), (rel > 0).astype(float), np.nan)
        else:
            raise KeyError(d)
    return Z


def z_true_diff(C, e_item):
    """The planted DIFF side: the item's planted effect below its median over items that occur in the read rows."""
    item = C.D["item"]
    used = np.unique(item[C.P])
    med = np.median(e_item[used])
    return (e_item[item] < med).astype(float)


# ------------------------------------------------------------------------------------------------ worlds
def f_two(g):
    return I.f_world("TWO", g)


def expected_R(C, k=K_RATE):
    """R a pure rate world gives on this design's band midpoints (target of the RATE world in the screen)."""
    g0, g3 = band_mid(C, 0), band_mid(C, READ_BAND)
    return float(I.AMP * ((f_two(k * g3) - f_two(g3)) - (f_two(k * g0) - f_two(g0))))


def band_mid(C, b):
    g = C.D["gap"].astype(float)
    m = C.P & (BAND_OF_BIN[np.maximum(C.gb, 0)] == b) & (C.gb >= 0)
    return float(np.exp(np.log(g[m]).mean()))


MF_BANDS = (1, 2, 3)


def template(C, k=K_RATE):
    """The rate world's divergence at each of MF_BANDS against band 0, on this design's band midpoints, scaled so
    band 3's is 1. It is set by the planted trace and K_RATE before any outcome is read."""
    g = C.D["gap"].astype(float)
    band = np.where(C.gb >= 0, BAND_OF_BIN[np.maximum(C.gb, 0)], -1)
    dv = lambda m: float(np.mean(I.AMP * (f_two(k * g[m]) - f_two(g[m]))))  # noqa: E731
    d0 = dv(C.P & (band == 0))
    t = np.array([dv(C.P & (band == b)) - d0 for b in MF_BANDS])
    return t / t[-1]


def amp_alpha(C, k=K_RATE):
    """The amplitude change that matches the rate world's R on this design (the decay-law pair)."""
    g0, g3 = band_mid(C, 0), band_mid(C, READ_BAND)
    return float(expected_R(C, k) / (I.AMP * (f_two(g3) - f_two(g0))))


def plant(C, world, seed, which):
    """Planted outcome: logit = a_u + e_item + .25 log1p(npri) + AMP f_TWO(g') on re-attempts + LEVEL after an
    error (forgetting-timescales' base) + driver terms. Worlds:
      LEVEL      every driver adds LAM to the logit on its Z = 1 side (item drivers: absorbed by the item effect)
      RATE:d     driver d's Z = 1 side forgets with its gap x K_RATE and no level; the others as in LEVEL
      LRH:d      no driver rate; learners whose share of d's Z = 1 rows is above the median forget with gap x K_RATE
                 (a learner-specific rate correlated with the driver); the drivers as in LEVEL
      AMP:d      driver d's Z = 1 side has trace amplitude x (1 + alpha), alpha matched to RATE:d's R, no level
    DIFF's planted side is the planted item effect (z_true_diff); every other driver's planted side is its observed
    split (design columns)."""
    D = C.D
    rng = np.random.default_rng([seed, sum(map(ord, world)) * 7919 % 10**6, 11])
    user, item = D["user"], D["item"]
    n = len(user)
    a = rng.normal(1.0, 0.8, int(user.max()) + 1)[user]
    e_item = rng.normal(0.0, 0.7, int(item.max()) + 1)
    e = e_item[item]
    base = a + e + LNP_COEF * np.log1p(np.minimum(D["npri"], 50))
    D["hist_planted"] = (1 / (1 + np.exp(-(a + e)))).astype(np.float32)
    # planted sides
    Zobs = drivers(C, np.zeros(n, np.float32), C.grp, [d for d in which if d != "DIFF"])
    Zt = {d: np.nan_to_num(Zobs[d]) for d in Zobs}
    if "DIFF" in which:
        Zt["DIFF"] = z_true_diff(C, e_item)
    kind, _, dd = world.partition(":")
    lvl = np.zeros(n)
    for d in which:
        if not (kind in ("RATE", "AMP") and d == dd):
            lvl += LAM * Zt[d]
    kfac = np.ones(n)
    amp = np.full(n, I.AMP)
    if kind == "RATE":
        kfac = np.where(Zt[dd] > 0, K_RATE, 1.0)
    elif kind == "LRH":
        share = np.bincount(user[C.P], weights=Zt[dd][C.P], minlength=int(user.max()) + 1) / np.maximum(
            np.bincount(user[C.P], minlength=int(user.max()) + 1), 1)
        hi = share > np.median(share[np.bincount(user[C.P], minlength=len(share)) > 0])
        kfac = np.where(hi[user], K_RATE, 1.0)
    elif kind == "AMP":
        amp = np.where(Zt[dd] > 0, I.AMP * (1 + amp_alpha(C)), I.AMP)
    gap = D["gap"].astype(float)
    rea = np.isfinite(gap) & (D["prev"] >= 0) if not D["duo"] else np.isfinite(gap)
    y = np.zeros(n, np.float32)
    order, cuts = C.order
    prev = D["prev"]
    u01 = rng.random(n)
    for s, t in zip(cuts[:-1], cuts[1:]):
        idx = order[s:t]
        pr = prev[idx]
        pe = np.where(pr >= 0, 1.0 - y[np.maximum(pr, 0)], 0.0)
        g = np.nan_to_num(gap[idx], nan=1e12) * kfac[idx]
        tr = np.where(rea[idx], amp[idx] * f_two(g), 0.0)
        z = base[idx] + tr + lvl[idx] + I.LEVEL * pe
        y[idx] = (u01[idx] < 1 / (1 + np.exp(-z))).astype(np.float32)
    return y


# ------------------------------------------------------------------------------------------------ FE logit
# The fit now lives in shared/fe_logit.py (13 Dec 2026, memory 1(b) follow-up 3): this file's rule (relative deviance
# change < 1e-6, 3 warm-started projection sweeps per step, eta clipped at +-15 with the weight floored at 1e-6) reached
# its cap on xes3g5m's real outcome (practice-spacing) and diverged on Duolingo's (here). fe_logit below delegates to
# it; GLM_ITERS is its cap, read at call time. The old fit is kept as fe_logit_v1, unchanged, so the reads committed
# before 13 Dec can be reproduced exactly (studies/models/forgetting-duolingo/out/fit-check.json compares the two).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))
import fe_logit as FL  # noqa: E402

GLM_ITERS = FL.MAXIT
GLM_ITERS_V1, GLM_TOL, SWEEPS, WARM_SWEEPS = 25, 1e-6, 6, 3


def fe_logit(X, y, fes, grp):
    """Logit with high-dimensional fixed effects (shared/fe_logit.py). Returns beta, per-group X'WX and X'Wz at
    convergence, and the IRLS steps used (== GLM_ITERS when it did not converge)."""
    return FL.fe_logit(X, y, fes, grp, I.G, maxit=GLM_ITERS)


def _wdemean(M, w, invs, cnts_w, sweeps):
    """Weighted alternating projections (Gaure 2013; weighted as in Stammann 2018's IRLS for FE GLMs)."""
    for _ in range(sweeps):                     # in place: the caller passes an array it owns
        for inv, cw in zip(invs, cnts_w):
            S = np.stack([np.bincount(inv, weights=w * M[:, j], minlength=len(cw)) for j in range(M.shape[1])], 1)
            M -= (S / np.maximum(cw, 1e-12)[:, None])[inv]
    return M


def fe_logit_v1(X, y, fes, grp):
    """THE FIT BEFORE 13 DEC 2026 (kept to reproduce committed reads; use fe_logit). Logit with high-dimensional fixed
    effects by IRLS with weighted demeaning (Stammann 2018); y may be a
    share (fractional logit, Duolingo's p_recall). Returns the coefficients and, per learner group, the weighted
    normal equations at convergence (the bootstrap's one-step linearisation)."""
    invs = []
    for fe in fes:
        _, inv = np.unique(np.asarray(fe), return_inverse=True)
        invs.append(inv)
    n, p = X.shape
    eta = np.full(n, float(lgt(np.clip(y.mean(), .02, .98))))
    beta = np.zeros(p)
    dev_old = np.inf
    fe_part = None
    for it in range(GLM_ITERS_V1):
        mu = 1 / (1 + np.exp(-eta))
        w = np.clip(mu * (1 - mu), 1e-6, None)
        z = eta + (y - mu) / w
        cnts_w = [np.bincount(inv, weights=w) for inv in invs]
        # warm start: the previous iteration's fixed-effect part lies in the fixed effects' span, so starting the
        # projections from the raw columns minus it reaches the same weighted projection in fewer sweeps. In place,
        # with one n x p temporary, so a 2.5M-row design stays near four copies (a Duolingo plant reached 7.9 GB).
        Md = np.c_[X, z]
        if fe_part is not None:
            Md -= fe_part
        Md = _wdemean(Md, w, invs, cnts_w, 2 * SWEEPS if fe_part is None else WARM_SWEEPS)
        if fe_part is None:
            fe_part = np.c_[X, z]
        else:
            fe_part[:, :-1] = X
            fe_part[:, -1] = z
        fe_part -= Md
        Xd, zd = Md[:, :-1], Md[:, -1]
        A = (Xd * w[:, None]).T @ Xd
        beta = np.linalg.lstsq(A + 1e-9 * np.eye(p), (Xd * w[:, None]).T @ zd, rcond=None)[0]
        resid = zd - Xd @ beta
        eta = np.clip(z - resid, -15, 15)
        mu = 1 / (1 + np.exp(-eta))
        dev = -2 * np.sum(y * np.log(np.clip(mu, 1e-12, 1)) + (1 - y) * np.log(np.clip(1 - mu, 1e-12, 1)))
        if abs(dev - dev_old) / (abs(dev) + 0.1) < GLM_TOL:
            break
        dev_old = dev
    G = I.G
    XtX = np.zeros((G, p, p))
    Xty = np.zeros((G, p))
    o = np.argsort(grp, kind="stable")
    cuts = np.searchsorted(grp[o], np.arange(G + 1))
    for gi in range(G):
        r = o[cuts[gi]:cuts[gi + 1]]
        if len(r):
            Xg = Xd[r] * w[r, None]
            XtX[gi] = Xg.T @ Xd[r]
            Xty[gi] = Xg.T @ zd[r]
    return beta, XtX, Xty, it + 1


# ------------------------------------------------------------------------------------------------ the instrument
def positivity(C, which):
    """Counts only (no outcome): rows and learners per driver side in B0 and the read band. DIFF's split needs an
    outcome, so its count is the rows whose item has 20 or more undelayed rows in the other half (the split is near half)."""
    D = C.D
    band = np.where(C.gb >= 0, BAND_OF_BIN[np.maximum(C.gb, 0)], -1)
    Z = drivers(C, np.zeros(len(D["user"]), np.float32), C.grp, [d for d in which if d != "DIFF"])
    out = {}
    for d in which:
        rec = {}
        if d == "DIFF":
            half = C.grp % 2
            item = D["item"]
            ok = np.zeros(len(item), bool)
            und = (C.gb < 0) | (BAND_OF_BIN[np.maximum(C.gb, 0)] == 0)
            for h in (0, 1):
                c = np.bincount(item[(half != h) & und], minlength=int(item.max()) + 1)
                ok[half == h] = c[item[half == h]] >= 20
            for b in (0, READ_BAND):
                m = C.P & (band == b) & ok
                rec[f"B{b}_defined"] = [int(m.sum()), int(len(np.unique(D["user"][m])))]
        else:
            for b in (0, READ_BAND):
                for side in (0, 1):
                    m = C.P & (band == b) & (Z[d] == side)
                    rec[f"B{b}_Z{side}"] = [int(m.sum()), int(len(np.unique(D["user"][m])))]
        out[d] = rec
    return out


def run(C, y, which, seed=0, fe_mode="lb", rows_mask=None, units=False, spj=False):
    """The driver read. Rows: re-attempts in a gap bin (C.P). Fixed effects: learner x gap band and item (fe_mode
    'lb'), or learner and item ('l', diagnostic). Columns: bin dummies within band (all bins in mode 'l'); per driver
    Z, Z x band b (b = 1..4) and, where Z is undefined on some rows, missing x band; the previous outcome and log
    prior count. A logit with these fixed effects (fe_logit). R_d = the Z x band-3 coefficient: driver d's logit
    divergence at 7-69 days against 60-200 s, within learner-band and item. Negative R: the Z = 1 side forgets more."""
    D = C.D
    C.cov = I.covariates(D, y)
    py, lnp, lo, perr = C.cov
    grp = C.grp
    Z = drivers(C, y, grp, which)
    rmask = C.P if rows_mask is None else (C.P & rows_mask)
    rows = np.flatnonzero(rmask)
    gb = C.gb[rows]
    band = BAND_OF_BIN[gb]
    cols, names = [], []
    for j in range(1, I.NB):
        if fe_mode == "l" or j not in FIRST_BIN.values():
            cols.append((gb == j).astype(float))
            names.append(f"g{j}")
    # within-band log-gap slope and curvature, per band (a driver whose rows sit at longer gaps inside a 3x-wide
    # bin would otherwise borrow the curve's drop as a rate: the floor's first run, 12 Dec, PRAC on xes3g5m)
    lg = np.log(D["gap"][rows].astype(float))
    for b in range(NBAND):
        mb = band == b
        cb = lg[mb].mean() if mb.any() else 0.0
        cols += [(lg - cb) * mb, (lg - cb) ** 2 * mb]
        names += [f"lg{b}", f"lg2{b}"]
    for d in which:
        z = Z[d][rows]
        zz = np.nan_to_num(z)
        miss = ~np.isfinite(z)
        cols.append(zz)
        names.append(f"{d}")
        for b in range(1, NBAND):
            cols.append(zz * (band == b))
            names.append(f"{d}x{b}")
        if miss.any():
            cols.append(miss.astype(float))
            names.append(f"{d}m")
            for b in range(1, NBAND):
                cols.append(miss * (band == b))
                names.append(f"{d}mx{b}")
    cols += [np.nan_to_num(py[rows]), lnp[rows]]
    names += ["prev", "lnp"]
    X = np.stack(cols, 1)
    yr = y[rows].astype(float)
    u = D["user"][rows].astype(np.int64)
    fe_l = u * NBAND + band if fe_mode == "lb" else u
    fes = [fe_l, D["item"][rows]]
    beta, XtX, Xty, iters = fe_logit(X, yr, fes, grp[rows])
    rng = np.random.default_rng(seed + 4421)
    _, reps = I.boot(XtX, Xty, rng, nb=B)
    shift = np.zeros_like(beta)
    if spj:
        # split-panel jackknife (Dhaene & Jochmans 2015): each learner-band cell's rows split in time order into a
        # first and a second half, the model refitted on each, beta_SPJ = 2 beta - (beta_A + beta_B) / 2. It removes
        # the O(1/T) incidental-parameter bias of the fixed-effect logit, which on thin long-gap cells passed to the
        # driver x band terms (+.05 to +.08 in a level-only world on xes3g5m, 12 Dec, before any registration).
        o = np.lexsort((np.arange(len(rows)), fe_l))
        fo = fe_l[o]
        st = np.flatnonzero(np.r_[True, fo[1:] != fo[:-1]])
        size = np.diff(np.r_[st, len(o)])
        rank = np.arange(len(o)) - np.repeat(st, size)
        second = np.empty(len(rows), bool)
        second[o] = rank >= np.repeat((size + 1) // 2, size)
        bh = []
        for h in (False, True):
            mh = second == h
            bb, _, _, _ = fe_logit(X[mh], yr[mh], [f[mh] for f in fes], grp[rows][mh])
            bh.append(bb)
        shift = (beta - 0.5 * (bh[0] + bh[1]))
    b0 = beta + shift
    reps = reps + shift
    tmpl = template(C)
    res = {"n_rows": int(len(rows)), "fe_mode": fe_mode, "glm_iters": iters, "template": [float(x) for x in tmpl],
           "drivers": {}}
    for d in which:
        z = Z[d][rows]
        defn = np.isfinite(z)
        cnt = {}
        ok = True
        for b in (0, READ_BAND):
            for side in (0, 1):
                m = defn & (band == b) & (z == side)
                nl = int(len(np.unique(u[m])))
                cnt[f"B{b}_Z{side}"] = [int(m.sum()), nl]
                ok &= m.sum() >= MIN_ROWS and nl >= MIN_LEARNERS
        if not ok:
            res["drivers"][d] = {"positivity": False, "counts": cnt, "R": None, "absR_lo": 0.0, "absR_hi": 1e9}
            continue

        def conv(bv, b):
            return bv[..., names.index(f"{d}x{b}")]
        # matched filter: the divergences at bands 1-3 projected onto the rate world's band pattern (template t,
        # scaled so t_3 = 1), weighted by their bootstrap covariance. R is then in band-3 units, and bands 1-2
        # (most of the rows) add precision. Under a level-only world every divergence is 0, so R is 0 whatever t is.
        Dl = np.array([float(conv(b0, b)) for b in MF_BANDS])
        Dr = np.stack([conv(reps, b) for b in MF_BANDS], 1)
        S = np.cov(Dr, rowvar=False) + 1e-12 * np.eye(len(MF_BANDS))
        Si_t = np.linalg.solve(S, tmpl)
        wts = Si_t / float(tmpl @ Si_t)
        R0 = float(wts @ Dl)
        Rr = Dr @ wts
        lo_, hi_ = np.percentile(Rr, [2.5, 97.5])
        r3 = conv(reps, READ_BAND)
        rec = {"positivity": True, "counts": cnt, "R": R0, "ci": [float(lo_), float(hi_)],
               "weights": [float(x) for x in wts],
               "R_band3": float(conv(b0, READ_BAND)), "ci_band3": [float(x) for x in np.percentile(r3, [2.5, 97.5])],
               "absR_lo": float(0.0 if lo_ <= 0 <= hi_ else min(abs(lo_), abs(hi_))),
               "absR_hi": float(max(abs(lo_), abs(hi_))),
               "delta_by_band": {f"B{b}": float(conv(b0, b)) for b in range(1, NBAND)}}
        if d not in ITEM_LEVEL:
            rec["level_B0_logit"] = float(b0[names.index(d)])
        if units:
            ug = np.arange(I.G) % UNITS
            vals = []
            for k in range(UNITS):
                gi = np.flatnonzero(ug == k)
                bu = I.solve(XtX[gi], Xty[gi]) + shift
                vals.append(float(wts @ np.array([float(conv(bu, b)) for b in MF_BANDS])))
            rec["unit_R"] = vals
        res["drivers"][d] = rec
    return res


def verdict(c, d, r, rate_sign_required=None):
    """Three-way string for driver d on corpus c from its read r (rules in uneven.py)."""
    if not r.get("positivity"):
        return f"{d}: UNANSWERABLE ON POSITIVITY ({c})"
    if r["absR_lo"] >= M:
        side = "FASTER" if r["R"] < 0 else "SLOWER"
        return f"{d} CHANGES THE RATE OF FORGETTING: {Z1_SIDE[d].upper()} FORGET {side} ({c})"
    if r["absR_hi"] <= M:
        return f"{d} MOVES LEVEL, NOT RATE ({c})"
    return f"{d}: LEVEL VERSUS RATE NOT SEPARATED ({c})"
