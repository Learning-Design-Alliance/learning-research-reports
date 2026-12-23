"""Machinery for the transfer battery, family (1) (battery.py holds the registration in its docstring). Reads XES3G5M
(data/data-sources.json `xes3g5m`, MIT; raw data stays outside the repo). TRAIN learners only (sha256(uid)[:8] mod 5 != 0,
as k16-real and rosetta); TEST is never parsed. exposure() never converts a response: the only response parser is
responses(), called by the reading.

  exposure()          TRAIN rows in file order (learner-contiguous, time order) at unit grain (route[:3], 187 units), with
                      rosetta's index (first row and day per learner and unit, prior and same-day prior answers), each
                      learner's role (MAP: e3-llm-cov-prior's FIT half, CAL + SELECT; EVAL: its EVAL half) and inner fold.
  graphs(e, y)        the maps, built from MAP learners only: COVAR (rosetta's co-variation view on MAP answers), LLM
                      (rosetta's committed unit LLM view), each as a K-nearest-neighbour graph and its hop distances;
                      MODULE (route[:2] membership).
  targets(e, y, G)    per EVAL target (a learner's first attempt on a unit B, on an item whose only unit is B, after
                      >= MIN_PRIOR answers) the g-baseline features and the neighbour scores, all from answers strictly
                      before the target row.
  evaluate(e, y, G)   cross-fitted logistic models on EVAL's two inner folds; per-target log-likelihood gain over g alone,
                      summed per learner per subset, on the real maps and on family-matched derangements; learner
                      bootstrap of the excess.
  simulate(e, w, s)   synthetic answers on the real exposure (floor).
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
ROS = ROOT / "studies/learners/rosetta"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "shared"))
from shared.paths import data_path  # noqa: E402
import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("rosetta_core", ROS / "core.py")
RC = _ilu.module_from_spec(_spec)          # rosetta's core: _index, covariation_view (loaded by path: name clash)
_spec.loader.exec_module(RC)

MIN_PRIOR = 20        # answers before a target
KNN = 5               # neighbours per unit in a similarity graph
RECENT = 20           # answers in the recent-level term (diagnostic only: battery.py AMENDMENT 1 ruled recency out)
KAPPA = 3.0           # shrinkage (pseudo-answers) of a unit's mean residual
DMAX = 3
GAMMA = 2.0           # allocation: a repeat answer is kept with probability sigmoid(GAMMA * theta)
TH = 1.0              # node-specific ability SD in the floor worlds (rosetta's SHARE arm); WEAK-R half
TZ = 8 * 3600
_C: dict = {}


def h8(s: str) -> int:
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16)


def is_eval(uid: str) -> bool:          # e3-llm-cov-prior's split (so K16's EVAL forecasts are out of sample)
    return h8("e3-llm-cov-prior:" + uid) % 2 == 0


def fold(uid: str) -> int:              # inner folds of EVAL for cross-fitted coefficients
    return h8("transfer-battery-fold:" + uid) % 2


# ================================================================================================ exposure
def exposure() -> dict:
    if "e" in _C:
        return _C["e"]
    X = data_path("XES_DIR")
    routes = json.loads((X / "cid2route.json").read_text())
    node_of = {int(k): "----".join(v[:3]) for k, v in routes.items()}
    nodes = sorted(set(node_of.values()))
    nix = {n: i for i, n in enumerate(nodes)}
    q_code, q_nodes, uid_code, uids = {}, [], {}, []
    U, Q, D, R, LN = [], [], [], [], []
    with open(X / "attempts.tsv") as f:
        for ln, line in enumerate(f):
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
            if uid not in uid_code:
                uid_code[uid] = len(uid_code)
                uids.append(uid)
            U.append(uid_code[uid])
            Q.append(q_code[q])
            D.append((int(t) // 1000 + TZ) // 86400)
            R.append(r)
            LN.append(ln)
    QN = np.full((len(q_code), 3), -1, np.int32)
    for j, ns in enumerate(q_nodes):
        QN[j, :len(ns)] = ns
    e = {"grain": "unit", "nodes": nodes, "n": len(nodes), "U": np.array(U, np.int32), "Q": np.array(Q, np.int32),
         "D": np.array(D, np.int32), "raw": np.array(R, dtype="<U1"), "QN": QN, "nu": len(uid_code),
         "nq": len(q_code), "line": np.array(LN, np.int64), "uids": uids}
    RC._index(e)
    e["eval"] = np.array([is_eval(u) for u in uids])
    e["fold"] = np.array([fold(u) for u in uids], np.int8)
    e["module"] = np.array(["----".join(s.split("----")[:2]) for s in nodes])
    _C["e"] = e
    return e


def responses(e) -> np.ndarray:
    """THE response parser (reading only)."""
    raw = e["raw"]
    assert set(np.unique(raw)) <= {"0", "1"}, np.unique(raw)
    return (raw == "1").astype(np.int8)


def _logit(p):
    return np.log(p / (1 - p))


# ================================================================================================ maps
def knn_graph(W, k=KNN, positive=False) -> np.ndarray:
    """Symmetric (union) k-nearest-neighbour adjacency from a similarity matrix with NaN for unknown pairs."""
    n = len(W)
    S = np.where(np.isfinite(W), W, -np.inf)
    np.fill_diagonal(S, -np.inf)
    if positive:
        S = np.where(S > 0, S, -np.inf)
    A = np.zeros((n, n), bool)
    for i in range(n):
        ok = np.isfinite(S[i])
        if not ok.any():
            continue
        top = np.argsort(-S[i], kind="stable")[:min(k, int(ok.sum()))]
        A[i, top] = True
    return A | A.T


def hops(A) -> np.ndarray:
    """Unweighted shortest-path lengths (BFS); unreachable = 99."""
    n = len(A)
    Dm = np.full((n, n), 99, np.int16)
    nb = [np.flatnonzero(A[i]) for i in range(n)]
    for s in range(n):
        Dm[s, s] = 0
        front, d = [s], 0
        while front:
            d += 1
            nxt = []
            for v in front:
                for w in nb[v]:
                    if Dm[s, w] == 99:
                        Dm[s, w] = d
                        nxt.append(w)
            front = nxt
    return Dm


def covar_map(e, y) -> np.ndarray:
    """rosetta's co-variation view on MAP learners' answers only (EVAL rows are masked out)."""
    m = ~e["eval"][e["U"]]
    sub = {"RN": e["RN"][m], "U": e["U"][m], "nu": e["nu"], "n": e["n"]}
    return RC.covariation_view(sub, y[m])


def llm_view(e) -> np.ndarray:
    d = json.loads((ROS / "out/views/unit-LLM.json").read_text())
    assert d["nodes"] == e["nodes"], "LLM view node order must match exposure"
    W = np.array(d["W"], float)
    np.fill_diagonal(W, np.nan)
    return W


def graphs(e, y, llm=None) -> dict:
    C = covar_map(e, y)
    Ac = knn_graph(C, positive=True)
    L = llm_view(e) if llm is None else llm
    Al = knn_graph(L)
    mod = e["module"]
    return {"COVAR": hops(Ac), "LLM": hops(Al), "MOD": (mod[:, None] == mod[None, :]),
            "covar_finite": float(np.isfinite(C).mean()), "covar_edges": int(Ac.sum() // 2),
            "llm_edges": int(Al.sum() // 2), "C": C}


# ================================================================================================ item difficulty
def item_logit(e, y) -> np.ndarray:
    """Logit of each item's proportion correct among MAP learners (smoothed toward the MAP mean; 2 pseudo-answers)."""
    m = ~e["eval"][e["U"]]
    S = np.bincount(e["Q"][m], weights=y[m], minlength=e["nq"])
    N = np.bincount(e["Q"][m], minlength=e["nq"]).astype(float)
    pbar = S.sum() / N.sum()
    return _logit((S + 2 * pbar) / (N + 2))


