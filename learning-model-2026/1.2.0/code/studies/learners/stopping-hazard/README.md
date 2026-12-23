# Stopping hazard within a sitting: does stopping after a failure rise with sitting length? (evaluator hole `long-session-extrapolation`)

Memory read: MEMORY.md

**Answer (2026-11-12, primary gap 30 min).**
- **ASSISTments 2012-13 (grades 6-8): `UNDER-PREDICTS LONG-SESSION STOPPING`.**
- **EdNet KT1 (adults): `UNDER-PREDICTS LONG-SESSION STOPPING`.**

Both verdicts hold at the 10 and 60 min gaps. Within a learner, a failure at attempts 9-96 ends the sitting more
often than a failure at attempts 1-6, holding the error run fixed. The odds ratio is 1.72 in ASSISTments and 1.61 in
EdNet. The simulator's quit rule has no position term, so it predicts 1.

The rule is also wrong in a second way, and that error points the other way. Its hazard climbs 0.5 on the logit
scale with every extra consecutive failure. In the data, a second failure raises the odds by about a fifth, and runs
beyond two add nothing more. Because of this, the rule replayed on the same failures predicts more stopping per
failure at long positions than was observed (O/E 0.25-0.69 in ASSISTments). Stopping after a correct answer also
rises with length, by about the same factor. So the position effect looks like a general end-of-sitting process
(time, task ends, tiredness), not frustration.

| | ASSISTments 2012-13 | EdNet KT1 | simulator rule |
|---|---:|---:|---:|
| learners / sittings / attempts | 46,514 / 433,138 / 5,802,105 | 200,000 / 1,378,803 / 24,469,937 | 1,500 x 3 seeds |
| sitting length, median / 90th / 99th pct | 10 / 28 / 65 | 10 / 39 / 106 | 3 / 5 (95th) / 13 (max) maths attempts a day |
| **OR stop per failure, t 9-96 vs 1-6 (within learner)** | **1.72 [1.69, 1.75]** | **1.61 [1.58, 1.63]** | 1 (no position term) |
| same, gap 10 / 60 min | 1.42 / 1.81 | 1.37 / 1.72 | 1 |
| gamma (log OR = gamma log2(t/6)); floor-calibrated | 0.28; **0.43 [0.42, 0.45]** | 0.12; **0.19 [0.18, 0.20]** | 0 |
| (s1) OR k=2 vs k=1 consecutive failures | 1.20 [1.18, 1.22] | 1.15 [1.14, 1.16] | 1.72 |
| (s1) verdict | SHALLOWER THAN RULE | SHALLOWER THAN RULE | |
| (s2) O/E stops after failure, t 1-6 | 0.68 [0.66, 0.69] IMPRECISE | 0.80 [0.79, 0.81] LEVEL CONSISTENT | 1 |
| (s2) O/E, t 33-48 / 49-96 | 0.33 / 0.25 | 0.61 / 0.49 | 1 |
| (s3) stop after a correct answer, t 1-6; OR long vs short | 0.070; 1.87 [1.84, 1.89] | 0.045; 2.01 [1.95, 2.06] | 0 inside assigned work |
| (s4) OR stop per failure, 20+ min vs < 5 min elapsed | 2.21 [2.17, 2.26] | 1.31 [1.29, 1.33] | |
| (s5) accuracy, t 9-96 minus 1-6 (within learner) | -0.013 [-0.014, -0.011] | +0.007 [+0.006, +0.008] | effort -.05 a slot |

Intervals are 95% learner-bootstrap percentiles (1,000 Poisson draws). Per-bin curves: `out/result.json`.

## Asked

The evaluator found that design comparisons are carried by quitting rather than by the named lever. The quit rule
(world.py `quit_chance`) was set on school days of 2-6 attempts, and the evaluator runs it in sittings of 24. This
study measures, on spent public logs with long sittings, how the hazard of ending a sitting depends on position,
the error run, elapsed time and accuracy. It then compares that hazard with the rule run on the same sitting
structure. If the rule is wrong, the study gives a measured curve to replace it.

## Design (pre-registered: `stopping_hazard.py` docstring, commit cacef4f3b)

- **Sitting.** Consecutive attempts with every gap under 30 min (sensitivity 10 and 60). The last attempt of a
  sitting is a stop.
- **Primary.** Among failed attempts: the within-learner Mantel-Haenszel OR of stopping at t 9-96 against t 1-6.
  Strata are learner x error-run bucket (1, 2, 3+). Stratifying by learner removes the bias from high-quitting
  learners dropping out of long positions.
- **Rule on the same structure.** The simulator (spent seeds 0-2, N 1,500, defaults) is run from day 46 for 180
  school days with `quit_chance` wrapped in memory to record every hazard (5.4 million calls). From those
  recordings, E(k) is the rule's mean hazard at error run k: .050, .083, .139, .203, .283, .379 for k = 1-6
  (`out/sim_rule.json`). Each real failure gets E(k), which gives O/E by position.
