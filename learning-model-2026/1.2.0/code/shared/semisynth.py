"""Semi-synthetic data: a real corpus's STRUCTURE with outcomes drawn from a stated generator (version 1).

David, 5 Nov 2026: "simulate data based on existing datasets ... more trial runs". A held-out corpus is spent by the
first flight that reads its outcomes (PROCESS 39), so a pipeline, an estimator fix or a registration is rehearsed here
first: on the real learners, items, timestamps, KC map and folds of a corpus, with outcomes whose truth is known.

WHAT SYNTHETIC RESULTS MAY DECIDE: NOTHING ON THEIR OWN. Every output carries `source_type: "synthetic"`, the
generator, its parameters, the template corpus and the seed. A semi-synthetic result may SCREEN (rule out a region,
rank candidates, size a test) or REHEARSE (check that a pipeline, an estimand or a fix behaves as intended on a world
whose truth is known); it may never decide a gate, a verdict or a claim about learners. This is PLAYBOOK §5e's
emulator rule (gate 2e, R0136: "nothing on its own ... it rules out regions, picks points and ranks candidates"),
applied to data: what it picks is run on real data at the gate that may decide it.

STRUCTURE, NOT OUTCOMES. A `Template` holds learner ids, item ids, component (KC or KC combination) per row, times,
per-row order, the opportunity count and gap on the row's component (both outcome-free), the Q-matrix and the
learner-level fold assignment. Loaders read only those fields (an .npz is read key by key, so an outcome array in a
row cache is never touched unless asked for). Outcomes are read only to FIT a generator, and only from a corpus listed
in SPENT. A held-out corpus (HELD_OUT: the KDD Cup files not wholly spent; PROCESS 39, whole-model holdout.yaml) is
refused by name for outcomes; its structure is refused too, by default, because a template built from it is a read of
its file, and the budget rule is about not opening those files before their flight.

LICENCES. A template from DataShop (KDD Cup) or ASSISTments structure carries that corpus's terms (DataShop: research
use, no redistribution; ASSISTments: analysis only). Synthetic rows built on it stay in the session scratchpad:
`SynthData.save` refuses a path inside this repository unless the template is wholly synthetic. Only aggregates are
committed (CLAUDE.md "Data never enters this repo"; data/ATLAS.md, "Semi-synthetic data").

GENERATORS (each returns the true success probability per row; `draw` adds the Bernoulli draw and the metadata):
  irt          1PL or 2PL. logit p = a_i (theta_u + learn * log1p(opp) - b_i), with b_i = b_k + N(0, item_b_sd) and
               log a_i = la_k + N(0, item_la_sd) around component centres b_k, la_k; centres and theta drawn from
               stated normals or taken from `fit_1pl` on a spent corpus. Item parameters are returned exactly.
  pfa          Performance Factors Analysis (Pavlik et al. 2009): logit p = beta_k + gamma_k S + rho_k F, S and F the
               learner's SIMULATED successes and failures on the component (sequential); `fit_pfa` fits it on spent data.
  best_lr      a Best-LR core (Gervet et al. 2020 features without the time windows): item, component, log1p of prior
               attempts and wins on the component and in total, all from the simulated history; `fit_best_lr` fits it.
  bkt          Bayesian Knowledge Tracing per component (p_init, p_learn, p_guess, p_slip, p_forget), sequential;
               parameters stated (fitting BKT is not in version 1).
  whole_learner  a hook: `register_whole_learner(fn)` installs the whole-learner simulator's per-row probability
               function; `draw` refuses it unless purpose="recover-own-truth" (it answers only "does the estimator
               recover our own model's truth", never a question about real learners).
PLANTED EFFECTS (logit offsets, added inside sequential generators so the history sees them):
  forgetting   a short-gap drop: `size` logits on rows whose component gap is in [lo, hi) days ("step"), or
               size * log1p(gap days) there ("log").
  effort       a day-level effort state per learner: AR(1) over the learner's active days, stationary SD `sd`,
               lag-1 autocorrelation `rho` between consecutive active days.
  sparse items known parameters for chosen items: `irt(..., set_b={item: b}, set_a={item: a})`; `sparse_items`
               lists the items with fewer than n training rows in a fold.

Usage:
    T = semisynth.from_flight1_cache(path)                      # bridge06 structure, no outcome read
    fit = semisynth.fit_1pl(semisynth.from_flight1_cache(path, outcomes=True))   # spent corpus only
    S = semisynth.draw(T, "irt", seed=1, model="2PL", theta=fit["theta"], comp_b=fit["comp_b"], item_b_sd=0.8)
    S.save(scratch / "world.npz")                               # refused inside the repo
Self-test: python3 shared/test_semisynth.py
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

VERSION = "1"
SOURCE_TYPE = "synthetic"
MAY_DECIDE = ("screen or rehearse only; never a gate, verdict or claim about learners "
              "(PLAYBOOK §5e emulator rule, R0136)")
DAY = 86400.0
REPO = Path(__file__).resolve().parents[1]

# The held-out budget is read from studies/simulation/whole-model/holdout.yaml (shared/holdout.py, 10 Nov 2026), not
# kept here: SPENT = corpora whose outcomes have been read by a flight or a dry run, every part of them (data-sources id ->
# note); HELD_OUT = file stems of corpora with any part not spent, refused by name (file stem) for outcomes and, by
# default, for structure. Algebra I 2006-07 is held out as a file while its half B is reserved, though half A is spent.
try:
    from shared import holdout as _holdout
except ImportError:  # run with shared/ itself on sys.path
    import holdout as _holdout
SPENT = _holdout.spent_sources()
HELD_OUT = _holdout.held_out_stems()


class HeldOutError(RuntimeError):
    """A held-out corpus was asked for, or outcomes of a corpus not listed as spent."""


def _check_not_held_out(name: str, what: str):
    low = str(name).lower()
    for stem, label in HELD_OUT.items():
        if stem in low:
            raise HeldOutError(f"{label} is a held-out corpus (PROCESS 39): its {what} may not be read here")


def _md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def learner_folds(users: np.ndarray, k: int = 5, seed: int = 0) -> list[np.ndarray]:
    """The programme's learner folds (kt_check.folds): a seeded permutation of the sorted unique ids, split in k."""
    u = np.random.default_rng(seed).permutation(np.unique(users))
    return np.array_split(u, k)


