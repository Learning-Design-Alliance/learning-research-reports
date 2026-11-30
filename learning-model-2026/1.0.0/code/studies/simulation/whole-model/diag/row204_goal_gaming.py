"""
Handoff row 204 (approved by David): goal and gaming readouts the row 193 sources support, read on the simulator.
DEVELOPMENT EVIDENCE ON SPENT SEEDS (R0155): a reading, not a fit, a calibration, a registration or a flight. No pinned
file is edited (world.py, patterns.py, the simulator statistic files, flight2_*, score_flight2, mechanisms.yaml,
targets.yaml, target_registry.py); every readout lives here, beside patterns.py, and every band below is a PROPOSAL
printed in the output, not applied. No corpus is read; no sealed data; ASSISTments 2012 is not touched. Seeds are spent
only (clone_lab asserts SPENT in every job; holdout.yaml: 0-31 spent). This docstring is the pre-registration. It was
committed alone (21 Nov 2026, Denver), before any run of this script; before committing, only a compile and import
check and a toy self-test of the pure functions on random numbers (`selftest`, no simulator) were made.

ASKED (handoff row 204; diag/SOURCE-CHECKS.md "Row 193"; ontology/claims.yaml). Three readouts:
  (a) G4_pap beside G4_wa: corr(performance-approach goal, harvest share). Baker, Walonoski, Heffernan, Roll, Corbett
      & Koedinger 2008, Journal of Interactive Learning Research 19(2), 185-224 (no DOI), pp. 207-208: performance goals
      unrelated to gaming at ages about 12-14, r -.03, -.06 (n 102) and .10 (n 323, p .09). The base carries HARV_PAP
      .6, which makes performance-approach goals raise harvesting. Candidate band [-.10, .15] (the row's), widened for
      single items and all gaming forms.
  (b) Gaming disposition stability: the split-half reliability of a learner's gaming (or harvest) rate over randomly
      split problems, against Muldner, Burleson, Van de Sande & VanLehn 2011, User Modeling and User-Adapted
      Interaction 21, 99-135, doi:10.1007/s11257-010-9086-0: r .973 (Algebra Cognitive Tutor, 53 high-school students,
      775 problems, p. 115) and .963 (Andes, 286 college students, 318 problems, p. 111). Read at MATCHED problems per
      learner (a split-half r of means rises with the count). Tests GAME_DISP_SD and HARV_DISP_SD, not the goals rival.
  (c) GAME_FRUST: corr(frustration, gaming share) against Baker 2008's r .228 ("many of the items frustrating because
      they were too hard", n 323, F(1,322) 17.06, p. 215).

SOURCE CHECK (before any number is used). Every source number above is in diag/SOURCE-CHECKS.md "Row 193" as read from
the primary paper with its page (both papers supplied by David on 17 Nov). Not wiki-sourced. Three further facts of
Muldner's method, read for this row from the same supplied copy (journal pages = PDF page + 98):
  - The rate (Eqs. 1-2, p. 106 of the PDF's p. 8): a problem's percentage of gamed ACTIONS, averaged over the
    student's problems in the bucket. The split: "randomly splitting problems solved by a given student across the two
    buckets" (Sect. 4.2), one split, Pearson r between the two bucket averages; NO Spearman-Brown correction is printed.
  - Problems per student is NOT printed. It is DERIVED here from the printed regressions (Sect. 4.1 and 6; residual df
    of a two-predictor regression on student-problem pairs = F x 2 x (1 - R2) / R2): Cognitive Tutor F 4588, R2 .420
    -> about 12,675 pairs / 53 students = 239 problems a student (p. 115); Andes F 16915, R2 .608 -> about 21,814
    pairs / 286 = 76 (p. 110). These are means; the per-student spread is unknown. Matched counts: m = 120 problems a
    half (Cognitive Tutor, primary) and m = 38 (Andes, secondary).
  These three are flagged in the output as "read for row 204 from the supplied copy; count derived, not printed".

THE BASE (release_base.py, R0813; imported, never retyped). Every spec's "set" is {**release_base.REL, <variant>}; a
variant may not change a REL key (asserted). Every job asserts release_base.assert_module(world) after its constants
are applied and records the REL keys it found (stats.rel_took); the parent side re-checks each record with
release_base.assert_settings. release_base.HARNESS (evaluate.R58_DESIGN_FIX) is an evaluator flag that patterns.main
does not read (row 56's DV2 note), so it is not applied; this is recorded in the report. The configuration is the one
G4_wa has been read at (construct_check.py, the joint fit and the rival screen): config C2 (emulator_v2.R5 + H),
N_LEARNERS 500, patterns.HARNESS_IAFM 0, plus REL. World defaults carry HARV_PAP .6, HARV_MAP .8, GAME_FRUST 2.0,
GAME_DISP_SD 1.2, HARV_DISP_SD 1.5, so these are the base's values.
  A SECONDARY configuration, reported and deciding nothing: "pf2", the world settings of the target registration's
  model (age_runs.registered_override, R0337 B1) that touch these readouts or the value stack, on C2 + REL:
  GAME_HARD 2.0, GAME_BASE -6.25, OBS_2PL 1, HARV_MAP 0.0, HARV_PAP 0.0, STATE_HL_SHORT .001 (V8_ADOL and AGE_CYCLES are
  the age runs' and are left out; the R5 keys are already in C2). Noted before any run: the registered model already
  sets HARV_PAP 0, so the link (a) asks about exists only on world defaults and the release base.

SPECS (names bound once in the clone; every one = C2 + REL + the variant):
  base          (nothing more)                         primary for (a), (b), (c)
  harv_pap0     HARV_PAP 0.0                           the rival for (a)
  game_frust0   GAME_FRUST 0.0                         the rival for (c)
  game_disp0    GAME_DISP_SD 0.0                       the rival for (b), gaming
  harv_disp0    HARV_DISP_SD 0.0                       the rival for (b), harvest
  game_disp2x   GAME_DISP_SD 2.4                       direction for (b), reported
  harv_disp2x   HARV_DISP_SD 3.0                       direction for (b), reported
  pf2           as above                               secondary, reported
  (A scale of 0 still draws the same normals in build(), so every rival is paired with the base by seed.)
SEEDS: base and the four rivals at the 16 spent seeds 0-11, 13-16 (the joint fit's); game_disp2x, harv_disp2x and pf2
at seeds 0-7. One job per (spec, seed).

THE READOUT (job side, `readout`). patterns.main at the spec, exactly as construct_check.readout_cc runs it, with three
read-only hooks: (1) W.build wrapped to keep the main world; (2) W.school_day wrapped so that, before each school day
of the main world with SUMMER_AT <= w.day < SCHOOL_DAYS, 1 - w.yesterday_acc[:, MATHS] is added to a per-learner sum
(the frustration term the gaming logit reads, world.py `frust`); (3) patterns.v5b_patterns wrapped: after it returns,
the extras below are computed from the same (lg, w, pre, post) it received. The hooks draw nothing from the world's
stream (every random step below uses np.random.default_rng([seed, 204, k])). The patterns stats kept: G4_wa, G4_map,
G4_skip, G3_pap, G3_value, G2_share, harvest_share, careless_share, S1_harvesters, and the digest of every scalar.
Rows: year-2 maths (domain MATHS, day >= SUMMER_AT), as v5b_patterns. Per learner: gaming = share of rows with behav
1, harvest = behav 3, any = behav 1 or 3 (the form nearest Muldner's and Baker's "all gaming forms"); n_i = rows.
g = W.goals(w, all, MATHS) at that moment (v5b's own g).
  (a) G4_pap = corr(g[:, PAP], harvest), G4_wa's form exactly. Beside it, deciding nothing: G4_pap_any =
      corr(g[:, PAP], any); G3_pap (gaming, patterns' own); G4_pap_rep = corr(PAP read at PALS reliability .89
      (patterns.readout, own stream), harvest).
  (b) SH_<rate>_m<m>: for each learner with at least 2m rows, 2m of their rows drawn at random without replacement,
      the first m to half A and the next m to half B; the half's rate = its share of flagged rows; Pearson r across the
      included learners. R = 20 random splits, r averaged (Muldner made one split; the average removes split noise
      and is reported with the SD over splits). If fewer than 53 learners (Muldner's n) qualify at m, the reading at
      that m is None: "NOT READ (fewer than 53 learners with 2m rows)". m in {10, 20, 38, 60, 120, 240, 480}; m = 120
      is the PRIMARY (matched to the Cognitive Tutor), m = 38 the secondary (Andes). Unit: the ATTEMPT (one logged row)
      is the primary unit. Disclosed mismatch: Muldner's unit is a problem's share of gamed actions, a multi-action
      unit, so one binary attempt carries more noise than one problem; a gaming burst (GAME_BURST) spans attempts and a
      random split puts one burst in both halves, which Muldner's problem split does not. SECONDARY unit, reported and
      floor-unchecked: the BLOCK (a learner's rows on one component or composite on one day, h1_help_after_error's
      unit), the half's rate = the mean of its blocks' shares (Muldner's Eq. 2), same m and R.
  (c) FR_game = corr(frust_mean, gaming), frust_mean = the per-learner mean of 1 - yesterday_acc over year-2 school
      days. Beside it, deciding nothing: FR_any = corr(frust_mean, any); FR_obs = corr(1 - engaged accuracy (share
      correct of behav-0 rows), gaming), an observable proxy. Disclosed before any run: a gamed attempt counts as wrong
      in yesterday_acc (world.py: y & (behav == 0)), so gaming lowers accuracy and raises frustration: a reverse path
      that can make FR_game positive without GAME_FRUST. The game_frust0 rival measures it. Baker's item is a
      retrospective self-report with the same possible contamination.
  Controls on the real statistics (FL4): G4_pap_der and FR_game_der, the predictor DERANGED WITHIN CLASS (w.cls; each
  class's learners cycled one place in a random order from [seed, 204, 9]; no learner keeps its own value; a class of
  one keeps it and is counted), family-matched as CLAUDE.md requires, not permuted.

DETECTION FLOOR (job side, on the base spec's own records: the real learners, their real row counts, their real
predictors; only the outcome flags are replaced by planted draws). Visibility rule: a plant whose expected reading is
under 3 seed SE (of the planted reading) is "PLANT TOO SMALL" and its floor fails.
  FL2 correlation instrument, for (a) and (c). Predictor x = g[:, PAP] (for (a)) and frust_mean (for (c)); z = x
      standardised over learners with rows. Planted per-learner rate p_i = sigmoid(a + v_i), v_i = rho z_i +
      sqrt(1 - rho^2) e_i with e_i ~ N(0, 1) from the plant's own stream (a logit spread of 1), a set so the mean of p
      equals the base's own share of the outcome (harvest for (a), gaming for (c)); rho in {+.30, -.30, 0 (the inert
      plant)}. Flags: each row Bernoulli(p_i). Read with the same corr(x, rate) as the real statistic. Expected reading
      E = cov(z, p) / sqrt(var(z) (var(p) + mean(p(1-p)/n_i))), from the realised p (attenuation by the logistic link
      and by the learner's own row count). PASS for an outcome if, over the 16 seeds: each plant's mean
      reading is within max(3 SE, .02) of the mean E; the +.30 plant's I3 (mean +- 3 SE) lies above 0 and the -.30
      plant's below 0 (signs, never abs()); the inert plant's I3 contains 0; and the +-.30 plants are visible. If the
      share cannot be matched, the floor fails ("PLANT UNREACHABLE").
  FL3 split-half instrument, for (b), attempt unit. Per learner u_i ~ N(0, 1) (own stream), p_i = sigmoid(a + s u_i),
      a set so mean p equals the base's own share of the rate (gaming, harvest, any: one floor per rate), s set
      (bisection) so the expected split-half at m 120 over the learners included at m 120, r_exp = var(p) / (var(p) +
      mean(p(1-p)) / m), equals .973 (high) or .80 (mid); s = 0 is the inert plant (r_exp 0). Flags Bernoulli(p_i) per
      row, read by the same split-half function at m 120 and m 38. PASS for a rate if, over the 16 seeds: at each m,
      each plant's mean reading is within max(3 SE, .02) of its mean r_exp at that m; the inert plant's I3 contains 0;
      high minus mid, paired by seed, is positive at 3 SE. A plant that cannot reach .973 (rate too rare) fails
      ("PLANT UNREACHABLE"). Not floor-checked: the block unit (reported as such).
  FL4 the deranged controls (above): each I3 contains 0, else "NULL NOT CENTRED".
  FL0 the hooks are inert: the base at seed 0 run once more with params nohook (no hooks) gives the same digest of
      every patterns scalar as the hooked base at seed 0. Else nothing is read: "ROW 204: FLOOR FAIL: NOT READ (hooks
      move the run)".
  FL1 the base: every record's rel_took equals release_base.REL (assert_settings, parent side) and every spec's
      constants took (asserted in the job). Else nothing is read.
  Gating: FL0 or FL1 failing stops everything. FL2's (a) floor gates (a); FL2's (c) floor and FL4's FR control gate
  (c); FL4's G4_pap control gates (a); FL3's floor for a rate gates (b) for that rate. A gated readout prints
  "ROW 204 (<x>): NOT READ (FLOOR FAIL: <checks>)" in place of its verdict.

STATISTICS. Over seeds: mean, SD, SE = SD / sqrt(n), I3 = mean +- 3 SE. Position of I3 against a band [lo, hi]:
INSIDE (lo <= I3 low and I3 high <= hi), ABOVE (I3 low > hi), BELOW (I3 high < lo), else STRADDLES <lo|hi> (the edge
I3 crosses; the mean's side printed). Paired change D = rival - base by seed: mean, SE, sign at 3 SE ("+", "-" or "0").
Sign checks are on the signed D, never abs().

BANDS (candidate, PROPOSED, not applied; computed in BANDS below):
  (a) [-.10, .15], the row's.
  (b) Fisher-z 95% interval of .973 at n 53, widened .10 in z each side (unit, detector, age 8.5-10.5 against high
      school): [.943, .987], at m 120. Secondary at m 38: .963 at n 286, same widening: [.944, .976].
  (c) Fisher-z 95% interval of .228 at n 323, widened .05 in z below and .10 above (a single item, attenuated, against
      a latent predictor that reads higher): [.072, .415].

VERDICT STRINGS (fixed here; <pos> is the position word with I3 and the mean).
  (a) "ROW 204 (a): G4_pap <pos> [-.10, .15] (base <mean> [<I3>])"; sign check on D(harv_pap0 - base) of G4_pap:
      "-" passes; "+" -> "ROW 204 (a): SIGN CHECK FAILED (HARV_PAP 0 raises G4_pap)" and the HARV_PAP line is NOT READ;
      "0" -> the HARV_PAP line reads "ROW 204 (a): HARV_PAP DOES NOT REACH G4_pap AT 3 SE".
      HARV_PAP line (base position, harv_pap0 position):
        ABOVE, INSIDE        "ROW 204 (a): HARV_PAP .6 DISFAVOURED BY BAKER 2008 (base above the band, HARV_PAP 0 inside)"
        ABOVE, other         "ROW 204 (a): G4_pap ABOVE THE BAND WITH OR WITHOUT HARV_PAP (another path carries it)"
        INSIDE, INSIDE       "ROW 204 (a): HARV_PAP .6 CONSISTENT WITH BAKER 2008 AT THIS WIDTH (the band does not separate it from 0)"
        INSIDE, other        "ROW 204 (a): HARV_PAP .6 CONSISTENT WITH BAKER 2008 AT THIS WIDTH (base inside the band)"
        BELOW, any           "ROW 204 (a): G4_pap BELOW THE BAND (HARV_MAP and the goal correlations outweigh HARV_PAP)"
        STRADDLES, any       "ROW 204 (a): HARV_PAP .6 UNDECIDED (base straddles the <edge> edge)"
  (b) per rate (game -> GAME_DISP_SD, rival game_disp0, 2x game_disp2x; harv -> HARV_DISP_SD, harv_disp0, harv_disp2x;
      any -> position only, deciding nothing about either SD):
      "ROW 204 (b) <rate>: SPLIT-HALF AT 120 A HALF <pos> [.943, .987] (base <mean> [<I3>]; <n> learners)" or
      "ROW 204 (b) <rate>: NOT READ (fewer than 53 learners with 240 rows)" (on any seed);
      sign check on D(rival - base): "-" passes; "+" -> "ROW 204 (b) <rate>: SIGN CHECK FAILED (<SD> 0 raises
      stability)" and the SD line is NOT READ.
      SD line (base position, rival position):
        INSIDE, BELOW        "ROW 204 (b): <SD> SUPPORTED (the base reaches Muldner's stability; without the disposition it falls below)"
        INSIDE, other        "ROW 204 (b): <SD> NOT NEEDED FOR THIS READOUT (stability holds without it)"
        BELOW, any           "ROW 204 (b): <SD> TOO SMALL, OR THE BEHAVIOUR TOO RARE, FOR MULDNER'S STABILITY (base below the band; at 2x: <pos>)"
        ABOVE, any           "ROW 204 (b): <SD> GIVES MORE STABILITY THAN MULDNER (base above the band)"
        STRADDLES, any       "ROW 204 (b): <SD> UNDECIDED (base straddles the <edge> edge)"
      The m 38 reading against .963 and the block unit are printed beside, deciding nothing.
  (c) "ROW 204 (c): FR_game <pos> [.072, .415] (base <mean> [<I3>])"; sign check on D(game_frust0 - base): "-" passes;
      "+" -> "ROW 204 (c): SIGN CHECK FAILED (GAME_FRUST 0 raises FR_game)" and the GAME_FRUST line is NOT READ.
      GAME_FRUST line (base position, rival position):
        INSIDE, BELOW        "ROW 204 (c): GAME_FRUST 2.0 SUPPORTED (inside Baker's band; without it the link falls below)"
        INSIDE, other        "ROW 204 (c): GAME_FRUST NOT SEPARATED (the reverse path or other paths reach the band without it)"
        ABOVE, any           "ROW 204 (c): GAME_FRUST 2.0 TOO STRONG FOR BAKER 2008 (base above the band; GAME_FRUST 0: <pos>)"
        BELOW, any           "ROW 204 (c): GAME_FRUST 2.0 TOO WEAK FOR BAKER 2008 (base below the band)"
        STRADDLES, any       "ROW 204 (c): GAME_FRUST UNDECIDED (base straddles the <edge> edge)"
  pf2 (secondary): "ROW 204 pf2 (reported, deciding nothing): <key> <pos> <band>" for G4_pap, SH_*_m120, FR_game.
  G4_wa is printed beside (a) with its targets.yaml band [.08, .30]; no gate.

PRIORS (before any run). (a): HARV_PAP .6 under GOAL_SCALE .3 is a small logit term; PAP correlates .3 with MAP and
HARV_MAP .8 pulls the other way, so G4_pap may sit near the band; harv_pap0 should lower it. (b): with burst gaming and
a learner disposition of SD 1.2-1.5 on the logit, stability at 120 attempts a half could be high for gaming and lower
for the rarer harvest; the disposition rivals should lower it. (c): the reverse path likely makes FR_game positive even
under GAME_FRUST 0; whether the base sits inside [.072, .415] is open.

COMPUTE AND PLACEMENT (docs/notes/RENTED-COMPUTE-LESSONS.md section 11; local only, no rentals). Job: patterns.main
at C2, N 500, one seed: about 110 s at one worker (construct_check.py's docstring, measured on the same readout at C2
world defaults; the REL switches are unmeasured here and the run records each job's seconds); peak memory per worker
not measured for this readout (row 403 measured about .4 GB for a lighter readout); limit: this container's 4 CPUs and
its bash cgroup memory. Device: this container, 4 workers, nice 10, one BLAS thread each. Jobs: 5 x 16 + 3 x 8 + 1
(FL0) = 105, about 105 x 130 s / 4 = 57 min. Launched detached (setsid nohup) with a tracked watcher beside it
(CLAUDE.md); resumable (a finished record is never re-run). Scratch: shared.paths.scratch_root() / "row204-lab";
records kept in diag/out/row204/records/ (clone_lab KEEP), report in diag/out/row204/report.json and report.md.

AMENDMENT 1 (21 Nov 2026, Denver, 23:47; code only, committed before any run): clone_lab binds the spec name "base"
to {} when a clone is frozen, so `setup` refused to bind this file's "base" (C2 + REL). The spec is renamed "rel" in the
code; "base" in the text above means that spec. No rule, string, floor, band or setting changes; nothing had run (the
half-made clone was deleted and refrozen at this commit).

    python3 diag/row204_goal_gaming.py selftest      # pure functions on random numbers; no simulator
    python3 diag/row204_goal_gaming.py setup         # freeze the clone and bind the specs
    python3 diag/row204_goal_gaming.py go [hours]    # run (resumable)
    python3 diag/row204_goal_gaming.py report        # floor, verdicts, report
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
WM = HERE.parent
sys.path.insert(0, str(WM))
import release_base as RB  # noqa: E402  (the release base, defined once: R0813)
sys.path.remove(str(WM))

WMREL = "studies/simulation/whole-model"
OUT = HERE / "out" / "row204"
KEEP = OUT / "records"
N = 500
SEEDS16 = [s for s in range(17) if s != 12]
SEEDS8 = list(range(8))
MS = [10, 20, 38, 60, 120, 240, 480]
M_PRIMARY, M_ANDES = 120, 38
MIN_LEARNERS = 53
R_SPLITS = 20
RHO_PLANT = 0.30
SH_PLANTS = {"high": 0.973, "mid": 0.80}

PF2 = {"GAME_HARD": 2.0, "GAME_BASE": -6.25, "OBS_2PL": 1, "HARV_MAP": 0.0, "HARV_PAP": 0.0, "STATE_HL_SHORT": 0.001}
VARIANTS = {"rel": {}, "harv_pap0": {"HARV_PAP": 0.0}, "game_frust0": {"GAME_FRUST": 0.0},
            "game_disp0": {"GAME_DISP_SD": 0.0}, "harv_disp0": {"HARV_DISP_SD": 0.0},
            "game_disp2x": {"GAME_DISP_SD": 2.4}, "harv_disp2x": {"HARV_DISP_SD": 3.0}, "pf2": dict(PF2)}
SPEC_SEEDS = {k: (SEEDS16 if k in ("rel", "harv_pap0", "game_frust0", "game_disp0", "harv_disp0") else SEEDS8)
              for k in VARIANTS}
PAT_KEYS = ("G4_wa", "G4_map", "G4_skip", "G3_pap", "G3_value", "G2_share", "harvest_share", "careless_share",
            "S1_harvesters")


def fisher_band(r, n, wl, wu):
    z, h = math.atanh(r), 1.96 / math.sqrt(n - 3)
    return (math.tanh(z - h - wl), math.tanh(z + h + wu))


BANDS = {"G4_pap": (-0.10, 0.15), "SH_m120": fisher_band(0.973, 53, 0.10, 0.10),
         "SH_m38": fisher_band(0.963, 286, 0.10, 0.10), "FR_game": fisher_band(0.228, 323, 0.05, 0.10),
         "G4_wa": (0.08, 0.30), "G3_pap": (-0.10, 0.10)}


# ================================================================================================ pure functions
def _np():
    import numpy as np
    return np


def corr(a, b):
    np = _np()
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def sigmoid(x):
    np = _np()
    return 1 / (1 + np.exp(-x))


def bisect(f, lo, hi, it=80):
    """Root of an increasing f on [lo, hi]; None if f(hi) < 0 (unreachable)."""
    if f(hi) < 0:
        return None
    if f(lo) > 0:
        return lo
    for _ in range(it):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def rates_for_share(eta, share):
    """p = sigmoid(a + eta), a chosen so mean(p) = share."""
    a = bisect(lambda a: float(sigmoid(a + eta).mean()) - share, -40.0, 40.0)
    return sigmoid(a + eta)


def split_half(learner_u, val_u, n_learners, m, rng, reps=R_SPLITS, min_n=MIN_LEARNERS):
    """Per learner with >= 2m units: 2m units at random without replacement, m to each half, half value = mean of its
    units; Pearson r across learners; averaged over `reps` random splits."""
    np = _np()
    learner_u, val_u = np.asarray(learner_u, int), np.asarray(val_u, float)
    cnt = np.bincount(learner_u, minlength=n_learners)
    incl = cnt >= 2 * m
    n = int(incl.sum())
    if n < min_n:
        return {"r": None, "n": n}
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    rs = []
    for _ in range(reps):
        o = np.lexsort((rng.random(len(learner_u)), learner_u))
        lo = learner_u[o]
        rank = np.arange(len(o)) - start[lo]
        v = val_u[o]
        a = (rank < m) & incl[lo]
        b = (rank >= m) & (rank < 2 * m) & incl[lo]
        A = np.bincount(lo[a], weights=v[a], minlength=n_learners)[incl] / m
        B = np.bincount(lo[b], weights=v[b], minlength=n_learners)[incl] / m
        rs.append(corr(A, B))
    rs = np.array(rs, float)
    if np.isnan(rs).all():
        return {"r": None, "n": n, "const": True}
    return {"r": float(np.nanmean(rs)), "sd_splits": float(np.nanstd(rs)), "n": n}


def r_expected(p, incl, m):
    np = _np()
    pi = p[incl]
    v = float(pi.var())
    return v / (v + float((pi * (1 - pi)).mean()) / m) if v > 0 else 0.0


def blocks(i, block_key, flag):
    """Block unit: each (learner, unit, day) block's share of flagged rows, with its learner."""
    np = _np()
    _, first, inv = np.unique(block_key, return_index=True, return_inverse=True)
    share = np.bincount(inv, weights=flag.astype(float)) / np.bincount(inv)
    return i[first], share


