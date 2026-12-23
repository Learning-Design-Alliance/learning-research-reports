"""Machinery for transfer-future (future.py holds the registration in its docstring). Reads XES3G5M (data/data-sources.json
`xes3g5m`, MIT; raw data stays outside the repo) through the transfer battery's core: TRAIN learners only
(sha256(uid)[:8] mod 5 != 0); TEST is never parsed. Nothing here converts a response: answers come in as `y`, from
core.responses() in the reading or from simulate() in the floor.

  episodes / targets   prep.episodes(): an EVAL learner's first row per unit in the session after a gap of >= 24 h, on a
                       single-unit item, with >= 20 answers before the gap (new items by construction).
  features(e, y, G, ep)  per target, from answers strictly BEFORE THE GAP (a snapshot at the gap): g, the item's MAP logit,
                       log answers before the gap, log gap hours, log position in the returning session; distance 0: the
                       unit's own deviation X0 (with log answers on it and log hours since it was last answered, both in
                       the distance-0 base); distances 1-3: the mean deviation of the units met at that COVAR distance.
  control(...)         exposure-matched substitution (shared/controls.substitute_matched): each real unit behind a score
                       is replaced by another unit the learner had met before the gap, in the same exposure cell (answers
                       x rows since last answered, the battery's exposure_cell), at COVAR distance >= 4 from the target's
                       unit (or unreachable) and outside its module.
  evaluate(...)        cross-fitted logistic models per band and contrast; per-learner excess of the real gain over the
                       mean control gain; learner bootstrap.
  simulate(e, T, w, s) synthetic answers on the real exposure with a durable unit state (structured or not, optionally tied
                       to practice volume) and a session-transient unit state (redrawn every local day): the item-trace /
                       durable-gain pair of studies/identifiability/paired-worlds/ in this corpus's form.
"""
from __future__ import annotations

import importlib.util as _ilu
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


