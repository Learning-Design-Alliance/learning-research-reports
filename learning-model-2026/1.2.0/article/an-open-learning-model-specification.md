---
status: published 2026-12-23
release: learning-model-2026 v1.2.0
venue: learning-wiki research release
placeholders: 0
---

# An Open, Bottom-Up Simulator of Learning

**David S. Porcaro**, Learning Design Alliance

LearnerSim version 1 · research release

*Research and writing carried out with Claude Code (Claude Opus 5.5, Anthropic). See [AI use](#ai-use).*

---

## Abstract

We built LearnerSim, an open, bottom-up simulator of learning in which every process is an explicit equation. Like a
climate model, it couples models of separate processes (memory, skill, motivation, behavior and how learning is
observed) into one simulated learner, and judges the whole by whether it reproduces published findings, each within a
range taken from its source. Version 1 starts with school mathematics at ages 8 to 11; other subjects and ages are
untested. From version 1.2.0 this release reports its results as study cards, one per study, and argues 19 claims from
them, each with a certainty rated from its evidence. Six claims are rated moderate, ten low and three very low; none is rated high,
because each is marked down at least once, most often because it reads the simulator or small stated worlds rather than
learners, reads one corpus, or rests on seeds or data already used. On the release base, the
calibrated model reproduces 26 of the 32 tuned findings its calibration scores and the registered result of seven of
the eight scored designs with a published answer, but these are fits or diagnostics on seeds already used and are rated
low. It does not
reproduce the spacing effect on simulated adults: the advantage of spaced practice at one week is +0.006 to +0.024
standard deviations against the source's .617, and the simulated adults do not reach the accuracy on the first problems
that the source's learners had, so the test is not read as the source's. On held-out tutor logs, LearnerSim's estimator
of what a learner knows (E3) left no detected drop in accuracy after a break of a day or more (+0.003 [−0.003,
+0.008]), where Best-LR, a logistic model, missed a drop of −0.063 [−0.068, −0.058]. When E3's estimate is stated as a
mastery claim, the claims over-promise: at issuance the share of claimed learners who meet the cut falls short of the
claims' mean posterior mass by +0.069 [+0.064, +0.072], more than the tolerance of .05 that the guarantee needs. A
different claim, about tasks that do not announce the component they need, keeps its promise within tolerance on fresh
simulated worlds when it is read through a model of lapses with recency, learner and component terms; it reads
another estimand and does not repair the shortfall at issuance, and among learner-components next to a component
taught earlier it is issued for only 0.7%. Exact results in small stated worlds, several of them proved in the Lean
proof assistant and shipped with the simulator, show that the records a tutor commonly keeps cannot separate some
distinctions a design depends on: whether a skill needs both of its prerequisites or either one, when the curriculum
offers it only after both; a spillover from one domain to another and a common cause of both, in a log read at one lag;
and the effect of help that learners choose for themselves. They also show that a gain in forecasting the next answer
is not evidence of transfer or of mastery. In those worlds an assigned order, a second lag, assigned help or a pretest
separates them; in a LearnerSim simulation of seven observation designs, the assigned order was the weakest, no design
separated a gate's form at all, and none separated a prerequisite's direction at 1,500 learners. These results are for the simulator, the stated worlds and the corpora named, and the cards state each one's limits. We release version 1 with its code, the cards and the claims,
the evidence and rival explanations recorded for each process model, and its register of known limitations, so that
others can help refine and test its parts.

## Changes in version 1.2.0

Version 1.2.0 is a new version of version 1.1.0 of this release (<https://doi.org/10.5281/zenodo.24987476>), which
was itself a new version of version 1.0.0 (<https://doi.org/10.5281/zenodo.24693808>). It reads the simulator's code
as released in LearnerSim 1.2.0, on version 1.1.0's release base with one setting corrected. The changes follow.

**The results are study cards, and the article argues claims.** Versions 1.0.0 and 1.1.0 reported each analysis in a
results section with its tables. From this version the studies it reports, with the exceptions that Section 4.10 names,
have cards: pages generated from each study's own records that state, where the study recorded them, its question, the
result it registered in advance and the verdict string that result would print, what it observed with its interval, its
verdict, the decision it led to, its deviations from the registration and its limits. Section 5 no longer reports
studies. It states 19 claims, argues each from the cards that bear on it, and cites every claim and card by its
identifier (Section 4.10). A claim's certainty is rated from its evidence, on a scale of four rungs, and the rating and
its reasons are quoted, not restated in stronger words. The threats to validity cite the release's register of known
limitations by identifier (`LIM-` followed by a number). The cards, the claims and the registers are frozen for this
version in a snapshot that ships with it (Section 9).

**What is carried from version 1.1.0, and what is not.** Four of version 1.1.0's results are claims of this version.
Two, the count of tuned findings inside their bands and the known-answer battery, were read on the 1.1.0 base and have
been read again on this version's release base, because a corrected setting changes it (below); both moved. The other
two, the knowledge-tracing model's result after a break in flight 2 and its ranking on EDM Cup 2023, were read on tutor
logs rather than on the simulated world, and are carried unchanged. The readings made
on version 1's base are not results of this version: the held-out read and the fingerprints, the sort of rival forms,
the design advice and the world ensemble. They remain in versions 1.0.0 and 1.1.0, where they are reproduced, and this
version cites them only as those versions' results. In particular, version 1.1.0's statement that no rival form
reversed a design recommendation, and its count of held-out findings inside their bands, are not claims of this
version, because both were read on version 1's base and neither has been read on the base this version ships on.

**The simulator's code changed, and one setting of its release base was corrected.** The simulator is cited at commit
320fc29, the head of LearnerSim's release branch for 1.2.0, which holds every correction made to the simulator before
this version was released. Its code is that of commit 3ee7025, where the results of Section 5.1 that read a delayed
check on the release base were run again. After it, 7741750 only regenerates the appendix of process-model entries
(Appendix A), and 320fc29 only rewords comments in `model/world.py` and in one Lean file and rebuilds the two files made
from them, the model explorer page and the appendix's record of that file's hash; no line of code changes. The re-read behind CLM-lesson-encoding-form reads only immediate checks, which D0079 cannot
change, and stands at ba917a6, whose code 320fc29 holds unchanged apart from D0079's end of the day and the appendix. The
release branch reached 3ee7025 in four steps: ba917a6 merged every correction made on the development branch; its
successor 254685d corrects only the text of a decision record; cd94c79 adds proofs to the simulator's library of Lean
proofs (the proofs Section 5.4 cites) and a line to its changelog, and changes no other file; and 3ee7025 corrects how
the design evaluator reads a delayed check (decision D0079, below). Its release base keeps version 1.1.0's switches and default forms, so its digest (`c6e49e9e1f3fa037`, which
covers the switches only) is unchanged, but one setting it reads was corrected. The week-to-week persistence of how
much support a simulated student perceives from the teacher, relative to the class, is now .976 (LearnerSim decision
D0076). Its source reports a correlation of .41 between grade 5 and grade 6, a school year of 36 weeks apart (Lazarides,
Gaspard & Dicke, 2019), and .41 to the power 1/36 is .97554, which rounds to .976; version 1.1.0 read .975, a value
rounded twice. The setting changes the simulated learners' motivation, and through it what they practice, so the
simulator's fast check was given new reference outputs, and the results of Section 5.1 that had been read on the base
before the correction were read again on the corrected base. Each result that moved is listed under "Results that moved
since version 1.1.0" below. The simulated results of Sections 5.2 and 5.3 had been read on the base before the correction as
well: the cards behind the four mastery-claim claims of Section 5.3 read worlds at LearnerSim commit 2131b4a, and the
card behind the general factor's share of what a learner knows (Section 5.2) read worlds at commit e78b272, both of which
hold the earlier setting, .975. All twelve of those cards were run again at 254685d, on their registered seeds and with
their floors, and their results are the ones this version prints (LIM-0062, fixed). One of them had failed its own check
of the grid it integrates over (it read the transient state on a grid that stopped short of the values the simulated
learners reach) and was run again with the grid widened, so its verdicts, all invalid before, can now be read. Two
verdicts of claims changed, and both are listed below. A second
setting rounded twice (`R56_POT`, .11248 where the figures of its source give .11257) is left for a later version,
because it moves another process model and needs its own review of bands. One
default changed as well: the simulator now reads an unannounced mastery claim with the lapse model of Section 5.3
(LearnerSim decision D0075), which changes what a mastery claim says by default but not the simulated learners. Every
other change since version 1.1.0 is a switch or option that is off by default, a record, a check or the formal
specification. The settings registry grew from 583 to 624 entries, each added one behind such a switch. Nine targets
that a fit on the 1.1.0 base already used are now recorded as tuned rather than diagnostic, a correction of the record
that leaves the fit unchanged, so the target registry this version pins holds 51 tuned, 45 held-out and 65 diagnostic
targets of 161 (Section 4.3).

**The design evaluator now ends the last day of practice before a delayed check.** When the simulator's design
evaluator (Section 4.5) reads a design at a delay, it copies the simulated world after the last session and lets the
copy forget up to the day of the check. Before LearnerSim 1.2.0 it did so without first ending the day of that last
session: the steps that close each simulated school day (among them the one that records how much a learner had
learned, which sets the floor that forgetting falls toward, and the transfer of the day's learning to the long-lasting
store) were skipped for that day, so a delayed check forgot the last day's learning toward an older, lower floor. The
interleaving check behind the tuned finding `IL1_d1` read its delayed tests the same way. LearnerSim 1.2.0 ends that day
first (decision D0079). The correction acts only on the copy a delayed check reads, draws no random number and does not
move the simulated clock, so no reading taken at the end of a session changes. Every result of this version that reads
a delayed check through the evaluator or the interleaving check was read again with it, on the same seeds: the
known-answer battery (B2 and B8 moved; the table below), the tuned findings (only `IL1_d1` moved, from .5048 to .5052,
still .005 below its band), the occasion check of Section 7.4, and the two studies of spacing on simulated adults behind
Section 5.1 (below). The readings of Section 7.2 on version 1.1.0's base were taken on the 1.1.0 code, which is not
rewritten; they were read again on that code, on the same seeds, with the last day ended in the same way: the course
keeps 0.80, 0.56, 0.39 and 0.22 of its taught gain at 30, 90, 180 and 365 days, where version 1.1.0 printed 0.79, 0.55,
0.38 and 0.21, and the dose-matched spacing reading is 0.22 [0.21, 0.23], where it was 0.26 [0.25, 0.28]. No verdict
class, count or certainty rating changed.

**A source the simulator's records quote was rescored.** The simulator's records quote the program's own study of how
mathematics anxiety and self-efficacy interact with an item's demand on the 2022 Programme for International Student
Assessment (PISA). That study had scored 15 of the mathematics items, whose codes have two digits, wrongly. Scored by
the codebook of the Organisation for Economic Co-operation and Development (OECD), the interaction of anxiety with item
demand is −0.011 [−0.016, −0.007], where it had been −0.021, and that of self-efficacy with item demand is +0.005
[+0.000, +0.010], where it had been +0.036. The correction changes the registry and the appendix of process-model
entries that ship with the release (Appendix A), but no setting reads these values and no other number in this article
depends on them. It is published as a new version rather than as an erratum because it changes a number the shipped
records state.

**Results that moved since version 1.1.0.** The corrected setting moved the tuned-finding counts and the known-answer
battery, the two results carried from version 1.1.0 that were read on the release base. Each is listed here with the number version 1.1.0 printed, the number this version prints, and the cause. The
simulator was run on the same seeds with the same scoring rules, so the corrected setting and the evaluator's correction
described above (D0079) are the only differences between the two readings of the known-answer battery. The count of tuned findings also differs because the simulator's
readout now computes four tuned findings it could not compute when version 1.1.0 was read.

| Result | Version 1.1.0 | Version 1.2.0 | Cause |
|---|---|---|---|
| Tuned findings inside their bands, on the registry this version pins | 27 of 28 | 26 of 32 | D0076; four tuned findings are newly computed by the readout |
| The same 28 tuned findings | 27 of 28 | 24 of 28 | D0076 |
| The same 28 tuned findings, under the bands set before the prediction-interval bands | 22 of 28 | 22 of 28 | D0076 changes which findings fall outside, not how many |
| The same 28 tuned findings, recounted under prediction-interval bands at the estimated between-study variance | 26 of 28 | 25 of 28 | D0076 |
| Known-answer designs giving their registered result | 6 of 8 | 7 of 8 | D0076 |
| Spacing at equal dose (B2), standardized difference | +0.026 [−0.005, +0.058], no detectable effect | +0.036 [+0.018, +0.054], registered result given | D0076; D0079 |
| Productive failure (B8), standardized difference | +0.055 [+0.027, +0.082], wrong sign | +0.034 [+0.016, +0.052], wrong sign | D0076; D0079 |

The intervals in the table are 95% intervals over the ten seeds, as in Section 5.1. On the 28 tuned findings that
version 1.1.0 scored, three more now fall outside their bands, each by less than .01: the association of
performance-avoidance goals with achievement (`G1R_pav`, −.291 against a lower edge of −.29) and the correlations of
effort and of value with prior achievement (`V8E_r_effort_pre`, +.326 against an upper edge of .32; `V8E_r_value_pre`,
+.278 against .271). The two correlations of effort and value read the model of motivation that the corrected setting
changes. B2's verdict changes because its interval no longer reaches zero; its estimate moved by
+0.010, inside version 1.1.0's interval, and remains far below its band of 0.4 to 1.5, so the battery still does not
reproduce the size of the spacing effect (LIM-0018).

The three studies on simulated adults behind the two new claims of Section 5.1 were first read on the base before the
correction, and they were read again on this version's release base, on the same seeds, because the simulated
schooling that builds the adults reads the corrected setting; they were read a third time, on the same seeds, once the
evaluator ended the last day of practice before a delayed check (D0079, above), and the figures here are from that
reading. No verdict class changed, but some verdict strings did. On
adults taught with the changed lesson form, the spacing verdict changed from spaced practice above heavy-massed practice
to spaced practice not distinguished from it, under the registered readout and under the source's readout read beside
it alike (below). On the adults built by schooling, productive failure (B8) is now
in its range in one of two cells, where it was in none, and on the coursed adults the cell with the best one-week
spacing effect is now the release lesson, where it was the changed lesson; on the uncoursed adults it is the release
lesson, as before. On the adults built by schooling, coursed and uncoursed, the one-week
spacing effect was +0.009 to +0.034 across the four populations and is now +0.006 to +0.024; on the uncoursed
school-built adults alone it is now +0.023 to +0.024. On adults taught with the changed lesson form,
the gain in first-problem accuracy over the release lesson was +0.097 [+0.042, +0.153] and is now +0.093 [+0.046,
+0.139]. On those adults the one-week spacing effect was +0.025 [+0.007, +0.043] and is now +0.005 [−0.021, +0.031], so
spaced practice is no longer shown to beat heavy-massed practice at one week there, and at four weeks it is +0.006
[−0.021, +0.033], so it is not shown there either. The cards give the current readings and record the earlier ones.

The twelve cards behind the claims of Sections 5.2 and 5.3 were run again on the corrected base, on the same seeds, so
the corrected setting is again the only difference between the two readings, except on the card on the day's transient
state, whose profile grid was also widened (the last row of the table). Two claims' verdicts changed. The general
factor's share no longer has a test that can be read, because the floor for early speed now fails: on a world built
with the effect the test's correlation was +.524 (p .099), short of the registered p of .05, so the test did not detect
the planted effect. The descriptive correlation is −0.307 [−0.427, −0.188], and the register now rates that claim very
low. And a curriculum that mixes earlier components into practice after each switch (S30) is no longer recommended,
because its lapse model, refitted on the corrected training worlds, did not converge and gives a coverage no higher
than the status quo's (the paired difference's interval includes zero); a diagnostic run after the reading, applying
the reader fitted at the first reading to the new worlds, gives the old result. A standard repair registered before
it ran, a penalized fit, did not converge either, so the recommendation is withdrawn (Section 5.3). The other cards kept
their verdict classes. The table gives each card's headline numbers that moved, and the cards give every other number
that moved. Some verdict strings changed as well. On the
sources of the claim tail, the exact curve no longer finds the named parts a source. On the evidence-record fields of
a mastery claim, two fields are no longer read because the null world of their detection floor is not centred: the
recent-conflict field (V6c), which was read with its sign reversed, and the sparse-evidence field (V1), which was read
as carrying information (V1 was first read at the corrected base because of a fault in the card's reading code, since
fixed; the card records it). On the pruning rules, the floor for the forest functionals now passes, so two rules (R1
and R3) are read as leaving a forest distinct from one-store decay's, where every such verdict was unanswerable. And the
card on the day's transient state, whose verdicts were all invalid, now gives them (Section 5.3).

| Result | Read before the correction | Version 1.2.0 | Cause |
|---|---|---|---|
| General factor's share and early learning speed (Spearman ρ) | does not predict, −0.364 [−0.588, −0.140] | unanswerable: the floor fails (ρ +.524 on the world built with the effect, p .099); descriptive ρ −0.307 [−0.427, −0.188] | D0076 |
| Mixed practice after a switch (S30), gain in unannounced-claim coverage | .065 [.062, .069] against .027, S30 recommended | .027 [.025, .029] against .029, difference −0.0013 [−0.0034, +0.0005], no design recommended | D0076; S30's refitted lapse model does not converge, nor does the registered repair; recommendation withdrawn |
| Scoped mastery claim, shortfall at issuance (ε, P4-FC) | +0.068 [+0.065, +0.072] | +0.069 [+0.064, +0.072] | D0076 |
| Noise-corrected 10-draw probe share less the 400-draw reference share, at first crossing | +0.009 [+0.002, +0.016] | −0.007 [−0.013, −0.001]: the sign changed; the correction still does not recover the reference | D0076 |
| Held-out dominance gap | −0.1051 [−0.1091, −0.1011] on 22,528 | −0.1035 [−0.1075, −0.0994] on 22,126 | D0076 |
| Decisions on which the grid differed from the rule on posterior mass | 7 of 970,572 | 8 of 970,314 | D0076 |
| Share of E3's miss on the claim day that announcing the component removes | +1.031 | +1.030 [+1.020, +1.039] | D0076 |
| E3-A12's shortfall at issuance on fresh seeds, unannounced truth (ε, first crossings) | +0.298 [+0.287, +0.307] on 9,733 | +0.295 [+0.286, +0.305] on 9,514 | D0076 |
| Unannounced claims read through the lapse model (LAPSE-RLC), ε on the claims with a taught neighbor | −0.030 [−0.046, −0.009] on 343 | −0.054 [−0.071, −0.043] on 234 | D0076 |
| LAPSE-RLC's coverage over all eligible learner-components | .127 [.123, .131] | .123 [.120, .127] | D0076 |
| Share of learner-components with a taught neighbor that LAPSE-RLC claims | .009 | .007 | D0076 |
| E3's left-out variance at its claims (logit², with the card's sd) | 1.159 (sd .039) | 1.136 (sd .034) | D0076 |
| Share of E3's left-out variance in the claim tail that its named parts remove | .29 [.26, .32] | .27 [.24, .30] | D0076 |
| One-format field (V3): marked claims' shortfall less matched unmarked claims' (Δ) | −0.033 [−0.051, −0.014] on 2,139 marked | −0.038 [−0.058, −0.017] on 1,892 marked | D0076 |
| E3's left-out variance with the day's transient state, less without it (logit²) | invalid (grid check failed) | −0.287 [−0.328, −0.247]: removing the state raises it | VGRID widened from 0–3 to 0–5; D0076 |

The intervals in this table are the cards' own, as each card's registration defines them. The full list, one row per
card with every number that moved, is in the cards, each of which keeps its first reading as superseded.

**The record of the corpora was incomplete.** Table 1 of versions 1.0.0 and 1.1.0 was said to list every corpus the
results depend on, and it did not. Both left out Eedi, and version 1.1.0's left out
ASSISTments 2015 as well; Section 7.5 gave EdNet KT1 as not used although two
report-only targets were computed from it, and the text did not say that some targets were computed by the program
from public corpora and were not published findings. Version 1.1.0 also did not say that its fit of practice accuracy had
aimed at ranges computed from corpora. Both versions said that the TIMSS 2023 Longitudinal study was the only corpus of
learners in the simulated range, although the provider of XES3G5M describes its learners as third-grade students, and both
said that the analysis behind the quitting curve shipped, which it does from this version. Sections 4.1, 4.2, 4.3, 4.8, 7.2,
7.3 and 7.5 are corrected. No band, setting, result or verdict changes: only the description of where these targets and
settings come from does.

**What is new.** Fifteen claims are new in this version. Two concern what the model reproduces on simulated adults: it
does not reproduce the spacing effect at one week, and a lesson form adopted outside the simulator, in the program's
studies, brings simulated adults to the accuracy the source's learners had (Section 5.1). Four concern the
knowledge-tracing model and the structure of what learners know, one of them how long a unit's evidence about a
learner stays informative, read on a corpus already used
in developing E3 (a development reading, whose half-life was reported rather than registered; a drift in the learner's
general level, as measured on this corpus, can produce a fall of this size with no fading, so the reading is not
evidence of fading by itself; Section 5.2). Four concern when its estimate may be stated as a mastery claim about a learner (Section 5.3). Five answer a new
research question, which distinctions about the structure of what learners know the program's observation channels can
separate, what may be claimed from what they cannot, and which designs separate them (RQ4, Sections 4.11 and 5.4). One
of them is a development reading of one half of a tutor's logs, a half already used in an earlier flight: it finds
that learners' first attempts at sets of skills they had not met together do not follow the conjunctive product of
their parts, because they were answered better, and were less tied to the parts, than in a simulated world that
follows that product on the same record.

## 1. Introduction

Research on learning has produced many well-replicated findings: retrieval strengthens memory more than restudy,
spaced practice outlasts massed practice, worked examples help novices and can hinder learners who already know the
material, and how much a child enjoys a subject and how well they do in it move together over the school years. Each
finding is usually explained by its own account and tested in its own experimental paradigm. In a classroom the
processes behind these findings act at once on the same learner: the practice that builds memory also tires the
learner, the error that corrects a misconception also lowers confidence, and what a child believes about their ability
changes how much they practice. An account that is right in isolation can be wrong once the rest of the learner is
present, and testing every combination of design, learner and time span in real schools is not possible.

Other fields that study systems too large, slow or complex to experiment on directly have answered this problem with
simulators. Numerical weather prediction represents the physical processes that drive the atmosphere, and its progress
is measured by the skill of its forecasts against the weather that then occurred (Bauer, Thorpe & Brunet, 2015).
Climate models summarize processes that act over a wide range of scales in a series of approximate submodels, and
adjust their uncertain settings so that the solution as a whole matches aspects of the observed climate (Hourdin et
al., 2017). Cosmological simulations follow the evolution of galaxies, modeling many physical processes over an
enormous range of scales, and modern simulations reproduce a large number of the observed properties of galaxies
(Vogelsberger, Marinacci, Torrey & Puchwein, 2020). Ecologists simulate individual organisms to see which assumptions
about their behavior produce the patterns observed in whole populations (Grimm et al., 2005), and population
geneticists simulate the genetic consequences of evolutionary processes whose interactions cannot be predicted
analytically (Hoban, Bertorelle & Gaggiotti, 2012). In pharmacology, physiologically based pharmacokinetic models
represent the organs and tissues of the body as compartments connected by the circulating blood, and are used to
predict drug exposure in populations such as children or patients with impaired liver function from the physiology of
those populations (Jones & Rowland-Yeo, 2013; Kuepfer et al., 2016). In each field the simulator lets researchers test
hypotheses, and in learning it would let them test instructional designs on simulated learners, where a live test is impossible, because of what data can be collected, what experiments can
be run at scale, or how many processes interact.

What such a simulator can claim is conditional. It can say what follows from its stated mechanisms: which of several
designs ranks higher, which designs are worth testing, what a theory implies when it is combined with others, and where
two accounts conflict. It cannot, on its own, establish that a design causes an effect in real learners, because every
result it gives depends on mechanisms that may be wrong or missing. That is why these fields treat uncertainty as part
of the model. Uncertainty arises in the settings of a model (parameter uncertainty), in its form, where rival
mechanisms could explain the same evidence (structural uncertainty), and in the observations it is compared with
(observational uncertainty). Calibration methods built for such models allow for all of these sources, including the
uncertainty that remains about the fitted settings and the model's own inadequacy, rather than treating one
best-fitting set of settings as known (Kennedy & O'Hagan, 2001). History matching rules out the settings whose outputs
are implausible given the observations and keeps every setting the evidence cannot exclude (Vernon, Goldstein & Bower,
2010; Andrianakis et al., 2015). Weather forecasting runs an ensemble of forecasts, started from perturbed estimates of
the current state and run with perturbed versions of the model, so that a forecast states its uncertainty rather than a
single answer (Leutbecher & Palmer, 2008). A model's result is then reported as the range across the alternatives the
evidence has not excluded.

A simulator is also validated against ground truth it was not built from. Climate modelers have argued that the
observations a model was tuned to should be documented, because tuning affects how far its results can be trusted, and
some keep the observed temperature record of the twentieth century out of tuning so that it can serve as an
independent evaluation (Hourdin et al., 2017). Pattern-oriented modeling judges a model by how many independent
patterns, observed at different scales, it reproduces from one set of assumptions, and treats a pattern it cannot
produce as a sign of a missing or wrong process (Grimm et al., 2005). Validation therefore rests on predicting
observations held out from calibration, and on known-answer checks, in which designs whose real effect is established
are run through the model to see whether it gives the published answer. Finally, a simulator does not replace
experiments. Where its advice depends on a mechanism that no study has tested, it identifies the experiment that would
decide the question, and the experiment's result then corrects the model. Simulation and experiment are paired, each
filling gaps the other leaves.

LearnerSim applies this approach to learning. It is a general, bottom-up, mechanistic simulator: each process of
learning is a process model with an explicit equation, the published sources for each of its terms and the rival
explanations recorded against it, and the process models are coupled into whole simulated learners whose behavior is judged
against published findings. Version 1, released here, is a first specification of that model, not a finished one. It
starts with school mathematics for children aged about 8 to 11, where data were at hand to build, calibrate and test it
(Section 4.1); the process models are not specific to that range, but other subjects and ages are untested. Its 29
process models are not all the processes by which people learn: they are the ones version 1 could state with an equation
and sources, and more will be added as further processes are identified, defined, measured and validated (Section 4.2).
The release contributes the specification itself, with how far each process model has been tested and where each setting
comes from; a calibration of the process models together against published findings; a test of the design advice against
rival forms of the process models; a test of the process model that estimates what a learner knows on held-out tutor logs; and
the code and records needed to check and extend all of these. The calibration, the test of the design advice and the
tests on tutor logs were made in versions 1.0.0 and 1.1.0 and are carried into this one; what this version adds is
listed under "Changes in version 1.2.0". A specification of this kind is useful whether or not
the model is right, because it shows which parts of learning theory can be stated precisely enough to simulate, which
settings rest on measurement and which on judgement, and which published findings the combined account cannot yet
reproduce. Later versions supersede it as evidence arrives.

Section 2 reviews the literature behind each research question, and Section 3 states the questions. Section 4
describes the simulator, how each process model is recorded, the calibration, the tests of rival forms and the tests on
held-out data, and Section 4.10 how the study cards and the claims are built and how a claim's certainty is rated.
Section 5 states the claims, one subsection per question, and argues each from the cards that bear on it. Section 6
discusses them, Section 7 sets out the threats to validity, Section 8 concludes, and Section 9 lists what the release
ships and how each result can be reproduced. Appendix A gives the full entry of every process model. Formal statements
of the methods sit beside the plain text as expandable blocks headed "Formally", and the section Formal notes lists
them.

## 2. Background

### 2.1 Simulated learners and how their parts are recorded

Running several learning processes together in one model is long established. A cognitive architecture such as ACT-R
states declarative memory with decay, procedural learning, perception and action as modules of one system, and tests the
system against many published findings at once (Anderson et al., 2004); Pavlik and Anderson's (2005) model of the
spacing effect is an ACT-R model. Simulated students in educational technology run a learner's acquisition of knowledge
as a program (VanLehn, Ohlsson & Nason, 1994), and SimStudent learns school algebra from examples and feedback
(Matsuda, Cohen & Koedinger, 2015). These models center on memory and skill. Some architectures also state motivation:
CLARION adds a motivational subsystem, in which drives give rise to explicit goals during an agent's interaction with
its situation (Sun, 2009). None of them states, in one simulation, the motivational, behavioral and measurement
processes that the separate literatures of Section 2.2 describe, with the sources and rival explanations of each
recorded beside it.

Simulation models in other fields have their own standards for recording what each part of a model is and how it was
tested. The ODD protocol (Overview, Design concepts and Details) is a standard way of describing an agent-based model:
a fixed order of sections that gives a consistent and readable account of the model's structure and of how it changes
over time (Grimm et al., 2006, 2010). Its second update extends it to other kinds of simulation model and adds sections
on the reasoning behind the model's design and on how its fitness for its purpose is evaluated (Grimm et al., 2020).
TRACE (TRAnsparent and Comprehensive model Evaludation) is a framework for planning and documenting what its authors
call a model's "evaludation", a word they make from evaluation and validation: the quality of the data used to build and
test the model, the scrutiny of its simplifying assumptions, the check that the equations and software implement it,
the comparison of its output with the data and patterns that guided its design and calibration, the analysis of how
its output depends on its settings and form, and the comparison of its output with data that were not used to build it
(Grimm et al., 2014).

### 2.2 The findings a model of learning must state

The findings a model of school mathematics learning must reproduce come from separate literatures. For knowledge and
memory, retrieval practice strengthens retention more than restudy (Roediger & Karpicke, 2006; Rowland, 2014), spaced
practice outlasts massed practice over a range of gaps and delays (Cepeda et al., 2008), and expanding schedules of
retrieval do no better than uniform ones (Latimier et al., 2021). An unsuccessful attempt to retrieve an answer can
improve learning of that answer when it is then shown (Kornell, Hays & Bjork, 2009; Richland, Kornell & Kao, 2009), an
effect that a meta-analysis of prequestions found smaller and less certain in children than in adults (St. Hilaire,
Chan & Ahn, 2024). Interleaving different kinds of mathematics problems improved fourth graders' later accuracy
(Taylor & Rohrer, 2010), and a meta-analysis found that interleaving helps more when the categories interleaved are
more similar to one another and hurts when the categories are learned through words, such as names, pronunciation
rules or translations (Brunmair & Richter, 2019). Worked examples help novices more than problem solving, and the
advantage shrinks or reverses as learners gain expertise (Kalyuga et al., 2001, 2003; Tetzlaff et al., 2025); problem
solving before instruction, which helps in many studies, slightly favored instruction first for students in grades 2
to 5 in a meta-analysis that broke the results down by grade (Sinha & Kapur, 2021). Prior knowledge predicts later
knowledge strongly but predicts how much a learner gains far less clearly (Simonsmeier et al., 2022). A new strategy
that a child discovers is adopted gradually and unevenly rather than at once (Siegler & Stern, 1998), and recognition
rests partly on familiarity, which behaves differently from recollection (Yonelinas, 2002).

For beliefs and value, how much a child enjoys mathematics and how well they do in it are linked through the primary
years (Garon-Carrier et al., 2016), and motivational variables decline on average across the school career (Scherrer &
Preckel, 2019). For the learner's state on a given day, the number of variables a person can relate at once is
limited, and accuracy falls steeply beyond that limit (Halford et al., 2005). For action, learners in tutoring systems
game the system by abusing hints and guessing (Baker et al., 2008; Muldner et al., 2011), students' fear of looking
incompetent predicts self-handicapping (Schwinger et al., 2022), and runs of errors predict quitting (Johansson et al.,
2024). For observation, a student's score on a performance assessment depends heavily on the particular task and
occasion sampled (Shavelson, Baxter & Gao, 1993). These literatures rarely test their accounts against one another's
findings, and their samples span ages from primary school to adulthood.

### 2.3 Calibrating a simulator of learners and judging it against findings

The distinction between verification and validation organizes how simulators are judged. Verification asks whether the
code computes the model it states; validation asks whether the model agrees with the system it represents (Sargent,
1992). Credibility scales grade a simulation on ordered levels of evidence of each kind, so that a model's claims can be
read against how far it has been tested (Babula et al., 2009). For simulated learners specifically, a systematic review
of their use in educational technology proposed a Turing-like test for judging whether simulated learners behave like
real ones (Käser & Alexandron, 2024).

History matching, introduced in Section 1, works in waves. A simulator that is slow to run is first replaced by an
emulator: a fast statistical model, fitted to a set of simulator runs, that predicts the simulator's output at settings
where it has not been run and says how uncertain each prediction is (Kennedy & O'Hagan, 2001; Andrianakis et al.,
2015). In each wave the
emulator is fitted to new runs, and a setting is ruled out when its predicted output is implausibly far from the
observations once the observations' own uncertainty, the model's known structural error and the emulator's error are
allowed for. The measure of that distance is the implausibility: the gap between the observation and the predicted
output, divided by the combined standard deviation of those three sources of error. A setting is usually ruled out when
its implausibility exceeds 3, a cutoff justified by the rule that any continuous single-peaked distribution holds at
least 95% of its probability within three standard deviations of its mean (Pukelsheim, 1994; Andrianakis et al.,
2015). What remains after the last wave is the set of settings the evidence cannot exclude (Vernon et al., 2010).
Separating the findings a model was fitted to from the findings it is judged against, ablating a process to see which
outputs depend on it, and calibrating with emulators are all established practice in these fields, and none of them is
claimed here as new.

A model of learners also has to say at which level each of its claims is made. What holds across a population of
learners need not hold within one learner over time (Molenaar, 2004), so a model built from findings about differences
between learners, and judged against them, does not thereby show that it describes how any one learner changes.

### 2.4 Rival explanations and the robustness of design advice

Pattern-oriented modeling uses observed patterns not only to fit a model but to contrast alternative accounts of the
same process: each alternative is built into the model, and the patterns it fails to reproduce count against it (Grimm
et al., 2005). Two approaches carry the same idea from explanation to decisions. The robust evaluation matrix judges an
instructional policy across several models of the student, rather than only on the model from which the policy was
derived, because a policy that looks best under one student model can do poorly under another (Doroudi, Aleven &
Brunskill, 2017). Robust decision making prefers a strategy that performs acceptably across an unweighted ensemble of
plausible models of the world over one that is best under a single model (Lempert, Groves, Popper & Bankes, 2006).

### 2.5 Estimating a learner's state from answer logs

A model of learners has to say what a learner knows, and the evidence is a record of answers, each a noisy and partial
view of a state that changes while it is observed. Models that estimate that state from answer logs, known as knowledge
tracing, are compared mainly on how well they predict the next answer. Bayesian knowledge tracing treats each skill as
learned or not learned, with chances of guessing and slipping (Corbett & Anderson, 1995). Logistic models predict an
answer from the item, the skill and counts of the learner's earlier successes and failures (Pavlik, Cen & Koedinger,
2009), and a review of learner models placed both families in one framework (Pelánek, 2017). Recurrent neural networks
were then applied to the same task (Piech et al., 2015), followed by models built on attention (Ghosh, Heffernan & Lan,
2020) and models with terms for individual cognition and the learning process (Long et al., 2021; Shen et al., 2021).
Two comparisons set the bar for a new model. Extensions of Bayesian knowledge tracing closed much of the reported gap to
the first neural model (Khajah, Lindsey & Mozer, 2016), and a comparison across several datasets found that a logistic
model with well-chosen features, Best-LR, matched or beat deep models except on the largest datasets (Gervet, Koedinger,
Schneider & Mitchell, 2020). These comparisons score next answers pooled over all gaps between answers, so a model that
predicts the next answer well can still misjudge how much a learner forgets between sessions.

Answers given after a break have been studied in their own right. Qiu, Qi, Lu, Pardos and Heffernan (2011) found that
knowledge tracing consistently overpredicted the answers learners gave after a day or more had passed since their
previous answer, on a Cognitive Tutor dataset and an ASSISTments dataset, and they compared two explanations: a learner
forgets between days, or slips on the first question of the day. A model with a forgetting parameter for those answers
improved the overall prediction, which the authors read as favoring forgetting. Later models give time since earlier
practice to the predictor: counts of practice in windows of time in a logistic model (Choffin, Popineau, Bourda & Vie,
2019), the time between attempts in a recurrent network (Nagatani et al., 2019), and influence of past answers that
decays with time (Wang et al., 2021). Half-life regression predicts recall after a lag (Settles & Meeder, 2016), and a
model with forgetting has scheduled review judged by retention weeks later (Lindsey, Shroyer, Pashler & Mozer, 2014).
The comparisons that set the bar for a new model still report next answers pooled over all gaps, and how accurately a
model expects a learner to answer after a break of days or weeks, when forgetting is largest, is reported far less
often.

### 2.6 Stating that a learner has mastered a skill

An estimate of what a learner knows is often used to make a decision about the learner, and the commonest is to
declare that a skill is mastered and move the learner on. In the tutors for which Bayesian knowledge tracing was
developed, a skill was treated as mastered once the model's probability that the learner knew it reached .95, and
a learner moved on once every skill in the section had reached it (Corbett & Anderson, 1995). A declaration of this kind is a statement about a learner, not
only a prediction of the next answer, and it can be wrong in a way that next-answer accuracy does not show: a model can
rank answers well and still declare mastery too early, if its probabilities are too confident for the learners it
declares. Whether the learners a model declares to have mastered a skill do meet the standard, in the share the model's
own probabilities promise, is a question about the calibration of the model in the region where it declares, and the
comparisons of knowledge-tracing models reviewed above do not report it.

### 2.7 Telling structures apart from what can be observed

Two accounts of how learners know and learn may predict the same data, and when they do, no amount of that kind of
data can choose between them. Knowledge space theory describes what a learner knows as a set of mastered items, closed
under the prerequisite relations among them (Doignon & Falmagne, 1999). Under its basic model of answers, some
knowledge structures cannot be identified from response patterns, because a change of structure can be offset by a
change in the probabilities of careless errors and lucky guesses (Spoto, Stefanutti & Vidotto, 2013). In
econometrics, partial identification replaces a point estimate that the data cannot deliver with the set of values
consistent with them. Two examples are the bounds on a treatment's effect when people choose whether to take the
treatment (Manski, 2003), and when they comply only in part with a treatment assigned to them (Balke & Pearl, 1997).
In the theory of Markov chains, a coarse description of a process, such as an average over many states, is a Markov
process in its own right only under conditions on the transition probabilities, which are known as lumpability
(Buchholz, 1994). These results bear on any model of learning that reads a structure from logs, but they are rarely
worked out for the particular records a tutor keeps.

## 3. Research questions

- **RQ1.** When its process models are calibrated together, which published findings does LearnerSim reproduce on the
  release base, within their bands, and which does it miss?
- **RQ2.** How well does LearnerSim's knowledge-tracing model (E3) predict learners' answers, in particular after a
  break, and what structure in what learners know can its form miss?
- **RQ3.** When may E3's estimate of what a learner knows be stated as a mastery claim about that learner, and does
  the share of claimed learners who meet the claim's standard match what the claims promise?
- **RQ4.** Which distinctions about the structure of what learners know, and about how they learn, can the program's
  observation channels separate; what may be claimed from what they cannot separate; and which observation designs
  separate them?

Each question is answered by the claims of one subsection of Section 5. The process models themselves, what each
claims, the evidence it rests on and how certain it is, are given in Section 4.2 and in full in Appendix A; version
1.1.0 of this release reported them as a research question of their own (its Section 5.1), and their entries have not
changed since except where Appendix A says so.

## 4. Method

### 4.1 The simulator and its structure

LearnerSim simulates whole learners: what each learner knows, believes and values, their state on a given day, how they
act, and how what they do is observed. It reads no data: its inputs are its settings and a random seed, and its outputs
are the records a classroom and a practice platform would produce over one or more school years
(`code/studies/simulation/learnersim-v1/model/world.py`).

**Where version 1 starts.** Version 1 simulates learners aged about 8 to 11 learning school mathematics, with three
further taught domains (science, verbal, history) through which mathematics knowledge is coupled to the rest of the
curriculum. It started there for the convenience of available data: published findings about mathematics learning at
these ages, and public practice logs, were at hand to build, calibrate and test it. The process models are not specific to
that range, and the evidence behind version 1 does not all come from it. Of the 161 targets the simulator is
tested against (Section 4.3), only 33 come from studies whose learners match the simulated ages; 45 match in part, 47
do not, and 36 do not record the ages. The test flights of the knowledge-tracing model (Section 4.7) used Cognitive
Tutor logs from algebra courses, Bridge to Algebra and Algebra I, which in the United States usually follow the primary
years, although the files do not record the learners' grades. Of the other corpora
(Table 1), three hold learners in the simulated range: the TIMSS 2023 Longitudinal study (Grades 4 and 5); XES3G5M,
which its provider describes as the answers of third-grade students, although its files record no grade; and the part of
the Eedi diagnostic-question data that three tuned targets use, the answers of learners aged 8.0 to 11.99. The
ASSISTments 2012-13 logs come from middle-school learners (Grades 6 to 8). Section 7.3 describes the learners of the rest.

Each simulated learner has a capacity that grows with age and is not learned, stable traits, a home background, and
48 knowledge components (units of what is taught, such as a skill or a set of facts) in six domains of eight, each with
a level that grows toward a limit. Four domains are taught; two are used only to test far transfer. Knowledge
components in different domains overlap through shared membership, and their growth is coupled. On each school day the
simulated platform offers practice in each taught domain: a fixed number of attempts, more when the previous day's
accuracy was low, and optional attempts that rise with conscientiousness. A new knowledge component is introduced at a
fixed interval with a lesson, and practice mixes the newest knowledge component with review. Each week, self-concept,
value and goals are updated from the learner's standing in their class.

**Process models, layers and subsystems.** Three words organize the rest of this paper. A **process model** is the
model of one learning process, such as forgetting, spacing or self-concept, stated with its equation, the published
sources for each term, its rival explanations and the level of evidence it has reached; in the code a process model is
called a mechanism. Each process model has one entry in the simulator's registry, called here **the process model's
entry** (Section 4.2). A process model is not a knowledge component: a knowledge component is a unit of what is
learned, such as a skill, and a process model is a process by which learning happens. The process models are sorted in
two ways, and the two are independent groupings of the same process models, not levels of one hierarchy. A **layer**
is the part of the learner a process model describes: what the learner knows, what they believe and value, their state
that day, their traits, home and growth, how they act, how what they do is observed, and the estimate of what they
know. The layers are this paper's way of sorting the process models for a reader, and the model does not record them.
A **subsystem** is a set of process models that work together to produce one kind of behavior and are tested
together. The simulator's flight plan defines ten of them
(`code/studies/simulation/learnersim-v1/model/flight.yaml`), and each of the 29 process models belongs to one. Because
the two groupings are independent, a subsystem can hold process models from several layers: the subsystem for
answering and practice gains holds three process models of the knowledge layer and one, cognitive load, of the layer
for the learner's state that day. Table 2 of version 1.1.0 (its Section 5.1) gives each process model's layer and subsystem.

| Layer | What it describes | Process models |
|---|---|---|
| Knowledge | what the learner knows, how it grows, is forgotten and is misapplied | coupling, memory-forgetting, spacing, item-memory, lesson-attachment, chunking, transfer-span, discrimination, misconceptions, known-state, response-and-within-task-learning, task-class-rich-tasks, summer-break |
| Beliefs and value | self-concept, value, belonging and how outcomes are explained | self-concept-comparison, value-achievement, belonging-identity, attribution-persistence |
| State that day | effort, focus and cognitive load during an attempt | effort-state, cognitive-load |
| Traits, home and growth | capacity growth with age, home resources | age-development, parental-help |
| Action | goals, help-seeking and gaming, peers and discussion | goals-behaviour, help-seeking-gaming, peer-help-networks, discussion-persuasion |
| Observation | how an answer becomes an observed score | observation-measurement, familiarity-recognition, option-elimination |
| Estimation | the estimate of what the learner knows, from the answer log | state-estimation (E3) |

Figures 1 and 2 show how the process models fit together. Figure 1 follows one learner through the seven steps the
simulator models, from the learner's arrival to the claims made about them, and names the process models behind each part
of the picture. Figure 2 shows the ten subsystems, the connections between their process models, and the parts of the
simulated school day in which each subsystem's process models run. Both are drawn from the data of the simulator's model
explorer, a page in the LearnerSim repository generated from the process-model registry, at the commit the release file pins;
the explorer also names each part of the school day in plain words and defines every symbol in the step equations.

![Figure 1. How learning is modeled in LearnerSim, in seven steps.](figures/learning-model-2026-steps.png)

*Figure 1. How learning is modeled, in seven steps. One learner (left: knowledge; beliefs and values; their state that
day; traits and home; body) meets a task set in a context; an instrument observes the answer; an estimate of what the
learner knows is updated; and claims are made about the learner. Practice then changes the learner. Each box names the
number of entries behind that part and the weakest support tier among those of them that run by default, in words
and by its pattern. The support tier is recorded in each process model's entry and says what its settings rest on:
"direct", a test on data (no pattern); "inferred", the literature and judgement (diagonal lines); or "not yet
established" (dots). A grey box with a dashed border has no process model. The
dashed arrow, from the estimate to the choice of the next task, is drawn for the model as designed; in version 1 the
estimate does not feed the simulated platform's choices. The 31 entries are the 29 process models and two switches that are
off by default; every entry appears in at least one part. Source: the model explorer's data at the pinned commit
(release file, artifact `model-views`), drawn by `code/studies/simulation/learnersim-v1/explorer_figures.py`.*

![Figure 2. The ten subsystems and the connections between their process models.](figures/learning-model-2026-subsystems.png)

*Figure 2. The subsystems and when their process models run. (a) For the ten subsystems of the flight plan, and a last
group for the two switches assigned to none, the number of connections from the process models of each subsystem (rows)
to those of each subsystem (columns). A connection runs from one process model to another when the first writes a
value that the second reads, in the same step of the day or a later one, as the simulator's own analysis of its code
finds. The outlined diagonal counts connections inside a subsystem; the number after each name is how many entries the
subsystem holds. Of the 185 connections between process models, 157 join process models in different subsystems.
(b) For each subsystem, the number of its process models that run in each part of the simulated school day, or outside
it (in procedures called around the day, such as a restudy session or the move to a middle school). The analysis places
three process models in no part of the day: the knowledge-tracing model, the elimination of options on a
multiple-choice item and parents' help with homework. Source as for Figure 1.*

Two parts of a learner's situation have no process model in version 1: the design and policy that choose what the learner
is offered, which are built into the simulator as a fixed mastery policy, a fixed pacing and randomized treatment
branches, and the surrounding context, which enters only as settings (classes, teachers, class climate, moves between
schools). The state estimate does not feed the simulated platform's choices, so the loop from estimate to design is
open in version 1.

### 4.2 Recording each process model

Every process model has one entry in a checked registry
(`code/studies/simulation/learnersim-v1/model/mechanisms.yaml`, validated by `mechanisms_registry.py`). The entry is
meant to hold:

- the **claim**: what the process model is meant to produce;
- the **equation**, with the lines of the simulator that implement it;
- the **sources** for each term of the equation, with how fully each was read;
- at least two **rival explanations** and a **null**, each with the prediction that would tell it apart from the
  process model;
- a **falsification signature**: a result, stated in advance, that would show the process model is wrong;
- the **conditions** under which its evidence holds (ages, tasks, settings, time spans);
- the **tests run** on it, with their result files.

The registry holds 31 entries: the 29 process models of version 1 and two switches that version 1 leaves off by default
(Section 5.1 of version 1.1.0). The 29 process models are not every process by which people learn. They are the processes version 1 could
state with an equation and sources, and further process models will be added, each with an entry of this form, as further
processes are identified, defined, measured and validated.

A process model's certainty is recorded as a **rung** on a ladder of seven, and each rung requires the evidence for every
rung below it. The registry's checker refuses a rung for which no evidence is recorded, for that rung or any rung below
it, as a path to a result or a decision record. It does not check an entry's fields against the definition of the rung,
and not every entry holds all of the fields yet: 14 of the 31 entries give, in place of a falsification signature for
the process model as a whole, the prediction that would separate each rival from the process model (Section 5.1 of version 1.1.0, Appendix A).

| Rung | Name | The process model reaches it when |
|---|---|---|
| none | | no equation is stated with a source for each term |
| C0 | stated | its equation is written and every term names a published source |
| C1 | specified | its rivals, null, falsification signature and conditions are written, and two independent reviews (one from another model family) have been answered |
| C2 | verified | it is coded behind an on/off switch, the simulator's output with the switch off is identical bit for bit to the output before the change, and hand-computable cases show the code computes the equation |
| C3 | calibrated | its settings were fitted by a rule written before looking, at full size, and every target it is judged on lies inside its band by at least one seed-to-seed standard deviation, with no harm to any other target |
| C4 | discriminated | a pattern only it reproduces, or a data test on public data, separates it from its rivals |
| C5 | tested | a registered prediction on fresh seeds (simulator) or on a held-out public corpus (test flight) has passed |
| C6 | robust | the test-flight pass is repeated on a second dataset |

A registered prediction, at the tested rung, is one written down and committed, with its threshold and its verdict,
before any output it judges exists (Section 4.5). The rung is the scale of certainty this paper reports. A rung judged against a target whose band is not yet settled is
recorded as provisional. Each entry also records a coarser support tier, which says what the process model's settings rest
on; Figure 1 shows it, and the paper reads nothing from it.

**How the entries relate to ODD and TRACE.** An entry does part of the work of each standard of Section 2.1. Like the
part of an ODD description that gives the details of one submodel, it states what one process does, its equation and
where the code implements it. Like a TRACE document, it records the evidence behind the process and the tests made of
it, and its ladder follows TRACE's order: the verified rung is the check that the code implements the equation, the
calibrated rung rests on the comparison with the findings the settings were fitted to, and the tested and robust rungs
rest on the comparison with data that were not used to build the model. The entries add three things. Every process model
carries, as part of its entry, a null and rival explanations, each rival with the prediction that would separate it
from the process model (the contrast between alternative explanations that pattern-oriented modeling makes, Grimm et al.,
2005, made for each process model), and each entry is meant to state a falsification signature, as 17 of the 31 do. The
registry's checker refuses a rung with no recorded evidence. And the verified rung requires a switch, an output
identical bit for bit with the switch off, and cases computed by hand.

**Settings.** Every setting of the simulator has one of four roles, which say where its value comes from. A sourced
setting takes its value from a source outside the simulator: a published value, or a value the program derived from a
dataset (Disclosures 2 and 15). A fitted setting was calibrated by a recorded fit to the
targets of Section 4.3 and, in one fit, also to accuracy ranges the program computed from public corpora (Disclosure
2). A judgement
setting was chosen by the modelers. A structural setting fixes the model's form or units, such as a count of knowledge
components, a switch or a code, rather than a quantity a study could measure. The classification covers module
constants, literals inside functions and numeric function defaults
(`code/studies/simulation/learnersim-v1/model/constants.yaml`, validated by `constants_registry.py`).

### 4.3 Targets and known answers

The model is tested against **targets**: findings it must reproduce, all of them published except the 27 described below
that the program computed from public corpora, each recorded with its source, the
estimand the study measured, how the simulator statistic maps onto it, an evidence grade for each clause of its band,
the ages it applies to, and a **role** set before any fit. A tuned target has been used to set settings; a held-out
target is set aside from fitting, and it can test the model only if no choice that shaped the model could have
depended on it (the final calibration used one, and a statistic closely related to another; Disclosure 24); a diagnostic target is reported without a verdict
(`model/targets.yaml` and two companion files in the LearnerSim repository, validated by `target_registry.py`; the
code package holds them as of version 1.0.0 of this release, under `code/studies/simulation/learnersim-v1/`). Each target has a key
in the registry, such as `IL1_d1` for interleaving's advantage on the first test of Taylor and Rohrer (2010); this
paper names targets in words and gives a key only in a table column.

A target's band is the range of values within which the simulator's reading counts as reproducing the finding. Its
edges come from the source, usually the reported estimate's confidence interval, sometimes restated for
the simulated ages or widened where the source is weak, and they are set from the source before the simulator's value
for the target is read. A band can be one-sided when the source establishes only a direction. Where the source pools
many studies, its confidence interval is about the pooled mean, not about what one more study would find. The simulator
runs one cohort under one design, as one more study would, so the band for a study like these is the wider prediction
interval, which adds the variance between studies (Higgins, Thompson & Spiegelhalter, 2009; rule (i) of the release's
inference stance, `INFERENCE-STANCE.md`, beside the release file). Of the 28 tuned targets the calibration's rule
scores on the 1.1.0 base, 7 have bands drawn from a pooled estimate in this way in the registry before LearnerSim
decision D0067 (commit e136119); in the registry this version reads (commit 650ff54), D0067 has made those bands
prediction intervals. The calibration used the bands as registered, and Section 5.2 of version 1.1.0 also reads the 28 against
prediction intervals. Under rule (i) a band resting on a single study inside a heterogeneous
literature takes that literature's variance between studies too, set in advance for its kind of statistic where the
literature prints none.

<details class="formal"><summary>Formally: how a band is read</summary>

From `model/target_uncertainty.py` in the LearnerSim repository at the pinned commit, which reads only the source side of the target
registry and never a model output. A finite band is read as the source's 95% interval (for a pooled source, the
confidence interval of its mean, which holds no variance between studies): its center is the published
value and its standard deviation is its half-width divided by 1.96, widened over the reliability range the source
cites (by the factor 1/√*r*, taken over the range). A tuned target whose source's learners are not of the simulated ages
and that has no adopted age match is widened for that transport: its standard deviation becomes √(sd<sub>band</sub>²
+ *V*<sub>transport</sub>), where *V*<sub>transport</sub> is the variance of the source's printed age strata, or a
default for the statistic's family. A one-sided band, or an off-age held-out target with no printed age moderator,
is read for direction only. A target whose evidence is contested is reported and not scored, and a construct coded by
a model with no human reference, or a target with no band, is not scored. A firm or soft band that a fit may use is
re-derived from the source's printed interval before any model value for the target is read (`model/target_grades.py`).

</details>

The registry this version reads, at commit 650ff54 of the LearnerSim repository for the count of tuned findings it
carries from version 1.1.0, holds 161 targets: 42 tuned, 45 held out and 74 diagnostic. It revises the registry of
version 1.0.0 of this release (153 targets: 37 tuned, 46 held out and 70 diagnostic): bands, roles and age matches
changed on several targets after reviews of their sources, several bands drawn from pooled estimates became prediction
intervals, and targets were added (version 1.1.0's Changes). The registry this version pins with the simulator, at
320fc29, holds the same 161 targets with the same bands; nine targets that a fit on the 1.1.0 base already used are
recorded there as tuned rather than diagnostic, a correction of the record that leaves the fit and its score
unchanged, so it counts 51 tuned, 45 held out and 65 diagnostic. One of
version 1.0.0's held-out targets, interleaving's advantage on the first test (`IL1_d1`), is now a tuned target: it
measures the same quantity from the same figure as the known answer B5 (Table 3 of version 1.1.0), whose source value and simulated
reading the paper prints. Only 33 of the 161 come from studies whose learners match the simulated ages; 45 match in
part, 47 do not, and 36 do not record the ages. Each thing a source is taken to say about a target (its direction, its size, a null result, or an interaction) is a
clause, and each clause is given an evidence grade from the source alone. A firm grade means strong, well-measured
evidence; soft, evidence that is usable but less certain; hazy, weak evidence, such as poor methods, small samples or
marginal p values; and contested, evidence that disagrees with itself, as when studies at the right ages disagree in
sign. The grade decides how a target may be used. Only a
target whose clauses are firm, with a band that excludes no effect, counts as a test that can pass or fail. A soft or
otherwise firm target may be used to fit settings. A hazy one is reported and never counted, and a contested one is
reported with both readings. Of the 116 targets that are not held out, 88 carry a grade in force on at least one of
their clauses, each grade set by two graders from different model families who had seen no model output, the two
grades reconciled by a fixed rule. The registry keeps the clauses of the held-out targets, with their bands, outside
the public repository (LearnerSim decision D0068), and the grades of those clauses are not counted here. Two held-out
targets still carry graded clauses in the public registry, so the public registry as a whole holds 93 graded targets:
90 with a grade in force, the 88 and those two, and three with a first grade only. The graders were AI models, not people: agents built on Claude (Anthropic) and a model
of another family, OpenAI's GPT-6 Sol, run by the program's cross-family grading tool. No human reference sample has
been graded, so every result that rests on these grades is read at lowered confidence (Section 7.1).

Not every target is a published finding. Of the 161, 27 are statistics that the program computed from the raw data of
public corpora: 8 of the tuned targets, 5 of the held-out targets and 14 of the diagnostic ones. For these the source
is the program's own analysis, and the band is set from that analysis. The 8 tuned ones are the systematic share of the
wrong answers of learners in the bottom and top thirds of attainment on diagnostic questions, and the gap between the thirds
(`C4S_bottom`, `C4S_top`, `C4S_gap`; Eedi); how much a learner's state on related skills improves the forecast of a first
attempt at a skill (`P1_gain`; XES3G5M, ASSISTments 2012-13 and Eedi); the share of the variance in single answers that is
tied to repetition (`P5_item_repeat`; XES3G5M and ASSISTments 2012-13; the study also read Eedi, where this share could not be built, and the
target's record names the study and not the stored output its band was read from); and three statistics of accuracy across gaps and days (`MF_longgap_drop`, `MF_longgap_vs_short` and
`ES_day_carry_r`; KDD Cup 2010 Bridge to Algebra 2008-09, half A). Of the 32 tuned targets that Section 5.1 scores, only the
last three are among them, because the registry at commit 650ff54 recorded the other five as diagnostic. The five held-out
ones are, in the registry's keys, `P1_gain_1101b`, `P1_share_1101b`, `D1_trap`, `D1_interactivity`
and `P7_level_ratio`.
Table 1 names every corpus behind the 27. The public registry withholds the description of some of these analyses until the study each
comes from is published.

<details class="formal"><summary>Formally: the evidence grades and how they are reconciled</summary>

The rules are those of `model/target_grades.py` in the LearnerSim repository at the pinned commit. Each clause has a grade (firm, soft,
hazy or contested) and a band adequacy computed from the band: adequate when the band excludes the value of no effect
(zero, or one for a ratio), and otherwise admits-null, or null-clause for a clause stating no effect, or no-band for an
interaction or ordering judged by a pattern rule. The clause's role follows from both: firm and adequate is an
acceptance test, counted as a pass or a fail; firm with any other band, and soft, may set a band a fit uses; hazy is
report-only; contested carries both readings and is report-only. A target's role is that of its weakest band clause.
Two grades are reconciled as follows: if they agree, that grade stands; if they are one step apart on the scale firm,
soft, hazy, the weaker stands; contested against hazy gives hazy; any wider gap, or contested against firm or soft,
gives contested. A grade written after a target's first model reading is in force only with two blind grades by
different graders. The cross-family grader's records name the model (`openai/gpt-6-sol`, served through OpenRouter) but
no prompt version number, and the script that sent the grading requests is not published with this release. The only check on the grades is the graders'
agreement with each other: in the blind grading of 6 November 2026, the two graders agreed on 153 of the 176 clauses
both graded (87%; `model/out/audit/blind-grades-2026-11-06-reconciled.md` in the LearnerSim repository).

</details>

A second, smaller set tests the simulator's advice about teaching. An instructional design, in this paper, is a choice
about how to teach or schedule practice: retrieval practice or restudy, spaced or massed practice, interleaved or
blocked practice, worked examples or problem solving, problem solving before instruction or instruction first. (The
word is kept for that sense; the design of an experiment is called its study design.) A design with a published answer
is a comparison of two such designs for which a meta-analysis or a well-replicated experiment reports which leads to
more learning, and by how much. **Known answers** are designs with a published answer, whose published result is a
benefit, a null or a harm, run through the simulator as a designer would run them. Together they make up the
known-answer battery, and each design has a code from B1 to B9 ("B" for battery), used only in table columns. Each has
a published size, read against its primary source, and a judgement widening for the difference between the source's
learners and the simulated ones. The published sizes are standardized mean differences: Cohen's d, the difference
between two means divided by their pooled standard deviation, or Hedges' g, the same quantity with a correction for
small samples (Hedges, 1981).

| Known answer | Code | Design | Expected | Published size | Source |
|---|---|---|---|---|---|
| The testing effect | B1 | retrieval practice against restudy, test 7 days later | retrieval ahead | g = 0.69 [0.56, 0.81], delays of a day or more | Rowland (2014), Table 1 |
| Spacing | B2 | spaced against massed practice, test a week later | spaced ahead | d = 0.62, derived from the printed means and standard errors | Rohrer & Taylor (2007), Experiment 1, Figure 2 |
| Overlearning | B3 | heavy against light massed practice | no difference | d = 0.08, derived as for spacing | Rohrer & Taylor (2007), Experiment 1 |
| An expanding schedule | B4 | expanding against uniform retrieval schedule | no difference | g = 0.034 [−0.10, 0.17] | Latimier, Peyre & Ramus (2021), Table 3 |
| Interleaving | B5 | interleaved against blocked practice, spacing held equal, fourth graders | interleaved ahead | d = 1.21 | Taylor & Rohrer (2010), Figure 2A |
| Worked examples and the expertise reversal | B6 | worked examples against problem solving, by prior attainment | helps novices; helps the most knowledgeable less | d = 0.79 for novices; −1.73 for the reversal (derived) | Kalyuga, Chandler, Tuovinen & Sweller (2001), Tables 1-2; sign from Kalyuga, Ayres, Chandler & Sweller (2003) |
| Pretesting | B7 | a pretest before the lesson against extra study time | pretest ahead | sign only | Richland, Kornell & Kao (2009) |
| Productive failure at ages 8-11 | B8 | problem solving before instruction against instruction first | no benefit, or a small cost | sign only | Sinha & Kapur (2021) |
| Interleaving word categories | B9 | interleaved against blocked practice of categories learned through words (names, pronunciation rules or translations) | blocked ahead | g = −0.39 [−0.64, −0.14] | Brunmair & Richter (2019), Table 2 |

The known answers are evidence that the simulator reproduces these published results. They do not validate the advice
the simulator gives for other designs, and most of the process models were built from the same literature, so agreement
with it is not independent evidence (Section 7.2).

### 4.4 Joint calibration

The model's settings are calibrated jointly, against the tuned targets only, by a rule written before any run. Every
target is read after every change, not only the targets a change aims at, and a target that moves away from its band
counts as harm. A simulator run is fixed by its seed, the number that starts the random number generator and so fixes
every chance event in the run; running the same settings on several seeds shows how much a result varies by chance. The standard deviation of a
result across seeds is its seed standard deviation, and the standard error of its mean over seeds is that standard
deviation divided by the square root of the number of seeds.
Calibration runs use seeds already spent on development, which is to say seeds whose results have been seen, so that
they cannot test anything; seeds set aside for registered tests are never used for calibration or for this paper's
descriptive runs.

<details class="formal"><summary>Formally: seeds, spent seeds and the cohort sizes</summary>

A seed is the number that starts the simulator's random number generator; it fixes every
chance event in a run, so the same settings on the same seed give the same output bit for bit, and the same settings on
different seeds show how much a result varies by chance. A spent seed is one whose runs have already been read during
development. A result on spent seeds cannot test the model, because the model was shaped while those runs were being
read; the calibration uses only spent seeds (0 to 31, less 12) so that the seeds set aside for registered tests stay
unread. The tuned targets are read on simulated cohorts of 1,500 learners and the known-answer battery on cohorts of
400, the sizes at which the two readouts are defined. A seed standard deviation is the standard deviation of a
statistic across seeds at fixed settings, and it measures that statistic's chance variation. One check made before stage J
requires the base's seed standard deviation to lie below a target's combined uncertainty for at least three
quarters of the targets, so that a cohort of 1,500 can see a move of one standard deviation of the target.

</details>

**The fix pass before the freeze.** Before version 1 was frozen, every open defect and question in the model's work
list was either fixed, disclosed in this paper, or parked for a later version with its reason, and the maintainer
approved the list of parked items. The fixes were applied as one batch of four groups, each prepared and checked on a
copy of the simulator before it was applied: the memory and retrieval group (how restudy, retrieval and forgetting are
stored), the quitting and help group (a measured quitting curve in place of the judgement rule), the plumbing group
(settings that were literals in the code made into named, switchable settings, with output unchanged), and the
ablation group (switches for ablation runs, which run the simulator with one process model, or one part of it,
switched off to see what changes; each switch removes that and nothing else).

**What the version 1 base contains.** The version 1 base is the set of settings and default forms that version 1
releases: the simulator as it runs when nothing is changed. The fixes and the defaults chosen among rivals entered the
base one decision at a time, each with a dated decision record that names its evidence. The version 1 base holds the memory of knowledge components with
its calibrated storage rates (Disclosure 21), the occasion state of a test sitting, the fact-memory corrections
(Disclosures 16 and 18), the measured quitting curve (Disclosure 15), pretesting scaled for age (Disclosure 17), the
load of worked steps a learner already knows (Disclosure 22), a clock within the day with the sleep form of item
memory (Disclosure 20), the same-day rule of item memory, the motivation stack, the correction of option-elimination
errors (Disclosure 25), and the settled changes of the final calibration (Disclosure 38). Each change was built behind a
switch, and with the switch off the simulator's output was checked to be identical, bit for bit, to its output before
the change; after the last change, the fast check reproduced its reference, 380 of 380 statistics exactly.

**One definition of the base.** The settings of the version 1 base are defined in one place in the code
(`code/studies/simulation/learnersim-v1/model/release_base.py`), and every study that reads the advice or the targets
imports them from there and checks, in each run, that the simulator it ran had them. A study script that does not use
that definition must state why. The simulator's own defaults are the version 1 base, and a check that runs with every
change fails if the two differ, so running the simulator with its defaults gives the version 1 base.

**The final calibration.** The last calibration before version 1 was registered in three stages before any of it ran;
the formal block after this paragraph states each stage, its rules and its outcome in full. The first stage re-solved
the base rate of skipping assigned work for the form of skipping adopted with it, so that the share of assigned work
skipped stayed at the level the model had been calibrated at, because no source reports that share for learners of
these ages. The second stage calibrated six settings left free (among them the correlation between a learner's
starting level and the limit their knowledge can reach, and one scale on every link from motivation to behavior) by
history matching (Section 2.3): the simulator was run at 64 settings spread over the six, an emulator was fitted to
its output for each target, the settings at which any target with a trustworthy emulator was implausible were ruled
out, and the best of the remaining settings was chosen. The correlation between prior knowledge and gain reported by
Simonsmeier et al. (2022) entered beside the tuned targets, for the setting fitted to it. It is not itself a held-out
target, but it is closely related to one from the same source, the correlation of prior knowledge with the absolute
gain over a school year; Disclosure 24 states what its use here could and did steer. In the third stage the best
setting found was checked by running the full simulator at it, and it was to be adopted only if it improved the fit to
the targets as a whole without pushing any finding out of its range.

<details class="formal"><summary>Formally: the three stages of the final calibration, the implausibility measure and the rules for adoption</summary>

The rules and numbers below are the registration's, in the docstring of the calibration script
(`code/studies/simulation/learnersim-v1/model/diag/final_calibration.py`), and the results are read from its
outputs in the code package (`model/diag/out/final-calibration/stage-s.json`, `stage-j.json` and `stage-c.json`).

**Stage S: the base rate of skipping.** The skipping form adopted with the final calibration adds causes besides
goals to the decision to skip assigned work, which raises the share skipped. No source reports that share for learners
of these ages, so its target is the share the goal-only form gives on the same base. The base rate of skipping was run
at −3.5, −4.5 and −5.5 on ten spent seeds; the value at which the interpolated logit of the share meets the target was
rounded to 0.01 and run; and it was accepted when its share lay within the larger of 0.001 and two standard errors of
the target. It settled at −5.36, with a share of 0.0348 (standard error 0.0002) against the target's 0.0346.

**Stage J: history matching of six settings.** Six settings were left free, each over a range written before the
run:

| Setting | What it sets | Range | Key |
|---|---|---|---|
| The correlation between a learner's starting level and the limit of their knowledge | how far a learner who starts high can go | 0 to 0.28 | `START_RHO` |
| The base rate of gaming the tutor | how often a learner games the system, before motivation | −6.5 to −5.0 | `GAME_BASE` |
| The scale on the links from motivation to behavior | one multiplier on every such link | 0.15 to 0.80 | `GOAL_SCALE` |
| The weight of comparison in self-concept | how much a learner's self-concept follows their standing | 0.05 to 0.60 | `V8E2_PHI` |
| The weight of comparison between subjects in self-concept | how achievement in one subject shapes self-concept in another | 0.05 to 0.60 | `V8E2_A` |
| The link from achievement to value | how much doing well raises how much a learner values a subject | 0 to 0.50 | `V8F_CA` |

The design is a maximin Latin hypercube of 64 points: the range of each setting is cut into 64 equal strata, each
stratum is used once, and among such designs one that spreads the points as far apart as possible is chosen (McKay,
Beckman & Conover, 1979). Point *i* is run on spent seed *i* modulo 8, and the base is run on seeds 0 to 7. For each
scored target *k* an emulator is fitted to the 64 outputs: a Gaussian process (a statistical model that treats the output as an unknown smooth function of the settings and
gives each prediction an uncertainty; Sacks, Welch, Mitchell & Wynn, 1989; Kennedy & O'Hagan, 2001) with a linear mean and a squared
exponential kernel with one length scale per setting, whose fitted noise term absorbs the seed-to-seed variation. An
emulator is trusted when its leave-one-out *R*² (each point predicted from a fit to the other 63) is at least 0.7 and
when between 90% and 98% of the points fall within two predicted standard deviations of their prediction. It is trivial
when its outputs vary over the design by less than the target's seed standard deviation at the base, so that it can
rule nothing out.

The implausibility of target *k* at a setting *x* is

*I*<sub>k</sub>(*x*) = |*z*<sub>k</sub> − E[*f*<sub>k</sub>(*x*)]| / √(*V*<sub>obs,k</sub> + *V*<sub>disc,k</sub> + *V*<sub>em,k</sub>(*x*))

where:

- *z*<sub>k</sub> is the center of the target's band, the published value;
- E[*f*<sub>k</sub>(*x*)] is the emulator's prediction of the simulator's statistic for the target at *x*;
- *V*<sub>obs,k</sub> is the variance of the published value: the band is read as the source's 95% interval (for a
  pooled source, the confidence interval of its mean, with no variance between studies), so its standard deviation is the band's half-width divided by 1.96, widened where the target registry records an
  unreliable measure or a transport from other ages;
- *V*<sub>disc,k</sub> is the variance allowed for the model's structural error: the square of 0.05 for a correlation,
  of 0.10 for a standardized difference, and of 20% of the band's center (at least 0.005) for a share or a ratio;
- *V*<sub>em,k</sub>(*x*) is the emulator's own predictive variance at *x*.

A target whose band is one-sided enters with a numerator of zero on the side the band allows and of its distance from
the band's edge outside it, over √(*V*<sub>disc,k</sub> + *V*<sub>em,k</sub>(*x*)). The correlation between prior knowledge and gain (Simonsmeier et al., 2022) enters with the center of its published
interval and a standard deviation of the interval's width divided by 3.92, and no structural term.

A setting is kept (not ruled out) when the largest |*I*<sub>k</sub>(*x*)| over the targets with a trusted emulator and
the prior-knowledge correlation is below 3, the cutoff of Section 2.3 (Pukelsheim, 1994; Andrianakis et al., 2015).
The kept share is read on 200,000 settings drawn uniformly over the six ranges. The point estimate is the kept setting
with the smallest sum of squared implausibilities, *S*(*x*) = Σ<sub>k</sub> *I*<sub>k</sub>(*x*)², over every
emulated target and the prior-knowledge correlation, found by a local search from the best ten draws.

History matching usually runs in waves, each refitting the emulators on runs made inside the region the last wave kept.
The final calibration ran one wave, because it was confirmed by direct runs (stage C) rather than refined. Before any
real output was read, the whole stage was run on synthetic outputs with a known best setting planted in them, and it
had to recover each setting within 0.10 of its range and keep the planted setting; it did (largest error 0.075, for
the base rate of gaming).

Of the 32 targets the stage scored, 10 had a trusted emulator (the prior-knowledge correlation among them), 4 a
trivial one and 14 an untrusted one; for the other 4 the readout computed no value. A share of 0.839 of the 200,000
settings drawn uniformly over the six ranges was kept. The share depends on those ranges: it describes the kept region
under that design and is not a probability (rule (iii) of the stance). The point
estimate was a correlation of zero between starting level and limit, a gaming base rate of −6.35, a motivation scale of
0.43, comparison weights of 0.52 and 0.60, and an achievement-to-value link of 0.23.

**Stage C: the rules for adoption.** The point estimate and the base were each run directly: the tuned targets on
four spent seeds of 1,500 learners, the prior-knowledge correlation on 20, and the known-answer battery on ten seeds of
400. On these direct runs the emulator's variance is replaced by the variance of the seed mean, *s*<sup>2</sup>/*n*,
where *s* is the statistic's seed standard deviation and *n* the number of seeds. The point estimate was to be adopted
only if all four rules held:

1. **It fits better as a whole:** *S*(point) < *S*(base), the sums of squared implausibilities over the 27 scored
   tuned targets and the prior-knowledge correlation.
2. **No scored target is implausible:** max<sub>k</sub> |*I*<sub>k</sub>(point)| < 3.
3. **The correlation of fall and spring scores stays in range.** The published band (NWEA, 2026) is for tests whose
   reliability, the share of score variance that is not measurement error, is 0.95 to 0.98, while the simulator's own
   test is less reliable. Reliability-matching divides the simulated correlation by √(ρ<sub>fall</sub>
   ρ<sub>spring</sub>), the square root of the product of the two sittings' reliabilities, and divides the published band by its tests' reliabilities (Disclosure 39). The
   point's value had to lie in that band, or outside it by no more than two of the base's seed standard deviations.
4. **No other finding is pushed out of range.** Every other target with a band that the run reads, and whose mean at
   the base (seeds 0 to 3) lies inside its band, must not lie outside its band at the point by more than two of the
   base's seed standard deviations (standard deviation over seeds 0 to 7).

**The outcome.** The point estimate lowered *S*, most of it because the implausibility of the prior-knowledge
correlation, the largest at the base, fell. No target was implausible at the point, and the reliability-matched
correlation of fall and spring scores lay inside its band, so rules 1 to 3 held. Rule 4 failed: the share of the gain
from coupling that one general factor accounts for lay outside its band at the point, while the base meets that band.
The registered verdict was therefore to keep the base, and no setting was adopted. Rules 1 and 2 read the
prior-knowledge correlation, which is closely related to a held-out target, rule 3 read the correlation of fall and
spring scores, a held-out target, and rule 4 read every target with a band that the patterns readout computes and that
lay inside its band at the base, held-out targets among them; Disclosure 24 states what each could and did steer. The
point also moved the correlation between mathematics and verbal attainment from 0.214 to 0.431, out of its band of
0.15 to 0.35, and turned the spacing known answer from a pass to a fail (g from 0.040 to 0.024). A constrained refit,
which searched only settings whose emulated values kept the general-factor share and the mathematics-verbal
correlation inside their bands and the spacing known answer passing, was registered after these readings and is
therefore post hoc; it failed its own confirmation, and the base stands (Disclosure 42).

</details>

The best setting improved the fit as a whole, most of it by fitting the prior-knowledge correlation, but it pushed one
target outside the fit out of its range, and it also moved the correlation between mathematics and verbal attainment
out of its band and turned the spacing known answer into a fail. A constrained refit registered after these readings
was made, and so post hoc, failed its own confirmation. The version 1 base is therefore the base on which the joint fit
was run (Disclosure 42), and the six settings keep their earlier values.

### 4.5 Rivals and the world ensemble

Each process model is tested against its rivals, not only against the model without it. A rival is screened in one of
three ways, by whichever is cheapest and can decide it; the formal block after the list states the rules.

- **On paper.** Some rivals can be judged before anything is run, by asking whether the rival and the process model could
  produce the same data. Two forms are not identifiable from a kind of data when, for every setting of one, some
  setting of the other produces data with the same distribution: then no study of that kind of data can tell them
  apart, and both are kept. For example, coupling between knowledge components and a single common cause can both
  produce the positive correlations found among a learner's scores (van der Maas et al., 2006), so correlations measured
  at one time cannot separate them; the coupling process model's entry keeps the common cause as a rival, and Table 2 of version 1.1.0
  records that no statistic on spent data separates the two.
- **On public data.** A rival can be tested by a pre-registered test on a public corpus: a test whose data, statistic,
  threshold and verdict are written down before any outcome is read. Before such a test is read, its detection floor
  is checked: a known effect is planted in synthetic data shaped like the real data, and the test must find the
  planted effect and find nothing where nothing was planted. A test whose floor fails is reported as not read, not as
  a null. The same check is made before any result on simulated data is read. Flight 2 tested this way the explanations that compete with forgetting for the drop in accuracy after a break
  (Section 5.4 of version 1.1.0).
- **In the simulator.** A rival that is built as a switch can be run against the same targets as the process model. A
  target separates the rival from the process model when it moves, under the rival, by more than its own uncertainty and by
  more than three standard errors of the paired difference; the target then counts for whichever form lies nearer its
  published value. For example, under the rival in which all learners share one learning rate, the loss of knowledge
  over the summer moves by 1.56 of its own standard deviations, away from its published value, so that target separates
  the rival and counts against it (Section 5.3 of version 1.1.0; the simulator's disclosure 36,
  `code/studies/simulation/learnersim-v1/model/out/release/disclosures-draft.md`).

<details class="formal"><summary>Formally: identifiability, the detection floor and separation in the simulator</summary>

**Identifiability.** Let a process model *M*<sub>1</sub> with settings *θ* in Θ<sub>1</sub> and a rival
*M*<sub>2</sub> with settings *φ* in Φ<sub>2</sub> each give a probability distribution over the data a study of some
kind would collect, *P*<sub>θ</sub><sup>(1)</sup> and *P*<sub>φ</sub><sup>(2)</sup>. The two cannot be told apart by
such data when the sets of distributions they can produce are equal:
{*P*<sub>θ</sub><sup>(1)</sup> : *θ* ∈ Θ<sub>1</sub>} = {*P*<sub>φ</sub><sup>(2)</sup> : *φ* ∈ Φ<sub>2</sub>}.
Then for every setting of one there is a setting of the other that produces the same data distribution, and no amount
of that kind of data can separate them; only another kind of data can. The entries record such arguments in words, as
the coupling entry does for coupling and a common cause (Section 4.5). From version 1.2.0 the simulator's library of
proofs in the Lean proof assistant holds proofs that particular pairs of small stated worlds cannot be told apart by
particular kinds of data (Sections 4.11 and 5.4); the process models' entries still record their own arguments in words.

**The detection floor.** Before a test is read on real or simulated data: (1) synthetic data are built with the
structure of the data the test will read (the same learners, items, gaps and sizes); (2) a known effect of a stated
size is planted in them, and a copy with nothing planted is kept as a control; (3) the test is run exactly as
registered; (4) the floor passes when the test finds the planted effect by its registered criterion and finds nothing
in the control. If it fails, the real result is reported as not read. Two examples from version 1: in the held-out
read, a planted shift of four base standard deviations was detected and nothing was detected where nothing was planted
(Section 5.2 of version 1.1.0); the chunking test's registered interval covered a planted value in only 179 to 188 of 200 synthetic
replicates per world, short of 95%, so the test was not read (Disclosure 32).

**Separation in the simulator.** For target *k*, let *m*<sub>k</sub>(rival) and *m*<sub>k</sub>(base) be the
statistic's means over the same seeds and learners, and *σ*<sub>k</sub> the target's standard deviation from its band.
The separating power is SP<sub>k</sub> = |*m*<sub>k</sub>(rival) − *m*<sub>k</sub>(base)| / *σ*<sub>k</sub>. Target
*k* separates the rival from the base when SP<sub>k</sub> > 1 and the paired difference is at least three of its
standard errors. The target counts against the rival when its distance from its published value, in units of
*σ*<sub>k</sub>, grows under the rival ("away"), and for it when that distance shrinks ("toward"). A rival changes the
advice at a comparison when, on one set of seeds, the comparison's paired difference *D* (rival minus base) has
|*D*| ≥ 4 standard errors and either |*D*| ≥ 0.05 or the two forms fall in different classes of the advice rule
(Section 5.3 of version 1.1.0), and a second, disjoint set of seeds confirms it with the same sign, |*D*| ≥ 3 standard errors and the
same size or class condition (`code/studies/simulation/learnersim-v1/model/diag/row417_e7_31.py`).

</details>

**The design evaluator.** The design evaluator is the part of the simulator that gives the same simulated learners two
instructional designs and reads the difference between them. It was built with five example designs, each a question
on which there is published research: spaced retrieval against massed practice (with massed restudy beside them),
worked examples that fade against problem solving, a leaderboard for third graders, game-based mastery practice of
facts against one session of drill, and a single practice pack. The comparisons Section 5.3 of version 1.1.0 reports come from the
first four. The evaluator also reads levels that are not comparisons: the share of a session completed under massed
practice and under spaced retrieval, and a single pack's score at the end of the session, at 30 days and its
completion. In the code the comparisons and levels are numbered together, E1 to E13, which is why the comparisons
here skip numbers; this paper labels the comparisons A1 to A10 (A for advice) so that E3 always means the estimator
of Section 4.6 (C, which might be expected, already names the rungs). The set changed in this order. The evaluator
first read each design across a few worlds and kept a log of what it could not represent. The comparisons were then
fixed as the outputs the world ensemble reads. A later registration set the paired statistic, the interval of three
standard errors and the margin of 0.05 for settling a comparison. The comparison of mastery practice with drill was
held out of the advice and then returned to it (Disclosure 27). Version 1 reads the advice both on its base and across
the ensemble (Section 5.3 of version 1.1.0). The levels are reported and never classified.

The simulator's design advice is its recommendation between two instructional designs: it runs both designs on the
same simulated learners, for example retrieval practice against restudy, and reads which leads to more learning
(Section 5.3 of version 1.1.0). Because several rival forms of uncertain process models remain, the advice is also read in every
version of the model that the evidence has not excluded, and a recommendation stands only if every such version
agrees on its direction. Rivals that are not ruled out are kept as switches. In the **world ensemble**, each combination of kept rival forms is a
configuration, and each configuration is history-matched on the tuned targets in the configuration it was tuned in
(Section 2.3), with an emulator to screen settings and the simulator itself to confirm what the emulator selects.
Design advice is then judged without weights, as the robust approaches of Section 2.4 do: a recommendation stands only
where every configuration that history matching has not excluded gives it the same sign. When a published finding fits
one rival form somewhat better than another, but not by enough to separate them, that difference is reported beside the
result. It is not used to give that form more weight when the advice is judged, so every configuration that survives
counts equally. Weighting forms by how well they fit would need probabilities for the forms that the evidence does not
supply, and it would let a form no test has decided dominate the advice.

<details class="formal"><summary>Formally: survival and the judgement of the advice in the world ensemble</summary>

Each configuration *c* (three rival forms, each on or off) is history-matched on its own
emulators. A target's implausibility there is |*μ*<sub>k</sub> − *z*<sub>k</sub>| / √(*V*<sub>em,k</sub> +
*σ*<sub>seed,k</sub>² + (*h*<sub>k</sub>/2)² + (0.25 *h*<sub>k</sub>)²), where *h*<sub>k</sub> is the half-width of
the band, so that (*h*<sub>k</sub>/2)² treats the band as two standard deviations either side of its center and (0.25
*h*<sub>k</sub>)² allows for structural error, and *σ*<sub>seed,k</sub> is the seed standard deviation. A configuration
survives when some of 100,000 settings drawn uniformly have their largest implausibility below 3, or when a setting
the emulator selects is confirmed by running the simulator on two spent seeds. From each surviving configuration four
settings are drawn and each is run on two spent seeds; the configuration's reading of a comparison is the mean of the
eight values, and its sign is clear when the mean is at least three standard errors from zero. A recommendation stands
(robust) when every surviving configuration has the same clear sign; it depends on the configuration when surviving
configurations have opposite clear signs; and it is not settled when some configuration has no clear sign and none has
the opposite one. No weight and no probability is computed for any configuration, and the records define no threshold
for how strongly one configuration must favor a sign before that preference is reported: every configuration's reading
is reported beside the verdict (`code/studies/simulation/learnersim-v1/model/emulator/emulator_v6.py`).

</details>

The world ensemble does not turn a band into a variance the way the joint calibration's stage J does. Stage J reads a
band as the source's 95% interval and adds the structural error of Section 4.4 (0.05 for a correlation, 0.10 for a
standardized difference, 20% of the center for a share or a ratio). The ensemble reads a band as two standard deviations
either side of its center and allows a quarter of the band's half-width for structural error, and the rival scorer
described below reads a band the same way with no structural term. Each rule decides only its own verdicts: stage J's
decides which settings the calibration keeps, the ensemble's decides which configurations survive and so how the design
advice is judged, and the scorer's chooses a default form and decides no verdict on the advice.

Version 1's ensemble has three rival forms, each on or off, so it has eight configurations. In the first rival, a
learner keeps no memory of individual items, and only the strength of each knowledge component enters the response. In
the second, a response comes from a single logistic curve, without a state in which the learner either knows the step
or guesses. In the third, learners do not get better at telling problem types apart from the choices they make, while
similarity, and the way spacing acts through it, are kept. In every configuration 31 settings were varied around the
version 1 base: the judgement settings kept after the screen, the 18 fitted settings, and the two storage rates of the
same-day rule of item memory. Before any real output was read, the whole procedure was checked on made-up outputs with a
known answer: which configurations should be ruled out, which settings matter and which comparisons depend on the
configuration. Random noise of 0.3 and of 0.6 times the spread of the planted signal was added, and the procedure had to
recover the known answer. It passed all seven of its checks at both levels; the lower level decided the pass, and the
higher was reported beside it (the formal block below lists the checks).

<details class="formal"><summary>Formally: the seven checks of the ensemble's detection floor</summary>

Before any real output was read, the emulator, the history match and the
advice classifier were run on planted functions over the run's own design. The planted signal has seven active
settings and one interaction between two of them. The first planted output adds to it a shift made by one switch, and
an interaction of that switch with one continuous setting; a second adds no switch effect; a third equals the first
but is not computed when another switch is on. The target for the first planted output was set beyond the reach of
every configuration without the shifting switch. Noise of 0.3 of the planted signal's standard deviation decides the
floor, and noise of 0.6 is reported and decides nothing. The seven checks:

1. Each setting's and switch's share of the output's variance, alone and with its interactions (its first-order and
   total Sobol indices; Saltelli et al., 2008), lies within 0.05 of the planted truth.
2. The two largest interactions found are the two planted, each within 0.05 of the truth.
3. Every inert setting and switch reads as inert (total share at most 0.02), and a comparison with no planted effect
   is centered within 0.1 of the planted signal's standard deviation of zero.
4. History matching rules out every configuration that cannot reach the planted target and keeps every one that can,
   keeps the planted setting, wrongly excludes at most 1% of settings, and names the right planted output as the one
   that rules configurations out.
5. The emulator's estimate of the noise lies within a factor of 1.5 of the planted noise.
6. The emulator's gradient agrees with finite differences to a relative error of 0.001.
7. The advice classifier labels a planted comparison whose sign follows one switch as depending on the configuration,
   one positive everywhere as robust, and one with no effect as not robust.

The checks are defined in the docstring of `model/emulator/emulator_v4.py` in the LearnerSim repository and run unchanged by
version 1's ensemble. All seven held at both noise levels
(`code/studies/simulation/learnersim-v1/model/emulator/out/v6/floor.json`).

</details>

**Choosing a default among rivals.** Some process models have two or more defensible forms, and the simulator still needs
one of them as its default. That choice is made by testing the forms rather than by argument. Prior studies are
searched for each form. Every form is then run on the same base configuration and the same seeds, together with
ablations that each remove one part of a form. Each form is scored by how close its simulated results come to
every published finding it affects. The closeness is turned into a relative fit score for each form, starting from no
preference between the forms, and the scores over the forms compared add to 1 (the formal block after this paragraph).
The score is a normalized average likelihood over a grid of settings chosen for each form, with no allowance for the
model's structural error and with the findings treated as independent. It changes with the grids, and it is not the
probability that a form is true (rule (iii) of the stance). The interval beside each score comes from a bootstrap over
simulation seeds (resampling the seeds with replacement and recomputing the score; Efron & Tibshirani, 1994), so it
shows the chance variation of the simulation and not that of the published findings. The best-scoring form becomes the
default, and every rival is reported with its score (Section 7.2). The default is the best-scoring form for the base
configuration only; it does not give the forms weights in the world ensemble, whose judgement of design advice stays
unweighted. Version 1 chose three defaults this way: how much one study session stores in memory, the cost of studying
worked steps a learner already knows, and how a night of sleep acts on memory (Disclosures 20 to 22).

<details class="formal"><summary>Formally: the relative fit score of each form</summary>

The default forms were scored by the simulator's rival scorer
(`model/diag/rival_score.py` in the LearnerSim repository at the pinned commit). A form (a family) is run at a small grid of its own
settings (its cells), every cell on the same seeds. For cell *c* and published finding *t*, let *m*<sub>ct</sub> be
the mean of the simulated statistic over seeds and *s*<sub>ct</sub> its standard error (the seed standard deviation
divided by √*n*). The cell's likelihood is

*L*<sub>c</sub> = Π<sub>t</sub> φ(*m*<sub>ct</sub>; *μ*<sub>t</sub>, √(*σ*<sub>t</sub>² + *s*<sub>ct</sub>²))

where φ(·; *μ*, *σ*) is the normal density with mean *μ* and standard deviation *σ*, *μ*<sub>t</sub> is the published
estimate (or the center of the target's band), and *σ*<sub>t</sub> is its stated spread: for a known answer, the
battery's own uncertainty with its widening for age; for a band, a quarter of its width (the band read as two
standard deviations either side of its center); for an estimate printed with a 95% interval, the interval's half-width
divided by 1.96. The product runs over every finding the forms affect, so the findings are treated as independent; a
finding whose value is the same in every cell multiplies every cell by the same factor and cancels. A family's
evidence is the average of its cells' likelihoods, not its best cell, so a form with more free settings is not
preferred for its flexibility. Starting from equal weights, the relative fit score of family *f* is

*R*<sub>f</sub> = *E*<sub>f</sub> / Σ<sub>g</sub> *E*<sub>g</sub>, with *E*<sub>f</sub> = (1/|*C*<sub>f</sub>|)
Σ<sub>c ∈ *C*<sub>f</sub></sub> *L*<sub>c</sub>,

the sum in the denominator running over the families compared. The interval beside it is a paired bootstrap over
seeds: each replicate resamples the seed indices with replacement, using the same resample for every cell, recomputes
every cell's means, standard errors and the scores, and the interval runs between the 2.5th and 97.5th
percentiles of the replicates; the share of replicates in which a family has the highest score is reported
beside it. The score does not include any allowance for structural error in the model, assumes no correlation
between the findings, and treats each finding's stated spread as known; and the interval resamples only the seeds, not
the published findings. Before reading real runs, the scorer must recover a planted family on synthetic data, and give
two identical families equal scores.

</details>

### 4.6 LearnerSim's estimator of what a learner knows (E3)

LearnerSim's estimator of what a learner knows, labelled E3, is the process model that reads a learner's answer log
and estimates what the learner knows, with its uncertainty; this paper also calls it the knowledge-tracing model. The
label comes from the program's records: the flights' registrations, the published knowledge-tracing benchmark and the
code give every estimator they score side by side an E-number, and the label is kept here so that this paper can be
read against them. The records read for this paper do not say how the numbers were assigned. In this article the
labels mean:

| Label | What it names in this article |
|---|---|
| E1 | Bayesian knowledge tracing (Corbett & Anderson, 1995), fitted from the same calibration as E3 |
| E2 | an Elo rating model (Pelánek, 2016) with a general level, fitted from the same calibration |
| E3 | LearnerSim's estimator |
| E3's prior-only arm | E3's own calibrated model with no updating: each answer is predicted as if the learner had given no earlier answer (Sections 4.6 and 4.7) |

No other estimator in the records' numbering is scored in this article. The design comparisons of Section 5.3 of version 1.1.0, which the code also numbers with
an E, are labelled A1 to A10 here, so E3 in this article always means LearnerSim's estimator. It may read only what a practice platform records: the learner, the
item, the item's knowledge component and format, the time of the answer, whether it was right, and whether help was
used. It never reads the simulator's internal state.

E3 keeps, for each learner and each knowledge component, an estimate of how likely the learner is to answer an item
on that knowledge component correctly, held as a logit (the logarithm of the odds of a correct answer). The estimate
is built from four parts: how hard the knowledge component is for learners in general; the learner's general level,
which counts for more on some knowledge components than on others; what is particular to this learner on this
knowledge component; and how many times the learner has practiced it. Each item adds its own difficulty and its own
floor for lucky guesses and ceiling for slips, so that an answer follows a four-parameter logistic item model (Barton &
Lord, 1981). After each answer the estimate is updated, and its uncertainty with it, by an assumed-density filter: a
step-by-step update that keeps only the mean and the variance of the belief about the learner's state (Minka, 2001).
The code of the calibration and of the update was first written in earlier studies of the program on XES3G5M,
ASSISTments 2012-13 and Eedi (Section 4.8).
Evidence on a knowledge component counts for less the longer ago it was gathered. The version that flew in the
re-flight and in flight 2 adds two changes, adopted after flight 1 failed and before the re-flight was registered
(Section 5.4 of version 1.1.0); flight 1 flew without them. Both were developed on two corpora already spent: flight 1's
own, Bridge to Algebra 2006-07, and ASSISTments Longitudinal. First, items with few answers have unreliable difficulty
estimates, so each is pulled toward the average for its knowledge component, more strongly the fewer answers it has
(empirical-Bayes pooling; Efron & Morris, 1975). Second, a gap term models the drop in accuracy at the start of a
session after a break, a drop that knowledge tracing did not expect in Qiu et al.'s (2011) data and that they modeled
with a forgetting parameter. After the flights, version 1 changed how E3 discounts a learner's evidence on a knowledge
component over the time since the last answer: by default it now follows Pavlik and Anderson's (2005) activation law,
chosen by comparing seven forms of forgetting against simulated learners. That form has not flown; it has been scored
under the knowledge-tracing benchmark's protocol on EDM Cup 2023 (Section 5.4 of version 1.1.0).

<details class="formal"><summary>Formally: E3's model of an answer, its update, its discount of old evidence, its item pooling and its gap term</summary>

These statements are read from the code in the package: `code/studies/simulation/learnersim-v1/model/estimator.py`
(its docstring and `calibrate`, `run_filter` and `fit_gap`), `e3_core.py` (`step`, `fit_items_filter`),
`e3_forgetting_laws.py` and, for the form that flew, `model/flights/flown_forgetting.py`.

**The state.** For learner *l* and knowledge component *k*, the state is

*s*<sub>lk</sub> = *μ*<sub>k</sub> + *λ*<sub>k</sub> *g*<sub>l</sub> + *u*<sub>lk</sub>, with *g*<sub>l</sub> ~ N(0, 1)
and *u*<sub>lk</sub> ~ N(0, *D*<sub>k</sub>),

where *μ*<sub>k</sub> is the knowledge component's mean, *g*<sub>l</sub> the learner's general level, *λ*<sub>k</sub>
the knowledge component's loading on it (how much the general level counts there), *u*<sub>lk</sub> the deviation
particular to the learner and the knowledge component, and *D*<sub>k</sub> its variance. The prior for a new learner is
therefore N(*μ*<sub>k</sub>, *λ*<sub>k</sub>² + *D*<sub>k</sub>), with the knowledge components correlated through
*g*. *μ*, *λ* and *D* are fitted on the calibration cohort by expectation-maximization of a one-factor model with
missing cells (loadings drawn toward their mean with a standard deviation of 0.5, and each *D*<sub>k</sub> toward the
median *D*). E3's prior-only arm, scored in flight 1, the re-flight and flight 2's primary reading, predicts from this
prior and never updates it.

**An answer.** Item *i* on knowledge component *k*, answered by learner *l* after *x* earlier attempts on *k*, is right
with probability

*P* = *c*<sub>i</sub> + (*d*<sub>i</sub> − *c*<sub>i</sub>) σ(*a*<sub>i</sub> (*m* + *β* log(1 + *x*) − *h* −
*b*<sub>i</sub>) / *κ*), with *κ* = √(1 + π *a*<sub>i</sub>² *v* / 8),

where σ is the logistic function, *m* and *v* the filter's predictive mean and variance of *s*<sub>lk</sub>,
*a*<sub>i</sub> the item's discrimination, *b*<sub>i</sub> its difficulty, *c*<sub>i</sub> its floor for guessing and
*d*<sub>i</sub> its ceiling, *β* one practice slope shared by all knowledge components, and *h* the gap term (below).
Dividing by *κ* averages the logistic curve over the uncertainty in the state (the probit approximation). The floor and
the ceiling are set per item format (multiple choice or constructed response) by a profile likelihood over a grid
(floors 0, 0.02 or 0.05 for constructed responses and 0.05 to 0.35 for multiple choice, ceilings 0.90 to 1.0); *a* and
*b* are fitted per item with priors *b* ~ N(the knowledge component's center, 1) and log *a* ~ N(the center, 0.5²), and
an item with fewer than 30 answers is set to its knowledge component's center.

**The update.** After each answer the filter replaces the exact posterior of *s*<sub>lk</sub> (the belief after the
answer) with the normal distribution that has the same mean and variance. With *g*<sub>o</sub> the derivative of the
answer's log likelihood with respect to the state and *J*<sub>o</sub> its observed information, both at the predictive
mean, the new mean is *m* + *v g*<sub>o</sub> and the new variance *v* − *v*² *J*<sub>o</sub> (moment matching, the
assumed-density step; Minka, 2001). The evidence gathered on (*l*, *k*) is kept as a sum of precisions and their
weighted values, from which the posterior is computed in closed form.

**The discount of old evidence.** Before evidence on (*l*, *k*) is read, its precision and weighted sum are multiplied
by a factor *r* in [0, 1] that falls with the time since the knowledge component's last answer. In the form that flew,
*r* = (1 + 0.1 *t*)<sup>−0.5</sup>, with *t* in days (and *r* = 1 when the time is zero or unknown). Version 1's
default follows Pavlik and Anderson's (2005) Equation 4: the activation is *m* = ln Σ<sub>j</sub>
age<sub>j</sub><sup>−*d*<sub>j</sub></sup> over the earlier answers *j*, with decay *d*<sub>j</sub> = *c*
e<sup>*m*<sub>j−1</sub></sup> + *a*, recall probability *p* = 1 / (1 + exp((*τ* − *m*) / *s*)), the constants of
their Table 1 (*a* = 0.177, *c* = 0.217, *τ* = −0.704, *s* = 0.255, and *h* = 0.025 to scale time between days), and
*r* = *p*(now) / *p*(just after the last answer).

**The pooling of items.** In the flown form every item's *b* and log *a* have the prior N(the knowledge component's
center, *τ*²), where *τ* (one width for *b* and one for log *a*) is re-estimated from the items with at least 30 answers after each pass (the mean
squared distance of their estimates from the center plus their posterior variance, bounded to [0.05, 3]); no item is
set to its center, so an item with few answers stays near it and an item with many is ruled by its own answers.

**The gap term.** For an answer after a gap of at least one hour since the last answer on the knowledge component,
*h* = *θ*<sub>0</sub> + Σ<sub>j=1</sub><sup>9</sup> *θ*<sub>j</sub> *B*<sub>j</sub>(log(1 + gap in days)), a step
*θ*<sub>0</sub> plus a dose that rises with the gap through nine piecewise-linear ramps between knots at 1 hour, 6
hours, 1, 3, 7, 14, 28, 56, 365 and 3,000 days, with each *θ*<sub>j</sub> ≥ 0 for *j* ≥ 1; *h* = 0 otherwise. The ten
parameters are fitted by maximum likelihood with a N(0, 1) prior on each; in the form that flew, on all answers.

</details>

### 4.7 Test flights

A **test flight** is a pre-registered prediction scored once on a held-out public corpus that no part of the model has
been fitted to. Each flight is scoped around one primary claim and may make secondary predictions (pass or fail is
reported, but never decides the verdict) and exploratory readouts (no binding prediction). Before a flight, its full
pipeline is rehearsed on a corpus already spent on development, and its detection floors are run. Flight 1's first
flight was rehearsed on ASSISTments Longitudinal, its second on Bridge to Algebra 2006-07, and flight 2 on half A of
Algebra I 2006-07, with checks of its detection floors on the other two as well. An independent agent
checks the code and records a checksum of every file that will run (a SHA-256 hash, which changes if any byte of
the file changes). The outputs are sealed until the scorer opens them once. A flight's verdict string is written in the registration before any output exists.

Flights 1 and 2 test the knowledge-tracing model. Both use the KDD Cup 2010 Cognitive Tutor logs (Stamper,
Niculescu-Mizil, Ritter, Gordon & Koedinger, 2010). The comparators are the logistic-regression model Best-LR and item
response theory (IRT), which predicts each answer from the learner's ability and the item's difficulty, both fixed over
time; both are implemented as in Gervet et al. (2020), whose published values the harness must reproduce before any
flight result is read. It reproduced them on ASSISTments Longitudinal before flight 1.

Each flight also scored, beside E3 and outside the verdict, an arm that uses E3's calibrated model but never updates
it: each answer is predicted from the knowledge component's mean, the general level and the item's parameters, as if
the learner had given no earlier answer. This prior-only arm shows how much of E3's accuracy comes from following the
learner rather than from the calibration of items and knowledge components. This paper calls it E3's prior-only arm.

Next answers are scored in two ways. The area under the receiver operating characteristic curve (AUC) is the
probability that the model gives a randomly chosen correct answer a higher predicted chance than a randomly chosen wrong
one; 0.5 is chance and 1 is a perfect ranking (Hanley & McNeil, 1982). Calibration asks whether the predicted chances
match the share of answers that were right. The expected calibration error sorts the predictions into ten bins of equal
width and averages, weighted by the number of answers in each bin, the gap between the mean predicted chance and the
share correct (Naeini, Cooper & Hauskrecht, 2015); zero is perfect. The calibration slope is the slope of a logistic
regression of the answers on the logit of the predicted chances (Cox, 1958); 1 is perfect, and a slope below 1 means
the predictions are too extreme.

- **Flight 1, next answers and short-gap retention.** The primary claims were that E3 predicts each learner's next
  answer within 0.02 of Best-LR's AUC, ahead of IRT, and with calibrated probabilities; and that it predicts the drop in
  accuracy after a short break. It was first flown on Bridge to Algebra 2006-07 and failed. After the failure was
  triaged, and fixed on that corpus and ASSISTments Longitudinal, both spent by then, it was flown again on one half of Algebra I 2006-07, split by learner (half A).
- **Flight 2, retention over weeks.** The primary claim was that E3 leaves no detected drop in accuracy after a break
  of a day or more. It was flown on the other half of Algebra I 2006-07 (half B), held untouched until then, with
  five learner folds, so that every model was scored on learners it was not fitted on.

The retention statistic, *T*, is the drop in accuracy after a break of a day or more that a model did not predict:
how much worse learners answered than the model expected on their first answers after the break, compared with how
far their answers within the same sitting fell short of what the model expected. When its interval includes zero, no
unpredicted drop was detected. *T* below zero means the model expected learners to do better after the break than they
did, and *T* above zero means it expected too large a drop. Results are reported on all answers and on the subset *U*,
every answer except steps where the learner asked for a hint before trying. Intervals are 95% percentile bootstrap
intervals: learners are resampled with replacement, the statistic is recomputed on each resample, and the interval
runs between the 2.5th and 97.5th percentiles of the recomputed values (Efron & Tibshirani, 1994). Each model's
predictions are held fixed in the resampling (Section 7.4).

<details class="formal"><summary>Formally: the retention statistic T</summary>

For each answer, the residual is *y* − *p*: the answer (1 right, 0 wrong) minus the model's predicted chance of a right
answer. A gap answer is one given a day or more after the learner's previous answer on the same knowledge-component
combination (in flight 2 every such return is pooled, and 85% of them fall under 28 days); a same-sitting answer is one
given less than an hour after the previous one. Answers are put into strata by their kind (a main problem or a
scaffolding step) and by whether they were the learner's first try. For each learner *u* with both kinds of answer in a
stratum, *D*<sub>u</sub> is the mean residual of the gap answers minus the mean residual of the same-sitting answers,
within strata; *T* is the mean of *D*<sub>u</sub> over those learners. The interval resamples learners 200 times
(`code/studies/simulation/learnersim-v1/model/flights/retention_v2.py`, statistic version 3, and the flight 2 scorer,
`model/score_flight2.py`). Before the flights read *T*, planted worlds checked it: worlds with no planted forgetting
read close to zero, and worlds with planted forgetting read below zero.

</details>

### 4.8 Data

No corpus enters the simulator: it reads no data file, and E3 reads only an answer log. Public corpora enter the work
in six ways: through the published findings that become targets, as the corpora from which the program computed 27 further
targets (Section 4.3), as the corpora on which a handful of settings were sized or fitted, as the held-out corpora of the test flights, as the corpora on which
E3 was developed and the flights were rehearsed (Sections 4.6 and 4.7), and as the corpora on which the knowledge-tracing
model was scored beside published models under an earlier release's protocol (Section 5.4 of version 1.1.0). Raw data are not redistributed; each corpus is
cited as the original source a reader can obtain.

Table 1 lists the corpora whose data the program read for a claim of this version, for a target of the registry (tuned,
held out or report-only), for a setting the simulator reads by default, or for developing, rehearsing and checking the
form of E3 this version carries, with the uses this release's records show for each. Published findings
that became targets are cited as findings, not as corpora, and are listed in the target registry with their sources. One
default setting is sized on published tables of a survey and not on its data (`STAMINA`, from the item-block tables of TIMSS
2019). Some switches that are off by default, and so enter no result of this version, have settings sized on corpora as well:
on Bridge to Algebra 2006-07, Algebra I 2006-07 and ASSISTments Longitudinal, which the table lists, and on the Grade 4 and
Grade 8 student files and the item parameters of TIMSS 2019 (<https://timss2019.org/international-database/>), which it does
not. Five other kinds of use are left out. First, work on forms and options of E3 that this version does not carry, or that
are off by default, is given only where a claim's reasons name it (XES3G5M). Second, counts of what a corpus holds, made
without reading whether an answer was right, to see whether a question could be asked of it, are not given: the study behind
CLM-unseen-skill-sets-compose made such counts on Algebra I 2006-07 and XES3G5M before it settled on its corpus. Third, one
set of the simulated worlds that weigh on CLM-unit-evidence-half-life was laid on another platform's record of practice,
with every answer simulated (Section 5.2); that platform has no row. Fourth, LearnerSim's mechanism record, from which
Appendix A is drawn, gives results of separate studies for or against a mechanism's form, on which no claim, target or default
setting rests. Those on ASSISTments data are effort-persistence, transfer, learning-rate and multi-outcome (ASSISTments
2012-13), long-term (ASSISTments Longitudinal) and engine-decay (both); Section 7.5 says where their code is. Fifth,
studies on which no claim, target or default setting rests, among them the rescored study of PISA 2022 and the cards that bear on no claim (Section 9), may read other
corpora or these. Versions 1.0.0 and 1.1.0 of this table left out corpora and roles given here (Changes in version 1.2.0).

| Corpus | Provider and terms | Where to obtain it | Role in this paper | Learners and answers used |
|---|---|---|---|---|
| KDD Cup 2010 Bridge to Algebra 2006-07, development training file (Stamper et al., 2010) | Cognitive Tutor logs through PSLC DataShop; research use, no redistribution | the KDD Cup 2010 page of PSLC DataShop, with a DataShop account | first flight of flight 1; after that flight, the development of the item pooling and the gap term that E3 flew with from the re-flight on (Section 4.6), the rehearsal of the re-flight and checks of the detection floors of flight 2 (Section 4.7); Tables 7 and 8 of version 1.1.0; the decaying read of E3's evidence (CLM-e3-lazy-read-long-gaps); the error E3's forecasts share within a session (LIM-0061, Section 7.4); one of the three corpora of the accuracy ranges a fit aimed at (Disclosure 2); one of the four corpora of the retention band (Section 7.2); one of the three corpora of a report-only target (`T2b_item_value_lrr`) | flight 1, the development after it and the decaying read: 1,130 learners, 1,817,393 answers; accuracy ranges: 3,679,199 answers; retention band: 1,105 learners |
| KDD Cup 2010 Algebra I 2006-07, development training file, half A (Stamper et al., 2010) | as above | as above; split into two halves by learner, by a fixed rule written before any outcome was read | second flight of flight 1; after it, the rehearsal of flight 2 and checks of its detection floors (Section 4.7); the chunking response-time test (Disclosure 32); Tables 7 and 8 of version 1.1.0; with half B, one of the three corpora of the accuracy ranges a fit aimed at (Disclosure 2); one of the three corpora of a report-only target (`T2b_item_value_lrr`) | flight: 635 learners, 851,236 answers; accuracy ranges, both halves: 2,270,384 answers |
| KDD Cup 2010 Algebra I 2006-07, half B | as above | as above | flight 2; after it, with half A, the accuracy ranges a fit aimed at (Disclosure 2) | flight: 675 learners, 957,236 answers |
| KDD Cup 2010 Bridge to Algebra 2008-09, challenge training file, half A (Stamper et al., 2010) | as above | as above; split into two halves by learner, by a fixed rule, of which half A was used in an earlier flight of the program that this release does not report | the composition of skill sets not met together (CLM-unseen-skill-sets-compose); three tuned targets read from half A (LearnerSim decision D0072): the fall in accuracy on a skill after a gap of 60 days or more (`MF_longgap_drop`; Section 7.2), that change less the change after short gaps (`MF_longgap_vs_short`), and the correlation of a learner's surplus accuracy between successive practice days (`ES_day_carry_r`); one of the three corpora of a report-only target (`T2b_item_value_lrr`; decision D0073) | composition: 1,106 learners with a first attempt at such a set, 8,088 such attempts; the fall after a gap of 60 days or more: 22,787 such gaps; `ES_day_carry_r`: 2,436 learners, 49,041 pairs of days; not a flight corpus of this release |
| ASSISTments 2012-13 skill builders (Feng, Heffernan & Koedinger, 2009) | ASSISTments; research use under its terms of use, no redistribution | the ASSISTments data site, after accepting the terms | the measured quitting curve (Disclosure 15); the second corpus for item memory's short boost (Disclosure 12); two tuned targets (`P1_gain`, `P5_item_repeat`), two held-out targets on the forecast of first attempts and a report-only target (`P1_share`), each with other corpora; the studies behind a third held-out target also read it; with XES3G5M and Eedi, the corpora of the earlier studies in which the code of E3's calibration and update was first written (Section 4.6); one of the four corpora of the retention band (Section 7.2) | quitting curve: 46,514 learners, 5,802,105 answers; item memory: 29,018 learners, 2,711,602 answers; the targets on the forecast of first attempts, the studies behind the third held-out target and the studies E3's code comes from: 9,678 learners, 863,423 answers; the study `P5_item_repeat` cites: 4,834 learners, 436,748 answers; retention band: 18,766 learners; not a flight corpus |
| XES3G5M (Liu et al., 2023) | TAL Education; MIT license | <https://github.com/ai4ed/XES3G5M> | the size and duration of item memory's short boost (Disclosure 2); the learner-data test of conjunctive structure (CLM-e3-pairwise-misses-and); how long a unit's evidence stays informative (CLM-unit-evidence-half-life), with the first measurement of how a learner's general level drifts that the claim's reasons cite; the two sizes of forecast gain at which the bounds of CLM-ktl-claim-scope are computed (card measurement/transfer-battery); with Eedi, estimates of how many correct answers are guesses, which one script of that claim's study reads and no value printed here uses; with ASSISTments 2012-13 and Eedi, the corpora of the earlier studies in which the code of E3's calibration and update was first written (Section 4.6), and later the development of options of E3 that are off by default; two tuned targets (`P1_gain`, `P5_item_repeat`) and three held-out targets (two on the forecast of first attempts and one on how long a forecast of a learner stays informative) with other corpora; two held-out targets on what makes an item difficult, from XES3G5M alone; six report-only targets (`P1_share` with other corpora; `P7_item_ratio`, `SS1_session_carry_r`, `SS2_momentary_lag1_r`, `SS3_item_stability_r` and `SS5_residual_dll_excess` from XES3G5M alone); one of the four corpora of the retention band (Section 7.2) | item memory and `P7_item_ratio`: 9,013 learners, 2,739,000 answers; the targets on the forecast of first attempts: 9,082 learners, 2,757,567 answers; the held-out target on how long a forecast of a learner stays informative, from two studies: 9,082 learners, 2,757,567 answers, and 4,473 learners, 1,360,594 answers; the four `SS` targets and the study `P5_item_repeat` cites: 4,438 learners, 1,351,915 answers; the study behind the two on item difficulty: 14,436 learners, 4,345,276 answers; the test of conjunctive structure: 14,436 learners; how long a unit's evidence stays informative: 7,340 learners, 274,811 first attempts after a gap of a day or more; the drift of the general level: 14,436 learners, 4,391,076 answers; the two forecast gains: 7,341 learners, 253,453 first attempts at a unit not met before; the estimates of guessing: 18,066 learners, 5,308,394 answers; the studies E3's code comes from: 9,082 learners, 2,757,567 answers, and 18,066 learners, 5,492,238 answers; retention band: 18,066 learners; not a flight corpus |
| EDM Cup 2023 (Heffernan & Prihar, 2023) | ASSISTments logs; ASSISTments Data Terms of Use: no commercial use, no redistribution, cite ASSISTments and the dataset | <https://doi.org/10.17605/OSF.IO/YRWUH> | Tables 7 and 8 of version 1.1.0 (CLM-e3-edmcup-ranking); readings of E3's mastery claims against later unit tests in two of the cards behind CLM-scoped-mastery-claim (measurement/mastery-claim-tail and measurement/mastery-claim-qualifiers), from which this article prints no value; one of the four corpora of the retention band (Section 7.2) | benchmark: 29,255 learners, 3,556,155 scored answers; mastery claims: 6,469, 6,337 and 3,158 learners in the three parts one card reads, and 588 learners in the other; retention band: 27,865 learners; not a flight corpus |
| ASSISTments Longitudinal (answers from September 2004 to May 2007, school years 2004-05 to 2006-07; released for the ASSISTments data mining competition of 2017, and called ASSISTments 2017 in some records) | ASSISTments logs; the ASSISTments terms of use for its data (Section 7.5): research use for the stated purpose, no redistribution, code made public | the competition's dataset page, <https://sites.google.com/view/assistmentsdatamining/dataset>, through its sign-up form | the development of E3 before and between the flights: before flight 1, the check that the harness reproduces the published values of Gervet et al. (2020) and the rehearsal of the first flight's pipeline (Section 4.7), and after that flight failed, with Bridge to Algebra 2006-07, the work on the item pooling and the gap term then adopted (Section 4.6); checks of the detection floors of flight 2; the decaying read of E3's evidence (CLM-e3-lazy-read-long-gaps); the error E3's forecasts share within a session (LIM-0061, Section 7.4) | the check, the rehearsal, the development and the decaying read: 1,708 learners, 934,638 answers; not a flight corpus |
| Eedi, the NeurIPS 2020 Education Challenge data (Wang et al., 2020) | Eedi; Creative Commons Attribution-NonCommercial-NoDerivatives 4.0: non-commercial use, no distribution of modified data; the figures here are aggregates the program computed | <https://www.eedischool.com/projects/neurips-education-challenge>, which links the file | four tuned targets (`C4S_bottom`, `C4S_top` and `C4S_gap` from Eedi alone; `P1_gain` with other corpora); three held-out targets (two on the forecast of first attempts and one on how long a forecast of a learner stays informative) with other corpora; four report-only targets (`P1_share` with other corpora; `C4_bottom`, `C4_top` and `C4_gap`, which the `C4S` targets replaced, from Eedi alone); with XES3G5M and ASSISTments 2012-13, the corpora of the earlier studies in which the code of E3's calibration and update was first written (Section 4.6); with XES3G5M, estimates of how many correct answers are guesses, which one script of the study behind CLM-ktl-claim-scope reads and no value printed here uses; the accuracy range on diagnostic questions a fit aimed at (Disclosure 2) | the `C4S` targets: 12,984 learners, 1,026,541 answers given at ages 8.0 to 11.99; at all ages, the targets on the forecast of first attempts and the studies E3's code comes from: 20,009 learners, 3,321,669 answers; the estimates of guessing: 39,624 learners, 6,611,183 answers; the held-out target on how long a forecast of a learner stays informative, from two studies: 20,009 learners, 3,321,669 answers, and 9,977 learners, 1,656,067 answers; the study `P5_item_repeat` cites, which could not build that target from Eedi: 11,770 learners, 1,957,119 answers; the `C4` targets and the accuracy range: 114,605 learners with 20 or more answers; not a flight corpus |
| ASSISTments 2015 skill builders, the 100 most used sets (Heffernan & Heffernan, 2014) | ASSISTments; research use under its terms of use, no redistribution, code made public | <https://sites.google.com/site/assistmentsdata/datasets/2015-assistments-skill-builder-data> | one of the three corpora of the accuracy ranges a fit aimed at (Disclosure 2); two report-only targets on giving up a problem set (`PS2_quit`, `PS2_share`), counted beside the published figures of Kai et al. (2018) | accuracy ranges: 683,801 answers; the `PS2` targets: 19,917 learners, 124,936 pairs of a learner and a set; not a flight corpus |
| EdNet KT1 (Choi et al., 2020) | Riiid; Creative Commons Attribution-NonCommercial 4.0 | <https://github.com/riiid/ednet> | two report-only targets on repeating an item the same day (`TREP0_same_day_repeat_adv`, `TREP1_same_day_repeat_adv`); a second reading of the quitting curve, which sets a bound and no value (Disclosure 15); no setting and no tuned or held-out target | `TREP0`: 13,782 learners; `TREP1`: 5,869 learners; the quitting curve's second reading: 200,000 learners, 24,469,937 answers; not a flight corpus |
| TIMSS 2023 Longitudinal, Grades 4-5 (International Association for the Evaluation of Educational Achievement & TIMSS & PIRLS International Study Center, 2026) | IEA; non-commercial, educational and research use | <https://timss2023.org/longitudinal/data/> | the second source for the band of the value and achievement target (Disclosure 11) | not a flight corpus |

*Table 1. The corpora whose data the program read for a claim, a target, a default setting or the development of E3. A tuned target was used to
set settings, a held-out target was set aside from fitting, and a report-only target is a diagnostic one, reported without a
verdict (Section 4.3); the names in code type are the target registry's keys. No corpus is redistributed with this release.
Counts for the flights are the learners and answers the scorer read, after the harness's own exclusions; for the benchmark on
EDM Cup 2023, the learners and scored answers of its five test folds; every other count is the one the study's record gives for
the rows it read. A target that rests on several corpora has each corpus's count in that corpus's row.*

### 4.9 How the design was arrived at

The model was built in versions, each prompted by a failure of the one before. Its first version had settings chosen
by judgement before any run and was not tuned to the targets. Structural changes followed when the model could not
produce a finding at any setting (for example, a version with no way for prior knowledge to help a new lesson could not
reproduce the link between prior attainment and later gain). The process that now governs a change was written down
after early changes were found to have been tuned to the targets that later judged them. A miss is first checked
against the target, the simulator statistic, the arithmetic and the code, cheapest first, before any setting or
formula is changed. A change then waits for the next registered run on fresh seeds to be adopted. Preliminary runs
made while designing the model are design history, not evidence, and none is cited as a result.

### 4.10 Study cards, claims and their certainty

From version 1.2.0 the results of this release are study cards, and the article argues claims from them. This
section says how each is made, how a claim's certainty is rated, and what the terms of the mastery claims in Section
5.3 mean.

**Study cards.** The studies reported in this version have cards in its snapshot (Section 9), with two exceptions: the
rescored study of PISA 2022 (Changes in version 1.2.0) and the simulations of a drifting general level (Section 5.2).
Some analyses that the disclosures of Section 7 carry from earlier versions, such as the one behind the quitting curve
(Disclosure 15), were made before the program kept cards and have none there. Not every study the program registered
since the previous version has a card. A card is generated from the study's own record, a file the study writes when it is
registered and completes when it is read, or, for a study without that file, from its README, its script and its
outputs. Values are copied from their source, not retyped. A card states, where the study recorded them, the study's
question; its registered prediction, with the verdict strings it could print and the threshold that decides between
them; the methods it used; what it observed, as an estimate with its interval and a pointer to the output that holds
it; the verdict it printed; the decision the verdict led to; any deviation from the registration; its limits; and the
commit at which it was read. A card is cited by its identifier, the study's place in the program's tree of questions
(for example `simulation/reread-b2-adults`), and a card cited outside this article is cited as the release's DOI
followed by that identifier. The article does not restate a card's question, prediction, verdict or deviations; it
links the card.

**Claims.** A claim is a statement about the model or about learners that one or more cards bear on. The claims and
their links to cards are kept in a register. Each claim states its estimand, the quantity it is about; the result that
was expected, quoted from the registration that expected it; its estimate where one statistic carries it; the cards
that bear on it, each with its bearing (it supports the claim, qualifies it by limiting where it holds, or contradicts
it); its certainty with the reasons for it; and the decision it led to. A claim keeps its identifier across versions,
so a later version can say which claims it changed. The register is frozen for this version with the cards.

**Certainty.** A claim's certainty is one of four rungs: high, moderate, low or very low. The rating starts high when
the claim's estimand was read by a study that registered its prediction, its verdicts and a passing detection floor
before any outcome was read, on seeds or data that no earlier choice had used. It then moves down one rung for each
serious concern of five kinds: risk of bias (the prediction was not registered before the outcome, the seeds or data
had already been used to develop the model, the reading rests on an amendment made after a check was read, or the
study's detection floor is known to lack a cause that would produce the same result);
inconsistency (studies of the same estimand disagree); indirectness (the claim is read on the simulator rather than on
learners, on one corpus, or on a population or task other than the one it is about); imprecision (the interval is wide
against the margin that matters, or the reading rests on few cases); and, where it applies, a fitting problem in the
reading itself. A concern that bears on a different estimand from the claim's own does not move its rung. Each rating
was made by an AI agent working in the program, from the cards, and was checked by an independent agent's audit of
the release (Section 9); no person has rated a claim, so every rung in this article is read as a rating of that kind.

**Terms of the mastery claims.** Section 5.3 uses the terms that follow. A *scoped mastery claim* about a learner
states that the learner's domain score on a stated scope (a set of tasks and their weights, under a stated condition)
reaches a cut of .80. E3 issues the claim when its posterior mass on the domain score reaching the cut is at least .95.
A theorem in LearnerSim's formal specification proves that, if six premises hold, the share of claimed learners who
truly meet the cut is at least the threshold less a tolerance ε. The premise that matters here, P4, is that the claims
are calibrated within ε: the share of claimed learners who meet the cut is no more than ε below the claims' mean
posterior mass. The registered tolerance is ε = .05. A task is *announced* when it says which component it calls for,
and *unannounced* when the learner must choose the procedure; a claim names the condition it covers, and the program
takes unannounced as the default. Claims are read at three times: at a learner-component's first crossing of the
threshold (FC); at a first crossing where a component the learner was taught earlier lies next to it in the knowledge
map (a taught neighbor; FC-NB); and on a fixed day, day 120 of the simulated year (FIX120). Coverage is the share of
learner-components that receive a claim, and NBCOV the share of those with a taught neighbor that receive one, since
a rule that claims nothing meets P4 trivially. LAPSE-RLC is a lapse model, fitted on training worlds, that predicts
how often a learner who meets the cut on announced tasks fails an unannounced one, from how long ago the component was
taught (its recency, over a window of N school days), the learner's own rate of unannounced errors and an index of the
component.

<details class="formal"><summary>Formally: P4 and its tolerance</summary>

For a set S of claims, each issued with posterior mass m_i ≥ τ = .95 that the learner's domain score reaches the cut
c = .80, let promised(S) be the mean of m_i over S, and π(S) the latent share of claimed learners whose true domain
score reaches c. The truth is estimated from a probe of 400 draws of the domain per learner, and the probe's noise is
removed with the identity for a noisy probe before π is formed. Then ε(S) = promised(S) − π(S), and premise P4 holds on
S at tolerance .05 when the upper end of ε's 95% learner-bootstrap interval is at most .05, and fails when the lower
end exceeds .05. A negative ε means the claims under-promise.

</details>

### 4.11 The observability map

RQ4 is answered by one study, which asks which distinctions each observation channel can separate before any study
reads structure from real data [card simulation/knowledge-topology-lab]. It compares pairs of worlds. Each world is a
complete account of a population of learners: what each learner knows, how it changes with practice, and how answers
are produced from it. The two worlds of a pair differ on a target the program cares about. One example is whether a
skill needs both of two prerequisites or either one. Another is whether a gain in one domain causes a gain in another
or both rise from a common cause. A third is whether a learner's correct answer was their own or was routed through
help.

For each pair and each observation channel, the study asks whether the two worlds give the same probability
distribution over what the channel records. The channels include a snapshot of which skills each learner has
mastered, an answer log, the joint rates of every pair of skills, a log read at one or two lags, a forecast of a
learner's first answer on a new unit, and probes given before and after practice. If the two distributions are equal,
the channel cannot separate the pair at any sample size, and the pair is a *tie* on that channel. If they differ, the
study reports the number of learners at which the two can be told apart, n<sub>α</sub>, and the pair is a
*separation*. Where a tie leaves a quantity undetermined, the study reports the interval of values consistent with
what the channel records, a *bound*. The results are collected in a table, the observability map, with one row per pair
of worlds and a column per channel or design. The map and the scripts behind each row ship in the code package.

Each result carries a label saying what kind of result it is. EXACT-FINITE marks a result computed exactly from the two
worlds' distributions, with no sampling. SYMBOLIC marks a closed-form derivation, made with a computer algebra system,
for every value of the parameters in a stated range. SOLVER-PROVED-BOUNDED marks the exact optimum of a linear program,
or a solver's proof, for the stated sizes. LEAN-PROVED marks a theorem stated and checked in the Lean proof assistant;
the theorems this article cites ship in LearnerSim 1.2.0's library of supporting proofs, whose build checks that each
rests only on Lean's standard axioms. SIMULATION marks a result read from simulated learners in LearnerSim, under a
registered detection floor. Only the last depends on seeds.

The worlds are small and stated: three skills and the gate that joins them, two domains and a common factor, four
cells of a claim, a population whose choice of help depends on something the log does not record. They are not fitted
to any corpus. A tie in such a world shows that the channel cannot separate the target wherever the world's form can
hold, and so that a study reading that channel cannot settle the question. It does not show that real learners take
that form. A separation shows that the channel can separate the target where the worlds hold, at the stated size.

Before it called any cell from simulated data, the study checked its rule for calling a cell on three cells whose answer
was known exactly: the direction of a prerequisite under a fixed order, mastery patterns with and without noise, and
the paired worlds of a learning curve. Its calls agreed with the exact results on all three. The paired worlds are
written in a reduced form of LearnerSim's core, which transcribes the release's update rules: the rules it transcribes
are identical in LearnerSim 1.2.0.

One part of the study is an observing-system simulation experiment, a design taken from weather forecasting, in which
a known world is simulated and candidate observing systems are judged by whether they recover it
[card simulation/knowledge-topology-lab/osse]. In LearnerSim, at an equal budget of 12 answers per learner beyond a log
of 24 practice answers, observation designs were asked to separate five targets from a twin world matched to the
target's own log, at 1,500 learners per world. Six designs were run for every target: the log extended, probes after a
delay, items never seen in practice, paired probes with and without help, integrated tasks, and probes before and
after practice. A seventh, an assigned order of lessons, was run only for the two targets on prerequisites (a
prerequisite's direction and a gate's form), so the study has 32 cells of a design and a target. For each design and target the study reports n\*, the number of learners per world at
which the design's registered test would separate the pair, with a 90% interval from a bootstrap that resamples the
paired worlds jointly. It then compares each of the map's calls with what the simulation found.

Parts of the study are not claims of this version, because they read simulator code that LearnerSim 1.2.0 does not
hold. They are a state for schemas composed from several skills, the rows on learning dynamics that use it, the parts
of the analysis of coarse grains that need it, and a reading of the paired worlds in the full simulator at a
development commit. Section 9 names the commits the included parts ran at.

<details class="formal"><summary>Formally: a tie, a separation and a bound</summary>

Let worlds *W*<sub>1</sub> and *W*<sub>2</sub> each give a probability distribution over the record *Y* that a channel
*c* produces for one learner, *P*<sub>1</sub><sup>c</sup> and *P*<sub>2</sub><sup>c</sup>, and let τ(*W*) be the
target. The pair is a *tie* on *c* when *P*<sub>1</sub><sup>c</sup> = *P*<sub>2</sub><sup>c</sup> and
τ(*W*<sub>1</sub>) ≠ τ(*W*<sub>2</sub>): then for *n* independent learners the two give the same distribution of
records at every *n*. Otherwise the Bayes error of telling them apart from *n* learners, with equal prior weight, is at
most ½ exp(−*n* *C*), where *C* is the Chernoff information between *P*<sub>1</sub><sup>c</sup> and
*P*<sub>2</sub><sup>c</sup>, and n<sub>α</sub> is the smallest *n* at which that bound reaches α = .05. A *bound* on τ
is [min τ(*W*), max τ(*W*)] over all worlds *W* in the stated class with *P*<sup>c</sup>(*W*) =
*P*<sup>c</sup>(*W*<sub>1</sub>); in the rows this article cites it is a linear program over the world's finite
distribution, solved exactly.

</details>

## 5. Claims

This section states the release's 19 claims, one subsection per research question. Each claim is stated in plain words,
argued from the cards that bear on it, and cited by its identifier with its cards in brackets. Its certainty is the
register's rung, quoted with its reasons (Section 4.10). The numbers are those of the claim register and the cards,
printed once from their source; each card gives, where the study recorded them, its registration, its outputs and its
limits, and the register gives each claim's estimand and the result that was expected. Table 2 lists the claims.

| Claim | Question | Certainty | Status | Cards |
|---|---|---|---|---|
| CLM-tuned-findings-1-1-0 | RQ1 | low | open | 2 |
| CLM-known-answer-battery-1-1-0 | RQ1 | low | open | 1 |
| CLM-spacing-b2-adults | RQ1 | moderate | open | 7 |
| CLM-lesson-encoding-form | RQ1 | moderate | open | 6 |
| CLM-e3-retention-after-break | RQ2 | moderate | open | 2 |
| CLM-e3-edmcup-ranking | RQ2 | low | open | 2 |
| CLM-e3-lazy-read-long-gaps | RQ2 | moderate | open | 1 |
| CLM-e3-pairwise-misses-and | RQ2 | moderate | open | 3 |
| CLM-g-share-early-speed | RQ2 | very low | open | 1 |
| CLM-unit-evidence-half-life | RQ2 | very low | open | 1 |
| CLM-scoped-mastery-claim | RQ3 | low | contradicted | 10 |
| CLM-unannounced-claim-lapse-rlc | RQ3 | moderate | open | 2 |
| CLM-mastery-claim-policy | RQ3 | low | open | 3 |
| CLM-mixed-practice-s30 | RQ3 | very low | contradicted | 2 |
| CLM-ktl-outcome-ties | RQ4 | low | open | 1 |
| CLM-ktl-claim-scope | RQ4 | low | open | 1 |
| CLM-ktl-separating-designs | RQ4 | low | open | 1 |
| CLM-ktl-osse-designs | RQ4 | low | open | 2 |
| CLM-unseen-skill-sets-compose | RQ4 | low | open | 1 |

*Table 2. The claims of version 1.2.0, with the research question each answers, its certainty and status in the claim
register, and the number of cards that bear on it. A claim's status is open while it stands as stated, and
contradicted when the cards that read its own estimand go against it. Source: the claim register in the cards
snapshot.*

### 5.1 RQ1: what the calibrated model reproduces and what it misses

Four claims answer the first question. Two re-read, on this version's release base, findings that version 1.1.0 read on
its own base, and two are new readings on simulated adults.

**The calibrated model fits 26 of the 32 tuned findings its calibration scores
[CLM-tuned-findings-1-1-0; cards simulation/release-1-1-0-reread, simulation/pi-band-recount].** On the release base,
26 of the 32 scored tuned findings have their simulated means inside the bands the pinned target registry records.
Version 1.1.0 scored 28 of these findings and found 27 inside; on this version's base 24 of those 28 are inside. Three
fall just outside after the correction to the release base (Changes in version 1.2.0): the correlations of effort and of
the value a learner places on mathematics with achievement, each above its band by less than .01, and the association of performance-avoidance goals with
achievement, below its band by .001. The big-fish-little-pond ratio lies outside, as it did in version 1.1.0. The
other four scored findings are newly scored, because the calibration's readout now computes them: two lie inside and
two outside, interleaving's advantage on the first test below its band by .005 and the fall in accuracy after a long gap
above its band by .023. The count is read on four spent seeds per finding, and it is a fit, not a prediction: these are
the findings the calibration chose its settings to reproduce, so a finding inside its band shows that the settings
found can produce it, not that the model would have predicted it. The count also depends on the bands. The bands of
seven of the 28 findings version 1.1.0 scored were made prediction intervals, which are wider, after version 1.1.0's
readings were committed and before this version's readings were made. Under the earlier bands 22 of those 28 are inside
on this version's base, as on version 1.1.0's, and two of the six outside come inside only under the new bands. The
recount under prediction intervals registered its expected direction (that the count rises), and the count rises from
22 to 25 of 28; no count was registered for the re-read itself. The register rates the claim low: it starts high and
loses two rungs for risk of bias, because no count was registered, the findings are calibration targets, and seven
bands were set after version 1.1.0's readings. The card gives the rows.

**The model gives the registered result of seven of the eight scored known-answer designs
[CLM-known-answer-battery-1-1-0; card simulation/release-1-1-0-reread].** On the release base, the known-answer battery
gives the registered direction for five designs (B1, B2, B5, B6 and B7) and the registered null for two (B3 and B4).
Spacing at equal dose (B2) shows a small effect in its registered direction, *g* +0.036 [+0.018, +0.054] over spent
seeds 0 to 9, far below its band of 0.4 to 1.5; on version 1.1.0's base it showed no detectable effect, +0.026
[−0.005, +0.058], so the change of verdict is a change of +0.010 that lies inside version 1.1.0's interval, and the
battery still does not reproduce spacing's size. Productive failure (B8) still turns into a small benefit, +0.034
[+0.016, +0.052], where the registration allowed a cost or none. Each design's expectation was registered before any run. The register rates the claim low. It loses one
rung for risk of bias, because the battery is a diagnostic on seeds already used to develop the base and B1 lies above
its size band, so it is scored on sign only (LIM-0054, LIM-0022). It loses another for indirectness, because the
battery runs at a floor: test accuracy is .12 to .37 against .42 to .81 in its sources, which compresses every
contrast, so the null results for B3 and B4, and B2's small effect, say little (LIM-0018). The card gives the
contrasts.

**On simulated adults the model does not reproduce the spacing effect
[CLM-spacing-b2-adults; cards simulation/spacing-e4, simulation/spacing-e5, simulation/spacing-adult-b2,
simulation/spacing-b2-source, simulation/spacing-e6, simulation/reread-b2-adults, simulation/b2-se-mastered].**
Rohrer and Taylor's (2007) first experiment gave college students the same number of problems either in one session
or spread over two, and found the spaced group ahead by *g* .617 at one week. The known answer B2 reads the same
contrast in the simulator, on the source's problem sets, against a band of .4 to 1.5. The simulator's ages are 8 to
11, so to read B2 as the source's test the study built simulated adults (age 19.5 after five simulated school years),
with and without a prerequisite course the simulator teaches itself, under the release lesson and under a changed
lesson from an earlier spacing study. In every one of these populations the one-week *g* is +0.006 to +0.024, and the
four-week *g* +0.008 to +0.023, far below the source's .617 and the band. The best one-week reading, on school-built
adults under the release lesson, is +0.024 [−0.011, +0.059]; on the coursed adults, where the precondition below is
read, the best is +0.015 [−0.011, +0.040], also under the release lesson.

The claim does not say that the model's account of spacing is wrong for adults, because the simulated adults are not
the source's learners. The source's students answered most of the first problems correctly after the lesson. An earlier
study of the source's design registered a precondition for reading B2 as the source's test (card
simulation/spacing-b2-source): accuracy on the first two unassisted problems (FIRST) between .789 and .939, and at least
.875 on attempts that were not guesses. The simulated adults reach .652 (coursed)
and .669 (school-built) under the release lesson, and .714 and .723 under the changed lesson; on the coursed adults,
where the precondition is read, the best is .714 [.694, .734]. So the precondition is not met and B2 is reported as
not read as the source's test. Earlier cards read B2 on candidate bases before this one and on spent seeds; they
qualify or support the claim but read different estimands. The register rates the claim moderate: the one reading of
its estimand was registered before its seeds were first read, on seeds no fit had used and with a passing floor, and it loses one rung
for indirectness, because it is read on the simulator only and no population it builds meets the precondition. The
miss is a stated limitation of this version (LIM-0018), and its cause is not shown.

Meeting the precondition does not bring the effect. Adults who have mastered the prerequisites and are taught with the
changed lesson form of the next claim meet it (FIRST .900 [.883, .917], and .931 on attempts that were not guesses),
and B2 read on them, registered in advance, on seeds no fit had used and with a passing floor, is +0.005 [−0.021, +0.031] at one
week and +0.006 [−0.021, +0.033] at four weeks, so spaced practice is not shown to beat heavy-massed practice at either
check, and both are far below the band (card simulation/b2-se-mastered). That reading
is of another population and another lesson, so it does not move the claim's rung, but it weighs against the adults'
first-problem accuracy as the cause. Which of the remaining differences keeps the effect away is not shown: how little
of the taught procedure the lesson leaves the adults knowing (their knowledge level, K), which the earlier study names
first; ages outside the calibrated range; or the form of memory.

**A changed lesson brings simulated adults who know the prerequisites to the source's first-problem accuracy
[CLM-lesson-encoding-form; cards simulation/lesson-encoding, simulation/lesson-encoding-r2,
simulation/lesson-encoding-r3, simulation/answer-step, simulation/reread-lesson-form, simulation/b2-se-mastered].**
The precondition above asks how well learners do on the first problems after a lesson. On simulated adults who have
mastered the prerequisites, once they know the procedure, FIRST is .934 [.924, .944], inside the registered band. The
release lesson brings them to FIRST .820 [.773, .868], but misses the precondition as it was registered for this
question, which also asks that at least .90 of the learners with one of the two problems right have both right
(FIRST_C .871). A lesson form adopted in the program's studies (a gate that lets a lesson attach only to the
prerequisites in its scope, with no term for how recently they were practiced, and no cap on how many elements of the
lesson interact) meets it, with FIRST .913 [.891, .936] and FIRST_C .943, and raises first-problem accuracy over the
release lesson by +0.093 [+0.046, +0.139]. A second reading of the same form, on other seeds no fit had used, agrees (card
simulation/b2-se-mastered).

The lesson form is not part of LearnerSim or of the release base; a change to the base needs a review of its bands
and a refit, and is left to a later version. The claim also records what the form does not do. Under the novice band
and the definition of what a lesson taught that the earlier rounds registered (both since replaced), no fitted pairing
of a worked example's yield and its cost to working memory gives both the novices' advantage from worked examples and
the expertise reversal; under the band drawn as a prediction interval, two of six fitted arms meet all three registered
conditions, and the later definition of what was taught, as a unit, was not read. The register rates the claim
moderate: two readings of the form on seeds no fit had used agree, and it loses one rung for indirectness, because it is read on
the simulator only, the form is outside the simulator, and adults lie outside the calibrated ages (LIM-0050).

**Answer to RQ1.** On the release base the calibrated model fits 26 of the 32 tuned findings its calibration scores
and gives the registered result for seven of the eight scored designs with a published answer, but both are fits
or diagnostics on seeds already used and are rated low. It does not reproduce the size of the spacing effect, either at
equal dose on simulated children, where it now gives the effect's direction, or on simulated adults built to match the source's learners. The release lesson leaves those
adults less accurate on the first problems than the source's learners were, so their reading is not the source's test;
but adults taught with a changed lesson that reaches that accuracy still show almost none of the effect, so the cause of
the miss is not shown.

### 5.2 RQ2: what the knowledge-tracing model predicts and what it can miss

Six claims answer the second question. Two carry version 1.1.0's results on tutor logs; four are new, and two of
those are readings of the simulator's own generator rather than of learners.

**On held-out tutor logs, E3 left no detected drop in accuracy after a break
[CLM-e3-retention-after-break; cards simulation/flight2-retention, measurement/flight1-bridge06].** In flight 2, on
held-out logs from a tutor for Algebra I, the drop in accuracy after a break of a day or more that E3 did not predict
was +0.003 [−0.003, +0.008], inside the registered band of ±.03, where Best-LR left a drop of −0.063 [−0.068,
−0.058] unpredicted. The registration was written before the held-out half was opened, its prior for a pass was .13,
and the held-out answers were read once. In flight 1, on a different corpus (Bridge to Algebra 2006-07), the form of
E3 flown before its fix missed the drop, so that card qualifies the claim but is not a like-for-like contrast. The
register rates the claim moderate. It loses one rung for indirectness: one corpus, one subject and one tutor, and no
break longer than that corpus's longest (LIM-0051); three rival explanations of the drop (the learner's position in
the curriculum, the day and the time) were excluded only as the whole drop (LIM-0057); and the answer subset read rests
on a rule-coded filter of hint requests with no second coder, though all answers agree. E3 counts a learner's answers
within a session as independent (LIM-0061, Section 7.4). The claim reads E3's point forecasts, not its intervals, and
its interval resamples learners, so that limitation does not enter the interval; whether it moves the same-session
residuals the drop is measured against has not been read, and it changes no rung. Version 1.1.0's Table 6 gives
the flights' results.

**On logs from a tutor not used to develop it, E3 ranks fourth of eight models
[CLM-e3-edmcup-ranking; cards models/e3-benchmark-protocol, models/state-estimator-benchmark].** On EDM Cup 2023, E3 in
version 1's default form scores a mean AUC of 0.8344 (lowest fold 0.8317, highest 0.8379), inside the range registered
for it before any run. In single unpaired fits, with no difference between models tested, that places it fourth of
eight models, about .001 below the model above it (IEKT, .8353) and .005 above the one below (DKT, .8291), and above
Best-LR. The benchmark trained its deep models for at most 20 epochs, stopping after two without improvement, and did
not record where each fit stopped, so some of their scores may be floors and the order could change with longer training
(LIM-0063). The form as flown scored 0.8320, but no prediction was registered for it, and its EDM Cup scores were known
before the registration. The register rates the claim low: it loses one rung for risk of bias, because the version 1
form's range was registered with the flown form's score already known, and one for imprecision, because the rank rests
on a gap of about .001 inside the range of the folds. The claim rests on E3's point forecasts, whose ranking E3's
counting of a session's answers as independent (LIM-0061) could shift; that has not been read, and it changes no rung.
Version 1.1.0's Tables 7 and 8 give the rows.

**Decaying E3's evidence before it predicts does not separate from reading it as it stands
[CLM-e3-lazy-read-long-gaps; card models/e3-decay-read].** E3 discounts old evidence when it next updates (a lazy
read). An alternative decays the evidence for the time elapsed before each prediction. On held-out answers from two
corpora, the difference in log loss per answer, the lazy read's minus the decaying read's, after gaps of 7 days or
more is −0.0058 [−0.0076, −0.0041] on ASSISTments Longitudinal and +0.0063 [+0.0037, +0.0088] on Bridge to Algebra 2006-07, so
decaying first helps on one corpus and hurts on the other, and the registered verdict for adopting it was not reached.
The simulator's default stays the lazy read, with a caveat for long gaps. The register rates the claim moderate: it was
registered before any run, on real held-out answers from two corpora with tight intervals of opposite sign, and it
loses one rung for risk of bias, because both corpora were used in developing E3 and the registered detection floor
failed and was replaced before any real job. Both reads share E3's counting of a session's answers as
independent (LIM-0061), and the intervals resample learners; whether the difference after long gaps changes once
that is corrected has not been read, and it changes no rung.

**A learner's standing on a unit predicts their answers less well the longer the unit has gone unpracticed, which is
not by itself evidence of fading [CLM-unit-evidence-half-life; card measurement/unit-fade].** The study asked whether a learner's standing on a unit,
measured against the learner's own level before a break, predicts the first attempt at a new item of that unit less
well the longer the unit has gone unpracticed. On the training learners of one tutoring corpus (XES3G5M; 274,811 first
attempts after a gap of a day or more, from 7,340 learners), it does. The weight of a term that halves every 30 days
since the unit's last practice, read within learner, is +0.739 [+0.451, +1.027], with an interval clustered by
learner, so the standing carries more weight on recently practiced units, and the registered pass verdict, which the study
named FADE, was reached. Fitted as an exponential, the weight's half-life is 21 days, and a learner bootstrap puts it between 15 and
45 days; no half-life was registered, so that value is reported, not tested. The study's detection floor, run on
synthetic answers laid on the corpus's own record of practice, found the planted fading in every world whose half-life
was 60 days or less. Its estimate of the half-life read high where the half-life was 30 days, with a median of 45 days over ten
worlds; where it was 60 days its median was 60, though the middle half of those worlds read from 45 to 90 days. The
reading concerns how long a unit's evidence stays informative about a learner, not whether the learner's level falls
during the absence. It does not set how fast E3 should let a unit's evidence decay toward the learner's level, and no default was changed
from it.

The register rates the claim very low. It starts high, registered with a detection floor on fresh seeds and read once.
It loses one rung for risk of bias because the corpus was used in developing E3, and a second because the floor held
no world with a cause that produces the same fall without any fading, described next. It loses one for indirectness:
it reads one corpus and one curriculum, its clock is the time since practice rather than time off task, and units left
for more than a month may differ from others in ways the floor does not hold.

The floor held no world in which a learner's general level drifts from day to day. In simulated worlds built since on
another platform's practice record, with such a drift and no fading, a closely related model using the same measure of
standing reported a fade, so some or all of the fall in weight may come from drift. The size of the drift in those
worlds was chosen. A first measurement on this corpus finds that the general level does drift, less strongly and more
slowly than in those worlds. In simulated worlds with the measured drift and no unit-specific state at all, a
learner's recent standing on a unit carried at least as much weight after a short gap as it does in the corpus. In 40
simulated worlds laid on this corpus's own record of practice, with the measured drift, no unit-specific state and no
fading, the study's own model reported a fade in every one, with a mean fade term of +0.96 against the +0.739 read on
the corpus; a later version of the model, with one more term, put the half-life between 15 and 45 days in 17 of them.
In 20 worlds without the drift and without fading it reported none. So drift alone can produce a fall in weight of
this size, and the study's floor does not support reading the fall as fading. This version includes no reading that
controls for drift. Those simulations are not in this release's package.

**E3's pairwise model of what a learner knows can miss conjunctive prerequisites
[CLM-e3-pairwise-misses-and; cards learners/forest-and-trees, learners/forest-and-trees/k3-corpus,
identifiability/structure-composition-bridge].** E3 relates components in pairs. A test for structure
that pairs cannot represent, a three-way term conditional on the learners' latent levels, finds conjunctive structure
(a component that depends partly on the weaker of two others, LearnerSim's composites being half the minimum and
half the mean of their members) beyond the pairwise model in LearnerSim's own generator, at 20,000 learners.
The test's excess is not zero where there is nothing to find: in matched simulated worlds whose composites follow the
pairwise model's own compensatory form, the three-way excess over the pairwise model's bootstrap mean is +0.030
[−0.012, +0.071]. In the generator's worlds it is +0.086 [+0.064, +0.108], so the excess beyond the matched worlds is
+0.056 [+0.015, +0.097] (the difference of two sets of five worlds, with a Welch interval). The registered verdict
counts worlds in which some triple of items clears a familywise bar, and the matched worlds gave no such triple in any
of five, so the verdict does not rest on that offset. Of the seven times a triple cleared the bar, six were at the
generator's other conjunctive composite in a domain, the one on three components rather than the pair on which the
floor planted its gate. The generator builds both composites the same way, so these are hits at structure it holds. So E3's form can
miss prerequisites of this kind. Whether such structure exists in real learners has been tested once, and it was not detected:
on the training learners of a public tutoring corpus (XES3G5M), the same kind of three-way term, read on questions tagged
with two curriculum modules against a compensatory model fitted to each pair of modules, detected no conjunctive or
disjunctive structure: the registered pooled excess over 13 module pairs is −0.039 [−0.105, +0.026]. One of the 13
pairs failed the registered positivity check, which needs at least ten rows (one learner's answer to one question) in each of the reading's eight cells:
one module's score sat at its ceiling, so no learner was above its median and four cells were empty, and for that pair
the question could not be answered. The registered code did not set the pair aside, so the registered estimate
includes it. Read without it, after the fact, the pooled excess over the 12 readable pairs is −0.051 [−0.127, +0.026]
(its interval from the per-pair bootstraps, taken as independent), still inside the registered margin of ±0.130, and
no pair is a hit either way. That reading was at the grain of
modules only; a conjunction among the skills inside one module, or among finer skills, could not be read on that corpus,
and its detection floor passed only after an amendment made before any response was read. It qualifies the claim's
implication for learners and leaves its reading of the generator unchanged. A second reading of learners, on another
corpus and a different question, did not find a conjunctive product either: on half of one tutor's logs, learners'
first attempts at sets of skills they had not met together were answered better, and were less tied to the parts, than
in a simulated world that follows the conjunctive product on the same record (Section 5.4,
CLM-unseen-skill-sets-compose). It also qualifies the claim's implication for learners and leaves its
reading of the generator unchanged. The register rates the claim
moderate: it was registered with a detection floor and deranged controls and read on fresh worlds, and it loses one
rung for imprecision, because it is read only at 20,000 learners (not at 6,000, and the floor fails at 3,000), in four
of five worlds, with the strength check passing near its edge.

**The general factor's share of what a learner knows was not shown to predict faster early learning
[CLM-g-share-early-speed; card learners/forest-and-trees/pruning-rules].** The study asked whether, across simulated
worlds, the share of a late snapshot of learners' knowledge carried by a general factor predicts faster learning
early on, the direction it registered in a one-sided test. It was not shown to, and on this version's release base
the question is unanswered: read again after the corrected setting, under an amendment decided after the first floor was
read, the test's detection floor fails (a world built with the effect reads a correlation of +.524, p .099), so its
verdict is unanswerable. Descriptively the two run the other way: the mean correlation is −0.307 [−0.427, −0.188]. This
is a reading of the simulator only. The register rates the claim very low: as registered, every verdict was
unanswerable because the pooled positivity check failed, the reading rests on the amendment, and the opposite sign is
read from a one-sided test of the other direction, which costs two rungs for risk of bias; the failed floor costs one
more, for imprecision.

**Answer to RQ2.** On held-out logs from one tutor, E3 in the form flown predicted the drop in accuracy after a break,
where the established models scored beside it did not, and on a tutor's logs not used to develop it, its version 1
form ranks among the published models at predicting next answers, though the ranking is not a tested difference. How
it reads evidence over long gaps is not settled by the two corpora tested. Its pairwise form can miss conjunctive
structure in the simulator's generator; on one tutoring corpus, read at the grain of curriculum modules, no such
structure was detected in learners' answers. On that corpus, in a development reading (the corpus was already used in
developing E3), a learner's standing on a unit loses half its
predictive weight in about 21 days after the unit was last practiced, with a learner bootstrap of 15 to 45 days; that
half-life was reported, not registered, and the registered result is only that the weight falls with
time. A drift in the learner's general level, as measured on this corpus, can produce a fall of this size with no
fading, so the reading is not evidence of fading by itself.

### 5.3 RQ3: when E3's estimate may be stated as a mastery claim

Four claims answer the third question. All four are readings of the simulator, in which a learner's true domain score
is known; none is a reading of real learners, so a premise that the simulator's learners stand for real ones is
untested (LIM-0021, LIM-0052). All four issue claims from E3's posterior mass, which is what E3's counting of a
session's answers as independent narrows where those answers share error (LIM-0061, Section 7.4). That was found on
real tutor logs; whether the simulated learners' answers share error within a session has not been read, so the
readings below are not re-read under it, and it changes no claim's rung. On real learners whose answers share error within a session, claims
issued from it would rest on a posterior narrower than the data support.

**E3's scoped mastery claims over-promise at issuance [CLM-scoped-mastery-claim; cards measurement/mastery-claim-heldout,
measurement/mastery-claim-qualifiers, measurement/mastery-claim-tail, measurement/claim-tail-vsource,
measurement/mastery-claim-grid-fix, measurement/claim-tail-calibration, measurement/claim-day-miss,
measurement/claim-condition, measurement/claim-lapse-recency, measurement/claim-mixed-practice].** The claim is the
theorem's guarantee: of the learners E3 issues a scoped mastery claim to, the share who meet the cut is at least the
claims' mean posterior mass less ε = .05. Its status is contradicted. Read at each learner-component's first claim,
the claims over-promise by ε +0.069 [+0.064, +0.072], above the tolerance. A held-out check of a different statistic
agrees in direction: claims expected to hold at .976 held at .872 (a gap of −.103 on 22,126 claims). The theorem
therefore does not yet license claims at a threshold of .95 from E3 as it stands. Claims read on a fixed day hold, but
they are a different estimand from claims at issuance, not a disagreement. The claims are issued from E3's posterior
mass, which E3's counting of a session's answers as independent narrows where those answers share error (LIM-0061);
it changes no rung. The register rates the claim low. It loses
one rung for risk of bias, because its own estimand is read only on the seeds on which E3's claims were developed, and
one for indirectness, because truth is the simulator's, the premise that the simulator stands for learners is untested,
and the premise that a claim's scope matches the decision it serves is not supported.

**A lapse model issues unannounced claims that keep their promise, but few of them
[CLM-unannounced-claim-lapse-rlc; cards measurement/claim-lapse-recency, measurement/claim-condition].** A claim that
covers unannounced tasks can be issued from evidence gathered mostly on announced ones only through a model that
predicts unannounced performance. LAPSE-RLC does this, and on fresh simulated worlds its claims meet P4 on unannounced
truth at first crossing, at first crossing with a taught neighbor, and on day 120. On the claims with a taught
neighbor, ε is −0.054 [−0.071, −0.043]: the claims under-promise, which is within the tolerance and on the safe side.
They are few. Of the learner-components with a taught neighbor, 0.7% receive one (NBCOV .007, 234 claims), where
E3 as it stands, read as an unannounced claim, claimed 16.4% of them, with claims that fail P4. Over all eligible
learner-components (those with an answer on some claim day), LAPSE-RLC's coverage is .123 [.120, .127]. The recency
window is chosen by the registered rule, the largest likelihood on the training worlds, from a grid of six; it chose 45
school days. A refit of every window from several starts, with a convergence check written before it, also finds 45
the best, but it does not confirm the choice as its rule requires, because at the longest window, 90 school days, one
coefficient stops at its bound [measurement/claim-lapse-recency]. The register rates the
claim moderate: it was registered with a floor and positivity check, fitted on training worlds and read on fresh seeds,
and it loses one rung for indirectness, because it reads the simulator only and the pass is narrow and was chosen among
three registered lapse models. LearnerSim 1.2.0 makes LAPSE-RLC its default reader of unannounced claims. Its claims, like the others in this
section, are issued from E3's posterior mass, so LIM-0061 bears on them as it does on the scoped claim.

**A mastery claim states a typical day's score with its interval and names its task condition
[CLM-mastery-claim-policy; cards measurement/claim-day-miss, measurement/mastery-claim-grid-fix,
measurement/vstate-occasion].** The claim is a policy for what a mastery claim states. It states the learner's domain
score on a typical day with its central credible interval, read from a continuous curve of the domain score rather than
a grid, and names the task condition it covers, unannounced by default. The evidence for the last part is that E3's
miss on the day a claim is made comes from the change of cue when the curriculum switches to a new component, not from
forgetting: announcing the component removes the whole pattern (the share removed is 1.03 [1.02, 1.04], where a share
of 1 removes all of it), and the registered reading found that loss of the learner's state carries none of it. The
grid that the continuous curve replaced decided differently from the rule on posterior mass on 8 of 970,314 decisions,
and the continuous reader decides as the mass rule does. The claim days read hold no break before them, so forgetting
over a long gap was not tested (LIM-0017). The central credible interval the policy states is E3's, so on learners
whose answers share error within a session it is narrower than the data support (LIM-0061). The register rates the
claim low: no result was registered for the policy
itself and its evidence was read on seeds already used, which costs one rung for risk of bias, and it reads the
simulator only, which costs one for indirectness. A third card asked how much of the claim's error the learner's state
on the day carries. Its knock-out of that state raised E3's error rather than lowering it (by 0.287 [0.247, 0.328]
logit²), so the part of the interval that the day's state would add is not separated by that design
[measurement/vstate-occasion].

**Mixed practice after a curriculum switch raises unannounced learning in the simulated course, but its gain in
unannounced claims did not hold at the corrected base [CLM-mixed-practice-s30; card measurement/claim-mixed-practice].**
The claim was that replacing 60% of practice on the 22 school days after each curriculum switch (30% over each 45-day
window) with unannounced items of earlier components (S30) raises the coverage of unannounced claims with taught
neighbors, with P4 holding, and raises unannounced learning without lowering announced learning beyond the registered
margin. When the card was first read, S30 raised that coverage to .065, against .027 without it. Read again on the
same seeds at the corrected base, S30's coverage is .027 [.025, .029] against .029 for the status quo, a paired
difference of −0.0013 [−0.0034, +0.0005], so the registered verdict is that no design is recommended, and the register
records the claim as contradicted. The learning half still holds: unannounced learning at the end of the year rises
under S30, and announced learning stays within the margin. S30's lapse model, refitted on the corrected training
worlds, has its learner and component coefficients at the registered bound, and the refit converges at no window. A
diagnostic run after the reading, not a registered test, applied the reader fitted at the first reading to the corrected
read worlds and found .065 [.062, .069]. What the diagnostic shows is that the first reading's fit still gives the old
coverage on the new worlds, which points to the refitted lapse model rather than the simulated worlds as where the
change arose; it does not establish that, and the registered verdict stands. The register
rates the claim very low. It loses one rung for risk of bias, because the registered reading rests on a fit that has
not converged; one for inconsistency, because the two readers disagree on the same worlds; and one for indirectness:
one simulated course, the simulator's truth only, and a cost that rests on constants with no source. In LearnerSim
1.2.0 S30 is a switch that is off by default and a design for the simulated course, not a change to the base. Under
the programme's rule for a reading whose method broke, the standard repair was registered before it ran and checked on
the training worlds only [card measurement/claim-mixed-practice-repair]: a penalized fit of the same lapse model. S30's
learner and component coefficients stayed at the bound at every window, because the fit keeps improving past the
bound toward lapses that are all-or-nothing within a cell, which the lapse model cannot represent. The repair failed,
no read world was opened, and the recommendation of S30 (R1201) is withdrawn; a lapse model that can represent S30's
training data is a separate study.

**Answer to RQ3.** In the simulator, E3's estimate may not yet be stated as a mastery claim at a threshold of .95 with
the theorem's guarantee: at issuance its claims promise more than the share of claimed learners who meet the cut, by
more than the tolerance. A claim covering unannounced tasks keeps its promise when it is read through a model of lapses,
but that model claims only 0.7% of the learner-components with a taught neighbor (12.3% of all eligible
learner-components). Mixing earlier components into practice after each switch raises unannounced learning, but at
the corrected base it was not shown to raise that share. What a claim states, and the condition it covers, follow from where
E3's miss comes from. None of this has been read on real learners.

### 5.4 RQ4: which distinctions the observation channels can separate

Five claims answer the fourth question. Three rest on exact results: distributions computed exactly, closed-form
derivations, solver optima and theorems checked in the Lean proof assistant, all in small stated worlds (Section 4.11).
One rests on simulation in LearnerSim, and one on a tutor's logs. The four that rest on exact results and on
simulation each cite the rows of the observability map their numbers come from, as "map row" and the row's identifier;
the map ships in the code package with the scripts behind each row, and the values this section prints for those four
claims are checked against the study's outputs by a script that ships with them
(`code/studies/simulation/knowledge-topology-lab/paper_values.py`). The claim read on a tutor's logs cites no map row,
and that script does not check it: the values printed for it are checked against the composition study's outputs by
this report's provenance, and its detection floor is recomputed from the shipped per-world records by the
`composition-bridge-floor` step of `reproduce.py` (Section 9).

**The records a tutor commonly keeps tie several distinctions about the structure of what learners know
[CLM-ktl-outcome-ties; card simulation/knowledge-topology-lab].** The claim is that, in the stated worlds, each of the
following pairs gives the same distribution over the named channel, so that no study reading that channel can tell
them apart at any sample size. When a curriculum offers a skill only after the learner has mastered both of its
prerequisites, a snapshot of mastery, an answer log and the joint rates of every pair of skills give the same
distribution whether the skill needs both prerequisites, either one, a weighted sum of them, or neither (map row R1a;
EXACT-FINITE, and proved in Lean for every such curriculum and every set of gates that agree once both prerequisites
are mastered). A channel that reads the joint rates of every pair of skills certifies a conjunctive clause and no
other: no distribution that matches the pairs of a conjunctive world puts any mass on mastering the dependent skill
without either prerequisite, while one that matches every pair of a disjunctive world can put up to 113/1296 there,
and of an additive world up to 487/10368 (map row R1d; exact optima of a linear program for three skills, and the
certification and its failure proved in Lean for every distribution over three skills). The direction of a prerequisite is likewise tied in a log whose order the prerequisite map fixes (map
row C1; SYMBOLIC). A log read at one lag cannot tell a factor common to two domains, with no spillover between them,
from a twin in which one domain spills over into the other: the twin reads a spillover of 4/11 where there is none,
and the two give the same covariances at lags zero and one (map row R5b; SYMBOLIC, and the one-lag tie proved in Lean
for every invertible covariance at lag zero). When learners choose whether to take help, and their choice depends on
something the log does not record, the logged difference between those who took help and those who did not can have
the opposite sign to help's effect: in the stated world help raises the chance of success by +0.15 on average, and the
logged difference is −0.29 (map row R4a; EXACT-FINITE, both values proved in Lean). From the log alone, help's average
effect is bounded only by [−0.645, +0.355], which contains zero (map row R4b; the worst-case bounds of Manski, 2003).
And a pattern of mastery with errors at an unknown rate is tied with a structure that has no prerequisites at all (map
row C2; SYMBOLIC). The register rates the claim low. Each tie is a mathematical result about the stated worlds, but
the worlds and the channels were chosen while the map was being computed rather than registered before it, which costs
one rung for risk of bias. The worlds are stated rather than read from learners, which costs one rung for
indirectness: a tie shows that a channel cannot settle the question wherever the world's form can hold, not that real
learners take that form.

**A forecast gain, a set of rates per context, a routed success and a coarse average each license less than the claim
they are often read as [CLM-ktl-claim-scope; card simulation/knowledge-topology-lab].** The claim is that four common
readings stop short of the claim drawn from them. First, a gain in forecasting a learner's first answer on a unit they
have not met is not evidence that success on a neighboring unit transfers to it. At gains of the size a
covariance term gave on XES3G5M (+0.00119 nats over a learner's general level, +0.00040 nats over that level and E3's
own forecast; part of each may rest on answers that share a timestamp with the answer forecast, card
measurement/transfer-battery), a world in which success on the neighbor causes success on the new
unit and a world with a shared cause and no effect at all give the same distribution of what is observed. At 4 base
rates from .6 to .9, each at both gains (8 points in all), the average effect of the neighbor's success is bounded
only by [−0.49, +0.52] (map row R8; SOLVER-PROVED-BOUNDED). The bounds are as wide at smaller gains. So a gain in next-answer accuracy, in log loss or in the area under the curve, is neither a
transfer claim nor a mastery claim. Second, when each of four claims about a skill (in a familiar and a novel context,
each at two delays) holds for 90% of learners, those four rates fix the share of learners for whom all four hold only
within [0.60, 0.90]. Knowing the joint rates within each context narrows it to [0.62, 0.81], and knowing every pair to
[0.63, 0.66]; only the joint distribution of all four fixes it (map row R7; solver optima, and the bound from four rates
proved in Lean). These bounds hold at the exact law, with the rates known without error. A study estimates the rates
from a sample, and a bound from estimated rates is wider; this article states none at the sample sizes in hand. Third,
when a correct answer may have been routed through help the log does not record, the share of independent success is
bounded only within an interval twice as wide as the share of answers that may have been routed; logging the route of
each attempt halves that width and does not close it (map rows R6a and R6b; solver optima, and the bounds proved in
Lean). Fourth, an average of a learner's components over a skill or a module is not a state a model can plan from.
On the model variants without composed schemas, such an average is strongly lumpable, that is, a Markov chain in its
own right whatever the starting distribution (ordinary lumpability in Buchholz, 1994), in none of the 21 combinations
of variant and practice menu with coupling between components or forgetting on (0 of 27 cells, an average over a
skill or over a module in each combination that has one), while the levels of the components
themselves are lumpable in all 22 combinations without forgetting (map rows G1 to G3; EXACT-FINITE). In closed form,
the average over a skill is lumpable only when coupling within the skill is zero (map row G2; SYMBOLIC, with the
condition proved in Lean). The register rates the claim low, for the reasons given for the first claim.

**Designs that change what is observed separate several of the tied distinctions [CLM-ktl-separating-designs; card
simulation/knowledge-topology-lab].** The claim is that a change in what is observed, rather than more of the same
record, separates the pairs the first claim ties. Under an assigned order of lessons, every channel separates the four
forms of a gate (map row R1c; EXACT-FINITE) and the direction of a prerequisite (map row C1; SYMBOLIC). A second lag
separates a spillover from a common factor while the two domains carry variance of their own (map row R5b; SYMBOLIC,
proved in Lean for the stated covariances). Assigning help at random identifies its effect, and so does measuring with
a pretest the stratum that drives the choice; at the map's error level they separate the two worlds of the first
claim with 76 and 15 learners (map row R4c; EXACT-FINITE). Knowing the rate of errors separates mastery patterns from
the structure with no prerequisites: at an error rate of .05, 80 learners suffice, and at .10, 131 (map row C2;
EXACT-FINITE). And probes that teach change the state they measure, so the design that reads them has to model that
change. Read as if they only measured, the two greedy rules for choosing probes named below lose up to 0.46 in expected
terminal loss on a
claim about the learner's state now, and 0.53 on a plan made from that state, against the exact optimum; read under
the true dynamics, the rule that chooses the probe with the largest expected value of sample information (EVSI) loses
at most 0.11 on the claim, and the rule that chooses the probe best separating states that call for different
decisions (EC2, an edge-cutting rule) loses up to 0.16 (map row D1; EXACT-FINITE). In a reduced form of LearnerSim's
core, a world with half the durable gain from practice and a stronger trace of each practiced item gives
a learning curve on three repeated items that cannot be told apart from the base at 1,500 learners, while the durable
levels differ by 0.095, beyond a margin of 0.08 (for item-trace durability from 0.5 to 0.6; map row C3; EXACT-FINITE);
answers to items never seen in practice, given after a delay, separate them (map row C3s). The register rates the claim
low, for the reasons given for the first claim.

**In LearnerSim, probes before and after practice and items never seen are the cheapest designs for three targets,
and no design at 1,500 learners recovers a prerequisite's direction or a gate's form [CLM-ktl-osse-designs; cards
simulation/knowledge-topology-lab/osse, simulation/knowledge-topology-lab].** Items never seen in practice separated a
learner's durable level from the trace of practiced items, with n\* 228 [196, 259], and paired probes with and without
help with n\* 269 [217, 311]. Probes before and after practice separated a learner's own success from success routed
through help, with n\* 94 [79, 105], and were the only design to separate a spillover from a common cause, with n\* 41
[37, 45]. The paired designs among these, paired probes with and without help and probes before and after practice,
rest on an assumption: that nothing a learner learns from one probe, or carries over from it, changes the answer to
the next beyond what the world models. The simulated worlds meet it only where LearnerSim's own rules make them meet
it. A carryover that a world does not model can leave the record of a paired design unchanged while changing the
target, and probes that teach (map row D1, under the previous claim) are why this matters. No design separated the
direction of a prerequisite at 1,500 learners: probes before and after practice would
need about 4,195 [2,362, 6,542], and an assigned order 21,523 [5,092, 64,232]. No design separated the form of a gate
at all. The map's call was right for 23 of the 27 cells it called. Two of the four it called wrong are the extended
log, which the map called tied for the durable level and for routed success and which separated weakly (for the durable
level, n\* 569 [427, 779]). The twins had been matched to the log on 2 seeds already used, and they did not match it on
12 fresh ones, so this may be a property of the twins rather than of the log. The other two are the assigned order,
which the map called separating for a prerequisite's direction and a gate's form, and which LearnerSim's lesson gate,
acting only on how a lesson is encoded, makes the weakest design. The first reading of the study called 10 of the 27
cells right; its bootstrap resampled the paired worlds independently, which widened every interval, and a repair that
resamples them jointly was registered and checked on spent worlds before the reading was repeated. The register rates
the claim low. It starts high, registered with a detection floor and read on fresh seeds, and it loses one rung for
risk of bias, because the reading rests on a repair made after the first reading, and one for indirectness, because it
reads the simulator rather than learners.

**On one tutor's logs, learners' first attempts at sets of skills they had not met together did not follow the
product of their parts [CLM-unseen-skill-sets-compose; card identifiability/structure-composition-bridge].** The
study asked how a learner's states on single skills combine when a problem needs several skills the learner has not
used together before: whether the first attempt falls below what the parts predict, as it would for a learner who has
learned each set only as a whole, or follows the product of the parts, as a conjunctive gate would make it. On half of a public tutor's logs (KDD Cup 2010 Bridge to Algebra 2008-09, half A),
1,106 learners made 8,088 first attempts at such sets, having answered each of their skills alone before. Against the
product of the component states that each skill's additive-factors model gives at the attempt, those first attempts
were answered better, by +0.49 logits [+0.43, +0.55], and they were only weakly tied to the parts, with a slope of
+0.25 [+0.14, +0.36] on the composed prediction; both intervals are clustered by learner. The registered verdict, that
first attempts at unseen sets are not worse than the parts predict, was reached, and the 937 learners with four or
more such sets give the same reading. The study's detection floor replayed simulated worlds of composition on the
corpus's own record of practice and read every world's verdict right in 40 of 40 fresh seeds. The +0.49 is not by
itself the size of a departure from the product. In the floor's world whose answers follow the conjunctive product of
the parts, the same statistic reads +0.207 to +0.330 over its 40 seeds, so a corpus that followed the product would
also read above zero. What excludes the product is the comparison with that world: the corpus's lower end, +0.431, is
above that world's highest value, and its slope, +0.25, is far below that world's 0.93 to 1.18. So the conjunctive
product is not this corpus's law for first attempts at sets of skills not met together. Which law the corpus follows
is not shown. On the first statistic the corpus lies above every world of the floor. On the slope it lies outside the
two worlds in which learners compose (the product world, and one with a cost on every first encounter), but within the
range of two others, one in which each set's difficulty is inherited from its parts and one that switches late from
learning sets as wholes to composing. Those worlds transcribe composition
rules from LearnerSim's development code that version 1.2.0 does not hold; the claim reads only the logs, not the
simulator. The claim bears on the fourth question as a record that separates a conjunctive product from the corpus's
answers, read on learners rather than in a stated world. The register rates the claim low. It starts high, registered
with a detection floor read on fresh seeds and its outcome read once, and it loses one rung for risk of bias, because
this half of the corpus was used in an earlier flight, and one for indirectness, because it reads one half of one
tutor's logs and the floor shows that the instrument separates the worlds it holds, not which law the corpus follows.

**Answer to RQ4.** In the stated worlds, the records a tutor commonly keeps cannot separate several distinctions on
which a design or a claim depends. Under a curriculum that gates a skill, they cannot tell whether it needs both of its
prerequisites or either one, and under a fixed order they cannot tell which way a prerequisite runs. Read at one lag,
they cannot tell a spillover from a common cause, and when learners choose help they cannot recover even the sign of
help's effect. A gain in forecasting the next answer is not evidence of transfer or mastery, rates per context do not
fix a joint claim even at the exact law, and an average over a skill is not a state a model can plan from. In the
stated worlds, what separates these distinctions is a change in what is observed, not more of the same record: an
assigned order, a second lag, assigned help or a pretest, and probes before and after practice. These are results
about the stated worlds; whether real learners take those forms is not read here. The simulation of observation
designs in LearnerSim answers a narrower question and gives a different picture for two of these distinctions. There,
items never seen in practice and paired probes with and without help were the cheapest designs to separate a learner's
durable level from the trace of practiced items, probes before and after practice the cheapest to separate routed
success, and they alone separated a spillover from a common cause; but the assigned order was the weakest design, no
design separated a gate's form at all, and none separated a prerequisite's direction at 1,500 learners. On one half
of a tutor's logs, a half already used in an earlier flight and read here as development evidence, learners' first
attempts at sets of skills they had not met together did not follow a conjunctive product: compared with a simulated
world that follows the product on the same record, they were answered better and were less tied to the parts. So a
conjunctive product is not that half's law for such attempts, though which law it follows is not shown.

## 6. Discussion

Taken together, the 19 claims say that the combined account can be stated, run and tested piece by piece, and that the
tests so far support it most where they read answer logs and least where they ask the simulated world to reproduce a
published effect. No claim is rated high. Six are rated moderate. Four of those lose their rung because they read the
simulator rather than learners, or one corpus rather than several; the decaying read of E3's evidence loses it for risk
of bias, because both of its corpora were used in developing E3, and the pairwise model's miss loses it for imprecision,
because it is read at one sample size only. The ten rated low and the three rated very low lose more,
most often because the result was not registered before it was read, or was read on seeds already used to build the
model.

The calibrated whole fits the findings it was tuned to (RQ1), but that agreement is weak evidence, because the settings
were chosen to produce it, and the count depends on bands that were redrawn after the readings were made. The misses
are more informative. The model does not give spacing its published advantage at equal dose, and on simulated adults
built to stand in for the source's learners it gives almost none. That miss cannot yet be put down to the account of
memory alone. The simulated adults leave the release lesson less accurate on the first problems than the source's
students were, so the comparison is not the source's; a changed lesson closes that gap, though it lives outside the
simulator. The spacing contrast read with it in place, on adults who meet the precondition, is still far below the
band, so accuracy on the first problems is not enough to explain the miss. Whether the cause is how little of the
procedure the adults know after the lesson, their ages or the form of memory is the question the next reading has to
separate (LIM-0018).

The knowledge-tracing claims (RQ2) license less than they may seem to. On held-out learners, a model with an explicit
term for the drop after a break expected that drop where the published models did not. That shows the term predicts
the drop on one corpus; it does not show the drop is forgetting, since three rival explanations were excluded only as
the whole drop and others could not be tested on these data (LIM-0057). The study of when to decay evidence found that
the answer depends on the corpus, which says the form of forgetting the estimator assumes is not yet the right one for
every tutor. And the simulator's own generator holds structure, conjunctive prerequisites, that E3's pairwise form
cannot represent; the claim is about what E3 could miss, not about what real learners have.

The mastery claims (RQ3) show why a model that predicts answers well is not yet one that can make statements about a
learner. E3 predicts answers on held-out tutor logs (Section 5.2), but in the tail of its probabilities, where claims are
issued, they promise more than the simulated learners deliver. The miss comes mostly from a change of
cue when the curriculum moves on, not from forgetting, which is why the claim policy names the condition a claim covers
and why claims about unannounced tasks are read through a model of lapses. Read that way, those claims keep their
promise, but they are read on unannounced truth, a different estimand from the claims at issuance that over-promise,
so the shortfall at issuance is not repaired; and they keep their promise by claiming little. Mixing earlier components
into practice after a switch raises unannounced learning in the simulated course, but whether it makes more claims
possible is not shown: the registered reading, with a refit at the corrected base that did not converge, does not show
it, and a diagnostic run after that reading, not a registered test, gives the old gain with the lapse model fitted at
the first reading. It is a design change, not a better estimator. All of these readings take the simulator's learners as the
truth, so they show how a claim should be made if the simulator is right, not that real learners would meet it
(LIM-0021, LIM-0052).

The claims on observability (RQ4) bear on how the other three questions can be answered at all. In the stated worlds,
several distinctions a study of structure would want are tied under stated conditions. The form of a prerequisite gate
is tied when the curriculum offers a skill only after both of its prerequisites (map row R1a). A prerequisite's
direction is tied when the prerequisite map fixes the order of lessons (map row C1). A spillover between domains is
tied with a common cause when the log is read at one lag (map row R5b). Where a corpus's records meet one of these
conditions, no estimator read on those records can settle that distinction, however large the corpus. Whether the
program's corpora meet the conditions is not shown here, and a tie in a stated world does not show that real learners
take that form. The pairwise model's miss of Section 5.2 is a different kind of limit. There LearnerSim's generator
did put conjunctive structure into the simulated answers, and the test for it found it at 20,000 learners; what
missed it was E3's pairwise form, which cannot represent such a term. It is a limit of the model's form, not a tie in the records. The mastery claims of
Section 5.3 are scoped claims, and these results are consistent with that scoping: a forecast of the next answer does
not entail them, and rates per context do not fix a joint claim. What these results say is which questions need a
design that changes what is observed, where the stated conditions hold.

**Implications for practice.** The simulator's design advice and its claims about mastery are its output under its
stated assumptions, not a claim that a design will cause the same difference in classrooms (LIM-0021). For estimating
what a learner knows from practice logs with gaps of days between sessions, the results support what earlier work
proposed (Qiu et al., 2011): a term for the drop after a break removed the leftover drop on the one corpus tested
(RQ2). Before a knowledge-tracing model's probability is used to declare that a learner has mastered a skill, it
should be checked in the region where it declares, against the share of declared learners who meet the standard, and
the declaration should name the kind of task it covers, since a learner who succeeds when told which skill a task needs
may not succeed when left to choose (RQ3). A study that reads structure from a tutor's logs should first establish
that its records can separate the structures it compares; where they cannot, it should report the bound the records
allow, or change what it observes, by assigning order or help, adding a second lag, or probing before and after
practice (RQ4). These designs separate the structures in the stated worlds; in the LearnerSim simulation, the
assigned order was the weakest design, no design separated a gate's form at all, and none separated a prerequisite's
direction at 1,500 learners, so a study of those two distinctions cannot rely on these designs at that size (RQ4).

**Implications for research.** The claims point to four next steps. The spacing contrast on adults has been read with a
lesson that brings them to the source's first-problem accuracy, and it still falls short, so the next reading has to
separate the adults' knowledge of the procedure after the lesson from their ages and from the form of memory (RQ1). The form of forgetting the estimator assumes should be tested on corpora with longer breaks than the
one flown, where the two corpora read so far disagree (RQ2). Whether the conjunctive structure found in the generator
exists in learners cannot be settled from logs gathered under a curriculum that offers a skill only after its
prerequisites are mastered, since no channel then separates the gate forms, nor from reads of pairs of skills, which
certify a conjunctive clause and no other; it needs an assigned order of lessons, or probes of combinations of skills
that were not taught, before E3's form is changed for it (RQ2, RQ4); in the LearnerSim simulation of Section 5.4,
however, the assigned order was the weakest design and no design separated a gate's form at all. For the targets the
simulated designs did separate (a learner's durable level, routed success and a spillover), Section 5.4 gives the
sample sizes a study would need in LearnerSim, and the cheapest designs it names (items never seen in practice,
probes before and after practice) are what the program's data requests ask corpora to carry (RQ4). And the mastery claims need a test on real learners whose mastery is measured independently, which no corpus to
hand provides, so that the premise that the simulator stands for learners can be read rather than assumed (RQ3). The
process models' own needs, a hand-computable check of their code or a fitting rule for settings now set by judgement,
are unchanged from version 1.1.0 and are listed in Appendix A.

## 7. Threats to validity

This section states what limits each part of the evidence. Each disclosure was written when the limit was found and is
kept with its number, so that later versions can say which disclosures they close. A disclosure states a known
limitation of version 1; it is not a finding. Two kinds of item are listed: misses and defects that version 1 ships
with and states, and conventions a reader needs in order to read the results correctly.

From version 1.2.0 the limitations are also kept in a register, each with an identifier, its kind of validity and the
claims, cards and process models it affects, and the register ships with the cards (Section 9). The claims of Section
5 cite it by identifier. The limitations that bear most on them are these: the shape of forgetting over long gaps
(LIM-0017, Section 7.2); spacing and productive failure on the release base (LIM-0018, Section 7.2); design advice and
claims read from the simulator are its output, not claims about classrooms (LIM-0021, Section 7.2); known answers that
cannot be read as scored (LIM-0022); nine constants fitted to weakly graded targets (LIM-0037); the ages and the subject
(LIM-0050, Section 7.3); one corpus for the knowledge-tracing tests (LIM-0051, Section 7.3); what the model does not
represent (LIM-0052, Section 7.3); seeds and the resolution they give (LIM-0054, Section 7.4); the flights' intervals
and their rival readings (LIM-0057, Section 7.4); the mastery claims read on the seeds they were developed on
(LIM-0060); and E3's counting of a learner's answers within a session as independent (LIM-0061, Section 7.4). The disclosures below keep their version 1 numbers, so that a reader can follow them across versions; where
one refers to a section or table of version 1.1.0's results, it says so.

**The observability claims rest on stated worlds.** The worlds of Section 5.4 are small, and each was written to
isolate one distinction. A tie in such a world shows what a channel cannot settle wherever the world's form can hold;
whether real learners take that form is not read, and a structure that a channel separates in a stated world may be
tied in a richer one. The rows on learning dynamics, and the parts of the analysis of grains that read a state for
composed schemas, are not claims of this version, because LearnerSim 1.2.0 does not hold the code they read
(Section 4.11).

**The certainty of a claim is an AI agent's rating.** Each claim's rung in Section 5 was set by an AI agent working in
the program, from the cards and against the rules of Section 4.10, and checked by an independent agent's audit; no
person rated a claim and no human reference sample of ratings exists. The rungs order the claims by how directly and
how cleanly their evidence reads them; they are read as a model's rating, at the confidence that implies.

### 7.1 Construct validity

**Model-graded targets (Disclosure 8, in part).** The evidence grade of each target's band was set by two language
models from different model families, each blind to the model's output, reconciled by a fixed rule. No human reference
sample has been coded, so the grades are not validated against a human reader. They order the targets by how firmly
their sources support them; they are not evidence that a band is right. A human coding panel is listed as optional
future work.

**The rival-audit codes are single-reader (Disclosure 8).** One AI session made every code in the audit of rival
explanations: whether each rival's parts are present, partly present or absent in the simulator, how buildable each is,
and which targets could see it. No second coder and no human reference sample checked them. They describe the work
done. They are not used here as evidence for or against any rival, and they are not used as a predictor, target or
gate until a blind second reader has coded a sample. The same holds for the grades that ordered the fixes before the
freeze by their likely effect on design advice.

**No expertise reversal before version 1's worked-example cost (Disclosure 10).** In the published pattern, assistance
that helps novices hurts learners who already know the material. In the version tested before the worked-example cost of Disclosure 22 was adopted, assistance still helped the top
third by prior attainment. The target statistic read above its band, which comes from Tetzlaff, Simonsmeier, Peters & Brod (2025). The
only term that could make assistance hurt, a cost for reading worked steps the learner had already automated, could not
reverse the sign, because the relief from overload outweighed it even for the top third. The miss was in the model,
not in the statistic that read it: two independent readouts agreed exactly, and every registered run since the target
was adopted read above the band. For novices the statistic read inside its band. That band is pooled across the ages of
Tetzlaff et al.'s (2025) studies. At the simulator's ages the novices' interval contains zero, but an interval that wide is not evidence of no effect.
The pooled band was therefore kept as the novice target, and the target is recorded as not supported at these ages. The worked-example cost adopted for version 1 reverses the sign for the top third and misses
the novice band instead: on the version 1 base the novice statistic reads below its band (Table 3a of version 1.1.0)
(Disclosure 22). The form of that cost follows Kalyuga and Sweller (2004), but the size of its charge is unsourced.

**Value and achievement at age 9-10 (Disclosure 11).** The simulator ties how much a child values mathematics to how
well they do in it a little too closely at about age ten. In the source's Grade 4 sample, intrinsic value and a
concurrent mathematics test correlate 0.22 (Garon-Carrier et al., 2016); the band, projected to that study's
instruments, is 0.168 to 0.271. On the base tested before the freeze, the simulator reads 0.281 (seed standard error
0.015) on that scale, as the expected correlation at the source's reliabilities (value 0.78, test 0.81). On the version 1 base the final calibration recorded only the observed form of the statistic, 0.308 (0.016), and
found it above the same band (Section 5.2 of version 1.1.0). The expected correlation at the source's reliabilities was not recorded on
that base. The band itself is contested. A second source, the TIMSS 2023 longitudinal study, gives 0.123 [0.098, 0.168] for
Grade 4, below the first source's band. The two sources therefore disagree about where the target lies, and the
simulator reads above both. A refit that had
this target in its objective, fitted to the union of the two sources' bands, left the miss in place.

**A learner's fit to a rich task now varies between sittings (Disclosure 13).** In the version tested before the freeze, a learner's fit to a particular rich task was almost entirely stable from one
sitting to the next. In a crossed person-by-task-by-occasion design on the simulator's own rich tasks, the
person-by-task variance was about 41 times the variance that changes between occasions. In the published studies of that design it is about half of it. It is 0.51 in the report version of Shavelson, Baxter
and Gao's (1993) study (Shavelson, Gao & Baxter, 1993), and 0.52 on a second design over the same students' data
(Shavelson, Ruiz-Primo and Wiley, 1999). Students also changed the procedures they used from one occasion to the next
(Ruiz-Primo, Baxter and Shavelson, 1993). Version 1 adds a term for the approach a learner takes to a task on a given
day, drawn afresh for each learner, task and day, and sized by formula to the 0.51 ratio; with it the simulator reads
0.47. Of the 414 simulator statistics, only the four rich-task statistics move: the person-by-task share of
single-occasion score variance rises from 0.58 to 0.82, inside its band of 0.45 to 0.85, and no target's verdict
changes. The size rests on two analyses of one group of fifth- and sixth-grade students, of 26 students in the first
design and 27 in the second, which report no standard errors.

**Item memory's short boost fades more slowly than the corpus it was sized on (Disclosure 12).** The simulator's short
item boost (Disclosure 2) halves in about 20 hours. In the analysis of the corpus it was sized on, the item gain's fitted half-life is 13.9 hours [9.7, 18.8]. After
correcting for that analysis's own upward bias, which was measured by planting a known half-life, it is about 9.6 to
11.6 hours [6.7, 15.6]. The simulator's value lies above the corpus value on either
scale. It was not re-tuned, for four reasons. The correction rests on one planted value. The analysis states that its
half-lives describe curves rather than the parameters of a memory model. The boost's size and its duration were sized
together. And the second corpus points the other way (an item half-life of 91 hours [56, 144]). A re-tune would move the item-memory
statistics and the advice that depends on item memory after the targets were scored.

**Familiarity fades more slowly than recall, by a judgement (Disclosure 14).** In the simulator, familiarity, which
lets a learner recognize a right answer among options, fades three times more slowly than recall. No source gives this
ratio, and the literature does not settle its direction. The review the setting cites (Yonelinas, 2002) gives a different reading at each delay:

| Delay | What the review reports |
|---|---|
| a few seconds | familiarity falls while recollection holds |
| up to seven days | the two fall at comparable rates |
| months | recollection often falls more, which the review cautions may be a floor effect |
| five weeks (one study it reviews) | familiarity falls faster |

At the simulator's timescale,
days to months, the best-supported reading is therefore a ratio of about 1.

The value 3 is kept as a judgement, under a rule written before the check was run: keep the value if setting the ratio
to 1 moves no tuned or held-out target into or out of its band. The check was read on two bases, and the value 3 was kept. The table gives what setting
the ratio to 1 did on each.

| Base | What a ratio of 1 did |
|---|---|
| the simulator's own defaults, over ten seeds paired with base runs of the same code | no target changed verdict (67 could be compared; 14 of the 81 could not be computed), and no statistic moved by three base-run standard deviations, although the setting does reach the statistics that read familiarity |
| the same | two held-out statistics that the setting drives missed their bands under both values, so the setting is not what makes them miss: the standardized gap between multiple-choice and constructed-response scores on the same items, and the correlation of mathematics scores from fall to spring |
| the base in use when the check was run, before the quitting curve (Disclosure 15) and the defaults of Disclosures 20 to 22 joined it | one tuned target crossed its band's edge: the rate of help-seeking after an error among learners of low prior attainment went from 0.1984 to 0.2003, against an upper edge of 0.20 and a base standard error of 0.002; nothing else moved by three base standard deviations |

**A wrong answer followed by the answer keeps one study's worth of fact memory (Disclosure 16).** In version 1, a fact
answered wrongly and then shown the answer keeps the memory stability of one study session, which is less than a
correct recall gives. That order comes from Kornell, Hays and Bjork (2009), and the simulator keeps it for new and for
already-studied facts across its whole grid of settings. Two parts of the rule are judgements rather than sourced
sizes. First, the rule gives exactly one study's worth. That matches the equality of the two conditions in their Experiment 2,
not the advantage of 9 to 21 percentage points that a failed attempt had over study in their Experiments 1 and 3 to 6. Second, a correct first answer on a fact never studied counts as a study followed by a success, which keeps the fact
for about 96 days. Only the order of that case has a source. It occurs in about 115 of 30,000 cells (a learner and a
fact) per seed. Kornell et al. tested undergraduates on items never studied before, so applying the order to facts
already studied is an extrapolation. On the base the rule was tested on, no tuned or held-out target and no known
answer changed verdict.

**Pretesting uses a size scaled for children, and the productive-failure check drifts (Disclosure 17).** In version 1,
a failed attempt before study raises the gain from that study by 0.112. This is the adult size taken from adult
studies of pretesting, 0.317, multiplied by 0.355, the ratio of the children's effect to the adults' in a meta-analysis
of the prequestion effect (St. Hilaire, Chan & Ahn, 2024). Its authors do not treat that age moderator as robust, and
the children's interval includes zero. Every simulated learner is aged 8.5 to 10.55, so a size scaled by age and this
single value are the same thing here; a population over 12 would need the scaling itself, which the code does not hold.
With this size, the pretesting known answer reads g = 0.152 (it read 0.126 before), still about a third of its
published size of 0.45 (Richland, Kornell & Kao, 2009). The productive-failure known answer drifts from g = −0.053 to
−0.017 and still passes, and no tuned or held-out target changed verdict. Two studies of children suggest a form in which the gain applies only when a prequestion on an item is followed by
its answer (Carneiro, Lapa & Finn, 2018; de Lima & Jaeger, 2020). That form could not be expressed, because the
pretest of the pretesting check and the problem solving before instruction of the productive-failure check compile to
the same operation in the simulator.

**Fact memory's growth after a success is set by a fit, and the testing-effect band excludes its source's own size
(Disclosure 18).** In version 1's fact memory, a successful recall multiplies a fact's stability by 15, and one study
leaves a fact with a stability of 6.75 days. No source gives either value. Both were set by a fit: the settings on a
grid that came closest to Roediger and Karpicke's (2006) five retention ratios at one week, subject to the testing
effect's standardized difference (d) lying between 0.30 and 0.80. The registered band of the testing-effect target is
0.20 to 0.90, and Roediger and Karpicke's own d at one week in their Experiment 2 is 1.26, outside it. Fitted to the
source alone, the settings would put the target's d at 1.05 to 1.3, also outside the band, so the band, not the
source, chose the settings. On the base the fit was adopted on, before the defaults of Disclosures 20 to 22 joined it,
the target reads d = 0.779 (standard error 0.012), inside its band.
Every ordering of the conditions at one week is the source's, but the conditions that restudy without testing read
higher than the source and the condition tested repeatedly reads lower.

**Split attention is barely shown (Disclosure 19).** In the split-attention known answer, learners who study a worked
example with its parts integrated beat learners who study the same example split across two places by g = +0.011
(standard error 0.005) ten days later. The reference is the size for children, g = 0.46 (standard error 0.24): all
three arms of Mwangi and Sweller's (1998) Experiments 2 and 3, pooled by inverse variance, which are the only evidence
at these ages and this delay. With the storage setting of Disclosure 21, before the sleep and worked-example defaults
of Disclosures 20 and 22 joined the base, the check reads z = −1.87 against it. Ginns's (2006) meta-analytic size for
material high in element interactivity, d = 0.78 [0.69, 0.87], stays as the reference for adults; it codes neither the
delay nor the learners' expertise. Version 1 states this miss and does not fix it. Two forms were fitted, a different
reading of split presentation and a cost of its own for split attention, and neither reached the published size; a
rival in which the cost comes from extraneous design was tested and disfavored. A likely cause is that one
worked-example session stores too little for a delayed check: a gap in practice accuracy of g = 0.75 to 0.90 becomes a
gap of 0.23 to 0.28 ten days later. The storage setting of Disclosure 21 did not move this check. Self-explanation is not represented in version 1, because Mwangi and Sweller's arms disagree about it. With
self-explanation, d was 1.36 in Experiment 2 and −0.34 in Experiment 3; without it, 0.43 in Experiment 3. A switch for
it waits for a source that sizes self-explanation by format.

**Further limits of memory and forgetting (Disclosure 24, in part).** Four further limits of the memory process models were found in the triage before version 1 and are stated rather
than fixed.

| Limit | In the simulator | In the sources |
|---|---|---|
| a failed retrieval of a knowledge component with the answer shown | shortens that knowledge component's half-life instead of acting at least as a study, so its effective half-life is about 20 days; a correction is built and switched off (facts have their own correction, Disclosure 16) | about six and a half months in the literature |
| the stability an item keeps after a lapse | half, so lapses are milder in the simulator | a share of 0.1 to 0.3 in the open-source FSRS scheduler |
| the forgetting floor | a share of the peak level of knowledge | every source measures it as a share of the gain above prior knowledge |
| the spacing known answer at equal dose | not reached at any of 35 settings of the mapping from practice to memory, nor by any of the 13 storage rivals of Disclosure 21 | this is a miss of the model's form, not of its tuning |

**Effort, value, goals and self-concept (Disclosure 24, in part).** Four limits of the motivational process models are stated. The first concerns effort. In the version tested before
the freeze, the effort state carried over from day to day with a half-life of ten school days. The published
carry-over, from experience-sampling studies of adolescents, halves within one session. Version 1 replaces it with a
short-lived state that carries 0.21 of itself to the next school day, whose own limits Disclosure 38 states. The
second concerns value. Value is one weekly state that follows a first-order autoregressive process. It therefore
cannot represent variation within a person at the scale of days and at the scale of months at once, and the statistic
for that variation stays at its lowest possible value. Goals barely move at any setting of their scale, so the simulator does not reach the
targets for change in goals. And the self-concept constant `V8E2_A` cannot move the far-domain rows of the
dimensional-comparison targets (how achievement in one subject shapes self-concept in another) at any value from 0.15
to 0.40. Effort's dynamics over weeks are also untested, because no corpus to hand records weekly effort at these ages.

**Two targets in options and discussion (Disclosure 24, in part).** Two targets that would distinguish rival accounts
left to a later version were missed on the base of the triage before version 1. Neither has been read on the version 1 base, and the first miss does not hold on a later base.

| Target | What it requires | Readings |
|---|---|---|
| the share of wrong answers that are systematic | a rise with attainment of at least 0.15 from the bottom third to the top third | 0.094 on the triage's base; on a later base, before the defaults of Disclosures 20 to 22 joined it, 0.239, and 0.312 with the measured quitting curve, so the miss does not hold there; not read on the version 1 base |
| switches of answer during peer discussion of concept questions | switches from a wrong answer to a right one outnumber switches from right to wrong at least fivefold | 2.18 on the triage's base; not read again for this paper |

**Gaming the tutor: what three published readings can test (Disclosure 31).** Three readings of the simulator's gaming of the tutor were compared with published values, and none changes version 1.

| Reading | Simulator | Published value | What follows |
|---|---|---|---|
| the correlation between performance-approach goals and hint harvesting | not printed: a held-out target | a band from Baker et al. (2008) | the band cannot tell the simulator's link from no link at all, so the setting is left as it is |
| how stable a learner's rate of gaming of either kind is, as a split-half reliability at 120 attempts a half | 0.934 [I3 0.928, 0.940] | 0.973 (Muldner, Burleson, Van de Sande & VanLehn, 2011) | a report-only target, not a calibration target, until the unit (an attempt against a problem) and the matched count are checked against that paper |
| the correlation between frustration and gaming | 0.382, and 0.294 with the link from frustration to gaming switched off | a band around Baker et al.'s 0.228 | inside the band, but a gamed attempt counts as an error in the measure of frustration; the link is therefore tested by a within-learner reading of frustration before gaming starts, not by this band |

**The fall-to-spring correlation is read on the scale its source implies (Disclosure 39).** The band of the held-out
target for the correlation between fall and spring mathematics scores is the observed correlation of
tests whose reliability is 0.95 to 0.98 (NWEA, 2026). The simulator's own 40-item sitting had a reliability of about 0.86 to 0.89
before the motivation stack joined the base, and about 0.81 after it, so the observed band cannot be reached whatever the simulated learners do. Version 1 therefore reads the target corrected
for the reliability of both sittings, against the source's band converted to the same scale. The observed reading fell when the motivation stack joined the base, partly because the sitting's reliability fell and
partly because learners' ranks became less stable. An earlier diagnosis put it all down to reliability. That diagnosis
rested on a construct whose detection floor had failed, and an independent review corrected it.

### 7.2 Internal validity

**The shape of forgetting over long gaps is not right on the 1.1.0 base (new in version 1.1.0).** A study made after the 1.1.0
base was fixed simulated a seven-week course and read how much of the gain taught in it the simulated learners keep
30, 90, 180 and 365 days after it ends, on ten fresh seeds. The course keeps 0.80, 0.56, 0.39 and 0.22 of its taught
gain. These readings, and the dose-matched readings below, are taken on the 1.1.0 code with the day of the last practice
ended before each delayed check, as LearnerSim 1.2.0's evaluator now does (decision D0079; Changes in version 1.2.0);
the limitations register (LIM-0017, LIM-0018) keeps the readings version 1.1.0 printed. A review of what students keep from courses (Semb & Ellis, 1994, Table 2), with each study's gain adjusted for
its pretest, gives 0.53 to 0.86 at about 90 days, 0.49 to 0.81 at 180 and 0.42 to 0.70 at 365. The simulated course
lies inside at 90 days, near the lower edge, and below the range at 180 and 365 days. Almost all of a lesson's gain
sits in the short-lived part of memory under the 1.1.0 base's form of forgetting, which loses it once its stability is
passed; version 1's form kept more. Any result of the simulator that reads material months after it was taught is
affected; among this paper's results that includes the loss over the summer break, a tuned target that stays inside
its band. A further tuned target, added after these readings, points the other way on a
different measure: in one tutor's logs (KDD Cup 2010 Bridge to Algebra 2008-09) accuracy on a skill falls by 0.109
after a gap of 60 days or more, and on spent seeds the 1.1.0 base falls by about half that, outside the band on every
seed: 0.051 against a band of 0.072 to 0.17 (LearnerSim decision D0072). That target was not in version 1.1.0's count
of 28 scored tuned targets (its Section 5.2), because the calibration's readout did not compute it then; the readout this
version reads computes it, and it is one of the six of the 32 scored tuned findings outside their bands (Section 5.1;
−0.049 against a band ending at −0.072). The two readings measure different things, the gain from a whole course and practice
on a skill already in review, and together they say that the shape of forgetting over weeks to months is not yet right.
Source: `code/studies/simulation/consolidation/` (README and `out/consolidation.json`, the arm named BASE) and
`code/studies/simulation/whole-model/diag/evaluator_dayend_1_2_0/` (README and `out/consolidation-base-dayend.json`).

**Spacing and productive failure on the 1.1.0 base (new in version 1.1.0).** Two designs of the known-answer battery
that version 1's base passed fail on the 1.1.0 base (Table 3 of version 1.1.0). A diagnostic on the same seeds switched the base's
changes off one at a time and found that the change in the form of forgetting, with the fix of its defect, is the step
that loses both, and that the later fit of practice accuracy turns productive failure into a clear benefit. It also
found that spacing was never near its source's size on any base: at the battery's delayed test spaced practice leads
heavy massed practice by 0.003 in proportion correct on the 1.1.0 base and 0.006 on version 1's settings, against 74%
and 49% correct a week later in the source (Rohrer & Taylor, 2007). The battery's arms answer at 0.12 to 0.37 correct,
against 0.42 to 0.81 in its sources, so every contrast is compressed near the floor. Read with each arm given the dose
at which its first check matches its source's accuracy, a design made for the study above and not the battery's
registered design, spacing reads g = 0.22 [0.21, 0.23] on the 1.1.0 base, still below its band of 0.4 to 1.5, and
productive failure still shows a benefit, g = 0.07 [0.03, 0.10]. For spacing the registered level was set in advance
as unreachable and was not met, so its reading is not at its source's accuracy; and that design's other contrasts,
which are not reported here, do not all agree with the battery. On this version's release base, after the correction
of one setting (Changes in version 1.2.0), spacing at equal dose shows a small effect in its direction in the battery,
*g* +0.036 [+0.018, +0.054], still far below its band, and productive failure still shows a benefit, +0.034
[+0.016, +0.052]. Source:
`code/studies/simulation/release-1-1-0-reread/` (README, `out/triage-ka.json` and `out/stage-c-b1-1.2.0.json`) and
`code/studies/simulation/whole-model/diag/evaluator_dayend_1_2_0/out/consolidation-base-dayend.json` (its other
contrasts: `out/consolidation-battery-dayend.json` in the same folder).

**Retention from one day to two weeks (new in version 1.1.0).** Four tutor corpora (EDM Cup 2023, ASSISTments 2012-13,
KDD Cup 2010 Bridge to Algebra 2006-07 and XES3G5M; Table 1) give a band for how much accuracy on a skill falls when the
gap since it was last practiced grows from one day to 3, 7, 14 and 30 days, pooled across the four. The 1.1.0 base
falls by 0.084 at 7 days, against a band of 0.009 to 0.052, and by 0.090 at 14 days, against 0.015 to 0.088, so it
lies outside at both. The other forms of memory tried in the consolidation study fell by nearly the same amount, but
they were read before the fix to its switch described below and are not reported, so they suggest rather than show
that the cause is not the form of forgetting. A diagnostic places the cause in what the simulated curriculum practices: after a gap
of one or two school days learners are almost always practicing the component being taught, and after four or more,
review, which they answer less accurately. The band's corpora are not conditioned on the same distinction, so this
version does not repair the miss; the simulator's clock also counts school days only, with no forgetting or practice on
weekends and holidays. Source: the band, `code/studies/models/e3-gap-decomposition/out/bands-1d.json`; the readings,
`code/studies/simulation/consolidation/out/consolidation.json` (`band_1d`).

**A candidate repair is under test, off by default (new in version 1.1.0).** The LearnerSim repository holds a switch, off by default, that moves a share of each fall of the short-lived trace into the lasting part
of memory, with the strength conserved, and two rival rules for the same transfer. It is a candidate repair of the
first limitation above, the loss of a course's gain, and of the two battery failures. A first study of it was read
before two fixes to the switch's rules in the simulator (LearnerSim #445 and #446). Before them, the share two rules
move (CHAINC and DOL) depended on how often the simulator reads memory, and a third (SLEEP) could raise the share kept.
The study's readings are therefore superseded and are not reported here. The commit version 1.1.0 pinned held the
first fix; the second, a further fix to DOL, was merged after it (LearnerSim 531a473), and the commit this version
pins (320fc29) holds both. Neither affects the base, in which the switch is off. The switch is not part of the
release base, and no result in this paper uses it. The program adopts a change into the base only when nothing it is judged on
gets worse, which needs the repaired readings and a refit of the tuned settings with the switch on. The fixes leave the
base unchanged: with the switch off the simulator gives the same output, and the base's digest is the same.

**Design advice is simulator output, not an intervention claim (Disclosure 7).** When the simulator says one design
beats another, it reports what the simulated learners did under the simulator's assumptions. It is not evidence that the
design would cause the same difference in real learners. The program has ruled claims about what an intervention
causes out of scope until an attribution test passes, and that test has no targets yet (no randomized completion
target, no non-monotonicity target, no pooled-bound target), so it cannot pass. The known answers check the simulator
against published effects (Section 4.3); they do not validate its advice for other designs. On the version 1 base
every design the battery scores has its published direction, but spacing at equal dose and interleaving read far below
their published sizes, and one known answer cannot be expressed. On the 1.1.0 base spacing at equal dose shows no
detectable effect and productive failure has the wrong sign (Section 5.2 of version 1.1.0); on this version's base
spacing shows an effect in its direction far below its published size and productive failure still has the wrong sign
(Section 5.1). The design advice of Section 5.3 of version 1.1.0, which
was read on version 1's base, has not been read again on it: an advice that ranks spaced retrieval rests on a
mechanism that the 1.1.0 base's battery does not show.

**Known answers that cannot be read as scored (Disclosure 24, in part).** Four known answers cannot be read in the way
the battery scores them. The testing effect at zero delay is reported only and decides nothing, because the simulator's
retrieval condition gives feedback, unlike the test without feedback in its source (Roediger & Karpicke, 2006). The expected sizes of the worked-example known answers come from adults tested in the same session as their
instruction (Kalyuga et al., 2001). The check reads learners aged 8 to 11 seven days later, so it is reported outside
the known-answer score. The productive-failure known answer is checked for sign only, because its source's subgroup at
these ages prints an interval that excludes its own point estimate (Sinha & Kapur, 2021). And the model cannot express
learners who have mastered the procedures but not the choice of which one to use: under blocked practice, simulated
practice accuracy stays between 0.25 and 0.43, against 0.99 in Taylor and Rohrer (2010).

**How the design advice is settled (Disclosure 24, in part).** The advice rule treats a difference between two designs
as material only when it exceeds 0.05 standard deviations. That margin is a judgement, and on the version 1 base two
comparisons (A7 and A9) settle only because of it. The advice was also settled on one simulated world, the
version 1 base, with only the spread across seeds. Across the rival configurations of the world ensemble, the readings
of each configuration are reported beside the ensemble's verdict, and none is used to give a configuration more
weight (Section 4.5).

**How far the advice moves with settings left out of the ensemble (Disclosure 28).** The world ensemble is the
model's uncertainty analysis: running the simulator across the settings and rival forms that are still uncertain
shows how much a conclusion depends on them (Section 4.5). Some settings were left out of that analysis. Their effect
on the design advice was measured separately instead, and it was small: no recommendation reversed and no advice
label changed when any of them was moved. The table lists them, with the largest shift each produced in the three
comparisons that the earlier readings had left open at some setting (A6, A7 and A9).

| Setting left out | Code name | Values read (version 1's value) | A6 | A7 | A9 | Recommendation reversed |
|---|---|---|---|---|---|---|
| How sharply the chance of noticing that a knowledge component applies falls with distance from the taught context | `NOTICE_K` | 4 and 16 (8) | 0.015 | 0.058 | 0.032 | no |
| How much teaching or discussion that addresses a misconception weakens it | `REFUTE` | 0.1 and 0.4 (0.2) | 0.016 | 0.073 | 0.030 | no |
| How strongly performance-avoidance goals make a learner skip assigned work | `SKIP_PAV` | 0.3 and 1.2 (0.6 when read) | 0.016 | 0.047 | 0.037 | no |
| How strongly a misconception wins over the correct method on a trap item | `MIS_K` | 2 and 8 (4) | 0.017 | 0.073 | 0.027 | no |
| The chance of using a newly found shortcut at the next opportunity | `PK0` | 0.053 and 0.182 (0.10) | 0.023 | 0.059 | 0.009 | no |
| The ceiling of the cue raised by a teacher who knows the misconception | `SC_MAX` | 0.8 and 3.2 (1.6) | 0.018 | 0.071 | 0.034 | no |
| The chance that an answer handed to the learner (by an answer tool, a friend or a parent) is right | `ANSWER_AI_P` | 0.905 and 0.974 (0.95) | 0.019 | 0.084 | 0.033 | no |
| The share of a lesson's gain kept when the lesson is not anchored in what the learner knows | `G_UNANCHORED` | 1/15 and 2/9 (1/8) | 0.017 | 0.072 | 0.040 | no |
| The size of the gain from a lesson | `G_LESSON` | 0.175 and 0.7 (0.35) | 0.017 | 0.076 | 0.036 | no |
| How fast a newly found shortcut becomes accurate | `PROF_RATE` | 0.025 and 0.1 (0.05) | 0.018 | 0.064 | does not reach | no |
| How fast a learner tires within a session (a default of the design tool) | `SLOT_TAU` | 0.025 and 0.10 per practice slot (0.05) | 0.017 | 0.064 | 0.033 | no |
| The order of practice (a default of the design tool) | order | interleaved (blocked) | 0.013 | 0.054 | 0.025 | no |
| Whether hints are offered (a default of the design tool) | hints | off (on) | 0.017 | 0.083 | 0.037 | no |
| The learners' prior attainment (a default of the design tool) | prior attainment | novice and advanced (mixed) | does not reach | does not reach | 0.048 | no (A9 open at advanced) |
| The share of practice given to the newest knowledge component (a default of the design tool) | `CHOOSE_NEWEST` | 0.538 and 0.824 (0.7) | 0.019 | 0.072 | 0.031 | no |
| The share of practice items that combine knowledge components (a default of the design tool) | `CHOOSE_COMPOSITE` | 0.176 and 0.462 (0.3) | 0.016 | 0.077 | 0.045 | no |

*Each cell is a bound on how far the setting moved the comparison, in standard deviations of the outcome (g), over
31 spent seeds. It is the largest, over the values read, of the size of the comparison's shift from the base plus
three standard errors of that shift (the Formally block below). "Does not reach" marks a comparison whose output did not change at all when the setting
was moved. The advice rule counts a difference as material from 0.05. The first ten rows are inputs that the emulator which screened the world ensemble left out. The last six are
convenience defaults of the tool that runs the design comparisons: values chosen by judgement that the comparisons use
unless they are changed. `SKIP_PAV` was 0.6 when these reads were made and is 0.53 in version 1
(Disclosure 38). Source: `code/studies/simulation/whole-model/diag/out/row403b/report.json`.*

The emulator left out twelve of the simulator's inputs. Two of them, how much an item's memory stability grows at a
successful retrieval (`G_STAB`) and its stability after the first success (`S0`), return to the ensemble; the other ten
are the table's first ten rows. The design tool's defaults stay outside the ensemble as convenience defaults. Each
setting was moved, one at a time, to both ends of its screening range, or for a default
to each alternative, and A6, A7 and A9 were read again at every one of these 34 ends.

The three largest bounds were 0.023 for A6 (`PK0` at its higher value), 0.084 for A7 (`ANSWER_AI_P` at its lower value)
and 0.048 for A9 (prior attainment set to advanced). A6 stayed at no material difference at every end. A9 stayed at no
material difference at every end but one. With the learners' prior attainment set to advanced, A9 was open with its
sign not settled (g = −0.013 [I3 −0.056, +0.030]), within 0.06 of zero, and it is reported as open, not as a change.

These reads were made on the base before the three defaults of Disclosures 20 to 22 were adopted. On that base A7 read
open, with problem solving ahead. A7 settled with problem solving ahead at 16 of the 32 ends that reach it, stayed
open at the other 16, and reversed its sign at none. No advice label changed. Interactions between the settings were
not read.

<details class="formal"><summary>Formally: the shift, its bound and the labels in Disclosure 28</summary>

For a setting end *e*, a comparison *c* and a spent seed *s*, let Δ<sub>s</sub> = *g*<sub>e,s</sub> − *g*<sub>base,s</sub>,
the difference between the comparison's standardized difference with the setting moved and on the base, paired on the
same seed. The shift is the mean of Δ<sub>s</sub> over the 31 seeds, and SE is its paired standard error. Each cell
of the table is max over the setting's ends of |shift| + 3 SE. An end does not reach *c* when *c*'s per-seed raw
difference is bit-identical to the base's on every seed. Each end's label comes from its own 31 seeds by the advice
rule: I3 = *ḡ* ± 3 standard errors; arm ahead if I3 ≥ +0.05, no material difference if I3 lies inside (−0.05, +0.05),
reference ahead if I3 ≤ −0.05, and open otherwise. For a comparison settled on the base, a recommendation changes at
an end that settles in another class; for one open on the base, at an end that settles in the class of the opposite
sign or is open with the opposite sign clear.

</details>

**A ninth comparison was held out of the advice and has returned to it (Disclosure 27).** A10 compares game-based
mastery practice of facts, spread over five sessions in two weeks, with one session of drill of fifteen rounds, at a
test 30 days later. On an earlier base, before the same-day rule of item memory, the motivation stack and the final
calibration's settled changes joined it, A10 read g = −0.012, no material difference. A spaced schedule doing no better than one massed session
after a month runs against the literature on spacing (Cepeda, Vul, Rohrer, Wixted & Pashler, 2008), so the comparison
was held out of the advice and diagnosed. The diagnosis found an artifact of the simulator's fact memory: repeats on the
same day grow a fact's memory by the rule meant for reviews on different days. The drill arm was credited 6.15 log units of memory stability a fact from its same-day repeats, where the open-source
FSRS-6 scheduler's rule for same-day reviews credits none. The ceiling on recall at the delayed test then hid the
storage of both arms: 96% and 94% of their facts sat at it. With a same-day rule in FSRS-6's form, A10 reads +5.46 [I3 +5.35, +5.56], mastery practice far ahead. The simulator
then reproduces the spacing effect of Cepeda et al.'s (2008) own design. The ratio of recall after an 11-day gap to
recall after no gap, at a 35-day test, is 1.67, inside the band of 1.2 to 2.5 set from that study, against 1.06
without the rule. The drill also gives 15 attempts a fact against the mastery arm's 8.6, so exposure
differs between the arms as well. The registered verdict of the diagnosis was that its detection floor failed, because one tolerance was set below the
precision at which the simulator stores memory. An amendment changed only that tolerance, and the registered verdict
is reported beside the amended one.

The same-day rule then joined the base, in a corrected form of FSRS-6's rule, and A10 was read again under a rule
written before the re-read. It read mastery practice ahead on both bases since:

| Base | A10, g [I3] | Recall at 30 days, drill against mastery practice | Spacing ratio of Cepeda et al.'s (2008) design (band 1.2 to 2.5) |
|---|---|---|---|
| before the final calibration | +4.92 [+4.82, +5.02] | 0.28 against 0.67 | 1.36 |
| with the rule for failures on the same day that the final calibration then added (Disclosure 38), which is the version 1 base (Table 4 of version 1.1.0) | +4.26 [+4.14, +4.37] | not restated | 1.60 |

A10 has therefore returned to the advice: game-based mastery practice is ahead of one session of drill at a
month. Its size is not comparable with the other comparisons', because the simulated learners vary very little on this
outcome, so the direction, not the size, is the advice. Two qualifications apply. The tolerance of one control was
registered again after the first re-read failed it, and the re-read used the same spent seeds as the reads before it.
The growth of fact memory between days was not refitted (Disclosure 33). On earlier bases it read differently. Before the fact-memory corrections of Disclosures 16 and 18, it depended on a growth constant: mastery practice was
ahead below one value and drill ahead above it. After them, it depended on the fitted growth constant of Disclosure
18 instead (drill ahead at values of 7.5 and below, against the fitted 15), and on the session schedule. On that base, schedules that compress or cut the sessions put the drill ahead (g = −0.118 and −0.224). The default,
equal and many-session schedules showed no material difference. A design that names a schedule of sessions therefore
states its session days.

**Spacing's lead in the design advice, with quitting off and on (Disclosure 9).** In the simulator, spaced retrieval
leads massed retrieval in test accuracy 30 days later whether or not simulated learners may quit a session, and
quitting adds about a quarter of the lead. With quitting off, spaced retrieval is ahead by +0.0362 (standard error
0.0012; g = +0.186 [+0.176, +0.197]) over 31 spent seeds at 400 learners each. With quitting on, it is ahead by +0.0482
(standard error 0.0012; g = +0.254). Quitting's share of the lead is 0.25 [0.20, 0.29] with the measured quitting curve
and 0.24 [0.19, 0.28] without it. An earlier statement, that the lead came from quitting alone, described a base
version 1 no longer uses. Version 1 switches the measured quitting curve on (Disclosure 15), so the share with the curve
(0.25) is the one its default configuration corresponds to. These readings were made on an earlier base. On the version 1 base the lead is +0.0572 (standard error 0.0017; g = +0.366) with quitting on and +0.0505 (0.0011;
g = +0.316) with it off. Quitting therefore accounts for about 0.12 of the lead there, and that share's interval was
not computed on this base.

**Learners stop according to a quitting curve measured on one dataset (Disclosure 15).** In version 1, a learner's
chance of stopping a sitting after a failed attempt rises with how long they have been at it, and steps up after two
errors in a row. Both sizes come from the program's own analysis of ASSISTments 2012-13 practice logs, whose code
and aggregate outputs ship with this version (`code/studies/learners/stopping-hazard/`) and which is not published
elsewhere. The analysis is a within-learner Mantel-Haenszel analysis, which estimates one odds ratio pooled over strata (here,
each learner compared with themselves; Mantel & Haenszel, 1959). It gives an exponent of 0.433 [0.417, 0.450] for the
rise with position in the sitting, after correcting the estimator's attenuation by planting a known exponent in
synthetic worlds. It gives an odds ratio of 1.20 for stopping after two errors in a row against one. The
simulator applies that step as a change in the log-odds of quitting, which is a different model from the one the odds
ratio was estimated in.

On the base in use when the curve was adopted, before the defaults of Disclosures 20 to 22 joined it, over ten paired
seeds with and without the curve, two tuned targets move outside their bands.
The share of tutor attempts spent gaming the system goes from 0.0576 to 0.0612, against an upper edge of 0.06. The
link from earlier achievement to later intrinsic value for mathematics goes from 0.0971 to 0.0872, against a lower edge
of 0.09 and a base standard error of 0.009. Two known answers move from fail to pass (spacing at equal dose, and the
worked-example check for novices), and none gets worse. Whether any design recommendation changes with the curve is
not established: the check of the design advice could not be read, because its planted effect was detected at only
2.6 standard errors, short of the 3 required. The final joint calibration is re-run with the curve on. The curve also acts only after a failed attempt. The same analysis finds that stopping after a correct answer rises
with the length of the sitting by about as much, so advice that depends on quitting rests on half of the measured
process (Disclosure 24, in part).

**Three defaults chosen from rivals the targets do not separate (Disclosures 20 to 22).** Three of version 1's
defaults were chosen as the best-scoring of several rival forms (Section 4.5). In each case the targets the forms were
scored on are also the targets their settings were fitted to, so none of the scores is a held-out test. In each case, too, the choice is weaker than the leading form's score suggests. For the storage setting and
the sleep form, the leading form is not well separated from its nearest rivals, so the choice of default is a choice
among forms the evidence nearly ties. The worked-example form, although clearly the best-scoring, misses one part of
the target that decides it. The three are described in turn.

**How much one study session stores (Disclosure 21).** The default sets the memory stored by one study session to an
eighth of its earlier calibration and halves how long the fast memory trace lasts, to 1.74 days. It scored highest
of 13 rival settings, with a relative fit score of 0.146 [0.122, 0.172], and it scored highest in 82% of the seed
resamples. Seven rivals are not separated from it: 0.129, 0.121, 0.113, 0.106, 0.094, 0.084 and 0.071. The
earlier calibration scores 0.048. A rule taken from Roediger and Karpicke (2006) scores 0.002, and the same rule
applied to Pyc and Rawson (2009) fails the constraints every rival had to meet. With the default, the testing-effect
known answer reads g = +0.524 (z = −0.64, its distance from the published size in standard errors), where the earlier calibration read +0.246
(z = −1.72). The spacing known answer and the summer loss in Grades 3 to 5 are unchanged in verdict, and the
split-attention known answer is not moved. Every level of the two settings that was compared is unsourced: no source
found reports how fast restudied material is forgotten, which is what the two settings encode. The four targets the
score read are wide enough (the testing effect has a published uncertainty of about 0.26 in g) that they rank the rivals but do not give
most of the score to one.

**The cost of studying worked steps a learner already knows (Disclosure 22).** In the default form, a step of a worked example adds to the load on working memory once the learner can already
execute it, which is how Kalyuga and Sweller (2004) count a step as known. The simulator's own estimate of what the
learner knows decides whether a step counts. Twelve families of forms were scored on one base and the same seeds, three of them built after reading the
five worked-example articles. The default family scored highest, with a relative fit score of 0.55 [0.47, 0.62],
and scored highest in every seed resample. Its nearest rivals score as follows:

| Family | Relative fit score |
|---|---|
| the default | 0.55 [0.47, 0.62] |
| a cost weighted by element interactivity | 0.12 |
| a cost only for steps known past a threshold (the default adopted before this scoring) | 0.11 |
| a maximum | 0.06 |
| a mean | 0.05 |
| a motivational account, the forms with no cost, and the form used before either default | about 0.001 each |

The default's charge was the top of its first grid, so three higher charges were screened on the same base and
seeds. The default still scored highest (0.48 [0.39, 0.57]), and a higher charge moves the novice statistic
further below its band.

The default misses the novice part of the expertise-reversal target (Disclosure 10). In the scoring, assistance hurt
the most knowledgeable third, as published, but helped novices less than the published range. On the version 1 base the held-out read places the
novice statistic below its band (Table 3a of version 1.1.0), and the statistic for the most knowledgeable third is not among the
targets that read outside their bands. Every family with a load misses the novice part, the
families with no cost and the motivational account miss the part for the most knowledgeable third, and no family meets
both. Which family leads depends on how the novice band is read: under the primary-school stratum of Tetzlaff et al.
(2025), the sum before capacity leads instead. Version 1 keeps the pooled band (Disclosure 10), and under it, as under
the on-age replication of Leahy and Sweller (2005), the default leads. Without the expertise-reversal target the sum
before capacity leads, at 0.14, so the worked-example designs alone do not choose a form. Every family's grid and the
scale of the known state that the default reads are unsourced. The scoring was made on the base before the final
calibration, which already held the storage setting of Disclosure 21 and the sleep form of Disclosure 20.

**How a night of sleep acts on memory (Disclosure 20).** Version 1 adds an assumed night of sleep to the simulator's
clock. In the default form, all of the fast memory trace is moved at the first sleep into a stabilized share that
fades over about 1.9 days, and the fast trace does not fade during sleep. It scored highest of eleven forms, and highest in every seed resample. Three forms with the same
structure follow it:

| Form | Relative fit score |
|---|---|
| the default | 0.539 [0.518, 0.559] |
| the trace also fades during sleep, and moves mostly, not wholly, at bedtime | 0.174 |
| the testing-conditioned form, which adds a durable path for items last recalled correctly before sleep, with that path removed | 0.143 |
| the second form without its novelty term | 0.135 |

These four forms all have a sleep step whose stabilized share fades over 1.4 to 1.9 days, and
together they take 99% of the score. The score does not separate them: when the readings of each of the four
are taken as the truth, the score gives that form only 0.31 to 0.46. They are treated as one
family. Forms with no sleep step, with a durable stabilization, or with a gradient of vulnerability since learning in
place of a step all score 0.009 or less. Of the five forms specified before the scoring, the one in which
the trace fades during sleep and moves mostly at bedtime leads, at 0.949 among those five. Sleep is not represented as protecting memory from later learning. That form scores 0.023, against
0.977 for no protection, which is consistent with the two replications that found none (Bailes et al., 2020; Pöhlchen
et al., 2021) rather than with Ellenbogen et al. (2006, 2009).

Two published results are not reproduced by any form. Sleep shrinks the testing effect by about 10.6 points (Bäuml,
Holterman & Abel, 2014; Abel et al., 2019); every form reads about zero, and the form with a separate path for
recalled items reads the wrong sign. Seven days after learning, sleeping first leaves recall about 3 points lower
(Abel et al., 2019); the default reads +0.1, and only the durable forms move, in the wrong direction. The forms' settings were fitted to the same studies they are scored on, so none of them is held out. Those studies
are Gais, Lucas and Born (2006), Payne et al. (2012), Bailes et al. (2020), Ellenbogen et al. (2009) and Wilhelm,
Diekelmann and Born (2008).
Wilhelm et al. do not say whether answers were shown at learning. They are coded as having shown them, because the
same laboratory's study of children in the same year did (Backhaus et al., 2008). That coding is unverified until the
rest of Backhaus et al.'s method is read. Almost all of the fitted studies are of adults; only Wilhelm et al.'s are of children
aged 6 to 8. The default sleep form is built into the simulator behind a switch, together with a clock within the day on which it
acts. Both are on in the version 1 base, and the final calibration was run on the base with them on (Section 4.4).

**What moves the worked-example comparisons (Disclosure 29).** The comparison of faded worked examples with problem solving for the top third by prior attainment (A7) has read a
different class at each of its last four readings. Three came after single changes to the base, and the fourth on the
version 1 base, which added three further changes together.

| Reading | A7, g | Class |
|---|---|---|
| after the storage default of Disclosure 21 | −0.100 | problem solving ahead |
| after the worked-example cost of Disclosure 22 | +0.014 | no material difference |
| after the sleep form of Disclosure 20 | +0.035 [I3 +0.005, +0.065] | open, with its sign toward the worked examples (a move of +0.021, not larger than three standard errors) |
| the version 1 base, 1,600 learners a seed | +0.031 [I3 +0.018, +0.044] | no material difference |
| the version 1 base, 400 learners a seed | +0.049 [+0.022, +0.076] | open |

The wording in Section 5.3 of version 1.1.0 replaces an earlier one, "open, sign clear", whose sign was problem solving's.

The worked-example default of Disclosure 22 made two changes under one switch. It added a load for worked steps the
learner already knows, and it removed a halving of the gain from assisted attempts. Together they move A6 by +0.058
[I3 +0.049, +0.066] and A7 by +0.126 [+0.097, +0.155], toward the worked examples. Removing the halving alone accounts
for +0.075 [+0.066, +0.084] and +0.178 [+0.150, +0.206]; the load, measured with the halving already removed, moves them
back by −0.017 [−0.026, −0.008] and −0.052 [−0.083, −0.021]. So the shift toward the worked examples comes from the
removed halving, and without it A7 reads problem solving ahead. Because one switch controls both parts, the load could
only be measured after the halving was removed, and the interaction of the two is not known. A switch for each part is
now built (Disclosure 33), but the two parts have not been read separately with it. The change reaches no other comparison.

**Settings that are judgement (Disclosure 4).** Most of the simulator's settings are judgement: values chosen by the
modelers, with no published estimate behind them. In the audit of the settings' provenance made on 12 November 2026, 262 of 381 module constants were judgement, and
150 of those were read at the default configuration. Of the judgement constants, 177 had not been audited beyond the
simulator and the program's own notes. These counts are the audit's and were
not recounted for version 1. Eleven judgement constants had an influence of about 1 or more on a one-seed screen and no published estimate
when the audit listed them, and a twelfth, `GAMMA_R`, reached that level only on the screen's secondary reading (2.1).
For four of the eleven (`Q_RUN`, `PK0`, `ANSWER_AI_P` and `G_UNANCHORED`), the screen detected no shift in the
held-out statistics, either all together or one at a time. It detected shifts only in the design comparisons' outputs,
at a level the audit judged close to its noise. For
`Q_RUN` the largest of those shifts was in completion, which only it and one other constant moved beyond the detection
limit, and which the audit judged the most plausible of these detections. A later search at the sources of eleven of the twelve, all but `ANSWER_AI_P`, found a sourced range for one, bounds
for six and no estimate for two. The remaining two are structural choices that no study could fix alone (Disclosure
26). Every design comparison the
simulator reports depends on them to an extent not yet measured in full.

| Constant | Value at the screen | Value in version 1 | Screen influence |
|---|---|---|---|
| `E_INNER` | 3.0 | 3.0 | 2.350 |
| `NOTICE_K` | 8.0 | 8.0 | 1.744 |
| `Q_RUN` | 0.5 | 0.74 | 1.373 |
| `SKIP_PAV` | 0.6 | 0.53 | 1.305 |
| `MIS_K` | 4.0 | 4.0 | 1.232 |
| `PK0` | 0.10 | 0.10 | 1.229 |
| `SC_MAX` | 1.6 | 1.6 | 1.218 |
| `ANSWER_AI_P` | 0.95 | 0.95 | 1.208 |
| `G_UNANCHORED` | 1/8 | 1/8 | 1.199 |
| `G_LESSON` | 0.35 | 0.35 | 1.176 |
| `PROF_RATE` | 0.05 | 0.05 | 1.008 |
| `GAMMA_R` | 0.5 | 0.5 | 0.969 |

*A constant's screen influence is the larger of two ratios on one seed, taken at whichever end of its screening range
gives more. The first is the root mean square shift of the held-out statistics, in base seed standard deviations,
divided by the 95th percentile of the same quantity between pairs of base seeds. The second is the largest shift in a
design comparison divided by its own 95th percentile. An influence of 1 is the screen's detection limit. The secondary reading divides the largest shift in a
single held-out statistic by its own 95th percentile. The influence is printed at the precision the screen recorded.
`Q_RUN` and `SKIP_PAV` changed value in the final calibration's settled changes (Disclosure 38).*

**What the sources say about the influential judgement constants (Disclosure 26).** Eleven of the twelve constants in the table above, all but `ANSWER_AI_P`, were then searched at their sources. Where a
source could be mapped to a quantity the simulator produces, that quantity was read on the simulator, and the design
advice was read again with the constant moved across the range the source allows. These reads say how far each constant is supported and how much it matters to the advice. They led to a rival test of six of the constants over the ranges their sources allow. Two of them, `Q_RUN` and
`SKIP_PAV`, then changed value in the version 1 base among the final calibration's settled changes (Disclosure 38).
The reads below were made before that test, at the values the table gives as searched.

| Constant | Value searched | What the sources give | The advice with the constant moved |
|---|---|---|---|
| `Q_RUN` | 0.5 (0.74 in version 1) | a sourced range of 0.74 to 0.81 per consecutive error (Johansson, Savi, van der Maas & Hofman, 2024, a preprint) | no recommendation changes at 0.74 or 0.81, with the measured quitting curve on or off |
| `NOTICE_K` | 8.0 | bounded, about 0.75 to 12.2 (Gick & Holyoak, 1983, adults) | no recommendation changes at 0.75, 1.5 or 3, below the earlier screen |
| `GAMMA_R` | 0.5 | bounded, about 1.4 to 2.7 logits per variable beyond three (Halford, Baker, McCredden & Bain, 2005, adults) | no advice label changes at 1.4, 2.0 or 2.7 |
| `PK0` | 0.10 | bounded by mapping: near 0 at the next session, 0.73 to 0.80 within the same session (Siegler & Stern, 1998) | no recommendation changed at the screen's ends |
| `G_UNANCHORED` | 1/8 | bounded in direction (Simonsmeier, Flaig, Deiglmayr, Schalk & Schneider, 2022) | not read; no recommendation changed at the screen's ends |
| `SKIP_PAV` | 0.6 (0.53 in version 1) | bounded relative to the weight on mastery goals (Schwinger et al., 2022) | not read; no recommendation changed at the screen's ends |
| `G_LESSON` | 0.35 | bounded together with the starting level (Koedinger, Carvalho, Liu & McLaughlin, 2023) | moves A3 without changing its recommendation |
| `MIS_K` | 4.0 | no published estimate found | no recommendation changed at the screen's ends |
| `PROF_RATE` | 0.05 | no published estimate found | no recommendation changed at the screen's ends |
| `E_INNER` | 3.0 | a structural choice, in units the model defines | not read |
| `SC_MAX` | 1.6 | a structural choice, in units the model defines | no recommendation changed at the screen's ends |

The overload penalty `GAMMA_R` is the furthest from its source. Halford et al. (2005) found that experienced adults' accuracy at interpreting a graph fell by about 1.41 to 2.02
logits for each variable beyond three that had to be considered together. After removing the gain from guessing
between two answers, it fell by 2.04 to 2.72. At its value of 0.5,
the simulator's accuracy falls by 0.358 logits for each element of overload on the observed scale, and by 0.482 before
guessing. Reaching the lower edge of the source's range needs a value of about 2.2 to 2.3. At 1.4, 2.0 and 2.7 no advice label changes, though four comparisons move:

| Comparison | With `GAMMA_R` at 1.4, 2.0 or 2.7 |
|---|---|
| massed restudy against retrieval practice (A3) | moves toward zero by 0.024 to 0.029, by more than three standard errors |
| spaced retrieval's lead (A1) | at 2.7, falls by 0.028, by more than three standard errors |
| the leaderboard's effect on curriculum attempts (A8) | at 2.7, goes from settled to open with its sign clear, which the advice rule does not count as a change of label |
| the top third (A7) | open with its sign toward the worked examples at 0.5; no material difference, or open with its sign not settled, at 1.4 to 2.7 |

Whether to move `GAMMA_R` is a separate calibration question, because
the source's participants were expert adults working on one kind of task.

The chance that a learner uses a newly found shortcut at the next opportunity, `PK0`, is kept at 0.10. In Siegler and Stern's (1998) study of second graders, a newly discovered shortcut was used on 73% to 80% of the
trials just after its first use in the same session. Almost no child used it at the start of the next session, a week
later. The value 0.10 matches the next-session reading. In the simulator, however, 30.4% [I3 29.8%, 31.0%] of the next
opportunities after a discovery fall on the same day, where the source reads 0.73 to 0.80. The gap to the next
opportunity is also short (a median of one school day) against the source's week. The sources point to a chance that is high within a sitting and
falls back across days, which the simulator cannot represent without a change to its code.

Two of the mappings run against the simulator. The correlation between prior knowledge and the normalized gain from a
lesson, which the final calibration used (Disclosure 24), reads above the interval Simonsmeier et al. (2022) report at
every value of `G_UNANCHORED` from 1/15 to 1, and it rises as the constant rises. So no value of the constant reaches
the source with prior knowledge read as the absolute level of the taught knowledge component. Read as a share of the
learner's own limit, the correlation lies inside that interval at every value read. Which reading corresponds to the
source's pretest is decided before the constant is moved. The correlation between performance-avoidance goals and the
share of assigned work a learner skips, a held-out target, was read at `SKIP_PAV` 0.53, 0.6 and 0.94 against the
correlation between those goals and self-handicapping in Schwinger et al.'s (2022) meta-analysis. This version does
not print the readings. The constant stays a judgement, and whether skipping in the simulator has too few causes
besides goals is an open question. These two reads, and the reads of `Q_RUN` and `NOTICE_K`, were made on the base
before the three defaults of Disclosures 20 to 22 were adopted.

The new-shortcut accuracy curve is less supported still. How fast a newly found shortcut becomes accurate (`PROF_RATE`)
has no published estimate in the sources read: Delaney, Reder, Staszewski and Ritter (1998) exclude error trials and
model time only, and Rickard (1997) reports errors by session, not by strategy. The simulator assumes that a newly found shortcut starts out less accurate than the method it replaces (`PROF0` =
0.6), and the sources do not support that either. In Siegler and Stern (1998) the new shortcut was correct on every use
from the first, against 73% to 74% for the old method. Delaney et al. (1998) found the cost of a new strategy in time,
not accuracy. That is one study of one
kind of shortcut, so the question is not settled in general. The lesson-gain setting `G_LESSON` and the starting level are bounded together by Koedinger et al.'s (2023) finding
of how often learners answer correctly at their first practice opportunity after instruction. The check
against that bound reads a target held out for a registered test, so it is not made here. Halving and doubling `G_LESSON` moves the restudy comparison (A3) by +0.120 and −0.180 without
changing its recommendation. Finally, `E_INNER` (the number of elements an unmastered knowledge component poses) and `SC_MAX` (the ceiling of a cue
that starts at 1) are set in units the model itself defines, so no study could fix either alone. They are structural
choices rather than settings for which nothing has been published.

**"Not detected at one seed" is not "insensitive" (Disclosure 6).** A further 104 judgement constants were found to
move no output in a screen that ran each at one or two levels on one seed. In that screen a shift was detectable only from about 2.6 full-size base standard deviations spread across the
statistics, or about 5.2 in a single statistic. And 33 constants moved a single statistic beyond the screen's
95th-percentile threshold, where about 7 would be expected by chance. These 104 constants are therefore described as not detected at one seed. None is presented as having no effect
on the design advice; their share of the advice's uncertainty is not measured.

**Settings the screens and fits did not reach (Disclosure 24, in part).** Several settings lie outside the screens and
fits behind Disclosures 4 to 6. Two constants, `KC_HALF` and `V8F_H`, were never varied in the emulator used for
calibration, and the grid for `GAME_BASE` leaves out its base value, so the spread across simulated worlds does not
include them. Four of the dimensional-comparison targets for self-concept are left out of matching, because their
configuration has not been established. A further 112 module constants act only behind a switch or a stack of switches
and were not screened. Nor were the constants made settable by two patches of the fix pass (for example `START_SCALE`,
`START_H`, `KT_FAIL_CREDIT` and `REC_LEARN`), or the 159 numeric literals in the simulator's code beyond the listed
constants, most of which seed random streams. The influence of all of these on the design advice is not measured. One
term of the joint fit had too narrow a resampling standard error at 16 seeds, and its noise was scaled up by the square
root of 6, which changed no label. Finally, not every target with a published source has yet been checked against that
source with the location of its number recorded.

**Nine constants fitted to hazy targets (Disclosure 5).** Nine constants were fitted to published targets whose bands
are hazy or contested: `V8E2_A`, `V8E2_PSI`, `V8F_BV`, `V8F_BI`, `V8F_AV`, `V8F_PHI_S`, `V8F_WC`, `V8F_CP` and
`GAME_BASE`. The calibration treated those bands as hard constraints. Their provenance is the literature, but their
values are no better supported than judgement, they are classed as judgement here, and their fit is not evidence that the
values are right. A refit that treats hazy bands as soft constraints is left to a later version.

**A stated calibration with no record (Disclosure 3).** The fading optimism of self-concept with age, `OPT0` = 0.2 at
age 8.5 falling by `OPT_SLOPE` = 0.04 a year, is described in the simulator's documentation as a calibration on
Scherrer and Preckel (2019). No record of that fit exists. Both values are judgement and are labelled so. They are read
only when the adolescence branch is on.

**Item memory's short boost is derived from an unpublished analysis (Disclosure 2).** The simulator's item memory
includes a short boost of 1.2 logits that fades with an e-folding time of 1.2 days, on by default. The two values were
sized on the program's own analysis of a public tutoring corpus (XES3G5M, Chinese primary mathematics), with a second
corpus (ASSISTments 2012-13) as a check. They do not come from a published source, and which run produced them is not
recorded. When the 444 settings were audited, these were the only dataset-derived values read at the default configuration.
The two sizes of the quitting curve have joined them since: they were measured on the program's own analysis of
ASSISTments logs and are read at the default (Disclosure 15). From version 1.1.0 a joint fit of six settings
(`ATT_ETA0`, `C4_ETA0`, `ASK_DT`, `G_LESSON`, `G_PRACTICE` and `G9_M1_S1`; LearnerSim decision D0064) also rests on corpora in
part. Beside published targets and five that the program computed (the three `C4S` targets, `P1_gain` and
`P5_item_repeat`; Section 4.3), it aimed at ranges of accuracy that the program computed: 0.742 to 0.870 for practice and
0.605 to 0.656 for first attempts, across Bridge to Algebra 2006-07, Algebra I 2006-07 and ASSISTments 2015, and 0.614 to
0.648 for the diagnostic questions of Eedi. The six are fitted settings, not values read from a dataset, but they were not
fitted to published findings alone. The analysis behind the first two ranges ships in
`code/studies/simulation/practice-accuracy/`. A configuration with item memory switched off ships with the
code, and it is one of the configurations of the world ensemble (Section 5.3 of version 1.1.0).

**Ablation switches that do more than their name, and process models with no fingerprint (Disclosure 24, in part).** Some
switches that remove a process model also remove part of another. Setting the coupling between knowledge components to exactly zero
also switches off the encoding of lessons onto prior knowledge, so version 1's evidence that the knowledge components share a
common cause cannot be separated from that encoding. Several other ablation switches turn off more than one path at once: those for peers, for the paths into
self-concept, for the learner state, for attribution and for belonging. Their results speak to a process model and not
to one path. A process model is credited with a fingerprint only when removing
it moves a held-out target by at least three base standard deviations. On the version 1 base, eight ablation arms have no such fingerprint. They are the arms that remove confusion between
neighboring knowledge components, the known state, rapid guessing, task-class knowledge, the dependence of a lesson's
encoding on the learner's own anchors, chunking, quitting after a run of errors, and the link from identity to effort
on difficult work. Version 1 makes no claim that any of those
process models alone moves a target. Removing forgetting, which had no fingerprint on the base tested before the freeze,
now moves eleven held-out targets.

**Help-seeking moves six held-out targets, none of them alone (Disclosure 23).** On the version 1 base, the arm that removes help-seeking (requests for hints and for help from a friend or the
teacher, with gaming kept) moves six held-out targets by at least the three base standard deviations that a
fingerprint needs. Each of the six is also moved by at least one other arm, so version 1 still makes no claim that
help-seeking alone moves a target.

| Held-out target moved by the help-seeking arm | Also moved by |
|---|---|
| the rate of help-seeking after an error, learners of low prior attainment | at least one other arm |
| the rate of help-seeking after an error, learners of high prior attainment | at least one other arm |
| the density of the network of who helps whom in a class | the arm that removes peers, by exactly as much |
| the rise in an item's difficulty with its interactivity | at least one other arm |
| the population learning rate of the individualized additive factors model, first form | at least one other arm |
| the same learning rate, second form | at least one other arm |

On the base tested before the freeze the arm moved none.
The help-seeking process model's entry cited a fingerprint there: a shift of more than three base standard deviations in the
negative link between mastery-approach goals and dishonesty, a held-out target. That shift belonged to the arm that removes goals, which
help-seeking shares. The arm that removes help-seeking moved the same statistic by
less than three base standard deviations.

**Rivals not built or not separated (Disclosure U1).** Rival forms the audit wrote but version 1 could not build,
express or separate from the base are untested, so the verdicts in this paper do not exclude them.

**Two spacing rivals refitted, and the sign of the similarity moderator (Disclosure 30).** Two rival forms of the
spacing process model were refitted with the base's storage rates free, against the same four readouts the storage rates
had been fitted to. Refitted, the two rivals read as follows:

| Rival | Its form | Refitted |
|---|---|---|
| deficient processing | a first retrieval, or one on the same day, stores nothing | fixes the loss over the summer, but leaves the testing-effect and pretesting known answers short, fits worse than the base refitted the same way, and pushes a target outside the fit out of its band |
| failure as study | a failed attempt stores as a study would | fits the four readouts better than the base, but at every setting of its best-fitting region pushes two targets outside the fit and the productive-failure known answer out (the last by about seven paired standard errors: productive failure would help at ages 8 to 11), and the fit cannot identify its settings |

Both
were tested and disfavored at their best fit, and version 1 uses neither. The registered detection floor failed, because a planted version of the second rival was recovered but its settings
could not be resolved. An amendment let the floor decide on recovery and fit, and stated the lack of resolution in the
verdict. The registered verdict, that the floor failed and nothing was read, is reported beside the amended one. These refits were
made before the storage default of Disclosure 21, which replaced the storage rate they held fixed for comparison.

The sign of a moderator of interleaving is also now reported. Brunmair and Richter (2019) found that interleaving helps
more when the categories interleaved are more similar. The known-answer battery reports this as a sign only, which
enters no score or verdict. On the base before version 1 the benefit rose with similarity (slope +0.481 g per unit of
similarity, standard error 0.028), as published. Under the spacing-only rival it fell (−0.079, standard error 0.021).
The base has since changed how a learner comes to tell similar procedures apart, and neither slope has been read on
this version's base. The source's
moderator comes from a comparison across studies, in which similarity is confounded with the type of material.

**Option-elimination errors and misconceptions (Disclosure 25).** In the version tested before the freeze, an error
made by eliminating options on a multiple-choice item weakened the learner's misconception as if the misconception had produced it, although the misconception plays no
part in that error. Version 1 corrects this: only errors the misconception itself produces now weaken it. The
correction changes no target's verdict. It raises the rate of misconception errors among the most knowledgeable third
by about 0.025, toward those targets' bands, and moves one known answer across its sign threshold.

**Work version 1 leaves open (Disclosure 33).** Six pieces of work were listed as open before the last changes to the
base, and most of them are now done; what remains is stated as open. 

| Piece of work | Where it stands |
|---|---|
| sort every rival form with a built switch into those that would not change the advice, those some target could separate from the default, and those that would change the advice but that no target can separate | done (Section 5.3 of version 1.1.0, Disclosure 36) |
| keep time within a day, on which the sleep form of item memory acts, and a rule for repeats on the same day in item memory | done (Disclosure 20); A10 was read again on that base and returned to the advice (Disclosure 27). Still open: the refit of how fact memory grows between days, not made because its only source is a scheduler fitted to adults' flashcard reviews; a known answer for interleaving within a session, not yet built; and the chunking test of Disclosure 32 |
| give the before and after tests of the summer break, taken on the same simulated day, one draw of the occasion noise each (they shared one) | done |
| make the simulator's own defaults the version 1 base | done (Section 4.4) |
| give each of the two parts of the worked-example default a switch of its own, with the default unchanged | done (Disclosure 29) |
| build a form in which a newly found shortcut costs time rather than accuracy | built and kept off by default, because no target separates it from the default (Disclosure 37) |

**The settled changes that joined the base (Disclosure 38).** The final calibration's pass added nine settings to the base together. Each was settled by its own rival test or
registration on spent seeds.

| Change | What it sets |
|---|---|
| the same-day rule of item memory | applied to failures followed by the answer |
| the weight of performance avoidance in skipping work | 0.53 |
| the weight of an error run in quitting | 0.74 |
| a form of skipping with causes besides goals | its base rate re-solved so that the share of work skipped stays where it was |
| a short-lived effort state | carries 0.21 of itself to the next school day |

Two of the constants in Disclosure 26's table changed value here, `Q_RUN` from 0.5 to 0.74 and `SKIP_PAV` from 0.6
to 0.53; that table gives the values at which their sources were searched. Three limits remain. The effort state rests on one soft target (a next-day carry-over of 0.23 in the model against
the source's of about 0.21). The eight-week engagement episode kept with it has no source. And the skip form still
misses three goal targets. The new form changes why learners skip
more than how much: the share of work skipped now correlates +0.25 with performance avoidance, against +0.55 before.

**Rivals that would resize the advice (Disclosure 36).** Section 5.3 of version 1.1.0 reports the four rival forms that some target separates from the base, read on the base before the final
calibration's settled changes.

| Rival form | Its effect on the advice |
|---|---|
| a learning rate shared by all learners | changes the size of a comparison by 0.05 standard deviations or more |
| a lesson's gain capped by the curriculum | changes the size of a comparison by 0.05 standard deviations or more |
| the deficient-processing rival of spacing | leaves a comparison not settled |
| a failed attempt stored as a study would be | leaves a comparison not settled |

The targets that separate the first three move away from their sources under them, with
two exceptions for the deficient-processing rival, which moves the summer loss and help-seeking after an error toward
their sources while moving five other targets away. One further rival, coupling without intrinsic growth, changes the
size of a comparison and is not separable (Section 5.3 of version 1.1.0). If one of these rivals were the true form, the sizes of the advice would move as reported there, and no recommendation would
reverse. Two caveats apply to the sort. The first is that the control used to check it could not fail, because each seed was paired with the next in its own
set. Re-read with controls that can fail, all three pass. But the part of the rule that names candidates from all 31
seeds cannot be checked by such a control on the same seeds, so the readings that rest on it alone keep that caveat. The second is that the split-half re-read ran once before its registration was committed, with the 31-seed
values already public, so its reclassifications are reported with that caveat.

**The final rival scores kept every default (Disclosure 37).** Before the final calibration, every open rival with a
built switch was scored again against its default on the settled base, and no default was rejected by the registered
rule. Some defaults were kept because every alternative failed an admissibility guard, not because the alternatives
scored lower: with every alternative admitted, a different value of `PK0` leads. Two defaults were kept although they
miss a target, because no sourced alternative does better: the worked-example load misses the novice part of the
expertise-reversal target, and the sleep form misses the interaction of sleep with the testing effect. The
worked-example load in the base is the form in which a step counts as known once the learner can execute it, which the
scoring of Disclosure 22 preferred, with a relative fit score of 0.55 [0.47, 0.62]. The forgetting law of the
knowledge-tracing model was kept under an amendment after its registered detection floor failed, so that verdict is
read as amended, not as registered.

**The final calibration kept the settled base (Disclosure 42).** The joint calibration of Section 4.4 adopted no setting. The link between a learner's starting level and the limit of
their knowledge therefore stays at its earlier value. The correlation between prior knowledge and the gain from a
lesson stays above the interval Simonsmeier et al. (2022) report, on twenty seeds. An independent review of the calibration found four weaknesses. They change no verdict, since the
outcome was to keep the base, but they would matter for any later calibration under the same rule.

| Weakness | Why |
|---|---|
| the refit's bar could not fail inside its box | most of the base's summed implausibility came from the prior-knowledge target, which any point with that setting at 0.28 or below fixes |
| one target's scored center lay outside its own band | so the fit pushed it to the edge |
| two of the refit's three constraints rested on emulators with no predictive skill | – |
| the guard let a target outside its band pass | – |

**The simulated designs of Section 5.4.** Four points bear on CLM-ktl-osse-designs. First, its reading rests on a
repair registered after the first reading, which had called 10 of 27 cells right: the first bootstrap resampled the
paired worlds independently, although each pair branches from the same warm world and the same learners. The repair
was checked on spent worlds before the re-read, and the first reading is kept on the card as superseded. Second, the
twins matched to the log were matched on two seeds already used and did not match the log on fresh seeds, so the two
log cells the map called wrong may reflect the twins rather than the log. Third, four designs read the simulated
learners after a delay: probes of practiced items after the delay, items never seen in practice, paired probes with
and without help, and integrated tasks, as do the probes after practice in the design with probes before and after
practice. The extended log and the assigned order read learners on the school days that follow practice, with no delay,
and the probes before practice come before it. LearnerSim's step that applies forgetting over a delay does not itself
move the simulated day forward, so a reading that calls it without first advancing the day reads the learners as if no
time had passed; the observing-system simulation advances the day before each such step, so its delayed readings are
not affected. Fourth, the paired designs (paired probes with and without
help, probes before and after practice) assume no learning or carryover between the paired probes beyond what the
simulated world models; the simulated worlds meet that assumption only where LearnerSim's rules make them, and a study
of real learners using such a design has to justify it or model the carryover. The study ran at a development commit of LearnerSim, whose
three files it imports are byte-identical in LearnerSim 1.2.0, and its fixture reproduces at the release head
(Section 9).

### 7.3 External validity

**Ages and subject.** The simulator is calibrated for school mathematics at ages 8 to 11. Many of its targets come
from studies of other ages (Section 4.3), and several of the corpora behind its dataset-derived settings and its tests
are of older learners or adults. Its outputs outside that range are extrapolations. Of the corpora in Table 1, three hold learners
in the simulated range. The TIMSS 2023 Longitudinal study is of Grades 4 and 5. XES3G5M, on which item memory's short boost
was sized, holds the answers of students its provider describes as third-graders, on a Chinese platform, although its files
record no grade. Eedi's provider describes its learners as roughly 7 to 18 years old (Wang et al., 2020). Its files give birth
dates, and the three `C4S` targets use only the answers given at ages 8.0 to 11.99; the other targets that read Eedi, and the
accuracy range of Disclosure 2, use answers at every age. The ASSISTments 2012-13 logs on
which the quitting curve was measured come from middle-school learners (Grades 6 to 8). The ASSISTments 2015 file records neither grade nor age, and EdNet KT1 holds
learners preparing for an English test. The KDD Cup
2010 logs come from algebra courses, Bridge to Algebra and Algebra I, whose files do not record the learners' grades
either.

**One corpus for the knowledge-tracing tests.** Both flights used the KDD Cup 2010 Cognitive Tutor logs: one subject
(algebra), one tutor and one era of learners, in algebra courses (Bridge to Algebra and Algebra I) whose files do
not record the learners' grades. Half B holds no break
longer than 260 days. A pass on that corpus does not show that E3 predicts retention on other platforms, subjects or
ages.

**What the model does not represent.** Several processes that the literature describes have no place in version 1,
and the simulator's outputs say nothing about them:

- Anxiety. The simulator has no anxiety state, so it shows no effect of timed or high-stakes work (Disclosure 24, in
  part).
- Learner groups. It has no learner groups, so it says nothing about differences between subgroups or by relative age
  (Disclosure 24, in part).
- The mean levels of groups. Within a school year it brings cohorts that start apart close together on the content
  they are taught. It therefore does not support comparisons of the mean levels of cohorts, schools or groups, and no
  target in version 1 tests them (Disclosure 43).
- Stage-like change. Its learners change smoothly; a check for stage-like change in its output finds none.
- Self-explanation. It is not represented, because the only studies at these ages and delays disagree about its effect
  (Mwangi & Sweller, 1998; Disclosure 19).
- Protection of memory by sleep against later learning. The form that adds it scored low, in line with
  two replications that found no protection (Bailes et al., 2020; Pöhlchen et al., 2021; Disclosure 20).
- Design and context. The design and policy that choose what a learner is offered, and the classes, teachers and
  schools around them, have no process model. The estimate of a learner's state does not feed the choice of what they
  are offered next.

**Cohorts converge within a school year (Disclosure 43).** A lesson adds to a learner's level a gain that does not grow with that level, while ability is read on the logarithm
of the level. A lesson therefore lifts a cohort that starts low much further than one that starts high. In a check of simulated cohorts that started apart, the taught knowledge components ended
much closer together after a school year than they began, while the untaught ones kept the whole gap. Ranks within a
cohort persist, because learners' limits and learning rates differ, so the targets read within a cohort are not
affected. The simulator therefore does not support comparisons of the mean levels of cohorts, schools or groups. A
form in which schools differ in how fast their learners learn is being tested for a later version.

### 7.4 Statistical conclusion validity

**Seeds and resolution.** Simulator readouts are means over a small number of spent seeds. On the version 1 base the tuned targets are read
on four seeds of 1,500 learners, the known answers on ten seeds of 400 learners, and the held-out targets on ten seeds
of 1,500, with five for each ablation. A difference smaller than about three seed standard errors is reported as no clear change, not as no
change; a four-seed readout cannot exclude a change of about a quarter of the effect it reads.

**Delayed readouts reuse the occasion of the day they branch from.** In LearnerSim 1.2.0, the step that applies
forgetting on a branch (`decay_to`) does not move the branch's school day forward. A test taken after it therefore draws
the occasion state of the day the branch was taken, not of the delayed day; the occasion state has standard deviation
0.32. This applies to the delayed tests of the interleaving targets (`IL1_d1`, `IL1_d30`, `IL3`), the long-retention
readouts (`LB_*`, `LB_known`), the third sitting of the stability target (`ST3`), the delayed checks of the design
evaluator behind the known answers (2, 7, 28 or 30 days after each design ends, 2 to 44 days from its first day;
the word-list design B9 reads no occasion state), and the late snapshot of the pruning-rules study. These tests read no
memory of individual items, so means, and contrasts between arms at one sitting, are unaffected in expectation.

Two sittings taken from one branch day share a draw. That affects one reported number, `IL1_d30_minus_d1`, which is
reported but not scored: it pairs two sittings that share the practice day's occasion draw. A check reruns the
simulator's pattern readout on seed 0 at LearnerSim 3ee7025 and repeats its interleaving test with the occasion drawn
afresh (`code/studies/simulation/release-1-1-0-reread/occasion_check.py`, step `occasion-check`). On that seed the
number reads −0.140 with the shared draw and −0.084 with a fresh draw for each sitting; twenty fresh draws have mean
−0.123 and standard deviation 0.023, and none is above zero. Its pass clause (`IL1_d30` above `IL1_d1`) therefore
fails either way on that seed, and its printed standard error may be slightly understated. `IL1_d1`'s miss below its
band by .005 is within occasion noise: over the same twenty fresh draws on seed 0, `IL1_d1` has standard deviation
.013. Neither changes a verdict. The step is corrected in LearnerSim's
development branch for the next version.

**The chunking response-time test is not read (Disclosure 32).** A test of the chunking process model on response times in
a public tutor corpus was registered, and the corpus had enough learners for it. Its detection floor failed. The registered interval covered a planted known answer in 179 to 188 of 200 synthetic
replicates per world, short of the nominal 95%. Four interval methods were tried under an amendment fixed before the
run, and none passed every check. The
test is reported as an instrument that cannot reach nominal coverage at this size, and it is not read. Its ratio is to
be read only after a target on the scale of response times exists; time within a day, the other condition set when the
test was registered, is now in the simulator (Disclosure 33).

**Held-out data and the choices it could influence (Disclosure 24, in part).** The final calibration (Section 4.4)
used one held-out target and one statistic closely related to another. Stage J fitted the correlation between a
learner's starting level and the limit of their knowledge (`START_RHO`) to the correlation between prior knowledge and
the normalized gain from a lesson that Simonsmeier et al. (2022) report, and that correlation entered the sum of
squared implausibilities of adoption rule 1 and the largest implausibility of rule 2. It is not the registry's
held-out target from that source, which is the correlation of prior knowledge with the absolute gain over a school
year (`P8_pre_gain`), but the two are closely related. Adoption rule 3 read the correlation of fall and spring scores,
a held-out target. These rules could steer one choice, whether to adopt the calibrated point or keep the base; they
could not move the base itself. They did not steer it: rules 1 to 3 held, rule 4 failed at the general-factor share,
which is not a held-out target, and so the base was kept and the value fitted to `START_RHO` was not adopted. Under
rule (iv) of the stance a target that a choice could have depended on cannot test what that choice produced, so the
verdict on the correlation of fall and spring scores is not an independent test of the version 1 base; nor, as a
precaution, is the verdict on prior knowledge with the absolute gain, because a choice that depends on one of two
closely related statistics can depend on the other. The other 35 of the 37 held-out targets with a band were neither
fitted to nor named by a rule for adoption. Adoption rule 4, which protects every other finding, read every target
with a band that the patterns readout computes and that lay inside its band at the base, held-out targets among them,
except the two kept for later registered tests. That is a narrower exposure: rule 4 could only stop a change, and it
stopped none on a held-out target's account. It could not read the 12 held-out targets outside their bands, nor the
one inside kept for a later registered test, so those 13 verdicts are independent of every choice in the calibration;
for the other 22 inside their bands, the calibration's record does not say which rule 4 read. Three more held-out
targets share their published finding with a target that was fitted, so they cannot test the base independently
either. The shares of errors followed by help among learners of lower and of higher prior attainment
(`H1_bottom_1101b`, `H1_top_1101b`) are corrected statistics of the same published numbers as two tuned targets that
the calibration scored (`H1_bottom`, `H1_top`). The gain in predicting a first attempt from a coupled state
(`P1_gain_1101b`) is a corrected estimate of the same quantity as `P1_gain`, which was fitted when the 1.1.0 release
base, kept here, was set (LearnerSim decision D0064). None of the three was scored against a band in version 1's
held-out read. No other fitting choice in version 1 used a held-out target, and none used the data held back for later
registered tests; the held-out half of the ECLS-K corpus was not read. The one read of the held-out targets (Table 3a
of version 1.1.0) came after the base was fixed. It, and the code package of version 1.0.0, made held-out readings
public, so a later registered test on one of those targets counts only for the choices those readings could not have
influenced (rule (iv) of the stance).

**Flight intervals and rival readings.** A rival explanation of the flight 2 result read on the forgetting side is excluded only as the whole drop, not as a
share of it. One rival, settling in at the start of a session, could account for up to about 0.70 of the drop. The flight intervals resample learners with replacement and hold each model's
predictions on held-out folds fixed, so they include the variation between learners but not the uncertainty of
fitting the models or of assigning learners to folds. The intervals of *T* and of the differences in AUC are 95%
percentile intervals over 200 resamples; the readouts of the rival explanations use 2,000.

**E3 counts a learner's answers within a session as independent (LIM-0061, new in version 1.2.0).** E3 updates its
estimate after each answer as if the answer's error were independent of the learner's other answers. Within a session
that is not so. On Bridge to Algebra 2006-07, for answers given less than an hour after the learner's previous answer,
E3's raw 90% intervals for a learner's accuracy, built as if those answers were independent, contain the observed
accuracy for .52 of learners, and the error its forecasts share within a learner there (the variance τ², 0 when
answers are independent) is +0.040 [+0.029, +0.057]; on ASSISTments Longitudinal the coverage is .82 and τ² +0.010 [+0.007,
+0.013] (intervals resample learners; card models/e3-assimilation, a secondary reading with no registered verdict). So
E3 counts a session's evidence more than once, and its posterior is narrower than the data support. Claims E3 issues
from its posterior mass, and the credible interval a mastery claim states, inherit that on learners whose answers
share error (Section 5.3); E3's point forecasts and the claims' readings against simulated truth were not re-read
under it. The repair, a term for error shared within a session, tested against the flown form, is planned for version
1.3.0. LearnerSim 1.2.0 carries an interval layer for accuracy weeks ahead (LearnerSim #521), adopted by the same study
for that purpose; it does not address answers within a session, and it is off by default.

**One rival's reading after the fact (post hoc).** The weekday, time-of-day and term explanation of flight 2's result (R7) read "not read (size)". The record of its size
check on half B had been written before the last amendment to the rival code, and it was set aside at the read as out
of date. A diagnosis made after the read found that nothing the
size check computes had changed in that amendment: on half A the check gives the same output, to the last bit, at the
code versions before and after it. Read from that record under the registered rules, R7 would have read `EXCLUDED BY SIZE (Monday main effect), cap T
half A -0.003, half B -0.010`, as the registration had expected. The size check's record and the diagnosis are not
shipped with this release, so a reader cannot check these values. The explanations not excluded would then have been R1
and R4. This is a reading after the fact, not a result. The committed
verdict is unchanged, and this paper reports R7 among the explanations not excluded.

**The observability bounds are exact-law bounds, and n\* is a simulated cost.** The bounds of Section 5.4 on a joint
claim, on a routed success and on help's effect hold with the distributions known exactly. A study that estimates them
from a sample has wider bounds, and this article states none at the sample sizes in hand. The sample sizes the map gives
(n<sub>α</sub>) rest on an upper bound on the error of telling two known distributions apart, and the simulated n\* on a
projection from a reading at 1,500 learners per world; both are costs in the stated worlds or in LearnerSim, not
sample sizes a study of real learners can adopt without its own detection floor.

### 7.5 Data licenses and provenance

Every dataset this release rests on is used under its provider's license or terms of use, and none is redistributed. The
ASSISTments terms of use also ask that the user's algorithms be made public; for the results this release itself publishes
(this article with its appendix, its claims, the settings and targets of the simulator and the study cards) that code is
public. LearnerSim's
public records also cite other analyses of ASSISTments data whose code is not yet public. Those found in a search of
the simulator's public records and the program's notes are listed below the table; the list may not be complete, and their code
will follow. No
raw file and no row-level extract of any corpus ships with the release: it publishes aggregates only, and a reader
obtains each corpus from its depositor (Table 1 says where). The table lists each dataset with its role, its terms and
what they permit and forbid, as the terms were read for this program. It is a reading of the terms, not legal advice.

| Dataset | Role in this release | License or terms | What the terms permit | What the terms forbid or require | Required citation |
|---|---|---|---|---|---|
| KDD Cup 2010 Bridge to Algebra 2006-07 | flight 1's first flight; after it, the development of E3's item pooling and gap term, the rehearsal of the re-flight and checks of flight 2's detection floors; Tables 7 and 8 of version 1.1.0; the decaying read of E3's evidence (CLM-e3-lazy-read-long-gaps); the error E3's forecasts share within a session (LIM-0061); accuracy ranges a fit aimed at (Disclosure 2); the retention band of Section 7.2; a report-only target | PSLC DataShop Terms of Use (<https://pslcdatashop.web.cmu.edu/Terms>) | research use | commercial use; any attempt to de-anonymize the data; distributing the data (collaborators obtain it through their own DataShop accounts) | Stamper et al. (2010) |
| KDD Cup 2010 Algebra I 2006-07 | the re-flight and then the rehearsal of flight 2 (half A), flight 2 (half B), the chunking response-time test (Disclosure 32); Tables 7 and 8 of version 1.1.0; accuracy ranges a fit aimed at (Disclosure 2); a report-only target (half A) | as above | as above | as above | Stamper et al. (2010) |
| KDD Cup 2010 Bridge to Algebra 2008-09 | the composition of skill sets not met together (half A; CLM-unseen-skill-sets-compose); three tuned targets (LearnerSim decision D0072) and a report-only one, from half A | as above | as above | as above | Stamper et al. (2010) |
| EDM Cup 2023 | Tables 7 and 8 of version 1.1.0 (E3 only); readings of E3's mastery claims in two cards behind CLM-scoped-mastery-claim (Table 1); the retention band of Section 7.2 | ASSISTments Data Terms of Use, effective 30 October 2020 (`license.txt` at <https://doi.org/10.17605/OSF.IO/YRWUH>) | research use; distributing code that processes the data | any commercial use or reference; any attempt to de-anonymize the data; redistributing the data. It requires that outcomes be made public with free and open access, and that each collaborator obtain the data from its original source | ASSISTments (Heffernan & Heffernan, 2014) and the dataset with its DOI (Heffernan & Prihar, 2023) |
| ASSISTments 2012-13 skill builders | the measured quitting curve (Disclosure 15); the second corpus for item memory's short boost (Disclosure 12); tuned, held-out and report-only targets the program computed (Table 1); the earlier studies E3's calibration and update code comes from (Section 4.6); the retention band of Section 7.2 | the ASSISTments data terms of use, approved by WPI's institutional review board (<https://sites.google.com/site/assistmentsdata/termsofuseforusingdata>) | use for the purpose stated when the data were requested; commercial use is not mentioned, and the data were treated as for non-commercial research | giving the data to anyone else; any attempt to re-identify students (identifying information found must be deleted and reported). It also asks the user to agree that "my data and algorithms will be made public in my papers I publish". The code behind this release's own results on these data is public as the terms ask; the list below the table names other analyses of them whose code is not yet public. This package also holds that of background results LearnerSim's record cites, on learning rates (`code/studies/measurement/learning-rate/`) and on what ends a session or an assignment (`code/studies/measurement/multi-outcome/`), of the study of whether effort carries from one day to the next, (`code/studies/learners/effort-persistence/`), and of the study of transfer between skills (`code/studies/measurement/transfer/`). This package holds the quitting curve's (`code/studies/learners/stopping-hazard/`), the item-memory check's (`code/studies/measurement/exposure/`), the retention band's (`code/studies/models/e3-gap-decomposition/`) and that of the study `P5_item_repeat` cites (`code/studies/measurement/variance-sources/`); the code behind `P1_gain`, `P1_share` and the held-out targets (the studies graph-state, filter-recheck and grey-box) and of the study engine-calibration, from which with the first two E3's code comes, is in the program's release learning-graph-budget-2026 (version 1.0.1, <https://doi.org/10.5281/zenodo.23488368>) | Feng, Heffernan & Koedinger (2009) |
| ASSISTments 2015 skill builders | accuracy ranges a fit aimed at (Disclosure 2); two report-only targets (Table 1) | the ASSISTments data terms of use, as for ASSISTments 2012-13; the dataset's own page states no terms | as for ASSISTments 2012-13 | as for ASSISTments 2012-13. The code is public as the terms ask: the count behind the two targets is in LearnerSim (`model/ps_shares.py`), and the analysis behind the accuracy ranges is in this package (`code/studies/simulation/practice-accuracy/pacc.py`) | ASSISTments (Heffernan & Heffernan, 2014) and the dataset's page |
| Eedi, the NeurIPS 2020 Education Challenge data | four tuned targets, three held-out and four report-only ones, which the program computed (Table 1); the earlier studies E3's calibration and update code comes from (Section 4.6); estimates of guessing one script of Section 5.4's study reads (Table 1); an accuracy range a fit aimed at (Disclosure 2) | Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 (<https://creativecommons.org/licenses/by-nc-nd/4.0/>), stated on the challenge page | copying and sharing the data for non-commercial purposes, with attribution. The program's figures are aggregates it computed from the data; this release's CC BY 4.0 license covers those figures and not the data | commercial use; distributing a modified version of the data; any use of the question images but model training, and the program used none of them | Wang et al. (2020) |
| XES3G5M | the size and duration of item memory's short boost (Disclosure 2); the learner-data test of conjunctive structure (card learners/forest-and-trees/k3-corpus); how long a unit's evidence stays informative (card measurement/unit-fade); the two sizes of forecast gain in CLM-ktl-claim-scope (card measurement/transfer-battery) and estimates of guessing one script of that study reads; the earlier studies E3's calibration and update code comes from (Section 4.6) and the development of options of E3 that are off by default; tuned, held-out and report-only targets the program computed (Table 1); the retention band of Section 7.2 | MIT license (<https://github.com/ai4ed/XES3G5M>) | use, copying, modification and distribution, commercial included | no use is forbidden; copies must keep the copyright and permission notice. This release does not redistribute it all the same | Liu et al. (2023) |
| TIMSS 2023 Longitudinal, Grades 4-5 | the second source for the band of the value and achievement target (Disclosure 11) | IEA's copyright notice and terms (<https://timss2023.org/longitudinal/data/>; <https://www.iea.nl/data-tools/using-study-materials>) | non-commercial, educational and research use | commercial exploitation; distribution, redistribution, reproduction or transmission without IEA's written permission. It requires the acknowledgement quoted below | International Association for the Evaluation of Educational Achievement & TIMSS & PIRLS International Study Center (2026) |
| EdNet KT1 | two report-only targets and a second reading of the quitting curve (Table 1); no setting and no tuned or held-out target is derived from it (Disclosure 1) | Creative Commons Attribution-NonCommercial 4.0 (<https://creativecommons.org/licenses/by-nc/4.0/>) | sharing and adapting for non-commercial purposes, with attribution | commercial use | Choi et al. (2020) |
| LearnerSim's target registry | the findings the simulator is tuned to, diagnosed with and held out against, published ones and 27 that the program computed (Section 4.3) | this release's own record, under CC BY 4.0 (Section 9) | any use, with attribution | nothing beyond attribution | this release |
| ASSISTments Longitudinal | the development of E3 before and between the flights: the check of the harness against published values, the rehearsal of the first flight, and the item pooling and gap term; checks of flight 2's detection floors; the decaying read of E3's evidence (CLM-e3-lazy-read-long-gaps); the error E3's forecasts share within a session (LIM-0061) | the ASSISTments terms of use for its data (<https://sites.google.com/site/assistmentsdata/termsofuseforusingdata>, read 15 December 2026), accepted at sign-up. The page is written for the "ASSISTments TestBed" and data "from the general use of ASSISTments by teachers and students"; it names no Longitudinal dataset and does not say it covers every dataset, so its scope is not explicit, and the program applies its conditions to this dataset | using the data "for the purpose I provide"; publishing papers on the dataset under those terms (the dataset page); commercial use and derived aggregates are not mentioned | giving the data "to anyone else" (sharing is by pointing to the competition's page and its sign-up form); any use to discover personally identifiable information, which is to be reported to the ASSISTments team at WPI. It requires that "my data and algorithms will be made public in my papers I publish" (the code of the harness check, the rehearsal, the item pooling that was adopted, the gap term's study, the decaying read and the reading behind LIM-0061 ships in `code/`, Section 9, and that of the checks of flight 2's detection floors is in LearnerSim; so does that of two background results LearnerSim's record cites, on whether forecasts need the decay of evidence and on what a state predicts years later; the list below the table names other analyses of these data whose code is not yet public; the data stay with the provider) and an acknowledgement of the ASSISTments TestBed, quoted below | the competition's page, as the provider asks; the terms give no citation text |
| The release's aggregates | the flight aggregates (Table 6 of version 1.1.0) and E3's aggregates under the benchmark's protocol (Tables 7 and 8 of version 1.1.0) | this release's own outputs, in the code package (Section 9) | any use under the release's licenses, with attribution | nothing beyond attribution | this release |

*Each entry is taken from the program's register of data sources and, for the corpora it names, from the governing
protocol of this release. The protocol does not name Bridge to Algebra 2008-09, ASSISTments 2015, ASSISTments Longitudinal,
Eedi or EdNet KT1. The protocol also says that ASSISTments 2012-13 sized two settings with public code, and that EDM Cup
2023 was read only for the benchmark's rows; Table 1 gives their full use.
"As above" repeats the row above. The KDD Cup 2010 rules page has no clause on the use of the data. The ASSISTments
2012-13 dataset pages also ask users not to share problem text, which this release does not hold.*

**Analyses of ASSISTments data cited in LearnerSim's public records whose code is not yet public.** EDM Cup 2023
is not covered: its own terms, in the table, do not ask for public code. On ASSISTments 2012-13: what the forecasts' errors share (F-residual-structure in LearnerSim's
`model/findings.yaml`); structure across skills
beyond the general level (F-state-structure); what frustration, confusion and boredom, as inferred from logs, depend on
(F-affect-detectors); whether relations between learners hold within one learner (LearnerSim's theory page); whether a
changing general level forecasts better than a fixed one (dynamic-level, whose script reads these data and two other
corpora); and gaming the system (the study guessing-gaming, part G3). On
ASSISTments Longitudinal: a rerun of a published knowledge-tracing model (F-dkt2-published-auc) and the error
shared within a session (the study e3-session-error, which the change log cites for an option that is off by default);
how much a learned drop in the forecast after a gap adds to E3 (`hybrid.py` of the study latent-vs-mechanistic, one value of
which a comment beside the gap switch in `world.py` quotes as "the hybrid read"); and, on Bridge to Algebra 2006-07 as well,
three forms of carrying the uncertainty of item estimates that were tried with the item pooling and retired (`item_unc.py` and
`marginal_fit.py` of the study sparse-item-pooling). On separate data from randomized experiments run in ASSISTments: how much the
assigned support changed the completion of assignments (F-intervention-effects), and how much of the failure to complete can be
put down to the design (F-attribution). No result, setting or default of this release rests on these data.
LearnerSim's reviews and working notes also cite two studies: counts of the learners who return
to a skill after an error, by the length of the gap (retention-floor, on both datasets), and whether disengagement in the
tutor is a component of its own (a12-engagement, on ASSISTments Longitudinal). The list may not be complete.

The development of E3 and the decaying read of its evidence used data from the ASSISTments TestBed (ASSISTments Longitudinal), and the targets, settings, ranges and earlier studies named above used its 2012-13 and 2015 skill-builder data. Both uses
are acknowledged as the terms of use require, with thanks to the ASSISTments team at Worcester Polytechnic
Institute for making the data available.

TIMSS 2023 Longitudinal is acknowledged in the form IEA requires: "SOURCE: IEA's Trends in International Mathematics
and Science Study - TIMSS 2023 Longitudinal Copyright (c) 2026 International Association for the Evaluation of
Educational Achievement (IEA). Publisher: TIMSS & PIRLS International Study Center, Lynch School of Education and Human
Development, Boston College." TIMSS 2019, on which settings of switches that are off by default were sized (Section 4.8),
was used under the same kind of terms: "SOURCE: IEA's Trends in International Mathematics and Science Study - TIMSS 2019,
Copyright 2021 IEA. Publisher: TIMSS & PIRLS International Study Center, Boston College."

**EdNet (Disclosure 1).** No setting of the simulator and no target it is calibrated or scored against is derived from
EdNet KT1 (Riiid; licensed CC BY-NC 4.0). Two report-only targets were
computed from it (`TREP0_same_day_repeat_adv` and `TREP1_same_day_repeat_adv`), and it gives one bound of the range recorded
beside the quitting curve, which sets no value.
Its license forbids commercial use and contains no term about model training. Any later setting or target derived
from EdNet will be listed here before the version that uses it is released.

### 7.6 Conflict of interest

The author works with the Learning Design Alliance (LDA), which also builds learning authoring software. The model's
settings, code and records are published in full, and the test flights were registered and their code checked
before any held-out data were read. The AI system that carried out the research and writing is made by Anthropic; no
Anthropic model is among the models compared in this paper.

## 8. Conclusion

Version 1 shows that 29 processes of learning, drawn from literatures that rarely test their accounts against one
another, can be stated precisely enough to run together on simulated learners, each with its sources, its rivals and
its certainty recorded. From this version its results are study cards, and its 19 claims are each argued from them with
a certainty rated from the evidence: six moderate, ten low and three very low. On the release base the calibrated model fits 26 of
the 32 tuned findings its calibration scores, but it does not reproduce the size of the spacing effect, on simulated
children or on simulated adults built to stand in for the source's learners. Its knowledge-tracing model predicted the drop in
accuracy after a break on learners it had never seen, where the published models scored beside it did not, but in the
simulator its mastery claims promise more than the claimed learners deliver, and a model of lapses
makes claims about unannounced tasks that keep their promise only by claiming little. Exact results in small stated
worlds show that the records a tutor commonly keeps cannot separate several distinctions a design depends on, and name
the designs that can.

The value of the specification is that its uncertainty is explicit. Each claim says what it rests on and why it is not
rated higher, each card says what its study asked and found, and the register of limitations says what the model does
not yet do. Later versions will be judged against this record, claim by claim.

## 9. Data, code and provenance

The simulator is public in the LearnerSim repository. The release file cites every simulator file this version's
analyses read at one commit, 320fc29, the head of LearnerSim's release branch for 1.2.0, whose release base keeps
version 1.1.0's switches (digest `c6e49e9e1f3fa037`) with one setting corrected, and whose evaluator ends the last day
of practice before a delayed check (Changes in version 1.2.0). It cites the scripts that ran and scored the three
flights at 0119d08, where version 1.1.0 ran them; they are unchanged between the two commits. The analyses whose
outputs were written at earlier commits name those commits. The analyses of Section 5.1 that read a delayed check on
the release base were run again at 3ee7025, whose code 320fc29 holds unchanged; the re-read behind
CLM-lesson-encoding-form, which reads only immediate checks, stands at ba917a6, whose code 320fc29 holds unchanged
apart from D0079's end of the day and the appendix; the cards behind the four mastery-claim claims of Section 5.3 and
the general-factor claim of Section 5.2 first read the base before the correction, at 2131b4a and e78b272, and were run
again at 254685d (Changes in version 1.2.0; LIM-0062). The release ships copies of the files this paper cites as a
package (`code/`), byte for byte at 320fc29, except the files that hold the value or band of a held-out target kept for
later registered tests, which ship as redacted copies (`code/SEALED.json` lists them); the package is not a runnable
simulator on its own. There are three exceptions, which ship as LearnerSim holds them. The process-model registry
(`mechanisms.yaml`) keeps the source figures and predicted results of some held-out rival
explanations. The simulator's disclosures
(`code/studies/simulation/learnersim-v1/model/out/release/disclosures-draft.md`) withhold some numbers but not all:
they keep readings, bands or source estimates of several statistics this project holds out (among them `P4_expert`,
`P4_novice`, `P1_share`, `G2_heavy_ts`, `N2_bottom` and `P8_pre_post`), all of them public since version 1.0.0's
package. The records of the final calibration also withhold some numbers but not all. They keep the band that adoption
rule 3 used for the correlation of fall and spring scores, a held-out target, and that correlation's reading at the
calibrated point, and the readings of the correlation between prior knowledge and the normalized gain from a lesson,
which the calibration used (Section 7.4, "Held-out data and the choices it could influence") and which is closely
related to a held-out target from the same source, and the simulator's records also print the published estimate that
correlation is compared with. The calibration's readings and the estimate have been public since version 1.0.0's
package, and a reading on the 1.1.0 release base since version 1.1.0's. This version adds one new reading of that
correlation, on its own release base (`code/studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.2.0.json`). The
package's code is under the MIT license, and this article, the report, the release records, the cards and the
documentation are under the Creative Commons Attribution 4.0 International license (CC BY 4.0). The release also ships
the records the paper describes, under CC BY 4.0: the process-model registry, the settings registry, the target
registry with its evidence grades, and the simulator's disclosures, at 320fc29. It ships the flight results as
aggregates, the knowledge-tracing model's results under the knowledge-tracing benchmark's protocol as aggregates, a
script that reruns the analyses the package can rerun, compares their outputs with the published ones and checks others
by checksum (`reproduce.py`), and its guide (`REPRODUCE.md`). It also ships the code and aggregate outputs of the study
behind the decaying read of E3's evidence (card models/e3-decay-read), with the modules it imports from the program,
because the ASSISTments terms of use ask that the algorithms of a paper on its data be public; the study's per-learner
sums and the corpora do not ship, and the study is not rerun from the package, since it needs both corpora. It also
ships the scripts and aggregate outputs behind the quitting curve and the accuracy ranges of Disclosure 2, for the same
reason; neither is rerun from the package. It ships as well, for that reason, the
scripts of the check of item memory's short boost (`code/studies/measurement/exposure/`) and of the study the target
`P5_item_repeat` cites (`code/studies/measurement/variance-sources/`), with the modules they import and without their
outputs; neither is rerun from the package. For ASSISTments Longitudinal it ships, on the same terms, the scripts of the gap
term's study (`code/studies/models/e3-gap-term/`), of the reading behind LIM-0061
(`code/studies/models/e3-assimilation/`, with `code/studies/models/e3-decay-rivals/`, which makes its
input; the card of that study is among the report's). It ships as well the
scripts behind six results on ASSISTments data that Appendix A gives: whether forecasts need the decay of evidence
(`code/studies/measurement/engine-decay/`, both datasets) and what a state predicts years later
(`code/studies/outcomes/long-term/`, ASSISTments Longitudinal); and, on ASSISTments 2012-13, learning rates
(`code/studies/measurement/learning-rate/`), what ends a session or an assignment
(`code/studies/measurement/multi-outcome/`), whether effort carries from one day to the next
(`code/studies/learners/effort-persistence/`) and transfer between skills (`code/studies/measurement/transfer/`). These six
are copies cut down to the result used here, and say so. Four of them (engine-decay, long-term,
learning-rate and transfer) import modules from the code of learning-graph-budget-2026 1.0.1
(<https://doi.org/10.5281/zenodo.23488368>). It ships, last, the scripts
that read ASSISTments data for eight more of the report's cards: e3-decay-kappa, forgetting-timescales, forgetting-uneven and
context-forgetting (in `code/studies/models/`), guess-carry and guess-drift (in `code/studies/learners/`), valign-v1
(`code/studies/measurement/valign-v1/`) and guess-forms (`code/studies/simulation/guess-forms/`). None was rerun from the
package on the real data; the manifest says which are edited copies and what each needs.

**The observability study (Section 5.4).** The package ships the study's scripts, its observability map and its
outputs (`code/studies/simulation/knowledge-topology-lab/`). Its exact, symbolic and solver results read no corpus and
no simulator. The scripts for the rows on the route of a correct answer (map rows R6a to R6e, from `prov/`) and on
claims (map rows R7 and R8, from `claim/`) run together, and two of them read aggregates of two other studies of the
program, fitted on XES3G5M and Eedi, which the package does not include. Those rows are therefore not rerun
from the package: their outputs ship as records, and the printed values are checked against them. Map row C1, a
prerequisite's direction under a fixed order, is a symbolic result taken from the formal screen of another study of
the program; the package records it in the study's calibration output (`out/calibration.json`) and does not rerun it.
The scripts of every other row Section 5.4 cites are rerun by the `ktl-regress` step; the Lean proofs ship with
LearnerSim, not in the package. Two of its scripts transcribe LearnerSim's rules and name the development commits they
were written against: the paired worlds of map row C3 name 948b067, and the analysis of coarse grains names ba027c4.
The rules they transcribe are the same at 320fc29; at ba027c4 the files they cite (`model/world.py`,
`model/claim_reader.py`) are byte-identical to cd94c79. 320fc29 changes `world.py` from cd94c79 only by decision
D0079's end of the day, which these scripts do not transcribe, and by a reworded comment. Only the state for composed
schemas (`model/composability.py`), whose results are not claims of this version, is new. Its simulated designs ran at
LearnerSim commit d8f9dce on the development branch; the three simulator files they import (`model/world.py`,
`model/response.py`, `model/release_base.py`) are byte-identical at cd94c79 (at 320fc29 `world.py` adds only D0079's
end of the day, which the simulation does not call, and rewords a comment), and the study's fixture, rerun at cd94c79,
gives the committed output except for the commit it records. The Lean theorems Section 5.4 cites are in LearnerSim's
`formal/supports/` at 320fc29, unchanged since cd94c79 (`ObservationTies.lean`, `MultipleClaims.lean`,
`RouteProvenance.lean`, `Lumpability.lean`), whose build checks each against Lean's standard axioms. The parts of the
study that read code LearnerSim 1.2.0 does not hold are not claims of this version and are not reproduced from this
package.

**The two studies read on tutor logs (Sections 5.2 and 5.4).** The package ships the scripts, registrations and
aggregate outputs of the study of how long a unit's evidence stays informative (`code/studies/measurement/unit-fade/`)
and of the study of first attempts at skill sets not met together
(`code/studies/identifiability/structure-composition-bridge/`), with the per-world records of each detection floor and
the modules each imports from the program. The step that prepares the Bridge to Algebra 2008-09 file for the second
study's reading needs three files of the program that the package does not hold, so that reading cannot be run from the
package even with the corpus. The two studies' readings need XES3G5M and the KDD Cup 2010 Bridge to Algebra 2008-09
file, which do not ship, so the readings are not rerun from the package; each floor's summary is recomputed from its
per-world records. The second study's floor worlds import composition rules from LearnerSim's development branch
(commit ede3e70, run at f36689e), which version 1.2.0 does not hold, so those worlds are not rerun either; its claim
reads only the logs.

**The cards and the claims.** The results of this version are the study cards and the claims of Section 5. They ship as
a snapshot frozen for this version (`cards-snapshot.json`, in the version's folder), which records the version's cards
and every claim as they stood when the version was made, with the commit each card was read at and each claim's links to
its cards. Six cards were taken out of the snapshot before publication: later studies withdrew or replaced the decisions
of four, a repaired reading replaced the sizes that the fifth printed, with its decision unchanged, and a sixth is
being rerun because part of its fit had not settled; no claim and no passage of this article rests on them. A comment in
the packaged estimator quotes two sizes from an earlier reading in the sixth card's study, on an option that is off by
default; those sizes are being read again. The card pages, the claim register, the register of limitations and the glossary ship beside it. A card names,
where the study recorded them, its registration, the script that ran it, the outputs it read and the reading's seeds or
data; a field that was not found is marked. The cards that bear on the 19 claims read only the simulator or the corpora
Table 1 lists. Other cards in the snapshot bear on no claim of this version and read further public corpora, among them
PISA 2022, ECLS-K:2011, Junyi 2015 and Duolingo's spaced-repetition data, each named on its card; none is
redistributed, and no claim rests on them. The program's study of PISA 2022, whose rescoring "Changes in version 1.2.0"
reports, also reads a corpus Table 1 does not list; no setting of the simulator reads its values. A card or claim is
cited outside this article as the release's DOI followed by its identifier.

No corpus is redistributed. Table 1 says where each one can be obtained under its provider's terms, and the release
file records the location and checksum of every file the flights read. The simulator itself reads no data, so every
simulator result can be recomputed from the code and the seeds alone. The flight results are shipped as aggregates,
and their scripts are in the LearnerSim repository (`model/flights/`, with flight 2's driver and scorer in `model/`),
with the changes that folder's README sets out. A reader who obtains the KDD Cup 2010 files from DataShop can rerun
flight 1 and the re-flight from that code; flight 2 read its held-out half once and its scorer refuses a second read,
so its reading is not rerun. The knowledge-tracing model's results under the benchmark's protocol were fitted in the
benchmark's harness, which is not in the code package; their aggregates ship with the code that computed them. Several
disclosures in Section 7.3 report readings made with the program's development simulator before version 1; their
records ship as aggregates under `code/studies/simulation/whole-model/`, with the scripts that wrote them, which need
the development simulator and do not run from the package.

**Reproducing the results.** Each carried result and each check of the simulator has a step in `reproduce.py`. A
simulator step checks out LearnerSim at the recorded commit, runs the analysis as the release file records it, and
compares each output, byte for byte, with the shipped copy; `REPRODUCE.md` lists the values set aside. The readings
made on version 1's base that version 1.1.0 reported (the final calibration, the fingerprints and held-out read, the
rival sort, the design advice and the world ensemble) are not results of this version, and their steps are in version
1.1.0's `reproduce.py`, which reruns them against that version's package. Three notebooks recompute printed numbers
from the shipped outputs, with no data and no simulator run: two for the carried claims and one for the claims on
observability. Table 9 maps each result to its
analysis, its step and its notebook.

| Result | Analysis (script) | `reproduce.py` step | Notebook |
|---|---|---|---|
| The process-model registry's check and the settings counts (Changes in version 1.2.0) | the process-model and settings registries (`model/mechanisms_registry.py`, `constants_registry.py`) | `registries` | none |
| The release base and its identity check (Section 4.4) | the fast check (`checks/fast_tier.py`) | `fast-tier` | none |
| The appendix of process-model entries (Appendix A) | the appendix generator (`model/release/component_appendix.py`) | `component-appendix` | none |
| CLM-tuned-findings-1-1-0 and CLM-known-answer-battery-1-1-0 | the re-read of the final calibration's readouts on the release base (`code/studies/simulation/release-1-1-0-reread/reread.py`, with LearnerSim at 3ee7025; version 1.1.0's reading ran at e136119); the re-scoring against the target registry (`code/studies/simulation/whole-model/out/release-next/rescore_3b3c.py`); the recount under prediction intervals (`code/studies/simulation/pi-band-recount/pi_band_recount.py`) | `release-1-1-0-reread`, `table3b-rescore`, `pi-band-recount` | `rq1-battery` (the battery) |
| The long-gap retention and the one-day-referenced retention on the 1.1.0 release base (Section 7.2) | the consolidation study's arm BASE (`code/studies/simulation/consolidation/consolidation.py`), the retention band (`code/studies/models/e3-gap-decomposition/out/bands-1d.json`) LearnerSim decision D0072's tables (`code/studies/simulation/whole-model/out/release-next/d0072_rows.py`), and the same arm read with the last day of practice ended (`code/studies/simulation/whole-model/diag/evaluator_dayend_1_2_0/run_cons.py`) | `d0072-rows` (D0072's tables); the study and its reading with the last day ended are shipped as records (`REPRODUCE.md`) | none |
| The occasion draw shared by delayed sittings (Section 7.4) | the occasion check (`code/studies/simulation/release-1-1-0-reread/occasion_check.py`, with LearnerSim at 3ee7025) | `occasion-check` | none |
| CLM-e3-retention-after-break | the flights' scripts (`model/flights/`, `model/score_flight2.py`); the published aggregates (`code/studies/simulation/flight-aggregates/`) | `flights` (checksums), `flight-reruns` (flight 1 and the re-flight rerun; flight 2's scorer on their spent runs) | `rq2-retention` |
| CLM-e3-edmcup-ranking | E3 under the knowledge-tracing benchmark's protocol, as flown (`code/studies/models/e3-benchmark-protocol/e3_benchmark_protocol.py`) and in version 1's form (`code/studies/models/state-estimator-benchmark/e3v1/collect.py`, from the per-job records it ships with) | `e3-benchmark` (checksum), `e3v1-edmcup` (checksum and rebuild) | `rq2-retention` (the form as flown) |
| CLM-ktl-outcome-ties, CLM-ktl-claim-scope and CLM-ktl-separating-designs | the observability map's exact rows (`code/studies/simulation/knowledge-topology-lab/regress.py` reruns each row the package can rerun from its script and compares its output; `paper_values.py` checks the printed values); the Lean theorems in LearnerSim's `formal/supports/` | `ktl-regress`, `ktl-paper-values` | `rq4-observability` |
| CLM-ktl-osse-designs | the observing-system simulation (`code/studies/simulation/knowledge-topology-lab/osse/osse.py`, with LearnerSim at d8f9dce, whose imported files cd94c79 holds unchanged and 320fc29 extends only by D0079's end of the day, apart from a reworded comment) | `ktl-paper-values` (from the shipped outputs; the simulation itself is not rerun by `reproduce.py`) | `rq4-observability` |
| CLM-unit-evidence-half-life | the study of how long a unit's evidence stays informative (`code/studies/measurement/unit-fade/fade.py`; its reading needs XES3G5M) | `unit-fade-floor` (the detection floor, from its shipped per-world records) | none |
| CLM-unseen-skill-sets-compose | the composition study (`code/studies/identifiability/structure-composition-bridge/sc_bridge.py`; its reading needs Bridge to Algebra 2008-09) | `composition-bridge-floor` (the detection floor, from its shipped per-world records) | none |
| The other claims of Section 5 | the studies their cards name | none (the cards in `cards-snapshot.json`) | none |
| Figures 1 and 2 (Section 4.1) | the figure script (`code/studies/simulation/learnersim-v1/explorer_figures.py`, from the release's extract of the model explorer; `--check` redraws both and compares them byte for byte) | none | none |

*Table 9. Where each result can be recomputed. Script paths are in the LearnerSim repository, except those beginning
`code/`, which are in the code package; the outputs the simulator's scripts wrote are in the code package under
`code/studies/simulation/learnersim-v1/`. `REPRODUCE.md`, beside the release file, says what each step needs and how
long it takes.*

## Glossary

The terms this paper defines, in the words of their definitions in the text.

- **ablation**: A run of the simulator with one process model, or one part of it, switched off, to see what changes.
- **AUC**: The probability that a model gives a randomly chosen correct answer a higher predicted chance than a randomly chosen wrong one; 0.5 is chance and 1 a perfect ranking.
- **band**: The range of values within which the simulator's reading counts as reproducing a target's finding, set from its source before the simulator's value is read.
- **calibration slope**: The slope of a logistic regression of the answers on the logit of the predicted chances; 1 is perfect, and below 1 means the predictions are too extreme.
- **configuration**: One combination of the rival forms kept in the world ensemble, each switched on or off.
- **convenience default**: A value chosen by judgement that the design comparisons use unless it is changed.
- **contested**: An evidence grade: the evidence disagrees with itself, so the target is reported with both readings and not scored.
- **design advice**: The simulator's recommendation between two instructional designs, read by running both on the same simulated learners; a recommendation stands only if every version of the model the evidence has not excluded agrees on its direction.
- **design with a published answer**: A comparison of two instructional designs for which a meta-analysis or a well-replicated experiment reports which leads to more learning, and by how much.
- **detection floor**: A check made before a test is read: a known effect is planted in synthetic data shaped like the real data, and the test must find it and find nothing where nothing was planted.
- **diagnostic target**: A target reported without a verdict.
- **E3**: LearnerSim's estimator of what a learner knows (the knowledge-tracing model); the flights' other estimators are E1 (Bayesian knowledge tracing), E2 (an Elo rating model) and E3's prior-only arm.
- **empirical-Bayes pooling**: Pulling an item with few answers toward the average for its knowledge component, more strongly the fewer answers it has.
- **emulator**: A fast statistical model, fitted to a set of simulator runs, that predicts the simulator's output at settings where it has not been run and says how uncertain each prediction is.
- **entry**: A process model's record in the registry: its claim, equation, sources, rivals, null, falsification signature, conditions, tests and rung.
- **expected calibration error**: The average gap, over ten bins of predicted chance weighted by their answers, between the mean predicted chance and the share correct; zero is perfect.
- **fingerprint**: The held-out targets that move by at least three of the base's seed standard deviations when a process model is switched off, with the direction of each move.
- **firm**: An evidence grade: strong, well-measured evidence.
- **g**: The size of the difference between two designs, in standard deviations of the learners' scores (the simulator's g is a standardized mean difference without Hedges' correction).
- **hazy**: An evidence grade: weak evidence, such as poor methods, small samples or marginal p values; reported, never counted.
- **held-out target**: A target set aside from fitting; it can test the model only if no choice that shaped the model could have depended on it (rule (iv) of the inference stance; Disclosure 24 names the one that the final calibration used and those closely related to a target it fitted).
- **history matching**: Calibration that rules out the settings whose outputs are implausible given the observations and keeps every setting the evidence cannot exclude.
- **identifiable**: Two forms are not identifiable from a kind of data when, for every setting of one, some setting of the other gives data with the same distribution, so no study of that data can tell them apart.
- **implausibility**: The gap between an observation and the predicted output, divided by the combined standard deviation of the observation's uncertainty, the model's structural error and the emulator's error.
- **instructional design**: A choice about how to teach or schedule practice, such as retrieval practice or restudy, spaced or massed practice, worked examples or problem solving.
- **knowledge component**: A unit of what is learned, such as a skill or a set of facts; the simulator has 48, in six domains of eight.
- **knowledge-tracing model**: A model that estimates what a learner knows from a record of answers; in this paper, LearnerSim's estimator E3.
- **known-answer battery**: The designs with a published answer that the simulator is run on to see whether it gives the published direction and size, coded B1 to B9 in table columns.
- **layer**: The part of the learner a process model describes; this paper's way of sorting the process models, not recorded by the model.
- **log loss**: The average negative logarithm of the probability a model gave to the answer that occurred; lower is better.
- **logit**: The logarithm of the odds of a correct answer.
- **pre-registered test**: A test whose data, statistic, threshold and verdict are written down and committed before any outcome is read.
- **process model**: The model of one learning process, such as forgetting, spacing or self-concept, with its equation, sources, rivals and level of evidence; called a mechanism in the code.
- **release base** (in this version): The 1.1.0 release base with one setting corrected by the simulator's decision D0076 (Changes in version 1.2.0); its digest, which covers the switches only, is the same.
- **rung**: A process model's level of certainty on a ladder of seven, from stated to robust; each rung needs the evidence for every rung below it.
- **seed**: The number that starts the simulator's random number generator and so fixes every chance event in a run.
- **soft**: An evidence grade: evidence that is usable but less certain.
- **spent seed**: A seed whose runs have already been read during development, so a result on it cannot test the model.
- **subsystem**: A set of process models that work together to produce one kind of behavior and are tested together; the flight plan defines ten.
- **support tier**: A coarse label in each process model's entry for what its settings rest on: direct (a test on data), inferred (the literature and judgement), or not yet established.
- **T**: The drop in accuracy after a break of a day or more that a model did not predict: how much worse learners answered than the model expected on their first answers after the break; zero means no unpredicted drop.
- **target**: A finding the simulator must reproduce, published or, for 27 of the 161, computed by the program from public corpora, recorded with its source, estimand, band, evidence grades, ages and role.
- **tuned target**: A target used to set settings.
- **uncertainty analysis**: Running the simulator across the settings and rival forms that are still uncertain, to show how much a conclusion depends on them; the world ensemble is the model's uncertainty analysis.
- **U**: The set of answers not preceded by a request for a hint, on which the flights' registered comparisons are read.
- **version 1 base**: The settings and default forms that version 1 releases: the simulator as it runs when nothing is changed.
- **1.1.0 release base**: The settings and default forms that version 1.1.0 reads its tuned targets and known answers on: the version 1 base with the changes of the simulator's decisions D0063 and D0064 (Changes in version 1.1.0). Its digest is `c6e49e9e1f3fa037`.
- **world**: One setting of the inputs that a configuration of the world ensemble kept, run as a simulated world.
- **world ensemble**: The set of configurations of rival forms that history matching has not excluded, across which the design advice is judged without weights.

## Formal notes

The methods are described in plain words in the text. Their formal statements sit beside that text as expandable
blocks headed "Formally", which a printed copy shows open:

- Section 4.3, Targets and known answers: how a band is read.
- Section 4.3, Targets and known answers: the evidence grades and how they are reconciled.
- Section 4.4, Joint calibration: seeds, spent seeds and the cohort sizes.
- Section 4.4, Joint calibration: the three stages of the final calibration, the implausibility measure and the rules for adoption.
- Section 4.5, Rivals and the world ensemble: identifiability, the detection floor and separation in the simulator.
- Section 4.5, Rivals and the world ensemble: survival and the judgement of the advice in the world ensemble.
- Section 4.5, Rivals and the world ensemble: the seven checks of the ensemble's detection floor.
- Section 4.5, Rivals and the world ensemble: the relative fit score of each form.
- Section 4.6, LearnerSim's estimator of what a learner knows (E3): E3's model of an answer, its update, its discount of old evidence, its item pooling and its gap term.
- Section 4.7, Test flights: the retention statistic T.
- Section 4.10, Study cards, claims and their certainty: P4 and its tolerance.
- Section 4.11, The observability map: a tie, a separation and a bound.

The formal statements of the fingerprint rule, the simulator's *g* and its interval, the rule that sorts a rival
against the advice, and the answer subset *U* accompanied the results of version 1.1.0 (its Sections 5.2 to 5.4).

## AI use

Written by David S. Porcaro, 18 December 2026, as the standing AI-use disclosure for the program's research releases. One typographical fix by an agent: "managine" to "managing" (first paragraph).

The work behind this effort has become increasingly automated as we've continued through hundreds of studies, found, ingested and validated hundreds of published research studies, and reported on our results over multiple research releases.  The system for automated research and discovery is becoming more controlled, with validation checks at every step of the way, often learned from past mistakes. Throughout this calibration process, I've been at the helm the whole time, managing multiple agents, reviewing every line of their output, accessing articles unavailable to bots, making decisions on acceptability of criteria, or need to rerun studies, etc.

Honestly, the breadth and depth of the conversation means I can not possibly know every detail in the system, no one can. By making each decision transparent, I hope that those with deep expertise in different areas of learning, mathematics, research methods, and statistics will interrogate and improve on the findings from this research. In the meantime, I've been exploring deeply the concepts, books and articles of mathematical concepts including graphons, sheaving, category theory, topology, and other principles of relationship mapping.  I wouldn't call myself an expert on these topics by any means, but I am doing my best to try to understand the mechanisms that are being discovered, asking the AI agents to explore connections between methods, theories, and concepts, and taking my suggestions for applying seemingly disparate ideas from other fields to meet the need of learning concepts.

I think my greatest contribution, besides setting up the infrastructure for a continuously improving computational research system, is the orchestration of new areas to point the tools at, thinking through why results don't show what we expect, or imagining data sources that may support further discovery.

As with others in fields deeply disrupted by AI's inexhaustibility and breadth of view, I am always interrogating the ethics of this work, and exploring ways our field can move to new and wonderful realms of discovery.

## References

- Abel, M., Haller, V., Köck, H., Pötschke, S., Heib, D., Schabus, M., & Bäuml, K.-H. T. (2019). Sleep reduces the testing effect—But not after corrective feedback and prolonged retention interval. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 45*(2), 272–287. <https://doi.org/10.1037/xlm0000576>
- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004). An integrated theory of the mind. *Psychological Review, 111*(4), 1036–1060. <https://doi.org/10.1037/0033-295X.111.4.1036>
- Andrianakis, I., Vernon, I. R., McCreesh, N., McKinley, T. J., Oakley, J. E., Nsubuga, R. N., Goldstein, M., & White, R. G. (2015). Bayesian history matching of complex infectious disease models using emulation: A tutorial and a case study on HIV in Uganda. *PLoS Computational Biology, 11*(1), e1003968. <https://doi.org/10.1371/journal.pcbi.1003968>
- Babula, M., Bertch, W. J., Green, L. L., Hale, J. P., Mosier, G. E., Steele, M. J., & Woods, J. (2009). NASA standard for models and simulations: Credibility assessment scale. In *47th AIAA Aerospace Sciences Meeting including the New Horizons Forum and Aerospace Exposition*. American Institute of Aeronautics and Astronautics. <https://doi.org/10.2514/6.2009-1011>
- Backhaus, J., Hoeckesfeld, R., Born, J., Hohagen, F., & Junghanns, K. (2008). Immediate as well as delayed post learning sleep but not wakefulness enhances declarative memory consolidation in children. *Neurobiology of Learning and Memory, 89*(1), 76–80. <https://doi.org/10.1016/j.nlm.2007.08.010>
- Bailes, C., Caldwell, M., Wamsley, E. J., & Tucker, M. A. (2020). Does sleep protect memories against interference? A failure to replicate. *PLOS ONE, 15*(2), e0220419. <https://doi.org/10.1371/journal.pone.0220419>
- Baker, R. S. J. d., Walonoski, J., Heffernan, N., Roll, I., Corbett, A., & Koedinger, K. (2008). Why students engage in "gaming the system" behavior in interactive learning environments. *Journal of Interactive Learning Research, 19*(2), 185–224.
- Balke, A., & Pearl, J. (1997). Bounds on treatment effects from studies with imperfect compliance. *Journal of the American Statistical Association, 92*(439), 1171–1176. <https://doi.org/10.1080/01621459.1997.10474074>
- Barton, M. A., & Lord, F. M. (1981). An upper asymptote for the three-parameter logistic item-response model. *ETS Research Report Series, 1981*(1). <https://doi.org/10.1002/j.2333-8504.1981.tb01255.x>
- Bauer, P., Thorpe, A., & Brunet, G. (2015). The quiet revolution of numerical weather prediction. *Nature, 525*(7567), 47–55. <https://doi.org/10.1038/nature14956>
- Buchholz, P. (1994). Exact and ordinary lumpability in finite Markov chains. *Journal of Applied Probability, 31*(1), 59–75. <https://doi.org/10.2307/3215235>
- Bäuml, K.-H. T., Holterman, C., & Abel, M. (2014). Sleep can reduce the testing effect: It enhances recall of restudied items but can leave recall of retrieved items unaffected. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 40*(6), 1568–1581. <https://doi.org/10.1037/xlm0000025>
- Brunmair, M., & Richter, T. (2019). Similarity matters: A meta-analysis of interleaved learning and its moderators. *Psychological Bulletin, 145*(11), 1029–1052. <https://doi.org/10.1037/bul0000209>
- Carneiro, P., Lapa, A., & Finn, B. (2018). The effect of unsuccessful retrieval on children's subsequent learning. *Journal of Experimental Child Psychology, 166*, 400–420. <https://doi.org/10.1016/j.jecp.2017.09.010>
- Cepeda, N. J., Vul, E., Rohrer, D., Wixted, J. T., & Pashler, H. (2008). Spacing effects in learning: A temporal ridgeline of optimal retention. *Psychological Science, 19*(11), 1095–1102. <https://doi.org/10.1111/j.1467-9280.2008.02209.x>
- Choffin, B., Popineau, F., Bourda, Y., & Vie, J.-J. (2019). *DAS3H: Modeling student learning and forgetting for optimally scheduling distributed practice of skills* [Preprint]. arXiv. <https://doi.org/10.48550/arXiv.1905.06873>
- Choi, Y., Lee, Y., Shin, D., Cho, J., Park, S., Lee, S., Baek, J., Bae, C., Kim, B., & Heo, J. (2020). EdNet: A large-scale hierarchical dataset in education. In *Artificial Intelligence in Education* (Lecture Notes in Computer Science, pp. 69–73). Springer. <https://doi.org/10.1007/978-3-030-52240-7_13>
- Corbett, A. T., & Anderson, J. R. (1995). Knowledge tracing: Modeling the acquisition of procedural knowledge. *User Modeling and User-Adapted Interaction, 4*(4), 253–278. <https://doi.org/10.1007/BF01099821>
- Cox, D. R. (1958). Two further applications of a model for binary regression. *Biometrika, 45*(3–4), 562–565. <https://doi.org/10.1093/biomet/45.3-4.562>
- Delaney, P. F., Reder, L. M., Staszewski, J. J., & Ritter, F. E. (1998). The strategy-specific nature of improvement: The power law applies by strategy within task. *Psychological Science, 9*(1), 1–7. <https://doi.org/10.1111/1467-9280.00001>
- DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. *Controlled Clinical Trials, 7*(3), 177–188. <https://doi.org/10.1016/0197-2456(86)90046-2>
- Doignon, J.-P., & Falmagne, J.-C. (1999). *Knowledge spaces*. Springer. <https://doi.org/10.1007/978-3-642-58625-5>
- Doroudi, S., Aleven, V., & Brunskill, E. (2017). Robust evaluation matrix: Towards a more principled offline exploration of instructional policies. In *Proceedings of the Fourth (2017) ACM Conference on Learning @ Scale* (pp. 3–12). <https://doi.org/10.1145/3051457.3051463>
- Efron, B., & Morris, C. (1975). Data analysis using Stein's estimator and its generalizations. *Journal of the American Statistical Association, 70*(350), 311–319. <https://doi.org/10.1080/01621459.1975.10479864>
- Efron, B., & Tibshirani, R. J. (1994). *An introduction to the bootstrap*. Chapman and Hall/CRC. <https://doi.org/10.1201/9780429246593>
- Ellenbogen, J. M., Hulbert, J. C., Jiang, Y., & Stickgold, R. (2009). The sleeping brain's influence on verbal memory: Boosting resistance to interference. *PLoS ONE, 4*(1), e4117. <https://doi.org/10.1371/journal.pone.0004117>
- Ellenbogen, J. M., Hulbert, J. C., Stickgold, R., Dinges, D. F., & Thompson-Schill, S. L. (2006). Interfering with theories of sleep and memory: Sleep, declarative memory, and associative interference. *Current Biology, 16*(13), 1290–1294. <https://doi.org/10.1016/j.cub.2006.05.024>
- Fang, J., Huang, X., Zhang, M., Huang, F., Li, Z., & Yuan, Q. (2018). The big-fish-little-pond effect on academic self-concept: A meta-analysis. *Frontiers in Psychology, 9*, 1569. <https://doi.org/10.3389/fpsyg.2018.01569>
- Feng, M., Heffernan, N., & Koedinger, K. (2009). Addressing the assessment challenge with an online system that tutors as it assesses. *User Modeling and User-Adapted Interaction, 19*(3), 243–266. <https://doi.org/10.1007/s11257-009-9063-7>
- Gais, S., Lucas, B., & Born, J. (2006). Sleep after learning aids memory recall. *Learning & Memory, 13*(3), 259–262. <https://doi.org/10.1101/lm.132106>
- Garon-Carrier, G., Boivin, M., Guay, F., Kovas, Y., Dionne, G., Lemelin, J.-P., Séguin, J. R., Vitaro, F., & Tremblay, R. E. (2016). Intrinsic motivation and achievement in mathematics in elementary school: A longitudinal investigation of their association. *Child Development, 87*(1), 165–175. <https://doi.org/10.1111/cdev.12458>
- Gervet, T., Koedinger, K., Schneider, J., & Mitchell, T. (2020). When is deep learning the best approach to knowledge tracing? *Journal of Educational Data Mining, 12*(3), 31–54. <https://doi.org/10.5281/zenodo.4143614>
- Ghosh, A., Heffernan, N., & Lan, A. S. (2020). Context-aware attentive knowledge tracing. In *Proceedings of the 26th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining* (pp. 2330–2339). <https://doi.org/10.1145/3394486.3403282>
- Gick, M. L., & Holyoak, K. J. (1983). Schema induction and analogical transfer. *Cognitive Psychology, 15*(1), 1–38. <https://doi.org/10.1016/0010-0285(83)90002-6>
- Ginns, P. (2006). Integrating information: A meta-analysis of the spatial contiguity and temporal contiguity effects. *Learning and Instruction, 16*(6), 511–525. <https://doi.org/10.1016/j.learninstruc.2006.10.001>
- Grimm, V., Augusiak, J., Focks, A., Frank, B. M., Gabsi, F., Johnston, A. S. A., Liu, C., Martin, B. T., Meli, M., Radchuk, V., Thorbek, P., & Railsback, S. F. (2014). Towards better modelling and decision support: Documenting model development, testing, and analysis using TRACE. *Ecological Modelling, 280*, 129–139. <https://doi.org/10.1016/j.ecolmodel.2014.01.018>
- Grimm, V., Berger, U., Bastiansen, F., Eliassen, S., Ginot, V., Giske, J., Goss-Custard, J., Grand, T., Heinz, S. K., Huse, G., Huth, A., Jepsen, J. U., Jørgensen, C., Mooij, W. M., Müller, B., Pe'er, G., Piou, C., Railsback, S. F., Robbins, A. M., … DeAngelis, D. L. (2006). A standard protocol for describing individual-based and agent-based models. *Ecological Modelling, 198*(1–2), 115–126. <https://doi.org/10.1016/j.ecolmodel.2006.04.023>
- Grimm, V., Berger, U., DeAngelis, D. L., Polhill, J. G., Giske, J., & Railsback, S. F. (2010). The ODD protocol: A review and first update. *Ecological Modelling, 221*(23), 2760–2768. <https://doi.org/10.1016/j.ecolmodel.2010.08.019>
- Grimm, V., Railsback, S. F., Vincenot, C. E., Berger, U., Gallagher, C., DeAngelis, D. L., Edmonds, B., Ge, J., Giske, J., Groeneveld, J., Johnston, A. S. A., Milles, A., Nabe-Nielsen, J., Polhill, J. G., Radchuk, V., Rohwäder, M.-S., Stillman, R. A., Thiele, J. C., & Ayllón, D. (2020). The ODD protocol for describing agent-based and other simulation models: A second update to improve clarity, replication, and structural realism. *Journal of Artificial Societies and Social Simulation, 23*(2), 7. <https://doi.org/10.18564/jasss.4259>
- Grimm, V., Revilla, E., Berger, U., Jeltsch, F., Mooij, W. M., Railsback, S. F., Thulke, H.-H., Weiner, J., Wiegand, T., & DeAngelis, D. L. (2005). Pattern-oriented modeling of agent-based complex systems: Lessons from ecology. *Science, 310*(5750), 987–991. <https://doi.org/10.1126/science.1116681>
- Guo, J., Marsh, H. W., Parker, P. D., & Dicke, T. (2018). Cross-cultural generalizability of social and dimensional comparison effects on reading, math, and science self-concepts for primary school students using the combined PIRLS and TIMSS data. *Learning and Instruction, 58*, 210–219. <https://doi.org/10.1016/j.learninstruc.2018.07.007>
- Halford, G. S., Baker, R., McCredden, J. E., & Bain, J. D. (2005). How many variables can humans process? *Psychological Science, 16*(1), 70–76. <https://doi.org/10.1111/j.0956-7976.2005.00782.x>
- Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology, 143*(1), 29–36. <https://doi.org/10.1148/radiology.143.1.7063747>
- Hedges, L. V. (1981). Distribution theory for Glass's estimator of effect size and related estimators. *Journal of Educational Statistics, 6*(2), 107–128. <https://doi.org/10.3102/10769986006002107>
- Heffernan, N. T., & Heffernan, C. L. (2014). The ASSISTments ecosystem: Building a platform that brings scientists and teachers together for minimally invasive research on human learning and teaching. *International Journal of Artificial Intelligence in Education, 24*(4), 470–497. <https://doi.org/10.1007/s40593-014-0024-x>
- Heffernan, N., & Prihar, E. (2023). *EDM Cup 2023* [Data set]. OSF. <https://doi.org/10.17605/OSF.IO/YRWUH>
- Higgins, J. P. T., Thompson, S. G., & Spiegelhalter, D. J. (2009). A re-evaluation of random-effects meta-analysis. *Journal of the Royal Statistical Society Series A: Statistics in Society, 172*(1), 137–159. <https://doi.org/10.1111/j.1467-985X.2008.00552.x>
- Hoban, S., Bertorelle, G., & Gaggiotti, O. E. (2012). Computer simulations: Tools for population and evolutionary genetics. *Nature Reviews Genetics, 13*(2), 110–122. <https://doi.org/10.1038/nrg3130>
- Hourdin, F., Mauritsen, T., Gettelman, A., Golaz, J.-C., Balaji, V., Duan, Q., Folini, D., Ji, D., Klocke, D., Qian, Y., Rauser, F., Rio, C., Tomassini, L., Watanabe, M., & Williamson, D. (2017). The art and science of climate model tuning. *Bulletin of the American Meteorological Society, 98*(3), 589–602. <https://doi.org/10.1175/BAMS-D-15-00135.1>
- International Association for the Evaluation of Educational Achievement & TIMSS & PIRLS International Study Center. (2026). *TIMSS 2023 Longitudinal G5 international database* (Version 1) [Data set]. International Association for the Evaluation of Educational Achievement. <https://doi.org/10.58150/iea_timss_2023_longitudinal_g5_data_edition_1>
- Johansson, A., Savi, A. O., van der Maas, H. L. J., & Hofman, A. D. (2024). *Three strikes and who is out? Individual differences in error-induced quitting* [Preprint]. PsyArXiv. <https://doi.org/10.31234/osf.io/6tduv> Version 1, 6 June 2024; not peer reviewed. A version 2 posted on 16 January 2026 was withdrawn by the server's moderators the same day for a missing contact email; version 1 remains posted.
- Jones, H. M., & Rowland-Yeo, K. (2013). Basic concepts in physiologically based pharmacokinetic modeling in drug discovery and development. *CPT: Pharmacometrics & Systems Pharmacology, 2*(8), e63. <https://doi.org/10.1038/psp.2013.41>
- Kalyuga, S., & Sweller, J. (2004). Measuring knowledge to optimize cognitive load factors during instruction. *Journal of Educational Psychology, 96*(3), 558–568. <https://doi.org/10.1037/0022-0663.96.3.558>
- Kalyuga, S., Ayres, P., Chandler, P., & Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist, 38*(1), 23–31. <https://doi.org/10.1207/S15326985EP3801_4>
- Kalyuga, S., Chandler, P., Tuovinen, J., & Sweller, J. (2001). When problem solving is superior to studying worked examples. *Journal of Educational Psychology, 93*(3), 579–588. <https://doi.org/10.1037/0022-0663.93.3.579>
- Kai, S., Almeda, M. V., Baker, R. S., Heffernan, C., & Heffernan, N. (2018). Decision tree modeling of wheel-spinning and productive persistence in skill builders. *Journal of Educational Data Mining, 10*(1), 36–71. <https://doi.org/10.5281/zenodo.3344810>
- Käser, T., & Alexandron, G. (2024). Simulated learners in educational technology: A systematic literature review and a Turing-like test. *International Journal of Artificial Intelligence in Education, 34*(2), 545–585. <https://doi.org/10.1007/s40593-023-00337-2>
- Kennedy, M. C., & O'Hagan, A. (2001). Bayesian calibration of computer models. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 63*(3), 425–464. <https://doi.org/10.1111/1467-9868.00294>
- Khajah, M., Lindsey, R. V., & Mozer, M. C. (2016). How deep is knowledge tracing? In *Proceedings of the 9th International Conference on Educational Data Mining* (pp. 94–101). <https://www.educationaldatamining.org/EDM2016/proceedings/paper_144.pdf>
- Koedinger, K. R., Carvalho, P. F., Liu, R., & McLaughlin, E. A. (2023). An astonishing regularity in student learning rate. *Proceedings of the National Academy of Sciences, 120*(13), e2221311120. <https://doi.org/10.1073/pnas.2221311120>
- Kornell, N., Hays, M. J., & Bjork, R. A. (2009). Unsuccessful retrieval attempts enhance subsequent learning. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 35*(4), 989–998. <https://doi.org/10.1037/a0015729>
- Kuepfer, L., Niederalt, C., Wendl, T., Schlender, J.-F., Willmann, S., Lippert, J., Block, M., Eissing, T., & Teutonico, D. (2016). Applied concepts in PBPK modeling: How to build a PBPK/PD model. *CPT: Pharmacometrics & Systems Pharmacology, 5*(10), 516–531. <https://doi.org/10.1002/psp4.12134>
- Latimier, A., Peyre, H., & Ramus, F. (2021). A meta-analytic review of the benefit of spacing out retrieval practice episodes on retention. *Educational Psychology Review, 33*(3), 959–987. <https://doi.org/10.1007/s10648-020-09572-8>
- Lazarides, R., Gaspard, H., & Dicke, A.-L. (2019). Dynamics of classroom motivation: Teacher enthusiasm and the development of math interest and teacher support. *Learning and Instruction, 60*, 126–137. <https://doi.org/10.1016/j.learninstruc.2018.01.012>
- Leahy, W., & Sweller, J. (2005). Interactions among the imagination, expertise reversal, and element interactivity effects. *Journal of Experimental Psychology: Applied, 11*(4), 266–276. <https://doi.org/10.1037/1076-898X.11.4.266>
- Lempert, R. J., Groves, D. G., Popper, S. W., & Bankes, S. C. (2006). A general, analytic method for generating robust strategies and narrative scenarios. *Management Science, 52*(4), 514–528. <https://doi.org/10.1287/mnsc.1050.0472>
- Leutbecher, M., & Palmer, T. N. (2008). Ensemble forecasting. *Journal of Computational Physics, 227*(7), 3515–3539. <https://doi.org/10.1016/j.jcp.2007.02.014>
- de Lima, N. K., & Jaeger, A. (2020). The effects of prequestions versus postquestions on memory retention in children. *Journal of Applied Research in Memory and Cognition, 9*(4), 555–563. <https://doi.org/10.1016/j.jarmac.2020.08.005>
- Lindsey, R. V., Shroyer, J. D., Pashler, H., & Mozer, M. C. (2014). Improving students' long-term knowledge retention through personalized review. *Psychological Science, 25*(3), 639–647. <https://doi.org/10.1177/0956797613504302>
- Liu, Z., Liu, Q., Guo, T., Chen, J., Huang, S., Zhao, X., Tang, J., Luo, W., & Weng, J. (2023). XES3G5M: A knowledge tracing benchmark dataset with auxiliary information. In *Advances in Neural Information Processing Systems 36* (pp. 32958–32970). <https://doi.org/10.52202/075280-1429>
- Long, T., Liu, Y., Shen, J., Zhang, W., & Yu, Y. (2021). Tracing knowledge state with individual cognition and acquisition estimation. In *Proceedings of the 44th International ACM SIGIR Conference on Research and Development in Information Retrieval* (pp. 173–182). <https://doi.org/10.1145/3404835.3462827>
- Manski, C. F. (2003). *Partial identification of probability distributions*. Springer. <https://doi.org/10.1007/b97478>
- Spoto, A., Stefanutti, L., & Vidotto, G. (2013). Considerations about the identification of forward- and backward-graded knowledge structures. *Journal of Mathematical Psychology, 57*(5), 249–254. <https://doi.org/10.1016/j.jmp.2013.09.002>
- van der Maas, H. L. J., Dolan, C. V., Grasman, R. P. P. P., Wicherts, J. M., Huizenga, H. M., & Raijmakers, M. E. J. (2006). A dynamical model of general intelligence: The positive manifold of intelligence by mutualism. *Psychological Review, 113*(4), 842–861. <https://doi.org/10.1037/0033-295X.113.4.842>
- Mantel, N., & Haenszel, W. (1959). Statistical aspects of the analysis of data from retrospective studies of disease. *Journal of the National Cancer Institute, 22*(4), 719–748. <https://doi.org/10.1093/jnci/22.4.719>
- Matsuda, N., Cohen, W. W., & Koedinger, K. R. (2015). Teaching the teacher: Tutoring SimStudent leads to more effective cognitive tutor authoring. *International Journal of Artificial Intelligence in Education, 25*(1), 1–34. <https://doi.org/10.1007/s40593-014-0020-1>
- McKay, M. D., Beckman, R. J., & Conover, W. J. (1979). A comparison of three methods for selecting values of input variables in the analysis of output from a computer code. *Technometrics, 21*(2), 239–245. <https://doi.org/10.1080/00401706.1979.10489755>
- Minka, T. P. (2001). Expectation propagation for approximate Bayesian inference. In *Proceedings of the Seventeenth Conference on Uncertainty in Artificial Intelligence (UAI 2001)*. <https://doi.org/10.48550/arXiv.1301.2294>
- Molenaar, P. C. M. (2004). A manifesto on psychology as idiographic science: Bringing the person back into scientific psychology, this time forever. *Measurement: Interdisciplinary Research and Perspectives, 2*(4), 201–218. <https://doi.org/10.1207/s15366359mea0204_1>
- Muldner, K., Burleson, W., Van de Sande, B., & VanLehn, K. (2011). An analysis of students' gaming behaviors in an intelligent tutoring system: Predictors and impacts. *User Modeling and User-Adapted Interaction, 21*(1–2), 99–135. <https://doi.org/10.1007/s11257-010-9086-0>
- Mwangi, W., & Sweller, J. (1998). Learning to solve compare word problems: The effect of example format and generating self-explanations. *Cognition and Instruction, 16*(2), 173–199. <https://doi.org/10.1207/s1532690xci1602_2>
- Naeini, M. P., Cooper, G., & Hauskrecht, M. (2015). Obtaining well calibrated probabilities using Bayesian binning. *Proceedings of the AAAI Conference on Artificial Intelligence, 29*(1). <https://doi.org/10.1609/aaai.v29i1.9602>
- Nagatani, K., Zhang, Q., Sato, M., Chen, Y.-Y., Chen, F., & Ohkuma, T. (2019). Augmenting knowledge tracing by considering forgetting behavior. In *The World Wide Web Conference* (pp. 3101–3107). <https://doi.org/10.1145/3308558.3313565>
- NWEA. (2026). *MAP Growth technical report for 2024–2025*. HMH Education Company. <https://www.nwea.org/uploads/MAP-Growth-Technical-Report-2025.pdf>
- Pavlik, P. I., & Anderson, J. R. (2005). Practice and forgetting effects on vocabulary memory: An activation-based model of the spacing effect. *Cognitive Science, 29*(4), 559–586. <https://doi.org/10.1207/s15516709cog0000_14>
- Pavlik, P. I., Cen, H., & Koedinger, K. R. (2009). Performance factors analysis: A new alternative to knowledge tracing. In *Artificial Intelligence in Education* (Frontiers in Artificial Intelligence and Applications, pp. 531–538). IOS Press. <https://doi.org/10.3233/978-1-60750-028-5-531>
- Payne, J. D., Tucker, M. A., Ellenbogen, J. M., Wamsley, E. J., Walker, M. P., Schacter, D. L., & Stickgold, R. (2012). Memory for semantically related and unrelated declarative information: The benefit of sleep, the cost of wake. *PLoS ONE, 7*(3), e33079. <https://doi.org/10.1371/journal.pone.0033079>
- Pelánek, R. (2016). Applications of the Elo rating system in adaptive educational systems. *Computers & Education, 98*, 169–179. <https://doi.org/10.1016/j.compedu.2016.03.017>
- Pelánek, R. (2017). Bayesian knowledge tracing, logistic models, and beyond: An overview of learner modeling techniques. *User Modeling and User-Adapted Interaction, 27*(3–5), 313–350. <https://doi.org/10.1007/s11257-017-9193-2>
- Piech, C., Bassen, J., Huang, J., Ganguli, S., Sahami, M., Guibas, L., & Sohl-Dickstein, J. (2015). Deep knowledge tracing. In *Advances in Neural Information Processing Systems 28* (pp. 505–513). <https://papers.neurips.cc/paper/2015/hash/bac9162b47c56fc8a4d2a519803d51b3-Abstract.html>
- Pöhlchen, D., Pawlizki, A., Gais, S., & Schönauer, M. (2021). Evidence against a large effect of sleep in protecting verbal memories from interference. *Journal of Sleep Research, 30*(2), e13042. <https://doi.org/10.1111/jsr.13042>
- Porcaro, D. S. (2026). *Published knowledge-tracing models under one protocol on three tutor corpora* (Version 1.0.1) [Research release]. Learning Design Alliance. <https://doi.org/10.5281/zenodo.24484160>
- Putwain, D. W., Nicholson, L. J., Pekrun, R., Becker, S., & Symes, W. (2019). Expectancy of success, attainment value, engagement, and achievement: A moderated mediation analysis. *Learning and Instruction, 60*, 117–125. <https://doi.org/10.1016/j.learninstruc.2018.11.005>
- Pukelsheim, F. (1994). The three sigma rule. *The American Statistician, 48*(2), 88–91. <https://doi.org/10.1080/00031305.1994.10476030>
- Pyc, M. A., & Rawson, K. A. (2009). Testing the retrieval effort hypothesis: Does greater difficulty correctly recalling information lead to higher levels of memory? *Journal of Memory and Language, 60*(4), 437–447. <https://doi.org/10.1016/j.jml.2009.01.004>
- Qiu, Y., Qi, Y., Lu, H., Pardos, Z. A., & Heffernan, N. T. (2011). Does time matter? Modeling the effect of time with Bayesian knowledge tracing. In *Proceedings of the 4th International Conference on Educational Data Mining* (pp. 139–148). <http://educationaldatamining.org/EDM2011/wp-content/uploads/proc/edm2011_paper5_full_Qiu.pdf>
- Richland, L. E., Kornell, N., & Kao, L. S. (2009). The pretesting effect: Do unsuccessful retrieval attempts enhance learning? *Journal of Experimental Psychology: Applied, 15*(3), 243–257. <https://doi.org/10.1037/a0016496>
- Rickard, T. C. (1997). Bending the power law: A CMPL theory of strategy shifts and the automatization of cognitive skills. *Journal of Experimental Psychology: General, 126*(3), 288–311. <https://doi.org/10.1037/0096-3445.126.3.288>
- Roediger, H. L., III, & Karpicke, J. D. (2006). Test-enhanced learning: Taking memory tests improves long-term retention. *Psychological Science, 17*(3), 249–255. <https://doi.org/10.1111/j.1467-9280.2006.01693.x>
- Rohrer, D., & Taylor, K. (2007). The shuffling of mathematics problems improves learning. *Instructional Science, 35*(6), 481–498. <https://doi.org/10.1007/s11251-007-9015-8>
- Rowland, C. A. (2014). The effect of testing versus restudy on retention: A meta-analytic review of the testing effect. *Psychological Bulletin, 140*(6), 1432–1463. <https://doi.org/10.1037/a0037559>
- Ruiz-Primo, M. A., Baxter, G. P., & Shavelson, R. J. (1993). On the stability of performance assessments. *Journal of Educational Measurement, 30*(1), 41–53. <https://doi.org/10.1111/j.1745-3984.1993.tb00421.x>
- Sacks, J., Welch, W. J., Mitchell, T. J., & Wynn, H. P. (1989). Design and analysis of computer experiments. *Statistical Science, 4*(4), 409–423. <https://doi.org/10.1214/ss/1177012413>
- Saltelli, A., Ratto, M., Andres, T., Campolongo, F., Cariboni, J., Gatelli, D., Saisana, M., & Tarantola, S. (2008). *Global sensitivity analysis: The primer*. Wiley. <https://doi.org/10.1002/9780470725184>
- Sargent, R. G. (1992). Validation and verification of simulation models. In *Proceedings of the 24th Conference on Winter Simulation* (pp. 104–114). <https://doi.org/10.1145/167293.167311>
- Scherrer, V., & Preckel, F. (2019). Development of motivational variables and self-esteem during the school career: A meta-analysis of longitudinal studies. *Review of Educational Research, 89*(2), 211–258. <https://doi.org/10.3102/0034654318819127>
- Schwinger, M., Trautner, M., Pütz, N., Fabianek, S., Lemmer, G., Lauermann, F., & Wirthwein, L. (2022). Why do students use strategies that hurt their chances of academic success? A meta-analysis of antecedents of academic self-handicapping. *Journal of Educational Psychology, 114*(3), 576–596. <https://doi.org/10.1037/edu0000706>
- Semb, G. B., & Ellis, J. A. (1994). Knowledge taught in school: What is remembered? *Review of Educational Research, 64*(2), 253–286. <https://doi.org/10.3102/00346543064002253>
- Settles, B., & Meeder, B. (2016). A trainable spaced repetition model for language learning. In *Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)* (pp. 1848–1858). <https://doi.org/10.18653/v1/P16-1174>
- Shavelson, R. J., Baxter, G. P., & Gao, X. (1993). Sampling variability of performance assessments. *Journal of Educational Measurement, 30*(3), 215–232. <https://doi.org/10.1111/j.1745-3984.1993.tb00424.x>
- Shavelson, R. J., Gao, X., & Baxter, G. P. (1993). *Sampling variability of performance assessments* (CSE Technical Report 361). National Center for Research on Evaluation, Standards, and Student Testing (CRESST), University of California, Los Angeles. <https://doi.org/10.1037/e670072011-001>
- Shavelson, R. J., Ruiz-Primo, M. A., & Wiley, E. W. (1999). Note on sources of sampling variability in science performance assessments. *Journal of Educational Measurement, 36*(1), 61–71. <https://doi.org/10.1111/j.1745-3984.1999.tb00546.x>
- Shen, S., Liu, Q., Chen, E., Huang, Z., Huang, W., Yin, Y., Su, Y., & Wang, S. (2021). Learning process-consistent knowledge tracing. In *Proceedings of the 27th ACM SIGKDD Conference on Knowledge Discovery & Data Mining* (pp. 1452–1460). <https://doi.org/10.1145/3447548.3467237>
- Siegler, R. S., & Stern, E. (1998). Conscious and unconscious strategy discoveries: A microgenetic analysis. *Journal of Experimental Psychology: General, 127*(4), 377–397. <https://doi.org/10.1037/0096-3445.127.4.377>
- Simonsmeier, B. A., Flaig, M., Deiglmayr, A., Schalk, L., & Schneider, M. (2022). Domain-specific prior knowledge and learning: A meta-analysis. *Educational Psychologist, 57*(1), 31–54. <https://doi.org/10.1080/00461520.2021.1939700>
- Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works: Evidence for productive failure. *Review of Educational Research, 91*(5), 761–798. <https://doi.org/10.3102/00346543211019105>
- St. Hilaire, K. J., Chan, J. C. K., & Ahn, D. (2024). Guessing as a learning intervention: A meta-analytic review of the prequestion effect. *Psychonomic Bulletin & Review, 31*(2), 411–441. <https://doi.org/10.3758/s13423-023-02353-8>
- Stamper, J., Niculescu-Mizil, A., Ritter, S., Gordon, G. J., & Koedinger, K. R. (2010). *Algebra I 2006-2007, Bridge to Algebra 2006-2007 and Bridge to Algebra 2008-2009* [Challenge data sets]. KDD Cup 2010 Educational Data Mining Challenge. <https://pslcdatashop.web.cmu.edu/KDDCup/>
- Sun, R. (2009). Motivational representations within a computational cognitive architecture. *Cognitive Computation, 1*(1), 91–103. <https://doi.org/10.1007/s12559-009-9005-z>
- Taylor, K., & Rohrer, D. (2010). The effects of interleaved practice. *Applied Cognitive Psychology, 24*(6), 837–848. <https://doi.org/10.1002/acp.1598>
- Tetzlaff, L., Simonsmeier, B. A., Peters, T., & Brod, G. (2025). A cornerstone of adaptivity: A meta-analysis of the expertise reversal effect. *Learning and Instruction, 98*, 102142. <https://doi.org/10.1016/j.learninstruc.2025.102142>
- VanLehn, K., Ohlsson, S., & Nason, R. (1994). Applications of simulated students: An exploration. *Journal of Artificial Intelligence in Education, 5*(2), 135–175.
- Vernon, I., Goldstein, M., & Bower, R. G. (2010). Galaxy formation: A Bayesian uncertainty analysis. *Bayesian Analysis, 5*(4), 619–669. <https://doi.org/10.1214/10-BA524>
- Vogelsberger, M., Marinacci, F., Torrey, P., & Puchwein, E. (2020). Cosmological simulations of galaxy formation. *Nature Reviews Physics, 2*(1), 42–66. <https://doi.org/10.1038/s42254-019-0127-2>
- Wang, C., Ma, W., Zhang, M., Lv, C., Wan, F., Lin, H., Tang, T., Liu, Y., & Ma, S. (2021). Temporal cross-effects in knowledge tracing. In *Proceedings of the 14th ACM International Conference on Web Search and Data Mining* (pp. 517–525). <https://doi.org/10.1145/3437963.3441802>
- Wang, Z., Lamb, A., Saveliev, E., Cameron, P., Zaykov, Y., Hernández-Lobato, J. M., Turner, R. E., Baraniuk, R. G., Barton, C., Peyton Jones, S., Woodhead, S., & Zhang, C. (2020). *Instructions and guide for diagnostic questions: The NeurIPS 2020 Education Challenge*. arXiv. <https://doi.org/10.48550/arXiv.2007.12061>
- Wilhelm, I., Diekelmann, S., & Born, J. (2008). Sleep in children improves memory performance on declarative but not procedural tasks. *Learning & Memory, 15*(5), 373–377. <https://doi.org/10.1101/lm.803708>
- Wood, H., & Wood, D. (1999). Help seeking, learning and contingent tutoring. *Computers & Education, 33*(2–3), 153–169. <https://doi.org/10.1016/S0360-1315(99)00030-5>
- Wu, H., Guo, Y., Yang, Y., Zhao, L., & Guo, C. (2021). A meta-analysis of the longitudinal relationship between academic self-concept and academic achievement. *Educational Psychology Review, 33*(4), 1749–1778. <https://doi.org/10.1007/s10648-021-09600-1>
- Yonelinas, A. P. (2002). The nature of recollection and familiarity: A review of 30 years of research. *Journal of Memory and Language, 46*(3), 441–517. <https://doi.org/10.1006/jmla.2002.2864>
- Van Yperen, N. W., Blaga, M., & Postmes, T. (2014). A meta-analysis of self-reported achievement goals and nonself-report performance across three achievement domains (work, sports, and education). *PLoS ONE, 9*(4), e93594. <https://doi.org/10.1371/journal.pone.0093594>

## Appendix A. The process-model entries

This appendix gives the entry of each process model in full, as the process-model registry holds it (Section 4.2). Each
process model has one table. The table gives the process model's claim, which is what the process model is meant to produce. It
gives the process model's equation and the lines of the simulator's code that implement the equation, and the settings the
process model uses, with each setting's value and the kind of source its value comes from. It lists the sources for each
term of the equation and how fully each source was read: the full text, the abstract only, another work's account of
it, or none. It lists the process model's rival explanations, each with the prediction that would tell the rival apart from
the process model, and the process model's null model. It gives the falsification signature, which is the result, stated in
advance, that would show the process model is wrong. It gives the conditions under which the process model's evidence holds and
the tests that have been run on it, and it ends with the process model's rung and the evidence recorded for each rung.

The tables are generated from the registry by a script, and they hold only what the registry holds. Where the registry
has no value for a field, the table says "not recorded"; the appendix adds nothing to an entry and leaves nothing out.
The line numbers written inside an equation are those of the version of the code against which the equation was
written. The code lines in the row headed "Code" are those of the released simulator, found by matching recorded
statements in the code rather than by line number, so a table points to the right code even after lines elsewhere in
the file have moved, and the script fails when a recorded statement can no longer be found.

The appendix covers 31 entries: the 29 process models of Table 2 of version 1.1.0 and two switches added for version 1 and left off by
default, the carry-over of past learning conditions and missed school days (disclosures 47 and 48 of the simulator's
record of disclosures, in the code package). The entries are not equally complete, and the gaps are part of what the
appendix reports. Of the 31 entries, 17 state a falsification signature for the process model as a whole. The other 14
name, for each rival, the prediction that would separate the rival from the process model, but state no single result that
would show the process model wrong. Twelve entries list the tests run on the process model; for the other 19, the only tests
recorded are those given as the evidence for a rung. Five entries have no code lines in the table: the knowledge-tracing
model (E3), the recognition of a familiar option and the elimination of options on a multiple-choice item, whose
code lies outside `world.py`, the only file for which code statements are recorded so far, and the two switches, whose
statements are not yet recorded.

The tables are in the code package at `code/studies/simulation/learnersim-v1/model/out/release/component-appendix.md`.
The entry for telling similar procedures apart gives the form of version 1.0.0. This version's base uses a later form
(`IL_D1` in `world.py`), in which a learner improves at it only when a choice follows a different component on the
same day, with the constants `D1_SIM_MAX` and `D1_G` in `constants.yaml`.