# ------------------------------------------------------------------------------------------------ the template
@dataclass
class Template:
    corpus: str                      # data/data-sources.json id, or "synthetic"
    user: np.ndarray                 # int, 0..L-1, rows grouped by learner and in time order within learner
    item: np.ndarray                 # int, 0..I-1
    comp: np.ndarray                 # int, 0..K-1: the row's component (KC or KC combination)
    t: np.ndarray                    # float seconds
    Q: np.ndarray | None = None      # items x KCs (int8), for Best-LR-style encodings
    fold: np.ndarray = None          # int per row: the learner's fold
    source: dict = field(default_factory=dict)
    _y: np.ndarray | None = field(default=None, repr=False)

    def __post_init__(self):
        n = len(self.user)
        for nm in ("item", "comp", "t"):
            assert len(getattr(self, nm)) == n, nm
        assert (np.diff(self.user) >= 0).all(), "rows must be grouped by learner (sorted by learner id)"
        same = self.user[1:] == self.user[:-1]
        assert (np.diff(self.t)[same] >= 0).all(), "rows must be in time order within learner"
        if self.fold is None:
            f = np.full(n, -1, np.int64)
            for j, us in enumerate(learner_folds(self.user)):
                f[np.isin(self.user, us)] = j
            self.fold = f
        # outcome-free structure derived once
        key = self.user.astype(np.int64) * (int(self.comp.max()) + 1) + self.comp
        self.pair = np.unique(key, return_inverse=True)[1].astype(np.int64)
        self.opp = _cumcount(self.pair)
        prev_t = _prev_in_group(self.pair, self.t)
        self.gap_days = (self.t - prev_t) / DAY           # nan on a learner's first row on the component

    @property
    def n(self):
        return len(self.user)

    @property
    def n_items(self):
        return int(self.item.max()) + 1

    @property
    def n_comp(self):
        return int(self.comp.max()) + 1

    @property
    def n_users(self):
        return int(self.user.max()) + 1

    def item_comp(self) -> np.ndarray:
        """Each item's component: its modal component over rows (items with one component everywhere: that one)."""
        key = self.item.astype(np.int64) * self.n_comp + self.comp
        uk, cnt = np.unique(key, return_counts=True)
        it, cp = uk // self.n_comp, uk % self.n_comp
        o = np.lexsort((-cnt, it))                         # per item, the most frequent component first
        first = np.r_[True, it[o][1:] != it[o][:-1]]
        out = np.zeros(self.n_items, np.int64)
        out[it[o][first]] = cp[o][first]
        return out

    def train_rows(self, fold: int) -> np.ndarray:
        """Rows per item in the training learners of `fold` (the count a calibration on that fold sees)."""
        return np.bincount(self.item[self.fold != fold], minlength=self.n_items)

    def outcomes(self) -> np.ndarray:
        """The corpus's real outcomes, for fitting a generator. Spent corpora only."""
        if self.corpus not in SPENT and self.corpus != "synthetic":
            raise HeldOutError(f"outcomes of {self.corpus!r} are not available: only spent corpora ({sorted(SPENT)})")
        if self._y is None:
            raise HeldOutError("this template was loaded without outcomes (outcomes=True to load them)")
        return self._y

    def describe(self) -> dict:
        return {"corpus": self.corpus, "rows": self.n, "learners": self.n_users, "items": self.n_items,
                "components": self.n_comp, **{k: v for k, v in self.source.items()}}


