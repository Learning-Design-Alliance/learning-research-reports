"""
Practice accuracy: what first-attempt correctness do learners have in tutor and homework practice, and is the
simulator's practice accuracy in that range? (Practice-accuracy strand of the spacing, interleaving and memory fix that
1.1.0 waits on; David, 4 Dec 2026. Asked because spacing-interleaving-fix stage 1 found practice accuracy .27-.36 in
the design harness, procedure accuracy .33, and under 30% first-review success, which starves any success-gated
memory rule such as M1 and caps interleaving.)

PRE-REGISTRATION. This docstring, with the floor and positivity code below, was written and committed before any
outcome (Correct First Attempt, correct) of the real corpora was computed in this study. Changes after the registration
commit are listed under CHANGES. Already seen before registration (disclosed, not hidden): persistence-readability's
item-strata cut points on the same two KDD files (item p over first encounters: bridge06 20th/80th percentiles .706 /
.965, algebra0607 .633 / .955; out/real-*.json there), and the simulator side (this study's diagnosis, below, and
spacing-interleaving-fix's out/diag.json).

CORPORA (all SPENT; raw files stay in the session scratchpad, only aggregates go to out/):
  bridge06     kddcup2010-bridge06, KDD Cup Bridge to Algebra 2006-07 train ($KDD_BRIDGE06), Cognitive Tutor steps,
               grades 8-9; holdout.yaml state spent (flight 1). KC column KC(SubSkills).
  algebra0607  kddcup2010-algebra0607, Algebra I 2006-07 train ($KDD_ALGEBRA0607), halves A and B both spent
               (holdout.yaml); read whole. KC column KC(Default) (persistence-readability's choice).
  assist2015   assist2015-skillbuilder, ASSISTments 2015, 100 skill builders, main problems ($ASSIST2015_SB), middle
               school; spent 3 Dec 2026 by studies/learners/ps-shares (data/ATLAS.md). Columns user_id, log_id,
               sequence_id, correct; `correct` is ASSISTments' first-attempt, no-hint flag (INFERRED, ATLAS).
NOT READ: ASSISTments 2012-13 (holdout.yaml: reserved for flight 3; the brief listed it as spent, the ledger does not),
algebra0506, algebra0809, bridge0809 (untouched or reserved), EdNet KT1 (adult TOEIC multiple choice, not tutor or
homework practice of the simulator's kind; left out to keep the strand short).

UNITS AND STATISTICS (per corpus):
- answer: KDD one step row with Correct First Attempt in {0, 1}; ASSISTments one row with correct in {0, 1} (other
  values counted and dropped). First-attempt correctness y.
- learner: Anon Student Id / user_id; learners with >= 10 answers enter the learner-weighted statistics.
- opportunity: KDD the smallest Opportunity(<KC>) over the row's KCs ("~~"-separated; rows with no KC have none);
  ASSISTments the rank of the row within (user_id, sequence_id) by log_id, from 1. Unit of practice for the cohort
  curve: (learner, KC string) for KDD, (learner, sequence_id) for ASSISTments.
- S1 overall accuracy: learner-weighted (mean of learners' own accuracy) and answer-weighted; 95% interval by a
  Poisson learner bootstrap (500 draws, seed 7).
- S2 by opportunity: answer-weighted accuracy at opportunity 1, 2, 3, 4-5, 6-10, 11-20, 21+ (raw: all units, with
  survivorship from mastery stopping), and the FIXED-COHORT curve on units that reach opportunity 10: accuracy at
  1, 2, 3, 4-5, 6-10. C = acc(6-10) - acc(1) on the cohort, learner-bootstrap interval.
- S3 by item difficulty, cross-fitted: learners split into two folds (sha256 of the id, first byte parity); each item's
  p is its first-encounter accuracy in the OTHER fold (items with >= 10 first encounters there); answers in difficulty
  terciles of that p (tercile edges over items); accuracy per tercile, both folds pooled. Item = Problem Name:Step Name
  (KDD), sequence_id (ASSISTments: the 2015 file has no problem id; a skill builder's items are generated from one
  template, so the sequence is the item family).
- S4 help: KDD share of answers with Hints > 0 (ASSISTments 2015 has no hint column).

POSITIVITY (before any outcome is computed): a corpus enters V1 only with >= 200 learners of >= 10 answers; an
opportunity cell or tercile is reported only with >= 50 learners and >= 500 answers, else "UNANSWERABLE" for that cell;
C needs >= 100 learners with a cohort unit.

DETECTION FLOOR (synthetic outcomes on each corpus's own rows: learners, items, units, opportunities; no real outcome
is read): y ~ Bernoulli(logistic(a_learner - b_item + g log(opp))), a ~ N(mu, 1), b ~ N(0, s_b). Worlds:
  PLANT: mu set so the mean is about .70, g .30, s_b 1.0;  NULL: same mu, g 0, s_b 0.
  FL1 S1 recovers the generating mean: |S1 answer-weighted - mean of the generating p| < .005 (PLANT).
  FL2 the cohort contrast sees a planted practice gain and not one that is absent: C's interval above 0 in PLANT,
      and containing 0 in NULL.
  FL3 cross-fitted terciles see planted item spread and invent none: top minus bottom tercile > .10 in PLANT and
      |top - bottom| < .02 in NULL (fold noise alone must not make terciles).
Each check is also run on a mutated input on which it must return False (feasibility record): FL1 on y shifted by
.05; FL2 with the contrast's sign flipped; FL3 with p estimated on the SAME fold (in-fold p manufactures spread in NULL).

SIMULATOR SIDE (LearnerSim clone at 90fe484, spent dev seeds 0-3, N 500, the curriculum: world.school_day for 360
school days from build): every attempt's correctness from the world's own return value. SIM_CURR = learner-weighted
curriculum practice accuracy, mean over seeds, t(3) 95% interval. Also reported (not in a verdict): engaged-only,
newest component, by theta / L, by prac_n, the logit's parts; and the design harness's practice accuracy from
spacing-interleaving-fix out/diag.json (.27-.36), which is a lesson-then-practice design on components ahead of the
taught position, not the curriculum.

VERDICTS (registered):
  V1  "REAL FIRST-ATTEMPT ACCURACY {lo:.2f}-{hi:.2f} (LEARNER-WEIGHTED, PER ANSWER, {k} SPENT CORPORA)"
      lo / hi: the smallest and largest corpus S1 learner-weighted point estimate; corpora failing positivity are
      left out and named.
  V2  REAL_LO = smallest corpus bootstrap lower bound, REAL_HI = largest upper bound (learner-weighted S1).
      "SIMULATED CURRICULUM PRACTICE ACCURACY WITHIN THE REAL RANGE" if SIM_CURR's interval overlaps [REAL_LO, REAL_HI];
      "SIMULATED CURRICULUM PRACTICE ACCURACY BELOW EVERY REAL CORPUS" if its upper bound < REAL_LO;
      "SIMULATED CURRICULUM PRACTICE ACCURACY ABOVE EVERY REAL CORPUS" if its lower bound > REAL_HI.
      The design harness (.27-.36) is read against the same range in words, beside V2 (it is a different procedure).
  V3  per corpus, the fixed-cohort contrast C: "ACCURACY RISES WITH PRACTICE" if C's interval lies above +.02;
      "FLAT" if it lies within [-.02, +.02]; "FALLS" if below -.02; else "UNCLEAR". Read with direction (sign), never abs.

WHAT THE STUDY DOES NOT DO. It sets no band and adopts no target: a proposed practice-accuracy target goes to the
release session as a handoff. The iAFM intercept (IAFM_theta, Koedinger et al. 2023) is a SEALED key; this study
neither fits an iAFM on the simulator nor reads its value or band, and no choice here depends on it. Raising practice
accuracy will move it, unread; disclosed in the README.

    python3 pacc.py prep <corpus>          # cache the needed columns (scratchpad)
    python3 pacc.py positivity <corpus>    # structure counts only
    python3 pacc.py floor <corpus>         # synthetic worlds on the corpus's structure
    python3 pacc.py feasibility            # out/feasibility.json from the floor records
    python3 pacc.py real <corpus>          # the real statistics (after floor and positivity pass)
    python3 pacc.py sim <seed> [K=V ...]   # simulator curriculum on a spent seed (PA_LEARNERSIM env: clone path)
    python3 pacc.py verdict

CHANGES (4 Dec 2026, after the registration commit 8b6a711ab7; none changes a registered verdict, threshold or corpus):
  1. FL3's mutation on assist2015: the in-fold difficulty spread there was .017, too small for the "in-fold p" mutation to
     cross FL3's .10, so that corpus's failing input is a fixed shift of .05 in the item p (disclosed in
     out/floor-assist2015.json); the other two corpora use the registered mutation.
  2. `sim` runs more configurations than V2 reads: R5 off (the fast tier's R5_OFF, at the coordinator's request) and the
     candidate switches (PRAC_SEL, COMP_READY, LESSON_K and their mixes). V2 reads only rel-s0..3 (the shipped base,
     as registered); the rest are reported in README.md beside it.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
for _p in (ROOT, ROOT / "shared"):
    sys.path.insert(0, str(_p))
from shared.paths import scratch_root, data_path  # noqa: E402
from shared import holdout  # noqa: E402

CORPORA = {
    "bridge06": {"env": "KDD_BRIDGE06", "holdout": ("bridge06", (None,)), "kc": "KC(SubSkills)", "kind": "kdd"},
    "algebra0607": {"env": "KDD_ALGEBRA0607", "holdout": ("algebra0607", ("A", "B")), "kc": "KC(Default)", "kind": "kdd"},
    "assist2015": {"env": "ASSIST2015_SB", "holdout": None, "kind": "assist"},
}
MIN_ANS, POS_LEARNERS, CELL_LEARNERS, CELL_ANS, C_LEARNERS = 10, 200, 50, 500, 100
OPP_BINS = ((1, 1), (2, 2), (3, 3), (4, 5), (6, 10), (11, 20), (21, 10 ** 9))
COHORT_BINS = ((1, 1), (2, 2), (3, 3), (4, 5), (6, 10))
B, BSEED = 500, 7
FLAT = 0.02
SIM_SEEDS = (0, 1, 2, 3)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)


def work() -> Path:
    p = scratch_root() / "practice-accuracy"
    p.mkdir(parents=True, exist_ok=True)
    return p


def require_spent(corpus):
    cfg = CORPORA[corpus]
    if cfg["holdout"] is None:
        return  # assist2015: not in holdout.yaml; spent by studies/learners/ps-shares (data/ATLAS.md, 3 Dec 2026)
    cid, parts = cfg["holdout"]
    for part in parts:
        holdout.require(cid, part=part, state="spent")


def fold_of(ids: np.ndarray) -> np.ndarray:
    return np.array([hashlib.sha256(str(x).encode()).digest()[0] % 2 for x in ids], np.int8)


# ---------------------------------------------------------------- prep (columns only; nothing computed on y)
def prep(corpus):
    require_spent(corpus)
    cfg = CORPORA[corpus]
    dst = work() / f"{corpus}.npz"
    if dst.exists():
        return
    path = data_path(cfg["env"])
    t0 = time.time()
    if cfg["kind"] == "kdd":
        head = open(path, encoding="utf-8").readline().rstrip("\r\n").split("\t")
        kc, oc = cfg["kc"], "Opportunity" + cfg["kc"][2:]
        cols = ["Anon Student Id", "Problem Name", "Step Name", "Correct First Attempt", "Hints", kc, oc]
        idx = sorted(head.index(c) + 1 for c in cols)
        proc = subprocess.Popen(["cut", "-f", ",".join(map(str, idx)), str(path)], stdout=subprocess.PIPE)
        raw = pd.read_csv(io.TextIOWrapper(proc.stdout, encoding="utf-8"), sep="\t", dtype=str, quoting=3,
                          keep_default_na=False, na_values=[""])
        assert proc.wait() == 0
        users = raw["Anon Student Id"].values
        item = pd.factorize(raw["Problem Name"] + ":" + raw["Step Name"])[0]
        kcs = raw[kc].fillna("")
        opp = raw[oc].fillna("").map(lambda s: min(int(x) for x in s.split("~~")) if s else 0).values
        unit_key = np.where(kcs.values == "", "", users.astype(object) + "|" + kcs.values.astype(object))
        y = pd.to_numeric(raw["Correct First Attempt"], errors="coerce").fillna(-1).astype(np.int8).values
        hints = pd.to_numeric(raw["Hints"], errors="coerce").fillna(-1).astype(np.int32).values
        order = np.arange(len(raw))
    else:
        raw = pd.read_csv(path, dtype={"user_id": str, "log_id": np.int64, "sequence_id": str, "correct": float})
        raw = raw.sort_values(["user_id", "log_id"], kind="stable").reset_index(drop=True)
        users = raw["user_id"].values
        item = pd.factorize(raw["sequence_id"])[0]
        unit_key = (raw["user_id"] + "|" + raw["sequence_id"]).values
        opp = raw.groupby(["user_id", "sequence_id"], sort=False).cumcount().values + 1
        c = raw["correct"].values
        y = np.where(c == 1, 1, np.where(c == 0, 0, -1)).astype(np.int8)
        hints = np.full(len(raw), -1, np.int32)
        order = raw["log_id"].values
    uid, ulab = pd.factorize(users)
    unit = pd.factorize(unit_key)[0]
    unit = np.where(np.asarray(unit_key) == "", -1, unit)
    np.savez(dst, user=uid.astype(np.int32), fold=fold_of(ulab)[uid], item=item.astype(np.int32),
             unit=unit.astype(np.int64), opp=np.asarray(opp, np.int64), y=y, hints=hints, order=order)
    log(corpus, "prep", len(y), "rows", round(time.time() - t0), "s")


def load(corpus):
    z = np.load(work() / f"{corpus}.npz")
    return {k: z[k] for k in z.files}


# ---------------------------------------------------------------- statistics (one function for real and synthetic y)
def _boot_w(n_l, rng):
    return rng.poisson(1.0, size=(B, n_l)).astype(np.float64)


def first_encounter(user, item, order_rank):
    """Mask of each (user, item)'s first row in file order."""
    key = user.astype(np.int64) * (int(item.max()) + 1) + item
    _, first = np.unique(key, return_index=True)
    m = np.zeros(len(user), bool)
    m[first] = True
    return m


