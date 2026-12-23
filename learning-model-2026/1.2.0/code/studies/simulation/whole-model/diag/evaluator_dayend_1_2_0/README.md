# The evaluator's unended last day, sized against learning-model-2026 1.2.0

QUEUE (r6e5), 19 Dec 2026. A diagnostic, not a study. It makes no reading and replaces no verdict.

**Question.** The (r6e)(2) audit (`studies/LS-CLOCK-DAYEND-AUDIT.md` §3b) found that LearnerSim's own evaluator
(`model/evaluator/evaluate.run_arm`) and `patterns.il_interleaving` never end the last practice day before their delayed
checks. The last day's gain therefore never enters the forgetting floor (`peak`), along with the rest of that day's
end-of-day state. Does any verdict, number or claim that ships in release learning-model-2026 1.2.0 move when that day is
ended?

**Bottom line.** No verdict string flips and no claim's wording changes. Several printed numbers change at their printed precision:

- the 1.1.0 base's long-gap retention (Section 7.2 and the abstract): 0.79, 0.55, 0.38 and 0.21;
- the dose-matched spacing reading on the 1.1.0 base: g = 0.26 becomes 0.22;
- the battery's B2 and B8 at 3 dp;
- the occasion disclosure's shared draw on seed 0 (−0.148).

The tuned-target count (26 of 32) holds. IL1_d1, the target that misses its band by .005, moves from 0.5048 to 0.5052
under the clean fix (last), still outside [0.51, 1.91], and to 0.4927 under the full clock step (on). The occasion
disclosure's conclusion holds: interleaving's d30 - d1 stays negative on every draw. Its seed-0 numbers move, though:
the shared draw goes from −0.148 to −0.140 (last).

**Recommendation** (not acted on): ship 1.2.0 as it is. File the evaluator fix in the next daily release, with the
affected numbers re-read there and disclosed as moved by the fix. No verdict, claim or count in 1.2.0 changes. The
largest printed moves are B2 at the source dose (0.26 to 0.22, still below its band) and the 365-day retention (0.21 to
0.22; 0.27 under the full clock step, still below the range). An in-place correction would change printed numbers and
so require the scope audit and reproduction to be re-run after it (a headline correction), without changing what the
paper says.

**Decision and what followed (19 Dec 2026).** David chose to correct 1.2.0 in place and re-audit it ("Correct 1.2.0
and reaudit."), so the recommendation above is superseded. The fix was merged into LearnerSim's 1.2.0 release branch
(decision D0079, #556, merge 3ee7025; to `dev` in #557), and the component appendix it left stale was regenerated
(#558, merge 7741750, the release's pin until 22 Dec 2026, when it moved to 320fc29, which only rewords comments; #559 on
`dev`). Every 1.2.0 number this sizing names was then recomputed,
not copied from here: the battery and the occasion disclosure by rerunning `release-1-1-0-reread` at 3ee7025
(Amendment 2), the adult spacing cards (`reread-b2-adults`, `b2-se-mastered`) by rerunning them on their seeds at
3ee7025 (Amendment R2), and the 1.1.0 base's long-gap and dose-matched readings with the last day ended on the 1.1.0 code
(e412139, unchanged) through this folder's wrapper (`run_cons.py base`, written to `out/consolidation-base-dayend.json`,
which the release declares as the analysis `consolidation-dayend`). The release's corrections record
(`research/readiness/learning-model-2026/corrections-1.2.0-cards-31.md`) lists every changed number. No verdict class
changed; the verdict strings of the two adult cards moved, as their READMEs record.

## Method

LearnerSim was not edited. Each candidate was rerun on the seeds its packaged result used, at the LearnerSim tree that
result was made on, with `W.decay_to` wrapped only at the delayed sittings: `run_arm` frames that hold `lag`, and
`il_interleaving` frames that hold `lag` (`dayend_instr.py`). Three modes:

- **off**: unchanged. Every off run reproduces the stored record exactly (checked; `reproduction_problems` is empty in
  every out file).
- **last**: the clean fix. The last practice day's end-of-day state (helplessness, `peak = max(peak, theta)`, chunking,
  the two-store day end) is applied, then the same single `decay_to` jump. This is what "the gain never enters the floor"
  costs.
