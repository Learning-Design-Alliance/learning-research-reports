"""
E3 ASSIMILATION, study 1: does E3 carry enough uncertainty into a forecast after a long gap, and does an inflation or a
conformal layer fix its weeks-out accuracy intervals? (A review of the methods was
written first; it is not in this package.)

WHY. E3 is an information-form Gaussian assumed-density filter with no process noise: between answers it discounts each
(learner, component)'s evidence by a forgetting factor (methods review section 0). The data-assimilation check of a
filter's forecast uncertainty is the innovation statistic by lead time (Mehra 1970; Desroziers et al. 2005): if the
filter is right, its forecast errors have the variance it predicts. E3 predicts each answer as independent given its
state. Errors shared by a learner's answers are variance E3 does not carry, and
they are what an interval for a learner's accuracy over many answers must hold. Nobody has measured that on real data by
gap, or tried the two cheap fixes the review marks TEST FIRST: an additive variance inflation estimated from the
innovations (adaptive inflation) and a learner-split conformal interval (the LLM-GNN survey's calibration layer; the
estimation scan's 4.3 first study).

DATA. Committed aggregates only: studies/models/e3-decay-rivals/out/agg/<corpus>-real-f<fold>-<arm>.json (written by
that study from the spent corpora assist17 and bridge06; data/data-sources.json ids there). Each holds, per learner of
the held-out fold and per gap stratum (G1 under 1 hour, G3 1-7 days, G4 7 days or more since the learner's previous
answer on the component), n answers, y correct and p the sum of E3's forecast probabilities. No raw corpus is read.
ARM: GAP (E3 as flown: ACT-R decay read before forecasting, the flown gap term; LearnerSim 726e620). LAZY (the library
default) is read beside it, with no verdict. Before registration this file read n and p only (shape and positivity:
assist17 1,533 and bridge06 950 learners with n >= 5 in G4) and, while checking the file layout, the first five bins of
one calibration histogram's y sums; no residual, log loss or y total.

STATISTICS. A learner l in stratum s with n >= 5: pbar = p / n, e = (y - p) / n (accuracy residual), v = pbar (1 - pbar)
/ n (E3's independence variance at its upper bound: the forecasts' own Poisson-binomial variance is sum p_i (1 - p_i) /
n^2 = v - Var_i(p_i) / n <= v, formal screen F1). The shared error on the logit scale:
    tau2_l = (e^2 - v) / (pbar (1 - pbar))^2,   tau2_s = mean over learners (n >= 5) of tau2_l.
tau2 > 0 is error E3's forecasts share within a learner and stratum; using v (not the exact variance) biases tau2 low by
Var_i(p)/n / (pbar(1-pbar))^2, most in the stratum with fewer answers per learner (G4), so DISP and CARRY are conservative.
Intervals for a learner's observed long-gap accuracy x = y / n, alpha = .10 (90%), clipped to [0, 1]:
    RAW   pbar +- 1.645 sqrt(v)                                    (E3's own, as an independence interval)
    INFL  pbar +- 1.645 sqrt(v + (pbar (1 - pbar))^2 tau2_hat)     (additive inflation; tau2_hat = G4's tau2 on the other
                                                                    four folds of the same corpus, floored at 0)
    CONF  pbar +- q_hat sqrt(v)                                    (split conformal, Mondrian by n band: q_hat the
                                                                    ceil((m + 1) .9) / m empirical quantile of |e| / sqrt(v)
                                                                    over the other four folds' learners in the same corpus
                                                                    and n band, m of them)
  Interval score (Gneiting & Raftery 2007): IS = (u - l) + (2 / alpha) (l - x)+ + (2 / alpha) (x - u)+; lower is better.
  n bands: 5-9, 10-19, 20-49, 50+. Cross-fitting: no learner's own outcome sets its interval.
BOOTSTRAP: learners resampled within corpus (folds pooled), B 2000, seed 20261215; the cross-fitted tau2_hat and q_hat
are held fixed. 95% percentile intervals. EPS = 1e-9.

REGISTERED VERDICTS (on the GAP arm, every corpus answerable: >= 200 learners with n >= 5 in G4, and in G1)
  DISP      statistic disp_lo = min over corpora of the lower end of tau2_G4.
            pass "E3'S LONG-GAP FORECAST ERRORS ARE SHARED WITHIN A LEARNER: ITS INDEPENDENCE VARIANCE IS TOO SMALL"
            when disp_lo >= EPS; fail "SHARED LONG-GAP ERROR NOT SHOWN".
  CARRY     statistic carry_lo = min over corpora of the lower end of tau2_G4 - tau2_G1 (sign +: more shared error after
            a long gap than within a session).
            pass "E3 CARRIES TOO LITTLE UNCERTAINTY ACROSS LONG GAPS: SHARED ERROR GROWS FROM UNDER AN HOUR TO A WEEK OR
            MORE" when carry_lo >= EPS; fail "GROWTH OF SHARED ERROR WITH THE GAP NOT SHOWN".
  RAWCOV    statistic rawcov_hi = max over corpora of the upper end of RAW's G4 coverage.
            pass "E3'S RAW WEEKS-OUT ACCURACY INTERVALS UNDER-COVER" when rawcov_hi <= .87; fail "UNDER-COVERAGE OF E3'S
            RAW WEEKS-OUT INTERVALS NOT SHOWN".
  ADOPT-INFL, ADOPT-CONF (the rival rule of 11 Dec 2026, rival X against RAW, on G4): statistics lo_corpus_min = min over
            corpora of the lower end of IS(RAW) - IS(X), and lo_stratum_min = min over corpus x n band of the same.
            pass "<X> ADOPTED FOR E3'S WEEKS-OUT ACCURACY INTERVALS (BETTER THAN RAW ON EVERY CORPUS, NO N-BAND STRATUM
            LOWER END AT OR BELOW -m)" when lo_corpus_min >= EPS and lo_stratum_min >= -m + EPS; fail "<X> NOT ADOPTED
            FOR E3'S WEEKS-OUT ACCURACY INTERVALS".
            m = .05 (interval score, accuracy units). Basis, the stratum's noise at this sample size: in the floor's
            pass world the 5-9 band's 95% interval of IS(RAW) - IS(X) is about +-.04 to .05 wide around a positive mean
            (draws 91200-91207), so a smaller m lets the thinnest band veto a rival that harms nothing; and .05 is about a tenth of RAW's interval width in that band (n 5-9, about .45-.6), so a
            loss inside it moves no accuracy claim across the programme's +-.03 tolerance by itself. (Set to .01 in the
            first draft; changed on the floor's power, before registration and before any real residual.)
            NAMING (registered): if both are adopted, CONF is named when IS(INFL) - IS(CONF) has lower end >= EPS on
            every corpus; INFL otherwise (one parameter per corpus, and it enters E3 as an additive variance term).
SECONDARY (no verdict): the same statistics on LAZY; tau2 in G3; coverage of INFL and CONF by corpus and n band; the
  RAW / INFL / CONF coverage of G1 accuracy.

DETECTION FLOOR (synthetic learners shaped like the real ones; out/floor.json). For each corpus, every real learner's
(n, pbar) in G1 and G4 (GAP arm, n >= 5) is kept; each answer's forecast logit is logit(pbar) + h z_i, z_i ~ N(0, 1)
(h the within-learner forecast spread), the recorded forecast p is the sum of the answers' probabilities, and each
answer is correct with probability sigmoid(forecast logit + b), b ~ N(0, sigma_s^2) shared by the learner's answers in
stratum s (independent between strata). Folds are the real folds. Worlds (h; sigma_G1, sigma_G4):
  EXACT   (0; 0, 0)        every verdict fails: RAW is exact, nothing to inflate.
  HET     (.8; 0, 0)       DISP, CARRY, RAWCOV fail (heterogeneity alone reads as no shared error).
  SHARED  (.8; .7, .7)     DISP, RAWCOV, ADOPT-INFL and ADOPT-CONF pass; CARRY fails.
  GROW    (.8; .3, .8)     CARRY passes.
  SHRINK  (.8; .8, .3)     CARRY fails (the signed check; its unsigned mutation passes there).
  WEAK    (.8; .3, .3)     reported: the floor's detection limit.
  (Resized once before registration, on the power requirement below: at sd .5 ADOPT-INFL's power in SHARED fell short,
  its bridge06 10-19 band's lower end reaching -.013 on one draw while its mean was +.020; the verdicts were not changed.)
POWER (registered requirement, computed before the real read on R = 40 draws of each world, seeds 91000 + r): each
pass verdict passes in its pass world with probability >= .90, and every verdict passes in EXACT and HET with probability
<= .10. If not, the plant (never the verdict or its threshold) is resized before registration, and the record says so.

FORMAL SCREEN (out/formal-screen-*.json; SymPy): F1 mean_i p_i (1 - p_i) = pbar (1 - pbar) - Var_i(p), so v bounds the
exact independence variance from above and tau2 is biased low; F2 the interval score's expected value, for a normal
outcome, is minimised over symmetric intervals at the true 1.645 sd half-width (properness, numerically on a grid).
Calls: DISP PASS .80, CARRY PASS .40, RAWCOV PASS .65, ADOPT-INFL PASS .55, ADOPT-CONF PASS .55.

Not a latent target: every verdict is read off observed answers and E3's forecasts (no state E3 infers), so no
identifiability screen. No held-out or sealed split is read (assist17 and bridge06 are spent). Local, minutes.

    python3 dispersion.py register   # floor + power + feasibility + formal screen + prior (no real residual read)
    python3 dispersion.py read       # out/reading.json, once
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
AGG = ROOT / "studies/models/e3-decay-rivals/out/agg"
sys.path.insert(0, str(ROOT / "shared"))
import feasibility as F  # noqa: E402
import formal_screen as FS  # noqa: E402

CORPORA = ("assist17", "bridge06")
FOLDS = range(5)
ALPHA = 0.10
Z = 1.6448536269514722
EPS = 1e-9
M = 0.05
NMIN = 5
BANDS = ((5, 9), (10, 19), (20, 49), (50, 10 ** 9))
B = 2000
SEED = 20261215
R_POWER = 40
LEDGER = ROOT / "studies/simulation/whole-model/out/ledger/prior-e3-assimilation-dispersion.json"
VERD = {
    "DISP": ("E3'S LONG-GAP FORECAST ERRORS ARE SHARED WITHIN A LEARNER: ITS INDEPENDENCE VARIANCE IS TOO SMALL",
             "SHARED LONG-GAP ERROR NOT SHOWN"),
    "CARRY": ("E3 CARRIES TOO LITTLE UNCERTAINTY ACROSS LONG GAPS: SHARED ERROR GROWS FROM UNDER AN HOUR TO A WEEK OR MORE",
              "GROWTH OF SHARED ERROR WITH THE GAP NOT SHOWN"),
    "RAWCOV": ("E3'S RAW WEEKS-OUT ACCURACY INTERVALS UNDER-COVER",
               "UNDER-COVERAGE OF E3'S RAW WEEKS-OUT INTERVALS NOT SHOWN"),
}
for _x in ("INFL", "CONF"):
    VERD[f"ADOPT-{_x}"] = (f"{_x} ADOPTED FOR E3'S WEEKS-OUT ACCURACY INTERVALS (BETTER THAN RAW ON EVERY CORPUS, NO N-BAND "
                           f"STRATUM LOWER END AT OR BELOW -m)", f"{_x} NOT ADOPTED FOR E3'S WEEKS-OUT ACCURACY INTERVALS")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def sig(x):
    return 1 / (1 + np.exp(-x))


# ------------------------------------------------------------------------------------------------ data
def load(arm="GAP", strata=("G1", "G3", "G4"), outcomes=True):
    """{corpus: {stratum: dict of arrays n, y, p, fold}} for learners with n >= NMIN in that stratum."""
    out = {}
    for c in CORPORA:
        out[c] = {}
        for s in strata:
            cols = {"n": [], "y": [], "p": [], "fold": []}
            for f in FOLDS:
                d = json.loads((AGG / f"{c}-real-f{f}-{arm}.json").read_text())[s]
                n = np.asarray(d["n"], float)
                k = n >= NMIN
                cols["n"].append(n[k])
                cols["p"].append(np.asarray(d["p"], float)[k])
                cols["y"].append(np.asarray(d["y"], float)[k] if outcomes else np.full(k.sum(), np.nan))
                cols["fold"].append(np.full(k.sum(), f))
            out[c][s] = {k: np.concatenate(v) for k, v in cols.items()}
    return out


# ------------------------------------------------------------------------------------------------ statistics
def parts(D):
    n, y, p = D["n"], D["y"], D["p"]
    pb = np.clip(p / n, 1e-6, 1 - 1e-6)
    e = (y - p) / n
    v = pb * (1 - pb) / n
    return pb, e, v, y / n


def tau2_l(D):
    pb, e, v, _ = parts(D)
    return (e * e - v) / (pb * (1 - pb)) ** 2


def band_of(n):
    out = np.full(len(n), -1)
    for i, (a, b) in enumerate(BANDS):
        out[(n >= a) & (n <= b)] = i
    return out


def intervals(D):
    """Per learner (lo, hi) for RAW, INFL, CONF, cross-fitted over folds."""
    pb, e, v, x = parts(D)
    t2 = tau2_l(D)
    bd = band_of(D["n"])
    sc = np.abs(e) / np.sqrt(v)
    res = {k: (np.empty(len(pb)), np.empty(len(pb))) for k in ("RAW", "INFL", "CONF")}
    for f in FOLDS:
        te, tr = D["fold"] == f, D["fold"] != f
        th = max(float(np.mean(t2[tr])), 0.0)
        w = {"RAW": Z * np.sqrt(v[te]), "INFL": Z * np.sqrt(v[te] + (pb[te] * (1 - pb[te])) ** 2 * th)}
        qh = np.empty(te.sum())
        for b in range(len(BANDS)):
            cal = np.sort(sc[tr & (bd == b)])
            m = len(cal)
            k = min(int(math.ceil((m + 1) * (1 - ALPHA))), m) - 1 if m else None
            qh[bd[te] == b] = cal[k] if m else Z
        w["CONF"] = qh * np.sqrt(v[te])
        for a in res:
            res[a][0][te] = np.clip(pb[te] - w[a], 0, 1)
            res[a][1][te] = np.clip(pb[te] + w[a], 0, 1)
    return res, x, bd


def iscore(lo, hi, x):
    return (hi - lo) + (2 / ALPHA) * np.maximum(lo - x, 0) + (2 / ALPHA) * np.maximum(x - hi, 0)


def boot(fn, n, b=B, seed=SEED):
    rng = np.random.default_rng(seed)
    reps = np.array([fn(rng.integers(0, n, n)) for _ in range(b)])
    lo, hi = np.percentile(reps, [2.5, 97.5])
    return float(lo), float(hi)


def corpus_stats(DS, b=B, seed=SEED):
    G1, G4 = DS["G1"], DS["G4"]
    t1, t4 = tau2_l(G1), tau2_l(G4)
    out = {"n_learners": {"G1": int(len(t1)), "G4": int(len(t4))}}
    out["tau2_G4"] = {"mean": float(t4.mean()), **dict(zip(("lo", "hi"), boot(lambda i: t4[i].mean(), len(t4), b, seed)))}
    out["tau2_G1"] = {"mean": float(t1.mean()), **dict(zip(("lo", "hi"), boot(lambda i: t1[i].mean(), len(t1), b, seed)))}
    # carry: independent learner resampling in each stratum's set (same learners mostly, resampled jointly by id would
    # need ids across strata; the aggregates index learners per fold, so pair on (fold, index) where both exist)
    rng = np.random.default_rng(seed + 1)
    reps = [t4[rng.integers(0, len(t4), len(t4))].mean() - t1[rng.integers(0, len(t1), len(t1))].mean() for _ in range(b)]
    out["carry"] = {"mean": float(t4.mean() - t1.mean()), "lo": float(np.percentile(reps, 2.5)),
                    "hi": float(np.percentile(reps, 97.5))}
    iv, x, bd = intervals(G4)
    cov = {a: ((x >= iv[a][0]) & (x <= iv[a][1])).astype(float) for a in iv}
    out["coverage_G4"] = {a: {"mean": float(c.mean()), **dict(zip(("lo", "hi"), boot(lambda i: c[i].mean(), len(c), b, seed)))}
                          for a, c in cov.items()}
    IS = {a: iscore(iv[a][0], iv[a][1], x) for a in iv}
    out["IS_G4"] = {a: float(v.mean()) for a, v in IS.items()}
    out["D"] = {}
    for a in ("INFL", "CONF"):
        d = IS["RAW"] - IS[a]
        st = {"all": {"mean": float(d.mean()), **dict(zip(("lo", "hi"), boot(lambda i: d[i].mean(), len(d), b, seed)))}}
        for k in range(len(BANDS)):
            m = bd == k
            dk = d[m]
            st[f"band{k}"] = ({"n": int(m.sum()), "mean": float(dk.mean()),
                               **dict(zip(("lo", "hi"), boot(lambda i: dk[i].mean(), len(dk), b, seed)))}
                              if m.sum() >= 2 else {"n": int(m.sum())})
        out["D"][a] = st
    d = IS["INFL"] - IS["CONF"]
    out["D_INFL_minus_CONF"] = {"mean": float(d.mean()), **dict(zip(("lo", "hi"), boot(lambda i: d[i].mean(), len(d), b, seed)))}
    out["coverage_by_band"] = {a: {f"band{k}": float(cov[a][bd == k].mean()) if (bd == k).any() else None
                                   for k in range(len(BANDS))} for a in cov}
    return out


def verdict_stats(cs):
    st = {"disp_lo": min(cs[c]["tau2_G4"]["lo"] for c in cs), "carry_lo": min(cs[c]["carry"]["lo"] for c in cs),
          "rawcov_hi": max(cs[c]["coverage_G4"]["RAW"]["hi"] for c in cs)}
    for a in ("INFL", "CONF"):
        st[f"{a}_lo_corpus_min"] = min(cs[c]["D"][a]["all"]["lo"] for c in cs)
        st[f"{a}_lo_stratum_min"] = min(v["lo"] for c in cs for k, v in cs[c]["D"][a].items() if k != "all" and "lo" in v)
    return st


def verdicts(st):
    v = {"DISP": VERD["DISP"][0 if st["disp_lo"] >= EPS else 1],
         "CARRY": VERD["CARRY"][0 if st["carry_lo"] >= EPS else 1],
         "RAWCOV": VERD["RAWCOV"][0 if st["rawcov_hi"] <= 0.87 else 1]}
    for a in ("INFL", "CONF"):
        ok = st[f"{a}_lo_corpus_min"] >= EPS and st[f"{a}_lo_stratum_min"] >= -M + EPS
        v[f"ADOPT-{a}"] = VERD[f"ADOPT-{a}"][0 if ok else 1]
    return v


def passed(v):
    return {k: s == VERD[k][0] for k, s in v.items()}


# ------------------------------------------------------------------------------------------------ floor
WORLDS = {"EXACT": (0.0, 0.0, 0.0), "HET": (0.8, 0.0, 0.0), "SHARED": (0.8, 0.7, 0.7), "GROW": (0.8, 0.3, 0.8),
          "SHRINK": (0.8, 0.8, 0.3), "WEAK": (0.8, 0.3, 0.3)}
PASS_WORLD = {"DISP": "SHARED", "CARRY": "GROW", "RAWCOV": "SHARED", "ADOPT-INFL": "SHARED", "ADOPT-CONF": "SHARED"}


def synth(shape, world, seed):
    """Synthetic learners on the real (n, pbar, fold) shapes; returns the same structure as load()."""
    h, s1, s4 = WORLDS[world]
    rng = np.random.default_rng(seed)
    out = {}
    for c, DS in shape.items():
        out[c] = {}
        for s, sd in (("G1", s1), ("G4", s4)):
            D = DS[s]
            n = D["n"].astype(int)
            lp = np.log(D["p"] / n / (1 - D["p"] / n))
            tot = n.sum()
            lid = np.repeat(np.arange(len(n)), n)
            lg = np.repeat(lp, n) + h * rng.standard_normal(tot)
            pr = sig(lg)
            b = np.repeat(sd * rng.standard_normal(len(n)), n)
            yy = (rng.random(tot) < sig(lg + b)).astype(float)
            out[c][s] = {"n": n.astype(float), "p": np.bincount(lid, pr, len(n)), "y": np.bincount(lid, yy, len(n)),
                         "fold": D["fold"]}
    return out


def run_world(shape, world, seed, b=B):
    cs = {c: corpus_stats(DS, b, seed) for c, DS in synth(shape, world, seed).items()}
    st = verdict_stats(cs)
    return st, verdicts(st), cs


def floor(shape):
    res = {}
    for w in WORLDS:
        st, v, cs = run_world(shape, w, 7000 + list(WORLDS).index(w))
        res[w] = {"statistics": st, "verdicts": v, "passed": passed(v),
                  "carry_unsigned_mutation": bool(min(abs(cs[c]["carry"]["mean"]) - 0 for c in cs) > 0
                                                  and all(cs[c]["carry"]["lo"] * cs[c]["carry"]["hi"] > 0 for c in cs))}
    return res


def power(shape, reps=R_POWER):
    out = {}
    for w in WORLDS:
        hits = {k: 0 for k in VERD}
        for r in range(reps):
            _, v, _ = run_world(shape, w, 91000 + 100 * list(WORLDS).index(w) + r, b=400)
            for k, ok in passed(v).items():
                hits[k] += ok
        out[w] = {k: h / reps for k, h in hits.items()}
        print(w, out[w], flush=True)
    return out


# ------------------------------------------------------------------------------------------------ formal screen
def f1_identity():
    k = 4
    p = sp.symbols(f"p0:{k}", real=True)
    pb = sum(p) / k
    lhs = sum(pi * (1 - pi) for pi in p) / k
    var = sum((pi - pb) ** 2 for pi in p) / k
    ok = sp.simplify(lhs - (pb * (1 - pb) - var)) == 0
    return {"holds": bool(ok), "statement": "mean p_i(1-p_i) = pbar(1-pbar) - Var(p) (k = 4 symbols), so v = pbar(1-pbar)/n "
            "bounds the exact independence variance from above"}


def f2_properness():
    from scipy import stats
    zs = np.linspace(1.0, 2.4, 141)
    exp = []
    for z in zs:
        # E[IS] for X ~ N(0,1), interval [-z, z], alpha .1: 2z + (2/alpha) * 2 E[(X - z)+]
        ex = stats.norm.pdf(z) - z * (1 - stats.norm.cdf(z))
        exp.append(2 * z + (2 / ALPHA) * 2 * ex)
    best = float(zs[int(np.argmin(exp))])
    return {"holds": abs(best - Z) < 0.011, "argmin_half_width": best, "statement": "E[interval score] of a symmetric "
            "interval for N(0,1) at alpha .1 is minimised at half-width 1.645 (grid .01)"}


# ------------------------------------------------------------------------------------------------ commands
def cmd_register():
    shape = load(outcomes=False)
    pos = {c: {s: int(len(shape[c][s]["n"])) for s in shape[c]} for c in shape}
    assert all(pos[c]["G4"] >= 200 and pos[c]["G1"] >= 200 for c in pos), pos
    fl = floor(shape)
    (OUT / "floor.json").write_text(json.dumps({"written": now(), "worlds": WORLDS, "positivity": pos, "floor": fl},
                                               indent=1, default=float) + "\n")
    pw = power(shape)
    req = {k: pw[PASS_WORLD[k]][k] for k in VERD}
    false = {w: {k: pw[w][k] for k in VERD} for w in ("EXACT", "HET")}
    ok = all(x >= 0.9 for x in req.values()) and all(x <= 0.1 for w in false.values() for x in w.values()) \
        and pw["GROW"]["CARRY"] >= 0.9 and pw["SHARED"]["CARRY"] <= 0.1 and pw["SHRINK"]["CARRY"] <= 0.1
    (OUT / "power.json").write_text(json.dumps({"written": now(), "R": R_POWER, "power": pw, "required_pass": req,
                                                "false_pass": false, "requirement_met": ok}, indent=1) + "\n")
    assert ok, (req, false, pw)
    f1, f2 = f1_identity(), f2_properness()
    assert f1["holds"] and f2["holds"], (f1, f2)
    calls = [{"verdict": "DISP", "call": "PASS", "p": 0.8}, {"verdict": "CARRY", "call": "PASS", "p": 0.4},
             {"verdict": "RAWCOV", "call": "PASS", "p": 0.65}, {"verdict": "ADOPT-INFL", "call": "PASS", "p": 0.55},
             {"verdict": "ADOPT-CONF", "call": "PASS", "p": 0.55}]
    prior = {"slug": "e3-assimilation-dispersion", "written": now(),
             "study": "studies/models/e3-assimilation/dispersion.py",
             "seen_before": "n and p of the GAP arm's committed aggregates (shape, positivity); five bins of one "
                            "calibration histogram's y sums while checking the layout. No residual, coverage, log loss "
                            "or y total of any arm. Earlier studies of E3 on them (long-gap overstatement on "
                            "both corpora; the gap term removes most of it).",
             "calls": calls, "power": pw}
    LEDGER.write_text(json.dumps(prior, indent=1) + "\n")
    reg = F.Registration(str(HERE / "dispersion.py"))
    conds = {"DISP": [F.ge("disp_lo", EPS)], "CARRY": [F.ge("carry_lo", EPS)], "RAWCOV": [F.le("rawcov_hi", 0.87)]}
    for a in ("INFL", "CONF"):
        conds[f"ADOPT-{a}"] = [F.ge(f"{a}_lo_corpus_min", EPS), F.ge(f"{a}_lo_stratum_min", -M + EPS)]
    key = {"DISP": ["disp_lo"], "CARRY": ["carry_lo"], "RAWCOV": ["rawcov_hi"],
           "ADOPT-INFL": ["INFL_lo_corpus_min", "INFL_lo_stratum_min"],
           "ADOPT-CONF": ["CONF_lo_corpus_min", "CONF_lo_stratum_min"]}
    for k in VERD:
        v = reg.verdict(k, *VERD[k], conds[k])
        pwk = PASS_WORLD[k]
        sp_ = fl[pwk]["statistics"]
        sn = fl["EXACT"]["statistics"]
        rng = {s: (min(sp_[s], sn[s]), max(sp_[s], sn[s])) for s in key[k]}
        v.arm(f"GAP arm, real shapes; planted worlds EXACT to {pwk}", rng,
              F.plant(seeds=[7000, 7002], setting=f"synthetic learners on the real (n, pbar, fold); power in {pwk} "
                      f"{pw[pwk][k]:.2f} over {R_POWER} draws, false pass EXACT {pw['EXACT'][k]:.2f} HET {pw['HET'][k]:.2f}",
                      spent=True, note="synthetic draw streams of this file's generator, no holdout.yaml world seed"))
        v.arm(f"the planted {pwk} world alone (sigma as stated)", {s: (sp_[s], sp_[s]) for s in key[k]},
              F.plant(seeds=[7000 + list(WORLDS).index(pwk)], setting=str(WORLDS[pwk]), spent=True,
                      note="synthetic draw stream of this file's generator"))
        v.floor_world("pass", pwk, {s: sp_[s] for s in key[k]}, F.plant(seeds=[7000 + list(WORLDS).index(pwk)],
                      setting=str(WORLDS[pwk]), spent=True, note="synthetic draw streams of this file's generator, no holdout.yaml world seed"))
        v.floor_world("null", "EXACT", {s: sn[s] for s in key[k]}, F.plant(seeds=[7000], setting=str(WORLDS["EXACT"]),
                      spent=True, note="synthetic draw streams of this file's generator, no holdout.yaml world seed"))
    reg.floor_check("CARRY-SIGNED", lambda w: fl[w]["passed"]["CARRY"],
                    what="CARRY passes in GROW and not in SHRINK (signed); the unsigned mutation passes SHRINK "
                    f"(observed {fl['SHRINK']['carry_unsigned_mutation']})",
                    mutations={"GROW": "GROW", "SHRINK": "SHRINK"})
    reg.floor_check("HET-NOT-SHARED", lambda w: not fl[w]["passed"]["DISP"],
                    what="within-learner forecast spread alone does not read as shared error",
                    mutations={"HET": "HET", "SHARED": "SHARED"})
    reg.floor_check("RAW-EXACT", lambda w: not fl[w]["passed"]["RAWCOV"], what="RAW does not read as under-covering "
                    "where it is exact", mutations={"EXACT": "EXACT", "SHARED": "SHARED"})
    Sc = FS.Screen("e3-assimilation-dispersion", "Does E3 carry enough uncertainty into forecasts after long gaps, and "
                   "does an inflation or a conformal layer fix its weeks-out accuracy intervals?",
                   "studies/models/e3-assimilation/dispersion.py")
    for c in calls:
        pv = {"stat": 0.0}
        Sc.candidate(c["verdict"], {}, FS.call(pv, [F.le("stat", 0.0)], {"stat": 0.0}), pv, "ILLUSTRATIVE",
                     note=f"call {c['call']} p {c['p']}")
    Sc.tier("sympy", "v bounds the exact independence variance (F1)", {"label": "SYMBOLIC", **f1})
    Sc.tier("grid", "interval score properness at alpha .1 (F2)", {"label": "CODE-VERIFIED", **f2})
    cf = Sc.write(OUT, lean={"run": False, "reason": "an identity and a grid check; no long chain"},
                  results_read=prior["seen_before"])
    reg.formal_screen("run", file=str(cf.relative_to(ROOT)))
    prior["calls_file"] = str(cf.relative_to(ROOT))
    LEDGER.write_text(json.dumps(prior, indent=1) + "\n")
    (OUT / "prior.json").write_text(json.dumps({**prior, "copied": now()}, indent=1) + "\n")
    rec = reg.write(OUT / "feasibility.json")
    print("judge:", F.judge(rec))


def cmd_read():
    p = OUT / "reading.json"
    assert not p.exists(), "read once"
    res = {"written": now()}
    for arm in ("GAP", "LAZY"):
        D = load(arm)
        cs = {c: corpus_stats(D[c]) for c in CORPORA}
        for c in CORPORA:
            t3 = tau2_l(D[c]["G3"])
            cs[c]["tau2_G3"] = {"n": int(len(t3)), "mean": float(t3.mean()) if len(t3) else None}
            iv, x, _ = intervals(D[c]["G1"])
            cs[c]["coverage_G1"] = {a: float(((x >= iv[a][0]) & (x <= iv[a][1])).mean()) for a in iv}
        st = verdict_stats(cs)
        res[arm] = {"statistics": st, "corpora": cs}
        if arm == "GAP":
            v = verdicts(st)
            if v["ADOPT-INFL"] == VERD["ADOPT-INFL"][0] and v["ADOPT-CONF"] == VERD["ADOPT-CONF"][0]:
                named = "CONF" if all(cs[c]["D_INFL_minus_CONF"]["lo"] >= EPS for c in CORPORA) else "INFL"
                res["named"] = named
            res["verdicts"] = v
    p.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({"verdicts": res["verdicts"], "statistics": res["GAP"]["statistics"]}, indent=1))


if __name__ == "__main__":
    {"register": cmd_register, "read": cmd_read}[sys.argv[1]]()
