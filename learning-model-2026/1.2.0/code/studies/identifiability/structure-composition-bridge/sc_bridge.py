"""
STRUCTURE-COMPOSITION, CORPUS ARM ON KDD BRIDGE TO ALGEBRA 2008-09 HALF A, TRACED SKILLS (QUEUE (h8d); parent study
studies/identifiability/structure-composition/, registered 82c68c65b6, floor passed at m = 4 in 4abc92f401).
REGISTRATION: this docstring is the registration of the corpus arm. It is committed with out/layout.json (the layout,
no outcome), out/plants.json (spent-seed development plants on the corpus layout), out/feasibility.json and the formal
screen before any fresh floor seed is drawn and before any outcome of the corpus is read. Reads `kddcup2010-bridge0809`
half A through bridge_stream.py (flight3_loader.load_half_a; licence in data/data-sources.json); raw arrays stay in the
scratchpad, only aggregates are committed.

STANDING OF THE READING: DEVELOPMENT EVIDENCE ONLY. Half A was spent by flight 3 (R1171); under R1173 a re-read is
development and regression evidence, disclosed and logged in holdout.yaml's use_log, never independent or confirmatory
evidence. Nothing in LearnerSim or E3 is set from this reading. CONFIRMATION is not available on an unspent corpus at
this registration. The two other corpora the layout counts found answerable for a population reading are spent:
Algebra I 2006-07 (KC(Default) only; its outcomes are unread for this question, but both parts are spent, part A by the
re-flight of flight 1, R0200, part B by flight 2, R0510, so a reading there is development evidence too) and XES3G5M
(R0534). Bridge 2008-09 half B is sealed with no reading named (R1116) and KDD Algebra 2008-09 is untouched and kept
unopened (coordinator, 14 Dec; R1126); neither is opened here, not even for its layout. (h8d) is declared in
holdout.yaml as a secondary measure of whichever registered reading first opens either of them: this arm's statistics,
verdicts and pass rules, with a floor replayed on that corpus's own layout (half-A constants as the starting point,
re-fixed only on spent seeds) committed before the split opens; without that floor the measure reads "UNANSWERABLE:
(h8d) FLOOR NOT SHOWN BEFORE THE SPLIT OPENED".

QUESTION. On the learners of Bridge 2008-09 half A whose traced-skill log holds at least one unseen combination
(Lake & Baroni's systematic split at k = 1: a step tagged with two or more traced skills, every one of which the learner
had answered alone at least once, the skill set never met before), do first attempts read as associative (an unseen
deficit at matched component mastery), composable (none, with a positive composition slope), or a switch?

LAYOUT (out/layout.json, layout only). 5,677,512 rows with a traced-skill tag, 2,956 learners, 804 skills, 958 skill
sets; file order (learner, then time). A row's kind: 0 single (one skill), 1 probe (first encounter of a multi-skill set
whose every part was answered alone before), 2 first encounter of another multi-skill set, 3 repeat of a set met before.
d = distinct multi-skill sets met before the row. ANALYSIS POPULATION: the learners with at least one probe (every row of
theirs); the rest carry no probe and enter no statistic. S2's repeats are the repeats of sets first met as a probe, the
first R_CAP of them per set per learner (the conditional likelihood's cost grows with a learner's rows squared; the cap
is fixed here from the layout, before any outcome, and applied identically in the floor).

STATISTICS. Those of the parent (structure_composition.py), generalised from pairs to sets of any size: x =
logit(prod_k p_k), p_k = (s_k + 1) / (n_k + 2) over the learner's earlier single-skill answers on k; EXP = sum_k
log(1 + earlier answers carrying k); S1 composition slope on probes, S2 seen-unseen gap on probes and capped repeats,
S3 profiled onset over the grid N_GRID with the smooth term, CONT the single-skill step at n_hat; conditional logit with
learner fixed effects (S1-S3), unconditional fixed effects for CONT. The parent's code is imported, not copied
(clogit, _fit_cov, fe_logit, verdict).

VERDICTS AND CONSTANTS. The parent's verdict rule and strings (SWITCHES AT n = k, COMPOSES, ASSOCIATES, NOT SEPARATED),
with the constants re-fixed for this layout from development plants on spent seeds 9001-9005 (out/plants.json, 5 seeds
a world, run with the parent's constants), each set inside the margin the plants leave between the worlds:
  LR_CRIT 150 (parent 30): on this layout the profile over 27 change points reaches LR3 38.5 in W6 (one false SWITCHES
      at 30) and 78.5 in W7, while every switch world's LR3 is 280 or more; 150 is about the geometric middle.
  SLOPE_MAX .30 (parent .60): the core associative worlds' S1_HI is at most .17 and W7's at most .39, while W8's (a
      composer with a first-encounter cost) is at least .48 and W2's at least .51; at .60 W8 read ASSOCIATES in 5 of 5.
      At .30 an inherited-difficulty associative (W7) may read NOT SEPARATED, which its rule allows.
  GAP_MAX .40 and CONT_MAX .30 kept: W2's S2_LO no lower than -.34, associative S2_HI no higher than -.58 (W7 -.63);
      switch worlds' CONT within +-.08.
With these, every development plant reads its expected verdict (register.py --plants recomputes the verdicts under them).
CONT is fitted only when LR3 >= LR_CRIT and JUMP > 0, the only case in which the verdict reads it.

WORLDS ON THE CORPUS LAYOUT (`_sim` below: LearnerSim composability's response laws (`envelope`, `and_gate`,
`assoc_logit`, `response_p`) re-implemented row by row in numba so that the corpus's own order can be replayed; the
formal screen checks `_sim`'s P against LearnerSim's `response_p` on the commit recorded; the parent's parameters: guess .10,
slip .05, sd_g .5, sd_b .5, sd_dk .5, sd_dc .3, rate lognormal(log .8, .3), a0 -1.5, eta 1). Every row of the corpus
layout is answered by the world, in file order; the corpus's own skills, sets, orders and gaps are kept.
  W1, W1t, W2, W3-24, W3-32, W3-40, W4, W5, W6: as the parent (W3's n* counts distinct multi-skill sets met; W4's
      rate doubles at a learner-specific row; W6 scales every logit by 1 + rows so far / rows in all). The parent's
      n* of 4, 8 and 16 are not used: on this layout 90% of probes come at d >= 18 (d at probes: 5th, 25th, 50th,
      75th, 95th percentiles 14, 27, 32, 40, 117), so a switch before 18 leaves almost no probe before it and cannot
      be dated; n* is set at the 20th, 50th and 75th percentiles (24, 32, 40), and S3's grid is n in 14..50 by 2 and
      60, 80, 100, 120 (the parent's 2..24 would profile where there are no probes).
  W7 associative, inherited difficulty (corpus mimic for S1): W1t with each set's trace difficulty the sum of its
      parts' difficulties (d_c = sum_k d_k + N(0, .3)), so an associative learner's unseen accuracy tracks its parts
      across sets. Expected: not COMPOSES and not SWITCHES (a false-structure control).
  W8 composer with a first-encounter cost (corpus mimic for S2): W2 with every first encounter of a set answered at
      logit(prod p_k) - 0.5 (a novelty cost of .5 logits, just past GAP_MAX). Expected: not ASSOCIATES.
FLOOR (fresh seeds 20261219001-20261219040, every world). PASS RULE: W1, W1t, W4, W5, W6 read ASSOCIATES, W2 reads
COMPOSES, W3-n* reads SWITCHES with |n_hat - n*| <= .25 n*, each in at least 36 of 40 seeds; W7 reads neither COMPOSES nor
SWITCHES, and W8 does not read ASSOCIATES, each in at least 36 of 40. PRECOMMITTED RERUN (10 Dec rule), at most once: if
exactly one of the nine core worlds has 34 or 35, every world is run on fresh seeds 20261219101-140 and passes if every
world is wrong in at most 8 of 80. DECLARED CONSEQUENCES, fixed now: if the core floor fails, the corpus reading is
"UNANSWERABLE: BRIDGE 2008-09 HALF A LAYOUT FAILS THE FLOOR" and no outcome is read. If the core passes and only a mimic
fails, the reading is made and the verdict the mimic imitates is replaced on the corpus by "UNANSWERABLE: <VERDICT> NOT
SEPARATED FROM <MIMIC>" (W7 -> COMPOSES or SWITCHES from inherited difficulty; W8 -> ASSOCIATES from a first-encounter
cost). The seen-only arm stays UNANSWERABLE as in the parent.

READING. Once, after the floor is committed: bridge_stream.py --read (refuses without a committed passing floor and
checks the layout's sha256 against the floor's), then `python3 sc_bridge.py --read`: the statistics and verdict on the
real first attempts (Correct First Attempt), out/reading.json. Direction: S1 > 0 composer, S2 < 0 associative, JUMP > 0
at a switch (signed conditions only). A learner-cluster bootstrap is not added: the Wald intervals are those of the
registered rule.

AMENDMENT 1 (18 Dec 2026, committed before any fresh floor seed and before any outcome of the corpus is read; the
floor had not been launched). Reason: the knowledge topology lab's screen of this read
(studies/simulation/knowledge-topology-lab/SCREEN.md, (h8d) rows; docs/notes/KTL-BACKLOG-STRATEGY-2026-12-18.md item 6)
and its map cells: OBSERVABILITY-MAP.md D1 (probes that teach: a reading that ignores the state change loses up to .46),
Y3 (the schema gate shows on the log channel only, on combination answers before z flips), G1/G3 (KC levels are the
exact grain; skill or module means are not lumpable under coupling or forgetting) and OBSERVABILITY-MAP-ROWS.md R1b/R1c
(a structural difference is separable only where the design produces the distinguishing states; the screen's call is
"yes" where the layout supplies unseen combinations, which is this layout's analysis population). Three changes:
  (1) the component state at each FIRST attempt at a set comes from a learner model, not the running share correct:
      an additive-factors model fitted on single-skill answers, logit P = alpha_i + beta_k + gamma log(1 + n_k), with
      n_k every earlier answer carrying k, single or combined (combination attempts teach, D1), ridge .1 on alpha and
      beta; x_m = logit(prod_k p_k(t)) at the attempt's own n_k. Per KC throughout (G3); no skill or module mean.
  (2) repeated attempts on a set are never pooled into the composition reading (Y3): S2 is replaced by S2A, the first
      attempts' deficit against the composed prediction (y ~ offset(x_m) + c on probes, learner-clustered Wald
      interval); S1A and S3A are the registered S1 and S3 on x_m (EXP dropped: practice is in the model).
  (3) the verdict is not read from a learner posterior, so no claim-time posterior enters; the state used is the
      model's state at the attempt (state-aware), never a session average. No mastery claim is issued, so
      claim_record (studies/simulation/whole-model/claim_record.py) has nothing to issue.
The registered (static) reading becomes the RIVAL: computed on the same runs and the same corpus read, reported beside
the primary, with its own floor under its registered rule; it does not decide. Constants for the primary (GAP_A .40,
SLOPE_A .60, LR_A 150, CONT_MAX .30) were checked on spent seeds 9001-9005 (out/plants-a1.json): every world reads its
expected primary verdict in 5 of 5 (W7 NOT SEPARATED in 3, ASSOCIATES in 2, both allowed; W8 COMPOSES in 5, where the
static rival read NOT SEPARATED). The floor and pass rules above apply to the primary verdicts (`correct_A`); the
precommitted rerun likewise. The corpus is read once, after the floor, by `--read`, which writes both readings.

Long job: each world-seed is written to out/floor/<world>-s<seed>.json and skipped on relaunch; pushed by
shared/checkpoint_push.py (label h8d-bridge-floor).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "studies" / "identifiability" / "structure-composition"
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(PARENT))
import structure_composition as S  # noqa: E402
from paths import scratch_root  # noqa: E402

STORE = scratch_root() / "h8d-bridge"
LS = Path(os.environ.get("LEARNERSIM_MODEL", str(scratch_root() / "ls-h8d" / "model")))  # LearnerSim dev, ede3e70
R_CAP = 8            # repeats per set per learner entering S2 (fixed from the layout, below)
N_GRID = list(range(14, 51, 2)) + [60, 80, 100, 120]   # d at probes: 5th pct 14, median 32, 95th 117 (layout)
Z = S.Z
SETTINGS = {"W1": ("W1", 32), "W1t": ("W1t", 32), "W2": ("W2", 32), "W3-24": ("W3", 24), "W3-32": ("W3", 32),
            "W3-40": ("W3", 40), "W4": ("W4", 32), "W5": ("W5", 32), "W6": ("W6", 32), "W7": ("W7", 32),
            "W8": ("W8", 32)}
EXPECT = {"W1": "ASSOCIATES", "W1t": "ASSOCIATES", "W2": "COMPOSES", "W3-24": "SWITCHES", "W3-32": "SWITCHES",
          "W3-40": "SWITCHES", "W4": "ASSOCIATES", "W5": "ASSOCIATES", "W6": "ASSOCIATES",
          "W7": "NOT COMPOSES OR SWITCHES", "W8": "NOT ASSOCIATES"}
CORE = [k for k in SETTINGS if k not in ("W7", "W8")]
FLOOR_SEEDS = list(range(20261219001, 20261219041))
RERUN_SEEDS = list(range(20261219101, 20261219141))
DEV_SEEDS = list(range(9001, 9006))
NOVELTY = 0.5
WORLD_ID = {"W1": 1, "W1t": 2, "W2": 3, "W3": 4, "W4": 5, "W5": 6, "W6": 7, "W7": 8, "W8": 9}

# CONSTANTS for this layout, fixed from the development plants on spent seeds 9001-9005 (out/plants.json) before any
# fresh seed and before any corpus outcome (basis in the docstring, CONSTANTS)
LR_CRIT = 150.0      # parent 30; non-switch worlds reach 78.5 here (W7), switch worlds no lower than 280
GAP_MAX = S.GAP_MAX  # .40 kept: W2's S2_LO no lower than -.34, associative S2_HI no higher than -.58
SLOPE_MAX = 0.30     # parent .60; core associative S1_HI at most .17, W8's S1_HI no lower than .48
CONT_MAX = S.CONT_MAX  # .30 kept: switch worlds' CONT within +-.08


# ------------------------------------------------------------------------------------------------ layout
def load_layout():
    learner = np.load(STORE / "learner.npy")
    ks = np.load(STORE / "ks.npy")
    sets = json.loads((STORE / "sets.json").read_text())
    size = np.array([len(s) for s in sets], np.int64)
    mem = np.full((len(sets), int(size.max())), -1, np.int64)
    for i, s in enumerate(sets):
        mem[i, :len(s)] = s
    return learner.astype(np.int64), ks.astype(np.int64), size, mem


@njit(cache=True)
def _derive(learner, ks, size, mem, K, C):
    n = len(learner)
    kind = np.zeros(n, np.int64)
    dmet = np.zeros(n, np.int64)
    rep_idx = np.zeros(n, np.int64)       # for a repeat: earlier answers on the set
    tpos = np.zeros(n, np.int64)
    sing = np.zeros(K, np.int64)
    met = np.zeros(C, np.int64)
    firstprobe = np.zeros(C, np.bool_)
    touched_k = np.zeros(K, np.bool_)
    cur = -1
    nmet = 0
    t = 0
    for r in range(n):
        if learner[r] != cur:
            cur = learner[r]
            sing[:] = 0
            met[:] = 0
            firstprobe[:] = False
            nmet = 0
            t = 0
        s = ks[r]
        tpos[r] = t
        t += 1
        dmet[r] = nmet
        if size[s] == 1:
            kind[r] = 0
            sing[mem[s, 0]] += 1
            continue
        if met[s] > 0:
            kind[r] = 3
            rep_idx[r] = met[s]
            met[s] += 1
            continue
        ok = True
        for j in range(size[s]):
            if sing[mem[s, j]] < 1:
                ok = False
        kind[r] = 1 if ok else 2
        firstprobe[s] = ok
        met[s] = 1
        nmet += 1
    return kind, dmet, rep_idx, tpos


def derive(learner, ks, size, mem):
    K = int(mem.max()) + 1
    C = len(size)
    kind, dmet, rep_idx, tpos = _derive(learner, ks, size, mem, K, C)
    probe_l = np.unique(learner[kind == 1])
    keep = np.isin(learner, probe_l)
    T = np.bincount(learner, minlength=learner.max() + 1)
    return {"kind": kind, "d": dmet, "rep_idx": rep_idx, "tpos": tpos, "keep": keep, "T": T[learner], "K": K, "C": C}


# ------------------------------------------------------------------------------------------------ simulation on the layout
@njit(cache=True)
def _sim(learner, ks, size, mem, tpos, Tl, world, n_star, g, b, dk, dc, rate, tsw, u, guess, slip, a0, eta, kappa,
         mult, novelty, K, C):
    n = len(learner)
    y = np.zeros(n, np.int8)
    P = np.zeros(n)
    nk = np.zeros(K)
    nc = np.zeros(C)
    cur = -1
    nmet = 0
    z = False
    for r in range(n):
        i = learner[r]
        if i != cur:
            cur = i
            nk[:] = 0.0
            nc[:] = 0.0
            nmet = 0
            z = world == 3
        s = ks[r]
        reff = rate[i] * (mult if (world == 5 and tpos[r] >= tsw[i]) else 1.0)
        sc = 1.0 + kappa * min(1.0, tpos[r] / max(1, Tl[r])) if world == 7 else 1.0
        if size[s] == 1:
            k = mem[s, 0]
            la = (g[i] + b[i, k] - dk[k] + reff * np.log1p(nk[k])) * sc
            p = guess + (1 - guess - slip) / (1 + np.exp(-la))
        else:
            q = 1.0
            for j in range(size[s]):
                k = mem[s, j]
                la = (g[i] + b[i, k] - dk[k] + reff * np.log1p(nk[k])) * sc
                q *= 1 / (1 + np.exp(-la))
            gate = guess + (1 - guess - slip) * q
            dcs = dc[s]
            if world == 8:
                for j in range(size[s]):
                    dcs += dk[mem[s, j]]
            tl = (a0 + g[i] + reff * eta * np.log1p(nc[s]) - dcs) * sc
            trace = guess + (1 - guess - slip) / (1 + np.exp(-tl))
            if world == 3:          # W2
                p = gate
            elif world == 9:        # W8: composer with a first-encounter cost
                if nc[s] == 0:
                    qq = min(max(q, 1e-12), 1 - 1e-12)
                    lq = np.log(qq / (1 - qq)) - novelty
                    p = guess + (1 - guess - slip) / (1 + np.exp(-lq))
                else:
                    p = gate
            elif world == 1:        # W1 matched
                p = gate if nc[s] > 0 else trace
            elif world == 4:        # W3 switch
                p = gate if z else trace
            else:                   # W1t, W4, W5, W6, W7: traced
                p = trace
        P[r] = p
        y[r] = 1 if u[r] < p else 0
        for j in range(size[s]):
            nk[mem[s, j]] += 1.0
        if size[s] > 1:
            if nc[s] == 0:
                nmet += 1
            nc[s] += 1.0
            if world == 4 and nmet >= n_star:
                z = True
    return y, P


def simulate(lay, der, setting, seed, with_p=False):
    learner, ks, size, mem = lay
    keep = der["keep"]
    L, KS = learner[keep], ks[keep]
    tpos, Tl = der["tpos"][keep], der["T"][keep]
    world, ns = SETTINGS[setting]
    N = int(learner.max()) + 1
    K, C = der["K"], der["C"]
    rng = np.random.default_rng(seed)
    sd_g = 0.5 * (3.0 if world == "W5" else 1.0)
    g = rng.normal(0, sd_g, N)
    b = rng.normal(0, 0.5, (N, K))
    dk = rng.normal(0, 0.5, K)
    dc = rng.normal(0, 0.3, C)
    rate = np.exp(rng.normal(np.log(0.8), 0.3, N))
    Tn = np.bincount(learner, minlength=N)
    tsw = rng.integers(0, np.maximum(1, Tn))
    u = rng.random(len(L))
    y, P = _sim(L, KS, size, mem, tpos, Tl, WORLD_ID[world], ns, g, b, dk, dc, rate, tsw, u, 0.10, 0.05, -1.5, 1.0,
                1.0, 2.0, NOVELTY, K, C)
    return (y, P) if with_p else y


# ------------------------------------------------------------------------------------------------ statistics
@njit(cache=True)
def _cll(beta, X, y, starts, counts):
    """The parent's clogit_ll (conditional log likelihood and gradient, the elementary symmetric recursion in log space
    with its expectation recursion), per learner in numba; rows grouped by learner (starts, counts). Equal to the
    parent's to 1e-9 (checked by the formal screen)."""
    k = X.shape[1]
    ll = 0.0
    g = np.zeros(k)
    for gi in range(len(starts)):
        a, n = starts[gi], counts[gi]
        s = 0
        for j in range(a, a + n):
            s += y[j]
        le = np.full(s + 1, -np.inf)
        le[0] = 0.0
        R = np.zeros((s + 1, k))
        for j in range(a, a + n):
            e = 0.0
            for q in range(k):
                e += X[j, q] * beta[q]
            if y[j] == 1:
                ll += e
                for q in range(k):
                    g[q] += X[j, q]
            top = min(j - a + 1, s)
            for c in range(top, 0, -1):
                sh = le[c - 1] + e
                lo, hi = (le[c], sh) if le[c] < sh else (sh, le[c])
                nw = hi + np.log1p(np.exp(lo - hi)) if lo > -np.inf else hi
                p = np.exp(sh - nw)
                for q in range(k):
                    R[c, q] = (1 - p) * R[c, q] + p * (X[j, q] + R[c - 1, q])
                le[c] = nw
        ll -= le[s]
        for q in range(k):
            g[q] -= R[s, q]
    return ll, g