def _cumcount(g: np.ndarray) -> np.ndarray:
    """Per-row count of earlier rows in the same group, in row order."""
    order = np.argsort(g, kind="stable")
    gs = g[order]
    start = np.r_[0, np.flatnonzero(gs[1:] != gs[:-1]) + 1]
    cc = np.arange(len(g)) - np.repeat(start, np.diff(np.r_[start, len(g)]))
    out = np.empty(len(g), np.int64)
    out[order] = cc
    return out


def _prev_in_group(g: np.ndarray, v: np.ndarray) -> np.ndarray:
    order = np.argsort(g, kind="stable")
    gs, vs = g[order], v[order].astype(float)
    prev = np.r_[np.nan, vs[:-1]]
    prev[np.r_[True, gs[1:] != gs[:-1]]] = np.nan
    out = np.empty(len(g))
    out[order] = prev
    return out


def from_arrays(corpus: str, user, item, comp, t, Q=None, fold=None, y=None, **source) -> Template:
    """A template from arrays already in memory (rows grouped by learner, time order within learner)."""
    _check_not_held_out(corpus, "structure")
    if y is not None and corpus not in SPENT and corpus != "synthetic":
        raise HeldOutError(f"outcomes passed for {corpus!r}, which is not a spent corpus")
    return Template(corpus, np.asarray(user, np.int64), np.asarray(item, np.int64), np.asarray(comp, np.int64),
                    np.asarray(t, float), Q, None if fold is None else np.asarray(fold, np.int64), dict(source),
                    None if y is None else np.asarray(y, np.int8))


def from_flight1_cache(path, outcomes: bool = False) -> Template:
    """KDD Cup Bridge to Algebra 2006-07 (`kddcup2010-bridge06`, spent by flight 1) from flight 1's row cache
    (studies/measurement/flight1-bridge06, `--rows`: Gervet's rows, 1,817,393; md5 ee837f5a... for rows-main.npz).
    Reads user_id, item_id, combo (the KC combination: Gervet's skill_id), ts and Q only; `cfa` only if outcomes."""
    path = Path(path)
    _check_not_held_out(path.name, "structure")
    z = np.load(path)
    y = z["cfa"].astype(np.int8) if outcomes else None
    return from_arrays("kddcup2010-bridge06", z["user_id"], z["item_id"], z["combo"], z["ts"].astype(float),
                       Q=z["Q"], y=y, path=path.name, md5=_md5(path))


def from_assist17(outcomes: bool = False) -> Template:
    """assist17 (`assist-longitudinal`, spent) through the pipeline check's loader (kt_check.load, Gervet's rows,
    de-duplicated). Needs $ASSIST_LONG (data/data_sources.py --fetch assist-longitudinal). The loader reads `correct`
    to apply Gervet's filter; it is kept only if outcomes."""
    import sys
    sys.path.insert(0, str(REPO / "studies/measurement/kt-pipeline-check"))
    import kt_check
    df, Q, _ = kt_check.load(True)
    return from_arrays("assist-longitudinal", df.user_id.values, df.item_id.values, df.skill_id.values,
                       df.timestamp.values.astype(float), Q=Q, y=df.correct.values if outcomes else None,
                       path="kt_check.load(dedup=True)")


