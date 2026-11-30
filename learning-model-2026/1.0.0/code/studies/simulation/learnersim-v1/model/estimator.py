"""State estimator for the whole-learner simulator (state-estimation mechanism, PLAYBOOK §5b).

Design: the state-estimator design note of 4 Nov 2026 (not in this repository yet), sections 1-10 and Amendment 1
(the amendment governs).
Pre-stated recovery rules and results: traces/estimator_recovery.md. Driver: estimator_recovery.py. Reads no corpus:
its only input is a simulated answer log.

E3 imports nothing from outside this repository: its calibration stages and filter step are e3_core.py, and its
forgetting term (the discount on each component's evidence over the time since its last answer) is a law from
e3_forgetting_laws.py, ACT-R's by default (Pavlik & Anderson 2005; D0016, chosen by the rival comparison in
diag/e3_forgetting.py). set_forgetting(name or law) installs another rival; the earlier law it carried is not here.

What it may read (design note §1): learner, item id, the item's component tag and format (item metadata a platform
holds), the answer's timestamp, correctness and the logged help code. It never reads a world field (theta, L,
delta_item, item_a, idio, stab, tau, fam, lure, ...): its entry points take arrays, not a World. Composite
(multi-component) items are left out of its input in this build.

The arms (note §4; A5's rivals are not built in this round):
  E3    s_lk = mu_k + lambda_k g_l + u_lk + beta log(1 + earlier attempts on k); g ~ N(0, 1), u_lk ~ N(0, D_k); 4PL
        items; the moment-matching (assumed-density) filter (e3_core.step, adf=True, dense prior with one factor),
        run by run_filter.
  E3-L  the same filter with the Laplace (extended-Kalman) step (adf=False): the step control.
  E3-0  lambda = 0 with the marginal prior D_k + lambda_k^2 kept: the coupling control and the direct-only rerun.
  E0    prior only, N(mu_k, lambda_k^2 + D_k), no update: the record's null.
  E1    BKT per component (Corbett & Anderson 1995), P(L0), P(T), P(G), P(S) by EM on the calibration cohort.
  E2    Elo with g (Pelanek 2016 uncertainty function K_n = c / (5 + n), on g and on each u), 4PL items; variance
        Glicko-style: prior precision plus the direct answers' Fisher information.

Calibration (all arms share the items): stage 1 a JML 4PL (e3_core.static_items) with per-format asymptotes c, d
chosen by a profile likelihood on a grid; stage 2 the population prior by EM (e3_core.cells, e3_core.fit_dense r = 1;
anchors g ~ N(0, 1), lambda positive in median, the location from stage 1's standardised ability); stage 3 a, b and
beta refitted twice on the moment-matching filter's predictive state (e3_core.fit_items_filter). A separate cohort of
simulated learners; never delta_item.

Claim-time posterior. The filter's sites (per answer: precision J, value m + g / J, from e3_core.step at the filter's own
predictive m, v) are aggregated per (learner, component) with the filter's decay chain, and the Gaussian posterior is
computed in closed form from them. With decay_read the evidence decays to the answer's (or the claim's) time before
it is read, as the design note says; without it the decay is lazy (at the component's next update), as the first
build was (finding recorded in traces/estimator_recovery.md).

Reference success logit (the estimator's s^, comparable to the world's s*):
  s^_lk = logit[c_CR + (d_CR - c_CR) sigmoid(a_ref,k (s_lk - b_ref,k))], a_ref,k the geometric mean and b_ref,k the
  mean of component k's practice items' fitted a, b. It is monotone in s, so intervals and P(s^ > c) are exact
  transforms of the Gaussian posterior on s; its posterior mean is by Gauss-Hermite quadrature.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import e3_core as GS  # noqa: E402
import e3_forgetting_laws as FL  # noqa: E402

F = GS   # the filter step (F.step) lives in e3_core beside the calibration stages
DAY = GS.DAY
# E3's forgetting term (D0016): ACT-R's law (Pavlik & Anderson 2005, Eq 4 and Table 1's "Experiment" constants) by
# default; set_forgetting installs any rival of e3_forgetting_laws.py by name or as a law (diag/e3_forgetting.py).
DEFAULT_FORGETTING = "actr"
FORGET = FL.make(DEFAULT_FORGETTING)


def set_forgetting(law=None):
    """Install E3's evidence discount: an e3_forgetting_laws.Law, or a rival's name ("actr", "none", "pow", "exp",
    "mcm", "rsim"); None restores the default (ACT-R)."""
    global FORGET
    if law is None:
        law = DEFAULT_FORGETTING
    FORGET = FL.make(law) if isinstance(law, str) else law
HALF_PI = math.pi / 8
CR_GRID_C = (0.0, 0.02, 0.05)
MC_GRID_C = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35)
GRID_D = (0.90, 0.93, 0.95, 0.97, 0.99, 1.0)
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(40)
GH_W = GH_W / GH_W.sum()


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def logit(p):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return np.log(p / (1 - p))


# ---------------------------------------------------------------- the observation log

@dataclass
class Obs:
    """One row per answer, as a platform logs it."""
    l: np.ndarray       # learner id
    i: np.ndarray       # item id
    k: np.ndarray       # the item's (first) component tag
    y: np.ndarray       # correct (0/1)
    t: np.ndarray       # timestamp, seconds
    mc: np.ndarray      # item format: multiple choice
    help: np.ndarray    # logged help code (0 none, 1 hint, 2 bottom-out)
    S: np.ndarray = None  # (n, smax) the item's components, -1 padding (None: k alone)
    gap: np.ndarray = None  # days since the previous answer on the component, OVERRIDING the filter's own gap in the
    #                         gap term (None, the default: the filter computes it; set only by a shuffled-gap control)

    def __post_init__(self):
        if self.S is None:
            self.S = np.asarray(self.k).reshape(-1, 1).astype(np.int64)

    def subset(self, m):
        o = Obs(*(getattr(self, f)[m] for f in ("l", "i", "k", "y", "t", "mc", "help", "S")))
        if self.gap is not None:
            o.gap = self.gap[m]
        return o

    def single(self):
        return self.subset((self.S >= 0).sum(1) == 1)

    def __len__(self):
        return len(self.y)


def item_components(item_comp: np.ndarray, composites: dict) -> np.ndarray:
    """(I, smax) components per item from metadata: a short item's tag, a composite's listed components."""
    smax = max([1] + [len(v) for v in composites.values()])
    out = np.full((len(item_comp), smax), -1, np.int64)
    out[:, 0] = item_comp
    for it, comps in composites.items():
        out[it, :] = -1
        out[it, :len(comps)] = comps
    return out


def observe(log: dict, item_comps: np.ndarray, item_mc: np.ndarray, calendar, composites=True) -> Obs:
    """The observable columns of a world.logs() dict. item_comps: (I, smax) item metadata (item_components); item_mc
    the format. calendar: the school-day -> calendar-day schedule. The order within a day is the log's append order,
    spread over the day. composites=False keeps single-component items only (the first build)."""
    item_comps = np.asarray(item_comps)
    if item_comps.ndim == 1:
        item_comps = item_comps.reshape(-1, 1)
    nsk = (item_comps >= 0).sum(1)
    keep = (nsk[log["item"].astype(np.int64)] >= 1) if composites else (log["comp"] >= 0)
    day = log["day"].astype(np.int64)
    n = len(day)
    pos = np.arange(n)
    start = np.r_[True, day[1:] != day[:-1]]
    first = np.maximum.accumulate(np.where(start, pos, 0))
    cnt = np.bincount(np.cumsum(start) - 1)[np.cumsum(start) - 1]
    frac = (pos - first) / np.maximum(cnt, 1)
    cal = np.array([calendar(int(d)) for d in range(int(day.max()) + 1)]) if n else np.zeros(1)
    t = cal[day] * DAY + 0.95 * DAY * frac
    if "sec" in log:  # world.SIT_TIME (realism fix 1): the world's own time of day replaces the spread
        t = cal[day] * DAY + np.asarray(log["sec"], dtype=float)
    it = log["item"].astype(np.int64)
    o = Obs(log["learner"].astype(np.int64), it, item_comps[it, 0].astype(np.int64), log["correct"].astype(float), t,
            item_mc[it].astype(bool), log["help"].astype(np.int8), item_comps[it])
    o = o.subset(keep)
    if not composites:
        o.S = o.S[:, :1]
    return o


class Att:
    """The replay input built from an Obs: learners' time order, one skill per attempt."""

    def __init__(self, ob: Obs):
        o = np.lexsort((ob.t, ob.l))
        self.ob = ob.subset(o)
        self.l_global = self.ob.l
        self.learners, self.l = np.unique(self.l_global, return_inverse=True)
        self.nl = len(self.learners)
        self.n = len(self.ob)
        self.i, self.y, self.t = self.ob.i, self.ob.y.astype(float), self.ob.t
        self.k = self.ob.k
        self.S = self.ob.S.copy()
        if self.S.shape[1] > 1 and not (self.S[:, 1:] >= 0).any():
            self.S = self.S[:, :1]
        self.M = self.S >= 0
        self.nS = self.M.sum(1)
        st = np.r_[True, self.l[1:] != self.l[:-1]] if self.n else np.zeros(0, bool)
        self.step = np.arange(self.n) - np.maximum.accumulate(np.where(st, np.arange(self.n), 0))
        order = np.argsort(self.step, kind="stable")
        self.steps = np.split(order, np.cumsum(np.bincount(self.step))[:-1]) if self.n else []
        # flat rows: one per (answer, component slot), in learner-time order
        a_idx, slot = np.nonzero(self.M)
        self.fl = {"a": a_idx, "slot": slot, "l": self.l[a_idx], "k": self.S[a_idx, slot], "t": self.t[a_idx]}
        rk = rank_in_pair(self.fl["l"], self.fl["k"])
        self.Rs = np.full(self.S.shape, 0, np.int64)
        self.Rs[a_idx, slot] = rk
        self.R = self.Rs[:, 0]
        self.x = (np.log1p(self.Rs) * self.M).sum(1) / self.nS
        self.cold = np.all(np.where(self.M, self.Rs == 0, True), 1) & (self.step > 0)