def derange_within(cls, rng):
    """A map j -> partner: within each class, a random cycle (no learner maps to itself; a class of one keeps it)."""
    np = _np()
    out = np.arange(len(cls))
    for c in np.unique(cls):
        idx = np.flatnonzero(cls == c)
        if len(idx) < 2:
            continue
        p = rng.permutation(idx)
        out[p] = np.roll(p, -1)
    return out


def plant_corr(x, n_i, i_rows, share, rho, rng):
    """FL2: planted rates from a latent with corr rho to z, at the given mean share; the reading and its expectation."""
    np = _np()
    has = n_i > 0
    z = np.zeros(len(x))
    z[has] = (x[has] - x[has].mean()) / x[has].std()
    e = rng.normal(size=len(x))
    v = rho * z + math.sqrt(1 - rho * rho) * e
    p = np.zeros(len(x))
    p[has] = rates_for_share(v[has], share)
    if not abs(float(p[has].mean()) - share) < 1e-6:
        return {"unreachable": True}
    flag = rng.random(len(i_rows)) < p[i_rows]
    rate = np.bincount(i_rows, weights=flag, minlength=len(x))[has] / n_i[has]
    ph = p[has]
    zc = z[has]
    exp = float(np.mean(zc * (ph - ph.mean())) / math.sqrt(zc.var() * (ph.var() + np.mean(ph * (1 - ph) / n_i[has]))))
    return {"read": corr(x[has], rate), "exp": exp, "true": corr(zc, ph)}


