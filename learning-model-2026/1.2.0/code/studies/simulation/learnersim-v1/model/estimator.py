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

Option, off by default: E3-A12+RE, a learner level and an AR(1) day effect on each answer's linear predictor, filtered
beside E3 ("EB", empirical Bayes; the arm the name means) or jointly with it ("RE-J"): run_filter(re=...) or set_re,
the claim-time shift by re_claim, the variance components by fit_re (RE_ARMS; checks/test_e3_re.py).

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
              gap_refit_ftol=None, graph=None, loadings_tau=None, units=None) -> Model:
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
    gap_refit_ftol (g2: 1e-10) refits a gap pass that stopped ABNORMAL from its own start at that ftol (fit_gap).
    Two options, both off by default (None; off, calibrate is unchanged and m.meta gains neither key):
    graph ({"B": (K, R), "w"}, graph_prior) stores the graph prior in m.meta["graph"], so run_filter runs at rank
    1 + R (stages 1-3 are E3's, as the research study calibrated them); loadings_tau (the adopted XES3G5M estimator:
    .25) adds K16's loading fit after stage 3 (fit_loadings, under the graph prior if set): b is refitted with the
    loadings, m.meta["loadings"] holds them and m.meta["loadings_fit"] the fit's summary. Neither is built with a
    grading likelihood, the gap term or item variances.
    units (option, off by default: None leaves calibrate unchanged): E3's unit level in the flat form (unit_level's
    dict). The answers are re-tagged with their items' units (units_obs) and every stage runs at unit grain: item_comp
    and K are replaced by the units' (units_item_comp, units["K"]); m.meta["unit_level"] records the units. Filter the
    model on units_obs(ob, units) and read modules with module_posterior."""
    if units is not None:
        ob, item_comp, K = units_obs(ob, units), units_item_comp(units), int(units["K"])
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
    lo_fit = None
    if graph is not None or loadings_tau is not None:
        if lik or gap_term is not None or item_unc is not None:
            raise ValueError("graph and loadings_tau are not built with a grading likelihood, gap_term or item_unc")
        if loadings_tau is not None:
            tmp.a, tmp.b, tmp.beta = a, b, float(beta)
            b, lo_k16, summ_k16 = fit_loadings(at, tmp, loadings_tau, graph=graph, decay_read=decay_read, log=log)
            lo_fit = (lo_k16, summ_k16)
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
    if units is not None:
        m.meta["unit_level"] = {"form": "flat", "item_units": units["item_units"], "unit_module": units["unit_module"],
                                "K_modules": int(units["K_modules"])}
    if graph is not None:
        m.meta["graph"] = {"B": np.asarray(graph["B"], float), "w": float(graph["w"])}
    if lo_fit is not None:
        m.meta["loadings"], m.meta["loadings_fit"] = lo_fit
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

def run_filter(at: Att, m: Model, prior=None, adf=True, decay_read=None, engine="own", re=None, spare_general=None,
               loadings=None, graph=None):
    """The coupled filter (dense prior, one factor) on the attempts: per attempt the predictive P, m, v; the history
    of every (learner, component) evidence after each update (for claim-time posteriors); the clipped-site count.

    engine "own" is this module's implementation: per step it reads each learner's per-component evidence (q, s),
    decayed to the answer's time first when decay_read (the design note's "decays before it is read"), forms the
    closed-form posterior, takes e3_core.step at the predictive, and adds the site to the decayed evidence. With
    decay_read False the evidence decays only at the component's next update (lazy). The forgetting term is FORGET
    (set_forgetting). "own" is the only engine here.

    re: the learner and day random effects (E3-A12+RE; see RE_ARMS and re_claim), a dict {mode, su2, sw2, rho, qu}, or
    None to read m.meta.get("re"). None there too (the default) runs E3 unchanged: no line of the default path reads
    it. With it, out["re"] carries the random effects' state after each answer and the answers' log predictive.

    spare_general (option, off by default; None reads m.meta.get("spare_general", False)): the forecast reads the
    general factor's posterior (mg, vg) from a second evidence store that receives the same sites but never decays,
    and each component's own part from the decayed store as before. So forgetting reaches only the component-specific
    part of the learner's state, not the shared factor (the e3-decay-rivals study's SPARE arm). The sites, the history
    and every claim read the decayed store, as without it. With no time elapsed both stores are equal and the outputs
    are E3's bit for bit; off, no line of the default path changes (checks/test_e3_spare_general.py).

    loadings (option, off by default; None reads m.meta.get("loadings")): K16's free item loadings, run by
    run_filter_loadings (its docstring has the algebra). None there too runs E3 unchanged: this one dispatch is the
    only line the default path gains (checks/test_e3_loadings.py).

    graph (option, off by default; None reads m.meta.get("graph")): the graph prior on the components' own parts,
    {"B": (K, R) band kernel, "w": weight} (graph_prior), run by run_filter_graph at rank 1 + R, with the loadings if
    they are set. None there too runs the path above unchanged: these lines are all the default path gains
    (checks/test_e3_graph_prior.py)."""
    gr = m.meta.get("graph") if graph is None else graph
    if gr is not None:
        return run_filter_graph(at, m, gr, lo=m.meta.get("loadings") if loadings is None else loadings, prior=prior,
                                adf=adf, decay_read=decay_read, engine=engine, re=re, spare_general=spare_general)
    lo = m.meta.get("loadings") if loadings is None else loadings
    if lo is not None:
        return run_filter_loadings(at, m, lo, prior=prior, adf=adf, decay_read=decay_read, engine=engine, re=re,
                                   spare_general=spare_general)
    pr = m.prior if prior is None else prior
    decay_read = m.meta.get("decay_read", False) if decay_read is None else decay_read
    spare_general = bool(m.meta.get("spare_general", False) if spare_general is None else spare_general)
    a, b, c, d, beta = m.items()
    K = m.K
    if engine != "own":
        raise ValueError(f"engine {engine!r} is not in this repository: E3 runs on its own engine ('own')")
    W, D, mu = pr.W[:, 0], pr.D, pr.mu
    nl = at.nl
    q, sv = np.zeros((nl, K)), np.zeros((nl, K))
    tl = np.full((nl, K), np.nan)
    if spare_general:
        qG, sG = np.zeros((nl, K)), np.zeros((nl, K))     # the general factor's store: same sites, never decayed
    Pout, mout, vout, Jout = np.empty(at.n), np.empty(at.n), np.empty(at.n), np.empty(at.n)
    smax = at.S.shape[1]
    hq, hs = np.zeros((at.n, smax)), np.zeros((at.n, smax))
    law = FORGET
    fst = law.init(nl, K) if law.stateful else None
    hf = {f: np.zeros((at.n, smax)) for f in law.hist_fields} if fst is not None else {}
    gp = m.meta.get("gap")                                  # the gap term's parameters (None: no term)
    rec = m.meta.get("re") if re is None else re
    if rec is not None:
        rec = _re_par(rec)
        if m.item_var is not None:
            raise NotImplementedError("the random-effect option is built for item modes only (item_var None)")
        re_st = _re_init(nl, rec, at)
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
        qF, sF = (qG[l], sG[l]) if spare_general else (qL, sL)
        den = 1 + D[None, :] * qF
        phi = qF / den
        psi = (sF - mu[None, :] * qF) / den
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
        if rec is None:
            g, J = F.step(a[it], b[it], c[it], d[it], sx, v, at.y[idx], adf)
            Js, gs = J, g
        else:
            g, J, Js, gs, P_re = _re_step(re_st, rec, idx, l, a[it], b[it], c[it], d[it], sx, v, at.y[idx], adf)
            if rec["mode"] == "joint":
                Pout[idx] = P_re
        Jout[idx] = J
        if decay_read:
            qb, sb = qk, sk                                   # already decayed to t
        else:
            rr = rr_all[rows, Sc]
            qb, sb = qk * rr, sk * rr                         # lazy: decayed at the update
        qn = (qb + (Js / nS)[:, None]) * Mf
        sn = (sb + ((Js[:, None] * mk + gs[:, None]) / nS[:, None])) * Mf
        r_, c_ = np.nonzero(M)
        q[l[r_], Sc[r_, c_]] = qn[r_, c_]
        sv[l[r_], Sc[r_, c_]] = sn[r_, c_]
        if spare_general:
            qGk, sGk = qF[rows, Sc], sF[rows, Sc]
            qG[l[r_], Sc[r_, c_]] = ((qGk + (Js / nS)[:, None]) * Mf)[r_, c_]
            sG[l[r_], Sc[r_, c_]] = ((sGk + ((Js[:, None] * mk + gs[:, None]) / nS[:, None])) * Mf)[r_, c_]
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
    if spare_general:
        out["spare_general"] = True
    if gp is not None:
        out["h"], out["gap_days"] = hout, gout
    if rec is not None:
        out["re"] = {"par": rec, "hu": re_st["hu"], "day": re_st["dayi"], "P": re_st["P"], "lp": re_st["lp"]}
    if unc is not None:
        out["P_point"] = Ppt                               # the same run's prediction at the item's mode
        out["P_b"] = _P_item_b(at, m, mout, vout)          # difficulty-only widening, reported (Addendum 2, 3)
    return out


# ---------------------------------------------------------------- K16: free item loadings (option)
# E3 gives each answer one site on its component's whole state s_k = mu_k + lambda_k g + u_k, so an item's weight on
# the general level g is fixed at a_i lambda_k and its weight on the component's own part u_k at a_i (the N1 form of
# research study k16-real). K16 frees both per item: the item's latent combination is
#     x_i = sum_k mu_k / nS + sum_k (eg_i lambda_k / nS) g + sum_k (eu_ik / nS) u_k,
# eg_i and eu_ik multipliers on N1's coefficients (all 1: N1, E3 itself). So the filter tracks g and each u_k
# separately: each (learner, component) store is a Gaussian message on (g, u_k) (a 2 x 2 precision and a 2-vector),
# not E3's scalar message on s_k. E3's message (q, s) is the rank-1 case, precision q v v^T and linear term
# (s - mu_k q) v with v = (lambda_k, 1); every slot direction is v when eg = eu = 1, so K16 at zero departure is E3
# (checks/test_e3_loadings.py, to 1e-9). The research study holds the rank-r version with a graph prior.
# The loadings live in E3's units here; k16_std / k16_from_std are the scale step to K16's standardised loadings
# (each latent at unit prior variance, the item's slope a_i folded in): Lg_i = a_i eg_i mean_k lambda_k,
# Lm_ik = a_i eu_ik sqrt(D_k) / nS. Off by default (m.meta has no "loadings"): run_filter is E3 byte for byte.

def k16_identity(n_items: int, smax: int) -> dict:
    """The zero departure: every multiplier 1 (K16 equals N1, which is E3)."""
    return {"eg": np.ones(n_items), "eu": np.ones((n_items, smax))}


def k16_std(m: Model, lo: dict, item_slots: np.ndarray, prior=None) -> tuple:
    """The scale step, E3 units -> K16's standardised loadings. item_slots (I x smax, -1 padded): each item's
    components in the slot order the filter reads (Att.S's row for that item). Returns (Lg (I,), Lm (I, smax), 0 on
    padded slots)."""
    pr = m.prior if prior is None else prior
    lam, D = pr.W[:, 0], pr.D
    M = item_slots >= 0
    Sc = np.where(M, item_slots, 0)
    nS = np.maximum(M.sum(1), 1)
    Lg = m.a * lo["eg"] * (np.where(M, lam[Sc], 0).sum(1) / nS)
    Lm = np.where(M, m.a[:, None] * lo["eu"] * np.sqrt(D[Sc]) / nS[:, None], 0.0)
    return Lg, Lm


def k16_from_std(m: Model, Lg: np.ndarray, Lm: np.ndarray, item_slots: np.ndarray, prior=None) -> dict:
    """The scale step's inverse: standardised loadings -> multipliers (an item whose mean lambda is 0 keeps eg 1)."""
    pr = m.prior if prior is None else prior
    lam, D = pr.W[:, 0], pr.D
    M = item_slots >= 0
    Sc = np.where(M, item_slots, 0)
    nS = np.maximum(M.sum(1), 1)
    gbar = m.a * (np.where(M, lam[Sc], 0).sum(1) / nS)
    eg = np.where(np.abs(gbar) > 1e-12, Lg / np.where(np.abs(gbar) > 1e-12, gbar, 1.0), 1.0)
    ubar = m.a[:, None] * np.sqrt(D[Sc]) / nS[:, None]
    eu = np.where(M, Lm / np.where(M, ubar, 1.0), 1.0)
    return {"eg": eg, "eu": eu}