def toy(n_users=60, n_items=200, n_comp=8, rows_per_user=(20, 80), seed=0) -> Template:
    """A wholly synthetic template (corpus "synthetic"): for tests and for rigs that need no corpus."""
    rng = np.random.default_rng(seed)
    ic = rng.integers(0, n_comp, n_items)
    U, It, Tt = [], [], []
    for u in range(n_users):
        m = int(rng.integers(*rows_per_user))
        It.append(rng.integers(0, n_items, m))
        U.append(np.full(m, u))
        days = np.sort(rng.integers(0, 60, m)) * DAY
        Tt.append(days + np.sort(rng.uniform(0, 3600, m)))
    item = np.concatenate(It)
    t = np.concatenate(Tt)
    user = np.concatenate(U)
    o = np.lexsort((t, user))
    return Template("synthetic", user[o], item[o], ic[item[o]], t[o], source={"toy_seed": seed})


# ------------------------------------------------------------------------------------------------ fitting (spent)
def fit_1pl(tpl: Template, C: float = 1.0, min_rows: int = 30) -> dict:
    """1PL (learner + item fixed effects, L2 at C, Gervet's IRT) on a spent corpus's outcomes. Returns theta per
    learner, b per item, the component centres comp_b (row-weighted mean b of the component's items with
    >= min_rows rows; overall mean elsewhere) and tau_b, a moment estimate of the within-component SD of b over those
    items (variance of b_i - b_k minus the mean binomial sampling variance 1 / (n_i p_i (1 - p_i)))."""
    from scipy import sparse
    from sklearn.linear_model import LogisticRegression
    y = tpl.outcomes().astype(float)
    n, L, I = tpl.n, tpl.n_users, tpl.n_items
    X = sparse.hstack([sparse.csr_matrix((np.ones(n), (np.arange(n), tpl.user)), shape=(n, L)),
                       sparse.csr_matrix((np.ones(n), (np.arange(n), tpl.item)), shape=(n, I))]).tocsr()
    m = LogisticRegression(solver="lbfgs", max_iter=1000, C=C).fit(X, y)
    w = m.coef_.ravel()
    theta = w[:L] + m.intercept_[0]
    b = -w[L:]
    p = m.predict_proba(X)[:, 1]
    nr = np.bincount(tpl.item, minlength=I)
    pi = np.bincount(tpl.item, p, I) / np.maximum(nr, 1)
    ic = tpl.item_comp()
    ok = nr >= min_rows
    K = tpl.n_comp
    wsum = np.bincount(ic[ok], nr[ok], K)
    comp_b = np.where(wsum > 0, np.bincount(ic[ok], (nr * b)[ok], K) / np.maximum(wsum, 1), float(np.mean(b[ok])))
    dev = (b - comp_b[ic])[ok]
    se2 = 1.0 / np.maximum(nr[ok] * pi[ok] * (1 - pi[ok]), 1e-6)
    tau_b = float(np.sqrt(max(np.var(dev) - np.mean(se2), 0.0)))
    return {"theta": theta, "b": b, "comp_b": comp_b, "tau_b": tau_b, "tau_b_raw_sd": float(np.std(dev)),
            "n_items_used": int(ok.sum()), "C": C, "min_rows": min_rows, "n_iter": int(m.n_iter_[0]),
            "fitted_on": tpl.corpus}


def _pfa_design(tpl: Template, S, F):
    from scipy import sparse
    n, K = tpl.n, tpl.n_comp
    r = np.arange(n)
    return sparse.hstack([sparse.csr_matrix((np.ones(n), (r, tpl.comp)), shape=(n, K)),
                          sparse.csr_matrix((S, (r, tpl.comp)), shape=(n, K)),
                          sparse.csr_matrix((F, (r, tpl.comp)), shape=(n, K))]).tocsr()


def fit_pfa(tpl: Template, C: float = 1.0) -> dict:
    """PFA on a spent corpus: per-component beta, gamma (per prior success), rho (per prior failure)."""
    from sklearn.linear_model import LogisticRegression
    y = tpl.outcomes().astype(float)
    S = _group_prior_sum(tpl.pair, y)
    F = tpl.opp - S
    X = _pfa_design(tpl, S, F)
    m = LogisticRegression(solver="lbfgs", max_iter=1000, C=C).fit(X, y)
    w, K = m.coef_.ravel(), tpl.n_comp
    return {"beta": w[:K] + m.intercept_[0], "gamma": w[K:2 * K], "rho": w[2 * K:], "C": C, "fitted_on": tpl.corpus}