def _prep(X, y, learner):
    X = np.asarray(X, float)
    if X.ndim == 1:
        X = X[:, None]
    y = np.asarray(y, np.int64)
    keep = S._informative(learner, y)
    X, y, learner = X[keep], y[keep], learner[keep]
    o = np.argsort(learner, kind="stable")
    X, y, learner = np.ascontiguousarray(X[o]), y[o], learner[o]
    _, starts, counts = np.unique(learner, return_index=True, return_counts=True)
    return X, y, starts.astype(np.int64), counts.astype(np.int64)


def clogit(X, y, learner, info=True):
    """The parent's clogit with the numba likelihood (same optimiser, start, tolerances and observed information)."""
    X, y, st, ct = _prep(X, y, learner)
    k = X.shape[1]
    if len(y) == 0:
        return np.full(k, np.nan), np.full(k, np.nan), np.nan

    def f(b):
        ll, g = _cll(b, X, y, st, ct)
        return -ll, -g
    r = S.minimize(f, np.zeros(k), jac=True, method="BFGS", options={"gtol": 1e-7, "maxiter": 200})
    if not info:
        return r.x, np.full(k, np.nan), -r.fun
    try:
        se = np.sqrt(np.diag(np.linalg.inv(S._hess(f, r.x))))
    except np.linalg.LinAlgError:
        se = np.full(k, np.nan)
    return r.x, se, -r.fun