def run_filter_loadings(at: Att, m: Model, lo: dict, prior=None, adf=True, decay_read=None, engine="own", re=None,
                        spare_general=None):
    """E3's filter with K16's free item loadings lo = {"eg": (I,), "eu": (I, smax)} (multipliers on N1's coefficients;
    eu's columns follow the slot order of Att.S, which is the item's for every row). Per step, for learner l:
      each component's message (Lam_k 2 x 2, eta_k 2) on (g, u_k), decayed by the forgetting law as E3's (q, s) are
      (lazily at the component's update, or before the read with decay_read);
      u_k integrated out under N(0, D_k): den = 1 + D Lam22, Lam'11 = Lam11 - D Lam12^2 / den,
      eta'1 = eta1 - D Lam12 eta2 / den; g's posterior A = 1 + sum_k Lam'11, mg = sum eta'1 / A, vg = 1/A;
      E[u_k | g] = kap_k + al_k g, kap = D eta2 / den, al = -D Lam12 / den, Var = D / den;
      the item's coefficients gam_k = eg lambda_k / nS on g and nu_k = eu_k / nS on u_k:
      m = sum mu_k / nS + sum gam_k mg + sum nu_k (kap_k + al_k mg), Lg = sum (gam_k + nu_k al_k),
      v = Lg^2 vg + sum nu_k^2 D / den;
      the step (e3_core.step) at (m + beta x, v) gives (g~, J); slot k gets the site along d_k = nS (gam_k, nu_k):
      Lam_k += (J / nS) d d^T, eta_k += ((J d.E[(g, u_k)] + g~) / nS) d.
    Built for the default path and decay_read: no gap term, no random effects, no spare_general store, items at their
    modes; any of those raises. Returns P, m, v, J, the clipped count; "hist" is None (claim-time posteriors are not
    built for this option)."""
    pr = m.prior if prior is None else prior
    decay_read = m.meta.get("decay_read", False) if decay_read is None else decay_read
    if engine != "own":
        raise ValueError(f"engine {engine!r} is not in this repository: E3 runs on its own engine ('own')")
    if (re is not None or m.meta.get("re") is not None or m.meta.get("gap") is not None or m.item_var is not None
            or spare_general or m.meta.get("spare_general")):
        raise NotImplementedError("loadings are built for E3's default path (and decay_read) only")
    a, b, c, d, beta = m.items()
    K = m.K
    lam, D, mu = np.asarray(pr.W)[:, 0], pr.D, pr.mu
    eg = np.asarray(lo["eg"], float)
    eu = np.asarray(lo["eu"], float)
    smax = at.S.shape[1]
    if eu.shape[1] < smax:
        raise ValueError("loadings['eu'] has fewer slot columns than the answers' slots")
    eu = eu[:, :smax]
    nl = at.nl
    L11, L12, L22 = np.zeros((nl, K)), np.zeros((nl, K)), np.zeros((nl, K))
    e1, e2 = np.zeros((nl, K)), np.zeros((nl, K))
    tl = np.full((nl, K), np.nan)
    Pout, mout, vout, Jout = np.empty(at.n), np.empty(at.n), np.empty(at.n), np.empty(at.n)
    law = FORGET
    fst = law.init(nl, K) if law.stateful else None
    for idx in at.steps:
        l = at.l[idx]
        t = at.t[idx]
        M = at.M[idx]
        Mf = M.astype(float)
        Sc = np.where(M, at.S[idx], 0)
        rr_all = law.r_rows(fst, l, t[:, None] - tl[l], t)
        a11, a12, a22, h1, h2 = L11[l], L12[l], L22[l], e1[l], e2[l]
        if decay_read:
            a11, a12, a22, h1, h2 = (z * rr_all for z in (a11, a12, a22, h1, h2))
        den = 1 + D[None, :] * a22
        p11 = a11 - D[None, :] * a12 * a12 / den
        p1 = h1 - D[None, :] * a12 * h2 / den
        A = 1 + p11.sum(1)
        mg, vg = p1.sum(1) / A, 1 / A
        rows = np.arange(len(idx))[:, None]
        k11, k12, k22, k1, k2 = (z[rows, Sc] for z in (a11, a12, a22, h1, h2))
        Dk, muk, lk = D[Sc], mu[Sc], lam[Sc]
        denk = 1 + Dk * k22
        kap = Dk * k2 / denk
        al = -Dk * k12 / denk
        resid = Dk / denk
        nS = at.nS[idx].astype(float)
        it = at.i[idx]
        gam = eg[it][:, None] * lk / nS[:, None] * Mf
        nu = eu[it] / nS[:, None] * Mf
        Eu = kap + al * mg[:, None]
        mm = (muk * Mf).sum(1) / nS + (gam * mg[:, None]).sum(1) + (nu * Eu).sum(1)
        Lg = (gam + nu * al).sum(1)
        v = Lg ** 2 * vg + (nu * nu * resid).sum(1)
        sx = mm + beta * at.x[idx]
        Pout[idx] = GS._probit_P(a[it], b[it], c[it], d[it], sx, v)
        mout[idx], vout[idx] = mm, v
        g, J = F.step(a[it], b[it], c[it], d[it], sx, v, at.y[idx], adf)
        Jout[idx] = J
        if not decay_read:
            rr = rr_all[rows, Sc]
            k11, k12, k22, k1, k2 = (z * rr for z in (k11, k12, k22, k1, k2))
        d1, d2 = nS[:, None] * gam, nS[:, None] * nu                 # the slot's direction on (g, u_k)
        Ed = d1 * mg[:, None] + d2 * Eu
        w = (J / nS)[:, None]
        val = ((J[:, None] * Ed + g[:, None]) / nS[:, None])
        n11, n12, n22 = k11 + w * d1 * d1, k12 + w * d1 * d2, k22 + w * d2 * d2
        n1, n2 = k1 + val * d1, k2 + val * d2
        r_, c_ = np.nonzero(M)
        lr, kr = l[r_], Sc[r_, c_]
        L11[lr, kr], L12[lr, kr], L22[lr, kr] = n11[r_, c_], n12[r_, c_], n22[r_, c_]
        e1[lr, kr], e2[lr, kr] = n1[r_, c_], n2[r_, c_]
        tl[lr, kr] = t[r_]
        if fst is not None:
            law.update(fst, lr, kr, t[r_], at.y[idx][r_])
    return {"P": Pout, "m": mout, "v": vout, "J": Jout, "hist": None, "clipped": int((Jout < 1e-9).sum()),
            "decay_read": bool(decay_read), "loadings": True}


