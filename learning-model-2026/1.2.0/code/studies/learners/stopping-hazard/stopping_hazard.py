"""
Stopping hazard within a sitting: does the chance of stopping after a failed attempt depend on how far into the
sitting a learner is, beyond what the whole-learner simulator's quit rule says? (evaluator hole
`long-session-extrapolation` / `dose-carried-by-quitting`, studies/simulation/whole-model/evaluator/HOLES.md)

PRE-REGISTRATION. This docstring was committed before any outcome (a stop, a correctness-conditioned count or a
hazard) was computed on either corpus. Changes after that commit are listed under CHANGES at the end, dated.

WHY. The evaluator found that design (a), spaced vs massed practice, is carried by quitting: the spaced advantage
survives switching spacing off and halves with quitting off. The massed arm is one 24-attempt sitting; school_day,
where the quit rule was set, runs 2-6 attempts a day. The rule (world.py quit_chance, l.2460; constants l.574) is

    after each FAILED attempt: P(stop) = sigmoid(Q0 + Q_RUN*err_run + Q_AB*[ability attribution] - Q_PI*pi
                                                 - GOAL_SCALE*Q_MAP*g_MAP - Q_CLIM*errclim [- value/self-concept terms])
    Q0, Q_RUN, Q_AB, Q_PI, Q_MAP, Q_CLIM = -4.0, 0.5, 1.0, 0.5, 0.5, 0.5;  after a correct attempt: never.

err_run is the learner's count of consecutive failures in the domain (reset only by a correct answer; it carries across
days). Position in the sitting does not enter: the rule says that, given the error run, a failure at attempt 20 ends a
sitting exactly as often as a failure at attempt 3. Fatigue (effort minus .05 per slot) raises failures with position
but not the hazard per failure. This study measures the hazard per failure by position on two spent public corpora
whose sittings run far past 6 attempts, and compares it with the rule run on the same sitting structure.
world.py is imported, never edited (flight 2 pins it).

CORPORA (both spent; data/data-sources.json; raw files stay in the session scratchpad; only aggregates are committed).
- `ednet-kt1` EdNet KT1 (Riiid; Korean adults preparing for TOEIC in a self-paced app). CC BY-NC 4.0: non-commercial;
  project rule: no model training. Learners: the first 200,000 KT1 members in the zip's namelist order
  (shared/corpus.kt1_members, regenerable). Attempt = one question row; correct = user_answer equals
  contents/questions.csv correct_answer; time = `timestamp` (ms, shifted by a fixed value per the README: gaps are
  valid). Questions of one bundle share a timestamp; their order is file order.
- `assist2012` ASSISTments 2012-13 (US middle-school maths, grades 6-8; skill builders and problem sets). WPI terms:
  analysis only, no redistribution, no re-identification, acknowledge the TestBed. Attempt = one MAIN problem
  (`original` == 1, deduplicated on problem_log_id; open_response excluded, its correctness is not produced the way the
  others are); correct = `correct` == 1 (a first action that is a hint scores 0 and counts as a failure, as a help
  request ends the simulator's attempt without credit); time = start_time, gap = this start minus the previous end.
Not used: OULAD (being sealed), KDD Cup half B, ECLS-K half B, anything under research/. XES3G5M is not used: it is a
ranked candidate for new held-out mechanism targets (mechanism-data audit 2026-11-11) and 64% of its stamps are shared.
Licence consequence: what comes back informs the simulator as research. A product setting built on it needs these
results published first (EdNet: non-commercial; ASSISTments: analysis only).

SITTING. A learner's consecutive attempts with every gap below G. Primary G = 30 min; sensitivity G = 10 and 60 min.
A sitting's last attempt is a STOP; every other attempt is a CONTINUE. Position t = 1, 2, ... within the sitting.
Elapsed time = minutes from the sitting's first attempt. err_run k = consecutive failures up to and including this
attempt in the learner's whole log (the rule's definition), bucketed 1, 2, 3+.

ESTIMANDS.
- PRIMARY (shape). Among FAILED attempts at t <= 96: the within-learner Mantel-Haenszel odds ratio of STOP for
  long positions (t 9-96) against short positions (t 1-6, the range the rule was set on), strata = learner x k bucket.
  Stratifying by learner removes between-learner frailty (high-quitting learners leave the long positions). The rule
  as coded predicts OR = 1 (no position term). OR > 1: stopping per failure rises with sitting length.
- Per-bin curve: the same OR for t in 7-8, 9-12, 13-16, 17-24, 25-32, 33-48, 49-96 against 1-6, and gamma, the
  inverse-variance-weighted no-intercept fit of log OR_bin = gamma * log2(mid_bin / 6) (bootstrap jointly).
- SECONDARY (pre-registered, reported with direction, not part of the primary verdict):
  (s1) err_run slope: within-learner MH OR of STOP for k = 2 vs k = 1 among failures, strata learner x position band
       (1-6, 7-16, 17-96); compared with the rule's own OR(k=2 vs 1) from its recorded hazards.
  (s2) level: observed / expected stops after failures at t 1-6, E from the rule replayed on the observed failures
       (below). In EdNet a sitting can also end because the learner finished what they meant to do, so O is an upper
       bound on quitting there; in ASSISTments skill builders an assignment cannot be completed on a wrong answer.
  (s3) stopping after a CORRECT attempt (the rule: never, inside assigned work): marginal hazard by position bin and
       the within-learner OR long vs short.
  (s4) time: within-learner MH OR of STOP after a failure for elapsed >= 20 min vs < 5 min (strata learner x k);
       collinear with position, descriptive.
  (s5) accuracy by position (the .05-per-slot fatigue term): within-learner mean accuracy at t 9-96 minus t 1-6,
       descriptive.
Inference: learner-level bootstrap (the unit that carries the dependence; 1,000 draws, Poisson(1) weights per
learner), 95% percentile intervals. Rows are never resampled or permuted.

THE RULE ON THE SAME STRUCTURE (`sim`). The simulator is built (spent seeds 0, 1, 2; N 1,500; world.py defaults) and
run through school_day from day 46 (the evaluator's year-1 start) for 180 days with quit_chance wrapped (in memory, in
this process) to record, at every call, err_run, the ability-attribution flag and the hazard. offset = logit(p) -
Q_RUN * err_run. E(k) = mean over recorded calls with the same k bucket of sigmoid(offset + Q_RUN * k). On real data
each failed attempt with run k gets E(k), so O/E by position bin is the rule replayed on the observed failure
sequences. The recording also gives the rule's attempts per learner-day and the within-day trend of the hazard by
failure ordinal (does the rule as fired rise within a day through attribution, given k?).

CONTROLS AND DETECTION FLOOR (`floor`, run before `real`). Synthetic sittings shaped like each corpus: the real
learners' sittings-per-learner counts and accuracies (structure only); accuracy per sitting = sigmoid(logit(acc_i) +
N(0, .5)); learner frailty u_i ~ N(0, 1) and sitting frailty v_s ~ N(0, .5) on the stop logit; after a correct
attempt a constant stop hazard h_c set by bisection so the RULE world's mean sitting length matches the corpus's
(structure); after a failure logit P(stop) = logit E(k) + u_i + v_s + log PLANT(t); sittings capped at 200 (censored,
no stop). err_run resets at each synthetic sitting's start (both the generator and the instrument use it so).
Worlds (3 seeds each): RULE PLANT = 1 (the simulator's rule); RISING PLANT = (max(t,6)/6)^0.6 (x1.8 at t 16, x2.3 at
24); FALLING PLANT = (max(t,6)/6)^-0.6; STRESS = RULE with sitting frailty SD 1.0 (reported, not gating: sitting
frailty selects calm sittings into long positions and biases the OR DOWN, toward OVER-PREDICTS, so a real
UNDER-PREDICTS reading is conservative against it). The floor passes for a corpus when RULE reads CONSISTENT, RISING
reads UNDER-PREDICTS and FALLING reads OVER-PREDICTS on 3 of 3 seeds each. If it fails, that corpus's primary verdict
is UNANSWERABLE (FLOOR FAILED) and no real number is read as a finding.
The RULE world is the control: the null the instrument must centre on, with the corpus's structure and both frailties.
A permutation of rows (or of stop labels within learner) is not used: it would break the one-stop-per-sitting structure
and centre at 1 by construction.

POSITIVITY (gate, per corpus, primary G): at least 300 learners with failed attempts at both short and long positions
in one k stratum, and at least 200 stops after a failure at long positions. Otherwise UNANSWERABLE (POSITIVITY).

VERDICTS (fixed now; per corpus, primary G = 30 min; 95% learner-bootstrap interval of the primary OR):
- "SIMULATOR RULE CONSISTENT"              interval inside [0.80, 1.25]
- "UNDER-PREDICTS LONG-SESSION STOPPING"   interval lower bound > 1.25 (stopping per failure rises with length; the
                                           rule's flat hazard keeps learners in long sittings too long)
- "OVER-PREDICTS LONG-SESSION STOPPING"    interval upper bound < 0.80 (it falls with length; the rule ends long
                                           sittings too often)
- "IMPRECISE"                              anything else
- "UNANSWERABLE (POSITIVITY)" / "UNANSWERABLE (FLOOR FAILED)"
A verdict whose G = 10 or 60 min reading differs is printed with " (GAP-SENSITIVE)".
Secondary (s1): "ERR-RUN SLOPE CONSISTENT" if the interval of log OR(k2 vs k1) minus the rule's lies in [-0.25, 0.25];
"STEEPER THAN RULE" if its lower bound > 0.25; "SHALLOWER THAN RULE" if its upper bound < -0.25; else "IMPRECISE".
Secondary (s2): "LEVEL CONSISTENT" if O/E's interval lies in [0.67, 1.5]; "RULE TOO LOW" if its lower bound > 1.5;
"RULE TOO HIGH" if its upper bound < 0.67; else "IMPRECISE".

CANDIDATE REPLACEMENT (`real` writes out/candidate_quit_curve.json). Per corpus: the per-bin within-learner OR curve
with intervals, gamma, the err_run OR, the level ratio and the after-correct hazard by bin, with provenance (corpus id,
MD5, G, this script and its commit). The floor shows how much the instrument attenuates a planted gamma (sitting frailty selects calm sittings into long
positions): gamma_cal = gamma x 0.6 / (mean gamma read in the corpus's three RISING floor worlds) is reported beside
gamma and is the value the candidate carries. Use: multiply the rule's odds by PLANT(t) = (max(t,6)/6)^gamma_cal at
sitting slot t,
in the evaluator's own adapter; world.py and the evaluator's committed defaults are not changed here.

COMPUTE. nice -n 15, one process, numpy single-threaded.

    python3 stopping_hazard.py prep-ednet     # scratchpad/stopping-hazard/ednet.npz  (reads the KT1 zip)
    python3 stopping_hazard.py prep-assist    # scratchpad/stopping-hazard/assist.npz (reads the 2012-13 zip)
    python3 stopping_hazard.py sim            # out/sim_rule.json
    python3 stopping_hazard.py floor          # out/floor.json   (structure only from the corpora)
    python3 stopping_hazard.py real           # out/result.json, out/candidate_quit_curve.json

CHANGES (after the pre-registration commit cacef4f3b).
1. 2026-11-12, after the real run: `posthoc` added (exploratory, labelled so in out/posthoc.json): the within-learner
   error-run curve for k = 2..7+ against k = 1 and a per-extra-error slope beta, because (s1) read the rule's error-run
   slope as about a third of the data's and the primary reads the position term as missing, so the two point in
   opposite directions on long sittings; and the completion of a fixed 6/12/24-attempt sitting under the rule, the rule
   x the position term, and the measured error-run slope x the position term. Nothing pre-registered was changed.
   Run note: set LDA_SCRATCH_DIR to the session scratchpad (shared.paths falls back to external/).
"""
from __future__ import annotations

