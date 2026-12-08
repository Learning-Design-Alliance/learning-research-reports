---
status: published 2026-12-08
release: learning-model-2026 v1.1.0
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
untested. Calibrated together on version 1's base and read again on the release base of LearnerSim 1.1.0, its 29
process models reproduce 27 of the 28
scored findings they were tuned to, each within the range the target registry records, which for a finding drawn from
a pooled estimate is the range in which one more study like those behind it would fall; the one outside is the
big-fish-little-pond ratio. They reproduce the direction of six of the eight scored designs with a published answer.
Spacing at equal dose shows no detectable effect, productive failure turns into a small benefit, and interleaving helps
far less than published. The shape of forgetting over long gaps is not yet right. A simulated seven-week course keeps
0.38 of its taught gain after 180 days and 0.21 after 365, below the ranges of 0.49 to 0.81 and 0.42 to 0.70 that
studies of course retention give; yet on a skill already in review, accuracy after a gap of 60 days or more falls by
0.051 in the simulator, read on spent seeds, against 0.109 in a tutor's logs, outside that tuned target's band of 0.072
to 0.17. The count of 28 leaves out four tuned targets added after the calibration ran, which its readout does not
compute; two of them are known to lie outside their bands, that one and interleaving's advantage on the first test, as
read on version 1's base. These
are known limitations of this version, stated with their sizes. On
version 1's base, no rival form of a process model reversed a design recommendation. The process model that estimates what a learner
knows failed its first test and was fixed. On held-out tutor logs it was the only one of 12 models whose retention was
read that did not detectably overestimate learners after a break of a day or more: the drop in accuracy it did not
predict, *T*, was +0.003 [−0.003, +0.008], against −0.063 [−0.068, −0.058] for Best-LR, a logistic model. On logs from a tutor not used to develop it (EDM Cup 2023), it
ranked fourth of eight models at predicting next answers (mean AUC), above Best-LR (single, unpaired fits). These
results are for the form tested. Version 1 has since changed how it weighs older evidence; in that form it ranked
fourth on EDM Cup 2023 too, with a higher mean AUC (0.8344, against 0.8320 for the form tested). Building such a model is a long undertaking. We release version 1 with its code, the evidence and
rival explanations recorded for each process model, and its backlog of known gaps, so that others can help refine and test
its parts.

## Changes in version 1.1.0