def rank_in_pair(l, k):
    """0 for a learner's first answer on a component, 1 for the second, ...; rows in learner-time order."""
    key = l.astype(np.int64) * 4096 + k
    o = np.argsort(key, kind="stable")
    ks = key[o]
    st = np.r_[True, ks[1:] != ks[:-1]]
    r = np.arange(len(ks)) - np.maximum.accumulate(np.where(st, np.arange(len(ks)), 0))
    out = np.empty(len(key), np.int64)
    out[o] = r
    return out


# ---------------------------------------------------------------- the fitted model

@dataclass
class Model:
    K: int
    a: np.ndarray
    b: np.ndarray
    c: np.ndarray
    d: np.ndarray
    beta: float
    prior: object            # e3_core.Prior, dense, r = 1
    a_ref: np.ndarray        # per component
    b_ref: np.ndarray
    c_cr: float
    d_cr: float
    bkt: np.ndarray = None   # K x 4: L0, T, G, S
    elo_c: float = 1.0
    meta: dict = field(default_factory=dict)
    item_var: object = None  # (V_b, V_la, C_bl) per item when calibrate(item_unc=...); None: the predictive uses modes

    def items(self, beta=None):
        return (self.a, self.b, self.c, self.d, self.beta if beta is None else beta)

    def prior_E30(self):
        W = self.prior.W
        return GS.Prior("dense", self.prior.mu, self.prior.D + (W ** 2).sum(1), W=np.zeros_like(W), name="E3-0")

    def prior_widened(self):
        return GS.Prior("dense", self.prior.mu, 4 * self.prior.D, W=2 * self.prior.W, name="widened")


def _profile_cd(eta, y, grp_rows, grid_c, grid_d):
    best, arg = -np.inf, None
    L = sigmoid(eta)
    for c in grid_c:
        for d in grid_d:
            if d <= c:
                continue
            P = np.clip(c + (d - c) * L, 1e-9, 1 - 1e-9)
            ll = float((y * np.log(P) + (1 - y) * np.log(1 - P))[grp_rows].sum())
            if ll > best:
                best, arg = ll, (c, d)
    return arg


def _profile_d_at(L, y, sel, c, grid_d):
    """_profile_cd's d at fixed c on rows `sel` (the same log likelihood, clipping and first-maximum tie order; e3_dfix2._d_at,
    flight 2 Amendment 12)."""
    best, arg = -np.inf, None
    for d in grid_d:
        if d <= c:
            continue
        P = np.clip(c + (d - c) * L, 1e-9, 1 - 1e-9)
        ll = float((y * np.log(P) + (1 - y) * np.log(1 - P))[sel].sum())
        if ll > best:
            best, arg = ll, d
    return arg


D_FREQ_MIN_ROWS = 200                                      # fewer frequent-item rows in a format group: registered d


def _d_by_freq(d, mc, at, eta, rd, cm, dm, cc, dc, n_min, calls):
    """Flight 2 Amendment 12 (E3 trial 4's s30): per format group (MC rows, CR rows), c and the registered d as
    _profile_cd chose them; d_freq = the profile's d at that c on the group's rows whose item has >= n_min stage 1-2
    rows (fewer than D_FREQ_MIN_ROWS such rows: d_freq = the registered d). Items of the group with >= n_min rows take
    d_freq; rarer items keep the registered d. Copied from e3_trial4.freq_hook (rule s30); every call recorded."""
    I = len(d)
    n_i = np.bincount(at.i, None, I)
    L = sigmoid(eta)
    rows_mc = mc[at.i]
    d = np.asarray(d, float).copy()
    for grp, items, cg, dg in ((rows_mc, mc, cm, dm), (~rows_mc, ~mc, cc, dc)):
        if not grp.any():
            continue
        sel = grp & (n_i[at.i] >= n_min)
        d_freq = _profile_d_at(L, at.y, sel, cg, GRID_D) if sel.sum() >= D_FREQ_MIN_ROWS else None
        if d_freq is not None and d_freq != dg:
            d = np.where(items, np.where(n_i >= n_min, d_freq, dg), d)
        calls.append({"round": int(rd), "group": "MC" if items is mc else "CR", "rows": int(grp.sum()),
                      "freq_rows": int(sel.sum()), "c": float(cg), "d_registered": float(dg),
                      "d_freq": float(dg if d_freq is None else d_freq), "fallback": d_freq is None,
                      "row_mean_d": float(d[at.i[grp]].mean())})
    return d


