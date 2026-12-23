# Row 26 on B1: the design advice re-read on the V1 release base

Script `model/diag/row26_b1_advice.py`; its docstring is the pre-registration, committed alone before any
run. No amendments. The one new thing is the base: B1 (`release_base.REL` at that commit, equal to world.py's
defaults). Readouts unchanged: row 26e's e19 readout (row 108's statistic: g = paired difference / pooled learner SD
per seed, I3 = g +- 3 SE over seeds, margin .05 SD) for E1-E9, row 426's design-b readout at N 1600 for E7 (the advice
tests' E7 since 25 Nov), and row 405 re-read's readout for E10. 31 spent seeds (0-31 less 12), N 400. The clone
applies row 115's SLOT_TAU patch as row 26e did, with its file headers rewritten to this repository's layout (inert at
default). Development evidence on spent seeds. Compute: 322 jobs, 3 local workers, 40 min wall, no failures.
Aggregates only: `report.json`.

**ROW 26-B1: FLOOR PASS.** FA1 every record ran on B1 (GAMMA_R .5); FA2 the label plants read as registered
(negations flip E1, E2, E3, E8, E10; E9 +-.10 reads ARM / REFERENCE AHEAD; E7 -.30 and its negation; the verdict
machinery); FA3 FACT_G_STAB 30 leaves E1-E9 bit-identical on seeds 0-7; FE7 the advice plant (R188_NOHALF 0) reads
CHANGES at E7 (D -.140, SE .0062), N took, N 400 reproduces the e19 records' E6 and E7 g exactly, B1 under a second name
equals B1; FE10 NOTICE_0 x2 inert on 31 seeds, every switch took, planted spacing +-.30 logit shifts g by +.453 and
-.450 (I3 clear of 0; raw-d shift equal to the expected shift), the inert control +.013 against a tolerance of .116.
Row 426's deranged control is printed beside and not counted (it telescopes to 0 by construction).

Row 108's no-difference plant (F3) passes on E1-E9 and fails on E10: E10's seed SE (.0387) is too large for a .05
margin to be resolved (centred I3 lower end -.066, power .07), so by the registered rule E10 reads
**PLANT TOO SMALL AT THIS MARGIN: NOT READ**. The code's own label is SETTLED FOR ADVICE: ARM AHEAD at g +4.258, 85
margins from 0; the failure is about resolving a difference of .05 near zero, not about the sign of E10.

| | B1 g [I3] | B1 class | row 26e g | row 26e class |
|---|---|---|---|---|
| E1 spaced retrieval - massed practice, 30 d | +0.366 [+0.347, +0.385] | ARM AHEAD | +0.263 | ARM AHEAD |
| E2 the same, quitting off | +0.316 [+0.303, +0.328] | ARM AHEAD | +0.210 | ARM AHEAD |
| E3 massed restudy - massed practice (retrieval) | -0.462 [-0.492, -0.432] | REFERENCE AHEAD | -0.422 | REFERENCE AHEAD |
| E6 worked-then-faded - problem solving | +0.062 [+0.048, +0.076] | OPEN: SIGN CLEAR, SIZE NOT SETTLED | +0.033 | NO MATERIAL DIFFERENCE |
| E7 the same, top tercile (design b, N 1600) | +0.031 [+0.018, +0.044] | NO MATERIAL DIFFERENCE | +0.035 (N 400) | OPEN: SIGN CLEAR |
| E8 leaderboard - none, curriculum attempts | -0.073 [-0.089, -0.057] | REFERENCE AHEAD | -0.070 | REFERENCE AHEAD |
| E9 leaderboard - none, immediate | -0.003 [-0.027, +0.021] | NO MATERIAL DIFFERENCE | -0.003 | NO MATERIAL DIFFERENCE |
| E10 game-based mastery - one-session drill, 30 d | +4.258 [+4.142, +4.375] | PLANT TOO SMALL AT THIS MARGIN: NOT READ (code label ARM AHEAD) | -0.012 | NO MATERIAL DIFFERENCE |

Sign of g equals the sign of the raw difference on every seed of every comparison; positive is the first design ahead.
E3's negative g is retrieval (massed practice) ahead of restudy.

**ROW 26-B1 ADVICE: CLASS CHANGES AT E6** (NO MATERIAL DIFFERENCE -> OPEN: SIGN CLEAR, SIZE NOT SETTLED; row 108's
next design: N 530 a seed on the 31 seeds), **E7** (OPEN: SIGN CLEAR -> NO MATERIAL DIFFERENCE; at N 400, beside, E7
reads +0.049 [+0.022, +0.076] OPEN: SIGN CLEAR, so the change is the N 1600 readout's resolution and B1 together),
**E10** (NO MATERIAL DIFFERENCE -> not read by F3; code label ARM AHEAD). E1, E2, E3, E8 and E9 keep their classes.

E10 beside: identical to row 405 re-read 2's base (b) (g +4.258491, SE .0387; B1 holds its R401_SDF 2, and the other
D0029-D0031 keys do not move E10), against (a) +4.916; row 26e's own design-d E10 readout on B1 gives the same g; KA-C08
ratio 1.602 [1.599, 1.605], inside the source band [1.2, 2.5].