def plant_split(i_rows, n_learners, share, target, rng_u, rng_flag, rng_split):
    """FL3: planted per-learner rates with expected split-half `target` at m 120 (0 = inert), read at 120 and 38."""
    np = _np()
    u = rng_u.normal(size=n_learners)
    cnt = np.bincount(i_rows, minlength=n_learners)
    inc = cnt >= 2 * M_PRIMARY
    if target == 0:
        s = 0.0
    else:
        s = bisect(lambda s: r_expected(rates_for_share(s * u, share), inc, M_PRIMARY) - target, 0.0, 15.0)
        if s is None:
            return {"unreachable": True}
    p = rates_for_share(s * u, share)
    flag = rng_flag.random(len(i_rows)) < p[i_rows]
    out = {}
    for m in (M_PRIMARY, M_ANDES):
        sh = split_half(i_rows, flag, n_learners, m, rng_split)
        out[f"m{m}"] = {"read": sh["r"], "exp": r_expected(p, cnt >= 2 * m, m), "n": sh["n"]}
    return out


def extras(seed, lg, w_goals, cls, frust_mean, MATHS, SUMMER_AT, PAP, n_units):
    """Every row 204 statistic and floor plant from one seed's records. Draws only from [seed, 204, k] streams."""
    np = _np()
    rng = lambda k: np.random.default_rng([int(seed), 204, k])  # noqa: E731
    m = (lg["domain"] == MATHS) & (lg["day"] >= SUMMER_AT)
    i = lg["learner"][m].astype(int)
    nL = len(w_goals)
    n_i = np.bincount(i, minlength=nL).astype(float)
    beh = lg["behav"][m]
    correct = lg["correct"][m]
    flags = {"game": beh == 1, "harv": beh == 3, "any": (beh == 1) | (beh == 3)}
    rate = {k: np.bincount(i, weights=f, minlength=nL) / np.maximum(n_i, 1) for k, f in flags.items()}
    pap = w_goals[:, PAP]
    st = {"n_learners": nL, "rows_mean": float(n_i.mean()), "rows_min": float(n_i.min()),
          "share": {k: float(f.mean()) for k, f in flags.items()}}
    # (a)
    st["G4_pap"] = corr(pap, rate["harv"])
    st["G4_pap_any"] = corr(pap, rate["any"])
    st["G4_pap_game"] = corr(pap, rate["game"])
    st["G4_pap_rep"] = corr(pap + rng(1).normal(scale=pap.std() * math.sqrt((1 - .89) / .89), size=nL), rate["harv"])
    der = derange_within(cls, rng(9))
    st["G4_pap_der"] = corr(pap[der], rate["harv"])
    # (c)
    eng = beh == 0
    eng_acc = np.bincount(i, weights=correct & eng, minlength=nL) / np.maximum(np.bincount(i, weights=eng, minlength=nL), 1)
    st["FR_game"] = corr(frust_mean, rate["game"])
    st["FR_any"] = corr(frust_mean, rate["any"])
    st["FR_obs"] = corr(1 - eng_acc, rate["game"])
    st["FR_game_der"] = corr(frust_mean[der], rate["game"])
    st["frust_mean"] = float(frust_mean.mean())
    # (b): attempt unit (primary) and block unit (secondary)
    unit = np.where(lg["comp"][m] >= 0, lg["comp"][m].astype(int), n_units + lg["hyper"][m].astype(int))
    day = lg["day"][m].astype(int)
    bkey = (i.astype(np.int64) * (n_units + 10000) + unit) * 1000 + day
    for k, f in flags.items():
        for mm in MS:
            sh = split_half(i, f, nL, mm, rng(100 + mm + 1000 * list(flags).index(k)))
            st[f"SH_{k}_m{mm}"], st[f"SH_{k}_m{mm}_n"] = sh["r"], sh["n"]
            st[f"SH_{k}_m{mm}_sdsplit"] = sh.get("sd_splits")
        bl, bv = blocks(i, bkey, f)
        for mm in (M_ANDES, M_PRIMARY):
            sh = split_half(bl, bv, nL, mm, rng(200 + mm + 1000 * list(flags).index(k)))
            st[f"SHB_{k}_m{mm}"], st[f"SHB_{k}_m{mm}_n"] = sh["r"], sh["n"]
    # floor plants FL2 and FL3
    fl = {}
    for tag, x, share in (("a", pap, st["share"]["harv"]), ("c", frust_mean, st["share"]["game"])):
        for name, rho in (("pos", RHO_PLANT), ("neg", -RHO_PLANT), ("inert", 0.0)):
            fl[f"FL2_{tag}_{name}"] = plant_corr(x, n_i, i, share, rho, rng(300 + 10 * ord(tag) + int(10 * rho)))
    for j, k in enumerate(flags):
        for name, tgt in (("high", SH_PLANTS["high"]), ("mid", SH_PLANTS["mid"]), ("inert", 0.0)):
            fl[f"FL3_{k}_{name}"] = plant_split(i, nL, st["share"][k], tgt, rng(400 + 10 * j), rng(500 + 10 * j + len(name)),
                                                rng(600 + 10 * j + len(name)))
    st["floor"] = fl
    return st


def digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=float).encode()).hexdigest()


# ================================================================================================ job side
def readout(root, spec, seed, params):
    """patterns.main at C2 + the spec, N params['n'], HARNESS_IAFM 0, with the three read-only hooks (unless nohook)."""
    import contextlib
    import numpy as np
    os.environ.setdefault("EMU_SCRATCH", str(Path.cwd()))
    import emulator_v2 as V2
    n = int(params["n"])
    sets = spec.get("set", {})
    ov = [f"N_LEARNERS={n}", V2.R5, V2.H] + [f"{k}={int(v) if isinstance(v, bool) else v!r}" for k, v in sets.items()]
    os.environ["OVERRIDE"] = ",".join(ov)
    os.environ["TAG"] = f"r204-{os.getpid()}-s{seed}"
    import world as W
    import patterns as P
    assert W.N_LEARNERS == n and P.HARNESS_IAFM == 0
    for k, v in sets.items():
        assert getattr(W, k) == type(getattr(W, k))(v), f"{k} did not take"
    RB.assert_module(W)
    rel_took = {k: getattr(W, k) for k in RB.REL}
    cap, held = {}, {}
    o_score = P.score

    def score(r):
        cap.update(r)
        return o_score(r)
    P.score = score
    if not params.get("nohook"):
        o_build, o_day, o_v5b = W.build, W.school_day, P.v5b_patterns
        main = []
        fr = {"sum": None, "n": 0}

        def build(*a, **k):
            w = o_build(*a, **k)
            if not main:
                main.append(w)
            return w

        def school_day(wd, *a, **k):
            if main and wd is main[0] and W.SUMMER_AT <= wd.day < W.SCHOOL_DAYS:
                x = 1 - wd.yesterday_acc[:, W.MATHS]
                fr["sum"] = x.copy() if fr["sum"] is None else fr["sum"] + x
                fr["n"] += 1
            return o_day(wd, *a, **k)

        def v5b(lg, w, pre, post):
            r = o_v5b(lg, w, pre, post)
            assert w is main[0] and fr["n"] > 0
            held["st"] = extras(seed, lg, W.goals(w, np.arange(W.N_LEARNERS), W.MATHS).copy(), np.asarray(w.cls).copy(),
                                fr["sum"] / fr["n"], W.MATHS, W.SUMMER_AT, W.PAP, W.PER_DOMAIN * W.N_DOMAINS)
            held["st"]["frust_days"] = fr["n"]
            return r
        W.build, W.school_day, P.v5b_patterns = build, school_day, v5b
    sys.argv = ["patterns.py", "--seed", str(seed)]
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
        P.main()
    for f in (Path(root) / "out").glob(f"patterns-*{os.environ['TAG']}*"):
        f.unlink()
    pat = {k: float(v) for k, v in cap.items()
           if isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))}
    stats = {"pat": {k: pat.get(k) for k in PAT_KEYS}, "pat_digest": digest(pat), "rel_took": rel_took,
             "nohook": bool(params.get("nohook"))}
    if not params.get("nohook"):
        assert "st" in held, "v5b_patterns was not reached"
        stats["x"] = held["st"]
    return {"stats": json.loads(json.dumps(stats, default=float)), "digest": digest(stats)}