def _group_prior_sum(g, v):
    order = np.argsort(g, kind="stable")
    gs, vs = g[order], v[order]
    cs = np.cumsum(vs) - vs
    start = np.r_[True, gs[1:] != gs[:-1]]
    base = np.maximum.accumulate(np.where(start, cs, -np.inf))
    out = np.empty(len(g))
    out[order] = cs - base
    return out


def _best_lr_feats(tpl: Template, y):
    """Per-row features from history y (prior attempts and wins on the component, in total)."""
    att_k = tpl.opp.astype(float)
    win_k = _group_prior_sum(tpl.pair, y)
    att_u = _cumcount(tpl.user).astype(float)
    win_u = _group_prior_sum(tpl.user, y)
    return att_k, win_k, att_u, win_u


def fit_best_lr(tpl: Template, C: float = 1.0) -> dict:
    """The Best-LR core on a spent corpus: item, component, log1p(attempts, wins) on the component (per component)
    and in total. Gervet's time windows (-tc, -w) are not in version 1."""
    from scipy import sparse
    from sklearn.linear_model import LogisticRegression
    y = tpl.outcomes().astype(float)
    n, I, K = tpl.n, tpl.n_items, tpl.n_comp
    r = np.arange(n)
    ak, wk, au, wu = _best_lr_feats(tpl, y)
    X = sparse.hstack([sparse.csr_matrix((np.ones(n), (r, tpl.item)), shape=(n, I)),
                       sparse.csr_matrix((np.ones(n), (r, tpl.comp)), shape=(n, K)),
                       sparse.csr_matrix((np.log1p(ak), (r, tpl.comp)), shape=(n, K)),
                       sparse.csr_matrix((np.log1p(wk), (r, tpl.comp)), shape=(n, K)),
                       sparse.csr_matrix(np.column_stack([np.log1p(au), np.log1p(wu)]))]).tocsr()
    m = LogisticRegression(solver="lbfgs", max_iter=1000, C=C).fit(X, y)
    w = m.coef_.ravel()
    return {"item": w[:I], "comp": w[I:I + K] + m.intercept_[0], "att_k": w[I + K:I + 2 * K],
            "win_k": w[I + 2 * K:I + 3 * K], "att_u": float(w[-2]), "win_u": float(w[-1]), "C": C,
            "fitted_on": tpl.corpus}


# ------------------------------------------------------------------------------------------------ planted effects
def forgetting(tpl: Template, size: float, lo: float = 1.0, hi: float = 28.0, form: str = "step") -> np.ndarray:
    """Logit offset: -size on rows whose component gap is in [lo, hi) days ("step"), -size * log1p(gap) ("log")."""
    g = tpl.gap_days
    inwin = np.nan_to_num(g, nan=-1) >= lo
    inwin &= np.nan_to_num(g, nan=np.inf) < hi
    if form == "step":
        return np.where(inwin, -size, 0.0)
    if form == "log":
        return np.where(inwin, -size * np.log1p(np.nan_to_num(g)), 0.0)
    raise ValueError(form)


def effort(tpl: Template, rng: np.random.Generator, sd: float, rho: float) -> tuple[np.ndarray, dict]:
    """Logit offset from a day-level effort state: per learner, AR(1) over the learner's active days in order,
    e_1 ~ N(0, sd^2), e_d = rho e_{d-1} + sqrt(1 - rho^2) sd z_d. Returns (offset per row, {'day_state', 'day_of_row'})."""
    assert -1 < rho < 1 and sd >= 0
    day = np.floor(tpl.t / DAY).astype(np.int64)
    key = tpl.user * (int(day.max()) + 1) + day
    ud, inv = np.unique(key, return_inverse=True)        # sorted: by learner, then day
    du = ud // (int(day.max()) + 1)
    z = rng.standard_normal(len(ud))
    e = np.empty(len(ud))
    first = np.r_[True, du[1:] != du[:-1]]
    s = np.sqrt(1 - rho ** 2)
    for j in range(len(ud)):
        e[j] = sd * z[j] if first[j] else rho * e[j - 1] + s * sd * z[j]
    return e[inv], {"day_state": e, "day_learner": du, "day_of_row": inv}