def calibrate(ob: Obs, item_comp: np.ndarray, item_mc: np.ndarray, K: int, log=print, refit_passes=2,
              decay_read=False, engine="own", first_encounter=0, mc_floor=None, ref_cr_only=False,
              item_pool=None, item_unc=None, gap_term=None, d_freq_n=None, gap_dose_free=False,
              gap_refit_ftol=None) -> Model:
    """Fit items, the population prior and the rivals' parameters on the calibration cohort's answers. item_comp: the
    short items' component tag (-1 for a composite). The filter refit uses the same filter (decay_read) the claims
    will; E3 runs on its own engine ("own"). E1 and E2 use single-component answers.
    item_pool: None (the default, every stored result) sets an item with < 30 rows to its component centre in the
    stage-3 refit; ("eb", s) pools every item toward the centre by empirical Bayes instead (e3_core.fit_items_filter;
    the sparse-item-pooling study). Stages 1-2 are the same either way.
    item_unc: None (the default) predicts with the item's posterior mode. "ab" (or "b") requires item_pool and keeps
    each item's Laplace posterior covariance of (b, log a) from the stage-3 fit; run_filter then integrates it into
    the predictive P only (never the state update; sparse-item-pooling README Addendum 2). "marginal" (Addendum 3)
    fits the items under that same widened predictive inside stage 3 (e3_core.fit_items_filter(marginal=True), the
    covariances carried across refit passes), then predicts as "ab" with the final modes and covariances.
    gap_term: None (the default) adds nothing. "step+dose" adds the gap term (gap_offset; the gap-term study): after each stage-3 item refit, its 10 parameters are refitted by maximum likelihood on the
    calibration rows with help == 0 ("step+dose@all": on all calibration rows), given the filter's predictive; items
    are refitted on the offset predictive.
    Flight 2 Amendment 12 (all three default off, and off the function is the registered one byte for byte):
    d_freq_n (s30: 30) gives items with >= d_freq_n stage 1-2 rows the slip asymptote profiled on such items
    (_d_by_freq), in both calibration rounds; gap_dose_free (h1) removes the gap term's dose increments' bounds at 0;
    gap_refit_ftol (g2: 1e-10) refits a gap pass that stopped ABNORMAL from its own start at that ftol (fit_gap)."""
    if GS.GRADE_FLOOR or GS.GRADE_EPS0 or GS.GRADE_EPS1 or GS.GRADE_VAR or GS.GRADE_CEIL != 1.0:
        # Row 424's evidence weight is a read-time adjustment of a Bernoulli step; fitting items under it would absorb
        # its flip channel into c and d and apply it again (independent review, 26 Nov). Calibrate with it off.
        raise ValueError("item calibration with row 424's grading weight on is not supported; clear "
                         "e3_core.set_grading() first (a grading likelihood, set_grading_lik, is supported)")
    lik = GS.GRADE_LIK != "off"
    if lik and (gap_term is not None or item_pool is not None or mc_floor is not None or d_freq_n is not None):
        raise ValueError("under a grading likelihood, calibrate supports the plain stages only (no gap_term, "
                         "item_pool, mc_floor or d_freq_n)")
    assert d_freq_n is None or (isinstance(d_freq_n, int) and d_freq_n > 0), d_freq_n
    assert item_unc in (None, "ab", "b", "marginal") and (item_unc is None or item_pool is not None), (item_unc, item_pool)
    at_all = Att(ob)
    # stages 1-2 on single-component answers (calibrate._scoring does not converge on composite items within its
    # 100 iterations, which made a calibration 6.6x as costly); composites enter the stage-3 filter refit
    at = Att(ob.single()) if (at_all.nS > 1).any() else at_all
    I = len(item_comp)
    group = np.where(item_comp >= 0, item_comp, K)
    mc = item_mc.astype(bool)
    c = np.where(mc, 0.20, 0.0)
    d = np.full(I, 0.99)
    d_freq_calls = []
    # Under a grading likelihood the asymptotes stay at their registered starts: the graded schemes do not use them,
    # and profiling them on flipped binary grades would absorb the flip channel the likelihood already carries.
    cm, dm, cc, dc = 0.20, 0.99, 0.0, 0.99   # the registered starts, kept under a grading likelihood
    for rd in range(0 if lik else 2):
        a, b, th, beta = GS.static_items(at, c, d, group, I, rounds=4, log=lambda *_: None)
        eta = a[at.i] * (th[at.l] + beta * at.x - b[at.i])
        rows_mc = mc[at.i]
        cm, dm = _profile_cd(eta, at.y, rows_mc, MC_GRID_C, GRID_D)
        cc, dc = _profile_cd(eta, at.y, ~rows_mc, CR_GRID_C, GRID_D)
        c = np.where(mc, cm, cc)
        d = np.where(mc, dm, dc)
        if d_freq_n is not None:
            d = _d_by_freq(d, mc, at, eta, rd, cm, dm, cc, dc, d_freq_n, d_freq_calls)
        log(f"  calibration round {rd + 1}: MC c {cm:.2f} d {dm:.2f}; CR c {cc:.2f} d {dc:.2f}; beta {beta:.3f}")
    rho = None
    if mc_floor is not None:
        # format-specific MC term (traces/estimator_recovery.md C.4a): c_MC,k = c0 + (1 - c0) rho_k, c0 a published
        # guessing floor, rho_k a recognition offset per component by profile likelihood on the stage-1 predictor
        a, b, th, beta = GS.static_items(at, c, d, group, I, rounds=4, log=lambda *_: None)
        eta = a[at.i] * (th[at.l] + beta * at.x - b[at.i])
        L_ = sigmoid(eta)
        rows_mc = mc[at.i]
        rho = np.zeros(K)
        for k in range(K):
            sel = rows_mc & (at.k == k)
            if sel.sum() < 200:
                continue
            best, arg = -np.inf, 0.0
            for r_ in np.arange(0, 0.6001, 0.05):
                cc_ = mc_floor + (1 - mc_floor) * r_
                P_ = np.clip(cc_ + (dm - cc_) * L_[sel], 1e-9, 1 - 1e-9)
                ll_ = float((at.y[sel] * np.log(P_) + (1 - at.y[sel]) * np.log(1 - P_)).sum())
                if ll_ > best:
                    best, arg = ll_, r_
            rho[k] = arg
        c = np.where(mc & (item_comp >= 0), mc_floor + (1 - mc_floor) * rho[np.maximum(item_comp, 0)], c)
        log(f"  MC term: floor {mc_floor}, recognition offset per component median {np.median(rho[rho > 0]) if (rho > 0).any() else 0:.2f}"
            f" (range {rho.min():.2f}-{rho.max():.2f})")
    a, b, th, beta = GS.static_items(at, c, d, group, I, rounds=4, log=lambda *_: None)
    if first_encounter:
        # the population prior at first encounter: cells from each (learner, component)'s first `first_encounter`
        # answers only (every slot's rank below it), so mu_k, lambda_k, D_k describe the state when a component is met
        from types import SimpleNamespace
        keep = np.all(np.where(at.M, at.Rs < first_encounter, True), 1)
        sub = SimpleNamespace(M=at.M[keep], S=at.S[keep], n=int(keep.sum()), l=at.l[keep], nS=at.nS[keep],
                              i=at.i[keep], y=at.y[keep], x=at.x[keep], t=at.t[keep], nl=at.nl)
        cl = GS.cells(sub, th, a, b, c, d, K, beta)
    else:
        cl = GS.cells(at, th, a, b, c, d, K, beta)
    pr, _ = GS.fit_dense(cl, 1)
    if np.median(pr.W[:, 0]) < 0:  # the factor-sign anchor
        pr.W = -pr.W
    if at_all is not at:  # composite items' starting values: a = 1, b from their proportion correct (static_items' start)
        comp_it = item_comp < 0
        n_i = np.bincount(at_all.i, None, I)
        p_i = (np.bincount(at_all.i, at_all.y, I) + 5 * at_all.y.mean()) / (n_i + 5)
        b0 = -GS._logit(np.clip((p_i - c) / np.maximum(d - c, 1e-3), 0.02, 0.98))
        a = np.where(comp_it, 1.0, a)
        b = np.where(comp_it, b0, b)
        at = at_all
    tmp = Model(K, a, b, c, d, float(beta), pr, np.ones(K), np.zeros(K), 0.0, 1.0, meta={"decay_read": decay_read})
    assert gap_term in (None, "step+dose", "step+dose@all"), gap_term
    gap_theta, gap_fits = (None, None) if gap_term is None else (np.zeros(GAP_NP), [])
    var_carry = None                                        # item_unc "marginal": covariances across refit passes
    if lik and refit_passes:
        # stage 3 refits items on a probit-integrated Bernoulli; under a grading likelihood the stage-1 items stand
        log(f"  filter refit skipped under the {GS.GRADE_LIK} likelihood: items from stage 1")
    for p in range(0 if lik else refit_passes):
        tmp.a, tmp.b, tmp.beta = a, b, float(beta)
        if gap_term is not None:
            tmp.meta["gap"] = gap_theta
        o = run_filter(at, tmp, adf=True, decay_read=decay_read, engine=engine)
        m_fit = o["m"] if gap_term is None else o["m"] - o["h"]
        if item_pool is None:
            a, b, beta, ok = GS.fit_items_filter(m_fit, o["v"], at.x, at.i, at.y, np.ones(at.n), c, d, group, I, a, b,
                                                 beta)
            log(f"  filter refit pass {p + 1}: beta {beta:.3f}; items with own a, b {int(ok.sum())}")
        elif item_unc != "marginal":
            a, b, beta, ok = GS.fit_items_filter(m_fit, o["v"], at.x, at.i, at.y, np.ones(at.n), c, d, group, I, a, b,
                                                 beta, pool=item_pool)
            pool_fit = GS.fit_items_filter.last_pool
        else:
            a, b, beta, ok = GS.fit_items_filter(m_fit, o["v"], at.x, at.i, at.y, np.ones(at.n), c, d, group, I, a, b,
                                                 beta, pool=item_pool, marginal=True, var0=var_carry)
            pool_fit = GS.fit_items_filter.last_pool
            lp = GS.fit_items_filter.last_post
            var_carry = (lp["V_b"], lp["V_la"], lp["C_bl"])
        if item_pool is not None:
            log(f"  filter refit pass {p + 1} (pool {item_pool}): beta {beta:.3f}; items >= 30 rows {int(ok.sum())}; "
                f"tau_b {pool_fit['tau_b']:.3f} tau_la {pool_fit['tau_la']:.3f}")
        if gap_term is not None:
            w_gap = np.ones(at.n, bool) if gap_term.endswith("@all") else at.ob.help == 0
            gap_theta, info = fit_gap(o["m"], o["v"], at.x, at.i, at.y, w_gap, a, b, c, d, beta,
                                      gap_basis(o["gap_days"]), gap_theta, dose_free=gap_dose_free,
                                      refit_ftol=gap_refit_ftol)
            gap_fits.append(info)
            log(f"  gap term pass {p + 1}: step {gap_theta[0]:+.3f}, g(28 d) {gap_at(gap_theta, 28.0):.3f}, "
                f"converged {info['converged']}")
    a_ref, b_ref = np.ones(K), np.zeros(K)
    for k in range(K):
        sel = (item_comp == k)
        if ref_cr_only and (sel & ~mc).any():  # the reference item is CR (traces/estimator_recovery.md C.4d)
            sel = sel & ~mc
        a_ref[k] = float(np.exp(np.log(a[sel]).mean())) if sel.any() else 1.0
        b_ref[k] = float(b[sel].mean()) if sel.any() else 0.0
    m = Model(K, a, b, c, d, float(beta), pr, a_ref, b_ref, float(cc), float(dc),
              meta={"mc_c": float(cm), "mc_d": float(dm), "cr_c": float(cc), "cr_d": float(dc),
                    "n_cal_answers": int(at.n), "n_cal_learners": int(at.nl), "decay_read": bool(decay_read),
                    "composite_answers": int((at.nS > 1).sum()),
                    "first_encounter": int(first_encounter),
                    "mc_floor": mc_floor, "mc_rho": None if rho is None else rho.tolist(),
                    "ref_cr_only": bool(ref_cr_only)})
    if item_pool is not None:
        m.meta["item_pool"] = {"rule": item_pool[0], "s": float(item_pool[1]), **pool_fit}
    if d_freq_n is not None or gap_dose_free or gap_refit_ftol is not None:     # Amendment 12; absent when all off
        m.meta["e3_a12"] = {"d_freq_n": d_freq_n, "gap_dose_free": bool(gap_dose_free), "gap_refit_ftol": gap_refit_ftol,
                            "d_by_freq": d_freq_calls}
    if gap_term is not None:
        m.meta["gap"] = gap_theta
        m.meta["gap_fit"] = {"term": gap_term, "theta": gap_theta.tolist(), "passes": gap_fits}
    if item_unc is not None:
        post = GS.fit_items_filter.last_post
        m.item_var = (post["V_b"].copy(), post["V_la"].copy(), post["C_bl"].copy())
        m.meta["item_unc"] = item_unc
    at1 = Att(ob.single()) if (at_all.nS > 1).any() else at_all
    m.bkt = fit_bkt(at1, K, log=log)
    m.elo_c = fit_elo_c(at1, m, log=log)
    return m