# ================================================================================================ parent side
def _cl():
    p = str(WM / "lab")
    if p not in sys.path:
        sys.path.insert(0, p)
    import clone_lab as CL
    return CL


def _lab():
    CL = _cl()
    sys.path.insert(0, str(WM.parents[2] / "shared"))
    import paths
    sys.path.pop(0)
    return CL.Lab(paths.scratch_root() / "row204-lab", keep=KEEP), CL


def specs():
    out = {}
    for name, v in VARIANTS.items():
        for k in v:
            assert k not in RB.REL, f"a variant may not change the base key {k}"
        s = {"set": {**RB.REL, **v}}
        RB.assert_settings(s["set"], f"row 204 spec {name}")
        out[name] = s
    return out


def readouts(CL):
    return (CL.Readout.custom("row204_goal_gaming:readout", {"n": N}, name=f"r204-n{N}"),
            CL.Readout.custom("row204_goal_gaming:readout", {"n": N, "nohook": True}, name=f"r204-nohook-n{N}"))


def setup():
    lab, CL = _lab()
    sha = lab.freeze(extra_files=[f"{WMREL}/release_base.py", f"{WMREL}/diag/row204_goal_gaming.py"])
    for k, v in specs().items():
        lab.add_spec(k, v)
    print("clone at", sha, "in", lab.dir)