# ================================================================================================ targets and features
SCORES = ("COVAR1", "COVAR2", "COVAR3", "LLM1", "LLM2", "LLM3", "MOD")


def targets(e, y, G, il=None, subst=None) -> dict:
    """Features of every EVAL target from answers strictly before it. Residuals are against the item's MAP logit
    (p_q); a unit's deviation X_A = sum res_A / (N_A + KAPPA) - g, g = sum res / (N + KAPPA) over all prior answers. A
    score at distance d is the mean X_A over units met before the target at that hop distance from B (indicator 0/1
    when none).

    subst (the exposure-matched control, AMENDMENT 2): {"G": the REAL maps, "rng", "forbid"}. The authored scores (MOD,
    LLM1) are then built from the REAL neighbour sets with each met neighbour replaced by another unit the same learner
    had met before the target, in the same exposure cell (answers so far x rows since last answered, exposure_cell),
    outside B's module and B's LLM neighbourhood (shared/controls.substitute_matched). Their indicators are the real
    ones. G still supplies COVAR and LLM hops 2-3 (the family-matched label derangement)."""
    il = item_logit(e, y) if il is None else il
    pq = 1 / (1 + np.exp(-il))
    U, Q, RN = e["U"], e["Q"], e["RN"]
    n = e["n"]
    single = (e["QN"][:, 1] < 0)
    ev_u, ev_b, ev_row = e["ev_u"], e["ev_b"], e["ev_row"]
    keep = e["eval"][ev_u] & single[Q[ev_row]] & (e["prior"][ev_row] >= MIN_PRIOR)
    # the target must be the first row on B, and B must not appear on any earlier row (it is: ev_row is first)
    tu, tb, tr = ev_u[keep], ev_b[keep], ev_row[keep]
    o = np.argsort(tr, kind="stable")
    tu, tb, tr = tu[o], tb[o], tr[o]
    res = y - pq[Q]
    start = np.r_[e["start"], len(U)]
    nT = len(tr)
    F = {"u": tu.astype(np.int32), "b": tb.astype(np.int32), "row": tr, "y": y[tr].astype(np.int8),
         "g": np.zeros(nT), "gr": np.zeros(nT), "lq": il[Q[tr]], "lp": np.log1p(e["prior"][tr]), "ls": np.log1p(e["same"][tr]),
         "modmet": np.zeros(nT, bool)}
    for s in SCORES:
        F[s] = np.zeros(nT, np.float32)
        F["I" + s] = np.zeros(nT, np.int8)
    DC, DL, MOD = G["COVAR"], G["LLM"], G["MOD"]
    if subst is not None:
        import controls as K
        L1r, MODr, FB = subst["G"]["LLM"] == 1, subst["G"]["MOD"], subst["forbid"]
        F["_fallback"] = {}
        buf = []

        def flush():
            """Substitute a batch of learners' targets at once (one call per map, about SUB_BATCH rows)."""
            if not buf:
                return
            idx = np.concatenate([b[0] for b in buf])
            Xs = np.concatenate([b[1] for b in buf])
            cells = [np.concatenate([b[2][l] for b in buf]) for l in range(len(buf[0][2]))]
            for mi, name in enumerate(("LLM1", "MOD")):
                nb = np.concatenate([b[3][mi] for b in buf])
                cand = np.concatenate([b[4][mi] for b in buf])
                tot, k, fb = K.substitute_matched(Xs, nb, cand, cells, subst["rng"])
                F[name][idx] = np.where(k > 0, tot / np.maximum(k, 1), 0)
                F["I" + name][idx] = k > 0
                for kk in fb:
                    F["_fallback"][kk] = F["_fallback"].get(kk, 0) + fb[kk]
                if subst.get("diag"):                # balance: the substitutes' exposure against the real neighbours'
                    for vi, vn in enumerate(("lans", "lrec")):
                        V = np.concatenate([b[5][vi] for b in buf])
                        st, sk, _ = K.substitute_matched(V, nb, cand, cells, np.random.default_rng(len(idx)))
                        acc = F.setdefault("_bal", {}).setdefault(name, {}).setdefault(vn, [0.0, 0.0, 0])
                        acc[0] += float((V * nb).sum())
                        acc[1] += float(st.sum())
                        acc[2] += int(sk.sum())
            buf.clear()
    tptr = 0
    learners = np.unique(tu)
    pos = np.searchsorted(tu, learners)            # tu is sorted by row, rows are learner-contiguous
    for li, p0 in zip(learners, pos):
        a, z = start[li], start[li + 1]
        p1 = p0
        while p1 < nT and tu[p1] == li:
            p1 += 1
        rows = tr[p0:p1] - a                         # target positions within the learner's rows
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
        # strictly before the target: cumulative through row-1
        Nb = np.where(rows[:, None] > 0, cn[np.maximum(rows - 1, 0)], 0)
        Sb = np.where(rows[:, None] > 0, cs[np.maximum(rows - 1, 0)], 0)
        cr = np.cumsum(r)
        g = np.where(rows > 0, cr[np.maximum(rows - 1, 0)], 0) / (rows + KAPPA)
        Xa = Sb / (Nb + KAPPA) - g[:, None]
        met = Nb > 0
        B = tb[p0:p1]
        sl = slice(p0, p1)
        F["g"][sl] = g
        crp = np.r_[0.0, cr]                       # recent level: the last RECENT answers before the target
        lo_ = np.maximum(rows - RECENT, 0)
        F["gr"][sl] = (crp[rows] - crp[lo_]) / (rows - lo_ + KAPPA)
        for name, Dm in (("COVAR", DC), ("LLM", DL)):
            Db = Dm[B]
            for d in range(1, DMAX + 1):
                msk = met & (Db == d)
                cnt = msk.sum(1)
                F[f"{name}{d}"][sl] = np.where(cnt > 0, (Xa * msk).sum(1) / np.maximum(cnt, 1), 0)
                F[f"I{name}{d}"][sl] = cnt > 0
        mm = met & MOD[B]
        mm[np.arange(len(B)), B] = False
        cnt = mm.sum(1)
        F["MOD"][sl] = np.where(cnt > 0, (Xa * mm).sum(1) / np.maximum(cnt, 1), 0)
        F["IMOD"][sl] = cnt > 0
        F["modmet"][sl] = cnt > 0
        if subst is not None:
            since = rows[:, None] - Lb_(oh_n, rows)
            cell = exposure_cell(Nb, since)
            ar = np.arange(len(B))
            nbs, cds = [], []
            for A in (L1r[B], MODr[B]):
                nb = met & A
                nb[ar, B] = False
                cand = met & ~A & ~FB[B]
                cand[ar, B] = False
                nbs.append(nb)
                cds.append(cand)
            diag = (np.log(np.maximum(Nb, 1)), np.log1p(since)) if subst.get("diag") else None
            buf.append((np.arange(p0, p1), Xa, cell, nbs, cds, diag))
            if sum(len(b[0]) for b in buf) >= SUB_BATCH:
                flush()
        tptr = p1
    if subst is not None:
        flush()
    assert tptr <= nT
    F["fold"] = e["fold"][F["u"]]
    return F


