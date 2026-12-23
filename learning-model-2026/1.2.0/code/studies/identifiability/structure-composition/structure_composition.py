"""
STRUCTURE-COMPOSITION (QUEUE (h8d), "same examples, different structure"; design in
studies/simulation/whole-model/search/RESTRUCTURING-METHODS-REVIEW.md section 6). REGISTRATION: this docstring is the
registration; it was committed with out/feasibility.json and out/formal-screen-*.json before any fresh floor seed was
drawn. Nothing here reads a real corpus: the corpus arm is decided by the floor and the layout counts
(search/out/h8d-combination-counts.json, search/out/h8d-bridge0809-halfA-counts.json) and needs its own registration.

QUESTION. Two learners who met the same examples can differ in structure: one learned each combination of skills as an
item (associative), the other composes combinations from their parts (composable). On the combinations they practised
they can answer alike; on combinations they never met they cannot. Can a population of learners' answers on unseen
combinations (Lake & Baroni 2018's systematic split: every part practised alone before, the combination never) tell
the two structures apart, and tell a switch from one to the other (and when) from mimics that are not a change of
structure, at a corpus's size and with m unseen combinations per learner? And which m is enough?

LATENT TARGET: each world's structure state for the skill family (associative, composable, or a switch at n*
distinct combinations met). Identifiability screen version 2 (reg.identifiability), with the same-law pair W1/W2.

THE WORLDS (LearnerSim `model/composability.py`, `simulate`; the module is off by default and LearnerSim PR #545 adds
it to `dev`; the floor records the LearnerSim commit it ran). One layout: 8 skills practised alone, 3 met only inside
combinations, pairs as combinations; per learner 60 single-skill answers, 40 answers on combinations met before, a
uniform 4-20 first encounters of combinations carrying a combination-only skill, and m unseen combinations (probes);
guess .10, slip .05; component mastery logit g + b_k - d_k + rate log(1 + practice on k).
  W1   associative, matched: z = 0; a practised combination answers at the AND gate's value, so W1 and W2 are identical
       on every answer to a practised combination (the same-law pair, by construction).
  W1t  associative, traced: z = 0; each combination learned by practice as an item.
  W2   compose-only: z = 1 (the switch off).
  W3   switch at a count: traced until n* distinct combinations met, then composable; n* in {4, 8, 16} (W3-4, W3-8,
       W3-16).
  W4   learning-rate change (traced; every rate doubles at a learner-specific answer).
  W5   general factor (traced; the general factor's SD tripled, so unseen accuracy tracks ability across learners).
  W6   rising discrimination (traced; every logit scaled by 1 + (answers so far / answers in all)).
N = 500 learners a world (the order of the population arms counted: Bridge 2008-09 half A traced skills has 481
learners with 8+ unseen combinations and 937 with 4+; Algebra 2006-07 300 with 8+).

THE STATISTICS. Component mastery estimate at an answer: p_k = (s_k + 1) / (n_k + 2) over the learner's earlier
single-skill answers on k (never combinations); x = logit(p_a p_b). Exposure EXP = log(1 + earlier answers carrying a)
+ log(1 + earlier answers carrying b), single or combined: practising a combination trains its parts in every world,
which single answers do not see. All fits are conditional logistic regressions with learner fixed effects (the
conditional likelihood given each learner's total correct, which removes the general factor: W5), Wald 95% intervals
from the observed information.
  S1 composition slope: on probes (unseen combinations, first encounter), y ~ b1 x + e EXP. Composer: b1 > 0;
     associative and W5: b1 near 0.
  S2 seen-unseen gap: on every answer to a combination both of whose parts were practised alone before (probes and
     repeats of such combinations), y ~ bx x + e EXP + b2 [unseen]. Composer: b2 near 0; associative: b2 < 0.
  S3 onset: on probes, the full model y ~ b0 x + e EXP + r x d/24 + b1 x [d >= n] + c [d >= n] against the smooth
     model without the two step terms (a composition slope drifting linearly in d, which measurement error in x
     produces in W2), d the distinct combinations met before the answer, n profiled over 2..24; LR3 = 2 (max over n of
     the full log likelihood - the smooth one); n_hat its argmax; POST = the slope after n_hat at the post-switch
     probes' mean d, with its interval; CONT = the step at n_hat in single-skill answers (y ~ log(1 + earlier answers
     on the skill) + d/24 + s [d >= n_hat], learner intercepts, unconditional: the sequences are long): a switch of
     structure leaves single answers continuous, W4 and W6 change them too.
AMENDED BEFORE ANY FRESH SEED (18 Dec, from the first development plants on spent seeds 9001-9010, kept in the
scratchpad, not committed): without EXP, S2 read W2 at -.18 to -.46 (repeats' parts had more practice than single
answers show), and without the smooth term S3 read spurious changes in W2 (LR up to 35). Both terms were added.

VERDICTS (a world's reading at m; the first that applies):
  SWITCHES AT n = k:  LR3 >= LR_CRIT and JUMP > 0 and |CONT| <= CONT_MAX (JUMP = b1, the composition slope's rise
                      at n_hat; its sign, not its interval: the interval's lower end was above zero in only 3-7 of 10
                      switch plants at m = 8, while LR3 already carries the evidence of a change, so JUMP is the
                      direction check).
  Fixed from the development plants (spent seeds 9001-9010, m 2, 4, 8; out/plants.json): LR_CRIT 30 (the largest LR3
  of any non-switch world in 270 plants was 19.3, W6 at m = 8; the smallest of a switch world at m >= 4 was 23.6 and
  at m = 8 70.5); GAP_MAX .40 (W2's S2_LO no lower than -.37; W1t's S2_HI no higher than -.55 at m = 8); SLOPE_MAX .60
  (associative S1_HI at most .24 at m = 8, .71 at m = 2); CONT_MAX .30 (switch worlds' CONT within +-.15). With these
  every world was right in 10 of 10 plants at m = 8; at m = 4 W3-4 7, W3-16 8, W5 8, W1t 9 of 10; at m = 2 most failed.
  So the floor is expected to pass at m = 8, not at 2 or 4.
  COMPOSES:           S2_LO > -GAP_MAX and S1 > 0 (no unseen deficit beyond the margin, and a composition slope of
                      the composer's sign).
  ASSOCIATES:         S2_HI < -GAP_MAX and S1_HI < SLOPE_MAX (an unseen deficit beyond the margin, and no clear
                      composition slope; COMPOSES and ASSOCIATES exclude each other through S2_LO <= S2_HI).
  NOT SEPARATED:      otherwise.
  The seen-only arm: "UNANSWERABLE: seen-item channel ties associative and compositional worlds" (declared; W1/W2 tie
  there by construction; the screen confirms it).
The constants are below (LR_CRIT, GAP_MAX, SLOPE_MAX, CONT_MAX), fixed from the development plants on spent seeds
(out/plants.json, seeds 9001-9010) before any fresh seed. The MIXED verdict of the review (composer share from a
two-class mixture, B5) is not registered here: it needs the mixture model, and is a deviation recorded in study.yaml.

FLOOR AND PASS RULES. Fresh seeds 20261218001-20261218040 for every world setting (W1, W1t, W2, W3-4, W3-8, W3-16, W4,
W5, W6) at each m in {2, 4, 8, 16, 24}. Each world must return its verdict (W1, W1t, W4, W5, W6: ASSOCIATES; W2:
COMPOSES; W3-n*: SWITCHES with n_hat within +-25% of n*, i.e. |n_hat - n*| <= .25 n*) in at least 36 of 40 seeds; W3's
n* recovery counts as part of its verdict (the review's separate 32-of-40 rule for n* is folded in, the stricter
form). The registered m is the smallest m in the grid at which every world passes; the grid is run in increasing m
and stops at the first m that passes (a larger m cannot change which m is smallest). PRECOMMITTED RERUN (David, 10 Dec
2026 rule), used at most once in the whole grid: if at some m exactly one world fails and it has 34 or 35 of 40 right,
that m is run once more for every world on fresh seeds 20261218101-20261218140, and it passes if every world is wrong
in at most 8 of the 80 seeds over both draws. No other rerun. ABANDON (kept from the QUEUE): if W3 ties W4 on every
registered channel at study size (the screen), the switch is not identifiable from these records and no corpus arm
reads SWITCHES. OUTCOME FOR THE CORPUS ARM: if no m in the grid passes, every corpus arm is "UNANSWERABLE: too few
unseen combinations per learner"; if a passing m exceeds what a corpus holds for N = 500 learners, that corpus is
UNANSWERABLE at the registered m (positivity), stated before any outcome of it is read.

CONTROLS. Direction: every verdict condition is signed (S1 > 0, S2 < 0, JUMP > 0). The general-factor mimic (W5) and
the two learning-curve mimics (W4, W6) are the controls for S1 and S3; W1 against W2 is the same-law control for the
seen channel. The floor's statistics are computed from the log alone: the truth columns (p, z) are never read by the
statistics (checked by `assert_blind`).

DIRECTION: S1 positive for composers; S2 negative for associative learners; JUMP positive at a switch.
Long job: each world-seed is written to out/floor/<m>/<world>-s<seed>.json and skipped on relaunch; the run is pushed by
shared/checkpoint_push.py (label h8d-floor).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from paths import scratch_root  # noqa: E402

LS = Path(os.environ.get("LEARNERSIM_MODEL", str(scratch_root() / "ls-h8d" / "model")))
N = 500
M_GRID = (2, 4, 8, 16, 24)
SETTINGS = {"W1": ("W1", 8), "W1t": ("W1t", 8), "W2": ("W2", 8), "W3-4": ("W3", 4), "W3-8": ("W3", 8),
            "W3-16": ("W3", 16), "W4": ("W4", 8), "W5": ("W5", 8), "W6": ("W6", 8)}
EXPECT = {"W1": "ASSOCIATES", "W1t": "ASSOCIATES", "W2": "COMPOSES", "W3-4": "SWITCHES", "W3-8": "SWITCHES",
          "W3-16": "SWITCHES", "W4": "ASSOCIATES", "W5": "ASSOCIATES", "W6": "ASSOCIATES"}
FLOOR_SEEDS = list(range(20261218001, 20261218041))
RERUN_SEEDS = list(range(20261218101, 20261218141))
DEV_SEEDS = list(range(9001, 9011))
N_GRID = list(range(2, 25))
Z = 1.959963984540054

# verdict constants, fixed from the development plants on spent seeds 9001-9010 (out/plants.json) before any fresh seed
LR_CRIT = 30.0       # S3: profile LR over 23 change points
GAP_MAX = 0.40       # COMPOSES: the unseen deficit's lower end above -.40 logits
SLOPE_MAX = 0.60     # ASSOCIATES: the composition slope's upper end below .60
CONT_MAX = 0.30      # SWITCHES: the single-skill step at n_hat within +-.30 logits


def load_ls():
    sys.path.insert(0, str(LS))
    import composability as C  # noqa: E402
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=LS, capture_output=True, text=True).stdout.strip()
    return C, commit


# ------------------------------------------------------------------------------------------------ conditional logit
def _groups(learner):
    """Padded (G, M) index of each learner's rows, and a mask."""
    u, inv, cnt = np.unique(learner, return_inverse=True, return_counts=True)
    order = np.argsort(inv, kind="stable")
    M = int(cnt.max())
    G = len(u)
    idx = np.zeros((G, M), np.int64)
    mask = np.zeros((G, M), bool)
    starts = np.r_[0, np.cumsum(cnt)[:-1]]
    pos = np.arange(len(learner)) - np.repeat(starts, cnt)
    idx[inv[order], pos] = order
    mask[inv[order], pos] = True
    return idx, mask


