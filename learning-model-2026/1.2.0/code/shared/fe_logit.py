"""
Logit with high-dimensional fixed effects: IRLS with exactly solved weighted projections (Gaure 2013; Stammann 2018;
conjugate gradient as in reghdfe), for 0/1 outcomes or shares (fractional logit). One copy for every study that reads
a forgetting rate within learner and item (forgetting-uneven's instrument_u, practice-spacing, misremembering and their follow-ups).

WHY IT IS HERE (13 Dec 2026, memory 1(b) follow-up 3). The fit lived in studies/models/forgetting-uneven/instrument_u.py
(kept there as fe_logit_v1) and its convergence rule failed twice on real outcomes while every planted world converged
in 5-11 iterations:
  - xes3g5m (practice-spacing): each IRLS step ran only 3 warm-started alternating-projection sweeps, so the fixed
    effects were never fully projected out and the deviance crept down by a relative 1e-6 to 2e-6 a step; the deviance
    rule (relative change < 1e-6) tripped the cap of 25 and met tolerance at step 36 with R unchanged to the third
    decimal.
  - duolingo (forgetting-uneven): the deviance ROSE at step 2 and then cycled with period two (1.61e6 / 1.66e6), with
    up to 4% of rows at the eta clip; the coefficients of the columns the item effect absorbs grew without bound. On
    Duolingo's two effects (49,669 learner x band cells against 14,889 lexemes) alternating projections converge slowly
    (a relative 2e-3 after 50 full sweeps), so 3 sweeps leave eta wrong by the projection error and IRLS, with no step
    control, overshoots into a cycle. One change at a time on the real design (studies/models/forgetting-uneven/
    out/fit-check.json, `ablation`): dropping the absorbed columns did not stop the cycle; fixing the weight floor did
    not; step-halving stopped it (deviance 1.4949e6, below every point of the cycle) but needed 105 halvings in 14
    steps while the absorbed columns' coefficients ran to 2e3, the mark of projections still unfinished.

THE RULE NOW (chosen by test; studies/models/forgetting-uneven/diag_fit.py and out/fit-check.json):
  1. Projections are solved to a relative residual of INNER_TOL at every IRLS step. With two fixed effects (every
     current caller) by conjugate gradient on the second effect's normal equations with the first eliminated, built
     as a sparse group-by-group matrix (52 iterations and 15 s to 1e-10 on Duolingo's 2.5M rows, against 2e-3 after
     50 alternating sweeps and 340 s); with three or more, alternating projections swept to convergence.
  2. Columns the fixed effects absorb are dropped once, on the first step: a column whose weighted residual norm after
     projection is under COLLIN_TOL of its raw norm carries nothing the fixed effects leave; its coefficient is 0 and
     its rows and columns of the group normal equations are zero (reghdfe and fixest do the same and report it).
  3. Step-halving (glm2, Marschner 2011): a step that raises the deviance, or makes it non-finite, is halved up to
     MAX_HALF times toward the previous linear predictor.
  4. Convergence needs BOTH the relative deviance change under TOL and the largest coefficient change under BETA_TOL.
     A fit that reaches MAXIT without both is reported unconverged (iters == MAXIT and last_info['converged'] False),
     so callers that compare iters with the cap keep working.
  5. The IRLS weight floor (W_MIN) sits below every weight the eta clip allows, so the working response always matches
     its weight (the old fit clipped eta at 15 and floored the weight at 1e-6, three times the true weight there). Not
     the cause of Duolingo's cycle (ablation), kept because it is the consistent choice.
  6. Separated fixed-effect groups are dropped before the fit, repeatedly until none is left (Correia, Guimaraes &
     Zylkin 2020; fixest): a group whose every outcome is 0, or every outcome is 1 (a share counts as 1 only at 1.0),
     has an estimate at infinity, carries no information about the coefficients, and drives its weights to zero, which
     made the projection ill-conditioned (CG at its 2000-iteration cap) and the deviance creep down without end on
     Duolingo, where 34% of learners recall every word at the reference gap. Their rows keep eta at +-ETA_CLIP and
     contribute nothing to XtX and Xty; last_info['separated_rows'] counts them.

INVARIANTS (tested in shared/test_fe_logit.py with Hypothesis):
  - with no fixed effect beyond a constant, the coefficients equal an ordinary logit MLE (score zero);
  - at convergence the score X_d' (y - mu) is zero in every kept column (first-order condition within FE);
  - a column equal to a fixed-effect indicator combination is dropped and its coefficient is 0;
  - relabelling the fixed-effect levels or permuting rows leaves the coefficients unchanged;
  - adding a constant to a column (absorbed by the FE) leaves every coefficient unchanged;
  - adding learners whose outcomes are all 1 or all 0 leaves every coefficient unchanged (rule 6);
  - a column the first effect absorbs does not stall the projection (rule 1's tolerance is floored at CG_FLOOR of the
    column's norm; added 13 Dec after it ran the CG to its cap on forgetting-duolingo's planted worlds);
  - a warm start worse than none is dropped column by column (added 14 Dec: on forgetting-duolingo's real read the
    previous step's coefficients left a residual about 950 times the right-hand side and stalled the CG; with the
    rule the fit converges in 13 steps, and refitted planted worlds are unchanged, forgetting-duolingo/out/
    refit-check.json).

RESULT (forgetting-uneven/out/fit-check.json): Duolingo's real outcome converges in 12 steps; on a share plant shaped
like it (planted R = 0, three seeds) the old fit hit its cap every time and twice reported a spurious rate whose interval
excluded 0, while this fit converged in 13-15 steps with every interval covering 0; where the old fit had converged
(three committed planted worlds) R agrees to within 6e-5.

Returns (beta, XtX, Xty, iters) as the old instrument_u.fe_logit did: per learner group, the weighted normal equations
at convergence (the bootstrap's one-step linearisation). Details of the last call are in `last_info`.
"""
from __future__ import annotations

