"""
The final calibration pass (26 Nov 2026): the skip base rate recalibrated for the adopted skip form (stage S), the joint
calibration of the free settings on the final base (stage J), its confirmation (stage C) and the diagnosis of known
answer B2 if it does not pass (stage B). DEVELOPMENT EVIDENCE ON SPENT SEEDS AND SPENT (TUNED) TARGETS. This docstring is
the pre-registration of every stage below; the file is committed alone, before any run of it (a code test of single jobs
on a throwaway lab, seconds and memory only, was run before the commit; nothing it printed was a readout value). An
amendment is a separate commit made before the result it affects is read, saying what had been seen; the registered
verdict is reported beside it. Held-out targets are not tuned to and are not read here (they are read once on the final
base by the fingerprint run, discrimination_v2.py Amendment 4, which this file does not register).

WHAT THE PASS ADOPTS AND WHERE (the maintainer's decisions of 24-25 Nov 2026, recorded in the research repository's
ledger, not named here): the base changes land as decision records in decisions/, each with world.py's default and
release_base.REL set together and the fast tier's references regenerated (the maintainer approved regenerating them,
the state-estimator smoke reference and the same-day failure rule's identity test for this pass only; no band or check
threshold changes):
  D0029  the settled changes: R401_SDF 2, NOTICE_K 8 (already world.py's default), SKIP_PAV .53, Q_RUN .74, SKIP_FORM 1
         at SKIP_K 2, SKIP_BASE at stage S's value, EFF_HALF ln .5 / ln .21 = .44414 with ENG_EPISODE 1.
  D0030  P8_pre_post read on the reliability-matched form (patterns.HARNESS_P8REL 1, P8_pre_post_dis against
         [.867, .937]).
  D0031  the held-out additions (a time-sampled gaming statistic G2_heavy_ts; PS1/PS2's joint reading settled and
         PS1_spin held out; TK_trap's source raised). Committed before stage J so that no run of the final base reads a
         held-out key that has not been declared; stage J and C never read G2_heavy_ts or PS1_spin.
  D0032  stage J's calibrated values, when stage C reads ADOPT (and SKIP_BASE again, if stage C's rule re-solves it).

STAGE S: THE SKIP BASE RATE (before D0029, on overrides).
  Why: row 412's independent-causes form adds SKIP_K (z(-state) + z(-value) + z(-pi)) / sqrt(3) to the goal-only skip
  logit and so raises the share of assigned work skipped (about .035 to .116 at SKIP_K 2 when it was read); the decision
  adopting the form recalibrates the base rate, so the form changes WHY learners skip, not how much. No source prints the
  share of assigned work an elementary learner leaves undone, so the target is the goal-only form's own share on the
  same base: the recalibration preserves the level the model was calibrated with.
  Base: release_base.REL (digest 27c8636ceda0d0c5, asserted) plus PEND = {R401_SDF 2, NOTICE_K 8, SKIP_PAV .53, Q_RUN .74,
  EFF_HALF .44414, ENG_EPISODE 1}. Cells: GREF = PEND + SKIP_FORM 0 (goal-only, the reference); I2(b) = PEND + SKIP_FORM 1,
  SKIP_K 2, SKIP_BASE b. Readout W412: row 412's world readout (diag/row412_skip_causes.world_job, imported unchanged:
  N 1500, 180 school days, share = skipped / assigned per taught domain, share_mean its mean), seeds 0-9 (spent).
  Rule: s_ref = GREF's seed mean. Step 1: I2 at b in {-3.5, -4.5, -5.5}. Step 2: b1 = the root of piecewise-linear
  interpolation of logit(seed-mean share) against b through the step-1 points (extrapolated linearly from the nearest two
  if s_ref lies outside them), rounded to .01; I2(b1) run. ACCEPT b1 when |share(b1) - s_ref| <= max(.001, 2 SE), SE the
  standard error of the seed-paired difference share(b1) - share(GREF) over the 10 seeds. Otherwise step 3: one secant
  step b2 from b1 and the nearest step-1 point, rounded to .01, run and accepted whatever it reads (its distance printed).
  Verdict strings: "STAGE S: SKIP_BASE <b> (share <x> [SE <se>] against the goal-only share <s_ref>; paired difference
  <d>, SE <se_d>): <SETTLED | SETTLED AFTER THE SECANT STEP (<distance>)>"; beside: r(state, share), r(value, share),
  r(pi, share) and SCHW_PAV at the accepted cell and at GREF (row 412's readout), deciding nothing.
  Floor S: FS0 every record's took carries its cell (SKIP_FORM, SKIP_K, SKIP_BASE and PEND) and REL (asserted in the job);
  FS1 the planted mapping: the logit of share must fall as b falls (step-1 seed means strictly increasing in b; else
  "STAGE S: FLOOR FAIL: NOT READ (FS1)").

THE FREE SETTINGS OF STAGE J (on the final base B1 = world.py's defaults after D0029-D0031; each over the stated range,
uniform on the scale stated; chosen by the tuned rows each was fitted to, emulator/fit-config.json fitted_by, and by the
decisions):
  START_RHO   [0, .28]       the decision of 25 Nov (Simonsmeier et al. 2022's rNG; .28 the largest value whose rNG
                             reached the source's interval in row 423). B1's value is 1 (outside the box; B1 is the
                             comparison point, not a design point).
  GAME_BASE   [-6.5, -5.0]   G2_share (and GOAL_SCALE). Unsourced; the range spans the flight stack's re-fit
                             (-5.75 to -6.25) and C2's -5.5, widened by .5 at each end (a judgement).
  GOAL_SCALE  [.15, .80]     G1R_map, G1R_pap, G1R_pav, G2_share, H1_bottom, H1_top, S1_harvesters (the c2 re-fit grid).
  V8E2_PHI    [.05, .60]     P2_self_concept, P2-SC, DV1_r_maths_verbal (constants.yaml's fit grid).
  V8E2_A      [.05, .60]     DC1_near, DC2_far, DC2_gap, DC3_far_ratio, DC3_near_ratio (fit grid).
  V8F_CA      [0, .50]       V8E_ach_to_value, V8E_r_value_pre (fit grid; V8F's share constraint, world.py's build
                             check, is respected: a design point whose build raises is a hole, printed, never filled).
  Everything else is B1. SKIP_BASE is not free (stage C re-solves it by stage S's rule if the calibrated point moves the
  skip share).

STAGE J: THE JOINT CALIBRATION (history matching, CALIBRATION-UNCERTAINTY-DESIGN.md's rows, variances and cut).
  Design: a maximin Latin hypercube of 64 points in the unit cube of the six settings (emulator.maximin_lhs, rng
  20261126), mapped linearly to the ranges; design point i runs on spent seed i mod 8. Plus B1 on seeds 0-7 (the
  comparison point, not in the emulator) and B1X (B1 with the six settings set explicitly to B1's values) at seed 0.
  Readouts at every point: TGT (clone_lab's targets readout: the C2 rows, N 1500), PAT (patterns.main, N 1500, the fast
  tier's PORTABLE instruction set), W423 (row 414's world readout, 180 days, N 1500, and configuration P's pooled rNG:
  row 423's primary statistic, imported unchanged).
  Rows scored (T): every targets.yaml entry of role tuned whose key TGT computes, read through target_uncertainty.build()
  (its live evidence, not staged): interval rows enter with their centre and sd; direction rows enter one-sided (I = 0
  on the kept side, (edge - x) / sd_disc outside); contested and not-scored rows are printed, never scored. Plus SIMON:
  configuration P's rNG against Simonsmeier et al. 2022's -.059 [-.150, .034] (sd .0469), the target START_RHO is fitted
  to (row 423's mapping; row 420's paper-style statistic).
  Implausibility: I_k(theta) = (mu_k(theta) - z_k) / sqrt(V_k + V_disc,k + V_em,k(theta)), mu_k and V_em,k the
  emulator's mean and latent variance (seed noise is the GP's nugget), V_k = sd_k^2, sd_disc .05 for r-type rows, .10 for
  d-type, 20% of the centre's magnitude (at least .005) for shares and ratios, 0 for SIMON (its sd already holds the
  source's interval). Raw scale for every row (the design's bounded-share logit rule is NOT applied: disclosed; its raw-
  scale reading is the design's own printed sensitivity). NROY: max_k I_k < 3 over the TRUSTED rows and SIMON.
  Emulator: one GP per row (emulator.GP: linear mean, ARD squared exponential, fitted nugget), on the 64 points, inputs
  in the unit cube. TRUSTED when leave-one-out R^2 >= .7 and 2-SD coverage in [.90, .98]; TRIVIAL when the SD of the
  outputs over the design is below the median seed SD over B1's replicates (it cannot rule anything out, and is reported
  as trivial). An untrusted, non-trivial row cannot rule a setting out (it is not in the NROY maximum) and enters the point
  estimate's sum; every row is read directly at confirmation.
  Point estimate theta_hat: the argmin of the emulated sum S(theta) = sum_k I_k^2 over T and SIMON within NROY (200,000
  uniform points in the box, rng 20261127, then L-BFGS-B from the best 10, kept inside the box), rounded: START_RHO,
  GOAL_SCALE, V8E2_PHI, V8E2_A, V8F_CA to .01, GAME_BASE to .05. If NROY is empty: "OUT OF REACH" and theta_hat is the
  argmin over the whole box (reported, not adopted). Intervals: per setting, the 2.5-97.5% range of the NROY sample
  (the non-implausible range) and the range over NROY; the 1-D profile (settings where the profile of S is within 3.84
  of its minimum) beside.
  Verdicts (fixed): "STAGE J: FLOOR FAIL: NOT READ (<checks>)"; "STAGE J: EMULATED <n> OF <m> ROWS (TRUSTED <t>,
  TRIVIAL <v>)"; "STAGE J: NROY SHARE <x>; OUT OF REACH IN THE BOX: <rows | none>"; "STAGE J: THETA_HAT <settings>,
  NON-IMPLAUSIBLE 95% <ranges>".
  Floor J (nothing real is read unless every check passes):
  FJ0 TOOK: every record carries its spec's settings (asserted in each job) and the release base for the rest.
  FJ1 IDENTITY: B1X equals B1 at seed 0 by record digest on TGT, PAT and W423.
  FJ2 PLANTED: on the real design inputs, synthetic outputs for every scored row: y_k = z_k + 4 g_k sum_j a_kj (u_j -
      u*_j) + e, u* a planted point (rng 7, uniform in [.15, .85]^6), a_kj = 1 / |F_k| for the settings F_k the row is
      fitted by (the list above; SIMON: START_RHO) and 0 for the rest, g_k = the row's sqrt(V_k + V_disc,k), e ~ N(0,
      the row's seed SD over B1's replicates). The whole pipeline (GPs, NROY, argmin) is run on them. PASS when every
      setting some row depends on is recovered within .10 of its range and u* is inside NROY.
  FJ3 RESOLUTION: B1's seed SD (8 seeds) is below the row's sqrt(V_k + V_disc,k) for at least 3/4 of the rows (the
      readout can see a one-sd move).

STAGE C: CONFIRMATION AND ADOPTION (direct runs; no emulator).
  Cells: B1 and THETA (theta_hat). TGT and PAT on seeds 0-3, W423 on seeds 0-19, KA (the full known-answer battery,
  N 400, clone_lab.Readout.ka) and W412 on seeds 0-9, for both cells (B1's TGT, PAT and W423 records on 0-7 are reused).
  Scored on the direct seed means, with V_seed / n added to every row's variance (n the seeds read) and no emulator term:
  S_B1, S_THETA (the sums), max I (with its row) for each.
  ADOPT theta_hat (into D0032) when all hold: (a) max_k I_k(THETA) < 3 on the direct runs over every scored row and SIMON;
  (b) S_THETA < S_B1; (c) P8_pre_post_dis (PAT, seeds 0-3) in [[sealed], [sealed]], or outside by no more than 2 of B1's seed SDs
  (a near miss, printed); (d) THE GUARD: no key of targets.bands() (other than G2_heavy_ts and PS1_spin, which are not
  read here, and the scored rows) whose B1 mean over seeds 0-3 is in its band has a THETA mean outside it by more than
  2 B1 seed SDs (seeds 0-7). Otherwise KEEP B1 (the first failing clause named).
  The skip share: when ADOPT and |share(THETA) - share(B1)| > max(.001, 2 SE of the paired difference), SKIP_BASE is
  re-solved at THETA by stage S's rule (steps 1-3 with THETA's settings, I2 cells only, the target share(B1)), and the
  new value enters D0032 with theta_hat.
  Verdict strings: "STAGE C: <ADOPT THETA_HAT | KEEP B1 (<clause>)>; S <S_THETA> AGAINST B1'S <S_B1>; MAX I <m> (<row>)
  AGAINST B1'S <m0> (<row0>); P8_pre_post_dis <v> <IN | NEAR MISS | OUT>; GUARD <PASS | FAIL AT <keys>>; SIMON P <v>
  <FITS | ABOVE | BELOW> (row 423's I3 mapping)"; per scored row "<row> B1 <x0> -> THETA <x> [<lo>, <hi>]: <MOVED INTO
  | MOVED OUT OF | STAYS IN | STAYS OUT OF> ITS BAND"; G2_share and V8E_ach_to_value named in the summary line.
  Known answers: each contrast's verdict at B1 and at THETA (known_answers' own rule through clone_lab.ka_table).

STAGE B: B2'S DIAGNOSIS (only when known answer B2 does not pass at the adopted point; deciding nothing, never tuned to).
  KA on seeds 0-9 for: PRE (release_base.REL as it was at D0027, i.e. the pre-pass base), PRE + each of D0029's changes
  alone (R401_SDF 2; SKIP_PAV .53 with Q_RUN .74; SKIP_FORM 1 with SKIP_K 2 and the stage-S SKIP_BASE; EFF_HALF .44414),
  and the adopted point with QUIT_CURVE 0 (the switch row 404 found turning B2 into a harm). Reported: B2's g, se_g and
  verdict per cell, and which change moves B2 by more than 2 SE of the paired difference. Verdict: "STAGE B: B2 <PASS |
  FAIL (<verdict>)> AT THE ADOPTED POINT; MOVED BY <changes | nothing past 2 SE>".

AMENDMENT 1 (26 Nov 2026, during stage J, before any stage J output was read). Every TGT job failed at the readout:
emulator_v2.narrow (the targets readout's entry point) asserted patterns.HARNESS_P8REL off, and D0030 made it 1. The
narrow entry leaves out every branch experiment and P8REL runs on its own branch and stream, so the assertion is relaxed
to the other two harnesses in a separate commit (emulator_v2.py and the two diag scripts with the same line); nothing
else changes. The stage J lab frozen before the fix is set aside unread (its 12 finished PAT records were not opened)
and a new one is frozen at the fix's commit; every stage J job runs there. Stage S is unaffected (its readout does not
use the narrow entry).

AMENDMENT 2 (26 Nov 2026, after stage J's report and stage C's jobs, before any stage C value was read). Stage C's
read stopped with a KeyError: the PAT readout's record holds patterns.main's output, whose statistics sit under its
"stats" key, and the read took only the top level, so no PAT statistic was read. Fixed: the PAT statistics are read from
"stats". Stage J is unaffected (every scored row and SIMON come from TGT and W423, which the read took first; PAT keys
entered only where no TGT key existed, and none was scored). Nothing else changes.

AMENDMENT 3 (26 Nov 2026): STAGE R, A CONSTRAINED REFIT. POST HOC: written after stage C's result was read (KEEP B1:
the guard failed at P1_share, theta_hat [sealed] against [[sealed], [sealed]]; DV1_r_maths_verbal moved out of its band, .431
against [.15, .35]; known answer B2 failed at theta_hat, g .024, "FAIL (no effect)"), on the maintainer's instruction
of 26 Nov 2026 ("Go with the recommended constrained refit"). Every result of stage R is post hoc and is disclosed as
such; stage C's registered verdict (KEEP B1) stands beside it. No band, threshold or check is edited.
  What is the same as stage J: the base (B1, the release base after D0029-D0031), the six free settings and ranges,
  the 64-point design and its TGT, PAT and W423 records (reused), the scored rows, variances, emulators, trust rule,
  NROY cut, objective S and rounding.
  What is added: KA (the known-answer battery, N 400) at every design point on its point's seed (i mod 8), so B2 can be
  emulated, and three CONSTRAINTS on the search, by rejection: a point is admissible only when (i) the emulated mean of
  P1_share (PAT) lies inside [[sealed], [sealed]]; (ii) the emulated mean of DV1_r_maths_verbal (TGT) lies inside [.15, .35];
  (iii) the emulated mean of B2's per-seed difference D (spaced minus heavy-massed, delayed 7 days, all learners:
  known_answers' own contrast) is at least 2 x B1's standard error of D over its 10 seeds, i.e. the point is expected to
  read PASS at 10 seeds with B1's noise. theta_R = the argmin of the emulated S over NROY and the admissible set (the
  same 200,000 points, rng 20261127, then L-BFGS-B from the best 10 admissible, a penalty 1e3 x (violation / band
  half-width)^2 for leaving the admissible set during the local search); rounded as theta_hat. Intervals: the 2.5-97.5%
  range of NROY and admissible points, the range over them, and the profile, as stage J. If no point is admissible:
  "STAGE R: NO ADMISSIBLE POINT" and B1 stays.
  Confirmation (cell THETAR): TGT and PAT on seeds 0-3, W423 on seeds 0-20 less 12, KA and W412 on seeds 0-9, as
  stage C. ADOPT theta_R (into D0032) when all hold: stage C's clauses (a) max I < 3 over the scored rows and SIMON, (c)
  P8_pre_post_dis in band or a near miss, (d) the guard (P1_share included, now inside it: B1 is in band there); and
  (b') S(THETAR) < 41.51 (B1's S at stage C); and (e) DV1_r_maths_verbal's mean over seeds 0-3 inside [.15, .35]; and
  (f) known answer B2 reads PASS at THETAR (clone_lab.ka_table over seeds 0-9) and no other known-answer verdict that is
  PASS at B1 reads otherwise. Otherwise KEEP B1, the first failing clause named. The skip share rule of stage C applies.
  Verdict strings: "STAGE R (POST HOC): THETA_R <settings>; NON-IMPLAUSIBLE AND ADMISSIBLE 95% <ranges>; ADMISSIBLE SHARE
  <x>" and "STAGE R CONFIRMATION (POST HOC): <ADOPT THETA_R | KEEP B1 (<clause>)>; S <S> AGAINST B1'S 41.51; MAX I <m>
  (<row>); P8_pre_post_dis <v> <IN | NEAR MISS | OUT>; GUARD <PASS | FAIL AT <keys>>; DV1_r_maths_verbal <v> <IN | OUT>;
  B2 <verdict> (g <g>); SIMON P <v> <FITS | ABOVE | BELOW>", with the per-row and per-known-answer lines of stage C.
  Compute: 64 KA jobs (about 30 s each) and the confirmation (about 25 min); local, the fingerprint run paused for it.
  Amendment 3a (before any stage R value was read): the fit stopped on an index error because DV1_r_maths_verbal, a
  scored row and a constraint, was collected twice; it is collected once. Nothing else changes.

SEEDS: spent development seeds only (clone_lab.SPENT, 0-31 less 12). COMPUTE AND PLACEMENT: local (4 cores, 15 GB, no
memory cgroup limit), nice 10; job times from the originals' records (TGT 169-236 s, PAT 305 s and 1.3 GB, W423 about
51 s, KA 24 s, W412 about 35 s); stage J about 72 points x 600 s = 43,000 core-s, about 3 h on 4 workers; the placement
table is in diag/out/final-calibration/PLACEMENT.md, committed before the first job over an hour. Launched detached with
a tracked watcher; resumable (clone_lab's per-job records are the checkpoint). Records in $CAL_SCRATCH (default
/tmp/lsim-final-calibration); aggregates in diag/out/final-calibration/.

    CAL_SCRATCH=<dir> python3 diag/final_calibration.py s-run | s-report
    CAL_SCRATCH=<dir> python3 diag/final_calibration.py j-run | j-report | c-run | c-report | b-run | b-report
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
WM = HERE.parent
if __name__ == "__main__":  # a lab job imports this module inside its frozen tree: no live paths are added there
    for _p in (str(HERE), str(WM), str(WM / "lab")):
        if _p not in sys.path:
            sys.path.insert(0, _p)


def _RB():
    import release_base as RB
    return RB

PRE_DIGEST = "27c8636ceda0d0c5"
H21 = math.log(0.5) / math.log(0.21)
PEND = {"R401_SDF": 2, "NOTICE_K": 8.0, "SKIP_PAV": 0.53, "Q_RUN": 0.74, "EFF_HALF": H21, "ENG_EPISODE": 1}
PORTABLE = {"NPY_DISABLE_CPU_FEATURES": "X86_V4 AVX512_ICL AVX512_SPR", "OPENBLAS_CORETYPE": "Haswell"}
SCRATCH = Path(os.environ.get("CAL_SCRATCH", "/tmp/lsim-final-calibration"))
OUT = HERE / "out" / "final-calibration"
WSEEDS = tuple(range(10))
S_STEP1 = (-3.5, -4.5, -5.5)
FREE = {"START_RHO": (0.0, 0.28, 0.01), "GAME_BASE": (-6.5, -5.0, 0.05), "GOAL_SCALE": (0.15, 0.80, 0.01),
        "V8E2_PHI": (0.05, 0.60, 0.01), "V8E2_A": (0.05, 0.60, 0.01), "V8F_CA": (0.0, 0.50, 0.01)}
FITTED_BY = {"G1R_map": ["GOAL_SCALE"], "G1R_pap": ["GOAL_SCALE"], "G1R_pav": ["GOAL_SCALE"],
             "G2_share": ["GAME_BASE", "GOAL_SCALE"], "H1_bottom": ["GOAL_SCALE"], "H1_top": ["GOAL_SCALE"],
             "S1_harvesters": ["GOAL_SCALE"], "P2_self_concept": ["V8E2_PHI"], "P2-SC": ["V8E2_PHI"],
             "DV1_r_maths_verbal": ["V8E2_PHI"], "DC1_near": ["V8E2_A"], "DC2_far": ["V8E2_A"], "DC2_gap": ["V8E2_A"],
             "DC3_far_ratio": ["V8E2_A"], "DC3_near_ratio": ["V8E2_A"], "V8E_ach_to_value": ["V8F_CA"],
             "V8E_r_value_pre": ["V8F_CA"], "SIMON": ["START_RHO"]}
N_DESIGN, DESIGN_RNG, OPT_RNG, PLANT_RNG = 64, 20261126, 20261127, 7
REP_SEEDS = tuple(range(8))
CSEEDS, WCSEEDS = (0, 1, 2, 3), tuple(s for s in range(21) if s != 12)
SIMON = (-0.059, -0.150, 0.034, 0.184 / 3.92)
P8_BAND = (0.85 / 0.98, 0.89 / 0.95)
NOT_READ = ("G2_heavy_ts", "PS1_spin")  # held-out from D0031: never read here
CUT = 3.0


def _CL():
    import clone_lab as CL
    return CL


# ------------------------------------------------------------------------------------------------ job side
def _override(sets: dict, n: int = 1500) -> str:
    return ",".join([f"N_LEARNERS={n}"] + [f"{k}={int(v) if isinstance(v, bool) else v!r}" for k, v in sets.items()])


def _took(W, sets: dict) -> dict:
    t = {k: getattr(W, k) for k in list(_RB().REL) + list(sets) + list(FREE) + ["SKIP_FORM", "SKIP_K", "SKIP_BASE",
                                                                             "N_LEARNERS"]}
    for k, v in sets.items():
        assert getattr(W, k) == type(getattr(W, k))(v), f"{k} did not take"
    rel = _RB().REL  # this tree's release base: every key the cell does not set is at its value
    bad = {k: (getattr(W, k), v) for k, v in rel.items() if k not in sets and getattr(W, k) != v}
    assert not bad, f"not the release base: {bad}"
    return t


def _ru():
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def w412_readout(root, spec, seed, params):
    """Row 412's world readout (180 days, N 1500), the settings by OVERRIDE before world is imported."""
    sets = dict(spec.get("set", {}))
    assert "world" not in sys.modules
    os.environ["OVERRIDE"] = _override(sets)
    import world as W
    _CL()._assert_tree(root)
    took = _took(W, sets)
    import row412_skip_causes as R412
    st, dig = R412.world_job(seed)
    return {"stats": {"w": st, "took": took, "maxrss_mb": _ru()}, "digest": dig}