def go(hours):
    lab, CL = _lab()
    for k, v in specs().items():
        lab.add_spec(k, v)
    RO, RN = readouts(CL)
    pp = [lab.dir / "edit" / WMREL / "diag"]
    jobs = [lab.job(RN, "edit", "rel", 0, pythonpath=pp)]
    jobs += [lab.job(RO, "edit", k, s, pythonpath=pp) for k in VARIANTS for s in SPEC_SEEDS[k]]
    jobs.sort(key=lambda j: (j["spec_name"] != "rel", j["seed"]))
    r = lab.run(jobs, workers=4, deadline=time.time() + float(hours) * 3600)
    for f in r.get("failed", []):
        print("FAILED:", f, flush=True)
    print("left", r["left"], "failed", len(r.get("failed", [])), flush=True)


# ------------------------------------------------------------------------------------------------ reading
def summ(vals):
    np = _np()
    v = np.array([x for x in vals if x is not None and not (isinstance(x, float) and math.isnan(x))], float)
    if len(v) < 2:
        return {"mean": float(v.mean()) if len(v) else None, "n": int(len(v))}
    se = float(v.std(ddof=1) / math.sqrt(len(v)))
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "se": se, "I3": [float(v.mean() - 3 * se),
            float(v.mean() + 3 * se)], "n": int(len(v))}


def position(s, band):
    lo, hi = band
    a, b = s["I3"]
    if lo <= a and b <= hi:
        return "INSIDE", None
    if a > hi:
        return "ABOVE", None
    if b < lo:
        return "BELOW", None
    return "STRADDLES", (f"{lo:.3f}" if a < lo else f"{hi:.3f}")


def pos_text(s, band):
    p, e = position(s, band)
    w = p if p != "STRADDLES" else f"STRADDLES {e}"
    return f"{w} [{band[0]:.3f}, {band[1]:.3f}] (mean {s['mean']:.3f} [{s['I3'][0]:.3f}, {s['I3'][1]:.3f}])"


def paired(base, riv):
    d = [r - b for b, r in zip(base, riv)]
    s = summ(d)
    s["sign"] = "+" if s["I3"][0] > 0 else "-" if s["I3"][1] < 0 else "0"
    return s


def _get(r, path):
    x = r["stats"]
    for p in path.split("."):
        x = x[p]
    return x