# ---------------------------------------------------------------- E3 family: the filter and its sites

def run_filter(at: Att, m: Model, prior=None, adf=True, decay_read=None, engine="own"):
    """The coupled filter (dense prior, one factor) on the attempts: per attempt the predictive P, m, v; the history
    of every (learner, component) evidence after each update (for claim-time posteriors); the clipped-site count.

    engine "own" is this module's implementation: per step it reads each learner's per-component evidence (q, s),
    decayed to the answer's time first when decay_read (the design note's "decays before it is read"), forms the
    closed-form posterior, takes e3_core.step at the predictive, and adds the site to the decayed evidence. With
    decay_read False the evidence decays only at the component's next update (lazy). The forgetting term is FORGET
    (set_forgetting). "own" is the only engine here."""
    pr = m.prior if prior is None else prior
    decay_read = m.meta.get("decay_read", False) if decay_read is None else decay_read
    a, b, c, d, beta = m.items()
    K = m.K
    if engine != "own":
        raise ValueError(f"engine {engine!r} is not in this repository: E3 runs on its own engine ('own')")
    W, D, mu = pr.W[:, 0], pr.D, pr.mu
    nl = at.nl
    q, sv = np.zeros((nl, K)), np.zeros((nl, K))
    tl = np.full((nl, K), np.nan)
    Pout, mout, vout, Jout = np.empty(at.n), np.empty(at.n), np.empty(at.n), np.empty(at.n)
    smax = at.S.shape[1]
    hq, hs = np.zeros((at.n, smax)), np.zeros((at.n, smax))
    law = FORGET
    fst = law.init(nl, K) if law.stateful else None
    hf = {f: np.zeros((at.n, smax)) for f in law.hist_fields} if fst is not None else {}
    gp = m.meta.get("gap")                                  # the gap term's parameters (None: no term)
    if gp is not None:
        assert engine == "own"
        gap_o = getattr(at.ob, "gap", None)
        hout, gout = np.zeros(at.n), np.full(at.n, np.nan)
    unc = None
    if m.item_var is not None:
        unc = (m.meta["item_unc"],) + tuple(m.item_var)
        Ppt = np.empty(at.n)
    for idx in at.steps:
        l = at.l[idx]
        t = at.t[idx]
        M = at.M[idx]
        Mf = M.astype(float)
        Sc = np.where(M, at.S[idx], 0)
        rr_all = law.r_rows(fst, l, t[:, None] - tl[l], t)
        qL, sL = q[l], sv[l]
        if decay_read:
            qL, sL = qL * rr_all, sL * rr_all
        den = 1 + D[None, :] * qL
        phi = qL / den
        psi = (sL - mu[None, :] * qL) / den
        A = 1 + (phi * W * W).sum(1)
        mg, vg = (psi * W).sum(1) / A, 1 / A
        rows = np.arange(len(idx))[:, None]
        qk, sk = qL[rows, Sc], sL[rows, Sc]
        Dk, muk, Wk = D[Sc], mu[Sc], W[Sc]
        denk = 1 + Dk * qk
        rho = Dk * qk / denk
        mk = (1 - rho) * (muk + Wk * mg[:, None]) + Dk * sk / denk
        load = (1 - rho) * Wk * Mf
        resid = Dk / denk * Mf
        nS = at.nS[idx].astype(float)
        mm = (mk * Mf).sum(1) / nS
        v = (load.sum(1) ** 2 * vg + resid.sum(1)) / nS ** 2
        it = at.i[idx]
        sx = mm + beta * at.x[idx]
        if gp is not None:
            # the gap term: a transient offset on the predictive and on the point the step linearises at; the site
            # below stays about the component state (mk + g / J), so it does not accumulate (e3-gap-term README)
            gd = gap_o[idx] if gap_o is not None else (t - tl[l, Sc[:, 0]]) / DAY
            hh = gap_offset(gp, gd)
            sx = sx - hh
            hout[idx], gout[idx] = hh, gd
        Pout[idx] = GS._probit_P(a[it], b[it], c[it], d[it], sx, v)
        if unc is not None:
            Ppt[idx] = Pout[idx]
            Pout[idx] = GS._probit_P(a[it], b[it], c[it], d[it], sx, _item_veff(unc, it, sx - b[it], v))
        mout[idx], vout[idx] = mm, v
        g, J = F.step(a[it], b[it], c[it], d[it], sx, v, at.y[idx], adf)
        Jout[idx] = J
        if decay_read:
            qb, sb = qk, sk                                   # already decayed to t
        else:
            rr = rr_all[rows, Sc]
            qb, sb = qk * rr, sk * rr                         # lazy: decayed at the update
        qn = (qb + (J / nS)[:, None]) * Mf
        sn = (sb + ((J[:, None] * mk + g[:, None]) / nS[:, None])) * Mf
        r_, c_ = np.nonzero(M)
        q[l[r_], Sc[r_, c_]] = qn[r_, c_]
        sv[l[r_], Sc[r_, c_]] = sn[r_, c_]
        tl[l[r_], Sc[r_, c_]] = t[r_]
        hq[idx[r_], c_], hs[idx[r_], c_] = qn[r_, c_], sn[r_, c_]
        if fst is not None:
            law.update(fst, l[r_], Sc[r_, c_], t[r_], at.y[idx][r_])
            for f_, v_ in law.snap(fst, l[r_], Sc[r_, c_]).items():
                hf[f_][idx[r_], c_] = v_
    fl = at.fl
    key = fl["l"].astype(np.int64) * K + fl["k"]
    oo = np.lexsort((fl["t"], key))
    ks = key[oo]
    st = np.r_[True, ks[1:] != ks[:-1]]
    R = np.arange(len(ks)) - np.maximum.accumulate(np.where(st, np.arange(len(ks)), 0))
    hist = {"key": ks, "t": fl["t"][oo], "q": hq[fl["a"], fl["slot"]][oo], "s": hs[fl["a"], fl["slot"]][oo], "R": R,
            "K": K}
    for f_, v_ in hf.items():
        hist[f_] = v_[fl["a"], fl["slot"]][oo]
    out = {"P": Pout, "m": mout, "v": vout, "J": Jout, "hist": hist, "clipped": int((Jout < 1e-9).sum()),
           "decay_read": bool(decay_read)}
    if gp is not None:
        out["h"], out["gap_days"] = hout, gout
    if unc is not None:
        out["P_point"] = Ppt                               # the same run's prediction at the item's mode
        out["P_b"] = _P_item_b(at, m, mout, vout)          # difficulty-only widening, reported (Addendum 2, 3)
    return out


