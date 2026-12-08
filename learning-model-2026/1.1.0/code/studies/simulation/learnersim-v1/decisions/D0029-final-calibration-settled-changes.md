# D0029 The final calibration pass adopts its settled changes into the release base

Recorded 26 Nov 2026. Decided by the maintainer (David) on 24-25 Nov 2026: the same-day failure rule's form 2, row
408's constants, row 412's skip form with its base rate recalibrated and the short-lag effort state enter the release
base together, in the final calibration's pass, and the fast tier's references, the state-estimator smoke reference and
the same-day failure rule's identity test are regenerated for this pass only (no band or check threshold changes). The
release base's digest moves from 27c8636ceda0d0c5 to ee7be3200aeb46cd.

**Decision.** `release_base.REL` gains nine keys (SOURCES: D0029) and `world.py`'s defaults move with them; no line of
`world.py` was added or removed, so every recorded line and code anchor stands.

| setting | was | now | what it is |
|---|---|---|---|
| `R401_SDF` | 0 | 2 | the same-day failure rule (FSRS-6's same-day form) applied only to failures with the answer shown (D0021, D0024) |
| `NOTICE_K` | 8 | 8 | already world.py's default; now named in the base |
| `SKIP_PAV` | .6 | .53 | performance avoidance's weight in skipping assigned work (row 408's constant) |
| `Q_RUN` | .5 | .74 | an error run's weight in quitting (row 408's constant) |
| `SKIP_FORM`, `SKIP_K` | 0, 1 | 1, 2 | skipping has independent causes beside the goals: + 2 (z(-state) + z(-value) + z(-pi)) / sqrt(3) |
| `SKIP_BASE` | -3.5 | -5.36 | the skip logit's base rate, recalibrated for the new form (below) |
| `EFF_HALF` | 10 | .44414 (ln .5 / ln .21) | the day state's half-life in school days: a carry-over of .21 a school day |
| `ENG_EPISODE` | 1 | 1 | the 8-week engagement episode, kept; now named in the base |

**Why.** Each change was settled by its own rival test or registration on spent seeds (row 401's same-day failure
form; row 408's constants, kept again by the final rival re-scores of 25 Nov, `model/diag/out/final-rescores/`; row
412's skip causes, where the independent-causes form was most probable, p .965; the effort state's short-lag form). The
effort state rests on one soft target (a next-day carry-over of .23 in the model against the source's about .21) and
the 8-week episode is unsourced; both are disclosed. The skip form is still inadequate at three goal targets (row 412).

**The skip base rate** (`model/diag/final_calibration.py`, stage S, pre-registered before its run;
`model/diag/out/final-calibration/stage-s.md`). With the independent-causes form at the old base rate the share of
assigned work skipped rose from about .035 to .116. No source prints the share of assigned work an elementary learner
leaves undone, so the recalibration keeps the level the model was calibrated with: the goal-only form's own share on the
same base (the base above, skip form 0), .0346 over spent seeds 0-9 at N 1500. SKIP_BASE -5.36 gives .0348 (paired
difference +.0001, SE .0002): SETTLED by the registered rule. The form changes why learners skip, not how much: at the
new form the skip share's correlation with performance avoidance is +.25 (goal-only +.55), with conscientiousness -.53
(-.11), with value -.55 (-.45).

**The fast tier on the new base** (references and seed SDs regenerated in this commit with `--measure-sd` and
`--update-reference`; the runs still set R5 off, D0027, so the digest they read moves from 7d366b40e642d4f8 to
edaf43761f67e507). RULE, BASE, IDENTITY (376 of 376 exact) and PLANTS pass; TARGETS 43 of 43 in band, no near miss.
349 of the fast world's 375 statistics changed. Over the 16 SD seeds three fast targets' means moved by more than 3
standard errors, all inside their bands: `P5_item_repeat` .069 -> .066, `C4S_bottom` .173 -> .215, `C4S_top` .478 ->
.497. The state-estimator smoke reference (`checks/reference/e3-smoke-actr-seed0-obs0.json`) was regenerated with
`--update-reference`; the check passes.

**Identity tests.** The tests that compare a switch's off setting with the code before the switch
(`checks/test_r401sdf_identity.py`, `test_effort_identity.py`, `test_r422_identity.py`) now set this record's other
keys back to their earlier values first (`checks/earlier_defaults.py`), so "off" means what it meant when each test was
written; the same-day failure rule's case is R401_SDF 0 against the pre-build code, with the default at 2. All five
identity tests pass.

`constants.yaml`: the six entries whose value changed carry the new value and say what it was (`--check` reports the
same 435 problems as the commit before, none new).