SUB_BATCH = 4000   # targets per substitution call (memory: about 10 arrays of SUB_BATCH x 187)


def Lb_(oh, rows) -> np.ndarray:
    """Per target row and unit: the learner's last row on the unit strictly before the target (-1 if none)."""
    nrow = len(oh)
    last = np.maximum.accumulate(np.where(oh > 0, np.arange(nrow)[:, None], -1), 0)
    return np.where(rows[:, None] > 0, last[np.maximum(rows - 1, 0)], -1)


def exposure_cell(Nb, since) -> list:
    """The exposure strata of a met unit at a target, finest first: answers so far (1, 2-3, 4-7, 8-15, 16+) x rows since
    last answered (1-3, 4-15, 16-63, 64-255, 256+), 25 cells; then answers (1-3, 4-15, 16+) x rows since (1-15, 16-255,
    256+), 9 cells; then rows since alone (3 cells)."""
    a = np.clip(np.floor(np.log2(np.maximum(Nb, 1))), 0, 4).astype(np.int8)
    r = np.clip(np.floor(np.log(np.maximum(since, 1)) / np.log(4)), 0, 4).astype(np.int8)
    a3, r3 = np.array([0, 0, 1, 1, 2], np.int8)[a], np.array([0, 0, 1, 1, 2], np.int8)[r]
    return [a * 5 + r, a3 * 3 + r3, r3]


