"""
The instrument and the planted worlds of forgetting-timescales (the registration is timescales.py's docstring).

Everything here takes a corpus design (extract.py) and an outcome vector y (real, or planted by plant()) and returns
the statistics the verdicts read. No file is written here.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import least_squares

DAY = 86400.0
EDGES = np.array([60, 200, 600, 2000, 6000, 2e4, 6e4, 2e5, 6e5, 2e6, 6e6, 2e7, 6e7], float)
NB = len(EDGES) - 1                     # 12 gap bins; bin 0 [60 s, 200 s) is the reference
S1, S2 = (6, 7), (9,)                   # slow windows: 0.7-7 days against 23-69 days
ABS_REF_MAX = 6000.0                    # absence below 100 minutes is the absence reference
G = 200                                 # learner groups (cluster bootstrap unit)
B = 300                                 # bootstrap replicates
SPLITS = 10                             # cross-fitting halvings of the groups
MIN_BIN_ROWS, MIN_BIN_LEARNERS = 300, 30
DECISIVE = 10.0                         # out-of-sample GLS chi-square difference
MARGIN = 0.01                           # slow-window drops, probability points
LR_MARGIN = 0.03                        # change of the error arm's logit gap per decade of delay


def lgt(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


# ------------------------------------------------------------------------------------------------ design helpers
def gbin(g):
    b = np.searchsorted(EDGES, g, side="right") - 1
    b = np.where(np.isfinite(g) & (g >= EDGES[0]) & (g < EDGES[-1]), b, -1)
    return b


def groups_of(user, seed=20261212):
    nu = int(user.max()) + 1
    perm = np.random.default_rng(seed).permutation(nu)
    return (perm[user] % G).astype(np.int32)


def rank_order(D):
    """Rows grouped by their position in the (learner, component) chain, for sequential planting."""
    n = len(D["prev"])
    depth = np.zeros(n, np.int32)
    prev = D["prev"]
    # rows are time sorted within learner, so prev < row; one forward pass gives the chain depth
    has = np.flatnonzero(prev >= 0)
    for i in has:          # numba-free but O(n); called once per corpus and cached
        depth[i] = depth[prev[i]] + 1
    order = np.argsort(depth, kind="stable")
    cuts = np.flatnonzero(np.r_[True, np.diff(depth[order]) != 0, True])
    return order, cuts


# ------------------------------------------------------------------------------------------------ worlds
TF, TS = 2 * 3600.0, 20 * DAY
AMP, STATE_AMP, LEVEL = 0.8, 0.4, -0.3


def f_world(world, g):
    g = np.asarray(g, float)
    if world == "ONE":
        return np.exp(-g / (2 * DAY))
    if world in ("TWO", "RATE", "LEVEL"):
        return 0.5 * np.exp(-g / TF) + 0.5 * np.exp(-g / TS)
    if world == "CASC":
        return (1.0 + g / 300.0) ** -0.5
    if world == "STATE":
        return np.exp(-g / TF)
    if world == "LS":   # LearnerSim release memory, day grain: item boost (1.2 d) + labile M1 (33.6 d) x component (195 d)
        return 0.5 * np.exp(-g / (1.2 * DAY)) + 0.5 * np.exp(-g / (33.6053 * DAY)) / (1 + g / (195 * DAY))
    if world.startswith("MATCHPL:"):  # a power-law trace world with explicit parameters
        a, t0, be = map(float, world.split(":")[1].split(","))
        return a * (1.0 + g / t0) ** -be
    if world.startswith("MATCH:"):  # a trace world with explicit parameters (identifiability pairs)
        a1, t1, a2, t2 = map(float, world.split(":")[1].split(","))
        return a1 * np.exp(-g / t1) + a2 * np.exp(-g / t2)
    raise KeyError(world)


def plant(D, world, seed, order_cache):
    """Planted outcome on the corpus's own design: logit = a_u + e_item + .25 log1p(npri) + trace + state + level."""
    rng = np.random.default_rng([seed, abs(hash(world)) % 10**6, 7])
    user, item = D["user"], D["item"]
    n = len(user)
    a = rng.normal(1.0, 0.8, int(user.max()) + 1)[user]
    e = rng.normal(0.0, 0.7, int(item.max()) + 1)[item]
    base = a + e + 0.25 * np.log1p(np.minimum(D["npri"], 50))
    D["hist_planted"] = (1 / (1 + np.exp(-(a + e)))).astype(np.float32)   # Duolingo's pre-window accuracy, planted
    amp = AMP if world != "STATE" and not world.startswith("MATCH") else (AMP * 0.5 if world == "STATE" else 1.0)
    gap = D["gap"].astype(float)
    rea = np.isfinite(gap) & (D["prev"] >= 0) if not D["duo"] else np.isfinite(gap)
    state = np.zeros(n)
    if world == "STATE":
        ab = D["absence"].astype(float)
        state = -STATE_AMP * np.where(np.isfinite(ab), 1 - np.exp(-np.nan_to_num(ab) / TS), 0.0)
    y = np.zeros(n, np.float32)
    perr = np.zeros(n, np.float32)
    order, cuts = order_cache
    prev = D["prev"]
    u01 = rng.random(n)
    for s, t in zip(cuts[:-1], cuts[1:]):
        idx = order[s:t]
        pr = prev[idx]
        pe = np.where(pr >= 0, 1.0 - y[np.maximum(pr, 0)], 0.0)
        perr[idx] = pe
        g = gap[idx]
        gg = np.where(world == "RATE", np.where(pe > 0, 4 * g, g), g) if world == "RATE" else g
        tr = np.where(rea[idx], amp * f_world(world, np.nan_to_num(gg, nan=1e12)), 0.0)
        lvl = 0.0 if world == "RATE" else LEVEL * pe
        z = base[idx] + tr + state[idx] + lvl
        y[idx] = (u01[idx] < 1 / (1 + np.exp(-z))).astype(np.float32)
    return y


