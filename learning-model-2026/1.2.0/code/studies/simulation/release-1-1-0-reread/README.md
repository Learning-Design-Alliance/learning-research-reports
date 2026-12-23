# The 1.1.0 release base re-read

**Asked.** learning-model-2026's Tables 3b, 3c and 3d, and the abstract's count, score the version 1 base's readings
(LearnerSim `model/diag/out/final-calibration/stage-c.json`, `direct.B1`). LearnerSim's 1.1.0 release base is a
different world: D0063 and D0064, LearnerSim main `2131b4a23e`, release base digest `c6e49e9e1f3fa037`. What do the
calibration's own readouts give on it?

**How.** `reread.py` (its docstring is the rule, committed before any job) runs final_calibration.py's stage-C readouts
for cell B1 (TGT and PAT on seeds 0-3, W423 on 20 seeds, the known-answer battery on seeds 0-9), all spent, on a
LearnerSim tree whose world defaults are the 1.1.0 release base, and writes `out/stage-c-b1-1.1.0.json` in stage-c.json's
shape. Held-out and sealed keys are dropped before anything is written. Tables 3b-3d are then scored by
`out/release-next/rescore_3b3c.py` and `studies/simulation/pi-band-recount/pi_band_recount.py` with `--stage-c` on this
file; their rules are unchanged.

