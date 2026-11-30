"""
Rows 55 and 188 follow-up under R0633 (the follow-up to R0635, 23 Nov 2026): every rival of the worked-example and
expertise-reversal mechanism rescored on the CURRENT release base, with three new rivals built from the five articles
read for it (diag/SOURCE-CHECKS.md, "Rows 55/188 follow-up"). A PROPOSAL, NOT AN ADOPTION: release_base.py and the
ledger are not changed here; the main session decides. DEVELOPMENT EVIDENCE ON SPENT SEEDS 0-9 (P13 on 0-3; R0155),
the seeds of diag/row188_rivals.py.
This docstring is the read rule. It is committed alone (with SOURCE-CHECKS.md's section and the two scratch variables
under not_data in data/data-sources.json) before any switch below is built and before any run of this script.

WHY AGAIN. R0635 adopted H2-THR's T25_4 (R188_RED 2, R188_KNOWN 1, R188_TAU .25, R188_RED_C 4) from R0633's rival run
(diag/row188_rivals.py, diag/README.md "Rows 55/188 rivals"): LEADING, NOT CLEAR (p .32, P(top) .97), INADEQUATE AT
P4_novice (z -2.45), its TAU and RED_C grids and the threshold, max and mean forms unsourced. Two rivals were not built
(element interactivity, the motivational account). Since then the base gained R0636's sleep form (WD_CLOCK, R401_CS
and their constants), so every cell is run again; no record of row188_rivals.py or R0631 is reused.

THE BASE. release_base.REL + HARNESS, imported, never retyped. REL already carries T25_4, so every cell first resets
the four R188 keys (Z: R188_RED 0, R188_KNOWN 0, R188_TAU 0, R188_RED_C 0) and then sets its own: spec = {**REL, **Z,
**cell}. The cell T25_4 is therefore REL exactly, and it is the reference cell (REF) for the guards and RES.

THE RIVALS (12 families, 33 cells; a family's evidence is the mean of its cells' likelihoods, equal priors):
  Old (row188_rivals.py's nine, same cells, on the new base):
    H0-HALF   H0: the 0.5 halving on every assisted short attempt (the base before R0635).
    H0-L1     L1: R55_WE 1 (halving only where automated).
    H0-NOCOST M0: R188_RED 1, RED_C 0 (no halving, no load). The ablation of every load family.
    H0-M1A    A4, A8, A16: M1 form A (load before capacity), sum.
    H0-M1B    B05, B1, B2: M1 form B (load after capacity), sum.
    H2-THR    T25_1, T25_2, T25_4, T40_1, T40_2, T40_4: threshold ramp clip((frac - TAU) / (1 - TAU)), form B.
    H2-MAX    X1, X2, X4: the largest known fraction over a composite's components, form B.
    H2-MEAN   MN1, MN2, MN4: the mean, form B.
    H3-GAIN   G05, G075, G1: R0193's graded gain cost (RHO .5, .75, 1), no load, halving removed.
  New (switches built after this commit, world.py, default off, byte-identical when off, no draw added or moved):
    H2-EI     EI1, EI2, EI4 (RED_C 1, 2, 4): element interactivity (Chen, Kalyuga & Sweller 2015, ms pp. 16, 20, 23;
              2017 ms p. 17). Form B, sum of clip(frac) (R188_KNOWN 0), and the load multiplied by
              min(1, capacity / EI) ** R188_EI_W, EI = n_un + 0.3 n_auto (the attempt's own unassisted element count, a
              schema counting as one element as Chen et al. count it). R188_EI_W 1 in every cell. An attempt that fits
              in working memory (about 3 elements, "low") carries the full load; one far above it (about 20, "high")
              carries little, where the worked-example benefit holds. The power and the model's element count are
              judgement; the anchors are the paper's. Ablation: R188_EI_W 0 (weight 1 exactly) is H0-M1B's cell.
    H4-MOT    MOT05, MOT1, MOT2 (R188_MOT_C .5, 1, 2): the motivational account (Rey & Buchwald 2011 pp. 35-36, from
              Paas et al. 2005 and Schnotz et al. 2009; Kalyuga 2007 p. 513). On an assisted attempt the learner's
              effort tau is shifted by R188_MOT_C x (R188_MOT_M - kbar), kbar the mean of clip(theta / L) over the
              item's components, R188_MOT_M .5: guidance for what one knows lowers effort, for what one does not raises
              it. No load, and the 0.5 halving removed (as R188_RED and R188_GAIN do). The grid and the midpoint are
              judgement. Rey & Buchwald measured no motivation interaction (F(1, 100) .04, partial eta^2 < .01, power
              .97; p. 44): source evidence against the rival, disclosed and not entered as a prior (the model has no
              readout of the QCM). Ablation: R188_MOT_C 0 is M0.
    H2-KS     KS8, KS16, KS32 (RED_C 8, 16, 32): a known step counts once it can be executed (Kalyuga & Sweller 2004
              pp. 560-565: the rapid test credits each executable step; the adaptive rule drops each step's guidance as
              it becomes executable). Form B with R188_KNOWN 4: known_c = 1 / (1 + exp(-KN_K (frac - auto_at(
              ROLE_AUTO_KNOW)))), the model's own known state (KN_K 12, centre .75), summed over components. No
              threshold grid; the RED_C grid is judgement (the known state is near 0 below frac .55, so the grid is
              set so that P4's top third, frac about .40-.55, is charged on the scale T25_4 charged it).
  Disclosed with every string: the RED_C anchor from Rey & Buchwald 2011 Table 1 (p. 43): 1.46 elements [-0.13, 3.04]
  for a fully redundant known component (derived; diag/SOURCE-CHECKS.md). RED_C 4 is above its upper end (S9).

THE SWITCHES (world.py, after this commit; registered in constants.yaml as structural or judgement, unsourced):
  R188_KNOWN 4 (as above). R188_EI (int, default 0), R188_EI_W (float, default 1.0): read only when R188_RED is on.
  R188_MOT (int, default 0), R188_MOT_C (float, default 0.0), R188_MOT_M (float, default 0.5).

READOUTS (row188_rivals.py's, without DOSE): KB6 = Readout.ka(400, specs {"B6": the battery's B6}, ka-b6-n400) for B6
on its 7-day design; SRC = B6SRC (N 400, same session); SA1 = row 267's carry readout (N 1000; SA1rel at SA_C 0 for
the main set, SA1 at SA_C 6 for S4); P4 = row188_redundancy_load.p4_readout (N 1500); KA = the full battery (N 400);
TGT = the 33 targets (N 1500). Row 245's patch (diag/row188_row245_split_cost.patch) no longer applies to world.py; it is
rebased with the build onto the build commit as diag/row188_followup_split_cost.patch (same hunks, offsets only),
applied to the clone's edit/ tree (SA1 needs SA_C).
  Per cell: KB6, SRC, SA1, P4 on seeds 0-9; KA on seed 0. REF: KA on seeds 0-9, TGT on 0-3.
  TGT on seed 0 for one cell per family (H0, L1, M0, A8, B1, T25_4, X2, MN2, G075, EI2, MOT1, KS16).
  GUARDS: B1, B2, B3, B7, B8 and P13 run no assisted attempt. A cell whose KA seed-0 per-design summaries of B1,
    B2SRC_M, B2SRC_S, B7 and B8 equal REF's to 1e-12 takes REF's values on seeds 0-9; otherwise its KA runs on every
    seed and its own values are used. A family whose representative's TGT seed-0 digest equals REF's takes REF's P13
    for all its cells; otherwise TGT runs on seeds 0-3 for each of its cells.
  DOSE (M3) is not run: it entered no verdict in R0633's run (S3 only), and dropping it saves about 13% of the run.

DETECTION FLOOR (nothing is read unless all pass: "ROW 55/188 FOLLOW-UP: FLOOR FAIL: NOT READ (<which>)"; fixed only by
a dated amendment committed before results are read):
  N0a IDENTICAL WHEN OFF, ACROSS THE BUILD: a second lab frozen at the build commit's parent (no build, no patch) runs
      REL; the build lab (build and rebased patch) runs "off" (REL with R188_EI 0, R188_EI_W 3, R188_MOT 0, R188_MOT_C
      2, R188_MOT_M .9). Seed 0, by digest: KA, SRC, KB6, P4, TGT equal.
  N0b OFF EQUALS REL ON THE BUILD LAB: SA1 seed 0 of "off" equals REF's by digest (SA1 cannot run without the patch).
  N3  STRUCTURE (seed 0, by digest): KA of X1 = B1, X2 = B2, MN1 = B1, MN2 = B2; KA and P4 of T00_2 (TAU 0, RED_C 2) =
      B2; KA, SRC and P4 of G0 (GAIN, RHO 0) = M0; KA and P4 of EIab (EI on, EI_W 0, RED_C 2) = B2; KA, SRC and P4 of
      MOT0 (MOT on, MOT_C 0) = M0.
  N2  EVERY NEW CELL TAKES: P4 and KB6 seed-0 digests differ from M0's for each EI, MOT and KS cell.
  KB6 CONSISTENCY: for every cell, KB6 seed-0 B6 contrasts (t1, t3-t1) equal its KA seed-0 ones (to 1e-9).
  FP  THE SCORING FINDS A PLANTED WINNER: rival_score.selftest passes; on the real targets (POOLED, main set) a planted
      family (published values plus REF's per-seed noise) added to the twelve has the top posterior, >= .5, P(top) >= .8.
  RV  A PLANTED RIVAL IS RECOVERED: for each new family F (H2-EI at EI2, H4-MOT at MOT1, H2-KS at KS16), targets set to
      that cell's per-target seed means with the POOLED sigmas; F's point posterior must be within .05 of the highest
      (a tie names the family F cannot be told from, reported).
  RES REF's 3 x seed SE of g at most .15 for B6_novice and B6SRC_novice; REF's P4_expert seed SE at most .03.

THE SCORE (diag/rival_score.py, unchanged): equal priors (1/12), paired bootstrap over seeds (2000 replicates, rng seed
0), CLEAR = point posterior >= .5 and P(top) >= .8, ADEQUATE = no |z| > 2 at the top family's best cell.
  MAIN TARGET SET (the verdict is read on it, under POOLED), as row188_rivals.py: B6_novice, B6_reversal (7-day; Target
    (.789, sqrt(.42^2 + .50^2)), (-1.726, sqrt(.594^2 + .75^2))); B6SRC_novice, B6SRC_reversal (same targets; counted
    twice, disclosed); P4_novice, P4_expert (by reading); B1, B2, B3 (known_answers.PUBLISHED); B7, B8 (Target(REF's
    mean, 1.0), identical in every cell, cancel); P13 (band [.05, .35] as +-2 sigma); SA1 (SA1rel against (.46, .24)).
  READINGS of P4 (row188_rivals.READINGS): POOLED (the verdict), AGE, MEASURED, ONAGE-REP.
  SENSITIVITIES (reported, not the verdict; POOLED): S1 drop B6SRC; S2 drop B6 (7-day); S4 SA1 at SA_C 6; S5 drop P4;
    S6 drop B6 and B6SRC; S7 B6SRC against Kalyuga & Sweller 2004 Exp 3 (novices +2.294, SE .562; reversal -2.980, SE
    .720; derived, with the battery's widenings .50 and .75); S8 B6SRC against Chen et al. 2015 (Year 4 +.65, SE .357;
    reversal -1.435, SE .497, derived; no widening: on age, same session); S9 every load family's grid restricted to
    RED_C <= 3.04 (Rey & Buchwald's anchor): H0-M1A and H2-KS have no cell there and are dropped; H2-THR keeps T25_1,
    T25_2, T40_1, T40_2; H2-MAX X1, X2; H2-MEAN MN1, MN2; H2-EI EI1, EI2; the rest unchanged.

THE VERDICTS (strings fixed here; p = point posterior, [lo, hi] = bootstrap 2.5-97.5%, q = P(top)):
  "ROW 55/188 FOLLOW-UP (POOLED): PROPOSED DEFAULT <family> AT <best cell> (p <p> [<lo>, <hi>], P(top) <q>; <CLEAR |
    LEADING, NOT CLEAR>; <ADEQUATE | INADEQUATE AT <targets with |z| > 2 at its best cell>>); <SAME AS R0635 (H2-THR
    AT T25_4) | SAME FAMILY AS R0635, BEST CELL <cell> NOT T25_4 | DIFFERS FROM R0635 (H2-THR AT T25_4)>; RUNNER-UP
    <family> (p ...); DRIVEN BY <the three targets with the largest |log L difference| between the two families' best
    cells, signed: + favours the default>; RIVALS: <every other family: p [lo, hi]>".
  "NEW RIVALS: H2-EI (p ... , best <cell>, misses <targets | none>); H4-MOT (...); H2-KS (...)".
  "H1 (P4 READINGS): UNDER AGE: top <family> (p ...); UNDER MEASURED: top ...; UNDER ONAGE-REP: top ...; THE PROPOSAL
    <HOLDS | CHANGES> ACROSS READINGS" (HOLDS: the same top family under all three).
  "SENSITIVITIES: THE PROPOSAL HOLDS IN <list | none>; CHANGES IN <S: family (p), ... | none>".
CAVEAT on every string: development evidence on spent seeds 0-9 (targets 0-3); the RED_C, TAU, RHO and MOT_C grids,
MOT_M, the EI power and the KS scale are judgement; H2-KS's and H2-EI's forms are read from their sources but mapped
onto the model's own constructs (the known state; n_un + 0.3 n_auto); B6's sizes are adult apprentices tested in the
same session (Kalyuga et al. 2001), read at ages 8-11; B6 and B6SRC are scored against one published estimate (counted
twice); S7 and S8 are derived from printed values; MEASURED is derived from Tetzlaff 2025 Table 3; Rey & Buchwald's
null on motivation is not scored; P4's bands are patterns.BANDS as they stand (R0335).

PRIORS (written before any run). On the new base T25_4 is the base, so H2-THR starts where R0635 left it; the sleep
form changes the 7-day checks, so B6's 7-day numbers may move for every family alike. H2-EI: capacity / EI is about
.75 for P4's top third and about .45 for its bottom third, so it charges novices relatively less than the sum does (a
ratio about 3.9 against 2.2): P4_novice may come into band at RED_C 2-4 while P4_expert stays in; a candidate to lead.
H4-MOT: an effort shift of about .25 at MOT_C 1 moves gains by a few per cent; likely too weak for P4_expert at .5-1,
possibly enough at 2; it also lowers novices' assisted effort only when kbar > .5, so P4_novice keeps a benefit; middle
of the field. H2-KS: the known state separates P4's thirds sharply (about .005 against .05), so P4_novice keeps its
benefit, but B6's top third (frac about .3) is barely charged, so B6's reversal weakens; P4_expert needs RED_C 16-32.
Default proposed: H2-THR or H2-EI, LEADING, NOT CLEAR; INADEQUATE at a P4 part or at B6_reversal.

PLACEMENT (docs/notes/RENTED-COMPUTE-LESSONS.md s11; this container: 4 cores, 15 GB, no cgroup memory limit found at
/sys/fs/cgroup/memory.max; measured times per job under 4 workers from diag/out/row188-rivals/records/ (the "seconds"
field, medians): KB6 38 s, SRC 37 s, SA1 60 s, P4 137 s, KA 49 s, TGT 379 s; peak about 1 GB a worker (R0631's
placement); the sleep form may add time, not measured):
  33 cells x (KB6, SRC, SA1, P4) x 10 seeds = 1320 jobs, about 25 worker-hours; KA seed 0 x 33 and REF's KA 1-9, about
  0.6; TGT for 12 representatives plus REF's 1-3, about 1.6; floor (about 30 seed-0 jobs), about 0.8. About 28
  worker-hours: R188F_WORKERS (default 4) at nice 15, about 7 hours wall, peak about 4 GB. Local (no GPU work; no
  rented machine). Launched detached with a tracked watcher restarted at its 2-hour limit until done; resumable
  (clone_lab keeps every finished record).

AMENDMENT 1 (23 Nov 2026, 08:10 UTC, after the first jobs and before any result was read; only floor digests of
KA, SRC, KB6 and P4 for "off" against the pre-build lab had been compared, all equal). Plumbing only: row 267's SA1
readout (row267_session_carry.readout_carry) asserts the release base on every REL key (release_base.assert_module),
and REL now carries the four R188 keys, so every cell but T25_4 and "off" failed it before running. SA1 now runs
through readout_sa1 below, which passes the cell's settings to that readout as OVERRIDE (applied when world.py is
imported) instead of "set", and asserts after the readout that every setting took. The SA1 readout's name becomes
carry-SA1-cells. The lab is refrozen at this commit with this script, rival_score.py and row188_rivals.py among its
files (the job imports this module); the 70 records made before (7 of them SA1) are deleted, not reused. Nothing
else changes: cells, seeds, targets, floor, sensitivities and verdict strings stand.

AMENDMENT 2 (23 Nov 2026, about 12:45 UTC, after the run's floor and before any result was read: the report printed
only the floor line, "ROW 55/188 FOLLOW-UP: FLOOR FAIL: NOT READ (RES)", and floor.json; no score, table or verdict
was computed, since the read runs only on FLOOR PASS). Every floor check passed except RES's P4 part: REF's P4_expert
seed SE is .0358 on seeds 0-9 against the registered .03 (B6_novice 3 SE .071 and B6SRC_novice .052 pass). The
threshold stands; the resolution is raised instead. P4 runs on ten further spent seeds, 10, 11 and 13-20 (12 is not
spent), for every cell, and every P4 value (the P4 targets, RES, FP, RV and the tables) is read on those twenty seeds;
everything else stays on seeds 0-9 (P13 on 0-3). rival_score's bootstrap draws one index vector per seed count, so the
P4 targets are resampled on their own twenty-seed vector, paired across cells. Expected SE about .025 (.0358 /
sqrt 2). Cost about 2 hours. Nothing else changes.

Reads no corpus and nothing under research/. Scratch: R188F_SCRATCH (the two labs; deleted after the report). Workers:
R188F_WORKERS (default 4). Kept: diag/out/row188-followup/ (result.json, floor.json, records/ and records-pre/).

    R188F_SCRATCH=<dir> python3 diag/row188_followup.py run       # resumable
    R188F_SCRATCH=<dir> python3 diag/row188_followup.py report
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
WM = HERE.parent
sys.path.insert(0, str(WM))
sys.path.insert(0, str(HERE))
from release_base import REL, HARNESS  # noqa: E402
import rival_score as RS  # noqa: E402
import row188_redundancy_load as R188  # noqa: E402
import row188_rivals as R188R  # noqa: E402

OUT = HERE / "out" / "row188-followup"
PATCH = HERE / "row188_followup_split_cost.patch"
WMREL = "studies/simulation/whole-model"
SEEDS = tuple(range(10))
P4SEEDS = SEEDS + (10, 11, 13, 14, 15, 16, 17, 18, 19, 20)  # amendment 2
TSEEDS = (0, 1, 2, 3)
Z = {"R188_RED": 0, "R188_KNOWN": 0, "R188_TAU": 0.0, "R188_RED_C": 0.0}
CELLS = {"H0": {}, "L1": {"R55_WE": 1}, "M0": {"R188_RED": 1}}
CELLS.update({f"A{c}": {"R188_RED": 1, "R188_RED_C": float(c)} for c in (4, 8, 16)})
CELLS.update({nm: {"R188_RED": 2, "R188_RED_C": c} for nm, c in (("B05", 0.5), ("B1", 1.0), ("B2", 2.0))})
for _tau, _tg in ((0.25, "T25"), (0.40, "T40")):
    for _c in (1, 2, 4):
        CELLS[f"{_tg}_{_c}"] = {"R188_RED": 2, "R188_KNOWN": 1, "R188_TAU": _tau, "R188_RED_C": float(_c)}
for _c in (1, 2, 4):
    CELLS[f"X{_c}"] = {"R188_RED": 2, "R188_KNOWN": 2, "R188_RED_C": float(_c)}
for _c in (1, 2, 4):
    CELLS[f"MN{_c}"] = {"R188_RED": 2, "R188_KNOWN": 3, "R188_RED_C": float(_c)}
for _rho, _nm in ((0.5, "G05"), (0.75, "G075"), (1.0, "G1")):
    CELLS[_nm] = {"R188_GAIN": 1, "R188_RHO": _rho}
for _c in (1, 2, 4):
    CELLS[f"EI{_c}"] = {"R188_RED": 2, "R188_EI": 1, "R188_EI_W": 1.0, "R188_RED_C": float(_c)}
for _c, _nm in ((0.5, "MOT05"), (1.0, "MOT1"), (2.0, "MOT2")):
    CELLS[_nm] = {"R188_MOT": 1, "R188_MOT_C": _c, "R188_MOT_M": 0.5}
for _c in (8, 16, 32):
    CELLS[f"KS{_c}"] = {"R188_RED": 2, "R188_KNOWN": 4, "R188_RED_C": float(_c)}
FLOOR = {"off": {"R188_EI": 0, "R188_EI_W": 3.0, "R188_MOT": 0, "R188_MOT_C": 2.0, "R188_MOT_M": 0.9},  # on REL as is
         "T00_2": {**Z, "R188_RED": 2, "R188_KNOWN": 1, "R188_TAU": 0.0, "R188_RED_C": 2.0},
         "G0": {**Z, "R188_GAIN": 1, "R188_RHO": 0.0},
         "EIab": {**Z, "R188_RED": 2, "R188_EI": 1, "R188_EI_W": 0.0, "R188_RED_C": 2.0},
         "MOT0": {**Z, "R188_MOT": 1, "R188_MOT_C": 0.0, "R188_MOT_M": 0.5}}
FAMILIES = {"H0-HALF": ["H0"], "H0-L1": ["L1"], "H0-NOCOST": ["M0"], "H0-M1A": ["A4", "A8", "A16"],
            "H0-M1B": ["B05", "B1", "B2"], "H2-THR": ["T25_1", "T25_2", "T25_4", "T40_1", "T40_2", "T40_4"],
            "H2-MAX": ["X1", "X2", "X4"], "H2-MEAN": ["MN1", "MN2", "MN4"], "H3-GAIN": ["G05", "G075", "G1"],
            "H2-EI": ["EI1", "EI2", "EI4"], "H4-MOT": ["MOT05", "MOT1", "MOT2"], "H2-KS": ["KS8", "KS16", "KS32"]}
assert sorted(c for v in FAMILIES.values() for c in v) == sorted(CELLS)
NEWFAM = {"H2-EI": "EI2", "H4-MOT": "MOT1", "H2-KS": "KS16"}
REP = {"H0-HALF": "H0", "H0-L1": "L1", "H0-NOCOST": "M0", "H0-M1A": "A8", "H0-M1B": "B1", "H2-THR": "T25_4",
       "H2-MAX": "X2", "H2-MEAN": "MN2", "H3-GAIN": "G075", "H2-EI": "EI2", "H4-MOT": "MOT1", "H2-KS": "KS16"}
REF = "T25_4"
RED_C_ANCHOR_HI = 3.04
S9_FAMILIES = {f: [c for c in cs if CELLS[c].get("R188_RED_C", 0.0) <= RED_C_ANCHOR_HI or not CELLS[c].get("R188_RED")]
               for f, cs in FAMILIES.items()}
S9_FAMILIES = {f: cs for f, cs in S9_FAMILIES.items() if cs}
GUARD_DESIGNS = R188R.GUARD_DESIGNS
READINGS = R188R.READINGS
RES_B6, RES_P4 = 0.15, 0.03
CAVEAT = ("development evidence on spent seeds 0-9 (targets 0-3); the RED_C, TAU, RHO and MOT_C grids, MOT_M, the EI "
          "power and the KS scale are judgement; H2-KS's and H2-EI's forms are read from their sources but mapped onto "
          "the model's own constructs (the known state; n_un + 0.3 n_auto); B6's sizes are adult apprentices tested in "
          "the same session (Kalyuga et al. 2001), read at ages 8-11; B6 and B6SRC are scored against one published "
          "estimate (counted twice); S7 and S8 are derived from printed values; MEASURED is derived from Tetzlaff 2025 "
          "Table 3; Rey & Buchwald's null on motivation is not scored; P4's bands are patterns.BANDS as they stand "
          "(R0335)")
MAIN = R188R.MAIN
SENS = {"S1_drop_B6SRC": [t for t in MAIN if not t.startswith("B6SRC")],
        "S2_drop_B6_7day": [t for t in MAIN if t not in ("B6_novice", "B6_reversal")],
        "S4_SA1_at_SA_C_6": [("SA1_6" if t == "SA1" else t) for t in MAIN],
        "S5_drop_P4": [t for t in MAIN if not t.startswith("P4")],
        "S6_drop_B6_B6SRC": [t for t in MAIN if not t.startswith("B6")],
        "S7_B6SRC_KS2004": list(MAIN), "S8_B6SRC_Chen2015": list(MAIN), "S9_RED_C_le_anchor": list(MAIN)}
ALT_B6SRC = {"S7_B6SRC_KS2004": {"B6SRC_novice": RS.Target(2.294, math.sqrt(0.562 ** 2 + 0.50 ** 2),
                                                           "Kalyuga & Sweller 2004 Exp 3 p. 563, derived d; widening .50"),
                                 "B6SRC_reversal": RS.Target(-2.980, math.sqrt(0.720 ** 2 + 0.75 ** 2),
                                                             "Kalyuga & Sweller 2004 Exp 3, derived; widening .75")},
             "S8_B6SRC_Chen2015": {"B6SRC_novice": RS.Target(0.65, 0.357, "Chen et al. 2015 Exp 1 ms p. 20, d .65"),
                                   "B6SRC_reversal": RS.Target(-1.435, 0.497,
                                                               "Chen et al. 2015 Exp 2 minus Exp 1, derived")}}


def _CL():
    return R188._lab_mod()


def _KA():
    return R188._ka()


def readouts():
    CL, KA = _CL(), _KA()
    r = R188.readouts()
    r["KB6"] = CL.Readout.ka(400, specs={"B6": KA.SPECS["B6"]}, name="ka-b6-n400")
    r["SA1"] = CL.Readout.custom("row188_followup:readout_sa1", {"design": "SA1", "n": 1000, "lever": "none",
                                                                 "plant": None}, name="carry-SA1-cells")
    return r


def readout_sa1(root, spec, seed, params):
    """Amendment 1: row 267's SA1 readout for a cell that resets keys REL carries. Its settings go in as OVERRIDE
    (world.apply_overrides at import) rather than "set", which that readout checks against REL; every one is asserted
    after the readout. Runs in the clone's job process (the clone's copies of both scripts)."""
    import row267_session_carry as R267
    sp = {k: v for k, v in spec.items() if k != "set"}
    sp["override"] = list(spec.get("override", [])) + [f"{k}={int(v) if isinstance(v, bool) else v}"
                                                       for k, v in spec.get("set", {}).items()]
    out = R267.readout_carry(root, sp, seed, params)
    import world as W
    for k, v in spec.get("set", {}).items():
        assert getattr(W, k) == type(getattr(W, k))(v), f"{k} did not take"
    return out


def _git(*a):
    return subprocess.check_output(["git", *a], cwd=WM, text=True).strip()


def build_commit():
    """The lab's commit (amendment 1: the commit that last changed this script) and the parent of the commit that
    built the switches (the first to name R188_MOT_C in world.py)."""
    c = _git("log", "--reverse", "--format=%H", "-S", "R188_MOT_C", "--", "world.py").split()[0]
    return _git("log", "-n1", "--format=%H", "--", "diag/row188_followup.py"), _git("rev-parse", c + "^")


def _extra():
    return [f"{WMREL}/diag/row188_redundancy_load.py", f"{WMREL}/diag/row267_session_carry.py",
            f"{WMREL}/diag/row245_split_attention.py", f"{WMREL}/diag/row266_fact_growth.py", f"{WMREL}/release_base.py",
            f"{WMREL}/diag/rival_score.py", f"{WMREL}/diag/row188_rivals.py", f"{WMREL}/diag/row188_followup.py"]


def spec_of(nm):
    if nm in CELLS:
        return {**REL, **Z, **CELLS[nm]}
    return {**REL, **FLOOR[nm]}


def labs():
    CL = _CL()
    scr = os.environ.get("R188F_SCRATCH")
    assert scr, "set R188F_SCRATCH"
    bc, pre = build_commit()
    lab = CL.Lab(Path(scr) / "lab", keep=OUT / "records")
    if not lab.meta_path.exists():
        lab.freeze(commit=bc, extra_files=_extra())
        lab.apply_patch(PATCH, label="row 245 rebased onto the build: SA_C, SA_RIV_C, PRESENTATION_SPLIT_EXT (off)")
    for nm in list(CELLS) + list(FLOOR):
        lab.add_spec(nm, {"set": spec_of(nm), "harness": dict(HARNESS)})
        lab.add_spec("T" + nm, {"set": spec_of(nm)})
    plab = CL.Lab(Path(scr) / "lab-pre", keep=OUT / "records-pre")
    if not plab.meta_path.exists():
        plab.freeze(commit=pre, extra_files=_extra())
    plab.add_spec("rel", {"set": dict(REL), "harness": dict(HARNESS)})
    plab.add_spec("Trel", {"set": dict(REL)})
    return lab, plab


def _sn(kind, name):
    return ("T" + name) if kind in ("TGT", "P4") else name


def J(lab, kind, name, seeds):
    pp = [lab.dir / "edit" / WMREL / "diag"] if kind in ("SA1", "P4") else []
    return [lab.job(readouts()[kind], "edit", _sn(kind, name), s, pythonpath=pp) for s in seeds]


def recs(lab, kind, name, seeds):
    x = lab.load(readouts()[kind], "edit", _sn(kind, name), seeds, strict=True)
    assert [y["seed"] for y in x] == list(seeds), f"missing {kind} {name}: {[y['seed'] for y in x]}"
    return x


def _workers():
    return min(4, int(os.environ.get("R188F_WORKERS", "4")))


def floor_jobs(lab, plab):
    pjobs, jobs = [], []
    for k in ("KA", "SRC", "KB6", "P4", "TGT"):
        pjobs += J(plab, k, "rel", (0,))
        jobs += J(lab, k, "off", (0,))
    jobs += J(lab, "SA1", "off", (0,))
    jobs += J(lab, "KA", "T00_2", (0,)) + J(lab, "P4", "T00_2", (0,))
    for nm in ("G0", "MOT0"):
        jobs += J(lab, "KA", nm, (0,)) + J(lab, "SRC", nm, (0,)) + J(lab, "P4", nm, (0,))
    jobs += J(lab, "KA", "EIab", (0,)) + J(lab, "P4", "EIab", (0,))
    return pjobs, jobs


def run():
    lab, plab = labs()
    pjobs, jobs = floor_jobs(lab, plab)
    r = plab.run(pjobs, workers=_workers(), nice=15)
    print(r, flush=True)
    assert not r["failed"], r["failed"]
    order = [REF] + [c for f in ("H2-EI", "H4-MOT", "H2-KS") for c in FAMILIES[f]] + \
        [c for c in CELLS if c not in (REF, "EI1", "EI2", "EI4", "MOT05", "MOT1", "MOT2", "KS8", "KS16", "KS32")]
    jobs += J(lab, "KA", REF, SEEDS) + J(lab, "TGT", REF, TSEEDS)
    for nm in order:
        if nm != REF:
            jobs += J(lab, "KA", nm, (0,))
        if nm in REP.values() and nm != REF:
            jobs += J(lab, "TGT", nm, (0,))
        for kind in ("KB6", "SRC", "SA1"):
            jobs += J(lab, kind, nm, SEEDS)
        jobs += J(lab, "P4", nm, SEEDS)
    for nm in order:  # amendment 2: P4's further seeds, after every registered job
        jobs += J(lab, "P4", nm, P4SEEDS[len(SEEDS):])
    r = lab.run(jobs, workers=_workers(), nice=15)
    print(r, flush=True)
    assert not r["failed"], r["failed"]
    more = []
    for nm in CELLS:
        if nm != REF and not ka_guard_equal(lab, nm):
            more += J(lab, "KA", nm, SEEDS)
    for f, rep in REP.items():
        if rep != REF and not tgt_equal(lab, rep):
            for nm in FAMILIES[f]:
                more += J(lab, "TGT", nm, TSEEDS)
    if more:
        r = lab.run(more, workers=_workers(), nice=15)
        assert not r["failed"], r["failed"]
    return report()


# ------------------------------------------------------------------------------------------------ values
def ka_guard_equal(lab, nm):
    a, b = recs(lab, "KA", nm, (0,))[0], recs(lab, "KA", REF, (0,))[0]
    return R188._r55()._max_diff(a["stats"]["summary"], b["stats"]["summary"], GUARD_DESIGNS) <= 1e-12


def tgt_equal(lab, nm):
    return recs(lab, "TGT", nm, (0,))[0]["digest"] == recs(lab, "TGT", REF, (0,))[0]["digest"]


def _g(rs, c):
    return [x["g"] for x in R188._r55().per_seed_contrast(rs, *c)]


def _B6(design, key, grp):
    return (design, "worked", "problem_solving", key, grp)


def values_of(lab, nm, fam_of):
    S, R55 = R188._r267s(), R188._r55()
    v = {}
    b6 = recs(lab, "KB6", nm, SEEDS)
    ka = recs(lab, "KA", REF, SEEDS) if (nm == REF or ka_guard_equal(lab, nm)) else recs(lab, "KA", nm, SEEDS)
    v["B6_novice"], v["B6_reversal"] = _g(b6, _B6("B6", "delayed_7", "t1")), _g(b6, _B6("B6", "delayed_7", "t3-t1"))
    v["B6_t3"] = _g(b6, _B6("B6", "delayed_7", "t3"))
    for c in ("B1", "B2", "B3", "B7", "B8"):
        v[c] = _g(ka, R55.KA_READ[c][1:])
    src = recs(lab, "SRC", nm, SEEDS)
    v["B6SRC_novice"], v["B6SRC_reversal"] = (_g(src, _B6("B6SRC", "immediate", "t1")),
                                              _g(src, _B6("B6SRC", "immediate", "t3-t1")))
    v["B6SRC_t3"] = _g(src, _B6("B6SRC", "immediate", "t3"))
    sa = S.sa_rows(recs(lab, "SA1", nm, SEEDS))
    v["SA1"], v["SA1_6"] = [r["SA1rel"]["g"] for r in sa], [r["SA1"]["g"] for r in sa]
    p4 = recs(lab, "P4", nm, P4SEEDS)
    v["P4_novice"], v["P4_expert"] = [r["stats"]["P4_novice"] for r in p4], [r["stats"]["P4_expert"] for r in p4]
    rep = REP[fam_of[nm]]
    tg = recs(lab, "TGT", REF, TSEEDS) if (rep == REF or tgt_equal(lab, rep)) else recs(lab, "TGT", nm, TSEEDS)
    v["P13"] = S.p13_rows(tg)
    return v


def targets(reading, b7b8, alt=None):
    KA = _KA()
    T = {}
    for c in ("B6_novice", "B6_reversal"):
        g0, sp, wd = KA.PUBLISHED[c][:3]
        T[c] = T[c.replace("B6", "B6SRC")] = RS.Target(g0, math.sqrt(sp ** 2 + wd ** 2), f"known_answers.PUBLISHED {c}")
    for c in ("B1", "B2", "B3"):
        g0, sp, wd = KA.PUBLISHED[c][:3]
        T[c] = RS.Target(g0, math.sqrt(sp ** 2 + wd ** 2), f"known_answers.PUBLISHED {c}")
    for c in ("B7", "B8"):
        T[c] = RS.Target(b7b8[c], 1.0, "sign-only guard, identical in every cell (asserted): cancels")
    T.update(READINGS[reading])
    T["P13"] = RS.band_target(0.05, 0.35, "P13 band [.05, .35], +-2 sigma")
    T["SA1"] = T["SA1_6"] = RS.Target(0.46, 0.24, "Mwangi & Sweller 1998 pooled g .46, SE .24 (R0627)")
    if alt:
        T.update(alt)
    return T


# ------------------------------------------------------------------------------------------------ floor
def _d(lab, kind, nm):
    return recs(lab, kind, nm, (0,))[0]["digest"]


def _mean(x):
    return sum(x) / len(x)


def floor(lab, plab, V, b7b8):
    CL = _CL()
    res, ok = {}, {}
    n0 = {k: _d(plab, k, "rel") == _d(lab, k, "off") for k in ("KA", "SRC", "KB6", "P4", "TGT")}
    res["N0a"], ok["N0a"] = n0, all(n0.values())
    res["N0b"] = {"SA1": _d(lab, "SA1", "off") == _d(lab, "SA1", REF)}
    ok["N0b"] = all(res["N0b"].values())
    n3 = {"KA X1=B1": _d(lab, "KA", "X1") == _d(lab, "KA", "B1"), "KA X2=B2": _d(lab, "KA", "X2") == _d(lab, "KA", "B2"),
          "KA MN1=B1": _d(lab, "KA", "MN1") == _d(lab, "KA", "B1"),
          "KA MN2=B2": _d(lab, "KA", "MN2") == _d(lab, "KA", "B2"),
          **{f"{k} T00_2=B2": _d(lab, k, "T00_2") == _d(lab, k, "B2") for k in ("KA", "P4")},
          **{f"{k} G0=M0": _d(lab, k, "G0") == _d(lab, k, "M0") for k in ("KA", "SRC", "P4")},
          **{f"{k} EIab=B2": _d(lab, k, "EIab") == _d(lab, k, "B2") for k in ("KA", "P4")},
          **{f"{k} MOT0=M0": _d(lab, k, "MOT0") == _d(lab, k, "M0") for k in ("KA", "SRC", "P4")}}
    res["N3"], ok["N3"] = n3, all(n3.values())
    n2 = {nm: {k: _d(lab, k, nm) != _d(lab, k, "M0") for k in ("P4", "KB6")}
          for f in NEWFAM for nm in FAMILIES[f]}
    res["N2"], ok["N2"] = n2, all(all(x.values()) for x in n2.values())
    kb = {}
    for nm in CELLS:
        a, b = recs(lab, "KB6", nm, (0,)), recs(lab, "KA", nm, (0,))
        kb[nm] = all(abs(x - y) <= 1e-9 for c in ("t1", "t3-t1")
                     for x, y in zip(_g(a, _B6("B6", "delayed_7", c)), _g(b, _B6("B6", "delayed_7", c))))
    res["KB6_consistency"], ok["KB6_consistency"] = kb, all(kb.values())
    st = RS.selftest()
    T = targets("POOLED", b7b8)
    T = {t: T[t] for t in MAIN}
    vals = {c: {t: V[c][t] for t in MAIN} for c in V}
    pv = dict(vals, **RS.plant_family(vals, T, REF))
    r = RS.score(dict(FAMILIES, PLANT=["PLANT"]), pv, T, n_boot=500, seed=0)
    fp = {"selftest": st, "plant_top": r["top"], "plant_posterior": r["families"]["PLANT"]["posterior"],
          "plant_p_top": r["families"]["PLANT"]["p_top"]}
    fp["pass"] = bool(st["pass"] and r["top"] == "PLANT" and fp["plant_posterior"] >= .5 and fp["plant_p_top"] >= .8)
    res["FP"], ok["FP"] = fp, fp["pass"]
    rv = {}
    for f, cell in NEWFAM.items():
        Tp = {t: RS.Target(_mean(V[cell][t]), T[t].sigma, f"planted: {cell}'s seed mean") for t in MAIN}
        rr = RS.score(FAMILIES, vals, Tp, n_boot=200, seed=0)
        post = {g: rr["families"][g]["posterior"] for g in FAMILIES}
        best = max(post.values())
        ties = sorted(g for g in FAMILIES if g != f and post[g] >= best - .05 and post[f] >= best - .05)
        rv[f] = {"cell": cell, "posterior": post[f], "top": rr["top"], "top_posterior": best, "ties": ties,
                 "pass": post[f] >= best - .05}
    res["RV"], ok["RV"] = rv, all(x["pass"] for x in rv.values())
    rs = {k: 3 * CL.paired_sign(V[REF][k])["se"] for k in ("B6_novice", "B6SRC_novice")}
    rs["P4_expert_se"] = CL.paired_sign(V[REF]["P4_expert"])["se"]
    res["RES"] = rs
    ok["RES"] = all(rs[k] <= RES_B6 for k in ("B6_novice", "B6SRC_novice")) and rs["P4_expert_se"] <= RES_P4
    res["ok"] = ok
    res["verdict"] = "FLOOR PASS" if all(ok.values()) else \
        "ROW 55/188 FOLLOW-UP: FLOOR FAIL: NOT READ (" + ", ".join(k for k, v in ok.items() if not v) + ")"
    return res


# ------------------------------------------------------------------------------------------------ the read
def _p(x):
    return f"{x:.2f}"


def _fam_txt(r, f):
    q = r["families"][f]
    return f"{f} (p {_p(q['posterior'])} [{_p(q['boot_2.5'])}, {_p(q['boot_97.5'])}], P(top) {_p(q['p_top'])})"


def scored(V, tset, reading, b7b8, n_boot=2000, alt=None, families=None):
    T = targets(reading, b7b8, alt)
    T = {t: T[t] for t in tset}
    fams = families or FAMILIES
    cells = {c for cs in fams.values() for c in cs}
    vals = {c: {t: V[c][t] for t in tset} for c in V if c in cells}
    return RS.score(fams, vals, T, n_boot=n_boot, seed=0)


def verdict_main(r):
    f1, f2 = r["top"], r["runner_up"]
    q = r["families"][f1]
    c1 = q["best_cell"]
    adequacy = "ADEQUATE" if r["adequate"] else "INADEQUATE AT " + ", ".join(q["best_cell_misses"])
    if f1 == "H2-THR" and c1 == "T25_4":
        rel = "SAME AS R0635 (H2-THR AT T25_4)"
    elif f1 == "H2-THR":
        rel = f"SAME FAMILY AS R0635, BEST CELL {c1} NOT T25_4"
    else:
        rel = "DIFFERS FROM R0635 (H2-THR AT T25_4)"
    drv = sorted(r["drivers_top_vs_runner_up"].items(), key=lambda kv: -abs(kv[1]))[:3]
    return (f"ROW 55/188 FOLLOW-UP (POOLED): PROPOSED DEFAULT {f1} AT {c1} (p {_p(q['posterior'])} "
            f"[{_p(q['boot_2.5'])}, {_p(q['boot_97.5'])}], P(top) {_p(q['p_top'])}; "
            f"{'CLEAR' if r['clear'] else 'LEADING, NOT CLEAR'}; {adequacy}); {rel}; RUNNER-UP {_fam_txt(r, f2)}; "
            "DRIVEN BY " + ", ".join(f"{t} {v:+.2f}" for t, v in drv) + "; RIVALS: "
            + "; ".join(_fam_txt(r, f) for f in r["order"] if f not in (f1, f2)))


def read(V, b7b8):
    out = {"scores": {}, "sensitivities": {}}
    for rd in READINGS:
        out["scores"][rd] = scored(V, MAIN, rd, b7b8)
    for s, ts in SENS.items():
        out["sensitivities"][s] = scored(V, ts, "POOLED", b7b8, n_boot=500, alt=ALT_B6SRC.get(s),
                                         families=S9_FAMILIES if s.startswith("S9") else None)
    main = out["scores"]["POOLED"]
    out["verdict"] = verdict_main(main)
    parts = []
    for f in NEWFAM:
        q = main["families"][f]
        parts.append(f"{f} (p {_p(q['posterior'])} [{_p(q['boot_2.5'])}, {_p(q['boot_97.5'])}], best "
                     f"{q['best_cell']}, misses {', '.join(q['best_cell_misses']) or 'none'})")
    out["verdict_new"] = "NEW RIVALS: " + "; ".join(parts)
    tops = {rd: out["scores"][rd]["top"] for rd in ("AGE", "MEASURED", "ONAGE-REP")}
    holds = all(t == main["top"] for t in tops.values())
    out["verdict_h1"] = ("H1 (P4 READINGS): " + "; ".join(
        f"UNDER {rd}: top {_fam_txt(out['scores'][rd], tops[rd])}" for rd in tops)
        + f"; THE PROPOSAL {'HOLDS' if holds else 'CHANGES'} ACROSS READINGS")
    hold = [s for s, r in out["sensitivities"].items() if r["top"] == main["top"]]
    chg = [f"{s}: {r['top']} (p {_p(r['families'][r['top']]['posterior'])})"
           for s, r in out["sensitivities"].items() if r["top"] != main["top"]]
    out["verdict_sens"] = (f"SENSITIVITIES: THE PROPOSAL HOLDS IN {', '.join(hold) or 'none'}; CHANGES IN "
                           f"{', '.join(chg) or 'none'}")
    out["caveat"] = CAVEAT
    return out


def table(V):
    CL = _CL()
    keys = ("B6_novice", "B6_reversal", "B6_t3", "B6SRC_novice", "B6SRC_reversal", "B6SRC_t3", "P4_novice",
            "P4_expert", "SA1", "SA1_6", "B1", "P13")
    return {c: {k: {"mean": CL.paired_sign(V[c][k])["mean"], "se": CL.paired_sign(V[c][k])["se"]} for k in keys}
            for c in V}


def report():
    lab, plab = labs()
    fam_of = {c: f for f, cs in FAMILIES.items() for c in cs}
    V = {c: values_of(lab, c, fam_of) for c in CELLS}
    for c in V:  # registered: identical in every cell
        for g in ("B1", "B2", "B3", "B7", "B8", "P13"):
            assert max(abs(x - y) for x, y in zip(V[c][g], V[REF][g])) <= 1e-12, (c, g)
    b7b8 = {c: _mean(V[REF][c]) for c in ("B7", "B8")}
    f = floor(lab, plab, V, b7b8)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "floor.json").write_text(json.dumps(f, indent=1, default=float) + "\n")
    print(f["verdict"], json.dumps(f["ok"]))
    bc, pre = build_commit()
    res = {"design": "diag/row188_followup.py docstring (read rule committed alone before the build and any run)",
           "label": "development evidence on spent seeds (R0155); a proposal under R0633, nothing adopted",
           "commit": lab.meta["commit"], "pre_build_commit": pre, "release_base": {"REL": REL, "HARNESS": HARNESS},
           "families": FAMILIES, "cells": CELLS, "reset": Z, "floor_specs": FLOOR,
           "readings": {k: {t: vars(v) for t, v in d.items()} for k, d in READINGS.items()},
           "alt_b6src": {k: {t: vars(v) for t, v in d.items()} for k, d in ALT_B6SRC.items()},
           "s9_families": S9_FAMILIES, "floor": f["verdict"]}
    if f["verdict"] == "FLOOR PASS":
        res.update(read(V, b7b8))
        res["table"] = table(V)
        res["per_seed"] = V
        for k in ("verdict", "verdict_new", "verdict_h1", "verdict_sens"):
            print(res[k])
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


if __name__ == "__main__":
    {"run": run, "report": report}[sys.argv[1]]()