import csv
import io
import json
import os
import subprocess
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
MODEL = ROOT / "studies" / "simulation" / "whole-model"
sys.path.insert(0, str(ROOT))
from shared.paths import scratch_root  # noqa: E402

SCR = scratch_root()
WORK = SCR / "stopping-hazard"

GAPS = (30, 10, 60)  # minutes; primary first
SHORT = (1, 6)
LONG = (9, 96)
BINS = [(7, 8), (9, 12), (13, 16), (17, 24), (25, 32), (33, 48), (49, 96)]
LO_OK, HI_OK = 0.80, 1.25
N_BOOT = 1000
EDNET_LEARNERS = 200_000
SIM_SEEDS = (0, 1, 2)
SIM_N, SIM_START, SIM_DAYS = 1500, 46, 180
CAP = 200
MD5 = {"ednet": "6ffe7ec06bd793a6e0a6ec80b1e0e1b2", "assist": "049675fdba1f887fa7917c051e0e6c46"}


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return np.log(p / (1 - p))


# ------------------------------------------------------------------------------------------------ prep

def prep_ednet():
    sys.path.insert(0, str(ROOT / "shared"))
    from shared.corpus import kt1_members
    key = {}
    with open(SCR / "ednet" / "contents" / "questions.csv", newline="") as fh:
        for r in csv.DictReader(fh):
            key[r["question_id"]] = r["correct_answer"].strip()
    z, members = kt1_members(SCR / "ednet-kt1.zip", EDNET_LEARNERS)
    L, T, Y = [], [], []
    skipped = 0
    with z:
        for i, m in enumerate(members):
            with z.open(m) as fh:
                rd = csv.reader(io.TextIOWrapper(fh))
                next(rd)
                for r in rd:
                    a = key.get(r[2])
                    if not a:
                        skipped += 1
                        continue
                    L.append(i)
                    T.append(int(r[0]) / 1000.0)
                    Y.append(1 if r[3].strip() == a else 0)
            if i % 20000 == 0:
                print(f"  ednet {i:,} learners, {len(L):,} rows", flush=True)
    L, T, Y = np.array(L, np.int32), np.array(T, np.float64), np.array(Y, np.int8)
    o = np.lexsort((np.arange(len(L)), T, L))  # learner, time, file order
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(WORK / "ednet.npz", learner=L[o], t=T[o], tend=T[o], y=Y[o])
    print(f"ednet: {len(L):,} attempts, {len(np.unique(L)):,} learners, {skipped:,} rows without a key")