**Result (run 5-6 Dec 2026 on LearnerSim `e136119901ab`, 2131b4a plus #428, release base digest `c6e49e9e1f3fa037`;
`out/stage-c-b1-1.1.0.json`, `out/rescore-3b3c-1.1.0.json` (and `out/rescore-3b3c-v1readings-e136119.json`, the version 1 readings on the same registry), and `studies/simulation/pi-band-recount/out/recount-1.1.0-base.json`).**
Every check passed (R1 through Amendment 1: PAT and W423 records carry the release base, and every setting TGT's R5 adds
equals world.py's default at this tree; R2 every record present). 53 sealed keys were dropped before writing.

| Scoring (rule unchanged) | Registry | Readings | Inside |
|---|---|---|---|
| Table 3b, stage C's rule (registered bands) | v1.0.0 (0119d088b9b6) | 1.1.0 base | 24 of 27 |
| Table 3b, stage C's rule (registered bands) | 1.1.0 base (e136119901ab) | 1.1.0 base | **22 of 28** |
| Table 3d, rule (i), estimated tau^2 (twice it: the same) | 1.1.0 base | 1.1.0 base | **26 of 28** |

Implausibility (stance (ii), stage C's components): 28 of 28 non-implausible (|I| < 3) at the 1.1.0 registry; a zero
effect is not ruled out at the cut on 20 of them. The registry at e136119 has 38 tuned rows (one more than v1.0.0:
SM_slope, TIMSS 2019 block position, now tuned and inside), 10 not scored, 28 scored.

Outside on the registered bands (1.1.0 registry): BF1_context (-.106, above [-.30, -.12] by .014), BF2_ratio (-.316,
above [-.90, -.45] by .134), G1R_map (+.286, above [.05, .21] by .076), G1R_pav (-.288, below [-.22, -.06] by .068), RE1
(+.110, below [.12, .22] by .010) and V8E_r_effort_pre (+.313, above [-.02, .22] by .093). Under prediction-interval
bands (pi-band recount, Amendment 1) the four pooled rows among them come inside (BF1_context, G1R_map, G1R_pav, RE1); the
two single-study rows (BF2_ratio, Guo et al. 2018 grade 4; V8E_r_effort_pre, Putwain et al. 2019) stay outside.

Readings against bands. On the same registry (e136119, whose scored bands equal 90fe484c492e's) the version 1 base's
readings give 20 of 27 and the 1.1.0 base's 22 of 28. Four rows differ, all through the readings: G1R_pap (+.014 to
+.037, comes inside [.02, .18]) and V8E_r_value_pre (+.308 to +.269, comes inside [.168, .271]); BF1_context (-.183 to
-.106, goes outside [-.30, -.12]); and SM_slope, which has no version 1 reading (it was not a stage-C readout then) and
reads -.0136 inside [-.025, -.001]. RE1, BF2_ratio, G1R_map, G1R_pav and V8E_r_effort_pre are outside on both readings.

**The 1.2.0 re-read (16 Dec 2026, LearnerSim `ba917a6e109e`, the 1.2.0 release commit; `out/stage-c-b1-1.2.0.json`,
`out/rescore-3b3c-1.2.0-650ff54.json`, `out/rescore-3b3c-1.2.0.json` and
`studies/simulation/pi-band-recount/out/recount-1.2.0-base.json`).** learning-model-2026 1.2.0 ships on LearnerSim 1.2.0,
whose release base keeps 1.1.0's switch set (digest `c6e49e9e1f3fa037`, which covers the switches only) with one value
corrected: `V8E_PHI_U`, the weekly persistence of a student's perceived teacher support relative to the class, is .976,
the source's .41^(1/36) = .97554 rounded once, where 1.1.0 read .975, a double rounding (LearnerSim D0076). The value
moves the base's outputs, so `reread.py` was run again unchanged in its rule, on the same spent seeds, at ba917a6
(`reread.py run --learnersim <ba917a6> ...`, then `report ... --out out/stage-c-b1-1.2.0.json`; the `--out` option is
the only code change). Every check passed; 52 sealed keys were dropped before writing. The readout at ba917a6 computes
467 statistics where e136119's computed 444: the readout code added since e136119 computes four tuned rows (ES_day_carry_r,
IL1_d1, MF_longgap_drop, MF_longgap_vs_short) that the 1.1.0 re-read could not score.

**Rerun at 3ee7025 (19 Dec 2026, corrections-1.2.0-cards-31; reread.py Amendment 2).** LearnerSim's 1.2.0 release
branch gained D0079: the design evaluator and the interleaving pattern now end the day of the last practice before a
delayed check (`world.end_of_day`), which they had skipped. `reread.py` was run again, rule and seeds unchanged, at
3ee7025 (`--learnersim <3ee7025>`), and `out/stage-c-b1-1.2.0.json`, `out/rescore-3b3c-1.2.0-650ff54.json`,
`out/rescore-3b3c-1.2.0.json` and the recount were regenerated from it. Readings taken after a delay move: the
known-answer battery (below) and the interleaving rows (IL1_d1 +.50484 to +.50524, still below its band by .005). Every
count and verdict is unchanged: 26 of 32, 24 of 28, 22 of 28, 25 of 28; seven of eight designs. The values below are
3ee7025's; ba917a6's were B2 +0.041 ± 0.018 and B8 +0.035 ± 0.018.

| Scoring (rule unchanged) | Registry | 1.1.0 base (e136119) | 1.2.0 base (3ee7025) |
|---|---|---|---|
| stage C's rule, all scored tuned rows | 650ff54 (the claim's) | 27 of 28 | **26 of 32** |
| stage C's rule, the 28 rows 1.1.0 scored | 650ff54 | 27 of 28 | 24 of 28 |
| stage C's rule (Table 3b's registry) | e136119 (before D0067) | 22 of 28 | 22 of 28 |
| rule (i), estimated tau^2 (twice it: the same) | e136119 | 26 of 28 | 25 of 28 |

Outside at 650ff54 on the 1.2.0 base: BF2_ratio (-.420, above [-.90, -.45] by .030; outside in 1.1.0 too), G1R_pav
(-.291, below [-.29, .02] by .001), V8E_r_effort_pre (+.326, above [-.13, .32] by .006), V8E_r_value_pre (+.278, above
[.168, .271] by .007), and two of the newly scored rows, IL1_d1 (+.505, below [.51, 1.91] by .005; +.5048 at ba917a6, +.5052 at 3ee7025) and MF_longgap_drop
(-.049, above [-.17, -.072] by .023). The two V8E rows read the v8 value stack that D0076 changes. At e136119's registry
the six outside are BF2_ratio, G1R_map, G1R_pav, RE1, V8E_r_effort_pre and V8E_r_value_pre (BF1_context, outside in
1.1.0, is inside at -.139); D0067's prediction-interval bands bring G1R_map and RE1 inside. Those bands were set after
1.1.0's readings were committed and before these were made. Implausibility: 28 of 28 non-implausible at e136119's
registry, 18 of 18 with a computed I at 650ff54's.