# ---------------------------------------------------------------- the gap term (a separate study)
GAP_STEP_DAYS = 1.0 / 24.0
GAP_KNOT_DAYS = (1.0 / 24.0, 0.25, 1.0, 3.0, 7.0, 14.0, 28.0, 56.0, 365.0, 3000.0)
GAP_KNOTS = np.log1p(np.array(GAP_KNOT_DAYS))
GAP_NP = 1 + len(GAP_KNOT_DAYS) - 1                         # the step and 9 dose increments
GAP_PRIOR_SD = 1.0                                          # state units, each parameter (fit_gap's docstring)


def gap_basis(gap_days):
    """(n, 10): column 0 is 1 on a return after 1 hour or more; columns 1-9 the dose's piecewise-linear ramps in
    log(1 + gap days), zero at 1 hour. nan (a first answer on the component) gives a zero row."""
    g = np.asarray(gap_days, float)
    on = np.nan_to_num(g, nan=-1.0) >= GAP_STEP_DAYS
    x = np.log1p(np.maximum(np.nan_to_num(g, nan=0.0), 0.0))
    lo, hi = GAP_KNOTS[:-1], GAP_KNOTS[1:]
    ramps = np.clip((x[:, None] - lo[None, :]) / (hi - lo)[None, :], 0.0, 1.0) * on[:, None]
    return np.column_stack([on.astype(float), ramps])


def gap_offset(theta, gap_days):
    """h (state units): step * 1[gap >= 1 h] + the monotone dose (increments >= 0)."""
    return gap_basis(gap_days) @ np.asarray(theta, float)


def gap_at(theta, days):
    """h at a gap of `days` (>= 1 hour)."""
    return float(gap_offset(theta, np.array([float(days)]))[0])


def fit_gap(m, v, x, it, y, w, a, b, c, d, beta, B, theta0, dose_free=False, refit_ftol=None):
    """Penalised maximum likelihood of the gap term's parameters given the filter's predictive m, v (state units):
    rows with w True; P = c + (d - c) sigmoid(a (m + beta x - B theta - b) / kappa). The summed log loss plus a
    N(0, GAP_PRIOR_SD^2) prior on each parameter, exact gradient, L-BFGS-B with the 9 dose increments bounded at 0 (the
    step is free). Only rows with a nonzero basis row carry likelihood. The prior (version 2, after rig 0a: when no
    return falls between 1 hour and 1 day, the step and the first two ramps are collinear and the unpenalised fit ran
    to step -7.5, ramps +7.9) fixes that direction and is negligible where the data identify the term.
    Flight 2 Amendment 12, both default off: dose_free (h1) leaves the dose increments unbounded; refit_ftol
    (g2) re-runs a pass that stopped with success False and 'ABNORMAL' from theta0 at that ftol (objective,
    gradient, bounds, gtol and maxiter unchanged) and reports that run's success as `converged`. Copied from
    e3_dfix2.fit_gap_copy."""
    from scipy.optimize import minimize
    sel = np.flatnonzero(np.asarray(w, bool) & (B.any(1)))
    ai, bi, ci, di = a[it[sel]], b[it[sel]], c[it[sel]], d[it[sel]]
    kk = ai / np.sqrt(1 + math.pi * ai * ai * np.maximum(v[sel], 0) / 8)
    z0 = m[sel] + beta * x[sel] - bi
    Bs, ys = B[sel], y[sel]

    def f(th):
        L = sigmoid(kk * (z0 - Bs @ th))
        P = np.clip(ci + (di - ci) * L, 1e-9, 1 - 1e-9)
        nll = -float(np.sum(ys * np.log(P) + (1 - ys) * np.log(1 - P))) + 0.5 * float(th @ th) / GAP_PRIOR_SD ** 2
        dP = (di - ci) * L * (1 - L) * kk                    # dP / d(state); d state / d theta = -B
        r = (ys / P - (1 - ys) / (1 - P)) * dP
        return nll, Bs.T @ r + th / GAP_PRIOR_SD ** 2         # gradient of the penalised negative log likelihood
    bounds = [(None, None)] + [((None, None) if dose_free else (0.0, None))] * (B.shape[1] - 1)
    r = minimize(f, np.asarray(theta0, float), jac=True, method="L-BFGS-B", bounds=bounds,
                 options={"maxiter": 1000, "gtol": 1e-5, "ftol": 1e-14})
    g0 = np.abs(f(np.asarray(theta0, float))[1]).max()
    info = {"converged": bool(r.success), "nit": int(r.nit), "nll": float(r.fun), "rows": int(len(sel)),
            "grad0_max": float(g0), "message": str(r.message)}
    if refit_ftol is not None and not info["converged"] and "ABNORMAL" in info["message"]:
        r2 = minimize(f, np.asarray(theta0, float), jac=True, method="L-BFGS-B", bounds=bounds,
                      options={"maxiter": 1000, "gtol": 1e-5, "ftol": refit_ftol})
        info = {**info, "converged": bool(r2.success), "nit": int(r2.nit), "nll": float(r2.fun),
                "message": str(r2.message), "g2": {"abnormal": {"nit": int(r.nit), "nll": float(r.fun)},
                                                   "dtheta_vs_abnormal_max": float(np.abs(r2.x - r.x).max())}}
        return r2.x, info
    return r.x, info