# ------------------------------------------------------------------------------------------------ covariates
def covariates(D, y):
    """prev outcome on the component, log prior count, item leave-one-out mean."""
    prev = D["prev"]
    has = prev >= 0
    py = np.where(has, y[np.maximum(prev, 0)], np.nan)
    if D["duo"]:
        hist = D.get("hist_planted", D["hist"])
        py = np.where(has, py, hist)
    else:
        py = np.where(has, py, 0.0)
    item = D["item"]
    s = np.bincount(item, weights=y)
    c = np.bincount(item).astype(float)
    mu = y.mean()
    lo = np.where(c[item] > 1, (s[item] - y) / np.maximum(c[item] - 1, 1), mu)
    lnp = np.log1p(np.minimum(D["npri"], 50)).astype(float)
    perr = np.where(has, (py < 1).astype(float), np.nan)
    return py.astype(float), lnp, lo, perr


# ------------------------------------------------------------------------------------------------ FE regression
FE_ITERS = 12


def _demean(M, invs, cnts, iters):
    """Alternating projections onto the complement of several fixed effects (Gaure 2013)."""
    M = M.copy()
    for _ in range(iters if len(invs) > 1 else 1):
        for inv, cnt in zip(invs, cnts):
            M -= (np.stack([np.bincount(inv, weights=M[:, j], minlength=len(cnt)) for j in range(M.shape[1])], 1)
                  / cnt[:, None])[inv]
    return M


def fe_sums(X, y, fes, grp):
    """Demean X, y within each fixed effect in fes (a list); per-group X'X and X'y (G, p, p), (G, p)."""
    invs, cnts = [], []
    for fe in fes:
        _, inv = np.unique(np.asarray(fe), return_inverse=True)
        invs.append(inv)
        cnts.append(np.bincount(inv).astype(float))
    M = _demean(np.c_[X, y], invs, cnts, FE_ITERS)
    Xd, yd = M[:, :-1], M[:, -1]
    p = X.shape[1]
    XtX = np.zeros((G, p, p))
    Xty = np.zeros((G, p))
    o = np.argsort(grp, kind="stable")
    cuts = np.searchsorted(grp[o], np.arange(G + 1))
    for gi in range(G):
        r = o[cuts[gi]:cuts[gi + 1]]
        if len(r):
            Xg = Xd[r]
            XtX[gi] = Xg.T @ Xg
            Xty[gi] = Xg.T @ yd[r]
    return XtX, Xty


def solve(XtX, Xty, w=None):
    A = XtX.sum(0) if w is None else np.einsum("g,gij->ij", w, XtX)
    v = Xty.sum(0) if w is None else w @ Xty
    return np.linalg.lstsq(A + 1e-9 * np.eye(len(v)), v, rcond=None)[0]


