"""
Does a learning rate for each learner forecast answers better than one common rate, on ASSISTments 2012-13? LearnerSim's
mechanism record cites the answer ("common rate adequate").

THIS IS A CUT-DOWN COPY of one study's script. It computes that reading and nothing else. The study's other datasets, its
other measures and models, and its registration were removed; the study itself is not published.

DATA. ASSISTments 2012-13, through the loader and the learner sample of state-timescales, which name the file they need. The
data may not be redistributed; only aggregates are written.
MODELS, all on the logit of the reference model's forecast plus a common term in T, the learner's earlier attempts on the
skills (capped):
  M1      the reference: grey-box's skill-local state and static general level
  LV      M1 plus a level for each learner
  LR      LV plus a rate for each learner, times T
  LR-der  LR with T shuffled within the learner (a control of the same size)
READING, held-out learners, at the next answer (H1) and 30 days on (H3): COMMON RATE ADEQUATE when the gain of LR over LV
has its upper bound below BAR, if the check on simulated answers passes (a planted rate is found and a common rate is not).

NEEDS the code of the program's release learning-graph-budget-2026 (version 1.0.1,
https://doi.org/10.5281/zenodo.23488368): set LGB_CODE to its code/ folder.

    python3 learning_rate.py floor     # simulated answers on the data's own structure
    python3 learning_rate.py real
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("LGB_CODE", HERE.parents[2]))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "studies/measurement/grey-box"))
import grey_box as GB  # noqa: E402

G, S, S2 = GB.G, GB.S, GB.S2
OUT = HERE / "out"
SEED = 20261015
T_CAP = 50.0
SIG_A = (0.0, 0.05, 0.1, 0.2, 0.3, 0.5)
SIG_D = (0.0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.08)
GRID = np.array([(sa, sd) for sa in SIG_A for sd in SIG_D])       # (48, 2)
LV_COLS = np.nonzero(GRID[:, 1] == 0)[0]
PLANT_SD = 0.015
BAR = 0.001
ECE_TOL = 0.005
HORIZONS = ("H1", "H3")
PLANTED = tuple(f"p{j}" for j in range(1, 6))
NULLS = tuple(f"n{j}" for j in range(1, 11))
MODELS = ("M1", "LV", "LR", "LR-der")
PASS_OF = {"H1": "one", "H3": "frz"}
MIN_H, MIN_L = 2000, 100
H3_DAYS = 30.0
log = GB.log
jdump = GB.jdump


def opp_count(at):
    Rm = np.where(at.M, at.R, 0)
    return np.minimum((Rm * at.M).sum(1) / at.nS, T_CAP)


def derange_in_learner(at, rng):
    """Index map: each attempt takes another attempt of the same learner (one random cycle per learner);
    learners with a single attempt keep it."""
    perm = np.arange(at.n)
    st = np.r_[0, np.cumsum(np.bincount(at.l, None, at.nl).astype(int))]
    for j in range(at.nl):
        a, b = st[j], st[j + 1]
        if b - a < 2:
            continue
        p = a + rng.permutation(b - a)
        perm[p] = np.roll(p, -1)
    return perm


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p) - np.log1p(-p)


def sig(z):
    return 1.0 / (1.0 + np.exp(-z))


def fit_w(z0, e, y, iters=30):
    """The weight w of logit P = z0 + w e by Newton on the log likelihood; returns (w, loglik)."""
    w = 0.0
    for _ in range(iters):
        p = sig(z0 + w * e)
        g = float(((y - p) * e).sum())
        h = float((p * (1 - p) * e * e).sum()) + 1e-9
        step = g / h
        w += step
        if abs(step) < 1e-8:
            break
    p = np.clip(sig(z0 + w * e), 1e-12, 1 - 1e-12)
    return w, float((y * np.log(p) + (1 - y) * np.log1p(-p)).sum())


def offset_filter(at, z0, F, grid, upd=None, return_ll=False):
    """Per learner a Gaussian over (a_l, delta_l) with prior N(0, diag(grid[g]^2)) for every grid column g.
    F (n, 2): the features of a_l and delta_l. Returns P (n, G) predictive probabilities (as of before each
    attempt), and, with return_ll, the per-learner prequential log likelihood (nl, G)."""
    Gn = len(grid)
    nl = at.nl
    m0 = np.zeros((nl, Gn))
    m1 = np.zeros((nl, Gn))
    v00 = np.tile(grid[:, 0] ** 2, (nl, 1))
    v11 = np.tile(grid[:, 1] ** 2, (nl, 1))
    v01 = np.zeros((nl, Gn))
    P = np.empty((at.n, Gn))
    for idx in at.steps:
        l = at.l[idx]
        f0, f1 = F[idx, 0][:, None], F[idx, 1][:, None]
        mm = z0[idx][:, None] + f0 * m0[l] + f1 * m1[l]
        v = f0 * f0 * v00[l] + 2 * f0 * f1 * v01[l] + f1 * f1 * v11[l]
        kap = np.sqrt(1 + math.pi * v / 8)
        p = np.clip(sig(mm / kap), 1e-9, 1 - 1e-9)
        P[idx] = p
        u = np.ones(len(idx), bool) if upd is None else upd[idx]
        if not u.any():
            continue
        iu, lu = idx[u], l[u]
        p, kk, v = p[u], 1.0 / kap[u], v[u]
        f0, f1 = f0[u], f1[u]
        y = at.y[iu][:, None]
        dP = p * (1 - p) * kk
        d2P = p * (1 - p) * (1 - 2 * p) * kk * kk
        sc = y / p - (1 - y) / (1 - p)
        alpha = dP * sc
        gam = dP * dP * (y / p ** 2 + (1 - y) / (1 - p) ** 2) - d2P * sc
        gam = np.clip(gam, 1e-12, 0.95 / np.maximum(v, 1e-12))
        a00, a01, a11 = v00[lu], v01[lu], v11[lu]
        w0 = a00 * f0 + a01 * f1
        w1 = a01 * f0 + a11 * f1
        m0[lu] = m0[lu] + w0 * alpha
        m1[lu] = m1[lu] + w1 * alpha
        v00[lu] = a00 - w0 * w0 * gam
        v01[lu] = a01 - w0 * w1 * gam
        v11[lu] = a11 - w1 * w1 * gam
    if not return_ll:
        return P
    y = at.y[:, None]
    ll = y * np.log(P) + (1 - y) * np.log1p(-P)
    LLl = np.stack([np.bincount(at.l, ll[:, g], nl) for g in range(Gn)], 1)
    return P, LLl


def fit_c(z0, T_, y):
    """c of logit P = z0 + c T by Newton (fit_w)."""
    return fit_w(z0, T_, y)[0]


class Corpus:
    """The reference model's fit, the fitting sample and the held-out learners."""

    def __init__(self):
        cp = S2.load_assist()
        self.cp = cp
        data = cp.data
        fit = GB.base_fit(cp)
        self.fit, self.K = fit, fit["K"]
        self.s3 = json.loads((ROOT / "studies/measurement/grey-box/out/assist.json").read_text())
        self.fs, _ = S2.fit_sample(fit, data)
        del fit["at_tr"]
        self.te = S.Attempts(data, data.rows("test"))
        for at in (self.fs, self.te):
            at.T = opp_count(at)
        upd, h3 = G.cut_mask(self.te, min_att=20, lead_days=H3_DAYS)
        self.upd = upd
        self.H = {"H1": np.ones(self.te.n, bool), "H3": h3}
        self.testable = {h: bool(m.sum() >= MIN_H and len(np.unique(self.te.l[m])) >= MIN_L) for h, m in self.H.items()}
        self.testable["H1"] = True
        self.y_real = {"fs": self.fs.y.copy(), "te": self.te.y.copy()}
        self.der = {"fs": derange_in_learner(self.fs, np.random.default_rng([SEED, 0, 7001])),
                    "te": derange_in_learner(self.te, np.random.default_rng([SEED, 0, 7002]))}

    def reference(self, at, upd=None):
        return G.run_grey(at, self.fit["pr1"], self.fit["it1"], self.K, upd=upd)["P"]

    def pipeline_check(self):
        """M1's TEST next-answer log loss on real answers equals grey-box's published value (no arm involved)."""
        P = np.clip(self.reference(self.te), 1e-9, 1 - 1e-9)
        y = self.y_real["te"]
        ll = float(-(y * np.log(P) + (1 - y) * np.log1p(-P)).mean())
        pub = float(self.s3["point"]["ans|M1"]["logloss"])
        assert abs(ll - pub) < 1e-4, (ll, pub)
        log(f"   pipeline check: M1 TEST log loss {ll:.7f} = grey-box's {pub:.7f}")
        return {"m1_test_logloss": ll, "s3_published": pub}


