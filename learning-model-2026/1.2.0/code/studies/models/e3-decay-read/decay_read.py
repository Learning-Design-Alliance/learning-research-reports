"""
E3: DECAY EVIDENCE BEFORE PREDICTING (QUEUE.md, "Follow-ups from the spec (8 Dec 2026, LearnerSim PR #462)").

THE QUESTION. LearnerSim's Lean spec of version 1.1.0 (formal/supports/LearnerSimSpec/E3.lean, `predictive_ignores_gap`)
specifies E3's filter at `run_filter`'s and `calibrate`'s DEFAULTS, `decay_read=False` (the lazy read): an answer's
predictive mean, variance and P are read from the evidence (q, s) as the component's previous answer left it, and the
forgetting law's discount r for the time since then reaches the evidence only after the answer. The design note the
estimator cites (whole-model reviews/2026-11-04-state-estimator-design-note.md) says the evidence "decays before it is
read". The spec's README (disagreement 3) reads this as: forecasts after a gap overstate. Does decaying the evidence to
the answer's time before forecasting (`decay_read=True`, READ) predict held-out answers better than the lazy read
(LAZY), in log loss and calibration, overall and after long gaps?

WHAT WAS KNOWN BEFORE THIS FILE (read 9 Dec 2026, before any number of this study): every E3 configuration flown or
adopted since R0125 already passes decay_read=True (`CAL_KW` in preflight2.py and pool_dev.py: flight 1's
`accept-r0125`, flight 2's E3-A12, the e3-gap-term, e3-forgetting-actr, state-estimator-benchmark and
e3-recovery-1-1-0 runs). R0125 chose "decay before read" on simulated recovery (traces/estimator_recovery.md Part I),
not on held-out real answers split by gap. So the spec's finding is about the library's defaults, which no adopted
configuration uses; this study is the held-out comparison the choice never had. "Adopt" here therefore means: make
decay_read=True the default of `calibrate` and `run_filter`, update the spec (E3.lean's `filterStep`, its proofs, the
SPEC.json hash), and carry the formal screen's Hypothesis test in checks/test_spec_properties.py.

CODE. E3 is LearnerSim's (the authority since the switch-over, R0652): /home/user/learnersim (or $LEARNERSIM) model/
estimator.py and e3_core.py, imported before anything else so that no older copy in studies/simulation/whole-model is
used; its commit is recorded in every job's meta. The harness is e3-gap-term's (gap_dev.py) through
sparse-item-pooling's `pool_dev.Corpus` (rows, items, learner folds) and its stage 1-2 memo (`install_memo`, with
`gstate` aliased to its new name `e3_core`); calibrate's side fits for E1 (BKT) and E2 (Elo) are stubbed, as there,
since only E3 is scored. Both arms: engine "own", first_encounter 3, ref_cr_only, item_pool ("eb", 1.0) (as flown),
E3's default forgetting law (ACT-R), no gap term, no random effects (the spec's defaults). The gap term (E3-A12) was
fitted on top of READ, so a LAZY+gap arm would compare a term fitted to one read against the other; it is not run.

READS TWO SPENT CORPORA through their own studies' row caches (never the raw files directly):
  assist17  `assist-longitudinal` (ASSISTments 2017; provider terms: research use, no redistribution) via
            dry_flight.load() in $DRY_SCRATCH ($ASSIST_LONG on first build).
  bridge06  `kddcup2010-bridge06` (KDD Cup 2010 Bridge to Algebra 2006-07, DataShop; research use, no redistribution)
            via flight1_bridge06.rows("main") in $FLIGHT1_SCRATCH ($KDD_BRIDGE06 on first build). Spent by flight 1.
Per-row predictions stay in $DECAY_SCRATCH (the session scratchpad); only aggregates go to out/: each job also writes
out/agg/<corpus>-<kind>-f<fold>-<arm>.json (per stratum, per anonymous learner index: counts and sums of log loss, P
and y; a 100-bin P histogram), which shared/checkpoint_push.py pushes while the run goes and from which the analysis
is computed. ECE is over 10 equal-WIDTH bins of P (rebuilt from the histogram), not equal-count bins as first
registered (changed 9 Dec before any run, so that the pushed aggregates carry it; ECE decides no verdict). Floor worlds are
synthetic (shared/semisynth.py gen_irt on assist17's structure; outcomes simulated): screen and floor only.

ARMS (per corpus, per learner fold f = 0..4 of kt_check.folds, calibrated on the other folds, scored on fold f):
  LAZY    calibrate(decay_read=False) and run_filter lazy: the library default the spec specifies.
  READ    calibrate(decay_read=True) and run_filter decaying first: the design note; the flown setting.
  Exploratory (no verdict reads them): READ-F = LAZY's calibration, filter decaying first; LAZY-F = READ's calibration,
  filter lazy. They split the forecast's own change from the recalibration's.

STRATA (gap_days: days since the learner's previous answer on the same component, from the row cache; no outcome):
  G0 first answer on the component; G1 < 1 hour; G2 1 hour to 1 day; G3 1 to 7 days; G4 >= 7 days (the long gap).

STATISTICS. Per answer log loss (P clipped to [1e-6, 1 - 1e-6]); D = LL(LAZY) - LL(READ), nats per answer, positive
when READ predicts better. Per stratum and overall, the mean of D over held-out answers (five folds pooled) with a
learner-cluster bootstrap 95% interval (B = 2000, learners resampled, seed 20261209: the unit of the held-out split is
the learner). Calibration per arm and stratum: CITL = mean(P) - mean(y) (positive: overstates) and ECE (10 equal-width
bins; a point value), CITL with the same bootstrap; dCITL = CITL(LAZY) - CITL(READ).

POSITIVITY (no outcome read; out/positivity.json). A corpus is answerable only if its held-out G4 stratum holds at
least 2,000 answers from at least 100 learners. A corpus that fails reads "UNANSWERABLE ON <corpus>: too few answers
after long gaps" and is left out of the verdict; with neither answerable the study reads UNANSWERABLE.

REGISTERED VERDICTS (written before any real number; thresholds here are the registration):
  ADOPT   pass: "ADOPT DECAY BEFORE PREDICTING: E3's calibrate and run_filter default to decay_read=True"
          when, on every answerable corpus: D_all lower bound > 0, D_G4 lower bound > 0, and no stratum HARMS
          (a stratum harms when its D < -0.002 nats and its upper bound < 0).
          fail: "DECAY BEFORE PREDICTING NOT ADOPTED".
  The fail branch names which: "KEEP THE LAZY READ: decaying first loses on held-out answers" when on every answerable
  corpus D_all upper bound < 0; otherwise "NO DECISION: held-out answers do not separate the two reads".
  OVERSTATE (secondary, the README's mechanism, signed): pass "LAZY OVERSTATES AFTER A LONG GAP" when on every
  answerable corpus CITL(LAZY) in G4 has lower bound > 0 and dCITL in G4 has lower bound > 0; fail "NO OVERSTATEMENT
  AFTER A LONG GAP". The direction is the sign of an interval, never an abs().
  If the floor fails, the reading is "INSTRUMENT NOT SHOWN TO SEE DECAY: NO VERDICT", whatever the real numbers say.

DETECTION FLOOR (planted, on assist17's structure, learner folds 0 and 1, arms LAZY and READ, the verdict's own rule).
Outcomes from 2PL + learning 0.3 log(1 + opportunity) (gen_irt as e3-gap-term's floor: theta N(0, 1), component b
N(0, 1), item b SD .62, item log a SD .3, base rate the corpus's), plus a learner-component deviation u on the logit:
  FD  "decay matters": u follows an Ornstein-Uhlenbeck path over the component's gaps, u_n = r u_{n-1} +
      sqrt(1 - r^2) e, e ~ N(0, 1), r = exp(-gap / 14 days), u_1 ~ N(0, 1): old evidence about the learner's
      component state is worth less the longer ago it was gathered, as decaying before the read assumes.
  FN  "decay does not matter": u_n = u_1 for every answer (r = 1): old evidence keeps its worth.
The floor passes when FD returns ADOPT's three clauses, FN does not, and D_G4(FD) - D_G4(FN) has a lower bound > 0
(independent learner bootstraps). A world where READ's own law is exactly right is not claimed: E3 decays by ACT-R,
the world by an exponential, so the floor shows the comparison can see a decay of evidence of this size, not more.

AMENDMENT A1 (9 Dec 2026, 21:33-21:50 UTC; the floor's aggregates read, NO real-corpus number read: analyse() scores
the real corpora only once all their folds exist, and none had run). The floor as registered FAILED: in FD READ ties
LAZY (D_G4 -0.0005 [-0.0027, +0.0019]; D_all -0.0006 [-0.0009, -0.0002]; harm at G0 and G3), in FN READ loses
(D_G4 -0.0287 [-0.0314, -0.0261]), and the contrast D_G4(FD) - D_G4(FN) is +0.0283 [+0.0248, +0.0318]: the
comparison sees the planted decay's direction, but FD is not a world where decaying first should WIN. Cause, from the
ladder's first rung (inputs: the plant's shape): E3's ACT-R law, after one trace, keeps r = 0.10 of the evidence after
1 day, 0.028 after 7 and 0.010 after 30 (r = p(m_now) / p(m_last), h = .025, a = .177), and it discounts ALL of a
component's evidence, while FD decays only u (half the learner variance; theta, SD 1, persists) with correlation
exp(-gap/14 d): .93 at 1 day, .61 at 7, .12 at 30. So in FD READ discards evidence that is still good. The pass world
is therefore replaced by one where E3's assumption roughly holds, the whole learner-component state decaying on the
law's time scale:
  FD2 "decay as fast as E3's law": theta SD 0 (no persistent learner part), u an OU path with tau 1 day and SD sqrt 2
      (the same total learner variance, 2, as FN's theta SD 1 plus constant u SD 1), seed 43; otherwise as FD.
The floor rule is unchanged with FD2 in FD's place; FN stays the null world. FD is still run, reported and its
registered rule recorded (rule_FD_as_registered), as what it is: a world with slow, partial decay in which decaying
first at E3's rate does not pay. If FD2 also fails, the verdicts stay NO_FLOOR.

FORMAL SCREEN (docs/specs/FORMAL-SCREEN.md; `python3 decay_read.py screen` -> out/formal-screen-e3-decay-read-*.json,
committed before any floor or real run). Calls, stated before running them:
  S1 (CODE-VERIFIED, expected pass) at zero gap the decayed forecast equals the lazy one bit for bit (r = 1 when no
      time passed, for the ACT-R, power and exponential laws).
  S2 (SYMBOLIC, expected pass) for one component, E3's predictive is the Gaussian posterior of the component state
      under the prior N(mu, W^2 + D) and evidence (q, s): m = mu + S e / (1 + S q), v = S / (1 + S q), S = W^2 + D,
      e = s - mu q; decaying by r in (0, 1] replaces q, s by r q, r s, so dm/dr has the sign of e and v rises as r
      falls.
  S3 (CODE-VERIFIED, expected pass) the SIGN CONDITION, one component: the decayed forecast's mean is never above the
      lazy one when the evidence's value is at or above the prior mean (s >= mu q, i.e. e >= 0), and its P is never
      above when also the decayed linear predictor m + beta x is at or above the item's b (then the wider variance
      also pulls P down); equal at zero gap. Precisely: for r in (0, 1], e >= 0 => m_read <= m_lazy; e >= 0 and
      m_read + beta x >= b (a >= 0, d >= c) => P_read <= P_lazy.
  S4 (CODE-VERIFIED, expected REFUTED) P without the second condition: Hypothesis is expected to find e >= 0 with
      P_read > P_lazy (below the item's midpoint the variance inflation raises P), so the condition is needed.
  S5 (CODE-VERIFIED, expected REFUTED) several components under one factor (K = 3, W >= 0, every e_j >= 0): no
      sign guarantee, since a component whose own evidence sits below what its correlated neighbours imply moves up
      when its own evidence decays.
  Lean: `predictive_mean_decay_le` beside `predictive_ignores_gap` (K = 1 closed form, optional tier; LEAN-PROVED only
  if `lake build` passes in the run).
  Verdict calls: ADOPT on the real corpora DEPENDS (the screen predicts no held-out number); the floor's FD ADOPT and
  FN not-ADOPT are ILLUSTRATIVE expectations.

FEASIBILITY: out/feasibility.json (shared/feasibility.py), with the formal screen recorded and the floor checks'
mutation tests (each returns False on a broken input).

    python3 decay_read.py screen                       # formal screen (Hypothesis on LearnerSim, SymPy, Lean status)
    python3 decay_read.py positivity                   # G4 counts per corpus (no outcome)
    python3 decay_read.py register                     # out/feasibility.json
    python3 decay_read.py job --corpus assist17 --kind FD --fold 0 --arm LAZY   # floor world (FD|FN) or --kind real
    python3 decay_read.py analyse                      # out/report.json (floor first; real only if the floor passed)

Jobs write one npz per (corpus, kind, fold, arm) to $DECAY_SCRATCH (each under 30 minutes on one core) and skip any already there, so a relaunch resumes.
One core per process (OMP/BLAS threads 1).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
# The LearnerSim clone: --learnersim, else $LEARNERSIM; no default (corrections-27: the docstring's /home/user/learnersim
# was where the study ran, not a default a reader can rely on).
LS = Path(os.environ["LEARNERSIM"]) if os.environ.get("LEARNERSIM") else None   # or --learnersim; no default
SCR = Path(os.environ.get("DECAY_SCRATCH", "/tmp/e3-decay-read"))
DAY = 86400.0

# the registration (docstring); kept here as constants the analysis reads
STRATA = (("G0", None, None), ("G1", 0.0, 1.0 / 24), ("G2", 1.0 / 24, 1.0), ("G3", 1.0, 7.0), ("G4", 7.0, math.inf))
LONG = "G4"
HARM = 0.002
POS_ROWS, POS_LEARNERS = 2000, 100
B = 2000
SEED = 20261209
FOLDS = range(5)
FLOOR_FOLDS = (0, 1)
FLOOR_CORPUS = "assist17"
WORLDS = {"FD": {"tau_days": 14.0, "sd": 1.0, "seed": 41}, "FN": {"tau_days": math.inf, "sd": 1.0, "seed": 42},
          "FD2": {"tau_days": 1.0, "sd": math.sqrt(2.0), "seed": 43, "theta_sd": 0.0}}    # amendment A1 (docstring)
FLOOR_PASS = "FD2"                                  # the floor's pass world since A1; FD is reported, not gating
CORPORA = ("assist17", "bridge06")
PASS_ADOPT = "ADOPT DECAY BEFORE PREDICTING: E3's calibrate and run_filter default to decay_read=True"
FAIL_ADOPT = "DECAY BEFORE PREDICTING NOT ADOPTED"
FAIL_KEEP = "KEEP THE LAZY READ: decaying first loses on held-out answers"
FAIL_NODEC = "NO DECISION: held-out answers do not separate the two reads"
PASS_OVER = "LAZY OVERSTATES AFTER A LONG GAP"
FAIL_OVER = "NO OVERSTATEMENT AFTER A LONG GAP"
NO_FLOOR = "INSTRUMENT NOT SHOWN TO SEE DECAY: NO VERDICT"
CAL = dict(engine="own", first_encounter=3, ref_cr_only=True, item_pool=("eb", 1.0))


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- imports: LearnerSim's E3 first
def e3():
    """LearnerSim's estimator and e3_core, imported before the harness so no older copy is used."""
    need_ls()
    if str(LS / "model") not in sys.path[:1]:
        sys.path.insert(0, str(LS / "model"))
    import e3_core
    import estimator as ES
    sys.modules.setdefault("gstate", e3_core)
    assert Path(ES.__file__).resolve().parent == (LS / "model").resolve(), ES.__file__
    return ES, e3_core