# ================================================================================================ models and gains
def _logistic(X, y, ridge=1e-4, iters=30):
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


def _ll(X, b, y):
    eta = np.clip(X @ b, -30, 30)
    return y * eta - np.log1p(np.exp(eta))


MODELS = {
    "G0": [],
    "COVAR1": ["COVAR1"], "COVAR2": ["COVAR2"], "COVAR3": ["COVAR3"],
    "LLM1": ["LLM1"], "LLM2": ["LLM2"], "LLM3": ["LLM3"],
    "MOD": ["MOD"],
    "COVAR": ["COVAR1", "COVAR2", "COVAR3"], "LLM": ["LLM1", "LLM2", "LLM3"],
    "COVAR+MOD": ["COVAR1", "COVAR2", "COVAR3", "MOD"],
}


def design(F, scores, base=None, recent=False):
    cols = [np.ones(len(F["y"])), F["g"], F["lq"], F["lp"], F["ls"]] if base is None else [np.ones(len(F["y"])), base]
    if recent:
        cols.append(F["gr"])
    for s in scores:
        cols += [F[s].astype(float), F["I" + s].astype(float)]
    return np.column_stack(cols)


def model_ll(F, base=None, recent=False) -> tuple[dict, dict]:
    """Cross-fitted per-target log-likelihood of every model (fit on one inner fold, scored on the other) and each
    score's coefficient (mean over the two fits). base: an optional external logit (K16's forecast) replacing g's terms."""
    y = F["y"].astype(float)
    out, coef = {}, {}
    for m, sc in MODELS.items():
        X = design(F, sc, base, recent)
        ll = np.zeros(len(y))
        cs = []
        for f in (0, 1):
            tr = F["fold"] != f
            b = _logistic(X[tr], y[tr])
            te = ~tr
            ll[te] = _ll(X[te], b, y[te])
            cs.append(b)
        out[m] = ll
        k0 = (5 if base is None else 2) + int(recent)
        coef[m] = {s: float(np.mean([c[k0 + 2 * i] for c in cs])) for i, s in enumerate(sc)}
    return out, coef


def subsets(F) -> dict:
    return {"ALL": np.ones(len(F["y"]), bool),
            "NEAR_COVAR": F["ICOVAR1"] == 1,
            "ALLD_COVAR": (F["ICOVAR1"] == 1) & (F["ICOVAR2"] == 1) & (F["ICOVAR3"] == 1),
            "NEAR_LLM": F["ILLM1"] == 1,
            "ALLD_LLM": (F["ILLM1"] == 1) & (F["ILLM2"] == 1) & (F["ILLM3"] == 1),
            "CUWM": F["modmet"],
            "COLDMOD": ~F["modmet"]}