Known-answer battery (seeds 0-9, N 400; g ± t on 9 df):

| Contrast (expected) | 1.1.0 base | 1.2.0 base (3ee7025) |
|---|---|---|
| B1 testing effect (+) | +0.871 ± 0.067 PASS | +0.868 ± 0.046 PASS |
| B2 spacing, equal dose (+) | +0.026 ± 0.032 FAIL (no effect) | +0.036 ± 0.018 PASS |
| B3 extra massed practice (null) | +0.168 ± 0.033 PASS | +0.133 ± 0.026 PASS |
| B4 expanding vs uniform (null) | +0.001 ± 0.012 PASS | -0.001 ± 0.024 PASS |
| B5 interleaving (+) | +0.217 ± 0.134 PASS | +0.220 ± 0.124 PASS |
| B6 novices (+) / reversal (-) | +0.260 ± 0.048 / -0.099 ± 0.052 PASS | +0.255 ± 0.036 / -0.134 ± 0.035 PASS |
| B7 pretesting (+) | +0.576 ± 0.043 PASS | +0.571 ± 0.032 PASS |
| B8 productive failure (- or 0) | +0.055 ± 0.028 FAIL (sign +) | +0.034 ± 0.018 FAIL (sign +) |

Seven of the eight scored designs give their registered result, where 1.1.0 gave six. B2's verdict changes because its
interval no longer reaches zero: the estimate moves by +0.010, inside 1.1.0's interval, and remains far below its band
of 0.4 to 1.5, so the battery still does not reproduce spacing's size (LIM-0018). The triage and diagnosis below were
read on the 1.1.0 base and are not rerun.

**The known-answer battery on the 1.1.0 base, and a triage (`triage_ka.py`, `out/triage-ka.json`; a diagnostic, no
verdict).** Stage C's known-answer readout (N 400, seeds 0-9) on the 1.1.0 base fails two designs that the version 1
base passed: B2, spacing at equal dose, reads no detectable effect (g +0.026 ± 0.032, t on 9 df), and B8, productive
failure, reads a small benefit (+0.055 ± 0.028) where no benefit or a cost is expected. The testing effect (B1) reads
+0.871 ± 0.067, above its band of 0.25 to 0.80, which the battery scores on sign only. Neither D0063's nor D0064's
confirmation read B8, and both read B2 only against each form alone. The triage switches the 1.1.0 base back one step
at a time on the same tree, seeds and readout:

| Contrast (expected) | 1.1.0 base | D0064 off (the D0063 base) | and interleaving off | and G9 1, G9_GFIX 0 (V1LIKE) |
|---|---|---|---|---|
| B1 testing effect (+) | +0.871 ± 0.067 | +0.710 ± 0.050 | +0.636 ± 0.051 | +0.570 ± 0.038 |
| B2 spacing, equal dose (+) | +0.026 ± 0.032 FAIL | +0.000 ± 0.033 FAIL | +0.018 ± 0.022 FAIL | +0.040 ± 0.026 |
| B5 interleaving (+) | +0.217 ± 0.134 | +0.237 ± 0.114 | +0.147 ± 0.052 | +0.145 ± 0.055 |
| B7 pretesting (+) | +0.576 ± 0.043 | +0.320 ± 0.041 | +0.298 ± 0.033 | +0.339 ± 0.039 |
| B8 productive failure (- or 0) | +0.055 ± 0.028 FAIL | +0.019 ± 0.036 | +0.030 ± 0.022 FAIL | -0.066 ± 0.017 |

