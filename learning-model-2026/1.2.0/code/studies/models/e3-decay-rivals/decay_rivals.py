"""
E3 DECAY RIVALS: the follow-up that the study e3-decay-read named.

EDITED COPY for learning-model-2026: pointers to internal working notes were taken out of this text. No line of code
differs. The script computes the decay curve of arm D from Duolingo's public traces; no fitted value is given here.

WHAT WAS KNOWN BEFORE THIS FILE (read 11 Dec 2026, before any number of this study). e3-decay-read (registered
d5e4abee96) returned NO DECISION: decaying E3's evidence to the answer's time before forecasting (READ, the flown
setting, decay_read=True) beats the lazy read (LAZY, the library default) on bridge06 (D_all +0.0010, D_G4 +0.0063
nats per answer) and loses on assist17 (-0.0008, -0.0058, harming G0 and G4); the lazy forecast overstates after gaps
of 7 days or more on both (CITL G4 +0.024, +0.076), and READ removes only part of it. Its floor amendment A1 showed
why READ can lose: E3's ACT-R law keeps 0.10 of a component's evidence after 1 day and 0.028 after 7, and it discards
ALL of it, including what the evidence says about the learner's general level. So: is there a read of the evidence
that beats BOTH LAZY and READ on both corpora?

CODE. E3 is LearnerSim's (model/estimator.py, e3_core.py, e3_forgetting_laws.py), at the commit of its branch
`e3-spare-general` (PR #505 to dev: the default-off `spare_general` option; nothing else differs from dev 60ff567),
recorded in every job's meta. The harness is e3-decay-read's, imported from its script (corpus(), the row caches, the
learner folds, stubs(), ou_offset(), the strata and the bootstrap), so the corpora, folds, strata, statistics and
bootstrap are exactly that study's. Both corpora are spent (assist-longitudinal, kddcup2010-bridge06); the reading
of both is held out by learner fold as there.

ARMS (per corpus, per learner fold f = 0..4, calibrated on the other four folds, scored on fold f). All use engine
"own", first_encounter 3, ref_cr_only, item_pool ("eb", 1.0), no random effects, as e3-decay-read.
  LAZY    calibrate(decay_read=False), ACT-R; run_filter lazy (the library default). Reference 1.
  READ    calibrate(decay_read=True), ACT-R; run_filter decaying first (the flown read). Reference 2.
  Rivals. A, B and E ride READ's calibration (items and prior fitted under READ, as flown) and change only the read;
  C and D fit their own calibration with their mechanism in place.
  A KAPPA  slower decay: the ACT-R discount r replaced by r^kappa (kappa 1 is READ, 0 no forgetting), kappa chosen per
           fold from (1, .5, .25, .1, 0) by mean log loss on a SELECTION SET inside the training folds: a random half
           (seed 20261211 + f) of the learners of fold (f + 1) mod 5, filtered under READ's calibration. The corpus's
           own fit of the decay rate (the joint fit).
  B SPARE  the general factor spared: run_filter(spare_general=True), decaying first. The general factor's posterior
           is read from an evidence store that receives the same sites but never decays; each component's own part
           from the decayed store. Forgetting reaches only the component-specific part.
  C GAP    the flown gap term: calibrate(decay_read=True, gap_term="step+dose@all", gap_dose_free=True,
           gap_refit_ftol=1e-10) (flight 2 Amendment 12's h1 + g2; its s30 item setting d_freq_n is left out, as an
           item-pool setting that would change a second thing), ACT-R, read decaying first. The existing mechanism
           for the long-gap overstatement.
  D HLR    the forgetting curve's SHAPE fixed from its own source, then the rest fitted with it held:
           E3's law is the power law r = (1 + d / u)^-b (calendar days d), (u, b) fitted to the Duolingo
           spaced-repetition traces (`duolingo-hlr`, Settles & Meeder 2016; CC BY-NC 4.0) by the procedure in
           hlr_fit() below, before any E3 job runs; then calibrate(decay_read=True) with that law and read decaying
           first. Caveat stated now: Duolingo's p_recall is a recall probability under an adaptive scheduler, and E3's
           r discounts the precision of evidence, so the shape transfers by assumption.
  E TWO    fast-slow forgetting: r = w exp(-d / 1 day) + (1 - w) exp(-d / 180 days),
           w chosen per fold from (.25, .5, .75) on the same selection set as KAPPA, under READ's calibration,
           decaying first. The two time constants are fixed (minute-to-day and season scales), not fitted. The
           SymPy reduction of a two-timescale model and its cascade rival (Benna & Fusi 2016) are NOT
           built here (deferred: a mechanism study of its own); this arm is only its held-out check against the
           gap-binned split.

STRATA, STATISTICS, BOOTSTRAP, POSITIVITY: e3-decay-read's exactly (G0 first answer on the component; G1 < 1 h;
G2 1 h - 1 d; G3 1 - 7 d; G4 >= 7 d; per-answer log loss, P clipped to [1e-6, 1 - 1e-6]; learner-cluster bootstrap,
B 2000, seed 20261209, folds pooled; CITL = mean(P) - mean(y); ECE over 10 equal-width bins, a point value; a corpus
is answerable when its held-out G4 holds >= 2,000 answers from >= 100 learners: out/positivity.json is that study's,
copied, since the corpora, folds and strata are the same). D(ref, X) = LL(ref) - LL(X), nats per answer, positive
when the rival X is better.

REGISTERED VERDICTS (written before any real number; the thresholds here are the registration).
  ADOPT-<X>, for X in KAPPA, SPARE, GAP, HLR, TWO:
     pass "ADOPT <X>: it beats both the lazy and the flown read on held-out answers"
     when, on every answerable corpus AND against each reference (LAZY and READ): D_all lower bound > 0, D_G4 lower
     bound > 0, and no stratum harms (a stratum harms when its D < -0.002 nats and its upper bound < 0).
     fail "<X> NOT ADOPTED", followed by which: "BEATS THE FLOWN READ ON EVERY CORPUS BUT NOT THE LAZY ONE" when the
     clauses hold against READ on every corpus but not against LAZY; "BEATS THE LAZY READ ON EVERY CORPUS BUT NOT THE
     FLOWN ONE" for the converse; "LOSES TO THE FLOWN READ" when D_all(READ, X) upper bound < 0 on every corpus;
     otherwise "NO DECISION: held-out answers do not separate it from the references".
     Why the rule is e3-decay-read's with a second reference: a read that is to replace the default and the flown
     setting has to beat both; one reference would let a rival "win" by beating only the weaker read on each corpus.
     Several rivals: each verdict is read on its own; if more than one is ADOPTED, the one with the larger smaller-of-
     the-two-corpora D_all against READ is named first, the others disclosed (no multiplicity correction is applied:
     each verdict already needs ten interval clauses on two corpora).
  GAPCAL (secondary, the long-gap overstatement): pass "THE GAP TERM LOWERS THE LONG-GAP OVERSTATEMENT" when on every
     answerable corpus CITL(READ, G4) - CITL(GAP, G4) has lower bound > 0; fail "THE GAP TERM DOES NOT LOWER THE
     LONG-GAP OVERSTATEMENT". (Signed; never abs().) Reported beside it: CITL(GAP, G4) and whether its interval holds 0.
  FIXSHAPE (secondary: fixed shape vs the corpus's own fit): pass "FIXING THE DECAY SHAPE FROM ITS
     OWN SOURCE PREDICTS AS WELL AS FITTING IT ON THE CORPUS" when on every answerable corpus D_all(KAPPA, HLR) =
     LL(KAPPA) - LL(HLR) has lower bound > -0.001 nats (non-inferiority margin 0.001) and no stratum harms; fail
     "FIXING THE DECAY SHAPE FROM ITS OWN SOURCE PREDICTS WORSE THAN FITTING IT ON THE CORPUS". Reported beside it,
     no verdict: the kappa chosen per fold and the selection curve (identifiability of the decay rate on each corpus:
     a flat curve says the corpus cannot pin it).
  Exploratory, no verdict: D(KAPPA, TWO) per stratum (one time scale against two, on the gap-binned split); D(READ, X)
  per stratum for every rival; CITL and ECE in G4 for every arm.

DETECTION FLOOR (planted, assist17's structure, learner folds 0 and 1, every arm, the verdicts' own rules). Outcomes
as e3-decay-read's floor (shared/semisynth.gen_irt, 2PL + learning 0.3 log(1 + opportunity), component b N(0, 1),
item b SD .62, item log a SD .3, the corpus's base rate) plus a learner-component deviation u, an Ornstein-Uhlenbeck
path over the component's gaps (ou_offset), and a persistent learner level theta:
  FD2  e3-decay-read's A1 pass world, here the NULL: theta SD 0, u OU tau 1 day SD sqrt 2 (the whole state decays on
       the law's time scale, so READ is about right and no rival should beat it). Seed 43.
  FS   slow decay: theta SD 0, u OU tau 60 days SD sqrt 2. Pass world of KAPPA and HLR. Seed 51.
  FG   general factor persists: theta SD 1, u OU tau 1 day SD 1. Pass world of SPARE and TWO. Seed 52.
  FH   a transient dip after a gap: FD2's state plus an offset of -0.6 logits on every answer given 1 day or more
       after the learner's previous answer on its component (not carried into later answers). Pass world of GAP. Seed 53.
The floor of rival X passes when X's pass world meets ADOPT-X's clauses (against both references), FD2 does not, and
D_G4(READ, X) in the pass world minus D_G4(READ, X) in FD2 has lower bound > 0 (independent learner bootstraps). A
rival whose floor fails reads "INSTRUMENT NOT SHOWN TO SEE <X>: NO VERDICT", whatever its real numbers. GAPCAL's floor:
CITL(READ, G4) - CITL(GAP, G4) lower bound > 0 in FH and not in FD2. FIXSHAPE has no planted floor of its own (it is a
non-inferiority reading of two arms the floor already exercises); it is reported as such.

FORMAL SCREEN (`python3 decay_rivals.py screen`, committed before any floor or real run; Hypothesis on LearnerSim's
code at the branch commit). Calls:
  R1 (expected pass) with no time elapsed (every answer at one timestamp) every rival's forecast equals LAZY's bit for
     bit on the same model: KAPPA (any kappa), TWO (any w), HLR (any u, b), SPARE, and GAP (any gap parameters).
  R2 (expected pass) KAPPA at kappa 1 equals READ bit for bit; at kappa 0 it equals READ under forgetting "none".
  R3 (expected pass) one component, evidence at or above the prior mean (e >= 0), a gap: the forecast mean is
     non-increasing in kappa (r^kappa falls as kappa rises; e3-decay-read's S2, dm/dr has the sign of e).
  R4 (expected pass) SPARE's predictive variance is never above READ's at the first answer after a gap that follows a
     history with no elapsed time (the general store holds at least the decayed store's precision), any K.
  Verdict calls: every real-corpus verdict DEPENDS; floor worlds ILLUSTRATIVE.

FEASIBILITY: out/feasibility.json (shared/feasibility.py) with the formal screen and the floor checks' mutation tests.

DATA. Reads the two spent corpora through e3-decay-read's corpus() (row caches; raw files in scratch only), and the
Duolingo traces ($DUOLINGO_GZ, data/data-sources.json `duolingo-hlr`) only in hlr_fit(). Per-row predictions stay in
$DECAY2_SCRATCH; out/agg/<corpus>-<kind>-f<fold>-<arm>.json holds aggregates only (per stratum, per anonymous learner
index: counts and sums of log loss, P and y; a 100-bin P histogram), and out/hlr_shape.json the binned recall curve
and the fitted (u, b).

    python3 decay_rivals.py screen                                 # formal screen
    python3 decay_rivals.py register --screen-file <f>             # out/feasibility.json
    python3 decay_rivals.py hlr                                    # out/hlr_shape.json (before any HLR job)
    python3 decay_rivals.py job --corpus assist17 --kind FS --fold 0 --job READX   # LAZY | READX | GAP | HLR
    python3 decay_rivals.py analyse                                # out/report.json

A job writes each arm's aggregate as soon as that arm is done (READX writes READ, SPARE, KAPPA, TWO in turn, and its
selection runs to $DECAY2_SCRATCH, and caches READ's calibration there), and skips any arm already written, so a
relaunch resumes. One core per process.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import pickle
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
AGG = OUT / "agg"
SCR = Path(os.environ.get("DECAY2_SCRATCH", "/tmp/e3-decay-rivals"))
sys.path.insert(0, str(ROOT / "studies/models/e3-decay-read"))
import decay_read as DR  # noqa: E402  (e3-decay-read's harness: corpus, strata, bootstrap, floor offsets)

DAY = DR.DAY
STRATA, LONG, HARM, B, SEED = DR.STRATA, DR.LONG, DR.HARM, DR.B, DR.SEED
FOLDS, FLOOR_FOLDS, FLOOR_CORPUS, CORPORA = DR.FOLDS, DR.FLOOR_FOLDS, DR.FLOOR_CORPUS, DR.CORPORA
CAL = DR.CAL
SEL_SEED = 20261211
KAPPAS = (1.0, 0.5, 0.25, 0.1, 0.0)
TWO_W = (0.25, 0.5, 0.75)
TWO_TAU = (1.0, 180.0)
GAP_KW = dict(gap_term="step+dose@all", gap_dose_free=True, gap_refit_ftol=1e-10)
WORLDS = {"FD2": {"tau_days": 1.0, "sd": math.sqrt(2.0), "seed": 43, "theta_sd": 0.0},
          "FS": {"tau_days": 60.0, "sd": math.sqrt(2.0), "seed": 51, "theta_sd": 0.0},
          "FG": {"tau_days": 1.0, "sd": 1.0, "seed": 52, "theta_sd": 1.0},
          "FH": {"tau_days": 1.0, "sd": math.sqrt(2.0), "seed": 53, "theta_sd": 0.0, "dip": -0.6, "dip_days": 1.0}}
NULL_WORLD = "FD2"
RIVALS = ("KAPPA", "SPARE", "GAP", "HLR", "TWO")
REFS = ("LAZY", "READ")
PASS_WORLD = {"KAPPA": "FS", "HLR": "FS", "SPARE": "FG", "TWO": "FG", "GAP": "FH"}
JOBS = {"LAZY": ("LAZY",), "READX": ("READ", "SPARE", "KAPPA", "TWO"), "GAP": ("GAP",), "HLR": ("HLR",)}
ARMS = REFS + RIVALS
NI = 0.001                                       # FIXSHAPE's non-inferiority margin, nats per answer


def pass_adopt(x):
    return f"ADOPT {x}: it beats both the lazy and the flown read on held-out answers"


def fail_adopt(x):
    return f"{x} NOT ADOPTED"


F_READ_ONLY = "BEATS THE FLOWN READ ON EVERY CORPUS BUT NOT THE LAZY ONE"
F_LAZY_ONLY = "BEATS THE LAZY READ ON EVERY CORPUS BUT NOT THE FLOWN ONE"
F_LOSES = "LOSES TO THE FLOWN READ"
F_NODEC = "NO DECISION: held-out answers do not separate it from the references"
PASS_GAPCAL = "THE GAP TERM LOWERS THE LONG-GAP OVERSTATEMENT"
FAIL_GAPCAL = "THE GAP TERM DOES NOT LOWER THE LONG-GAP OVERSTATEMENT"
PASS_FIX = "FIXING THE DECAY SHAPE FROM ITS OWN SOURCE PREDICTS AS WELL AS FITTING IT ON THE CORPUS"
FAIL_FIX = "FIXING THE DECAY SHAPE FROM ITS OWN SOURCE PREDICTS WORSE THAN FITTING IT ON THE CORPUS"


def no_floor(x):
    return f"INSTRUMENT NOT SHOWN TO SEE {x}: NO VERDICT"


log = DR.log


# ---------------------------------------------------------------- the rival laws (study-local wrappers of LearnerSim's)
def laws():
    _, _ = DR.e3()
    import e3_forgetting_laws as FL

    class Scaled(FL.Law):
        """r^kappa of a base law (kappa 1: the base; 0: no forgetting). Delegates the base law's state."""
        name = "scaled"

        def __init__(self, base, kappa):
            self.base, self.kappa = base, float(kappa)
            self.stateful, self.hist_fields = base.stateful, base.hist_fields

        def _k(self, r):
            return r if self.kappa == 1.0 else np.power(r, self.kappa)

        def init(self, nl, K):
            return self.base.init(nl, K)

        def r_rows(self, st, l, dt, t):
            return self._k(self.base.r_rows(st, l, dt, t))

        def update(self, st, l, k, t, y):
            self.base.update(st, l, k, t, y)

        def snap(self, st, l, k):
            return self.base.snap(st, l, k)

        def claim(self, hist, pp, ok, TT):
            return self._k(self.base.claim(hist, pp, ok, TT))

        def describe(self):
            return {"law": "scaled", "kappa": self.kappa, "base": self.base.describe()}

    class TwoScale(FL.Law):
        """r = w exp(-d / tau_fast) + (1 - w) exp(-d / tau_slow), d in days."""
        name = "two"

        def __init__(self, w, tf=TWO_TAU[0], ts=TWO_TAU[1]):
            self.w, self.tf, self.ts = float(w), float(tf), float(ts)

        def curve(self, d):
            return self.w * np.exp(-d / self.tf) + (1 - self.w) * np.exp(-d / self.ts)

        def describe(self):
            return {"law": "two", "w": self.w, "tau_fast_days": self.tf, "tau_slow_days": self.ts}
    return FL, Scaled, TwoScale