CONTRASTS = {   # name: (model a, model b, subset): gain of a over b in nats per target
    "COVAR-NEAR": ("COVAR1", "G0", "NEAR_COVAR"),
    "COVAR-D1": ("COVAR1", "G0", "ALLD_COVAR"),
    "COVAR-D2": ("COVAR2", "G0", "ALLD_COVAR"),
    "COVAR-D3": ("COVAR3", "G0", "ALLD_COVAR"),
    "LLM-NEAR": ("LLM1", "G0", "NEAR_LLM"),
    "LLM-D1": ("LLM1", "G0", "ALLD_LLM"),
    "LLM-D3": ("LLM3", "G0", "ALLD_LLM"),
    "MOD-NEAR": ("MOD", "G0", "CUWM"),
    "COVAR-ALL": ("COVAR", "G0", "ALL"),
    "LLM-ALL": ("LLM", "G0", "ALL"),
    "MOD-ALL": ("MOD", "G0", "ALL"),
    "COVAR-OVER-MOD": ("COVAR", "MOD", "ALL"),
    "COVAR-OVER-MOD|CUWM": ("COVAR", "MOD", "CUWM"),
    "COVAR-OVER-MOD|COLDMOD": ("COVAR", "MOD", "COLDMOD"),
    "COVAR+MOD-OVER-MOD": ("COVAR+MOD", "MOD", "ALL"),
    "COVAR-OVER-LLM": ("COVAR", "LLM", "ALL"),
}
DIFFS = {"COVAR-DECAY": ("COVAR-D1", "COVAR-D3"), "LLM-DECAY": ("LLM-D1", "LLM-D3")}


def learner_sums(F, LL, sub) -> dict:
    """Per-learner sums of each contrast's gain and its target count, on subsets fixed by the REAL maps (so a deranged
    map is scored on the same targets)."""
    lu, li = np.unique(F["u"], return_inverse=True)
    nl = len(lu)
    out = {"_lu": lu}
    for name, (a, b, s) in CONTRASTS.items():
        g = np.where(sub[s], LL[a] - LL[b], 0.0)
        out[name] = (np.bincount(li, g, nl), np.bincount(li, sub[s].astype(float), nl))
    return out


def derange_graph(G, perm) -> dict:
    """The same maps with unit labels permuted (family-matched: perm keeps every unit in its coverage family)."""
    ix = np.ix_(perm, perm)
    return {"COVAR": G["COVAR"][ix], "LLM": G["LLM"][ix], "MOD": G["MOD"][ix]}


CONTROL = "family"   # default control; "family" (registered 14 Dec) | "exposure" (AMENDMENT 2) | "unit"
BLOCK = 6                                                # matched-block size of the exposure-matched derangement


def unit_exposure(e) -> np.ndarray:
    """Exposure only (no answer read): per unit, log(1 + learners who met it), its curriculum position (median over those
    learners of the unit's first-encounter rank among the learner's units, scaled to [0, 1]) and its answer volume
    (mean over those learners of log answers on it). A unit nobody met gets position .5 and volume 0."""
    if "_ucov" in e:
        return e["_ucov"]
    fi = e["fi"]
    met = fi < np.iinfo(np.int64).max
    cov = met.sum(0)
    rk = np.full(fi.shape, np.nan)
    for u in range(e["nu"]):
        m = np.flatnonzero(met[u])
        if len(m) == 0:
            continue
        r = np.empty(len(m))
        r[np.argsort(fi[u, m], kind="stable")] = np.arange(len(m))
        rk[u, m] = r / max(len(m) - 1, 1)
    pos = np.array([np.median(rk[met[:, k], k]) if met[:, k].any() else .5 for k in range(e["n"])])
    N = np.zeros((e["nu"], e["n"]))
    for c in range(3):
        ok = e["RN"][:, c] >= 0
        np.add.at(N, (e["U"][ok], e["RN"][ok, c]), 1)
    vol = np.array([np.log(N[met[:, k], k]).mean() if met[:, k].any() else 0.0 for k in range(e["n"])])
    e["_ucov"] = np.column_stack([np.log1p(cov), pos, vol])
    return e["_ucov"]


def authored_forbid(e) -> np.ndarray:
    """Replacements the exposure-matched derangement avoids: a unit sent to itself, into its own module, or to one of its
    LLM hop-1 neighbours would keep the authored map's own structure in its control."""
    mod = e["module"]
    F = (mod[:, None] == mod[None, :]) | knn_graph(llm_view(e))
    np.fill_diagonal(F, True)
    return F


def derangements(e, n_der, seed, kind=None) -> list:
    """n_der derangements of unit labels. kind "family" (and "exposure", whose COVAR and hop 2-3 control it is): within
    coverage-quartile families (rosetta's). kind "unit" (a rival, not adopted: NULL2.md): within blocks of about BLOCK units matched on coverage, curriculum position and answer volume (unit_exposure), never
    into a unit's own module or LLM neighbourhood (shared/controls.matched_derangement)."""
    kind = kind or CONTROL
    rng = np.random.default_rng(seed)
    if kind in ("family", "exposure"):
        fam = RC.families(e)
        return [RC.derangement(fam, rng) for _ in range(n_der)]
    import controls as K
    X, Fb = unit_exposure(e), authored_forbid(e)
    return [K.matched_derangement(X, rng, block=BLOCK, forbid=Fb) for _ in range(n_der)]