# ---------------------------------------------------------------- E3's unit level, flat form (option)
# E3's components are whatever tags the items carry. The unit level runs E3 one level below a module: a unit is a
# part of exactly one module (research study k16-nesting: the first three levels of a knowledge component's route,
# 172 units under 53 modules on XES3G5M), and each item is tagged with its units in place of its modules. The flat
# form (FLAT) has the units and the general factor and no module node, so a module's state is read as the mean of
# its units' states (module_posterior). k16-nesting found the unit level adds to the module model on held-out answers
# (+.00047 [+.00028, +.00065] nats per answer, in a static model of E3's measurement form), and the nested form (NEST:
# units and their modules both, the named rival) not shown better than the flat one (-.00010 [-.00020, +.00000]); so
# FLAT is the form built here, and NEST is not built. Practice (x) is counted on the item's units, as E3 counts it on
# its components (that study's static model counted it on modules in every arm). With one unit per module, FLAT is
# the module model relabelled: same items, prior and forecasts, and module_posterior returns each unit's posterior
# (checks/test_e3_unit_level.py). Off by default: calibrate(units=None) is unchanged.

def unit_level(item_units: np.ndarray, unit_module: np.ndarray) -> dict:
    """The unit level's description: item_units (I, smax), each item's units (-1 padding; every item at least one);
    unit_module (KU,), each unit's module. Checked: unit ids in range, every item tagged, modules non-negative."""
    iu = np.asarray(item_units, np.int64)
    if iu.ndim == 1:
        iu = iu.reshape(-1, 1)
    um = np.asarray(unit_module, np.int64)
    KU = len(um)
    if (iu >= KU).any() or (iu < -1).any():
        raise ValueError("item_units holds a unit id outside 0..len(unit_module) - 1")
    if not (iu >= 0).any(1).all():
        raise ValueError("every item needs at least one unit")
    if (um < 0).any():
        raise ValueError("every unit needs a module (unit_module >= 0)")
    for row in iu:
        u = row[row >= 0]
        if len(set(u.tolist())) != len(u):
            raise ValueError("an item lists a unit twice")
    return {"form": "flat", "item_units": iu, "unit_module": um, "K": KU, "K_modules": int(um.max()) + 1}


def units_obs(ob: Obs, units: dict) -> Obs:
    """The answers at unit grain: each row's components are its item's units (Obs.k the first)."""
    S = units["item_units"][np.asarray(ob.i, np.int64)]
    o = Obs(ob.l, ob.i, S[:, 0].copy(), ob.y, ob.t, ob.mc, ob.help, S=S)
    if ob.gap is not None:
        o.gap = ob.gap
    return o


def units_item_comp(units: dict) -> np.ndarray:
    """calibrate's item_comp at unit grain: an item's unit when it has one, -1 (a composite) otherwise."""
    iu = units["item_units"]
    return np.where((iu >= 0).sum(1) == 1, iu[:, 0], -1)


def module_posterior(post: dict, units: dict) -> dict:
    """A module's state under the flat form: the mean of its units' states, from posterior()'s output at unit grain
    (rows learners, columns units). With E3's posterior cov(s_j, s_k) = load_j load_k vg + [j = k] resid_k, the mean
    of a module's n units has mean (1/n) sum m_k and variance ((sum load_k)^2 vg + sum resid_k) / n^2. Returns "m"
    and "v" (learners x modules; a module with no unit gets nan)."""
    um = units["unit_module"]
    KM = units["K_modules"]
    n = np.bincount(um, minlength=KM).astype(float)
    agg = np.zeros((len(um), KM))
    agg[np.arange(len(um)), um] = 1.0
    with np.errstate(invalid="ignore", divide="ignore"):
        mM = (post["m"] @ agg) / n
        vM = ((post["load"] @ agg) ** 2 * post["vg"][:, None] + post["resid"] @ agg) / n ** 2
    return {"m": mM, "v": vM, "n_units": n}


# ---------------------------------------------------------------- the graph prior and rank-r E3 (option)
# E3's prior on a learner's component states is s_k = mu_k + lambda_k g + u_k with the u_k independent, u_k ~ N(0, D_k).
# The graph prior (research study e3-llm-cov-prior, adopted on XES3G5M at w .75 with an LLM similarity graph of the
# components, model-coded) correlates the u_k along a graph while keeping every marginal variance:
#     u ~ N(0, D^1/2 [I - w diag(BB^T) + w BB^T] D^1/2),   corr(u_j, u_k) = w <B_j, B_k>  (j != k),
# B (K x R) the band kernel: the R smoothest non-trivial eigenvectors of the graph's normalised Laplacian, rows
# normalised to unit length (band_kernel). In factor form W = [lambda, sqrt(w) D^1/2 B], D' = D (1 - w |B_k|^2): a
# rank 1 + R dense prior (graph_prior), which run_filter_rank filters exactly as E3's filter does at rank 1 (the
# general factor becomes a vector z; the components' own parts c_k = s_k - mu_k - lambda_k g are integrated out per
# component given z). With K16's free item loadings (run_filter_loadings) it carries a 2 x 2 message on (g, c_k) per
# (learner, component), so it is run_filter_loadings at rank r: at w 0 (rank 1) it is run_filter_loadings, and at
# unit loadings run_filter, to 1e-9 (checks/test_e3_graph_prior.py). Off by default: m.meta has no "graph".

def band_kernel(A: np.ndarray, R: int = 32) -> np.ndarray:
    """B (K x R): the R smoothest non-trivial eigenvectors of L = I - Deg^-1/2 A Deg^-1/2, rows normalised to unit
    length. Eigenvalues below 1e-8 (one per connected component: a level on it, which g already carries) are left
    out. A component with no edge, or whose row is below 1e-9 in norm, gets a zero row (its u stays independent).
    A: symmetric (K x K), non-negative, zero diagonal."""
    A = np.asarray(A, float)
    deg = A.sum(1)
    di = np.where(deg > 0, 1 / np.sqrt(np.maximum(deg, 1e-12)), 0.0)
    L = np.eye(len(A)) - di[:, None] * A * di[None, :]
    lam, V = np.linalg.eigh(L)
    keep = np.flatnonzero(lam > 1e-8)[:R]
    B = V[:, keep]
    nr = np.linalg.norm(B, axis=1)
    B = np.where(nr[:, None] > 1e-9, B / np.maximum(nr[:, None], 1e-12), 0.0)
    B[deg == 0] = 0.0
    return B


def graph_prior(pr, B: np.ndarray, w: float):
    """E3's prior pr (dense; its first column is lambda) with the graph structure on u: W = [lambda, sqrt(w) D^1/2 B],
    D' = D (1 - w |B_k|^2). Marginal variances are E3's; corr(u_j, u_k) = w <B_j, B_k>; positive semi-definite for
    0 <= w <= 1 with rows of B at most unit length. w 0 returns the rank-1 prior (lambda alone)."""
    B = np.asarray(B, float)
    w = float(w)
    if not 0.0 <= w <= 1.0:
        raise ValueError(f"graph prior weight {w} outside [0, 1]")
    if B.ndim != 2 or B.shape[0] != len(pr.mu):
        raise ValueError("B must be (K, R), one row per component")
    if (np.linalg.norm(B, axis=1) > 1 + 1e-9).any():
        raise ValueError("rows of B must be at most unit length (band_kernel's are)")
    lam = np.asarray(pr.W, float).reshape(len(pr.mu), -1)[:, :1]
    if w == 0:
        return GS.Prior("dense", pr.mu, pr.D.copy(), W=lam.copy(), name="E3")
    sD = np.sqrt(pr.D)
    W = np.concatenate([lam, math.sqrt(w) * sD[:, None] * B], 1)
    Dp = pr.D * (1 - w * (B ** 2).sum(1))
    return GS.Prior("dense", pr.mu, Dp, W=W, name=f"graph w={w}")


def run_filter_graph(at: Att, m: Model, graph: dict, lo=None, prior=None, adf=True, decay_read=None, engine="own",
                     re=None, spare_general=None, record=False):
    """run_filter's graph option: run_filter_rank at graph_prior(prior or m.prior, graph["B"], graph["w"])."""
    pr = m.prior if prior is None else prior
    return run_filter_rank(at, m, graph_prior(pr, graph["B"], graph["w"]), lo=lo, adf=adf, decay_read=decay_read,
                           engine=engine, re=re, spare_general=spare_general, record=record)