import os
import time

import numpy as np

MAXIT = 50          # IRLS steps
TOL = 1e-8          # relative deviance change
BETA_TOL = 1e-6     # largest absolute coefficient change between steps
INNER_TOL = 1e-10   # two effects: CG relative residual; more effects: largest relative change of a column in a sweep
MAX_SWEEPS = 2000
COLLIN_TOL = 1e-6   # residual / raw weighted norm under which a column counts as absorbed by the fixed effects
MAX_HALF = 20
CG_FLOOR = 1e-3     # two effects: the CG tolerance is INNER_TOL x max(right-hand side norm, CG_FLOOR x column norm)
W_MIN = 1e-12       # IRLS weight floor, below every weight the eta clip allows (rule 5)
ETA_CLIP = 25.0     # with W_MIN below it the floor never binds: mu(1 - mu) >= 1.4e-11 here

last_info: dict = {}
VERBOSE = bool(os.environ.get("FE_LOGIT_VERBOSE"))


def _project(M, w, invs, cnts_w, raw_norm, inner_tol, max_sweeps):
    """Weighted alternating projections of the columns of M (in place) onto the complement of the fixed effects,
    swept until the largest relative change in a sweep is under inner_tol. Columns that have converged are not swept
    again (each column's projection is separate). Returns M and the sweeps used."""
    p1 = M.shape[1]
    active = np.arange(p1)
    sweeps = 0
    while len(active) and sweeps < max_sweeps:
        sweeps += 1
        change = np.zeros(len(active))
        for inv, cw in zip(invs, cnts_w):
            for k, j in enumerate(active):
                mean = np.bincount(inv, weights=w * M[:, j], minlength=len(cw)) / np.maximum(cw, 1e-300)
                upd = mean[inv]
                M[:, j] -= upd
                change[k] += float(np.sqrt(np.dot(w, upd * upd)))
        active = active[change / raw_norm[active] > inner_tol]
        if len(invs) == 1:
            break
    return M, sweeps, len(active)


