"""The formal screen for unit-fade (shared/formal_screen.py; docs/specs/FORMAL-SCREEN.md). Written and run before the
floor and before any real EVAL answer was read for this study (results_read "none": the calibration and pilot worlds on
spent seeds are synthetic answers on XES3G5M TRAIN's real exposure; transfer-future's published B17-D0 coefficient .675
is the only real number used, as the calibration target).

Hypothesis on fadecore.py (CODE-VERIFIED):
  H1 unit_age equals a brute-force loop: for each row and slot, the seconds since the learner's previous answer on that
     unit in any slot, -1 on a first answer or an empty slot;
  H2 durable_eta equals a brute-force loop: the mean over the row's units of th[u, k] x 2^(-age/h), 1 on a first answer;
     and h = infinity gives th[u, k] with no age dependence;
  H3 no leakage across the gap: a target's X0L and g50 (and fcore's base features) are unchanged when its learner's
     answers from the gap on, and every other EVAL learner's answers, are redrawn (item logits come from MAP learners);
  H4 the verdict rule is signed: FADE never passes with delta_lo <= 0 or beta_lo <= 0; negated passing stats never pass;
     RISE only when delta_hi < 0; no floor (H* None) gives UNANSWERABLE: FLOOR whatever the stats;
  H5 the fit reads the direction: on synthetic targets whose X0L weight is planted larger at short ages (fade), delta's
     lower end is > 0; planted larger at long ages (rise), delta's upper end is < 0; planted flat, the interval covers 0;
  H6 the learner-clustered sandwich covers: on synthetic clustered logistic data with a learner effect, the 95% interval
     of a planted coefficient covers it in >= 85% of draws (the plain-model interval is the one that undercovers);
  H7 _hash_normal is a function of its key (equal keys equal values) and is standard normal across keys.
Z3 (SOLVER-PROVED): the FADE pass region (beta_lo > 0, delta_lo > 0) and its complement are satisfiable; no pass with
  delta_lo <= 0; no pass with beta_lo <= 0.
Calls: the study's own FADE predictions per floor arm, from the pilot on spent seeds 9720-9721.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(HERE))


def run(results_read: str = "none"):
    import z3
    from hypothesis import strategies as hst
    import feasibility as F
    import formal_screen as FS
    import fadecore as K
    import fade

    scr = FS.Screen("unit-fade", "Does the weight of a learner's own-unit state on first attempts at new items fall with "
                    "the time since the unit was last practised?", "studies/measurement/unit-fade/fade.py",
                    posthoc=False, inputs_matched=True)
    e, ep = K.prepared()
    T = K.FC.P.times(e)
    age = K._cached(e, "age", K.unit_age)
    U, RN = e["U"], e["RN"]
    start = np.r_[e["start"], len(U)]

    def h1(seed):
        r = np.random.default_rng(seed)
        li = int(r.integers(e["nu"]))
        a, z = start[li], start[li + 1]
        last = {}
        for row in range(a, z):
            for c in range(3):
                k = RN[row, c]
                want = -1.0 if k < 0 or k not in last else float(T[row] - T[last[k]])
                if age[row, c] != want:
                    return False
            for c in range(3):
                if RN[row, c] >= 0:
                    last[RN[row, c]] = row
        return True
    scr.tier("hypothesis", "H1 unit_age equals a brute-force loop", FS.property_search(
        h1, hst.integers(0, 10 ** 6), max_examples=40, label="CODE-VERIFIED"))

    def h2(seed):
        r = np.random.default_rng(seed)
        th = r.normal(size=(e["nu"], e["n"]))
        h = float(r.choice([3.0, 7.0, 30.0, 120.0]))
        de = K.durable_eta(e, th, h)
        di = K.durable_eta(e, th, float("inf"))
        rows = r.integers(0, len(U), 300)
        for row in rows:
            ks = [(c, RN[row, c]) for c in range(3) if RN[row, c] >= 0]
            v = np.mean([th[U[row], k] * (1.0 if age[row, c] < 0 else 2 ** (-age[row, c] / (h * K.DAY)))
                         for c, k in ks])
            vi = np.mean([th[U[row], k] for c, k in ks])
            if not (math.isclose(de[row], v, rel_tol=1e-9, abs_tol=1e-12)
                    and math.isclose(di[row], vi, rel_tol=1e-9, abs_tol=1e-12)):
                return False
        return True
    scr.tier("hypothesis", "H2 durable_eta equals a brute-force loop; h infinite has no age dependence",
             FS.property_search(h2, hst.integers(0, 10 ** 6), max_examples=8, label="CODE-VERIFIED"))

    rng0 = np.random.default_rng(0)
    y0 = (rng0.random(len(U)) < .7).astype(np.int8)
    cols = ["X0L", "g50", "g", "lq", "lp", "lgap", "ls", "lnB", "lrB", "age_days"]

    def h3(seed):
        r = np.random.default_rng(seed)
        k = int(r.integers(len(ep["row"])))
        u = ep["u"][k]
        sel = ep["u"] == u
        epu = {kk: v[sel] for kk, v in ep.items()}
        F0 = K.features(e, y0, epu)
        y1 = y0.copy()
        cut, z = ep["gap_row"][k], start[u + 1]
        y1[cut:z] = r.random(z - cut) < .5
        other = e["eval"][U] & (U != u)
        y1[other] = r.random(int(other.sum())) < .5
        F1 = K.features(e, y1, epu)
        j = int(np.flatnonzero(epu["row"] == ep["row"][k])[0])
        return bool(all(np.allclose(F0[c][j], F1[c][j]) for c in cols))
    scr.tier("hypothesis", "H3 no leakage across the gap or from other EVAL learners", FS.property_search(
        h3, hst.integers(0, 10 ** 6), max_examples=12, label="CODE-VERIFIED"))

    def h4(seed):
        r = np.random.default_rng(seed)
        bl, dl = float(r.uniform(.001, 1)), float(r.uniform(.001, 1))
        good = {"beta_lo": bl, "delta_lo": dl, "delta_hi": dl + float(r.uniform(0, 1))}
        neg = {"beta_lo": -bl, "delta_lo": -dl - 1, "delta_hi": -dl}
        d0 = dict(good, delta_lo=-float(r.uniform(0, 1)))
        b0 = dict(good, beta_lo=-float(r.uniform(0, 1)))
        z0 = dict(good, delta_lo=0.0)
        h = int(r.choice([7, 15, 30]))
        return bool(fade.call(good) and not fade.call(neg) and not fade.call(d0) and not fade.call(b0)
                    and not fade.call(z0)
                    and fade.verdict(good, h) == fade.PASS.format(H=h)
                    and fade.verdict(neg, h) == fade.NOWEIGHT
                    and fade.verdict(dict(neg, beta_lo=bl), h) == fade.RISE
                    and fade.verdict(d0, h) in (fade.FAIL.format(H=h), fade.RISE)
                    and fade.verdict(good, None) == fade.NOFLOOR)
    scr.tier("hypothesis", "H4 the verdict rule is signed", FS.property_search(
        h4, hst.integers(0, 10 ** 6), max_examples=200, label="CODE-VERIFIED"))

    def synth(r, kind, nl=4000, per=40):
        """Synthetic targets: X0L ~ N(0, .3), weight w(age) on it; base features noise; learner effects."""
        n = nl * per
        u = np.repeat(np.arange(nl), per)
        agd = np.exp(r.uniform(np.log(1), np.log(200), n))
        w = {"fade": 2.0 * np.exp2(-agd / 15), "rise": 2.0 * (1 - np.exp2(-agd / 15)), "flat": np.full(n, 1.0)}[kind]
        Fd = {k: r.normal(size=n) for k in ("g", "lq", "lp", "lgap", "ls", "lnB", "lrB", "g50")}
        Fd["X0L"] = r.normal(0, .3, n)
        Fd["age_days"] = agd
        Fd["u"] = u
        Fd["fold"] = (u % 2).astype(np.int8)
        eta = -.5 + .3 * Fd["g"] + w * Fd["X0L"] + r.normal(0, .5, nl)[u]
        Fd["y"] = (r.random(n) < 1 / (1 + np.exp(-eta))).astype(np.int8)
        return Fd

    def h5(seed):
        r = np.random.default_rng(seed)
        f, ri, fl = K.fit(synth(r, "fade")), K.fit(synth(r, "rise")), K.fit(synth(r, "flat"))
        se_fl = (fl["delta_ci"][1] - fl["delta_ci"][0]) / (2 * K.Z)
        return bool(f["delta_ci"][0] > 0 and ri["delta_ci"][1] < 0 and abs(fl["delta"]) < 3 * se_fl)
    scr.tier("hypothesis", "H5 the fit reads the direction (fade, rise, flat)", FS.property_search(
        h5, hst.integers(0, 10 ** 6), max_examples=6, label="CODE-VERIFIED"))

    def gen(r, nl, per=25):
        u = np.repeat(np.arange(nl), per)
        x = r.normal(size=nl * per) + r.normal(size=nl)[u]
        eta = -.3 + .5 * x + r.normal(0, 1.0, nl)[u]
        y = (r.random(len(u)) < 1 / (1 + np.exp(-eta))).astype(float)
        return np.column_stack([np.ones(len(u)), x]), y, u
    Xt, yt, _ = gen(np.random.default_rng(1), 200000)
    truth = float(K.C._logistic(Xt, yt)[1])     # the population-averaged slope, from one large draw

    def h6(seed):
        r = np.random.default_rng(seed)
        cover = 0
        for i in range(40):
            X, y, u = gen(r, 400)
            b = K.C._logistic(X, y)
            se = math.sqrt(K.sandwich(X, y, b, u)[1, 1])
            cover += abs(b[1] - truth) <= K.Z * se
        return cover / 40 >= .85
    scr.tier("hypothesis", "H6 the clustered sandwich covers a planted coefficient", FS.property_search(
        h6, hst.integers(0, 10 ** 6), max_examples=3, label="CODE-VERIFIED"))

    def h7(seed):
        r = np.random.default_rng(seed)
        a = r.integers(0, 10 ** 6, 200000)
        b = r.integers(0, 200, 200000)
        z1, z2 = K._hash_normal(a, b, seed), K._hash_normal(a.copy(), b.copy(), seed)
        z3_ = K._hash_normal(a, b + 1, seed)
        return bool(np.array_equal(z1, z2) and abs(z1.mean()) < .01 and abs(z1.std() - 1) < .01
                    and abs(np.corrcoef(z1, z3_)[0, 1]) < .01)
    scr.tier("hypothesis", "H7 _hash_normal is a keyed standard normal", FS.property_search(
        h7, hst.integers(0, 10 ** 6), max_examples=10, label="CODE-VERIFIED"))

    bl, dl = z3.Reals("beta_lo delta_lo")
    passes = z3.And(bl > 0, dl > 0)
    chk = {}
    for name, extra, want in (("pass reachable", passes, "sat"), ("fail reachable", z3.Not(passes), "sat"),
                              ("no pass with delta_lo <= 0", z3.And(passes, dl <= 0), "unsat"),
                              ("no pass with beta_lo <= 0", z3.And(passes, bl <= 0), "unsat")):
        so = z3.Solver()
        so.add(extra)
        res = str(so.check())
        chk[name] = {"check": res, "pass": res == want, "label": "SOLVER-PROVED"}
    scr.tier("z3", "verdict rule regions", chk)

    pl = json.loads((HERE / "out/pilot.json").read_text())
    conds = [F.ge("beta_lo", 1e-12), F.ge("delta_lo", 1e-12)]
    for arm in fade.ARMS:
        x = [pl[f"{arm}|{s}"]["stats"] for s in fade.PILOT_SEEDS]
        rg = {k: (min(v[k] for v in x), max(v[k] for v in x)) for k in ("beta_lo", "delta_lo")}
        exp = "no pass" if arm in fade.NULLS else "pass"
        scr.candidate(f"FADE in {arm} ({exp} expected)", {"arm": arm}, FS.call(rg, conds),
                      {k: list(v) for k, v in rg.items()}, "ILLUSTRATIVE", note="pilot, 2 spent seeds")
    scr.note("No candidate mechanism: the calls are the study's own FADE predictions per floor arm, written before any "
             "real EVAL answer was parsed for this study.")
    return scr.write(HERE / "out", lean=FS.lean_status(None, {}), results_read=results_read)


if __name__ == "__main__":
    print(run())
