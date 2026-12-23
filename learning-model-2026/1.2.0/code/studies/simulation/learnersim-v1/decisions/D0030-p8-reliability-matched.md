# D0030 P8_pre_post is read on the reliability-matched form

Corrected by [D0032](D0032-d0030-diagnosis-corrected.md) (its diagnosis; the decision stands).

Recorded 26 Nov 2026. Decided by the maintainer (David) on 25 Nov 2026 ("the recommendations are good"), on the
diagnosis in `model/diag/ROW423D-START-RHO-DIAGNOSIS.md` and `model/diag/ROW423D-PROPOSALS.md` (its results are
exploratory: its floor failed as amended). The release base is unchanged (ee7be3200aeb46cd).

**Why.** P8_pre_post's band, [sealed]-[sealed], is the observed fall-spring correlation of MAP Growth maths tests (NWEA, MAP
Growth Technical Report for 2024-2025, section 7.6.2 and Table 7.10), whose marginal reliability is .95-.98 (Table
7.7). The harness reads the correlation on its own 40-item sitting, whose parallel-forms reliability is about .86-.89, so
the observed band is out of reach whatever the simulated learners do. Since the motivation stack joined the base (D0027)
the harness read about .79: the stack narrows the spread of true scores while the sitting's error stays, so reliability
fell (.88 to .81) while the true-score correlation barely moved (.965 to .958). The target was measuring the
instrument, not the learners.

**Decision.**
- `patterns.HARNESS_P8REL` defaults to 1 (it was a staged harness, 0): every run computes `P8_rel_pre` and
  `P8_rel_post` (two fresh random forms in one sitting, on a branch with its own stream, so nothing else the run draws
  moves) and `P8_pre_post_dis` = P8_pre_post / sqrt(rel_pre rel_post).
- `targets.py`: `P8_pre_post` is restated as `P8_pre_post_dis` (RESTATED), whose band is the source's converted to the
  latent scale, [.85 / .98, .89 / .95] = [.867, .937] (CORRECTED). `targets.bands()` therefore scores
  `P8_pre_post_dis` and no longer `P8_pre_post`; `targets.current()` keeps `P8_pre_post`'s observed band [[sealed], [sealed]],
  which stays reported beside as a property of the instrument. Its role (held-out) is unchanged.
- `targets-2.yaml`: P8_pre_post's entry gains a `scored_as` block (key, band, harness, decision). Its own band field
  stays the source's observed band.
- **The band's re-derivation.** The draft of this record asked for a blind re-derivation before it applies. One exists:
  `model/reviews/2026-11-05-blind-band-P8.yaml` (a blind agent, full read of Tables 7.7 and 7.10), which divides each
  grade's r by that grade's own fall and spring reliabilities and gets [.872, .922]. The decided band, [.867, .937],
  pairs the lowest r with the highest reliability and the highest with the lowest: a looser envelope that contains the
  blind band. The decided band is applied as decided; the blind band is recorded here beside it, for the maintainer.

**Checks.** Fast tier, reference regenerated (`--update-reference`; this pass's approval): the reference gains exactly
three statistics (`P8_rel_pre`, `P8_rel_post`, `P8_pre_post_dis`) and no other of its 376 changes; RULE, BASE,
IDENTITY (379 of 379 exact), PLANTS and TARGETS 43 of 43 pass. The fast tier's own target list still reads the observed
`P8_pre_post` against `targets.current()`'s [[sealed], [sealed]] on its R5-off world, as before (no fast target was edited). The
state-estimator smoke passes unchanged. Readings recorded before this record stay as they were. The final calibration
(`model/diag/final_calibration.py`, stage C) reads P8_pre_post_dis on the final base as its guard.