# ---------------------------------------------------------------- the decay shape from its own source (Duolingo HLR)
def hlr_fit(path=None):
    """Registered procedure: rows with history_seen >= 1 and delta > 0; d = delta / 86400 days; 40 log-spaced bins of
    d from 1 minute to 400 days; per bin the session_seen-weighted mean p_recall and mean d; fit p(d) = p0 (1 + d /
    u)^-b by weighted least squares (weights the bin's total session_seen; p0 in [0, 1], u in [1e-4, 1e3] days, b in
    [0, 5]). E3's law is then Power(u, b). Writes out/hlr_shape.json (aggregates only)."""
    import pandas as pd
    from scipy.optimize import least_squares
    path = Path(path or os.path.expandvars(os.environ.get("DUOLINGO_GZ", "")))
    df = pd.read_csv(path, usecols=["p_recall", "delta", "history_seen", "session_seen"])
    df = df[(df.history_seen >= 1) & (df.delta > 0)]
    d = df.delta.values / DAY
    w = df.session_seen.values.astype(float)
    edges = np.geomspace(1 / 1440, 400, 41)
    bi = np.digitize(d, edges) - 1
    ok = (bi >= 0) & (bi < 40)
    W = np.bincount(bi[ok], w[ok], 40)
    P = np.bincount(bi[ok], w[ok] * df.p_recall.values[ok], 40) / np.maximum(W, 1e-12)
    Dm = np.bincount(bi[ok], w[ok] * d[ok], 40) / np.maximum(W, 1e-12)
    use = W > 0

    def res(th):
        p0, u, b = th
        return np.sqrt(W[use]) * (p0 * (1 + Dm[use] / u) ** (-b) - P[use])
    fit = least_squares(res, x0=[0.9, 1.0, 0.1], bounds=([0, 1e-4, 0], [1, 1e3, 5]))
    p0, u, b = map(float, fit.x)
    out = {"source": "duolingo-hlr (Settles & Meeder 2016), learning_traces.13m.csv.gz", "rows": int(ok.sum()),
           "procedure": "hlr_fit() docstring", "p0": p0, "u_days": u, "b": b, "converged": bool(fit.success),
           "r_at_days": {str(x): float((1 + x / u) ** (-b)) for x in (1, 7, 30, 180)},
           "bins": {"d_mean": Dm[use].tolist(), "p_recall": P[use].tolist(), "weight": W[use].tolist()}}
    OUT.mkdir(exist_ok=True)
    (OUT / "hlr_shape.json").write_text(json.dumps(out, indent=1) + "\n")
    log("hlr", json.dumps({k: out[k] for k in ("p0", "u_days", "b", "r_at_days", "rows")}))
    return out