def sparse_items(tpl: Template, fold: int, max_rows: int = 30) -> np.ndarray:
    """Items with fewer than max_rows rows among the training learners of `fold`."""
    return np.flatnonzero(tpl.train_rows(fold) < max_rows)


# ------------------------------------------------------------------------------------------------ generators
def _sig(z):
    return 1.0 / (1.0 + np.exp(-z))


def gen_irt(tpl: Template, rng, model="2PL", theta=None, theta_sd=1.0, comp_b=None, comp_b_mu=0.0, comp_b_sd=1.0,
            item_b_sd=0.8, comp_la_sd=0.0, item_la_sd=0.3, learn=0.0, set_b=None, set_a=None, offset=None,
            target_rate=None):
    """1PL/2PL. Draw order (fixed, so a seed reproduces): theta (if not given), comp_b (if not given), item b
    deviations, component log a, item log a deviations. target_rate: shift every b by one constant (bisection) so the
    mean true probability equals it; the shift is returned and the b's returned include it."""
    L, I, K = tpl.n_users, tpl.n_items, tpl.n_comp
    ic = tpl.item_comp()
    th = np.asarray(theta, float) if theta is not None else rng.normal(0, theta_sd, L)
    cb = np.asarray(comp_b, float) if comp_b is not None else rng.normal(comp_b_mu, comp_b_sd, K)
    b = cb[ic] + rng.normal(0, item_b_sd, I)
    if model == "1PL":
        la_k, a = np.zeros(K), np.ones(I)
    elif model == "2PL":
        la_k = rng.normal(0, comp_la_sd, K) if comp_la_sd > 0 else np.zeros(K)
        a = np.exp(la_k[ic] + (rng.normal(0, item_la_sd, I) if item_la_sd > 0 else 0.0))
    else:
        raise ValueError(model)
    for d, arr in ((set_b, b), (set_a, a)):
        for i, v in (d or {}).items():
            arr[int(i)] = v
    off = np.zeros(tpl.n) if offset is None else offset
    lr = learn * np.log1p(tpl.opp)

    def p_of(shift):
        return _sig(a[tpl.item] * (th[tpl.user] + lr - b[tpl.item] - shift) + off)

    shift = 0.0
    if target_rate is not None:
        lo_, hi_ = -10.0, 10.0
        for _ in range(60):
            mid = (lo_ + hi_) / 2
            if p_of(mid).mean() > target_rate:
                lo_ = mid
            else:
                hi_ = mid
        shift = (lo_ + hi_) / 2
    p = p_of(shift)
    truth = {"theta": th, "b": b + shift, "a": a, "comp_b": cb + shift, "comp_la": la_k, "item_comp": ic,
             "b_shift": shift}
    params = {"model": model, "theta": "given" if theta is not None else f"N(0, {theta_sd})",
              "comp_b": "given" if comp_b is not None else f"N({comp_b_mu}, {comp_b_sd})", "item_b_sd": item_b_sd,
              "comp_la_sd": comp_la_sd if model == "2PL" else None, "item_la_sd": item_la_sd if model == "2PL" else None,
              "learn": learn, "target_rate": target_rate, "b_shift": shift,
              "set_b": len(set_b or {}), "set_a": len(set_a or {})}
    return p, truth, params


def _sequential(tpl: Template, step: Callable, rng, offset):
    """Rows in order; step(j, hist) -> logit before offset; hist is updated with the drawn y. Returns (p, y)."""
    n = tpl.n
    u = rng.random(n)
    p = np.empty(n)
    y = np.empty(n, np.int8)
    off = np.zeros(n) if offset is None else offset
    for j in range(n):
        pj = 1.0 / (1.0 + np.exp(-(step(j) + off[j])))
        p[j] = pj
        y[j] = u[j] < pj
        step.update(j, y[j])
    return p, y


class _PFA:
    def __init__(self, tpl, beta, gamma, rho):
        self.k, self.pair = tpl.comp.tolist(), tpl.pair.tolist()
        self.b, self.g, self.r = list(map(float, beta)), list(map(float, gamma)), list(map(float, rho))
        self.S = [0.0] * (max(self.pair) + 1)
        self.F = [0.0] * (max(self.pair) + 1)

    def __call__(self, j):
        k, q = self.k[j], self.pair[j]
        return self.b[k] + self.g[k] * self.S[q] + self.r[k] * self.F[q]

    def update(self, j, yj):
        q = self.pair[j]
        if yj:
            self.S[q] += 1
        else:
            self.F[q] += 1