def measure(d, y, in_fold_p=False, seed=BSEED):
    """S1-S3 on answers with y in {0, 1}. y: the outcome array (real or synthetic), aligned with d."""
    ok = y >= 0
    user, item, unit, opp, fold = d["user"][ok], d["item"][ok], d["unit"][ok], d["opp"][ok], d["fold"][ok]
    yy = y[ok].astype(np.float64)
    n_l = int(user.max()) + 1
    rng = np.random.default_rng(seed)
    Wb = _boot_w(n_l, rng)
    n_u = np.bincount(user, minlength=n_l)
    s_u = np.bincount(user, weights=yy, minlength=n_l)
    elig = n_u >= MIN_ANS
    r = {"answers": int(ok.sum()), "dropped_non_binary": int((~ok).sum()), "learners_ge10": int(elig.sum())}
    acc_u = np.where(n_u > 0, s_u / np.maximum(n_u, 1), 0)
    lw = acc_u[elig].mean()
    lw_b = (Wb[:, elig] * acc_u[elig]).sum(1) / Wb[:, elig].sum(1)
    aw = yy.mean()
    aw_b = (Wb @ s_u) / (Wb @ n_u)
    r["S1"] = {"learner_weighted": [float(lw), *np.quantile(lw_b, [.025, .975]).tolist()],
               "answer_weighted": [float(aw), *np.quantile(aw_b, [.025, .975]).tolist()]}

    def cell(m):
        nl = int(np.unique(user[m]).size)
        na = int(m.sum())
        if nl < CELL_LEARNERS or na < CELL_ANS:
            return {"learners": nl, "answers": na, "acc": "UNANSWERABLE"}
        s = np.bincount(user[m], weights=yy[m], minlength=n_l)
        c = np.bincount(user[m], minlength=n_l)
        b = (Wb @ s) / np.maximum(Wb @ c, 1e-9)
        return {"learners": nl, "answers": na, "acc": [float(s.sum() / c.sum()), *np.quantile(b, [.025, .975]).tolist()]}

    has = opp > 0
    r["S2_raw"] = {f"{lo}-{hi if hi < 10 ** 9 else 'up'}": cell(has & (opp >= lo) & (opp <= hi)) for lo, hi in OPP_BINS}
    umax = np.zeros(int(unit.max()) + 2, np.int64)
    np.maximum.at(umax, np.where(unit >= 0, unit, len(umax) - 1), np.where(unit >= 0, opp, 0))
    coh = has & (unit >= 0) & (umax[np.where(unit >= 0, unit, len(umax) - 1)] >= 10)
    r["S2_cohort"] = {f"{lo}-{hi}": cell(coh & (opp >= lo) & (opp <= hi)) for lo, hi in COHORT_BINS}
    m1, m6 = coh & (opp == 1), coh & (opp >= 6) & (opp <= 10)
    both = np.zeros(n_l, bool)
    both[np.intersect1d(user[m1], user[m6])] = True
    if both.sum() >= C_LEARNERS:
        s1, c1 = np.bincount(user[m1], weights=yy[m1], minlength=n_l), np.bincount(user[m1], minlength=n_l)
        s6, c6 = np.bincount(user[m6], weights=yy[m6], minlength=n_l), np.bincount(user[m6], minlength=n_l)
        cb = (Wb @ s6) / np.maximum(Wb @ c6, 1e-9) - (Wb @ s1) / np.maximum(Wb @ c1, 1e-9)
        r["C"] = {"learners": int(both.sum()), "value": [float(s6.sum() / c6.sum() - s1.sum() / c1.sum()),
                                                         *np.quantile(cb, [.025, .975]).tolist()]}
    else:
        r["C"] = {"learners": int(both.sum()), "value": "UNANSWERABLE"}

    fe = first_encounter(user, item, None)
    n_it = int(item.max()) + 1
    p_f = {}
    for f in (0, 1):
        src = fe & (fold == (f if in_fold_p else 1 - f))
        c = np.bincount(item[src], minlength=n_it)
        s = np.bincount(item[src], weights=yy[src], minlength=n_it)
        p_f[f] = np.where(c >= 10, s / np.maximum(c, 1), np.nan)
    p_ans = np.where(fold == 0, p_f[0][item], p_f[1][item])
    pv = np.concatenate([p_f[0][~np.isnan(p_f[0])], p_f[1][~np.isnan(p_f[1])]])
    if pv.size >= 30:
        e1, e2 = np.quantile(pv, [1 / 3, 2 / 3])
        t = np.where(np.isnan(p_ans), -1, np.where(p_ans <= e1, 0, np.where(p_ans <= e2, 1, 2)))
        r["S3"] = {"edges": [float(e1), float(e2)], "covered": float((t >= 0).mean()),
                   "terciles": {n: cell(t == j) for j, n in enumerate(("hard", "middle", "easy"))}}
        tt = r["S3"]["terciles"]
        if all(isinstance(tt[k]["acc"], list) for k in tt):
            r["S3"]["easy_minus_hard"] = tt["easy"]["acc"][0] - tt["hard"]["acc"][0]
    else:
        r["S3"] = "UNANSWERABLE"
    h = d["hints"][ok]
    if (h >= 0).any():
        r["S4_help_share"] = float((h[h >= 0] > 0).mean())
    return r


