"""Machinery for rosetta (rosetta.py holds the registration in its docstring). Reads XES3G5M (data/data-sources.json
`xes3g5m`, MIT; raw data stays outside the repo). exposure() never converts a response: the only response parser is
responses(), called by the reading. TRAIN learners only (sha256(uid)[:8] mod 5 != 0, as k16-real); TEST is never parsed.

  exposure(grain)      TRAIN rows in file order (learner-contiguous, time order): learner, item, the item's nodes (up to
                       3), day (UTC+8 calendar day), raw response character. Node = module (route[:2]) or unit
                       (route[:3]), as k16-real and k16-nesting; node order = sorted name, as build_views.py.
  learning_view(e, y)  T[A, B]: on first attempts at B, the mean residual (y - p) of learners who practised A on an
                       EARLIER day minus that of learners who had not met A at all before; p from a logistic baseline on
                       g net of B (leave-node-out ability), the item's leave-one-out difficulty, log prior answers and log
                       same-day prior answers. Learners who met A only earlier that same day are dropped for the pair
                       (the different-day, DD, channel: junyi-graphon found same-day adjacency alone fakes sparse
                       structure). A pair is estimable when both arms hold >= MIN_ARM first attempts.
  covariation_view(e, y)  C[A, B]: across learners who met both, the correlation of their node scores (logit of the
                       smoothed proportion correct) after subtracting each learner's mean node score (g removed).
  simulate(e, world, seed)  synthetic answers on the real exposure for the floor.
  shares(views, ...)   the ROSETTA estimator (METHODS-REVIEW 2.4 read out of view): each view's R^2 on the shared space
                       estimated from the OTHER views (mase), with a family-matched derangement null and a node
                       jackknife.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "shared"))
from shared.paths import data_path  # noqa: E402
import structure_worlds as SW  # noqa: E402

MIN_ARM = 30          # first attempts per arm for an estimable learning pair
MIN_CO = 30           # co-covering learners for an estimable co-variation pair
TZ = 8 * 3600         # XES3G5M is a Chinese provider: calendar day in UTC+8
_C: dict = {}


def h8(s: str) -> int:
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16)


# ================================================================================================ exposure
def exposure(grain: str) -> dict:
    assert grain in ("module", "unit")
    if grain in _C:
        return _C[grain]
    X = data_path("XES_DIR")
    routes = json.loads((X / "cid2route.json").read_text())
    node_of = {int(k): "----".join(v[:2] if grain == "module" else v[:3]) for k, v in routes.items()}
    nodes = sorted(set(node_of.values()))
    nix = {n: i for i, n in enumerate(nodes)}
    q_code, q_nodes, uid_code = {}, [], {}
    U, Q, D, R = [], [], [], []
    with open(X / "attempts.tsv") as f:
        for line in f:
            uid, q, c, r, t = line.rstrip("\n").split("\t")
            if h8(uid) % 5 == 0:
                continue
            if q not in q_code:
                ns = []
                for p in c.split("_"):
                    if p.isdigit() and int(p) in node_of and nix[node_of[int(p)]] not in ns:
                        ns.append(nix[node_of[int(p)]])
                q_code[q] = len(q_code)
                q_nodes.append(ns[:3])
            if not q_nodes[q_code[q]]:
                continue
            U.append(uid_code.setdefault(uid, len(uid_code)))
            Q.append(q_code[q])
            D.append((int(t) // 1000 + TZ) // 86400)
            R.append(r)
    QN = np.full((len(q_code), 3), -1, np.int32)
    for j, ns in enumerate(q_nodes):
        QN[j, :len(ns)] = ns
    e = {"grain": grain, "nodes": nodes, "n": len(nodes), "U": np.array(U, np.int32), "Q": np.array(Q, np.int32),
         "D": np.array(D, np.int32), "raw": np.array(R, dtype="<U1"), "QN": QN, "nu": len(uid_code),
         "nq": len(q_code)}
    _index(e)
    _C[grain] = e
    return e


def _index(e):
    """Per learner and node: first row index and first day; per row: its nodes; learner row ranges."""
    U, Q, D, QN = e["U"], e["Q"], e["D"], e["QN"]
    N = len(U)
    n, nu = e["n"], e["nu"]
    RN = QN[Q]                                     # rows x 3 node ids (-1 pad)
    start = np.r_[0, np.flatnonzero(np.diff(U)) + 1]
    assert np.all(np.diff(U[start]) > 0), "file must be learner-contiguous"
    fi = np.full((nu, n), np.iinfo(np.int64).max, np.int64)
    fd = np.full((nu, n), np.iinfo(np.int32).max, np.int64)
    rows = np.arange(N)
    for c in range(3):
        ok = RN[:, c] >= 0
        u, k, i = U[ok], RN[ok, c], rows[ok]
        # rows are in order, so the first occurrence per (u, k) is the minimum index
        key = u.astype(np.int64) * n + k
        _, first = np.unique(key, return_index=True)
        kk = key[first]
        cand = i[first]
        cur = fi.reshape(-1)[kk]
        better = cand < cur
        fi.reshape(-1)[kk[better]] = cand[better]
    has = fi < np.iinfo(np.int64).max
    fd[has] = D[fi[has]]
    # same-day prior answers and all prior answers per row
    prior = rows - start[np.searchsorted(start, rows, side="right") - 1]
    day_key = U.astype(np.int64) * 100000 + (D - D.min())
    day_start = np.r_[0, np.flatnonzero(np.diff(day_key)) + 1]
    same = rows - day_start[np.searchsorted(day_start, rows, side="right") - 1]
    e.update(RN=RN, fi=fi, fd=fd, prior=prior, same=same, start=start)
    # first-attempt events: (learner, node B, row)
    eu, eb = np.nonzero(has)
    e["ev_u"], e["ev_b"], e["ev_row"] = eu.astype(np.int32), eb.astype(np.int32), fi[eu, eb]


def responses(e) -> np.ndarray:
    """THE response parser (reading only)."""
    raw = e["raw"]
    assert set(np.unique(raw)) <= {"0", "1"}, np.unique(raw)
    return (raw == "1").astype(np.int8)


# ================================================================================================ views from answers
def _node_sums(e, y):
    nu, n = e["nu"], e["n"]
    S = np.zeros((nu, n))
    N = np.zeros((nu, n))
    for c in range(3):
        ok = e["RN"][:, c] >= 0
        np.add.at(S, (e["U"][ok], e["RN"][ok, c]), y[ok])
        np.add.at(N, (e["U"][ok], e["RN"][ok, c]), 1)
    return S, N


def _logit(p):
    return np.log(p / (1 - p))


def _logistic(F, y, iters=25, ridge=1e-6):
    b = np.zeros(F.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(F @ b)))
        W = p * (1 - p)
        H = F.T @ (F * W[:, None]) + ridge * np.eye(F.shape[1])
        step = np.linalg.solve(H, F.T @ (y - p))
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return b


def learning_view(e, y) -> dict:
    """Directed T[A, B] (rows A = practised earlier, columns B = first attempt), its SE and arm sizes. See docstring."""
    n = e["n"]
    S, N = _node_sums(e, y)
    St, Nt = S.sum(1), N.sum(1)          # multi-node rows count once per node; g is a mean over node-answers
    eu, eb, er = e["ev_u"], e["ev_b"], e["ev_row"]
    yv = y[er].astype(float)
    g = _logit((St[eu] - S[eu, eb] + 1) / (Nt[eu] - N[eu, eb] + 2))
    Sq = np.bincount(e["Q"], weights=y, minlength=e["nq"])
    Nq = np.bincount(e["Q"], minlength=e["nq"]).astype(float)
    qi = e["Q"][er]
    dq = _logit((Sq[qi] - yv + 1) / (Nq[qi] - 1 + 2))
    F = np.column_stack([np.ones(len(er)), g, dq, np.log1p(e["prior"][er]), np.log1p(e["same"][er])])
    b = _logistic(F, yv)
    res = yv - 1 / (1 + np.exp(-(F @ b)))
    day = e["D"][er]
    T = np.full((n, n), np.nan)
    SE = np.full((n, n), np.nan)
    nt = np.zeros((n, n), int)
    nc = np.zeros((n, n), int)
    order = np.argsort(eb, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(eb, minlength=n))]
    for B in range(n):
        ix = order[bounds[B]:bounds[B + 1]]
        if len(ix) < 2 * MIN_ARM:
            continue
        u = eu[ix]
        r = res[ix]
        treat = e["fd"][u] < day[ix][:, None]                 # A met on an earlier day
        ctrl = e["fi"][u] > er[ix][:, None]                   # A not met before this answer (or never)
        n1, n0 = treat.sum(0), ctrl.sum(0)
        s1, s0 = r @ treat, r @ ctrl
        q1, q0 = (r ** 2) @ treat, (r ** 2) @ ctrl
        ok = (n1 >= MIN_ARM) & (n0 >= MIN_ARM)
        ok[B] = False
        m1 = np.where(ok, s1 / np.maximum(n1, 1), np.nan)
        m0 = np.where(ok, s0 / np.maximum(n0, 1), np.nan)
        v1 = np.where(ok, q1 / np.maximum(n1, 1) - m1 ** 2, np.nan)
        v0 = np.where(ok, q0 / np.maximum(n0, 1) - m0 ** 2, np.nan)
        T[:, B] = m1 - m0
        SE[:, B] = np.sqrt(v1 / np.maximum(n1, 1) + v0 / np.maximum(n0, 1))
        nt[:, B], nc[:, B] = n1, n0
    return {"T": T, "SE": SE, "n_treat": nt, "n_ctrl": nc, "baseline": b.tolist()}


def symmetric_learning(L) -> np.ndarray:
    """The symmetric learning view: precision-weighted mean of T[A,B] and T[B,A] where estimable, then empirical-Bayes
    shrinkage toward 0 by tau^2 / (tau^2 + SE^2), tau^2 = max(var(T) - mean(SE^2), 1e-12) (method of moments)."""
    T, SE = L["T"], L["SE"]
    w = np.where(np.isfinite(T), 1 / np.maximum(SE, 1e-9) ** 2, 0.0)
    Tz = np.nan_to_num(T)
    ws = w + w.T
    Ts = np.where(ws > 0, (w * Tz + w.T * Tz.T) / np.maximum(ws, 1e-30), np.nan)
    se2 = np.where(ws > 0, 1 / np.maximum(ws, 1e-30), np.nan)
    iu = np.triu_indices(len(T), 1)
    x, s2 = Ts[iu], se2[iu]
    ok = np.isfinite(x)
    tau2 = max(float(np.var(x[ok]) - np.mean(s2[ok])), 1e-12) if ok.sum() > 2 else 1e-12
    return Ts * tau2 / (tau2 + se2)


def covariation_view(e, y) -> np.ndarray:
    S, N = _node_sums(e, y)
    met = N > 0
    sc = np.where(met, _logit((S + .5) / (N + 1)), 0.0)
    cnt = met.sum(1)
    mu = np.where(cnt > 0, sc.sum(1) / np.maximum(cnt, 1), 0.0)
    X = np.where(met, sc - mu[:, None], 0.0)
    M = met.astype(float)
    nab = M.T @ M
    sa = X.T @ M                      # sum of x_a over learners who met both (a rows, b cols)
    saa = (X ** 2).T @ M
    sab = X.T @ X
    with np.errstate(invalid="ignore", divide="ignore"):
        cov = sab / nab - (sa / nab) * (sa.T / nab)
        va = saa / nab - (sa / nab) ** 2
        C = cov / np.sqrt(va * va.T)
    C[nab < MIN_CO] = np.nan
    np.fill_diagonal(C, np.nan)
    return C


# ================================================================================================ simulator (floor)
def simulate(e, world: dict, seed: int) -> np.ndarray:
    """Synthetic answers on the real exposure. world: g_sd, g_growth (logit per log prior answer), theta_sd and
    SigmaC (node covariance pattern, a correlation-like matrix), kappa and MT (transfer per node met on an EARLIER day:
    logit added to an answer on B is kappa * mean over B's... sum_A MT[A, B] over A first met on an earlier day / sqrt(n)),
    alpha and MA (same-day adjacency: alpha * sum_A MA[A, B] over A first met earlier the same day / sqrt(n)), b_mu
    and b_sd (item difficulty)."""
    rng = np.random.default_rng(seed)
    n, nu = e["n"], e["nu"]
    g = rng.normal(0, world.get("g_sd", 1.0), nu)
    b = rng.normal(world.get("b_mu", -1.4), world.get("b_sd", 1.0), e["nq"])
    th = np.zeros((nu, n))
    if world.get("theta_sd", 0) > 0:
        Sg = np.asarray(world["SigmaC"], float)
        w, V = np.linalg.eigh((Sg + Sg.T) / 2)
        L = V * np.sqrt(np.clip(w, 0, None))
        th = world["theta_sd"] * (rng.normal(size=(nu, n)) @ L.T)
    RN, U, D = e["RN"], e["U"], e["D"]
    nn = (RN >= 0).sum(1)
    eta = g[U] - b[e["Q"]] + world.get("g_growth", 0.0) * np.log1p(e["prior"])
    eta += sum(np.where(RN[:, c] >= 0, th[U, np.maximum(RN[:, c], 0)], 0.0) for c in range(3)) / nn
    kappa, alpha = world.get("kappa", 0.0), world.get("alpha", 0.0)
    if kappa or alpha:
        MT = np.asarray(world.get("MT", np.zeros((n, n))), float) / math.sqrt(n)
        MA = np.asarray(world.get("MA", np.zeros((n, n))), float) / math.sqrt(n)
        fd, fi = e["fd"], e["fi"]
        start = np.r_[e["start"], len(U)]
        add = np.zeros(len(U))
        for li in range(nu):
            a, z = start[li], start[li + 1]
            rows = np.arange(a, z)
            dd = D[a:z]
            earlier = (fd[li][None, :] < dd[:, None]).astype(float)
            tot = kappa * (earlier @ MT) if kappa else 0.0
            if alpha:
                sd_ = ((fd[li][None, :] == dd[:, None]) & (fi[li][None, :] < rows[:, None])).astype(float)
                tot = tot + alpha * (sd_ @ MA)
            rn = RN[a:z]
            acc = np.zeros(z - a)
            for c in range(3):
                ok = rn[:, c] >= 0
                acc[ok] += tot[np.flatnonzero(ok), rn[ok, c]]
            add[a:z] = acc / nn[a:z]
        eta += add
    return (rng.random(len(U)) < 1 / (1 + np.exp(-eta))).astype(np.int8)


# ================================================================================================ estimator
VIEWS = ("EXPERT", "LLM", "COVAR", "LEARN")


def families(e, k: int = 4) -> np.ndarray:
    """Coverage-quartile family of each node (TRAIN learners who met it): exposure only."""
    nl = (e["fi"] < np.iinfo(np.int64).max).sum(0)
    q = np.quantile(nl, np.linspace(0, 1, k + 1)[1:-1])
    return np.searchsorted(q, nl, side="right")


def derangement(fam, rng) -> np.ndarray:
    """A permutation with no fixed point, within families (family-matched; a family of one node keeps it fixed)."""
    p = np.arange(len(fam))
    for f in np.unique(fam):
        ix = np.flatnonzero(fam == f)
        if len(ix) < 2:
            continue
        while True:
            s = rng.permutation(ix)
            if np.all(s != ix):
                break
        p[ix] = s
    return p


def prepare(views: dict) -> dict:
    """Double-centre each view on its observed entries (node effects removed, unit variance)."""
    return {k: SW.double_centre(V) for k, V in views.items()}


def lovo(P: dict, k: str, d: int, others=None) -> float:
    others = [o for o in (others or P) if o != k]
    Z = SW.mase([P[o] for o in others], d)
    return SW.indscal_r2(P[k], Z)[0], Z


def direction(P: dict, k: str, Z) -> float:
    """Signed alignment: the correlation, over view k's observed entries, of view k with the mean of the OTHER views'
    INDSCAL fits on Z (each with its own weights). R^2 is unsigned (a view anti-aligned with the shared space fits as
    well with negated weights); this says which way view k lies."""
    n = len(Z)
    Zc = Z - Z.mean(0)
    iu = np.triu_indices(n, 1)
    F = np.column_stack([np.ones(len(iu[0]))] + [Zc[iu[0], m] * Zc[iu[1], m] for m in range(Z.shape[1])])
    preds = []
    for o in P:
        if o == k:
            continue
        x = P[o][iu]
        ok = np.isfinite(x)
        beta = np.linalg.lstsq(F[ok], x[ok], rcond=None)[0]
        f = F @ beta
        preds.append((f - f.mean()) / (f.std() or 1.0))
    m = np.mean(preds, 0)
    x = P[k][iu]
    ok = np.isfinite(x)
    return float(np.corrcoef(x[ok], m[ok])[0, 1])


def shares(views: dict, fam, d: int = 4, n_der: int = 200, seed: int = 0, jack: bool = True) -> dict:
    """Per view: R^2 out of view (shared space from the other views), the derangement null (view k's nodes deranged
    within coverage families; the others and Z unchanged), the excess over the null median, and a node jackknife SE
    of the excess. Also the full joint Z (all views) weights by STATIS-style R^2 for the descriptive map."""
    rng = np.random.default_rng(seed)
    P = prepare(views)
    out = {}
    n = len(fam)
    for k in P:
        r2, Z = lovo(P, k, d)
        null = []
        for _ in range(n_der):
            p = derangement(fam, rng)
            null.append(SW.indscal_r2(P[k][np.ix_(p, p)], Z)[0])
        null = np.array(null)
        rec = {"r2": r2, "direction_r": direction(P, k, Z), "null_median": float(np.median(null)), "null_q95": float(np.quantile(null, .95)),
               "excess": r2 - float(np.median(null)), "p": float((1 + (null >= r2).sum()) / (1 + n_der)),
               "p_low": float((1 + (null <= r2).sum()) / (1 + n_der)),
               "n_obs_pairs": int(np.isfinite(P[k][np.triu_indices(n, 1)]).sum())}
        if jack:
            ex = []
            for i in range(n):
                keep = np.r_[0:i, i + 1:n]
                Pi = {o: SW.double_centre(views[o][np.ix_(keep, keep)]) for o in P}
                ri, Zi = lovo(Pi, k, d)
                ex.append(ri - rec["null_median"])
            ex = np.array(ex)
            rec["jack_se"] = float(np.sqrt((n - 1) / n * ((ex - ex.mean()) ** 2).sum()))
            rec["ci95"] = [rec["excess"] - 1.96 * rec["jack_se"], rec["excess"] + 1.96 * rec["jack_se"]]
        out[k] = rec
    Zall = SW.mase(list(P.values()), d)
    out["_joint"] = {k: SW.indscal_r2(P[k], Zall)[0] for k in P}
    return out