def neighbour_exposure(e, G, F, names=("MOD", "LLM", "COVAR")) -> dict:
    """Exposure shape of each target's met neighbour set (no answer read), per map: met neighbours (MOD: same module; LLM
    and COVAR: hop 1), their mean log answers before the target and mean log(1 + rows since last answered). Arrays over
    targets (NaN where no neighbour was met)."""
    U, RN = e["U"], e["RN"]
    n = e["n"]
    start = np.r_[e["start"], len(U)]
    tu, tb, tr = F["u"], F["b"], F["row"]
    nT = len(tr)
    out = {m: {k: np.full(nT, np.nan) for k in ("count", "lans", "lrec")} for m in names}
    adj = {"MOD": G["MOD"].copy(), "LLM": G["LLM"] == 1, "COVAR": G["COVAR"] == 1}
    np.fill_diagonal(adj["MOD"], False)
    learners, pos = np.unique(tu, return_index=True)
    ends = np.r_[pos[1:], nT]
    for li, p0, p1 in zip(learners, pos, ends):
        a, z = start[li], start[li + 1]
        rows = tr[p0:p1] - a
        rn = RN[a:z]
        nrow = z - a
        oh = np.zeros((nrow, n), np.float32)
        for c in range(3):
            ok = rn[:, c] >= 0
            oh[np.flatnonzero(ok), rn[ok, c]] = 1
        cn = np.cumsum(oh, 0)
        last = np.maximum.accumulate(np.where(oh > 0, np.arange(nrow)[:, None], -1), 0)
        Nb = np.where(rows[:, None] > 0, cn[np.maximum(rows - 1, 0)], 0)
        Lb = np.where(rows[:, None] > 0, last[np.maximum(rows - 1, 0)], -1)
        B = tb[p0:p1]
        idx = np.arange(p0, p1)
        for m in names:
            msk = adj[m][B] & (Nb > 0)
            cnt = msk.sum(1)
            has = cnt > 0
            out[m]["count"][idx] = cnt
            out[m]["lans"][idx[has]] = (np.log(np.maximum(Nb, 1)) * msk).sum(1)[has] / cnt[has]
            out[m]["lrec"][idx[has]] = (np.log1p(rows[:, None] - Lb) * msk).sum(1)[has] / cnt[has]
    return out


def evaluate(e, y, G, n_der=20, boot=1000, seed=0, il=None, recent=False, ckpt=None, control=None) -> dict:
    """Every contrast on the real maps and on n_der family-matched derangements of them (one permutation of unit labels
    applied to all maps at once). EXCESS = real gain minus the mean deranged gain, per learner (the derangement carries
    every map-free artefact: a score built from any set of met units corrects g's shrinkage a little). p = (1 + #
    deranged >= real) / (n_der + 1). Interval: learner bootstrap of the real-minus-deranged per-learner sums."""
    il = item_logit(e, y) if il is None else il
    F = targets(e, y, G, il)
    LL, coef = model_ll(F, recent=recent)
    sub = subsets(F)
    real = learner_sums(F, LL, sub)
    lu = real["_lu"]
    nl = len(lu)
    dsum = {k: np.zeros(nl) for k in CONTRASTS}
    dpts = {k: [] for k in CONTRASTS}
    dcoef = []
    done = 0
    if ckpt is not None and Path(ckpt).exists():           # resume: per-learner sums of the derangements done so far
        import pickle
        st = pickle.loads(Path(ckpt).read_bytes())
        assert st["n_der"] == n_der and st["seed"] == seed and np.array_equal(st["lu"], lu)
        dsum, dpts, dcoef, done = st["dsum"], st["dpts"], st["dcoef"], st["done"]
    kind = control or CONTROL
    fallback = {}
    for i, perm in enumerate(derangements(e, n_der, seed + 7, kind="family" if kind == "exposure" else kind)):
        if kind == "exposure":                     # rng state advances per draw: resume reproduces it
            sub_i = {"G": G, "rng": np.random.default_rng([seed + 11, i]), "forbid": authored_forbid(e)}
        if i < done:
            continue
        Fd = targets(e, y, derange_graph(G, perm), il, subst=sub_i if kind == "exposure" else None)
        if kind == "exposure":
            for kk, vv in Fd["_fallback"].items():
                fallback[kk] = fallback.get(kk, 0) + vv
        LLd, cd = model_ll(Fd, recent=recent)
        assert np.array_equal(Fd["row"], F["row"])
        ds = learner_sums(Fd, LLd, sub)
        assert np.array_equal(ds["_lu"], lu)
        dcoef.append(cd)
        for k in CONTRASTS:
            dsum[k] += ds[k][0] / n_der
            dpts[k].append(ds[k][0].sum() / max(ds[k][1].sum(), 1))
        if ckpt is not None and ((i + 1) % 10 == 0 or i + 1 == n_der):
            import pickle
            tmp = Path(str(ckpt) + ".tmp")
            tmp.write_bytes(pickle.dumps({"n_der": n_der, "seed": seed, "lu": lu, "dsum": dsum, "dpts": dpts,
                                          "dcoef": dcoef, "done": i + 1}))
            os.replace(tmp, ckpt)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(nl, np.full(nl, 1 / nl), size=boot).astype(float)
    out = {"n_learners": int(nl), "n_targets": int(len(F["y"])), "n_der": n_der,
           "subset_n": {k: int(v.sum()) for k, v in sub.items()}, "coef": coef,
           "coef_der_mean": {m: {s: float(np.mean([c[m][s] for c in dcoef])) for s in coef[m]} for m in coef},
           "control": kind, "subst_fallback": fallback if kind == "exposure" else None}
    draws = {}
    for k in CONTRASTS:
        sg, sn = real[k]
        pt = sg.sum() / max(sn.sum(), 1)
        ex = (sg - dsum[k]).sum() / max(sn.sum(), 1)
        bd = (W @ (sg - dsum[k])) / np.maximum(W @ sn, 1)
        draws[k] = bd
        out[k] = {"gain": float(pt), "excess": float(ex), "der_mean": float(np.mean(dpts[k])),
                  "ci": [float(np.quantile(bd, .025)), float(np.quantile(bd, .975))],
                  "p": float((1 + sum(d >= pt for d in dpts[k])) / (n_der + 1)), "n": int(sn.sum())}
        draws[k + "_pts"] = np.array(dpts[k])
    for k, (a, b) in DIFFS.items():
        pt = out[a]["gain"] - out[b]["gain"]
        dp = draws[a + "_pts"] - draws[b + "_pts"]
        bd = draws[a] - draws[b]
        out[k] = {"gain": float(pt), "excess": float(out[a]["excess"] - out[b]["excess"]), "der_mean": float(dp.mean()),
                  "ci": [float(np.quantile(bd, .025)), float(np.quantile(bd, .975))],
                  "p": float((1 + (dp >= pt).sum()) / (n_der + 1)), "n": out[a]["n"]}
    return out