def _fit_cov(X, y, learner):
    X, y, st, ct = _prep(X, y, learner)

    def f(b):
        ll, g = _cll(b, X, y, st, ct)
        return -ll, -g
    r = S.minimize(f, np.zeros(X.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-7, "maxiter": 200})
    try:
        return r.x, np.linalg.inv(S._hess(f, r.x))
    except np.linalg.LinAlgError:
        return r.x, np.full((X.shape[1],) * 2, np.nan)


@njit(cache=True)
def _features(learner, ks, size, mem, kind, rep_idx, y, K, C, rcap):
    n = len(learner)
    x = np.full(n, np.nan)
    ex = np.zeros(n)
    nk1 = np.zeros(n)
    qual = np.zeros(n, np.bool_)
    s1 = np.zeros(K)
    c1 = np.zeros(K)
    na = np.zeros(K)
    fp = np.zeros(C, np.bool_)
    cur = -1
    for r in range(n):
        if learner[r] != cur:
            cur = learner[r]
            s1[:] = 0.0
            c1[:] = 0.0
            na[:] = 0.0
            fp[:] = False
        s = ks[r]
        if size[s] == 1:
            k = mem[s, 0]
            nk1[r] = np.log1p(na[k])
            s1[k] += y[r]
            c1[k] += 1.0
            na[k] += 1.0
            continue
        allp = True
        for j in range(size[s]):
            if c1[mem[s, j]] < 1:
                allp = False
        if allp:
            q = 1.0
            e = 0.0
            for j in range(size[s]):
                k = mem[s, j]
                q *= (s1[k] + 1) / (c1[k] + 2)
                e += np.log1p(na[k])
            x[r] = np.log(q / (1 - q))
            ex[r] = e
            qual[r] = kind[r] == 1 or (kind[r] == 3 and fp[s] and rep_idx[r] <= rcap)
        if kind[r] == 1 or kind[r] == 2:
            fp[s] = kind[r] == 1
        for j in range(size[s]):
            na[mem[s, j]] += 1.0
    return x, ex, nk1, qual