def _means(inv, cw, w, M):
    """Weighted group means of every column of M (G x k)."""
    return np.stack([np.bincount(inv, weights=w * M[:, j], minlength=len(cw)) for j in range(M.shape[1])], 1) \
        / np.maximum(cw, 1e-300)[:, None]


def _project_cg(M, w, invs, cnts_w, raw_norm, inner_tol, max_iter, B0=None):
    """Two fixed effects: the weighted projection solved exactly enough by conjugate gradient on the second effect's
    normal equations with the first eliminated (the Schur complement S = D2'WD2 - D2'WD1 (D1'WD1)^-1 D1'WD2, built as a
    sparse group-by-group matrix, so each CG step costs the number of distinct (group 1, group 2) pairs, not the rows),
    Jacobi-preconditioned, all columns together. Alternating projections converge linearly at a rate set by how well the
    two effects are connected: on Duolingo (learner x band against lexeme) they stood at a relative 2e-3 after 50 sweeps,
    which is why 3 warm sweeps per IRLS step left eta wrong. Returns the projected M (in place), the CG iterations, the
    columns still above tolerance, and the second effect's coefficients (the warm start of the next IRLS step)."""
    import scipy.sparse as sps
    inv1, inv2 = invs
    c1, c2 = cnts_w
    n, k = M.shape
    rows = np.arange(n)
    D1w = sps.csr_matrix((w, (inv1, rows)), shape=(len(c1), n))      # D1' W
    D2w = sps.csr_matrix((w, (inv2, rows)), shape=(len(c2), n))      # D2' W
    D1 = sps.csr_matrix((np.ones(n), (rows, inv1)), shape=(n, len(c1)))
    C21 = (D2w @ D1).tocsr()                                          # D2' W D1
    C12 = C21.T.tocsr()
    i1 = 1.0 / np.maximum(c1, 1e-300)[:, None]

    def A(Bm):
        return c2[:, None] * Bm - C21 @ (i1 * (C12 @ Bm))
    s1 = D1w @ M
    rhs = D2w @ M - C21 @ (i1 * s1)
    Bm = np.zeros((len(c2), k)) if B0 is None else B0.copy()
    r = rhs - A(Bm)
    dinv = 1.0 / np.maximum(c2, 1e-300)[:, None]
    # a warm start worse than none is dropped, column by column: near a separated or weakly connected group the previous
    # step's coefficients can sit far out along a direction S barely constrains, leaving a residual hundreds of times
    # the right-hand side that CG then cannot reduce in 2000 iterations (Duolingo's real read, 14 Dec; out/fit-check.json)
    cold = np.sum(r * r * dinv, 0) > np.sum(rhs * rhs * dinv, 0)
    if cold.any():
        Bm[:, cold] = 0.0
        r[:, cold] = rhs[:, cold]
    zr = r * dinv
    p = zr.copy()
    rz = np.sum(r * zr, 0)
    # tolerance relative to the right-hand side, floored at CG_FLOOR of the column's own weighted norm: a column the
    # FIRST effect (nearly) absorbs has a right-hand side near 0 here, and a purely relative tolerance on it cannot be
    # met in floating point (2000 iterations a step on Duolingo's planted worlds;
    # test_near_absorbed_column_does_not_stall_projection). For every other column the right-hand side is the larger.
    scale = np.maximum(np.sqrt(np.sum(rhs * rhs * dinv, 0)), CG_FLOOR * raw_norm)
    it = 0
    hist = []
    act = np.sqrt(np.maximum(rz, 0)) > inner_tol * scale
    while act.any() and it < max_iter:
        it += 1
        Ap = A(p)
        alpha = np.where(act, rz / np.where(act, np.sum(p * Ap, 0), 1.0), 0.0)
        Bm += alpha * p
        r -= alpha * Ap
        zr = r * dinv
        rz_new = np.sum(r * zr, 0)
        beta = np.where(act, rz_new / np.where(act, rz, 1.0), 0.0)
        p = zr + beta * p
        rz = rz_new
        act = np.sqrt(np.maximum(rz, 0)) > inner_tol * scale
        if VERBOSE and it % 250 == 0:
            hist.append(float(np.max(np.sqrt(np.maximum(rz, 0)) / scale)))
    M -= Bm[inv2]
    a = i1 * (D1w @ M)
    M -= a[inv1]
    if VERBOSE and act.any():
        rel = np.sqrt(np.maximum(rz, 0)) / scale
        print(f"fe_logit cg cap: columns still active {np.flatnonzero(act).tolist()}, relative residual "
              f"{[float(f'{x:.2e}') for x in rel[act]]}, history {[float(f'{x:.2e}') for x in hist]}", flush=True)
    return M, it, int(act.sum()), Bm