def clogit_ll(beta, X, y, idx, mask, grad=False):
    """Conditional log likelihood: sum over learners of y.eta - log e_s(exp(eta)), s = the learner's total correct;
    e_s by the log-space elementary symmetric recursion. With grad, also its gradient: y.X - E[sum of X over the
    chosen | s], the expectation carried through the same recursion (R_j(s) = (1 - p) R_(j-1)(s) + p (X_j +
    R_(j-1)(s - 1)), p = e_(s-1) w_j / e_s after item j)."""
    eta = X @ beta
    E = np.where(mask, eta[idx], -np.inf)
    Y = np.where(mask, y[idx], 0)
    s = Y.sum(1)
    G, M = E.shape
    k = X.shape[1]
    S = int(s.max()) + 1  # e_c for c > max s is never read (column c needs only c and c - 1): truncate, exactly
    le = np.full((G, S), -np.inf)
    le[:, 0] = 0.0
    R = np.zeros((G, S, k)) if grad else None
    XP = np.where(mask[:, :, None], X[idx], 0.0) if grad else None
    for j in range(M):
        ej = E[:, j:j + 1]
        valid = np.isfinite(ej)
        shifted = np.concatenate([np.full((G, 1), -np.inf), le[:, :-1] + ej], 1)
        new = np.logaddexp(le, shifted)
        if grad:
            with np.errstate(invalid="ignore"):
                p = np.where(np.isfinite(new), np.exp(shifted - new), 0.0)
            Rs = np.concatenate([np.zeros((G, 1, k)), R[:, :-1, :]], 1)
            Rn = (1 - p)[:, :, None] * R + p[:, :, None] * (XP[:, j:j + 1, :] + Rs)
            R = np.where(valid[:, :, None], Rn, R)
        le = np.where(valid, new, le)
    gi = np.arange(G)
    ll = float((np.where(mask, eta[idx], 0) * Y).sum() - le[gi, s].sum())
    if not grad:
        return ll
    g = (XP * Y[:, :, None]).sum((0, 1)) - R[gi, s, :].sum(0)
    return ll, g