def statistics(lay, der, y, rcap=R_CAP):
    learner, ks, size, mem = lay
    keep = der["keep"]
    L, KS, kind, d = learner[keep], ks[keep], der["kind"][keep], der["d"][keep]
    x, ex, nk1, qual = _features(L, KS, size, mem, kind, der["rep_idx"][keep], y.astype(np.float64), der["K"],
                                 der["C"], rcap)
    y = y.astype(int)
    dd = d / 24.0
    out = {}
    pr = (kind == 1) & np.isfinite(x)
    b, se, _ = clogit(np.c_[x[pr], ex[pr]], y[pr], L[pr])
    out.update(S1=b[0], S1_LO=b[0] - Z * se[0], S1_HI=b[0] + Z * se[0], n_probes=int(pr.sum()))
    sq = qual & np.isfinite(x)
    X2 = np.c_[x[sq], ex[sq], (kind[sq] == 1).astype(float)]
    b2, se2, _ = clogit(X2, y[sq], L[sq])
    out.update(S2=b2[2], S2_LO=b2[2] - Z * se2[2], S2_HI=b2[2] + Z * se2[2], S2_bx=b2[0], n_qual=int(sq.sum()))
    base = np.c_[x[pr], ex[pr], x[pr] * dd[pr]]
    _, _, ll0 = clogit(base, y[pr], L[pr], info=False)
    best = (-np.inf, None)
    for nn in N_GRID:
        st = (d[pr] >= nn).astype(float)
        if st.sum() < 5 or (1 - st).sum() < 5:
            continue
        _, _, ll3 = clogit(np.c_[base, x[pr] * st, st], y[pr], L[pr], info=False)
        if ll3 > best[0]:
            best = (ll3, nn)
    if best[1] is None:
        out.update(LR3=0.0, n_hat=None, POST=np.nan, PRE=np.nan, JUMP=np.nan, JUMP_LO=np.nan, CONT=np.nan)
    else:
        ll3, nn = best
        st = (d[pr] >= nn).astype(float)
        bb, cov = _fit_cov(np.c_[base, x[pr] * st, st], y[pr], L[pr])
        w_post = np.array([1, 0, dd[pr][st == 1].mean(), 1, 0])
        w_pre = np.array([1, 0, dd[pr][st == 0].mean(), 0, 0])
        post, vpost = float(w_post @ bb), float(w_post @ cov @ w_post)
        out.update(LR3=float(2 * (ll3 - ll0)), n_hat=int(nn), POST=post, POST_LO=post - Z * np.sqrt(max(vpost, 0)),
                   PRE=float(w_pre @ bb), JUMP=float(bb[3]), JUMP_LO=float(bb[3] - Z * np.sqrt(max(cov[3, 3], 0))))
        # CONT enters the verdict only when LR3 and JUMP already point to a switch, so it is fitted only then (3.8
        # million single answers; the verdict is the same as fitting it always)
        if out["LR3"] >= LR_CRIT and out["JUMP"] > 0:
            sg = kind == 0
            X4 = np.c_[nk1[sg], dd[sg], (d[sg] >= nn).astype(float)]
            b4, se4 = S.fe_logit(X4, y[sg], L[sg])
            out.update(CONT=float(b4[2]), CONT_SE=float(se4[2]))
        else:
            out.update(CONT=None, CONT_SE=None)
    out["verdict"] = verdict(out)
    return {k: (float(v) if isinstance(v, (np.floating,)) else v) for k, v in out.items()}