def _load(name, path):
    spec = _ilu.spec_from_file_location(name, path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P = _load("future_prep", HERE / "prep.py")
C = P.C                                          # the battery's core
KAPPA = C.KAPPA
H7 = P.H7
FAR = 4                                          # stand-ins sit at COVAR distance >= FAR from the target's unit
BANDS = ("G1", "G7")
DIST = ("D0", "D1", "D2", "D3")
_C: dict = {}


def prepared():
    if "e" not in _C:
        e = C.exposure()
        P.times(e)
        ep = P.episodes(e)
        o = np.argsort(ep["row"], kind="stable")
        _C["e"], _C["ep"] = e, {k: v[o] for k, v in ep.items()}
    return _C["e"], _C["ep"]


def map_graph(e, y) -> dict:
    """Family (1)'s COVAR map from MAP learners' answers (y on EVAL rows is never used)."""
    G = C.graphs(e, y.astype(float), llm=np.zeros((e["n"], e["n"])))
    return {"COVAR": G["COVAR"], "covar_edges": G["covar_edges"]}


# ================================================================================================ features
def features(e, y, G, ep, il=None, subst_seed=None, n_sub=0) -> dict:
    """Per target: the real features and, when n_sub > 0, n_sub control draws of every score (exposure-matched
    substitution; seeds [subst_seed, draw])."""
    import controls as K
    il = C.item_logit(e, y) if il is None else il
    pq = 1 / (1 + np.exp(-il))
    U, Q, RN, T = e["U"], e["Q"], e["RN"], e["T"]
    n = e["n"]
    DC = G["COVAR"]
    mod = e["module"]
    MOD = mod[:, None] == mod[None, :]
    far = (DC >= FAR) & ~MOD
    np.fill_diagonal(far, False)
    res = y - pq[Q]
    start = np.r_[e["start"], len(U)]
    tu, tr, tg, tb, gap = ep["u"], ep["row"], ep["gap_row"], ep["b"], ep["gap"]
    nT = len(tr)
    F = {"u": tu.astype(np.int32), "row": tr, "y": y[tr].astype(np.int8), "b": tb, "fold": e["fold"][tu],
         "g7": gap >= H7, "g": np.zeros(nT), "lq": il[Q[tr]], "lp": np.zeros(nT), "lgap": np.log(gap / 3600.0),
         "ls": np.log1p(tr - tg), "X0": np.zeros(nT), "I0": np.zeros(nT, bool), "lnB": np.zeros(nT),
         "lrB": np.zeros(nT)}
    for d in (1, 2, 3):
        F[f"X{d}"] = np.zeros(nT)
        F[f"I{d}"] = np.zeros(nT, bool)
    S = {f"X{d}": np.zeros((n_sub, nT)) for d in range(4)}
    buf = []

    def flush():
        if not buf:
            return
        idx = np.concatenate([b[0] for b in buf])
        Xs = np.concatenate([b[1] for b in buf])
        cells = [np.concatenate([b[2][l] for b in buf]) for l in range(3)]
        cand = np.concatenate([b[4] for b in buf])
        i0 = np.concatenate([b[5] for b in buf])
        for d in range(4):
            nb = np.concatenate([b[3][d] for b in buf])
            rw = i0 if d == 0 else (~i0 & nb.any(1))      # only the rows the distance's contrast scores
            if not rw.any():
                continue
            for k in range(n_sub):
                rng = np.random.default_rng([subst_seed, k, d, int(idx[0])])
                tot, kk, _ = K.substitute_matched(Xs[rw], nb[rw], cand[rw], [c[rw] for c in cells], rng)
                S[f"X{d}"][k, idx[rw]] = np.where(kk > 0, tot / np.maximum(kk, 1), 0)
        buf.clear()

    learners, pos = np.unique(tu, return_index=True)
    ends = np.r_[pos[1:], nT]
    for li, p0, p1 in zip(learners, pos, ends):
        a, z = start[li], start[li + 1]
        sl = slice(p0, p1)
        gr = tg[sl] - a                       # rows before the gap (the snapshot is through gr - 1)
        rn = RN[a:z]
        r = res[a:z]
        nrow = z - a
        oh_n = np.zeros((nrow, n), np.float32)
        oh_s = np.zeros((nrow, n), np.float32)
        for c in range(3):
            ok = rn[:, c] >= 0
            oh_n[np.flatnonzero(ok), rn[ok, c]] = 1
            oh_s[np.flatnonzero(ok), rn[ok, c]] = r[ok]
        cn = np.cumsum(oh_n, 0)
        cs = np.cumsum(oh_s, 0)
        last = np.maximum.accumulate(np.where(oh_n > 0, np.arange(nrow)[:, None], -1), 0)
        Nb, Sb, Lb = cn[gr - 1], cs[gr - 1], last[gr - 1]
        cr = np.cumsum(r)
        g = cr[gr - 1] / (gr + KAPPA)
        Xa = Sb / (Nb + KAPPA) - g[:, None]
        met = Nb > 0
        B = tb[sl]
        ar = np.arange(len(B))
        F["g"][sl] = g
        F["lp"][sl] = np.log1p(gr)
        F["I0"][sl] = met[ar, B]
        F["X0"][sl] = np.where(met[ar, B], Xa[ar, B], 0)
        F["lnB"][sl] = np.log1p(Nb[ar, B])
        lb = Lb[ar, B]
        F["lrB"][sl] = np.where(lb >= 0, np.log1p((T[a + gr - 1] - T[a + np.maximum(lb, 0)]) / 3600.0), 0)
        Db = DC[B]
        nbs = [np.zeros_like(met)]
        nbs[0][ar, B] = met[ar, B]
        for d in (1, 2, 3):
            msk = met & (Db == d)
            cnt = msk.sum(1)
            F[f"X{d}"][sl] = np.where(cnt > 0, (Xa * msk).sum(1) / np.maximum(cnt, 1), 0)
            F[f"I{d}"][sl] = cnt > 0
            nbs.append(msk)
        if n_sub:
            since = (gr[:, None] - 1) - Lb + 1
            cell = C.exposure_cell(Nb, since)
            cand = met & far[B]
            buf.append((np.arange(p0, p1), Xa, cell, nbs, cand, met[ar, B]))
            if sum(len(b[0]) for b in buf) >= 4000:
                flush()
    if n_sub:
        flush()
    F["_S"] = S
    return F


# ================================================================================================ contrasts
def subsets(F) -> dict:
    out = {}
    for band in BANDS:
        bm = np.ones(len(F["y"]), bool) if band == "G1" else F["g7"]
        out[f"{band}-D0"] = bm & F["I0"]
        for d in (1, 2, 3):
            out[f"{band}-D{d}"] = bm & ~F["I0"] & F[f"I{d}"]
    out["B17-D0"] = ~F["g7"] & F["I0"]          # reported: gap 24-168 h, distance 0
    return out


def base(F, m, d0: bool):
    cols = [np.ones(m.sum()), F["g"][m], F["lq"][m], F["lp"][m], F["lgap"][m], F["ls"][m]]
    if d0:
        cols += [F["lnB"][m], F["lrB"][m]]
    return np.column_stack(cols)


def contrast_ll(F, m, score, Xs=None):
    """Cross-fitted (EVAL inner folds) per-target log-likelihood gain of base + score over base on subset m; Xs replaces
    the real score by a control draw."""
    y = F["y"][m].astype(float)
    fo = F["fold"][m]
    X0 = base(F, m, score == "X0")
    X1 = np.column_stack([X0, (F[score] if Xs is None else Xs)[m]])
    gain = np.zeros(m.sum())
    coef = []
    for f in (0, 1):
        tr, te = fo != f, fo == f
        b0 = C._logistic(X0[tr], y[tr])
        b1 = C._logistic(X1[tr], y[tr])
        gain[te] = C._ll(X1[te], b1, y[te]) - C._ll(X0[te], b0, y[te])
        coef.append(b1[-1])
    return gain, float(np.mean(coef))


VERDICT_CONTRASTS = [f"{b}-{d}" for b in BANDS for d in DIST]
REPORTED = ["B17-D0"]


def evaluate(F, boot=1000, seed=0) -> dict:
    sub = subsets(F)
    lu, li = np.unique(F["u"], return_inverse=True)
    nl = len(lu)
    n_sub = F["_S"]["X0"].shape[0]
    rng = np.random.default_rng(seed)
    W = rng.multinomial(nl, np.full(nl, 1 / nl), size=boot).astype(float)
    out = {"n_learners": int(nl), "n_targets": int(len(F["y"])), "n_control": n_sub}
    for name in VERDICT_CONTRASTS + REPORTED:
        m = sub[name]
        d = name.split("-")[1]
        sc = "X" + d[1]
        gain, coef = contrast_ll(F, m, sc)
        sg = np.bincount(li[m], gain, nl)
        sn = np.bincount(li[m], minlength=nl).astype(float)
        dsum = np.zeros(nl)
        dpts, dco = [], []
        for k in range(n_sub):
            gk, ck = contrast_ll(F, m, sc, Xs=F["_S"][sc][k])
            s_k = np.bincount(li[m], gk, nl)
            dsum += s_k / n_sub
            dpts.append(s_k.sum() / max(sn.sum(), 1))
            dco.append(ck)
        pt = sg.sum() / max(sn.sum(), 1)
        ex = (sg - dsum).sum() / max(sn.sum(), 1)
        bd = (W @ (sg - dsum)) / np.maximum(W @ sn, 1)
        out[name] = {"gain": float(pt), "excess": float(ex), "control_mean": float(np.mean(dpts)) if dpts else None,
                     "ci": [float(np.quantile(bd, .025)), float(np.quantile(bd, .975))],
                     "p": float((1 + sum(x >= pt for x in dpts)) / (n_sub + 1)), "n": int(m.sum()),
                     "learners": int((sn > 0).sum()), "coef": coef,
                     "coef_control_mean": float(np.mean(dco)) if dco else None}
    return out


# ================================================================================================ floor worlds
def simulate(e, w: dict, seed: int) -> np.ndarray:
    """eta = g_u + growth log(1 + prior) - b_item + mean over the row's units of (durable[u, k] + transient[u, k, day]).
    durable: sd w['dur_sd'] with correlation Sigma_d (identity when absent), optionally tied to practice volume (rho, the
    battery's alloc_scores). transient: sd w['tr_sd'], correlation Sigma_t, redrawn for every learner and local day: it
    makes answers within a session co-vary by unit and carries nothing across a gap (an item trace's analogue)."""
    rng = np.random.default_rng(seed)
    n, nu = e["n"], e["nu"]
    g = rng.normal(0, w.get("g_sd", 1.0), nu)
    b = rng.normal(-1.4, 1.0, e["nq"])

    def root(Sg):
        ev, V = np.linalg.eigh((Sg + Sg.T) / 2)
        Lr = V * np.sqrt(np.clip(ev, 0, None))
        return Lr / np.sqrt(np.clip(np.diag(Sg), 1e-9, None))[:, None]

    th = np.zeros((nu, n))
    if w.get("dur_sd", 0):
        Sd = w.get("Sigma_d")
        th = rng.normal(size=(nu, n)) if Sd is None else rng.normal(size=(nu, n)) @ root(Sd).T
        rho = w.get("rho", 0.0)
        if rho:
            Zt, _ = C.alloc_scores(e)
            th = math.sqrt(1 - rho * rho) * th + rho * Zt
        th *= w["dur_sd"]
    RN, U, D = e["RN"], e["U"], e["D"]
    nn = (RN >= 0).sum(1)
    eta = g[U] - b[e["Q"]] + w.get("g_growth", 0.1) * np.log1p(e["prior"])
    eta += sum(np.where(RN[:, c] >= 0, th[U, np.maximum(RN[:, c], 0)], 0.0) for c in range(3)) / nn
    if w.get("tr_sd", 0):
        St = w.get("Sigma_t")
        Lt = np.eye(n) if St is None else root(St)
        key = U.astype(np.int64) * 100000 + (D - D.min())
        uk, kix = np.unique(key, return_inverse=True)
        tr = np.zeros(len(U))
        Z = rng.standard_normal(size=(len(uk), n), dtype=np.float32)
        Lt = Lt.astype(np.float32)
        CH = 100000                                  # rows per chunk (memory: CH x n x 4 bytes twice)
        for c in range(3):
            ok = RN[:, c] >= 0
            k = np.maximum(RN[:, c], 0)
            val = np.zeros(len(U))
            for s0 in range(0, len(U), CH):
                sl = slice(s0, s0 + CH)
                val[sl] = np.einsum("ij,ij->i", Z[kix[sl]], Lt[k[sl]]) if St is not None else Z[kix[sl], k[sl]]
            tr += np.where(ok, val, 0.0)
        eta += w["tr_sd"] * tr / nn
    return (rng.random(len(U)) < 1 / (1 + np.exp(-eta))).astype(np.int8)


TH = 1.0


def world_spec(e, arm: str, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n = e["n"]
    if arm == "NULL-G":
        return {}
    if arm == "TRACE":        # session-transient structured unit state, nothing durable at unit grain
        return dict(tr_sd=1.5 * TH, Sigma_t=C.chain(rng.permutation(n)))
    if arm == "IID":          # durable node-specific state, no structure
        return dict(dur_sd=TH)
    if arm == "ALLOC":        # durable node-specific state tied to practice volume, no structure
        return dict(dur_sd=TH, rho=.6)
    if arm == "STRUCT":       # durable structured state (the battery's chain), plus a session-transient part
        return dict(dur_sd=TH, Sigma_d=C.chain(rng.permutation(n)), tr_sd=.5 * TH)
    if arm == "STRUCT-WIDE":  # durable structure reaching further along the line
        return dict(dur_sd=TH, Sigma_d=C.chain(rng.permutation(n), lam=10.0, share=.9))
    if arm == "STRUCT-XWIDE":  # the widest structure tried: distance 2's pass world
        return dict(dur_sd=TH, Sigma_d=C.chain(rng.permutation(n), lam=30.0, share=.95))
    raise KeyError(arm)


ARMS = ("NULL-G", "TRACE", "IID", "ALLOC", "STRUCT", "STRUCT-XWIDE")   # STRUCT-WIDE: development pilot only


def run_world(e, ep, arm, seed, n_sub=10, boot=500) -> dict:
    w = world_spec(e, arm, seed)
    y = simulate(e, w, seed + 1)
    G = map_graph(e, y)
    F = features(e, y, G, ep, subst_seed=seed + 2, n_sub=n_sub)
    out = evaluate(F, boot=boot, seed=seed + 3)
    out.update(arm=arm, seed=seed, covar_edges=G["covar_edges"])
    return out