# ---------------------------------------------------------------- floor worlds
def world(C, name):
    if str(ROOT / "shared") not in sys.path:
        sys.path.insert(0, str(ROOT / "shared"))           # semisynth imports holdout from shared/
    import shared.semisynth as SS
    w = WORLDS[name]
    d = C.df
    tpl = SS.from_arrays("assist-longitudinal", d.user_id.values, d.item_id.values, C.comp, d.t.values)
    rng = np.random.default_rng(w["seed"])
    off = DR.ou_offset(C, w["tau_days"], w["sd"], rng)
    if "dip" in w:
        off = off + w["dip"] * (np.nan_to_num(C.gap, nan=0.0) >= w["dip_days"])
    p, truth, params = SS.gen_irt(tpl, rng, model="2PL", theta_sd=w.get("theta_sd", 1.0), comp_b_sd=1.0,
                                  item_b_sd=0.62, item_la_sd=0.3, learn=0.3, offset=off, target_rate=float(C.y.mean()))
    y = (rng.random(tpl.n) < p).astype(float)
    return y, {"source_type": SS.SOURCE_TYPE, "may_decide": SS.MAY_DECIDE, "params": params, "planted": w}


# ---------------------------------------------------------------- aggregates
def aggregate(users, gap, y, P):
    inv = np.unique(users, return_inverse=True)[1]
    L = int(inv.max()) + 1
    out = {"L": L}
    for s, m in DR.stratum(gap).items():
        bi = np.minimum((P[m] * DR.NBIN).astype(int), DR.NBIN - 1)
        out[s] = {"n": np.bincount(inv[m], None, L).astype(int).tolist(), "y": np.bincount(inv[m], y[m], L).tolist(),
                  "ll": np.bincount(inv[m], DR.ll_rows(y[m], P[m]), L).tolist(),
                  "p": np.bincount(inv[m], P[m], L).tolist(),
                  "h": [np.bincount(bi, None, DR.NBIN).astype(int).tolist(), np.bincount(bi, P[m], DR.NBIN).tolist(),
                        np.bincount(bi, y[m], DR.NBIN).tolist()]}
    return out