def verdict(s):
    def ok(v):
        return v is not None and np.isfinite(v)
    if ok(s.get("LR3")) and s["LR3"] >= LR_CRIT and ok(s.get("JUMP")) and s["JUMP"] > 0 \
            and ok(s.get("CONT")) and abs(s["CONT"]) <= CONT_MAX:
        return f"SWITCHES AT n = {s['n_hat']}"
    if ok(s["S2_LO"]) and s["S2_LO"] > -GAP_MAX and ok(s["S1"]) and s["S1"] > 0:
        return "COMPOSES"
    if ok(s["S2_HI"]) and s["S2_HI"] < -GAP_MAX and ok(s["S1_HI"]) and s["S1_HI"] < SLOPE_MAX:
        return "ASSOCIATES"
    return "NOT SEPARATED"


def correct(setting, s):
    v = s["verdict"]
    if setting == "W7":
        return not (v == "COMPOSES" or v.startswith("SWITCHES"))
    if setting == "W8":
        return v != "ASSOCIATES"
    exp = EXPECT[setting]
    if exp != "SWITCHES":
        return v == exp
    ns = SETTINGS[setting][1]
    return v.startswith("SWITCHES") and s["n_hat"] is not None and abs(s["n_hat"] - ns) <= .25 * ns


# ------------------------------------------------------------------------------------------------ amendment 1 (A)
# Amendment 1 (registered before any fresh seed and before any outcome; docstring AMENDMENT 1): the composition reading
# takes each component's state at the moment of the first attempt from a learner model, and reads first attempts only.
GAP_A = 0.40         # spent plants: W2 S2A_LO >= .17, W8 >= -.20; associative S2A_HI <= -1.38 (W7), core <= -1.45
SLOPE_A = 0.60       # spent plants: core associative S1A_HI <= .33; composer S1A_LO >= .92 (W7 up to 1.03: allowed)
LR_A = 150.0         # spent plants: non-switch LR3A <= 69.8 (W7); switch worlds >= 256
RIDGE = 0.1          # L2 on the AFM's learner and KC effects (prior sd about 3 logits); keeps an all-correct KC finite