Version 1.1.0 is a new version of version 1.0.0 of this release (<https://doi.org/10.5281/zenodo.24693808>). It reads
the simulator's 1.1.0 release base, which differs from version 1's, and it corrects version 1.0.0. The changes follow.

**The release base changed.** The settings of the simulated world that every result is read on, the release base,
changed in two steps, each recorded with its evidence as a decision in the LearnerSim repository at the commit the
release file pins (decisions D0063 and D0064). In the first, the two forms of interleaving that version 1 left off
were switched on (the choice of a strategy separated from its execution, with discrimination learned from seeing kinds
of problems side by side; and sequential attention); a defect in which the short-lived (labile) part of a memory
decayed twice was fixed; and the form of forgetting changed from version 1's to one in which each success multiplies
a component's stability, starting from a stability of about a month. In the second, the response to a tutored practice
item gained a constant for how easy a tutor pitches its items, and the gains from a lesson and from practice were
fitted again with it, so that simulated learners now answer tutored practice correctly 0.79 of the time, inside the
range of 0.74 to 0.87 that three tutor corpora give, where the base before this step gave 0.50 (D0064). The base's
digest, a checksum of its settings, is `c6e49e9e1f3fa037`; version 1's was `edaf43761f67e507`.

**What was read again on the new base, and what was not.** The final calibration's readouts of the tuned targets and
of the known-answer battery were run again on the 1.1.0 base, on the same spent seeds and with the same rules
(Tables 3, 3b, 3c and 3d). Everything else that rests on simulator runs was read on version 1's base and is reported
as it was, labelled so: the held-out read and the fingerprints (Table 3a), the design advice and the world ensemble
(Section 5.3, Tables 4 and 5), and the counts of settings in Section 5.1. The rungs in Table 2 are those of version 1;
since then a hand-computable check has moved spacing and familiarity-recognition from the specified rung (C1) to the
verified rung (C2), and effort-state and response-and-within-task-learning have reached the stated rung (C0). The
knowledge-tracing results of Section 5.4 read answer logs, not the simulated world, and are unchanged; the LearnerSim
repository at the pinned commit also holds a learner level and a day effect for that model's filter, as an option off
by default that no result here uses.

**Known limitations of the new base are stated, with their sizes.** Four defects of the 1.1.0 base were found after
it was fixed and are shipped and stated rather than repaired in this version (Section 7.2); the two failures of the
known-answer battery are counted as one defect. The first defect: the simulator loses a course's taught gain too fast
over gaps of six months or more. The second, in the other direction: on a skill already in review it loses too little
over a gap of 60 days or more. Accuracy falls by 0.051 on spent seeds against 0.109 in a tutor's logs, so that tuned
target (LearnerSim decision D0072) lies outside its band of 0.072 to 0.17; it is not in the count of 28 scored tuned
targets, because the calibration's readout does not compute it. The third: two designs of the known-answer battery
fail, spacing at equal dose showing no detectable effect and productive failure turning from a cost into a small
benefit (version 1's base passed both). The fourth: the 1.1.0 base falls more steeply from a one-day to a seven-day or
fourteen-day gap than four tutor corpora do. A candidate repair of the first and third defects is under test, as a
switch in the simulator that is off by default; no result of this version uses it (Section 7.2).

**The tuned findings are scored on the new base against the revised target registry.** Reviews of the sources behind
the bands revised the bands, roles and age matches of several targets between version 1.0.0 (LearnerSim commit 0119d08)
and this version (commit 650ff54), and targets were added. The registry now holds 161 targets: 42 tuned, 45 held out
and 74 diagnostic (Section 4.3). Of the 28 tuned findings the calibration's rule scores on the 1.1.0 base, 27 lie
inside the bands the registry records; the big-fish-little-pond ratio lies outside (Tables 3b and 3c). Version 1.0.0
printed 22 of 27 for version 1's base against the bands it read. Two kinds of change moved the count, and they are
reported apart: on one registry, before its bands were made prediction intervals (commit e136119), version 1's readings
give 20 of 27 and the 1.1.0 base's readings 22 of 28, and on those readings the prediction-interval bands of the
pinned registry give 27 (Section 5.2).

**The tuned findings are read against prediction intervals.** Where a tuned target's band comes from a pooled
estimate, its confidence interval describes the mean over the pooled studies, while the simulated cohort is one more
study like them. A recount registered before it was run, though after the readings and bands it reads had been seen,
read each such band as a prediction interval, which adds the variance between studies (Table 3d). On the 1.1.0 base's
readings and the registry before its revision to prediction intervals, it moves 22 of 28 to 26, and to 27 when each
band resting on one study also takes the variance between studies set in advance for its kind of statistic, as rule
(i) of the release's inference stance requires. A review of the bands by a reader who had seen no simulated value then
re-derived those bands in the registry itself as prediction intervals (LearnerSim decision D0067), which is why the
registered count of this version is 27. Drafts of this version printed the recount's readings of version 1's base.

**The known-answer battery is read on the new base.** On the 1.1.0 base spacing at equal dose reads g = +0.026
[−0.005, +0.058], against +0.040 on version 1's base, and productive failure reads g = +0.055 [+0.027, +0.082], against
−0.066; the first no longer shows its expected direction and the second has the wrong sign (Table 3). The testing
effect reads +0.871, above its published band of 0.25 to 0.80; the battery scores it on direction only.

**Held-out readings are no longer printed.** Version 1.0.0 printed readings and bands of some held-out targets, and of
one target held outside the fit whose value is sealed. In Section 4.4, the formal statement of the final calibration
printed the center, standard deviation and interval of the correlation between prior knowledge and gain that stage J
fitted to, and the band of the fall-to-spring correlation on the reliability-matched scale that adoption rule 3 read.
Its outcome printed the reading of that fall-to-spring correlation at the calibrated point; the reading at the point of
the share of the gain from coupling that one general factor accounts for (the target held outside the fit), with its
band; the implausibility of the prior-knowledge correlation at the base and at the point; and the sums of squared
implausibilities and the largest implausibility, which include it. In Section 5.2 it printed the direct reading of the
prior-knowledge correlation against its interval, and how far the held-out targets outside their bands lay from them.
In Section 7.1 it printed the band of the fall-to-spring correlation on the observed scale. In the disclosures it
printed readings on the version 1 base or on earlier bases of the two statistics of the expertise reversal, the
correlation between prior knowledge and the gain from a lesson, the correlation between performance-avoidance goals
and skipping work, and the correlation between performance-approach goals and hint harvesting, with the bands of some
held-out targets and the shift that one ablation arm made in one held-out target. Its code package also shipped the values and bands of held-out targets kept for later
registered tests. Those readings remain public through version 1.0.0 and the LearnerSim repository. This version
prints, for each held-out target, only whether it lies inside its band (Section 5.2 and Table 3a), and its code
package ships the files that hold those values as redacted copies (Section 9). A later registered test on one of these
targets counts only for the choices that the readings published with version 1.0.0 could not have influenced (rule
(iv) of the release's inference stance; Section 7.4).

**Two uses of held-out targets by the final calibration are disclosed.** Version 1.0.0 said that no fitting choice in
version 1 used a held-out target. The final calibration of Section 4.4 fitted one setting to the correlation between
prior knowledge and the gain from a lesson, and its rules for adoption read that correlation and the correlation of
fall and spring scores, both held-out targets. Neither use changed a setting, because the base was kept, but the
decision to keep it could have depended on both, so their held-out verdicts are not independent tests of the version 1
base (Section 5.2, Disclosure 24).

**One held-out target became a tuned target.** Interleaving's advantage on the first test (`IL1_d1`) is the same
quantity, from the same figure of Taylor and Rohrer (2010), as the known answer B5, whose published size, band and
simulated reading version 1.0.0 printed in Tables 2 and 3. A held-out target whose source value and reading are printed
beside it cannot test the model, and the registry now records it as a tuned target (LearnerSim decision D0069), which
the calibration's readout does not compute (Section 4.3). It lay outside its band on version 1's base, and it was moved
by no process model. The held-out counts of Section 5.2 fall by one each where it was counted: 45 held-out targets, 37
with a band, 12 outside it, 41 with a detection floor, 13 moved by no process model. No other held-out verdict changes.

**Wording that overstated what an interval or a score means was corrected.** Version 1.0.0 in places called a
confidence interval a statement about one study, a share defined relative to a design a probability, and a relative
fit score the probability that a form is true. Those passages now follow the release's inference stance
(`INFERENCE-STANCE.md`, beside the release file), which this version ships.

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
the code and records needed to check and extend all of these. A specification of this kind is useful whether or not
the model is right, because it shows which parts of learning theory can be stated precisely enough to simulate, which
settings rest on measurement and which on judgement, and which published findings the combined account cannot yet
reproduce. Later versions supersede it as evidence arrives.

Section 2 reviews the literature behind each research question, and Section 3 states the questions. Section 4
describes the simulator, how each process model is recorded, the calibration, the tests of rival forms and the tests on
held-out data. Section 5 reports the results, one subsection per question. Section 6 discusses them, Section 7 sets out
the threats to validity, Section 8 concludes, and Section 9 lists what the release ships and how each result can be
reproduced. Appendix A gives the full entry of every process model. Formal statements of the methods sit beside the
plain text as expandable blocks headed "Formally", and the section Formal notes lists them.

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

## 3. Research questions

- **RQ1.** What does each process model of LearnerSim claim, what evidence does it rest on, and how certain is it?
- **RQ2.** When the process models are calibrated together, which published findings does the model reproduce within
  their bands, and which does it miss?
- **RQ3.** Which rival forms of the process models have been tested, and does the design advice the model gives hold
  across every configuration the evidence has not excluded?
- **RQ4.** Does LearnerSim's knowledge-tracing model predict held-out learners' next answers, and their accuracy
  after a break, as well as established models do?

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
that range, and the evidence behind version 1 does not all come from it. Of the 161 published findings the simulator is
tested against (Section 4.3), only 33 come from studies whose learners match the simulated ages; 45 match in part, 47
do not, and 36 do not record the ages. The test flights of the knowledge-tracing model (Section 4.7) used Cognitive
Tutor logs from algebra courses, Bridge to Algebra and Algebra I, which in the United States usually follow the primary
years, although the files do not record the learners' grades. Of the other corpora (Table 1), only the TIMSS 2023
Longitudinal study is of learners in the simulated range (Grades 4 and 5); the ASSISTments 2012-13 logs come from
middle-school learners (Grades 6 to 8); and XES3G5M comes from a Chinese primary mathematics platform whose files do not
record grades (Section 7.3).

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
for the learner's state that day. Table 2 (Section 5.1) gives each process model's layer and subsystem.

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
(Section 5.1). The 29 process models are not every process by which people learn. They are the processes version 1 could
state with an equation and sources, and further process models will be added, each with an entry of this form, as further
processes are identified, defined, measured and validated.

A process model's certainty is recorded as a **rung** on a ladder of seven, and each rung requires the evidence for every
rung below it. The registry's checker refuses a rung for which no evidence is recorded, for that rung or any rung below
it, as a path to a result or a decision record. It does not check an entry's fields against the definition of the rung,
and not every entry holds all of the fields yet: 14 of the 31 entries give, in place of a falsification signature for
the process model as a whole, the prediction that would separate each rival from the process model (Section 5.1, Appendix A).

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
dataset (Disclosures 2 and 15). A fitted setting was calibrated to published findings by a recorded fit. A judgement
setting was chosen by the modelers. A structural setting fixes the model's form or units, such as a count of knowledge
components, a switch or a code, rather than a quantity a study could measure. The classification covers module
constants, literals inside functions and numeric function defaults
(`code/studies/simulation/learnersim-v1/model/constants.yaml`, validated by `constants_registry.py`).

### 4.3 Targets and known answers

The model is tested against **targets**: published findings it must reproduce, each recorded with its source, the
estimand the study measured, how the simulator statistic maps onto it, an evidence grade for each clause of its band,
the ages it applies to, and a **role** set before any fit. A tuned target has been used to set settings; a held-out
target is set aside from fitting, and it can test the model only if no choice that shaped the model could have
depended on it (two were used by the final calibration; Disclosure 24); a diagnostic target is reported without a verdict
(`model/targets.yaml` and two companion files in the LearnerSim repository, validated by `target_registry.py`; the
code package holds them as of version 1.0.0 of this release, under `code/studies/simulation/learnersim-v1/`). Each target has a key
in the registry, such as `IL1_d1` for interleaving's advantage on the first test of Taylor and Rohrer (2010); this
paper names targets in words and gives a key only in a table column.

A target's band is the range of values within which the simulator's reading counts as reproducing the finding. Its
edges come from the published source, usually the reported estimate's confidence interval, sometimes restated for
the simulated ages or widened where the source is weak, and they are set from the source before the simulator's value
for the target is read. A band can be one-sided when the source establishes only a direction. Where the source pools
many studies, its confidence interval is about the pooled mean, not about what one more study would find. The simulator
runs one cohort under one design, as one more study would, so the band for a study like these is the wider prediction
interval, which adds the variance between studies (Higgins, Thompson & Spiegelhalter, 2009; rule (i) of the release's
inference stance, `INFERENCE-STANCE.md`, beside the release file). Of the 28 tuned targets the calibration's rule
scores on the 1.1.0 base, 7 have bands drawn from a pooled estimate in this way in the registry before LearnerSim
decision D0067 (commit e136119); in the registry this version reads (commit 650ff54), D0067 has made those bands
prediction intervals. The calibration used the bands as registered, and Section 5.2 also reads the 28 against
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

The registry this version reads, at commit 650ff54 of the LearnerSim repository, holds 161 targets: 42 tuned, 45 held
out and 74 diagnostic. It revises the registry of version 1.0.0 of this release (153 targets: 37 tuned, 46 held out and
70 diagnostic): bands, roles and age matches changed on several targets after reviews of their sources, several bands
drawn from pooled estimates became prediction intervals, and targets were added (Changes in version 1.1.0). One of
version 1.0.0's held-out targets, interleaving's advantage on the first test (`IL1_d1`), is now a tuned target: it
measures the same quantity from the same figure as the known answer B5 (Table 3), whose source value and simulated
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
the formal block after this paragraph states each stage, its rules and its outcome in full. The first stage re-solved the base rate of skipping
assigned work for the form of skipping adopted with it, so that the share of assigned work skipped stayed at the level
the model had been calibrated at, because no source reports that share for learners of these ages. The second stage
calibrated six settings left free (among them the correlation between a learner's starting level and the limit their
knowledge can reach, and one scale on every link from motivation to behavior) by history matching (Section 2.3): the
simulator was run at 64 settings spread over the six, an emulator was fitted to its output for each target, the
settings at which any target with a trustworthy emulator was implausible were ruled out, and the best of the remaining
settings was chosen. The correlation between prior knowledge and gain reported by Simonsmeier et al. (2022) entered
beside the tuned targets, for the setting fitted to it. It is a held-out target, and Disclosure 24 states what its use
here could and did steer. In the third stage the best setting found was checked by
running the full simulator at it, and it was to be adopted only if it improved the fit to the targets as a whole
without pushing any finding out of its range.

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
prior-knowledge correlation and rule 3 the correlation of fall and spring scores, both held-out targets, and rule 4 read
every target with a band that the patterns readout computes and that lay inside its band at the base, held-out targets
among them; Disclosure 24 states what each could and did steer. The point also moved the correlation between mathematics and verbal attainment from 0.214 to 0.431, out of
its band of 0.15 to 0.35, and turned the spacing known answer from a pass to a fail (g from 0.040 to 0.024). A
constrained refit, which searched only settings whose emulated values kept the general-factor share and the
mathematics-verbal correlation inside their bands and the spacing known answer passing, was registered after these
readings and is therefore post hoc; it failed its own confirmation, and the base stands (Disclosure 42).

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
  at one time cannot separate them; the coupling process model's entry keeps the common cause as a rival, and Table 2
  records that no statistic on spent data separates the two.
- **On public data.** A rival can be tested by a pre-registered test on a public corpus: a test whose data, statistic,
  threshold and verdict are written down before any outcome is read. Before such a test is read, its detection floor
  is checked: a known effect is planted in synthetic data shaped like the real data, and the test must find the
  planted effect and find nothing where nothing was planted. A test whose floor fails is reported as not read, not as
  a null. The same check is made before any result on simulated data is read. Flight 2 tested this way the explanations that compete with forgetting for the drop in accuracy after a break
  (Section 5.4).
- **In the simulator.** A rival that is built as a switch can be run against the same targets as the process model. A
  target separates the rival from the process model when it moves, under the rival, by more than its own uncertainty and by
  more than three standard errors of the paired difference; the target then counts for whichever form lies nearer its
  published value. For example, under the rival in which all learners share one learning rate, the loss of knowledge
  over the summer moves by 1.56 of its own standard deviations, away from its published value, so that target separates
  the rival and counts against it (Section 5.3; the simulator's disclosure 36,
  `code/studies/simulation/learnersim-v1/model/out/release/disclosures-draft.md`).

<details class="formal"><summary>Formally: identifiability, the detection floor and separation in the simulator</summary>

**Identifiability.** Let a process model *M*<sub>1</sub> with settings *θ* in Θ<sub>1</sub> and a rival
*M*<sub>2</sub> with settings *φ* in Φ<sub>2</sub> each give a probability distribution over the data a study of some
kind would collect, *P*<sub>θ</sub><sup>(1)</sup> and *P*<sub>φ</sub><sup>(2)</sup>. The two cannot be told apart by
such data when the sets of distributions they can produce are equal:
{*P*<sub>θ</sub><sup>(1)</sup> : *θ* ∈ Θ<sub>1</sub>} = {*P*<sub>φ</sub><sup>(2)</sup> : *φ* ∈ Φ<sub>2</sub>}.
Then for every setting of one there is a setting of the other that produces the same data distribution, and no amount
of that kind of data can separate them; only another kind of data can. The entries record such arguments in words, as
the coupling entry does for coupling and a common cause (Section 4.5); version 1 has no computed proof of
identifiability or its absence.

**The detection floor.** Before a test is read on real or simulated data: (1) synthetic data are built with the
structure of the data the test will read (the same learners, items, gaps and sizes); (2) a known effect of a stated
size is planted in them, and a copy with nothing planted is kept as a control; (3) the test is run exactly as
registered; (4) the floor passes when the test finds the planted effect by its registered criterion and finds nothing
in the control. If it fails, the real result is reported as not read. Two examples from version 1: in the held-out
read, a planted shift of four base standard deviations was detected and nothing was detected where nothing was planted
(Section 5.2); the chunking test's registered interval covered a planted value in only 179 to 188 of 200 synthetic
replicates per world, short of 95%, so the test was not read (Disclosure 32).

**Separation in the simulator.** For target *k*, let *m*<sub>k</sub>(rival) and *m*<sub>k</sub>(base) be the
statistic's means over the same seeds and learners, and *σ*<sub>k</sub> the target's standard deviation from its band.
The separating power is SP<sub>k</sub> = |*m*<sub>k</sub>(rival) − *m*<sub>k</sub>(base)| / *σ*<sub>k</sub>. Target
*k* separates the rival from the base when SP<sub>k</sub> > 1 and the paired difference is at least three of its
standard errors. The target counts against the rival when its distance from its published value, in units of
*σ*<sub>k</sub>, grows under the rival ("away"), and for it when that distance shrinks ("toward"). A rival changes the
advice at a comparison when, on one set of seeds, the comparison's paired difference *D* (rival minus base) has
|*D*| ≥ 4 standard errors and either |*D*| ≥ 0.05 or the two forms fall in different classes of the advice rule
(Section 5.3), and a second, disjoint set of seeds confirms it with the same sign, |*D*| ≥ 3 standard errors and the
same size or class condition (`code/studies/simulation/learnersim-v1/model/diag/row417_e7_31.py`).

</details>

**The design evaluator.** The design evaluator is the part of the simulator that gives the same simulated learners two
instructional designs and reads the difference between them. It was built with five example designs, each a question
on which there is published research: spaced retrieval against massed practice (with massed restudy beside them),
worked examples that fade against problem solving, a leaderboard for third graders, game-based mastery practice of
facts against one session of drill, and a single practice pack. The comparisons Section 5.3 reports come from the
first four. The evaluator also reads levels that are not comparisons: the share of a session completed under massed
practice and under spaced retrieval, and a single pack's score at the end of the session, at 30 days and its
completion. In the code the comparisons and levels are numbered together, E1 to E13, which is why the comparisons
here skip numbers; this paper labels the comparisons A1 to A10 (A for advice) so that E3 always means the estimator
of Section 4.6 (C, which might be expected, already names the rungs). The set changed in this order. The evaluator
first read each design across a few worlds and kept a log of what it could not represent. The comparisons were then
fixed as the outputs the world ensemble reads. A later registration set the paired statistic, the interval of three
standard errors and the margin of 0.05 for settling a comparison. The comparison of mastery practice with drill was
held out of the advice and then returned to it (Disclosure 27). Version 1 reads the advice both on its base and across
the ensemble (Section 5.3). The levels are reported and never classified.

The simulator's design advice is its recommendation between two instructional designs: it runs both designs on the
same simulated learners, for example retrieval practice against restudy, and reads which leads to more learning
(Section 5.3). Because several rival forms of uncertain process models remain, the advice is also read in every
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

No other estimator in the records' numbering is scored in this article. The design comparisons of Section 5.3, which the code also numbers with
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
Evidence on a knowledge component counts for less the longer ago it was gathered. The version that flew in the
re-flight and in flight 2 adds two changes, adopted on spent data after flight 1 failed and before the re-flight was
registered (Section 5.4); flight 1 flew without them. First, items with few answers have unreliable difficulty
estimates, so each is pulled toward the average for its knowledge component, more strongly the fewer answers it has
(empirical-Bayes pooling; Efron & Morris, 1975). Second, a gap term models the drop in accuracy at the start of a
session after a break, a drop that knowledge tracing did not expect in Qiu et al.'s (2011) data and that they modeled
with a forgetting parameter. After the flights, version 1 changed how E3 discounts a learner's evidence on a knowledge
component over the time since the last answer: by default it now follows Pavlik and Anderson's (2005) activation law,
chosen by comparing seven forms of forgetting against simulated learners. That form has not flown; it has been scored
under the knowledge-tracing benchmark's protocol on EDM Cup 2023 (Section 5.4).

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
pipeline is rehearsed on a corpus already spent on development, and its detection floors are run. An independent agent
checks the code and records a checksum of every file that will run (a SHA-256 hash, which changes if any byte of
the file changes). The outputs are sealed until the scorer opens them once. A flight's verdict string is written in the registration before any output exists.

Flights 1 and 2 test the knowledge-tracing model. Both use the KDD Cup 2010 Cognitive Tutor logs (Stamper,
Niculescu-Mizil, Ritter, Gordon & Koedinger, 2010). The comparators are the logistic-regression model Best-LR and item
response theory (IRT), which predicts each answer from the learner's ability and the item's difficulty, both fixed over
time; both are implemented as in Gervet et al. (2020), whose published values the harness must reproduce before any
flight result is read.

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
  triaged and fixed on spent data, it was flown again on one half of Algebra I 2006-07, split by learner (half A).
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
in four ways: as the sources of published findings that become targets, as the corpora on which a handful of
settings were sized, as the held-out corpora of the test flights, and as the corpora on which the knowledge-tracing
model was scored beside published models under an earlier release's protocol (Section 5.4). Raw data are not redistributed; each corpus is
cited as the original source a reader can obtain.

Table 1 lists every corpus the results depend on. The published findings that became targets are cited as findings,
not as corpora, and are listed in the target registry with their sources.

| Corpus | Provider and terms | Where to obtain it | Role in this paper | Learners and answers used |
|---|---|---|---|---|
| KDD Cup 2010 Bridge to Algebra 2006-07, development training file (Stamper et al., 2010) | Cognitive Tutor logs through PSLC DataShop; research use, no redistribution | the KDD Cup 2010 page of PSLC DataShop, with a DataShop account | first flight of flight 1; Tables 7 and 8 | 1,130 learners, 1,817,393 answers |
| KDD Cup 2010 Algebra I 2006-07, development training file, half A (Stamper et al., 2010) | as above | as above; split into two halves by learner, by a fixed rule written before any outcome was read | second flight of flight 1; the chunking response-time test (Disclosure 32); Tables 7 and 8 | 635 learners, 851,236 answers |
| KDD Cup 2010 Algebra I 2006-07, half B | as above | as above | flight 2 | 675 learners, 957,236 answers |
| ASSISTments 2012-13 skill builders (Feng, Heffernan & Koedinger, 2009) | ASSISTments; research use under its terms of use, no redistribution | the ASSISTments data site, after accepting the terms | the measured quitting curve (Disclosure 15); the second corpus for item memory's short boost (Disclosure 12) | not a flight corpus |
| XES3G5M (Liu et al., 2023) | TAL Education; MIT license | <https://github.com/ai4ed/XES3G5M> | the size and duration of item memory's short boost (Disclosure 2) | not a flight corpus |
| EDM Cup 2023 (Heffernan & Prihar, 2023) | ASSISTments logs; ASSISTments Data Terms of Use: no commercial use, no redistribution, cite ASSISTments and the dataset | <https://doi.org/10.17605/OSF.IO/YRWUH> | Tables 7 and 8 | 29,255 learners, 3,556,155 scored answers; not a flight corpus |
| TIMSS 2023 Longitudinal, Grades 4-5 (International Association for the Evaluation of Educational Achievement & TIMSS & PIRLS International Study Center, 2026) | IEA; non-commercial, educational and research use | <https://timss2023.org/longitudinal/data/> | the second source for the band of the value and achievement target (Disclosure 11) | not a flight corpus |

*Table 1. The corpora the results depend on. No corpus is redistributed with this release. Counts for the flight
corpora are the learners and answers the scorer read, after the harness's own exclusions; for EDM Cup 2023, the
learners and scored answers of the knowledge-tracing benchmark's five test folds.*

### 4.9 How the design was arrived at

The model was built in versions, each prompted by a failure of the one before. Its first version had settings chosen
by judgement before any run and was not tuned to the targets. Structural changes followed when the model could not
produce a finding at any setting (for example, a version with no way for prior knowledge to help a new lesson could not
reproduce the link between prior attainment and later gain). The process that now governs a change was written down
after early changes were found to have been tuned to the targets that later judged them. A miss is first checked
against the target, the simulator statistic, the arithmetic and the code, cheapest first, before any setting or
formula is changed. A change then waits for the next registered run on fresh seeds to be adopted. Preliminary runs
made while designing the model are design history, not evidence, and none is cited as a result.

## 5. Results

### 5.1 RQ1: the process models and how certain each is

The model has 29 process models. The process-model registry also holds the entries of two switches that version 1
leaves off, the carry-over of past learning conditions and missed school days (disclosures 47 and 48 of the
simulator's own record of disclosures, `code/studies/simulation/learnersim-v1/model/out/release/disclosures-draft.md`);
they are not part of the version 1 base and are not counted here. None of the 29 has passed beyond the verified rung inside the
simulator: 6 are verified
(C2), 19 are specified (C1), 2 are stated (C0), and 2 have no equation with a source for every term. No process model is
calibrated (C3) or discriminated from its rivals (C4) at the integrated level. Table 2 gives each process model's rung, the
number of rival explanations its entry records, its layer and subsystem (Section 4.1), and what its next rung needs.

| Process model | Layer | Subsystem | Rung | Rivals recorded | What the next rung needs |
|---|---|---|---|---|---|
| coupling | Knowledge | Knowledge structure and transfer | C2 | 9 | C3: its three settings are judgement, and no statistic on spent data separates coupling from a common cause |
| memory-forgetting | Knowledge | Encoding and forgetting | C1 | 4 | C2: the specified form of the forgetting floor is not yet built |
| spacing | Knowledge | Encoding and forgetting | C1 | 2 | C2: a hand-computable check of the spacing rule in the code's tests |
| item-memory | Knowledge | Answering and practice gains | C1 | 3 | C2: hand-computable checks of retrievability and of the stability update |
| lesson-attachment | Knowledge | Encoding and forgetting | C1 | 2 | C2: hand-computable checks of the lesson gain and of encoding |
| chunking | Knowledge | Knowledge structure and transfer | C0 | 2 | C1: its specification failed the cross-family review after three revisions |
| transfer-span | Knowledge | Knowledge structure and transfer | C2 | 3 | C3: seven settings are judgement, and its targets are off-age and read for sign only |
| discrimination | Knowledge | Knowledge structure and transfer | C1 | 3 | C2: a hand-computable check of the rule for confusing neighboring knowledge components |
| misconceptions | Knowledge | Misconceptions and correction | C1 | 3 | C2: a hand-computable check of the rule that changes a misconception |
| known-state | Knowledge | Answering and practice gains | C1 | 3 | C2: hand-computable checks of the known state and the slip |
| response-and-within-task-learning | Knowledge | Answering and practice gains | none | 3 | C0: a source for the logarithmic scale of ability |
| task-class-rich-tasks | Knowledge | Knowledge structure and transfer | C1 | 3 | C2: a hand-computable check of the rich-task score |
| summer-break | Knowledge | Encoding and forgetting | C0 | 2 | C1: a target it was not tuned to; its only target is the one its settings were fitted to |
| self-concept-comparison | Beliefs and value | Motivation and self-beliefs | C1 | 7 | C2: a check of the weekly update's fixed point |
| value-achievement | Beliefs and value | Motivation and self-beliefs | C2 | 5 | C3: no setting of the form or its rivals met its targets in three rounds of fitting |
| belonging-identity | Beliefs and value | Motivation and self-beliefs | C1 | 8 | C2: hand-computable checks of belonging and the weekly updates |
| attribution-persistence | Beliefs and value | Effort, persistence and peers | C1 | 5 | C2: hand-computable checks of attribution and of quitting |
| effort-state | State that day | Effort, persistence and peers | none | 7 | C0: sources for the persistent state and the engagement terms |
| cognitive-load | State that day | Answering and practice gains | C1 | 4 | C2: a likely defect in the chunked route, and a hand-computable check |
| age-development | Traits, home and growth | Growing up | C1 | 2 | C2: hand-computable checks of capacity growth and puberty; all 18 of its settings are judgement |
| parental-help | Traits, home and growth | Help and gaming | C2 | 3 | C3: three settings are judgement, with no fitting rule stated |
| goals-behaviour | Action | Motivation and self-beliefs | C1 | 4 | C2: a hand-computable check of the goal terms |
| help-seeking-gaming | Action | Help and gaming | C2 | 5 | C3: the size of gaming on hard items can only be fitted, and the other settings are judgement |
| peer-help-networks | Action | Effort, persistence and peers | C1 | 5 | C2: hand-computable checks of friendship and helper choice |
| discussion-persuasion | Action | Misconceptions and correction | C1 | 2 | C2: a hand-computable check of the switch of answers |
| observation-measurement | Observation | Observation and scoring | C2 | 2 | C3: the spreads of items, learners and raters on the default path are judgement |
| familiarity-recognition | Observation | Observation and scoring | C1 | 2 | C2: a hand-computable check of recognition on multiple choice |
| option-elimination | Observation | Observation and scoring | C1 | 3 | C2: a hand-computable check of how a wrong option is picked |
| state-estimation | Estimation | State estimation | C1 | 5 | C2 inside the simulator: no target reads the estimate there |

*Table 2. The process models at version 1, by layer. A rung requires the evidence for every rung below it (Section
4.2). "Rivals recorded" counts the rival explanations in each process model's entry, built or not. The layer and the
subsystem are two independent groupings of the same process models (Section 4.1). Source: the process-model registry for the
rungs and rivals; the flight plan (`model/flight.yaml`) for the subsystems; the layers are this paper's grouping of the
process models, which the registry does not record.*

About half of the settings rest on judgement. The settings registry records 583 settings at version 1: 48 sourced from a published
value, 63 fitted to targets, 295 set by judgement and 177 structural (settings that fix the model's form or units
rather than a quantity a study could measure). Four of the structural settings belong to the two switches that are off
in the version 1 base. Eight of the 63 fitted settings are among the nine fitted to hazy or
contested bands, which this paper counts as judgement (Disclosure 5); counted that way, 55 are fitted and 303 are
judgement. The audit behind Disclosure 4 counted the module constants with a finer classification before the fix
pass, and its counts are reported there.

**Answer to RQ1.** Every process model of version 1 states a claim, and 27 of the 29 have reached at least the
stated rung. Their certainty is low and uneven: 6 are verified in code and 19 are specified with rivals. Not every
entry at these rungs states a falsification signature for the process model as a whole: 5 of the 19 specified and 3 of
the 6 verified give, instead, the prediction that would separate each rival from the process model, which is a weaker form
of what the C1 definition asks (Appendix A). None has been calibrated as a process model or separated from its rivals inside the
simulator. About half of the simulator's settings are judgement, and most process models need, for their next rung, either a
hand-computable check in the code or a fitting rule for settings now set by judgement.

The full entry of every process model is given in Appendix A.

### 5.2 RQ2: what the calibrated model reproduces and what it misses

**Tuned targets.** The final calibration's confirmation read the tuned targets on four spent seeds of 1,500 learners
(Section 4.4). For this version the same readouts were run again, on the same seeds, on the 1.1.0 release base
(Changes in version 1.1.0), and the calibration's own rule scores those readings here against the bands of the target
registry this version reads (Section 4.3). The rule scores 28 of the 42 tuned targets, and 27 of the 28 lie inside
their registered bands (Table 3b). For a band drawn from a pooled estimate the registry now records a prediction
interval, the range in which one more study like those pooled would fall, as rule (i) of the release's inference
stance requires; the recount below shows how much of the count rests on that. The other fourteen tuned targets are not
scored. Six have a clause graded contested, so their evidence is reported with both readings and never scored (Section
4.3): the small positive effect of achievement in a near subject on self-concept in another; prior self-concept
predicting later self-concept beyond achievement; the correlation of mathematics self-concept with achievement at about
age 10; the carry-over of a learner's own swings in valuing mathematics across four months; and the two links between
reported test-taking effort and the test score, without and with self-concept held constant. Four, the remaining
comparisons between near and far subjects in self-concept, are not computed by the calibration's readout at all, so
there is nothing to score. The other four became tuned targets after the calibration ran, and its readout does not
compute them: interleaving's advantage on the first test (Changes in version 1.1.0), and three targets drawn from a
tutor's logs (KDD Cup 2010 Bridge to Algebra 2008-09), the drop in accuracy after a gap of 60 days or more, that drop
against the drop after 1 to 6 days, and how much of a day's accuracy carries over to the next day of practice. The
first of these three is one of the known limitations of this version (Section 7.2).

| Learners in the target's source | Tuned targets | Not scored | Scored | Inside band | Outside band |
|---|---|---|---|---|---|
| Match the simulated ages | 19 | 3 | 16 | 15 | 1 |
| Match in part | 7 | 0 | 7 | 7 | 0 |
| Do not match | 16 | 11 | 5 | 5 | 0 |
| Total | 42 | 14 | 28 | 27 | 1 |

*Table 3b. The tuned targets on the 1.1.0 release base, against the bands of the target registry this version reads,
by how far the ages of the learners in each target's source match the simulated ages (the target registry's age
match). Source: the re-scoring of the final calibration's readouts on the 1.1.0 base against that registry
(`code/studies/simulation/whole-model/out/release-next/rescore_3b3c.py` and its output
`code/studies/simulation/release-1-1-0-reread/out/rescore-3b3c-1.1.0-650ff54.json`), which applies the calibration's own
scoring rule to the readings in `code/studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json` and reads
the roles, bands and age matches from the registry in the LearnerSim repository at commit 650ff54.*

One scored target lies outside its registered band (Table 3c): the big-fish-little-pond ratio, the effect of a class's
average achievement on a learner's self-concept relative to the effect of the learner's own achievement. Its band rests
on one study at grade 4 (Guo, Marsh, Parker & Dicke, 2018), and the simulated ratio is weaker than that study's by more
than two seed standard errors.

| Tuned target outside its band | Source of the band | Simulated value (seed standard error) | Band | Miss | Source's learners match the simulated ages |
|---|---|---|---|---|---|
| The big-fish-little-pond ratio, at grade 4 | Guo, Marsh, Parker & Dicke (2018) | −0.316 (0.054) | −0.90 to −0.45 | above, by 0.134 | yes |

*Table 3c. The scored tuned target that lies outside its band on the 1.1.0 release base, on four spent seeds of 1,500
learners, against the bands of the target registry this version reads. The miss is the distance from the nearer edge
of the band, computed before rounding. Source: the re-scoring
(`code/studies/simulation/release-1-1-0-reread/out/rescore-3b3c-1.1.0-650ff54.json`), from the readouts on the 1.1.0
base (`stage-c-b1-1.1.0.json`, beside it) and the target registry.*

**What moved the count.** Version 1.0.0 printed 22 of 27 for version 1's base. Two things changed between that count
and this one, the readings and the bands, and the re-scoring separates them. On the registry at LearnerSim commit
e136119, before the bands drawn from pooled estimates were made prediction intervals, version 1's readings give 20 of
27 and the 1.1.0 base's readings 22 of 28. Four rows differ between the two readings, and all four through the
readings: the correlation of performance-approach goals with performance and the correlation between valuing
mathematics and the earlier test score come inside; the big-fish-little-pond effect, the effect of a class's average
achievement on a learner's self-concept with the learner's own achievement held constant (Fang et al., 2018), goes
outside;
and the change in percent correct from the first to the second block of a test booklet (TIMSS 2019), which version 1
did not read, is read and lies inside. On that registry the six scored targets outside their bands are the
big-fish-little-pond ratio, the correlations of mastery-approach and performance-avoidance goals with performance, the
effect of earlier achievement on later self-concept, the big-fish-little-pond effect, and the
correlation between effort and the earlier test score. The bands of the last five were then re-derived in the
registry, by a reader who had seen no simulated value of them, as prediction intervals or on the source's own sample
(LearnerSim decision D0067), and all five lie inside the bands that gave.

**The tuned targets against prediction intervals.** A recount registered before it was run, though after every reading
and band it reads had been seen, read the scored targets against prediction intervals
(`code/studies/simulation/pi-band-recount/`). It read the 1.1.0 base's readings above against the registry at commit
e136119, whose bands are the confidence intervals the registry recorded before decision D0067, and ran no simulator.
Of the 28 bands, 7 are drawn from a pooled estimate, 2 already are prediction intervals and 19 rest on one study. For
each pooled band, the variance between studies, τ², was estimated by the DerSimonian-Laird moment estimator from the Q
and degrees of freedom the source prints, assuming equal variances within studies (DerSimonian & Laird, 1986), on the
scale the estimate is pooled on (Fisher's z for a correlation, the reported scale for a standardized path). Where the
source prints neither, a value set in advance was used: 0.01 for a correlation, 0.04 for a standardized mean
difference, and 0 for a share or a ratio. The band became its center plus or minus 1.96 √(SD² + τ²), with SD the
registered band's standard deviation, transformed back to the reported scale; at τ² = 0 it is the registered band. In
the primary reading the other 21 bands were not widened. A secondary reading, registered with it, gave each of the 19
bands that rest on one study the value set in advance for its kind of statistic, as rule (i)'s clause on a single
study inside a heterogeneous literature requires; for a share or a ratio that value is zero, so those bands do not
change. The count was read at τ² = 0, at the estimate and at twice the estimate (Table 3d).

| Tuned target | τ² (estimated, on the pooled scale) | Prediction-interval band at the estimate | Simulated value | Inside at τ² = 0, at the estimate, at twice it |
|---|---|---|---|---|
| The big-fish-little-pond effect | 0.0233 | −0.522 to 0.102 | −0.106 | no, yes, yes |
| The correlation of mastery-approach goals with performance | 0.0083 | −0.064 to 0.316 | 0.286 | no, yes, yes |
| The correlation of performance-avoidance goals with performance | 0.0073 | −0.317 to 0.045 | −0.288 | no, yes, yes |
| The effect of earlier achievement on later self-concept | 0.0133 | −0.062 to 0.402 | 0.110 | no, yes, yes |
| All 28 scored tuned targets: the number inside | | | | 22, 26, 26 |
| All 28, each single-study band also taking its family's value set in advance (the secondary reading) | | | | 22, 27, 27 |

*Table 3d. The scored tuned targets on the 1.1.0 release base against prediction-interval bands, from the bands of the
target registry at LearnerSim commit e136119, before decision D0067. Only the four targets whose reading changes in the
primary reading are listed; in the secondary reading the correlation between effort and the earlier test score also
moves inside. Every change is from outside to inside. τ² is on Fisher's z for the two correlations and on the reported
scale for the two standardized paths. Source: the recount
(`code/studies/simulation/pi-band-recount/out/recount-1.1.0-base.json`), from the readouts on the 1.1.0 base and the
target registry.*

Two checks bound the reading. The recount's detection floor passed: on synthetic pools the estimator recovered a
planted τ² within about 1% when the studies were of equal size, and overestimated it by 7% to 12% when they were not,
which favors reading a target as inside. Each of the four targets that comes inside does so at a τ² well below its
estimate: the two achievement-goal correlations at 62% and 61% of it (the mastery-approach correlation above a τ² of
0.0051), the other two at 3.1% and 2.2%. The big-fish-little-pond ratio stays outside under every reading, because the value set in advance for
a ratio is zero. The recount and decision D0067 agree: the registry's prediction-interval bands, set without the
readings, hold 27 of the 28, and the recount's secondary reading, set by rule from the earlier bands, holds the same 27.
Read with the calibration's implausibility, which allows for the model's structural error, all 28 lie within the cutoff
of 3 on the registry before decision D0067 (the largest is 2.09, for the correlation between effort and the earlier test
score). On the pinned registry the implausibility cannot be computed for every row from the public repository, because
terms it shares across rows are built from held-out values the repository no longer holds (decision D0068), so this
version does not print it for that registry.

**Known answers.** The known-answer battery was read on the 1.1.0 release base on ten spent seeds of 400 learners, the
seeds version 1's base was read on (Table 3). Six of the eight designs the battery scores pass their test of direction,
and two fail. Spacing at equal dose reads g = +0.026, whose interval includes no difference, so it does not show its
expected direction; on version 1's base it read +0.040, with the published sign but far below its band. Productive
failure reads g = +0.055, a small benefit where its source expects no benefit or a cost; on version 1's base it read
−0.066. Section 7.2 traces both to the change in the form of forgetting and states them as known limitations. The
testing effect reads +0.871, above its published band of 0.25 to 0.80, which the battery scores for direction only.
Interleaving with spacing held equal has the published sign but reads far below its published size, g = 0.217 against
0.4 to 2.0. Heavy against light massed practice reads g = 0.168, inside the battery's band of no difference (at most 0.2
either way), and the expanding schedule reads 0.001. Interleaving word categories could not be expressed on this base:
its two arms gave identical readings, because the simulator's fact memory does not read the order in which items are
practiced.

| Known answer | Code | Expected | g on the 1.1.0 base [95%] | Published size or band | Result |
|---|---|---|---|---|---|
| The testing effect, 7 days | B1 | retrieval ahead | +0.871 [+0.804, +0.938] | band 0.25 to 0.80 | sign met; size above the band |
| Spacing at equal dose | B2 | spaced ahead | +0.026 [−0.005, +0.058] | band 0.4 to 1.5 | **not met: no detectable difference** |
| Overlearning | B3 | no difference | +0.168 [+0.135, +0.201] | at most 0.2 either way | met |
| An expanding schedule | B4 | no difference | +0.001 [−0.011, +0.013] | at most 0.2 either way | met |
| Interleaving, spacing equal | B5 | interleaved ahead | +0.217 [+0.083, +0.351] | band 0.4 to 2.0 | sign met; size below the band |
| Worked examples, novices | B6 | worked ahead | +0.260 [+0.213, +0.308] | sign | met |
| The expertise reversal | B6 | smaller benefit for the top third | −0.099 [−0.151, −0.046] | sign | met |
| Pretesting | B7 | pretest ahead | +0.576 [+0.534, +0.619] | sign | met |
| Productive failure | B8 | no benefit, or a cost | +0.055 [+0.027, +0.082] | sign | **not met: a benefit** |
| Interleaving word categories | B9 | blocked ahead | not expressible | g = −0.39 | not read |

*Table 3. The known-answer battery on the 1.1.0 release base. g is the paired difference between the two designs in
units of the learners' standard deviation, the first design named minus the second (for the reversal, the top third's
difference minus the bottom third's). The interval is g plus or minus t on 9 degrees of freedom times its standard
error across ten spent seeds of 400 learners. The bands were written from the sources before any run of the battery;
the published sizes are those of Section 4.3. Bold marks the two designs that fail their test of direction. Source:
the final calibration's battery readout run again on the 1.1.0 base
(`code/studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json`); version 1's readings are in the final
calibration's confirmation (`code/studies/simulation/learnersim-v1/model/diag/out/final-calibration/stage-c.json`).*

On version 1's base, beside the tuned targets, the calibration also read the correlation between prior knowledge and the gain from a
lesson, a held-out target, in its own form: the world readout's correlation of prior knowledge with the normalized
gain, against the interval Simonsmeier et al. (2022) report, with no allowance for structural error (Section 4.4). In
that form it lies above the interval (Disclosure 42). The held-out read below records the registry's held-out target
for this correlation inside its band. The two verdicts come from different runs and readouts: the calibration's from
the world readout against the interval as the source prints it, the held-out read's from the registry's statistic
against the band the registry records for it. This version prints neither reading nor that band, so it reports both
verdicts as they ran rather than reconciling them by value; Section 7.2 shows that whether this correlation reaches
the source's interval depends on how prior knowledge is read.

**Held-out targets and fingerprints.** The held-out targets were read once on the version 1 base, in the run that also
measured each process model's fingerprint, with the base on ten spent seeds and each ablation on five. They were not
read again on the 1.1.0 base, so that their values stay unread for a later registered test. A process
model's fingerprint is its observable signature in the findings it was not fitted to: the held-out targets that move
by at least three of the base's seed standard deviations when the process model is switched off (an ablation run),
with the direction of each move. It matters because a process model with no fingerprint cannot be checked against
held-out data: removing it changes nothing a target can see. This read departs
from the plan written for this release before its final calibration, which was to report only ablation shifts and the
fits of tuned targets and to read no model value of a held-out target, because a held-out target can test the model
only if no choice that shaped the model could have depended on it (rule (iv) of the stance). The read came after the
base was fixed, but it was not the first use of held-out targets. The final calibration fitted one setting to the
correlation between prior knowledge and the gain from a lesson, and its rules for adoption read that correlation and
the correlation of fall and spring scores (Section 4.4). Neither use changed a setting, since the base was kept, but
the decision to keep it could have depended on both, so the verdicts of those two targets below are not independent
tests of the version 1 base. The other 35 of the 37 held-out targets with a band were neither fitted to nor named by a
rule for adoption (Disclosure 24, which also states the narrower reach of the rule that protected every other
finding). Whether a later registered test on one of
these targets still counts is judged by the choices made after this read, and after the publication of its readings
with version 1.0.0. This version reports the verdict of that one read, whether each target lies inside its
band, and not the readings themselves (Changes in version 1.1.0). Of the 45 held-out targets, 37 have a band, and 25
of those lie inside it. Twelve lie outside (Table 3a). None of these readings is a passed or failed
test. The registry's evidence grades leave no held-out target whose band clauses are firm enough to count as an
acceptance test at version 1, and four clauses were graded only after this reading, so the held-out readings are
descriptive. In the same run every one of the 41 held-out targets with a detection floor passed it: a planted shift of
four base standard deviations was detected and nothing was detected where nothing was planted. Removing a process model
moved 28 of the 45 held-out targets by three base standard deviations or more, 13 were moved by no process model, and 4
could not be computed on every arm. Eight ablation arms move no held-out target (Disclosure 24).

<details class="formal"><summary>Formally: the fingerprint rule and its detection floor</summary>

From the registration in `code/studies/simulation/learnersim-v1/model/discrimination_v2.py` (Amendment 4 for the
version 1 base). For held-out target *k* and ablation arm *a*, *z*(*a*, *k*) is the mean over seeds 0 to 4 of
[*a*<sub>s</sub>(*k*) − base<sub>s</sub>(*k*)] / SD<sub>b</sub>(*k*), each ablation run paired with the base run on
the same seed, where SD<sub>b</sub>(*k*) is the base's standard deviation across seeds 0 to 9 (with *n* − 1 in the
denominator). The arm moves the target when |*z*| ≥ 3, and the sign of *z* is kept as the direction of the move. A
target is computable when it is a finite number on every base and ablation seed and SD<sub>b</sub> > 0. A process
model's fingerprint is the set of held-out targets its ablation arm moves. The floor, run on the base seeds alone,
splits seeds 0 to 9 into five "base" and five "pseudo-ablation" seeds in all 252 ways, adds a planted shift of −5, −4,
−3.5, 0, 3.5, 4 or 5 base standard deviations to the pseudo-ablation values, and passes for a target when a shift of 0
gives |*z*| ≥ 3 in at most 5% of splits and a shift of ±4 is detected, with the right sign, in at least 80%.

</details>

| Held-out target that lies outside its band | Key |
|---|---|
| The size of the self-serving bias in explaining success and failure | `AT1_d` |
| The rise in an item's difficulty with its element interactivity | `D1_interactivity` |
| The difference in scores between open-ended and closed-ended versions of a test | `LA_diff` |
| The correlation between an item's cognitive level and its score | `LC_rho` |
| The correlation between intelligence and divergent thinking | `NWa_r` |
| Sudden jumps in performance near a transition between stages | `P10_spurt` |
| The rise in the variance of performance near a transition between stages | `P10_var_ratio` |
| The benefit of worked examples for novices | `P4_novice` |
| How much of a model's skill at predicting answers remains at about 30 days, against within a day | `P7_level_ratio` |
| The share of learners who work through a problem set without mastering it (wheel-spinning) | `PS1_spin` |
| The benefit of refutation texts | `RF1_d` |
| The gain in predicting a state test score from tutor logs | `Z3_increase` |

*Table 3a. The held-out targets that read outside their bands on the version 1 base. The key is each target's name in
the target registry (Section 4.3). These readings are descriptive, not tests. Source: the held-out read
(`code/studies/simulation/learnersim-v1/model/out/discrimination-v2/heldout-v4.md`) and the target registry.*

**Answer to RQ2.** Calibrated together on version 1's base and read again on the 1.1.0 release base, the process models reproduce 27 of the 28 tuned
findings the calibration scores, each within the band the target registry records; for a finding drawn from a pooled
estimate that band is a prediction interval, the range in which one more study like those behind it would fall. The
big-fish-little-pond ratio misses under every reading. Six of the eight designs with a published answer that the
battery scores pass their test of direction; spacing at equal dose shows no detectable effect and productive failure
shows a benefit where none or a cost is expected, both on the new base. The misses are concentrated in three places:
the sizes of the spacing and interleaving advantages, which are a small fraction of the published ones; how the
simulator keeps what it was taught over long gaps, too little of a course and too much of a skill in review
(Section 7.2); and a group of held-out findings that version 1's base
reads outside their bands. The held-out readings describe version 1's base; none of them is yet a test, and two of
them, the correlations of prior knowledge with gain and of fall with spring scores, cannot test that base, because the
calibration used them (Disclosure 24).

### 5.3 RQ3: rivals and the stability of the design advice

Testing instructional designs on simulated learners, where a live test of every design is not possible, is one of
the purposes the Introduction gives for building a simulator, and this subsection is where version 1 does it. It shows
which recommendations hold in every version of the model that the evidence has not excluded, which depend on a rival
form no target yet decides, and how large the simulator's differences between designs are against the published ones.
It does not show that a design will cause the same difference in real learners: the advice is the simulator's until
it is tested on learners, and where it rests on an untested process model it names the experiment that would decide
it (Section 1). The advice so far is directional, and two of the designs with a published answer, spacing and
interleaving, come out far smaller in the simulator than published (Section 5.2).

**The design advice, as last read.** The simulator's design advice comes from paired comparisons: the same
simulated learners, on the same seeds, are given two designs, and the difference in an outcome is read as g: the size of the
difference between the two designs, expressed in standard deviations of the learners' scores, so that it can be
compared with published effect sizes. The interval I3 runs three seed standard errors either side of g. A comparison is settled for advice when I3 lies
inside one class. The classes are the design named first ahead (g of at least +0.05), no material difference (g
between −0.05 and +0.05), and the design named second ahead (g of −0.05 or less). Where I3 crosses a class boundary but excludes zero the
comparison is open with its sign clear, and where it includes zero it is open with its sign not settled. The margin of
0.05 is a judgement (Disclosure 24, in part). This subsection reports the advice as read on the version 1 base, on one
simulated world with only the spread across seeds.

<details class="formal"><summary>Formally: the simulator's g and its interval</summary>

For seed *s*, with *n* simulated learners each given design A and design B (the same learners, so the comparison is
paired), *g*<sub>s</sub> = (*ȳ*<sub>A</sub> − *ȳ*<sub>B</sub>) / √((*v*<sub>A</sub> + *v*<sub>B</sub>) / 2), where
*ȳ* is the mean outcome over the learners under a design and *v* its variance across learners: the standard deviation
in the denominator is pooled across the two designs' learner scores. For the expertise reversal, *g*<sub>s</sub> is the
top third's difference minus the bottom third's, over the mean of the two thirds' pooled standard deviations. No
small-sample correction is applied, so the simulator's *g* is a standardized mean difference, not Hedges' *g*; at 400
learners a seed, Hedges' correction would multiply it by about 0.999. Over *S* seeds, *g* is the mean of the
*g*<sub>s</sub> and its standard error is their standard deviation divided by √*S*; the known answers' interval is *g*
± *t*<sub>0.975, S−1</sub> × that standard error, and the advice's I3 is *g* ± 3 standard errors (the LearnerSim repository's
`model/diag/known_answers.py`, `contrast`, and the advice's registration in
`code/studies/simulation/learnersim-v1/model/diag/row26_b1_advice.py`). Published sizes are a different estimator:
Rowland's (2014) and Latimier et al.'s (2021) are meta-analytic estimates of Hedges' *g*, and the d values in Section
4.3's table are Cohen's d from the sources' printed means and standard deviations or as the sources print them.

</details>

Eight comparisons make up the advice. They are labelled A1 to A10 (A for advice), numbered as in the code, which
calls them E1 to E10 and gives E4, E5 and E11 to E13 to levels that are not comparisons (Section 4.5); the A labels
keep them apart from the knowledge-tracing models' labels of Section 4.6, so that E3 always means the
estimator. Spaced retrieval practice is compared with massed retrieval practice at a test 30 days
later, with the simulated learners free to stop a session (A1) and not free to (A2). Massed restudy is compared with
massed retrieval practice at 30 days (A3). Worked examples whose steps fade are compared with problem solving at an
immediate test, for the whole class (A6) and for the third of learners with the highest prior attainment (A7). A
leaderboard is compared with none, on the number of curriculum attempts learners make (A8) and on an immediate test
(A9). Game-based mastery practice of facts is compared with one session of drill at 30 days (A10). On the version 1
base, with 31 spent seeds of 400 learners each (1,600 for A7):

| Comparison | Design named first, against | g [I3] | Advice on the version 1 base |
|---|---|---|---|
| A1 | spaced retrieval, against massed retrieval, 30 days | +0.366 [+0.347, +0.385] | spaced retrieval ahead |
| A2 | the same, learners not free to stop | +0.316 [+0.303, +0.328] | spaced retrieval ahead |
| A3 | massed restudy, against massed retrieval practice, 30 days | −0.462 [−0.492, −0.432] | retrieval practice ahead |
| A6 | worked then faded, against problem solving, whole class | +0.062 [+0.048, +0.076] | open, sign toward the worked examples |
| A7 | the same, top third by prior attainment | +0.031 [+0.018, +0.044] | no material difference |
| A8 | leaderboard, against none, curriculum attempts | −0.073 [−0.089, −0.057] | no leaderboard ahead |
| A9 | leaderboard, against none, immediate test | −0.003 [−0.027, +0.021] | no material difference |
| A10 | game-based mastery practice, against one session of drill, 30 days | +4.258 [+4.142, +4.375] | not read by the margin rule; mastery practice ahead in direction |

*Table 4. The design advice on the version 1 base. g is the paired difference in the learners' standard deviation,
first design minus second; I3 is g plus or minus three standard errors across 31 spent seeds (400 learners a seed; A7
on 1,600). A comparison is settled when I3 lies inside one class (margin 0.05); A6 is open. A10's size is not
comparable with the others' (Disclosure 27).*

On the version 1 base the advice is that spaced retrieval beats massed retrieval at a month, with or without the
freedom to stop, that massed retrieval practice beats massed restudy, and that a leaderboard lowers the number of
curriculum attempts and makes no material difference on an immediate test. For the top third by prior attainment,
fading worked examples makes no material difference; for the whole class the comparison is open, with its sign toward
the worked examples and its size not settled. Game-based mastery practice of facts is far ahead of one session of drill
in direction, but its seed spread is too wide for the margin rule's check of no difference, so it is not read as a
settled class; only its direction is advice (Disclosure 27). Against the base before its last three changes, A6 moved
from no material difference to open and A7 from open to no material difference, and the leads of spaced retrieval grew
by about 0.10. Both worked-example comparisons rest on the removal of a halving of the gain on assisted attempts, without
which problem solving is ahead for the top third, and A7 has read a different class at each of its last four readings,
three of them after one change to the base each and the last after three changes together (Disclosure 29).

Three readings beside the table qualify it, and all three were made on earlier bases. The advice was read again with
each of the influential judgement settings moved across the range its sources allow, and no recommendation changed
(Disclosure 26). Settings left out of the ensemble moved A6, A7 and A9 by at most 0.023, 0.084 and 0.048 (largest shift
plus three standard errors; Disclosure 28). And a ninth comparison, game-based mastery practice of facts against one session of drill
at 30 days (A10), was held out of the advice on the earlier base, where it read g = −0.012, no material difference, a result
diagnosed as an artifact of how the simulator stored repeats within one day. Once a rule for repeats on the same day
joined the base, A10 read mastery practice ahead, and it returned to the advice: game-based mastery practice is ahead
of one session of drill at a month. Only its direction is advice, because its size is not comparable with the other
comparisons' (Disclosure 27).

**Rival forms against the design advice.** Every rival form of a process model that has a built switch was run against
the design advice on the same seeds and learners as the base, on 31 spent seeds of 400 learners, on the base as it stood
before the final calibration's settled changes. Each rival was sorted by a rule written before the run.
A rival changes the advice if switching it in moves a comparison clearly, and a second, independent set of seeds
confirms the move in the same direction. It leaves the advice unchanged if every comparison is pinned down and nothing
moves. Anything in between is reported as not settled. A rival that changes the advice, or leaves it not settled, is
separable when some target moves clearly under it (Section 4.5), and not separable otherwise. The comparison of worked
examples for the top third was read again on 1,600 learners a seed, because it could not be pinned down at 400.

<details class="formal"><summary>Formally: the rule that sorts a rival against the advice</summary>

The rule is registered in `code/studies/simulation/learnersim-v1/model/diag/row417_e7_31.py` (its docstring, "The
advice test"). *D* is the rival's *g* minus the base's on the same seeds and learners, and its standard error is that
of the paired difference over the seeds read. The seeds are split into a search set (seeds 0 to 7 for six of the
comparisons; 0 to 7 and 8 to 11 and 13 to 16 for the top-third comparison) and a confirmation set (8 to 11 and 13 to
16; 17 to 31 for the top third), which is the split-half rule.

| Outcome at a comparison | Rule |
|---|---|
| Changes the advice | On the search set, \|*D*\| ≥ 4 standard errors and either \|*D*\| ≥ 0.05 or the rival and the base fall in different classes of the advice rule; and on the confirmation set, *D* has the same sign, \|*D*\| ≥ 3 standard errors and the same size-or-class condition holds. |
| Unchanged | No such move, and the comparison is resolved: three standard errors of *D* are at most 0.05 (on the search set or on both sets together; for the top third, on all 31 seeds). |
| Not settled | Neither of the above. |

A rival changes the advice if some comparison changes; leaves it unchanged if no comparison changes and every
comparison is resolved; and leaves it not settled otherwise. A target separates the rival from the base when its
separating power, the move under the rival divided by the target's own standard deviation, exceeds 1 and the move is
at least three paired standard errors (the formal block of Section 4.5). Before any rival was read, the rule had to
find a planted change in the advice, and a control that paired each seed with the next found no candidate.

</details>

Of the 39 rivals sorted, 32 do not change the advice and 2 do not reach the base at all. Four are separable: two of
them change the size of a comparison, and two leave a comparison not settled. One changes the size of a comparison and
is not separable. No rival reverses which design is ahead in a comparison. All four separable rivals make the spaced
design's lead larger, by the sizes read over all 31 seeds. Under the rival in which learners share one learning rate,
the lead of spaced retrieval at 30 days grows by 0.068 (standard error 0.008) with quitting allowed and by 0.079 (0.008)
without it; under the rival in which a lesson's gain is capped by the curriculum, it grows by 0.142 (0.010) and 0.133
(0.007). These two change the advice. Under the deficient-processing rival of spacing, the lead without quitting grows
by 0.052 (0.006), and under the rival in which a failed attempt stores as a study would, the lead with quitting grows by
0.040 (0.009); neither change is confirmed by the second set of seeds (the split-half rule), so these two leave the advice not settled. The
targets that separate the first three of these rivals move away from their published values under them, except two
that the deficient-processing rival moves toward theirs, so the targets disfavor each of them and version 1 keeps the
base's forms (Disclosure 36). The rival that is not separable is a form of coupling without intrinsic growth. It changes
the size of the comparison of massed restudy with retrieval practice at 30 days: the comparison moves by −0.073
(0.009), further from zero, so retrieval practice stays ahead with a wider lead. A study that could separate
it from the base has been designed for others to run but has not been run. After these sorts, every rival with a built switch was scored again
against the default on the settled base, and no default was rejected (Disclosure 37).

**The world ensemble on the version 1 base.** All eight configurations survived history matching on 33 targets,
32 of them tuned and one diagnostic: in each, some settings reach every target, about one in a thousand of the settings sampled, and the version 1
base itself is among them. No configuration was excluded. One further target, the link between valuing a subject and
achievement before instruction, was left out of the matching, because its band is read on a form of the statistic that
the ensemble's runs do not record. The setting in which the same-day rule of item memory is switched off was ruled out
in every configuration, by the target for summer loss.

Four worlds were drawn from the settings each configuration kept, and each was run on two spent seeds of 400 learners.
A recommendation stands only when every configuration gives the comparison the same sign, clear at three standard
errors. The ensemble reads each comparison on its outcome's own scale (the share correct, or a count of attempts), so it
settles signs and not sizes.

| Comparison | Design named first, against | Across the eight configurations |
|---|---|---|
| A1 | spaced retrieval, against massed retrieval, 30 days | spaced retrieval ahead in all eight |
| A2 | the same, learners not free to stop | spaced retrieval ahead in all eight |
| A3 | massed restudy, against massed retrieval practice, 30 days | retrieval practice ahead in five; the same sign, not clear, in three |
| A6 | worked then faded, against problem solving, whole class | not settled: positive in all eight, clear in six |
| A7 | the same, top third by prior attainment | not settled: positive in all eight, clear in three |
| A8 | leaderboard, against none, curriculum attempts | fewer attempts with the leaderboard in all eight |
| A9 | leaderboard, against none, immediate test | not settled: near zero in all eight |
| A10 | game-based mastery practice of facts, against one session of drill, 30 days | mastery practice ahead in all eight |

*Table 5. The design advice across the world ensemble on the version 1 base. Eight configurations (three rival forms on
or off), four worlds each from the settings history matching kept, two spent seeds of 400 learners per world. A
comparison stands when every configuration has the same sign at three standard errors.*

On the earlier base, restudy against retrieval practice stood in every configuration; on the version 1 base it stands
in five of eight. Every configuration still points the same way, so the change weakens the evidence for that
recommendation without reversing it.

**Answer to RQ3.** Version 1 has tested instructional designs on simulated learners, as Section 1 proposes, and the
result is directional. Thirty-nine rival forms with built switches were sorted against the design advice one at a time, and
three of them were included together in the world ensemble. No rival reverses a recommendation. Across every
configuration the targets have not excluded, the advice holds in sign for spaced retrieval at a month, with or without
the freedom to stop, for the leaderboard's effect on curriculum attempts, and for game-based mastery practice of facts.
Retrieval practice over restudy holds in direction in every configuration but is clear in only five of eight. Faded
worked examples, for the class and for the top third, and the leaderboard on an immediate test, are not settled across
the ensemble. Three single rivals change the size of a comparison and two more leave a size not settled, so the sizes
in Table 4 are less secure than the signs.

### 5.4 RQ4: the knowledge-tracing model on held-out learners

Two quantities carry this subsection. *T* is the drop in accuracy after a break of a day or more that a model did not
predict: how much worse learners answered than the model expected on their first answers after the break, against
their answers within the same sitting; zero means no unpredicted drop, and its interval resamples learners (Section
4.7). *U* is the set of answers not preceded by a request for a hint: the tutor's files score a step whose first
action was a hint request as a wrong first attempt although no answer was given, so the registered comparisons are
read on *U*, with all answers reported beside it.

<details class="formal"><summary>Formally: the answer subset U</summary>

From `code/studies/simulation/learnersim-v1/model/flights/flight1_bridge06.py` (`sets`), used by every flight's
scorer. In the KDD Cup 2010 files a step row records Correct First Attempt (*c*), the number of incorrect attempts
(*i*) and the number of hints (*h*). A step is hint-first when *c* = 0, *i* = 0 and *h* ≥ 1. *U* is every step that
is not hint-first. The stricter subset also drops every step with *c* = 0 and *h* ≥ 1.

</details>

**Flight 1 failed, then passed when flown again.** On its first flight, on Bridge to Algebra 2006-07, E3 fell outside
the next-answer bound: its AUC was 0.0202 below Best-LR's on answers in *U*, and the lower end of its interval
(−0.0211 to −0.0191) lay below the registered limit of −0.02; its probabilities also failed the calibration
criterion. Every model, E3 included, left a drop
in accuracy after a break: *T* was −0.058 [−0.064, −0.052] for E3 and −0.057 [−0.063, −0.051] for Best-LR on *U*. The
prior-only arm of E3's model, reported beside it, ranked next answers on *U* with an AUC of 0.702, against E3's 0.779 (no
interval was computed for it). The failure was triaged on spent data. Sparse items were pooled toward their knowledge component, and a gap term was added for the
drop after a break, each checked against its own detection floor on spent corpora before it was adopted. The flight was
then registered again and flown on half A of Algebra I 2006-07.

On half A, E3 passed the next-answer criteria. Its AUC was 0.0024 below Best-LR's on *U* [−0.0034, −0.0014], within
the 0.02 bound, and 0.065 above IRT's [0.061, 0.068]. On all answers, where the registered criterion judges
calibration, its expected calibration error was 0.0054, within the limit of 0.02, and its calibration slope 0.963,
inside the band of 0.9 to 1.1; on *U*, where the slope is reported and not judged, it was 0.935. False mastery (the
share of claimed masteries followed by an error) was within its tolerance. The prior-only arm's AUC on *U* was 0.755, against E3's 0.796. The
retention claim was not read, because its detection floor failed on that half. A pass on the next-answer criterion
means that E3 is within 0.02 AUC of Best-LR, the range of the published sequence models on the Bridge corpus. It does
not mean that E3 matches Best-LR.

**Flight 2 passed.** On half B, which no part of the model had seen, E3 left no detected drop in accuracy after a break
of a day or more: *T* was +0.003 [−0.003, +0.008] on *U* and −0.005 [−0.010, +0.000] on all answers. Best-LR left a
drop of −0.063 [−0.068, −0.058] on *U*, and IRT one of −0.078 [−0.084, −0.073]. The registered verdict was

`FLIGHT 2 RETENTION: PASS (RIVALS NOT EXCLUDED AS THE WHOLE DROP: R1, R4, R7; UNTESTED: R2, R3, R6, R8, R9, R10, R11)`

The pass does not show that the drop is forgetting. Three other explanations were not excluded as the whole drop: the
learner's position in the curriculum, effects of the day, and the weekday, time of day or point in the term. Seven
further explanations could not be tested on these data. On the stricter subset that also drops wrong first tries with
any hint, E3 expected too large a drop (*T* +0.026 [+0.022, +0.031]); that subset was registered as reported, not
judged. Without its gap term, E3's *T* on *U* was −0.067 [−0.072, −0.062], close to Best-LR's.

On next answers, E3 and Best-LR were close. On all answers E3's AUC was 0.802 and Best-LR's 0.801 (the prior-only arm's
was 0.750); E3 was ahead of
Best-LR on all answers by 0.0017 [0.0006, 0.0026], level with it on *U* (+0.0006 [−0.0003, +0.0014]) and behind it on
the stricter subset (−0.0018 [−0.0027, −0.0007]). Among the published models scored as registered secondary
predictions, two attention-based deep models ranked next answers better than E3, and every model other than E3 whose
drop after a break was measured left one:

| Model | Next-answer AUC minus E3, all answers [95%] | Retention *T*, *U* [95%] |
|---|---|---|
| AKT | +0.0107 [+0.0095, +0.0119] | −0.031 [−0.037, −0.027] |
| simpleKT | +0.0060 [+0.0048, +0.0071] | −0.034 [−0.039, −0.030] |
| **E3** | 0 (reference) | +0.003 [−0.003, +0.008] |
| IEKT | −0.0003 [−0.0015, +0.0010] | −0.041 [−0.047, −0.036] |
| Best-LR | −0.0017 [−0.0026, −0.0006] | −0.063 [−0.068, −0.058] |
| LPKT | −0.0024 [−0.0035, −0.0013] | −0.040 [−0.045, −0.035] |
| DKT | −0.0091 [−0.0103, −0.0078] | −0.042 [−0.048, −0.036] |
| Elo with a general level | −0.0131 [−0.0139, −0.0123] | −0.069 [−0.074, −0.064] |
| BKT | −0.0537 [−0.0554, −0.0516] | −0.081 [−0.087, −0.076] |
| PFA | −0.0548 [−0.0564, −0.0528] | −0.083 [−0.088, −0.077] |
| Running proportion correct | −0.0740 [−0.0762, −0.0721] | −0.090 [−0.096, −0.084] |
| IRT | −0.0759 [−0.0798, −0.0717] | −0.078 [−0.084, −0.073] |

*Table 6. Flight 2, half B of Algebra I 2006-07, five learner folds. AUC differences are paired on the same answers.
The deep models' T (AKT, simpleKT, IEKT, LPKT, DKT) is reported only: whether it could be told apart from E3's at half
B's size was not checked for these models. IEKT's contrasts are sensitive to the computing device. Sources: the
flight's primary result (E3, Best-LR, IRT) and its secondary result (the other models).*

Three known weaknesses of E3 flew as disclosed gaps: it misplaces items with little calibration data when an item's
difficulty depends on how often it is used, it underfits differences between learners in how fast they learn an item,
and on simulated learners its intervals for the knowledge state are overconfident (80% intervals covering between
0.54 and 0.71 of true states).

**The knowledge-tracing model under the knowledge-tracing benchmark's protocol.** An earlier release scored
published knowledge-tracing models under one protocol on three tutor corpora (Porcaro, 2026) and held back the model
reported here. Table 7 places E3, as flown in flight 2, beside those models: the same learner folds, the same test
rows and the same scorer, on half A of Algebra I 2006-07, on Bridge to Algebra 2006-07 and on EDM Cup 2023. E3 was
developed on the first two corpora, so its numbers there are in-sample; EDM Cup 2023 is the one corpus on which it made
no design choice. The comparisons are unpaired, so no difference between E3 and another model is tested, and each
model's floor status says whether the benchmark could detect a planted practice effect through it. Since flight 2,
version 1 has changed E3's default form of forgetting (Section 4.6). That form was scored afterwards on EDM Cup 2023
alone, under a registration written before its first fit, and Table 7 gives it a row of its own; it was not fitted on
the two corpora on which E3 was developed.

| Model | Half A | Bridge to Algebra | EDM Cup 2023 | Log loss (A / B / EDM) | Floor |
|---|---|---|---|---|---|
| AKT | 0.8148 [0.8111, 0.8207] | 0.8149 [0.8133, 0.8165] | 0.8381 [0.8354, 0.8423] | 0.408 / 0.354 / 0.446 | passed |
| simpleKT | 0.8128 [0.8092, 0.8166] | 0.8148 [0.8122, 0.8165] | 0.8364 [0.8336, 0.8405] | 0.414 / 0.354 / 0.449 | passed |
| IEKT | 0.8040 [0.7997, 0.8085] | 0.8036 [0.8014, 0.8054] | 0.8353 [0.8320, 0.8399] | 0.415 / 0.362 / 0.450 | passed (device-sensitive) |
| Best-LR with time windows | 0.8122 [0.8092, 0.8163] | 0.8090 [0.8069, 0.8103] | 0.8287 [0.8256, 0.8325] | 0.407 / 0.358 / 0.458 | not run |
| Best-LR | 0.8053 [0.8022, 0.8086] | 0.8040 [0.8014, 0.8052] | 0.8211 [0.8173, 0.8244] | 0.412 / 0.361 / 0.467 | not run |
| **E3, as flown in flight 2** | **0.8027 [0.7996, 0.8053]** (in-sample) | **0.8008 [0.7978, 0.8031]** (in-sample) | **0.8320 [0.8288, 0.8352]** | **0.414 / 0.364 / 0.454** | **passed (all five floors; see note)** |
| **E3, version 1's form** | not run | not run | **0.8344 [0.8317, 0.8379]** | **– / – / 0.451** | **passed (both EDM Cup 2023 floors; see note)** |
| LPKT | 0.8035 [0.7991, 0.8080] | 0.8080 [0.8055, 0.8098] | not fitted | 0.416 / 0.359 / – | passed |
| DKT | 0.7920 [0.7880, 0.7981] | 0.7966 [0.7937, 0.7992] | 0.8291 [0.8260, 0.8327] | 0.426 / 0.368 / 0.457 | passed |
| IRT (reference) | 0.7261 [0.7198, 0.7371] | 0.7438 [0.7392, 0.7477] | 0.7438 [0.7402, 0.7478] | 0.459 / 0.396 / 0.536 | reference |

*Table 7. Next-answer AUC with all training learners, mean over five learner folds [lowest, highest fold], and log
loss (the average negative logarithm of the probability a model gave to the answer that occurred; lower is better),
under the knowledge-tracing benchmark's protocol. Every row except E3's two is from the published benchmark (its Tables 5
and 6). Best-LR with time windows adds to Best-LR counts of earlier attempts within windows of time, as DAS3H
does (Choffin et al., 2019). E3's half A and Bridge to Algebra numbers are in-sample. Comparisons are unpaired. For the published
rows the floor column gives the benchmark's status at 25% of the training learners (its Table 4). E3's floors were run
under a later amendment of the benchmark's registration than the published rows', at 25% on all three corpora and at
2% on half A and EDM Cup 2023, and all five passed; its two EDM Cup 2023 floors ran on a local computer, whose
equivalence with the benchmark's rented machines on synthetic fits was not established, and are read with that
limit. Version 1's form of E3 was fitted on EDM Cup 2023 only, on the same local computer and under the same limit;
both its floors there, at 25% and at 2% of the training learners, passed.*

| Model | 25% of learners (A / B / EDM) | 2% of learners | First 20 answers |
|---|---|---|---|
| AKT | – | −0.093 / −0.093 / −0.079 | −0.110 / −0.114 / −0.051 |
| Best-LR | – | −0.089 / −0.084 / −0.071 | −0.171 / −0.186 / −0.066 |
| BKT | – | −0.039 / −0.057 / −0.030 | – |
| **E3, as flown in flight 2** | **−0.026 / −0.026 / −0.014** | **−0.097 / −0.080 / −0.060** | **−0.121 / −0.091 / −0.047** |
| **E3, version 1's form** | **– / – / −0.015** | **– / – / −0.062** | **– / – / −0.048** |

*Table 8. Change in mean AUC from the all-learner fit when training learners or their histories are thinned (half A /
Bridge to Algebra / EDM Cup 2023). Rows other than E3's are from the published benchmark's Table 7; a dash marks a
cell not restated here, or, in the row for version 1's form, a corpus on which it was not fitted. No interval is given, as in the published table.*

On EDM Cup 2023, E3's mean AUC was the fourth highest, 0.0062 below AKT's and above DKT's and every logistic model's.
On the two corpora on which it was developed, it was below Best-LR, by 0.0026 and 0.0032, and below Best-LR with time
windows, LPKT, IEKT and the two attention models. With 2% of the training learners it lost less than AKT on Bridge to Algebra and EDM Cup 2023 and more on half
A; with histories cut to their first 20 answers it lost less than Best-LR on every corpus. These are descriptive
readings of single fits, not tested differences.

Version 1's form of E3 scored a mean AUC of 0.8344 on EDM Cup 2023, 0.0024 above the form flown in flight 2, and its
log loss was 0.451 against 0.454. Its AUC was the higher of the two on each of the five folds, by 0.0020 to 0.0029.
In the flown form's place, its mean would rank fourth of the eight models scored on EDM Cup 2023, the same place,
below AKT, simpleKT and IEKT and above DKT and every logistic model. Its registration, written before its first fit and not shipped with this
release (it names the program's development code), gave an 80% interval of [0.826, 0.836] for its mean and placed it between DKT and IEKT; both held. Like the rest of Table 7, these comparisons are
unpaired and untested. Version 1's form was chosen on simulated learners, not on EDM Cup 2023, but the flown form's
EDM Cup 2023 scores were known before the decision to score version 1's form there.

Figure 3 shows the same means as Table 7, one row per model.

![Figure 3. Next-answer AUC of E3 and the published knowledge-tracing models on the benchmark's corpora.](figures/learning-model-2026-benchmark-auc.png)

*Figure 3. Next-answer AUC, the mean over five learner folds, of E3 as flown in flight 2 and the published models of
the knowledge-tracing benchmark, on its three corpora; higher is better and 0.5 is chance. Shape and fill tell the
corpora apart: a filled circle for half A of Algebra I 2006-07, an open circle for Bridge to Algebra 2006-07 and a
diamond for EDM Cup 2023. E3's rows are in dark ink; the flown form's two KDD Cup readings are in-sample. Rows are sorted by the mean
of each model's corpora, except the last, version 1's own form of E3, which was fitted on EDM Cup 2023 only; LPKT was
not fitted on EDM Cup 2023. Every plotted value is checked against Table 7 before drawing. Source: Table 7's outputs, drawn by
`code/studies/models/e3-benchmark-protocol/figure_auc.py`.*

**Answer to RQ4.** On learners it had never seen, the knowledge-tracing model predicted the drop in accuracy after a
break of a day or more well enough that no leftover drop was detected, where Best-LR, IRT and the other published
models scored beside it each left one. Its next-answer predictions were within 0.02 AUC of Best-LR on both halves of the
held-out corpus (half A was held out until the flight was flown again
there, and has since been used in development), and two attention-based deep models predicted
next answers better. The evidence comes from one corpus,
one subject and one era of learners, and the pass does not establish that the drop it predicts is forgetting. These
results are of E3 in the form that flew; the default form of forgetting that version 1 adopted after the flights
(Section 4.6) has not flown. Scored on EDM Cup 2023 under the benchmark's protocol, that form had a higher mean AUC
than the form that flew (an unpaired comparison, not tested), but whether it also leaves no drop after a break unpredicted has not been
tested.

## 6. Discussion

Taken together, the four answers say that the combined account can be stated and run, and that most of it is not yet
tested. At version 1, only 6 of the 29 process models were verified in code, none was calibrated as a process model, and about half of
the simulator's settings were judgement (RQ1). The calibrated whole reproduces most of the findings it was fitted to,
but agreement with those findings is weak evidence, because the settings were chosen to produce it and most of the
process models were built from the same literature (RQ2). The held-out findings, to which no adopted setting was fitted, are the more informative reading (the final
calibration fitted a setting it did not adopt to one of them, its rules for adoption read that one and one other, and
its rule 4 could read up to 22 more that lay inside their bands; Disclosure 24), although none of
them is yet a test: on version 1's base, 12 of the 37 that have a band lie outside it.

The known answers locate the weakest accounts. On version 1's base the memory account gave spacing and interleaving
the published direction but a small fraction of the published size, and Disclosure 24 shows that the spacing advantage
at equal dose is not reached at any setting of the mapping from practice to memory, so the shortfall lies in the form
of the account rather than in its settings. The 1.1.0 base's form of forgetting, chosen for the review-gap effect,
loses even that small advantage and turns productive failure into a benefit, and it keeps too little of a course over
months (Section 7.2). The memory account is therefore the part of the model least ready for use, and its repair is the
next change to the base. The worked-example account reproduces the expertise reversal in sign, but its form trades
the novices' benefit against the reversal, and no setting meets both parts of the target (Disclosure 22). The quitting
account rests on a curve measured on one corpus of older learners, and it acts only after a failed attempt, although
the same analysis finds that stopping after a correct answer rises about as much with time in a sitting (Disclosure
15). The single-rival sort shows that none of the rivals built so far reverses a recommendation, but three of them change
the size of a comparison, one of them without any target that could tell it from the base, and two more leave a size
not settled (RQ3). The direction of
the advice on version 1's base is therefore better supported than its size.

The knowledge-tracing result licenses less than it may seem to. On held-out learners, a model with an explicit term for
the drop after a break expected that drop where the published models did not (RQ4). That shows the term predicts the
drop on this corpus. It does not show that the drop is forgetting: three other explanations (the learner's position
in the curriculum, effects of the day, and the weekday, time of day or point in the term) were not excluded as the
whole drop, and seven could not be tested on these data. The result comes
from one tutor and one subject, in algebra courses whose files do not record the learners' grades.

**Implications for practice.** The design advice is the simulator's output under its stated assumptions, not a claim
that a design will cause the same difference in real classrooms (Disclosure 7). On version 1's base, its directions
for spaced retrieval and for retrieval practice over restudy survive every rival built so far, but its sizes do not;
the advice has not been read again on the 1.1.0 base, whose battery shows no spacing advantage, so the advice is better used
to rank designs than to forecast how much a design will help (RQ2, RQ3). For estimating what a learner knows from
practice logs with gaps of days or weeks between sessions, the result supports what earlier work proposed (Qiu et al.,
2011): a term for the drop after a break removed the leftover drop on the one corpus tested, where the established
models scored beside it, one of them with a forgetting term of its own (LPKT), did not (RQ4).

**Implications for research.** Most process models need, for their next rung, a hand-computable check of their code,
which needs no new data, or a fitting rule for settings now set by judgement (Table 2). The rest need data that no
corpus to hand provides: practice logs of children aged 8 to 11 with belonging measured beside standing, who helps whom
in a class, goals measured in two waves beside logged behavior, a summer break with dated tests before and after it,
and effort measured week by week. The design and policy that choose what a learner is offered, and the context of
classes, teachers and schools, have no process model in version 1, and the estimate of a learner's state does not
feed what they are offered next, so the loop from estimate to design is open. The simulator also does not represent
anxiety, stage-like change or comparisons between the mean levels of groups (Section 7.3). One test is designed and
not yet run: a study that would separate from the base the coupling rival that no target separates (RQ3). Further
held-out studies are being prepared to test additional outcomes, including motivation.

## 7. Threats to validity

This section states what limits each part of the evidence. Each disclosure was written when the limit was found and is
kept with its number, so that later versions can say which disclosures they close. A disclosure states a known
limitation of version 1; it is not a finding. Two kinds of item are listed: misses and defects that version 1 ships
with and states, and conventions a reader needs in order to read the results correctly.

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
the novice band instead: on the version 1 base the novice statistic reads below its band (Table 3a)
(Disclosure 22). The form of that cost follows Kalyuga and Sweller (2004), but the size of its charge is unsourced.

**Value and achievement at age 9-10 (Disclosure 11).** The simulator ties how much a child values mathematics to how
well they do in it a little too closely at about age ten. In the source's Grade 4 sample, intrinsic value and a
concurrent mathematics test correlate 0.22 (Garon-Carrier et al., 2016); the band, projected to that study's
instruments, is 0.168 to 0.271. On the base tested before the freeze, the simulator reads 0.281 (seed standard error
0.015) on that scale, as the expected correlation at the source's reliabilities (value 0.78, test 0.81). On the version 1 base the final calibration recorded only the observed form of the statistic, 0.308 (0.016), and
found it above the same band (Section 5.2). The expected correlation at the source's reliabilities was not recorded on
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
30, 90, 180 and 365 days after it ends, on ten fresh seeds. The course keeps 0.79, 0.55, 0.38 and 0.21 of its taught
gain. A review of what students keep from courses (Semb & Ellis, 1994, Table 2), with each study's gain adjusted for
its pretest, gives 0.53 to 0.86 at about 90 days, 0.49 to 0.81 at 180 and 0.42 to 0.70 at 365. The simulated course
lies inside at 90 days, near the lower edge, and below the range at 180 and 365 days. Almost all of a lesson's gain
sits in the short-lived part of memory under the 1.1.0 base's form of forgetting, which loses it once its stability is
passed; version 1's form kept more. Any result of the simulator that reads material months after it was taught is
affected; among this paper's results that includes the loss over the summer break, a tuned target that stays inside
its band. A further tuned target, added after these readings, points the other way on a
different measure: in one tutor's logs (KDD Cup 2010 Bridge to Algebra 2008-09) accuracy on a skill falls by 0.109
after a gap of 60 days or more, and on spent seeds the 1.1.0 base falls by about half that, outside the band on every
seed: 0.051 against a band of 0.072 to 0.17 (LearnerSim decision D0072). That target is not in the count of 28
scored tuned targets (Section 5.2), because the calibration's readout does not compute it; it is a tuned target known
to lie outside its band. The two readings measure different things, the gain from a whole course and practice
on a skill already in review, and together they say that the shape of forgetting over weeks to months is not yet right.
Source: `code/studies/simulation/consolidation/` (README and `out/consolidation.json`, the arm named BASE).

**Spacing and productive failure on the 1.1.0 base (new in version 1.1.0).** Two designs of the known-answer battery
that version 1's base passed fail on the 1.1.0 base (Table 3). A diagnostic on the same seeds switched the base's
changes off one at a time and found that the change in the form of forgetting, with the fix of its defect, is the step
that loses both, and that the later fit of practice accuracy turns productive failure into a clear benefit. It also
found that spacing was never near its source's size on any base: at the battery's delayed test spaced practice leads
heavy massed practice by 0.003 in proportion correct on the 1.1.0 base and 0.006 on version 1's settings, against 74%
and 49% correct a week later in the source (Rohrer & Taylor, 2007). The battery's arms answer at 0.12 to 0.37 correct,
against 0.42 to 0.81 in its sources, so every contrast is compressed near the floor. Read with each arm given the dose
at which its first check matches its source's accuracy, a design made for the study above and not the battery's
registered design, spacing reads g = 0.26 [0.25, 0.28] on the 1.1.0 base, still below its band of 0.4 to 1.5, and
productive failure still shows a benefit, g = 0.07 [0.03, 0.10]. For spacing the registered level was set in advance
as unreachable and was not met, so its reading is not at its source's accuracy; and that design's other contrasts,
which are not reported here, do not all agree with the battery. Source:
`code/studies/simulation/release-1-1-0-reread/` (README and `out/triage-ka.json`) and
`code/studies/simulation/consolidation/out/consolidation.json`.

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

**A candidate repair is under test, off by default (new in version 1.1.0).** The LearnerSim repository at the pinned
commit holds a switch, off by default, that moves a share of each fall of the short-lived trace into the lasting part
of memory, with the strength conserved, and two rival rules for the same transfer. It is a candidate repair of the
first limitation above, the loss of a course's gain, and of the two battery failures. A first study of it was read
before two fixes to the switch's rules in the simulator (LearnerSim #445 and #446). Before them, the share two rules
move (CHAINC and DOL) depended on how often the simulator reads memory, and a third (SLEEP) could raise the share kept.
The study's readings are therefore superseded and are not reported here; it is to be run again, on a commit that holds
both fixes. The pinned commit holds the first; the second, a further fix to DOL, was merged after it (LearnerSim
531a473), so at the pinned commit DOL's share still depends on how often memory is read. Neither affects the base, in which the switch is off. The switch is not part of the 1.1.0 base,
and no result in this paper uses it. The programme adopts a change into the base only when nothing it is judged on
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
detectable effect and productive failure has the wrong sign (Section 5.2), and the design advice of Section 5.3, which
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
| with the rule for failures on the same day that the final calibration then added (Disclosure 38), which is the version 1 base (Table 4) | +4.26 [+4.14, +4.37] | not restated | 1.60 |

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
errors in a row. Both sizes come from the program's own analysis of ASSISTments 2012-13 practice logs, which ships with
this release and is not published elsewhere. The analysis is a within-learner Mantel-Haenszel analysis, which estimates one odds ratio pooled over strata (here,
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
novice statistic below its band (Table 3a), and the statistic for the most knowledgeable third is not among the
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

The wording in Section 5.3 replaces an earlier one, "open, sign clear", whose sign was problem solving's.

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

Two of the mappings run against the simulator. The correlation between prior knowledge and the normalized gain from a lesson, a held-out target,
reads above the interval Simonsmeier et al. (2022) report at every value of `G_UNANCHORED` from 1/15 to 1, and it
rises as the constant rises. So no value of the constant reaches the source
with prior knowledge read as the absolute level of the taught knowledge component. Read as a share of the learner's own limit, the correlation lies inside that interval at every value read. Which reading
corresponds to the source's pretest is decided before the constant is moved. The correlation between
performance-avoidance goals and the share of assigned work a learner skips, also a held-out target, was read at
`SKIP_PAV` 0.53, 0.6 and 0.94 against the correlation between those goals and self-handicapping in Schwinger et
al.'s (2022) meta-analysis. This version does not print the readings. The constant stays a judgement, and whether skipping in the simulator has too few causes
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
ASSISTments logs and are read at the default (Disclosure 15). A configuration with item memory switched off ships with the
code, and it is one of the configurations of the world ensemble (Section 5.3).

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
more when the categories interleaved are more similar. The known-answer battery reports this as a sign only, which enters no score or verdict. On the base the benefit rises
with similarity (slope +0.481 g per unit of similarity, standard error 0.028), as published. Under the spacing-only
rival it falls (−0.079, standard error 0.021). The source's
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
| sort every rival form with a built switch into those that would not change the advice, those some target could separate from the default, and those that would change the advice but that no target can separate | done (Section 5.3, Disclosure 36) |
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

**Rivals that would resize the advice (Disclosure 36).** Section 5.3 reports the four rival forms that some target separates from the base, read on the base before the final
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
size of a comparison and is not separable (Section 5.3). If one of these rivals were the true form, the sizes of the advice would move as reported there, and no recommendation would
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

### 7.3 External validity

**Ages and subject.** The simulator is calibrated for school mathematics at ages 8 to 11. Many of its targets come
from studies of other ages (Section 4.3), and several of the corpora behind its dataset-derived settings and its tests
are of older learners or adults. Its outputs outside that range are extrapolations. Of the corpora in Table 1, only the
TIMSS 2023 Longitudinal study is of learners in the simulated range (Grades 4 and 5). The ASSISTments 2012-13 logs on
which the quitting curve was measured come from middle-school learners (Grades 6 to 8). XES3G5M, on which item memory's
short boost was sized, comes from a Chinese primary mathematics platform whose files do not record grades. The KDD Cup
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

**The chunking response-time test is not read (Disclosure 32).** A test of the chunking process model on response times in
a public tutor corpus was registered, and the corpus had enough learners for it. Its detection floor failed. The registered interval covered a planted known answer in 179 to 188 of 200 synthetic
replicates per world, short of the nominal 95%. Four interval methods were tried under an amendment fixed before the
run, and none passed every check. The
test is reported as an instrument that cannot reach nominal coverage at this size, and it is not read. Its ratio is to
be read only after a target on the scale of response times exists; time within a day, the other condition set when the
test was registered, is now in the simulator (Disclosure 33).

**Held-out data and the choices it could influence (Disclosure 24, in part).** The final calibration (Section 4.4) used
two held-out targets. Stage J fitted the correlation between a learner's starting level and the limit of their
knowledge (`START_RHO`) to the correlation between prior knowledge and the gain from a lesson that Simonsmeier et al.
(2022) report, a held-out target, and that correlation entered the sum of squared implausibilities of adoption rule 1
and the largest implausibility of rule 2. Adoption rule 3 read the correlation of fall and spring scores, also a
held-out target. These rules could steer one choice, whether to adopt the calibrated point or keep the base; they could
not move the base itself. They did not steer it: rules 1 to 3 held, rule 4 failed at the general-factor share, which is
not a held-out target, and so the base was kept and the value fitted to `START_RHO` was not adopted. Under rule (iv) of
the stance a target that a choice could have depended on cannot test what that choice produced, so the verdicts of
these two targets are not independent tests of the version 1 base. The other 35 of the 37 held-out targets with a band
were neither fitted to nor named by a rule for adoption. Adoption rule 4, which protects every other finding, read
every target with a band that the patterns readout computes and that lay inside its band at the base, held-out targets
among them, except the two kept for later registered tests. That is a narrower exposure: rule 4 could only stop a
change, and it stopped none on a held-out target's account. It could not read the 12 held-out targets outside their
bands, nor the one inside kept for a later registered test, so those 13 verdicts are independent of every choice in the
calibration; for the other 22 inside their bands, the calibration's record does not say which rule 4 read. No other
fitting choice in version 1 used a held-out target or the data held back for later registered tests; the held-out half
of the ECLS-K corpus was not read. The one read of the held-out targets (Table 3a) came after the base was fixed. It, and the code package of version
1.0.0, made held-out readings public, so a later registered test on one of those targets counts only for the choices
those readings could not have influenced (rule (iv) of the stance).

**Flight intervals and rival readings.** A rival explanation of the flight 2 result read on the forgetting side is excluded only as the whole drop, not as a
share of it. One rival, settling in at the start of a session, could account for up to about 0.70 of the drop. The flight intervals resample learners with replacement and hold each model's
predictions on held-out folds fixed, so they include the variation between learners but not the uncertainty of
fitting the models or of assigning learners to folds. The intervals of *T* and of the differences in AUC are 95%
percentile intervals over 200 resamples; the readouts of the rival explanations use 2,000.

**One rival's reading after the fact (post hoc).** The weekday, time-of-day and term explanation of flight 2's result (R7) read "not read (size)". The record of its size
check on half B had been written before the last amendment to the rival code, and it was set aside at the read as out
of date. A diagnosis made after the read found that nothing the
size check computes had changed in that amendment: on half A the check gives the same output, to the last bit, at the
code versions before and after it. Read from that record under the registered rules, R7 would have read `EXCLUDED BY SIZE (Monday main effect), cap T
half A -0.003, half B -0.010`, as the registration had expected. The size check's record and the diagnosis are not
shipped with this release, so a reader cannot check these values. The explanations not excluded would then have been R1
and R4. This is a reading after the fact, not a result. The committed
verdict is unchanged, and this paper reports R7 among the explanations not excluded.

### 7.5 Data licenses and provenance

Every dataset this release reads is used under its provider's license or terms of use, and none is redistributed. No
raw file and no row-level extract of any corpus ships with the release: it publishes aggregates only, and a reader
obtains each corpus from its depositor (Table 1 says where). The table lists each dataset with its role, its terms and
what they permit and forbid, as the terms were read for this program. It is a reading of the terms, not legal advice.

| Dataset | Role in this release | License or terms | What the terms permit | What the terms forbid or require | Required citation |
|---|---|---|---|---|---|
| KDD Cup 2010 Bridge to Algebra 2006-07 | flight 1's first flight; Tables 7 and 8 | PSLC DataShop Terms of Use (<https://pslcdatashop.web.cmu.edu/Terms>) | research use | commercial use; any attempt to de-anonymize the data; distributing the data (collaborators obtain it through their own DataShop accounts) | Stamper et al. (2010) |
| KDD Cup 2010 Algebra I 2006-07 | the re-flight (half A), flight 2 (half B), the chunking response-time test (Disclosure 32); Tables 7 and 8 | as above | as above | as above | Stamper et al. (2010) |
| EDM Cup 2023 | Tables 7 and 8 (E3 only) | ASSISTments Data Terms of Use, effective 30 October 2020 (`license.txt` at <https://doi.org/10.17605/OSF.IO/YRWUH>) | research use; distributing code that processes the data | any commercial use or reference; any attempt to de-anonymize the data; redistributing the data. It requires that outcomes be made public with free and open access, and that each collaborator obtain the data from its original source | ASSISTments (Heffernan & Heffernan, 2014) and the dataset with its DOI (Heffernan & Prihar, 2023) |
| ASSISTments 2012-13 skill builders | the measured quitting curve (Disclosure 15); the second corpus for item memory's short boost (Disclosure 12) | the ASSISTments data terms of use, approved by WPI's institutional review board (<https://sites.google.com/site/assistmentsdata/termsofuseforusingdata>) | use for the purpose stated when the data were requested; commercial use is not mentioned, and the data were treated as for non-commercial research | giving the data to anyone else; any attempt to re-identify students (identifying information found must be deleted and reported). It also asks the user to agree that "my data and algorithms will be made public in my papers I publish" | Feng, Heffernan & Koedinger (2009) |
| XES3G5M | the size and duration of item memory's short boost (Disclosure 2) | MIT license (<https://github.com/ai4ed/XES3G5M>) | use, copying, modification and distribution, commercial included | no use is forbidden; copies must keep the copyright and permission notice. This release does not redistribute it all the same | Liu et al. (2023) |
| TIMSS 2023 Longitudinal, Grades 4-5 | the second source for the band of the value and achievement target (Disclosure 11) | IEA's copyright notice and terms (<https://timss2023.org/longitudinal/data/>; <https://www.iea.nl/data-tools/using-study-materials>) | non-commercial, educational and research use | commercial exploitation; distribution, redistribution, reproduction or transmission without IEA's written permission. It requires the acknowledgement quoted below | International Association for the Evaluation of Educational Achievement & TIMSS & PIRLS International Study Center (2026) |
| EdNet KT1 (not used) | none: no setting or target is derived from it (Disclosure 1) | Creative Commons Attribution-NonCommercial 4.0 (<https://creativecommons.org/licenses/by-nc/4.0/>) | sharing and adapting for non-commercial purposes, with attribution | commercial use | Choi et al. (2020) |
| LearnerSim's target registry | the published findings the simulator is tuned to, diagnosed with and held out against (Section 4.3) | this release's own record, under CC BY 4.0 (Section 9) | any use, with attribution | nothing beyond attribution | this release |
| The release's aggregates | the flight aggregates (Table 6) and E3's aggregates under the benchmark's protocol (Tables 7 and 8) | this release's own outputs, in the code package (Section 9) | any use under the release's licenses, with attribution | nothing beyond attribution | this release |

*Each entry is taken from the program's register of data sources and from the governing protocol of this release.
"As above" repeats the row above. The KDD Cup 2010 rules page has no clause on the use of the data. The ASSISTments
2012-13 dataset pages also ask users not to share problem text, which this release does not hold.*

TIMSS 2023 Longitudinal is acknowledged in the form IEA requires: "SOURCE: IEA's Trends in International Mathematics
and Science Study - TIMSS 2023 Longitudinal Copyright (c) 2026 International Association for the Evaluation of
Educational Achievement (IEA). Publisher: TIMSS & PIRLS International Study Center, Lynch School of Education and Human
Development, Boston College."

**EdNet (Disclosure 1).** No setting of the simulator and no target it is calibrated or scored against is derived from
EdNet KT1 (Riiid; licensed CC BY-NC 4.0). EdNet appears in the program's records only as report-only evidence beside a
process model, as one bound of a quitting curve that has not been applied, and as a candidate source for future targets.
Its license forbids commercial use and contains no term about model training. Any later setting or target derived
from EdNet will be listed here before the version that uses it is released.

### 7.6 Conflict of interest

The author works with the Learning Design Alliance (LDA), which also builds learning authoring software. The model's
settings, code and records are published in full, and the test flights were registered and their code checked
before any held-out data were read. The AI system that carried out the research and writing is made by Anthropic; no
Anthropic model is among the models compared in this paper.

## 8. Conclusion

Version 1 shows that 29 processes of learning, from forgetting and misconceptions to goals, help-seeking and how an
answer is observed, drawn from literatures that rarely test their accounts against one another, can be stated
precisely enough to run together on simulated learners, each with its sources, its rivals and its certainty recorded. Calibrated together on version 1's base and read again on the release base of version 1.1.0, they reproduce 27 of the 28 tuned
findings the calibration scores within the bands the target registry records, and the direction of six of the eight
scored designs with a published answer. They do not reproduce an advantage for spacing at equal dose or the absence
of a benefit from productive failure, and their forgetting over long gaps has the wrong shape: a course loses too much
of its gain over six months or more, and a skill in review too little over 60 days or more, a tuned target outside its band that
the count of 28 leaves out. On version 1's base they
missed 12 of the 37 held-out findings that have a band. No process model has yet been calibrated or separated from its
rivals inside the simulator. The knowledge-tracing model, in
the form that flew and after failing its first flight and being fixed, predicted the drop in accuracy after a break on
learners it had never seen, which the published models scored beside it did not; version 1's default form of
forgetting, adopted after the flights, has not flown.

The value of the specification is that its uncertainty is explicit. It says which parts of learning theory can be
simulated, which settings rest on measurement and which on judgement, which findings the combined account cannot yet
produce, and what data or checks each process model needs next. Later versions will be judged against this record.

## 9. Data, code and provenance

The simulator is public in the LearnerSim repository, and the release file cites every simulator file the analyses
ran at one commit, 0119d08. It cites the 1.1.0 release base and the revised target registry that version 1.1.0
scores against (Sections 4.3 and 5.2) at a later commit, 650ff54, with the checksum of each of the registry's files and
the base's digest. The repository was first published at f95eea9. Between f95eea9 and 0119d08, the world ensemble's
script changed so that it runs from the repository's own files, and the rest changed only the repository's website and
its prose, which the release cites for nothing but the model explorer, whose data did not change. Between 0119d08 and
650ff54, the changes the release relies on are recorded as the simulator's decision records D0063 to D0073 at 650ff54; the last change before it, to the off-by-default switch of Section 7.2, leaves the simulator's output with the switch off unchanged. The release ships copies of the files this paper cites as a package (`code/`); the package is
not a runnable simulator on its own. Its code is under the MIT license, and this article, the report, the release
records and the documentation are under the Creative Commons Attribution 4.0 International license (CC BY 4.0). The
release also ships the records the paper describes, under CC BY 4.0: the process-model registry, the settings registry, the target registry with its evidence grades, the decision
records of the final calibration and the registry fixes (the simulator's decision records D0029 to D0034), and the
simulator's disclosures. The other decision records that define the version 1 base, and the audit of the settings'
provenance behind Disclosure 4, are in the LearnerSim repository at that commit. It also ships the flight
results as aggregates, the knowledge-tracing model's results under the knowledge-tracing benchmark's protocol as
aggregates, the outputs of the final calibration, the fingerprint run and the rival sorts, a script that
reruns each analysis and compares its output with the published one (`reproduce.py`), and its guide (`REPRODUCE.md`).

No corpus is redistributed. Table 1 says where each one can be obtained under its provider's terms, and the release
file records the location and checksum of every file the analyses read. The simulator itself reads no data, so every
simulator result can be recomputed from the code and the seeds alone. The flight results are shipped as aggregates.
The scripts that ran and scored the three flown tests (flight 1, its re-flight and flight 2) are in the LearnerSim
repository (`model/flights/`, with flight 2's driver and scorer in `model/`). They are the scripts that flew, with the three kinds of
change that folder's README sets out: two of flight 2's secondary rivals, which this release does not publish, are left
out of its secondaries script; E3 is the simulator's own estimator with the forgetting term that flew, which gives the
same predictions bit for bit on synthetic answer logs; and outputs go to scratch folders, and the re-flight's gates,
which read records that are not published, give way to a reproduction mode for its spent half (`--reproduce`). The
scripts compute E3's prior-only arm as it flew. A
rerun of flight 1 from these scripts reproduced its published aggregate. A rerun of the re-flight reproduced its
published aggregate apart from the prior-only arm, which that rerun did not yet compute; the arm, rerun on its own
from the same scripts, reproduced its published scores (`REPRODUCE.md`). A reader who obtains the KDD Cup 2010 files from DataShop can rerun flight 1 and the
re-flight from that code. Flight 2 read its held-out half once and its scorer refuses a second read, so its reading is
not rerun; its scorer can be run on the spent runs of flight 1 and the re-flight. Its secondary rivals were trained
with the knowledge-tracing benchmark's code, which is not part of the simulator, so their predictions cannot be
regenerated from it. The knowledge-tracing model's results under that benchmark's protocol (Tables 7 and 8) were
fitted with the same code, which is not in the code package either; their aggregates, computed from the benchmark's per-job
records in the way the benchmark computes its published rows, ship with the code that computed them. For the form that
flew, the per-job records do not ship, so a reader can check its aggregates against their checksum and the printed cells
against the aggregates, but cannot rebuild the aggregates. For version 1's form, the per-job records (each fit's AUC,
log loss and counts, and each floor's reading) ship with the script that collects them, so its aggregate can be rebuilt.

Several disclosures in Section 7.3 report readings made on bases before version 1, with the program's development
simulator. The records behind the judgement screen's influences (Disclosure 4) and the readings of
Disclosures 14, 22, 24 (the share of wrong answers that are systematic), 28 and 31 ship as aggregates, with the scripts
that wrote them and that state their registered rules, under `code/studies/simulation/whole-model/`. The scripts need
the development simulator, which is not packaged, so they do not run from the package. Other development readings in
the disclosures are reported from records that are not shipped.

**Reproducing the results.** Each result in this paper was produced by one registered analysis. The simulator's
analyses are scripts in the public repository LearnerSim. Each was run at an earlier commit of the simulator's
development, and the release file cites each at 0119d08, where every output is unchanged except the appendix of process-model entries, which was regenerated four times: after two sentences of the
registry's prose were reworded; after one setting's record was corrected, which changed only the checksum the appendix
records for the settings registry; when its headings and introduction were reworded to say "process model" and
"entry"; and at f95eea9, when the prose of one entry (state estimation) was reworded, which also changed the checksum
the appendix records for the process-model registry. No other value in its tables changed. Before the repository was
published, the last change was to the model explorer alone (and to the appendix's wording): its plain labels for the
parts of the school day, its definition of every symbol in the step equations, and the words "process model" and
"knowledge component" where it had said "component". Publishing the repository reworded prose in the registries, the
records and the scripts' comments, and changed some scripts' code, beyond the flight scripts' changes above, in ways that
change no count, setting or output this paper prints. After the repository was published at f95eea9, one script changed before 0119d08: the world ensemble's first stage,
which copies the 22 simulator files the ensemble runs, now takes them from the repository's own files instead of from
a commit of the development history that the public repository does not hold. Of the 22 files, 18 are byte-identical
to the run's copy. Three differ in content: the world's definition, which adds settings that are off by default, and
the two files of the design evaluator, which now take the same evidence levels from a file of their own; and that file
takes the place of the program's board file. The
copy is equivalent to the run's: rerun from it, the stages that check the copy (its check, trace and corners stages) reproduce their published
outputs. The record of the copy that this stage writes therefore differs from the published record by design (the commit it names, the source,
and the evidence-level file the copy holds in place of the program's board file). The model explorer moved within the
repository and its styling changed; its data are the same at both commits. Figures 1 and 2 and the
report's interactive versions of them read the explorer at 0119d08. Two of the scripts hold later additions at
0119d08: the calibration script holds the post hoc constrained refit (Section 4.4), and the split-half re-read of the
rival sort an amendment to one of its floor checks. The outputs that the paper prints from are shipped, unchanged, in the code package under
`code/studies/simulation/learnersim-v1/`, at the same paths as in that repository, except that from version 1.1.0 the
28 shipped files that hold the value or band of a held-out target kept for later registered tests are redacted copies:
those entries are removed (`code/SEALED.json` lists the files and the targets), and `reproduce.py` removes them from a
rerun's output in the same way before comparing it. `reproduce.py` has one step for
each analysis. A simulator step checks out LearnerSim at the recorded commit, runs the analysis as the release
file records it, and compares each output, byte for byte, with the shipped copy; `REPRODUCE.md` lists the values
set aside, such as the wall-clock times the world ensemble's stages record and the paths of the checkout. A rerun of
the full ensemble compares the files its stages write; two published files made from them after the run (a summary and
a compacted record of the jobs) are checked against their checksums instead. Its later stages size their design from the measured times, so they rerun the published design
only on a machine fast enough to fit its 344 points in the registered budget; on a slower one the step says the result
is not comparable. The steps that read the registries,
rebuild the appendix and run the simulator's fast check take seconds or minutes. The calibration, the fingerprints, the
rival sort, the design advice and the world ensemble take hours each, and run only when asked for; the world
ensemble's first four stages, which copy the simulator and check the copy, take minutes and are a step of their own. The KDD Cup 2010
files cannot be redistributed, so one flight step checks the published aggregates against the checksums in the release
file, and a second, given the reader's own copies of the files, reruns flight 1 and the re-flight from
LearnerSim, compares each output with its published aggregate, and runs flight 2's scorer on the two spent
runs; it takes about 16 core-hours.
Each research question also has a notebook that recomputes most of its printed numbers from the shipped outputs, with
no data and no simulator run (Table 9 says which). Table 9 maps each result to its analysis, its step and its notebook.

| Result | Analysis (script) | `reproduce.py` step | Notebook |
|---|---|---|---|
| Table 2; the settings counts (Section 5.1); the target counts of version 1.0.0's registry (Section 4.3) | the process model, settings and target registries (`model/mechanisms_registry.py`, `constants_registry.py`, `target_registry.py`) | `registries` | `rq1-components` |
| The release base and its identity check (Section 4.4) | the fast check (`checks/fast_tier.py`) | `fast-tier` | none |
| The tuned rows and the known answers on the version 1 base (Sections 4.4 and 5.2) | the joint calibration (`model/diag/final_calibration.py`) | `final-calibration` | none |
| The tuned rows and Table 3 on the 1.1.0 base (Sections 5.2 and 7.2) | the re-read of the final calibration's readouts on the 1.1.0 base (`code/studies/simulation/release-1-1-0-reread/reread.py`, run with LearnerSim at e136119, an earlier commit whose release base is the one 650ff54 holds, with the same digest) | `release-1-1-0-reread` | `rq2-calibration` (Table 3; no notebook recomputes the tuned rows on either base) |
| Tables 3b and 3c and the counts of the revised target registry (Sections 4.3 and 5.2) | the re-scoring (`code/studies/simulation/whole-model/out/release-next/rescore_3b3c.py`, from the readings on the 1.1.0 base and the target registry at version 1.0.0 and at 650ff54; and from both bases' readings at e136119) | `table3b-rescore` | none |
| The tuned targets against prediction intervals, Table 3d (Section 5.2) | the recount (`code/studies/simulation/pi-band-recount/pi_band_recount.py`, from the readings on the 1.1.0 base and the target registry at e136119) | `pi-band-recount` | none |
| The long-gap retention, the dosed battery and the one-day-referenced retention on the 1.1.0 base (Section 7.2) | the consolidation study (`code/studies/simulation/consolidation/consolidation.py`, its arm BASE, with the switch off, on LearnerSim at the commits its README names; the retention band from `code/studies/models/e3-gap-decomposition/out/bands-1d.json`) | none (shipped as records; `REPRODUCE.md`) | none |
| MF_longgap_drop's source estimate, band and spent-seed mean (Abstract, Changes in version 1.1.0, Section 7.2) | LearnerSim decision D0072's tables, read at 650ff54 (`code/studies/simulation/whole-model/out/release-next/d0072_rows.py`) | `d0072-rows` | none |
| The held-out read and the fingerprints (Section 5.2) | the discrimination audit (`model/discrimination_v2.py`) | `fingerprints` | `rq2-calibration` (the held-out read) |
| The rival sort (Section 5.3) | the rival sort (`model/diag/row417_e7_31.py`, `row425_split_half.py`, `row426_e7_variance.py`) | `rival-sort` | none |
| Table 4 | the design advice on the version 1 base (`model/diag/row26_b1_advice.py`) | `advice-b1` | `rq3-advice` |
| Table 5 and the ensemble's configurations (Section 4.5) | the world ensemble (`model/emulator/emulator_v6.py`) | `world-ensemble-quick` (the copy and its checks), `world-ensemble` | `rq3-advice` |
| Figure 3 (Section 5.4) | the figure script (`code/studies/models/e3-benchmark-protocol/figure_auc.py`, from Table 7's outputs; `--check` compares the PNG byte for byte) | none | none |
| Figures 1 and 2 (Section 4.1) | the figure script (`code/studies/simulation/learnersim-v1/explorer_figures.py`, from the release's extract of the model explorer; `--check` redraws both and compares them byte for byte) | none | none |
| The appendix of process-model entries | the appendix generator (`model/release/component_appendix.py`) | `component-appendix` | none |
| Flight 1, the re-flight and Table 6 (Section 5.4) | the flights' scripts (`model/flights/`, `model/score_flight2.py`); the published aggregates (`code/studies/simulation/flight-aggregates/`) | `flights` (checksums), `flight-reruns` (flight 1 and the re-flight rerun; flight 2's scorer on their spent runs) | `rq4-flights` (Table 6) |
| E3's row of Tables 7 and 8 as flown (Section 5.4) | E3 as flown in flight 2 under the knowledge-tracing benchmark's protocol (`code/studies/models/e3-benchmark-protocol/e3_benchmark_protocol.py`, from the benchmark's per-job records) | `e3-benchmark` (checksum) | `rq4-flights` |
| Version 1's form of E3 in Tables 7 and 8 and Figure 3 (Section 5.4) | version 1's form of E3 under the knowledge-tracing benchmark's protocol on EDM Cup 2023 (`code/studies/models/state-estimator-benchmark/e3v1/collect.py`, from the per-job records in `code/studies/models/state-estimator-benchmark/out/e3v1-edmcup/push/`; its fits ran in the benchmark's harness, which is not packaged) | `e3v1-edmcup` (checksum and rebuild) | none |

*Table 9. Where each result can be recomputed. Script paths are in the LearnerSim repository, except the flight aggregates',
the re-read's, the re-scoring's, D0072's tables', the recount's, the consolidation study's, the one-day band's and E3's benchmark rows',
which are in the code package; the outputs the simulator's scripts wrote are in the code
package under `code/studies/simulation/learnersim-v1/`. `REPRODUCE.md`, beside the release file, says what
each step needs and how long it takes.*

## Glossary

The terms this paper defines, in the words of their definitions in the text.

- **ablation**: A run of the simulator with one process model, or one part of it, switched off, to see what changes.
- **AUC**: The probability that a model gives a randomly chosen correct answer a higher predicted chance than a randomly chosen wrong one; 0.5 is chance and 1 a perfect ranking.
- **band**: The range of values within which the simulator's reading counts as reproducing a target's finding, set from the published source before the simulator's value is read.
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
- **held-out target**: A target set aside from fitting; it can test the model only if no choice that shaped the model could have depended on it (rule (iv) of the inference stance; Disclosure 24 names two that the final calibration used).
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
- **rung**: A process model's level of certainty on a ladder of seven, from stated to robust; each rung needs the evidence for every rung below it.
- **seed**: The number that starts the simulator's random number generator and so fixes every chance event in a run.
- **soft**: An evidence grade: evidence that is usable but less certain.
- **spent seed**: A seed whose runs have already been read during development, so a result on it cannot test the model.
- **subsystem**: A set of process models that work together to produce one kind of behavior and are tested together; the flight plan defines ten.
- **support tier**: A coarse label in each process model's entry for what its settings rest on: direct (a test on data), inferred (the literature and judgement), or not yet established.
- **T**: The drop in accuracy after a break of a day or more that a model did not predict: how much worse learners answered than the model expected on their first answers after the break; zero means no unpredicted drop.
- **target**: A published finding the simulator must reproduce, recorded with its source, estimand, band, evidence grades, ages and role.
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
- Section 5.2, RQ2: what the calibrated model reproduces and what it misses: the fingerprint rule and its detection floor.
- Section 5.3, RQ3: rivals and the stability of the design advice: the simulator's g and its interval.
- Section 5.3, RQ3: rivals and the stability of the design advice: the rule that sorts a rival against the advice.
- Section 5.4, RQ4: the knowledge-tracing model on held-out learners: the answer subset U.

## AI use

I, David Porcaro, conducted this research over about 3 months of nearly daily conversation with Claude Code.  It started as an initial question asking if public datasets could help us understand what percentage of learning was attributable to different mechanisms.  Over the course of the next two weeks, I added every learning theory or principle or mechanism I could think of.  I then co-designed the learning model with Claude Code, and began testing it against published targets.  I added research and datasets I was aware of, and responded to accessing, reviewing and supplying research articles for reference.

Over the course of this it was clear what we needed was a robust theory simulator, not unlike those used in weather modeling. The goal quickly became "how do we use ground truth sensor, historic data, known theories and processes, and complex mathematical modeling to better forecast with less uncertainty".  This led me to learn about and explore different scientific simulation methods that Claude Code recommended, from various disciplines. 

As I asked Claude to conduct different studies, we jointly developed a research process for improving the simulator's mechanisms.  This included generating dashboards of information gained from different tests, how hill climbing vs changing hills improved our information, what processes were more or less effective, how to improve our reach and speed by parallelizing systems, accessing additional LLMs for reviews, and other process improvements. 

While the end goal of a highly calibrated model felt so distant for a field with as inexact metrics and reporting as education, I took inspiration from the Wright brothers' first flight.  We needed more ways to fail quickly and improve quickly.  We needed to break the systems into subsystems, build tests similar to balsa prototypes, wind tunnels, and system tests. And then we needed a test flight, even if it only kept us in the air for 12 seconds.  We could iterate from there.  Thus I led the agent to build a flight test process, including a series of checklists to prepare for and rehearse for regular bigger tests. This report is the result of that work.

## References

- Abel, M., Haller, V., Köck, H., Pötschke, S., Heib, D., Schabus, M., & Bäuml, K.-H. T. (2019). Sleep reduces the testing effect—But not after corrective feedback and prolonged retention interval. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 45*(2), 272–287. <https://doi.org/10.1037/xlm0000576>
- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004). An integrated theory of the mind. *Psychological Review, 111*(4), 1036–1060. <https://doi.org/10.1037/0033-295X.111.4.1036>
- Andrianakis, I., Vernon, I. R., McCreesh, N., McKinley, T. J., Oakley, J. E., Nsubuga, R. N., Goldstein, M., & White, R. G. (2015). Bayesian history matching of complex infectious disease models using emulation: A tutorial and a case study on HIV in Uganda. *PLoS Computational Biology, 11*(1), e1003968. <https://doi.org/10.1371/journal.pcbi.1003968>
- Babula, M., Bertch, W. J., Green, L. L., Hale, J. P., Mosier, G. E., Steele, M. J., & Woods, J. (2009). NASA standard for models and simulations: Credibility assessment scale. In *47th AIAA Aerospace Sciences Meeting including the New Horizons Forum and Aerospace Exposition*. American Institute of Aeronautics and Astronautics. <https://doi.org/10.2514/6.2009-1011>
- Backhaus, J., Hoeckesfeld, R., Born, J., Hohagen, F., & Junghanns, K. (2008). Immediate as well as delayed post learning sleep but not wakefulness enhances declarative memory consolidation in children. *Neurobiology of Learning and Memory, 89*(1), 76–80. <https://doi.org/10.1016/j.nlm.2007.08.010>
- Bailes, C., Caldwell, M., Wamsley, E. J., & Tucker, M. A. (2020). Does sleep protect memories against interference? A failure to replicate. *PLOS ONE, 15*(2), e0220419. <https://doi.org/10.1371/journal.pone.0220419>
- Baker, R. S. J. d., Walonoski, J., Heffernan, N., Roll, I., Corbett, A., & Koedinger, K. (2008). Why students engage in "gaming the system" behavior in interactive learning environments. *Journal of Interactive Learning Research, 19*(2), 185–224.
- Barton, M. A., & Lord, F. M. (1981). An upper asymptote for the three-parameter logistic item-response model. *ETS Research Report Series, 1981*(1). <https://doi.org/10.1002/j.2333-8504.1981.tb01255.x>
- Bauer, P., Thorpe, A., & Brunet, G. (2015). The quiet revolution of numerical weather prediction. *Nature, 525*(7567), 47–55. <https://doi.org/10.1038/nature14956>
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
- Käser, T., & Alexandron, G. (2024). Simulated learners in educational technology: A systematic literature review and a Turing-like test. *International Journal of Artificial Intelligence in Education, 34*(2), 545–585. <https://doi.org/10.1007/s40593-023-00337-2>
- Kennedy, M. C., & O'Hagan, A. (2001). Bayesian calibration of computer models. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 63*(3), 425–464. <https://doi.org/10.1111/1467-9868.00294>
- Khajah, M., Lindsey, R. V., & Mozer, M. C. (2016). How deep is knowledge tracing? In *Proceedings of the 9th International Conference on Educational Data Mining* (pp. 94–101). <https://www.educationaldatamining.org/EDM2016/proceedings/paper_144.pdf>
- Koedinger, K. R., Carvalho, P. F., Liu, R., & McLaughlin, E. A. (2023). An astonishing regularity in student learning rate. *Proceedings of the National Academy of Sciences, 120*(13), e2221311120. <https://doi.org/10.1073/pnas.2221311120>
- Kornell, N., Hays, M. J., & Bjork, R. A. (2009). Unsuccessful retrieval attempts enhance subsequent learning. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 35*(4), 989–998. <https://doi.org/10.1037/a0015729>
- Kuepfer, L., Niederalt, C., Wendl, T., Schlender, J.-F., Willmann, S., Lippert, J., Block, M., Eissing, T., & Teutonico, D. (2016). Applied concepts in PBPK modeling: How to build a PBPK/PD model. *CPT: Pharmacometrics & Systems Pharmacology, 5*(10), 516–531. <https://doi.org/10.1002/psp4.12134>
- Latimier, A., Peyre, H., & Ramus, F. (2021). A meta-analytic review of the benefit of spacing out retrieval practice episodes on retention. *Educational Psychology Review, 33*(3), 959–987. <https://doi.org/10.1007/s10648-020-09572-8>
- Leahy, W., & Sweller, J. (2005). Interactions among the imagination, expertise reversal, and element interactivity effects. *Journal of Experimental Psychology: Applied, 11*(4), 266–276. <https://doi.org/10.1037/1076-898X.11.4.266>
- Lempert, R. J., Groves, D. G., Popper, S. W., & Bankes, S. C. (2006). A general, analytic method for generating robust strategies and narrative scenarios. *Management Science, 52*(4), 514–528. <https://doi.org/10.1287/mnsc.1050.0472>
- Leutbecher, M., & Palmer, T. N. (2008). Ensemble forecasting. *Journal of Computational Physics, 227*(7), 3515–3539. <https://doi.org/10.1016/j.jcp.2007.02.014>
- de Lima, N. K., & Jaeger, A. (2020). The effects of prequestions versus postquestions on memory retention in children. *Journal of Applied Research in Memory and Cognition, 9*(4), 555–563. <https://doi.org/10.1016/j.jarmac.2020.08.005>
- Lindsey, R. V., Shroyer, J. D., Pashler, H., & Mozer, M. C. (2014). Improving students' long-term knowledge retention through personalized review. *Psychological Science, 25*(3), 639–647. <https://doi.org/10.1177/0956797613504302>
- Liu, Z., Liu, Q., Guo, T., Chen, J., Huang, S., Zhao, X., Tang, J., Luo, W., & Weng, J. (2023). XES3G5M: A knowledge tracing benchmark dataset with auxiliary information. In *Advances in Neural Information Processing Systems 36* (pp. 32958–32970). <https://doi.org/10.52202/075280-1429>
- Long, T., Liu, Y., Shen, J., Zhang, W., & Yu, Y. (2021). Tracing knowledge state with individual cognition and acquisition estimation. In *Proceedings of the 44th International ACM SIGIR Conference on Research and Development in Information Retrieval* (pp. 173–182). <https://doi.org/10.1145/3404835.3462827>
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
- Stamper, J., Niculescu-Mizil, A., Ritter, S., Gordon, G. J., & Koedinger, K. R. (2010). *Algebra I 2006-2007 and Bridge to Algebra 2006-2007* [Challenge data sets]. KDD Cup 2010 Educational Data Mining Challenge. <https://pslcdatashop.web.cmu.edu/KDDCup/>
- Sun, R. (2009). Motivational representations within a computational cognitive architecture. *Cognitive Computation, 1*(1), 91–103. <https://doi.org/10.1007/s12559-009-9005-z>
- Taylor, K., & Rohrer, D. (2010). The effects of interleaved practice. *Applied Cognitive Psychology, 24*(6), 837–848. <https://doi.org/10.1002/acp.1598>
- Tetzlaff, L., Simonsmeier, B. A., Peters, T., & Brod, G. (2025). A cornerstone of adaptivity: A meta-analysis of the expertise reversal effect. *Learning and Instruction, 98*, 102142. <https://doi.org/10.1016/j.learninstruc.2025.102142>
- VanLehn, K., Ohlsson, S., & Nason, R. (1994). Applications of simulated students: An exploration. *Journal of Artificial Intelligence in Education, 5*(2), 135–175.
- Vernon, I., Goldstein, M., & Bower, R. G. (2010). Galaxy formation: A Bayesian uncertainty analysis. *Bayesian Analysis, 5*(4), 619–669. <https://doi.org/10.1214/10-BA524>
- Vogelsberger, M., Marinacci, F., Torrey, P., & Puchwein, E. (2020). Cosmological simulations of galaxy formation. *Nature Reviews Physics, 2*(1), 42–66. <https://doi.org/10.1038/s42254-019-0127-2>
- Wang, C., Ma, W., Zhang, M., Lv, C., Wan, F., Lin, H., Tang, T., Liu, Y., & Ma, S. (2021). Temporal cross-effects in knowledge tracing. In *Proceedings of the 14th ACM International Conference on Web Search and Data Mining* (pp. 517–525). <https://doi.org/10.1145/3437963.3441802>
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

The appendix covers 31 entries: the 29 process models of Table 2 and two switches added for version 1 and left off by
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