def run_filter_rank(at: Att, m: Model, pr, lo=None, adf=True, decay_read=None, engine="own", re=None,
                    spare_general=None, record=False):
    """E3's filter at a rank-r dense prior pr (W: K x r, column 0 = lambda) with K16's item multipliers lo
    ({"eg": (I,), "eu": (I, smax)}; None: all 1, E3's N1 form). Per (learner, component) a Gaussian message on
    (g, c_k) (Lam 11, 12, 22; eta 1, 2), c_k the component's own part, decayed as run_filter_loadings decays it.
    With W~_k = (0, W_k[1:]) and z the r factors (z_1 = g):
      c_k integrated out: den = 1 + D Lam22; Lam'11 = Lam11 - D Lam12^2/den, Lam'12 = Lam12/den, Lam'22 = Lam22/den,
        eta'1 = eta1 - D Lam12 eta2/den, eta'2 = eta2/den;
      z's posterior: A = I + sum_k [Lam'11 e1 e1^T + Lam'12 (e1 W~_k^T + W~_k e1^T) + Lam'22 W~_k W~_k^T],
        b = e1 sum eta'1 + sum eta'2 W~_k, Ez = A^-1 b, Vz = A^-1;
      c_k | z = kap_k + al_k . z + eps, kap = D eta2/den, al = (1 - rho) W~_k - (D Lam12/den) e1, rho = D Lam22/den,
        Var eps = D/den;
      the item: gam_k = eg lambda_k / nS on g, nu_k = eu_k / nS on c_k; m = sum mu_k/nS + sum gam_k Ez_1
        + sum nu_k E c_k, Lv = e1 sum gam_k + sum nu_k al_k, v = Lv^T Vz Lv + sum nu_k^2 D/den;
      the step (e3_core.step) at (m + beta x, v) gives (g~, J); slot k gets the site along d_k = nS (gam_k, nu_k):
      Lam_k += (J / nS) d d^T, eta_k += ((J d.E[(g, c_k)] + g~) / nS) d.
    Invariants (checks/test_e3_graph_prior.py): at r = 1 it is run_filter_loadings, and with lo None run_filter
    (1e-9); rotating the factors 2..r leaves every output unchanged; a learner's first answer reads the prior's exact
    moments; record=True returns per answer E g (Eg), E c per slot (Ec, 0 on padding) and their covariance (Cv), which
    reproduce m and v. Built for the default path and decay_read: no gap term, random effects, spare_general or item
    variances (any raises). Returns P, m, v, J, the clipped count; "hist" is None (no claim-time history)."""
    decay_read = m.meta.get("decay_read", False) if decay_read is None else decay_read
    if engine != "own":
        raise ValueError(f"engine {engine!r} is not in this repository: E3 runs on its own engine ('own')")
    if (re is not None or m.meta.get("re") is not None or m.meta.get("gap") is not None or m.item_var is not None
            or spare_general or m.meta.get("spare_general")):
        raise NotImplementedError("the rank-r filter is built for E3's default path (and decay_read) only")
    a, b, c, d, beta = m.items()
    K = m.K
    W = np.asarray(pr.W, float)
    if W.ndim == 1:
        W = W[:, None]
    r = W.shape[1]
    lam = W[:, 0]
    Wt = W.copy()
    Wt[:, 0] = 0.0
    D, mu = pr.D, pr.mu
    WtWt = (Wt[:, :, None] * Wt[:, None, :]).reshape(K, r * r)
    smax = at.S.shape[1]
    if lo is None:
        eg = np.ones(len(a))
        eu = np.ones((len(a), smax))
    else:
        eg = np.asarray(lo["eg"], float)
        eu = np.asarray(lo["eu"], float)
        if eu.shape[1] < smax:
            raise ValueError("loadings['eu'] has fewer slot columns than the answers' slots")
        eu = eu[:, :smax]
    nl = at.nl
    L11, L12, L22, e1, e2 = (np.zeros((nl, K)) for _ in range(5))
    tl = np.full((nl, K), np.nan)
    Pout, mout, vout, Jout = np.empty(at.n), np.empty(at.n), np.empty(at.n), np.empty(at.n)
    if record:
        Eg_o, Ec_o = np.zeros(at.n), np.zeros((at.n, smax))
        Cv_o = np.zeros((at.n, 1 + smax, 1 + smax))
    law = FORGET
    fst = law.init(nl, K) if law.stateful else None
    eye = np.eye(r)
    for idx in at.steps:
        l = at.l[idx]
        t = at.t[idx]
        M = at.M[idx]
        Mf = M.astype(float)
        Sc = np.where(M, at.S[idx], 0)
        rr_all = law.r_rows(fst, l, t[:, None] - tl[l], t)
        a11, a12, a22, h1, h2 = L11[l], L12[l], L22[l], e1[l], e2[l]
        if decay_read:
            a11, a12, a22, h1, h2 = (z_ * rr_all for z_ in (a11, a12, a22, h1, h2))
        den = 1 + D[None, :] * a22
        p11 = a11 - D[None, :] * a12 * a12 / den
        p12 = a12 / den
        p22 = a22 / den
        q1 = h1 - D[None, :] * a12 * h2 / den
        q2 = h2 / den
        A = (p22 @ WtWt).reshape(-1, r, r) + eye
        A[:, 0, 0] += p11.sum(1)
        cross = p12 @ Wt
        A[:, 0, :] += cross
        A[:, :, 0] += cross
        bb = q2 @ Wt
        bb[:, 0] += q1.sum(1)
        Vz = np.linalg.inv(A)
        Ez = np.einsum("nij,nj->ni", Vz, bb)
        rows = np.arange(len(idx))[:, None]
        k11, k12, k22, k1, k2 = (z_[rows, Sc] for z_ in (a11, a12, a22, h1, h2))
        Dk, muk, lk = D[Sc], mu[Sc], lam[Sc]
        Wk = Wt[Sc]
        denk = 1 + Dk * k22
        rho = Dk * k22 / denk
        kap = Dk * k2 / denk
        al = (1 - rho)[:, :, None] * Wk
        al[:, :, 0] -= Dk * k12 / denk
        resid = Dk / denk
        Ec = kap + np.einsum("nsr,nr->ns", al, Ez)
        nS = at.nS[idx].astype(float)
        it = at.i[idx]
        gam = eg[it][:, None] * lk / nS[:, None] * Mf
        nu = eu[it] / nS[:, None] * Mf
        mm = (muk * Mf).sum(1) / nS + gam.sum(1) * Ez[:, 0] + (nu * Ec).sum(1)
        Lv = (nu[:, :, None] * al).sum(1)
        Lv[:, 0] += gam.sum(1)
        v = np.einsum("ni,nij,nj->n", Lv, Vz, Lv) + (nu * nu * resid).sum(1)
        sx = mm + beta * at.x[idx]
        Pout[idx] = GS._probit_P(a[it], b[it], c[it], d[it], sx, v)
        mout[idx], vout[idx] = mm, v
        if record:
            Eg_o[idx] = Ez[:, 0]
            Ec_o[idx] = Ec * Mf
            Va = np.einsum("nij,nsj->nis", Vz, al)
            C = np.zeros((len(idx), 1 + smax, 1 + smax))
            C[:, 0, 0] = Vz[:, 0, 0]
            C[:, 0, 1:] = Va[:, 0, :]
            C[:, 1:, 0] = Va[:, 0, :]
            C[:, 1:, 1:] = np.einsum("nsr,nrt->nst", al, Va)
            C[:, 1:, 1:] += resid[:, :, None] * np.eye(smax)[None]
            C[:, 1:, 1:] *= Mf[:, :, None] * Mf[:, None, :]
            C[:, 0, 1:] *= Mf
            C[:, 1:, 0] *= Mf
            Cv_o[idx] = C
        g_, J = F.step(a[it], b[it], c[it], d[it], sx, v, at.y[idx], adf)
        Jout[idx] = J
        if not decay_read:
            rr = rr_all[rows, Sc]
            k11, k12, k22, k1, k2 = (z_ * rr for z_ in (k11, k12, k22, k1, k2))
        d1, d2 = nS[:, None] * gam, nS[:, None] * nu
        Ed = d1 * Ez[:, :1] + d2 * Ec
        w_ = (J / nS)[:, None]
        val = (J[:, None] * Ed + g_[:, None]) / nS[:, None]
        n11, n12, n22 = k11 + w_ * d1 * d1, k12 + w_ * d1 * d2, k22 + w_ * d2 * d2
        n1, n2 = k1 + val * d1, k2 + val * d2
        r_, c_ = np.nonzero(M)
        lr, kr = l[r_], Sc[r_, c_]
        L11[lr, kr], L12[lr, kr], L22[lr, kr] = n11[r_, c_], n12[r_, c_], n22[r_, c_]
        e1[lr, kr], e2[lr, kr] = n1[r_, c_], n2[r_, c_]
        tl[lr, kr] = t[r_]
        if fst is not None:
            law.update(fst, lr, kr, t[r_], at.y[idx][r_])
    out = {"P": Pout, "m": mout, "v": vout, "J": Jout, "hist": None, "clipped": int((Jout < 1e-9).sum()),
           "decay_read": bool(decay_read), "rank": int(r), "loadings": lo is not None}
    if record:
        out.update(Eg=Eg_o, Ec=Ec_o, Cv=Cv_o)
    return out