def _item_veff(unc, it, mu, v):
    """The predictive variance of theta_eff - b in units where a is at its mode, with the item's Laplace posterior
    integrated in (sparse-item-pooling README Addendum 2): linearising a (theta - b) around the mode,
    V_eff = v + V_b + mu^2 V_la - 2 mu C ("ab", and "marginal", Addendum 3), or v + V_b ("b"). >= v, as the item
    covariance is PSD."""
    mode, Vb, Vla, C = unc
    if mode == "b":
        return v + Vb[it]
    return v + np.maximum(Vb[it] + mu * mu * Vla[it] - 2 * mu * C[it], 0.0)


def _P_item_b(at, m, mout, vout):
    a, b, c, d, beta = m.items()
    it = at.i
    mm = mout + beta * at.x
    return GS._probit_P(a[it], b[it], c[it], d[it], mm, _item_veff(("b",) + tuple(m.item_var), it, mm - b[it], vout))


def sites_at(o, l_idx, T, K):
    """(Q, Sv, N): each component's evidence for learners l_idx (at.l indices) at claim times T, from answers strictly
    before T, decayed to T when the filter decays before reading (else as last updated, the lazy decay); N the
    number of answers on the component."""
    ag = o["hist"]
    nq = len(l_idx)
    keys = (l_idx.astype(np.int64)[:, None] * K + np.arange(K)[None, :]).ravel()
    TT = np.repeat(T, K)
    comb = ag["key"].astype(np.float64) * 1e9 + ag["t"]
    pos = np.searchsorted(comb, keys.astype(np.float64) * 1e9 + TT, side="left") - 1
    pp = np.maximum(pos, 0)
    ok = (pos >= 0) & (ag["key"][pp] == keys)
    if not o.get("decay_read"):
        ret = 1.0
    else:
        ret = FORGET.claim(ag, pp, ok, TT)
    Q = np.where(ok, ag["q"][pp] * ret, 0.0).reshape(nq, K)
    Sv = np.where(ok, ag["s"][pp] * ret, 0.0).reshape(nq, K)
    N = np.where(ok, ag["R"][pp] + 1, 0).reshape(nq, K)
    return Q, Sv, N


def posterior(prior, Q, Sv):
    """The filter's Gaussian posterior from aggregated sites (the dense r = 1 filter's formulas, closed form):
    per component mean and variance of the linear predictor without the practice term, the general level's mean and
    variance, and the per-component loading of the posterior on g (for cross-covariances)."""
    W, D, mu = prior.W[:, 0][None, :], prior.D[None, :], prior.mu[None, :]
    den = 1 + D * Q
    phi = Q / den
    psi = (Sv - mu * Q) / den
    A = 1 + (phi * W * W).sum(1)
    eta = (psi * W).sum(1)
    mg, vg = eta / A, 1 / A
    rho = D * Q / den
    mk = (1 - rho) * (mu + W * mg[:, None]) + D * Sv / den
    load = (1 - rho) * W
    vk = load ** 2 * vg[:, None] + D / den
    return {"m": mk, "v": vk, "mg": mg, "vg": vg, "load": load, "resid": D / den}


def prior_only(prior, n):
    W, D, mu = prior.W[:, 0], prior.D, prior.mu
    return {"m": np.broadcast_to(mu, (n, len(mu))).copy(), "v": np.broadcast_to(W ** 2 + D, (n, len(mu))).copy(),
            "mg": np.zeros(n), "vg": np.ones(n), "load": np.broadcast_to(W, (n, len(mu))).copy(),
            "resid": np.broadcast_to(D, (n, len(mu))).copy()}


# ---------------------------------------------------------------- the reference success logit and claims

def to_ref(m: Model, s, k):
    return logit(m.c_cr + (m.d_cr - m.c_cr) * sigmoid(m.a_ref[k] * (s - m.b_ref[k])))


def ref_cut(m: Model, cut, k):
    """The s that maps to s^ = cut (+-inf when cut is outside the CR asymptotes)."""
    p = sigmoid(cut)
    z = (p - m.c_cr) / (m.d_cr - m.c_cr)
    out = np.where(z <= 0, -np.inf, np.where(z >= 1, np.inf, m.b_ref[k] + logit(np.clip(z, 1e-12, 1 - 1e-12)) / m.a_ref[k]))
    return out


def gauss_summary(m: Model, mean, var, k, cut):
    """Posterior summaries of s^ from a Gaussian on s: mean (quadrature), central 50/80/95% bounds, P(s^ > cut)."""
    from scipy.stats import norm
    sd = np.sqrt(np.maximum(var, 1e-12))
    pts = mean[..., None] + sd[..., None] * GH_X
    emean = (to_ref(m, pts, k[..., None]) * GH_W).sum(-1)
    out = {"mean": emean}
    for lev in (50, 80, 95):
        zq = norm.ppf(0.5 + lev / 200)
        out[f"lo{lev}"] = to_ref(m, mean - zq * sd, k)
        out[f"hi{lev}"] = to_ref(m, mean + zq * sd, k)
    sc = ref_cut(m, cut, k)
    out["P"] = norm.sf((sc - mean) / sd)
    return out


def compensatory(post, beta_x, w, comps):
    """w's over components `comps` (weights w): mean and variance, keeping the covariance through g."""
    w = np.asarray(w, float)
    mean = ((post["m"][:, comps] + beta_x[:, comps]) * w).sum(1)
    lw = (post["load"][:, comps] * w).sum(1)
    var = lw ** 2 * post["vg"] + (post["resid"][:, comps] * w ** 2).sum(1)
    return mean, var


def conjunctive(post, beta_x, comps, cut_s, draws=4000, rng=None):
    """P(min over comps of s_k > cut_s[k]) by Monte Carlo from the joint posterior (g shared)."""
    rng = np.random.default_rng(0) if rng is None else rng
    n = len(post["mg"])
    zg = rng.standard_normal((draws, n))
    ok = np.ones((draws, n), bool)
    for k in comps:
        s = (post["m"][:, k] + beta_x[:, k])[None, :] + post["load"][:, k][None, :] * np.sqrt(post["vg"])[None, :] * zg \
            + np.sqrt(post["resid"][:, k])[None, :] * rng.standard_normal((draws, n))
        ok &= s > cut_s[k]
    return ok.mean(0)


# ---------------------------------------------------------------- E1: BKT per component

def _pair_sequences(at: Att, K, cap=None):
    key = at.l.astype(np.int64) * K + at.k
    o = np.lexsort((at.t, key))
    ks = key[o]
    st = np.r_[True, ks[1:] != ks[:-1]]
    r = np.arange(len(ks)) - np.maximum.accumulate(np.where(st, np.arange(len(ks)), 0))
    pid = np.cumsum(st) - 1
    return o, ks, r, pid