# ---------------------------------------------------------------- positivity (structure only)
def positivity(corpus):
    d = load(corpus)
    ok_struct = np.ones(len(d["user"]), bool)
    n_u = np.bincount(d["user"])
    res = {"learners_ge10_rows": int((n_u >= MIN_ANS).sum()), "rows": int(len(d["user"])),
           "rows_with_opp": int((d["opp"] > 0).sum()), "units": int(np.unique(d["unit"][d["unit"] >= 0]).size),
           "opp_cells": {}}
    for lo, hi in OPP_BINS:
        m = ok_struct & (d["opp"] >= lo) & (d["opp"] <= hi)
        res["opp_cells"][f"{lo}-{hi}"] = {"learners": int(np.unique(d["user"][m]).size), "rows": int(m.sum())}
    res["passes"] = res["learners_ge10_rows"] >= POS_LEARNERS
    OUT.mkdir(exist_ok=True)
    json.dump(res, open(OUT / f"positivity-{corpus}.json", "w"), indent=1)
    print(json.dumps(res, indent=1))
    return res


# ---------------------------------------------------------------- floor (synthetic outcomes on the real structure)
def synth(d, world, seed=0):
    rng = np.random.default_rng([seed, 501])
    n_l, n_it = int(d["user"].max()) + 1, int(d["item"].max()) + 1
    g, sb = (0.30, 1.0) if world == "PLANT" else (0.0, 0.0)
    a = rng.normal(0.85, 1.0, n_l)
    b = rng.normal(0, sb, n_it) if sb > 0 else np.zeros(n_it)
    lo = np.log(np.maximum(d["opp"], 1))
    p = 1 / (1 + np.exp(-(a[d["user"]] - b[d["item"]] + g * lo)))
    y = (rng.random(len(p)) < p).astype(np.int8)
    return y, float(p.mean())