@njit(cache=True)
def _afm_feats(learner, ks, size, mem, kind, K):
    """For each row: f = log(1 + earlier answers carrying k) of its skill (singles), and for probes, of each part
    (padded -1 where the set is smaller). Every answer carrying k counts, single or combined: combination attempts teach
    (map row D1)."""
    n = len(learner)
    W = mem.shape[1]
    fs = np.zeros(n)
    fp = np.full((n, W), -1.0)
    na = np.zeros(K)
    cur = -1
    for r in range(n):
        if learner[r] != cur:
            cur = learner[r]
            na[:] = 0.0
        s = ks[r]
        if size[s] == 1:
            fs[r] = np.log1p(na[mem[s, 0]])
        elif kind[r] == 1:
            for j in range(size[s]):
                fp[r, j] = np.log1p(na[mem[s, j]])
        for j in range(size[s]):
            na[mem[s, j]] += 1.0
    return fs, fp


def fit_afm(li, k, f, y, G, K, iters=40):
    """The learner model: logit P(correct on a single-skill answer) = alpha_i + beta_k + gamma log(1 + n_k), n_k all
    earlier answers carrying k; block Newton with ridge RIDGE on alpha and beta. Fitted on single-skill answers only."""
    a, b, g = np.zeros(G), np.zeros(K), 0.0
    for _ in range(iters):
        for blk in range(3):
            eta = a[li] + b[k] + g * f
            p = 1 / (1 + np.exp(-eta))
            w = p * (1 - p)
            r = y - p
            if blk == 0:
                a += (np.bincount(li, r, G) - RIDGE * a) / (np.bincount(li, w, G) + RIDGE)
            elif blk == 1:
                b += (np.bincount(k, r, K) - RIDGE * b) / (np.bincount(k, w, K) + RIDGE)
            else:
                g += float((r * f).sum() / max((w * f * f).sum(), 1e-12))
    return a, b, g