def fit_bkt(at: Att, K, iters=25, cap=150, log=print):
    """Baum-Welch per component on the calibration cohort (no forgetting), sequences capped at `cap` answers."""
    o, ks, r, pid = _pair_sequences(at, K)
    y_all = at.y[o]
    prm = np.tile(np.array([0.3, 0.1, 0.2, 0.1]), (K, 1))
    comp_of_pair = (ks // K) * 0 + ks % K
    for k in range(K):
        sel = (comp_of_pair == k) & (r < cap)
        if sel.sum() < 200:
            continue
        p_ids, p_inv = np.unique(pid[sel], return_inverse=True)
        P = len(p_ids)
        Lmax = int(r[sel].max()) + 1
        Y = np.full((P, Lmax), np.nan)
        Y[p_inv, r[sel]] = y_all[sel]
        Mk = ~np.isnan(Y)
        Y0 = np.nan_to_num(Y)
        L0, T, G, S = prm[k]
        for _ in range(iters):
            e1 = np.where(Mk, np.where(Y0 == 1, 1 - S, S), 1.0)     # P(y | known)
            e0 = np.where(Mk, np.where(Y0 == 1, G, 1 - G), 1.0)     # P(y | unknown)
            al = np.zeros((P, Lmax, 2))
            sc = np.ones((P, Lmax))
            prior1 = np.full(P, L0)
            for t in range(Lmax):
                if t > 0:
                    a0, a1 = al[:, t - 1, 0], al[:, t - 1, 1]
                    prior1 = np.where(Mk[:, t], a1 + a0 * T, a1)
                f1 = prior1 * e1[:, t]
                f0 = (1 - prior1) * e0[:, t]
                z = f1 + f0
                sc[:, t] = z
                al[:, t, 1], al[:, t, 0] = f1 / z, f0 / z
            be = np.ones((P, Lmax, 2))
            for t in range(Lmax - 2, -1, -1):
                nxt = Mk[:, t + 1]
                b1 = be[:, t + 1, 1] * e1[:, t + 1]
                b0 = be[:, t + 1, 0] * e0[:, t + 1]
                z = sc[:, t + 1]
                be[:, t, 1] = np.where(nxt, b1 / z, 1.0)                   # known stays known
                be[:, t, 0] = np.where(nxt, (T * b1 + (1 - T) * b0) / z, 1.0)
            gam = al * be
            gam /= gam.sum(-1, keepdims=True)
            # transitions unknown -> known between t and t+1
            num_T, den_T = 0.0, 0.0
            for t in range(Lmax - 1):
                nxt = Mk[:, t + 1]
                xi = al[:, t, 0] * T * e1[:, t + 1] * be[:, t + 1, 1] / sc[:, t + 1]
                num_T += float(xi[nxt].sum())
                den_T += float(gam[:, t, 0][nxt].sum())
            L0 = float(gam[:, 0, 1].mean())
            T = num_T / max(den_T, 1e-9)
            g1 = gam[..., 1][Mk]
            g0 = gam[..., 0][Mk]
            yy = Y0[Mk]
            G = float((g0 * yy).sum() / max(g0.sum(), 1e-9))
            S = float((g1 * (1 - yy)).sum() / max(g1.sum(), 1e-9))
            L0, T, G, S = (float(np.clip(v, 1e-3, 1 - 1e-3)) for v in (L0, T, min(G, 0.5), min(S, 0.5)))
        prm[k] = (L0, T, G, S)
    fitted = np.array([((ks % K == k) & (r < cap)).sum() >= 200 for k in range(K)])
    if fitted.any():
        log(f"  BKT fitted on {int(fitted.sum())} components: median L0 {np.median(prm[fitted, 0]):.2f} "
            f"T {np.median(prm[fitted, 1]):.3f} G {np.median(prm[fitted, 2]):.2f} S {np.median(prm[fitted, 3]):.2f}")
    return prm


def run_bkt(at: Att, m: Model):
    """Forward filter per (learner, component): predictive P(correct) before each answer and P(known) after it
    (post-transition), rows in at's order."""
    K = m.K
    o, ks, r, pid = _pair_sequences(at, K)
    k = ks % K
    L0, T, G, S = (m.bkt[k, j] for j in range(4))
    y = at.y[o]
    Pk = np.empty(len(o))
    Ppred = np.empty(len(o))
    post = np.empty(len(o))
    for rr in range(int(r.max()) + 1 if len(r) else 0):
        idx = np.flatnonzero(r == rr)
        prior1 = L0[idx] if rr == 0 else post[idx - 1]
        Ppred[idx] = prior1 * (1 - S[idx]) + (1 - prior1) * G[idx]
        l1 = prior1 * np.where(y[idx] == 1, 1 - S[idx], S[idx])
        l0 = (1 - prior1) * np.where(y[idx] == 1, G[idx], 1 - G[idx])
        cond = l1 / (l1 + l0)
        post[idx] = cond + (1 - cond) * T[idx]
    out_pred, out_post = np.empty(len(o)), np.empty(len(o))
    out_pred[o], out_post[o] = Ppred, post
    return {"P": out_pred, "known": out_post}


# ---------------------------------------------------------------- E2: Elo with g

def run_elo(at: Att, m: Model, cK=None):
    """Hierarchical Elo: s = g_l + u_lk (u initialised at mu_k), K_n = c / (5 + n) on g (n: the learner's answers) and
    on u (n: answers on k); P from the 4PL items with the practice term. Variance per component: 1 / (prior precision +
    the component's accumulated Fisher information). Returns per attempt the predictive P and the post-update g, u_k,
    v_k (rows in at's order)."""
    cK = m.elo_c if cK is None else cK
    a, b, c, d, beta = m.items()
    K = m.K
    W, D, mu = m.prior.W[:, 0], m.prior.D, m.prior.mu
    g = np.zeros(at.nl)
    u = np.broadcast_to(mu, (at.nl, K)).copy()
    nlr = np.zeros(at.nl)
    nk = np.zeros((at.nl, K))
    info = np.zeros((at.nl, K))
    P_out, g_out, u_out, v_out = (np.empty(at.n) for _ in range(4))
    for idx in at.steps:
        l, k, it = at.l[idx], at.k[idx], at.i[idx]
        s = g[l] + u[l, k] + beta * at.x[idx]
        L = sigmoid(a[it] * (s - b[it]))
        P = np.clip(c[it] + (d[it] - c[it]) * L, 1e-6, 1 - 1e-6)
        P_out[idx] = P
        err = at.y[idx] - P
        g[l] += cK / (5 + nlr[l]) * err
        u[l, k] += cK / (5 + nk[l, k]) * err
        dP = (d[it] - c[it]) * a[it] * L * (1 - L)
        info[l, k] += dP * dP / (P * (1 - P))
        nlr[l] += 1
        nk[l, k] += 1
        g_out[idx], u_out[idx] = g[l], u[l, k]
        v_out[idx] = 1 / (1 / (W[k] ** 2 + D[k]) + info[l, k])
    return {"P": P_out, "g": g_out, "u": u_out, "v": v_out}


def fit_elo_c(at: Att, m: Model, grid=(0.5, 1.0, 2.0, 4.0, 8.0, 16.0), log=print):
    best, arg = np.inf, grid[0]
    for cK in grid:
        P = run_elo(at, m, cK)["P"]
        ll = float(-(at.y * np.log(P) + (1 - at.y) * np.log(1 - P)).mean())
        if ll < best:
            best, arg = ll, cK
    log(f"  Elo c {arg} (next-answer log loss {best:.4f})")
    return arg


def elo_at(at: Att, eo, l_idx, T, K, m: Model):
    """Elo state for learners l_idx at claim times T: mean (g + u_k) and variance per component, from the last
    answer before T (the learner's last for g; the component's last for u and v)."""
    nq = len(l_idx)
    lt = at.l.astype(np.float64) * 1e9 + at.t   # at is learner-time sorted
    pos = np.searchsorted(lt, l_idx.astype(np.float64) * 1e9 + T, side="left") - 1
    okl = (pos >= 0) & (at.l[np.maximum(pos, 0)] == l_idx)
    g = np.where(okl, eo["g"][np.maximum(pos, 0)], 0.0)
    W, D, mu = m.prior.W[:, 0], m.prior.D, m.prior.mu
    key = at.l.astype(np.int64) * K + at.k
    o = np.lexsort((at.t, key))
    comb = key[o].astype(np.float64) * 1e9 + at.t[o]
    keys = (l_idx.astype(np.int64)[:, None] * K + np.arange(K)[None, :]).ravel()
    p2 = np.searchsorted(comb, keys * 1e9 + np.repeat(T, K), side="left") - 1
    ok = (p2 >= 0) & (key[o][np.maximum(p2, 0)] == keys)
    src = o[np.maximum(p2, 0)]
    u = np.where(ok, eo["u"][src], np.tile(mu, nq)).reshape(nq, K)
    v = np.where(ok, eo["v"][src], np.tile(W ** 2 + D, nq)).reshape(nq, K)
    return g[:, None] + u, v


def bkt_at(at: Att, bo, l_idx, T, m: Model):
    K = m.K
    key = at.l.astype(np.int64) * K + at.k
    o = np.lexsort((at.t, key))
    comb = key[o].astype(np.float64) * 1e9 + at.t[o]
    nq = len(l_idx)
    keys = (l_idx.astype(np.int64)[:, None] * K + np.arange(K)[None, :]).ravel()
    p2 = np.searchsorted(comb, keys * 1e9 + np.repeat(T, K), side="left") - 1
    ok = (p2 >= 0) & (key[o][np.maximum(p2, 0)] == keys)
    return np.where(ok, bo["known"][o[np.maximum(p2, 0)]], np.tile(m.bkt[:, 0], nq)).reshape(nq, K)


# ---------------------------------------------------------------- support decomposition (Amendment A3)

def support(prior, Q, Sv, k, beta_x):
    """Fixed-site decomposition for component claims on k (one per row): posteriors V0 (prior), Vd (own sites), Vl
    (other components' sites), V (all), each as (mean incl. practice term, variance) on s."""
    n = Q.shape[0]
    rows = np.arange(n)
    own = np.zeros_like(Q)
    own[rows, k] = Q[rows, k]
    owns = np.zeros_like(Sv)
    owns[rows, k] = Sv[rows, k]
    out = {}
    for name, (q, s) in {"V0": (np.zeros_like(Q), np.zeros_like(Sv)), "Vd": (own, owns),
                         "Vl": (Q - own, Sv - owns), "V": (Q, Sv)}.items():
        p = posterior(prior, q, s)
        out[name] = (p["m"][rows, k] + beta_x, p["v"][rows, k])
    P0, Pd, Pl, P = (1 / out[x][1] for x in ("V0", "Vd", "Vl", "V"))
    out["shares"] = {"direct_first_direct": (Pd - P0) / P, "direct_first_links": (P - Pd) / P,
                     "links_first_links": (Pl - P0) / P, "links_first_direct": (P - Pl) / P}
    out["shares"]["interaction"] = out["shares"]["direct_first_direct"] - out["shares"]["links_first_direct"]
    return out


def selftest_g2() -> dict:
    """Flight 2 Amendment 12: g2's refit branch, forced. On a small synthetic gap problem, scipy's minimize is
    wrapped so that its FIRST call reports success False with an 'ABNORMAL' message (its x unchanged). Checks:
    (a) refit_ftol=1e-10: exactly two calls; the second from the same theta0, bounds, gtol and maxiter, at ftol 1e-10;
    fit_gap returns the second call's x, and `converged` is its success; info carries g2; the x equals a direct
    minimize at ftol 1e-10 bit for bit. (b) refit_ftol None (registered): one call, the forced failure passes through
    (converged False, the first call's x). (c) a first call that succeeds: one call even with refit_ftol set.
    The forced first pass's x is shifted by .5, so returning it instead of the refit's fails (a).
    (d) dose_free: the dose bounds are (None, None) in both calls; off, (0, None). Returns {check: bool}."""
    import scipy.optimize as so
    rng = np.random.default_rng(12)
    n, I = 4000, 20
    gd = np.where(rng.random(n) < .3, np.nan, np.exp(rng.uniform(-4, 4, n)))
    B = gap_basis(gd)
    it = rng.integers(0, I, n)
    a, b = np.full(I, 1.2), rng.normal(0, .5, I)
    c, d = np.full(I, .2), np.full(I, .97)
    m, v, x = rng.normal(0, 1, n), np.full(n, .3), rng.integers(0, 5, n).astype(float)
    theta_true = np.r_[-.3, np.full(9, .05)]
    z = m + .1 * x - B @ theta_true - b[it]
    y = (rng.random(n) < c[it] + (d[it] - c[it]) / (1 + np.exp(-a[it] * z))).astype(float)
    w, theta0 = np.ones(n, bool), np.zeros(10)
    real, calls, first_x = so.minimize, [], []

    def wrapped(fail_first):
        def mz(fun, x0, **kw):
            calls.append({"x0": np.array(x0, float), **{k: v for k, v in kw.items()}})
            r = real(fun, x0, **kw)
            if fail_first and len(calls) == 1:
                r.success, r.message = False, "ABNORMAL_TERMINATION_IN_LNSRCH (forced by selftest_g2)"
                r.x = r.x + 0.5                              # a first-pass x no refit can return by accident
                first_x.append(np.array(r.x))
            return r
        return mz
    out = {}
    try:
        for free in (False, True):
            tag = "free" if free else "bounded"
            calls.clear(); first_x.clear(); so.minimize = wrapped(True)
            th, info = fit_gap(m, v, x, it, y, w, a, b, c, d, .1, B, theta0, dose_free=free, refit_ftol=1e-10)
            c1, c2 = (calls + [None, None])[:2]
            so.minimize = real
            want_b = (None, None) if free else (0.0, None)
            out[f"a {tag}: two calls"] = len(calls) == 2
            out[f"a {tag}: the returned x is not the first pass's"] = len(first_x) == 1 and \
                bool(np.abs(th - first_x[0]).min() > 0.1)
            out[f"a {tag}: refit from theta0, same bounds/gtol/maxiter, ftol 1e-10"] = bool(
                c2 is not None and np.array_equal(c2["x0"], theta0) and c2["bounds"] == c1["bounds"]
                and c2["options"] == {**c1["options"], "ftol": 1e-10} and c1["options"]["ftol"] == 1e-14)
            out[f"a {tag}: info carries g2, converged is the refit's success"] = "g2" in info and \
                info["converged"] is True and "ABNORMAL" not in info["message"]
            out[f"d {tag}: dose bounds"] = all(bd == want_b for bd in c1["bounds"][1:]) and c1["bounds"][0] == (None, None)
            # the refit's x, bit for bit against a direct run at ftol 1e-10 through fit_gap's own objective
            calls.clear(); so.minimize = wrapped(False)
            th_ok, _ = fit_gap(m, v, x, it, y, w, a, b, c, d, .1, B, theta0, dose_free=free, refit_ftol=1e-10)
            so.minimize = real
            calls_ok = len(calls)
            out[f"c {tag}: a first call that succeeds is not refitted"] = calls_ok == 1
            # a direct ftol 1e-10 run on fit_gap's own objective (captured from a registered call)
            fobj = None

            def capture(fun, x0, **kw):
                nonlocal fobj
                fobj = fun
                return real(fun, x0, **kw)
            so.minimize = capture
            fit_gap(m, v, x, it, y, w, a, b, c, d, .1, B, theta0, dose_free=free)
            so.minimize = real
            r_direct = real(fobj, np.asarray(theta0, float), jac=True, method="L-BFGS-B", bounds=c1["bounds"],
                            options={"maxiter": 1000, "gtol": 1e-5, "ftol": 1e-10})
            out[f"a {tag}: returned x == a direct ftol 1e-10 run, bit for bit"] = th.tobytes() == r_direct.x.tobytes()
            calls.clear(); first_x.clear(); so.minimize = wrapped(True)
            th_n, info_n = fit_gap(m, v, x, it, y, w, a, b, c, d, .1, B, theta0, dose_free=free)
            so.minimize = real
            out[f"b {tag}: refit_ftol None passes the forced failure through"] = len(calls) == 1 and \
                info_n["converged"] is False and "g2" not in info_n and th_n.tobytes() == first_x[0].tobytes()
            del th_ok, th_n
    finally:
        so.minimize = real
    out["PASS"] = all(out.values())
    return out