def prep_assist():
    def ts(s):
        s = s.strip()
        if not s:
            return np.nan
        return datetime.fromisoformat(s).timestamp()
    seen = set()
    users, L, T, TE, Y, PID = {}, [], [], [], [], []
    drop = {"scaffold": 0, "open_response": 0, "dup": 0, "no_time": 0}
    with zipfile.ZipFile(SCR / "assist2012.zip") as z:
        name = z.namelist()[0]
        with z.open(name) as raw:
            rd = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace"))
            for n, r in enumerate(rd):
                if r["original"].strip() != "1":
                    drop["scaffold"] += 1
                    continue
                if r["problem_type"].strip() == "open_response":
                    drop["open_response"] += 1
                    continue
                pl = r["problem_log_id"]
                if pl in seen:
                    drop["dup"] += 1
                    continue
                seen.add(pl)
                t0 = ts(r["start_time"])
                if np.isnan(t0):
                    drop["no_time"] += 1
                    continue
                te = ts(r["end_time"])
                u = users.setdefault(r["user_id"], len(users))
                L.append(u)
                T.append(t0)
                TE.append(te if not np.isnan(te) else t0)
                Y.append(1 if r["correct"].strip() in ("1", "1.0") else 0)
                PID.append(int(pl))
                if n % 1_000_000 == 0:
                    print(f"  assist {n:,} rows read, {len(L):,} kept", flush=True)
    L, T, TE, Y, PID = (np.array(L, np.int32), np.array(T), np.array(TE), np.array(Y, np.int8),
                        np.array(PID, np.int64))
    o = np.lexsort((PID, T, L))
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(WORK / "assist.npz", learner=L[o], t=T[o], tend=TE[o], y=Y[o])
    print(f"assist: {len(L):,} main-problem attempts, {len(users):,} learners; dropped {drop}")


# ------------------------------------------------------------------------------------------------ structure

def structure(d, gap_min):
    """Per attempt: sitting id, position, stop flag, elapsed minutes, err_run (learner-log consecutive failures)."""
    L, t, te, y = d["learner"], d["t"], d["tend"], d["y"].astype(np.int64)
    n = len(L)
    new_l = np.ones(n, bool)
    new_l[1:] = L[1:] != L[:-1]
    gap = np.full(n, np.inf)
    gap[1:] = t[1:] - te[:-1]  # EdNet: te = t (start to start); ASSISTments: previous end to this start
    new_s = new_l | (gap > gap_min * 60)
    sid = np.cumsum(new_s) - 1
    start_idx = np.flatnonzero(new_s)
    pos = np.arange(n) - start_idx[sid] + 1
    stop = np.zeros(n, bool)
    stop[start_idx[1:] - 1] = True
    stop[-1] = True
    elapsed = (t - t[start_idx[sid]]) / 60.0
    err = err_run(L, y, new_l)
    return {"sid": sid, "pos": pos, "stop": stop, "elapsed": elapsed, "err": err, "learner": L, "y": y}