# ---------------------------------------------------------------- K16's loading fit (calibrate stage 3, option)
# The loadings run_filter_loadings and run_filter_rank read are fitted the way stage 3 fits a and b (research study
# e3-k16-port, adopted on XES3G5M at TAU .25 with the graph prior at w .75): on the filter's one-step predictive state.
# Per pass, the filter is run at the current loadings recording each answer's posterior moments (E g, E c_k, their
# covariance), and each item's (b, eg, eu_1..s) is fitted by penalised Fisher scoring with those moments held fixed:
#     P = c + (d - c) sigmoid(a (mx + beta x - b) / kappa),  kappa = sqrt(1 + pi a^2 vx / 8),
#     mx = sum mu_k / nS + eg lambda-bar E g + sum eu_k E c_k / nS,  vx = w^T Cv w,  w = (eg lambda-bar, eu_k / nS),
# a and beta fixed at stage 3's values; priors b ~ N(stage 3's b, K16_SD_B^2) and the loadings N(N1, TAU^2) on K16's
# standardised scale (k16_std: sd(eg) = TAU / |a lambda-bar|, sd(eu_k) = TAU nS / (a sqrt(D_k)), capped at
# K16_SD_CAP). Items with fewer than K16_MIN_ROWS rows keep (b, 1, 1). As TAU -> 0 the loadings stay at N1.

K16_SD_B = 1.0          # the difficulty's prior sd around stage 3's b
K16_MIN_ROWS = 30       # fewer calibration rows: the item keeps N1 (E3's own MIN_AB)
K16_PASSES = 2
K16_STEPS = 8           # Fisher-scoring steps per pass, each clipped to +-1
K16_SD_CAP = 50.0       # an item with lambda-bar near 0 has a free g multiplier, which reads nothing


def item_slot_table(at: Att, n_items: int) -> np.ndarray:
    """(I, smax) each item's component slots in the order the filter reads them (its rows of Att.S; -1 padding and
    for items with no answer). Every answer of an item carries the item's metadata, so its rows agree."""
    out = np.full((n_items, at.S.shape[1]), -1, np.int64)
    it, first = np.unique(at.i, return_index=True)
    out[it] = at.S[first]
    return out


def k16_prior_sd(m: Model, pr, item_slots: np.ndarray, tau: float) -> tuple:
    """The loadings' prior sd in multiplier units, from K16's standardised scale (k16_std): (sd_eg (I,), sd_eu (I, s),
    1 on padding, lambda-bar (I,))."""
    lam = np.asarray(pr.W).reshape(len(pr.mu), -1)[:, 0]
    M = item_slots >= 0
    Sc = np.where(M, item_slots, 0)
    nS = np.maximum(M.sum(1), 1)
    lbar = np.where(M, lam[Sc], 0).sum(1) / nS
    sg = np.minimum(tau / np.maximum(np.abs(m.a * lbar), 1e-9), K16_SD_CAP)
    su = np.where(M, np.minimum(tau * nS[:, None] / np.maximum(m.a[:, None] * np.sqrt(pr.D[Sc]), 1e-9), K16_SD_CAP),
                  1.0)
    return sg, su, lbar


def k16_moments(at: Att, m: Model, pr, lo, decay_read=None) -> dict:
    """The rank-r filter at loadings lo, recording the moments the item fit holds fixed."""
    o = run_filter_rank(at, m, pr, lo=lo, decay_read=decay_read, record=True)
    return {"item": at.i, "x": at.x, "S": at.S, "y": at.y, "Eg": o["Eg"], "Ec": o["Ec"], "Cv": o["Cv"], "P": o["P"]}


def k16_rows(m: Model, pr, mo: dict, b, eg, eu, lbar):
    """Per answer at item parameters (b, eg, eu): P, the score factor gz = dll/dz, the Fisher factor fz and the design
    X = dz/d(b, eg, eu_1..s) (0 on padded slots). The log likelihood's gradient for item i is sum over its rows of
    gz X; k16_fit_items adds the prior."""
    a_, _, c_, d_, beta = m.items()
    it, x, S, y = mo["item"], mo["x"], mo["S"], mo["y"]
    Eg, Ec, Cv = mo["Eg"], mo["Ec"], mo["Cv"]
    M = S >= 0
    nS = M.sum(1).astype(float)
    Sc = np.where(M, S, 0)
    M0 = (np.where(M, pr.mu[Sc], 0)).sum(1) / nS
    lb_r = lbar[it]
    ar, cr, dr_ = a_[it], c_[it], d_[it]
    span = dr_ - cr
    egr, eur, br = eg[it], eu[it][:, :S.shape[1]], b[it]
    w = np.concatenate([(egr * lb_r)[:, None], eur / nS[:, None] * M], 1)
    Cw = np.einsum("nij,nj->ni", Cv, w)
    vx = np.maximum((w * Cw).sum(1), 0.0)
    mx = M0 + egr * lb_r * Eg + (eur * Ec * M).sum(1) / nS
    kap = np.sqrt(1 + math.pi * ar * ar * vx / 8)
    u_ = mx + beta * x - br
    z = ar * u_ / kap
    Lz = 1 / (1 + np.exp(-np.clip(z, -30, 30)))
    P = np.clip(cr + span * Lz, 1e-9, 1 - 1e-9)
    dPz = span * Lz * (1 - Lz)
    gz = (y - P) / (P * (1 - P)) * dPz
    fz = dPz * dPz / (P * (1 - P))
    dz_dm = ar / kap
    dz_dv = -ar * u_ * (math.pi * ar * ar / 16) / kap ** 3
    X = np.zeros((len(it), 2 + S.shape[1]))
    X[:, 0] = -ar / kap
    X[:, 1] = dz_dm * lb_r * Eg + dz_dv * 2 * Cw[:, 0] * lb_r
    X[:, 2:] = (dz_dm[:, None] * Ec / nS[:, None] + dz_dv[:, None] * 2 * Cw[:, 1:] / nS[:, None]) * M
    return P, gz, fz, X


def k16_fit_items(m: Model, pr, item_slots: np.ndarray, mo: dict, lo: dict, tau: float, steps=K16_STEPS,
                  min_rows=K16_MIN_ROWS, sd_b=K16_SD_B) -> tuple:
    """One pass of the item fit on moments mo (held fixed), from the multipliers lo and stage 3's b (m.b, which is
    also the difficulty prior's centre). Returns (b, {"eg", "eu"})."""
    b0 = m.b
    I = len(m.a)
    sm = item_slots.shape[1]
    it = mo["item"]
    sg, su, lbar = k16_prior_sd(m, pr, item_slots, tau)
    b = b0.copy()
    eg, eu = np.asarray(lo["eg"], float).copy(), np.asarray(lo["eu"], float)[:, :sm].copy()
    ok_i = np.bincount(it, minlength=I) >= min_rows
    P_ = 2 + sm
    prec = np.zeros((I, P_))
    prec[:, 0] = 1 / sd_b ** 2
    prec[:, 1] = 1 / sg ** 2
    prec[:, 2:] = np.where(item_slots >= 0, 1 / su ** 2, 1.0)
    cen = np.zeros((I, P_))
    cen[:, 0] = b0
    cen[:, 1:] = 1.0
    pad = np.zeros((I, P_), bool)
    pad[:, 2:] = item_slots < 0
    for _ in range(steps):
        _, gz, fz, X = k16_rows(m, pr, mo, b, eg, eu, lbar)
        G = np.stack([np.bincount(it, gz * X[:, j], I) for j in range(P_)], 1)
        H = np.zeros((I, P_, P_))
        for j in range(P_):
            for k in range(j, P_):
                v_ = np.bincount(it, fz * X[:, j] * X[:, k], I)
                H[:, j, k] = v_
                H[:, k, j] = v_
        cur = np.concatenate([b[:, None], eg[:, None], eu], 1)
        G -= prec * (cur - cen)
        H += prec[:, :, None] * np.eye(P_)[None]
        G[pad] = 0.0
        for j in range(2, P_):
            pj = pad[:, j]
            H[pj, j, :] = 0.0
            H[pj, :, j] = 0.0
            H[pj, j, j] = 1.0
        step = np.clip(np.linalg.solve(H, G[..., None])[..., 0], -1.0, 1.0)
        step[~ok_i] = 0.0
        cur = cur + step
        b, eg, eu = cur[:, 0], cur[:, 1], np.where(item_slots >= 0, cur[:, 2:], 1.0)
    b = np.where(ok_i, b, b0)
    return b, {"eg": np.where(ok_i, eg, 1.0), "eu": np.where(ok_i[:, None], eu, 1.0)}