def write_agg(name, agg, meta):
    AGG.mkdir(parents=True, exist_ok=True)
    tmp = AGG / f".{name}.json.tmp"
    tmp.write_text(json.dumps({**agg, "meta": meta}, default=str))
    os.replace(tmp, AGG / f"{name}.json")
    log("written", name, json.dumps({k: meta.get(k) for k in ("cal_s", "run_s", "chosen")}, default=str))


# ---------------------------------------------------------------- one job
def job(cname, kind, f, jk):
    names = {a: f"{cname}-{kind}-f{f}-{a}" for a in JOBS[jk]}
    if all((AGG / f"{n}.json").exists() for n in names.values()):
        return log("exists", names)
    ES, GS = DR.e3()
    FL, Scaled, TwoScale = laws()
    C, PD = DR.corpus(cname)
    memo = PD.install_memo()
    DR.stubs(ES)
    if kind == "real":
        y, wmeta = C.y, None
    else:
        assert cname == FLOOR_CORPUS and kind in WORLDS, (cname, kind)
        y, wmeta = world(C, kind)
    y = np.asarray(y, float)
    I, K, item_comp, item_mc = C.item
    te = np.isin(C.users, C.groups[f])
    rws = np.flatnonzero(te)

    def obs(mask):
        d = C.df
        return ES.Obs(d.user_id.values.astype(np.int64), d.item_id.values.astype(np.int64), C.comp.astype(np.int64),
                      y, d.t.values, d.mc.values.astype(bool), d.help.values.astype(np.int8)).subset(mask)
    at = ES.Att(obs(te))
    assert np.array_equal(at.ob.t, C.df.t.values[rws]) and np.array_equal(at.ob.l, C.users[rws])
    base = {"learnersim": DR.ls_commit(), "world": wmeta, "memo": memo, "job": jk}
    SCR.mkdir(parents=True, exist_ok=True)

    def score_arm(arm, m, law, extra=None, **kw):
        if (AGG / f"{names[arm]}.json").exists():
            return
        ES.set_forgetting(law)
        t1 = time.time()
        o = ES.run_filter(at, m, adf=True, engine="own", **kw)
        ES.set_forgetting(None)
        assert np.isfinite(o["P"]).all()
        meta = {**base, "arm": arm, "forgetting": law.describe() if hasattr(law, "describe") else law,
                "run_s": round(time.time() - t1), "beta": float(m.beta), "clipped_share": o["clipped"] / len(rws),
                **(extra or {})}
        np.savez_compressed(SCR / f"{names[arm]}.npz", rows=rws, P=o["P"])
        write_agg(names[arm], aggregate(C.users[rws], C.gap[rws], y[rws], o["P"]), meta)

    def calib(tag, law, **kw):
        fp = SCR / f"{cname}-{kind}-f{f}-cal-{tag}.pkl"
        if fp.exists():
            return pickle.loads(fp.read_bytes())
        ES.set_forgetting(law)
        t0 = time.time()
        m = ES.calibrate(obs(~te), item_comp, item_mc, K, log=lambda *a: None, **{**CAL, **kw})
        ES.set_forgetting(None)
        m.meta["cal_s"] = round(time.time() - t0)
        fp.write_bytes(pickle.dumps(m))
        return m

    if jk == "LAZY":
        m = calib("LAZY", "actr", decay_read=False)
        score_arm("LAZY", m, "actr", {"cal_s": m.meta["cal_s"]}, decay_read=False)
    elif jk == "GAP":
        m = calib("GAP", "actr", decay_read=True, **GAP_KW)
        assert m.meta.get("gap") is not None
        score_arm("GAP", m, "actr", {"cal_s": m.meta["cal_s"], "gap_theta": np.asarray(m.meta["gap"]).tolist(),
                                     "g28": ES.gap_at(m.meta["gap"], 28.0)}, decay_read=True)
    elif jk == "HLR":
        sh = json.loads((OUT / "hlr_shape.json").read_text())
        law = FL.Power(u=sh["u_days"], b=sh["b"])
        m = calib("HLR", law, decay_read=True)
        score_arm("HLR", m, law, {"cal_s": m.meta["cal_s"], "hlr": {k: sh[k] for k in ("u_days", "b")}},
                  decay_read=True)
    else:
        m = calib("READ", "actr", decay_read=True)
        cal = {"cal_s": m.meta["cal_s"]}
        score_arm("READ", m, "actr", cal, decay_read=True)
        score_arm("SPARE", m, "actr", cal, decay_read=True, spare_general=True)
        # the selection set: a random half of fold (f + 1) mod 5's learners, inside the training folds
        nxt = np.asarray(C.groups[(f + 1) % 5])
        rng = np.random.default_rng(SEL_SEED + f)
        sel_l = rng.choice(nxt, size=len(nxt) // 2, replace=False)
        sel = np.isin(C.users, sel_l)
        ats = ES.Att(obs(sel))
        ys = y[sel]
        selp = SCR / f"{cname}-{kind}-f{f}-selection.json"
        S = json.loads(selp.read_text()) if selp.exists() else {}

        def sel_ll(key, law):
            if key not in S:
                ES.set_forgetting(law)
                o = ES.run_filter(ats, m, adf=True, engine="own", decay_read=True)
                ES.set_forgetting(None)
                S[key] = float(DR.ll_rows(ys, o["P"]).mean())
                selp.write_text(json.dumps(S))
            return S[key]
        for k in KAPPAS:
            sel_ll(f"kappa={k}", Scaled(FL.make("actr"), k))
        kap = min(KAPPAS, key=lambda k: (S[f"kappa={k}"], -k))
        score_arm("KAPPA", m, Scaled(FL.make("actr"), kap), {**cal, "chosen": kap, "selection": S,
                                                             "selection_rows": int(sel.sum())}, decay_read=True)
        for w in TWO_W:
            sel_ll(f"w={w}", TwoScale(w))
        wch = min(TWO_W, key=lambda w: S[f"w={w}"])
        score_arm("TWO", m, TwoScale(wch), {**cal, "chosen": wch, "selection": S, "selection_rows": int(sel.sum())},
                  decay_read=True)


# ---------------------------------------------------------------- analysis
def load(cname, kind, arms=ARMS):
    folds = FLOOR_FOLDS if kind != "real" else FOLDS
    pooled = {s: {"n": [], "y": [], "ll": {}, "p": {}, "h": {}} for s, _, _ in STRATA}
    metas = {}
    for f in folds:
        z = {a: json.loads((AGG / f"{cname}-{kind}-f{f}-{a}.json").read_text()) for a in arms}
        L = {v["L"] for v in z.values()}
        assert len(L) == 1, L
        for a in arms:
            metas[f"f{f}-{a}"] = z[a]["meta"]
        ref = z[arms[0]]
        for s, _, _ in STRATA:
            for a in arms:
                assert z[a][s]["n"] == ref[s]["n"] and np.allclose(z[a][s]["y"], ref[s]["y"]), (a, s)
            q = pooled[s]
            q["n"].append(np.array(ref[s]["n"], float))
            q["y"].append(np.array(ref[s]["y"]))
            for a in arms:
                q["ll"].setdefault(a, []).append(np.array(z[a][s]["ll"]))
                q["p"].setdefault(a, []).append(np.array(z[a][s]["p"]))
                q["h"][a] = q["h"].get(a, 0) + np.array(z[a][s]["h"], float)
    out = {}
    for s, q in pooled.items():
        out[s] = {"n": np.concatenate(q["n"]), "y": np.concatenate(q["y"]),
                  "ll": {k: np.concatenate(v) for k, v in q["ll"].items()},
                  "p": {k: np.concatenate(v) for k, v in q["p"].items()}, "h": q["h"]}
    ss = [s for s, _, _ in STRATA]
    out["all"] = {"n": sum(out[s]["n"] for s in ss), "y": sum(out[s]["y"] for s in ss),
                  "ll": {k: sum(out[s]["ll"][k] for s in ss) for k in arms},
                  "p": {k: sum(out[s]["p"][k] for s in ss) for k in arms},
                  "h": {k: sum(out[s]["h"][k] for s in ss) for k in arms}}
    return out, metas


def score(A, arms=ARMS):
    """D(ref, X) per stratum for every ordered pair needed, CITL/ECE per arm, and the clauses per (ref, rival)."""
    bt = DR.Boot(len(A["all"]["n"]))
    keys = [s for s, _, _ in STRATA] + ["all"]
    pairs = [(r, x) for x in RIVALS if x in arms for r in REFS] + [("LAZY", "READ")]
    if "KAPPA" in arms and "HLR" in arms:
        pairs.append(("KAPPA", "HLR"))
    if "KAPPA" in arms and "TWO" in arms:
        pairs.append(("KAPPA", "TWO"))
    out = {"D": {}, "citl": {}, "ece": {}, "logloss": {}, "clauses": {}}
    bs = {}
    for r, x in pairs:
        dd = {}
        for s in keys:
            n = A[s]["n"]
            if n.sum() == 0:
                dd[s] = {"n": 0}
                continue
            res = bt.ratio(A[s]["ll"][r] - A[s]["ll"][x], n)
            bs[(r, x, s)] = res["_bs"]
            dd[s] = DR.strip(res)
        out["D"][f"{r}-{x}"] = dd
    for s in keys:
        n = A[s]["n"]
        if n.sum() == 0:
            continue
        out["logloss"][s] = {a: float(A[s]["ll"][a].sum() / n.sum()) for a in arms}
        out["citl"][s] = {a: DR.strip(bt.ratio(A[s]["p"][a] - A[s]["y"], n)) for a in arms}
        out["ece"][s] = {a: DR.ece_hist(A[s]["h"][a]) for a in arms}
        if "GAP" in arms:
            res = bt.ratio(A[s]["p"]["READ"] - A[s]["p"]["GAP"], n)
            out["citl"][s]["READ-GAP"] = DR.strip(res)
            bs[("citl", "READ-GAP", s)] = res["_bs"]
    for key, dd in out["D"].items():
        harms = [s for s in dd if s != "all" and dd[s].get("n", 0) and dd[s]["est"] < -HARM and dd[s]["hi"] < 0]
        out["clauses"][key] = {"D_all_lo_gt_0": dd["all"]["lo"] > 0, "D_long_lo_gt_0": dd.get(LONG, {}).get("lo", -1) > 0,
                               "no_harm": not harms, "harms": harms, "D_all_hi_lt_0": dd["all"]["hi"] < 0,
                               "D_all_lo_gt_minus_NI": dd["all"]["lo"] > -NI}
        c = out["clauses"][key]
        c["met"] = bool(c["D_all_lo_gt_0"] and c["D_long_lo_gt_0"] and c["no_harm"])
    return out, bs


def adopt_verdict(x, per):
    """per: {corpus: score} over the answerable corpora."""
    if not per:
        return "UNANSWERABLE"
    vs_l = all(v["clauses"][f"LAZY-{x}"]["met"] for v in per.values())
    vs_r = all(v["clauses"][f"READ-{x}"]["met"] for v in per.values())
    if vs_l and vs_r:
        return pass_adopt(x)
    if vs_r:
        why = F_READ_ONLY
    elif vs_l:
        why = F_LAZY_ONLY
    elif all(v["clauses"][f"READ-{x}"]["D_all_hi_lt_0"] for v in per.values()):
        why = F_LOSES
    else:
        why = F_NODEC
    return f"{fail_adopt(x)}: {why}"


def gapcal_verdict(per):
    ok = all(v["citl"][LONG]["READ-GAP"]["lo"] > 0 for v in per.values())
    return PASS_GAPCAL if ok else FAIL_GAPCAL


def fix_verdict(per):
    ok = all(v["clauses"]["KAPPA-HLR"]["D_all_lo_gt_minus_NI"] and v["clauses"]["KAPPA-HLR"]["no_harm"]
             for v in per.values())
    return PASS_FIX if ok else FAIL_FIX


def floor_rule(x, sP, sN, bP, bN):
    """Rival x's floor: its pass world meets ADOPT-x's clauses vs both references, the null world does not, and
    D_G4(READ, x) pass minus null has lower bound > 0."""
    diff = bP[("READ", x, LONG)] - bN[("READ", x, LONG)]
    d = {"est": sP["D"][f"READ-{x}"][LONG]["est"] - sN["D"][f"READ-{x}"][LONG]["est"],
         "lo": float(np.percentile(diff, 2.5)), "hi": float(np.percentile(diff, 97.5))}
    p_met = sP["clauses"][f"LAZY-{x}"]["met"] and sP["clauses"][f"READ-{x}"]["met"]
    n_met = sN["clauses"][f"LAZY-{x}"]["met"] and sN["clauses"][f"READ-{x}"]["met"]
    return {"pass": bool(p_met and not n_met and d["lo"] > 0), "pass_world": PASS_WORLD[x], "pass_world_adopts": p_met,
            "null_adopts": n_met, "D_G4_READ_x_pass_minus_null": d}


def gapcal_floor(sH, sN):
    return {"pass": bool(sH["citl"][LONG]["READ-GAP"]["lo"] > 0 and not sN["citl"][LONG]["READ-GAP"]["lo"] > 0),
            "FH": sH["citl"][LONG]["READ-GAP"], "FD2": sN["citl"][LONG]["READ-GAP"]}


def analyse(floor_only=False):
    rep = {"registration": "decay_rivals.py docstring", "floor": {}, "real": {}, "verdict": {}}
    sc, bss = {}, {}
    for w in WORLDS:
        try:
            A, metas = load(FLOOR_CORPUS, w)
        except FileNotFoundError as e:
            rep["floor"][w] = {"missing": str(e)}
            continue
        sc[w], bss[w] = score(A)
        rep["floor"][w] = {**sc[w], "chosen": {k: v.get("chosen") for k, v in metas.items() if v.get("chosen") is not None}}
    fl = {}
    for x in RIVALS:
        P = PASS_WORLD[x]
        fl[x] = floor_rule(x, sc[P], sc[NULL_WORLD], bss[P], bss[NULL_WORLD]) if P in sc and NULL_WORLD in sc else None
    fl["GAPCAL"] = gapcal_floor(sc["FH"], sc[NULL_WORLD]) if "FH" in sc and NULL_WORLD in sc else None
    rep["floor"]["rules"] = fl
    if floor_only or any(v is None for v in fl.values()):
        rep["verdict"] = "FLOOR ONLY" if floor_only else "INCOMPLETE FLOOR"
        (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
        return rep
    pos = json.loads((OUT / "positivity.json").read_text())
    per, metas_all = {}, {}
    for c in CORPORA:
        if not pos[c]["answerable"]:
            rep["real"][c] = {"verdict": f"UNANSWERABLE ON {c}: too few answers after long gaps"}
            continue
        try:
            A, metas = load(c, "real")
        except FileNotFoundError as e:
            rep["real"][c] = {"missing": str(e)}
            continue
        per[c], _ = score(A)
        metas_all[c] = metas
        rep["real"][c] = {**per[c], "chosen": {k: v.get("chosen") for k, v in metas.items()
                                               if v.get("chosen") is not None},
                          "gap_g28": {k: v.get("g28") for k, v in metas.items() if v.get("g28") is not None},
                          "learnersim": sorted({v["learnersim"] for v in metas.values()})}
    if any("missing" in v for v in rep["real"].values()):
        rep["verdict"] = "INCOMPLETE"
    else:
        v = {}
        for x in RIVALS:
            v[f"ADOPT-{x}"] = adopt_verdict(x, per) if fl[x]["pass"] else no_floor(x)
        v["GAPCAL"] = gapcal_verdict(per) if fl["GAPCAL"]["pass"] else no_floor("THE GAP TERM'S CALIBRATION")
        v["FIXSHAPE"] = fix_verdict(per)
        adopted = [x for x in RIVALS if v[f"ADOPT-{x}"].startswith("ADOPT ")]
        v["adopted_order"] = sorted(adopted, key=lambda x: -min(per[c]["D"][f"READ-{x}"]["all"]["est"] for c in per))
        rep["verdict"] = v
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    log("verdict", json.dumps(rep["verdict"]), "floor", json.dumps({k: (v or {}).get("pass") for k, v in fl.items()}))
    return rep


# ---------------------------------------------------------------- the formal screen
def screen():
    sys.path.insert(0, str(ROOT / "shared"))
    import formal_screen as FS
    from hypothesis import strategies as hst
    ES, GS = DR.e3()
    FL, Scaled, TwoScale = laws()
    scr = FS.Screen("e3-decay-rivals", "Does a slower decay, a decay sparing the general factor, the flown gap term, a "
                    "decay shape fixed from its own source, or a two-timescale decay beat both E3's lazy and flown reads "
                    "on held-out answers?", "studies/models/e3-decay-rivals/decay_rivals.py")
    big = (40 * DAY)

    def model(K, mus, Ws, Ds, its):
        return DR.make_model(ES, GS, K, mus, Ws, Ds, its)

    def run(m, items, comps, ys, t, law, **kw):
        ES.set_forgetting(law)
        ob = ES.Obs(np.zeros(len(items), np.int64), np.asarray(items, np.int64), np.asarray(comps, np.int64),
                    np.asarray(ys, float), np.asarray(t, float), np.zeros(len(items), bool),
                    np.zeros(len(items), np.int8))
        o = ES.run_filter(ES.Att(ob), m, adf=True, **kw)
        ES.set_forgetting(None)
        return o

    def drawK():
        return hst.tuples(hst.integers(1, 3), hst.integers(0, 10 ** 6),
                          hst.lists(hst.tuples(hst.integers(0, 5), hst.integers(0, 1)), min_size=1, max_size=8),
                          hst.floats(0.0, 1.0), hst.floats(0.0, 1.0), hst.floats(0.01, 50.0), hst.floats(0.0, 3.0))

    def build(x):
        K, seed, pre, kappa, w, u, b = x
        rng = np.random.default_rng(seed)
        its = [(float(rng.uniform(.3, 2)), float(rng.normal(0, 1)), .02, .97) for _ in range(6)]
        m = model(K, rng.normal(0, .5, K).tolist(), rng.uniform(0, 1.5, K).tolist(), rng.uniform(.05, 1, K).tolist(),
                  its)
        items = [p[0] for p in pre]
        return m, items, [i % K for i in items], [p[1] for p in pre], rng

    def r1(x):
        m, items, comps, ys, rng = build(x)
        _, _, _, kappa, w, u, b = x
        t = np.full(len(items), big)
        lazy = run(m, items, comps, ys, t, "actr", decay_read=False)["P"]
        outs = {"KAPPA": run(m, items, comps, ys, t, Scaled(FL.make("actr"), kappa), decay_read=True)["P"],
                "TWO": run(m, items, comps, ys, t, TwoScale(w), decay_read=True)["P"],
                "HLR": run(m, items, comps, ys, t, FL.Power(u=u, b=b), decay_read=True)["P"],
                "SPARE": run(m, items, comps, ys, t, "actr", decay_read=True, spare_general=True)["P"]}
        m.meta["gap"] = np.abs(rng.normal(0, .3, ES.GAP_NP))
        outs["GAP"] = run(m, items, comps, ys, t, "actr", decay_read=True)["P"]
        m.meta.pop("gap")
        bad = [k for k, v in outs.items() if not np.array_equal(v, lazy)]
        return (not bad), float(len(bad))

    def gapped(x):
        m, items, comps, ys, rng = build(x)
        n = len(items)
        t = np.r_[np.full(n, big), big + float(rng.uniform(1, 60)) * DAY]
        items2 = items + [items[-1]]
        comps2 = comps + [comps[-1]]
        ys2 = ys + [1]
        return m, items2, comps2, ys2, t

    def r2(x):
        m, items, comps, ys, t = gapped(x)
        a = run(m, items, comps, ys, t, Scaled(FL.make("actr"), 1.0), decay_read=True)["P"]
        b_ = run(m, items, comps, ys, t, "actr", decay_read=True)["P"]
        c_ = run(m, items, comps, ys, t, Scaled(FL.make("actr"), 0.0), decay_read=True)["P"]
        d_ = run(m, items, comps, ys, t, "none", decay_read=True)["P"]
        return bool(np.array_equal(a, b_) and np.array_equal(c_, d_)), float(np.abs(a - b_).max() + np.abs(c_ - d_).max())

    def r3(x):
        K, seed, pre, kappa, w, u, b = x
        x1 = (1,) + tuple(x[1:])
        m, items, comps, ys, t = gapped(x1)
        mu0 = float(m.prior.mu[0])
        pre_o = run(m, items[:-1], comps[:-1], ys[:-1], t[:-1], "actr", decay_read=True)["hist"]
        e = float(pre_o["s"][-1] - mu0 * pre_o["q"][-1])
        if e < 0:
            return True
        k_lo, k_hi = sorted((kappa, w))
        mlo = run(m, items, comps, ys, t, Scaled(FL.make("actr"), k_lo), decay_read=True)["m"][-1]
        mhi = run(m, items, comps, ys, t, Scaled(FL.make("actr"), k_hi), decay_read=True)["m"][-1]
        return bool(mhi <= mlo + 1e-12), float(mhi - mlo)

    def r4(x):
        m, items, comps, ys, t = gapped(x)
        a = run(m, items, comps, ys, t, "actr", decay_read=True)["v"][-1]
        s_ = run(m, items, comps, ys, t, "actr", decay_read=True, spare_general=True)["v"][-1]
        return bool(s_ <= a + 1e-12), float(s_ - a)

    res = {"R1 no time elapsed: every rival's forecast equals LAZY's bit for bit (expected pass)":
           FS.property_search(r1, drawK(), max_examples=200, label="CODE-VERIFIED"),
           "R2 KAPPA 1 equals READ, KAPPA 0 equals READ under no forgetting, bit for bit (expected pass)":
           FS.property_search(r2, drawK(), max_examples=200, label="CODE-VERIFIED"),
           "R3 one component, e >= 0, a gap: the forecast mean is non-increasing in kappa (expected pass)":
           FS.property_search(r3, drawK(), max_examples=300, label="CODE-VERIFIED"),
           "R4 SPARE's predictive variance never above READ's after a gap following a timeless history (expected pass)":
           FS.property_search(r4, drawK(), max_examples=300, label="CODE-VERIFIED")}
    for k, v in res.items():
        if "minimal_counterexample" in v:
            v["minimal_counterexample"] = repr(v["minimal_counterexample"])
    scr.tier("hypothesis", "run_filter on LearnerSim's code (branch e3-spare-general), one learner", res)
    for k, v in res.items():
        scr.flag(f"{k.split()[0]} as called", f"called pass; got {'pass' if v['pass'] else 'REFUTED'}", "CODE-VERIFIED",
                 call="right" if v["pass"] else "wrong")
    lean = FS.lean_status(None, {})
    import feasibility as F
    for c in CORPORA:
        for x in RIVALS:
            scr.candidate(f"{x} over LAZY and READ on {c} (real)", {"arm": x}, FS.call({}, [F.ge("minD_all_lo", 0.0)]),
                          {}, "ILLUSTRATIVE", note="the screen predicts no held-out number: DEPENDS")
    for x, w in PASS_WORLD.items():
        scr.candidate(f"{x} in floor world {w}", {"world": WORLDS[w]}, {"call": "FEASIBLE"}, {"minD_G4_lo": "> 0"},
                      "ILLUSTRATIVE", note="planted pass world")
        scr.candidate(f"{x} in floor world {NULL_WORLD}", {"world": WORLDS[NULL_WORLD]},
                      {"call": "INFEASIBLE", "because": ["the whole state decays on the law's scale: READ is about right"]},
                      {}, "ILLUSTRATIVE", note="null world")
    scr.note("R1-R2 make each rival a strict generalisation of a reference read at its boundary; R3-R4 give the "
             "direction each rival moves the forecast after a gap.")
    path = scr.write(OUT, lean=lean, results_read="none of this study's floor or real runs; e3-decay-read's published "
                     "report was read (its README) before this file")
    log("written", path)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "label"} for k, v in res.items()}, indent=1, default=str))
    return path