class _BestLR:
    def __init__(self, tpl, item, comp, att_k, win_k, att_u, win_u):
        self.i, self.k, self.pair, self.u = tpl.item.tolist(), tpl.comp.tolist(), tpl.pair.tolist(), tpl.user.tolist()
        self.wi, self.wk = list(map(float, item)), list(map(float, comp))
        self.ak, self.bk = list(map(float, att_k)), list(map(float, win_k))
        self.au, self.bu = float(att_u), float(win_u)
        P, U = max(self.pair) + 1, max(self.u) + 1
        self.A, self.W, self.Au, self.Wu = [0] * P, [0] * P, [0] * U, [0] * U
        self.log1p = [float(np.log1p(x)) for x in range(tpl.n + 1)]

    def __call__(self, j):
        k, q, u, L = self.k[j], self.pair[j], self.u[j], self.log1p
        return (self.wi[self.i[j]] + self.wk[k] + self.ak[k] * L[self.A[q]] + self.bk[k] * L[self.W[q]]
                + self.au * L[self.Au[u]] + self.bu * L[self.Wu[u]])

    def update(self, j, yj):
        q, u = self.pair[j], self.u[j]
        self.A[q] += 1
        self.Au[u] += 1
        if yj:
            self.W[q] += 1
            self.Wu[u] += 1


def gen_pfa(tpl, rng, fit=None, beta=None, gamma=None, rho=None, offset=None):
    """PFA with parameters from `fit` (fit_pfa on a spent corpus) or stated per-component arrays."""
    f = fit or {"beta": beta, "gamma": gamma, "rho": rho}
    st = _PFA(tpl, f["beta"], f["gamma"], f["rho"])
    p, y = _sequential(tpl, st, rng, offset)
    return p, {"beta": np.asarray(f["beta"]), "gamma": np.asarray(f["gamma"]), "rho": np.asarray(f["rho"])}, \
        {"fitted_on": (fit or {}).get("fitted_on", "stated")}, y


def gen_best_lr(tpl, rng, fit, offset=None):
    """The Best-LR core with parameters from fit_best_lr on a spent corpus."""
    st = _BestLR(tpl, fit["item"], fit["comp"], fit["att_k"], fit["win_k"], fit["att_u"], fit["win_u"])
    p, y = _sequential(tpl, st, rng, offset)
    return p, {k: fit[k] for k in ("item", "comp", "att_k", "win_k", "att_u", "win_u")}, \
        {"fitted_on": fit.get("fitted_on"), "C": fit.get("C")}, y


def gen_bkt(tpl, rng, p_init=0.4, p_learn=0.1, p_guess=0.2, p_slip=0.1, p_forget=0.0, spread=0.0, offset=None):
    """BKT per component. Scalars are shared; with spread > 0 each component's parameters are drawn on the logit
    scale around them (SD `spread`). The latent state is drawn (not filtered), so the truth includes it."""
    K = tpl.n_comp

    def per_comp(x):
        return _sig(np.log(x / (1 - x)) + rng.normal(0, spread, K)) if spread > 0 else np.full(K, x)

    P0, PL, PG, PS, PF = (per_comp(x) if x > 0 else np.zeros(K) for x in (p_init, p_learn, p_guess, p_slip, p_forget))
    n = tpl.n
    u_know, u_y, u_tr = rng.random(n), rng.random(n), rng.random(n)
    known = np.full(int(tpl.pair.max()) + 1, -1, np.int8)
    off = np.zeros(n) if offset is None else offset
    p = np.empty(n)
    y = np.empty(n, np.int8)
    kstate = np.empty(n, np.int8)
    comp, pair = tpl.comp, tpl.pair
    for j in range(n):
        k, q = comp[j], pair[j]
        if known[q] < 0:
            known[q] = u_know[j] < P0[k]
        pc = (1 - PS[k]) if known[q] else PG[k]
        if off[j] != 0.0:
            pc = _sig(np.log(pc / (1 - pc)) + off[j])
        p[j] = pc
        y[j] = u_y[j] < pc
        kstate[j] = known[q]
        known[q] = (u_tr[j] >= PF[k]) if known[q] else (u_tr[j] < PL[k])
    truth = {"p_init": P0, "p_learn": PL, "p_guess": PG, "p_slip": PS, "p_forget": PF, "known": kstate}
    params = {"p_init": p_init, "p_learn": p_learn, "p_guess": p_guess, "p_slip": p_slip, "p_forget": p_forget,
              "spread": spread}
    return p, truth, params, y