def feats(at, der):
    one = np.ones(at.n)
    return np.stack([one, at.T], 1), np.stack([one, at.T[der]], 1)


def fit_arms(C: Corpus):
    fs = C.fs
    P = C.reference(fs)
    z = logit(P)
    c = fit_c(z, fs.T, fs.y)
    z0 = z + c * fs.T
    Fr, Fd = feats(fs, C.der["fs"])
    _, LLr = offset_filter(fs, z0, Fr, GRID, return_ll=True)
    _, LLd = offset_filter(fs, z0, Fd, GRID, return_ll=True)
    tr, td = LLr.sum(0), LLd.sum(0)
    jr = int(np.argmax(tr))
    jv = int(LV_COLS[np.argmax(tr[LV_COLS])])
    jd = int(np.argmax(td))
    return {"c": float(c), "LR": GRID[jr].tolist(), "LV": GRID[jv].tolist(), "LR-der": GRID[jd].tolist(),
            "s_d_hat": float(GRID[jr, 1])}


def forecasts(C: Corpus, prm):
    te = C.te
    out = {}
    Fr, Fd = feats(te, C.der["te"])
    cols = np.array([prm["LV"], prm["LR"], prm["LR-der"]])
    for tag, upd in (("one", None), ("frz", C.upd)):
        P = C.reference(te, upd=upd)
        z0 = logit(P) + prm["c"] * te.T
        out[(tag, "M1")] = P
        Pr = offset_filter(te, z0, Fr, cols[:2], upd=upd)
        out[(tag, "LV")], out[(tag, "LR")] = Pr[:, 0], Pr[:, 1]
        out[(tag, "LR-der")] = offset_filter(te, z0, Fd, cols[2:], upd=upd)[:, 0]
    return out