def report():
    lab, CL = _lab()
    RO, RN = readouts(CL)
    recs = {k: lab.load(RO, "edit", k, SPEC_SEEDS[k], strict=True) for k in VARIANTS}
    for k, rr in recs.items():
        assert len(rr) == len(SPEC_SEEDS[k]), (k, len(rr))
        for r in rr:
            RB.assert_settings(r["stats"]["rel_took"], f"record {k} seed {r['seed']}")
    nh = lab.load(RN, "edit", "rel", [0], strict=True)
    lines, rep = [], {"bands": BANDS, "harness_note": "release_base.HARNESS (evaluate.R58_DESIGN_FIX) not applied: "
                                                      "patterns.main reads no evaluator flag"}
    # FL0, FL1
    fl0 = bool(nh) and nh[0]["stats"]["pat_digest"] == recs["rel"][0]["stats"]["pat_digest"]
    rep["FL0"], rep["FL1"] = fl0, True
    if not fl0:
        lines.append("ROW 204: FLOOR FAIL: NOT READ (hooks move the run)")
        return _write(rep, lines)
    B = recs["rel"]
    X = lambda rr, key: [_get(r, "x." + key) for r in rr]  # noqa: E731
    seconds = [r["seconds"] for rr in recs.values() for r in rr]
    rep["compute"] = {"jobs": len(seconds) + 1, "seconds_mean": sum(seconds) / len(seconds),
                      "seconds_total": sum(seconds)}
    # FL2
    fl = {}
    for tag in ("a", "c"):
        ok, why = True, []
        for name in ("pos", "neg", "inert"):
            pl = [_get(r, f"x.floor.FL2_{tag}_{name}") for r in B]
            if any(p.get("unreachable") for p in pl):
                ok = False
                why.append(f"{name} PLANT UNREACHABLE")
                continue
            sr, se = summ([p["read"] for p in pl]), summ([p["exp"] for p in pl])
            fl[f"FL2_{tag}_{name}"] = {"read": sr, "exp": se}
            if abs(sr["mean"] - se["mean"]) > max(3 * sr["se"], 0.02):
                ok = False
                why.append(f"{name} off its expectation")
            if name == "pos" and not sr["I3"][0] > 0:
                ok = False
                why.append("pos sign")
            if name == "neg" and not sr["I3"][1] < 0:
                ok = False
                why.append("neg sign")
            if name == "inert" and not (sr["I3"][0] <= 0 <= sr["I3"][1]):
                ok = False
                why.append("inert not centred")
            if name in ("pos", "neg") and abs(se["mean"]) < 3 * sr["se"]:
                ok = False
                why.append(f"{name} PLANT TOO SMALL")
        fl[f"FL2_{tag}"] = {"pass": ok, "why": why}
    # FL3
    for k in ("game", "harv", "any"):
        ok, why = True, []
        pls = {name: [_get(r, f"x.floor.FL3_{k}_{name}") for r in B] for name in ("high", "mid", "inert")}
        if any(p.get("unreachable") for v in pls.values() for p in v):
            ok = False
            why.append("PLANT UNREACHABLE")
        else:
            for m in (M_PRIMARY, M_ANDES):
                for name, pl in pls.items():
                    rd = [p[f"m{m}"]["read"] for p in pl]
                    if any(x is None for x in rd):
                        ok = False
                        why.append(f"{name} m{m} not read (n)")
                        continue
                    sr, se = summ(rd), summ([p[f"m{m}"]["exp"] for p in pl])
                    fl[f"FL3_{k}_{name}_m{m}"] = {"read": sr, "exp": se}
                    if name != "inert" and abs(sr["mean"] - se["mean"]) > max(3 * sr["se"], 0.02):
                        ok = False
                        why.append(f"{name} m{m} off its expectation")
                    if name == "inert" and not (sr["I3"][0] <= 0 <= sr["I3"][1]):
                        ok = False
                        why.append(f"inert m{m} not centred")
                try:
                    d = paired([p[f"m{m}"]["read"] for p in pls["mid"]], [p[f"m{m}"]["read"] for p in pls["high"]])
                    if d["sign"] != "+":
                        ok = False
                        why.append(f"high not above mid at m{m}")
                except TypeError:
                    pass
        fl[f"FL3_{k}"] = {"pass": ok, "why": why}
    # FL4
    for key, tag in (("G4_pap_der", "a"), ("FR_game_der", "c")):
        s = summ(X(B, key))
        fl[f"FL4_{tag}"] = {"pass": s["I3"][0] <= 0 <= s["I3"][1], "read": s}
    rep["floor"] = fl
    lines.append("FLOOR: FL0 hooks inert PASS; FL1 base PASS; "
                 + "; ".join(f"{k} {'PASS' if fl[k]['pass'] else 'FAIL ' + str(fl[k].get('why', ''))}"
                             for k in ("FL2_a", "FL2_c", "FL3_game", "FL3_harv", "FL3_any", "FL4_a", "FL4_c")))
    # (a)
    va = {}
    gate_a = [k for k in ("FL2_a", "FL4_a") if not fl[k]["pass"]]
    sb, sr = summ(X(B, "G4_pap")), summ(X(recs["harv_pap0"], "G4_pap"))
    va.update(base=sb, harv_pap0=sr, D=paired(X(B, "G4_pap"), X(recs["harv_pap0"], "G4_pap")))
    for key in ("G4_pap_any", "G4_pap_game", "G4_pap_rep"):
        va[key] = summ(X(B, key))
    va["G4_wa"] = summ([r["stats"]["pat"]["G4_wa"] for r in B])
    va["G3_pap"] = summ([r["stats"]["pat"]["G3_pap"] for r in B])
    if gate_a:
        lines.append(f"ROW 204 (a): NOT READ (FLOOR FAIL: {', '.join(gate_a)})")
    else:
        lines.append(f"ROW 204 (a): G4_pap {pos_text(sb, BANDS['G4_pap'])}")
        pb, eb = position(sb, BANDS["G4_pap"])
        prv, _ = position(sr, BANDS["G4_pap"])
        if va["D"]["sign"] == "+":
            lines.append("ROW 204 (a): SIGN CHECK FAILED (HARV_PAP 0 raises G4_pap)")
        elif va["D"]["sign"] == "0":
            lines.append("ROW 204 (a): HARV_PAP DOES NOT REACH G4_pap AT 3 SE")
        elif pb == "ABOVE":
            lines.append("ROW 204 (a): HARV_PAP .6 DISFAVOURED BY BAKER 2008 (base above the band, HARV_PAP 0 inside)"
                         if prv == "INSIDE" else
                         "ROW 204 (a): G4_pap ABOVE THE BAND WITH OR WITHOUT HARV_PAP (another path carries it)")
        elif pb == "INSIDE":
            lines.append("ROW 204 (a): HARV_PAP .6 CONSISTENT WITH BAKER 2008 AT THIS WIDTH ("
                         + ("the band does not separate it from 0)" if prv == "INSIDE" else "base inside the band)"))
        elif pb == "BELOW":
            lines.append("ROW 204 (a): G4_pap BELOW THE BAND (HARV_MAP and the goal correlations outweigh HARV_PAP)")
        else:
            lines.append(f"ROW 204 (a): HARV_PAP .6 UNDECIDED (base straddles the {eb} edge)")
    lines.append(f"  beside (a): HARV_PAP 0 G4_pap {pos_text(sr, BANDS['G4_pap'])}; D {va['D']['mean']:+.3f} "
                 f"(SE {va['D']['se']:.3f}, sign {va['D']['sign']}); G4_pap_any {va['G4_pap_any']['mean']:.3f}; "
                 f"G4_pap_game {va['G4_pap_game']['mean']:.3f}; G4_pap_rep {va['G4_pap_rep']['mean']:.3f}; "
                 f"G4_wa {pos_text(va['G4_wa'], BANDS['G4_wa'])}; G3_pap {pos_text(va['G3_pap'], BANDS['G3_pap'])}")
    rep["a"] = va
    # (b)
    vb = {}
    for k, sd, riv, x2 in (("game", "GAME_DISP_SD", "game_disp0", "game_disp2x"),
                           ("harv", "HARV_DISP_SD", "harv_disp0", "harv_disp2x"), ("any", None, None, None)):
        key = f"SH_{k}_m{M_PRIMARY}"
        v = {"curve": {m: summ(X(B, f"SH_{k}_m{m}")) for m in MS},
             "n_incl_min": min(X(B, f"{key}_n")),
             "block": {m: summ(X(B, f"SHB_{k}_m{m}")) for m in (M_ANDES, M_PRIMARY)}}
        if riv:
            v[riv] = summ(X(recs[riv], key))
            v[x2] = summ(X(recs[x2], key))
        vb[k] = v
        if not fl[f"FL3_{k}"]["pass"]:
            lines.append(f"ROW 204 (b) {k}: NOT READ (FLOOR FAIL: FL3_{k})")
            continue
        if any(x is None for x in X(B, key)):
            lines.append(f"ROW 204 (b) {k}: NOT READ (fewer than 53 learners with 240 rows)")
            continue
        sb = v["curve"][M_PRIMARY]
        lines.append(f"ROW 204 (b) {k}: SPLIT-HALF AT 120 A HALF {pos_text(sb, BANDS['SH_m120'])}; "
                     f"{v['n_incl_min']} learners (fewest on a seed)")
        if not riv:
            continue
        rv = X(recs[riv], key)
        if any(x is None for x in rv):
            lines.append(f"ROW 204 (b): {sd} line NOT READ (the rival has fewer than 53 learners with 240 rows)")
            continue
        D = paired(X(B, key), rv)
        v["D"] = D
        pb, eb = position(sb, BANDS["SH_m120"])
        prv, _ = position(v[riv], BANDS["SH_m120"])
        if D["sign"] == "+":
            lines.append(f"ROW 204 (b) {k}: SIGN CHECK FAILED ({sd} 0 raises stability)")
        elif pb == "INSIDE":
            lines.append(f"ROW 204 (b): {sd} SUPPORTED (the base reaches Muldner's stability; without the disposition "
                         "it falls below)" if prv == "BELOW" else
                         f"ROW 204 (b): {sd} NOT NEEDED FOR THIS READOUT (stability holds without it)")
        elif pb == "BELOW":
            lines.append(f"ROW 204 (b): {sd} TOO SMALL, OR THE BEHAVIOUR TOO RARE, FOR MULDNER'S STABILITY (base below "
                         f"the band; at 2x: {pos_text(v[x2], BANDS['SH_m120'])})")
        elif pb == "ABOVE":
            lines.append(f"ROW 204 (b): {sd} GIVES MORE STABILITY THAN MULDNER (base above the band)")
        else:
            lines.append(f"ROW 204 (b): {sd} UNDECIDED (base straddles the {eb} edge)")
        lines.append(f"  beside (b) {k}: {riv} {pos_text(v[riv], BANDS['SH_m120'])}; D {D['mean']:+.3f} (SE "
                     f"{D['se']:.3f}, sign {D['sign']}); {x2} {pos_text(v[x2], BANDS['SH_m120'])}")
    for k in ("game", "harv", "any"):
        c = vb[k]["curve"]
        lines.append(f"  curve (b) {k}: " + ", ".join(f"m{m} {c[m]['mean']:.3f}" if c[m].get("mean") is not None
                                                     else f"m{m} n/a" for m in MS)
                     + (f"; m38 vs Andes {pos_text(c[M_ANDES], BANDS['SH_m38'])}" if c[M_ANDES].get("I3") else "")
                     + "; block unit " + ", ".join(f"m{m} {vb[k]['block'][m]['mean']:.3f}"
                                                   if vb[k]["block"][m].get("mean") is not None else f"m{m} n/a"
                                                   for m in (M_ANDES, M_PRIMARY)))
    rep["b"] = vb
    # (c)
    vc = {}
    gate_c = [k for k in ("FL2_c", "FL4_c") if not fl[k]["pass"]]
    sb, sr = summ(X(B, "FR_game")), summ(X(recs["game_frust0"], "FR_game"))
    vc.update(base=sb, game_frust0=sr, D=paired(X(B, "FR_game"), X(recs["game_frust0"], "FR_game")),
              FR_any=summ(X(B, "FR_any")), FR_obs=summ(X(B, "FR_obs")))
    if gate_c:
        lines.append(f"ROW 204 (c): NOT READ (FLOOR FAIL: {', '.join(gate_c)})")
    else:
        lines.append(f"ROW 204 (c): FR_game {pos_text(sb, BANDS['FR_game'])}")
        pb, eb = position(sb, BANDS["FR_game"])
        prv, _ = position(sr, BANDS["FR_game"])
        if vc["D"]["sign"] == "+":
            lines.append("ROW 204 (c): SIGN CHECK FAILED (GAME_FRUST 0 raises FR_game)")
        elif pb == "INSIDE":
            lines.append("ROW 204 (c): GAME_FRUST 2.0 SUPPORTED (inside Baker's band; without it the link falls below)"
                         if prv == "BELOW" else
                         "ROW 204 (c): GAME_FRUST NOT SEPARATED (the reverse path or other paths reach the band without it)")
        elif pb == "ABOVE":
            lines.append(f"ROW 204 (c): GAME_FRUST 2.0 TOO STRONG FOR BAKER 2008 (base above the band; GAME_FRUST 0: "
                         f"{pos_text(sr, BANDS['FR_game'])})")
        elif pb == "BELOW":
            lines.append("ROW 204 (c): GAME_FRUST 2.0 TOO WEAK FOR BAKER 2008 (base below the band)")
        else:
            lines.append(f"ROW 204 (c): GAME_FRUST UNDECIDED (base straddles the {eb} edge)")
    lines.append(f"  beside (c): GAME_FRUST 0 FR_game {pos_text(sr, BANDS['FR_game'])}; D {vc['D']['mean']:+.3f} "
                 f"(SE {vc['D']['se']:.3f}, sign {vc['D']['sign']}); FR_any {vc['FR_any']['mean']:.3f}; "
                 f"FR_obs {vc['FR_obs']['mean']:.3f}")
    rep["c"] = vc
    # pf2
    P2 = recs["pf2"]
    pf = {"G4_pap": summ(X(P2, "G4_pap")), "FR_game": summ(X(P2, "FR_game"))}
    for k in ("game", "harv", "any"):
        vals = X(P2, f"SH_{k}_m{M_PRIMARY}")
        pf[f"SH_{k}_m120"] = summ(vals) if all(x is not None for x in vals) else {"mean": None}
    rep["pf2"] = pf
    for key, band in (("G4_pap", "G4_pap"), ("SH_game_m120", "SH_m120"), ("SH_harv_m120", "SH_m120"),
                      ("SH_any_m120", "SH_m120"), ("FR_game", "FR_game")):
        s = pf[key]
        lines.append(f"ROW 204 pf2 (reported, deciding nothing): {key} "
                     + (pos_text(s, BANDS[band]) if s.get("I3") else "not read (n)"))
    rep["shares"] = {k: summ([_get(r, f"x.share.{k}") for r in B]) for k in ("game", "harv", "any")}
    rep["rows_mean"] = summ(X(B, "rows_mean"))
    rep["muldner_note"] = ("Muldner's rate unit, split and the absence of Spearman-Brown read for row 204 from the "
                           "supplied copy (Sect. 4, 4.2, 6); problems per student derived from the printed F and R2, "
                           "not printed: 239 (Cognitive Tutor), 76 (Andes)")
    return _write(rep, lines)