def pat_readout(root, spec, seed, params):
    """patterns.main on this tree (N 1500), the settings by OVERRIDE; the scalar statistics."""
    import contextlib
    sets = dict(spec.get("set", {}))
    for k, v in PORTABLE.items():
        assert os.environ.get(k) == v, f"{k} not set before numpy loaded"
    assert "world" not in sys.modules
    os.environ["OVERRIDE"] = _override(sets)
    os.environ["TAG"] = f"fcal-{os.getpid()}"
    import world as W
    _CL()._assert_tree(root)
    took = _took(W, sets)
    import patterns as P
    argv = sys.argv
    sys.argv = ["patterns.py", "--seed", str(seed)]
    try:
        with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
            P.main()
    finally:
        sys.argv = argv
    f = root / "out" / f"patterns-{P.VERSION}-seed{seed}.json"
    d = json.loads(f.read_text())
    f.unlink()
    out = {k: v for k, v in d.items() if k not in ("seconds", "version")}
    return {"stats": {"out": out, "took": took, "maxrss_mb": _ru()}, "digest": _CL().digest(out)}


def w423_readout(root, spec, seed, params):
    """Row 414's world readout and configuration P's pooled rNG (row 423's primary statistic); scalars kept."""
    sets = dict(spec.get("set", {}))
    assert "world" not in sys.modules
    os.environ["OVERRIDE"] = _override(sets)
    import world as W
    _CL()._assert_tree(root)
    took = _took(W, sets)
    import row414_measurement as R414
    rel_now = {k: getattr(W, k) for k in R414.REL}
    R414.REL = rel_now  # the base of this tree with the cell's settings (asserted by _took), not row 414's own

    class _B:
        @staticmethod
        def assert_module(W_):
            return None
    R414.RB = _B
    r = R414.world_readout(root, {"set": rel_now}, seed, {"days": R414.DAYS})
    rec = json.loads(json.dumps({"seed": seed, **r}, default=float))
    S = R414.Seed(rec)
    p = R414.pooled(S, R414.CFG_P)
    st = {"P": p["r"], "dropped": p["dropped"], "left_out": p["left_out"]}
    return {"stats": {"w": st, "took": took, "maxrss_mb": _ru()}, "digest": r["digest"]}