def fit_loadings(at: Att, m: Model, tau: float, graph=None, prior=None, passes=K16_PASSES, steps=K16_STEPS,
                 min_rows=K16_MIN_ROWS, sd_b=K16_SD_B, decay_read=None, log=print) -> tuple:
    """K16's loadings on the calibration answers at, from a stage-3 model m: `passes` rounds of (record the moments at
    the current loadings and difficulties, k16_fit_items from stage 3's b), under the graph prior when graph is set
    ({"B", "w"}). Returns (b, loadings, summary); the model's a, c, d, beta and prior are unchanged."""
    import copy
    pr = m.prior if prior is None else prior
    if graph is not None:
        pr = graph_prior(pr, graph["B"], graph["w"])
    slots = item_slot_table(at, len(m.a))
    lo = k16_identity(len(m.a), slots.shape[1])
    mm = m
    for p in range(passes):
        mo = k16_moments(at, mm, pr, lo, decay_read=decay_read)
        b, lo = k16_fit_items(m, pr, slots, mo, lo, tau, steps=steps, min_rows=min_rows, sd_b=sd_b)
        mm = copy.copy(m)
        mm.b = b
        log(f"  K16 loading fit pass {p + 1} (tau {tau}, rank {np.asarray(pr.W).reshape(len(pr.mu), -1).shape[1]})")
    M = slots >= 0
    fitted = np.bincount(at.i, minlength=len(m.a)) >= min_rows
    summ = {"tau": float(tau), "passes": int(passes), "steps": int(steps), "min_rows": int(min_rows),
            "sd_b": float(sd_b), "items_fitted": int(fitted.sum()), "eg_median": float(np.median(lo["eg"])),
            "eg_sd_log": float(np.log(np.maximum(np.abs(lo["eg"]), 1e-9)).std()),
            "eu_median": float(np.median(lo["eu"][M])) if M.any() else 1.0,
            "eu_sd": float(lo["eu"][M].std()) if M.any() else 0.0, "share_eg_neg": float((lo["eg"] < 0).mean())}
    return b, lo, summ


# ---------------------------------------------------------------- the COVAR-neighbourhood term (option, off by default)
# A learner's first answer on a unit they have never met (a cold unit) is forecast better when the forecast also reads
# how the learner did on the units that co-vary with it across learners. A research study (the transfer battery, a
# pre-registered development reading on XES3G5M's training learners) found that the COVAR hop-1
# neighbourhood adds to g's terms and to E3 with K16's loadings and the LLM graph prior together: +.00040 [+.00029,
# +.00052] nats per cold-unit target over 200 family-matched derangements, no worse in either pre-declared stratum.
# Its registered decision is this term, off by default.
#   The map (covar_map): the co-variation view on the MAP learners' answers only. Per (learner, unit) the
#       learner's score logit((S + .5) / (N + 1)), centred on the learner's mean over the units met; the correlation of
#       two units' centred scores over the learners who met both (unset below COVAR_MIN_CO of them); each unit's
#       COVAR_KNN most positively correlated units as a symmetric graph; hop distances by breadth-first search.
#   The score (covar_features): per target (a learner's row on a unit B), from that learner's answers strictly before
#       the row, residuals against each item's MAP logit: g = sum res / (n + COVAR_KAPPA); a unit A's deviation
#       X_A = sum_A res / (N_A + COVAR_KAPPA) - g; COVAR the mean X_A over units met at hop 1 from B, and ICOVAR its
#       indicator (0 and 0 when none). Alongside, g's terms: g, the item's MAP logit lq, log(1 + earlier answers) lp and
#       log(1 + earlier answers that day) ls.
#   The forecast (covar_design, fit_combiner): a logistic model [1, g, lq, lp, ls, logit P] with P the estimator's
#       one-step forecast (E3, with K16's loadings and the graph prior when set), plus [COVAR, ICOVAR] when the term
#       is on (covar=True), ridge 1e-4, fitted on the caller's training targets.
# Off (covar=False, COVAR_TERM's default) the design is [1, g, lq, lp, ls, logit P] and its forecast is unchanged; no
# existing function reads any of this (checks/test_covar_term.py). Arithmetic as the research code's, float32 where it
# keeps per-unit sums, so a readout on its inputs reproduces its numbers.
COVAR_TERM = False      # the term's default: off
COVAR_KNN = 5           # neighbours per unit in the map
COVAR_MIN_CO = 30       # learners who met both units, for an estimable pair
COVAR_KAPPA = 3.0       # shrinkage (pseudo-answers) of g and of each unit's mean residual
COVAR_RIDGE = 1e-4
COVAR_MIN_PRIOR = 20    # earlier answers before a cold-unit target (covar_targets)
COVAR_UNREACHED = 99


def _learner_starts(U: np.ndarray) -> np.ndarray:
    start = np.r_[0, np.flatnonzero(np.diff(U)) + 1]
    if not np.all(np.diff(U[start]) > 0):
        raise ValueError("answers must be learner-contiguous, learners in increasing code order")
    return start


def covar_view(U: np.ndarray, RU: np.ndarray, y: np.ndarray, map_rows: np.ndarray, nu: int, n_units: int,
               min_co: int = COVAR_MIN_CO) -> np.ndarray:
    """(n_units, n_units) correlation of centred unit scores over the learners who met both units, from the rows in
    map_rows only (bool, per row); NaN on the diagonal and for pairs met by fewer than min_co learners. RU: (rows, s)
    each row's unit ids, -1 padding."""
    m = np.asarray(map_rows, bool)
    Um, Rm, ym = U[m], RU[m], np.asarray(y, float)[m]
    S = np.zeros((nu, n_units))
    N = np.zeros((nu, n_units))
    for c in range(RU.shape[1]):
        ok = Rm[:, c] >= 0
        np.add.at(S, (Um[ok], Rm[ok, c]), ym[ok])
        np.add.at(N, (Um[ok], Rm[ok, c]), 1)
    met = N > 0
    p = (S + .5) / (N + 1)
    sc = np.where(met, np.log(p / (1 - p)), 0.0)
    cnt = met.sum(1)
    mu = np.where(cnt > 0, sc.sum(1) / np.maximum(cnt, 1), 0.0)
    X = np.where(met, sc - mu[:, None], 0.0)
    M = met.astype(float)
    nab = M.T @ M
    sa = X.T @ M
    saa = (X ** 2).T @ M
    sab = X.T @ X
    with np.errstate(invalid="ignore", divide="ignore"):
        cov = sab / nab - (sa / nab) * (sa.T / nab)
        va = saa / nab - (sa / nab) ** 2
        C = cov / np.sqrt(va * va.T)
    C[nab < min_co] = np.nan
    np.fill_diagonal(C, np.nan)
    return C


def covar_knn(C: np.ndarray, k: int = COVAR_KNN) -> np.ndarray:
    """Symmetric (union) graph of each unit's k most positively correlated units (finite, > 0; ties in index order)."""
    n = len(C)
    S = np.where(np.isfinite(C), C, -np.inf)
    np.fill_diagonal(S, -np.inf)
    S = np.where(S > 0, S, -np.inf)
    A = np.zeros((n, n), bool)
    for i in range(n):
        ok = np.isfinite(S[i])
        if not ok.any():
            continue
        A[i, np.argsort(-S[i], kind="stable")[:min(k, int(ok.sum()))]] = True
    return A | A.T


def covar_hops(A: np.ndarray) -> np.ndarray:
    """Unweighted shortest-path lengths on A (breadth-first); unreachable COVAR_UNREACHED."""
    n = len(A)
    Dm = np.full((n, n), COVAR_UNREACHED, np.int16)
    nb = [np.flatnonzero(A[i]) for i in range(n)]
    for s in range(n):
        Dm[s, s] = 0
        front, d = [s], 0
        while front:
            d += 1
            nxt = []
            for v in front:
                for w in nb[v]:
                    if Dm[s, w] == COVAR_UNREACHED:
                        Dm[s, w] = d
                        nxt.append(w)
            front = nxt
    return Dm