# ---------------------------------------------------------------- the registration record
def register(screen_file):
    sys.path.insert(0, str(ROOT / "shared"))
    import feasibility as F
    reg = F.Registration(__file__)
    reg.formal_screen("run", file=screen_file)
    conds = [F.ge("minD_all_lo", 1e-12), F.ge("minD_G4_lo", 1e-12), F.ge("no_harm", 1.0)]
    for x in RIVALS:
        v = reg.verdict(f"ADOPT-{x}", pass_adopt(x), fail_adopt(x), conds)
        v.arm(x, {"minD_all_lo": (-0.01, 0.01), "minD_G4_lo": (-0.05, 0.05), "no_harm": (0.0, 1.0)},
              F.formula("D is a difference of mean log losses of two forecasts equal with no elapsed time (R1); "
                        "e3-decay-read measured |D| up to .006 (G4) and .001 (all) between its two reads; minD is the "
                        "minimum over two corpora and two references", HARM=HARM))
        v.floor_world("pass", PASS_WORLD[x], {"minD_all_lo": 0.001, "minD_G4_lo": 0.005, "no_harm": 1.0},
                      F.plant(seeds=[WORLDS[PASS_WORLD[x]]["seed"]], setting=f"{WORLDS[PASS_WORLD[x]]} (values it must give)"))
        v.floor_world("null", NULL_WORLD, {"minD_all_lo": -0.002, "minD_G4_lo": -0.01, "no_harm": 1.0},
                      F.plant(seeds=[WORLDS[NULL_WORLD]["seed"]], setting="FD2: the whole state decays at tau 1 d"))
    vg = reg.verdict("GAPCAL", PASS_GAPCAL, FAIL_GAPCAL, [F.ge("dcitl_READ_GAP_G4_lo", 1e-12)])
    vg.arm("GAP", {"dcitl_READ_GAP_G4_lo": (-0.05, 0.08)},
           F.formula("CITL in G4 of READ was +.022 / +.066 on the two corpora; the gap term subtracts a non-negative "
                     "offset after gaps, so it can lower P by up to that much"))
    vg.floor_world("pass", "FH", {"dcitl_READ_GAP_G4_lo": 0.01}, F.plant(seeds=[53], setting="dip -0.6 after >= 1 d"))
    vg.floor_world("null", NULL_WORLD, {"dcitl_READ_GAP_G4_lo": -0.005}, F.plant(seeds=[43], setting="no dip"))
    vf = reg.verdict("FIXSHAPE", PASS_FIX, FAIL_FIX, [F.ge("minD_KAPPA_HLR_all_lo", -NI), F.ge("no_harm", 1.0)])
    vf.arm("HLR", {"minD_KAPPA_HLR_all_lo": (-0.01, 0.01), "no_harm": (0.0, 1.0)},
           F.formula("two reads of one filter with different discounts; bounded as ADOPT's D"))
    vf.floor_world("pass", "FS", {"minD_KAPPA_HLR_all_lo": 0.0, "no_harm": 1.0},
                   F.plant(seeds=[51], setting="illustrative: no planted floor of its own (docstring)"))
    vf.floor_world("null", "FD2", {"minD_KAPPA_HLR_all_lo": -0.003, "no_harm": 0.0},
                   F.plant(seeds=[43], setting="illustrative"))
    pos = json.loads((OUT / "positivity.json").read_text())

    def pos_ok(p):
        return all(p[c]["answerable"] == (p[c][LONG]["rows"] >= DR.POS_ROWS and p[c][LONG]["learners"] >= DR.POS_LEARNERS)
                   for c in CORPORA) and any(p[c]["answerable"] for c in CORPORA)
    thin = json.loads(json.dumps(pos))
    for c in CORPORA:
        thin[c][LONG] = {"rows": 10, "learners": 3}
        thin[c]["answerable"] = True
    reg.floor_check("POSITIVITY", pos_ok, what="held-out answers after >= 7 days: >= 2000 rows, >= 100 learners",
                    mutations={"as measured (e3-decay-read's)": pos, "G4 thinned, still marked answerable": thin})

    def mk(dl, dr):
        c = lambda d: {"met": d > 0, "D_all_hi_lt_0": d < 0}  # noqa: E731
        return {"clauses": {"LAZY-KAPPA": c(dl), "READ-KAPPA": c(dr)}, "D": {"READ-KAPPA": {LONG: {"est": dr}}}}

    def rule_ok(x):
        sP, sN, bP, bN = x
        return floor_rule("KAPPA", sP, sN, bP, bN)["pass"]
    good = (mk(.01, .01), mk(.01, -.01), {("READ", "KAPPA", LONG): np.full(50, .01)},
            {("READ", "KAPPA", LONG): np.full(50, -.01)})
    bad = (mk(.01, .01), mk(.01, .01), {("READ", "KAPPA", LONG): np.full(50, .01)},
           {("READ", "KAPPA", LONG): np.full(50, .01)})
    reg.floor_check("FLOOR-RULE", rule_ok, what="pass world adopts vs both refs, null does not, contrast lo > 0",
                    mutations={"separated worlds": good, "null also adopts, equal D": bad})

    def two_ref_ok(per):
        return adopt_verdict("KAPPA", per).startswith("ADOPT ")
    both = {"a": mk(.01, .01), "b": mk(.01, .01)}
    one = {"a": mk(.01, .01), "b": mk(-.01, .01)}
    reg.floor_check("TWO-REFERENCES", two_ref_ok, what="ADOPT needs both references on every corpus",
                    mutations={"both refs, both corpora": both, "loses to LAZY on one corpus": one})

    def dir_ok(per):
        return gapcal_verdict(per) == PASS_GAPCAL
    up = {"a": {"citl": {LONG: {"READ-GAP": {"lo": .01}}}}}
    down = {"a": {"citl": {LONG: {"READ-GAP": {"lo": -.01}}}}}
    reg.floor_check("DIRECTION", dir_ok, what="GAPCAL needs a signed interval above 0",
                    mutations={"lowers": up, "raises (sign flipped)": down})
    return reg.write(OUT / "feasibility.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("screen", "register", "hlr", "job", "analyse", "floor"))
    ap.add_argument("--corpus")
    ap.add_argument("--kind", default="real")
    ap.add_argument("--fold", type=int)
    ap.add_argument("--job", choices=tuple(JOBS))
    ap.add_argument("--screen-file")
    a = ap.parse_args()
    if a.cmd == "screen":
        screen()
    elif a.cmd == "register":
        register(a.screen_file)
    elif a.cmd == "hlr":
        hlr_fit()
    elif a.cmd == "job":
        job(a.corpus, a.kind, a.fold, a.job)
    elif a.cmd == "floor":
        analyse(floor_only=True)
    else:
        analyse()


if __name__ == "__main__":
    main()