def statistics_amended(lay, der, y):
    """Amendment 1's reading, first attempts only (probes): x_m = logit(prod_k p_k(t)), p_k(t) the learner model's
    state for part k at the first attempt.
      S1A  composition slope: conditional logit with learner fixed effects, y ~ b x_m, on probes.
      S2A  probe deficit against the composed prediction: y ~ offset(x_m) + c on probes (no repeats; the learner's
           level is in x_m through alpha_i), Wald interval with learner-clustered variance.
      S3A  onset: y ~ b0 x_m + r x_m d/24 + b1 x_m [d >= n] + c [d >= n] against the smooth model, n over N_GRID,
           conditional logit; JUMP_A = b1; CONT_A as the registered CONT (single answers), fitted when it can decide.
    The verdict rule is the registered one on these statistics with constants GAP_A, SLOPE_A, LR_A, CONT_MAX."""
    learner, ks, size, mem = lay
    keep = der["keep"]
    L, KS, kind, d = learner[keep], ks[keep], der["kind"][keep], der["d"][keep]
    fs, fp = _afm_feats(L, KS, size, mem, kind, der["K"])
    y = np.asarray(y, float)
    uL, li = np.unique(L, return_inverse=True)
    sg = kind == 0
    kk = mem[KS[sg], 0]
    a, b, g = fit_afm(li[sg], kk, fs[sg], y[sg], len(uL), der["K"])
    pr = kind == 1
    idx = np.flatnonzero(pr)
    lq = np.zeros(len(idx))
    for j in range(mem.shape[1]):
        m = mem[KS[idx], j]
        ok = m >= 0
        eta = a[li[idx]] + b[np.maximum(m, 0)] + g * fp[idx, j]
        lq += np.where(ok, -np.log1p(np.exp(-eta)), 0.0)
    q = np.clip(np.exp(lq), 1e-9, 1 - 1e-9)
    xm = np.log(q / (1 - q))
    yp = y[pr].astype(int)
    Lp = L[pr]
    out = {"AFM_gamma": float(g), "n_probes_A": int(pr.sum())}
    b1, se1, _ = clogit(xm[:, None], yp, Lp)
    out.update(S1A=float(b1[0]), S1A_LO=float(b1[0] - Z * se1[0]), S1A_HI=float(b1[0] + Z * se1[0]))
    c = 0.0
    for _ in range(50):
        pp = 1 / (1 + np.exp(-(xm + c)))
        dc = (yp - pp).sum() / (pp * (1 - pp)).sum()
        c += dc
        if abs(dc) < 1e-10:
            break
    pp = 1 / (1 + np.exp(-(xm + c)))
    info = (pp * (1 - pp)).sum()
    sc = np.bincount(np.unique(Lp, return_inverse=True)[1], yp - pp)
    se = float(np.sqrt((sc ** 2).sum()) / info)
    out.update(S2A=float(c), S2A_LO=float(c - Z * se), S2A_HI=float(c + Z * se))
    dd = d[pr] / 24.0
    base = np.c_[xm, xm * dd]
    _, _, ll0 = clogit(base, yp, Lp, info=False)
    best = (-np.inf, None)
    for nn in N_GRID:
        st = (d[pr] >= nn).astype(float)
        if st.sum() < 5 or (1 - st).sum() < 5:
            continue
        _, _, ll3 = clogit(np.c_[base, xm * st, st], yp, Lp, info=False)
        if ll3 > best[0]:
            best = (ll3, nn)
    out.update(LR3A=0.0, n_hatA=None, JUMP_A=None, CONT_A=None)
    if best[1] is not None:
        ll3, nn = best
        st = (d[pr] >= nn).astype(float)
        bb, _, _ = clogit(np.c_[base, xm * st, st], yp, Lp, info=False)
        out.update(LR3A=float(2 * (ll3 - ll0)), n_hatA=int(nn), JUMP_A=float(bb[2]))
        if out["LR3A"] >= LR_A and out["JUMP_A"] > 0:
            x, ex, nk1, qual = _features(L, KS, size, mem, kind, der["rep_idx"][keep], y, der["K"], der["C"], R_CAP)
            X4 = np.c_[nk1[sg], d[sg] / 24.0, (d[sg] >= nn).astype(float)]
            b4, _ = S.fe_logit(X4, y[sg].astype(int), L[sg])
            out["CONT_A"] = float(b4[2])
    out["verdict_A"] = verdict_amended(out)
    return out