_WHOLE_LEARNER: dict = {}


def register_whole_learner(fn: Callable, name: str = "whole-learner"):
    """Install the whole-learner simulator's hook: fn(tpl, rng, **params) -> (p, truth, params[, y])."""
    _WHOLE_LEARNER[name] = fn


GENERATORS = {"irt": gen_irt, "pfa": gen_pfa, "best_lr": gen_best_lr, "bkt": gen_bkt}


# ------------------------------------------------------------------------------------------------ output
@dataclass
class SynthData:
    y: np.ndarray
    p: np.ndarray
    truth: dict
    meta: dict

    def save(self, path) -> Path:
        """Write <path>.npz (y, p, truth arrays) and <path>.json (metadata). Refused inside the repository unless the
        template is wholly synthetic: rows on a corpus's structure carry its licence."""
        path = Path(path).with_suffix(".npz")
        if self.meta["template"]["corpus"] != "synthetic":
            try:
                path.resolve().relative_to(REPO)
                raise PermissionError(f"{path}: semi-synthetic rows on {self.meta['template']['corpus']} structure "
                                      "stay in the scratchpad (CLAUDE.md, data/ATLAS.md 'Semi-synthetic data')")
            except ValueError:
                pass
        path.parent.mkdir(parents=True, exist_ok=True)
        arrs = {k: v for k, v in self.truth.items() if isinstance(v, np.ndarray)}
        np.savez_compressed(path, y=self.y, p=self.p, **{f"truth_{k}": v for k, v in arrs.items()})
        path.with_suffix(".json").write_text(json.dumps(self.meta, indent=1, default=float))
        return path


def draw(tpl: Template, generator: str, seed: int, *, forget: dict | None = None, effort_state: dict | None = None,
         purpose: str = "rehearse", **params) -> SynthData:
    """Outcomes on tpl's structure. forget: kwargs of `forgetting`; effort_state: {'sd', 'rho'}. The random stream is
    split: one child generator for the effort state, one for the outcome generator, so adding an effect does not
    change the other draws' streams. purpose: 'rehearse' or 'screen'; the whole-learner hook needs
    'recover-own-truth'."""
    if purpose not in ("rehearse", "screen", "recover-own-truth"):
        raise ValueError(purpose)
    r_eff, r_gen = (np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(2))
    off = np.zeros(tpl.n)
    truth_extra, planted = {}, {}
    if forget:
        off = off + forgetting(tpl, **forget)
        planted["forgetting"] = dict(forget)
    if effort_state:
        e, info = effort(tpl, r_eff, **effort_state)
        off = off + e
        truth_extra["effort_day_state"] = info["day_state"]
        truth_extra["effort_row"] = e
        planted["effort"] = dict(effort_state)
    if generator in _WHOLE_LEARNER:
        if purpose != "recover-own-truth":
            raise ValueError("the whole-learner hook answers only 'does the estimator recover our own model's truth' "
                             "(purpose='recover-own-truth')")
        res = _WHOLE_LEARNER[generator](tpl, r_gen, offset=off, **params)
    elif generator == "irt":
        res = gen_irt(tpl, r_gen, offset=off, **params)
    elif generator in GENERATORS:
        res = GENERATORS[generator](tpl, r_gen, offset=off, **params)
    else:
        raise KeyError(f"unknown generator {generator!r}: {sorted(GENERATORS) + sorted(_WHOLE_LEARNER)}")
    if len(res) == 4:
        p, truth, gparams, y = res
    else:
        p, truth, gparams = res
        y = (r_gen.random(tpl.n) < p).astype(np.int8)
    truth = {**truth, **truth_extra, "offset": off}
    meta = {"source_type": SOURCE_TYPE, "may_decide": MAY_DECIDE, "semisynth_version": VERSION,
            "generator": generator, "params": gparams, "planted": planted, "seed": seed, "purpose": purpose,
            "template": tpl.describe(), "mean_p": float(p.mean()), "mean_y": float(y.mean()),
            "created": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")}
    return SynthData(np.asarray(y, np.int8), p, truth, meta)