def clogit(X, y, learner, info=True):
    """Fit; returns (beta, se, ll) (se NaN when info is False: the profile needs only the likelihood). Learners whose
    answers are all right or all wrong carry no information and are dropped (their conditional likelihood is 1)."""
    X = np.asarray(X, float)
    if X.ndim == 1:
        X = X[:, None]
    y = np.asarray(y, int)
    keep = _informative(learner, y)
    X, y, learner = X[keep], y[keep], learner[keep]
    k = X.shape[1]
    if len(y) == 0:
        return np.full(k, np.nan), np.full(k, np.nan), np.nan
    idx, mask = _groups(learner)

    def f(b):
        ll, g = clogit_ll(b, X, y, idx, mask, grad=True)
        return -ll, -g
    r = minimize(f, np.zeros(k), jac=True, method="BFGS", options={"gtol": 1e-7, "maxiter": 200})
    b = r.x
    if not info:
        return b, np.full(k, np.nan), -r.fun
    H = _hess(f, b)
    try:
        se = np.sqrt(np.diag(np.linalg.inv(H)))
    except np.linalg.LinAlgError:
        se = np.full(k, np.nan)
    return b, se, -r.fun


def fe_logit(X, y, learner, iters=25):
    """Logistic regression with a free intercept per learner (unconditional fixed effects), by Newton with the
    Schur complement of the intercepts' diagonal block. Used for CONT, whose single-skill sequences are long (60-80
    answers a learner), where the conditional fit is slow and the incidental-parameter bias is O(1 / answers).
    Returns (beta, se)."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    keep = _informative(learner, y)
    X, y = X[keep], y[keep]
    inv = np.unique(learner[keep], return_inverse=True)[1]
    G, k = inv.max() + 1, X.shape[1]
    al, be = np.zeros(G), np.zeros(k)
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(al[inv] + X @ be)))
        w = p * (1 - p)
        r = y - p
        ga = np.bincount(inv, weights=r, minlength=G)
        gb = X.T @ r
        haa = np.bincount(inv, weights=w, minlength=G)
        hab = np.stack([np.bincount(inv, weights=w * X[:, j], minlength=G) for j in range(k)], 1)
        hbb = (X * w[:, None]).T @ X
        Sm = hbb - hab.T @ (hab / haa[:, None])
        db = np.linalg.solve(Sm, gb - hab.T @ (ga / haa))
        da = (ga - hab @ db) / haa
        al, be = al + da, be + db
        if np.abs(db).max() < 1e-9 and np.abs(da).max() < 1e-7:
            break
    return be, np.sqrt(np.diag(np.linalg.inv(Sm)))


def _hess(f, b, h=1e-5):
    """Observed information: central differences of the analytic gradient, symmetrised."""
    k = len(b)
    H = np.zeros((k, k))
    for i in range(k):
        e = np.eye(k)[i] * h
        H[:, i] = (f(b + e)[1] - f(b - e)[1]) / (2 * h)
    return (H + H.T) / 2


# ------------------------------------------------------------------------------------------------ the statistics
BLIND = ("learner", "t", "kind", "skill_a", "skill_b", "combo", "n_met_before", "y")


def assert_blind(log):
    """The statistics see only the observable columns."""
    return {k: log[k] for k in BLIND}


def features(log):
    """Per answer: x (combinations: logit of the product of the parts' single-answer accuracies, Beta(1, 1)), the
    exposure EXP (log(1 + all earlier answers carrying part a) + the same for b: combination practice trains the parts
    in every world, and single answers alone do not see it), a single answer's own exposure log(1 + all earlier
    answers carrying its skill), and the qualifying flag."""
    L, kind, sa, sb, y = log["learner"], log["kind"], log["skill_a"], log["skill_b"], log["y"].astype(int)
    n = len(L)
    K = int(max(sa.max(), sb.max())) + 1
    x = np.full(n, np.nan)
    ex = np.zeros(n)
    nk1 = np.zeros(n)
    qual = np.zeros(n, bool)
    first_of = {}
    s = np.zeros(K)
    c = np.zeros(K)
    na = np.zeros(K)
    cur = None
    for r in range(n):
        if L[r] != cur:
            cur = L[r]
            s[:] = 0
            c[:] = 0
            na[:] = 0
            first_of = {}
        a = sa[r]
        if kind[r] == 0:
            nk1[r] = np.log1p(na[a])
            s[a] += y[r]
            c[a] += 1
            na[a] += 1
            continue
        b = sb[r]
        if c[a] >= 1 and c[b] >= 1:
            pa, pb = (s[a] + 1) / (c[a] + 2), (s[b] + 1) / (c[b] + 2)
            q = pa * pb
            x[r] = np.log(q / (1 - q))
            ex[r] = np.log1p(na[a]) + np.log1p(na[b])
            qual[r] = kind[r] == 1 or first_of.get(log["combo"][r], False)
        if kind[r] in (1, 2):
            first_of[log["combo"][r]] = kind[r] == 1
        na[a] += 1
        na[b] += 1
    return x, ex, nk1, qual


def statistics(log):
    log = assert_blind(log)
    x, ex, nk1, qual = features(log)
    L, kind, y, d = log["learner"], log["kind"], log["y"].astype(int), log["n_met_before"]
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
        out.update(LR3=0.0, n_hat=None, POST=np.nan, POST_LO=np.nan, PRE=np.nan, JUMP=np.nan, JUMP_LO=np.nan,
                   CONT=np.nan)
    else:
        ll3, nn = best
        st = (d[pr] >= nn).astype(float)
        bb, cov = _fit_cov(np.c_[base, x[pr] * st, st], y[pr], L[pr])
        # the composition slope after the switch at the post-switch probes' mean d, and before it at theirs
        w_post = np.array([1, 0, dd[pr][st == 1].mean(), 1, 0])
        w_pre = np.array([1, 0, dd[pr][st == 0].mean(), 0, 0])
        post, vpost = float(w_post @ bb), float(w_post @ cov @ w_post)
        out.update(LR3=float(2 * (ll3 - ll0)), n_hat=int(nn), POST=post, POST_LO=post - Z * np.sqrt(max(vpost, 0)),
                   PRE=float(w_pre @ bb), JUMP=float(bb[3]), JUMP_LO=float(bb[3] - Z * np.sqrt(max(cov[3, 3], 0))))
        sg = kind == 0
        X4 = np.c_[nk1[sg], dd[sg], (d[sg] >= nn).astype(float)]
        b4, se4 = fe_logit(X4, y[sg], L[sg])
        out.update(CONT=float(b4[2]), CONT_SE=float(se4[2]))
    out["verdict"] = verdict(out)
    return {k: (float(v) if isinstance(v, (np.floating,)) else v) for k, v in out.items()}


def _informative(L, y):
    u, inv = np.unique(L, return_inverse=True)
    tot, cnt = np.bincount(inv, weights=y), np.bincount(inv)
    return ((tot > 0) & (tot < cnt))[inv]


def _fit_cov(X, y, L):
    keep = _informative(L, y)
    X, y, L = X[keep], y[keep], L[keep]
    idx, mask = _groups(L)

    def f(b):
        ll, g = clogit_ll(b, X, y, idx, mask, grad=True)
        return -ll, -g
    r = minimize(f, np.zeros(X.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-7, "maxiter": 200})
    try:
        return r.x, np.linalg.inv(_hess(f, r.x))
    except np.linalg.LinAlgError:
        return r.x, np.full((X.shape[1],) * 2, np.nan)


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
    exp = EXPECT[setting]
    v = s["verdict"]
    if exp != "SWITCHES":
        return v == exp
    ns = SETTINGS[setting][1]
    return v.startswith("SWITCHES") and s["n_hat"] is not None and abs(s["n_hat"] - ns) <= .25 * ns


def run_one(C, setting, m, seed, commit):
    world, ns = SETTINGS[setting]
    t0 = time.time()
    log = C.simulate(world, N, m, seed, n_star=ns)
    s = statistics(log)
    s.update(setting=setting, world=world, n_star=ns, m=m, seed=seed, N=N, learnersim=commit,
             correct=bool(correct(setting, s)), blind=True, seconds=round(time.time() - t0, 2))
    return s


# ------------------------------------------------------------------------------------------------ channels for the screen
def channels(log):
    """Per learner: seen channel (accuracy on repeats of combinations practised before; accuracy on singles) and unseen
    channel (accuracy on probes; probes minus the learner's seen-repeat accuracy)."""
    L, kind, y = log["learner"], log["kind"], log["y"].astype(float)
    u = np.unique(L)
    def per(mask):
        tot = np.bincount(L[mask], weights=y[mask], minlength=u.max() + 1)[u]
        cnt = np.bincount(L[mask], minlength=u.max() + 1)[u]
        return np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan)
    rep, sing, probe = per(kind == 3), per(kind == 0), per(kind == 1)
    return {"seen": {"repeat_acc": rep, "single_acc": sing}, "unseen": {"probe_acc": probe, "probe_minus_repeat": probe - rep}}


def floor(m, seeds, outdir, settings=None):
    C, commit = load_ls()
    od = outdir / f"m{m}"
    od.mkdir(parents=True, exist_ok=True)
    rows = []
    for setting in settings or SETTINGS:
        for seed in seeds:
            fp = od / f"{setting}-s{seed}.json"
            if fp.exists():
                rows.append(json.loads(fp.read_text()))
                continue
            s = run_one(C, setting, m, seed, commit)
            fp.write_text(json.dumps(s, indent=1, default=float))
            rows.append(s)
    return rows


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", type=int, help="m")
    ap.add_argument("--rerun", action="store_true")
    ap.add_argument("--settings", help="comma-separated subset, to run world settings in parallel processes")
    a = ap.parse_args()
    if a.floor:
        seeds = RERUN_SEEDS if a.rerun else FLOOR_SEEDS
        rows = floor(a.floor, seeds, HERE / "out" / ("floor-rerun" if a.rerun else "floor"),
                     a.settings.split(",") if a.settings else None)
        print(json.dumps({"m": a.floor, "done": len(rows)}))