def score(C: Corpus, Fc, full=False):
    te = C.te
    ev = S2.Boot(te.nl, SEED)
    hs = [h for h in HORIZONS if C.testable[h]]
    for h in hs:
        for m in MODELS:
            ev.add(f"{h}|{m}", S2.Mx(Fc[(PASS_OF[h], m)], te.y, te.l, te.nl, C.H[h], full=full))
    res = {"point": dict(ev.pt), "contrasts": {}}
    for h in hs:
        gr = ev.gain(f"{h}|M1", f"{h}|LR")
        gl = ev.gain(f"{h}|LV", f"{h}|LR")
        gd = ev.gain(f"{h}|LR-der", f"{h}|LR")
        ct = {"gain_ref": gr, "gain_lv": gl, "gain_der": gd,
              "detected": bool(gr["lo"] > 0 and gl["lo"] > 0 and gd["lo"] > 0)}
        if full:
            ct["ece_change"] = ev.gain(f"{h}|M1", f"{h}|LR", "ece", -1)
        res["contrasts"][h] = ct
    return res


def simulate(C: Corpus, at, sd, rng):
    """Answers on a skeleton from M1's generative model at the base fit, plus delta_l T on the logit."""
    a, b, c, d, beta = C.fit["it1"]
    pr = C.fit["pr1"]
    mu, lam, D = pr.mu, G.lam_of(pr), pr.D
    g0 = rng.standard_normal(at.nl)
    u = rng.standard_normal((at.nl, C.K)) * np.sqrt(D)[None, :]
    dl = rng.standard_normal(at.nl) * sd
    Sc = np.where(at.M, at.S, 0)
    L2 = np.broadcast_to(at.l[:, None], Sc.shape)
    th = (mu[Sc] + lam[Sc] * g0[at.l][:, None] + u[L2, Sc]) * at.M
    Sv = th.sum(1) / at.nS + beta * at.x
    i = at.i
    P = c[i] + (d[i] - c[i]) * sig(a[i] * (Sv - b[i]) + dl[at.l] * at.T)
    return (rng.random(at.n) < P).astype(float)