# ================================================================================================ floor worlds
def kernel(Z, h=.5, nugget=.4) -> np.ndarray:
    d2 = ((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1)
    K = np.exp(-d2 / (2 * h * h))
    return nugget * np.eye(len(Z)) + (1 - nugget) * K


def chain(order, lam=3.0, share=.8) -> np.ndarray:
    """A structure that crosses modules: units on a random line (order), correlation share * exp(-|i - j| / lam)."""
    pos = np.empty(len(order))
    pos[order] = np.arange(len(order))
    return (1 - share) * np.eye(len(order)) + share * np.exp(-np.abs(pos[:, None] - pos[None, :]) / lam)


def alloc_scores(e) -> np.ndarray:
    """Exposure only: each learner's log answers on each unit, two-way centred over met entries (learner and unit main
    effects out), ZCA-whitened across units so that the result carries no cross-unit correlation, standardised per unit.
    An allocation world ties node ability to it: practice volume tracks node-specific ability, with no structure."""
    if "alloc" in _C:
        return _C["alloc"]
    N = np.zeros((e["nu"], e["n"]))
    for c in range(3):
        ok = e["RN"][:, c] >= 0
        np.add.at(N, (e["U"][ok], e["RN"][ok, c]), 1)
    met = N > 0
    Z = np.where(met, np.log1p(N), 0.0)
    for _ in range(10):
        Z = np.where(met, Z - (Z.sum(1) / np.maximum(met.sum(1), 1))[:, None], 0)
        Z = np.where(met, Z - (Z.sum(0) / np.maximum(met.sum(0), 1))[None, :], 0)
    S = np.cov(Z, rowvar=False) + 1e-3 * np.eye(e["n"])
    w, V = np.linalg.eigh(S)
    Wz = V @ np.diag(1 / np.sqrt(w)) @ V.T
    Zt = Z @ Wz
    sd = Zt.std(0)
    Zt = np.where(sd > 1e-9, (Zt - Zt.mean(0)) / np.maximum(sd, 1e-9), 0.0)
    r = np.array([np.corrcoef(Z[met[:, k], k], Zt[met[:, k], k])[0, 1] if met[:, k].sum() > 5 else np.nan
                  for k in range(e["n"])])
    _C["alloc"] = (Zt, float(np.nanmedian(r)))
    return _C["alloc"]


def simulate(e, w: dict, seed: int, return_theta: bool = False):
    """Synthetic answers on the real exposure: eta = g + g_growth log(1 + prior answers) - b_item + mean over the row's
    units of theta[u, unit]; theta = theta_sd (sqrt(1 - rho^2) L eps + rho * alloc score), L the Cholesky-like root of
    Sigma (identity when absent)."""
    rng = np.random.default_rng(seed)
    n, nu = e["n"], e["nu"]
    g = rng.normal(0, w.get("g_sd", 1.0), nu)
    b = rng.normal(-1.4, 1.0, e["nq"])
    Sg = w.get("Sigma")
    if Sg is None:
        th = rng.normal(size=(nu, n))
    else:
        ev, V = np.linalg.eigh((Sg + Sg.T) / 2)
        th = rng.normal(size=(nu, n)) @ (V * np.sqrt(np.clip(ev, 0, None))).T
        th /= np.sqrt(np.clip(np.diag(Sg), 1e-9, None))[None, :]
    rho = w.get("rho", 0.0)
    if rho:
        Zt, _ = alloc_scores(e)
        th = math.sqrt(1 - rho * rho) * th + rho * Zt
    th *= w.get("theta_sd", 0.0)
    RN, U = e["RN"], e["U"]
    nn = (RN >= 0).sum(1)
    eta = g[U] - b[e["Q"]] + w.get("g_growth", 0.1) * np.log1p(e["prior"])
    eta += sum(np.where(RN[:, c] >= 0, th[U, np.maximum(RN[:, c], 0)], 0.0) for c in range(3)) / nn
    y = (rng.random(len(U)) < 1 / (1 + np.exp(-eta))).astype(np.int8)
    return (y, th) if return_theta else y


def thin(e, th, gamma: float, seed: int) -> np.ndarray:
    """Allocation to stronger learners on the real exposure (transfer's world c2, in exposure form): every learner's
    first row on each unit is kept; each later row is kept with probability sigmoid(gamma * mean theta of its units),
    so practice volume on a unit tracks that unit's ability while abilities stay as the world draws them. Returns the
    row mask."""
    rng = np.random.default_rng(seed)
    RN, U = e["RN"], e["U"]
    rows = np.arange(len(U))
    first = np.zeros(len(U), bool)
    first[e["fi"][e["ev_u"], e["ev_b"]]] = True
    nn = (RN >= 0).sum(1)
    tm = sum(np.where(RN[:, c] >= 0, th[U, np.maximum(RN[:, c], 0)], 0.0) for c in range(3)) / nn
    keep = first | (rng.random(len(U)) < 1 / (1 + np.exp(-gamma * tm)))
    return keep


def subset(e, keep) -> dict:
    """The exposure restricted to the kept rows, re-indexed (learners keep their codes, roles and folds)."""
    f = {"grain": e["grain"], "nodes": e["nodes"], "n": e["n"], "U": e["U"][keep], "Q": e["Q"][keep], "D": e["D"][keep],
         "raw": e["raw"][keep], "QN": e["QN"], "nu": e["nu"], "nq": e["nq"], "line": e["line"][keep], "uids": e["uids"],
         "eval": e["eval"], "fold": e["fold"], "module": e["module"]}
    assert np.all(np.isin(np.arange(e["nu"]), f["U"])), "every learner keeps a row"
    RC._index(f)
    return f


def world_spec(e, arm: str, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n = e["n"]
    mod = e["module"]
    if arm in ("NULL-G",):
        return dict(theta_sd=TH)
    if arm == "ALLOC":
        return dict(theta_sd=TH, thin=GAMMA)
    if arm in ("STRUCT-R", "WEAK-R", "ALLOC+STRUCT"):
        S = chain(rng.permutation(n))
        sd = {"STRUCT-R": TH, "WEAK-R": TH / 2, "ALLOC+STRUCT": TH}[arm]
        return dict(theta_sd=sd, Sigma=S, thin=GAMMA if arm == "ALLOC+STRUCT" else 0.0)
    if arm == "STRUCT-LLM":
        Z = llm_positions(e)
        return dict(theta_sd=TH, Sigma=kernel(Z))
    if arm == "MODULE":
        Bm = (mod[:, None] == mod[None, :]).astype(float)
        return dict(theta_sd=TH, Sigma=.4 * np.eye(n) + .6 * Bm)
    raise KeyError(arm)


def llm_positions(e, d=3) -> np.ndarray:
    """The real LLM view's leading classical-MDS coordinates (d = 3), standardised: structure aligned with the real
    LLM graph."""
    W = np.nan_to_num(llm_view(e))
    n = len(W)
    J = np.eye(n) - 1 / n
    B = J @ W @ J
    ev, V = np.linalg.eigh((B + B.T) / 2)
    Z = V[:, -d:] * np.sqrt(np.clip(ev[-d:], 0, None))
    return (Z - Z.mean(0)) / Z.std(0)


def run_world(e, arm: str, seed: int, boot: int = 1000, n_der: int = 20, recent: bool = False,
              control=None) -> dict:
    w = world_spec(e, arm, seed)
    y, th = simulate(e, w, seed + 1, return_theta=True)
    if w.get("thin"):
        keep = thin(e, th, w["thin"], seed + 3)
        e, y = subset(e, keep), y[keep]
    G = graphs(e, y)
    g = evaluate(e, y, G, n_der=n_der, boot=boot, seed=seed + 2, recent=recent, control=control)
    g.update({"arm": arm, "seed": seed, "acc": float(y.mean()), "rows": int(len(y)), "covar_edges": G["covar_edges"],
              "covar_finite": G["covar_finite"]})
    if w.get("Sigma") is not None:
        # how well the estimated COVAR graph recovers the planted structure: mean planted correlation at each hop
        S = w["Sigma"]
        g["planted_by_hop"] = {str(d): float(S[(G["COVAR"] == d)].mean()) if (G["COVAR"] == d).any() else None
                               for d in (1, 2, 3)}
    return g