- **on**: `shared/ls_clock`-style. The last day is ended, and each school day up to the sitting is passed with its own
  day end and start. This also moves `c.day`, so the sitting's occasion draw falls on the delayed day (Section 7.4's
  separate occasion finding), and it changes how many `decay_to` steps are taken (CHAINC's step dependence at e412139,
  fixed later in LearnerSim #446). It is an upper bound on what a full clock fix would move, not the day-end alone.

Where the two differ, **last** is the size of this bug.

| Candidate (where it ships) | Tree, seeds | Printed | With the day end: last | on | Verdict flips? | Printed number changes? |
|---|---|---|---|---|---|---|
| 1.1.0 base course retention at 30/90/180/365 d (Section 7.2, abstract; `consolidation.json` arm BASE `course_kept`) | e412139, 456-465 | 0.79, 0.55, 0.38, 0.21 | 0.80, 0.56, 0.39, 0.22 | 0.80, 0.56, 0.39, 0.27 | no: still inside Semb & Ellis at 90 d near the lower edge, below at 180 and 365 d | **yes**, all four at 2 dp |
| Dose-matched battery on the 1.1.0 base, B2 (Section 7.2; arm BASE `battery`) | e412139, 456-465 | 0.26 [0.25, 0.28] | 0.22 [0.21, 0.23] | 0.22 [0.21, 0.24] | no: still below its band of 0.4 to 1.5 | **yes** |
| same, B8 | e412139, 456-465 | 0.07 [0.03, 0.10] | 0.07 [0.03, 0.10] | 0.07 [0.04, 0.10] | no: still a benefit | no (last); the lower bound under on |
| Known-answer battery B2, spacing at equal dose (Table of moved results; Section 5) | ba917a6 (model/ = cd94c79), 0-9 | +0.041 [+0.023, +0.059], "registered result given" | +0.036 [+0.018, +0.054] | +0.044 [+0.012, +0.076] | no: PASS, interval above 0 | **yes**, at 3 dp; the derived "change of +0.015" from 1.1.0 becomes +0.010 (last), still inside 1.1.0's interval |
| Known-answer battery B8, productive failure | same | +0.035 [+0.016, +0.053], wrong sign | +0.034 [+0.016, +0.052] | +0.040 [+0.019, +0.061] | no: FAIL (sign +) | **yes**, at 3 dp |
| Known-answer battery, the count (7 of 8 designs; 9 rows PASS) | same | 7 of 8 | 7 of 8 | 7 of 8 | no | no |
| Other battery rows (B1 .874, B3 .132, B6 .256 / −.132, B7 .574; B1_0d, B4, B5) | same | not printed singly in the article | B1 .868, B3 .133, B6 .256 / −.134, B7 .571 | B1 .862, B3 .126, B6 .240 / −.104, B7 .592 | no | not printed |
| IL1_d1, interleaving's advantage on the first test: a tuned target outside its band (the tuned-target count; Section 7.4) | cd94c79 (= ba917a6's model/), 0-3 | 0.5048 against [0.51, 1.91], a miss of .005; tuned count 26 of 32 | 0.5052, a miss of .005 | 0.4927, a miss of .017 | no: still outside, 26 of 32 holds | no, at its printed precision (".005"; the mean is not printed) |
| Occasion disclosure, seed 0, IL1_d30 − IL1_d1 (Section 7.4) | cd94c79, 0 | −0.148 shared draw; −0.107 fresh draw; twenty fresh draws mean −0.139, SD 0.021, none above zero; IL1_d1 SD .013 | shared −0.140 (fresh draws not run under last) | shared and fresh0 −0.084; twenty fresh draws mean −0.123, SD 0.023, none above zero (max −0.084); IL1_d1 SD .013 | no: the pass clause (IL1_d30 above IL1_d1) still fails on every draw | **yes**: −0.148 to −0.140 (last); under on, every value but the IL1_d1 SD |
| Consolidation verdict ADOPT S7-CC0.03 (packaged `consolidation.json` and first-registration code; the article reports it superseded and unreported, Section 7.2) | e412139, 456-465 | tie-break fit distance .0920 (next S7-SL0.03 .1029) | S7-CC0.03 .0692 first (S7-CC0.01 .0793, S7-SL0.01 .0930) | S7-SL0.01 .0930 first (S7-SL0.03 .1230, S7-CC0.03 .2158) | no under last; yes under on, which mixes in CHAINC's step dependence | the verdict is not printed in the article |

Not affected, by construction: the half-life of about 21 days (unit fade on XES3G5M records, no LearnerSim); the item
boost half-life of about 20 h (corpus); the one-day-referenced band (A5, `band_1d`: the world's own `school_day` log,
which ends every day); MF_longgap_drop and D0072's gap-carry rows (the same log); design advice and Disclosures that the
article states are version 1 or earlier readings, not results of 1.2.0. two-trace-memory Part B (ADOPT S7-CH0.03) is
neither packaged in `code-manifest.txt` nor cited in the article.

Not rerun: the adult spacing cards (reread-b2-adults and its relatives, checks at 7 and 28 d, about 67 CPU-minutes a
study). Their nearest proxy, the battery's B2, moves −0.005 (last). Consolidation's A1, A2 and A5 conditions on the
candidate arms were not rerun; only the retention readouts that feed the tie-break, and BASE's battery, were. Under
last, the tie-break was run for 9 of the 13 qualifying arms. The four left out (S7-RT0.3, S15-CH0.01, S7-RT0.6,
S15-RT0.3; stored distances .33 to .51) would each need to fall by more than .26 to overtake .0692, against moves of at
most .05 among the arms run.

## Files

The scripts find the scratch archives (LearnerSim trees, labs, job records) under `shared/paths.scratch_root()`; set
`LDA_SCRATCH_DIR` to the session scratchpad.

- `dayend_instr.py`: the wrapper (`de_instr`, a clone_lab custom readout around the study's own readout) and
  `advance_dayend`.
- `run_cons.py` and `cons_job.py`: consolidation, from the study's stored jobs (lab `$SCRATCH/cons/lab-CONS`). The jobs
  are cut to the retention designs (CRS, B2SRC_M, B2SRC_S), or every design for BASE's battery (`-full`).
  Writes `out/consolidation-dayend.json` and `out/consolidation-battery-dayend.json`.
- `run_ka.py`: the known-answer battery, from the 1.2.0 reading's stored jobs (lab `$SCRATCH/rr120/lab-REL11`, ka-n400
  B1). Writes `out/ka-dayend.json`.
- `run_il.py`: `patterns.main` at cd94c79 with `il_interleaving` wrapped, as `occasion_check.py` does. Writes
  `out/il-dayend.json`.

Compute: one or two processes at a time, under 1 GB each, on a machine shared with another agent's fits (load about 8
on 4 cores). Each IL seed runs `patterns.main` up to day 300, which took 25 to 60 minutes under that load. Those runs were
launched as short jobs and ran past 30 minutes; the outputs are per seed, so a restart would have lost one seed's run.
Reads no corpus and no sealed value.