- **Floor and control.** Synthetic sittings use each corpus's learners, sittings per learner and accuracies.
  Learner frailty has SD 1 and sitting frailty SD .5. Stop after a correct answer is calibrated to the corpus's mean
  sitting length. Stop after a failure is E(k) x a planted curve. Pass rule: 3 of 3 seeds in every gating world.
  `out/floor.json`:

  | world | planted | ASSISTments reads | EdNet reads |
  |---|---|---|---|
  | RULE (the simulator's rule; the null) | flat | 1.05-1.07, CONSISTENT 3/3 | 1.08-1.09, CONSISTENT 3/3 |
  | RISING | (t/6)^0.6 | 1.82-1.85, UNDER-PREDICTS 3/3 | 1.94-1.95, UNDER-PREDICTS 3/3 |
  | FALLING | (t/6)^-0.6 | 0.60-0.61, OVER-PREDICTS 3/3 | 0.57, OVER-PREDICTS 3/3 |
  | STRESS (sitting frailty SD 1; not gating) | flat | 0.82-0.83 | 0.81 |

  Both floors pass. The null does not centre exactly at 1: it reads 1.05-1.09, because the 3+ bucket holds longer
  runs at long positions. The real readings, 1.61-1.72, are far above that. Sitting frailty biases the OR down
  (STRESS), so an UNDER-PREDICTS reading is conservative. The instrument recovers about 0.63 of a planted gamma
  (0.6 planted, 0.37-0.39 read). This ratio gives the floor-calibrated gamma in the table.
- **Positivity.** Learners informative for the primary: 24,414 (ASSISTments) and 72,676 (EdNet). Stops after a
  failure at long positions: 75,597 and 334,010. The bars were 300 and 200.

## What it means for the simulator

1. **Position is missing from the rule.** Within a learner, the odds of stopping per failure rise with how far into
   the sitting the learner is. The rise is about x1.7 in ASSISTments and x1.6 in EdNet at attempts 9-96. The curve is
   not smooth (`out/result.json` bins). EdNet has a bump at 9-12 (x2.1), possibly where its question sets end (not checked). ASSISTments
   rises to x2.2 at 25-32. Stopping after a correct answer rises by the same factor. In ASSISTments the elapsed-time OR (2.21)
   is larger than the position OR.
2. **The error-run term is too steep.** The rule multiplies the odds by e^0.5 per extra consecutive failure, without
   limit (E(10) = .78). The data step up about x1.2 after a second failure and then stay flat (posthoc, k = 3-7+:
   1.20-1.30 in ASSISTments, 0.98-1.25 in EdNet).
3. **Net effect on completion is small but the mechanism moves.** Exploratory (`out/posthoc.json`; constant
   accuracy, no heterogeneity). Take a 24-attempt sitting at 65% accuracy. Completion is .57 under the rule, .43-.51
   under the rule x position, and .51-.60 under both measured terms. For a 6-attempt sitting the figures are .87,
   .87 and .90. Under the measured terms, long sittings lose learners late whatever their error run. The rule loses
   them in error streaks, which concentrates the losses on low-accuracy learners.
4. **Level.** At t 1-6 the rule's level is close in EdNet (O/E .80) and somewhat high in ASSISTments (.68). In
   ASSISTments a skill builder cannot be completed on a wrong answer, so O there is quitting or a time cap. In EdNet,
   O is an upper bound on quitting.

The candidate replacement (parameters and provenance) is in `out/candidate_quit_curve.json`, and the posthoc
error-run curve is in `out/posthoc.json`. How the evaluator can use them without touching world.py:
`../../simulation/whole-model/evaluator/STOPPING-CURVE.md`.

## Limits

- **What a stop means.** A stop in the logs is the end of a sitting: the learner quit, the task ended, the class
  ended or the daily cap was hit. These cannot be told apart. In the simulator the rule is a quit inside assigned
  work. The rise of after-correct stops with length shows that much of the position effect is not failure-specific.
- **Ages and setting.** ASSISTments is grades 6-8 maths homework and classwork. EdNet is adult self-paced TOEIC prep.
  Neither is the simulator's ages 8-11. The direction agrees across both. The size differs (gamma .43 vs .19).
- **Error run.** It follows the rule's definition (consecutive failures over the learner's whole log). In
  ASSISTments a hint-first answer counts as a failure. EdNet questions in one bundle share a timestamp, so their
  order is file order.
- **The floor is idealised.** Its synthetic error runs reset at each sitting, and the after-correct hazard is
  constant. The calibrated gamma rests on the floor's attenuation ratio and inherits these idealisations.
- **Licences.** EdNet is CC BY-NC 4.0, and the project rule forbids model training. ASSISTments is analysis only.
  The numbers inform the simulator as research. A product setting built on them needs this study published first.

## Files

- `stopping_hazard.py`: pre-registration (docstring), prep, sim, floor, real, posthoc. Run with
  `LDA_SCRATCH_DIR=<session scratchpad>`; raw data and the prepared `.npz` files stay there.
- `out/sim_rule.json`, `out/floor.json`, `out/result.json`, `out/candidate_quit_curve.json`, `out/posthoc.json`.