def _unseparated(y, fes):
    """Rows outside every separated fixed-effect group (rule 6), found by repeated passes: dropping one effect's
    separated groups can separate another effect's."""
    live = np.ones(len(y), bool)
    while True:
        changed = False
        for fe in fes:
            inv = np.unique(fe[live], return_inverse=True)[1].ravel()
            yl = y[live]
            lo = np.bincount(inv, weights=(yl > 0).astype(float))
            hi = np.bincount(inv, weights=(yl < 1).astype(float))
            bad = (lo == 0) | (hi == 0)
            if bad.any():
                idx = np.flatnonzero(live)
                live[idx[bad[inv]]] = False
                changed = True
        if not changed or not live.any():
            return live


def _deviance(y, mu):
    mu = np.clip(mu, 1e-15, 1 - 1e-15)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0.0)
        b = np.where(y < 1, (1 - y) * np.log(np.where(y < 1, 1 - y, 1) / (1 - mu)), 0.0)
    return float(2 * np.sum(a + b))


def fe_logit(X, y, fes, grp, G, maxit=None, tol=None, beta_tol=None, inner_tol=None, collin_tol=None, max_half=None,
             max_sweeps=None):
    """Fixed-effect logit (see module docstring). X (n, p) float, y (n,) in [0, 1], fes a list of level arrays,
    grp (n,) learner groups in 0..G-1. Returns beta (p,), XtX (G, p, p), Xty (G, p), iters."""
    maxit = MAXIT if maxit is None else maxit
    tol = TOL if tol is None else tol
    beta_tol = BETA_TOL if beta_tol is None else beta_tol
    inner_tol = INNER_TOL if inner_tol is None else inner_tol
    collin_tol = COLLIN_TOL if collin_tol is None else collin_tol
    max_half = MAX_HALF if max_half is None else max_half
    max_sweeps = MAX_SWEEPS if max_sweeps is None else max_sweeps
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    grp = np.asarray(grp)
    n_all, p = X.shape
    live = _unseparated(y, [np.asarray(fe) for fe in fes])
    if not live.all():
        beta, XtX, Xty, iters = fe_logit(X[live], y[live], [np.asarray(fe)[live] for fe in fes], grp[live], G,
                                         maxit, tol, beta_tol, inner_tol, collin_tol, max_half, max_sweeps)
        last_info["separated_rows"] = int(n_all - live.sum())
        return beta, XtX, Xty, iters
    invs = [np.unique(np.asarray(fe), return_inverse=True)[1].ravel() for fe in fes]
    n = n_all
    eta = np.full(n, float(np.log(np.clip(y.mean(), .02, .98) / (1 - np.clip(y.mean(), .02, .98)))))
    beta = np.zeros(p)
    keep = np.ones(p, bool)
    dev_old = _deviance(y, 1 / (1 + np.exp(-eta)))
    fe_part = None
    B2 = None
    info = {"halvings": 0, "sweeps": [], "sweeps_capped": 0, "dropped": [], "converged": False}
    converged = False
    t0 = time.time()
    for it in range(maxit):
        mu = 1 / (1 + np.exp(-eta))
        w = np.clip(mu * (1 - mu), W_MIN, None)
        z = eta + (y - mu) / w
        cnts_w = [np.bincount(inv, weights=w) for inv in invs]
        raw = np.c_[X, z]
        raw_norm = np.sqrt(np.einsum("i,ij,ij->j", w, raw, raw)) + 1e-300
        if len(invs) == 2:
            Md = raw
            Md, sw, left, B2 = _project_cg(Md, w, invs, cnts_w, raw_norm, inner_tol, max_sweeps, B2)
        else:
            Md = raw.copy() if fe_part is None else raw - fe_part
            Md, sw, left = _project(Md, w, invs, cnts_w, raw_norm, inner_tol, max_sweeps)
        del raw
        info["sweeps"].append(sw)
        info["sweeps_capped"] += int(left > 0)
        if fe_part is None:
            fe_part = np.c_[X, z]
        else:
            fe_part[:, :-1] = X
            fe_part[:, -1] = z
        fe_part -= Md
        if it == 0:
            res_norm = np.sqrt(np.einsum("i,ij,ij->j", w, Md[:, :-1], Md[:, :-1]))
            keep = res_norm / raw_norm[:-1] >= collin_tol
            info["dropped"] = [int(j) for j in np.flatnonzero(~keep)]
        Xd = Md[:, :-1].copy()
        Xd[:, ~keep] = 0.0
        zd = Md[:, -1]
        Xk = Xd[:, keep]
        A = (Xk * w[:, None]).T @ Xk
        bk = np.linalg.lstsq(A + 1e-12 * np.eye(int(keep.sum())), (Xk * w[:, None]).T @ zd, rcond=None)[0]
        beta_new = np.zeros(p)
        beta_new[keep] = bk
        eta_new = np.clip(z - (zd - Xk @ bk), -ETA_CLIP, ETA_CLIP)
        del Xk
        dev = _deviance(y, 1 / (1 + np.exp(-eta_new)))
        h = 0
        while (not np.isfinite(dev) or dev > dev_old * (1 + 1e-12) + 1e-9) and h < max_half:
            h += 1
            eta_new = 0.5 * (eta + eta_new)
            beta_new = 0.5 * (beta + beta_new)
            dev = _deviance(y, 1 / (1 + np.exp(-eta_new)))
        info["halvings"] += h
        dchg = abs(dev - dev_old) / (abs(dev) + 0.1)
        bchg = float(np.max(np.abs(beta_new - beta))) if p else 0.0
        eta, beta, dev_old = eta_new, beta_new, dev
        info.setdefault("at_clip", []).append(int(np.sum(np.abs(eta) >= ETA_CLIP - 1e-9)))
        if VERBOSE:
            print(f"fe_logit step {it} dev {dev:.3f} dchg {dchg:.2e} bchg {bchg:.2e} cg {sw} halvings {h} "
                  f"at_clip {info['at_clip'][-1]} t {time.time() - t0:.0f}s", flush=True)
        if dchg < tol and bchg < beta_tol:
            converged = True
            break
    info.update(converged=converged, iters=it + 1, deviance=dev_old, separated_rows=0)
    last_info.clear()
    last_info.update(info)
    XtX = np.zeros((G, p, p))
    Xty = np.zeros((G, p))
    o = np.argsort(grp, kind="stable")
    cuts = np.searchsorted(np.asarray(grp)[o], np.arange(G + 1))
    for gi in range(G):
        r = o[cuts[gi]:cuts[gi + 1]]
        if len(r):
            Xg = Xd[r] * w[r, None]
            XtX[gi] = Xg.T @ Xd[r]
            Xty[gi] = Xg.T @ zd[r]
    return beta, XtX, Xty, (it + 1 if converged else maxit)