def boot(XtX, Xty, rng, groups=None, nb=B):
    groups = np.arange(G) if groups is None else np.asarray(groups)
    b0 = solve(XtX[groups], Xty[groups])
    reps = np.empty((nb, len(b0)))
    for r in range(nb):
        w = np.bincount(rng.integers(0, len(groups), len(groups)), minlength=len(groups)).astype(float)
        reps[r] = solve(XtX[groups], Xty[groups], w)
    return b0, reps


# ------------------------------------------------------------------------------------------------ forms
def form_model(form, p, g, g0):
    def f(gg):
        if form == "E1":
            return p[0] * np.exp(-gg / np.exp(p[1]))
        if form == "E2":
            t1 = np.exp(np.clip(p[1], -30, 30))
            t2 = t1 * (1 + np.exp(np.clip(p[3], -30, 30)))
            return p[0] * np.exp(-gg / t1) + p[2] * np.exp(-gg / t2)
        if form == "PL":
            return p[0] * (1 + gg / np.exp(p[1])) ** (-np.exp(p[2]))
        raise KeyError(form)
    return f(g) - f(g0)


def starts(form, g):
    lg = np.log(g)
    grid = np.linspace(lg.min() - 1, lg.max() + 1, 6)
    if form == "E1":
        return [[a, x] for a in (0.1, -0.1) for x in grid]
    if form == "E2":
        return [[a, x, a, d] for a in (0.05, -0.05) for x in grid[:-1] for d in (0.5, 2.0, 4.0)]
    return [[a, x, be] for a in (0.1, -0.1) for x in grid for be in (np.log(.3), np.log(1.0))]


def fit_form(form, b, C, g, g0):
    L = np.linalg.cholesky(C)
    Li = np.linalg.inv(L)
    best = None
    for s0 in starts(form, g):
        try:
            r = least_squares(lambda p: Li @ (b - form_model(form, p, g, g0)), s0, max_nfev=3000)
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    return best.x, 2 * best.cost


def q_of(form, p, b, C, g, g0):
    r = b - form_model(form, p, g, g0)
    return float(r @ np.linalg.solve(C, r))


def shrink(C):
    d = np.diag(np.diag(C))
    return 0.9 * C + 0.1 * d + 1e-12 * np.eye(len(C))