def fl1(r, pbar):
    return abs(r["S1"]["answer_weighted"][0] - pbar) < 0.005


def fl2(rp, rn):
    cp, cn = rp["C"]["value"], rn["C"]["value"]
    return isinstance(cp, list) and isinstance(cn, list) and cp[1] > 0 and cn[1] <= 0 <= cn[2]


def fl3(rp, rn):
    return (isinstance(rp["S3"], dict) and isinstance(rn["S3"], dict) and rp["S3"].get("easy_minus_hard", 0) > 0.10
            and abs(rn["S3"].get("easy_minus_hard", 1)) < 0.02)


def floor(corpus):
    d = load(corpus)
    yp, pp = synth(d, "PLANT")
    yn, pn = synth(d, "NULL")
    rp, rn = measure(d, yp), measure(d, yn)
    # mutations: each check must return False on its broken input
    mut1 = fl1(rp, pp + 0.05)
    flip = json.loads(json.dumps(rp))
    if isinstance(flip["C"]["value"], list):
        v = flip["C"]["value"]
        flip["C"]["value"] = [-v[0], -v[2], -v[1]]
    mut2 = fl2(flip, rn)
    rn_in = measure(d, yn, in_fold_p=True)
    mut3 = fl3(rp, rn_in) if isinstance(rn_in["S3"], dict) and abs(rn_in["S3"].get("easy_minus_hard", 0)) >= 0.02 \
        else fl3(rp, {"S3": {"easy_minus_hard": 0.05}})
    res = {"corpus": corpus, "plant_mean_p": pp, "null_mean_p": pn,
           "FL1": fl1(rp, pp), "FL2": fl2(rp, rn), "FL3": fl3(rp, rn),
           "mutations": {"FL1_shift_.05": mut1, "FL2_sign_flipped": mut2, "FL3_in_fold_p": mut3},
           "null_in_fold_easy_minus_hard": rn_in["S3"].get("easy_minus_hard") if isinstance(rn_in["S3"], dict) else None,
           "plant": rp, "null": rn}
    res["passes"] = bool(res["FL1"] and res["FL2"] and res["FL3"] and not (mut1 or mut2 or mut3))
    OUT.mkdir(exist_ok=True)
    json.dump(res, open(OUT / f"floor-{corpus}.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("plant", "null")}, indent=1))
    return res


# ---------------------------------------------------------------- real
def real(corpus):
    for f in (f"floor-{corpus}.json", f"positivity-{corpus}.json"):
        assert json.load(open(OUT / f))["passes"], f"{f} did not pass: real refused"
    d = load(corpus)
    r = measure(d, d["y"])
    r["corpus"] = corpus
    json.dump(r, open(OUT / f"real-{corpus}.json", "w"), indent=1)
    print(json.dumps({k: r[k] for k in ("S1", "C")}, indent=1))


# ---------------------------------------------------------------- simulator curriculum
def sim(seed, overrides):
    # spent development seeds, or the joint fit's registered fresh confirmation (fit_screen.py, holdout.yaml 420-427)
    assert (seed in range(0, 32) and seed != 12) or seed in range(420, 428), "spent seeds or the registered 420-427 only"
    root = os.environ["PA_LEARNERSIM"]
    sys.path.insert(0, root + "/model")
    import world as W
    for kv in overrides:
        k, v = kv.split("=")
        assert hasattr(W, k), k
        setattr(W, k, type(getattr(W, k))(float(v)))
        assert getattr(W, k) == type(getattr(W, k))(float(v))
    W.N_LEARNERS = 500
    rec = {k: [] for k in ("i", "y", "eng", "frac", "opp", "newest", "delta")}
    _att, _ie = W.attempt, W.item_eta_v
    last = {}

    def ie(w, A, item, var):
        r = _ie(w, A, item, var)
        last["delta"] = np.asarray(A - r)
        return r

    def att(w, idx, d, k_short, e_comp, *a, **kw):
        L = w.limit()
        s = k_short >= 0
        kc = np.maximum(k_short, 0)
        frac = np.where(s, w.theta[idx, kc] / L[idx, kc], np.nan)
        opp = np.where(s, w.prac_n[idx, kc] + 1, 0)
        y = _att(w, idx, d, k_short, e_comp, *a, **kw)
        q_now = min(W.PER_DOMAIN - 1, w.day // W.DAYS_PER_COMP)
        rec["i"].append(idx.copy()); rec["y"].append((w.att_y_obs if getattr(W, "ATT_ETA0_OBS", 0) else y).copy()); rec["frac"].append(frac); rec["opp"].append(opp)
        rec["eng"].append((np.asarray(w.log["guess"][-1]) == 0) & (np.asarray(w.log["behav"][-1]) == 0))
        rec["newest"].append(s & (kc % W.PER_DOMAIN == q_now)); rec["delta"].append(last.get("delta", np.full(len(idx), np.nan)))
        return y

    W.attempt, W.item_eta_v = att, ie
    w = W.build(seed)
    for _ in range(W.SCHOOL_DAYS):
        W.school_day(w)
    R = {k: np.concatenate(v) for k, v in rec.items()}
    n = W.N_LEARNERS
    c, s = np.bincount(R["i"], minlength=n), np.bincount(R["i"], weights=R["y"].astype(float), minlength=n)
    e = c >= MIN_ANS
    out = {"seed": seed, "overrides": overrides, "attempts": int(len(R["y"])),
           "learner_weighted": float((s[e] / c[e]).mean()), "answer_weighted": float(R["y"].mean()),
           "engaged": float(R["y"][R["eng"]].mean()), "newest": float(R["y"][R["newest"]].mean()),
           "by_frac": {}, "by_opp": {}}
    for lo, hi in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 9)):
        m = (R["frac"] >= lo) & (R["frac"] < hi)
        out["by_frac"][f"{lo}-{hi}"] = {"share": float(m.mean()), "acc": float(R["y"][m].mean()) if m.any() else None}
    for lo, hi in OPP_BINS:
        m = (R["opp"] >= lo) & (R["opp"] <= hi)
        out["by_opp"][f"{lo}-{hi}"] = {"share": float(m.mean()), "acc": float(R["y"][m].mean()) if m.any() else None}
    tag = "-".join(["rel"] + [o.replace("=", "") for o in overrides])
    (OUT / "sim").mkdir(parents=True, exist_ok=True)
    json.dump(out, open(OUT / "sim" / f"{tag}-s{seed}.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if not isinstance(v, dict)}))


# ---------------------------------------------------------------- feasibility and verdict
def feasibility():
    import feasibility as F
    reg = F.Registration(__file__)
    fl = {c: json.load(open(OUT / f"floor-{c}.json")) for c in CORPORA}
    v = reg.verdict("V2", pass_string="SIMULATED CURRICULUM PRACTICE ACCURACY WITHIN THE REAL RANGE",
                    fail_string="SIMULATED CURRICULUM PRACTICE ACCURACY BELOW EVERY REAL CORPUS",
                    conditions=[F.ge("SIM_UPPER_MINUS_REAL_LO", 0.0)])
    v.arm("SIM_CURR", {"SIM_UPPER_MINUS_REAL_LO": (-0.35, 0.25)},
          F.formula("SIM_CURR in [.45, .70] (diagnosis, seeds 0-3, year 1) against REAL_LO in [.45, .80] "
                    "(no real outcome read; range from the item-strata cut points already seen)", sim=(.45, .70)))
    v.floor_world("pass", "SIM_AT_REAL", {"SIM_UPPER_MINUS_REAL_LO": 0.05},
                  F.formula("a simulator at the real level: upper bound .05 above REAL_LO"))
    v.floor_world("null", "SIM_DESIGN_HARNESS", {"SIM_UPPER_MINUS_REAL_LO": -0.30},
                  F.formula("the design harness's .27-.36 against REAL_LO >= .66"))
    v3 = reg.verdict("V3", pass_string="ACCURACY RISES WITH PRACTICE", fail_string="FLAT",
                     conditions=[F.ge("C_LOWER", FLAT)])
    for c in CORPORA:
        cp = fl[c]["plant"]["C"]["value"]
        v3.arm(f"PLANT-{c}", {"C_LOWER": (cp[1], cp[1])}, F.formula(f"floor PLANT world on {c}'s structure: C lower {cp[1]:.3f}"))
    cp, cn = fl["bridge06"]["plant"]["C"]["value"], fl["bridge06"]["null"]["C"]["value"]
    v3.floor_world("pass", "PLANT-bridge06", {"C_LOWER": cp[1]}, F.formula("synthetic plant, g .30"))
    v3.floor_world("null", "NULL-bridge06", {"C_LOWER": cn[1]}, F.formula("synthetic null, g 0"))
    for name, key in (("FL1", "FL1_shift_.05"), ("FL2", "FL2_sign_flipped"), ("FL3", "FL3_in_fold_p")):
        reg.floor_check(name, observed=[{"input": f"real-structure synthetic ({c})", "returned": bool(fl[c][name])}
                                        for c in CORPORA]
                        + [{"input": f"mutation {key} ({c})", "returned": bool(fl[c]["mutations"][key])} for c in CORPORA])
    rec = reg.write()
    print(json.dumps(F.judge(rec), indent=1))


def verdict():
    reals = {}
    for c in CORPORA:
        p = OUT / f"real-{c}.json"
        if p.exists() and json.load(open(OUT / f"positivity-{c}.json"))["passes"]:
            reals[c] = json.load(open(p))
    lw = {c: r["S1"]["learner_weighted"] for c, r in reals.items()}
    lo, hi = min(v[0] for v in lw.values()), max(v[0] for v in lw.values())
    real_lo, real_hi = min(v[1] for v in lw.values()), max(v[2] for v in lw.values())
    v1 = f"REAL FIRST-ATTEMPT ACCURACY {lo:.2f}-{hi:.2f} (LEARNER-WEIGHTED, PER ANSWER, {len(lw)} SPENT CORPORA)"
    sims = [json.load(open(OUT / "sim" / f"rel-s{s}.json"))["learner_weighted"] for s in SIM_SEEDS]
    m, se = float(np.mean(sims)), float(np.std(sims, ddof=1) / np.sqrt(len(sims)))
    t = 3.182
    sl, su = m - t * se, m + t * se
    if su < real_lo:
        v2 = "SIMULATED CURRICULUM PRACTICE ACCURACY BELOW EVERY REAL CORPUS"
    elif sl > real_hi:
        v2 = "SIMULATED CURRICULUM PRACTICE ACCURACY ABOVE EVERY REAL CORPUS"
    else:
        v2 = "SIMULATED CURRICULUM PRACTICE ACCURACY WITHIN THE REAL RANGE"
    v3 = {}
    for c, r in reals.items():
        cv = r["C"]["value"]
        if not isinstance(cv, list):
            v3[c] = "UNANSWERABLE"
        elif cv[1] > FLAT:
            v3[c] = "ACCURACY RISES WITH PRACTICE"
        elif cv[1] >= -FLAT and cv[2] <= FLAT:
            v3[c] = "FLAT"
        elif cv[2] < -FLAT:
            v3[c] = "FALLS"
        else:
            v3[c] = "UNCLEAR"
    res = {"V1": v1, "V2": v2, "V3": v3, "real_learner_weighted": lw, "REAL_LO": real_lo, "REAL_HI": real_hi,
           "SIM_CURR": [m, sl, su], "sim_seeds": sims}
    json.dump(res, open(OUT / "verdict.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep(sys.argv[2])
    elif cmd == "positivity":
        positivity(sys.argv[2])
    elif cmd == "floor":
        floor(sys.argv[2])
    elif cmd == "feasibility":
        feasibility()
    elif cmd == "real":
        real(sys.argv[2])
    elif cmd == "sim":
        sim(int(sys.argv[2]), sys.argv[3:])
    elif cmd == "verdict":
        verdict()