def covar_map(U: np.ndarray, RU: np.ndarray, y: np.ndarray, map_learner: np.ndarray, n_units: int,
              k: int = COVAR_KNN, min_co: int = COVAR_MIN_CO) -> dict:
    """The COVAR map from the MAP learners' answers only (map_learner: bool per learner code): {"C", "A", "hops",
    "edges"}. No other learner's answer is read."""
    ml = np.asarray(map_learner, bool)
    C = covar_view(U, RU, y, ml[U], len(ml), n_units, min_co)
    A = covar_knn(C, k)
    return {"C": C, "A": A, "hops": covar_hops(A), "edges": int(A.sum() // 2)}


def covar_item_logit(Q: np.ndarray, y: np.ndarray, map_rows: np.ndarray, n_items: int) -> np.ndarray:
    """Each item's logit proportion correct on the MAP rows, smoothed toward their mean by 2 pseudo-answers."""
    m = np.asarray(map_rows, bool)
    S = np.bincount(Q[m], weights=np.asarray(y, float)[m], minlength=n_items)
    N = np.bincount(Q[m], minlength=n_items).astype(float)
    pbar = S.sum() / N.sum()
    p = (S + 2 * pbar) / (N + 2)
    return np.log(p / (1 - p))


def covar_targets(U: np.ndarray, RU: np.ndarray, eval_learner: np.ndarray,
                  min_prior: int = COVAR_MIN_PRIOR) -> tuple:
    """Cold-unit targets: an EVAL learner's first row on a unit B, on an item whose only unit is B, after at least
    min_prior answers. Returns (rows, units), sorted by row."""
    start = _learner_starts(U)
    rows = np.arange(len(U))
    prior = rows - start[np.searchsorted(start, rows, side="right") - 1]
    n = int(RU.max()) + 1
    key = np.concatenate([U[RU[:, c] >= 0].astype(np.int64) * n + RU[RU[:, c] >= 0, c] for c in range(RU.shape[1])])
    rr = np.concatenate([rows[RU[:, c] >= 0] for c in range(RU.shape[1])])
    o = np.lexsort((rr, key))
    key, rr = key[o], rr[o]
    first = np.r_[True, key[1:] != key[:-1]]
    tr, tb = rr[first], (key[first] % n).astype(np.int64)
    single = (RU[:, 1] < 0) if RU.shape[1] > 1 else np.ones(len(U), bool)
    keep = np.asarray(eval_learner, bool)[U[tr]] & single[tr] & (prior[tr] >= min_prior)
    tr, tb = tr[keep], tb[keep]
    o = np.argsort(tr, kind="stable")
    return tr[o], tb[o]


def covar_features(U: np.ndarray, RU: np.ndarray, Q: np.ndarray, D: np.ndarray, y: np.ndarray, il: np.ndarray,
                   rows: np.ndarray, units: np.ndarray, hops: np.ndarray, hop: int = 1,
                   kappa: float = COVAR_KAPPA) -> dict:
    """g's terms and the COVAR score at each target (rows, sorted, each with its unit B in units), from the learner's
    answers strictly before the row. D: each row's calendar day (for ls). Returns {"g", "lq", "lp", "ls", "COVAR",
    "ICOVAR"} (COVAR float32, ICOVAR int8). Neither the target row's answer nor any later row's is read."""
    rows = np.asarray(rows, np.int64)
    units = np.asarray(units, np.int64)
    if len(rows) and np.any(np.diff(rows) < 0):
        raise ValueError("rows must be sorted")
    start = _learner_starts(U)
    n = hops.shape[0]
    pq = 1 / (1 + np.exp(-il))
    res = np.asarray(y, float) - pq[Q]
    lrn = np.searchsorted(start, rows, side="right") - 1
    pos = rows - start[lrn]
    dk = U.astype(np.int64) * 100000 + (D - D.min())
    day_start = np.r_[0, np.flatnonzero(np.diff(dk)) + 1]
    same = rows - day_start[np.searchsorted(day_start, rows, side="right") - 1]
    nT = len(rows)
    out = {"g": np.zeros(nT), "lq": il[Q[rows]], "lp": np.log1p(pos), "ls": np.log1p(same),
           "COVAR": np.zeros(nT, np.float32), "ICOVAR": np.zeros(nT, np.int8)}
    bounds = np.r_[0, np.flatnonzero(np.diff(lrn)) + 1, nT]
    for p0, p1 in zip(bounds[:-1], bounds[1:]):
        if p0 == p1:
            continue
        a = start[lrn[p0]]
        rel = pos[p0:p1]
        nrow = int(rel[-1])                    # rows before the learner's last target: nothing at or after it is read
        rn = RU[a:a + nrow]
        r = res[a:a + nrow]
        oh_n = np.zeros((max(nrow, 1), n), np.float32)
        oh_s = np.zeros((max(nrow, 1), n), np.float32)
        for c in range(RU.shape[1]):
            ok = rn[:, c] >= 0
            oh_n[np.flatnonzero(ok), rn[ok, c]] = 1
            oh_s[np.flatnonzero(ok), rn[ok, c]] = r[ok]
        cn = np.cumsum(oh_n, 0)
        cs = np.cumsum(oh_s, 0)
        prev = np.maximum(rel - 1, 0)
        Nb = np.where(rel[:, None] > 0, cn[prev], 0)
        Sb = np.where(rel[:, None] > 0, cs[prev], 0)
        cr = np.cumsum(r) if nrow else np.zeros(1)
        g = np.where(rel > 0, cr[prev], 0) / (rel + kappa)
        Xa = Sb / (Nb + kappa) - g[:, None]
        msk = (Nb > 0) & (hops[units[p0:p1]] == hop)
        cnt = msk.sum(1)
        out["g"][p0:p1] = g
        out["COVAR"][p0:p1] = np.where(cnt > 0, (Xa * msk).sum(1) / np.maximum(cnt, 1), 0)
        out["ICOVAR"][p0:p1] = cnt > 0
    return out


def covar_logit(P: np.ndarray) -> np.ndarray:
    """The estimator's one-step forecast as a logit, clipped at 1e-9."""
    P = np.clip(np.asarray(P, float), 1e-9, 1 - 1e-9)
    return np.log(P / (1 - P))


def covar_design(feat: dict, base_logit=None, covar: bool = COVAR_TERM) -> np.ndarray:
    """The forecast's design: [1, g, lq, lp, ls], then the estimator's forecast logit when given, then [COVAR, ICOVAR]
    when the term is on. Off, the score is not read."""
    cols = [np.ones(len(feat["g"])), feat["g"], feat["lq"], feat["lp"], feat["ls"]]
    if base_logit is not None:
        cols.append(np.asarray(base_logit, float))
    if covar:
        cols += [feat["COVAR"].astype(float), feat["ICOVAR"].astype(float)]
    return np.column_stack(cols)


def fit_combiner(X: np.ndarray, y: np.ndarray, ridge: float = COVAR_RIDGE, iters: int = 30) -> np.ndarray:
    """Ridge logistic regression by Newton's method (logit clipped at +-30; stops at a step below 1e-9)."""
    y = np.asarray(y, float)
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None]) + ridge * np.eye(X.shape[1])
        st = np.linalg.solve(H, X.T @ (y - p))
        b += st
        if np.abs(st).max() < 1e-9:
            break
    return b


def combiner_forecast(X: np.ndarray, b: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))