V1LIKE reproduces the 1.0.0 paper's Table 3 on every row to the third decimal (B1 .570, B2 .040, B3 .102, B4 .010,
B5 .145, B6 .285 and -.243, B7 .339, B8 -.066), so the code changes since version 1 are inert at its settings and the
moves come from the switches. The step that loses both B2 and B8 is G9 5 with M1 and G9_GFIX (D0060, D0062, carried
into D0063): spacing's small advantage halves and productive failure turns from a cost to no difference. Interleaving
leaves B8 within no difference and B2 at zero. D0064's practice-accuracy fit then makes B8 a clear benefit and raises
the testing and pretesting effects (B1 above its band). A diagnostic on spent seeds; nothing is adopted or reverted
from it.

Development evidence on spent seeds and spent (tuned) targets. Reads no corpus.

## Diagnosis of the battery regression (6 Dec 2026, after David delegated the base choice)

Development evidence on spent seeds; no threshold decides anything here. Arm means from the triage's own KA records
(N 400, seeds 0-9, `lab-REL11T`, the four arms of `triage_ka.py`), all learners, proportion correct on the battery's test:

| Arm | B2 spaced, delayed 7 | B2 heavy massed, delayed 7 | B2 spaced, delayed 28 | B2 heavy massed, delayed 28 | B1 retrieval, delayed 7 | B1 restudy, delayed 7 | practice accuracy (B2 spaced) |
|---|---|---|---|---|---|---|---|
| BASE11 (1.1.0 base) | .194 | .191 | .167 | .154 | .228 | .123 | .644 |
| D0063 | .192 | .191 | .163 | .154 | n/a | n/a | .280 |
| NOIL | .207 | .204 | .175 | .163 | n/a | n/a | .283 |
| V1LIKE | .214 | .208 | .196 | .186 | .217 | .138 | .283 |

Three readings follow, and they change what "repair" means.
1. **The spacing effect was never near its source's size, on any base.** At the battery's contrast (delayed 7) spaced
   leads heavy massed by .003 on the 1.1.0 base and .006 on V1LIKE, against Rohrer & Taylor's 74% against 49%. The 1.0.0
   paper already reports B2 as "sign met; size below the band" (g +0.040 against a band of 0.4 to 1.5). The 1.1.0 base
   did not remove a working spacing effect; it pushed an effect about a fifteenth of its source's size under detection.
   The gap is larger at 28 days (.013 on the 1.1.0 base, .010 on V1LIKE), so spacing still acts, too weakly.
2. **The battery runs at a floor.** Test accuracy is .12 to .37 in every arm and condition, against .42 to .81 in the
   battery's sources (Rohrer & Taylor; Roediger & Karpicke). A contrast near the floor is compressed whatever the memory
   form, so every known-answer size is understated, and small mechanism changes (M1, D0064) flip signs (B8: problem
   solving first trails by .010 on V1LIKE and leads by .008 on the 1.1.0 base at delayed 7).
3. **D0064 split practice from test.** Its attempt-logit intercept raises practice accuracy from .28 to .64 while test
   accuracy stays near .2 (it applies to attempts, not to test sittings, by design: tutored items are pitched easier).
   Under M1 the first success sets stability to S1 and later successes grow it, so a learner who now succeeds in
   practice gains stability the test then reads on harder items. That is a plausible route for B1 rising and B8 turning,
   not yet shown.

**What the repair is, then.** Not a revert of M1. In order: (a) put the battery's arms at their sources' accuracy level
before reading a contrast (a lesson dose or stratum chosen so immediate test accuracy matches the source's), a change to
the battery's design that is registered before it runs; (b) on that design, measure the spacing, testing and productive
failure sizes under each memory form and under D0064 on and off, to locate which mechanism sets each size; (c) fix the
mechanism (the size of a spaced success's stability gain relative to a massed one, and whether D0064's intercept should
also apply where the test item is the practised item); (d) confirm the battery and Stage C on fresh seeds. Steps (a) and
(b) are local and cheap (KA jobs take about 30 s each).