# ------------------------------------------------------------------------------------------------ lab side
def readouts():
    CL = _CL()
    return {"W412": CL.Readout.custom("final_calibration:w412_readout", {}, name="fcal-w412"),
            "PAT": CL.Readout.custom("final_calibration:pat_readout", {}, name="fcal-pat"),
            "W423": CL.Readout.custom("final_calibration:w423_readout", {}, name="fcal-w423"),
            "TGT": CL.Readout.targets(), "KA": CL.Readout.ka(400)}


PYPATH = [str(HERE), str(WM / "lab")]


def lab(stage):
    CL = _CL()
    L = CL.Lab(SCRATCH / f"lab-{stage}", keep=False)
    if not L.meta_path.exists():
        files = [f"{CL.WMREL}/{f}" for f in ("targets_files.py", "targets.yaml", "targets-2.yaml", "targets-3.yaml",
                                              "target_uncertainty.py", "release_base.py")]
        L.freeze(extra_files=[f for f in files if (WM.parent / f).exists()])
        L = CL.Lab(SCRATCH / f"lab-{stage}", keep=False)
    return L


def spec(L, name, sets):
    if name not in L.meta["specs"]:
        L.add_spec(name, {"set": dict(sets)})


def workers():
    try:
        return max(1, min(4, int((SCRATCH / "workers").read_text().strip())))
    except (OSError, ValueError):
        return 4


def run(L, jobs, hours=20.0):
    saved = {k: os.environ.get(k) for k in PORTABLE}
    os.environ.update(PORTABLE)  # PAT requires it; the other readouts are indifferent to it
    try:
        deadline = time.time() + hours * 3600
        while True:
            r = L.run(jobs, workers=workers(), deadline=min(deadline, time.time() + 1800), nice=10, quiet=True)
            for f in r.get("failed", []):
                print("FAILED:", f, flush=True)
            assert not r.get("failed"), "jobs failed"
            if r["left"] == 0 or time.time() >= deadline:
                return r["left"] == 0
    finally:
        for k, v in saved.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


def recs(L, kind, name, seeds):
    RO = readouts()
    x = sorted(L.load(RO[kind], "edit", name, tuple(seeds), strict=True), key=lambda r: r["seed"])
    assert [y["seed"] for y in x] == list(seeds), f"missing {kind} {name}: {[y['seed'] for y in x]}"
    return x