def run_world(C: Corpus, world):
    sd = PLANT_SD if world[0] == "p" else 0.0
    code = int(world[1:]) + {"p": 0, "n": 1000}[world[0]]
    rng = np.random.default_rng([SEED, 0, code])
    C.fs.y = simulate(C, C.fs, sd, rng)
    C.te.y = simulate(C, C.te, sd, rng)
    prm = fit_arms(C)
    res = score(C, forecasts(C, prm))
    return {"world": world, "planted_sd": sd, "fit": prm, "contrasts": res["contrasts"]}


def selftest():
    """The vectorised offset filter against a direct per-learner loop (1e-12); s_d = 0 is LV and s_a = s_d = 0
    is CR exactly; the derangement has no fixed point."""
    class At:
        pass
    rng = np.random.default_rng(3)
    nl = 6
    lens = rng.integers(2, 40, nl)
    at = At()
    at.nl = nl
    at.l = np.repeat(np.arange(nl), lens)
    at.n = len(at.l)
    at.y = (rng.random(at.n) < 0.6).astype(float)
    st = np.r_[True, at.l[1:] != at.l[:-1]]
    at.step = np.arange(at.n) - np.maximum.accumulate(np.where(st, np.arange(at.n), 0))
    order = np.argsort(at.step, kind="stable")
    at.steps = np.split(order, np.cumsum(np.bincount(at.step))[:-1])
    at.T = np.minimum(at.step.astype(float), 12)
    z0 = rng.normal(0.3, 1.0, at.n)
    F = np.stack([np.ones(at.n), at.T], 1)
    grid = np.array([(0.3, 0.05), (0.2, 0.0), (0.0, 0.0), (0.0, 0.1)])
    upd = np.ones(at.n, bool)
    upd[np.nonzero(at.l == 2)[0][3:]] = False
    for U in (None, upd):
        P = offset_filter(at, z0, F, grid, upd=U)
        for gi, (sa, sd) in enumerate(grid):
            for l in range(nl):
                m = np.zeros(2)
                V = np.diag([sa * sa, sd * sd])
                for t in np.nonzero(at.l == l)[0]:
                    f = F[t]
                    mm = z0[t] + f @ m
                    v = f @ V @ f
                    kap = math.sqrt(1 + math.pi * v / 8)
                    p = min(max(1 / (1 + math.exp(-mm / kap)), 1e-9), 1 - 1e-9)
                    assert abs(P[t, gi] - p) < 1e-12, (t, gi, P[t, gi], p)
                    if U is not None and not U[t]:
                        continue
                    y = at.y[t]
                    kk = 1 / kap
                    dP = p * (1 - p) * kk
                    d2P = p * (1 - p) * (1 - 2 * p) * kk * kk
                    sc = y / p - (1 - y) / (1 - p)
                    gam = min(max(dP * dP * (y / p ** 2 + (1 - y) / (1 - p) ** 2) - d2P * sc, 1e-12), 0.95 / max(v, 1e-12))
                    w = V @ f
                    m = m + w * dP * sc
                    V = V - np.outer(w, w) * gam
        assert np.allclose(P[:, 2], sig(z0), atol=1e-12)
    lv = offset_filter(at, z0, F, np.array([(0.2, 0.0)]))[:, 0]
    lv2 = offset_filter(at, z0, np.stack([np.ones(at.n), np.zeros(at.n)], 1), np.array([(0.2, 0.3)]))[:, 0]
    assert np.allclose(lv, lv2, atol=1e-12)
    perm = derange_in_learner(at, np.random.default_rng(0))
    assert np.all(at.l[perm] == at.l)
    multi = np.bincount(at.l)[at.l] > 1
    assert np.all(perm[multi] != np.arange(at.n)[multi])
    log("selftest passes")