def verdict_amended(s):
    def ok(v):
        return v is not None and np.isfinite(v)
    if ok(s.get("LR3A")) and s["LR3A"] >= LR_A and ok(s.get("JUMP_A")) and s["JUMP_A"] > 0 \
            and ok(s.get("CONT_A")) and abs(s["CONT_A"]) <= CONT_MAX:
        return f"SWITCHES AT n = {s['n_hatA']}"
    if ok(s["S2A_LO"]) and s["S2A_LO"] > -GAP_A and ok(s["S1A"]) and s["S1A"] > 0:
        return "COMPOSES"
    if ok(s["S2A_HI"]) and s["S2A_HI"] < -GAP_A and ok(s["S1A_HI"]) and s["S1A_HI"] < SLOPE_A:
        return "ASSOCIATES"
    return "NOT SEPARATED"


def correct_amended(setting, s):
    return correct(setting, {"verdict": s["verdict_A"], "n_hat": s.get("n_hatA")})


def ls_commit():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=LS, capture_output=True, text=True).stdout.strip()


def run_set(seeds, outdir, settings, lay=None, der=None):
    lay = lay or load_layout()
    der = der or derive(*lay)
    commit = ls_commit()
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for setting in settings:
        for seed in seeds:
            fp = outdir / f"{setting}-s{seed}.json"
            if fp.exists():
                rows.append(json.loads(fp.read_text()))
                continue
            t0 = time.time()
            y = simulate(lay, der, setting, seed)
            s = statistics(lay, der, y)
            s.update(statistics_amended(lay, der, y))
            s.update(setting=setting, seed=seed, learnersim=commit, correct=bool(correct(setting, s)),
                     correct_A=bool(correct_amended(setting, s)), seconds=round(time.time() - t0, 1))
            fp.write_text(json.dumps(s, indent=1, default=float))
            rows.append(s)
    return rows


def read_corpus():
    lay = load_layout()
    der = derive(*lay)
    y = np.load(STORE / "y.npy").astype(np.int64)
    assert len(y) == len(lay[0])
    s = statistics(lay, der, y[der["keep"]])
    s.update(statistics_amended(lay, der, y[der["keep"]]))
    return s


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--floor", action="store_true")
    ap.add_argument("--rerun", action="store_true")
    ap.add_argument("--settings")
    ap.add_argument("--read", action="store_true")
    a = ap.parse_args()
    sets = a.settings.split(",") if a.settings else list(SETTINGS)
    if a.dev:
        rows = run_set(DEV_SEEDS, STORE / "dev-a1", sets)
        print(json.dumps({"done": len(rows)}))
    elif a.floor:
        seeds = RERUN_SEEDS if a.rerun else FLOOR_SEEDS
        rows = run_set(seeds, HERE / "out" / ("floor-rerun" if a.rerun else "floor"), sets)
        print(json.dumps({"done": len(rows)}))
    elif a.read:
        s = read_corpus()
        print(json.dumps(s, indent=1, default=float))