def _write(rep, lines):
    rep["lines"] = lines
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    (OUT / "report.md").write_text("# Row 204 report (generated by diag/row204_goal_gaming.py report)\n\n"
                                   + "\n".join(f"- {x}" if not x.startswith("  ") else f"  - {x.strip()}" for x in lines)
                                   + "\n")
    print("\n".join(lines))
    return rep


def selftest():
    """The pure functions on random numbers (no simulator): the split-half recovers r_expected and the correlation
    plant recovers its expectation."""
    np = _np()
    rng = np.random.default_rng(1)
    nL = 400
    n_i = rng.integers(200, 600, size=nL)
    i_rows = np.repeat(np.arange(nL), n_i)
    out = plant_split(i_rows, nL, 0.03, 0.973, rng, rng, rng)
    print("split plant .973:", out)
    out = plant_split(i_rows, nL, 0.03, 0.0, rng, rng, rng)
    print("split plant inert:", out)
    x = rng.normal(size=nL)
    print("corr plant +.30:", plant_corr(x, n_i.astype(float), i_rows, 0.02, 0.30, rng))
    print("corr plant -.30:", plant_corr(x, n_i.astype(float), i_rows, 0.02, -0.30, rng))
    print("derange:", (derange_within(rng.integers(0, 20, nL), rng) != np.arange(nL)).mean())
    print("bands:", {k: [round(v, 3) for v in b] for k, b in BANDS.items()})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "setup":
        setup()
    elif cmd == "go":
        go(sys.argv[2] if len(sys.argv) > 2 else 6)
    elif cmd == "report":
        report()
    else:
        selftest()