def need_ls():
    if LS is None:
        sys.exit("decay_read.py: name a LearnerSim clone with --learnersim or $LEARNERSIM")


def ls_commit():
    need_ls()
    r = subprocess.run(["git", "-C", str(LS), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip()


def corpus(name):
    ES, _ = e3()
    sys.path.insert(1, str(ROOT / "studies/measurement/sparse-item-pooling"))
    sys.path.insert(2, str(ROOT))
    import pool_dev as PD
    C = PD.Corpus(name)
    import estimator as ES2
    assert ES2 is ES, "an older estimator was imported"
    C.gap = C.df.gap_days.values.astype(float)
    C.comp = (C.df.combo if name == "bridge06" else C.df.kc).values
    return C, PD


def stratum(gap):
    out = {}
    g = np.asarray(gap, float)
    for s, lo, hi in STRATA:
        out[s] = np.isnan(g) if lo is None else (g >= lo) & (g < hi)
    return out


def stubs(ES):
    ES.fit_bkt = lambda at, K, iters=25, cap=150, log=print: np.tile([0.5, 0.1, 0.2, 0.1], (K, 1))
    ES.fit_elo_c = lambda at, m, grid=None, log=print: 1.0


# ---------------------------------------------------------------- floor worlds
def ou_offset(C, tau, sd, rng):
    """u per row: an OU path per (learner, component) over the component's gaps (tau inf: constant)."""
    n = len(C.df)
    key = C.users.astype(np.int64) * (int(C.comp.max()) + 1) + C.comp
    o = np.lexsort((C.df.t.values, key))
    k, t = key[o], C.df.t.values[o]
    first = np.r_[True, k[1:] != k[:-1]]
    dt = np.r_[0.0, np.diff(t)] / DAY
    r = np.where(first, 0.0, np.exp(-np.maximum(dt, 0.0) / tau) if math.isfinite(tau) else 1.0)
    e = rng.standard_normal(n) * sd
    u = np.empty(n)
    prev = 0.0
    sq = np.sqrt(1 - r * r)
    for j in range(n):
        prev = e[j] if first[j] else r[j] * prev + sq[j] * e[j]
        u[j] = prev
    out = np.empty(n)
    out[o] = u
    return out


def world(C, name):
    import shared.semisynth as SS
    w = WORLDS[name]
    d = C.df
    tpl = SS.from_arrays("assist-longitudinal" if C.name == "assist17" else "kddcup2010-bridge06",
                         d.user_id.values, d.item_id.values, C.comp, d.t.values)
    rng = np.random.default_rng(w["seed"])
    off = ou_offset(C, w["tau_days"], w["sd"], rng)
    p, truth, params = SS.gen_irt(tpl, rng, model="2PL", theta_sd=w.get("theta_sd", 1.0), comp_b_sd=1.0, item_b_sd=0.62,
                                  item_la_sd=0.3, learn=0.3, offset=off, target_rate=float(C.y.mean()))
    y = (rng.random(tpl.n) < p).astype(float)
    return y, p, {"source_type": SS.SOURCE_TYPE, "may_decide": SS.MAY_DECIDE, "params": params, "planted": w}


# ---------------------------------------------------------------- one job
ARMS = {"LAZY": (False, "READ_F"), "READ": (True, "LAZY_F")}   # arm -> (decay_read, its forecast-only partner)


def job(cname, kind, f, arm):
    """One arm on one fold: calibrate with the arm's read, run the filter with it (the arm's P) and with the other read
    on the same calibration (the forecast-only partner). One npz per (corpus, kind, fold, arm)."""
    fp = SCR / f"{cname}-{kind}-f{f}-{arm}.npz"
    if (AGG / f"{cname}-{kind}-f{f}-{arm}.json").exists():
        return log("exists", fp)
    ES, _ = e3()
    C, PD = corpus(cname)
    memo = PD.install_memo()
    stubs(ES)
    if kind == "real":
        y, p_true, wmeta = C.y, None, None
    else:
        assert cname == FLOOR_CORPUS and kind in WORLDS, (cname, kind)
        y, p_true, wmeta = world(C, kind)
    I, K, item_comp, item_mc = C.item
    te = np.isin(C.users, C.groups[f])
    rws = np.flatnonzero(te)

    def obs(mask):
        d = C.df
        return ES.Obs(d.user_id.values.astype(np.int64), d.item_id.values.astype(np.int64),
                      C.comp.astype(np.int64), np.asarray(y, float), d.t.values, d.mc.values.astype(bool),
                      d.help.values.astype(np.int8)).subset(mask)
    at = ES.Att(obs(te))
    assert np.array_equal(at.ob.t, C.df.t.values[rws]) and np.array_equal(at.ob.l, C.users[rws])
    dr, partner = ARMS[arm]
    t0 = time.time()
    m = ES.calibrate(obs(~te), item_comp, item_mc, K, log=lambda *a: None, decay_read=dr, **CAL)
    t1 = time.time()
    o = ES.run_filter(at, m, adf=True, decay_read=dr, engine="own")
    assert o["decay_read"] == dr
    p_other = ES.run_filter(at, m, adf=True, decay_read=not dr, engine="own")["P"]
    assert np.isfinite(o["P"]).all() and np.isfinite(p_other).all()
    meta = {"learnersim": ls_commit(), "forgetting": ES.FORGET.describe(), "world": wmeta, "arm": arm,
            "cal_s": round(t1 - t0), "run_s": round(time.time() - t1), "beta": float(m.beta),
            "clipped_share": o["clipped"] / max(len(rws), 1), "meta_decay_read": m.meta.get("decay_read"),
            "memo": memo}
    SCR.mkdir(parents=True, exist_ok=True)
    extra = {"y": np.asarray(y)[rws], "p_true": p_true[rws]} if kind != "real" else {}
    np.savez_compressed(fp, rows=rws, P=o["P"], P_other=p_other, **extra)
    AGG.mkdir(parents=True, exist_ok=True)
    agg = aggregate(C.users[rws], C.gap[rws], np.asarray(y, float)[rws], o["P"], p_other)
    tmp = AGG / f".{cname}-{kind}-f{f}-{arm}.json.tmp"      # written whole, then renamed: a kill never leaves a
    tmp.write_text(json.dumps({**agg, "meta": meta}, default=str))  # truncated file that a relaunch would skip
    os.replace(tmp, AGG / f"{cname}-{kind}-f{f}-{arm}.json")
    (SCR / f"{cname}-{kind}-f{f}-{arm}.json").write_text(json.dumps(meta, indent=1, default=str))
    log("written", fp, json.dumps({k: meta[k] for k in ("cal_s", "run_s", "clipped_share")}))


# ---------------------------------------------------------------- statistics
def ll_rows(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


NBIN = 100     # P histogram bins per stratum (ECE from 10 equal-width bins, rebuilt from these)


def aggregate(users, gap, y, P, P_other):
    """The checkpoint a job pushes (aggregates only, no learner id, no row): per stratum, per learner of the fold (in
    sorted-id order, anonymous index), the count and the sums of log loss, P and y for the arm's forecast and its
    forecast-only partner; and per stratum a 100-bin histogram of P (count, sum P, sum y) for each."""
    inv = np.unique(users, return_inverse=True)[1]
    L = int(inv.max()) + 1
    S = stratum(gap)
    out = {"L": L}
    for s, m in S.items():
        d = {"n": np.bincount(inv[m], None, L).astype(int).tolist(), "y": np.bincount(inv[m], y[m], L).tolist()}
        for nm, pp in (("P", P), ("O", P_other)):
            d[f"ll_{nm}"] = np.bincount(inv[m], ll_rows(y[m], pp[m]), L).tolist()
            d[f"p_{nm}"] = np.bincount(inv[m], pp[m], L).tolist()
            bi = np.minimum((pp[m] * NBIN).astype(int), NBIN - 1)
            d[f"h_{nm}"] = [np.bincount(bi, None, NBIN).astype(int).tolist(), np.bincount(bi, pp[m], NBIN).tolist(),
                            np.bincount(bi, y[m], NBIN).tolist()]
        out[s] = d
    return out


AGG = OUT / "agg"


def load_aggs(cname, kind):
    """Pooled over the kind's folds (learners are disjoint across folds): per stratum, per learner arrays per arm."""
    folds = FLOOR_FOLDS if kind != "real" else FOLDS
    pooled = {}
    for f in folds:
        z = {a: json.loads((AGG / f"{cname}-{kind}-f{f}-{a}.json").read_text()) for a in ARMS}
        assert z["LAZY"]["L"] == z["READ"]["L"]
        for s, _, _ in STRATA:
            dl, dr = z["LAZY"][s], z["READ"][s]
            assert dl["n"] == dr["n"] and np.allclose(dl["y"], dr["y"])
            q = pooled.setdefault(s, {"n": [], "y": [], "ll": {}, "p": {}, "h": {}})
            q["n"].append(np.array(dl["n"], float))
            q["y"].append(np.array(dl["y"]))
            for arm, d in (("LAZY", dl), ("READ", dr)):
                partner = ARMS[arm][1]
                for nm, key in ((arm, "P"), (partner, "O")):
                    q["ll"].setdefault(nm, []).append(np.array(d[f"ll_{key}"]))
                    q["p"].setdefault(nm, []).append(np.array(d[f"p_{key}"]))
                    h = np.array(d[f"h_{key}"], float)
                    q["h"][nm] = q["h"].get(nm, 0) + h
    out = {}
    for s, q in pooled.items():
        out[s] = {"n": np.concatenate(q["n"]), "y": np.concatenate(q["y"]),
                  "ll": {k: np.concatenate(v) for k, v in q["ll"].items()},
                  "p": {k: np.concatenate(v) for k, v in q["p"].items()}, "h": q["h"]}
    L = len(out["G0"]["n"])
    out["all"] = {"n": sum(out[s]["n"] for s, _, _ in STRATA), "y": sum(out[s]["y"] for s, _, _ in STRATA),
                  "ll": {k: sum(out[s]["ll"][k] for s, _, _ in STRATA) for k in out["G0"]["ll"]},
                  "p": {k: sum(out[s]["p"][k] for s, _, _ in STRATA) for k in out["G0"]["p"]},
                  "h": {k: sum(out[s]["h"][k] for s, _, _ in STRATA) for k in out["G0"]["h"]}}
    assert all(len(out[s]["n"]) == L for s in out)
    return out


class Boot:
    """Learner-cluster bootstrap of ratio means: learners resampled with replacement (multinomial weights)."""

    def __init__(self, L, seed=SEED, b=B):
        rng = np.random.default_rng(seed)
        self.W = rng.multinomial(L, np.full(L, 1.0 / L), size=b).astype(float)

    def ratio(self, num, den):
        est = num.sum() / den.sum()
        bs = (self.W @ num) / np.maximum(self.W @ den, 1e-12)
        return {"est": float(est), "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)),
                "n": int(den.sum()), "learners": int((den > 0).sum()), "_bs": bs}


def ece_hist(h, nb=10):
    """ECE over 10 equal-width bins of P, from the 100-bin histogram (count, sum P, sum y)."""
    c, sp, sy = (np.add.reduceat(np.asarray(x), np.arange(0, NBIN, NBIN // nb)) for x in h)
    ok = c > 0
    return float(np.abs(sp[ok] - sy[ok]).sum() / c.sum())


def strip(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def score(A):
    """D per stratum and overall, CITL and ECE per arm and stratum, the verdict clauses, from pooled aggregates."""
    L = len(A["all"]["n"])
    bt = Boot(L)
    out = {"D": {}, "D_forecast_only": {}, "citl": {}, "ece": {}, "dCITL": {}, "logloss": {}}
    bs = {}
    for s in [x for x, _, _ in STRATA] + ["all"]:
        a = A[s]
        n = a["n"]
        if n.sum() == 0:
            out["D"][s] = {"n": 0}
            continue
        r = bt.ratio(a["ll"]["LAZY"] - a["ll"]["READ"], n)
        bs[s] = r["_bs"]
        out["D"][s] = strip(r)
        out["D_forecast_only"][s] = {
            "READ-F vs LAZY (LAZY's calibration)": strip(bt.ratio(a["ll"]["LAZY"] - a["ll"]["READ_F"], n)),
            "READ vs LAZY-F (READ's calibration)": strip(bt.ratio(a["ll"]["LAZY_F"] - a["ll"]["READ"], n))}
        out["logloss"][s] = {k: float(v.sum() / n.sum()) for k, v in a["ll"].items()}
        out["citl"][s] = {k: strip(bt.ratio(a["p"][k] - a["y"], n)) for k in ("LAZY", "READ")}
        out["dCITL"][s] = strip(bt.ratio(a["p"]["LAZY"] - a["p"]["READ"], n))
        out["ece"][s] = {k: ece_hist(a["h"][k]) for k in a["h"]}
    harms = [s for s in out["D"] if s != "all" and out["D"][s].get("n", 0) and out["D"][s]["est"] < -HARM
             and out["D"][s]["hi"] < 0]
    out["clauses"] = {"D_all_lo_gt_0": out["D"]["all"]["lo"] > 0,
                      "D_long_lo_gt_0": out["D"].get(LONG, {}).get("lo", -1) > 0,
                      "no_harm": not harms, "harms": harms,
                      "D_all_hi_lt_0": out["D"]["all"]["hi"] < 0,
                      "citl_lazy_long_lo_gt_0": out["citl"].get(LONG, {}).get("LAZY", {}).get("lo", -1) > 0,
                      "dcitl_long_lo_gt_0": out["dCITL"].get(LONG, {}).get("lo", -1) > 0}
    c = out["clauses"]
    out["adopt_clauses_met"] = bool(c["D_all_lo_gt_0"] and c["D_long_lo_gt_0"] and c["no_harm"])
    return out, bs


def verdicts(per):
    """per: {corpus: score dict} over the answerable corpora."""
    if not per:
        return {"ADOPT": "UNANSWERABLE", "OVERSTATE": "UNANSWERABLE"}
    if all(v["adopt_clauses_met"] for v in per.values()):
        a = PASS_ADOPT
    elif all(v["clauses"]["D_all_hi_lt_0"] for v in per.values()):
        a = f"{FAIL_ADOPT}: {FAIL_KEEP}"
    else:
        a = f"{FAIL_ADOPT}: {FAIL_NODEC}"
    o = PASS_OVER if all(v["clauses"]["citl_lazy_long_lo_gt_0"] and v["clauses"]["dcitl_long_lo_gt_0"]
                         for v in per.values()) else FAIL_OVER
    return {"ADOPT": a, "OVERSTATE": o}


def floor_rule(sFD, sFN, bsFD, bsFN):
    diff = bsFD[LONG] - bsFN[LONG]
    d = {"est": sFD["D"][LONG]["est"] - sFN["D"][LONG]["est"], "lo": float(np.percentile(diff, 2.5)),
         "hi": float(np.percentile(diff, 97.5))}
    ok = bool(sFD["adopt_clauses_met"] and not sFN["adopt_clauses_met"] and d["lo"] > 0)
    return {"pass": ok, "FD_adopt": sFD["adopt_clauses_met"], "FN_adopt": sFN["adopt_clauses_met"],
            "D_long_FD_minus_FN": d}


# ---------------------------------------------------------------- positivity (no outcome)
def positivity():
    res = {}
    for cname in CORPORA:
        C, _ = corpus(cname)
        S = stratum(C.gap)
        res[cname] = {s: {"rows": int(m.sum()), "learners": int(len(np.unique(C.users[m])))} for s, m in S.items()}
        g4 = res[cname][LONG]
        res[cname]["answerable"] = bool(g4["rows"] >= POS_ROWS and g4["learners"] >= POS_LEARNERS)
        res[cname]["rows"] = int(len(C.df))
    OUT.mkdir(exist_ok=True)
    (OUT / "positivity.json").write_text(json.dumps(res, indent=1) + "\n")
    log(json.dumps(res))
    return res


# ---------------------------------------------------------------- analyse
def analyse():
    """From the pushed aggregates (out/agg) only, so a container replacement loses nothing the reading needs."""
    rep = {"registration": "decay_read.py docstring", "learnersim": None, "floor": {}, "real": {}}
    sc, bss = {}, {}
    for w in WORLDS:
        sc[w], bss[w] = score(load_aggs(FLOOR_CORPUS, w))
        rep["floor"][w] = sc[w]
    rep["floor"]["rule"] = floor_rule(sc[FLOOR_PASS], sc["FN"], bss[FLOOR_PASS], bss["FN"])
    rep["floor"]["rule"]["pass_world"] = FLOOR_PASS
    rep["floor"]["rule_FD_as_registered"] = floor_rule(sc["FD"], sc["FN"], bss["FD"], bss["FN"])
    names = [f"{FLOOR_CORPUS}-{w}-f{f}-{a}" for w in WORLDS for f in FLOOR_FOLDS for a in ARMS]
    if not rep["floor"]["rule"]["pass"]:
        rep["verdict"] = {"ADOPT": NO_FLOOR, "OVERSTATE": NO_FLOOR}
    else:
        pos = json.loads((OUT / "positivity.json").read_text())
        per = {}
        for cname in CORPORA:
            if not pos[cname]["answerable"]:
                rep["real"][cname] = {"verdict": f"UNANSWERABLE ON {cname}: too few answers after long gaps"}
                continue
            if not all((AGG / f"{cname}-real-f{f}-{a}.json").exists() for f in FOLDS for a in ARMS):
                rep["real"][cname] = {"missing": True}
                continue
            per[cname], _ = score(load_aggs(cname, "real"))
            rep["real"][cname] = per[cname]
            names += [f"{cname}-real-f{f}-{a}" for f in FOLDS for a in ARMS]
        if any(v.get("missing") for v in rep["real"].values() if isinstance(v, dict)):
            rep["verdict"] = {"ADOPT": "INCOMPLETE", "OVERSTATE": "INCOMPLETE"}
        else:
            rep["verdict"] = verdicts(per)
    metas = [json.loads((AGG / f"{n}.json").read_text())["meta"] for n in names]
    rep["learnersim"] = sorted({m["learnersim"] for m in metas})
    rep["jobs"] = [{"job": n, **{k: m.get(k) for k in ("cal_s", "run_s", "beta", "clipped_share", "meta_decay_read")}}
                   for n, m in zip(names, metas)]
    OUT.mkdir(exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    log("verdict", json.dumps(rep["verdict"]), "floor", json.dumps(rep["floor"]["rule"]))
    return rep


# ---------------------------------------------------------------- the formal screen
def one_learner_run(ES, m, items, comps, ys, gap_days, law):
    """A learner answers `items` (prefix, all at one timestamp), then one final answer after `gap_days`.
    Returns the final answer's (m, v, P) under LAZY and READ, and the prefix's final evidence per component."""
    ES.set_forgetting(law)
    n = len(items)
    t = np.r_[np.full(n - 1, 40 * DAY), 40 * DAY + gap_days * DAY]
    ob = ES.Obs(np.zeros(n, np.int64), np.asarray(items, np.int64), np.asarray(comps, np.int64),
                np.asarray(ys, float), t, np.zeros(n, bool), np.zeros(n, np.int8))
    at = ES.Att(ob)
    out = {}
    for arm, dr in (("LAZY", False), ("READ", True)):
        o = ES.run_filter(at, m, adf=True, decay_read=dr)
        out[arm] = (float(o["m"][-1]), float(o["v"][-1]), float(o["P"][-1]))
    pre = ES.Att(ob.subset(np.arange(n - 1)))
    h = ES.run_filter(pre, m, adf=True, decay_read=False)["hist"]
    q, s = np.zeros(m.K), np.zeros(m.K)
    for j in range(len(h["key"])):          # sorted by key then time: the last row per key is its final evidence
        q[h["key"][j] % m.K], s[h["key"][j] % m.K] = h["q"][j], h["s"][j]
    out["q"], out["s"] = q, s
    ES.set_forgetting(None)
    return out


def make_model(ES, GS, K, mu, W, D, items):
    """A Model with given prior and items ((a, b, c, d, k) per item)."""
    a = np.array([x[0] for x in items])
    b = np.array([x[1] for x in items])
    c = np.array([x[2] for x in items])
    d = np.array([x[3] for x in items])
    prior = GS.Prior("dense", np.asarray(mu, float), np.asarray(D, float), W=np.asarray(W, float).reshape(K, 1),
                     name="screen")
    m = ES.Model(K=K, a=a, b=b, c=c, d=d, beta=0.15, prior=prior, a_ref=np.ones(K), b_ref=np.zeros(K), c_cr=0.02,
                 d_cr=0.97)
    m.meta.pop("gap", None)
    m.meta.pop("re", None)
    return m


def screen():
    sys.path.insert(0, str(ROOT / "shared"))
    import formal_screen as FS
    import sympy as sp
    from hypothesis import strategies as hst
    ES, GS = e3()
    scr = FS.Screen("e3-decay-read", "Does decaying E3's evidence to the answer's time before forecasting (decay_read) "
                    "predict held-out answers better than the lazy read, overall and after long gaps?",
                    "studies/models/e3-decay-read/decay_read.py")
    # ---- SymPy (S2): K = 1 predictive equals the Gaussian posterior; sign of dm/dr
    mu, W, D, q, s, r = sp.symbols("mu W D q s r", real=True)
    vg = 1 / (1 + W ** 2 * q / (1 + D * q))
    mg = vg * W * (s - mu * q) / (1 + D * q)
    rho = D * q / (1 + D * q)
    mk = (1 - rho) * (mu + W * mg) + D * s / (1 + D * q)
    vk = ((1 - rho) * W) ** 2 * vg + D / (1 + D * q)
    S = W ** 2 + D
    closed_m = mu + S * (s - mu * q) / (1 + S * q)
    closed_v = S / (1 + S * q)
    mr = closed_m.subs({q: r * q, s: r * s})
    dm = sp.simplify(sp.diff(mr, r))
    target = S * (s - mu * q) / (1 + S * r * q) ** 2
    scr.tier("sympy", "S2: one component, E3's predictive is the Gaussian posterior; dm/dr has the sign of s - mu q", {
        "mk_equals_closed_form": bool(sp.simplify(mk - closed_m) == 0),
        "vk_equals_closed_form": bool(sp.simplify(vk - closed_v) == 0),
        "dm_dr": str(dm), "dm_dr_equals_S_e_over_square": bool(sp.simplify(dm - target) == 0),
        "dv_dr": str(sp.simplify(sp.diff(closed_v.subs(q, r * q), r))),
        "leaves_out": "the clip of v at 1e-12 and of P at 1e-9; several components (S5)", "label": "SYMBOLIC"})
    laws = ("actr", "pow", "exp")

    def draw1():
        return hst.tuples(hst.floats(-1.5, 1.5), hst.floats(0.3, 1.5), hst.floats(0.1, 1.0),   # mu, W, D
                          hst.lists(hst.tuples(hst.floats(0.3, 2.5), hst.floats(-2.5, 2.5), hst.floats(0, 0.3),
                                               hst.floats(0.85, 1.0)), min_size=2, max_size=2),  # items
                          hst.lists(hst.tuples(hst.integers(0, 1), hst.integers(0, 1)), min_size=1, max_size=6),
                          hst.floats(0.0, 200.0), hst.sampled_from(laws))

    def run1(x):
        mu_, W_, D_, its, pre, gap, law = x
        its = [(a, b_, c_, max(d_, c_ + 0.05)) for a, b_, c_, d_ in its]
        m = make_model(ES, GS, 1, [mu_], [W_], [D_], its)
        items = [p[0] for p in pre] + [1]
        ys = [p[1] for p in pre] + [1]
        o = one_learner_run(ES, m, items, [0] * len(items), ys, gap, law)
        e = o["s"][0] - mu_ * o["q"][0]
        return m, o, e, gap

    def s1(x):
        x = list(x)
        x[5] = 0.0
        _, o, _, _ = run1(tuple(x))
        return o["LAZY"] == o["READ"]

    def s3(x):
        m, o, e, gap = run1(x)
        (ml, vl, pl), (mr_, vr, pr) = o["LAZY"], o["READ"]
        if gap == 0.0 and o["LAZY"] != o["READ"]:
            return False, 1.0
        if e < 0:
            return True
        ok_m = mr_ <= ml + 1e-12
        b_last = m.b[1]
        need_p = mr_ + m.beta * math.log(1 + len(x[4])) >= b_last
        ok_p = (pr <= pl + 1e-12) if need_p else True
        return (ok_m and ok_p), max(mr_ - ml, (pr - pl) if need_p else 0.0)

    def s4(x):
        _, o, e, _ = run1(x)
        if e < 0:
            return True
        return o["READ"][2] <= o["LAZY"][2] + 1e-12, o["READ"][2] - o["LAZY"][2]

    def s5(x):
        mus, Ws, Ds, pre, gap, law = x
        its = [(1.2, 0.0, 0.02, 0.97)] * 3
        m = make_model(ES, GS, 3, mus, Ws, Ds, its)
        items = [p[0] for p in pre] + [2]
        ys = [p[1] for p in pre] + [1]
        o = one_learner_run(ES, m, items, [i % 3 for i in items], ys, gap, law)
        e = o["s"] - np.asarray(mus) * o["q"]
        if (e < 0).any():
            return True
        return o["READ"][0] <= o["LAZY"][0] + 1e-12, o["READ"][0] - o["LAZY"][0]
    st5 = hst.tuples(hst.lists(hst.floats(-1, 1), min_size=3, max_size=3),
                     hst.lists(hst.floats(0.0, 1.5), min_size=3, max_size=3),
                     hst.lists(hst.floats(0.05, 1.0), min_size=3, max_size=3),
                     hst.lists(hst.tuples(hst.integers(0, 2), hst.integers(0, 1)), min_size=2, max_size=8),
                     hst.floats(0.5, 200.0), hst.sampled_from(laws))
    res = {"S1 zero gap: decayed forecast equals lazy bit for bit (expected pass)":
           FS.property_search(s1, draw1(), max_examples=150, label="CODE-VERIFIED"),
           "S3 one component, e >= 0: mean never above; P never above when m_read + beta x >= b (expected pass)":
           FS.property_search(s3, draw1(), max_examples=400, label="CODE-VERIFIED"),
           "S4 one component, e >= 0, P without the b condition (expected REFUTED)":
           FS.property_search(s4, draw1(), max_examples=400, label="CODE-VERIFIED"),
           "S5 three components, W >= 0, every e_j >= 0: mean never above (expected REFUTED)":
           FS.property_search(s5, st5, max_examples=400, label="CODE-VERIFIED")}
    for k, v in res.items():
        if "minimal_counterexample" in v:
            v["minimal_counterexample"] = repr(v["minimal_counterexample"])
    scr.tier("hypothesis", "run_filter on LearnerSim's code, one learner, decay_read True vs False", res)
    exp = {"S1": True, "S3": True, "S4": False, "S5": False}
    got = {k.split()[0]: v["pass"] for k, v in res.items()}
    for k in exp:
        scr.flag(f"{k} as called", f"called {'pass' if exp[k] else 'REFUTED'}; got {'pass' if got[k] else 'REFUTED'}",
                 "CODE-VERIFIED", call="right" if exp[k] == got[k] else "wrong")
    lean_dir = LS / "formal/supports" if LS is not None else None
    lean = FS.lean_status(lean_dir if os.environ.get("RUN_LEAN") else None,
                          {"K = 1: decayed predictive mean <= lazy when s >= mu q": "LearnerSimSpec.E3.predictive_mean_decay_le",
                           "zero gap: equal": "LearnerSimSpec.E3.predictive_mean_decay_one"})
    import feasibility as F
    conds = [F.ge("D_all_lo", 0.0), F.ge("D_G4_lo", 0.0)]
    for c in CORPORA:
        scr.candidate(f"READ over LAZY on {c} (real)", {"arms": "LAZY, READ", **{k: str(v) for k, v in CAL.items()}},
                      FS.call({}, conds), {}, "ILLUSTRATIVE", note="the screen predicts no held-out number: DEPENDS")
    scr.candidate("READ over LAZY in floor world FD", {"world": WORLDS["FD"]},
                  {"call": "FEASIBLE"}, {"D_G4_lo": "> 0 expected"}, "ILLUSTRATIVE",
                  note="planted evidence decay toward the learner mean; expected ADOPT clauses met")
    scr.candidate("READ over LAZY in floor world FN", {"world": WORLDS["FN"]},
                  {"call": "INFEASIBLE", "because": ["no decay in the world: READ discards valid evidence"]},
                  {"D_G4_hi": "< 0 expected"}, "ILLUSTRATIVE", note="expected ADOPT clauses not met")
    scr.note("S2-S3 give the sign condition: one component, evidence value at or above the prior mean (s >= mu q), and "
             "for P also the decayed linear predictor at or above the item's b. S4-S5 test that neither condition can "
             "be dropped.")
    path = scr.write(OUT, lean=lean, results_read="none of this study's floor or real runs; probes timed one "
                     "calibration per corpus (seconds, memory, gap counts) and read no prediction")
    log("written", path)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "label"} for k, v in res.items()}, indent=1))
    return path


# ---------------------------------------------------------------- the registration record
def register(screen_file):
    sys.path.insert(0, str(ROOT / "shared"))
    import feasibility as F
    reg = F.Registration(__file__)
    reg.formal_screen("run", file=screen_file)
    conds = [F.ge("D_all_lo", 1e-12), F.ge("D_G4_lo", 1e-12), F.ge("no_harm", 1.0)]
    v = reg.verdict("ADOPT", PASS_ADOPT, FAIL_ADOPT, conds)
    v.arm("READ", {"D_all_lo": (-0.01, 0.01), "D_G4_lo": (-0.05, 0.05), "no_harm": (0.0, 1.0)},
          F.formula("D is a difference of mean log losses of two forecasts that coincide at zero gap and differ only "
                    "by the decay r in (0, 1]; |D| per answer is bounded by the log-loss change of moving P within its "
                    "decay range, at most a few hundredths of a nat after long gaps (S2: m moves by S e (1 - r) q / "
                    "((1 + S q)(1 + S r q)))", HARM=HARM))
    v.floor_world("pass", FLOOR_PASS, {"D_all_lo": 0.001, "D_G4_lo": 0.005, "no_harm": 1.0},
                  F.plant(seeds=[WORLDS[FLOOR_PASS]["seed"]], setting="amendment A1: the whole learner state decays, OU "
                          "tau 1 d, sd sqrt 2, no persistent theta (values it must give)"))
    v.floor_world("null", "FN", {"D_all_lo": -0.002, "D_G4_lo": -0.01, "no_harm": 1.0},
                  F.plant(seeds=[WORLDS["FN"]["seed"]], setting="no decay, r = 1 (values it must give)"))
    vo = reg.verdict("OVERSTATE", PASS_OVER, FAIL_OVER, [F.ge("citl_lazy_G4_lo", 1e-12), F.ge("dcitl_G4_lo", 1e-12)])
    vo.arm("LAZY", {"citl_lazy_G4_lo": (-0.1, 0.1), "dcitl_G4_lo": (-0.05, 0.05)},
           F.formula("CITL is a mean of P - y in [-1, 1]; after a long gap the lazy forecast sits above the decayed "
                     "one when evidence is above the prior (S3)"))
    vo.floor_world("pass", "FD-high", {"citl_lazy_G4_lo": 0.01, "dcitl_G4_lo": 0.005},
                   F.plant(seeds=[WORLDS["FD"]["seed"]], setting="FD restricted to learners above the prior (illustrative)"))
    vo.floor_world("null", "FN", {"citl_lazy_G4_lo": -0.01, "dcitl_G4_lo": 0.0},
                   F.plant(seeds=[WORLDS["FN"]["seed"]], setting="no decay"))
    pos = json.loads((OUT / "positivity.json").read_text())

    def pos_ok(p):
        return all(p[c]["answerable"] == (p[c][LONG]["rows"] >= POS_ROWS and p[c][LONG]["learners"] >= POS_LEARNERS)
                   for c in CORPORA) and any(p[c]["answerable"] for c in CORPORA)
    thin = json.loads(json.dumps(pos))
    for c in CORPORA:
        thin[c][LONG] = {"rows": 10, "learners": 3}
        thin[c]["answerable"] = True
    reg.floor_check("POSITIVITY", pos_ok, what="held-out answers after >= 7 days: >= 2000 rows, >= 100 learners",
                    mutations={"as measured": pos, "G4 thinned to 10 rows, still marked answerable": thin})

    def rule_ok(x):
        return floor_rule(*x)["pass"]
    good = ({"adopt_clauses_met": True, "D": {LONG: {"est": .01}}}, {"adopt_clauses_met": False, "D": {LONG: {"est": -.01}}},
            {LONG: np.full(50, .01)}, {LONG: np.full(50, -.01)})
    bad = ({"adopt_clauses_met": True, "D": {LONG: {"est": .01}}}, {"adopt_clauses_met": True, "D": {LONG: {"est": .01}}},
           {LONG: np.full(50, .01)}, {LONG: np.full(50, .01)})
    reg.floor_check("FLOOR-RULE", rule_ok, what="FD2 adopts, FN does not, D_G4(FD2) - D_G4(FN) lower bound > 0 (amendment A1)",
                    mutations={"separated worlds": good, "FN also adopts, equal D": bad})

    def dir_ok(sc):
        return verdicts({"x": sc})["OVERSTATE"] == PASS_OVER
    up = {"adopt_clauses_met": False, "clauses": {"D_all_hi_lt_0": False, "citl_lazy_long_lo_gt_0": True,
                                                  "dcitl_long_lo_gt_0": True}}
    down = {"adopt_clauses_met": False, "clauses": {"D_all_hi_lt_0": False, "citl_lazy_long_lo_gt_0": False,
                                                    "dcitl_long_lo_gt_0": True}}
    reg.floor_check("DIRECTION", dir_ok, what="OVERSTATE needs a signed interval above 0 (LAZY understating fails)",
                    mutations={"overstates": up, "understates (sign flipped)": down})
    return reg.write(OUT / "feasibility.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("screen", "positivity", "register", "job", "analyse"))
    ap.add_argument("--corpus")
    ap.add_argument("--kind", default="real")
    ap.add_argument("--fold", type=int)
    ap.add_argument("--arm", choices=tuple(ARMS))
    ap.add_argument("--screen-file")
    ap.add_argument("--learnersim", help="a LearnerSim clone (default: $LEARNERSIM; required for screen and job)")
    a = ap.parse_args()
    if a.learnersim:
        global LS
        LS = Path(a.learnersim)
    if a.cmd == "screen":
        screen()
    elif a.cmd == "positivity":
        positivity()
    elif a.cmd == "register":
        register(a.screen_file)
    elif a.cmd == "job":
        job(a.corpus, a.kind, a.fold, a.arm)
    else:
        analyse()


if __name__ == "__main__":
    main()