def verdict_cell(r, h, floor_pass):
    ct = r["contrasts"][h]
    gr, gl, gd = ct["gain_ref"], ct["gain_lv"], ct["gain_der"]
    sgn = (f"LR minus M1 {gr['est']:+.5f} [{gr['lo']:+.5f}, {gr['hi']:+.5f}]; minus LV {gl['est']:+.5f} "
           f"[{gl['lo']:+.5f}, {gl['hi']:+.5f}]; minus LR-der {gd['est']:+.5f} [{gd['lo']:+.5f}, {gd['hi']:+.5f}] "
           "nats per attempt (positive = the per-learner rate forecasts better)")
    sdh = r["fit"]["s_d_hat"]
    if not floor_pass:
        v = "UNANSWERABLE (FLOOR FAILS)"
        if gl["hi"] < BAR:
            v += " (GAIN BOUNDED BELOW THE BAR)"
        return v, sgn
    lose = ct.get("ece_change", {"lo": -1})["lo"] > ECE_TOL
    if ct["detected"] and gr["est"] >= BAR and gl["est"] >= BAR and sdh > 0 and not lose:
        return f"LEARNING RATE ADDS (rate better than the learner level by {gl['est']:+.4f} [{gl['lo']:+.4f}, {gl['hi']:+.4f}])", sgn
    if gl["hi"] < BAR:
        q = "(RATE WORSE)" if gl["hi"] < 0 else "(RATE BETTER BY LESS THAN THE BAR)" if gl["lo"] > 0 else "(NO DIFFERENCE RESOLVED)"
        v = f"COMMON RATE ADEQUATE {q}"
        if sdh == 0:
            v += " (s_d-hat = 0)"
        return v, sgn
    return "INCONCLUSIVE", sgn


def floor():
    selftest()
    C = Corpus()
    recs = {w: run_world(C, w) for w in PLANTED + NULLS}
    cells = {}
    for h in HORIZONS:
        if not C.testable[h]:
            continue
        det = lambda ws: sum(recs[w]["contrasts"][h]["detected"] for w in ws)  # noqa: E731
        dp, dn = det(PLANTED), det(NULLS)
        cells[h] = {"planted_detected": dp, "null_detected": dn, "passes": bool(dp >= 4 and dn <= 1)}
    OUT.mkdir(exist_ok=True)
    (OUT / "floor.json").write_text(jdump({"cells": cells, "worlds": recs}))
    log(cells)


def real():
    cells = json.loads((OUT / "floor.json").read_text())["cells"]
    selftest()
    C = Corpus()
    C.pipeline_check()
    prm = fit_arms(C)
    r = {**score(C, forecasts(C, prm), full=True), "fit": prm}
    r["reading"] = {h: verdict_cell(r, h, cells[h]["passes"]) if C.testable[h] else ("NOT TESTABLE", "") for h in HORIZONS}
    (OUT / "assist.json").write_text(jdump(r))
    log(r["reading"])


if __name__ == "__main__":
    {"floor": floor, "real": real}[sys.argv[1]]()