# ------------------------------------------------------------------------------------------------ the instrument
class Corpus:
    def __init__(self, D):
        self.D = D
        D["duo"] = bool(D.get("duo", False))
        self.grp = groups_of(D["user"])
        self.gb = gbin(D["gap"].astype(float))
        rea = (D["prev"] >= 0) | (D["duo"] & np.isfinite(D["gap"]))
        self.P = rea & (self.gb >= 0)                                   # re-attempts in a bin
        self.first = (D["prev"] < 0) & ~np.asarray(D["duo"])            # first answers (school corpora)
        ab = D["absence"].astype(float)
        abb = gbin(ab)
        abb = np.where(np.isfinite(ab) & (ab < ABS_REF_MAX), 0, abb)    # all short absences are the reference
        self.abb = abb
        self.J = (self.P | self.first) & (abb >= 0)
        g = D["gap"].astype(float)
        self.gmid = np.array([math.exp(np.log(g[self.P & (self.gb == j)]).mean()) if (self.P & (self.gb == j)).any()
                              else math.sqrt(EDGES[j] * EDGES[j + 1]) for j in range(NB)])
        self.order = rank_order(D)

    # positivity: counts only
    def positivity(self):
        D = self.D
        out = {"rows": int(len(D["user"])), "learners": int(D["user"].max()) + 1,
               "reattempt_rows_in_bins": int(self.P.sum()), "first_rows": int(self.first.sum()), "bins": []}
        for j in range(NB):
            m = self.P & (self.gb == j)
            out["bins"].append({"bin": j, "lo_s": EDGES[j], "hi_s": EDGES[j + 1], "rows": int(m.sum()),
                                "learners": int(len(np.unique(D["user"][m])))})
        # within-session spread: sessions holding a re-attempt in S1 and one in S2
        sess = D["sess"]
        in1 = self.P & np.isin(self.gb, S1)
        in2 = self.P & np.isin(self.gb, S2)
        both = np.intersect1d(np.unique(sess[in1]), np.unique(sess[in2]))
        out["sessions_with_S1_and_S2"] = int(len(both))
        out["rows_in_those_sessions_S1_or_S2"] = int(np.isin(sess[in1 | in2], both).sum())
        for j in range(NB):
            m = self.J & (self.abb == j)
            out.setdefault("absence_bins", []).append({"bin": j, "rows": int(m.sum()),
                                                       "learners": int(len(np.unique(D["user"][m])))})
        return out

    def usable(self, mask_bins):
        D = self.D
        ok = []
        for j in range(NB):
            m = mask_bins == j
            ok.append(m.sum() >= MIN_BIN_ROWS and len(np.unique(D["user"][m])) >= MIN_BIN_LEARNERS)
        return np.array(ok)

    def design(self, rows, y, gapdum=True, absdum=False, perr_inter=False, first=False):
        py, lnp, lo, perr = self.cov
        cols, names = [], []
        if gapdum:
            for j in range(1, NB):
                cols.append((self.gb[rows] == j).astype(float))
                names.append(f"g{j}")
            if first:
                cols.append(self.first[rows].astype(float))
                names.append("first")
        if absdum:
            for j in range(1, NB):
                cols.append((self.abb[rows] == j).astype(float))
                names.append(f"a{j}")
        if perr_inter:
            pe = np.nan_to_num(perr[rows])
            cols.append(pe)
            names.append("perr")
            for j in range(1, NB):
                cols.append(pe * (self.gb[rows] == j))
                names.append(f"x{j}")
        cols += [np.nan_to_num(py[rows]), lnp[rows]]
        names += ["prev", "lnp"]
        return np.stack(cols, 1), names

    def run(self, y, seed=0, want=("P", "W", "J", "LR"), group_unit=False):
        D = self.D
        self.cov = covariates(D, y)
        rng = np.random.default_rng(seed + 991)
        res = {}
        okP = self.usable(np.where(self.P, self.gb, -1))
        res["usable_bins"] = okP.tolist()
        if "P" in want or "W" in want:
            rows = np.flatnonzero(self.P)
            X, names = self.design(rows, y)
            yr = y[rows].astype(float)
            for ch, fe in (("P", [D["user"][rows], D["item"][rows]]), ("W", [D["sess"][rows], D["item"][rows]])):
                if ch not in want:
                    continue
                XtX, Xty = fe_sums(X, yr, fe, self.grp[rows])
                p0 = float(yr[self.gb[rows] == 0].mean())
                res[ch] = self.curve(XtX, Xty, okP, rng, p0, fit=(ch == "P" and "nofit" not in want),
                                     group_unit=group_unit)
        if "J" in want:
            rows = np.flatnonzero(self.J)
            X, names = self.design(rows, y, absdum=True, first=self.first.any())
            XtX, Xty = fe_sums(X, y[rows].astype(float), [D["user"][rows], D["item"][rows]], self.grp[rows])
            b0, reps = boot(XtX, Xty, rng)
            ia = [names.index(f"a{j}") for j in range(1, NB)]
            okA = self.usable(np.where(self.J, self.abb, -1))
            a0 = np.r_[0.0, b0[ia]]
            ar = np.c_[np.zeros(len(reps)), reps[:, ia]]
            res["J"] = {"a": a0.tolist(), "usable": okA.tolist(), **self.drop(a0, ar, okA, "D_A")}
        if "LR" in want:
            rows = np.flatnonzero(self.P & np.isfinite(self.cov[3]))
            X, names = self.design(rows, y, perr_inter=True)
            XtX, Xty = fe_sums(X, y[rows].astype(float), [D["user"][rows], D["item"][rows]], self.grp[rows])
            b0, reps = boot(XtX, Xty, rng)
            ix = [names.index(f"x{j}") for j in range(1, NB)]
            ig = [names.index(f"g{j}") for j in range(1, NB)]
            yr = y[rows].astype(float)
            pe_r = self.cov[3][rows] > 0
            b0r = self.gb[rows] == 0
            p_ok0, p_err0 = float(yr[b0r & ~pe_r].mean()), float(yr[b0r & pe_r].mean())
            okL = self.usable(np.where(self.P & np.isfinite(self.cov[3]) & (self.cov[3] > 0), self.gb, -1)) & okP
            lg = np.log10(self.gmid[1:])
            keep = okL[1:]

            def delta(bv):
                c_ok, c_err = bv[..., ig], bv[..., ig] + bv[..., ix]
                return (lgt(p_err0 + c_err) - lgt(p_err0)) - (lgt(p_ok0 + c_ok) - lgt(p_ok0))
            if keep.sum() >= 3:
                d0, dr = delta(b0)[keep], delta(reps)[:, keep]
                v = dr.var(0) + 1e-12
                W = 1 / v
                xx = lg[keep]

                def slope(d):
                    xm = (W * xx).sum() / W.sum()
                    return float((W * (xx - xm) * (d - (W * d).sum() / W.sum())).sum() / (W * (xx - xm) ** 2).sum())
                s0 = slope(d0)
                sr = np.array([slope(r) for r in dr])
                lo_, hi_ = np.percentile(sr, [2.5, 97.5])
                res["LR"] = {"slope_per_decade": s0, "ci": [float(lo_), float(hi_)], "scale": "logit",
                             "level_gap_bin0_logit": float(lgt(p_err0) - lgt(p_ok0)), "p_ok0": p_ok0, "p_err0": p_err0,
                             "delta_by_bin": d0.tolist(), "bins": (np.flatnonzero(keep) + 1).tolist(),
                             "lr_ci_absmax": float(max(abs(lo_), abs(hi_))),
                             "lr_ci_absmin": float(0.0 if lo_ <= 0 <= hi_ else min(abs(lo_), abs(hi_)))}
            else:
                res["LR"] = {"slope_per_decade": None, "ci": None, "lr_ci_absmax": float("inf"), "lr_ci_absmin": 0.0}
        return res

    def drop(self, b0, reps, ok, name):
        if not (all(ok[j] for j in S1) and all(ok[j] for j in S2)):
            return {name: None, name + "_ci": None, name + "_lo": -float("inf"), name + "_hi": float("inf"),
                    "positivity": False}
        f = lambda b: np.mean([b[j] for j in S1], 0) - np.mean([b[j] for j in S2], 0)
        d0 = float(f(b0))
        dr = f(reps.T)
        lo_, hi_ = np.percentile(dr, [2.5, 97.5])
        return {name: d0, name + "_ci": [float(lo_), float(hi_)], name + "_lo": float(lo_), name + "_hi": float(hi_),
                "positivity": True}

    def curve(self, XtX, Xty, ok, rng, p0, fit=True, group_unit=False):
        b0, reps = boot(XtX, Xty, rng)
        bc = np.r_[0.0, b0[:NB - 1]]
        rc = np.c_[np.zeros(len(reps)), reps[:, :NB - 1]]
        out = {"b": bc.tolist(), "se": rc.std(0).tolist(), "p0": p0,
               "logit_curve": (lgt(p0 + bc) - lgt(p0)).tolist(), **self.drop(bc, rc, ok, "D")}
        if group_unit:
            # per-group curves (the identifiability screen's units)
            pg = np.full((G, NB), np.nan)
            for gi in range(G):
                try:
                    bg = np.linalg.lstsq(XtX[gi] + 1e-6 * np.eye(XtX.shape[1]), Xty[gi], rcond=None)[0][:NB - 1]
                    pg[gi] = lgt(p0 + np.r_[0.0, bg]) - lgt(p0)
                except np.linalg.LinAlgError:
                    pass
            out["per_group"] = pg
        if fit:
            out.update(self.crossfit(XtX, Xty, ok, rng, p0))
        return out

    def crossfit(self, XtX, Xty, ok, rng, p0):
        """Forms fitted to the logit-scale curve, lgt(p0 + b_j) - lgt(p0) (the scale LearnerSim's theta decays on)."""
        use = np.flatnonzero(ok[1:]) + 1        # bins used beyond the reference
        if len(use) < 6 or not ok[0]:
            return {"forms": None, "dQ1": None, "dQ2": None, "fits_positivity": False}
        g, g0 = self.gmid[use], self.gmid[0]
        r2 = np.random.default_rng(20261213)
        dq1, dq2, qs = [], [], []
        for s in range(SPLITS):
            perm = r2.permutation(G)
            halves = [perm[:G // 2], perm[G // 2:]]
            cur = []
            for h in halves:
                b0, reps = boot(XtX, Xty, rng, groups=h, nb=200)
                tb, tr = lgt(p0 + b0[use - 1]) - lgt(p0), lgt(p0 + reps[:, use - 1]) - lgt(p0)
                cur.append((tb, shrink(np.cov(tr.T))))
            Q = {}
            for form in ("E1", "E2", "PL"):
                q = 0.0
                for a, bb in ((0, 1), (1, 0)):
                    p, _ = fit_form(form, cur[a][0], cur[a][1], g, g0)
                    q += q_of(form, p, cur[bb][0], cur[bb][1], g, g0) / 2
                Q[form] = q
            qs.append(Q)
            dq1.append(Q["E1"] - min(Q["E2"], Q["PL"]))
            dq2.append(Q["PL"] - Q["E2"])
        # full-data fits for the record
        b0, reps = boot(XtX, Xty, rng)
        bb, C = lgt(p0 + b0[use - 1]) - lgt(p0), shrink(np.cov((lgt(p0 + reps[:, use - 1]) - lgt(p0)).T))
        fits = {}
        for form in ("E1", "E2", "PL"):
            p, q = fit_form(form, bb, C, g, g0)
            fits[form] = {"params": p.tolist(), "Q_in": q}
        return {"forms": fits, "Q_out_splits": qs, "dQ1": float(np.mean(dq1)), "dQ1_share": float(np.mean(np.array(dq1) > 0)),
                "dQ2": float(np.mean(dq2)), "dQ2_share": float(np.mean(np.array(dq2) > 0)), "bins_used": use.tolist(),
                "gmid_s": self.gmid.tolist(), "fits_positivity": True}


def verdicts(c, R):
    """Per-corpus verdict strings from the statistics (rules in timescales.py's docstring)."""
    P, W, J, LR = R.get("P", {}), R.get("W", {}), R.get("J", {}), R.get("LR", {})
    v = {}
    if not P.get("fits_positivity"):
        v["MULTI"] = v["FORM2"] = f"UNANSWERABLE ON POSITIVITY ({c})"
    else:
        multi = P["dQ1"] >= DECISIVE and P["dQ1_share"] >= 0.9
        v["MULTI"] = (f"FORGETTING IS NOT ONE TIMESCALE ({c})" if multi else f"ONE TIMESCALE IS NOT REJECTED ({c})")
        if not multi:
            v["FORM2"] = f"NO MULTI-TIMESCALE FORGETTING TO CLASSIFY ({c})"
        elif P["dQ2"] >= DECISIVE and P["dQ2_share"] >= 0.9:
            v["FORM2"] = f"TWO TIMESCALES OVER A SCALE-FREE CASCADE ({c})"
        elif P["dQ2"] <= -DECISIVE and P["dQ2_share"] <= 0.1:
            v["FORM2"] = f"SCALE-FREE (CASCADE-LIKE) OVER TWO TIMESCALES ({c})"
        else:
            v["FORM2"] = f"TWO TIMESCALES AND A CASCADE NOT SEPARATED ({c})"
    if not W.get("positivity"):
        v["SLOWTRACE"] = f"UNANSWERABLE ON POSITIVITY ({c})"
    elif W["D_lo"] > MARGIN:
        v["SLOWTRACE"] = f"ITEM TRACES FORGET ON A SLOW SCALE WITHIN A SESSION ({c})"
    elif W["D_hi"] < MARGIN:
        v["SLOWTRACE"] = f"NO SLOW FORGETTING OF THE ITEM TRACE WITHIN A SESSION ({c})"
    else:
        v["SLOWTRACE"] = f"SLOW TRACE FORGETTING NOT SEPARATED FROM THE MARGIN ({c})"
    if not J.get("positivity"):
        v["SLOWSTATE"] = f"UNANSWERABLE ON POSITIVITY ({c})"
    elif J["D_A_lo"] > MARGIN:
        v["SLOWSTATE"] = f"A LEARNER STATE DECLINES WITH ABSENCE ON A SLOW SCALE ({c})"
    elif J["D_A_hi"] < MARGIN:
        v["SLOWSTATE"] = f"NO SLOW DECLINE WITH ABSENCE ({c})"
    else:
        v["SLOWSTATE"] = f"SLOW DECLINE WITH ABSENCE NOT SEPARATED FROM THE MARGIN ({c})"
    if LR.get("slope_per_decade") is None:
        v["LR"] = f"UNANSWERABLE ON POSITIVITY ({c})"
    elif LR["lr_ci_absmax"] <= LR_MARGIN:
        v["LR"] = f"A PRIOR ERROR MOVES LEVEL, NOT RATE ({c})"
    elif LR["lr_ci_absmin"] > LR_MARGIN:
        v["LR"] = f"A PRIOR ERROR ALSO CHANGES THE RATE ({c})"
    else:
        v["LR"] = f"LEVEL VERSUS RATE NOT SEPARATED ({c})"
    return v