def combiner_ll(X: np.ndarray, b: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Per-target log likelihood of y under the fitted combiner."""
    eta = np.clip(X @ b, -30, 30)
    return np.asarray(y, float) * eta - np.log1p(np.exp(eta))


# ---------------------------------------------------------------- E3-A12+RE: learner and day random effects (option)
# E3's error is partly shared by every component of a learner (a lasting level) and by every component on one day. The
# option adds both to each answer's linear predictor,
#     eta = s_lk + beta log(1 + n) - h(gap) + u_l + w_{l,d},
# u_l ~ N(0, su2) a learner level (a random walk with variance qu a day when qu > 0) and w_{l,d} a day effect, AR(1)
# over the learner's calendar days (stationary variance sw2, carry rho a day). Each answer's moment-matched site on eta
# (e3_core.step) updates u and w by their one-step Gaussian marginals, cross-covariances dropped. Two modes:
#   "parallel" (EB, empirical Bayes; the adopted arm): E3 runs unchanged (its predictive, sites and outputs are E3's);
#        u and w are filtered beside it on its innovations (the pseudo-observation g / J of u + w, noise v + 1 / J)
#        and shrunk by the variance components. No feedback into E3.
#   "joint" (RE-J, the rival): the answer's predictive is N(E3's mean + E[u] + E[w], E3's v + Var u + Var w); the site
#        at that predictive is shared by s, u and w (gain var_x / (v_tot + 1 / J)), and E3's component site becomes
#        precision 1 / (1 / J + Var u + Var w) at E3's value, so E3's evidence is the answer net of u and w.
# The claim (re_claim) adds mu_u + r mu_w to the claim-time state, with variance P_u + r^2 P_w + sw2 (1 - r^2)
# (+ qu x days for the random walk), r = rho^(calendar days from the learner's last answer day to the claim's).
# Off by default (m.meta has no "re"): run_filter and every claim are E3's, byte for byte (checks/test_e3_re.py).
# The variance components are fitted from the answers alone (fit_re: maximum one-step predictive likelihood). RE_ARMS
# holds the values fitted on simulated release-base worlds (E3-A12: pow forgetting u 10 b 0.5, the gap term, CAL_KW_A12);
# they are lower bounds (on a planted world the fit recovered each planted variance only in part).
RE_ARMS = {
    "EB": {"mode": "parallel", "su2": 0.524, "sw2": 0.443, "rho": 0.651, "qu": 0.0},
    "RE-J": {"mode": "joint", "su2": 1.053, "sw2": 0.592, "rho": 0.750, "qu": 0.0},
}
RE_DEFAULT_ARM = "EB"                                       # the arm E3-A12+RE names

# The day variance scaled per corpus (DAYF; off: nothing calls these). A research study (e3-session-error) found that
# EB with its day variance sw2 multiplied by a factor chosen on a selection set from RE_DAY_SCALE_GRID predicts held-out
# answers better than EB as shipped on both spent corpora it read, with no stratum harmed under the rival rule; the
# factors chosen were below 1 (the day effect, which on those corpora is almost exactly a session effect, is smaller
# for E3-A12 than RE_ARMS' simulated fit). The selection set is the caller's: a part of the training learners, never
# the held-out ones. Ties go to the factor nearer 1 (|log factor|; 0 is farthest), so the shipped arm wins a tie.
RE_DAY_SCALE_GRID = (1.0, 0.0, 0.25, 0.5, 2.0, 4.0)


def re_day_scaled(rec="EB", factor=1.0):
    """The random-effect setting rec (an arm's name or a dict) with its day variance sw2 multiplied by factor >= 0.
    factor 1 is rec unchanged; factor 0 removes the day effect (w stays at its prior mean 0 with variance 0)."""
    factor = float(factor)
    if not (factor >= 0.0 and math.isfinite(factor)):
        raise ValueError(f"day-variance factor {factor!r}: a finite number >= 0")
    out = dict(_re_par(rec))
    out["sw2"] = out["sw2"] * factor
    return out


def _nearer_one(f):
    return abs(math.log(f)) if f > 0 else math.inf


def pick_day_scale(scores: dict):
    """The factor with the lowest score (mean log loss), ties to the factor nearer 1."""
    if not scores:
        raise ValueError("no factor scored")
    return min(scores, key=lambda f: (scores[f], _nearer_one(f)))


def select_re_day_scale(at: Att, m: Model, rec="EB", grid=RE_DAY_SCALE_GRID, **filter_kw):
    """Choose the day-variance factor on a selection set at (Att of training learners only) under model m: each
    factor's mean per-answer log loss of the random-effect forecast (P clipped to [1e-6, 1 - 1e-6]). Returns
    (factor, {factor: mean log loss})."""
    y = np.asarray(at.y, float)
    scores = {}
    for f in grid:
        P = np.clip(run_filter(at, m, re=re_day_scaled(rec, f), **filter_kw)["re"]["P"], 1e-6, 1 - 1e-6)
        scores[float(f)] = float(-(y * np.log(P) + (1 - y) * np.log(1 - P)).mean())
    return pick_day_scale(scores), scores


def _re_par(rec):
    """A random-effect setting from an arm's name (RE_ARMS) or a dict; mode 'parallel' or 'joint'."""
    if isinstance(rec, str):
        rec = RE_ARMS[rec]
    out = {"mode": rec.get("mode", "parallel"), "su2": float(rec["su2"]), "sw2": float(rec["sw2"]),
           "rho": float(rec["rho"]), "qu": float(rec.get("qu", 0.0))}
    if out["mode"] not in ("parallel", "joint"):
        raise ValueError(f"random-effect mode {out['mode']!r}: 'parallel' (EB) or 'joint' (RE-J)")
    if min(out["su2"], out["sw2"], out["qu"]) < 0 or not 0.0 <= out["rho"] <= 1.0:
        raise ValueError(f"random-effect setting out of range: {out}")
    return out


def set_re(m: Model, rec="EB"):
    """Turn the option on for model m (an arm's name, a dict, or None to turn it off)."""
    if rec is None:
        m.meta.pop("re", None)
    else:
        m.meta["re"] = _re_par(rec)
    return m


def _re_init(nl, rec, at):
    n = at.n
    return {"mu_u": np.zeros(nl), "P_u": np.full(nl, rec["su2"]), "mu_w": np.zeros(nl), "P_w": np.full(nl, rec["sw2"]),
            "wday": np.full(nl, -10 ** 6, np.int64), "uday": np.full(nl, -10 ** 6, np.int64),
            "hu": np.zeros((n, 4)), "dayi": np.floor(at.t / DAY).astype(np.int64), "P": np.empty(n),
            "lp": np.empty(n)}


def _re_step(st, rec, idx, l, ai, bi, ci, di, sx, v, y, adf):
    """One step's random effects for the answers idx (one per learner): carry w to the answer's day (and u's walk),
    the predictive under the random effects, the site, and the updates. Returns E3's (g, J), the component site
    (Js, gs) E3's evidence takes, and the random-effect predictive P."""
    su2, sw2, rho, qu = rec["su2"], rec["sw2"], rec["rho"], rec["qu"]
    dd = st["dayi"][idx]
    new = dd != st["wday"][l]
    gapd = np.maximum(dd - st["wday"][l], 0)
    r = np.where(new, rho ** np.minimum(gapd, 400), 1.0)
    st["mu_w"][l] = np.where(new, r * st["mu_w"][l], st["mu_w"][l])
    st["P_w"][l] = np.where(new, r * r * st["P_w"][l] + sw2 * (1 - r * r), st["P_w"][l])
    st["wday"][l] = dd
    if qu > 0:
        du = np.where(st["uday"][l] < -10 ** 5, 0, dd - st["uday"][l])
        st["P_u"][l] = st["P_u"][l] + qu * du
        st["uday"][l] = dd
    mu_, pu_, mw_, pw_ = st["mu_u"][l], st["P_u"][l], st["mu_w"][l], st["P_w"][l]
    m_re, v_re = sx + mu_ + mw_, v + pu_ + pw_
    P_re = GS._probit_P(ai, bi, ci, di, m_re, v_re)
    if rec["mode"] == "joint":
        g, J = F.step(ai, bi, ci, di, m_re, v_re, y, adf)
        S = v_re + 1.0 / J
        e = g / J
        Js = 1.0 / (1.0 / J + pu_ + pw_)
        gs = Js * e
    else:
        g, J = F.step(ai, bi, ci, di, sx, v, y, adf)
        S = v + 1.0 / J + pu_ + pw_
        e = g / J - mu_ - mw_
        Js, gs = J, g
    st["mu_u"][l] = mu_ + pu_ / S * e
    st["P_u"][l] = pu_ - pu_ * pu_ / S
    st["mu_w"][l] = mw_ + pw_ / S * e
    st["P_w"][l] = pw_ - pw_ * pw_ / S
    st["hu"][idx] = np.c_[st["mu_u"][l], st["P_u"][l], st["mu_w"][l], st["P_w"][l]]
    Pc = np.clip(P_re, 1e-9, 1 - 1e-9)
    st["P"][idx] = P_re
    st["lp"][idx] = np.where(y == 1, np.log(Pc), np.log1p(-Pc))
    return g, J, Js, gs, P_re


def re_claim(o, at: Att, l_idx, T):
    """(add_m, add_v) per row of l_idx (at.l indices) at claim times T: what the random effects add to every
    component's claim-time state (posterior()'s m, before the practice and gap terms) and to its variance. Read from the
    learner's last answer strictly before T; a learner with none takes the prior (su2 + sw2, no shift). Zeros when o
    ran without the option."""
    l_idx = np.asarray(l_idx, np.int64)
    T = np.broadcast_to(np.asarray(T, float), l_idx.shape)
    if "re" not in o:
        return np.zeros(len(l_idx)), np.zeros(len(l_idx))
    rr = o["re"]
    par = rr["par"]
    st = np.searchsorted(at.l, l_idx, side="left")
    en = np.searchsorted(at.l, l_idx, side="right")
    j = np.array([st[r] + np.searchsorted(at.t[st[r]:en[r]], T[r], side="left") - 1 for r in range(len(l_idx))],
                 np.int64).reshape(-1)
    has = j >= st
    hu = rr["hu"][np.maximum(j, 0)].copy()
    hu[~has] = [0.0, par["su2"], 0.0, par["sw2"]]
    cday = np.floor(T / DAY)
    lday = np.where(has, rr["day"][np.maximum(j, 0)], -10 ** 6)
    gapd = np.where(has, cday - lday, 400)
    r = par["rho"] ** np.clip(gapd, 0, 400)
    add_m = hu[:, 0] + r * hu[:, 2]
    add_v = hu[:, 1] + r * r * hu[:, 3] + par["sw2"] * (1 - r * r)
    if par["qu"] > 0:
        add_v = add_v + par["qu"] * np.where(has, np.maximum(cday - lday, 0), 0)
    return add_m, add_v


def fit_re(ats, models, mode="parallel", x0=None, maxfev=60, log=print):
    """The variance components by maximum one-step predictive log likelihood of the answers (no truth): Nelder-Mead
    on (log su2, log sw2, logit rho) over the worlds (ats, models), as RE_ARMS were fitted. Returns the setting, the
    log likelihood and its gain over E3 (all components 0)."""
    from scipy.optimize import minimize

    def par(x):
        return {"mode": mode, "su2": math.exp(x[0]), "sw2": math.exp(x[1]), "rho": 1 / (1 + math.exp(-x[2])), "qu": 0.0}

    def ll(p):
        return sum(float(run_filter(at, m, adf=True, re=p)["re"]["lp"].sum()) for at, m in zip(ats, models))

    def f(x):
        v = ll(par(x))
        log(f"fit_re {mode}: {par(x)} ll {v:.1f}")
        return -v
    x0 = [math.log(0.2), math.log(0.2), 0.0] if x0 is None else list(x0)
    simplex = [x0] + [list(np.add(x0, np.eye(3)[j] * 0.8)) for j in range(3)]
    r = minimize(f, x0, method="Nelder-Mead", options={"initial_simplex": simplex, "xatol": 0.05, "fatol": 2.0,
                                                        "maxfev": maxfev})
    base = ll({"mode": mode, "su2": 0.0, "sw2": 0.0, "rho": 0.0, "qu": 0.0})
    return {"par": par(r.x), "ll": -float(r.fun), "ll_e3": base, "gain": -float(r.fun) - base, "nfev": int(r.nfev)}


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
