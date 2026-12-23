# Consolidation: which labile-to-durable transfer rule keeps taught gain at long gaps

> **SUPERSEDED, 7 Dec 2026: read this record as history, not as a verdict.** The readings below were taken before
> LearnerSim #445 and #446 fixed the switch's rules: CHAINC's and DOL's share depended on how often the simulator reads
> memory, and SLEEP could raise the share kept. The arms using those rules (CC, DG and SL) are superseded, and with them
> the comparison among the arms and the verdict `ADOPT S7-CC0.03`; no consolidation rule was adopted into the release
> base. A new reading of every arm, on fresh seeds and on LearnerSim 531a473 (#446's merge) or later, is planned; it is
> not part of learning-model-2026 1.1.0, and it is not in this record. (650ff54, #445's merge and the commit the
> research release pins, does not hold #446's fix to DOL.) The arm BASE, with the switch off, is
> unaffected by the fixes, and it is the only arm the research release reads (Section 7.2 of its paper). One value in
> "What was asked" below is from spent seeds before this study: the course arm's .37 at 180 days; on this study's fresh
> seeds BASE keeps .379 (`out/consolidation.json`), printed .38 in the paper.

Started 7 Dec 2026.
- Registered in `consolidation.py`'s docstring. Fresh seeds: reading 456-465, spares 466-467.
- Memory read: MEMORY.md. Methods review: METHODS-REVIEW.md.
- Registered at f1e20e17e9 and read on fresh seeds 456-465 (`out/consolidation.json`).
- **Verdict: `CONSOLIDATION: ADOPT S7-CC0.03`.** The adopted rule is CHAINC: each labile fall gives min(1, .03 S) of
  itself to the durable part, conserving strength, with G9_M1_S1 7 d.
- Many arms qualify, and the tie-break separates the leaders narrowly. The rivals are listed under "Reading".
- **Not adopted into the release base yet.** On the tuned targets every consolidation rule is worse than BASE: 20 of 28
  in band for the adopted arm, 21 for SL and for RT, 22 for BASE. The adopted arm takes G1R_pap out of its band, and that
  move is real (paired −.020, se .0085). See "Tuned targets". No LearnerSim pull request was opened; the branch is
  handed to the release session.

## What was asked
On the LearnerSim release base, almost all of a lesson's gain sits in G9 M1's labile trace, and the trace is lost once
its stability has passed. The course arm keeps .55 / .37 / .21 of taught gain at 90 / 180 / 365 d. Semb & Ellis's
Table 2 puts those values at .53-.86 / .49-.81 / .42-.70.

The question: which rule for moving labile strength into the durable part lets the base keep a sourced share at 30, 90,
180 and 365 d without breaking the short-gap targets? Those targets are:
- the 1d-referenced pooled band;
- Rohrer & Taylor's short gap;
- the battery's B2 (spacing) and B8 (productive failure).

The rules tested:
- **SL**: per-night (sleep) transfer.
- **RT**: retrieval-gated transfer.
- **DG**: degree-of-learning scaling.
- **CC**: CHAIN's share with conserving bookkeeping.
- **Rivals**: Part B's CHAIN, SPLIT and C6 arms.

## Driven check: CHAIN double-counts
CHAIN (G9_TT 1) keeps a share of each labile fall in theta but leaves the labile trace G whole. A retrieval after a fall
then restores G on top of the kept share.

Driven check, one learner and component, μ .03 (7 Dec):

| step | CHAIN | M1 alone |
| --- | --- | --- |
| one lesson | .101 → .601 | .101 → .601 |
| 30 days on | .534 | .278 |
| then one success | .790 | .534 |

After the success, CHAIN's .790 is above the lesson's own top.

This study's rules move the transferred amount T out of G. Theta rises by T(1 − ret), and a later retrieval restores only
G − T. The CC arm is CHAIN's share with that bookkeeping, so CHAIN against CC measures how much of CHAIN's long-gap
retention is the double count.

## Identifiability
A log of repeated items cannot separate durable memory from item-specific memory. Delayed answers on items not yet seen
can.

The simulator has no item-specific memory under G9, so its readouts do not mix the two. No corpus is read here.

The corpora below hold delayed re-encounters on a different item. The share comes from context-forgetting's positivity
files, SAME level 0:

| corpus | different-item share |
| --- | --- |
| EDM Cup 2023 | about .95 |
| ASSISTments 2012 | about .9 |
| Bridge 2006-07 | .88-.98 |
| XES3G5M | .87-.97 |

Whether those items were never seen before has not been computed for any corpus. That is the next step for a corpus
check, and it must use the not-yet-seen items only.

## Sources
METHODS-REVIEW.md, "The anchors": Semb & Ellis (1994) Table 2, p. 265, and Custers (2010) pp. 109, 116 and 122, re-read
against the Drive copies on 7 Dec.

## Design history (spent seeds 0-2)
Full numbers: the docstring's DESIGN HISTORY, `out/scan-spent-fc2edf9.json` and `out/scan-spent-e412139.json`.
- SLEEP as first built moved K x G of the latent trace each night, retrievable or not. One lesson's kept share then rose
  without practice: .331 / .265 / .429 / .517 at 30 / 90 / 180 / 365 d (S1 7, K .003). LearnerSim e412139 makes each
  night move K x G x ret. `checks/test_g9_cons.py` now refuses any rule whose kept share rises.
- DG reaches no long-gap band at any K tried.
- The registered grid:
  - SL: K .01 and .03 at S1 7 and 15;
  - RT: K .3 and .6 at S1 7, and K .3 at S1 15;
  - CC: K .01 and .03 at S1 7, and K .03 at S1 15;
  - DG: K .1 at S1 7 (expected NOT ADOPTED);
  - plus Part B's four rival arms.
- Feasibility (`out/feasibility.json`) passes. Every floor check can fail, and FLK_MECH recovers a planted rate to 2e-9.
- On spent seeds the 1d-referenced band barely moves with memory form: every arm is within .006 of BASE at 3-30 d.
  So A5 guards against harm but cannot tell the rules apart.

## Reading (fresh seeds 456-465; the 1d band on 456-463)
The floor passes:
- Part B's floor: FL1, FL_TH, FL_D, FLB2, FLC2, FLSG and FLLG.
- FLK_MECH: a planted SLEEP rate is recovered to 1.9e-9.
- FLK_READ: the SL arms rise with K. The lowest K sits .337 above S7's no-consolidation arm (se .0015), and the twin
  check fails as it should.
- FL_A5: a planted D(7d) −.03 fails A5, and BASE against itself passes.

The readouts are means over the seeds. The columns:
- **kept**: the course arm's share of taught gain kept at 30 / 90 / 180 / 365 d. The bands are 90 [.53, .86],
  180 [.49, .81] and 365 [.42, .70].
- **1d D**: the 1d-referenced pooled band's D at 3d / 7d / 14d / 30d. Every arm, BASE included, fails this band at 7d
  and 14d (curriculum composition), and A5 is "no worse than BASE".
- **sg**: the short gap, massed and spaced.

| arm | kept 30 / 90 / 180 / 365 | 1d D 3d / 7d / 14d / 30d | B2 g | B8 g (verdict) | sg | verdict |
|---|---|---|---|---|---|---|
| BASE | .792 / .550 / .379 / .213 | −.022 / −.084 / −.090 / −.086 | .26 | +.07 (FAIL, sign +) | .855 / .954 | the reference; fails A1 and A4 |
| **S7-CC0.03** | **.820 / .671 / .594 / .530** | −.022 / −.083 / −.090 / −.086 | 1.12 | +.02 (PASS) | .610 / .902 | **ADOPT** (tie-break distance .092) |
| S7-SL0.03 | .874 / .766 / .666 / .554 | −.023 / −.085 / −.091 / −.087 | 1.12 | +.03 (FAIL, sign +) | .614 / .909 | qualifies (distance .103) |
| S7-CC0.01 | .804 / .648 / .576 / .521 | −.023 / −.084 / −.090 / −.087 | 1.17 | +.02 (FAIL, sign +) | .567 / .878 | qualifies (.118) |
| S7-SL0.01 | .814 / .666 / .577 / .495 | −.023 / −.083 / −.090 / −.085 | 1.18 | +.03 (FAIL, sign +) | .571 / .882 | qualifies (.140) |
| S7-CH0.03 (Part B) | .914 / .800 / .694 / .580 | −.022 / −.083 / −.090 / −.086 | 1.06 | +.04 (FAIL, sign +) | .653 / .933 | qualifies (.226) |
| S15-C6-0.3 | .821 / .647 / .627 / .627 | −.021 / −.079 / −.085 / −.079 | .65 | +.04 (FAIL, sign +) | .737 / .926 | qualifies (.233) |
| S15-SL0.01 | .829 / .682 / .592 / .506 | −.023 / −.084 / −.090 / −.085 | .65 | +.04 (FAIL, sign +) | .746 / .931 | qualifies (.239) |
| S15-CC0.03 | .825 / .669 / .587 / .526 | −.022 / −.083 / −.090 / −.085 | .61 | +.06 (FAIL, sign +) | .778 / .944 | qualifies (.290) |
| S15-SL0.03 | .880 / .770 / .670 / .556 | −.022 / −.083 / −.089 / −.087 | .60 | +.06 (FAIL, sign +) | .787 / .948 | qualifies (.307) |
| S7-RT0.3 | .855 / .686 / .559 / .455 | −.022 / −.084 / −.090 / −.086 | .93 | −.46 (PASS) | .676 / .930 | qualifies (.329) |
| S15-CH0.01 (Part B) | .908 / .789 / .682 / .569 | −.022 / −.083 / −.090 / −.085 | .62 | +.05 (FAIL, sign +) | .777 / .950 | qualifies (.333) |
| S7-RT0.6 | .885 / .742 / .624 / .512 | −.022 / −.083 / −.090 / −.085 | .49 | −.90 (PASS) | .822 / .966 | qualifies (.399) |
| S15-RT0.3 | .860 / .692 / .563 / .456 | −.022 / −.083 / −.090 / −.085 | .47 | −.23 (PASS) | .810 / .953 | qualifies (.506) |
| S7-DG0.1 | .760 / .509 / .350 / .208 | −.023 / −.083 / −.090 / −.085 | 1.14 | +.03 | .581 / .878 | NOT ADOPTED (A4 at 90, 180, 365 d) |
| S7-SP0.45 (Part B) | .828 / .632 / .493 / .395 | −.023 / −.084 / −.091 / −.086 | .79 | +.01 | .794 / .944 | NOT ADOPTED (A4 at 365 d) |

The rule families: SL, RT and CC qualify; DG and SPLIT do not; CHAIN and C6 qualify.

**What the reading says.**
- Consolidation repairs the long gap, and it does so without breaking the short gap, B2 or the 1d band. Three rules do
  it at S1 7 d: CC, SL and RT.
- The tie-break separates CC .03 (.092) from SL .03 (.103) narrowly. The evidence does not settle the mechanism. The
  pull request names SL and RT as rivals.
- B8 (productive failure, registered sign − or 0) fails with a positive sign at BASE and at most arms. CC .03 passes
  it, but its interval [−.002, +.040] straddles 0. RT moves B8 to the right sign.
- **The size of CHAIN's double count.** Read paired by seed, S7-CH0.03 keeps more than S7-CC0.03, the same share with
  conserving bookkeeping. At 30 / 90 / 180 / 365 d the excess is +.094 / +.129 / +.100 / +.049 (se ≤ .0005). That much
  of Part B's adopted arm's long-gap retention is strength the double count created.
- Kept at 30 d (reported, no verdict): .820 for the adopted arm. Semb & Ellis's two 5-week studies read .805 and .59.
- The one-lesson B6 arm keeps .587 / .581 / .546 / .505 under CC .03 at 30 / 90 / 180 / 365 d, against BASE's
  .523 / .161 / .027 / .001.

**Seeds.** 456-465 are spent. The spares 466-467 were never run and are retired with the block (`holdout.yaml`).

**Compute.**
- Readouts and band jobs ran on three rented machines (`rent_cons.py`). The first launch stopped itself: its 1d-band
  identity check required bit equality, and the band's D differed at 1e-16 between numpy builds. The check now
  allows 1e-9 relative.
- The battery readout identity matched exactly, and the 180 dose records agreed across shards.

## Tuned targets (after the reading; not part of the registered verdict)
`targets_check.py` reran the release base's tuned-target readouts (TGT, PAT, W423, KA; the seeds the release uses) for
BASE, the adopted arm and the two named rivals. The tree was LearnerSim `consolidation`. BASE and ADOPT ran at e412139.
SL and RT ran at 5cb9afa, the fix for fractional calendar days that touches only SLEEP and RETR.
`rescore_3b3c.py --new e136119 --no-attribution` scored each arm. That is the registry Part B used; origin/main's
registry raises SealedValue (D0068). The out files are `out/targets-check*.json`.

| arm | tuned in band (of 28 scored) | left the band against BASE | came in | statistics moved > 2 SE (of 449) |
|---|---|---|---|---|
| BASE | 22 | | | |
| S7-CC0.03 (ADOPT) | 20 | G1R_pap .037 → .017 (paired −.020, se .0085, real); V8E_r_value_pre .272 against its edge .271 (paired +.003, se .007, not real) | | 85 |
| S7-SL0.03 | 21 | G1R_pap → .018 (−.020, se .010); V8E_r_value_pre .279 (+.009, se .011) | BF1_context (−.017, se .035, not real) | 81 |
| S7-RT0.3 | 21 | V8E_r_value_pre .289 (+.019, se .014) | | 78 |

The other rows outside the band are the same six for every arm as for BASE. Under RT, V8E_r_effort_pre moves further
above its band (+.022, se .005).

Rows that move for real but stay in band include P13_summer_loss: −.037 (ADOPT), −.080 (SL), −.095 (RT). Each rule keeps
more over the summer, which is the mechanism working.

**Reading.**
- No rule passes "nothing worse", so none is adopted into the release base by this study.
- The cost is small, and it sits on G9 M1's tuned pre-test rows (G1R). Those were tuned on a base that had no
  consolidation.
- Whether a retune with G9_CONS on recovers G1R_pap is a release-base question, and it is handed to the release session
  (`../whole-model/out/audit/consolidation-handoff-2026-12-07.md`).
- RT costs no G1R row, but it costs V8E_r_value_pre (not real) and moves V8E_r_effort_pre further out (real). It is the
  rival a retune should try alongside CC.