def jobs_for(L, kind, name, seeds):
    RO = readouts()
    return [L.job(RO[kind], "edit", name, s, pythonpath=PYPATH) for s in seeds]


def _mean_se(xs):
    import numpy as np
    x = np.asarray(xs, float)
    return float(x.mean()), float(x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 1 else float("nan")


def _logit(p):
    return math.log(p / (1 - p))


# ------------------------------------------------------------------------------------------------ stage S
def s_cells(extra=None):
    base = {**PEND}
    c = {"GREF": {**base, "SKIP_FORM": 0}}
    for b in S_STEP1:
        c[f"I2_{b:g}"] = {**base, "SKIP_FORM": 1, "SKIP_K": 2.0, "SKIP_BASE": float(b)}
    for b in (extra or []):
        c[f"I2_{b:g}"] = {**base, "SKIP_FORM": 1, "SKIP_K": 2.0, "SKIP_BASE": float(b)}
    return c


def _share_list(L, name):
    rs = recs(L, "W412", name, WSEEDS)
    return [r["stats"]["w"]["share_mean"] for r in rs], rs


def _interp_root(pts, y):
    """pts: [(b, logit share)] -> b with logit share = y (piecewise linear; linear extrapolation from the end pair)."""
    pts = sorted(pts)
    for (b0, y0), (b1, y1) in zip(pts, pts[1:]):
        if min(y0, y1) <= y <= max(y0, y1) and y1 != y0:
            return b0 + (y - y0) * (b1 - b0) / (y1 - y0)
    (b0, y0), (b1, y1) = (pts[0], pts[1]) if y < min(p[1] for p in pts) else (pts[-2], pts[-1])
    return b0 + (y - y0) * (b1 - b0) / (y1 - y0)


def s_solve(L, cellsets, prefix="", base_sets=None, ref_name="GREF"):
    """Stage S's rule; cellsets maps a cell name to its settings. Runs what is missing; returns the record."""
    import numpy as np
    base_sets = base_sets if base_sets is not None else PEND

    def cell(b):
        return {**base_sets, "SKIP_FORM": 1, "SKIP_K": 2.0, "SKIP_BASE": round(float(b), 2)}

    def name(b):
        return f"{prefix}I2_{round(float(b), 2):g}"

    def ensure(nm, sets):
        spec(L, nm, sets)
        run(L, jobs_for(L, "W412", nm, WSEEDS))

    names = {}
    for b in S_STEP1:
        names[b] = name(b)
        ensure(names[b], cell(b))
    ref, _ = _share_list(L, ref_name)
    s_ref = float(np.mean(ref))
    means = {b: float(np.mean(_share_list(L, names[b])[0])) for b in S_STEP1}
    fs1 = all(means[a] < means[c] for a, c in zip(sorted(S_STEP1), sorted(S_STEP1)[1:]))
    if not fs1:
        return {"floor": "FS1", "means": means, "s_ref": s_ref}
    pts = [(b, _logit(means[b])) for b in S_STEP1]
    b1 = round(_interp_root(pts, _logit(s_ref)), 2)
    names[b1] = name(b1)
    ensure(names[b1], cell(b1))

    def judge(b):
        x, _ = _share_list(L, names[b])
        d = np.asarray(x) - np.asarray(ref)
        se = float(d.std(ddof=1) / math.sqrt(len(d)))
        return {"b": b, "share": float(np.mean(x)), "share_se": float(np.std(x, ddof=1) / math.sqrt(len(x))),
                "d": float(d.mean()), "se_d": se, "ok": abs(float(d.mean())) <= max(0.001, 2 * se)}
    j1 = judge(b1)
    out = {"s_ref": s_ref, "means": {f"{k:g}": v for k, v in means.items()}, "step2": j1}
    if j1["ok"]:
        out.update(accepted=j1, secant=False)
        return out
    near = min(S_STEP1, key=lambda b: abs(b - b1))
    y0, y1 = _logit(means[near]), _logit(j1["share"])
    b2 = round(b1 + (_logit(s_ref) - y1) * (b1 - near) / (y1 - y0), 2) if y1 != y0 else b1
    names[b2] = name(b2)
    ensure(names[b2], cell(b2))
    j2 = judge(b2)
    out.update(step3=j2, accepted=j2, secant=True)
    return out


def s_run():
    L = lab("S")
    assert _digest_now() == PRE_DIGEST, "stage S runs on the pre-pass base"
    for nm, sets in s_cells().items():
        spec(L, nm, sets)
    run(L, jobs_for(L, "W412", "GREF", WSEEDS))
    res = s_solve(L, None)
    (SCRATCH / "S.json").write_text(json.dumps(res, indent=1))
    print("stage S jobs done", flush=True)


def _digest_now():
    import hashlib
    RB = _RB()
    return hashlib.sha256(json.dumps({"REL": RB.REL, "HARNESS": RB.HARNESS}, sort_keys=True).encode()).hexdigest()[:16]


def s_report():
    import numpy as np
    L = lab("S")
    res = json.loads((SCRATCH / "S.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    lines = []
    if res.get("floor"):
        lines.append(f"STAGE S: FLOOR FAIL: NOT READ ({res['floor']})")
    else:
        a = res["accepted"]
        how = f"SETTLED AFTER THE SECANT STEP (|d| {abs(a['d']):.4f})" if res["secant"] else "SETTLED"
        lines.append(f"STAGE S: SKIP_BASE {a['b']:.2f} (share {a['share']:.4f} [SE {a['share_se']:.4f}] against the "
                     f"goal-only share {res['s_ref']:.4f}; paired difference {a['d']:+.4f}, SE {a['se_d']:.4f}): {how}")
        for nm in ("GREF", f"I2_{a['b']:g}"):
            _, rs = _share_list(L, nm)
            w = [r["stats"]["w"] for r in rs]
            lines.append(f"  beside {nm}: " + ", ".join(
                f"{k} {np.mean([x[k] for x in w]):+.3f}" for k in ("r_state", "r_value", "r_pi", "r_pav")))
        lines.append("  step-1 shares: " + ", ".join(f"b {k}: {v:.4f}" for k, v in res["means"].items()))
        lines.append("CAVEAT: development evidence on spent seeds; the target is the goal-only form's own share on the "
                     "same base (no source prints the share), so the recalibration preserves a level, it does not fit one")
    (OUT / "stage-s.md").write_text("# Stage S: the skip base rate\n\n" + "\n".join(lines) + "\n")
    (OUT / "stage-s.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------------------------------------ stage J
def b1_values():
    import world as W  # world.py's defaults (B1), no override
    return {k: float(getattr(W, k)) for k in FREE}


def design():
    import numpy as np
    os.environ.setdefault("EMU_SCRATCH", str(SCRATCH / "emu"))
    (SCRATCH / "emu").mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(WM / "emulator"))
    import emulator as V1
    U, _ = V1.maximin_lhs(N_DESIGN, len(FREE), np.random.default_rng(DESIGN_RNG))
    return U


def to_settings(u):
    return {k: float(lo + x * (hi - lo)) for (k, (lo, hi, _)), x in zip(FREE.items(), u)}


def rows_scored():
    """{row: record} for the tuned rows in target_uncertainty.build() (live), the scored forms only."""
    import target_uncertainty as TU
    import targets_files as TF
    tuned = {e["key"] for e in TF.load()["entries"] if e.get("role") == "tuned"}
    recs_ = TU.build()
    recs_ = recs_["targets"] if isinstance(recs_, dict) and "targets" in recs_ else recs_
    out = {}
    for r in (recs_.values() if isinstance(recs_, dict) else recs_):
        k = r.get("key")
        if k in tuned and r.get("form") in ("interval", "direction"):
            out[k] = r
    return out


def disc_sd(rec):
    import target_uncertainty as TU
    import targets_files as TF
    ent = {e["key"]: e for e in TF.load()["entries"]}
    fam = TU._family(rec["key"], ent.get(rec["key"], {}))
    c = rec.get("centre")
    if fam.startswith("r"):
        return 0.05
    if fam.startswith("d"):
        return 0.10
    base = abs(c) if c is not None else abs(rec.get("edge") or 0.0)
    return max(0.005, 0.2 * base)


def j_specs(L):
    U = design()
    b1 = b1_values()
    spec(L, "B1", {})
    spec(L, "B1X", b1)
    for i, u in enumerate(U):
        spec(L, f"D{i:02d}", to_settings(u))
    return U


def j_jobs(L, U):
    js = []
    for kind in ("TGT", "PAT", "W423"):
        js += jobs_for(L, kind, "B1", REP_SEEDS) + jobs_for(L, kind, "B1X", (0,))
        for i in range(len(U)):
            js += jobs_for(L, kind, f"D{i:02d}", (i % 8,))
    return js


def j_run():
    L = lab("J")
    U = j_specs(L)
    run(L, j_jobs(L, U), hours=30)
    print("stage J jobs done", flush=True)


def _outputs(rec, kind):
    s = rec["stats"]
    if kind == "TGT":
        return dict(s)
    if kind == "PAT":  # patterns.main writes its statistics under "stats" (Amendment 2)
        o = s["out"]
        return dict(o["stats"]) if isinstance(o.get("stats"), dict) else dict(o)
    return dict(s["w"])


def stat_kind(L, kind, name, seeds):
    """{statistic: [per seed, in seed order]} of one readout."""
    out = {}
    for r in recs(L, kind, name, seeds):
        o = _outputs(r, kind)
        if kind == "W423":
            o = {"SIMON": o["P"]}
        for k, v in o.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in NOT_READ:
                out.setdefault(k, []).append(float(v))
    return {k: v for k, v in out.items() if len(v) == len(seeds)}


def stat_of(L, name, seeds):
    """TGT's statistics (the registered readout of the tuned rows), then W423's SIMON, then PAT's other keys."""
    out = stat_kind(L, "PAT", name, seeds)
    out.update(stat_kind(L, "W423", name, seeds))
    out.update(stat_kind(L, "TGT", name, seeds))
    return out


def score_terms(rows):
    """Per scored row: (centre, sd_total_evidence) or a direction; SIMON added."""
    t = {}
    for k, r in rows.items():
        if r["form"] == "interval":
            t[k] = {"form": "interval", "z": float(r["centre"]), "v": float(r["sd"]) ** 2 + disc_sd(r) ** 2}
        else:
            t[k] = {"form": "direction", "edge": float(r["edge"]), "sign": r.get("sign"), "v": disc_sd(r) ** 2}
    t["SIMON"] = {"form": "interval", "z": SIMON[0], "v": SIMON[3] ** 2}
    return t


def implaus(term, mu, var_model):
    if term["form"] == "interval":
        return (mu - term["z"]) / math.sqrt(term["v"] + var_model)
    e, s = term["edge"], term.get("sign")
    up = s in ("+", "positive", "above", ">", 1, ">=")
    miss = (e - mu) if up and mu < e else (mu - e) if (not up and mu > e) else 0.0
    return miss / math.sqrt(term["v"] + var_model)


def fit_emulators(U, Y, rep_sd):
    """{row: (GP or None, info)}; LOO R^2 and coverage from the GP's own leave-one-out refit at fixed hyperparameters."""
    import numpy as np
    sys.path.insert(0, str(WM / "emulator"))
    os.environ.setdefault("EMU_SCRATCH", str(SCRATCH / "emu"))
    import emulator as V1
    out = {}
    for k, y in Y.items():
        y = np.asarray(y, float)
        ok = np.isfinite(y)
        if ok.sum() < 20:
            out[k] = (None, {"status": "TOO FEW", "n": int(ok.sum())})
            continue
        X = U[ok]
        gp = V1.GP(X, y[ok], starts=3, seed=0)
        pred, cov = [], []
        for i in range(len(X)):
            m = np.ones(len(X), bool)
            m[i] = False
            g = V1.GP.__new__(V1.GP)
            g.X, g.ym, g.ys = X[m], gp.ym, gp.ys
            g.y = (y[ok][m] - g.ym) / g.ys
            g.H = np.hstack([np.ones((m.sum(), 1)), g.X])
            g.theta = gp.theta
            g._cache()
            mu, v = g.predict(X[i:i + 1], var=True)
            sd = math.sqrt(float(v[0]) + g.nugget_var)
            pred.append(float(mu[0]))
            cov.append(abs(float(mu[0]) - y[ok][i]) <= 2 * sd)
        pred = np.asarray(pred)
        r2 = 1 - float(((pred - y[ok]) ** 2).sum() / ((y[ok] - y[ok].mean()) ** 2).sum())
        trivial = float(y[ok].std()) < float(rep_sd.get(k, 0.0))
        trusted = r2 >= 0.7 and 0.90 <= float(np.mean(cov)) <= 0.98
        out[k] = (gp, {"status": "TRIVIAL" if trivial else ("TRUSTED" if trusted else "UNTRUSTED"), "loo_r2": r2,
                       "cov2": float(np.mean(cov)), "n": int(ok.sum()), "nugget_share": float(gp.nugget_share)})
    return out


def fit_pipeline(U, Y, terms, rep_sd, rng_seed=OPT_RNG):
    """GPs -> NROY -> argmin of the emulated sum; returns the estimate, intervals and the emulator table."""
    import numpy as np
    from scipy.optimize import minimize
    em = fit_emulators(U, Y, rep_sd)
    rows = [k for k in terms if k in em and em[k][0] is not None]
    rng = np.random.default_rng(rng_seed)
    Z = rng.random((200000, U.shape[1]))
    I = {}
    for k in rows:
        mu, v = em[k][0].predict(Z, var=True)
        I[k] = np.array([implaus(terms[k], m, vv) for m, vv in zip(mu, v)]) if terms[k]["form"] != "interval" else \
            (mu - terms[k]["z"]) / np.sqrt(terms[k]["v"] + v)
    rule = [k for k in rows if em[k][1]["status"] in ("TRUSTED",) or k == "SIMON"]
    imax = np.max(np.abs(np.vstack([I[k] for k in rule])), axis=0) if rule else np.zeros(len(Z))
    nroy = imax < CUT
    S = np.sum(np.vstack([I[k] ** 2 for k in rows]), axis=0)
    pool = np.flatnonzero(nroy) if nroy.any() else np.arange(len(Z))

    def f(u):
        u = np.clip(u, 0, 1)[None, :]
        tot, worst = 0.0, 0.0
        for k in rows:
            mu, v = em[k][0].predict(u, var=True)
            z = implaus(terms[k], float(mu[0]), float(v[0]))
            tot += z * z
            if k in rule:
                worst = max(worst, abs(z))
        return tot + (1e3 * (worst - CUT) ** 2 if (nroy.any() and worst >= CUT) else 0.0)
    best = sorted(pool, key=lambda i: S[i])[:10]
    cands = [minimize(f, Z[i], method="L-BFGS-B", bounds=[(0, 1)] * U.shape[1]) for i in best]
    uh = np.clip(min(cands, key=lambda r: r.fun).x, 0, 1)
    sets = to_settings(uh)
    for k, (lo, hi, step) in FREE.items():
        sets[k] = round(round(sets[k] / step) * step, 4)
        sets[k] = min(max(sets[k], lo), hi)
    names = list(FREE)
    iv = {}
    for j, k in enumerate(names):
        lo, hi, _ = FREE[k]
        if nroy.any():
            col = Z[nroy, j] * (hi - lo) + lo
            iv[k] = {"nroy95": [float(np.quantile(col, .025)), float(np.quantile(col, .975))],
                     "nroy_range": [float(col.min()), float(col.max())]}
        grid = np.linspace(0, 1, 41)
        prof = [float(S[np.abs(Z[:, j] - g) < 0.0125].min()) if (np.abs(Z[:, j] - g) < 0.0125).any() else np.inf
                for g in grid]
        m = min(prof)
        inside = [g * (hi - lo) + lo for g, p in zip(grid, prof) if p <= m + 3.84]
        iv.setdefault(k, {})["profile"] = [min(inside), max(inside)] if inside else None
    out_of_reach = [k for k in rule if (np.abs(I[k]) >= CUT).all()]
    return {"u_hat": uh.tolist(), "theta_hat": sets, "nroy_share": float(nroy.mean()), "intervals": iv,
            "out_of_reach": out_of_reach, "emulators": {k: em[k][1] for k in em}, "rule_rows": rule, "rows": rows}


def j_floor(L, U, terms, rep_sd, b1sd):
    import numpy as np
    fails = []
    # FJ1 identity
    for kind in ("TGT", "PAT", "W423"):
        a, b = recs(L, kind, "B1", (0,))[0], recs(L, kind, "B1X", (0,))[0]
        if a["digest"] != b["digest"]:
            fails.append(f"FJ1 {kind}")
    # FJ2 planted
    rng = np.random.default_rng(PLANT_RNG)
    ustar = rng.uniform(0.15, 0.85, len(FREE))
    names = list(FREE)
    Y = {}
    for k, t in terms.items():
        F = [names.index(x) for x in FITTED_BY.get(k, []) if x in names]
        g = math.sqrt(t["v"])
        z = t["z"] if t["form"] == "interval" else t["edge"]
        lin = sum((U[:, j] - ustar[j]) for j in F) / max(len(F), 1) if F else np.zeros(len(U))
        Y[k] = z + 4 * g * lin + rng.normal(0, rep_sd.get(k, g / 4) or g / 4, len(U))
    tp = {k: ({**t, "form": "interval", "z": t.get("z", t.get("edge"))}) for k, t in terms.items()}
    res = fit_pipeline(U, Y, tp, rep_sd, rng_seed=PLANT_RNG + 1)
    dep = {names.index(x) for k in terms for x in FITTED_BY.get(k, []) if x in names}
    err = {names[j]: abs(res["u_hat"][j] - ustar[j]) for j in dep}
    if any(e > 0.10 for e in err.values()):
        fails.append("FJ2 recovery " + ",".join(f"{k} {e:.3f}" for k, e in err.items() if e > 0.10))
    inside = all(res["intervals"][names[j]].get("nroy_range", [9, -9])[0] - 1e-9
                 <= ustar[j] * (FREE[names[j]][1] - FREE[names[j]][0]) + FREE[names[j]][0]
                 <= res["intervals"][names[j]].get("nroy_range", [9, -9])[1] + 1e-9 for j in dep)
    if not inside:
        fails.append("FJ2 u* outside NROY")
    # FJ3 resolution
    ok = [k for k in terms if k in b1sd and b1sd[k] < math.sqrt(terms[k]["v"])]
    if len(ok) < 0.75 * len([k for k in terms if k in b1sd]):
        fails.append(f"FJ3 {len(ok)} of {len([k for k in terms if k in b1sd])}")
    return fails, {"ustar": ustar.tolist(), "recovery_error": err, "plant_nroy_share": res["nroy_share"]}


def j_report():
    import numpy as np
    L = lab("J")
    U = j_specs(L)
    rows = rows_scored()
    terms = score_terms(rows)
    b1 = stat_of(L, "B1", REP_SEEDS)
    rep_sd = {k: float(np.std(v, ddof=1)) for k, v in b1.items() if len(v) == len(REP_SEEDS)}
    fails, fl = j_floor(L, U, terms, rep_sd, rep_sd)
    OUT.mkdir(parents=True, exist_ok=True)
    lines = []
    res = {"floor": fl, "floor_fails": fails}
    if fails:
        lines.append("STAGE J: FLOOR FAIL: NOT READ (" + "; ".join(fails) + ")")
    else:
        Y = {}
        for i in range(len(U)):
            s = stat_of(L, f"D{i:02d}", (i % 8,))
            for k in terms:
                Y.setdefault(k, []).append(s.get(k, [float("nan")])[0] if s.get(k) else float("nan"))
        fit = fit_pipeline(U, Y, terms, rep_sd)
        res.update(fit)
        em = fit["emulators"]
        st = [v["status"] for v in em.values()]
        lines.append(f"STAGE J: EMULATED {sum(s in ('TRUSTED', 'TRIVIAL') for s in st)} OF {len(st)} ROWS (TRUSTED "
                     f"{st.count('TRUSTED')}, TRIVIAL {st.count('TRIVIAL')})")
        lines.append(f"STAGE J: NROY SHARE {fit['nroy_share']:.4f}; OUT OF REACH IN THE BOX: "
                     f"{', '.join(fit['out_of_reach']) or 'none'}")
        th, iv = fit["theta_hat"], fit["intervals"]
        lines.append("STAGE J: THETA_HAT " + ", ".join(f"{k} {v:g}" for k, v in th.items()) + "; NON-IMPLAUSIBLE 95% "
                     + ", ".join(f"{k} [{iv[k]['nroy95'][0]:.3g}, {iv[k]['nroy95'][1]:.3g}]" for k in th
                                 if 'nroy95' in iv[k]))
        lines.append("  profile (within 3.84): " + ", ".join(
            f"{k} [{iv[k]['profile'][0]:.3g}, {iv[k]['profile'][1]:.3g}]" for k in th if iv[k].get("profile")))
        lines.append("  emulators: " + ", ".join(f"{k} {v['status']} (R2 {v.get('loo_r2', float('nan')):.2f}, cov "
                                                 f"{v.get('cov2', float('nan')):.2f})" for k, v in em.items()))
    lines.append("CAVEAT: development evidence on spent seeds and tuned targets; raw scale for every row (the bounded-"
                 "share logit rule not applied); discrepancy terms are judgements; an estimate is not an adoption "
                 "(stage C decides)")
    (OUT / "stage-j.md").write_text("# Stage J: joint calibration\n\n" + "\n".join(lines) + "\n")
    (OUT / "stage-j.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------------------------------------ stage C
def c_cells(L):
    res = json.loads((OUT / "stage-j.json").read_text())
    th = res["theta_hat"]
    spec(L, "THETA", th)
    return th


def c_jobs(L):
    js = []
    for nm in ("B1", "THETA"):
        js += jobs_for(L, "TGT", nm, CSEEDS) + jobs_for(L, "PAT", nm, CSEEDS) + jobs_for(L, "W423", nm, WCSEEDS)
        js += jobs_for(L, "KA", nm, WSEEDS) + jobs_for(L, "W412", nm, WSEEDS)
    return js


def c_run():
    L = lab("J")
    j_specs(L)
    c_cells(L)
    run(L, c_jobs(L), hours=10)
    print("stage C jobs done", flush=True)


def _direct(L, name, terms):
    import numpy as np
    a = stat_of(L, name, CSEEDS)
    simon = [r["stats"]["w"]["P"] for r in recs(L, "W423", name, WCSEEDS)]
    a["SIMON"] = simon
    out = {}
    for k, t in terms.items():
        v = a.get(k)
        if not v:
            continue
        m, se = _mean_se(v)
        out[k] = {"mean": m, "se": se, "I": implaus(t, m, se ** 2), "n": len(v)}
    return out, a


def c_report():
    import numpy as np
    import targets as TG
    L = lab("J")
    j_specs(L)
    th = c_cells(L)
    terms = score_terms(rows_scored())
    dB, aB = _direct(L, "B1", terms)
    dT, aT = _direct(L, "THETA", terms)
    sB, sT = sum(x["I"] ** 2 for x in dB.values()), sum(x["I"] ** 2 for x in dT.values())
    mB = max(dB.items(), key=lambda kv: abs(kv[1]["I"]))
    mT = max(dT.items(), key=lambda kv: abs(kv[1]["I"]))
    b8 = stat_kind(L, "PAT", "B1", REP_SEEDS)
    sd8 = {k: float(np.std(v, ddof=1)) for k, v in b8.items()}
    pB, pT = stat_kind(L, "PAT", "B1", CSEEDS), stat_kind(L, "PAT", "THETA", CSEEDS)
    p8 = float(np.mean(pT["P8_pre_post_dis"]))
    p8sd = sd8.get("P8_pre_post_dis", float("nan"))
    miss = max(P8_BAND[0] - p8, p8 - P8_BAND[1], 0.0)
    p8v = "IN" if miss == 0 else ("NEAR MISS" if miss <= 2 * p8sd else "OUT")
    bands = TG.bands()
    gfail = []
    for k, (lo, hi) in bands.items():
        if k in NOT_READ or k in terms or k not in pB or k not in pT or k not in sd8:
            continue
        xb, xt = float(np.mean(pB[k])), float(np.mean(pT[k]))
        if not (math.isfinite(xb) and math.isfinite(xt)) or not lo <= xb <= hi:
            continue
        mt = max(lo - xt, xt - hi, 0.0)
        if mt > 2 * sd8[k]:
            gfail.append(k)
    clauses = []
    if abs(mT[1]["I"]) >= CUT:
        clauses.append(f"(a) MAX I {abs(mT[1]['I']):.2f} AT {mT[0]}")
    if not sT < sB:
        clauses.append("(b) S NOT BELOW B1'S")
    if p8v == "OUT":
        clauses.append("(c) P8_pre_post_dis OUT")
    if gfail:
        clauses.append("(d) GUARD")
    verdict = "ADOPT THETA_HAT" if not clauses else f"KEEP B1 ({clauses[0]})"
    simon = float(np.mean(aT["SIMON"]))
    sse = float(np.std(aT["SIMON"], ddof=1) / math.sqrt(len(aT["SIMON"])))
    lo3, hi3 = simon - 3 * sse, simon + 3 * sse
    sv = "FITS" if hi3 >= SIMON[1] and lo3 <= SIMON[2] else ("ABOVE" if lo3 > SIMON[2] else "BELOW")
    lines = [f"STAGE C: {verdict}; S {sT:.2f} AGAINST B1'S {sB:.2f}; MAX I {abs(mT[1]['I']):.2f} ({mT[0]}) AGAINST B1'S "
             f"{abs(mB[1]['I']):.2f} ({mB[0]}); P8_pre_post_dis {p8:.4f} {p8v}; GUARD "
             f"{'PASS' if not gfail else 'FAIL AT ' + ', '.join(gfail)}; SIMON P {simon:+.4f} {sv}",
             "  theta_hat: " + ", ".join(f"{k} {v:g}" for k, v in th.items())]
    from targets_files import load as _tl
    band = {e["key"]: e.get("band") for e in _tl()["entries"]}
    for k in terms:
        if k not in dB or k not in dT:
            continue
        b = band.get(k) if k != "SIMON" else [SIMON[1], SIMON[2]]
        if not b or b[0] is None:
            continue
        lo, hi = float(b[0]), float(b[1])
        ib, it = lo <= dB[k]["mean"] <= hi, lo <= dT[k]["mean"] <= hi
        how = {(False, True): "MOVED INTO", (True, False): "MOVED OUT OF", (True, True): "STAYS IN",
               (False, False): "STAYS OUT OF"}[(ib, it)]
        lines.append(f"  {k} B1 {dB[k]['mean']:.4f} -> THETA {dT[k]['mean']:.4f} [{lo:g}, {hi:g}]: {how} ITS BAND "
                     f"(I {dB[k]['I']:+.2f} -> {dT[k]['I']:+.2f})")
    CL = _CL()
    ka = {nm: CL.ka_table(recs(L, "KA", nm, WSEEDS)) for nm in ("B1", "THETA")}
    for cid in sorted(ka["B1"]["contrasts"]):
        a, b = ka["B1"]["contrasts"][cid], ka["THETA"]["contrasts"].get(cid, {})
        lines.append(f"  known answer {cid}: B1 {a.get('verdict')} (g {a.get('g', float('nan')):.3f}) -> THETA "
                     f"{b.get('verdict')} (g {b.get('g', float('nan')):.3f})")
    shB = [r["stats"]["w"]["share_mean"] for r in recs(L, "W412", "B1", WSEEDS)]
    shT = [r["stats"]["w"]["share_mean"] for r in recs(L, "W412", "THETA", WSEEDS)]
    d = np.asarray(shT) - np.asarray(shB)
    sed = float(d.std(ddof=1) / math.sqrt(len(d)))
    resolve = verdict.startswith("ADOPT") and abs(float(d.mean())) > max(0.001, 2 * sed)
    lines.append(f"  skip share B1 {np.mean(shB):.4f} -> THETA {np.mean(shT):.4f} (paired {d.mean():+.4f}, SE {sed:.4f}): "
                 f"{'SKIP_BASE RE-SOLVED AT THETA (stage S rule)' if resolve else 'SKIP_BASE KEPT'}")
    lines.append("CAVEAT: development evidence on spent seeds and tuned targets; a guard read on spent seeds; the "
                 "held-out keys G2_heavy_ts and PS1_spin are not read here")
    res = {"verdict": verdict, "clauses": clauses, "theta_hat": th, "S": {"B1": sB, "THETA": sT}, "direct":
           {"B1": dB, "THETA": dT}, "p8": {"mean": p8, "verdict": p8v, "b1_sd": p8sd}, "guard_fail": gfail,
           "simon": {"mean": simon, "se": sse, "verdict": sv}, "ka": ka, "skip": {"B1": shB, "THETA": shT,
                                                                                  "resolve": resolve}}
    if resolve:
        sres = s_solve(L, None, prefix="TH", base_sets=dict(th), ref_name="B1")
        res["skip_resolve"] = sres
        if sres.get("accepted"):
            lines.append(f"  SKIP_BASE at THETA: {sres['accepted']['b']:.2f} (share {sres['accepted']['share']:.4f} "
                         f"against B1's {sres['s_ref']:.4f})")
    (OUT / "stage-c.md").write_text("# Stage C: confirmation\n\n" + "\n".join(lines) + "\n")
    (OUT / "stage-c.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------------------------------------ stage B
def b_cells():
    s = json.loads((OUT / "stage-s.json").read_text())["accepted"]["b"]
    pre_rel = {"R401_SDF": 0, "SKIP_PAV": 0.6, "Q_RUN": 0.5, "SKIP_FORM": 0, "SKIP_K": 1.0, "SKIP_BASE": -3.5,
               "EFF_HALF": 10.0, "ENG_EPISODE": 1}
    c = {"PRE": dict(pre_rel), "PRE_SDF": {**pre_rel, "R401_SDF": 2},
         "PRE_408": {**pre_rel, "SKIP_PAV": 0.53, "Q_RUN": 0.74},
         "PRE_SKIP": {**pre_rel, "SKIP_FORM": 1, "SKIP_K": 2.0, "SKIP_BASE": s},
         "PRE_EFF": {**pre_rel, "EFF_HALF": H21}}
    return c


def b_run():
    L = lab("J")
    c = b_cells()
    th = json.loads((OUT / "stage-c.json").read_text())
    if th["verdict"].startswith("ADOPT"):
        c["ADOPTED_QC0"] = {**th["theta_hat"], "QUIT_CURVE": 0}
    else:
        c["ADOPTED_QC0"] = {"QUIT_CURVE": 0}
    for nm, sets in c.items():
        spec(L, nm, sets)
    run(L, [j for nm in c for j in jobs_for(L, "KA", nm, WSEEDS)], hours=6)


def b_report():
    import numpy as np
    L = lab("J")
    CL = _CL()
    c = json.loads((OUT / "stage-c.json").read_text())
    adopted = "THETA" if c["verdict"].startswith("ADOPT") else "B1"
    names = ["PRE", "PRE_SDF", "PRE_408", "PRE_SKIP", "PRE_EFF", "ADOPTED_QC0", adopted]
    tab = {nm: CL.ka_table(recs(L, "KA", nm, WSEEDS)) for nm in names}
    b2 = {nm: tab[nm]["contrasts"].get("B2", {}) for nm in names}
    D = {nm: [r["stats"]["summary"] for r in recs(L, "KA", nm, WSEEDS)] for nm in names}
    moved = []
    for nm in ("PRE_SDF", "PRE_408", "PRE_SKIP", "PRE_EFF"):
        a, b = b2["PRE"].get("g"), b2[nm].get("g")
        sa, sb = b2["PRE"].get("se_g"), b2[nm].get("se_g")
        if None not in (a, b, sa, sb) and abs(b - a) > 2 * math.sqrt(sa ** 2 + sb ** 2):
            moved.append(nm)
    v = b2[adopted].get("verdict")
    lines = [f"STAGE B: B2 {'PASS' if v == 'PASS' else f'FAIL ({v})'} AT THE ADOPTED POINT; MOVED BY "
             f"{', '.join(moved) if moved else 'nothing past 2 SE'}"]
    for nm in names:
        r = b2[nm]
        lines.append(f"  {nm}: g {r.get('g', float('nan')):.3f} (se {r.get('se_g', float('nan')):.3f}) {r.get('verdict')}")
    lines.append("CAVEAT: a diagnosis, deciding nothing; B2 is never tuned to; the 2-SE comparison is unpaired on g "
                 "(the paired change is in the records)")
    (OUT / "stage-b.md").write_text("# Stage B: known answer B2\n\n" + "\n".join(lines) + "\n")
    (OUT / "stage-b.json").write_text(json.dumps({"b2": b2, "moved": moved, "D": {k: len(v) for k, v in D.items()}},
                                                 indent=1, default=float) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------------------------------------ stage R (Amendment 3, post hoc)
P1_BAND, DV1_BAND = (0.85, 1.05), (0.15, 0.35)


def b2_D(rec):
    """known_answers' B2 contrast for one seed's KA record: spaced minus heavy-massed, delayed 7 days, all learners."""
    KA = _CL().known_answers_module()
    c = [x for x in KA.CONTRASTS if x[0] == "B2"][0]
    _, d, x, y, key, grp, _, _ = c
    s = rec["stats"]["summary"]
    s = s[d] if d in s else {a: v for dd_ in KA.MERGED_DESIGNS[d] for a, v in s[dd_].items()}
    return s[x][f"{key}|{grp}"][0] - s[y][f"{key}|{grp}"][0]


def r_run():
    L = lab("J")
    U = j_specs(L)
    run(L, [j for i in range(len(U)) for j in jobs_for(L, "KA", f"D{i:02d}", (i % 8,))], hours=4)
    print("stage R design jobs done", flush=True)


def r_fit(L, U, terms, rep_sd):
    import numpy as np
    from scipy.optimize import minimize
    Y = {}
    for i in range(len(U)):
        st = stat_of(L, f"D{i:02d}", (i % 8,))
        for k in dict.fromkeys(list(terms) + ["P1_share", "DV1_r_maths_verbal"]):  # DV1 is also a scored row: once
            Y.setdefault(k, []).append(st.get(k, [float("nan")])[0] if st.get(k) else float("nan"))
        Y.setdefault("B2_D", []).append(b2_D(recs(L, "KA", f"D{i:02d}", (i % 8,))[0]))
    em = fit_emulators(U, {k: v for k, v in Y.items() if k in terms}, rep_sd)
    con = fit_emulators(U, {k: Y[k] for k in ("P1_share", "DV1_r_maths_verbal", "B2_D")}, {})
    dB = [b2_D(r) for r in recs(L, "KA", "B1", WSEEDS)]
    b2min = 2 * float(np.std(dB, ddof=1) / math.sqrt(len(dB)))
    rows = [k for k in terms if k in em and em[k][0] is not None]
    rule = [k for k in rows if em[k][1]["status"] == "TRUSTED" or k == "SIMON"]
    rng = np.random.default_rng(OPT_RNG)
    Z = rng.random((200000, U.shape[1]))
    I = {k: (em[k][0].predict(Z, var=True)) for k in rows}
    I = {k: (m - terms[k]["z"]) / np.sqrt(terms[k]["v"] + v) for k, (m, v) in I.items()}
    imax = np.max(np.abs(np.vstack([I[k] for k in rule])), axis=0)
    S = np.sum(np.vstack([I[k] ** 2 for k in rows]), axis=0)
    cp = {k: con[k][0].predict(Z) for k in con}

    def viol(c):
        p1, dv, b2 = c["P1_share"], c["DV1_r_maths_verbal"], c["B2_D"]
        v = (np.maximum(P1_BAND[0] - p1, 0) + np.maximum(p1 - P1_BAND[1], 0)) / 0.1
        v = v + (np.maximum(DV1_BAND[0] - dv, 0) + np.maximum(dv - DV1_BAND[1], 0)) / 0.1
        return v + np.maximum(b2min - b2, 0) / max(b2min, 1e-9)
    adm = viol(cp) == 0
    ok = (imax < CUT) & adm
    if not ok.any():
        return {"none": True, "admissible_share": float(adm.mean()), "b2min": b2min, "emulators": {k: em[k][1] for k in em},
                "constraint_emulators": {k: con[k][1] for k in con}}

    def f(u):
        u = np.clip(u, 0, 1)[None, :]
        tot, worst = 0.0, 0.0
        for k in rows:
            mu, v = em[k][0].predict(u, var=True)
            z = implaus(terms[k], float(mu[0]), float(v[0]))
            tot += z * z
            worst = max(worst, abs(z)) if k in rule else worst
        c = {k: con[k][0].predict(u) for k in con}
        return tot + 1e3 * float(viol(c)[0]) ** 2 + (1e3 * (worst - CUT) ** 2 if worst >= CUT else 0.0)
    best = sorted(np.flatnonzero(ok), key=lambda i: S[i])[:10]
    uh = np.clip(min((minimize(f, Z[i], method="L-BFGS-B", bounds=[(0, 1)] * U.shape[1]) for i in best),
                     key=lambda r: r.fun).x, 0, 1)
    sets = to_settings(uh)
    for k, (lo, hi, step) in FREE.items():
        sets[k] = min(max(round(round(sets[k] / step) * step, 4), lo), hi)
    iv = {}
    for j, k in enumerate(FREE):
        lo, hi, _ = FREE[k]
        col = Z[ok, j] * (hi - lo) + lo
        grid = np.linspace(0, 1, 41)
        prof = [float(S[ok & (np.abs(Z[:, j] - g) < 0.0125)].min()) if (ok & (np.abs(Z[:, j] - g) < 0.0125)).any()
                else np.inf for g in grid]
        m = min(prof)
        inside = [g * (hi - lo) + lo for g, p in zip(grid, prof) if p <= m + 3.84]
        iv[k] = {"nroy95": [float(np.quantile(col, .025)), float(np.quantile(col, .975))],
                 "range": [float(col.min()), float(col.max())], "profile": [min(inside), max(inside)] if inside else None}
    return {"theta_r": sets, "u_r": uh.tolist(), "intervals": iv, "admissible_share": float(adm.mean()),
            "nroy_admissible_share": float(ok.mean()), "b2min": b2min, "emulators": {k: em[k][1] for k in em},
            "constraint_emulators": {k: con[k][1] for k in con}}


def r_report():
    import numpy as np
    L = lab("J")
    U = j_specs(L)
    terms = score_terms(rows_scored())
    b1 = stat_of(L, "B1", REP_SEEDS)
    rep_sd = {k: float(np.std(v, ddof=1)) for k, v in b1.items() if len(v) == len(REP_SEEDS)}
    res = r_fit(L, U, terms, rep_sd)
    if res.get("none"):
        lines = [f"STAGE R (POST HOC): NO ADMISSIBLE POINT (admissible share {res['admissible_share']:.4f}); B1 STAYS"]
    else:
        th, iv = res["theta_r"], res["intervals"]
        lines = ["STAGE R (POST HOC): THETA_R " + ", ".join(f"{k} {v:g}" for k, v in th.items())
                 + "; NON-IMPLAUSIBLE AND ADMISSIBLE 95% " + ", ".join(
                     f"{k} [{iv[k]['nroy95'][0]:.3g}, {iv[k]['nroy95'][1]:.3g}]" for k in th)
                 + f"; ADMISSIBLE SHARE {res['admissible_share']:.4f} (with NROY {res['nroy_admissible_share']:.4f})",
                 "  profile (within 3.84): " + ", ".join(f"{k} [{iv[k]['profile'][0]:.3g}, {iv[k]['profile'][1]:.3g}]"
                                                         for k in th if iv[k].get("profile")),
                 f"  B2 constraint: emulated D >= {res['b2min']:.4f}; constraint emulators: " + ", ".join(
                     f"{k} {v['status']} (R2 {v.get('loo_r2', float('nan')):.2f})" for k, v in res["constraint_emulators"].items())]
    lines.append("CAVEAT: POST HOC (written after stage C's result was read); development evidence on spent seeds and "
                 "tuned targets; the constraints are rejection on emulated means")
    (OUT / "stage-r.md").write_text("# Stage R (Amendment 3, post hoc): the constrained refit\n\n" + "\n".join(lines) + "\n")
    (OUT / "stage-r.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("\n".join(lines))


def rc_run():
    L = lab("J")
    j_specs(L)
    th = json.loads((OUT / "stage-r.json").read_text())["theta_r"]
    spec(L, "THETAR", th)
    js = jobs_for(L, "TGT", "THETAR", CSEEDS) + jobs_for(L, "PAT", "THETAR", CSEEDS) + jobs_for(L, "W423", "THETAR", WCSEEDS)
    js += jobs_for(L, "KA", "THETAR", WSEEDS) + jobs_for(L, "W412", "THETAR", WSEEDS)
    run(L, js, hours=6)
    print("stage R confirmation jobs done", flush=True)


def rc_report():
    import numpy as np
    import targets as TG
    L = lab("J")
    j_specs(L)
    th = json.loads((OUT / "stage-r.json").read_text())["theta_r"]
    spec(L, "THETAR", th)
    terms = score_terms(rows_scored())
    dB, _ = _direct(L, "B1", terms)
    dT, aT = _direct(L, "THETAR", terms)
    sT = sum(x["I"] ** 2 for x in dT.values())
    mT = max(dT.items(), key=lambda kv: abs(kv[1]["I"]))
    sd8 = {k: float(np.std(v, ddof=1)) for k, v in stat_kind(L, "PAT", "B1", REP_SEEDS).items()}
    pB, pT = stat_kind(L, "PAT", "B1", CSEEDS), stat_kind(L, "PAT", "THETAR", CSEEDS)
    p8 = float(np.mean(pT["P8_pre_post_dis"]))
    miss = max(P8_BAND[0] - p8, p8 - P8_BAND[1], 0.0)
    p8v = "IN" if miss == 0 else ("NEAR MISS" if miss <= 2 * sd8["P8_pre_post_dis"] else "OUT")
    gfail = []
    for k, (lo, hi) in TG.bands().items():
        if k in NOT_READ or k in terms or k not in pB or k not in pT or k not in sd8:
            continue
        xb, xt = float(np.mean(pB[k])), float(np.mean(pT[k]))
        if math.isfinite(xb) and math.isfinite(xt) and lo <= xb <= hi and max(lo - xt, xt - hi, 0.0) > 2 * sd8[k]:
            gfail.append(k)
    dv = dT["DV1_r_maths_verbal"]["mean"]
    dvv = "IN" if DV1_BAND[0] <= dv <= DV1_BAND[1] else "OUT"
    CL = _CL()
    ka = {nm: CL.ka_table(recs(L, "KA", nm, WSEEDS)) for nm in ("B1", "THETAR")}
    b2 = ka["THETAR"]["contrasts"]["B2"]
    lost = [c for c, r in ka["B1"]["contrasts"].items() if r.get("verdict") == "PASS"
            and ka["THETAR"]["contrasts"].get(c, {}).get("verdict") != "PASS"]
    cl = []
    if abs(mT[1]["I"]) >= CUT:
        cl.append(f"(a) MAX I {abs(mT[1]['I']):.2f} AT {mT[0]}")
    if not sT < 41.51:
        cl.append("(b') S NOT BELOW 41.51")
    if p8v == "OUT":
        cl.append("(c) P8_pre_post_dis OUT")
    if gfail:
        cl.append("(d) GUARD")
    if dvv == "OUT":
        cl.append("(e) DV1_r_maths_verbal OUT")
    if b2.get("verdict") != "PASS" or lost:
        cl.append("(f) KNOWN ANSWERS (" + ", ".join(["B2"] if b2.get("verdict") != "PASS" else lost) + ")")
    verdict = "ADOPT THETA_R" if not cl else f"KEEP B1 ({cl[0]})"
    simon = float(np.mean(aT["SIMON"]))
    sse = float(np.std(aT["SIMON"], ddof=1) / math.sqrt(len(aT["SIMON"])))
    sv = "FITS" if simon + 3 * sse >= SIMON[1] and simon - 3 * sse <= SIMON[2] else ("ABOVE" if simon - 3 * sse > SIMON[2] else "BELOW")
    lines = [f"STAGE R CONFIRMATION (POST HOC): {verdict}; S {sT:.2f} AGAINST B1'S 41.51; MAX I {abs(mT[1]['I']):.2f} "
             f"({mT[0]}); P8_pre_post_dis {p8:.4f} {p8v}; GUARD {'PASS' if not gfail else 'FAIL AT ' + ', '.join(gfail)}; "
             f"DV1_r_maths_verbal {dv:.4f} {dvv}; B2 {b2.get('verdict')} (g {b2.get('g', float('nan')):.3f}); SIMON P "
             f"{simon:+.4f} {sv}", "  theta_r: " + ", ".join(f"{k} {v:g}" for k, v in th.items()),
             f"  P1_share B1 {np.mean(pB['P1_share']):.4f} -> THETAR {np.mean(pT['P1_share']):.4f} [N, N]"]
    from targets_files import load as _tl
    band = {e["key"]: e.get("band") for e in _tl()["entries"]}
    for k in terms:
        if k not in dB or k not in dT:
            continue
        b = band.get(k) if k != "SIMON" else [SIMON[1], SIMON[2]]
        lo, hi = float(b[0]), float(b[1])
        ib, it = lo <= dB[k]["mean"] <= hi, lo <= dT[k]["mean"] <= hi
        how = {(False, True): "MOVED INTO", (True, False): "MOVED OUT OF", (True, True): "STAYS IN",
               (False, False): "STAYS OUT OF"}[(ib, it)]
        lines.append(f"  {k} B1 {dB[k]['mean']:.4f} -> THETAR {dT[k]['mean']:.4f} [{lo:g}, {hi:g}]: {how} ITS BAND "
                     f"(I {dB[k]['I']:+.2f} -> {dT[k]['I']:+.2f})")
    for cid in sorted(ka["B1"]["contrasts"]):
        a, b = ka["B1"]["contrasts"][cid], ka["THETAR"]["contrasts"].get(cid, {})
        lines.append(f"  known answer {cid}: B1 {a.get('verdict')} (g {a.get('g', float('nan')):.3f}) -> THETAR "
                     f"{b.get('verdict')} (g {b.get('g', float('nan')):.3f})")
    shB = [r["stats"]["w"]["share_mean"] for r in recs(L, "W412", "B1", WSEEDS)]
    shT = [r["stats"]["w"]["share_mean"] for r in recs(L, "W412", "THETAR", WSEEDS)]
    d = np.asarray(shT) - np.asarray(shB)
    sed = float(d.std(ddof=1) / math.sqrt(len(d)))
    resolve = verdict.startswith("ADOPT") and abs(float(d.mean())) > max(0.001, 2 * sed)
    lines.append(f"  skip share B1 {np.mean(shB):.4f} -> THETAR {np.mean(shT):.4f} (paired {d.mean():+.4f}, SE {sed:.4f}): "
                 f"{'SKIP_BASE RE-SOLVED AT THETA_R (stage S rule)' if resolve else 'SKIP_BASE KEPT'}")
    res = {"verdict": verdict, "clauses": cl, "theta_r": th, "S": sT, "direct": {"B1": dB, "THETAR": dT}, "p8": p8,
           "guard_fail": gfail, "dv1": dv, "b2": b2, "ka": ka, "skip": {"B1": shB, "THETAR": shT, "resolve": resolve}}
    if resolve:
        sres = s_solve(L, None, prefix="THR", base_sets=dict(th), ref_name="B1")
        res["skip_resolve"] = sres
        lines.append(f"  SKIP_BASE at THETA_R: {sres['accepted']['b']:.2f} (share {sres['accepted']['share']:.4f})")
    lines.append("CAVEAT: POST HOC (stage R was written after stage C's result was read); development evidence on spent "
                 "seeds and tuned targets")
    (OUT / "stage-rc.md").write_text("# Stage R confirmation (post hoc)\n\n" + "\n".join(lines) + "\n")
    (OUT / "stage-rc.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    {"s-run": s_run, "s-report": s_report, "j-run": j_run, "j-report": j_report, "c-run": c_run, "c-report": c_report,
     "b-run": b_run, "b-report": b_report, "r-run": r_run, "r-report": r_report, "rc-run": rc_run,
     "rc-report": rc_report}[cmd]()