def err_run(L, y, reset):
    """Consecutive failures up to and including each attempt, reset by a correct answer or by `reset`."""
    n = len(y)
    seg = np.cumsum(reset | (y == 1))  # a new segment at each reset and at each correct answer
    idx = np.arange(n)
    first = np.full(seg.max() + 1, n, np.int64)
    np.minimum.at(first, seg, idx)
    run = idx - first[seg] + 1
    starts_correct = (y[first[seg]] == 1)
    run = np.where(starts_correct, run - 1, run)
    return np.where(y == 1, 0, run)


def kbucket(k):
    return np.minimum(k, 3)


# ------------------------------------------------------------------------------------------------ MH machinery

def mh_parts(learner, stratum, grp, stop, mask, n_learners):
    """Per-learner Mantel-Haenszel numerator and denominator for group 1 vs group 0 among `mask` rows.
    stratum: a small int (k bucket or band) combined with the learner."""
    m = mask & (grp >= 0)
    S_N = int(stratum.max()) + 1
    key = learner[m].astype(np.int64) * S_N + stratum[m]
    g, s = grp[m], stop[m].astype(np.int64)
    size = n_learners * S_N
    a = np.bincount(key, weights=(g == 1) & (s == 1), minlength=size)
    b = np.bincount(key, weights=(g == 1) & (s == 0), minlength=size)
    c = np.bincount(key, weights=(g == 0) & (s == 1), minlength=size)
    dd = np.bincount(key, weights=(g == 0) & (s == 0), minlength=size)
    nn = a + b + c + dd
    with np.errstate(invalid="ignore", divide="ignore"):
        R = np.where(nn > 0, a * dd / nn, 0.0)
        S = np.where(nn > 0, b * c / nn, 0.0)
    R = R.reshape(n_learners, S_N).sum(1)
    S = S.reshape(n_learners, S_N).sum(1)
    inf = ((a + b) > 0) & ((c + dd) > 0) & ((a + c) > 0)
    informative = int(np.unique(np.flatnonzero(inf) // S_N).size)
    return R, S, informative, int(a.sum()), int(c.sum())


def boot_weights(n_learners, seed=7):
    """Learner-level Poisson(1) bootstrap weights, N_BOOT x learners (uint8)."""
    rng = np.random.default_rng(seed)
    return rng.poisson(1.0, (N_BOOT, n_learners)).astype(np.uint8)


def ratio_ci(num, den, W):
    est = num.sum() / den.sum() if den.sum() > 0 else np.nan
    nb, db = [], []
    for i in range(0, len(W), 100):
        w = W[i:i + 100].astype(np.float32)
        nb.append(w @ num.astype(np.float32))
        db.append(w @ den.astype(np.float32))
    nb, db = np.concatenate(nb).astype(float), np.concatenate(db).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        bs = np.where(db > 0, nb / db, np.nan)
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return float(est), [float(lo), float(hi)], bs


def pos_group(pos, lo_hi_cmp, ref=SHORT):
    g = np.full(len(pos), -1, np.int8)
    g[(pos >= ref[0]) & (pos <= ref[1])] = 0
    g[(pos >= lo_hi_cmp[0]) & (pos <= lo_hi_cmp[1])] = 1
    return g


def verdict(ci, pos_ok):
    if not pos_ok:
        return "UNANSWERABLE (POSITIVITY)"
    lo, hi = ci
    if lo >= LO_OK and hi <= HI_OK:
        return "SIMULATOR RULE CONSISTENT"
    if lo > HI_OK:
        return "UNDER-PREDICTS LONG-SESSION STOPPING"
    if hi < LO_OK:
        return "OVER-PREDICTS LONG-SESSION STOPPING"
    return "IMPRECISE"


def primary(st, n_learners, W=None, with_bins=True):
    """Primary OR (+ per-bin ORs and gamma). W: list of bootstrap weight vectors (shared across statistics)."""
    fail = (st["y"] == 0) & (st["pos"] <= LONG[1])
    kb = kbucket(st["err"])
    R, S, inf, a_long, c_short = mh_parts(st["learner"], kb, pos_group(st["pos"], LONG), st["stop"], fail, n_learners)
    pos_ok = inf >= 300 and a_long >= 200
    res = {"informative_learners": inf, "stops_after_failure_long": a_long, "stops_after_failure_short": c_short,
           "positivity_ok": bool(pos_ok)}
    if W is None:
        res["or"] = float(R.sum() / S.sum()) if S.sum() > 0 else float("nan")
        return res, None
    est, ci, _ = ratio_ci(R, S, W)
    res.update({"or": est, "ci": ci, "verdict": verdict(ci, pos_ok)})
    if with_bins:
        parts = []
        for b in BINS:
            Rb, Sb, infb, ab, _ = mh_parts(st["learner"], kb, pos_group(st["pos"], b), st["stop"], fail, n_learners)
            parts.append((b, Rb, Sb, ab, infb))
        x = np.array([np.log2(((b[0] + b[1]) / 2) / 6) for b, *_ in parts])
        bins_out, logs = [], []
        for b, Rb, Sb, ab, infb in parts:
            e, c, bs = ratio_ci(Rb, Sb, W)
            bins_out.append({"bin": list(b), "or": e, "ci": c, "stops": ab, "informative_learners": infb})
            logs.append(np.log(bs))
        logs = np.array(logs)  # bins x boot
        y0 = np.array([np.log(bo["or"]) if bo["or"] > 0 else np.nan for bo in bins_out])
        var = np.nanvar(logs, axis=1)
        ok = np.isfinite(y0) & (var > 0) & np.all(np.isfinite(logs), axis=1)
        wv = np.where(ok, 1 / np.where(var > 0, var, 1), 0)
        gamma = float(np.sum(wv * x * np.where(ok, y0, 0)) / np.sum(wv * x * x))
        gb = np.sum((wv * x)[:, None] * np.where(ok[:, None], logs, 0), 0) / np.sum(wv * x * x)
        res["bins"] = bins_out
        res["gamma"] = {"est": gamma, "ci": [float(np.percentile(gb, 2.5)), float(np.percentile(gb, 97.5))],
                        "form": "log OR(t) = gamma * log2(max(t,6)/6), fitted on bin midpoints, inverse-variance weights"}
    return res, (R, S)


# ------------------------------------------------------------------------------------------------ simulator rule

def run_sim():
    sys.path.insert(0, str(MODEL))
    import world as W
    W.N_LEARNERS = SIM_N
    Q_RUN = W.Q_RUN
    recs = {"k": [], "p": [], "ab": [], "ord": [], "seed": []}
    per_day = []
    orig_q = W.quit_chance
    orig_a = W.attempt
    state = {"cnt": None, "fcnt": None, "day": None}

    def wrap_q(w, idx, d):
        p = orig_q(w, idx, d)
        if state["day"] != w.day:
            state["fcnt"] = np.zeros(W.N_LEARNERS, int)
            state["day"] = w.day
        state["fcnt"][idx] += 1
        recs["k"].append(w.err_run[idx, d].copy())
        recs["p"].append(np.asarray(p).copy())
        recs["ab"].append((w.last_attr[idx] == 1).copy())
        recs["ord"].append(state["fcnt"][idx].copy())
        recs["seed"].append(np.full(len(idx), state["seed"]))
        return p

    def wrap_a(w, idx, d, *a, **k):
        if d == W.MATHS and state["cnt"] is not None:
            state["cnt"][idx] += 1
        return orig_a(w, idx, d, *a, **k)

    for seed in SIM_SEEDS:
        state["seed"] = seed
        w = W.build(seed)
        while w.day < SIM_START:
            W.school_day(w)
        W.quit_chance, W.attempt = wrap_q, wrap_a
        for _ in range(SIM_DAYS):
            state["cnt"] = np.zeros(W.N_LEARNERS, int)
            W.school_day(w)
            per_day.append(state["cnt"][state["cnt"] > 0])
        W.quit_chance, W.attempt = orig_q, orig_a
    k = np.concatenate(recs["k"]).astype(int)
    p = np.concatenate(recs["p"])
    ab = np.concatenate(recs["ab"])
    ordn = np.concatenate(recs["ord"])
    off = logit(p) - Q_RUN * k
    kb = kbucket(k)
    E = {}
    for kk in range(1, 41):
        sel = kb == min(kk, 3)
        E[kk] = float(sigmoid(off[sel] + Q_RUN * kk).mean())
    by_k = {int(kk): {"n": int((k == kk).sum()), "mean_p": float(p[k == kk].mean())} for kk in range(1, 11)
            if (k == kk).any()}
    # rule's own OR(k2 vs k1), marginal
    or_k21 = (E[2] / (1 - E[2])) / (E[1] / (1 - E[1]))
    # within-day trend by failure ordinal, given k bucket: mean p at ordinal >= 3 vs ordinal 1
    trend = {}
    for b in (1, 2, 3):
        s1 = (kb == b) & (ordn == 1)
        s3 = (kb == b) & (ordn >= 3)
        if s1.any() and s3.any():
            trend[str(b)] = {"p_ord1": float(p[s1].mean()), "p_ord3plus": float(p[s3].mean()), "n_ord3plus": int(s3.sum())}
    apd = np.concatenate(per_day)
    out = {"what": "the simulator's quit rule as fired in school_day (world.py quit_chance, defaults), recorded in memory",
           "seeds": list(SIM_SEEDS), "n_learners": SIM_N, "days": [SIM_START, SIM_START + SIM_DAYS],
           "constants": {"Q0": W.Q0, "Q_RUN": W.Q_RUN, "Q_AB": W.Q_AB, "Q_PI": W.Q_PI, "Q_MAP": W.Q_MAP, "Q_CLIM": W.Q_CLIM},
           "calls": int(len(p)), "share_ability_attribution": float(ab.mean()),
           "E_k": {str(kk): v for kk, v in E.items()}, "observed_by_k": by_k, "rule_or_k2_vs_k1": or_k21,
           "within_day_trend_by_failure_ordinal": trend,
           "maths_attempts_per_learner_day": {"mean": float(apd.mean()),
                                              "quantiles_5_50_95_max": [float(np.percentile(apd, q)) for q in (5, 50, 95)]
                                              + [int(apd.max())]}}
    OUT.mkdir(exist_ok=True)
    (OUT / "sim_rule.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def load_E():
    s = json.loads((OUT / "sim_rule.json").read_text())
    E = np.array([0.0] + [s["E_k"][str(k)] for k in range(1, 41)])
    return E, s


def E_of(err, E):
    return E[np.clip(err, 0, 40)]


# ------------------------------------------------------------------------------------------------ floor

def corpus_shape(name):
    d = dict(np.load(WORK / f"{name}.npz"))
    st = structure(d, GAPS[0])
    L = d["learner"]
    nl = int(L.max()) + 1
    sits = np.bincount(L[st["pos"] == 1], minlength=nl)
    n_att = np.bincount(L, minlength=nl)
    acc = np.bincount(L, weights=d["y"], minlength=nl) / np.maximum(n_att, 1)
    keep = sits > 0
    mean_len = float(len(L) / sits.sum())
    return {"sits": sits[keep], "acc": np.clip(acc[keep], 0.02, 0.98), "mean_len": mean_len,
            "n_learners": int(keep.sum()), "n_sittings": int(sits.sum()), "n_attempts": int(len(L)),
            "share_sittings_over_8": float(((np.bincount(st["sid"]) > 8).mean())),
            "share_sittings_over_24": float(((np.bincount(st["sid"]) > 24).mean()))}


def simulate(shape, E, plant, h_c, seed, v_sd=0.5, u_sd=1.0):
    rng = np.random.default_rng(seed)
    nl = len(shape["sits"])
    learner = np.repeat(np.arange(nl), shape["sits"])
    ns = len(learner)
    u = rng.normal(0, u_sd, nl)[learner]
    v = rng.normal(0, v_sd, ns)
    pa = sigmoid(logit(shape["acc"][learner]) + rng.normal(0, 0.5, ns))
    alive = np.ones(ns, bool)
    run = np.zeros(ns, int)
    rows = {k: [] for k in ("learner", "sid", "pos", "y", "stop", "err")}
    for t in range(1, CAP + 1):
        idx = np.flatnonzero(alive)
        if not len(idx):
            break
        y = rng.random(len(idx)) < pa[idx]
        run[idx] = np.where(y, 0, run[idx] + 1)
        pf = sigmoid(logit(E_of(run[idx], E)) + u[idx] + v[idx] + np.log(plant(t)))
        p = np.where(y, h_c, pf)
        s = rng.random(len(idx)) < p
        rows["learner"].append(learner[idx]); rows["sid"].append(idx); rows["pos"].append(np.full(len(idx), t))
        rows["y"].append(y.astype(np.int64)); rows["stop"].append(s); rows["err"].append(run[idx].copy())
        alive[idx[s]] = False
    out = {k: np.concatenate(v_) for k, v_ in rows.items()}
    o = np.lexsort((out["pos"], out["sid"]))
    return {k: v_[o] for k, v_ in out.items()}, nl


def calibrate_hc(shape, E, seed=99):
    lo, hi = 1e-4, 0.5
    for _ in range(18):
        mid = (lo * hi) ** 0.5
        st, _ = simulate(shape, E, lambda t: 1.0, mid, seed)
        ml = len(st["pos"]) / (st["pos"] == 1).sum()
        if ml > shape["mean_len"]:
            lo = mid
        else:
            hi = mid
    return (lo * hi) ** 0.5, float(ml)


WORLDS = {"RULE": (lambda t: 1.0, 0.5, True), "RISING": (lambda t: (max(t, 6) / 6) ** 0.6, 0.5, True),
          "FALLING": (lambda t: (max(t, 6) / 6) ** -0.6, 0.5, True), "STRESS": (lambda t: 1.0, 1.0, False)}
EXPECT = {"RULE": "SIMULATOR RULE CONSISTENT", "RISING": "UNDER-PREDICTS LONG-SESSION STOPPING",
          "FALLING": "OVER-PREDICTS LONG-SESSION STOPPING"}


def run_floor():
    E, _ = load_E()
    out = {}
    for name in ("assist", "ednet"):
        t0 = time.time()
        shape = corpus_shape(name)
        h_c, ml = calibrate_hc(shape, E)
        rec = {"shape": {k: v for k, v in shape.items() if k not in ("sits", "acc")}, "h_after_correct": h_c,
               "synthetic_mean_len": ml, "worlds": {}}
        passed = True
        for wname, (plant, vsd, gating) in WORLDS.items():
            reads = []
            for seed in (1, 2, 3):
                st, nl = simulate(shape, E, plant, h_c, 1000 * seed + len(wname), v_sd=vsd)
                W = boot_weights(nl, seed)
                r, _ = primary(st, nl, W, with_bins=True)
                reads.append({k: r[k] for k in ("or", "ci", "verdict", "informative_learners",
                                                  "stops_after_failure_long") } | ({"gamma": r["gamma"]} if "gamma" in r else {}))
            ok = all(x["verdict"] == EXPECT[wname] for x in reads) if gating else None
            if gating and not ok:
                passed = False
            rec["worlds"][wname] = {"gating": gating, "expected": EXPECT.get(wname), "reads": reads, "pass": ok}
            print(name, wname, [(round(x["or"], 3), [round(c, 3) for c in x["ci"]], x["verdict"]) for x in reads], flush=True)
        rec["floor_pass"] = passed
        rec["seconds"] = round(time.time() - t0)
        out[name] = rec
    OUT.mkdir(exist_ok=True)
    (OUT / "floor.json").write_text(json.dumps(out, indent=1))


# ------------------------------------------------------------------------------------------------ real

def secondary(st, nl, W, E, s_rule):
    fail = (st["y"] == 0) & (st["pos"] <= LONG[1])
    kb = kbucket(st["err"])
    pos = st["pos"]
    band = np.where(pos <= 6, 0, np.where(pos <= 16, 1, 2))
    out = {}
    # s1 err_run slope
    g = np.full(len(pos), -1, np.int8)
    g[st["err"] == 1] = 0
    g[st["err"] == 2] = 1
    R, S, inf, _, _ = mh_parts(st["learner"], band, g, st["stop"], fail, nl)
    e, c, bs = ratio_ci(R, S, W)
    rule = float(np.log(s_rule["rule_or_k2_vs_k1"]))
    dl = np.log(bs) - rule
    lo, hi = np.nanpercentile(dl, [2.5, 97.5])
    v = ("ERR-RUN SLOPE CONSISTENT" if lo >= -0.25 and hi <= 0.25 else "STEEPER THAN RULE" if lo > 0.25
         else "SHALLOWER THAN RULE" if hi < -0.25 else "IMPRECISE")
    out["s1_err_run"] = {"or_k2_vs_k1": e, "ci": c, "rule_or": float(np.exp(rule)),
                         "log_or_minus_rule": float(np.log(e) - rule), "ci_log_diff": [float(lo), float(hi)],
                         "informative_learners": inf, "verdict": v}
    # s2 level, and O/E by bin (the rule replayed on the observed failures)
    Ei = E_of(st["err"], E)
    oe = {}
    for lab, (a, b) in [("1-6", SHORT)] + [(f"{x}-{y}", (x, y)) for x, y in BINS]:
        m = fail & (pos >= a) & (pos <= b)
        O = np.bincount(st["learner"][m], weights=st["stop"][m], minlength=nl)
        Ex = np.bincount(st["learner"][m], weights=Ei[m], minlength=nl)
        est, ci, _ = ratio_ci(O, Ex, W if lab == "1-6" else W[:200])
        oe[lab] = {"O": float(O.sum()), "E": float(Ex.sum()), "O_over_E": est, "ci": ci,
                   "observed_hazard": float(O.sum() / m.sum()), "rule_hazard": float(Ex.sum() / m.sum()),
                   "failed_attempts": int(m.sum())}
    lo, hi = oe["1-6"]["ci"]
    out["s2_level"] = {"by_bin": oe, "verdict": ("LEVEL CONSISTENT" if lo >= 0.67 and hi <= 1.5 else "RULE TOO LOW"
                                                 if lo > 1.5 else "RULE TOO HIGH" if hi < 0.67 else "IMPRECISE")}
    # s3 after correct
    corr = (st["y"] == 1) & (pos <= LONG[1])
    haz = {}
    for lab, (a, b) in [("1-6", SHORT)] + [(f"{x}-{y}", (x, y)) for x, y in BINS]:
        m = corr & (pos >= a) & (pos <= b)
        haz[lab] = float(st["stop"][m].mean()) if m.any() else None
    R, S, inf, _, _ = mh_parts(st["learner"], np.zeros(len(pos), np.int64), pos_group(pos, LONG), st["stop"], corr, nl)
    e, c, _ = ratio_ci(R, S, W[:300])
    out["s3_after_correct"] = {"hazard_by_bin": haz, "or_long_vs_short": e, "ci": c, "rule": "0 inside assigned work"}
    # s4 time
    el = st["elapsed"]
    g = np.full(len(pos), -1, np.int8)
    g[el < 5] = 0
    g[el >= 20] = 1
    R, S, inf, _, _ = mh_parts(st["learner"], kb, g, st["stop"], fail, nl)
    e, c, _ = ratio_ci(R, S, W[:300])
    out["s4_time"] = {"or_20min_plus_vs_under_5": e, "ci": c, "informative_learners": inf}
    # s5 accuracy by position, within learner
    sh = (pos >= SHORT[0]) & (pos <= SHORT[1])
    lg = (pos >= LONG[0]) & (pos <= LONG[1])
    ns = np.bincount(st["learner"][sh], minlength=nl); cs = np.bincount(st["learner"][sh], weights=st["y"][sh], minlength=nl)
    nlg = np.bincount(st["learner"][lg], minlength=nl); cl = np.bincount(st["learner"][lg], weights=st["y"][lg], minlength=nl)
    both = (ns > 0) & (nlg > 0)
    diff = np.where(both, cl / np.maximum(nlg, 1) - cs / np.maximum(ns, 1), 0)
    wt = np.where(both, nlg, 0).astype(float)
    est, ci, _ = ratio_ci(diff * wt, wt, W[:300])
    out["s5_accuracy_long_minus_short"] = {"est": est, "ci": ci, "learners": int(both.sum())}
    return out


def git_head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return None


def run_real():
    E, s_rule = load_E()
    floor = json.loads((OUT / "floor.json").read_text())
    res, cand = {}, {}
    for name, cid in (("assist", "assist2012"), ("ednet", "ednet-kt1")):
        d = dict(np.load(WORK / f"{name}.npz"))
        nl = int(d["learner"].max()) + 1
        W = boot_weights(nl, 11)
        r = {"corpus": cid, "md5": MD5[name], "gaps": {}}
        for gap in GAPS:
            st = structure(d, gap)
            p, _ = primary(st, nl, W, with_bins=(gap == GAPS[0]))
            lens = np.bincount(st["sid"])
            p["sittings"] = int(len(lens))
            p["sitting_length_quantiles_50_90_99"] = [float(np.percentile(lens, q)) for q in (50, 90, 99)]
            p["share_attempts_in_sittings_over_8"] = float((lens[st["sid"]] > 8).mean())
            if gap == GAPS[0]:
                p["secondary"] = secondary(st, nl, W, E, s_rule)
            r["gaps"][str(gap)] = p
            print(name, gap, round(p["or"], 3), p.get("ci"), p.get("verdict"), flush=True)
        prim = r["gaps"][str(GAPS[0])]
        v = prim["verdict"]
        if not floor[name]["floor_pass"]:
            v = "UNANSWERABLE (FLOOR FAILED)"
        elif not v.startswith("UNANSWERABLE") and any(r["gaps"][str(g)]["verdict"] != prim["verdict"] for g in GAPS[1:]):
            v += " (GAP-SENSITIVE)"
        r["verdict"] = v
        res[name] = r
        sec = prim["secondary"]
        g_rise = float(np.mean([x["gamma"]["est"] for x in floor[name]["worlds"]["RISING"]["reads"]]))
        cand[cid] = {"gamma": prim["gamma"], "gamma_cal": prim["gamma"]["est"] * 0.6 / g_rise,
                     "gamma_cal_ci": [c * 0.6 / g_rise for c in prim["gamma"]["ci"]], "floor_rising_gamma_read": g_rise, "or_bins_vs_1_6": prim["bins"], "primary_or_9_96_vs_1_6": prim["or"],
                     "primary_ci": prim["ci"], "verdict": v, "or_k2_vs_k1": sec["s1_err_run"]["or_k2_vs_k1"],
                     "level_O_over_E_1_6": sec["s2_level"]["by_bin"]["1-6"]["O_over_E"],
                     "level_ci": sec["s2_level"]["by_bin"]["1-6"]["ci"],
                     "after_correct_hazard_by_bin": sec["s3_after_correct"]["hazard_by_bin"],
                     "gap_min": GAPS[0], "md5": MD5[name]}
    OUT.mkdir(exist_ok=True)
    res["rule"] = {"E_k_1_6": [s_rule["E_k"][str(k)] for k in range(1, 7)], "rule_or_k2_vs_k1": s_rule["rule_or_k2_vs_k1"]}
    (OUT / "result.json").write_text(json.dumps(res, indent=1))
    cand_doc = {
        "what": "Candidate replacement for the position dependence of the simulator's quit rule (research only; not a "
                "default anywhere). Multiply the odds of world.quit_chance by PLANT(t) = (max(t,6)/6)**gamma_cal at sitting "
                "slot t (1-based), in the evaluator's own adapter. world.py is unchanged.",
        "provenance": {"script": "studies/learners/stopping-hazard/stopping_hazard.py", "commit_at_run": git_head(),
                       "sitting_gap_min": GAPS[0], "estimator": "within-learner Mantel-Haenszel OR among failed "
                       "attempts, strata learner x err_run bucket, 1,000 learner bootstraps",
                       "licences": {"assist2012": "ASSISTments terms: analysis only, no redistribution",
                                    "ednet-kt1": "CC BY-NC 4.0, project rule no model training"},
                       "product_use": "needs publication of these results first; research use in the simulator only"},
        "corpora": cand}
    (OUT / "candidate_quit_curve.json").write_text(json.dumps(cand_doc, indent=1))


# ------------------------------------------------------------------------------------------------ post hoc (see CHANGES)

def run_posthoc():
    """Exploratory, added after the real run (CHANGES 1): the error-run curve beyond k = 2, and what the measured
    terms do to completion of a fixed-length sitting compared with the rule."""
    E, s_rule = load_E()
    cand = json.loads((OUT / "candidate_quit_curve.json").read_text())
    out = {"what": "exploratory (CHANGES 1); not pre-registered", "corpora": {}}
    for name, cid in (("assist", "assist2012"), ("ednet", "ednet-kt1")):
        d = dict(np.load(WORK / f"{name}.npz"))
        nl = int(d["learner"].max()) + 1
        W = boot_weights(nl, 13)[:300]
        st = structure(d, GAPS[0])
        pos = st["pos"]
        fail = (st["y"] == 0) & (pos <= LONG[1])
        band = np.where(pos <= 6, 0, np.where(pos <= 16, 1, 2))
        kc = {}
        xs, ys, ws = [], [], []
        for k in (2, 3, 4, 5, 6, 7):
            g = np.full(len(pos), -1, np.int8)
            g[st["err"] == 1] = 0
            g[(st["err"] == k) if k < 7 else (st["err"] >= 7)] = 1
            R, S, inf, a, _ = mh_parts(st["learner"], band, g, st["stop"], fail, nl)
            e, c, bs = ratio_ci(R, S, W)
            kc[str(k) if k < 7 else "7+"] = {"or_vs_k1": e, "ci": c, "stops": a}
            v = np.nanvar(np.log(bs))
            if e > 0 and v > 0:
                xs.append(k - 1); ys.append(np.log(e)); ws.append(1 / v)
        xs, ys, ws = map(np.array, (xs, ys, ws))
        beta = float(np.sum(ws * xs * ys) / np.sum(ws * xs * xs))
        g_cal = cand["corpora"][cid]["gamma_cal"]
        b1 = float(logit(E[1]))
        comp = {}
        for acc in (0.5, 0.65, 0.8):
            for L in (6, 12, 24):
                row = {}
                for lab, qrun, gam in (("rule", s_rule["constants"]["Q_RUN"], 0.0),
                                       ("rule_x_position", s_rule["constants"]["Q_RUN"], g_cal),
                                       ("measured_k_and_position", beta, g_cal)):
                    rng = np.random.default_rng(5)
                    n = 200_000
                    alive = np.ones(n, bool)
                    run = np.zeros(n, int)
                    for t in range(1, L + 1):
                        y = rng.random(n) < acc
                        run = np.where(y, 0, run + 1)
                        p = sigmoid(b1 + qrun * (np.maximum(run, 1) - 1) + gam * np.log2(max(t, 6) / 6))
                        alive &= ~(~y & (rng.random(n) < p))
                    row[lab] = float(alive.mean())
                comp[f"acc{acc}_len{L}"] = row
        out["corpora"][cid] = {"err_run_or_vs_k1": kc, "beta_per_extra_error": beta, "rule_Q_RUN": s_rule["constants"]["Q_RUN"],
                               "completion_fixed_sitting": comp,
                               "completion_note": "share finishing a sitting of L attempts at constant accuracy, err_run "
                               "starting at 0, base logit = logit E(1) of the rule (population mean), no heterogeneity"}
        print(cid, round(beta, 3), json.dumps(comp))
    (OUT / "posthoc.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"prep-ednet": prep_ednet, "prep-assist": prep_assist, "sim": run_sim, "floor": run_floor,
     "real": run_real, "posthoc": run_posthoc}.get(cmd, lambda: sys.exit(__doc__))()
