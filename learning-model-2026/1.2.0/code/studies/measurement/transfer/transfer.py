"""Does practice on one skill go with later success on a related skill? Cut-down copy for learning-model-2026.

WHAT IT COMPUTES. The ASSISTments 2012-13 reading, and the detection check, behind one entry of LearnerSim's record
(F-transfer, "every verdict UNCALIBRATED"): the change in the log odds of a correct first answer on a skill per unit of
earlier log-practice on related skills, less the same for matched unrelated skills. The check decides the word
UNCALIBRATED: every real verdict carries it when the check fails.

DATA. ASSISTments 2012-13 skill builders, used under the ASSISTments terms of use and read from the provider's zip, which
shared/paths.py locates; one learner in three, by hash. Two skills are related when they share a Common Core cluster in
skill_ccss_map.json. Only aggregates are written to out/. Item values and matched sets come from training learners, the
estimate from test learners.

HOW. A logistic regression on first answers, holding the general level read before the answer, its precision, the item,
the volume and timing of other practice, the position in the course, mastery and the earlier results on each set. Every
related skill is matched to an unrelated one on order, volume, lag and difficulty, and three sets of placebo skills give
the contrast an arbitrary set would show. Intervals resample learners. The check runs simulated learners with no
transfer, planted transfer, practice given to weaker learners, a general gain from practice, and transfer within a
session only. The verdict strings and thresholds are the full script's. The readings describe association, not cause.

EDITED. Removed: the full script's design text, the second corpus, the randomised check on another dataset, and the
models, worlds and controls that were reported without deciding a verdict. Imports come from the code of
learning-graph-budget-2026 1.0.1 (set LGB_CODE to its code/ folder), which also holds skill_ccss_map.json.

    python3 transfer.py floor | assist        (the check first)
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import json  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
LGB = Path(os.environ.get("LGB_CODE", HERE.parents[2]))
EC = LGB / "studies/measurement/engine-calibration"
GS = LGB / "studies/measurement/graph-state"
for p in (LGB, EC, GS):
    sys.path.insert(0, str(p))
import calibrate as C  # noqa: E402
import gstate as S  # noqa: E402
from shared.controls import check_control_scale  # noqa: E402

OUT = HERE / "out"
SEED = 20261002
BOOT = 200
SESSION_GAP = 1800.0
WEEK = 7 * 86400.0
MIN_PRIOR = 5
MASTERY = 3
TAU2 = 0.5                     # prior variance of a set's deviation from g_hat
N_PLACEBO = 3
NEAREST = 5
POP_SUB = 4000                 # TRAIN learners used for the population features
BANDS = ("SAME SESSION", "WITHIN A WEEK", "LATER")
UNANS_ALL, UNANS_BAND = 500, 300
Z80 = 2.8
T0 = time.time()

SPECIFIC = "SPECIFIC TRANSFER PRESENT"
GENERAL = "GENERAL PRACTICE EFFECT ONLY"
NONE_ = "NO TRANSFER DETECTED"
UNID = "UNIDENTIFIED"
UNANS = "UNANSWERABLE"


def log(*a):
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
    print(f"[{time.time() - T0:7.0f}s {rss:4.1f}GB]", *a, flush=True)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


# ---------------------------------------------------------------- taxonomy

class Taxonomy:
    """fg: fine group (siblings share it), cg: coarse group, elig: the skill can be a target or a set member.
    Related = same fg (k != j); near = same cg, not related; unrelated = another cg."""

    def __init__(self, fg, cg, elig):
        self.fg, self.cg = np.asarray(fg), np.asarray(cg)
        self.elig = np.asarray(elig, bool)
        self.K = len(self.fg)
        self.rel, self.unr = [], []
        ks = np.arange(self.K)
        for j in range(self.K):
            if not self.elig[j]:
                self.rel.append(np.zeros(0, int))
                self.unr.append(np.zeros(0, int))
                continue
            r = (self.fg == self.fg[j]) & (ks != j) & self.elig
            u = (self.cg != self.cg[j]) & self.elig & ~r
            u[j] = False
            self.rel.append(ks[r])
            self.unr.append(ks[u])


def taxonomy_assist(skill_names):
    mp = json.loads((LGB / "studies/measurement/assist2012-direction/out/skill_ccss_map.json").read_text())
    K = len(skill_names)
    fgi, cgi = {}, {}
    fg, cg, elig = np.full(K, -1), np.full(K, -1), np.zeros(K, bool)
    for i, s in enumerate(skill_names):
        e = mp.get(str(s))
        if not e:
            fg[i], cg[i] = -1 - i, -1 - i
            continue
        parts = e["ccss"].split(".")
        clus = ".".join(parts[:3])
        dom = "".join(ch for ch in parts[1] if ch.isalpha())
        fg[i], cg[i] = fgi.setdefault(clus, len(fgi)), cgi.setdefault(dom, len(cgi))
        elig[i] = True
    log(f"ASSISTments taxonomy: {K} skills, {elig.sum()} mapped, {len(fgi)} clusters, "
        f"{len(cgi)} domains")
    return Taxonomy(fg, cg, elig)


# ---------------------------------------------------------------- loaders

def load_assist():
    sys.path.insert(0, str(LGB / "studies/measurement/guessing-gaming"))
    import assist_raw
    a = assist_raw.load(mod=3, keep=0, salt="ec", dedupe=False, with_skill_rows=True, chunksize=500_000)
    a = a[(a.original == 1) & (a.skill_id.notna()) & (a.ts > 0) & (a.ptype >= 0)]
    a = a[a.ptype != assist_raw.PTYPES.index("open_response")]
    a = a.drop_duplicates(["problem_log_id", "skill_id"]).reset_index(drop=True)
    a["y"] = (a.correct == 1).astype(float)
    a["o"] = a.problem_log_id.rank(method="dense").astype(np.int64)
    li, uids = pd.factorize(a.user_id)
    ii, pids = pd.factorize(a.problem_id)
    kk, sk = pd.factorize(a.skill_id)
    pt = a.drop_duplicates("problem_id").set_index("problem_id").ptype.reindex(pids).to_numpy()
    is_mc = pt == assist_raw.PTYPES.index("choose_1")
    data = C.Data(li, ii, kk, a.y.to_numpy(), a.ts.to_numpy(float), a.o.to_numpy(), is_mc, np.where(is_mc, 4, 0),
                  pt.astype(int), np.asarray(uids))
    names = [str(int(s)) for s in sk]
    del a
    return data, names


# ---------------------------------------------------------------- population features (TRAIN)

def population(data, tx: Taxonomy, b_item, rng):
    """f1..f4 per (k, j), the matched-unrelated sets, the placebo sets, positions and fixed-order flags."""
    df = data.df
    tr = ~data.test_l[df.l.to_numpy()]
    lt = np.unique(df.l.to_numpy()[tr])
    if len(lt) > POP_SUB:
        lt = np.sort(rng.choice(lt, POP_SUB, replace=False))
    sel = np.isin(df.l.to_numpy(), lt)
    d = df[sel]
    K = tx.K
    li = np.searchsorted(lt, d.l.to_numpy())
    k = d.k.to_numpy()
    F = np.full((len(lt), K), np.inf)
    r0 = d.r.to_numpy() == 0
    F[li[r0], k[r0]] = d.t.to_numpy()[r0]
    N = np.zeros((len(lt), K))
    np.add.at(N, (li, k), 1.0)
    # k's difficulty: mean b over its items
    ik = pd.DataFrame({"i": df.i.to_numpy(), "k": df.k.to_numpy()}).drop_duplicates()
    f4 = np.bincount(ik.k, b_item[ik.i], K) / np.maximum(np.bincount(ik.k, None, K), 1)
    met = np.isfinite(F)
    f2 = np.where(met.any(0), (np.log1p(N) * met).sum(0) / np.maximum(met.sum(0), 1), 0.0)
    # positions: rank of each skill's first encounter per learner
    order = np.argsort(F, 1, kind="stable")
    Rk = np.empty_like(F)
    Rk[np.arange(len(lt))[:, None], order] = np.arange(K)[None, :]
    Rk[~met] = np.nan
    with np.errstate(all="ignore"):
        pospop = np.nan_to_num(np.nanmedian(Rk, 0) / K, nan=0.5)
    f1 = np.zeros((K, K))
    f1b = np.full((K, K), np.nan)
    f3 = np.full((K, K), np.nan)
    need = [j for j in range(K) if len(tx.rel[j]) and len(tx.unr[j])]
    for j in need:
        mj = met[:, j]
        if not mj.any():
            continue
        Fj = F[mj, j][:, None]
        before = F[mj] < Fj
        f1[:, j] = before.mean(0)
        both = met[mj]
        f1b[:, j] = np.where(both.sum(0) > 0, before.sum(0) / np.maximum(both.sum(0), 1), np.nan)
        lag = np.where(before, np.log1p(np.maximum(Fj - F[mj], 0) / 3600.0), np.nan)
        with np.errstate(all="ignore"):
            f3[:, j] = np.nanmedian(lag, 0) if before.any() else np.nan
    del F, N, Rk, met
    # standardise over candidate pairs
    pk, pj = [], []
    for j in need:
        c = np.r_[tx.rel[j], tx.unr[j]]
        pk.append(c)
        pj.append(np.full(len(c), j))
    pk, pj = np.concatenate(pk), np.concatenate(pj)
    f3fill = np.nanmean(f3[pk, pj]) + 2 * np.nanstd(f3[pk, pj])
    f3 = np.where(np.isnan(f3), f3fill, f3)
    feats = [f1, np.broadcast_to(f2[:, None], (K, K)), f3, np.broadcast_to(f4[:, None], (K, K))]
    mu = [float(f[pk, pj].mean()) for f in feats]
    sd = [float(max(f[pk, pj].std(), 1e-9)) for f in feats]

    def z(ks, j):
        return np.stack([(feats[q][ks, j] - mu[q]) / sd[q] for q in range(4)], 1)

    def match(targets, pool, j):
        out, used = [], set()
        if not len(pool):
            return np.zeros(0, int)
        zp = z(pool, j)
        for kq in targets[np.argsort(-f1[targets, j], kind="stable")]:
            dist = np.sqrt(((zp - z(np.array([kq]), j)) ** 2).sum(1))
            dist[[q for q, c in enumerate(pool) if c in used]] = np.inf
            if not np.isfinite(dist).any():
                break
            c = int(pool[int(np.argmin(dist))])
            used.add(c)
            out.append(c)
        return np.array(out, int)

    U = [np.zeros(0, int)] * K
    P = [[np.zeros(0, int)] * K for _ in range(N_PLACEBO)]
    UP = [[np.zeros(0, int)] * K for _ in range(N_PLACEBO)]
    for j in need:
        R, pool = tx.rel[j], tx.unr[j]
        U[j] = match(R, pool, j)
        zp = z(pool, j)
        for r in range(N_PLACEBO):
            used = set(U[j].tolist())
            pl = []
            for kq in R:
                dist = np.sqrt(((zp - z(np.array([kq]), j)) ** 2).sum(1))
                order_ = [int(pool[q]) for q in np.argsort(dist, kind="stable") if int(pool[q]) not in used]
                if not order_:
                    break
                c = int(rng.choice(order_[:NEAREST]))
                used.add(c)
                pl.append(c)
            P[r][j] = np.array(pl, int)
            pool2 = np.array([c for c in pool if c not in set(pl)], int)
            UP[r][j] = match(P[r][j], pool2, j) if len(pl) else np.zeros(0, int)
    fixed = np.zeros(K, bool)
    for j in need:
        v = f1b[tx.rel[j], j]
        fixed[j] = bool(np.all(np.nan_to_num(v, nan=0.5) >= 0.9) | np.all(np.nan_to_num(v, nan=0.5) <= 0.1))
    bal = {"f1_rel": float(np.mean([f1[tx.rel[j], j].mean() for j in need])),
           "f1_unr": float(np.mean([f1[U[j], j].mean() for j in need if len(U[j])])),
           "f4_rel": float(np.mean([f4[tx.rel[j]].mean() for j in need])),
           "f4_unr": float(np.mean([f4[U[j]].mean() for j in need if len(U[j])])),
           "targets_j": len(need), "fixed_order_j": int(fixed.sum())}
    return dict(U=U, P=P, UP=UP, pospop=pospop, fixed=fixed, need=np.array(need), bal=bal)


# ---------------------------------------------------------------- the TEST sweep

def pad(sets, K):
    w = max([len(s) for s in sets] + [1])
    A = np.full((K, w), -1, np.int64)
    for j, s in enumerate(sets):
        A[j, :len(s)] = s
    return A


def sweep(data, tx: Taxonomy, pop, items):
    """Filter g_hat and per-(learner, skill) practice state over TEST learners in time order; features at
    every target (read before the target's own update)."""
    a_it, b_it, beta = items
    at = S.Attempts(data, data.test_l[data.df.l.to_numpy()])
    nl, K, n = at.nl, tx.K, at.n
    first = np.r_[True, at.l[1:] != at.l[:-1]]
    gap = np.r_[0.0, np.diff(at.t)]
    sess = np.cumsum(first | (gap > SESSION_GAP))
    has = np.zeros(K, bool)
    has[pop["need"]] = True
    has &= np.array([len(u) > 0 for u in pop["U"]])
    j0 = at.S[:, 0]
    is_t = (at.nS == 1) & (at.R[:, 0] == 0) & (at.step >= MIN_PRIOR) & has[np.maximum(j0, 0)]
    specs = {"R": tx.rel, "U": pop["U"]}
    for r in range(N_PLACEBO):
        specs[f"P{r}"], specs[f"UP{r}"] = pop["P"][r], pop["UP"][r]
    padded = {s: pad(v, K) for s, v in specs.items()}
    cnt = np.zeros((nl, K), np.float64)
    last_t = np.full((nl, K), -np.inf)
    last_s = np.full((nl, K), -1, np.int64)
    streak = np.zeros((nl, K), np.int16)
    rsum = np.zeros((nl, K))
    ssum = np.zeros((nl, K))           # score a (y - P) per skill
    isum = np.zeros((nl, K))           # information a^2 P (1 - P) per skill
    m = np.zeros(nl)
    prec = np.ones(nl)
    V = np.zeros(nl)
    nmet = np.zeros(nl)
    tidx = np.nonzero(is_t)[0]
    pos_of = np.full(n, -1)
    pos_of[tidx] = np.arange(len(tidx))
    nt = len(tidx)
    F = {"y": at.y[tidx], "l": at.l[tidx], "j": j0[tidx], "g": np.zeros(nt), 
         "Ig": np.zeros(nt), "eta0": np.zeros(nt), "b": b_it[at.i[tidx]], "V": np.zeros(nt),
         "nmet": np.zeros(nt), "pospop": pop["pospop"][j0[tidx]], "fixed": pop["fixed"][j0[tidx]]}
    for s in specs:
        F[f"n_{s}"] = np.zeros(nt)
        F[f"nb_{s}"] = np.zeros((nt, 3))
        F[f"h_{s}"] = np.zeros(nt)
        F[f"M_{s}"] = np.zeros(nt)
        F[f"r_{s}"] = np.zeros(nt)
        F[f"s_{s}"] = np.zeros(nt)
        F[f"e_{s}"] = np.zeros(nt)
    ai, bi = a_it[at.i], b_it[at.i]
    for idx in at.steps:
        l = at.l[idx]
        tg = idx[is_t[idx]]
        if len(tg):
            lt_, q = at.l[tg], pos_of[tg]
            jt, tt, st = j0[tg], at.t[tg], sess[tg]
            F["g"][q], F["Ig"][q] = m[lt_], np.log(prec[lt_])
            F["eta0"][q] = ai[tg] * (m[lt_] - bi[tg])
            F["V"][q], F["nmet"][q] = V[lt_], nmet[lt_]
            for s, A in padded.items():
                ks = A[jt]
                ok = ks >= 0
                kc = np.where(ok, ks, 0)
                L2 = np.broadcast_to(lt_[:, None], ks.shape)
                c = np.where(ok, cnt[L2, kc], 0.0)
                prac = c > 0
                lt_k = np.where(prac, last_t[L2, kc], -np.inf)
                same = prac & (last_s[L2, kc] == st[:, None])
                dt = tt[:, None] - lt_k
                band = np.where(same, 0, np.where(dt < WEEK, 1, 2))
                F[f"n_{s}"][q] = c.sum(1)
                for bb in range(3):
                    F[f"nb_{s}"][q, bb] = (c * (band == bb)).sum(1)
                anyp = prac.any(1)
                F[f"e_{s}"][q] = anyp
                F[f"h_{s}"][q] = np.where(anyp, np.log1p(np.maximum(tt - lt_k.max(1), 0) / 3600.0), 0.0)
                mast = prac & (np.where(ok, streak[L2, kc], 0) >= MASTERY)
                F[f"M_{s}"][q] = np.where(anyp, mast.sum(1) / np.maximum(prac.sum(1), 1), 0.0)
                F[f"r_{s}"][q] = np.where(anyp, np.where(ok, rsum[L2, kc], 0.0).sum(1) / np.maximum(c.sum(1), 1), 0.0)
                F[f"s_{s}"][q] = (np.where(ok, ssum[L2, kc], 0.0).sum(1)
                                  / (np.where(ok, isum[L2, kc], 0.0).sum(1) + 1.0 / TAU2))
        # filter step (all attempts of this step)
        z = ai[idx] * (m[l] + beta * at.x[idx] - bi[idx])
        P = sigmoid(z)
        y = at.y[idx]
        prec[l] += ai[idx] ** 2 * P * (1 - P)
        m[l] += ai[idx] * (y - P) / prec[l]
        # skill state
        Sm, Mm = at.S[idx], at.M[idx]
        for c_ in range(Sm.shape[1]):
            v = Mm[:, c_]
            if not v.any():
                continue
            lv, kv = l[v], Sm[v, c_]
            nmet[lv] += (at.R[idx][v, c_] == 0)
            cnt[lv, kv] += 1
            last_t[lv, kv] = at.t[idx][v]
            last_s[lv, kv] = sess[idx][v]
            streak[lv, kv] = np.where(y[v] == 1, streak[lv, kv] + 1, 0)
            rsum[lv, kv] += (y - P)[v]
            ssum[lv, kv] += (ai[idx] * (y - P))[v]
            isum[lv, kv] += (ai[idx] ** 2 * P * (1 - P))[v]
        V[l] += 1
    # leakage assertion: a scalar re-run of the filter on 20 learners
    rng = np.random.default_rng(SEED)
    for ll in rng.choice(nl, min(20, nl), replace=False):
        rows = np.nonzero(at.l == ll)[0]
        mm, pp = 0.0, 1.0
        for r_ in rows:
            if is_t[r_]:
                assert abs(F["g"][pos_of[r_]] - mm) < 1e-9, "g_hat must be read before the target's update"
            Pz = 1 / (1 + np.exp(-ai[r_] * (mm + beta * at.x[r_] - bi[r_])))
            pp += ai[r_] ** 2 * Pz * (1 - Pz)
            mm += ai[r_] * (at.y[r_] - Pz) / pp
    # attrition between k and j
    reached = cnt > 0
    nr, nn_, g_r, g_n = 0, 0, [], []
    for j in pop["need"]:
        R = tx.rel[j]
        pr_ = (cnt[:, R] > 0).any(1)
        rj = reached[:, j]
        nr += int((pr_ & rj).sum())
        nn_ += int((pr_ & ~rj).sum())
        g_r.append(m[pr_ & rj])
        g_n.append(m[pr_ & ~rj])
    g_r, g_n = np.concatenate(g_r), np.concatenate(g_n)
    attr = {"pairs_practised_related": nr + nn_, "share_never_reached_j": nn_ / max(nr + nn_, 1),
            "final_g_reached_minus_not": float(g_r.mean() - g_n.mean()) if len(g_n) and len(g_r) else None}
    F["nl"] = nl
    return F, attr


# ---------------------------------------------------------------- the regressions

def logit_fit(X, y, w, ridge=1e-4, iters=25, init=None, scale=None, tol=1e-7, Z=None):
    """Weighted logistic regression by IRLS on standardised columns (column 0 the intercept). scale: fixed
    (mu, sd) for the columns, Z: X already on that scale, init: a starting solution on that scale
    (bootstrap refits warm-start from the point fit). Returns the coefficients on the original scale,
    the scaled solution, the scale and Z."""
    if scale is None:
        mu = np.r_[0.0, X[:, 1:].mean(0)]
        sd = np.r_[1.0, np.maximum(X[:, 1:].std(0), 1e-6)]
    else:
        mu, sd = scale
    if Z is None:
        Z = (X - mu) / sd
        Z[:, 0] = 1.0
    p = Z.shape[1]
    beta = np.zeros(p) if init is None else init.copy()
    lam = ridge * w.sum() * np.r_[0.0, np.ones(p - 1)]
    for _ in range(iters):
        eta = Z @ beta
        P = sigmoid(eta)
        W = w * P * (1 - P) + 1e-12
        g = Z.T @ (w * (y - P)) - lam * beta
        H = (Z * W[:, None]).T @ Z + np.diag(lam)
        step = np.linalg.solve(H, g)
        beta += step
        if np.abs(step).max() < tol:
            break
    b = beta / sd
    b[0] = beta[0] - (beta[1:] * mu[1:] / sd[1:]).sum()
    return b, beta, (mu, sd), Z


def design(F, sR, sU, kind="res", drop=()):
    x = lambda s: np.log1p(F[f"n_{s}"])  # noqa: E731
    Vo = np.log1p(np.maximum(F["V"] - F[f"n_{sR}"] - F[f"n_{sU}"], 0))
    cols = {"1": np.ones(len(F["y"])), "g": F["g"], "Ig": F["Ig"], "eta0": F["eta0"], "b": F["b"], "Vother": Vo,
            "nmet": np.log1p(F["nmet"]), "pospop": F["pospop"]}
    if kind == "band":
        for bb in range(3):
            cols[f"xR{bb}"] = np.log1p(F[f"nb_{sR}"][:, bb])
            cols[f"xU{bb}"] = np.log1p(F[f"nb_{sU}"][:, bb])
    else:
        cols["xR"], cols["xU"] = x(sR), x(sU)
        cols["hR"], cols["hU"] = F[f"h_{sR}"], F[f"h_{sU}"]
    cols["eR"], cols["eU"] = F[f"e_{sR}"], F[f"e_{sU}"]
    cols["MR"], cols["MU"] = F[f"M_{sR}"], F[f"M_{sU}"]
    cols["rR"], cols["rU"] = F[f"s_{sR}"], F[f"s_{sU}"]
    for d in drop:
        cols.pop(d, None)
    names = list(cols)
    return np.stack([cols[c] for c in names], 1), names


def fit_one(F, sR, sU, kind, w, mask=None, drop=(), cache=None):
    """cache: a dict kept per job across bootstrap draws (design matrix, scale, warm start)."""
    if cache is not None and "names" in cache:
        X, names, y = cache["X"], cache["names"], cache["y"]
    else:
        X, names = design(F, sR, sU, kind, drop)
        y = F["y"]
        if mask is not None:
            X, y = X[mask], y[mask]
        if cache is not None:
            cache.update(X=X, names=names, y=y)
    if mask is not None:
        w = w[mask]
    if cache is not None and "init" in cache:
        b = logit_fit(None, y, w, init=cache["init"], scale=cache["scale"], tol=1e-5, Z=cache["Z"])[0]
    else:
        b, beta, scale, Z = logit_fit(X, y, w)
        if cache is not None:
            cache.update(init=beta, scale=scale, Z=Z, X=None)
    c = dict(zip(names, b))
    if kind == "band":
        return {"delta_b": [c[f"xR{q}"] - c[f"xU{q}"] for q in range(3)], "bU_b": [c[f"xU{q}"] for q in range(3)],
                "bR_b": [c[f"xR{q}"] for q in range(3)], "bV": c["Vother"]}
    return {"delta": c["xR"] - c["xU"], "bU": c["xU"], "bR": c["xR"], "lam_g": c["g"], "bV": c["Vother"]}


def estimate(F, boot=BOOT, seed=SEED):
    nl = F["nl"]
    l = F["l"]
    eR = F["e_R"] > 0
    gated = eR & (F["M_R"] >= 1.0)
    ungated = eR & (F["M_R"] < 1.0)
    jobs = {"res": ("R", "U", "res", None, ()),
            "band": ("R", "U", "band", None, ()),
            "gated": ("R", "U", "res", gated, ("MR",)), "ungated": ("R", "U", "res", ungated, ("MR",))}
    for r in range(N_PLACEBO):
        jobs[f"der{r}"] = (f"P{r}", f"UP{r}", "res", None, ())
        jobs[f"derband{r}"] = (f"P{r}", f"UP{r}", "band", None, ())
    rng = np.random.default_rng(seed)
    draws = {k: [] for k in jobs}
    caches = {k: {} for k in jobs}
    point = {}
    for bdraw in range(boot + 1):
        if bdraw == 0:
            w = np.ones(len(l))
        else:
            wl = rng.multinomial(nl, np.full(nl, 1.0 / nl)).astype(float)
            w = wl[l]
        for k, (sR, sU, kind, mask, drop) in jobs.items():
            if mask is not None and mask.sum() < 50:
                continue
            res = fit_one(F, sR, sU, kind, w, mask, drop, cache=caches[k])
            (point.__setitem__(k, res) if bdraw == 0 else draws[k].append(res))
        if bdraw % 50 == 0:
            log(f"   bootstrap draw {bdraw}/{boot}")
    del caches
    return point, draws


def ci(v):
    v = np.asarray(v, float)
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def summarise(F, point, draws):
    """Intervals, the derangement contrast, MDE and verdicts (overall and per band)."""
    def arr(k, key, q=None):
        return np.array([d[key] if q is None else d[key][q] for d in draws[k]])

    out = {"n_targets": int(len(F["y"])), "n_learners": int(F["nl"]),
           "targets_with_related_practice": int((F["e_R"] > 0).sum()),
           "targets_with_unrelated_practice": int((F["e_U"] > 0).sum()),
           "band_targets_with_related": [int((F["nb_R"][:, q] > 0).sum()) for q in range(3)],
           "mean_xR": float(np.log1p(F["n_R"]).mean()), "mean_xU": float(np.log1p(F["n_U"]).mean()),
           "mean_hR_practised": float(F["h_R"][F["e_R"] > 0].mean()) if (F["e_R"] > 0).any() else None,
           "mean_hU_practised": float(F["h_U"][F["e_U"] > 0].mean()) if (F["e_U"] > 0).any() else None,
           "share_gated": float(((F["e_R"] > 0) & (F["M_R"] >= 1)).sum() / max((F["e_R"] > 0).sum(), 1))}
    der_x = float(np.mean([np.log1p(F[f"n_P{r}"]).mean() for r in range(N_PLACEBO)]))
    out["mean_x_placebo"] = der_x
    try:
        out["control_scale"] = check_control_scale({"related": out["mean_xR"], "placebo": der_x}, ["placebo"],
                                                   strict=False)
    except Exception as e:  # report, do not hide
        out["control_scale"] = {"error": str(e)}
    for k in ("res", "gated", "ungated"):
        if k not in point:
            continue
        out[k] = {"delta": point[k]["delta"], "delta_ci": ci(arr(k, "delta")),
                  "bU": point[k]["bU"], "bU_ci": ci(arr(k, "bU")), "bR": point[k]["bR"], "bR_ci": ci(arr(k, "bR")),
                  "lam_g": point[k]["lam_g"], "sd_delta": float(arr(k, "delta").std()),
                  "bV": point[k]["bV"], "bV_ci": ci(arr(k, "bV"))}
    dder = np.mean([arr(f"der{r}", "delta") for r in range(N_PLACEBO)], 0)
    dder_pt = float(np.mean([point[f"der{r}"]["delta"] for r in range(N_PLACEBO)]))
    diff = arr("res", "delta") - dder
    out["der"] = {"delta": dder_pt, "delta_ci": ci(dder), "res_minus_der": point["res"]["delta"] - dder_pt,
                  "res_minus_der_ci": ci(diff)}
    mde = Z80 * out["res"]["sd_delta"]
    out["mde"] = mde
    band = []
    for q in range(3):
        dq = arr("band", "delta_b", q)
        dderq = np.mean([arr(f"derband{r}", "delta_b", q) for r in range(N_PLACEBO)], 0)
        ptq = point["band"]["delta_b"][q]
        pdq = float(np.mean([point[f"derband{r}"]["delta_b"][q] for r in range(N_PLACEBO)]))
        band.append({"band": BANDS[q], "delta": ptq, "delta_ci": ci(dq), "bU": point["band"]["bU_b"][q],
                     "bU_ci": ci(arr("band", "bU_b", q)), "bR": point["band"]["bR_b"][q],
                     "bR_ci": ci(arr("band", "bR_b", q)), "der": pdq,
                     "res_minus_der_ci": ci(dq - dderq), "mde": Z80 * float(dq.std()),
                     "n_with_related": out["band_targets_with_related"][q]})
    out["bands"] = band
    out["verdict"] = verdict(out["res"]["delta_ci"], out["der"]["res_minus_der_ci"], out["res"]["bU_ci"], mde,
                             out["targets_with_related_practice"], UNANS_ALL,
                             out.get("gated", {}).get("delta_ci"), out.get("ungated", {}).get("delta_ci"))
    for b in band:
        b["verdict"] = verdict(b["delta_ci"], b["res_minus_der_ci"], b["bU_ci"], b["mde"], b["n_with_related"],
                               UNANS_BAND, None, None)
    return out


def verdict(dci, dmd_ci, bu_ci, mde, n_rel, n_min, gci, uci):
    if n_rel < n_min:
        return UNANS
    opposite = gci is not None and uci is not None and ((gci[0] > 0 and uci[1] < 0) or (gci[1] < 0 and uci[0] > 0))
    sub_below = any(c is not None and c[1] < 0 for c in (gci, uci))
    if dci[0] > 0 and dmd_ci[0] > 0 and not sub_below:
        return SPECIFIC
    if opposite or (dci[0] > 0 and dmd_ci[0] <= 0):
        return UNID
    if bu_ci[0] > 0:
        return GENERAL
    if dci[1] < 0:
        return UNID
    return f"{NONE_} (MDE = {mde:.3f})"


def run_corpus(name, data, tx, boot=BOOT):
    rng = np.random.default_rng(SEED)
    tr = ~data.test_l[data.df.l.to_numpy()]
    at_tr = S.Attempts(data, tr)
    I = data.I
    c, d = np.zeros(I), np.ones(I)
    log(f"{name}: TRAIN {at_tr.nl:,} learners, {at_tr.n:,} attempts; calibrating items")
    a_it, b_it, _, beta = S.static_items(at_tr, c, d, data.group, I, rounds=4, log=log)
    del at_tr
    pop = population(data, tx, b_it, rng)
    log(f"{name}: population features done; {pop['bal']}")
    F, attr = sweep(data, tx, pop, (a_it, b_it, beta))
    log(f"{name}: {len(F['y']):,} targets over {F['nl']:,} TEST learners; attrition {attr}")
    point, draws = estimate(F, boot=boot)
    out = summarise(F, point, draws)
    out["attrition"] = attr
    out["balance_population"] = pop["bal"]
    out["items"] = {"practice_beta": float(beta), "median_a": float(np.median(a_it))}
    return out


# ---------------------------------------------------------------- synthetic worlds

WORLDS = {"a": {}, "b25": {"tau": 0.25}, "c": {"alloc": "weak"}, "d": {"gen": 0.25},
          "e": {"tau_s": 0.4}}
REQUIRED = ("a", "b25", "c", "d", "e")


def simulate(world, seed, nl=5000):
    cfg = WORLDS[world]
    rng = np.random.default_rng(seed)
    K, G, NI = 60, 15, 8
    grp = np.arange(K) // 4
    ia = np.exp(rng.normal(0, 0.25, (K, NI)))
    ib = rng.normal(-0.3, 0.6, K)[:, None] + rng.normal(0, 0.5, (K, NI))
    g = rng.normal(0, 1, nl)
    u = 0.45 * rng.normal(0, 1, (nl, G))[:, grp] + 0.45 * rng.normal(0, 1, (nl, K))
    gord = np.tile(np.arange(G), (nl, 1))
    for s in range(G - 1):
        sw = rng.random(nl) < 0.3
        gord[sw, s], gord[sw, s + 1] = gord[sw, s + 1], gord[sw, s].copy()
    within = np.argsort(rng.random((nl, G, 4)), 2)
    order = (gord[:, :, None] * 4 + np.take_along_axis(np.broadcast_to(np.arange(4), (nl, G, 4)), within, 2)).reshape(nl, K)
    extra = rng.random(nl) < 0.3
    alive = np.ones(nl, bool)
    cnt = np.zeros((nl, K))
    gsc = np.zeros((nl, G))            # attempts per group in the current session
    V = np.zeros(nl)
    t = np.zeros(nl)
    since_brk = np.zeros(nl)
    brk_len = rng.integers(8, 15, nl)
    sess = np.zeros(nl, np.int64)
    sess_cnt_own = np.zeros((nl, K))     # own attempts on k in the session sess_own_id
    sess_own_id = np.full((nl, K), -1, np.int64)
    rows = []

    def gap_between(n):
        q = rng.random(n)
        return np.where(q < 0.5, rng.uniform(1800, 86400, n), np.where(q < 0.85, rng.uniform(86400, 7 * 86400, n),
                                                                        rng.uniform(7 * 86400, 30 * 86400, n)))

    def new_session(mask):
        n = int(mask.sum())
        if n:
            t[mask] += gap_between(n)
            gsc[mask] = 0
            since_brk[mask] = 0
            brk_len[mask] = rng.integers(8, 15, n)
            sess[mask] += 1

    for blk in range(K):
        if blk:
            alive &= rng.random(nl) > sigmoid(-4.5 - g)
            new_session(alive & (rng.random(nl) < 0.35))
        k = order[:, blk]
        kg = grp[k]
        th0 = g + u[np.arange(nl), k]
        alloc = cfg.get("alloc")
        if alloc == "weak":
            target_n = 3 + rng.poisson(6 * sigmoid(-th0))
        else:
            target_n = None
        ext = np.where(extra, rng.poisson(3, nl), 0)
        streak = np.zeros(nl)
        done_n = np.zeros(nl)
        active = alive.copy()
        mastered_at = np.full(nl, np.inf)
        for step in range(40):
            if not active.any():
                break
            new_session(active & (since_brk >= brk_len))
            idx = np.nonzero(active)[0]
            kk = k[idx]
            own = cnt[idx, kk]
            th = g[idx] + u[idx, kk] + 0.2 * np.log1p(own)
            if "tau" in cfg:
                rel_n = cnt[idx].reshape(len(idx), G, 4).sum(2)[np.arange(len(idx)), kg[idx]] - own
                th = th + cfg["tau"] * np.log1p(rel_n)
            if "tau_s" in cfg:
                own_s = np.where(sess_own_id[idx, kk] == sess[idx], sess_cnt_own[idx, kk], 0)
                th = th + cfg["tau_s"] * np.log1p(gsc[idx, kg[idx]] - own_s)
            if "gen" in cfg:
                th = th + cfg["gen"] * np.log1p(V[idx])
            it = rng.integers(0, NI, len(idx))
            P = sigmoid(ia[kk, it] * (th - ib[kk, it]))
            y = (rng.random(len(idx)) < P).astype(float)
            t[idx] += rng.uniform(30, 120, len(idx))
            rows.append(np.stack([idx, kk * NI + it, kk, y, t[idx].copy(), sess[idx].astype(float)], 1))
            cnt[idx, kk] += 1
            sess_cnt_own[idx, kk] = np.where(sess_own_id[idx, kk] == sess[idx], sess_cnt_own[idx, kk] + 1, 1)
            sess_own_id[idx, kk] = sess[idx]
            gsc[idx, kg[idx]] += 1
            V[idx] += 1
            since_brk[idx] += 1
            done_n[idx] += 1
            streak[idx] = np.where(y == 1, streak[idx] + 1, 0)
            if target_n is None:
                newly = (streak[idx] >= 3) & (done_n[idx] >= 3) & ~np.isfinite(mastered_at[idx])
                mastered_at[idx[newly]] = done_n[idx[newly]]
                stop = (np.isfinite(mastered_at[idx]) & (done_n[idx] >= mastered_at[idx] + ext[idx])) | (done_n[idx] >= 12 + ext[idx])
            else:
                stop = done_n[idx] >= target_n[idx]
            active[idx[stop]] = False
    R = np.concatenate(rows)
    o = np.lexsort((np.arange(len(R)), R[:, 4], R[:, 0]))
    R = R[o]
    li = R[:, 0].astype(np.int64)
    uid = np.array([f"syn{seed}-{i}" for i in range(nl)])
    I = K * NI
    data = C.Data(li, R[:, 1].astype(np.int64), R[:, 2].astype(np.int64), R[:, 3], R[:, 4], np.arange(len(R)),
                  np.zeros(I, bool), np.zeros(I, int), np.zeros(I, int), uid)
    tx = Taxonomy(grp, np.arange(K) // 20, np.ones(K, bool))
    return data, tx


def floor_checks(world, res):
    """(SPECIFIC-family check, GENERAL-family check); None where the world does not test the family."""
    v = res["verdict"]
    bands = [b["verdict"] for b in res["bands"]]
    bad = (SPECIFIC, GENERAL)
    if world in ("a", "c"):
        ok = v not in bad and all(b not in bad for b in bands)
        return ok, ok
    if world == "b25":
        return v == SPECIFIC and 0.125 <= res["res"]["delta"] <= 0.375, None
    if world == "d":
        return v != SPECIFIC and all(b != SPECIFIC for b in bands), v == GENERAL
    if world == "e":
        return bands[0] == SPECIFIC and bands[1] != SPECIFIC and bands[2] != SPECIFIC, None
    return None, None


FLOOR_N = 15000                # TEST about 3,000 learners, ASSISTments' TEST scale


FLOOR_BOOT = 100               # the floor's bootstrap (real runs keep B = 200)


def floor(worlds=None, seeds=(0, 1)):
    OUT.mkdir(exist_ok=True)
    recs = {}
    for w in worlds or WORLDS:
        for sd in (seeds if w in REQUIRED else seeds[:1]):
            data, tx = simulate(w, SEED + 101 * sd + sum(map(ord, w)), nl=FLOOR_N)
            log(f"floor world {w} seed {sd}: {len(data.df):,} rows")
            res = run_corpus(f"world {w}/{sd}", data, tx, boot=FLOOR_BOOT)
            ok = floor_checks(w, res)
            res["bands_brief"] = [(b["band"], b["verdict"], b["delta"]) for b in res["bands"]]
            log(f"floor world {w} seed {sd}: {res['verdict']}; bands {[b['verdict'] for b in res['bands']]}; "
                f"Delta {res['res']['delta']:+.3f} {res['res']['delta_ci']}; bU {res['res']['bU']:+.3f}; "
                f"der {res['der']['delta']:+.3f}; required check: {ok}")
            recs[f"{w}/{sd}"] = {"world": w, "seed": sd, "check": ok, "result": res}
            del data
    spec = [r["check"][0] for r in recs.values() if r["world"] in REQUIRED and r["check"][0] is not None]
    gen = [r["check"][1] for r in recs.values() if r["world"] in REQUIRED and r["check"][1] is not None]
    passes = bool(spec) and all(spec)
    gen_passes = bool(gen) and all(gen)
    out = {"passes": passes, "general_family_passes": gen_passes, "runs": recs, "required": list(REQUIRED)}
    (OUT / "floor.json").write_text(json.dumps(out, indent=1, default=float))
    log(f"FLOOR (specific family) {'PASSES' if passes else 'FAILS'}; general family "
        f"{'PASSES' if gen_passes else 'FAILS'}")
    return out


def real():
    fl = OUT / "floor.json"
    if not fl.exists():
        raise SystemExit("run the floor first")
    flr = json.loads(fl.read_text())
    floor_ok, gen_ok = flr["passes"], flr["general_family_passes"]
    name = "assist"
    data, names = load_assist()
    tx = taxonomy_assist(names)
    log(f"{name}: {len(data.df):,} rows, {len(data.uid):,} learners, {tx.K} skills")
    res = run_corpus(name, data, tx)
    def tagged(v):
        if not floor_ok:
            return v + " (UNCALIBRATED)"
        return v + (" (UNCALIBRATED)" if v == GENERAL and not gen_ok else "")
    res["verdict"] = tagged(res["verdict"])
    for b in res["bands"]:
        b["verdict"] = tagged(b["verdict"])
    res["floor_passes"], res["general_family_passes"] = floor_ok, gen_ok
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=float))
    log(f"{name}: VERDICT {res['verdict']}; bands {[b['verdict'] for b in res['bands']]}")
    return res


if __name__ == "__main__":
    {"floor": floor, "assist": real}[sys.argv[1]]()
