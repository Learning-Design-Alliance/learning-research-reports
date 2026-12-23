"""
The whole learner model as one simulator, for the Phase 1 pattern check (PREREGISTRATION.md).

Every equation of the learner model's specification is here once, so that the patterns in
`patterns.py` emerge from one world rather than from a model built for each. No corpus is read.

**Learners.** Capacity b (working memory and speed: develops with age, is not learned), traits pi
(conscientiousness), home h, out-of-school familiarity x with three kinds of setting, and for each of
48 components a stable level theta, below a limit. Six domains of eight components: maths, science,
verbal, history are taught; chess and typing are isolated and used only by the far-transfer branch.
Each learner also has per-domain self-concept beta and value v, a daily state tau, item memory (a
fast trace lasting days and a slow trace built by successful retrieval), and chunks.

**Domains overlap through membership, not nesting.** Omega (components x domains) puts each
component in its own domain and some in others: three science components also in maths (quantitative
tools), three history components also in verbal (reading sources), and argument components shared by
science and history. Coupling is M = scale * (Omega Omega^T + M0) with a zero diagonal and spectral
radius C_COUPLING; M0 is a weak coupling among all components (shared processes).

**Growth (mutualism).** At rest mutualism gives theta = K + M theta (van der Maas et al. 2006), so
each component grows towards an effective limit L = K + M theta: its own limit K raised by the levels
of the components it is coupled to. Growth per school day is intrinsic r * theta * (1 - theta/L) plus
practice; forgetting acts only while a component is unused (v4). Ability enters a response on a log scale, A(theta) = 1.6 log(theta/0.6),
because levels at rest can sit several times above K when coupling is strong.

**Practice.** Each attempt trains the components the item needs, by G * effort * exp(-GAMMA_L *
overload) * (1 - theta/L). Overload = unautomated elements + 0.3 * automated elements - capacity.
High assistance removes two unautomated elements (worked steps) but halves practice on elements the
learner has already automated (redundant reading in place of practice).

**Chunks.** Tasks bind components in hyperedges. When every component of a hyperedge is past
CHUNK_LEVEL of its limit and the learner has practised them together CHUNK_COUNT times, they become
one element for that learner: the item then poses one automated element and its level is their mean.

**Response.** eta = A(C) - delta + memory + idiosyncratic(learner, item) + ZETA * tau -
GAMMA_R * overload + context familiarity (rich tasks) + support, with C = 0.5 min + 0.5 mean over the
item's elements at the learner's grain. A very low tau is a rapid guess (p = 0.25, no learning).

**Beliefs.** Weekly, self-concept moves towards the learner's standing in their class in that domain
and away from their standing in other domains (internal/external comparison); value follows
self-concept; effort follows value, conscientiousness and the class's incentives.

**Practice.** Each school day, in each taught domain: two attempts, two more if yesterday's accuracy
was below 0.55 (a mastery policy), plus optional attempts that rise with conscientiousness. A
component is introduced every 45 school days; 70% of short practice is on the newest, 30% review; a
composite item is chosen 30% of the time once its hyperedge is taught.

Parameters are set by judgement before the first run (v0) and are not tuned to the patterns.

**v1 structural changes** (each prompted by a v0 failure; see README):
- Lessons. When a component is introduced, each learner learns from the lesson before practising, by
  G_LESSON * rate * (L_k / mean L_k) * (1 - theta/L): what they already know in coupled components
  prepares them to learn it (prompted by P1 and P2: v0 had no way for existing knowledge to help
  learning something new).
- Learning rate. rate = exp(RATE_B * b + RATE_V * mean value) scales lesson and practice gains:
  capacity sets how fast expertise is gained (Stern 2017), and motivation, which follows self-concept,
  lets a learner's standing drift (prompted by P7b: in v0 old data predicted as well as recent).
- Elements inside a component. An unmastered component poses 1 + E_INNER * (1 - theta/L) elements,
  as in a separate study (prompted by P4: in v0 a novice was never overloaded).

**v2 structural changes** (each prompted by a v1 failure; see README):
- Self-concept compares by distance (dimensional comparison theory, Moller & Marsh 2013): a learner
  contrasts each taught domain with the other family (maths and science against verbal and history)
  and assimilates with its near partner (prompted by P2: with four subjects compared equally, maths
  and verbal self-concepts both subtracted science and history and so moved together).
- State that day persists. Effort has a learner-level part that carries over from day to day with a
  half-life of EFF_HALF school days (fatigue, other priorities, threat last for days), beside
  the daily part (prompted by P7b and P8: with independent days nobody's standing drifted).
- Settings are many. Each rich task is set in its own setting, and each learner has their own
  experience of each of N_SETTINGS settings (prompted by P5: a rich task averages many components,
  so component levels alone cannot make person x task large).

**v3 structural changes** (each prompted by a v2 failure; see README):
- Task-class knowledge. Each learner knows how to do each of N_TASK_CLASSES kinds of whole task (the
  procedure, materials and how the parts fit): psi, standard normal at the start (experience outside
  school), fixed since S1 (2026-11-02: the weekly growth, G_TASK x rate with every learner on the same class each week,
  added a person-level term and could not create class-specific experience; G_TASK still sets it). It acts as a chunked
  schema for the task: it scales the unautomated elements a rich task poses by 2 / (1 + exp(psi))
  (v3b; v3 added psi to the score directly and left load, a person-level term, dominating). A long task can also take an early wrong turn,
  with a chance that falls as the learner's level and task-class knowledge rise (prompted by P5).
- Mixed strategies. A learner uses the chunked strategy on a composite item with probability
  s = 1 / (1 + exp(-8 (readiness - 1))), readiness = (lowest share of limit / CHUNK_LEVEL) *
  min(1, practice together / CHUNK_COUNT); the chunk counts as formed when s first reaches 0.5
  (prompted by P10: an instant switch has no period of mixed performance).
- Retrieval effort (v3; replaced by stability in v4). A successful retrieval adds MEM_SLOW_MAX * (1 - p) to the durable item trace, p
  being the chance it would succeed, so hard retrievals build lasting memory and easy repeats build
  little; restudy adds MEM_STUDY * (1 - p) (Pyc & Rawson 2009; prompted by P7a and P9).
- Engagement episodes. A learner-level engagement state with a half-life of ENGAGE_HALF_LIFE weeks
  moves both effort and learning rate (prompted by P7b and P8: standing still did not drift).

**v4 forgetting, from the programme's evidence and a literature review**
(a literature note, H2-forgetting-literature.md):
- Item memory has two stores. A short boost MEM_FAST fading with e-folding MEM_FAST_DAYS (its setting's reason joins when its source study is
  published, D0004), and a
  stability S in days with power-law retrievability R = (1 + F t / S)^-C (FSRS form, R(S) = 0.9). A
  first successful retrieval sets S = S0; each later success multiplies S by
  1 + G_STAB * S^-S_EXP * (exp(R_EFF * (1 - p)) - 1), p being the chance it would succeed, so easy
  repeats add little and effortful ones add much (FSRS; Pyc & Rawson 2009); a failure halves S. In skill
  items the durable store adds at most MEM_DUR logits: the lasting gain from practice lives in the
  component, not the item. The v0-v3 slow trace (MEM_SLOW_*) is gone.
- Components forget only while unused. The learned gain above a floor shrinks hyperbolically with
  calendar days since the component was last practised or taught, losing half in KC_HALF days (about
  6.5 months: Tatel & Ackerman 2025); the floor is the higher of the starting level and FLOOR_FRAC of the
  highest level reached. The v0-v3 flat FORGET per school day is gone.
- The domain level has no decay of its own; it follows its components. A summer break of SUMMER_DAYS
  calendar days separates the two school years.

**v5a: cognitive core** (V5-DESIGN.md parts A-E; reviews I3 and J3; patterns registered first):
- Response times. Each attempt takes seconds from its route: worked out (a base plus time per
  element, falling with practice on the component) or the chunked route (fast); low effort shortens
  it (rushing); a rapid guess takes 2-5 s; a hint adds time.
- Transitions as a second route. Each learner-hyperedge is undiscovered until a discovery event, whose
  chance per composite attempt rises with readiness and after a failure (an impasse). After discovery
  the chunked route is chosen with probability pK, which takes over logistically with use; the new
  route starts less accurate (proficiency PROF0, rising with use), so its arrival can dip performance.
  (Row 407's R407_NEW, off by default: no dip; the new route pays in time instead.)
  A chunk counts as formed when pK reaches 0.5.
- Attachment. A lesson attaches to anchors: coupled components weighted by how recently they were
  used. The lesson is encoded with probability ENC_FLOOR + (1 - ENC_FLOOR) * sigmoid(ENC_K (A -
  ENC_MID)); an unencoded lesson gives G_UNANCHORED of the gain; anchored knowledge forgets more
  slowly (half-life KC_HALF * exp(BETA_LAMBDA (A - ENC_MID))).
- Misconceptions. MIS_PER_DOMAIN components per taught domain carry an intuitive misconception, held
  by MIS_PREV of learners at a strength mu. On a trap item the misconception answers instead of the
  correct schema with probability sigmoid(MIS_K (mu - share of limit)); feedback on a trap error
  weakens mu in proportion to the correct schema's strength, never below MIS_FLOOR of its peak. A
  lesson met with a stronger misconception than anchor strengthens the misconception (a hybrid) and
  halves the lesson's gain.
- Task profile. Each item has extraneous elements (adding load), a format (multiple choice has a
  guessing floor of 0.25) and, on misconception components, may be a trap.
- Zone of proximal development. Before answering, a learner may ask for a hint when success looks
  unlikely; a hint removes two unautomated elements, supplies knowledge worth HINT_BOOST logits (v5a2:
  in v5a a hint only lowered load, and hint-only AI did not raise practice) and keeps HINT_GEN of the learning; a hinted
  attempt that still fails ends in a bottom-out answer, which teaches nothing. AI support (for the
  registered experiment): answer-giving (correct 95% of the time, no learning) or hint-only (as a hint).
  COPY_NO_RETRIEVAL (adopted 2026-11-01 after review; 0 restores the defect): a handed answer (support
  ANSWER_AI: the answer AI, a friend who answers, intrusive parent help) is also not a retrieval: no
  stability, spacing, span or day-success credit, and it does not count in prac_n.

**v5b: goals behind behaviours** (V5-DESIGN.md parts F-G; review I2; patterns registered first):
- Each learner has, per domain, four achievement goals: mastery-approach, performance-approach,
  performance-avoidance, work avoidance. Each is a stable part (correlated across goals, shared across
  domains with a domain deviation) plus a weekly state. A week of low standing in class lowers
  mastery-approach and raises performance-avoidance; the class's mastery and performance climates
  pull the goals; classmates' work avoidance spreads.
- Goals act through behaviour: effort rises with mastery and falls with work avoidance; help requests
  rise with mastery and fall with performance-avoidance; gaming comes in bursts (mean GAME_BURST
  attempts) started by low value for the domain, frustration and low prior level, not by
  performance goals; careless errors strike on automated skills, more under performance-approach;
  assigned work is left undone with work avoidance and performance-avoidance, less with mastery;
  answer harvesting (answering wrong on purpose to be shown the answer) rises with work avoidance and
  performance-approach and falls with mastery. Gamed and harvested attempts teach nothing.
- v5b2: every motivation-to-behaviour link is multiplied by GOAL_SCALE = 0.3, one factor calibrated on
  G1 (v5b's links made every goal-behaviour relation 2-4 times its real size and set off a loop
  between value, gaming and self-concept). G1 is a calibration target from v5b2; the rest are tests.

**v5c: other agents** (V5-DESIGN.md part H; reviews J1, J2; patterns registered first):
- Monitoring (prompted by v5b's H1). A learner judges their chance of success as
  sigmoid(m * logit(p) + 0.5 (1 - m)), with monitoring accuracy m = 0.3 + 0.7 sigmoid(2 z) rising with
  their level z in the domain: novices are poorly calibrated and overconfident. Help requests and
  confidence in discussion use this judgement, not the truth.
- Dispositions (prompted by v5b's G2 and S1). Each learner has a stable propensity to game and to
  harvest answers, added to those behaviours' logits (spread GAME_DISP_SD, HARV_DISP_SD).
- Friends. Each learner has N_FRIENDS friends in their class, chosen by similarity of level.
- Peer help. A help request goes to the most able friend PEER_SHARE of the time. A friend who holds the
  misconception on a trap item passes it on; a friend who has automated the component and holds a
  mastery goal explains (knowledge supplied, the asker does the work, the helper learns by explaining);
  otherwise the friend gives the answer (no learning).
- Teachers. Each class's teacher knows each misconception with probability TEACHER_KNOWS and, for a
  taught component whose misconception they know, teaches against it weekly.
- Parents. A learner's parent helps with optional homework with probability rising with home
  resources; help is intrusive (gives answers) more often for learners with low prior level, otherwise
  supportive (hints).
- Discussion. Partners who disagree end on one answer: each takes the other's with probability
  sigmoid(SWITCH_K (own judged chance - partner's)). Partners who are both wrong reach the right answer
  together with probability CO_CONSTRUCT times their mean share of limit. Reaching the right answer
  through discussion teaches like a hint and weakens the misconception; adopting a wrong answer on a
  trap item strengthens it, as a misconception passed on in help does.

**v5c2** (prompted by v5c's M1, M3 and M4):
- Reasons, not only confidence. A partner's answer persuades through confidence and through the
  reason that comes with it: ARG * (s_other - s_self), where s is the share of limit on the component
  for a right answer (an understanding the partner can follow), MIS_ARG times the misconception's
  strength for a wrong answer on a trap item (plausible but less demonstrable; Laughlin & Ellis 1986),
  and 0 otherwise. A central source gives a bare answer (s = 0).
- Friendship is mutual and sociability varies. Each learner nominates Poisson(N_FRIENDS / 2, scaled by
  a sociability with spread SOC_SD) classmates by similarity; friends are those nominated either way.
  Help goes to a friend chosen with weight exp(HELP_SEL * share of limit on the component), not always
  to the most able one, so help is exchanged across components; a learner with no friends asks the
  teacher.

**v5c3** (prompted by v5c2's M2: with reasons, even pairs of similar level always converged on the right
answer, where children without feedback regress as often as they improve, Tudge 1992):
- A reason persuades only as far as the listener can follow it: the reason term is weighted by the
  listener's own share of limit on the component (demonstrability needs a shared conceptual system;
  Laughlin & Ellis 1986). Novices are moved by confidence; learners who partly understand, by reasons.

**v5d: belonging, identity and agency** (V5-DESIGN.md part J; review I2; patterns registered first):
- Belonging in each domain = the class's affordance (how far it offers membership) times
  sigmoid(appraisal) (Walton et al. 2023). The appraisal has a stable part and a weekly part pulled
  toward BS_TEACH * the teacher's support for the learner + BS_PEER * help received from friends that
  week + BS_REC * standing in class; for learners exposed to a stereotype about their group in that
  domain (STEREO_SHARE, maths and science), low standing costs BS_STEREO more (Walton & Cohen 2007;
  Good et al. 2012). Exposure is a feature of the setting, not a trait of a group.
- Identity with the domain's community moves slowly toward the belonging logit plus ID_REC * standing.
  It weights how far the class's goal climate pulls a learner's goals: 2 sigmoid(2 identity) - 0.5,
  so a learner with low identity moves away from the climate (rejection). Effort gains IDC * identity
  * yesterday's difficulty: difficulty read as identity-congruent raises effort, incongruent lowers it
  (Oyserman et al. 2006). Low belonging raises skipped work.
- Protest: on self-directed attempts, a deliberate wrong answer with logit PROT_BASE - PROT_K * belonging
  logit (behaviour code 4; teaches nothing).
- Agency: agentic engagement each week (mastery goal plus belonging) moves the teacher's support for that
  learner toward the class teacher's warmth + TS_AE * last week's agentic engagement (Reeve 2013).
  (row 222): its goal term and the who-explains gate carry scales (1 at the base) and default-off rivals
  (interest, efficacy, autonomy support, performance-approach; explaining as a probability), constants below ABL_GOALS.
- Class practices: a learner keeps a memory of the last MEMORY practices seen in classmates and adopts
  the more frequent, updating each day with probability rising with identity with the class (Centola
  et al. 2018); a peer norm per class (hide) says how far visible effort is penalised. When a board of
  the class's top answerers is shown, optional practice falls by exp(-VIS_COST * hide * chance of
  appearing on it) and rises with performance-approach for the rest (Bursztyn & Jensen 2015).

**v6a: levels of mastery, transfer span, discrimination** (V6-DESIGN.md parts L, T, D; reviews K3 and
L1; patterns registered first):
- Familiarity. Each learner and component has a familiarity f in [0, 1], raised by any exposure
  (FAM_G per attempt, FAM_LESSON per lesson, including being shown the answer) and forgetting while
  unused with FAM_HALF_X times the component's half-life. A multiple-choice item is answered by
  recall q or, failing that, by recognition: P = 0.25 + 0.75 (q + (1 - q) FAM_REC f).
- Learning depends on retrieval. An attempt's gain is multiplied by 1 for a success through recall and
  FAIL_LEARN for a failure (feedback still teaches) or a success through recognition alone.
- Levels. A share APPLY_SHARE of constructed short items are new instances away from the taught context
  (distance U(0.1, 0.5)); recall items sit at distance 0.
- Span. Each learner and component has a span (start SPAN0): how far from the taught context the
  learner sees that the component applies. An item is noticed with chance sigmoid(NOTICE_K (span -
  distance) + NOTICE_0). A success at distance widens the span (SPAN_G x distance); a lesson case adds
  SPAN_CASE; comparing cases adds SPAN_CMP; inventing with contrasting cases adds SPAN_INV.
- Discrimination. Neighbouring components in a domain have a similarity in [0, SIM_MAX]. When an item
  does not announce its component (review practice, tests), the learner picks the neighbour instead
  with chance similarity x sigmoid(-discrimination), and then answers wrong. Discrimination grows by
  DISC_G each time the choice is made, DISC_ERR times more after a wrong choice; it does not grow in
  blocked practice, where the block announces the component.

**v6a2** (prompted by v6a's LA, LC, LD, LE, TF and TG):
- Lures. Each multiple-choice item has a lure strength U(0, 1): how tempting its wrong options are.
  Recognition helps only against weak lures: P = 0.25 + 0.75 (q + (1 - q) FAM_REC f (1 - lure)).
- Retrieval effort. A success through recall teaches more the less likely it was:
  gain x (1 + RE_C (1 - p)) / (1 + RE_C / 2), p being the item's chance of success in its format.
- Noticing. Beyond the taught context the learner must first notice that the component applies:
  success x sigmoid(NOTICE_K (span - distance) + NOTICE_0), replacing v6a's graded penalty.

**v6b: attribution and persistence** (V6-DESIGN.md part A; review K4; patterns registered first):
- After an outcome on self-directed practice a learner explains it as ability, effort or strategy, or
  something external, by a softmax over: a style per domain (general part STYLE_GEN, domain part
  STYLE_DOM), a mindset (growth lowers ability causes and raises effort causes), their confidence before
  the attempt (an expected outcome gets a stable cause), the item's difficulty (hard items get external
  causes), the class's error climate (raises effort causes), and a self-serving bias SSB (successes
  internal, failures external; Mezulis et al. 2004).
- A failure put down to ability lowers self-concept (AB_BETA), raises performance-avoidance (AB_PAV) and
  lowers effort in the domain by HELP_TAU, decaying by HELP_DECAY a day (helplessness; Diener & Dweck
  1978). Effort or strategy raises effort by EFF_TAU. An external cause lowers value by EXT_VAL.
- Persistence. After each error a learner stops that domain's practice for the day with chance
  sigmoid(Q0 + Q_RUN x error run + Q_AB x [ability attribution] - Q_PI x conscientiousness
  - Q_MAP x mastery goal - Q_CLIM x error climate).

**v6c: knowledge in pieces** (V6-DESIGN.md part K; review K1; patterns registered first):
- Misconceptions are intuitive fragments (p-prims), N_PRIM per taught domain, each cued by one or more
  of the domain's misconception components (PRIM_OF_Q): a fragment shows up across topics.
- A fragment has a cueing priority for school framing and one for everyday framing. A share
  EVERY_SHARE of each misconception component's trap items is framed in everyday terms, and everyday
  framing cues the correct schema less (its share of limit counts CUE_EVERY times).
- Correction after a trap error, peers and discussion change the priority in the framing where they
  happen, with SPILL of the change in the other framing; a hybrid formed in a lesson is in school
  framing; a teacher who knows the misconception refutes it in both framings.

**v6c2** (prompted by v6c's KP-a and KP-g):
- School practice is school-framed: everyday-framed items appear only in tests and experiments.
- The intuitive answer is read out stably: each learner has one threshold per fragment and framing,
  drawn once, and the fragment answers when sigmoid(MIS_K (priority - cued share of limit)) exceeds
  it. Answers are consistent within a framing and can differ across framings.

**v7a: rival fixes for over-predictable learners** (set by RIVAL; PREREGISTRATION.md v7a):
- A. A test sitting draws on the learner's state that day (persistent state, engagement episode) and a
  shock shared by the sitting's items (TEST_SD).
- B. Test items sit at TEST_DIST from the taught context, so transfer spans enter tests.
- (v7k) Item memory: with feedback after an attempt, a failed retrieval is restudied, leaving stability
  of at least FB_S x S0 (errorful generation; Kornell, Hays & Bjork 2009).
- C. The learning rate drifts: an autoregressive term on the log rate (DRIFT_SD, half-life DRIFT_HALF
  days), unrelated to standing.

**v7b: adolescence** (review K5; PREREGISTRATION.md v7b; on only when w.adol is set, by adolescence.py):
- A cohort runs grades 3-8 as cycles of this two-grade year (new_cycle): motivation, beliefs, goals,
  belonging, identity, attribution and intuitions carry over; each new curriculum starts from a level
  set by the last cycle's attainment (CARRY); capacity keeps growing with age.
- Age = 8.5 + grades completed. Pubertal status P = sigmoid((age - onset) / P_WIDTH), onset normal
  (ONSET_MEAN, ONSET_SD).
- Peer weight (1 + P)(1 - RESIST_SLOPE x years past 14) multiplies classmates' work-avoidance pull and a
  pull of each learner's value toward their friends' (FRIEND_V).
- Stage-environment fit: the need for autonomy AUT_NEED0 + AUT_P x P, less what the class offers
  (AUT_ELEM in elementary classes, AUT_MS in a middle school), lowers value (FIT_V) and mastery goals
  (FIT_G) each week while positive.
- Teacher support feeds value (TV_W), more for learners below their class (LOW_W).
- Self-concept tracks standing plus an optimism that fades with age (OPT0 - OPT_SLOPE x (age - 8.5)),
  so value drifts down (a calibration on Scherrer & Preckel 2019).
- Entering a middle school (to_middle_school): classes re-formed by level (at random when
  MS_CLASSES=random, v7b2), friendships re-formed,
  teachers less warm (WARM_DROP) and offering less autonomy, climate moved from mastery toward
  performance (CLIM_SHIFT), teachers' knowledge of misconceptions redrawn.

**v7c: conceptual change by prevalence** (reviews K1 2.5, I3 5.4 and 6.2, L1; patterns registered first):
- The correct schema competes with the intuitive fragment through a schema cue per learner, component
  and framing (start 1 in school framing, CUE_EVERY in everyday): the fragment answers when its
  priority beats share of limit x schema cue. Conceptual change raises the schema's cue rather than
  only weakening the fragment (Potvin et al. 2015).
- A teacher who knows the misconception raises the cue weekly in both framings (SC_REF, toward SC_MAX).
  Correction after a trap error raises it in the error's framing (SC_ERR, SPILL to the other) and
  weakens the fragment; both scale with confidence before the error, 0.5 + confidence
  (hypercorrection; Butterfield & Metcalfe 2001).
- A refutation lesson (experiments) raises the cue in both framings by RF_SC and weakens the fragment by
  RF_PRIM, beside the ordinary lesson gain.

**v7d: a known state with a small slip** (PREREGISTRATION.md v7d): the response to a short item mixes a
known state, kappa = sigmoid(KN_K (share of limit - AUTOMATED)), answered right but for a slip SLIP,
with the logistic response: P = kappa (1 - SLIP) + (1 - kappa) q. Intuitive fragments, discrimination
and guessing act as before, so a learner who knows a component errs mostly through them.

**v7e: choosing among options by elimination**: a wrong answer to a multiple-choice trap item that the
fragment did not produce picks the misconception's option with chance 1/3 + (2/3) x share of limit
(partial knowledge eliminates implausible options), and counts as an intuitive error.

**v7f: spaced retrieval lengthens a component's half-life**: the first practice of a component on a new
calendar day multiplies its half-life by 1 + SP_G (1 - exp(-gap / SP_T)), gap being the days since it
was last practised, up to HALF_MAX; repetitions within a day add nothing (Cepeda et al. 2008).

**v7g: peers as relationships**: belonging's peer term is relational, the number of friends plus being
asked for help that week (both standardised), in place of help received, which is remedial and marked
struggle (prompted by v5d's B2).

**v7h**: spacing grows with retrieval difficulty, replacing v7f's rule: a new day's first successful
retrieval of a component multiplies its half-life by 1 + SP_G2 (1 - R), R = 1 / (1 + gap / half-life) being
how much was still retained; a failed one multiplies it by SP_FAIL. Rapid guessing: on self-directed
practice a learner guesses without engaging with chance sigmoid(RG0 + RG_K (0.4 - judged chance)).

**v7i: two stores per component** (complementary learning systems; on when TWO_STORE): gains from practice,
lessons and experiments enter a labile store that forgets on the FSRS curve from stability LAB_S0 days;
each school day a share CONS of the retained labile gain consolidates into the durable level, which
forgets as before. A new day's first successful retrieval multiplies the labile stability by
1 + LAB_G (1 - R); a failed one by LAB_FAIL. Responses read durable + retained labile. Gains are routed by
bookkeeping at each day's start and end (route_gains), so every place that raises theta feeds the labile
store and every loss falls on the durable one.

**v7j**: an attribution's expectancy cue is sigmoid(self-concept in the domain), not the judged chance of
success on the item (Weiner; Eccles): self-concepts barely correlate across domains, abilities do.
"""
from __future__ import annotations

import copy
import os
from dataclasses import dataclass, field

import numpy as np

import response as RSP

# ---- parameters (v0, set before any run) ----
N_LEARNERS = 1500
CLASS_SIZE = 25
N_DOMAINS, PER_DOMAIN = 6, 8
TAUGHT = (0, 1, 2, 3)
MATHS, SCIENCE, VERBAL, HISTORY, CHESS, TYPING = range(6)
K = N_DOMAINS * PER_DOMAIN
ITEMS_PER_COMP = 20
DAYS_PER_COMP = 45
SCHOOL_DAYS = 360
C_COUPLING = 0.80
M0 = 0.08
R_INTRINSIC = 0.002
G_PRACTICE = 0.0416837  # release base: fitted jointly (D0064); 0.04 before D0064 (v0 judgement)
MEM_DUR = 0.3
FSRS_C, FSRS_F = 0.5, 19 / 81
S0, G_STAB, S_EXP, R_EFF, FAIL_FRAC, STUDY_FRAC = 1.0, 3.0, 0.17, 0.8, 0.5, 0.2
KC_HALF, FLOOR_FRAC = 195.0, 0.5
SUMMER_DAYS, SUMMER_AT = 84, 180
GAMMA_L = 0.6
GAMMA_R = 0.5
# LearnerSim #474: an assisted attempt's two literals, named at their values (no behaviour change): the worked steps
# it removes from the unautomated count, and its direct lift on the response logit
ASSIST_STEPS, ASSIST_ETA = 2, 0.5
ZETA = 0.4
MEM_FAST, MEM_FAST_DAYS = 1.2, 1.2
# Row 30 candidates (diag/row30_restudy.py; all 0 = off = HEAD behaviour):
# R30_FLOOR_GAIN 1: decay floor = theta0 + FLOOR_FRAC (peak - theta0), a share of the gain above prior knowledge (row 25).
# R30_LAB_DAYS > 0: restudy's component gain is labile, fading with this e-folding (calendar days) unless a later
#   recalled success on the component makes it durable (retrieval vs storage strength).
# R30_RET_HALF > 0: a recalled success multiplies the component half-life by 1 + R30_RET_HALF (1 - p) on any day.
R30_FLOOR_GAIN, R30_LAB_DAYS, R30_RET_HALF = 0, 0.0, 0.0
# Known-answer candidates (diag/known_answers.py; 0 / False = off = HEAD behaviour):
# R30_KAPPA: with R30_LAB_DAYS > 0, the share of restudy's component gain that is durable; the rest is labile.
# R18_FB: attempt() passes feedback=True to update_stability (a failed retrieval followed by the answer is
#   restudied, v7k's rule: stability at least FB_S x S0).
R30_KAPPA, R18_FB = 0.0, False
# Durable-form rivals (context-dependent forgetting, 6 Dec 2026; 0 = off = the hyperbolic form above). Each replaces the
# share of the above-floor gain kept t calendar days after last practice, k(t) = 1 / (1 + t / h) with h the component's
# half-life, by a form that falls faster in the first weeks and flattens later (Wixted & Ebbesen 1991; Radvansky et al.
# 2022). decay_to applies k(t_now) / k(t_prev), so a component's loss telescopes to k(t) whatever the call pattern.
# DUR_FORM 1 power law: k(t) = (1 + t / (DUR_PW_C h)) ** -DUR_PW_A.
# DUR_FORM 2 two-rate:  k(t) = DUR_TR_PHI exp(-t / DUR_TR_TAU) + (1 - DUR_TR_PHI) / (1 + t / (DUR_TR_HX h)).
DUR_FORM = 0
DUR_PW_C, DUR_PW_A = 0.05, 0.29
DUR_TR_PHI, DUR_TR_TAU, DUR_TR_HX = 0.3, 10.0, 2.0
IDIO_SD = 0.35
# Response noise structure (switch, off by default): most of an answer's noise is a persistent
# learner-by-item state drifting over days, with fresh logistic noise of scale S_RESP per attempt; the
# state's SD is set so the total matches the default (idio plus a standard logistic). Its draws use their
# own stream, so the main stream and every other draw are unchanged.
RESP_PERSIST, S_RESP, RESP_TAU = 0, 0.3, 3.0
# Item discrimination and guessing, OBS_2PL (switch, off by default; its settings' reasons join when their source is
# published, D0004). On: item difficulty's total SD is OBS_B_RATIO x the ability SD OBS_ABILITY_SD, with the component
# term OBS_COMP_SD kept and the item term enlarged to reach it. Each item gets a discrimination a = exp(N(0,
# OBS_LOGA_SD)) (OBS_LOGA_SD_CR on constructed response) multiplying ability minus difficulty, and the multiple-choice
# lower asymptote on four options with one keyed is OBS_C_MC in place of 1/4. The a draws come from their own streams;
# the main stream is unchanged.
OBS_2PL = 0
OBS_ABILITY_SD, OBS_B_RATIO, OBS_COMP_SD = 1.28, 0.61, 0.3
OBS_LOGA_SD, OBS_LOGA_SD_CR, OBS_C_MC = 0.31, 0.25, 0.18
# Three switches for E3's known misses (10 Nov 2026; out/ledger/prior-sim-gap-sparse.json; each off by default, off
# byte-identical, own streams). Sizes come from spent-corpus diagnoses: no published finding sizes any of them.
# GAP_DROP (finding-gap-term-simulator, findings.yaml F-gap-term): a transient drop on a short practice item that is the
# learner's first on the component on a calendar day after an earlier day's practice: eta falls by GAP_STEP + GAP_DOSE x
# max(0, log(1 + gap days) - log(1 + 1/24)). The state does not move (a performance loss, not forgetting of the level:
# whether the real loss is transient or lasting is untested). The sourced drop is a logit offset on the ANSWER of
# .17 + .2 x that dose term (assist17's fitted all-rows step, e3-gap-term Addendum 2, the hybrid read -.11; Bridge
# 2006-07's fitted dose, g .13 at 1 d to .51 at 14 d, Addendum 4). An eta offset reaches the answer attenuated (the
# known-state mixture, the floors), so the eta sizes are answer-sized ones (out/audit/gapdrop-resize-2026-11-11.md):
# GAP_STEP .15, GAP_DOSE 1.45 plant the sourced answer drop at 1 d (.30) and 2-3 d (.42) and under-plant it beyond
# (4-7 d about .33 of .515, 8+ d about .02 of .72). Part M's .17 / .2 were the sourced sizes read as eta sizes.
GAP_DROP, GAP_STEP, GAP_DOSE = 0, 0.15, 1.45
# GAP_DROP_OBS (follow-up; out/ledger/prior-gapdrop-followup.json): the same day return and the same dose term,
# applied to the OBSERVED answer probability: the success draw uses expit(logit(p) - GAP_OBS_STEP - GAP_OBS_DOSE x
# max(0, log(1 + gap days) - log(1 + 1/24))), where p is attempt's final probability (after the known-state mixture,
# the observation layer, the guessing, copied-answer and confusion floors). p itself is unchanged everywhere else (the
# effort bonus, attribution, help and guessing read the learner's own p). It reaches every class of answer, so it can
# plant the sourced dose beyond 3 days, which GAP_DROP's eta offset cannot. No draws. Independent of GAP_DROP.
# Sizes: derived on answers (the prior's rule), the realised drop being diluted by misconception errors and gamed
# answers and by the not-return contrast; see the prior and out/estimator/gapobs/.
GAP_DROP_OBS, GAP_OBS_STEP, GAP_OBS_DOSE = 0, 0.22, 0.45
# SPARSE_ITEMS: each component's practice items are logged as SPARSE_V variants chosen Zipf(SPARSE_S) by a
# per-component random rank, so a few are seen thousands of times and most a few times. A variant's difficulty is its
# component's mean item difficulty + obs_item_sd() noise - SPARSE_GRAD x z (z: standardised log selection weight), so
# frequent variants are easier. Its format, memory, lure and response noise are its base item's (variant j of component k
# is base practice item j mod practice_n). SPARSE_GRAD .11 logit per SD of log frequency: real half A's gradient, 22% of
# the G6 item-frequency worlds' planted .5 (g6-itemfreq-diagnosis s4). V 3000, s 1.0: a share of rows on variants with
# under 30 calibration rows of about .15-.30 (real half A .63 needs a pool ten times larger; assist17 is dense).
SPARSE_ITEMS, SPARSE_V, SPARSE_S, SPARSE_GRAD = 0, 3000, 1.0, 0.11
# SLOPE_HET: a practice gain is multiplied by exp(SLOPE_SD_C a_k + SLOPE_SD_LC e_ik - (SLOPE_SD_C^2 +
# SLOPE_SD_LC^2) / 2), a per component and a per learner-by-component part, so learning slopes vary by combination and by
# learner within it (mean multiplier 1). .5 each: the G6 slopes worlds' per-factor SD; total .71 sits under real
# combination heterogeneity's ceiling (R 2.25, i.e. SD .75; g6-slopes-diagnosis s3). The learner-by-component split has no
# real measure.
SLOPE_HET, SLOPE_SD_C, SLOPE_SD_LC = 0, 0.5, 0.5
# Realism fix 1 (12 Nov 2026; design, setters and checks: realism/fix1.py docstring; prior
# out/ledger/prior-realism-fix1.json; values from realism/out/fix1-setstats.json and fix1-fit.json). Three switches, each
# off by default and byte-identical off (no draw, no World field, no log key); own streams [seed, 7920-7923]. They change
# when a learner practises and the logged time of day, never how an attempt is answered or learned from.
# SIT_TIME: logs() adds "sec" (seconds after the calendar day's midnight), which estimator.observe uses in place of its
# .95-day spread. A learner-day's rows (each recorded sitting under SIT_SCHED) form a sitting; the day's first starts
# uniform in [SIT_START_LO, SIT_START_HI] h, a second after a lognormal break (median SIT_BREAK_MED s, log SD
# SIT_BREAK_LSD, at least 31 min, cut only where the day would otherwise run past midnight, when a learner-day is also
# compressed in order into the day); consecutive rows are lognormal (median SIT_GAP_MED s, log SD SIT_GAP_LSD) apart,
# clipped to [1, 1799] s. Gap: bridge06's within-session gaps; start: bridge06's first-session hours; break: assist17's.
SIT_TIME, SIT_GAP_MED, SIT_GAP_LSD, SIT_START_LO, SIT_START_HI = 0, 5.0, 1.374, 6.42, 12.65
SIT_BREAK_MED, SIT_BREAK_LSD = 2679.0, 0.873
# SIT_SCHED: a learner practises in sittings, on a subset of school days. Per learner (build): practice-day probability
# expit(logit(SIT_P_MED) + SIT_P_LSD z) and typical sitting length SIT_LEN_MED exp(SIT_LEN_LSD z'). Each school day a
# learner sits with that probability, a second time (same domain) with probability SIT_P2; a sitting's domain is uniform
# over TAUGHT; its length is round(lambda x m x exp(SIT_LEN_WSD z'')) <= SIT_LEN_MAX, m = the world's own count today
# (base - skip + optional) over its mean across learners, so the mastery policy, skipping and optional practice keep their
# effect on dose. Owned slots keep their share (homework support); quitting still ends a domain-day; effort falls
# STAMINA / 10 a row from the sitting's first row (the .05-a-slot decline was written for 2-6 slots). SIT_P_MED: fitted to
# bridge06's 17 sessions per learner; SIT_P_LSD bridge06; SIT_P2, SIT_LEN_*: assist17 (SIT_LEN_MED's search for its 52-row
# median session did NOT CONVERGE: quitting ends most sittings, realised 17 rows at 193.1; fix1.py Amendment 2).
SIT_SCHED, SIT_P_MED, SIT_P_LSD, SIT_P2 = 0, 0.0918, 0.62, 0.029
SIT_LEN_MED, SIT_LEN_LSD, SIT_LEN_WSD, SIT_LEN_MAX = 193.1, 0.549, 0.826, 287
# SIT_MASS: massed practice on a KC: after a learner's first slot of a sitting (of a domain-day without SIT_SCHED) the
# previous slot's component or composite is kept with probability 1 - 1/SIT_RUN (choose() still draws every slot).
# SIT_RUN: algebraA's mean run of consecutive rows on one KC combination within a session.
SIT_MASS, SIT_RUN = 0, 1.215
# SIT_DOMS (Amendment 2 of realism/fix1.py, report-only arm, after the length fit failed to reach real sitting lengths
# because quitting ends 86% of single-domain sittings): taught domains a sitting covers, 1 (the registered design) or all
# four (a block of a quarter of the sitting in each; quitting ends a block and the sitting goes on to the next subject).
SIT_DOMS = 1
# Fix-queue row 401 (release base: on, D0012; diag/row401_clock.py; ROW401-TIME-WITHIN-DAY.md §2.2, option B), default 0 = the code before it.
# WD_CLOCK 1: each learner has a clock, wd_t, in seconds since the calendar day's midnight. Item memory (item_lag and
# item_age: the fast trace's lag and retrievability's t) reads float stamps cal + wd_t / 86400 instead of whole
# calendar days, and the log carries each attempt's start as "sec". The clock moves with no draw: WD_DAY_START at
# school_day's start, WD_LESSON_S a lesson, rt + WD_GAP_S an attempt, WD_DOMAIN_GAP_S after each domain, WD_RESTUDY_S
# a restudy, clipped at WD_DAY_MAX. Every other rule stays on the calendar day. Refused with SIT_TIME and SIT_SCHED.
WD_CLOCK = 1  # release base (D0012); world default since row 404 (D0026); 0 = off
WD_DAY_START = 32400.0  # judgement, unsourced; row 401 step (c) sets it
WD_LESSON_S = 1800.0  # judgement, unsourced; row 401 step (c) sets it
WD_DOMAIN_GAP_S = 3600.0  # judgement, unsourced; row 401 step (c) sets it
WD_RESTUDY_S = 60.0  # judgement, unsourced; row 401 step (c) sets it
WD_GAP_S = 5.0  # judgement, unsourced; row 401 step (c) sets it
WD_DAY_MAX = 86399.0  # the clock stays inside its calendar day
# Row 401, second piece (diag/row401_short_sleep.py; ROW401-TIME-WITHIN-DAY.md §2.4, §2.6, §6a.1), default 0 = off;
# both need WD_CLOCK. WD_SHORT 1: a short item trace WD_S_AMP e^(-lag_s / WD_S_TAU) joins item memory, lag_s the
# wall-clock seconds since the learner last saw the item (item_short): at the item, never the component.
# WD_SLEEP 1: item memory's two day-scale terms (the fast trace's lag, retrievability's t) read a re-split age
# (_wd_sleep_age): no decay from bedtime to wake, waking time at WD_SL_KAPPA per day of waking until the first
# bedtime after the stamp, then a one-off step and 1 per day of waking, so a 24 h gap holding one night reads 1 day.
WD_SHORT = 0
WD_S_AMP = 0.0  # unsourced; row 401 step (c) sets it
WD_S_TAU = 600.0  # unsourced; row 401 step (c) sets it
WD_SLEEP = 0
# Stabilisation: waking forgetting after a night is about half that straight after learning (Payne et al. 2012,
# PLoS ONE 7(3) e33079, p. 4, adults, unrelated pairs), band x0.4 to x1.0 of the rate, so 1.0-2.5 here. Primary-
# sourced, adult only: unverified for children, band widened (Backhaus et al. 2008 pp. 78-80, Gais et al. 2006 unread).
WD_SL_KAPPA = 2.0
# The step's timing (§6a.1): 0 = a 24 h gap with one night reads 1 day whenever the learning happened; 1 = waking
# before sleep beyond the reference time's share is not undone. Unverified, band 0-1 (Gais et al. 2006 unread).
WD_SL_KEEP = 0.0
WD_SL_REF_S = 54000.0  # 15:00, the practice time of the adopted rule's identity check (P2s(a)); judgement
# Wake 06:50, per-learner SD 30 min (Snell, Adam & Duncan 2007, Child Dev 78(1) p. 315 and Fig. 2; Olds et al. 2010
# Sleep 33(10) Tables 4-5, lower end of the within-age SDs). Primary-sourced: US weekday diaries 1997-2003, AU 2001-07.
WD_SL_WAKE_S, WD_SL_WAKE_SD_S = 24600.0, 1800.0
# Bedtime by age 8-14 (Snell et al. 2007 p. 315 text at 8, 11, 14; Fig. 2 read-off otherwise), linear between ages,
# per-learner SD 45 min (Olds et al. 2010 Tables 4-5). Primary-sourced as above.
WD_SL_BED_AGES = (8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0)
WD_SL_BED_S = (75600.0, 76800.0, 77100.0, 77400.0, 77700.0, 78600.0, 79800.0)
WD_SL_BED_SD_S = 2700.0
WD_SL_BED_CLIP = (64800.0, 86340.0)  # 18:00-23:59; judgement, reached beyond 2.5 SD only
WD_SL_WAKE_CLIP = (14400.0, 32400.0)  # 04:00-09:00 (school starts at WD_DAY_START); judgement
# Row 401 sleep form (diag/row401_rivals.py; diag/CLOCK-SLEEP-JOINT.md section 4), default 0 =
# off. R401_CS 1 (needs WD_CLOCK; refused with WD_SLEEP): the fact engine's fast term is lab + st (r401_parts). lab
# starts at MEM_FAST when the item is seen and decays with e-folding R401_T / (1 + R401_IOTA R401_U) waking hours,
# R401_RHO times as fast asleep; at the first bedtime a share R401_SIGMA moves to st, which decays over R401_TS clock
# days. R401_TAU > 0: Wixted's gradient (rate x e^(-hours since seen / R401_TAU)). R401_BRANCH 1: after an unaided
# success the three sleep settings are R401_SIGMA_R, R401_RHO_R, R401_TS_R. The constants are C3-ND's, the form
# adopted (D0012; row401_rivals.py ARMS["C3-ND"]: C3's Gais-alone refit, diag/out/row401-joint/result.json, with C1's TS).
R401_CS = 1  # release base (D0012); world default since row 404 (D0026); 0 = off
R401_T = 13.649  # C3-ND (row401_rivals.py _C3, the joint fit's B0 refit to Gais 2006)
R401_SIGMA = 1.0  # C3-ND (row401_rivals.py _C3): everything moves at bedtime
R401_RHO = 0.0  # C3-ND (row401_rivals.py _C3): no labile decay asleep
R401_TS = 1.896  # C3-ND (row401_rivals.py ARMS["C3-ND"], C1's J1P value): the stabilised share fades
R401_IOTA = 0.0  # C3-ND (row401_rivals.py _C3): no novelty term
R401_U = 0.5  # associative novelty of the model's facts: neither related nor unrelated pairs (judgement; row401_rivals.py)
R401_TAU = 0.0  # C3-ND (row401_rivals.py _C3): no temporal gradient
R401_BRANCH = 0  # C3-ND (row401_rivals.py _C3): no testing branch
R401_SIGMA_R, R401_RHO_R, R401_TS_R = 0.904, 0.017, 55.253  # C2 branch (J3P; row401_rivals.py _C2); unused at BRANCH 0
# Row 401, the same-day rule (D0021), default 0 = off. R401_SD 1: in item memory (update_stability,
# fact_update_stability) a success on an item with S > 0 last reviewed the same learning day (the clock's calendar day
# with WD_CLOCK, else rev_day) sets S' = S max(1, e^(w17 w18) S^-w19), FSRS-6's same-day rule for a Good review, in place
# of the engine's growth; failures, studies and the day's first review keep the engine's rules.
# 2: "same day" is under 24 h on the clock since the last review (py-fsrs's reading); needs WD_CLOCK.
# 3: setting 1 with "last reviewed" read from the item's last GRADED review only (r401_grev, the calendar day of an
# attempt, success or failure): FSRS writes last_review only in review_card, which takes a grade (py-fsrs 6.3.3 l. 508),
# and has no ungraded study, so a study neither takes the rule nor stamps it (D0024; at 1 a study's stamp made a fact's
# first test of the day "same day", which reversed P9_testing).
R401_SD = 3  # release base (D0025); world default since row 404 (D0026); 0 = off
# FSRS-6 defaults w17, w18, w19 (py-fsrs 6.3.3 fsrs/scheduler.py DEFAULT_PARAMETERS l. 32-54, _short_term_stability
# l. 697-714; awesome-fsrs wiki "The Algorithm", FSRS-6): adult Anki users, fitted with FSRS-6's own forgetting curve.
R401_SD_W17, R401_SD_W18, R401_SD_W19 = 0.5425, 0.0912, 0.0658
# Row 401, FSRS-6's same-day rule for a FAILED review (py-fsrs 6.3.3 scheduler.py l. 269-284, 697-714: for any rating,
# days_since_last_review < 1 gives S' = S e^(w17 (G - 3 + w18)) S^-w19, with no SInc >= 1 clamp for Again, then
# STABILITY_MIN l. 56): a same-day graded failure on an item with S > 0 sets S' = max(SMIN, S e^(w17 (w18 - 2)) S^-w19)
# in place of the engine's failure result. 0 = off (the code is bit for bit as before). 1: every same-day graded
# failure; 2 (default, D0029): only those with the answer shown (feedback). Needs R401_SD > 0 (same-day stamp, w17-w19).
R401_SDF = 2
R401_SDF_SMIN = 0.001
# Self-concept formation, v7w (switch, off by default): standing mixes class- and cohort-referenced z
# (SC_LAMBDA on the class), comparison weights K = SC_A RHO and KN = SC_C RHO, and a stable residual
# (general self-view g and domain-specific u, own stream) scaled by SC_SIGMA; SC_SCALE keeps beta's spread.
SC_V7W, SC_LAMBDA, SC_A, SC_C, SC_SIGMA, SC_PHI, SC_SCALE = 0, 0.45, 0.296, 0.062, 1.0, 0.4, 1.0
SC_RESID_TAU = 0.0  # weeks; 0 keeps the residual stable, > 0 lets it drift (AR(1) per weekly update)
APT_S = 0.0  # share of the learner-level ceiling variance moved to broad aptitudes (quantitative, verbal); own stream
SC_PSI = 0.0  # share of the residual at the broad-group level (Shavelson: maths/science, verbal/history)
CHUNK_LEVEL, CHUNK_COUNT = 0.70, 25
AUTOMATED = 0.75
# Identity test (five-lens panel, reviews/panel/SYNTHESIS.md): one multiplier per role of AUTOMATED, FLOOR_FRAC and
# G_PRACTICE. At 1.0 the model is unchanged; a history round with them free asks whether the model merged
# distinct quantities. AUTO roles: the known state, load, behaviour (careless slips, who explains).
ROLE_AUTO_KNOW, ROLE_AUTO_LOAD, ROLE_AUTO_BEHAV = 1.0, 1.0, 1.0
ROLE_FLOOR_FAM = 1.0  # recognition's floor as a multiple of recall's
ROLE_GAIN_SOCIAL, ROLE_GAIN_FAIL = 1.0, 1.0  # explaining and discussion; learning from a failed attempt


def auto_at(role: float) -> float:
    return min(AUTOMATED * role, 0.95)
FIX_GUESS_FLOOR = 1  # adopted 2026-10-31 (re-baseline); 0 restores the old floor. 1: a disengaged guess scores 0.25 only on multiple choice, 0 on constructed response (bug found by the panel)
RESP_RECOG_SHORT = 1  # adopted 2026-10-31 (step 2); 0 restores single answers without recognition on multiple choice
RESP_RECOG_KIND = 1  # adopted 2026-10-31 (step 3); 0: answer_kind decides right from production alone
# 1: a handed answer (support == ANSWER_AI) earns no retrieval credit: item stability, the spacing half-life and its
# anchor last_prac, the day's tried/succeeded flags, far-transfer span and prac_n are left as they were (PREREGISTRATION,
# "Defect fix: copied answers earn no retrieval credit"). Seeing the answer still counts: fam and last_seen move.
# Adopted 2026-11-01 after review (reviews/2026-11-01-cnr-v8e4-prerun-review.md); 0 restores the defect and reproduces
# the pre-fix base exactly (no draw is added or moved).
COPY_NO_RETRIEVAL = 1
# GUESS_NO_RETRIEVAL (W1b, candidate defect fix, default 0): an attempt flagged `guess` (rapid guess, gaming, harvesting,
# protest) is not a retrieval either. With 1 it leaves the spacing anchor and half-life, last_prac, day_tried/day_succ,
# span and prac_n as they were (the same gates as COPY_NO_RETRIEVAL), so a gamed attempt no longer takes a failed-
# retrieval spacing penalty and a rapid guess landing on the multiple-choice floor no longer earns spacing and
# day-success credit. Stability is already skipped for guesses. Gamed, harvested and protest attempts also carry no
# misconception error and train no discrimination (review B1/A4). Adopted 2026-11-01 after review
# (reviews/2026-11-01-w1b-review.md); 0 reproduces the pre-fix base exactly (no draw moved).
GUESS_NO_RETRIEVAL = 1
INSTR_2C = 1  # adopted 2026-10-31 (2c, after review and implementation audit). 1: each harness that reads single answers uses its source's instrument (patterns.INSTRUMENT, read by patterns.instrument); 0 reproduces step 3
# v8e: sources of value (PREREGISTRATION, "v8e: sources of value — registration"). V8E 1: value relaxes toward a set point
# from an interest state I, perceived learning support P = tsup + u and a small self-concept term, instead of toward beta.
# EXT_TRANSIENT 1: EXT_VAL's hits are given back at 1 - EXT_RETAIN a school day (an emotion state that decays, K4, K9);
# EXT_RETAIN .7 is a placeholder with no source. Both default 0 (outputs identical to the base).
V8E, EXT_TRANSIENT = 0, 0
V8E_WB, V8E_WP, V8E_PHI_I = 0.13, 0.44, 0.86  # fitted (seed 0): ach -> value, within r(P, value), value stability
V8E_PHI_U, V8E_ICC, EXT_RETAIN = 0.976, 0.21, 0.7  # Lazarides 2019 Tables 2 and 1 (.41^(1/36) = .97554); placeholder
# Fix-queue row 113 (heavy batch H3): the day-0 value draw's shared and per-domain SDs (build(); the v8e and v8e2 value
# updates' innovations take the same shape). V8E_SIG0 is that draw's SD; every read goes through v8e_sig0(), which
# scales it with the draws relative to these defaults, so a changed draw keeps its normalisation (exact at default).
VALUE_SD_G, VALUE_SD_D = 0.3, 0.5
V8E_SIG0 = float(np.hypot(VALUE_SD_G, VALUE_SD_D))  # SD of the day-0 value draw
_VALUE_SD_REF = V8E_SIG0  # the draws' SD at the module defaults (fixed before OVERRIDE is applied)
# v8e2: expectancy and value rewired by theory, with a drifting self-concept (PREREGISTRATION, "v8e2: registration").
# One switch, default 0 (outputs identical to the base). Self-concept: SC_V7W's code path with V8E2_* constants (stream
# seed + 7720). Value: v8e's sources, support split into class and within-class parts (streams seed + 7760 / 7761);
# EXT_VAL's value hit off. EVT: practice effort reads self-concept and value per current cohort SD (v8e2_motive);
# disengagement has a low-value route (the v0 floor on value) and a low-expectancy route (v7h's rapid guess, its
# expectancy coloured by self-concept); test effort reads value only; RATE_V's value term is removed; value raises
# optional practice and lowers skipping and quitting. Constants below are v8e4's pooled calibration (spent seeds
# {0,1,2,3,4,9}, COPY_NO_RETRIEVAL on; PREREGISTRATION, "v8e4: registration", pre-run record), not v8e2's seed-0 fit
# (A .3, phi .15, psi .2, w_B .24). Edges: k_beta at 0 (v8e2) and w_B at its upper bound .30 (v8e4); both fire.
V8E2 = 1
V8E2_LAM, V8E2_SIGMA, V8E2_TAU, V8E2_S = 0.5, 2.0, 36.0, 0.57
V8E2_A, V8E2_C, V8E2_PHI, V8E2_PSI = 0.4, 0.0, 0.15, 0.0
V8E2_WB, V8E2_WPC, V8E2_WPU, V8E2_PHI_I = 0.40, 0.13, 0.39, 0.86  # v8e5's pooled calibration (v8e6 withdrawn before running: .70, .13, .37, .87)
V8E2_AS, V8E2_KB, V8E2_BV = 0.4, 0.0, 0.65  # a_S per SD; k_beta (v8e2's fit at its edge, 0; V8E4 drops the term); test effort per SD of value
V8E2_AV = 0.1  # value's practice-effort weight per SD, a_S / 4 at calibration; its own constant, so an a_S = 0 arm keeps it
V8E2_OPT, V8E2_SKIP, V8E2_QUIT = 0.12, 0.15, 0.15  # value -> optional rate, skip logit, quit logit (per SD)
# v8e4 (PREREGISTRATION, "v8e4: registration"), on top of V8E2 = 1, one switch, default 0: practice effort reads value only
# (V8E4_AV per SD; self-concept leaves effort, K35 EF2); the low-value floor reads that tau; expectancy acts on performance
# directly (V8E4_ES per SD of self-concept in the response logit of practice, single answers and tests, K35 PF; natural zero);
# k_beta's term is absent (K35 RG3); test effort reads value only (pi and the class incentive leave the sitting); identity
# reads difficulty as an interaction centred both ways. Constants: pooled calibration (e_S fits 0: near-null, its zero arm runs).
V8E4 = 1
V8E4_AV, V8E4_ES = 0.45, 0.0  # v8e4/v8e5 (v8e6, withdrawn: .35)
# VALUE_UNITS (v8e5 candidate, default 0): v8e2 re-scaled value (base mean -.42, SD 1.05 -> mean 0, SD .59), but gaming's
# start logit and whole-task effort, calibrated on the old scale, kept reading raw value, so value's per-SD effect on them
# halved and gaming's base rate fell (v8e4 harms G2, G3 edge). With V8E2 on, those consumers read value in the old units:
# VU_MU + VU_SD * cohort z (base pooled over the calibration seeds 1-4, 9). Off or V8E2 off: raw value.
VALUE_UNITS = 1
VU_MU, VU_SD = -0.42, 1.05
# v8e5 (draft registration, reviews/2026-11-01-v8e5-draft-registration.md), on V8E2 = V8E4 = VALUE_UNITS = 1, one switch,
# default 0. Choice and persistence follow both beliefs (EVT; K35, K37): optional practice's logit gains V8E5_OV per SD of
# value and V8E5_OS per SD of self-concept (replacing V8E2_OPT); quitting after a failure loses V8E5_QV per SD of value
# and V8E5_QS per SD of self-concept (replacing V8E2_QUIT). All four are natural zeros (no source has higher belief
# lowering choice or raising quitting). Skipping keeps V8E2_SKIP. Constants: v8e5's calibration record.
# Optional practice's rate becomes R0 exp(c_pi pi - c_pi^2 / 2 + logit) (stub amendment 2, K38): the old
# max(0, .6 pi + .3) made volume almost wholly conscientiousness and gave 31% of learners rate 0. R0 = E[max(0, .6 pi +
# .3)] for pi ~ N(0, 1), so the mean rate is kept. V8E5_CPI < 0 keeps the old form (the restatement check only).
V8E5 = 1
V8E5_OV, V8E5_OS, V8E5_QV, V8E5_QS = 0.12, 0.0, 0.17, 0.17
V8E5_CPI, V8E5_R0 = -1.0, 0.4187  # -1: v8e4's form (stub amendment 3); the c_pi form awaits v8e6
# v8f (reviews/2026-11-01-v8f-r2-design-and-stub.md; design review), one switch on V8E2 + V8E4 + VALUE_UNITS +
# V8E5, default 0: value = SIG0 [sqrt(h) z(T) + c_S z(resid(beta_sv | beta_bar)) + c_P z(P - P_class) + sqrt(1 - h - c_S^2 -
# c_P^2) z(S)], no relaxation of the sum. beta_sv = beta - beta_ach is self-concept's non-achievement part (beta_ach a
# draw-free shadow of beta's update with its accuracy terms only); the trait T = w_T z(beta_bar) + w_C C + sqrt(1 - w_T^2 -
# w_C^2) e, with beta_bar and the class part C exponential averages at half-life V8F_H updates (K40 4.1) and e a fixed
# interest; S a weekly AR(1) with white innovations (and a 12-week step over the summer). Streams seed + 7800 (S), 7801 (e).
V8F = 1
V8F_H, V8F_HS, V8F_WT, V8F_WC, V8F_CS, V8F_CP, V8F_PHI_S = 42.0, 0.50, 0.76, 0.12, 0.20, 0.30, 0.82  # v8f calibration
V8F_CA = 0.30  # r3: value's achievement share c_A z(beta_ach) (stub amendment 1)
# r4 (stub amendment 2, K42): a sitting's effort motive = b_V z(value) + b_I m, m a fixed test-importance trait (seed + 7802)
V8F_BV, V8F_BI = 0.0, 0.40  # v8f calibration (b_V near-null: zero arm); 0.65, 0 restate r3
V8F_AV = 0.35  # practice effort's value weight under V8F (v8f calibration); V8E4_AV stays v8e4/v8e5's .45
# V8F_AF (reviews/2026-11-04-value-form-design-note.md and its Amendment 1), the form of achievement -> value under
# V8F, one switch, default 0, no draws in any mode. 0: c_A z(f_bach) (the current form). 1 (P): an age-graded weight,
# c_A(age) = clip(c_A95 [1 + kappa (age - 9.5)], 0, c_Amax), rest(age) from c_A(age). 2 (R1): c_A z(f_slow), f_slow an EMA
# of f_bach at half-life V8F_HA school weeks, f_slow(0) = f_bach(0). 4 (R3): c_A constant, self-concept realism rises with
# age: the residual's weight in beta's target is sigma(age) = V8E2_SIGMA [1 - nu (age - 9.5)]. 3 is R2 (within-person
# change), not built. Rival fits and choices: traces/v8faf_fit.md.
V8F_AF = 0
V8F_CA95, V8F_CA_K, V8F_CA_MAX = 0.15, 0.152, 0.30  # P: c_A at age 9.5 (fitted), kappa a year (from TIMSS 2019), cap; the rule's choice, not qualifying (traces/v8faf_fit.md)
V8F_HA = 36.0  # R1: f_slow's half-life in school weeks (judgement, not fitted)
V8F_R1_INIT = 0  # R1's start: 0 f_slow(0) = f_bach(0) (round 1); 1 the bias-corrected EMA of observed weekly f_bach
V8F_SIG_NU = 0.036  # R3: sigma's proportional fall a year (from TIMSS 2019's within-class confidence slope)
COMPOSITE_CR = 1  # adopted 2026-10-31 (attribution, seeds 10-13). 1: composite items are never multiple choice in attempt (bug: with fmt None they took item_mc and component 0's familiarity); 0 reproduces step 3
HYPER = ((0, 1), (1, 2, 3), (3, 4), (4, 5, 6), (5, 6, 7))
COMPOSITE_ITEMS = 10
RHO_SELF, KAPPA_SELF, RHO_VALUE = 0.10, 0.15, 0.05
SUPPORT = 0.8
G_LESSON = 0.159941  # release base: fitted jointly (D0064); 0.35 before D0064 (v0 judgement)
RATE_B, RATE_V = 0.3, 0.3
E_INNER = 3.0
KAPPA_NEAR = 0.05
STATE_SD, DAILY_SD, EFF_HALF = 0.45, 0.45, 0.44414069820090835
# EFF_HALF: the day state's half-life in school days (D0029: ln .5/ln .21, carry-over .21; was 10; a float, so OVERRIDE sets
# a fractional value; phi = .5^(1/EFF_HALF) per school day, and the innovation is re-scaled so the stationary SD stays
# STATE_SD whatever the half-life). A carry-over of rho per day is EFF_HALF = ln .5 / ln rho. STATE_HL_SHORT, when > 0,
# still takes precedence; setting both is refused. Sizes to test: rho .21 (EFF_HALF .444; the ASSISTments timing index
# .212 [.153, .265]; Vasalampi et al. 2021 Table 4, .21-.22 per lesson), rho .08 (EFF_HALF .274; Malmberg & Martin 2019).
# ENG_EPISODE (default 1 = the 8-week engagement episode on). 0 removes it and puts its variance into the day state, so
# tau's total variance is held: the day state's SD becomes sqrt(STATE_SD^2 + ENGAGE_SD^2) and engagement is a zero
# series (the draws are still made, so the stream is the same). Engagement also enters the learning rate (rate()), which
# the day state does not: off, that rate term is gone, whatever the held tau variance.
ENG_EPISODE = 1
# STATE_HL_SHORT (switch, default 0 = off; candidate, traces/effort_state_rig.md): when > 0, the day state's
# half-life in school days, in place of STATE_HALF_LIFE (a separate study: next-day carry-over
# of a timing index .21 [.15, .27] against the model's .86 on the same estimator). Off: byte-identical.
STATE_HL_SHORT = 0.0
# S2 (stub 2026-11-02, K50): test-taking stamina. Effort on a test item falls with its position in the sitting, by
# STAMINA (tau units) per 10 items, centred on the sitting's middle item so a test's mean effort is unchanged; every
# test_score call is its own sitting, so it resets between sittings. 0 = off (every run before S2). Adopted 2026-11-02
# as a correction (PREREGISTRATION "S2: stamina adopted"): no draws, no feedback into the world, sized on TIMSS (K50 SM2).
STAMINA = 0.2
# FATIGUE (switch, default 0 = off; candidate rival, stamina step 3): per-learner test fatigue on top of STAMINA.
# Each learner's slope in a subject is STAMINA times a mean-one lognormal multiplier exp(FAT_SD z - FAT_SD^2 / 2), with
# z = sqrt(FAT_RHO) g + sqrt(1 - FAT_RHO) e_d: FAT_RHO is the correlation of a learner's log slopes across subjects
# (1: a trait-like capacity; 0: nothing shared). FAT_EXP scales the slope by exp(-FAT_EXP x the learner's standardised
# ability on the test's items) (expertise: the task costs less). FAT_TRAIN scales it by exp(-FAT_TRAIN log(1 +
# practice days)), counting days in the test's subject (FAT_TRAIN_SCOPE "domain") or in every subject ("general").
# FAT_BREAK (items per part, 0 = no break) restarts the position count at each part, carrying 1 - FAT_RECOVER of the
# fatigue built so far. Every term is centred in the sitting as STAMINA's is, and draws come from their own stream
# keyed on the seed alone, so the world's stream is untouched. Off, or on with every term at 0: byte-identical.
FATIGUE = 0
FAT_SD, FAT_RHO, FAT_EXP, FAT_TRAIN, FAT_TRAIN_SCOPE, FAT_BREAK, FAT_RECOVER = 0.0, 0.0, 0.0, 0.0, "domain", 0, 1.0
# FAT_SD_BY_SUBJECT (default () = off: every subject uses FAT_SD): the lognormal spread per subject, indexed by domain
# (MATHS, SCIENCE, ...); a subject past the tuple's end uses FAT_SD. It scales only its own subject's multiplier, keeps
# each mean one, and leaves FAT_RHO the correlation of the log slopes (the TIMSS arms reading: one FAT_SD could not
# give TIMSS's maths slope SD .62 beside science .40). Off, or every entry equal to FAT_SD: byte-identical to FAT_SD.
FAT_SD_BY_SUBJECT = ()
# POS_DRIFT (switch, default 0 = off; candidate, stamina step 4's next): a per-learner drift of the response logit with
# item position in a test sitting, outside effort and outside FATIGUE's lognormal multiplier (a non-fatigue source of
# per-child position slopes: warm-up, practice within the test, item-type order). Learner i's drift in subject d is
# POS_DRIFT_SD_BY_SUBJECT[d] u_id (logit per 10 items; a subject past the tuple's end has none), with
# u = sqrt(POS_DRIFT_RHO) g + sqrt(1 - POS_DRIFT_RHO) e_d standard normal, so drifts are symmetric about 0 and
# POS_DRIFT_RHO is their correlation across subjects. The logit moves by -drift x (position - mean position) / 10, so a
# learner's mean logit over a sitting is unchanged. Draws come from their own stream keyed on the seed alone. It exists
# because the lognormal FATIGUE read's maths slope SD saturates near .53 against TIMSS 2019's .62 (its multiplier
# works through effort, whose floor caps late items). Off, or on with every entry 0: byte-identical.
POS_DRIFT = 0
POS_DRIFT_SD_BY_SUBJECT, POS_DRIFT_RHO = (), 0.0
# ANX_DEMAND (switch, default 0 = off; the SEL anxiety x item-demand candidate: findings.yaml F-pisa-affect, rescored, and
# its conditional-form follow-up). NOT FITTED, NO BAND, off by default and byte-identical off
# (checks/test_anx_demand_identity.py; its invariants as property tests in checks/test_anx_demand.py). On, every learner
# carries a maths-anxiety trait a ~ N(0, 1), drawn once from its own stream keyed on the seed (independent of every other
# state; the world's stream is untouched), and a test sitting (test_score) reads it against each item's demand: its
# difficulty less the cohort's mean ability on its component (how hard it is for the cohort, what a test's observed
# item difficulty measures), standardised over the sitting's cells (dz). Two channels:
#   answer:   the logit of the observed chance of credit (after slip, guessing and familiarity; before rapid guessing
#             and confusion, which replace it) gains (ANX_DC a + ANX_DC2 (a^2 - 1)) dz. ANX_DC is the linear anxiety x
#             demand term (PISA 2022, rescored: -0.0114 [-0.0159, -0.0068] logit per SD of anxiety per SD of demand,
#             with self-efficacy and belonging in the model); ANX_DC2 bends it smoothly (the follow-up's spline: the local
#             term rises from about -0.030 at the 10th percentile of anxiety to +0.017 at the 90th; no threshold). Both
#             terms are centred: their mean over a ~ N(0, 1) is 0 at every demand, and on a fixed form each learner's
#             sum over the sitting's items is 0, so the sitting's mean logit is unchanged.
#   omission: with ANX_OMIT_P > 0 an item is omitted (scored not correct) with chance
#             logistic(logit(ANX_OMIT_P) + ANX_O a + ANX_DO a dz), from the anxiety stream; ANX_OMIT_P 0 is no omission
#             channel at all. PISA 2022, rescored: anxiety main +0.0254 [+0.0095, +0.0414], anxiety x demand
#             +0.0009 [-0.0074, +0.0093] on logit omission; omission rate .047.
# Practice attempts (attempt) are not touched: the evidence is on test sittings. The constants are the study's printed
# values as placeholders on the observed logit; the floor (experiments/sel-anx-demand-floor) reads the study's own
# statistic on simulated sittings, and wave 7 fits them. Only test_score reads them.
ANX_DEMAND = 0
ANX_DC, ANX_DC2, ANX_DO, ANX_O, ANX_OMIT_P = -0.0114, 0.0, 0.0009, 0.0254, 0.0
# ATL_GROWTH (switch, default 0 = off; the SEL approaches-to-learning candidate, TEST FIRST: its evidence is UNDECIDED).
# NOT FITTED, NO BAND, off by default and byte-identical off (checks/test_atl_growth_identity.py; invariants as property
# tests in checks/test_atl_growth.py). On, the learning rate (rate(), so every lesson, practice and task gain) is
# multiplied by exp(ATL_G z(pi)), z(pi) conscientiousness standardised over the cohort (draw-free): approaches to
# learning (attentiveness, persistence, organisation, as teachers rate them) are pi's behavioural side, and the term is
# growth beyond what pi already does through effort, optional practice and quitting. Source: on ECLS-K:2011
# (grade 4 to 5 maths, n 5,049), teacher-rated approaches to learning add +0.036 [+0.021, +0.051] SD of next-year maths
# per SD beyond prior maths and working memory (an errors-in-variables regression), above 0 but under the 0.05 margin,
# so UNDECIDED; a fit should keep 0 inside its range. ATL_G is a placeholder; the floor (experiments/sel-atl-growth-floor)
# maps it to the study's statistic. Only rate() reads it.
ATL_GROWTH = 0
ATL_G = 0.05
N_SETTINGS = 24
FAMILY = {MATHS: SCIENCE, SCIENCE: MATHS, VERBAL: HISTORY, HISTORY: VERBAL}
CONTEXT_SD = 0.6
N_TASK_CLASSES = 12
G_TASK = 0.0  # S1 (2026-11-02, PREREGISTRATION "S1: adopted"): task-class knowledge fixed at entry; 0.10 before
CASCADE = 1.0
ENGAGE_SD, ENGAGE_HALF_LIFE = 0.3, 8
# v5a
DISC_H0, DISC_K, IMPASSE, TAKEOVER, PK0, PROF0, PROF_RATE = 0.05, 8.0, 1.0, 0.12, 0.10, 0.60, 0.05
# Row 407 (D0018; NOT ADOPTED, 0 = off = the code before): a newly found shortcut pays in time, not accuracy. 1: on the
# chunked route the level is max(mean(theta) x prof, the worked route's level), so a new route is never less accurate
# than the old one (Siegler & Stern 1998, Table 4 p. 383: the shortcut 100% correct, computation 73-74%); its time
# starts at the worked route's time and falls to RT_CHUNK as prof rises from PROF0 to 1 (Delaney et al. 1998 p. 6,
# Fig. 3: first uses of a new strategy lie above the old strategy's time line; no size is printed, so the start and the
# fall with prof are judgement). rich_contract (CHUNK_1104 change 2) is not covered.
R407_NEW = 0
RT_BASE, RT_PER_ELEM, RT_CHUNK, RT_SPEED, RT_SD, RT_HINT = 4.0, 3.0, 3.0, 40.0, 0.3, 15.0
MIS_PER_DOMAIN, MIS_PREV, TRAP_SHARE, MIS_K, MIS_GROW, MIS_CORRECT, MIS_FLOOR = 3, 0.7, 0.4, 4.0, 0.15, 0.15, 0.3
ENC_FLOOR, ENC_K, ENC_MID, G_UNANCHORED, ACT_DAYS, BETA_LAMBDA = 0.3, 8.0, 0.3, 1 / 8, 10.0, 1.0
# A provided mnemonic as a constructed anchor for lesson attachment (MNEMONIC; the mnemonics candidate of the
# new-mechanism process). A calibrated input with no counted test, off by default and byte-identical off
# (checks/test_mnemonic_identity.py; its invariants as property tests in checks/test_mnemonic.py). On, a lesson on a
# component whose mnemonic is given (w.mn_given[i, k], a boolean array a design sets; absent, nothing happens) and that
# the encoding draw left unencoded rescues each covered item (the component's practice pool) with chance
# (gate(A + MN_A) - gate(A)) / (1 - gate(A)), drawn from the mnemonic's own stream (the main stream is untouched), so
# the expected share rescued is mn_share(A). A rescued (learner, item) carries an item-locus trace
# MN_C (1 + t / MN_HALF)^-1 in attempt()'s logit beside item memory, t the days since it was written or last retrieved
# with success. It is not a node of the knowledge map: theta, half, the hybrid draw and later anchors are unchanged by
# the lesson; a success through it earns the ordinary practice gain, so it transfers only through practice. MN_A, MN_C
# and MN_HALF are calibrated (12 Dec 2026, revised after an independent audit; the research programme's
# mnemonic-calibration study, PROCESS 9, revision 2) on Atkinson & Raugh (1975, doi:10.1037/0278-7393.1.2.126) run on
# their schedule as printed: three study/test trials a day on Days 1-3, tests without feedback (a failed test attempt
# gains nothing: KT_FAIL_CREDIT 0 inside the tests, p. 129 "No feedback was given"), the comprehensive test on Day 4 and
# again 30, 43 and 56 days after Day 0 (Table 2 p. 129, Table 4 p. 131), as the keyword-control accuracy gap, the
# control matched to Table 2 by study day, N 1500, fitted on spent seeds 0-4 and checked on 10 fresh seeds (Day-4 gap
# +.251 against +.26, delayed gap +.157 against +.15; both in A&R's 95% interval). MN_A 1.0: fixed at its box top
# (saturation), not fitted. MN_C 3.38 logits (seed interval 2.73-4.0) and MN_HALF 14.5 d (seed interval 9.3-23.4 d) are
# fitted jointly, MN_C on the Day-4 gap and MN_HALF on the delayed gap; the bands alone admit MN_C 2-4 and MN_HALF
# 4-144 d. No source bounds MN_C's box [0, 4]. Conditional on the control: the base reproduces A&R's delayed control
# (.23-.24 against .28) but not its short-term recency (Day-4 list 3 minus list 1 .04 against .30), and fitted on the
# keyword arm's levels instead of the gaps MN_HALF is 27.2 d (MN_C 3.22).
MNEMONIC = 0
MN_A, MN_C, MN_HALF = 1.0, 3.38, 14.5
# A prerequisite order for the lesson's encoding gate (PREREQ_GATE; the methods review of a prerequisite order put P1r
# and P2 to test first, with P1 and the release as rivals; directed coupling is the first rival to the symmetric M). NOT
# FITTED, NOT REGISTERED, off by default and byte-identical off (checks/test_prereq_gate.py). Off (0, P0, the release):
# the anchor is the recency-weighted share of all coupled knowledge (anchor_strength). On, a component with direct
# prerequisites reads them alone, through a directed graph (prereq_graph): 1 P1r, the ordered anchor read at current
# recallability, A = sum_j W_kj theta_j act_j / sum_j W_kj L_j (act the release's recency weight; Gagne 1962 p. 358,
# transfer "zero if the lower one cannot be recalled"; on Eedi the dependant's drop tracks the prerequisite's current
# state); 2 P2, Gagne's conjunctive gate, a weighted soft minimum over the direct prerequisites (weight >= PREREQ_P2_MIN
# of the row's largest) of each one's share s_j = theta_j act_j / L_j, A = -log(sum_j pi_j exp(-PREREQ_SOFTMIN_K s_j)) /
# PREREQ_SOFTMIN_K (Gagne 1962 Table 2 p. 361: no learner passed a set while failing a lower one); 3 P1, the rival
# without recallability (act replaced by taught or not). A component with no direct prerequisite (an empty row) keeps
# the release anchor. The graph is data: set_prereq_graph (a course's KC links, each with an evidence status, and the
# order as a KC-to-component map), else the JSON file PREREQ_GRAPH, else curriculum position within each taught domain,
# W = PREREQ_RHO^(q-1-j) for j < q. PREREQ_RHO, PREREQ_SOFTMIN_K and PREREQ_P2_MIN are judgement, with no source and no
# band; PREREQ_SOFTMIN_K 20 is the smallest multiple of 5 at which one of up to four direct prerequisites at zero takes
# the encoding chance below .40 (the review's gate floor; at 10 one of three leaves .43).
PREREQ_GATE = 0
PREREQ_GRAPH = ""
PREREQ_RHO, PREREQ_SOFTMIN_K, PREREQ_P2_MIN = 0.5, 20.0, 0.5
EXT_PROBS, MC_SHARE = (0.6, 0.3, 0.1), 0.6
HELP_PROP, HINT_GEN, HINT_REMOVES, HINT_BOOST = 0.5, 0.8, 2, 1.0
NONE, HINT, ANSWER_AI, HINT_AI = 0, 1, 2, 3
# chance a handed answer is right (answer AI, a friend's answer, intrusive parent help); Z1's harness reads its source's
# tool at .51 under patterns.HARNESS_1104 (Bastani et al. 2025: GPT Base right 51% of the time; K36 3.2)
ANSWER_AI_P = 0.95
# Fix-queue rows 27 and 50 (heavy batch H1, diag/h1_memory.py; judgement as ANSWER_AI_P): the handed answer's chance
# of being right by source, the answer AI, a friend, an intrusive parent; < 0 = ANSWER_AI_P (bit-identical).
ANSWER_P_AI, ANSWER_P_FRIEND, ANSWER_P_PARENT = -1.0, -1.0, -1.0
# v5b
MAP, PAP, PAV, WA = range(4)
GOAL_CORR = np.array([[1, .3, 0, -.3], [.3, 1, .4, 0], [0, .4, 1, .2], [-.3, 0, .2, 1]])
GOAL_DOMAIN_SD, GOAL_FAIL, GOAL_DECAY, GOAL_CLIMATE, WA_SPREAD = 0.5, 0.08, 0.10, 0.05, 0.05
GAME_BASE, GAME_VALUE, GAME_FRUST, GAME_PRIOR, GAME_BURST = -5.5, 0.8, 2.0, 0.6, 4.5
CARELESS, CARELESS_PAP = 0.03, 0.3
SKIP_BASE, SKIP_WA, SKIP_PAV, SKIP_MAP = -5.36, 0.8, 0.53, 0.5
# Row 412 (skipping's causes): the skip logit's form (D0029: 1 at SKIP_K 2, SKIP_BASE re-set); 0 the goal-only form.
# 1 independent causes: + SKIP_K (z(-state) + z(-value) + z(-pi)) / sqrt(3) (fatigue, low interest, low conscientiousness).
# 2 the expected value of doing the work: s SKIP_PAV 2 (pav (1 - p) - pap p) in place of s SKIP_PAV pav (p = yesterday's
# accuracy), + SKIP_K (z(-value) + z(-state)) / sqrt(2). z: the cohort z-score that day. No draws in any form.
SKIP_FORM, SKIP_K = 1, 2.0
HARV_BASE, HARV_WA, HARV_PAP, HARV_MAP = -6.0, 1.0, 0.6, 0.8
HELP_MAP, HELP_PAV = 0.4, 0.5
# v5c
GAME_DISP_SD, HARV_DISP_SD = 1.2, 1.5
N_FRIENDS, PEER_SHARE, TEACHER_KNOWS, EXPLAIN_GAIN, MIS_PASS = 4, 0.4, 0.5, 0.3, 0.10
# Fix-queue row 50: MIS_PASS's two jobs, a friend passing a fragment while helping and a discussion partner's wrong
# answer adopted; < 0 = MIS_PASS (bit-identical). MIS_PASS_HELP 0 is the selection-only-peers rival's setting.
MIS_PASS_HELP, MIS_PASS_DISC = -1.0, -1.0
PARENT_HELP, REFUTE = 0.5, 0.2
SWITCH_K, CO_CONSTRUCT = 3.0, 0.15
ARG, MIS_ARG, HELP_SEL, F_MAX, SOC_SD = 4.0, 0.5, 4.0, 12, 0.7  # v5c2
# v5d: belonging, identity, agency (set before any v5d run)
APP_MEAN, APP_SD, AFF_MEAN, AFF_SD, STEREO_SHARE, RHO_APP = 1.0, 0.8, 1.5, 1.0, 0.3, 0.15
BS_TEACH, BS_PEER, BS_REC, BS_STEREO = 0.5, 0.3, 0.3, 0.5
RHO_ID, ID_REC, IDC, BEL_SKIP = 0.03, 0.5, 0.4, 0.8
RHO_TS, TS_AE, PROT_BASE, PROT_K = 0.3, 0.5, -8.0, 1.5
MEMORY, VIS_COST, VIS_PAP, BOARD_TOP = 12, 1.0, 0.3, 5
# v6a: levels of mastery, transfer span, discrimination (set before any v6a run)
FAM_G, FAM_LESSON, FAM_REC, FAM_HALF_X, FAIL_LEARN = 0.15, 0.3, 0.6, 3.0, 0.5
# Fix-queue rows 50 and 134: FAIL_LEARN's three jobs, each < 0 = FAIL_LEARN (bit-identical). KT_FAIL_CREDIT: a failed
# short attempt's gain factor (the PFA rival's failure credit, kt_mechanisms.yaml K3); REC_LEARN: a success through
# recognition alone; RESTUDY_LEARN: restudy()'s gain and a studied worked example's (R55_WE 2). Judgement.
KT_FAIL_CREDIT, REC_LEARN, RESTUDY_LEARN = -1.0, -1.0, -1.0
APPLY_SHARE, SPAN0, SPAN_G = 0.3, 0.3, 0.05
SPAN_CASE, SPAN_CMP, SPAN_INV = 0.05, 0.25, 0.25
SIM_MAX, DISC_G, DISC_ERR = 0.6, 0.08, 2.0
# Row 231's rival form, 'learned choice' (default off; diag/row230_il_b5_decomp.py): the choice of an uncued item's
# component is that component's own learned skill, gained only on a correct choice, by the known state.
R231, R231_G, R231_C0 = 0, 0.08, 0.0
# IL_D1, strategy choice separated from execution with discrimination learned from juxtaposition (on in the release
# base, D0063; 0 = the 1.0 form; the strategy-choice account, Taylor & Rohrer 2010, Rohrer 2012, Birnbaum et al. 2013). On:
# the similarity draw is rescaled to U(0, D1_SIM_MAX) (the same draw), an uncued item calls up a neighbour's procedure
# with chance sim x sigmoid(D1_C0 - discrimination) per side (ceiling .5 for the most similar kinds at D1_C0 0), and
# discrimination grows only on an uncued choice whose previous attempt that day was on a different component
# (juxtaposition, Birnbaum et al. 2013), by D1_G (1 + DISC_ERR confused). Execution is unchanged: blocked practice
# trains it under the cue. D1_G .092 is set by formula from Taylor & Rohrer (2010) Fig. 2B (discrimination errors 46%
# blocked, 10% interleaved): one session of 11 interleaved problems on each of three kinds at similarity 1 takes the mean
# confusion chance to 10/46 of its start (expected over random orders, Monte Carlo of this rule alone, 4,000 orders);
# no simulator reading set it.
IL_D1, D1_C0, D1_SIM_MAX, D1_G = 1, 0.0, 1.0, 0.092  # IL_D1: release base (D0063); 0 = the 1.0 form
# IL_D2, sequential attention (Carvalho & Goldstone 2014, 2017; D2): commonality per learner and component grows by
# D2_G (1 - r) on each attempt whose previous attempt that day was on the same component, and adds D2_B r (1 - s) logits
# to the component's execution, s its larger neighbour similarity on [0, 1] (blocking helps most for dissimilar kinds).
# On in the release base (D0063). D2_G and D2_B are not sourced (no source gives them); the values are stated, not fitted.
IL_D2, D2_G, D2_B = 1, 0.1, 0.5  # IL_D2: release base (D0063); 0 = off
NOTICE_K, NOTICE_0, RE_C = 8.0, 2.0, 1.0  # v6a2
# v6b: attribution and persistence (set before any v6b run)
STYLE_GEN, STYLE_DOM, AB0, EF0, EX0, SSB = 0.3, 0.8, -1.0, 0.0, -0.5, 0.5
AB_SUCC = 0.5  # #474: a success's base lift on the ability attribution (SSB adds to it); was a literal
MS_W, STAB_W, TASK_W, CLIM_W = 0.6, 2.0, 2.0, 0.5
AB_BETA, AB_PAV, HELP_TAU, EFF_TAU, EXT_VAL, HELP_DECAY = 0.02, 0.05, 0.3, 0.15, 0.01, 0.7
# Helplessness's carry past the school day (HELP_DAY; the order-baseline study).
# NOT FITTED, NOT REGISTERED, off by default and byte-identical off (checks/test_help_day.py). Off (0, the release):
# helpless decays by HELP_DECAY a school day with no bound, so on solvable practice its per-learner spread grows like a
# random walk in the number of failures, and through effort (concave above p .5, with the rapid-guess threshold below)
# it lowers the mean accuracy of any later topic in the domain: order-baseline found it is the whole of the release's
# wrong-sign order effect on practice accuracy in Caruso & Resnick 1971 and Resnick et al. 1970 designs (-0.08 SD; with
# helplessness held fixed +0.01, under HELP_DAY 1 +0.00), not the posttest one in a Sarama 2021 design. On (1): it
# lasts the school day it arises in and is cleared at its end. Diener & Dweck 1978 (pp. 453-457) observe the deterioration
# within one session of unsolvable problems and report nothing across days or topics; a learner's stable leaning to
# ability causes is carried by attribute()'s style and mindset terms, not by this state.
HELP_DAY = 0
Q0, Q_RUN, Q_AB, Q_PI, Q_MAP, Q_CLIM = -4.0, 0.74, 1.0, 0.5, 0.5, 0.5
# Fix-queue row 12: the quitting curve, behind QUIT_CURVE (0 off: the rule above, bit-identical; 1: position term;
# 2: position term and the flattened error-run step; the release base sets 2, D0009). quit_chance's slot is the
# attempt's 0-based position in its sitting; t = slot + 1. Odds x (max(t, QC_T0) / QC_T0) ** QC_GAMMA; Q_RUN x err_run
# becomes Q_RUN x min(err_run, 1) + QC_KSTEP x [err_run >= 2]. The constants' reasons join when their source is
# published (D0004).
QUIT_CURVE, QC_GAMMA, QC_KSTEP, QC_T0 = 2, 0.433, 0.181, 6  # QUIT_CURVE 2: release base (D0009), world default (D0026)
# v6c: knowledge in pieces (set before any v6c run)
N_PRIM, PRIM_OF_Q, SPILL, CUE_EVERY, EVERY_SHARE = 2, {1: 0, 3: 1, 5: 0}, 0.3, 0.7, 0.5
# v7a: rival fixes for over-predictable learners, chosen by the RIVAL environment variable (A, B, C)
RIVAL = os.environ.get("RIVAL", "")
TEST_SD, TEST_DIST, DRIFT_SD, DRIFT_HALF = float(os.environ.get("TEST_SD", 0.8)), 0.3, 0.4, 120
# OCC_SD (switch, default 0; 0.32 in the release base, D0007; P8 form triage 5 Nov, traces/p8_form_triage.md): a test sitting's occasion
# state. Every item of one sitting shifts the learner's logit by OCC_SD z, z ~ N(0, 1) per learner, calendar day and
# domain, from its own stream [seed, 9971, day, d], so two forms in one sitting (patterns.parallel_rel) share it and the
# pre and post sittings do not. 0 draws nothing: byte-identical.
OCC_SD = 0.32  # release base (D0007); world default since row 404 (D0026); 0.0 = off
# CURRIC_LESSON (switch, default 0; NOT REGISTERED; same trace; K21 stage 1): a lesson teaches toward the component's
# curriculum target T, its population-mean limit, at the population-mean rate: gain = G_LESSON mean(rate)
# max(0, 1 - theta/T); the learner's prep (L / mean L) and own rate leave the lesson. 0: the lesson as written.
CURRIC_LESSON = 0
# RATE_COMMON (switch, default 0; NOT REGISTERED; same trace; K21 3.1): rate() returns its population mean for every
# learner (per-opportunity learning rates barely differ). 0: the learner's own rate.
RATE_COMMON = 0
# CARRY-OVER (switches, default off; D0036; unsourced constants, set by a screen and a registered one-year run): the
# learning rate and working capacity act at an effective learning-conditions level eff = (1 - CARRY_KAPPA) w.cond +
# CARRY_KAPPA w.cond_hist, where w.cond is the cohort's learning-conditions level (b-equivalent SD units; COND_LEVEL at
# build, a harness may change it) and w.cond_hist its slowly updated record, += (w.cond - w.cond_hist) / CARRY_TAU each
# school day from the cohort's level at build: rate x exp(RATE_B eff), capacity + 0.8 eff. With w.cond steady, hist ==
# cond. Nothing in the model changes w.cond (which events are a change of conditions is not decided). Both 0: nothing
# is applied or updated, byte-identical.
COND_LEVEL = 0.0
CARRY_KAPPA = 0.0
CARRY_TAU = 360.0
# ABSENT_DAYS (switch, default 0; D0037; no dose constant): each learner misses ABSENT_DAYS school days a school year
# (days split at SUMMER_AT), drawn without replacement on its own stream [seed, 7940]. An absent learner does no
# assigned and no optional practice that day (the skip and optional draws are still made, so the main stream does not
# move; the day is counted as neither assigned nor skipped), is left out of that day's lesson, and is given it on the
# next present day through lessons()' targeted path (row 11). Forgetting and every other update run as for anyone.
# 0: nothing is drawn or masked, byte-identical.
ABSENT_DAYS = 0
# AGE_CYCLES (switch, default 0; NOT REGISTERED; step 2, the simulator target registration of 11 Nov 2026): age as
# an input. 0: build() returns the cohort at the model's default ages (8.5 at day 0); nothing else is drawn or run, so
# off is byte-identical. n > 0: build() switches on the v7b age machinery (start_adolescence) and runs the cohort through
# n two-grade cycles of school days (new_cycle between them, as adolescence.py does), so the world it returns starts its
# year at age 8.5 + 2n with its own history; year tallies a harness reads as one year's counts are zeroed at the start of
# that year (age_precycles). AGE_MS 1 (read only when AGE_CYCLES >= 2): the cohort moves to a middle school at the start
# of grade 7 (to_middle_school, cycle 2); 0 keeps a K-8 track. No high-school move is modelled.
AGE_CYCLES, AGE_MS = 0, 1
# V8_ADOL (switch, default 0; NOT REGISTERED; part 3, for the simulator target registration's age runs): the
# value stack (V8E, V8E2, V8F) in adolescence mode, teacher support counted once. 0: value_update refuses the stack with
# w.adol, as before (byte-identical). 1, with the stack on and w.adol:
#   (a) support once. weekly_adolescence's v7b term adds TV_W tsup (1 + LOW_W low) to value each week; v7b's base value
#       relaxes toward beta, where this term was support's only route. The stack's set point already carries perceived
#       support P = tsup + u, as z(P_class) and z(P - P_class) (V8E2_WPC, V8E2_WPU; V8F: the trait's class part f_C and
#       V8F_CP), calibrated, and a z-score is blind to the cohort's mean. Write tsup = m + (tsup - m), m the cohort mean
#       this week: the deviation is the set point's (counting it in TV_W too is the double count the refusal named);
#       the cohort level m reaches value nowhere else (it is how v7b's middle-school warmth drop WARM_DROP lowers
#       value). So TV_W keeps v7b's form on m only: TV_W m (1 + LOW_W low). Not counted: the moderation of the
#       deviation by low standing (LOW_W on tsup - m), which no stack term carries (a gap, not a second count).
#   (b) the adolescence terms persist under V8F. V8E / V8E2 relax value at RHO_VALUE a week, so a weekly increment there
#       (or in v7b's base) decays by (1 - RHO_VALUE) a week; V8F recomputes value from its parts every week, so
#       weekly_adolescence's increments (FIT_V, the cohort-level TV_W, FRIEND_V) would be erased a week later. Under V8F
#       they ride in an offset f_adol with the same decay: value = v8f_value + (1 - RHO_VALUE) f_adol, then the week's
#       increments are added and f_adol = value - v8f_value.
#   (c) with the stack, a two-grade cycle restarts V8F's summer step (f_summer, new_cycle) and age_precycles zeroes the
#       stack's year tallies (opt_n, opt_wk, quit_day, prac_day, rapid_d, v8e2_le, v8e2_le_n) with the others.
# Without the stack (v7b's base value) 1 changes nothing: support already has one route there. (Five of those tallies
# exist without the stack and carry across AGE_CYCLES pre-cycles at world defaults, where patterns.py's v8e2/v8e4/v8e5
# statistics still read them: an AGE_CYCLES gap on the base diagnostic stack, left to that switch's owner.)
V8_ADOL = 0
# NO_AGE_INPUT (switch, default 0; NOT REGISTERED; LearnerSim #342, the age-development rival "no age dependence beyond
# capacity"): 1 drops the cycle from age(), so every reader of age (puberty, peer weight, the optimism that fades with
# age in weekly_beliefs, the sleep window's age table, v8e2_sigma and v8f_ca under V8F_AF 4 / 1) sees the cohort's
# cycle-0 ages, 8.5 + day / 180, at every cycle. Capacity keeps its own clock (World.capacity) and still grows across
# cycles; the curriculum, carry, school move and every other cycle effect are unchanged. 0: byte-identical. Within
# cycle 0, so at AGE_CYCLES 0 and in an age run's first cycle, 1 changes nothing.
NO_AGE_INPUT = 0
# v7b: adolescence (off unless w.adol; set before any v7b run)
ONSET_MEAN, ONSET_SD, P_WIDTH, RESIST_SLOPE = 12.0, 1.0, 0.5, 0.15
AUT_NEED0, AUT_P, AUT_ELEM, AUT_MS, FIT_V, FIT_G = 0.0, 1.0, 0.5, -0.5, 0.004, 0.01
TV_W, LOW_W, FRIEND_V, OPT0, OPT_SLOPE = 0.004, 1.0, 0.02, 0.2, 0.04
WARM_DROP, CLIM_SHIFT, CARRY = 0.6, 0.5, 0.4
# v7c: conceptual change by prevalence (set before any v7c run)
SC_MAX, SC_REF, SC_ERR, RF_SC, RF_PRIM = 1.6, 0.04, 0.10, 0.3, 0.4
SLIP, KN_K = 0.05, 12.0  # v7d
# ATT_ETA0 (practice observation intercept, D0064; 0.0 = the base before D0064): a constant added to attempt()'s
# response logit, i.e. every item's difficulty as attempt() sees it shifted by -ATT_ETA0 (1PL). test_score's checks do
# not read it. Release base: fitted jointly with C4_ETA0, ASK_DT and the learning rates (D0064).
ATT_ETA0 = 3.40044
# ATT_ETA0_OBS (screen only; 0 = ATT_ETA0 as above): 1 applies ATT_ETA0 to the recorded outcome only (the log's
# `correct`, and w.att_y_obs for a harness), drawn on the same uniform as the outcome. Everything the world does with an
# attempt (help decisions, learning, stability, G9 events, the returned y its callers learn from) sees the release p.
ATT_ETA0_OBS = 0
# C4S_DIAG (on in the release base, D0064; 0 = the practice-log readout before D0064): C4S's source answered Eedi's diagnostic multiple-choice questions, a different instrument
# from tutored practice (Eedi M4: the thirds' questions ran at error rates .386 / .366 / .352). 1 logs a second outcome,
# `correct_diag`, drawn on the same uniform at C4_ETA0 in place of ATT_ETA0 (the instrument's own intercept), and
# patterns.v7d_end reads C4S from it. Everything else, learning included, is unchanged. Draw-free.
C4S_DIAG, C4_ETA0 = 1, 1.34405  # release base (D0064); 0, 0.0 before it
# ASK_DT (release base .220698, fitted jointly, D0064; 0.0 before D0064): shifts the help-ask rule's judged-success threshold and its cut-off (.5 and .6) together.
# A behavioural constant: refitted with ATT_ETA0, which raises judged success and so lowers asking (M4_isolates).
ASK_DT = 0.220698
SP_G, SP_T, HALF_MAX = 0.15, 10.0, 2000.0  # v7f
RELATIONAL = os.environ.get("RELATIONAL", "1") == "1"  # v7g
SP_G2, SP_FAIL, RG0, RG_K = 2.0, 0.85, -3.0, 4.0  # v7h
# M1F (out/audit/memory.md section 7; NOT REGISTERED, default off): a failed new-day retrieval followed by the answer
# no longer shrinks the half-life by SP_FAIL. Where the attempt encoded something (gain > 0) it lengthens it by a fixed
# fraction EPS_F of a success's spacing gain; where it encoded nothing (a bottom-out hint, a copied answer) it leaves it.
M1F = 0
EPS_F = 0.15
# SUMMER_USE (out/audit/summer-use.md; NOT REGISTERED, default off): maths use out of school over the first summer. A
# trait u = US_RH z(home) + sqrt(1 - US_RH^2) e; Poisson(US_RATE exp(US_SD u - US_SD^2/2)) uses, each of one maths
# component practised in the year, on a uniform day of the break: its decay restarts there and it gains
# US_G max(0, 1 - theta/L). Own stream [seed, 9940]: no other draw changes. US_RATE and US_G are calibration.
SUMMER_USE = 0
# M1S (out/audit/memory.md section 12; NOT REGISTERED, default off): a success's spacing gain saturates as the half-life
# grows, FSRS's S^-s term (H2 R1, 5.9): the gain is multiplied by (half / KC_HALF)^-MS_S, so it is unchanged at the
# starting half-life. Meant to pair with M1F (no shrink on failure).
M1S = 0
MS_S = 0.17
# CHUNK_1104 (out/audit/chunking.md section 4.i; NOT REGISTERED, default off): (1) pK grows only on attempts that used
# the chunked route ("takes over logistically with use", l.114); (2) rich_score contracts each formed chunk to one
# automated element of level mean(theta) * prof, as elements() does; a component in two formed chunks in one task
# goes to the edge with the higher pK (ties: the larger edge), the other is contracted over its remaining components.
CHUNK_1104 = 0
# XFER (out/audit/coupling.md section 2.2; NOT REGISTERED, default off): each direct gain on component B from an attempt
# or a lesson passes tau * S_AB * gain * max(0, 1 - theta_A/L_A) to each component A sharing a HYPER task with B,
# S_AB = 1/|partners(A)|; transferred gains do not cascade. XFER_TAU = 1, fixed by rule.
XFER = 0
# EXT_ALL_ROUTES (cognitive-load review 3 Nov 2026, mechanisms.yaml cognitive-load; NOT REGISTERED, default off): the
# task's extraneous elements (item_ext: presentation, visual search) are paid on the chunked route too; at 0 the chunked
# route skips them (a fluent learner pays no visual-search cost), as before.
EXT_ALL_ROUTES = 0
# GAME_HARD (K59, 3 Nov 2026; NOT REGISTERED, default 0): gaming onset rises on the items the learner is least likely to
# get right (harmful gaming sits on the least-known steps, Cocea et al. 2009; problem-level r(gaming, accuracy) -.21,
# Vanacore et al. 2024): + GAME_HARD (1 - p0) inside the goal-scaled onset logit. Magnitude unsourced; sign sourced.
GAME_HARD = 0.0
# Starting level (fix-queue row 26: the literal 0.12 k_tilde exp(0.2 h) as two constants; defaults = the literal):
START_SCALE, START_H = 0.12, 0.2
# START_RHO (switch, default 1; NOT REGISTERED; row 422 from row 411 K10, model/diag/ROW411-PRIOR-GAIN.md, proposal P1): the
# correlation of log theta0 with log k_tilde, the limit's own draw. theta0 = START_SCALE exp(START_RHO log k_tilde +
# sqrt(1 - START_RHO^2) u) exp(START_H h), u independent with log k_tilde's per-component mean and SD (learners), from its
# own stream [seed, 4111]. 1: the code as it stands, no draw (byte-identical); 0: a start independent of the limit.
START_RHO = 1.0
# LESSON_PREP (switch, default 1; NOT REGISTERED; row 422 from row 411 K11, proposal P2): the lesson's prep (L / mean L)
# is raised to this power in lessons() and _lesson_targeted(). 1: as it stands (not applied, byte-identical); 0: no L
# scaling, own rate and own headroom kept.
LESSON_PREP = 1.0
# Fix-queue row 113 (heavy batch H3): literals and function defaults as constants, defaults = the literals (bit-identical
# at default), so OVERRIDE and the judgement screen can set them. Judgement, no source (constant-provenance.json).
# Coupling loadings (build's omega): science q0-2 on maths, history q0-2 on verbal; the argument components q6-7,
# science on history and history on science.
OMEGA_SCI_MATHS, OMEGA_HIST_VERB, OMEGA_SCI_HIST, OMEGA_HIST_SCI = 0.5, 0.6, 0.3, 0.3
# The ceiling's shared learner factor: general = CEIL_B b + CEIL_H h (and its variance under APT_S).
CEIL_B, CEIL_H = 0.25, 0.15
# choose(): share of practice on the newest component, and of composite items (a curriculum policy).
CHOOSE_NEWEST, CHOOSE_COMPOSITE = 0.7, 0.3
# Practice accuracy (D0057; off by default). PRAC_SEL 1: the teacher picks each learner's
# practice item among the PRAC_M school items whose predicted success, from a noisy estimate of the learner's ability
# (SD PRAC_NOISE logit, own stream), is nearest PRAC_P (Rosenshine 2012, p. 17: about 80% success); 2: the same from
# the class mean ability. The w.rng draw count is unchanged. COMP_READY 1: composite items only on components the class
# has finished (all below the component taught now).
PRAC_SEL, PRAC_P, PRAC_NOISE, PRAC_M = 0, 0.8, 0.5, 4
COMP_READY = 0
# practice_game(): days the class practice game runs (patterns n1_tipping).
PG_DAYS = 40
# FAMILY_FORM: the pairing of the four taught domains the world uses (sc_group and the self-concept update's near and
# far domains, through family()); categorical, not a range. 0: FAMILY; 1: maths-verbal, science-history; 2:
# maths-history, science-verbal. FAMILY stays the real-world pairing the statistics read (near and far targets).
FAMILY_FORM = 0
FAMILY_FORMS = {1: {MATHS: VERBAL, VERBAL: MATHS, SCIENCE: HISTORY, HISTORY: SCIENCE},
                2: {MATHS: HISTORY, HISTORY: MATHS, SCIENCE: VERBAL, VERBAL: SCIENCE}}
XFER_TAU = 1.0
US_RH, US_SD, US_RATE, US_G = 0.25, 1.0, 4.0, 0.05
# Memory rivals (carried as an uncertainty band, traces/memory_ensemble.md; NOT REGISTERED, default off; never
# fitted). Closed forms of traces/memory_discriminators.md section 1, on recall theta only (familiarity keeps its rule).
# MEM_FLOOR 2 (R1, power law without floor): the gain above theta0 decays by ((1 + t_prev/h) / (1 + t_now/h))^MEM_C.
#   MEM_FLOOR 1 (the memory trio) is specified, not built, and is refused.
# MEM_SAV (R2, storage/retrieval savings): the gain of an attempt or lesson on a component below its peak is multiplied
#   by 1 + SAV_K S/L (never past the peak), S the component's realised gains so far (never decays).
# MEM_INTF (R3, interference clock): decay time advances per calendar day d by (1 + INTF_WG g_id / gbar_d) / m, g_id
#   learner i's new gain that day from attempts and lessons, gbar_d its population mean (a day with none ticks 1/m), and
#   m = 1 + INTF_WG x school days / calendar days of one cycle (term and summer), so the mean clock over a cycle is 1.
# None draws a number; at 0 each leaves the original code path untouched (names checked against world.py: none clash).
MEM_FLOOR = int(os.environ.get("MEM_FLOOR", "0"))
MEM_C = float(os.environ.get("MEM_C", "1.0"))
MEM_SAV = int(os.environ.get("MEM_SAV", "0"))
SAV_K = float(os.environ.get("SAV_K", "1.0"))
MEM_INTF = int(os.environ.get("MEM_INTF", "0"))
INTF_WG = float(os.environ.get("INTF_WG", "1.0"))
TWO_STORE = os.environ.get("TWO_STORE", "0") == "1"  # v7i (off by default from v7j: see README)
LAB_S0, CONS, LAB_G, LAB_FAIL = 2.0, 0.15, 3.0, 0.8
FB_S = 1.0  # v7k
# Fix-queue row 266 (diag/row266_fact_fix.py, which carries the derivations), default 0 = the code before it,
# bit-identical. 1 changes the FACT ENGINE only (fact_recall_p and fact_update_stability, called by patterns._facts,
# _retrieve, sp1f_spacing, ldf_practice, p9_testing and evaluate.run_facts); skill items (attempt, restudy, and
# workarounds' copy of attempt's memory term) are untouched:
#   (1) a first study of a fact leaves stability FACT_S_STUDY days (was STUDY_FRAC x S0 = 0.2): the value at which the
#       engine's one-study-one-test retained ratio at 7 days equals Roediger & Karpicke 2006 Exp 1 ST's 56/75 (p. 251);
#   (2) a failed retrieval with the answer shown is the failure rule (S x FAIL_FRAC) followed by one study of the fact,
#       capped at the stability a success at the same p would give (was max(S x FAIL_FRAC, FB_S x S0), which left a
#       failure above a success). No source number: Kornell, Hays & Bjork 2009 has been read (sizes re-read, no change to the value); unverified, band widened;
#   (3) a per-learner fact-memory term on the recall logit, N(0, FACT_SD), from its own stream ([seed, 2664]), sized to
#       Potkin & Bunney 2012 Table 1 p. 3 (implied true-score SD .043 awake, .104 after a night; midpoint .074).
FACT_FIX, FACT_S_STUDY, FACT_SD = 1, 11.0, 0.46  # FACT_FIX 1: release base (D0008), world default (D0026)
# Row 266 part 4 (diag/row266_fact_growth.py carries the derivation): FACT_FIX_GROWTH, default 0 = FACT_FIX as
# before, bit-identical; 1 needs FACT_FIX 1. Only fact_update_stability then reads FACT_G_S_STUDY (a first study),
# FACT_G_STAB (the success growth scale) and FACT_G_STUDY_FRAC (a later study's share, also the study after a failure
# with the answer shown) in place of FACT_S_STUDY, G_STAB and STUDY_FRAC, which keep their values, so skill items are
# untouched. Set on a replica of the fact equations as close to Roediger & Karpicke 2006's one-week retained ratios
# (pp. 250-253) as P9_testing's registered band allows; the restudy share is 0 because RK's ratio falls with restudy.
FACT_FIX_GROWTH, FACT_G_S_STUDY, FACT_G_STAB, FACT_G_STUDY_FRAC = 1, 6.75, 15.0, 0.0  # 1: release base (D0008, D0026)
# Row 266 part 5 (diag/row266_fact_shown.py carries the source and the pass rule): FACT_FIX_SHOWN, default 0 =
# FACT_FIX_GROWTH as before, bit-identical; 1 needs FACT_FIX_GROWTH 1. In fact_update_stability only: a failure with the
# answer shown is one study from the stability before the attempt (no halving first), still capped at the success; and
# a success on a fact with stability 0 is a first study then that success (was S0, below a first study). Kornell, Hays &
# Bjork 2009 (pp. 991-995): a failed attempt then the answer >= reading it; items answered correctly do better still.
FACT_FIX_SHOWN = 1  # release base (D0008); world default since row 404 (D0026); 0 = off
USE_KNOWN, USE_ELIM, SPACE_RULE = 1, 1, "v7h"  # switches for ablation (consolidate.py)
# Fix-queue row 250 (diag/row250_elim_correct.py; on by default since 20 Nov): 1 runs correct_error only on
# the fragment's own errors (miserr & mis_read), not on a wrong MC answer that option elimination put on the lure;
# 0 = the code before it.
ELIM_NO_CORRECT = 1
# Fix-queue row 263 (diag/row263_occ_task_fit.py; on by default since 20 Nov): a rich task's fit that varies by
# sitting (person x task x occasion; Shavelson, Baxter & Gao 1993; Ruiz-Primo, Baxter & Shavelson 1993), own stream per
# learner, setting and day. 4.79 sets var(p x t) / var(p x t x o, e) to the source's .508 (formula, size.json); 0 = before.
OCC_PT_SD = 4.79
# c4e (reviews/2026-11-01-c4-error-generation-design.md; stub), default 0: an effortful attempt at a short trap
# item is fragmentary with chance FRAG_H (1 - known(frac)) (frag_share): the fragment is not read out, production keeps
# its p, and a wrong multiple-choice answer lands on the misconception option at lure_pick(0) (no elimination). Its
# draws come from w.frag_rng only, a fixed count per call; 0, and 1 with FRAG_H 0, reproduce the base exactly.
FRAG, FRAG_H = 0, 0.0
# PSTATE (correction stub, after the c4f review; ADOPTED 2026-11-01, review, with a scope limit:
# rho = 1 is sourced only for near-identical same-cue items, over-applied to dissimilar items and repeats): in the no-learning probe answers
# (answer_short, answer_kind) learner i's right/wrong uniform on an item of component k is one U[i, k] shared by every
# item of k in the sitting (probe_u). P(right) per item is unchanged; two items of k disagree only where U falls between
# their p. It ties the final p, so slips and recognition guesses too; the MC landing, the misconception readout and
# FRAG's decision keep their own draws. attempt and test_score are out of scope; RESP_PERSIST is independent of it. A
# sitting is one harness call (new_sitting). 0 reproduces the pre-adoption base exactly.
PSTATE = 1
# c4m r2 (stub, after the c4m design review), default 0: each misconception component has three
# misconceptions, all keyed on every trap MC item (options right, j = 1 persistent, j = 2, 3 early). Whether the fragment
# fires is unchanged; which one answers is mis_which (v, v' per learner x component from their own stream, drawn in
# build whatever MISVAR). A fired MC answer lands on option j, a lure elimination on j = 1; miserr, correct_error and every
# trajectory are unchanged, nothing new is drawn, and the option is only logged (column `opt`) and returned by answer_kind
# (with_option). 0 reproduces the base exactly.
MISVAR = 0
# G9 (diag/g9_memory.py; default 0 = off; the release base sets 1, D0005): a memory level below the component. Per learner and
# component a labile trace, G (stored labile gain) and ret (its retrievability); theta holds G x ret, so every reader
# of theta (the check included) reads it. 1 F1 storage vs retrieval strength (Bjork & Bjork 1992), 2 F2 ACT-R
# activation (Pavlik & Anderson 2005), 3 F3 FSRS stability (2 and 3 since removed), 5 M1 multiplicative
# stability (D0062). No draws.
G9 = 5  # release base: M1 (D0063); F1 (1) from D0005 to D0063; world default since row 404 (D0026); 0 = off
G9_T1, G9_AS, G9_AR = 1.7435547991921907, 1.0, 19.95272917004801  # F1: Roediger & Karpicke 2006 Exp 2; G9_T1 the base's (D0006, D0026), rule's 3.4871
# F2's own constants (a, c, tau, s, h, presentations kept) went with F2's code; diag/g9_memory.py holds them
G9_EV_S = 15.0  # seconds of psychological time per event (judgement); read by _g9_tick
# G9_GFIX (D0060; on in the release base, D0063): the component decay above multiplies theta, which holds G x ret, while the
# level's own loss already lowers ret, so the labile part decays twice (g9_memory.py's 'small double count'; on the
# release base G x ret reached .59 against a theta gain of .26 by day 180). 1: the decay also multiplies G by the factor
# it applies to theta, so theta - G x ret (the durable part) and G x ret stay consistent. No draws.
G9_GFIX = 1  # release base (D0063); 0 = the double count, as from D0005 to D0063
# G9 5, M1 multiplicative stability (D0062; the release form since D0063; F1 is G9 1): m, the stability gain of a success at
# R = e^-1 (judgement, from B2's closed form), and S1, the stability in days set by the first success (FITTED to
# P13_summer_loss on spent seeds with G9_GFIX 1; 20, 30, 45 and 90 tried, D0062; refitted jointly with the practice
# constants to 33.6053, D0064; 30.0 from D0063 to D0064).
G9_M1_M, G9_M1_S1 = 5.0, 33.6053
# G9_M1_FB (0 = off = the release; M1 only; no draws). On (> 0), a failed retrieval followed by the answer (kind 0) gets a
# multiplicative stability gain like a success's: S = S0 x (1 + (G9_M1_FB - 1)(1 - R) / (1 - e^-1)), S0 = S once the trace has an
# event, else G9_T1, in place of the study increment; G9_M1_FB = G9_M1_M is a retrieval-sized gain for the failure. Lessons and
# restudy passes (kinds 2, 3) keep the study increment. A rival to M1's corrected-error rule, not fitted, no band.
G9_M1_FB = 0.0
# G9_TT, a durable trace beside M1's labile one (two-trace memory; 0 = off = the release; built on G9 5 only; no draws).
# Under M1 every gain enters the labile trace G and decays as exp(-t / S), so nothing taught is durable once S has passed.
# 1 CHAIN (consolidation; Murre, Chessa & Meeter 2013's memory chain, store 1 to store 2): store 1 drains at 1 / S in
#   all, of which G9_TT_MU per day is transfer, so of the labile part M1's decay removes a share c = min(1, G9_TT_MU x S)
#   stays in theta as durable gain (S the trace's stability at the decay). The durable part, theta - G x ret, then
#   follows the component decay above (half, floor), as it always has. CHAIN leaves G whole, so a retrieval after a fall
#   restores the kept share a second time: it creates strength. G9_CONS 4 (CHAINC) is the same share with conserving
#   bookkeeping, and is the form to use; CHAIN is kept as a named rival, not for adoption.
# 2 SPLIT (two rates at the gain; Smith, Ghazizadeh & Shadmehr 2006): a share G9_TT_RHO of every gain is durable from the
#   start (it never enters G); the rest is M1's labile trace.
G9_TT, G9_TT_MU, G9_TT_RHO = 0, 0.0, 0.0
# G9_DL, a degree-of-learning floor (C6; permastore: Bahrick 1984 pp. 1, 23; Bahrick et al. 1993 pp. 316, 320; 0 = off =
#   the release; built on G9 5 only; no draws; combinable with G9_TT). Per learner and component, a session is a day with a
#   G9 event at least G9_DL_GAP days after the last counted session (the first event counts). After n sessions a share
#   phi = 1 - (1 - G9_DL_PHI)^(n - 1) of the gain (top - theta0, top the highest theta reached at a G9 gain or event) is
#   permanent: neither the labile fall nor the component decay takes theta below theta0 + phi (top - theta0). One
#   session (massed practice, however long) keeps nothing; each further distributed session adds G9_DL_PHI of the rest.
G9_DL, G9_DL_PHI, G9_DL_GAP = 0, 0.0, 14.0
# G9_CONS, consolidation: a labile-to-durable transfer rule on M1 (0 = off = the release; built on G9 5 only, without G9_TT
#   or G9_DL; no draws). Transfer moves an amount T of latent labile strength out of G into the durable part (theta -
#   G x ret), so theta rises by T x (1 - ret) at the transfer and a later retrieval (ret back to 1) restores G - T, not G:
#   strength is conserved at full retrievability (G9_TT 1, CHAIN, keeps G whole, so a reactivation after a fall
#   restores the consolidated share a second time). G9_CONS_K is the rule's rate.
# 1 SLEEP: each calendar night j, T = K x G x ret_j (a share of the still-retrievable labile trace per night; a trace
#   already forgotten is not reactivated), capped so that the night's rise T x (1 - ret_j) is no more than the night's
#   labile fall G x (ret_j-1 - ret_j): consolidation can hold a fading trace, never raise it, so a lesson's kept share
#   never rises without practice (uncapped, it rose wherever K x S x (1 - ret) > 1).
# 2 RETR (testing-effect consolidation): at the first successful retrieval of a (learner, component) on a calendar day,
#   T = K x G after the event.
# 3 DOL (degree of learning): a share c = min(1, K x theta / limit) of the labile fall moves as ret falls (dG = c G dret,
#   so a step moves T = G (1 - exp(-c x (ret before - ret after)))), theta and the limit read after the last G9 event or
#   gain (the degree of learning reached), so c is fixed between events and the share does not depend on the step.
# 4 CHAINC: the same with c = min(1, K x S) (CHAIN's share, with the conserving bookkeeping above). The conserving form
#   is the one to use; CHAIN (G9_TT 1) keeps G whole after transferring, so it counts the share twice.
G9_CONS, G9_CONS_K = 0, 0.0
# G9 F1 time scale and reading (diag/g9_f1_timescale.py, row 58; NOT REGISTERED, 0/False = off = F1 as committed)
G9_F1_BLOCK = 0  # (a) events per R&K 5-minute period for an attempt or restudy pass (0: one event is one period)
G9_F1_SESS = 4  # release base (D0005, D0026). (b) events per learner, component and day that add storage (0: no cap)
G9_F1_RTRACE = True  # release base (D0005, D0026). (c) an event's R read on the trace: 0 before its first event, else G9_F1_RBAR x ret
G9_F1_RBAR = 0.75  # (c) the constants rule's R for a period at full retrievability (R&K 5-minute recall)
# Row 102 (diag/row102_g9_fit.py; 0 = off = the rule's G9_AR and G9_AS; the release base sets 1, D0006). On (1), the storage rates of
# the row-58 variants (Vbc) are G9_R102_AR and G9_R102_AS: a CALIBRATION on spent seeds to B1, B2 and P13_summer_loss
# (development evidence), chosen by a pre-registered pattern search; B1 z -2.35 -> -1.75, B2 unmoved, P13 .371 ->
# .271. Rule values for reference: G9_AR 19.95 (x8 here), G9_AS 1 (x0.5 here).
G9_R102 = 1  # release base (D0006); world default since row 404 (D0026); 0 = off
G9_R102_AR, G9_R102_AS = 159.62183336038407, 0.0625  # G9_R102_AS: release base (D0006, D0026); was 0.5
# Row 101 (diag/row101_disc_fit.py; NOT REGISTERED; 0 = off = SIM_MAX and DISC_G above). On (1): similarity U(0,
# R101_SIM_MAX), discrimination growth R101_DISC_G per uncued choice: a CALIBRATION on spent seeds to B5 (Taylor & Rohrer
# 2010, d 1.21) on the H1 + row 102 base: B5 g [sealed] -> [sealed] (z [sealed] -> [sealed]), no target away, BUT IL1_d1
# [sealed] -> [sealed] (band [sealed]-[sealed]) and B6_novice PASS -> FAIL. LEAVE OFF: B5 and IL1_d1 conflict on these constants (every
# setting read that raises B5 puts IL1_d1 above its band; fix-queue row 227). SIM_MAX [sealed] is the top of its range.
R101 = 0
R101_SIM_MAX, R101_DISC_G = 2.0, 1.28
# Rows 55 (diag/vbc_55_57.py; NOT REGISTERED, 0 = off = HEAD): a worked example. 1: an assisted short attempt's gain
# is halved only on an automated component (this module's docstring rule; the composite branch already does it).
# 2: also a study of the solution, not a retrieval: FAIL_LEARN gain, no spacing credit, item study, G9 study event.
R55_WE = 0
R55_GAIN = 1.0  # floor plant only: multiplies an assisted short attempt's gain
# Row 188 (diag/row188_redundancy_load.py; 0 = off; the release base's form is D0011's): M1, a redundancy load. On an assisted attempt
# the steps the learner already knows add R188_RED_C x sum(clip(theta / L, 0, 1)) over the item's components to the
# load (Kalyuga et al. 2001, 2003: integrating redundant guidance costs working memory), and the 0.5 halving is removed
# from both branches. 1: before capacity (spare capacity absorbs it); 2: after capacity. R188_RED_C is a grid (judgement).
R188_RED = 2  # release base (D0011); world default since row 404 (D0026); 0 = off
R188_RED_C = 32.0  # release base (D0011, D0026); 0.0 before
# Row 406 (D0017; 1 = D0011's form as built): which setting removes the 0.5 halving of an assisted attempt's gain.
# 1: removed whenever R188_RED is on (the load and the removal together). 0: kept even with R188_RED on (the load
# alone). 2: removed with R188_RED off as well (the removal alone). R188_GAIN and R188_MOT remove it whatever this says.
R188_NOHALF = 1
# Rows 55/188 rivals (diag/row188_rivals.py; NOT ADOPTED, 0 = off): R188_KNOWN counts M1's known steps as
# 0 the sum of clip(theta / L), 1 the sum of clip((theta / L - R188_TAU) / (1 - R188_TAU)), 2 their max over a
# composite's components, 3 their mean. R188_GAIN (H3, form): an assisted attempt's per-component gain is
# multiplied by max(0, 1 - R188_RHO x clip(theta / L)) and the 0.5 halving is removed. Grids are judgement.
R188_KNOWN = 4  # release base (D0011); world default since row 404 (D0026); 0 = off
R188_TAU = 0.0
R188_GAIN = 0
R188_RHO = 0.0
# Rows 55/188 follow-up (diag/row188_followup.py; NOT ADOPTED, 0 = off): R188_KNOWN 4 counts a known step by the model's
# known state, 1 / (1 + exp(-KN_K (theta / L - auto_at(ROLE_AUTO_KNOW)))) (Kalyuga & Sweller 2004: a step counts once it
# can be executed). R188_EI (H2-EI; Chen, Kalyuga & Sweller 2015, 2017): M1's load is multiplied by
# min(1, capacity / (n_un + 0.3 n_auto)) ** R188_EI_W. R188_MOT (H4-MOT; Rey & Buchwald 2011 pp. 35-36): on an assisted
# attempt effort tau moves by R188_MOT_C x (R188_MOT_M - the mean of clip(theta / L) over the item's components); no
# load, and the 0.5 halving removed. Grids are judgement.
R188_EI = 0
R188_EI_W = 1.0
R188_MOT = 0
R188_MOT_C = 0.0
R188_MOT_M = 0.5
GOAL_SCALE = 0.3  # v5b2: one scale on every motivation-to-behaviour link, calibrated on G1 (see README)
# Ablation switches (11 Nov 2026; out/audit/ablation-specs-2026-11-11.md, a working note not in this repository 1b and 8). Each
# isolates one mechanism's path that an older arm over-reached; at the values below every result is byte-identical to
# the code before they were added (traces/ablation_switch_tests.py). The older arms still reproduce: an OVERRIDE of
# GOAL_SCALE, REFUTE, KC_HALF or C_COUPLING acts as before.
#   ABL_GROWTH_COUP 1: World.limit returns k_tilde (growth coupling off). M stays at C_COUPLING, so lesson anchors still
#     read it; rival_coupling_cc GC 0. (C_COUPLING 0.0 also zeroes anchor_strength, which is 0/1e-9 only at exactly 0.)
#   ABL_ANCHOR 1: anchor_strength replaced by its cross-learner mean on the same state (rival_coupling_cc AE 0: the
#     dependence of lesson encoding on a learner's other components removed, mean kept); 2: anchor_strength 0 (what
#     C_COUPLING 0.0 does to anchors). ABL_GROWTH_COUP 1 + ABL_ANCHOR 2 restates C_COUPLING 0.0 exactly (but M).
#   GOAL_SCALE_GB, _HSG, _Q, _VIS: per-claim multipliers on GOAL_SCALE: goals-behaviour (effort, skip, optional
#     practice, careless, harvest), help-seeking-gaming (help propensity, gaming onset), attribution-persistence's
#     quitting term (Q_MAP) and peer-help-networks' board (VIS_PAP). The isolated no_goals arm is GOAL_SCALE_GB 0. Since
#     GOAL_SCALE_GB also scales the explain gate (EXPLAIN_GOAL_SCALE) and agentic engagement's goal terms
#     (AE_GOAL_SCALE), both 1 at the base, so no_goals needs no ABL_GOALS patch (row 222; constants below ABL_GOALS).
#   REFUTE_TEACH, REFUTE_DISC: multipliers on REFUTE in weekly teaching and in discussion learning. The isolated
#     no_teacher_refute arm is REFUTE_TEACH 0 with SC_REF 0; discussion keeps its refutation.
#   NO_DECAY 1: decay_to leaves recall and familiarity unchanged (component forgetting off; half-life dynamics are still
#     computed, so spacing and item memory read the same rules). KC_HALF 1e6 does not stop forgetting: spacing caps
#     half-lives at HALF_MAX and shrinks them on failure, and it also scales lesson-attachment's retention.
ABL_GROWTH_COUP = 0
ABL_ANCHOR = 0
GOAL_SCALE_GB, GOAL_SCALE_HSG, GOAL_SCALE_Q, GOAL_SCALE_VIS = 1.0, 1.0, 1.0, 1.0
REFUTE_TEACH, REFUTE_DISC = 1.0, 1.0
NO_DECAY = 0
# Ablation switches for the six arms found defective (12 Nov 2026; boundaries in mechanism_map.yaml
# `ablations`). Each removes one named mechanism's remaining path; at 0 every result is byte-identical to the code before
# (traces/ablation_defect_tests.py). None adds or removes a draw of its own; under ABL_MIS a trap error no fragment
# answers enters option elimination's lure draw, as every non-fragment error does in the base.
#   ABL_MIS 1: misconceptions off: no fragment at build (the prevalence draw is still made), mis_set writes nothing (no
#     fragment is created later), fires() is False on every trap item whatever the priority, readout's fragmentary
#     share is False. no_misconceptions = ABL_MIS 1 (MIS_PREV 0 left a fragment at priority 0 still firing).
#   ABL_TASK_CLASS 1: rich_score's task-class scaling 2 sigmoid(-psi) off (as psi 0 for every learner); psi is still
#     drawn and the wrong-turn cascade kept. no_task_class = ABL_TASK_CLASS 1 (G_TASK 0 is the base since S1).
#   ABL_BELONGING 1: identity built at its cohort mean per domain and never updated, and belonging's term in agentic
#     engagement replaced by its cohort mean. no_belonging = this with BS_TEACH, BS_PEER, BS_REC, BS_STEREO, BEL_SKIP,
#     PROT_K 0 (the 12 Nov arm left BS_STEREO and identity).
#   ABL_PEERS 1: friendship's appraisal input (weekly_belonging's peer source) 0. no_peers = this with PEER_SHARE 0.
#   ABL_GOALS 1: the two goal reads no GOAL_SCALE_* scaled before: the explain gate reads a deranged other
#     learner's mastery goal (own stream [seed, 7411], fixed per world), and agentic engagement's goal term is its cohort
#     mean that week. The 12 Nov no_goals arm was this with GOAL_SCALE_GB 0; since no_goals is GOAL_SCALE_GB 0
#     alone (kept so the old arm reproduces as an override; it takes precedence over the terms).
#   no_attribution needs no code: AB_BETA, AB_PAV, HELP_TAU, EFF_TAU, EXT_VAL, Q_AB 0 (Q_RUN, not attribution, kept).
ABL_MIS = 0
ABL_TASK_CLASS = 0
ABL_BELONGING = 0
ABL_PEERS = 0
ABL_GOALS = 0
# Row 222 (19 Nov 2026; pre-registration and sources: diag/_row222.py; reviews/2026-11-19-row222-briefing.md):
# agentic engagement and who explains as rival explanations, each a default-off switch with a prior weight (the centre
# of a sourced interval, mechanisms.yaml) and a scale of 1. Every switch off and every scale 1: byte-identical.
#   AE_GOAL_SCALE: scale on engagement's goal terms, times GOAL_SCALE_GB (no_goals); below 1 the mastery term shrinks
#     toward its cohort mean (0.5 (m + s (g - m))) and the performance-approach term (AE_PAP) by s.
#   AE_SRC 1: the mastery slope 0.5 per goal unit becomes AE_SD_REF AE_MAP_W per SD (r .28 [.11, .43], Jiang & Zhang
#     2021 Table 1; W .107 [0, .247]). AE_PAP 1: + AE_PAP_W .21 [0, .31] per SD of performance-approach (Jiang & Zhang
#     Fig. 2). AE_INT 1: + AE_INT_W .44 [.35, .52] per SD of value (Reeve 2013 Table 5). AE_EFF 1: + AE_EFF_W .40
#     [.32, .63] per SD of self-concept (Reeve 2013 Table 1, p. 583). AE_AUT 1: + AE_AUT_W .12 [0, .14] per SD of last
#     week's teacher support (Jang et al. 2024; Reeve 2013 Study 3 beta .09 n.s.). Rival terms are AE_SD_REF x W x z
#     (AE_SD_REF the base engagement's weekly SD, .79), mean 0.
#   EXPLAIN_GOAL_SCALE: scale on who-explains' goal term, times GOAL_SCALE_GB. In the gate form (EXPLAIN_PROB 0) an
#     automated friend explains with chance s [mastery goal > 0] + (1 - s) EXPLAIN_RATE (at s 1 the gate, no draw).
#   EXPLAIN_PROB 1: chance sigmoid(logit EXPLAIN_RATE - s EXPLAIN_PAP_W z(performance-approach)); no mastery term
#     (Poortvliet et al. 2007, etap2 .04-.07 and mastery .00, pp. 1440, 1442: slope .438 [.371, .497]). EXPLAIN_RATE:
#     the base share of automated non-passing friends who explain (diag/_row222.py rule). Draws come from the
#     world's own stream [seed, 7412], made when first needed. EXPLAIN_LOG 1: record each such event (no draw).
AE_GOAL_SCALE, AE_SRC, AE_MAP_W = 1.0, 0, 0.107
AE_PAP, AE_PAP_W = 0, 0.21
AE_INT, AE_INT_W, AE_INT_SCALE = 0, 0.44, 1.0
AE_EFF, AE_EFF_W, AE_EFF_SCALE = 0, 0.40, 1.0
AE_AUT, AE_AUT_W, AE_AUT_SCALE = 0, 0.12, 1.0
AE_SD_REF = 0.79
EXPLAIN_GOAL_SCALE, EXPLAIN_PROB, EXPLAIN_RATE, EXPLAIN_PAP_W = 1.0, 0, 0.516, 0.438
EXPLAIN_LOG = 0
# QUIT_LOG 1 (diagnostics; draws nothing): the log gains a boolean column `quit`, True on a failed attempt whose quit
#   draw (quit_chance) ended the domain's sitting while planned slots remained. A sitting's last attempt that is not a
#   quit ended because the day's planned slots ran out (a forced end, the school-day budget), including a failed last
#   slot whose quit draw fired: the sitting was ending anyway. Every attempt logged outside school_day's sitting loop is
#   False. Off, the log has no such column.
QUIT_LOG = 0
# Defect fixes (12 Nov 2026; a working note not in this repository fix-queue rows 8-11; evaluator/HOLES.md and
# evaluator/workarounds.py, whose tests are their acceptance tests). Each is off by default (a module switch at 0, or a
# keyword at its default) and every result is then byte-identical to the code before (traces/ablation_switch_tests.py;
# traces/defect_fix_tests.py checks each fix against its evaluator workaround):
#   row 8  attempt(hints=False): no learner asks for help on that call (help propensity 0; the ask and peer draws are
#          still made) while rapid guessing, gaming/careless/harvest/protest and attribution (and so quitting) run as
#          usual. help_ok=False still switches all of them off; HELP_OK_SPLIT 1 makes help_ok=False mean hints off only,
#          so the patterns.py harnesses that pass it (sp1_spacing, il_interleaving, ld_practice, le_transfer, tf_tg) keep
#          disengagement and attribution. Off, both are the code before.
#   row 9  test_score(item_table=True): each check item is one of its component's own ITEMS_PER_COMP items, at the world's
#          difficulty (delta_item, and item_a under OBS_2PL), so a check's difficulty can be set; offset adds to every
#          item's difficulty (on either path). False / 0.0: the fresh table as before.
#   row 10 restudy(item_memory=True): also restudies one practice item per learner (short_item, as practice draws it):
#          update_stability(study=True) and last_seen. Which item, and one per restudy, are the evaluator's choices,
#          not a sourced rule. False: the component and familiarity only, as before.
#   row 11 lessons(w, idx, ks): the curriculum's attachment path (encoding from anchors, G_UNANCHORED, hybrid
#          misconceptions, half-life KC_HALF exp(BETA_LAMBDA (A - ENC_MID))) for learners idx on components ks, on any
#          day; lessons(w) is the curriculum's lesson as before. LESSON_ONE_PATH 1: case_lesson (and refutation_lesson,
#          which calls it) teaches through that path, keeping only its kind's span widening, so a harness lesson and a
#          curriculum lesson set knowledge and half-life the same way. 0: case_lesson as before (build-time half-life).
HELP_OK_SPLIT = 0
LESSON_ONE_PATH = 0

# (fixstage port: H1 row 50's GOAL_SCALE_GB = -1.0 dropped; main's GOAL_SCALE_GB, a multiplier on GOAL_SCALE at 1.0,
# landed 12 Nov and is kept, with the goal-behaviour lines in main's form.)


def _part(v, shared):
    """A split constant (rows 27, 50, 134): v, or the shared constant where v < 0."""
    return shared if v < 0 else v


def comp(d: int, q: int) -> int:
    return d * PER_DOMAIN + q


def calendar(day: int) -> int:
    return day + 2 * (day // 5) + (SUMMER_DAYS if day >= SUMMER_AT else 0)


def v8e_sig0():
    """V8E_SIG0 scaled by the day-0 value draw's SD relative to its defaults (row 113): V8E_SIG0 at default."""
    return V8E_SIG0 * (float(np.hypot(VALUE_SD_G, VALUE_SD_D)) / _VALUE_SD_REF)


def family():
    """The pairing of taught domains the world uses (FAMILY_FORM, row 113); FAMILY at default."""
    return FAMILY if FAMILY_FORM == 0 else FAMILY_FORMS[FAMILY_FORM]


def sc_group():
    """Broad self-concept group of each domain: the lower index of its family() pair, else itself."""
    fam = family()
    return np.array([min(d, fam.get(d, d)) for d in range(N_DOMAINS)])


def sc_residual(w):
    """Self-concept residual: general (SC_PHI), broad group (SC_PSI) and domain-specific parts."""
    phi, psi = (V8E2_PHI, V8E2_PSI) if V8E2 else (SC_PHI, SC_PSI)
    return (np.sqrt(phi) * w.sc_g + np.sqrt(psi) * w.sc_b[:, sc_group()]
            + np.sqrt(max(0.0, 1 - phi - psi)) * w.sc_u)


def obs_item_sd(composite=False):
    """SD of an item's own difficulty term: .6 (.5 for a composite item) off; on, what brings the total to
    OBS_B_RATIO x OBS_ABILITY_SD (a composite item has no component term)."""
    if not OBS_2PL:
        return 0.5 if composite else 0.6
    total = OBS_B_RATIO * OBS_ABILITY_SD
    return total if composite else float(np.sqrt(total ** 2 - OBS_COMP_SD ** 2))


def obs_loga_sd(mc):
    """SD of log discrimination by format (OBS_2PL): multiple choice OBS_LOGA_SD, constructed response OBS_LOGA_SD_CR."""
    return np.where(mc, OBS_LOGA_SD, OBS_LOGA_SD_CR)


def item_eta(w, A, item):
    """Ability minus item difficulty, times the item's discrimination under OBS_2PL (1PL off)."""
    if not OBS_2PL:
        return A - w.delta_item[item]
    return w.item_a[item] * (A - w.delta_item[item])


def resp_sd():
    return float(np.sqrt(IDIO_SD ** 2 + (np.pi ** 2 / 3) * (1 - S_RESP ** 2)))


def logistic_resp(eta):
    return 1 / (1 + np.exp(-eta / (S_RESP if RESP_PERSIST else 1.0)))


def drift_resp(w):
    """One day of drift in the persistent response state (RESP_PERSIST)."""
    rho = np.exp(-1.0 / RESP_TAU)
    w.idio *= rho
    w.idio += (np.sqrt(1 - rho ** 2) * resp_sd() * w.resp_rng.standard_normal(w.idio.shape)).astype(np.float32)


def retrievability(S, t):
    return np.where(S > 0, (1 + FSRS_F * np.maximum(t, 0) / np.maximum(S, 1e-6)) ** -FSRS_C, 0.0)


@dataclass
class World:
    rng: np.random.Generator
    b: np.ndarray
    pi: np.ndarray
    h: np.ndarray
    x: np.ndarray
    cls: np.ndarray
    incentive: np.ndarray
    k_tilde: np.ndarray
    theta: np.ndarray
    beta: np.ndarray
    value: np.ndarray
    M: np.ndarray
    omega: np.ndarray
    delta_item: np.ndarray
    idio: np.ndarray
    last_seen: np.ndarray
    stab: np.ndarray
    rev_day: np.ndarray
    hyper: list
    chunked: np.ndarray
    together: np.ndarray
    chunk_day: np.ndarray
    yesterday_acc: np.ndarray
    state: np.ndarray
    week_correct: np.ndarray
    week_n: np.ndarray
    day: int = 0
    log: dict = field(default_factory=dict)
    psi: np.ndarray = None
    engage: np.ndarray = None
    last_prac: np.ndarray = None
    peak: np.ndarray = None
    theta0: np.ndarray = None
    decay_cal: int = 0
    # v5a
    disc: np.ndarray = None
    disc_n: np.ndarray = None
    pK: np.ndarray = None
    prof: np.ndarray = None
    last_fail: np.ndarray = None
    mis: np.ndarray = None
    mis_peak: np.ndarray = None
    prim: np.ndarray = None
    prim_peak: np.ndarray = None
    prim_of: np.ndarray = None
    item_ctx: np.ndarray = None
    readout_u: np.ndarray = None
    sc: np.ndarray = None
    practice_items: np.ndarray = None
    practice_n: np.ndarray = None
    half: np.ndarray = None
    prac_n: np.ndarray = None
    item_ext: np.ndarray = None
    item_mc: np.ndarray = None
    item_trap: np.ndarray = None
    mis_comps: tuple = ()
    # v5b
    goal_trait: np.ndarray = None
    goal_state: np.ndarray = None
    climate: np.ndarray = None
    gaming: np.ndarray = None
    assigned: np.ndarray = None
    skipped: np.ndarray = None
    # v5c
    game_disp: np.ndarray = None
    harv_disp: np.ndarray = None
    friends: np.ndarray = None
    teacher_knows: np.ndarray = None
    parent: np.ndarray = None
    par_sup: np.ndarray = None
    par_int: np.ndarray = None
    help_edges: list = None
    afford: np.ndarray = None
    app_trait: np.ndarray = None
    app_state: np.ndarray = None
    stereo: np.ndarray = None
    ident: np.ndarray = None
    warmth: np.ndarray = None
    tsup: np.ndarray = None
    ae: np.ndarray = None
    help_recv: np.ndarray = None
    help_recv_year: np.ndarray = None
    help_given: np.ndarray = None
    help_given_year: np.ndarray = None
    rapid_n: np.ndarray = None
    dur: np.ndarray = None
    lab: np.ndarray = None
    lab_S: np.ndarray = None
    lab_t: np.ndarray = None
    theta_last: np.ndarray = None
    day_tried: np.ndarray = None
    day_succ: np.ndarray = None
    hide: np.ndarray = None
    board: bool = False
    opt_correct: np.ndarray = None
    weekly_ae: list = None
    drift: np.ndarray = None
    adol: bool = False
    cycle: int = 0
    onset: np.ndarray = None
    aut_offer: np.ndarray = None
    theta_start: np.ndarray = None
    fam: np.ndarray = None
    fam_peak: np.ndarray = None
    span: np.ndarray = None
    discrim: np.ndarray = None
    sim: np.ndarray = None
    item_dist: np.ndarray = None
    item_level: np.ndarray = None
    lure: np.ndarray = None
    mindset: np.ndarray = None
    style: np.ndarray = None
    errclim: np.ndarray = None
    err_run: np.ndarray = None
    helpless: np.ndarray = None
    last_attr: np.ndarray = None
    attr_counts: np.ndarray = None
    quit_days: np.ndarray = None
    prac_days: np.ndarray = None
    su_done: bool = False  # SUMMER_USE: the first summer's uses have been applied
    su_u: np.ndarray = None
    su_n: np.ndarray = None
    mem_S: np.ndarray = None  # MEM_SAV: each component's realised gains so far (storage strength)
    ic_clk: np.ndarray = None  # MEM_INTF: each learner's interference clock at the start of each calendar day
    ic_gain: dict = None  # MEM_INTF: calendar day -> each learner's new gain that day
    ic_upto: int = 0  # MEM_INTF: ic_clk is filled up to this calendar day

    def limit(self):
        if ABL_GROWTH_COUP:  # growth coupling off (ablation): M is kept for lesson anchors
            return self.k_tilde.copy()
        return self.k_tilde + self.theta @ self.M.T

    def capacity(self):
        if COND_LEVEL or CARRY_KAPPA:  # D0036
            return 0.8 * _cond_eff(self) + (3.0 + 0.8 * self.b + 0.25 * (self.day + 360 * self.cycle) / 180)
        return 3.0 + 0.8 * self.b + 0.25 * (self.day + 360 * self.cycle) / 180


def _cond_eff(w):
    """D0036: the effective learning-conditions level, blending the current level with its slow record."""
    return (1 - CARRY_KAPPA) * w.cond + CARRY_KAPPA * w.cond_hist


def _check_effort_state():
    if not EFF_HALF > 0:
        raise ValueError(f"EFF_HALF must be > 0 school days, got {EFF_HALF}")
    if ENG_EPISODE not in (0, 1):
        raise ValueError(f"ENG_EPISODE must be 0 or 1, got {ENG_EPISODE}")
    if STATE_HL_SHORT > 0 and EFF_HALF != 10.0:
        raise ValueError("set the day state's half-life with EFF_HALF or STATE_HL_SHORT, not both")


class ConfigError(ValueError):
    """A combination of switches the model does not build, refused when the world is built."""


def _check_memory_config():
    """The memory switches' combinations that are built. The memory rivals (MEM_FLOOR 2, MEM_SAV, MEM_INTF, TWO_STORE)
    are built on the one-store decay, not under G9's two-trace world: with G9 on they raised NotImplementedError at the
    first lesson or attempt, so the rival cards (mechanisms.yaml) say to run them with G9=0, and this refuses them at
    build. G9_TT, G9_DL and G9_CONS are built on G9 5 (M1) only and are not combined with one another."""
    if G9:
        on = [s for s, v in (("MEM_FLOOR", MEM_FLOOR), ("MEM_SAV", MEM_SAV), ("MEM_INTF", MEM_INTF),
                              ("TWO_STORE", TWO_STORE)) if v]
        if on:
            raise ConfigError(f"{', '.join(on)} (memory rival) is built on the one-store decay, not under G9 {G9}: "
                              f"set G9=0 with it")
    if G9_TT and (G9 != 5 or G9_TT not in (1, 2)):
        raise ConfigError(f'G9_TT {G9_TT}: 1 (CHAIN) and 2 (SPLIT) are built, on G9 5 (M1) only (G9 is {G9})')
    if G9_DL and (G9 != 5 or G9_DL != 1 or R30_FLOOR_GAIN or SUMMER_USE):
        raise ConfigError(f'G9_DL {G9_DL}: 1 is built, on G9 5 (M1), without R30_FLOOR_GAIN or SUMMER_USE')
    if G9_CONS and (G9 != 5 or G9_CONS not in (1, 2, 3, 4) or G9_TT or G9_DL):
        raise ConfigError(f'G9_CONS {G9_CONS}: 1-4 are built, on G9 5 (M1), without G9_TT or G9_DL')


def build(seed: int = 0) -> World:
    _check_effort_state()
    _check_memory_config()
    rng = np.random.default_rng(seed)
    n = N_LEARNERS
    b, pi, h = rng.normal(size=n), rng.normal(size=n), rng.normal(size=n)
    x = rng.normal(size=(n, N_SETTINGS))
    order = np.argsort(h + rng.normal(scale=1.0, size=n))
    cls = np.empty(n, int)
    cls[order] = np.arange(n) // CLASS_SIZE
    incentive = rng.normal(scale=0.3, size=cls.max() + 1)

    omega = np.zeros((K, N_DOMAINS))
    for d in range(N_DOMAINS):
        omega[comp(d, 0):comp(d, 0) + PER_DOMAIN, d] = 1.0
    for q in (0, 1, 2):
        omega[comp(SCIENCE, q), MATHS] = OMEGA_SCI_MATHS
        omega[comp(HISTORY, q), VERBAL] = OMEGA_HIST_VERB
    for q in (6, 7):
        omega[comp(SCIENCE, q), HISTORY] = OMEGA_SCI_HIST
        omega[comp(HISTORY, q), SCIENCE] = OMEGA_HIST_SCI
    raw = omega @ omega.T + M0
    np.fill_diagonal(raw, 0.0)
    M = raw * C_COUPLING / max(abs(np.linalg.eigvals(raw)))

    general = CEIL_B * b[:, None] + CEIL_H * h[:, None]
    if APT_S > 0:  # same mean and variance per ceiling; part of it moves to a broad aptitude
        f = np.random.default_rng(seed + 7730).standard_normal((n, 2))  # quantitative, verbal
        grp = {MATHS: 0, SCIENCE: 0, CHESS: 0, VERBAL: 1, HISTORY: 1}
        fk = np.column_stack([f[:, grp[k // PER_DOMAIN]] if k // PER_DOMAIN in grp else np.zeros(n) for k in range(K)])
        has = np.array([k // PER_DOMAIN in grp for k in range(K)])
        general = np.where(has, np.sqrt(1 - APT_S) * general + np.sqrt(APT_S * (CEIL_B ** 2 + CEIL_H ** 2)) * fk, general)
    k_tilde = np.exp(general + 0.2 * rng.normal(size=(n, K)))
    if not 0 <= START_RHO <= 1:
        raise ValueError(f"START_RHO must be in [0, 1], got {START_RHO}")
    if not LESSON_PREP >= 0:
        raise ValueError(f"LESSON_PREP must be >= 0 (0: no L scaling), got {LESSON_PREP}")
    if START_RHO != 1:  # row 422: stream [seed, 4111] is drawn only off the default
        lk = np.log(k_tilde)
        u = lk.mean(0) + lk.std(0) * np.random.default_rng([seed, 4111]).standard_normal((n, K))
        theta = START_SCALE * np.exp(START_RHO * lk + np.sqrt(1 - START_RHO ** 2) * u) * np.exp(START_H * h[:, None])
    else:
        theta = START_SCALE * k_tilde * np.exp(START_H * h[:, None])
    beta = VALUE_SD_G * rng.normal(size=(n, 1)) + VALUE_SD_D * rng.normal(size=(n, N_DOMAINS))
    value = beta.copy()

    comp_offset = rng.normal(scale=OBS_COMP_SD if OBS_2PL else 0.3, size=K)
    n_short = K * ITEMS_PER_COMP
    hyper = [(d, tuple(comp(d, q) for q in e)) for d in TAUGHT for e in HYPER]
    n_items = n_short + len(hyper) * COMPOSITE_ITEMS
    delta_item = np.concatenate([np.repeat(comp_offset, ITEMS_PER_COMP) + rng.normal(scale=obs_item_sd(), size=n_short),
                                 rng.normal(scale=obs_item_sd(True), size=len(hyper) * COMPOSITE_ITEMS)])
    idio = rng.normal(scale=IDIO_SD, size=(n, n_items)).astype(np.float32)
    if RESP_PERSIST:
        idio = np.random.default_rng(seed + 7710).normal(scale=resp_sd(), size=(n, n_items)).astype(np.float32)
    psi = rng.normal(size=(n, N_TASK_CLASSES))  # in units of the realised spread of task level; see rich_score
    w = World(rng=rng, b=b, pi=pi, h=h, x=x, cls=cls, incentive=incentive, k_tilde=k_tilde,
                 theta=theta, beta=beta, value=value, M=M, omega=omega, delta_item=delta_item, idio=idio,
                 last_seen=np.full((n, n_items), -999, np.int32), stab=np.zeros((n, n_items), np.float32),
                 rev_day=np.zeros((n, n_items), np.int32), hyper=hyper,
                 chunked=np.zeros((n, len(hyper)), bool), together=np.zeros((n, len(hyper)), np.int32),
                 chunk_day=np.full((n, len(hyper)), -1, np.int32), yesterday_acc=np.full((n, N_DOMAINS), 0.7),
                 state=rng.normal(scale=state_sd(), size=n), engage=rng.normal(scale=ENGAGE_SD * ENG_EPISODE, size=n),
                 week_correct=np.zeros((n, N_DOMAINS)), week_n=np.zeros((n, N_DOMAINS)),
                 log={k: [] for k in ("learner", "day", "item", "comp", "hyper", "domain", "correct", "assist",
                                      "rt", "help", "route", "miserr", "miserr_elim", "behav", "guess", "ask")
                      + (("frag",) if FRAG else ()) + (("opt",) if MISVAR else ()) + (("quit",) if QUIT_LOG else ())})
    w.psi = psi
    w.last_prac = np.full((n, K), -1, np.int32)
    w.peak = theta.copy()
    w.theta0 = theta.copy()
    ne = len(hyper)
    w.disc = np.zeros((n, ne), bool)
    w.disc_n = np.full((n, ne), -1, np.int32)
    w.pK = np.zeros((n, ne))
    w.prof = np.zeros((n, ne))
    w.last_fail = np.zeros((n, ne), bool)
    w.mis_comps = tuple(comp(d, q) for d in TAUGHT for q in (1, 3, 5)[:MIS_PER_DOMAIN])
    w.prim_of = np.full(K, -1)
    for j_d, d in enumerate(TAUGHT):
        for q, j in PRIM_OF_Q.items():
            w.prim_of[comp(d, q)] = j_d * N_PRIM + j
    has = rng.random((n, len(TAUGHT) * N_PRIM)) < MIS_PREV
    if ABL_MIS:  # ablation: no fragment (the draw above is still made)
        has[:] = False
    level0 = np.where(has, 0.9 * rng.beta(2, 2, size=has.shape), 0.0)
    w.prim = np.stack([level0, level0], axis=2)  # school, everyday framing
    w.prim_peak = w.prim.copy()
    w.half = np.full((n, K), KC_HALF)
    w.prac_n = np.zeros((n, K), np.int32)
    w.item_ext = rng.choice(3, size=n_items, p=EXT_PROBS)
    w.item_mc = rng.random(n_items) < MC_SHARE
    RSP.GUESS = {(4, 1): OBS_C_MC} if OBS_2PL else {}  # the MC lower asymptote on four options, one keyed
    w.item_a, w.obs_rng = None, None
    if OBS_2PL:  # discrimination per item, own stream; a composite item's format is CR when COMPOSITE_CR
        fmt_mc = w.item_mc & (np.arange(n_items) < n_short) if COMPOSITE_CR else w.item_mc
        w.item_a = np.exp(obs_loga_sd(fmt_mc) * np.random.default_rng([seed, 2201]).standard_normal(n_items))
        w.obs_rng = np.random.default_rng([seed, 2202])  # test_score's fresh items
    item_comp = np.r_[np.arange(n_short) // ITEMS_PER_COMP, np.full(n_items - n_short, -1)]
    w.item_trap = np.isin(item_comp, w.mis_comps) & (rng.random(n_items) < TRAP_SHARE)
    w.item_ctx = (w.item_trap & (rng.random(n_items) < EVERY_SHARE)).astype(int)
    w.readout_u = rng.random((n, len(TAUGHT) * N_PRIM, 2))
    w.sc = np.ones((n, K, 2))
    w.sc[:, :, 1] = CUE_EVERY
    w.practice_items = np.zeros((K, ITEMS_PER_COMP), int)
    w.practice_n = np.zeros(K, int)
    for k in range(K):
        ok = [it for it in range(k * ITEMS_PER_COMP, (k + 1) * ITEMS_PER_COMP) if w.item_ctx[it] == 0]
        w.practice_items[k, :len(ok)] = ok
        w.practice_n[k] = len(ok)
    general = rng.normal(size=(n, 4)) @ np.linalg.cholesky(GOAL_CORR).T
    w.goal_trait = general[:, None, :] + GOAL_DOMAIN_SD * rng.normal(size=(n, N_DOMAINS, 4))
    w.goal_state = np.zeros((n, N_DOMAINS, 4))
    w.climate = rng.normal(scale=0.5, size=(cls.max() + 1, 2))  # mastery, performance climate
    w.gaming = np.zeros((n, N_DOMAINS), np.int32)
    w.assigned = np.zeros((n, N_DOMAINS))
    w.skipped = np.zeros((n, N_DOMAINS))
    w.game_disp = rng.normal(scale=GAME_DISP_SD, size=n)
    w.harv_disp = rng.normal(scale=HARV_DISP_SD, size=n)
    lvl = k_tilde.mean(1)
    sociable = rng.normal(scale=SOC_SD, size=n)
    tie = np.zeros((n, n), bool)
    for c in np.unique(cls):
        members = np.flatnonzero(cls == c)
        for i_ in members:
            others = members[members != i_]
            wgt = np.exp(-np.abs(lvl[others] - lvl[i_]) / lvl.std())
            m = min(len(others), rng.poisson(N_FRIENDS / 2 * np.exp(sociable[i_] - SOC_SD ** 2 / 2)))
            tie[i_, rng.choice(others, m, replace=False, p=wgt / wgt.sum())] = True
    tie |= tie.T
    w.friends = np.full((n, F_MAX), -1)
    for i_ in range(n):
        f = np.flatnonzero(tie[i_])[:F_MAX]
        w.friends[i_, :len(f)] = f
    w.teacher_knows = rng.random((cls.max() + 1, K)) < TEACHER_KNOWS
    helps = rng.random(n) < 1 / (1 + np.exp(-0.5 * h))
    intrusive = rng.random(n) < 1 / (1 + np.exp(0.8 * (lvl - lvl.mean()) / lvl.std()))
    w.parent = np.where(helps, np.where(intrusive, 2, 1), 0)
    w.par_sup = np.zeros(n)
    w.par_int = np.zeros(n)
    w.help_edges = []
    n_cls = cls.max() + 1
    w.afford = 1 / (1 + np.exp(-rng.normal(AFF_MEAN, AFF_SD, size=n_cls)))
    w.app_trait = rng.normal(APP_MEAN, APP_SD, size=(n, N_DOMAINS))
    w.app_state = np.zeros((n, N_DOMAINS))
    w.stereo = np.zeros((n, N_DOMAINS), bool)
    w.stereo[:, [MATHS, SCIENCE]] = (rng.random(n) < STEREO_SHARE)[:, None]
    w.warmth = rng.normal(scale=0.5, size=n_cls)
    w.tsup = w.warmth[cls].copy()
    w.ae = np.zeros(n)
    w.help_recv = np.zeros((n, N_DOMAINS))
    w.help_recv_year = np.zeros((n, N_DOMAINS))
    w.help_given = np.zeros((n, N_DOMAINS))
    w.help_given_year = np.zeros((n, N_DOMAINS))
    w.rapid_n = np.zeros(n)
    init_stores(w)
    w.hide = rng.beta(2, 2, size=n_cls)
    w.opt_correct = np.zeros(n)
    w.weekly_ae = []
    w.drift = np.random.default_rng(seed + 7001).normal(scale=DRIFT_SD, size=n) if "C" in RIVAL else np.zeros(n)
    w.ident = bel_logit(w)
    if ABL_BELONGING:  # ablation: identity at its cohort mean per domain, never updated (weekly_belonging)
        w.ident = np.broadcast_to(w.ident.mean(0), w.ident.shape).copy()
    w.fam = np.clip(theta / w.limit(), 0, 1)
    w.fam_peak = w.fam.copy()
    w.span = np.full((n, K), SPAN0)
    w.discrim = np.zeros((n, K))  # pair (k, k + 1) within a domain, stored at k
    w.r231_choice = np.zeros((n, K))  # row 231: each component's learned choice (read only under R231)
    w.sim = rng.uniform(0, R101_SIM_MAX if R101 else SIM_MAX, size=K)
    w.sim[PER_DOMAIN - 1::PER_DOMAIN] = 0.0
    if IL_D1:  # the same draw, rescaled (R101 and IL_D1 are not combined)
        assert not R101, "IL_D1 and R101 both rescale similarity"
        if SIM_MAX > 0:  # SIM_MAX 0 (the no-discrimination rival) draws every similarity at 0: nothing to rescale
            w.sim = w.sim * (D1_SIM_MAX / SIM_MAX)
    w.il_prev_k = np.full(n, -1, np.int64)  # IL_D1 / IL_D2: each learner's last attempted component and its day
    w.il_prev_cal = np.full(n, -999, np.int64)
    w.d2_r = np.zeros((n, K))  # IL_D2: commonality per learner and component (read only under IL_D2)
    applied = ~w.item_mc & (item_comp >= 0) & (rng.random(n_items) < APPLY_SHARE)
    w.item_dist = np.where(applied, rng.uniform(0.1, 0.5, size=n_items), 0.0)
    w.item_level = np.where(item_comp < 0, -1, np.where(w.item_mc, 0, np.where(applied, 2, 1)))
    w.lure = rng.random(n_items)
    w.mindset = rng.normal(size=n)
    w.style = STYLE_GEN * rng.normal(size=(n, 1)) + STYLE_DOM * rng.normal(size=(n, N_DOMAINS))
    w.errclim = rng.normal(size=n_cls)
    w.err_run = np.zeros((n, N_DOMAINS))
    w.helpless = np.zeros((n, N_DOMAINS))
    w.last_attr = np.zeros(n, np.int8)
    w.attr_counts = np.zeros((n, N_DOMAINS, 2, 3))
    w.quit_days = np.zeros((n, N_DOMAINS))
    w.prac_days = np.zeros((n, N_DOMAINS))
    w.resp_rng = np.random.default_rng(seed + 7711)
    w.frag_rng = np.random.default_rng([seed, 4141])  # c4e; made always, drawn only with FRAG on
    w.seed, w.sitting = seed, 0  # PSTATE: U's key and the sitting token (new_sitting; copied by branch)
    mis_rng = np.random.default_rng([seed, 4545])  # c4m: made and drawn always, read only with MISVAR on
    w.mis_v, w.mis_v2 = mis_rng.random((n, K)), mis_rng.random((n, K))
    if EXT_TRANSIENT:
        w.ext_out = np.zeros_like(w.value)  # outstanding EXT_VAL hits (value carries -ext_out)
    if V8E2 and (V8E or SC_V7W or EXT_TRANSIENT):
        raise ValueError("V8E2 replaces V8E, SC_V7W and EXT_TRANSIENT: switch one on")
    if V8E4 and not V8E2:
        raise ValueError("V8E4 is built on V8E2: switch both on")
    if V8F and not (V8E2 and V8E4 and VALUE_UNITS and V8E5):
        raise ValueError("V8F is built on V8E2, V8E4, VALUE_UNITS and V8E5: switch all on")
    if V8F and (V8F_HS + V8F_CS ** 2 + V8F_CP ** 2 + (V8F_CA_MAX if V8F_AF == 1 else V8F_CA) ** 2 > 1 + 1e-9
                or V8F_WT ** 2 + V8F_WC ** 2 > 1 + 1e-9):
        raise ValueError("V8F shares exceed 1")
    if V8F_AF and (V8F_AF not in (1, 2, 4) or not V8F):
        raise ValueError("V8F_AF takes 0, 1 (P), 2 (R1) or 4 (R3; 3 = R2 is not built), with V8F on")
    if V8E5 and not (V8E2 and V8E4 and VALUE_UNITS):
        raise ValueError("V8E5 is built on V8E2, V8E4 and VALUE_UNITS: switch all on")
    if V8E or V8E2:  # own streams: interest innovations, support deviations
        w.v8_ri, w.v8_ru = np.random.default_rng(seed + 7760), np.random.default_rng(seed + 7761)
        w.v8_I = w.value / v8e_sig0()
        m = np.bincount(cls, weights=w.tsup) / np.bincount(cls)  # ICC(P) = V8E_ICC at day 0
        w.v8_sdu = float(np.sqrt(m[cls].var() * (1 - V8E_ICC) / V8E_ICC))
        w.v8_u = w.v8_ru.normal(scale=w.v8_sdu, size=n)
    w.opt_n = np.zeros((n, N_DOMAINS))  # bookkeeping, no draws: year-2 optional attempts and rapid guesses by domain
    n_y2 = SCHOOL_DAYS - SUMMER_AT  # v8e4's statistics (bookkeeping, no draws): year-2 maths by week and by day
    w.opt_wk = np.zeros((n, (n_y2 + 4) // 5))  # optional maths attempts per week
    w.quit_day, w.prac_day = np.zeros((n, n_y2), bool), np.zeros((n, n_y2), bool)  # maths day ended by quitting; practised
    w.rapid_d = np.zeros((n, N_DOMAINS))
    if V8E2:  # k_beta's target (bookkeeping, no draws)
        w.v8e2_le, w.v8e2_le_n = np.zeros((n, N_DOMAINS)), np.zeros((n, N_DOMAINS))
    if SC_V7W or V8E2:
        w.sc_rng = np.random.default_rng(seed + 7720)
        w.sc_g, w.sc_u = w.sc_rng.standard_normal((n, 1)), w.sc_rng.standard_normal((n, N_DOMAINS))
        w.sc_b = w.sc_rng.standard_normal((n, N_DOMAINS))  # one per broad group, read through sc_group
        w.sc_resid = sc_residual(w)
    if V8F:  # trait + state value (v8f); own streams, drawn after everything else so the rest is unchanged
        sv0 = V8E2_S * v8e2_sigma(w) * w.sc_resid  # beta_sv's stationary expectation
        w.f_bach = w.beta - sv0
        if V8F_AF == 2:
            w.f_slow = w.f_bach.copy()  # R1: the slow summary starts at f_bach(0)
            w.f_slow_s, w.f_slow_w = np.zeros_like(w.f_bach), 0.0  # V8F_R1_INIT 1: weighted sum and weight so far
        w.f_bbar = sv0.copy()
        w.f_C = np.zeros(n)
        w.f_rS, w.f_re = np.random.default_rng(seed + 7800), np.random.default_rng(seed + 7801)
        w.f_S = w.f_rS.standard_normal((n, N_DOMAINS))
        w.f_e = w.f_re.standard_normal((n, N_DOMAINS))
        w.f_summer = False
        w.f_m = np.random.default_rng(seed + 7802).standard_normal(n)
        w.value = v8f_value(w)
    if GAP_DROP or GAP_DROP_OBS or SPARSE_ITEMS or SLOPE_HET:
        init_miss_switches(w, seed)
    if WD_CLOCK:  # row 401
        if SIT_TIME or SIT_SCHED:
            raise NotImplementedError("WD_CLOCK is refused with SIT_TIME (two clocks) and with SIT_SCHED (its sittings "
                                      "are not placed on the clock): row 401")
        init_wd(w)
        if WD_SLEEP or R401_CS:  # row 401: each learner's sleep window, own stream
            if WD_SLEEP and R401_CS:
                raise NotImplementedError("R401_CS is refused with WD_SLEEP (both re-time the fast term): row 401")
            init_sleep(w, seed)
        if R401_CS and R401_BRANCH:  # row 401 rivals (C2): was an item's last event an unaided success?
            w.r401_un = np.zeros(w.last_seen.shape, bool)
    elif WD_SHORT or WD_SLEEP or R401_CS:
        raise NotImplementedError("WD_SHORT, WD_SLEEP and R401_CS need WD_CLOCK: row 401")
    if R401_SD not in (0, 1, 2, 3):
        raise ValueError(f"R401_SD must be 0, 1, 2 or 3, got {R401_SD}")
    if R401_SDF not in (0, 1, 2):
        raise ValueError(f"R401_SDF must be 0, 1 or 2, got {R401_SDF}")
    if R401_SDF and not R401_SD:
        raise ValueError("R401_SDF reads the same-day stamp and w17-w19 of R401_SD: it needs R401_SD > 0 (row 401)")
    if R401_SD == 3:  # row 401: the calendar day of each item's last graded review (D0024); created only at 3
        w.r401_grev = np.full(w.last_seen.shape, -2 ** 30, np.int32)
    if R401_SD == 2 and not WD_CLOCK:
        raise NotImplementedError("R401_SD 2 reads 24 h on the clock: it needs WD_CLOCK (row 401)")
    if SIT_SCHED or SIT_MASS:
        init_sittings(w, seed)
    w.cond = w.cond_hist = float(COND_LEVEL)  # D0036: read only when COND_LEVEL or CARRY_KAPPA
    if ABSENT_DAYS:  # D0037
        init_absence(w, seed)
    if AGE_CYCLES:  # step 2: start the year at an older age; 0 runs nothing (byte-identical)
        age_precycles(w, seed)
    return w


def init_absence(w: World, seed: int):
    """D0037: w.absent (n, SCHOOL_DAYS), ABSENT_DAYS days a learner in each school year (days split at SUMMER_AT),
    without replacement, from the stream [seed, 7940] only; w.makeup, each learner's lessons still to give."""
    n = len(w.b)
    years = ((0, SUMMER_AT), (SUMMER_AT, SCHOOL_DAYS))
    if not isinstance(ABSENT_DAYS, (int, np.integer)) or ABSENT_DAYS < 0 or ABSENT_DAYS > min(b - a for a, b in years):
        raise ValueError(f"ABSENT_DAYS must be an integer in [0, {min(b - a for a, b in years)}], got {ABSENT_DAYS}")
    r = np.random.default_rng([seed, 7940])
    w.absent = np.zeros((n, SCHOOL_DAYS), bool)
    for i in range(n):
        for a, b in years:
            w.absent[i, a + r.choice(b - a, ABSENT_DAYS, replace=False)] = True
    w.makeup = [[] for _ in range(n)]


def absent_today(w: World):
    """D0037: who is absent today (all present past the drawn days)."""
    if w.day < w.absent.shape[1]:
        return w.absent[:, w.day]
    return np.zeros(w.absent.shape[0], bool)


def init_miss_switches(w: World, seed: int):
    """SPARSE_ITEMS and SLOPE_HET tables, own streams, drawn after everything else so the rest of the world is unchanged."""
    n = len(w.b)
    if GAP_DROP:  # bookkeeping, no draws: short answers, and those carrying the drop, and its summed size
        w.gap_drop_stats = np.zeros(3)
    if GAP_DROP_OBS:  # the same bookkeeping for the observed-probability drop (logit units)
        w.gap_obs_stats = np.zeros(3)
    if SPARSE_ITEMS:
        r = np.random.default_rng([seed, 7900])
        V = SPARSE_V
        wt = np.arange(1, V + 1, dtype=float) ** -SPARSE_S
        wt /= wt.sum()
        w.var_cum = np.cumsum(wt)
        w.var_cum[-1] = 1.0
        lw = np.log(wt)
        z_rank = (lw - lw.mean()) / lw.std()
        perm = np.argsort(r.random((K, V)), 1)  # perm[k, rank] = variant slot j
        z = np.empty((K, V))
        np.put_along_axis(z, perm, np.broadcast_to(z_rank, (K, V)), 1)
        w.var_perm = perm
        centre = np.array([w.delta_item[w.practice_items[k, :w.practice_n[k]]].mean() for k in range(K)])
        w.var_delta = (centre[:, None] + obs_item_sd() * r.standard_normal((K, V)) - SPARSE_GRAD * z).ravel()
        w.var_z = z.ravel()
        j = np.arange(V)
        w.var_base = np.concatenate([w.practice_items[k, j % w.practice_n[k]] for k in range(K)])
        w.sparse_rng = np.random.default_rng([seed, 7901])
    if SLOPE_HET:
        r = np.random.default_rng([seed, 7910])
        lm = SLOPE_SD_C * r.standard_normal(K)[None, :] + SLOPE_SD_LC * r.standard_normal((n, K))
        w.slope_mult = np.exp(lm - (SLOPE_SD_C ** 2 + SLOPE_SD_LC ** 2) / 2)


def init_sittings(w: World, seed: int):
    """Realism fix 1: SIT_SCHED's per-learner attendance and length, SIT_MASS's run state; own streams, drawn last."""
    n = len(w.b)
    if SIT_SCHED:
        z = np.random.default_rng([seed, 7920]).standard_normal((2, n))
        w.sit_p = 1 / (1 + np.exp(-(np.log(SIT_P_MED / (1 - SIT_P_MED)) + SIT_P_LSD * z[0])))
        w.sit_lam = SIT_LEN_MED * np.exp(SIT_LEN_LSD * z[1])
        w.sit_rng = np.random.default_rng([seed, 7921])
        w.sit_now = np.full(n, 2, np.int8)  # 2: outside a practice sitting (a harness's answers, after the day's sittings)
        w.log["sit"] = []
        if SIT_DOMS not in (1, len(TAUGHT)):
            raise ValueError(f"SIT_DOMS must be 1 or {len(TAUGHT)}, got {SIT_DOMS}")
    if SIT_MASS:
        w.mass_rng = np.random.default_rng([seed, 7922])
        w.mass_k, w.mass_e = np.full(n, -1), np.full(n, -1)


def init_wd(w: World):
    """Row 401 (WD_CLOCK): the clock, and float stamps beside last_seen and rev_day with their start values. No draw;
    created only when on, so the off world has no such field."""
    n, n_items = w.last_seen.shape
    w.wd_t = np.full(n, WD_DAY_START)
    w.wd_seen = np.full((n, n_items), -999.0)
    w.wd_rev = np.zeros((n, n_items))
    w.log["sec"] = []


def _wd_now(w: World, idx, cal, like):
    """Row 401: the time now in calendar days, cal + wd_t / 86400, for learners idx, shaped to broadcast on `like`."""
    t = np.asarray(w.wd_t[idx], dtype=float)
    t = t.reshape(t.shape + (1,) * (np.ndim(like) - t.ndim))
    return cal + t / 86400.0


def item_lag(w: World, idx, item, cal):
    """Days since learners idx last saw item (the fast trace's lag): whole days, or with WD_CLOCK the clock's."""
    if not WD_CLOCK:
        return cal - w.last_seen[idx, item]
    s = w.wd_seen[idx, item]
    if WD_SLEEP:  # row 401: the re-split age
        return _wd_sleep_age(w, idx, s, _wd_now(w, idx, cal, s))
    return _wd_now(w, idx, cal, s) - s


def item_age(w: World, idx, item, cal):
    """Days since the item's last review (retrievability's t): whole days, or with WD_CLOCK the clock's."""
    if not WD_CLOCK:
        return cal - w.rev_day[idx, item]
    s = w.wd_rev[idx, item]
    if WD_SLEEP:  # row 401: the re-split age
        return _wd_sleep_age(w, idx, s, _wd_now(w, idx, cal, s))
    return _wd_now(w, idx, cal, s) - s


def stamp_seen(w: World, idx, item, cal):
    """Learners idx saw item on calendar day cal (with WD_CLOCK, also at the clock's time now)."""
    w.last_seen[idx, item] = cal
    if WD_CLOCK:
        w.wd_seen[idx, item] = _wd_now(w, idx, cal, w.wd_seen[idx, item])


def _wd_per(a, idx, like):
    """Row 401: a per-learner array at learners idx, shaped to broadcast on `like` (as _wd_now shapes the clock)."""
    t = np.asarray(a[idx], dtype=float)
    return t.reshape(t.shape + (1,) * (np.ndim(like) - t.ndim))


def init_sleep(w: World, seed: int):
    """Row 401 (WD_SLEEP): each learner's habitual school-night bedtime offset and wake time, in seconds after
    midnight, from the stream [seed, 7930] only (no existing stream moves); the bedtime itself in _sleep_window."""
    n = w.last_seen.shape[0]
    r = np.random.default_rng([seed, 7930])
    w.wd_bd_off = r.normal(0.0, WD_SL_BED_SD_S, n)
    w.wd_wk = np.clip(WD_SL_WAKE_S + r.normal(0.0, WD_SL_WAKE_SD_S, n), *WD_SL_WAKE_CLIP)
    _sleep_window(w)


def _sleep_window(w: World):
    """Row 401: bedtime = the age table at the year's starting age (fixed for the year, so every night of a
    learner's year has one length and a 24 h gap reads exactly one day) plus the learner's offset."""
    a = age(w) - w.day / 180
    w.wd_bd = np.clip(np.interp(a, WD_SL_BED_AGES, WD_SL_BED_S) + w.wd_bd_off, *WD_SL_BED_CLIP)


def _wd_sleep_age(w: World, idx, s, now):
    """Row 401 (WD_SLEEP; ROW401 §6a.1): the age in fitted days from stamps s to now (cal + seconds / 86400).
    Waking units: each calendar day's waking span [wake, bedtime] counts 1, the night 0. Before the first bedtime
    after the stamp a waking unit counts WD_SL_KAPPA; at that bedtime a one-off step leaves the waking units
    since the stamp, plus (WD_SL_KEEP) the extra waking decay beyond the reference time's share; after it, 1."""
    bd, wk = _wd_per(w.wd_bd, idx, s), _wd_per(w.wd_wk, idx, s)
    span = bd - wk

    def omega(T):
        c = np.floor(T)
        return c + np.clip(((T - c) * 86400.0 - wk) / span, 0.0, 1.0)
    o_s = omega(s)
    units = omega(now) - o_s
    c_s = np.floor(s)
    first_bed = c_s + np.where((s - c_s) * 86400.0 < bd, bd, bd + 86400.0) / 86400.0
    before = np.floor(o_s) + 1.0 - o_s  # waking units from the stamp to that bedtime
    ref = np.clip((bd - WD_SL_REF_S) / span, 0.0, 1.0)
    return np.where(now >= first_bed, units + WD_SL_KEEP * (WD_SL_KAPPA - 1.0) * np.maximum(before - ref, 0.0),
                    WD_SL_KAPPA * units)


def item_short(w: World, idx, item, cal):
    """Row 401 (WD_SHORT): the short item trace WD_S_AMP e^(-lag_s / WD_S_TAU), lag_s the wall-clock seconds since
    learners idx last saw item (never re-split by sleep: its scale is minutes). The item's own; no component term."""
    s = w.wd_seen[idx, item]
    return WD_S_AMP * np.exp(-(_wd_now(w, idx, cal, s) - s) * 86400.0 / WD_S_TAU)


def _r401_E(w: World, idx, a, b, s, tw, rho):
    """Row 401 rivals: lab's decay exponent from a to b (calendar days, a <= b) for stamps s: waking hours count 1,
    sleeping hours rho, over tw waking hours. With R401_TAU > 0 the rate at clock age x hours since s carries
    e^(-x / R401_TAU), integrated day by day over 13 days from a (beyond, the gradient leaves under 1e-12)."""
    bd, wk = _wd_per(w.wd_bd, idx, s) / 86400.0, _wd_per(w.wd_wk, idx, s) / 86400.0
    b = np.maximum(b, a)
    if not R401_TAU:
        def omega(T):
            c = np.floor(T)
            return c + np.clip((T - c - wk) / (bd - wk), 0.0, 1.0)
        wake_h = (omega(b) - omega(a)) * (bd - wk) * 24.0
        return (wake_h + rho * ((b - a) * 24.0 - wake_h)) / tw
    k = 24.0 / R401_TAU

    def F(x):
        return -np.exp(-k * (x - s)) / k * 24.0 / tw
    tot = F(b) - F(a)
    wake = np.zeros(np.broadcast(a, b, s, bd).shape)
    c0 = np.floor(a)
    for j in range(-1, 13):
        lo, hi = np.maximum(a, c0 + j + wk), np.minimum(b, c0 + j + bd)
        wake = wake + np.where(hi > lo, F(np.maximum(hi, lo)) - F(lo), 0.0)
    return wake + rho * (tot - wake)


def r401_parts(w: World, idx, item, cal):
    """Row 401 rivals (R401_CS): the fact engine's fast term for learners idx on item at calendar day cal and the
    clock's time now, as (lab, st): the labile and the stabilised part (diag/row401_rivals.py). Never seen: 0."""
    s = w.wd_seen[idx, item]
    now = np.maximum(_wd_now(w, idx, cal, s), s)
    bd = _wd_per(w.wd_bd, idx, s) / 86400.0
    c_s = np.floor(s)
    fb = c_s + np.where(s - c_s < bd, bd, bd + 1.0)  # the first bedtime after the stamp
    sig, rho, ts = R401_SIGMA, R401_RHO, R401_TS
    if R401_BRANCH:
        un = w.r401_un[idx, item]
        sig, rho, ts = (np.where(un, R401_SIGMA_R, R401_SIGMA), np.where(un, R401_RHO_R, R401_RHO),
                        np.where(un, R401_TS_R, R401_TS))
    tw = R401_T / (1.0 + R401_IOTA * R401_U)
    slept = now >= fb
    pre = np.where(s > -100.0, MEM_FAST * np.exp(-_r401_E(w, idx, s, np.where(slept, fb, now), s, tw, rho)), 0.0)
    lab = np.where(slept, (1.0 - sig) * pre * np.exp(-_r401_E(w, idx, fb, np.maximum(now, fb), s, tw, rho)), pre)
    st = np.where(slept, sig * pre * np.exp(-np.maximum(now - fb, 0.0) / ts), 0.0)
    return lab, st


def sit_mass(w: World, idx, fresh, k_short, e_comp):
    """SIT_MASS: keep the previous slot's KC unless fresh (a sitting's first slot) or the run ends (p 1/SIT_RUN)."""
    keep = (w.mass_rng.random(len(idx)) >= 1 / SIT_RUN) & ~fresh
    k_short, e_comp = k_short.copy(), e_comp.copy()
    k_short[keep], e_comp[keep] = w.mass_k[idx[keep]], w.mass_e[idx[keep]]
    w.mass_k[idx], w.mass_e[idx] = k_short, e_comp
    return k_short, e_comp


def sitting_seconds(w: World, lg: dict) -> np.ndarray:
    """SIT_TIME: seconds after midnight of each logged row (logs()). A learner-day's rows form one sitting per recorded
    sitting index (SIT_SCHED: 0 and 1 for the day's practice sittings, 2 for answers logged outside them, e.g. a branch's
    after the day's practice), in that order, log order within each; without SIT_SCHED one sitting a learner-day. Stream
    [seed, 7923], drawn from the log alone, so logs() stays a function of the world state. A later sitting starts after
    the previous one ends plus a break, the break capped so the day's last row stays before 86,340 s (cross-family code
    check, 12 Nov: an uncapped break could leave the calendar day)."""
    n = len(lg["day"])
    day, l = lg["day"].astype(np.int64), lg["learner"].astype(np.int64)
    sit = lg["sit"].astype(np.int64) if "sit" in lg else np.zeros(n, np.int64)
    o = np.lexsort((np.arange(n), sit, l, day))
    ld = day[o] * 65536 + l[o]
    ld_new = np.r_[True, ld[1:] != ld[:-1]]
    g_new = ld_new | np.r_[True, sit[o][1:] != sit[o][:-1]]
    gid = np.cumsum(g_new) - 1
    first = np.flatnonzero(g_new)
    G = len(first)
    rng = np.random.default_rng([int(w.seed), 7923])
    gap = np.clip(np.exp(np.log(SIT_GAP_MED) + SIT_GAP_LSD * rng.standard_normal(n)), 1.0, 1799.0)
    gap[first] = 0.0
    cs = np.cumsum(gap)
    within = cs - cs[first][gid]
    dur = within[np.r_[first[1:] - 1, n - 1]]
    t0 = rng.uniform(SIT_START_LO * 3600.0, SIT_START_HI * 3600.0, size=G)
    brk = np.maximum(1860.0, np.exp(np.log(SIT_BREAK_MED) + SIT_BREAK_LSD * rng.standard_normal(G)))
    start = t0.copy()
    for g in np.flatnonzero(~ld_new[first]):  # later sittings of a learner-day, in order (a few per day at most)
        end_prev = start[g - 1] + dur[g - 1]
        start[g] = end_prev + max(1.0, min(brk[g], 86340.0 - dur[g] - end_prev))
    so = start[gid] + within
    ldid = np.cumsum(ld_new) - 1
    s0, s1 = start[ld_new[first]], np.maximum.reduceat(so, np.flatnonzero(ld_new))
    over = s1 > 86399.0  # a learner-day running past midnight (a very long day): compressed in order into the day
    if over.any():
        f = np.where(over, (86399.0 - s0) / np.maximum(s1 - s0, 1e-9), 1.0)[ldid]
        so = s0[ldid] + (so - s0[ldid]) * f
    sec = np.empty(n)
    sec[o] = so
    return sec


def sparse_variant(w: World, k: np.ndarray, rng=None) -> np.ndarray:
    """SPARSE_ITEMS: a logged variant id per component in k (Zipf by rank, each component's own rank order)."""
    u = (w.sparse_rng if rng is None else rng).random(len(k))
    rank = np.minimum(np.searchsorted(w.var_cum, u), SPARSE_V - 1)
    return k * SPARSE_V + w.var_perm[k, rank]


def item_eta_v(w, A, item, var):
    """item_eta, with a SPARSE_ITEMS variant's difficulty where var >= 0 (var None: item_eta unchanged)."""
    if var is None:
        return item_eta(w, A, item)
    dv = np.where(var >= 0, w.var_delta[np.maximum(var, 0)], w.delta_item[item])
    return A - dv if not OBS_2PL else w.item_a[item] * (A - dv)


def logged_items(w: World) -> dict:
    """SPARSE_ITEMS: the tables of the logged item ids (variants, then the composites shifted after them)."""
    n_short = K * ITEMS_PER_COMP
    nv = K * SPARSE_V
    comp_ids = np.arange(n_short, len(w.delta_item))
    ids = np.r_[w.var_base, comp_ids]
    return {"n_short": nv, "shift": nv - n_short,
            "item_comp": np.r_[np.arange(nv) // SPARSE_V, np.full(len(comp_ids), -1)],
            "item_mc": w.item_mc[ids].copy(), "delta_item": np.r_[w.var_delta, w.delta_item[comp_ids]],
            "item_a": None if w.item_a is None else w.item_a[ids].copy(), "base": ids}


def v8e2_sigma(w):
    """The residual's weight in beta's target under V8E2: V8E2_SIGMA, falling with age under V8F_AF 4 (R3)."""
    return V8E2_SIGMA * (1 - V8F_SIG_NU * (age(w) - 9.5)) if V8F_AF == 4 else V8E2_SIGMA


def v8f_ca(w):
    """Value's achievement weight under V8F: V8F_CA, or P's c_A(age) under V8F_AF 1."""
    if V8F_AF == 1:
        return float(np.clip(V8F_CA95 * (1 + V8F_CA_K * (age(w) - 9.5)), 0.0, V8F_CA_MAX))
    return V8F_CA


def v8f_value(w):
    """v8f's value from its parts (weekly cohort z per domain; shares exact by construction)."""
    z = lambda x: (x - x.mean(0)) / (x.std(0) + 1e-9)
    sv = w.beta - w.f_bach
    bz = z(w.f_bbar)
    r = sv - bz * (z(sv) * bz).mean(0) * sv.std(0)  # residual of beta_sv on beta_bar, per domain
    P = w.tsup + w.v8_u
    Pc = (np.bincount(w.cls, weights=P) / np.bincount(w.cls))[w.cls]
    T = V8F_WT * bz + V8F_WC * z(w.f_C)[:, None] + np.sqrt(max(0.0, 1 - V8F_WT ** 2 - V8F_WC ** 2)) * w.f_e
    ca = v8f_ca(w)
    rest = np.sqrt(max(0.0, 1 - V8F_HS - V8F_CS ** 2 - V8F_CP ** 2 - ca ** 2))
    return v8e_sig0() * (np.sqrt(V8F_HS) * z(T) + V8F_CS * z(r) + V8F_CP * z(P - Pc)[:, None]
                       + ca * z(w.f_slow if V8F_AF == 2 else w.f_bach) + rest * z(w.f_S))


def v8f_value_update(w):
    """v8f's weekly step: support deviation, state, trait averages, then value from its parts."""
    n, D = N_LEARNERS, N_DOMAINS
    w.v8_u = V8E_PHI_U * w.v8_u + np.sqrt(1 - V8E_PHI_U ** 2) * w.v8_ru.normal(scale=w.v8_sdu, size=n)
    if w.day >= SUMMER_AT and not w.f_summer:  # 84 days without an update: a 12-week step for the state only
        a = V8F_PHI_S ** 12
        w.f_S = a * w.f_S + np.sqrt(1 - a * a) * w.f_rS.standard_normal((n, D))
        w.f_summer = True
    w.f_S = V8F_PHI_S * w.f_S + np.sqrt(1 - V8F_PHI_S ** 2) * w.f_rS.standard_normal((n, D))
    k = 1 - 2 ** (-1 / V8F_H)
    w.f_bbar += k * ((w.beta - w.f_bach) - w.f_bbar)
    P = w.tsup + w.v8_u
    Pc = (np.bincount(w.cls, weights=P) / np.bincount(w.cls))[w.cls]
    w.f_C += k * ((Pc - Pc.mean()) / (Pc.std() + 1e-9) - w.f_C)
    if V8F_AF == 2:  # R1: f_slow follows this week's f_bach at half-life V8F_HA weeks (draw-free)
        k_a = 1 - 2 ** (-1 / V8F_HA)
        if V8F_R1_INIT:  # bias-corrected: no weight on the unobserved start
            w.f_slow_s += k_a * (w.f_bach - w.f_slow_s)
            w.f_slow_w += k_a * (1 - w.f_slow_w)
            w.f_slow = w.f_slow_s / w.f_slow_w
        else:
            w.f_slow += k_a * (w.f_bach - w.f_slow)
    if V8_ADOL and w.adol:  # (b): the adolescence offset decays as under relaxation; weekly_adolescence adds the week's
        w.f_vbase = v8f_value(w)
        w.value = w.f_vbase + (1 - RHO_VALUE) * w.f_adol
        return
    w.value = v8f_value(w)


def judged(w: World, idx, d, p):
    """A learner's own estimate of success: calibration improves with level in the domain."""
    m = 0.3 + 0.7 / (1 + np.exp(-2 * prior_z(w, idx, d)))
    lp = np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
    return 1 / (1 + np.exp(-(m * lp + 0.5 * (1 - m))))


def mis_get(w: World, i, k, ctx):
    """Cueing priority of the fragment behind component k, for learners i, in framing ctx (v6c)."""
    j = w.prim_of[k]
    return np.where(j >= 0, w.prim[i, np.maximum(j, 0), ctx], 0.0)


def mis_set(w: World, i, k, ctx, new, spill=None):
    """Move that priority to new in framing ctx; the other framing moves by spill of the change (SPILL, read at call
    time, unless given: a default argument would freeze SPILL at import, out of an OVERRIDE's reach)."""
    if ABL_MIS:  # ablation: no fragment is ever created or moved
        return
    if spill is None:
        spill = SPILL
    i, k = np.atleast_1d(i), np.broadcast_to(k, np.shape(np.atleast_1d(i)))
    ctx = np.broadcast_to(ctx, i.shape)
    new = np.broadcast_to(new, i.shape)
    j = w.prim_of[k]
    ok = j >= 0
    i, j, ctx, new = i[ok], j[ok], ctx[ok], new[ok]
    delta = new - w.prim[i, j, ctx]
    np.add.at(w.prim, (i, j, ctx), delta)
    np.add.at(w.prim, (i, j, 1 - ctx), spill * delta)
    np.clip(w.prim, 0.0, 1.0, out=w.prim)
    w.prim_peak = np.maximum(w.prim_peak, w.prim)


def init_stores(w: World):
    w.dur = w.theta.copy()
    w.lab = np.zeros_like(w.theta)
    w.lab_S = np.full_like(w.theta, LAB_S0)
    w.lab_t = np.zeros(w.theta.shape, np.int32)
    w.theta_last = w.theta.copy()
    w.day_tried = np.zeros(w.theta.shape, bool)
    w.day_succ = np.zeros(w.theta.shape, bool)


def lab_retained(w: World, cal):
    return w.lab * retrievability(w.lab_S, cal - w.lab_t)


def route_gains(w: World, cal):
    """Book changes to theta since the last check: rises enter the labile store (refreshed now), falls
    come off the durable level (v7i)."""
    delta = w.theta - w.theta_last
    up = delta > 0
    kept = lab_retained(w, cal)
    w.lab = np.where(up, kept + delta, w.lab)
    w.lab_t = np.where(up, cal, w.lab_t)
    w.dur = np.where(up, w.dur, np.maximum(0, w.dur + delta))


def day_start(w: World, cal):
    route_gains(w, cal)
    w.theta = w.dur.copy()
    decay_to(w, cal)  # forgetting acts on the durable level
    w.dur = w.theta.copy()
    w.theta = w.dur + lab_retained(w, cal)
    w.theta_last = w.theta.copy()
    w.day_tried[:] = False
    w.day_succ[:] = False


def day_end(w: World, cal):
    first = w.day_tried & (w.lab_t < cal)  # the store's first retrieval on a new day
    R = retrievability(w.lab_S, cal - w.lab_t)
    w.lab_S = np.where(first, w.lab_S * np.where(w.day_succ, 1 + LAB_G * (1 - R), LAB_FAIL), w.lab_S)
    route_gains(w, cal)
    kept = lab_retained(w, cal)
    moved = CONS * kept
    w.dur += moved
    w.lab = np.where(w.lab > 0, (kept - moved) / np.maximum(retrievability(w.lab_S, cal - w.lab_t), 1e-6), 0.0)
    w.theta = w.dur + lab_retained(w, cal)
    w.theta_last = w.theta.copy()


def space(w: World, i, k, cal, y, g=None):
    """Spacing: a new day's first retrieval of a component changes its half-life, more after a harder
    successful retrieval (v7h; v7f's rule replaced). g: the attempt's gain, read only under M1F."""
    last = w.last_prac[i, k]
    gap = cal - last
    new = (last >= 0) & (gap >= 1)
    if new.any():
        ii, kk, ok = i[new], k[new], y[new]
        if SPACE_RULE == "v7f":
            w.half[ii, kk] = np.minimum(HALF_MAX, w.half[ii, kk] * (1 + SP_G * (1 - np.exp(-gap[new] / SP_T))))
        elif SPACE_RULE == "v7h":
            R = 1 / (1 + gap[new] / w.half[ii, kk])
            sat = (w.half[ii, kk] / KC_HALF) ** -MS_S if M1S else 1.0
            if M1F and g is not None:
                fail = np.where(g[new] > 0, 1 + SP_G2 * EPS_F * sat * (1 - R), 1.0)
            else:
                fail = SP_FAIL
            w.half[ii, kk] = np.minimum(HALF_MAX, w.half[ii, kk] * np.where(ok, 1 + SP_G2 * sat * (1 - R), fail))


def known(frac):
    """Chance the learner is in the known state for a component (v7d)."""
    return USE_KNOWN / (1 + np.exp(-KN_K * (frac - auto_at(ROLE_AUTO_KNOW))))


def respond(q, kn):
    return kn * (1 - SLIP) + (1 - kn) * q


def frag_share(frac):
    """c4e: chance an effortful trap attempt is fragmentary; coherent in the known state."""
    return FRAG_H * (1 - known(frac))


def readout(w: World, i, k, item, frac, u=None):
    """What answers trap item(s): (fired_eff, frag, fired). fired is the fragment's stable readout; with FRAG on, an
    attempt is fragmentary when its decision uniform u (drawn from w.frag_rng if None) is below frag_share, and then
    does not read the fragment out. fired is returned so callers keep the base's draw masks. Off, nothing is drawn."""
    fired = fires(w, i, k, item, frac)
    if not FRAG:
        return fired, np.zeros(len(fired), bool), fired
    u = w.frag_rng.random(len(fired)) if u is None else u
    frag = u < frag_share(frac)
    if ABL_MIS:  # ablation: no fragmentary attempts either (u is still drawn)
        frag = np.zeros(len(fired), bool)
    return fired & ~frag, frag, fired


def mis_which(w: World, i, k, frac):
    """c4m: which misconception (1, 2, 3) answers for learner(s) i on component(s) k at share of limit frac: 1 (persistent)
    if v < pi1(frac) = RSP.lure_pick(frac), the rule for where partial knowledge's wrong answer lands, else 2 if v' < 1/2,
    else 3. Per component, not per fragment (PRIM_OF_Q shares one fragment between q = 1 and q = 5). Draws nothing: stable
    for a learner at fixed frac."""
    early = np.where(w.mis_v2[i, k] < 0.5, 2, 3)
    return np.where(w.mis_v[i, k] < RSP.lure_pick(np.clip(frac, 0, 1)), 1, early)


def correct_error(w: World, i, k, item, conf, L):
    """After a trap error with feedback: the fragment weakens and the schema's cue rises in the error's
    framing, both more after a confident error (v7c)."""
    c = w.item_ctx[item]
    hyper = 0.5 + conf
    frac = w.theta[i, k] / L[i, k]
    pk = w.prim_peak[i, np.maximum(w.prim_of[k], 0), c]
    mis_set(w, i, k, c, np.maximum(MIS_FLOOR * pk, mis_get(w, i, k, c) * (1 - np.minimum(1, MIS_CORRECT * frac * hyper))))
    gain = SC_ERR * hyper * (SC_MAX - w.sc[i, k, c])
    np.add.at(w.sc, (i, k, c), gain)
    np.add.at(w.sc, (i, k, 1 - c), SPILL * gain)
    np.minimum(w.sc, SC_MAX, out=w.sc)


def refutation_lesson(w: World, idx, k: int):
    """A lesson that states the intuition and refutes it (v7c experiments)."""
    case_lesson(w, idx, k, "tell")
    w.sc[idx, k] += RF_SC * (SC_MAX - w.sc[idx, k])
    for c in (0, 1):
        mis_set(w, idx, k, c, mis_get(w, idx, k, c) * (1 - RF_PRIM), spill=0.0)


def schema_cue(w: World, item):
    return np.where(w.item_ctx[item] == 1, CUE_EVERY, 1.0)


def goals(w: World, idx, d):
    return w.goal_trait[idx, d] + w.goal_state[idx, d]


def _goal_derange(w: World):
    """ABL_GOALS (ablation): a derangement of the cohort (no learner maps to itself), fixed per world from its own
    stream [seed, 7411], so the explain gate reads another learner's goal and the main stream is untouched."""
    n = len(w.goal_trait)
    p = np.random.default_rng([int(w.seed), 7411]).permutation(n)
    out = np.empty(n, int)
    out[p] = np.roll(p, -1)
    return out


def _explain_draw(w: World, best, d, elig, g_best, s):
    """(row 222): which eligible friends (automated, not passing) explain. EXPLAIN_PROB 0: the goal gate at scale
    s mixed with the constant rate; 1: the rate lowered by performance-approach (s EXPLAIN_PAP_W per cohort SD), no
    mastery term. One uniform per friend from the world's own stream [seed, 7412]; the main stream is untouched."""
    rng = getattr(w, "_explain_rng", None)
    if rng is None:
        rng = w._explain_rng = np.random.default_rng([int(w.seed), 7412])
    u = rng.random(len(best))
    if EXPLAIN_PROB:
        pap = goals(w, np.arange(len(w.goal_trait)), d)[:, PAP]
        zp = (g_best[:, PAP] - pap.mean()) / (pap.std() + 1e-9)
        lo = np.log(EXPLAIN_RATE / (1 - EXPLAIN_RATE)) - s * EXPLAIN_PAP_W * zp
        p = 1 / (1 + np.exp(-lo))
    else:
        p = s * (g_best[:, MAP] > 0) + (1 - s) * EXPLAIN_RATE
    return elig & (u < p)


def _explain_record(w: World, elig, explains, g_best, d):
    """EXPLAIN_LOG (diagnostics): each eligible event's (explains, friend's mastery and performance-approach goal,
    the cohort's mean and SD of performance-approach that day). No draw, no state but the private list."""
    if not elig.any():
        return
    pap = goals(w, np.arange(len(w.goal_trait)), d)[:, PAP]
    rows = np.column_stack([explains[elig], g_best[elig, MAP], g_best[elig, PAP],
                            np.full(elig.sum(), pap.mean()), np.full(elig.sum(), pap.std())])
    if not hasattr(w, "_explain_log"):
        w._explain_log = []
    w._explain_log.append(rows)


def belonging(w: World):
    """Belonging per learner and domain, in (0, 1): affordance times appraisal."""
    return w.afford[w.cls][:, None] / (1 + np.exp(-(w.app_trait + w.app_state)))


def bel_logit(w: World):
    b = np.clip(belonging(w), 1e-3, 1 - 1e-3)
    return np.log(b / (1 - b))


def prior_z(w: World, idx, d):
    lvl = w.theta[:, comp(d, 0):comp(d, 0) + PER_DOMAIN].mean(1)
    return ((lvl - lvl.mean()) / lvl.std())[idx]


def summer_use(w: World, c0: int, c1: int):
    """SUMMER_USE: apply the break's uses in day order. On entry every entry is decayed to c0 (or to its last use, if
    later); a use on day d first decays the entry to d, then adds the gain and restarts its decay from d."""
    rng = np.random.default_rng([int(w.seed), 9940])
    n = len(w.h)
    z = (w.h - w.h.mean()) / w.h.std()
    u = US_RH * z + np.sqrt(1 - US_RH ** 2) * rng.standard_normal(n)
    n_use = rng.poisson(US_RATE * np.exp(US_SD * u - US_SD ** 2 / 2))
    w.su_u, w.su_n = u, n_use
    k0 = comp(MATHS, 0)
    L = w.limit()
    uses = []
    for i in np.flatnonzero(n_use):
        practised = k0 + np.flatnonzero(w.last_prac[i, k0:k0 + PER_DOMAIN] >= 0)
        if len(practised) == 0:
            continue
        for k, d in zip(rng.choice(practised, size=n_use[i]), rng.integers(c0, c1, size=n_use[i])):
            uses.append((int(d), int(i), int(k)))
    for d, i, k in sorted(uses):
        lp = w.last_prac[i, k]
        ref = max(c0, lp)
        hl = w.half[i, k]
        f = (1 + (ref - lp) / hl) / (1 + (d - lp) / hl)
        floor = max(w.theta0[i, k], FLOOR_FRAC * w.peak[i, k])
        if w.theta[i, k] > floor:
            w.theta[i, k] = floor + (w.theta[i, k] - floor) * f
        hf = FAM_HALF_X * hl
        ff = (1 + (ref - lp) / hf) / (1 + (d - lp) / hf)
        floor_f = min(FLOOR_FRAC * ROLE_FLOOR_FAM, 1.0) * w.fam_peak[i, k]
        if w.fam[i, k] > floor_f:
            w.fam[i, k] = floor_f + (w.fam[i, k] - floor_f) * ff
        w.theta[i, k] += US_G * max(0.0, 1 - w.theta[i, k] / L[i, k])
        w.peak[i, k] = max(w.peak[i, k], w.theta[i, k])
        w.last_prac[i, k] = d


def dur_kept(t, half):
    """Share of the above-floor gain kept t calendar days after last practice under DUR_FORM (1 or 2)."""
    if DUR_FORM == 1:
        return (1 + t / (DUR_PW_C * half)) ** -DUR_PW_A
    if DUR_FORM == 2:
        return DUR_TR_PHI * np.exp(-t / DUR_TR_TAU) + (1 - DUR_TR_PHI) / (1 + t / (DUR_TR_HX * half))
    return 1 / (1 + t / half)


def decay_to(w: World, cal: int):
    """Forgetting of each component's learned gain while unused, from the last call up to calendar day cal."""
    if cal <= w.decay_cal:
        return
    if SUMMER_USE and not w.su_done:
        c0, c1 = calendar(SUMMER_AT - 1) + 1, calendar(SUMMER_AT)
        if w.decay_cal < c0 < cal:
            w.su_done = True
            decay_to(w, c0)
            summer_use(w, c0, c1)
    if NO_DECAY:
        return _no_decay(w, cal)
    used = w.last_prac >= 0
    t_prev = np.maximum(0, w.decay_cal - w.last_prac)
    t_now = np.maximum(0, cal - w.last_prac)
    if G9:
        _g9_decay(w, cal)
    if MEM_FLOOR or MEM_INTF:
        _mem_decay(w, cal, used, t_prev, t_now)
    else:
        if R30_LAB_DAYS > 0 and getattr(w, "r30_lab", None) is not None:
            kept = w.r30_lab * np.exp(-(cal - w.decay_cal) / R30_LAB_DAYS)
            w.theta = w.theta - (w.r30_lab - kept)
            w.r30_lab = kept
        factor = dur_kept(t_now, w.half) / dur_kept(t_prev, w.half) if DUR_FORM else \
            (1 + t_prev / w.half) / (1 + t_now / w.half)
        if R30_FLOOR_GAIN:
            floor = w.theta0 + FLOOR_FRAC * np.maximum(w.peak - w.theta0, 0)
        else:
            floor = np.maximum(w.theta0, FLOOR_FRAC * w.peak)
        if G9_DL and getattr(w, 'dl_n', None) is not None:
            floor = np.maximum(floor, _g9_dl_floor(w))  # G9_DL: the component decay stops at the permanent level too
        above = used & (w.theta > floor)
        if G9 and G9_GFIX and getattr(w, 'g9_G', None) is not None:
            w.g9_G = np.where(above, w.g9_G * factor, w.g9_G)  # G9_GFIX: the labile part decays once (D0060)
        w.theta = np.where(above, floor + (w.theta - floor) * factor, w.theta)
    hf = FAM_HALF_X * w.half
    factor_f = (1 + t_prev / hf) / (1 + t_now / hf)
    floor_f = min(FLOOR_FRAC * ROLE_FLOOR_FAM, 1.0) * w.fam_peak
    w.fam = np.where(used & (w.fam > floor_f), floor_f + (w.fam - floor_f) * factor_f, w.fam)
    w.decay_cal = cal


def _no_decay(w: World, cal: int):
    """NO_DECAY (ablation): forgetting off; the clock advances and nothing decays. Built on the one-store decay."""
    if TWO_STORE or MEM_FLOOR or MEM_INTF:
        raise NotImplementedError("NO_DECAY is built on the one-store decay without the memory rivals")
    w.decay_cal = cal


def _mem_check():
    if MEM_FLOOR not in (0, 2):
        raise NotImplementedError(f"MEM_FLOOR {MEM_FLOOR}: only 0 (current) and 2 (R1) are built; the trio is not")
    if (MEM_FLOOR or MEM_INTF or MEM_SAV) and (TWO_STORE or SUMMER_USE):
        raise NotImplementedError("the memory rivals are built on the one-store decay without SUMMER_USE")


def _ic_extend(w: World, cal: int):
    """MEM_INTF: fill each learner's clock up to calendar day cal from the recorded day gains (no draws)."""
    m = 1 + INTF_WG * SUMMER_AT / calendar(SUMMER_AT)
    n = w.theta.shape[0]
    cal = int(np.ceil(cal))
    need = max(cal, int(w.last_prac.max())) + 1
    if w.ic_clk is None:
        w.ic_clk, w.ic_gain, w.ic_upto = np.zeros((n, need + 64)), {}, 0
    if need > w.ic_clk.shape[1]:
        w.ic_clk = np.concatenate([w.ic_clk, np.zeros((n, need + 64 - w.ic_clk.shape[1]))], 1)
    for d in range(w.ic_upto, cal):
        g = w.ic_gain.get(d)
        gbar = 0.0 if g is None else float(g.mean())
        step = (1 + INTF_WG * g / gbar) / m if gbar > 0 else np.full(n, 1 / m)
        w.ic_clk[:, d + 1] = w.ic_clk[:, d] + step
    w.ic_upto = max(w.ic_upto, cal)


def _ic_at(w: World, x):
    """MEM_INTF: each learner's clock at calendar time x (a column; a fractional day is interpolated within its day)."""
    lo = int(np.floor(x))
    c = w.ic_clk[:, [lo]]
    return c if x == lo else c + (x - lo) * (w.ic_clk[:, [lo + 1]] - c)


def _mem_decay(w: World, cal: int, used, t_prev, t_now):
    """decay_to's recall step under the memory rivals R1 (MEM_FLOOR 2) and R3 (MEM_INTF); familiarity is not touched."""
    _mem_check()
    if MEM_INTF:
        _ic_extend(w, cal)
        lp = np.maximum(w.last_prac, 0)
        c_lp = np.take_along_axis(w.ic_clk, lp, 1)
        t_prev = np.where(used & (w.last_prac <= w.decay_cal), np.maximum(0, _ic_at(w, w.decay_cal) - c_lp), 0)
        t_now = np.where(used & (w.last_prac <= cal), np.maximum(0, _ic_at(w, cal) - c_lp), 0)
    factor = (1 + t_prev / w.half) / (1 + t_now / w.half)
    if MEM_FLOOR == 2:
        factor, floor = factor ** MEM_C, w.theta0
    else:
        floor = np.maximum(w.theta0, FLOOR_FRAC * w.peak)
    above = used & (w.theta > floor)
    w.theta = np.where(above, floor + (w.theta - floor) * factor, w.theta)


def _mem_gain(w: World, th0, pk0):
    """After an attempt or lesson: MEM_SAV multiplies the gain below the old peak by 1 + SAV_K S/L (never past the peak)
    and adds the realised gain to S; MEM_INTF adds the learner's new gain to today's interference record."""
    _mem_check()
    gain = np.maximum(w.theta - th0, 0)
    if MEM_SAV:
        if w.mem_S is None:
            w.mem_S = np.zeros_like(w.theta)
        below = np.minimum(gain, np.maximum(pk0 - th0, 0))
        extra = np.minimum(SAV_K * w.mem_S / w.limit() * below, np.maximum(pk0 - w.theta, 0))
        w.theta = w.theta + extra
        gain = gain + extra
        w.mem_S = w.mem_S + gain
    if MEM_INTF:
        if w.ic_gain is None:
            _ic_extend(w, 0)
        d = calendar(w.day)
        w.ic_gain[d] = w.ic_gain.get(d, 0) + gain.sum(1)
        w.ic_upto = min(w.ic_upto, d)  # a gain on a day the clock already passed: recompute from it


def rate(w: World, idx=None):
    if V8E2:  # RATE_V's value term removed (v1, unsourced; K25 5.1)
        r = np.exp(RATE_B * w.b + w.engage + w.drift)
    else:
        r = np.exp(RATE_B * w.b + RATE_V * w.value[:, list(TAUGHT)].mean(1) + w.engage + w.drift)
    if COND_LEVEL or CARRY_KAPPA:  # D0036
        r = r * np.exp(RATE_B * _cond_eff(w))
    if ATL_GROWTH and ATL_G:  # approaches to learning on growth (draw-free)
        r = r * atl_mult(w.pi)
    if RATE_COMMON:
        r = np.full_like(r, r.mean())
    return r if idx is None else r[idx]


def atl_mult(pi) -> np.ndarray:
    """ATL_GROWTH: the learning-rate multiplier exp(ATL_G z(pi)), z over the cohort (all 1 when pi does not vary)."""
    pi = np.asarray(pi, float)
    sd = pi.std()
    return np.exp(ATL_G * ((pi - pi.mean()) / sd if sd > 0 else np.zeros_like(pi)))


def lessons(w: World, idx=None, ks=None):
    """The curriculum's lesson on its schedule; with ks given, the same attachment path for learners idx (default every
    learner) on components ks, on any day (fix-queue row 11; _lesson_targeted)."""
    if ks is not None:
        return _lesson_targeted(w, np.arange(N_LEARNERS) if idx is None else np.asarray(idx), list(ks))
    if w.day % DAYS_PER_COMP or w.day // DAYS_PER_COMP >= PER_DOMAIN:
        return
    q = w.day // DAYS_PER_COMP
    L = w.limit()
    ks = [comp(d, q) for d in TAUGHT]
    prep = L[:, ks] / L[:, ks].mean(0)
    if LESSON_PREP != 1:  # row 422
        prep = prep ** LESSON_PREP
    A = anchor_strength(w, ks, L)
    encoded = w.rng.random(A.shape) < ENC_FLOOR + (1 - ENC_FLOOR) / (1 + np.exp(-ENC_K * (A - ENC_MID)))
    if CURRIC_LESSON:  # K21 stage 1: toward the curriculum target at the common rate
        gain = G_LESSON * rate(w).mean() * np.maximum(0, 1 - w.theta[:, ks] / L[:, ks].mean(0))
    else:
        gain = G_LESSON * rate(w)[:, None] * prep * np.maximum(0, 1 - w.theta[:, ks] / L[:, ks])
    gain = np.where(encoded, gain, G_UNANCHORED * gain)
    every = np.arange(N_LEARNERS)
    mu = np.column_stack([mis_get(w, every, k, 0) for k in ks])
    hybrid = (mu > A) & (w.rng.random(A.shape) < 1 / (1 + np.exp(-6 * (mu - A))))
    if ABSENT_DAYS:  # D0037: every draw made; the absent are left out and given the lesson on their next present day
        away = absent_today(w)
        if away.any():
            for i in np.flatnonzero(away):
                w.makeup[i].append(tuple(ks))
            if MNEMONIC:  # the present only; the absent are rescued, if at all, at their makeup lesson
                _mn_rescue(w, np.flatnonzero(~away), ks, A[~away], encoded[~away])
            return _lesson_present(w, np.flatnonzero(~away), ks, A, gain, hybrid, mu)
    if MNEMONIC:
        _mn_rescue(w, every, ks, A, encoded)
    for c, k in enumerate(ks):
        h = every[hybrid[:, c]]
        mis_set(w, h, k, 0, mu[hybrid[:, c], c] + MIS_GROW * (1 - mu[hybrid[:, c], c]))
    w.theta[:, ks] += np.where(hybrid, 0.5 * gain, gain)
    w.half[:, ks] = KC_HALF * np.exp(BETA_LAMBDA * (A - ENC_MID))
    w.last_prac[:, ks] = calendar(w.day)
    if WD_CLOCK:  # row 401: the lesson takes WD_LESSON_S
        w.wd_t = np.minimum(w.wd_t + WD_LESSON_S, WD_DAY_MAX)
    w.fam[:, ks] += FAM_LESSON * (1 - w.fam[:, ks])
    w.fam_peak[:, ks] = np.maximum(w.fam_peak[:, ks], w.fam[:, ks])
    w.span[:, ks] += SPAN_CASE * (1 - w.span[:, ks])


def _lesson_present(w: World, rows, ks, A, gain, hybrid, mu):
    """D0037: lessons()' writes, for the present learners rows only (the rows of A, gain, hybrid and mu are every
    learner's)."""
    A, gain, hybrid, mu = A[rows], gain[rows], hybrid[rows], mu[rows]
    for c, k in enumerate(ks):
        h = rows[hybrid[:, c]]
        mis_set(w, h, k, 0, mu[hybrid[:, c], c] + MIS_GROW * (1 - mu[hybrid[:, c], c]))
    ix = np.ix_(rows, ks)
    w.theta[ix] += np.where(hybrid, 0.5 * gain, gain)
    w.half[ix] = KC_HALF * np.exp(BETA_LAMBDA * (A - ENC_MID))
    w.last_prac[ix] = calendar(w.day)
    if WD_CLOCK:
        w.wd_t[rows] = np.minimum(w.wd_t[rows] + WD_LESSON_S, WD_DAY_MAX)
    w.fam[ix] += FAM_LESSON * (1 - w.fam[ix])
    w.fam_peak[ix] = np.maximum(w.fam_peak[ix], w.fam[ix])
    w.span[ix] += SPAN_CASE * (1 - w.span[ix])


def _lesson_targeted(w: World, idx, ks):
    """lessons()'s body for learners idx and components ks (row 11; evaluator/workarounds.py _lesson_direct, from which it
    is copied: the cohort's prep and curriculum target, its anchors, and the encoding and hybrid draws for idx only)."""
    L = w.limit()
    prep = (L[:, ks] / L[:, ks].mean(0))[idx]
    if LESSON_PREP != 1:  # row 422
        prep = prep ** LESSON_PREP
    A = anchor_strength(w, ks, L)[idx]
    encoded = w.rng.random(A.shape) < ENC_FLOOR + (1 - ENC_FLOOR) / (1 + np.exp(-ENC_K * (A - ENC_MID)))
    th, Li = w.theta[np.ix_(idx, ks)], L[np.ix_(idx, ks)]
    if CURRIC_LESSON:
        gain = G_LESSON * rate(w).mean() * np.maximum(0, 1 - th / L[:, ks].mean(0))
    else:
        gain = G_LESSON * rate(w)[idx][:, None] * prep * np.maximum(0, 1 - th / Li)
    gain = np.where(encoded, gain, G_UNANCHORED * gain)
    mu = np.column_stack([mis_get(w, idx, k, 0) for k in ks])
    hybrid = (mu > A) & (w.rng.random(A.shape) < 1 / (1 + np.exp(-6 * (mu - A))))
    if MNEMONIC:
        _mn_rescue(w, idx, ks, A, encoded)
    for c, k in enumerate(ks):
        h = idx[hybrid[:, c]]
        mis_set(w, h, k, 0, mu[hybrid[:, c], c] + MIS_GROW * (1 - mu[hybrid[:, c], c]))
    ix = np.ix_(idx, ks)
    w.theta[ix] += np.where(hybrid, 0.5 * gain, gain)
    w.half[ix] = KC_HALF * np.exp(BETA_LAMBDA * (A - ENC_MID))
    w.last_prac[ix] = calendar(w.day)
    if WD_CLOCK:  # row 401: the lesson takes WD_LESSON_S
        w.wd_t[idx] = np.minimum(w.wd_t[idx] + WD_LESSON_S, WD_DAY_MAX)
    w.fam[ix] += FAM_LESSON * (1 - w.fam[ix])
    w.fam_peak[ix] = np.maximum(w.fam_peak[ix], w.fam[ix])
    w.span[ix] += SPAN_CASE * (1 - w.span[ix])


def mn_share(A):
    """MNEMONIC: the expected share of lessons the mnemonic rescues at anchor A, gate(A + MN_A) - gate(A) (a share of all
    lessons, in [0, 1 - ENC_FLOOR])."""
    def gate(a):
        return ENC_FLOOR + (1 - ENC_FLOOR) / (1 + np.exp(-ENC_K * (a - ENC_MID)))
    return gate(A + MN_A) - gate(A)


def _mn_rescue(w: World, rows, ks, A, encoded):
    """MNEMONIC: for learners rows (A and encoded are their rows, one column per component of ks), each covered item of a
    component whose mnemonic is given, on a lesson the draw left unencoded, is rescued with chance
    mn_share(A) / (1 - gate(A)) from the mnemonic's own stream; a rescued cell's trace is set to MN_C, written today."""
    given = getattr(w, "mn_given", None)
    if given is None or len(rows) == 0:
        return
    if getattr(w, "mn_s", None) is None:
        w.mn_s = np.zeros(w.stab.shape)
        w.mn_t = np.zeros(w.stab.shape)
        w.mn_rng = np.random.default_rng([int(w.seed), 6601])
    rows = np.asarray(rows)
    cal = calendar(w.day)
    g = ENC_FLOOR + (1 - ENC_FLOOR) / (1 + np.exp(-ENC_K * (A - ENC_MID)))
    r = mn_share(A) / np.maximum(1 - g, 1e-12)
    for c, k in enumerate(ks):
        items = w.practice_items[k, :w.practice_n[k]]
        u = w.mn_rng.random((len(rows), len(items)))
        m = (given[rows, k] & ~encoded[:, c])[:, None] & (u < r[:, c][:, None])
        ii, jj = np.nonzero(m)
        w.mn_s[rows[ii], items[jj]] = MN_C
        w.mn_t[rows[ii], items[jj]] = cal


def mn_term(w: World, idx, item, cal):
    """MNEMONIC: the trace's logit term for learners idx on items item, MN_C (1 + t / MN_HALF)^-1 where written, else 0."""
    s = w.mn_s[idx, item]
    return np.where(s > 0, s / (1 + np.maximum(cal - w.mn_t[idx, item], 0) / MN_HALF), 0.0)


def anchor_strength(w: World, ks, L, organiser=False):
    """Coupled knowledge, weighted by how recently each anchor was used (or fully, with an organiser),
    as a share of what the coupled components could hold."""
    cal = calendar(w.day)
    act = np.where(w.last_prac >= 0, np.exp(-(cal - w.last_prac) / ACT_DAYS), 0.0)
    if organiser:
        act = np.ones_like(act)
    Mk = w.M[ks]  # (len ks, K)
    A = (w.theta * act) @ Mk.T / np.maximum(L @ Mk.T, 1e-9)
    if PREREQ_GATE:  # a prerequisite order (P1r, P2, P1); off: the release anchor
        A = prereq_anchor(prereq_graph(w)[ks], w.theta, act if PREREQ_GATE != 3 else (w.last_prac >= 0) * 1.0, L, A)
    if ABL_ANCHOR == 1:  # ablation: no between-learner dependence on other components, the cohort mean kept
        return np.broadcast_to(A.mean(0, keepdims=True), A.shape).copy()
    if ABL_ANCHOR == 2:  # ablation: no anchor (as C_COUPLING 0.0 makes it)
        return np.zeros_like(A)
    return A


PREREQ_STATUSES = ("hard", "tested", "co-variation only", "proposed direction", "unknown")


def set_prereq_graph(w: World, links, components) -> np.ndarray:
    """PREREQ_GATE's directed graph from a course's links: each link
    {"pair": [a, b], "status": one of PREREQ_STATUSES, "state": "a>b" | "b>a" | "either" | "exists", "weight": > 0,
    default 1}; components maps each KC id to the component that teaches it, so a teaching order is passed as this map
    (the KC taught at curriculum position q of domain d is comp(d, q)). "a>b" makes a a direct prerequisite of b;
    "exists" (co-variation only: a link with no direction) makes each a prerequisite of the other; "either" and
    "unknown" add nothing. Stores and returns W, W[k, j] the weight of j as k's prerequisite."""
    W = np.zeros((K, K))
    for ln in links:
        a, b = ln["pair"]
        status, state, wt = ln["status"], ln["state"], float(ln.get("weight", 1.0))
        if status not in PREREQ_STATUSES or state not in ("a>b", "b>a", "either", "exists") or not wt > 0:
            raise ValueError(f"prerequisite link {ln}: status, state or weight outside the schema")
        if (status == "co-variation only") != (state == "exists"):
            raise ValueError(f"prerequisite link {ln}: 'exists' is the state of a co-variation-only link, and only its")
        ka, kb = components[a], components[b]
        if status == "unknown" or state == "either":
            continue
        if state in ("a>b", "exists"):
            W[kb, ka] = wt
        if state in ("b>a", "exists"):
            W[ka, kb] = wt
    np.fill_diagonal(W, 0.0)
    w.prereq_W = W
    return W


def prereq_graph(w: World) -> np.ndarray:
    """PREREQ_GATE's graph: the one set_prereq_graph stored, else PREREQ_GRAPH's file ({"components": {kc: k},
    "links": [...]}), else curriculum position in each taught domain, W[comp(d, q), comp(d, j)] = PREREQ_RHO^(q-1-j)."""
    W = getattr(w, "prereq_W", None)
    if W is not None:
        return W
    if PREREQ_GRAPH:
        import json
        with open(PREREQ_GRAPH) as f:
            g = json.load(f)
        return set_prereq_graph(w, g["links"], g["components"])
    W = np.zeros((K, K))
    for d in TAUGHT:
        for q in range(PER_DOMAIN):
            for j in range(q):
                W[comp(d, q), comp(d, j)] = PREREQ_RHO ** (q - 1 - j)
    w.prereq_W = W
    return W


def prereq_anchor(Wk, theta, act, L, A0):
    """The encoding anchor under PREREQ_GATE for components with rows Wk (len ks, K) of the prerequisite graph: rows with
    no prerequisite keep A0 (the release anchor); the others read their direct prerequisites only. P1r and P1 (1, 3): the
    weighted share sum_j W_kj theta_j act_j / sum_j W_kj L_j. P2 (2): the soft minimum, weights pi over the prerequisites
    whose weight is at least PREREQ_P2_MIN of the row's largest, of s_j = theta_j act_j / L_j; it lies between the
    smallest s_j and the pi-weighted mean, and tends to the smallest as PREREQ_SOFTMIN_K grows. Draw-free."""
    A = A0.copy()
    has = Wk.max(1) > 0
    if not has.any():
        return A
    held = theta * act
    if PREREQ_GATE in (1, 3):
        r = np.flatnonzero(has)
        A[:, r] = held @ Wk[r].T / np.maximum(L @ Wk[r].T, 1e-9)
        return A
    if PREREQ_GATE != 2:
        raise ValueError(f"PREREQ_GATE {PREREQ_GATE} is not a form (0, 1 P1r, 2 P2, 3 P1)")
    s = held / np.maximum(L, 1e-9)
    for c in np.flatnonzero(has):
        j = np.flatnonzero(Wk[c] >= PREREQ_P2_MIN * Wk[c].max())
        pi = Wk[c, j] / Wk[c, j].sum()
        sj = s[:, j]
        m = sj.min(1)
        A[:, c] = m - np.log(np.exp(-PREREQ_SOFTMIN_K * (sj - m[:, None])) @ pi) / PREREQ_SOFTMIN_K
    return A


def ability(theta):
    return 1.6 * np.log(np.maximum(theta, 1e-3) / 0.6)


def short_item(w: World, k: np.ndarray, idx=None) -> np.ndarray:
    """A practice item on each component in k: school-framed items only (v6c2). With PRAC_SEL and the learners idx,
    targeted to predicted success PRAC_P (see PRAC_SEL)."""
    u = w.rng.random(len(k))
    if not PRAC_SEL or idx is None:
        return w.practice_items[k, (u * w.practice_n[k]).astype(int)]
    if getattr(w, "prac_rng", None) is None:
        w.prac_rng = np.random.default_rng([int(w.seed), 4121])
    idx = np.asarray(idx)
    a = ability(w.theta[idx, k])
    if PRAC_SEL == 2:
        cl = w.cls[idx]
        a = (np.bincount(cl, weights=a) / np.maximum(np.bincount(cl), 1))[cl]
    a = a + PRAC_NOISE * w.prac_rng.normal(size=len(k))
    items = w.practice_items[k]
    ok = np.arange(items.shape[1])[None, :] < w.practice_n[k][:, None]
    dist = np.where(ok, np.abs(1 / (1 + np.exp(-(a[:, None] - w.delta_item[items]))) - PRAC_P), np.inf)
    m = np.minimum(PRAC_M, w.practice_n[k])
    near = np.argsort(dist, axis=1, kind="stable")
    return items[np.arange(len(k)), near[np.arange(len(k)), (u * m).astype(int)]]


def fires(w: World, i, k, item, frac):
    """Whether the intuitive fragment answers trap item(s) instead of the schema: a stable readout
    threshold per learner, fragment and framing (v6c2)."""
    ctx = w.item_ctx[item]
    pr = 1 / (1 + np.exp(-MIS_K * (mis_get(w, i, k, ctx) - frac * w.sc[i, k, ctx])))
    j = np.maximum(w.prim_of[k], 0)
    if ABL_MIS:  # ablation: no fragment answers a trap, whatever its priority
        return np.zeros(np.shape(pr), bool)
    return (w.prim_of[k] >= 0) & (pr > w.readout_u[i, j, ctx])


def composite_item(w: World, e: np.ndarray) -> np.ndarray:
    return K * ITEMS_PER_COMP + e * COMPOSITE_ITEMS + w.rng.integers(0, COMPOSITE_ITEMS, size=len(e))


def state_sd() -> float:
    """The day state's stationary SD: STATE_SD, or with the engagement episode off (ENG_EPISODE 0) the SD that holds tau's variance."""
    return STATE_SD if ENG_EPISODE else float(np.sqrt(STATE_SD ** 2 + ENGAGE_SD ** 2))


def effort(w: World, idx: np.ndarray, d: int) -> np.ndarray:
    g = goals(w, idx, d)
    mot = v8e2_motive(w, idx, d) if V8E2 else 0.5 * w.value[idx, d]
    tau = (mot + 0.4 * w.pi[idx] + w.incentive[w.cls[idx]] + w.state[idx] + w.engage[idx]
           + GOAL_SCALE * GOAL_SCALE_GB * (0.2 * g[:, MAP] + 0.1 * g[:, PAP] - 0.15 * g[:, WA] - 0.05 * g[:, PAV])
           + IDC * w.ident[idx, d] * (1 - w.yesterday_acc[idx, d]) - w.helpless[idx, d]
           + w.rng.normal(scale=DAILY_SD, size=len(idx)))
    if V8E4:  # identity x difficulty, both centred (Oyserman); arithmetic order as the pre-check, so it restates exactly
        ident, diff = w.ident[:, d], 1 - w.yesterday_acc[:, d]
        tau = (tau - IDC * w.ident[idx, d] * (1 - w.yesterday_acc[idx, d])
               + IDC * (ident[idx] - ident.mean()) * (diff[idx] - diff.mean()))
    return tau


def v8e2_hat(X, idx, d):
    """X[idx, d] per its current cohort SD in domain d: v8e2's weights are per actual SD."""
    return X[idx, d] / (X[:, d].std() + 1e-9)


def v8e2_motive(w: World, idx, d):
    """v8e2 practice effort's motivational term: self-concept, and value at a quarter of its weight (K25 5.1-5.2)."""
    if V8E4:  # v8e4: value only (self-concept leaves effort)
        return (V8F_AV if V8F else V8E4_AV) * v8e2_hat(w.value, idx, d)
    return V8E2_AS * v8e2_hat(w.beta, idx, d) + V8E2_AV * v8e2_hat(w.value, idx, d)


def v8e2_floor_tau(w: World, idx, d, tau):
    """v8e2 low-value disengagement: the v0 floor reads tau without the motive, plus the v0 .5 value per SD (.5 SIG0)."""
    if V8E4:  # v8e4: the floor reads tau itself (value is inside it)
        return tau
    return tau - v8e2_motive(w, idx, d) + 0.5 * v8e_sig0() * v8e2_hat(w.value, idx, d)


def v8e2_expectancy(w: World, idx, d, p0):
    """v8e2 low-expectancy disengagement: the item judgement, coloured by self-concept (logit shift k_beta per SD)."""
    j = np.clip(judged(w, idx, d, p0), 1e-4, 1 - 1e-4)
    kb = 0.0 if V8E4 else V8E2_KB  # v8e4: no self-concept term (K35 RG3)
    return 1 / (1 + np.exp(-(np.log(j / (1 - j)) + kb * v8e2_hat(w.beta, idx, d))))


def v8e4_es(w: World, idx, d):
    """v8e4: expectancy's direct term in the response logit, V8E4_ES per cohort SD of self-concept; 0 when off."""
    return V8E4_ES * w.beta[idx, d] / (w.beta[:, d].std() + 1e-9) if V8E4 else 0


def elements(w: World, idx, k_short, e_comp, L, alt=None):
    """Levels and overload for each attempt at the learner's own grain. k_short: component (or -1);
    e_comp: hyperedge index (or -1). alt (row 407, filled only when R407_NEW is on): the worked route's element counts
    ("un", "auto") and prof per attempt, for a chunked attempt's time."""
    n = len(idx)
    if alt is not None:
        alt.update(un=np.zeros(n), auto=np.zeros(n), prof=np.ones(n))
    level = np.empty(n)
    n_un = np.zeros(n)
    n_auto = np.zeros(n)
    s = k_short >= 0
    if s.any():
        lv = w.theta[idx[s], k_short[s]]
        level[s] = lv
        frac = lv / L[idx[s], k_short[s]]
        auto = frac > auto_at(ROLE_AUTO_LOAD)
        n_auto[s], n_un[s] = auto, np.where(auto, 0, 1 + E_INNER * np.maximum(0, 1 - frac))
    route = np.zeros(n, bool)
    for e in np.unique(e_comp[~s]):
        m = (~s) & (e_comp == e)
        comps = list(w.hyper[e][1])
        th = w.theta[np.ix_(idx[m], comps)]
        ch = w.disc[idx[m], e] & (w.rng.random(m.sum()) < w.pK[idx[m], e])
        route[m] = ch
        level[m] = np.where(ch, th.mean(1) * w.prof[idx[m], e], 0.5 * th.min(1) + 0.5 * th.mean(1))
        frac = th / L[np.ix_(idx[m], comps)]
        auto = frac > auto_at(ROLE_AUTO_LOAD)
        inner = np.where(auto, 0, 1 + E_INNER * np.maximum(0, 1 - frac)).sum(1)
        n_auto[m] = np.where(ch, 1, auto.sum(1))
        n_un[m] = np.where(ch, 0, inner)
        if R407_NEW:  # row 407: a new route is never below the worked route's level
            level[m] = np.where(ch, np.maximum(level[m], 0.5 * th.min(1) + 0.5 * th.mean(1)), level[m])
            if alt is not None:
                alt["un"][m], alt["auto"][m], alt["prof"][m] = inner, auto.sum(1), w.prof[idx[m], e]
    return level, n_un, n_auto, route


def _r407_route_time(t_alg, route, speed, alt):
    """Row 407: a chunked attempt's time, from the worked route's time at prof PROF0 down to RT_CHUNK at prof 1."""
    t_old = RT_BASE + RT_PER_ELEM * (alt["un"] + 0.3 * alt["auto"]) * speed
    wgt = np.clip((1 - alt["prof"]) / (1 - PROF0), 0.0, 1.0)
    return np.where(route, RT_CHUNK + np.maximum(0.0, t_old - RT_CHUNK) * wgt, t_alg)


def _r188_no_halving() -> bool:
    """Rows 188 and 406: whether an assisted attempt's 0.5 gain halving is removed."""
    return bool((R188_RED and R188_NOHALF) or R188_NOHALF == 2 or R188_GAIN or R188_MOT)


def readiness(w: World, idx, e, L):
    comps = list(w.hyper[e][1])
    frac = (w.theta[np.ix_(idx, comps)] / L[np.ix_(idx, comps)]).min(1)
    return frac / CHUNK_LEVEL * np.minimum(1.0, w.together[idx, e] / CHUNK_COUNT)


def _r188_known(frac):
    """Rows 55/188 (R188_KNOWN): a component's known amount for M1's redundancy load."""
    if R188_KNOWN == 1:
        return np.clip((frac - R188_TAU) / (1 - R188_TAU), 0.0, 1.0)
    if R188_KNOWN == 4:  # the follow-up's H2-KS: the model's known state
        return 1 / (1 + np.exp(-KN_K * (frac - auto_at(ROLE_AUTO_KNOW))))
    return np.clip(frac, 0.0, 1.0)


def _r188_kbar(w: World, idx, k_short, e_comp, is_short, L):
    """Rows 55/188 follow-up (H4-MOT): the mean of clip(theta / L) over each attempt's components."""
    out = np.zeros(len(idx))
    if is_short.any():
        ks = k_short[is_short]
        out[is_short] = np.clip(w.theta[idx[is_short], ks] / L[idx[is_short], ks], 0.0, 1.0)
    for e8 in np.unique(e_comp[~is_short]):
        m8 = (~is_short) & (e_comp == e8)
        c8 = list(w.hyper[e8][1])
        out[m8] = np.clip(w.theta[np.ix_(idx[m8], c8)] / L[np.ix_(idx[m8], c8)], 0.0, 1.0).mean(1)
    return out


def _r401_same_day(w: World, idx, item, cal):
    """Row 401 (R401_SD): whether learners idx last reviewed item the same learning day (1), under 24 h ago on the
    clock (2), or last had a graded review of it the same learning day (3). Read before the review's stamp is written."""
    if R401_SD == 3:
        return w.r401_grev[idx, item] == cal
    if R401_SD == 2:
        s = w.wd_rev[idx, item]
        return _wd_now(w, idx, cal, s) - s < 1.0
    if WD_CLOCK:
        return np.floor(w.wd_rev[idx, item]) == cal
    return w.rev_day[idx, item] == cal


def _r401_sd(w: World, idx, item, success, cal, S, new):
    """Row 401 (R401_SD): FSRS-6's same-day rule for a Good review on the same-day successes with S > 0; the rest as
    the engine left it."""
    sd = np.asarray(success, bool) & (S > 0) & _r401_same_day(w, idx, item, cal)
    fac = np.maximum(1.0, np.exp(R401_SD_W17 * R401_SD_W18) * np.maximum(S, 1e-12) ** -R401_SD_W19)
    return np.where(sd, S * fac, new)


def _r401_sdf(w: World, idx, item, success, cal, S, new, feedback):
    """Row 401 (R401_SDF): FSRS-6's same-day rule for a failed review, on the same-day failures with S > 0 (form 2: only
    with the answer shown); the rest as the engine left it. Read before the review's stamp is written."""
    if R401_SDF == 2 and not feedback:
        return new
    sd = ~np.asarray(success, bool) & (S > 0) & _r401_same_day(w, idx, item, cal)
    fac = np.exp(R401_SD_W17 * (R401_SD_W18 - 2.0)) * np.maximum(S, 1e-12) ** -R401_SD_W19
    return np.where(sd, np.maximum(R401_SDF_SMIN, S * fac), new)


def update_stability(w: World, idx, item, success, p, cal, study=False, feedback=False):
    """Durable item memory: grows with effortful success, halves on failure; restudy grows it a little.
    With feedback, a failed attempt is restudied: stability is at least FB_S x S0 (v7k)."""
    S = w.stab[idx, item].astype(float)
    grow = 1 + G_STAB * np.maximum(S, 1e-6) ** -S_EXP * (np.exp(R_EFF * (1 - p)) - 1)
    if study:
        new = np.where(S > 0, S * (1 + STUDY_FRAC * (grow - 1)), STUDY_FRAC * S0)
    else:
        new = np.where(success, np.where(S > 0, S * grow, S0), S * FAIL_FRAC)
        if feedback:
            new = np.where(success, new, np.maximum(new, FB_S * S0))
        if R401_SD:  # row 401: the same-day rule
            new = _r401_sd(w, idx, item, success, cal, S, new)
        if R401_SDF:  # row 401: the same-day rule for a failure
            new = _r401_sdf(w, idx, item, success, cal, S, new, feedback)
    w.stab[idx, item] = new
    w.rev_day[idx, item] = cal
    if WD_CLOCK:  # row 401: the review's time on the clock
        w.wd_rev[idx, item] = _wd_now(w, idx, cal, w.wd_rev[idx, item])
    if R401_SD == 3 and not study:  # row 401: a graded review's day (D0024), after the rule has read it
        w.r401_grev[idx, item] = cal


def fact_u(w: World):
    """Row 266 (3): each learner's fact-memory term on the recall logit, from its own stream (no other draw moves)."""
    return FACT_SD * np.random.default_rng([int(w.seed), 2664]).standard_normal(w.theta.shape[0])


def fact_recall_p(w: World, every, items, diff, cal, who=None):
    """The fact engine's recall: sigmoid(logit R + fast boost - difficulty), R clipped to [.02, .95]; with FACT_FIX,
    plus the learner's fact_u. The one copy every fact paradigm calls (patterns._facts, p9_testing)."""
    m = slice(None) if who is None else who
    R = np.clip(retrievability(w.stab[every[m], items[m]], item_age(w, every[m], items[m], cal)), 0.02, 0.95)
    boost = MEM_FAST * np.exp(-item_lag(w, every[m], items[m], cal) / MEM_FAST_DAYS)  # row 401: accessors
    if R401_CS:  # row 401 rivals: lab + st in place of the fast term
        boost = sum(r401_parts(w, every[m], items[m], cal))
    if WD_SHORT:  # row 401: the short item trace
        boost = boost + item_short(w, every[m], items[m], cal)
    if not FACT_FIX:
        return 1 / (1 + np.exp(-(np.log(R / (1 - R)) + boost - diff[m])))
    return 1 / (1 + np.exp(-(np.log(R / (1 - R)) + boost - diff[m] + fact_u(w)[every[m]])))


def fact_update_stability(w: World, idx, item, success, p, cal, study=False, feedback=False):
    """update_stability for the fact engine. FACT_FIX 0: update_stability itself. 1: a first study gives FACT_S_STUDY
    (a later study, a success and a failure without feedback are update_stability's rules); a failure with the answer
    shown is S x FAIL_FRAC then one study (p 0, as the fact paradigms' studies pass), never above the success at that p.
    FACT_FIX_GROWTH 1 (row 266 part 4): the same rules with FACT_G_S_STUDY, FACT_G_STAB and FACT_G_STUDY_FRAC.
    FACT_FIX_SHOWN 1 (part 5): the failure with the answer shown starts from S, not S x FAIL_FRAC; a success at S 0 is
    FACT_G_S_STUDY x grow(FACT_G_S_STUDY, p) in place of S0."""
    if FACT_FIX_GROWTH and not FACT_FIX:
        raise ValueError("FACT_FIX_GROWTH needs FACT_FIX 1")
    if FACT_FIX_SHOWN and not FACT_FIX_GROWTH:
        raise ValueError("FACT_FIX_SHOWN needs FACT_FIX_GROWTH 1")
    if not FACT_FIX:
        return update_stability(w, idx, item, success, p, cal, study=study, feedback=feedback)
    s1, gs, sf = ((FACT_G_S_STUDY, FACT_G_STAB, FACT_G_STUDY_FRAC) if FACT_FIX_GROWTH
                  else (FACT_S_STUDY, G_STAB, STUDY_FRAC))
    S = w.stab[idx, item].astype(float)
    grow = 1 + gs * np.maximum(S, 1e-6) ** -S_EXP * (np.exp(R_EFF * (1 - p)) - 1)
    if study:
        new = np.where(S > 0, S * (1 + sf * (grow - 1)), s1)
    else:
        if FACT_FIX_SHOWN:  # row 266 part 5: a success on a new fact is a first study then that success
            win = np.where(S > 0, S * grow, s1 * (1 + gs * s1 ** -S_EXP * (np.exp(R_EFF * (1 - p)) - 1)))
        else:
            win = np.where(S > 0, S * grow, S0)
        new = np.where(success, win, S * FAIL_FRAC)
        if feedback:
            Sf = S if FACT_FIX_SHOWN else S * FAIL_FRAC  # part 5: the answer follows the attempt with no halving first
            g0 = 1 + gs * np.maximum(Sf, 1e-6) ** -S_EXP * (np.exp(R_EFF) - 1)
            shown = np.where(Sf > 0, Sf * (1 + sf * (g0 - 1)), s1)
            new = np.where(success, win, np.minimum(shown, win))
        if R401_SD:  # row 401: the same-day rule (a failure keeps the cap computed above)
            new = _r401_sd(w, idx, item, success, cal, S, new)
        if R401_SDF:  # row 401: the same-day rule for a failure
            new = _r401_sdf(w, idx, item, success, cal, S, new, feedback)
    w.stab[idx, item] = new
    w.rev_day[idx, item] = cal
    if WD_CLOCK:  # row 401: the review's time on the clock
        w.wd_rev[idx, item] = _wd_now(w, idx, cal, w.wd_rev[idx, item])
    if R401_SD == 3 and not study:  # row 401: a graded review's day (D0024), after the rule has read it
        w.r401_grev[idx, item] = cal
    if R401_CS and R401_BRANCH:  # row 401 rivals (C2): this event an unaided success, or not
        w.r401_un[idx, item] = False if study else (np.asarray(success, bool) & (not feedback))


def attempt(w: World, idx, d, k_short, e_comp, assist=None, learn=True, log=True, tau=None, support=None,
            help_ok=True, cued=None, fmt=None, sel_hi=None, hints=True):
    """One attempt per learner in idx. support: per-learner code (NONE, HINT, ANSWER_AI, HINT_AI) imposed
    by a treatment; otherwise a learner may ask for a hint (help_ok). cued: whether the item's component is
    announced (default: the component being taught now); fmt forces 'mc' or 'cr'; sel_hi is the highest
    position in the domain a learner may confuse it with (default: taught so far). hints=False: no learner asks for help
    on this call, everything else as usual (fix-queue row 8; HELP_OK_SPLIT makes help_ok=False mean that). Returns
    correctness."""
    if HELP_OK_SPLIT and not help_ok:
        help_ok, hints = True, False
    n = len(idx)
    if assist is None:
        assist = np.zeros(n, bool)
    L = w.limit()
    is_short = k_short >= 0
    item = np.where(is_short, short_item(w, np.maximum(k_short, 0), idx), composite_item(w, np.maximum(e_comp, 0)))
    var = None
    if SPARSE_ITEMS:  # the logged variant (own stream); its base item carries format, memory, lure and noise
        var = np.where(is_short, sparse_variant(w, np.maximum(k_short, 0)), -1)
        item = np.where(is_short, w.var_base[np.maximum(var, 0)], item)
    x407 = {} if R407_NEW else None
    level, n_un, n_auto, route = elements(w, idx, k_short, e_comp, L, alt=x407)
    n_un = n_un + (w.item_ext[item] if EXT_ALL_ROUTES else np.where(route, 0, w.item_ext[item]))
    if x407 is not None:  # row 407: the worked route pays the item's extraneous elements
        x407["un"] = x407["un"] + w.item_ext[item]
    k_c = np.where(is_short, np.maximum(k_short, 0), 0)
    if COMPOSITE_CR:
        mc = (w.item_mc[item] if fmt is None else np.full(n, fmt == "mc")) & is_short
    else:
        mc = w.item_mc[item] if fmt is None else np.full(n, fmt == "mc") & is_short
    notice = np.where(is_short, 1 / (1 + np.exp(-(NOTICE_K * (w.span[idx, k_c] - w.item_dist[item]) + NOTICE_0))), 1.0)
    fam_f = FAM_REC * w.fam[idx, k_c] * (1 - w.lure[item])
    kn = np.where(is_short, known(w.theta[idx, k_c] / L[idx, k_c]), 0.0)
    cal = calendar(w.day)
    lag = item_lag(w, idx, item, cal)  # row 401: off, cal - w.last_seen[idx, item]
    R = retrievability(w.stab[idx, item], item_age(w, idx, item, cal))  # off, cal - w.rev_day[idx, item]
    mem = MEM_FAST * np.exp(-lag / MEM_FAST_DAYS) + MEM_DUR * R
    if WD_SHORT:  # row 401: the short item trace
        mem = mem + item_short(w, idx, item, cal)
    if MNEMONIC and getattr(w, "mn_s", None) is not None:  # the mnemonic's item-locus trace
        mem = mem + mn_term(w, idx, item, cal)
    if tau is None:
        tau = effort(w, idx, d)
    if R188_MOT:  # rows 55/188 follow-up H4-MOT: guidance on what is known lowers effort, on what is not raises it
        tau = tau + R188_MOT_C * assist * (R188_MOT_M - _r188_kbar(w, idx, k_short, e_comp, is_short, L))
    cap = w.capacity()[idx]
    drop = 0.0
    if GAP_DROP:  # first answer on the component today after an earlier day's practice: a transient drop
        lp = w.last_prac[idx, k_c]
        back = is_short & (lp >= 0) & (lp < cal)
        drop = np.where(back, GAP_STEP + GAP_DOSE * np.maximum(0.0, np.log1p(np.maximum(cal - lp, 1)) - np.log1p(1 / 24)),
                        0.0)
        if log:
            w.gap_drop_stats += (is_short.sum(), back.sum(), drop.sum())

    red = None
    if R188_RED:  # row 188 (M1): known steps on an assisted attempt add load
        kstep = np.zeros(n)
        if is_short.any():
            ks = k_short[is_short]
            kstep[is_short] = _r188_known(w.theta[idx[is_short], ks] / L[idx[is_short], ks])
        for e8 in np.unique(e_comp[~is_short]):
            m8 = (~is_short) & (e_comp == e8)
            c8 = list(w.hyper[e8][1])
            k8 = _r188_known(w.theta[np.ix_(idx[m8], c8)] / L[np.ix_(idx[m8], c8)])
            kstep[m8] = k8.max(1) if R188_KNOWN == 2 else (k8.mean(1) if R188_KNOWN == 3 else k8.sum(1))
        red = R188_RED_C * kstep * assist
        if R188_EI:  # rows 55/188 follow-up H2-EI: weighted by how far the attempt fits in working memory
            red = red * np.minimum(1.0, cap / np.maximum(n_un + 0.3 * n_auto, 1e-9)) ** R188_EI_W

    def p_of(un, boost=0.0):
        load = np.where(assist, np.maximum(0, un - ASSIST_STEPS), un) + 0.3 * n_auto
        if red is not None and R188_RED == 1:
            load = load + red
        over = np.maximum(0.0, load - cap)
        if red is not None and R188_RED == 2:
            over = over + red
        eta = (item_eta_v(w, ability(level), item, var) - drop + mem + w.idio[idx, item] + ZETA * tau + v8e4_es(w, idx, d) - GAMMA_R * over
               + ASSIST_ETA * assist + boost + (0.0 if ATT_ETA0_OBS else ATT_ETA0))
        if IL_D2:
            eta = eta + np.where(is_short, d2_eta(w, idx, k_c), 0.0)
        q = notice * respond(logistic_resp(eta), kn)
        return RSP.observed(q, mc, fam_f), over, q

    p0, _, _ = p_of(n_un)
    support = np.full(n, -1) if support is None else np.asarray(support).copy()
    self_help = support == -1
    support[self_help] = NONE
    peer_boost = np.zeros(n)
    ask_to = np.zeros(n, np.int8)  # logged as `ask`: 1 a request to the teacher or the system, 2 to a classmate
    if help_ok and self_help.any():
        g0 = goals(w, idx, d)
        ph = judged(w, idx, d, p0)
        prop = HELP_PROP * np.exp(GOAL_SCALE * GOAL_SCALE_HSG * (HELP_MAP * g0[:, MAP] - HELP_PAV * g0[:, PAV]))
        if not hints:  # row 8: nobody asks (as HELP_PROP 0); the ask and peer draws are still made
            prop = np.zeros_like(prop)
        ask = self_help & (w.rng.random(n) < np.minimum(1, prop / (1 + np.exp(-3 * (0.5 + ASK_DT - ph))))) & (ph < 0.6 + ASK_DT)
        to_peer = ask & is_short & (w.rng.random(n) < PEER_SHARE)
        support[ask & ~to_peer] = HINT
        if to_peer.any():
            alone = w.friends[idx, 0] < 0
            support[to_peer & alone] = HINT  # no friends: ask the teacher
            to_peer &= ~alone
        ask_to[ask] = 1
        ask_to[to_peer] = 2  # draw-free: read only by the log
        if to_peer.any():
            ai, ak = idx[to_peer], k_short[to_peer]
            fr = w.friends[ai]
            has = fr >= 0
            fr0 = np.maximum(fr, 0)
            wgt = np.where(has, np.exp(HELP_SEL * w.theta[fr0, ak[:, None]] / L[fr0, ak[:, None]]), 0.0)
            cum = np.cumsum(wgt, 1)
            pick = (cum < w.rng.random(len(ai))[:, None] * cum[:, -1:]).sum(1)
            best = fr0[np.arange(len(ai)), pick]
            frac_h = w.theta[best, ak] / L[best, ak]
            on_trap = w.item_trap[item[to_peer]]
            ctx_p = w.item_ctx[item[to_peer]]
            passes = on_trap & fires(w, best, ak, item[to_peer], frac_h)  # telling, not answering: FRAG does not apply
            g_best = goals(w, _goal_derange(w)[best] if ABL_GOALS else best, d)  # ABL_GOALS: another learner's goal
            s_ex = EXPLAIN_GOAL_SCALE * GOAL_SCALE_GB
            if ABL_GOALS or (s_ex == 1 and not EXPLAIN_PROB):
                explains = ~passes & (frac_h > auto_at(ROLE_AUTO_BEHAV)) & (g_best[:, MAP] > 0)
            else:  # who explains as a probability among automated friends (row 222)
                explains = _explain_draw(w, best, d, ~passes & (frac_h > auto_at(ROLE_AUTO_BEHAV)), g_best, s_ex)
            if EXPLAIN_LOG:
                _explain_record(w, ~passes & (frac_h > auto_at(ROLE_AUTO_BEHAV)), explains, g_best, d)
            answers = ~passes & ~explains
            cur = mis_get(w, ai[passes], ak[passes], ctx_p[passes])
            mis_set(w, ai[passes], ak[passes], ctx_p[passes], cur + _part(MIS_PASS_HELP, MIS_PASS) * (1 - cur))
            sub = np.flatnonzero(to_peer)
            support[sub[explains]] = HINT_AI   # knowledge supplied; the asker does the work
            support[sub[answers]] = ANSWER_AI  # the friend gives the answer
            np.add.at(w.help_recv, (ai[explains | answers], d), 1)
            np.add.at(w.help_given, (best[explains | answers], d), 1)
            if learn:
                eb, ek = best[explains], ak[explains]
                w.theta[eb, ek] += EXPLAIN_GAIN * G_PRACTICE * ROLE_GAIN_SOCIAL * np.maximum(0, 1 - w.theta[eb, ek] / L[eb, ek])
                if w.day >= SUMMER_AT:
                    w.help_edges.append(np.column_stack([best, ai]))
    hinted = (support == HINT) | (support == HINT_AI)
    p, overload, q_rec = p_of(np.where(hinted, np.maximum(0, n_un - HINT_REMOVES), n_un), HINT_BOOST * hinted)
    p_obs = (p_of(np.where(hinted, np.maximum(0, n_un - HINT_REMOVES), n_un), HINT_BOOST * hinted + ATT_ETA0)[0]
             if ATT_ETA0_OBS else None)  # draw-free
    p_diag = (p_of(np.where(hinted, np.maximum(0, n_un - HINT_REMOVES), n_un),
                   HINT_BOOST * hinted + C4_ETA0 - (0.0 if ATT_ETA0_OBS else ATT_ETA0))[0]
              if C4S_DIAG else None)  # draw-free
    p_pre = p
    guess = ((v8e2_floor_tau(w, idx, d, tau) if V8E2 else tau) < -1.8) & (support != ANSWER_AI)
    if help_ok and d in TAUGHT:
        e_rg = v8e2_expectancy(w, idx, d, p0) if V8E2 else judged(w, idx, d, p0)  # no draws: the draw order is kept
        rapid = self_help & (w.rng.random(n) < 1 / (1 + np.exp(-(RG0 + RG_K * (0.4 - e_rg)))))
        if V8E2 and w.day >= SUMMER_AT:  # k_beta's calibration target: each learner's mean logit expectancy (Penk)
            le = np.log(np.clip(e_rg, 1e-4, 1 - 1e-4) / (1 - np.clip(e_rg, 1e-4, 1 - 1e-4)))
            np.add.at(w.v8e2_le, (idx[self_help], d), le[self_help])
            np.add.at(w.v8e2_le_n, (idx[self_help], d), 1)
        guess = guess | rapid
        if w.day >= SUMMER_AT:
            np.add.at(w.rapid_n, idx[rapid], 1)
            np.add.at(w.rapid_d, (idx[rapid], d), 1)
    p = np.where(guess, RSP.floor(mc) if FIX_GUESS_FLOOR else RSP.CHANCE_MC, p)
    if ANSWER_P_AI >= 0 or ANSWER_P_FRIEND >= 0 or ANSWER_P_PARENT >= 0:  # rows 27, 50: by source
        par = getattr(w, "ans_parent", None)  # school_day's intrusive-parent answers, for this attempt only
        w.ans_parent = None
        p_src = np.where(self_help, _part(ANSWER_P_FRIEND, ANSWER_AI_P), _part(ANSWER_P_AI, ANSWER_AI_P))
        if par is not None:
            p_src = np.where(~self_help & par, _part(ANSWER_P_PARENT, ANSWER_AI_P), p_src)
        p = np.where(support == ANSWER_AI, p_src, p)
    else:
        p = np.where(support == ANSWER_AI, ANSWER_AI_P, p)
    # choosing which component the item calls for (v6a)
    q_now = min(PER_DOMAIN - 1, w.day // DAYS_PER_COMP)
    if cued is None:
        cued = ~is_short | (k_short % PER_DOMAIN == q_now)
    hi = q_now if sel_hi is None else sel_hi
    pos = k_c % PER_DOMAIN
    choose_it = is_short & ~np.asarray(cued) & (support != ANSWER_AI) & ~guess
    has_l, has_r = choose_it & (pos > 0), choose_it & (pos < hi)
    kl = np.maximum(k_c - 1, 0)
    if R231:  # row 231 rival: choosing is the item's own component's choice, learned (diag/row230_il_b5_decomp.py)
        ch_c = 1 / (1 + np.exp(w.r231_choice[idx, k_c] - R231_C0))
        p_l = np.where(has_l, w.sim[kl] * ch_c, 0.0)
        p_r = np.where(has_r, w.sim[k_c] * ch_c, 0.0)
    elif IL_D1:
        p_l = np.where(has_l, w.sim[kl] / (1 + np.exp(w.discrim[idx, kl] - D1_C0)), 0.0)
        p_r = np.where(has_r, w.sim[k_c] / (1 + np.exp(w.discrim[idx, k_c] - D1_C0)), 0.0)
    else:
        p_l = np.where(has_l, w.sim[kl] / (1 + np.exp(w.discrim[idx, kl])), 0.0)
        p_r = np.where(has_r, w.sim[k_c] / (1 + np.exp(w.discrim[idx, k_c])), 0.0)
    confused = w.rng.random(n) < 1 - (1 - p_l) * (1 - p_r)
    p = np.where(confused, RSP.floor(mc), p)
    inc = (R101_DISC_G if R101 else DISC_G) * (1 + DISC_ERR * confused)
    if IL_D1 or IL_D2:  # draw-free: the learner's previous attempt today, then this one becomes it
        prev_k, prev_today = w.il_prev_k[idx], w.il_prev_cal[idx] == cal
        if IL_D1:  # juxtaposition: only a choice that follows a different component today trains discrimination
            inc = D1_G * (1 + DISC_ERR * confused) * (prev_today & (prev_k >= 0) & (prev_k != k_c))
        if IL_D2 and learn:  # a same-kind run builds the component's commonality
            run_ = is_short & prev_today & (prev_k == k_c)
            r0 = w.d2_r[idx[run_], k_c[run_]]
            w.d2_r[idx[run_], k_c[run_]] = r0 + D2_G * (1 - r0)
        if learn:
            w.il_prev_k[idx] = np.where(is_short, k_c, -1)
            w.il_prev_cal[idx] = cal
    if R231:  # learned only from a correct choice, by the known state before the attempt (no gain from a confusion)
        inc = np.where(confused, 0.0, R231_G * kn)
    if learn and not GUESS_NO_RETRIEVAL:  # with the switch the increments wait until gaming etc. are known (below)
        if R231:
            ch_i = has_l | has_r
            np.add.at(w.r231_choice, (idx[ch_i], k_c[ch_i]), inc[ch_i])
        else:
            np.add.at(w.discrim, (idx[has_l], kl[has_l]), inc[has_l])
            np.add.at(w.discrim, (idx[has_r], k_c[has_r]), inc[has_r])
    # a misconception answers a trap instead of the correct schema
    miserr = np.zeros(n, bool)
    fired, frag = np.zeros(n, bool), np.zeros(n, bool)
    u_frag = (w.frag_rng.random(n), w.frag_rng.random(n)) if FRAG else None  # c4e: decision, landing; n each per call
    trap = is_short & w.item_trap[item] & (support != ANSWER_AI) & ~guess
    if trap.any():
        i, k = idx[trap], k_short[trap]
        frac = w.theta[i, k] / L[i, k]
        miserr[trap], frag[trap], fired[trap] = readout(w, i, k, item[trap], frac, None if u_frag is None else u_frag[0][trap])
    u_y = w.rng.random(n)
    p_y = p
    if GAP_DROP_OBS:  # the observed-probability drop on a day return (no draws; p itself is unchanged)
        lpo = w.last_prac[idx, k_c]
        back_o = is_short & (lpo >= 0) & (lpo < cal)
        if back_o.any():
            d_o = np.where(back_o, GAP_OBS_STEP + GAP_OBS_DOSE * np.maximum(
                0.0, np.log1p(np.maximum(cal - lpo, 1)) - np.log1p(1 / 24)), 0.0)
            pc = np.clip(p, 1e-12, 1 - 1e-12)
            p_y = np.where(back_o, 1 / (1 + np.exp(d_o - np.log(pc / (1 - pc)))), p)
            if log:
                w.gap_obs_stats += (is_short.sum(), back_o.sum(), d_o.sum())
        elif log:
            w.gap_obs_stats[0] += is_short.sum()
    y = (u_y < p_y) & ~miserr
    if ATT_ETA0_OBS:  # where p was replaced (guess floor, answers given, confusion) the recorded p is that p
        p_o = np.where(p != p_pre, p, p_obs)
        y_obs = (u_y < p_o) & ~miserr
    if C4S_DIAG:
        y_diag = (u_y < np.where(p != p_pre, p, p_diag)) & ~miserr
    # row 226 (20 Nov 2026): miserr so far is the fragment's readout alone; option elimination (USE_ELIM: `pick`, and
    # FRAG's `land`) sets entries below, never on one the readout set, so miserr & ~mis_read is the elimination share
    # (logged as `miserr_elim`; the misconception count is miserr & ~miserr_elim). A copy: draw-free, read only by the log.
    mis_read = miserr.copy()
    # The elimination draw runs over the base's mask (the readout `fired`, not fired_eff), so the main stream keeps its
    # count under FRAG; a fragmentary attempt in it lands with no elimination, one by a firer from the frag stream.
    pick = is_short & mc & w.item_trap[item] & ~(u_y < p_y) & ~fired & ~guess & bool(USE_ELIM)
    if pick.any():
        fr = np.clip(w.theta[idx[pick], k_c[pick]] / L[idx[pick], k_c[pick]], 0, 1)
        miserr[pick] = w.rng.random(pick.sum()) < RSP.lure_pick(np.where(frag[pick], 0.0, fr))
    land = frag & fired & ~y & mc & bool(USE_ELIM)
    if land.any():
        miserr[land] = u_frag[1][land] < RSP.lure_pick(0.0)
    if MISVAR:  # c4m: the option a misconception error would land on, fixed before learning moves frac: the fragment's
        # own answers (readout's fired & ~frag) on j, elimination and FRAG's landing on the lure (j = 1)
        land_on = np.where(fired & ~frag, mis_which(w, idx, k_c, w.theta[idx, k_c] / L[idx, k_c]), 1)
    # goal-driven behaviours (v5b), only on ordinary practice
    behav = np.zeros(n, np.int8)
    if help_ok and d in TAUGHT:
        g = goals(w, idx, d)
        free = self_help
        frust = 1 - w.yesterday_acc[idx, d]
        start = w.rng.random(n) < 1 / (1 + np.exp(-(GAME_BASE + w.game_disp[idx] + GOAL_SCALE * GOAL_SCALE_HSG * (-GAME_VALUE * value_units(w, idx, d)
                                                       + GAME_FRUST * frust - GAME_PRIOR * prior_z(w, idx, d)
                                                       + GAME_HARD * (1 - p0)))))
        on = (w.gaming[idx, d] > 0) | start
        w.gaming[idx[start], d] = w.rng.geometric(1 / GAME_BURST, size=start.sum())
        w.gaming[idx[on], d] -= 1
        k_c = np.where(is_short, np.maximum(k_short, 0), 0)
        automated = is_short & (w.theta[idx, k_c] / L[idx, k_c] > auto_at(ROLE_AUTO_BEHAV))
        careless = ~on & automated & (w.rng.random(n) < CARELESS * np.exp(GOAL_SCALE * GOAL_SCALE_GB * CARELESS_PAP * g[:, PAP]))
        harvest = ~on & ~careless & (w.rng.random(n) < 1 / (1 + np.exp(-(HARV_BASE + w.harv_disp[idx] + GOAL_SCALE * GOAL_SCALE_GB * (HARV_WA * g[:, WA]
                                                                          + HARV_PAP * g[:, PAP] - HARV_MAP * g[:, MAP])))))
        protest = ~on & ~careless & ~harvest & (w.rng.random(n) < 1 / (1 + np.exp(-(PROT_BASE - PROT_K * bel_logit(w)[idx, d]))))
        on, careless, harvest, protest = on & free, careless & free, harvest & free, protest & free
        behav = np.select([on, careless, harvest, protest], [1, 2, 3, 4], 0).astype(np.int8)
        y = y & (behav == 0)
        if ATT_ETA0_OBS:
            y_obs = y_obs & (behav == 0)
        if C4S_DIAG:
            y_diag = y_diag & (behav == 0)
        guess = guess | on | harvest | protest  # no learning, no memory update from these
        frag = frag & ~(on | harvest | protest)  # not effortful: not fragmentary (c4e)
        if learn:
            own = free & is_short & (behav == 0)
            if own.any():
                attribute(w, idx[own], d, y[own], 1 / (1 + np.exp(-w.beta[idx[own], d])), p[own])  # v7j
    if GUESS_NO_RETRIEVAL:  # W1b review B1/A4: gamed, harvested and protest attempts train no discrimination and
        # carry no misconception error (the trap code above read guess before they joined it); draw-free
        miserr = miserr & ~guess
        if learn and R231:  # row 231: one increment to the item's own component's choice
            dc = (has_l | has_r) & ~guess
            np.add.at(w.r231_choice, (idx[dc], k_c[dc]), inc[dc])
        elif learn:
            dl, dr = has_l & ~guess, has_r & ~guess
            np.add.at(w.discrim, (idx[dl], kl[dl]), inc[dl])
            np.add.at(w.discrim, (idx[dr], k_c[dr]), inc[dr])
    bottom = hinted & ~y & (support == HINT)
    help_code = np.where(bottom, 2, np.where(hinted, 1, 0))
    help_code = np.where(behav == 1, 2, help_code)  # gaming clicks through to the bottom-out answer
    # response time
    k_for_rt = np.where(is_short, np.maximum(k_short, 0), 0)
    speed = 0.5 + 0.5 * np.exp(-w.prac_n[idx, k_for_rt] / RT_SPEED)
    t_alg = RT_BASE + RT_PER_ELEM * (n_un + 0.3 * n_auto) * speed
    t_route = np.where(route, RT_CHUNK, t_alg) if x407 is None else _r407_route_time(t_alg, route, speed, x407)
    rush = 0.6 + 0.4 / (1 + np.exp(-(1.5 + tau)))
    rt = t_route * rush * np.exp(w.rng.normal(scale=RT_SD, size=n)) + RT_HINT * hinted
    rt = np.where(guess, w.rng.uniform(2, 5, size=n), rt)
    rt = np.where(support == ANSWER_AI, w.rng.uniform(5, 15, size=n), rt)
    rt = np.where(behav == 1, w.rng.uniform(2, 6, size=n), rt)
    rt = np.where(behav == 2, 0.6 * rt, rt)
    rt = np.where(behav == 3, w.rng.uniform(2, 4, size=n), rt)
    if learn:
        gen = np.select([support == ANSWER_AI, hinted & ~bottom, bottom], [0.0, HINT_GEN, 0.0], 1.0)
        via_recall = y & (~mc | (w.rng.random(n) < q_rec / np.maximum(q_rec + (1 - q_rec) * fam_f, 1e-9)))
        effort_bonus = (1 + RE_C * (1 - p)) / (1 + RE_C / 2)
        if KT_FAIL_CREDIT < 0 and REC_LEARN < 0:
            not_recalled = FAIL_LEARN
        else:  # rows 50, 134: a failure and a recognition-only success apart
            not_recalled = np.where(y, _part(REC_LEARN, FAIL_LEARN), _part(KT_FAIL_CREDIT, FAIL_LEARN))
        retrieved = np.where(is_short, np.where(via_recall, effort_bonus, not_recalled), 1.0)
        if R55_WE >= 2:  # row 55: a worked example is studied: the gain of seeing the answer, no retrieval bonus
            retrieved = np.where(is_short & assist, _part(RESTUDY_LEARN, FAIL_LEARN), retrieved)
        gain = (G_PRACTICE * rate(w, idx) * (1 / (1 + np.exp(-(1.5 + tau)))) * np.exp(-GAMMA_L * overload)
                * ~guess * gen * retrieved)
        # A copied answer is not a retrieval (COPY_NO_RETRIEVAL). prac_n counts retrievals, not time on task: it
        # speeds response times as executing the steps does, and the time spent copying is in rt.
        retr = ~((support == ANSWER_AI) & bool(COPY_NO_RETRIEVAL)) & ~(guess & bool(GUESS_NO_RETRIEVAL))
        if is_short.any():
            i, k = idx[is_short], k_short[is_short]
            if _r188_no_halving():  # rows 188, 406: the load (or H3's gain cost, H4's effort) replaces the halving
                g = gain[is_short]
                if R188_GAIN:
                    g = g * np.where(assist[is_short], np.maximum(
                        0.0, 1 - R188_RHO * np.clip(w.theta[i, k] / L[i, k], 0.0, 1.0)), 1.0)
            elif R55_WE:  # row 55: halved only where automated (redundant study), as the composite branch does
                g = gain[is_short] * np.where(assist[is_short], R55_GAIN, 1.0) * np.where(
                    assist[is_short] & (w.theta[i, k] / L[i, k] > auto_at(ROLE_AUTO_LOAD)), 0.5, 1.0)
            else:
                g = gain[is_short] * np.where(assist[is_short], 0.5, 1.0)
            if SLOPE_HET:
                g = g * w.slope_mult[i, k]
            g9_dg = g * np.maximum(0, 1 - w.theta[i, k] / L[i, k])
            w.theta[i, k] += g9_dg
            r = retr[is_short]
            ir, kr, yr = i[r], k[r], y[is_short][r]
            if R55_WE >= 2:  # row 55: a studied worked example earns no spacing credit
                sp_ = ~assist[is_short][r]
                space(w, ir[sp_], kr[sp_], cal, yr[sp_], g[r][sp_])
            else:
                space(w, ir, kr, cal, yr, g[r])
            if R30_RET_HALF > 0 or (R30_LAB_DAYS > 0 and getattr(w, "r30_lab", None) is not None):
                rec = via_recall[is_short][r]
                ia, ka = ir[rec], kr[rec]
                if R30_RET_HALF > 0:
                    pr = p[is_short][r][rec]
                    w.half[ia, ka] = np.minimum(HALF_MAX, w.half[ia, ka] * (1 + R30_RET_HALF * (1 - pr)))
                if R30_LAB_DAYS > 0 and getattr(w, "r30_lab", None) is not None:
                    w.r30_lab[ia, ka] = 0.0
            w.day_tried[ir, kr] = True
            w.day_succ[ir[yr], kr[yr]] = True
            w.last_prac[ir, kr] = cal
            w.prac_n[ir, kr] += 1
            if G9:  # the level: retrieval events (not guessed, gamed or copied), then this attempt's gains
                ev = r & ~guess[is_short]
                g9_kind = via_recall[is_short][ev].astype(int)
                if R55_WE >= 2:  # row 55: a studied worked example is a study event (kind 3)
                    g9_kind = np.where(assist[is_short][ev], 3, g9_kind)
                _g9_event(w, i[ev], k[ev], g9_kind, p[is_short][ev], cal)
                _g9_add(w, i, k, g9_dg)
                _g9_tick(w, i, cal)
            w.fam[i, k] += FAM_G * (1 - w.fam[i, k])  # seeing the answer still builds familiarity
            w.fam_peak[i, k] = np.maximum(w.fam_peak[i, k], w.fam[i, k])
            if R56_POT:  # row 56: a failed, unassisted retrieval attempt marks the component for today
                f_ = r & ~y[is_short] & ~guess[is_short] & ~assist[is_short]
                _r56_mark(w, i[f_], k[f_], cal)
            far = y[is_short] & r & (w.item_dist[item[is_short]] > 0)
            w.span[i[far], k[far]] += SPAN_G * w.item_dist[item[is_short]][far] * (1 - w.span[i[far], k[far]])
            fix = miserr[is_short]
            if ELIM_NO_CORRECT:  # row 250: elimination errors are not the fragment's; they correct nothing
                fix = fix & mis_read[is_short]
            if fix.any():
                conf_fix = judged(w, i[fix], d, p0[is_short][fix])
                correct_error(w, i[fix], k[fix], item[is_short][fix], conf_fix, L)
        for e in np.unique(e_comp[~is_short]):
            m = (~is_short) & (e_comp == e)
            comps = list(w.hyper[e][1])
            i = idx[m]
            th, Lm = w.theta[np.ix_(i, comps)], L[np.ix_(i, comps)]
            automated = th / Lm > auto_at(ROLE_AUTO_LOAD)
            mult = np.where(assist[m][:, None] & automated & (not _r188_no_halving()), 0.5, 1.0)  # rows 188, 406
            if R188_GAIN:  # rows 55/188 H3: graded gain cost per component on an assisted attempt
                mult = mult * np.where(assist[m][:, None], np.maximum(0.0, 1 - R188_RHO * np.clip(th / Lm, 0.0, 1.0)), 1.0)
            if SLOPE_HET:
                mult = mult * w.slope_mult[np.ix_(i, comps)]
            w.theta[np.ix_(i, comps)] = th + 0.7 * gain[m][:, None] * mult * np.maximum(0, 1 - th / Lm)
            if G9:
                ev = retr[m] & ~guess[m]
                for c_, kc in enumerate(comps):
                    g9_kind = y[m][ev].astype(int)
                    if R55_WE >= 2:  # row 55: a studied worked example is a study event (kind 3)
                        g9_kind = np.where(assist[m][ev], 3, g9_kind)
                    _g9_event(w, i[ev], np.full(ev.sum(), kc), g9_kind, p[m][ev], cal)
                    _g9_add(w, i, np.full(len(i), kc), w.theta[i, kc] - th[:, c_])
                _g9_tick(w, i, cal)
            w.together[i, e] += 1
            ir = i[retr[m]]
            sp_m = retr[m] & ~(assist[m] & (R55_WE >= 2))  # row 55: a studied worked example earns no spacing credit
            for c_ in comps:
                space(w, i[sp_m], np.full(int(sp_m.sum()), c_), cal, y[m][sp_m], gain[m][sp_m])
            w.last_prac[np.ix_(ir, comps)] = cal
            w.prac_n[np.ix_(ir, comps)] += 1
            # discovery of the chunked route, and its takeover once discovered
            found = w.disc[i, e]
            ready = readiness(w, i, e, L)
            hazard = DISC_H0 / (1 + np.exp(-DISC_K * (ready - 1))) * (1 + IMPASSE * w.last_fail[i, e])
            new = ~found & (w.rng.random(len(i)) < hazard)
            w.disc[i[new], e] = True
            w.disc_n[i[new], e] = w.together[i[new], e]
            w.pK[i[new], e] = PK0
            w.prof[i[new], e] = PROF0
            old = found & route[m] if CHUNK_1104 else found
            pk = w.pK[i[old], e]
            w.pK[i[old], e] = pk + TAKEOVER * pk * (1 - pk)
            used = route[m]
            w.prof[i[used], e] += PROF_RATE * (1 - w.prof[i[used], e])
            w.last_fail[i, e] = ~y[m]
        stamp_seen(w, idx, item, cal)
        keep = ~guess & retr
        if R55_WE >= 2:  # row 55: a studied worked example updates item memory as a study
            st_ = keep & assist
            keep = keep & ~assist
            update_stability(w, idx[st_], item[st_], None, np.zeros(int(st_.sum())), cal, study=True)
        update_stability(w, idx[keep], item[keep], y[keep], p[keep], cal, feedback=bool(R18_FB))
    if ATT_ETA0_OBS:
        y_obs = y_obs & ~miserr
        w.att_y_obs = y_obs
    if C4S_DIAG:
        y_diag = y_diag & ~miserr
    if log:
        logged, it_dt = item, np.int16
        if SPARSE_ITEMS:  # variant ids, then composites shifted after them (logged_items)
            logged, it_dt = np.where(is_short, var, item + K * (SPARSE_V - ITEMS_PER_COMP)), np.int32
        for key, val, dt in (("learner", idx, np.int16), ("day", np.full(n, w.day), np.int16), ("item", logged, it_dt),
                             ("comp", k_short, np.int8), ("hyper", e_comp, np.int8), ("domain", np.full(n, d), np.int8),
                             ("correct", y_obs if ATT_ETA0_OBS else y, np.bool_), ("assist", assist, np.bool_), ("rt", rt, np.float32),
                             ("help", help_code, np.int8), ("route", route, np.bool_), ("miserr", miserr, np.bool_),
                             ("miserr_elim", miserr & ~mis_read, np.bool_), ("behav", behav, np.int8), ("guess", guess, np.bool_),
                             ("ask", ask_to, np.int8)):
            w.log[key].append(np.asarray(val).astype(dt))
        if C4S_DIAG:
            w.log.setdefault("correct_diag", []).append(np.asarray(y_diag, dtype=np.bool_))
        if WD_CLOCK:  # row 401: the attempt's start on the clock
            w.log["sec"].append(np.asarray(w.wd_t[idx], dtype=np.float64).copy())
        if "frag" in w.log:  # c4e: FRAG worlds only
            w.log["frag"].append(frag.copy())
        if "sit" in w.log:  # realism fix 1: SIT_SCHED worlds only; the sitting of the day (2 outside school_day's)
            w.log["sit"].append(w.sit_now[idx].copy())
        if "opt" in w.log:  # c4m: MISVAR worlds only; 0 for every answer but a misconception error on a trap MC item
            w.log["opt"].append(np.where(miserr & is_short & mc & w.item_trap[item], land_on, 0).astype(np.int8))
        if "quit" in w.log:  # QUIT_LOG worlds only; school_day's sitting loop sets a quit on this chunk
            w.log["quit"].append(np.zeros(n, np.bool_))
    if WD_CLOCK:  # row 401: the attempt took rt (drawn above: no new draw), then WD_GAP_S to the next
        w.wd_t[idx] = np.minimum(w.wd_t[idx] + rt + WD_GAP_S, WD_DAY_MAX)
    w.week_correct[idx, d] += y
    w.week_n[idx, d] += 1
    if MNEMONIC and learn and getattr(w, "mn_s", None) is not None:  # a link retrieved with success is practised
        hit = np.asarray(y, bool) & (w.mn_s[idx, item] > 0)
        w.mn_t[idx[hit], item[hit]] = cal
    return y


def choose(w: World, idx, d, newest_share=None, composite_share=None):
    """Practice items for learners idx in domain d; shares default to CHOOSE_NEWEST, CHOOSE_COMPOSITE (row 113)."""
    newest_share = CHOOSE_NEWEST if newest_share is None else newest_share
    composite_share = CHOOSE_COMPOSITE if composite_share is None else composite_share
    q_cur = min(PER_DOMAIN - 1, w.day // DAYS_PER_COMP)
    n = len(idx)
    newest = w.rng.random(n) < newest_share
    q = np.where(newest, q_cur, w.rng.integers(0, q_cur + 1, size=n))
    k_short = comp(d, 0) + q
    avail = [e for e, (dd, comps) in enumerate(w.hyper) if dd == d and max(comps) < comp(d, q_cur) + (not COMP_READY)]
    e_comp = np.full(n, -1)
    if avail:
        use = w.rng.random(n) < composite_share
        e_comp[use] = w.rng.choice(avail, size=use.sum())
        k_short[use] = -1
    return k_short, e_comp


def skip_form_terms(w: World, d: int, g):
    """Row 412's rival forms of skipping's causes (SKIP_FORM 1, 2), added to the goal-only logit; draw-free."""
    z = lambda x: (x - x.mean()) / (x.std() + 1e-9)
    if SKIP_FORM == 1:
        return SKIP_K * (-z(w.state) - z(w.value[:, d]) - z(w.pi)) / np.sqrt(3)
    if SKIP_FORM == 2:
        p = w.yesterday_acc[:, d]
        s = GOAL_SCALE * GOAL_SCALE_GB * SKIP_PAV
        return s * (2 * (g[:, PAV] * (1 - p) - g[:, PAP] * p) - g[:, PAV]) + SKIP_K * (-z(w.value[:, d]) - z(w.state)) / np.sqrt(2)
    raise ValueError(f"SKIP_FORM {SKIP_FORM} is not a form (0, 1, 2)")


def school_day(w: World, extra=None):
    """One school day of the taught curriculum. extra: optional callback(w) for branch treatments."""
    n = N_LEARNERS
    if CARRY_KAPPA:  # D0036: the slow record of learning conditions
        w.cond_hist += (w.cond - w.cond_hist) / CARRY_TAU
    away = None
    if ABSENT_DAYS:  # D0037: the present learners' missed lessons first, grouped by components
        away = absent_today(w)
        due = {}
        for i in np.flatnonzero(~away):
            for ks in w.makeup[i]:
                due.setdefault(ks, []).append(i)
            w.makeup[i] = []
        for ks, idx in due.items():
            lessons(w, np.array(idx), list(ks))
    if WD_CLOCK:  # row 401: the school day starts
        w.wd_t[:] = WD_DAY_START
    if RESP_PERSIST:
        drift_resp(w)
    if TWO_STORE:
        day_start(w, calendar(w.day))
    else:
        decay_to(w, calendar(w.day))
    lessons(w)
    acc_today = np.zeros((n, N_DOMAINS))
    n_today = np.zeros((n, N_DOMAINS))
    if SIT_SCHED:  # realism fix 1: today's sittings (own stream, a fixed number of draws a day)
        log_at = len(w.log["learner"])
        u_s = w.sit_rng.random((3, n))
        f_s = np.exp(SIT_LEN_WSD * w.sit_rng.standard_normal((2, n)))
        sits = u_s[0] < w.sit_p
        two = sits & (u_s[1] < SIT_P2)
        dom = np.asarray(TAUGHT)[np.minimum((u_s[2] * len(TAUGHT)).astype(np.int64), len(TAUGHT) - 1)]
    for d in TAUGHT:
        base = 2 + 2 * (w.yesterday_acc[:, d] < 0.55)
        g = goals(w, np.arange(n), d)
        skip_logit = (SKIP_BASE + GOAL_SCALE * GOAL_SCALE_GB * (SKIP_WA * g[:, WA] + SKIP_PAV * g[:, PAV] - SKIP_MAP * g[:, MAP])
                      - BEL_SKIP * (belonging(w)[:, d] - 0.5))
        if V8E2:
            skip_logit = skip_logit - V8E2_SKIP * w.value[:, d] / w.value[:, d].std()
        if SKIP_FORM:
            skip_logit = skip_logit + skip_form_terms(w, d, g)
        p_skip = 1 / (1 + np.exp(-skip_logit))
        skip = w.rng.binomial(base, p_skip)
        if away is not None:  # D0037: drawn, then every assigned item skipped and not counted
            skip = np.where(away, base, skip)
            w.assigned[:, d] += np.where(away, 0, base)
            w.skipped[:, d] += np.where(away, 0, skip)
        else:
            w.assigned[:, d] += base
            w.skipped[:, d] += skip
        opt_logit = GOAL_SCALE * GOAL_SCALE_GB * (0.4 * g[:, MAP] - 0.4 * g[:, WA])
        if V8E2:
            opt_logit = opt_logit + (V8E5_OV * w.value[:, d] / w.value[:, d].std()
                                     + V8E5_OS * w.beta[:, d] / w.beta[:, d].std() if V8E5
                                     else V8E2_OPT * w.value[:, d] / w.value[:, d].std())
        if V8E5 and V8E5_CPI >= 0:
            opt_rate = V8E5_R0 * np.exp(V8E5_CPI * w.pi - V8E5_CPI ** 2 / 2 + opt_logit)
        else:
            opt_rate = np.maximum(0.0, 0.6 * w.pi + 0.3) * np.exp(opt_logit)
        if w.board:
            on_board = board_chance(w)
            opt_rate = opt_rate * np.exp(-VIS_COST * w.hide[w.cls] * on_board + VIS_PAP * GOAL_SCALE * GOAL_SCALE_VIS * g[:, PAP] * (1 - on_board))
        optional = w.rng.poisson(opt_rate)
        if away is not None:  # D0037
            optional = np.where(away, 0, optional)
        if w.day >= SUMMER_AT:
            w.opt_n[:, d] += optional
            if d == MATHS and w.day < SCHOOL_DAYS:  # branches can run past the year; record the main year only
                w.opt_wk[:, (w.day - SUMMER_AT) // 5] += optional
        count = base - skip + optional
        tau = effort(w, np.arange(n), d)
        own = base - skip
        if SIT_SCHED:  # realism fix 1: the domain's rows today are its sittings' rows, scaled by the world's own count
            c0 = count
            m = c0 / max(float(c0.mean()), 1e-12)
            here, part = (sits, 1.0 / len(TAUGHT)) if SIT_DOMS > 1 else (sits & (dom == d), 1.0)
            n0 = np.where(here, np.minimum(np.rint(part * w.sit_lam * m * f_s[0]), SIT_LEN_MAX), 0).astype(np.int64)
            n1 = np.where(here & two, np.minimum(np.rint(part * w.sit_lam * m * f_s[1]), SIT_LEN_MAX), 0).astype(np.int64)
            count = n0 + n1
            own = np.rint(count * own / np.maximum(c0, 1)).astype(np.int64)
            if w.day >= SUMMER_AT:  # optional practice recorded as the optional slots actually scheduled (code check)
                w.opt_n[:, d] += (count - own) - optional
                if d == MATHS and w.day < SCHOOL_DAYS:
                    w.opt_wk[:, (w.day - SUMMER_AT) // 5] += (count - own) - optional
        stopped = np.zeros(n, bool)
        for slot in range(int(count.max())):
            idx = np.flatnonzero((count > slot) & ~stopped)
            k_short, e_comp = choose(w, idx, d)
            if SIT_MASS:
                fresh = (slot == n0[idx]) | (slot == 0) if SIT_SCHED else np.full(len(idx), slot == 0)
                k_short, e_comp = sit_mass(w, idx, fresh, k_short, e_comp)
            homework = (slot >= own[idx]) & (w.parent[idx] > 0) & (w.rng.random(len(idx)) < PARENT_HELP)
            sup = np.where(homework, np.where(w.parent[idx] == 2, ANSWER_AI, HINT_AI), -1)
            if ANSWER_P_AI >= 0 or ANSWER_P_FRIEND >= 0 or ANSWER_P_PARENT >= 0:  # rows 27, 50: the parent's answers
                w.ans_parent = homework & (w.parent[idx] == 2)
            w.par_sup[idx[homework & (w.parent[idx] == 1)]] += 1
            w.par_int[idx[homework & (w.parent[idx] == 2)]] += 1
            if SIT_SCHED:
                second = slot >= n0[idx]
                w.sit_now[idx] = second
                tau_s = tau[idx] - STAMINA / 10.0 * (slot - np.where(second, n0[idx], 0))
            else:
                tau_s = tau[idx] - 0.05 * slot
            q_at = len(w.log["quit"]) if "quit" in w.log else -1
            y = attempt(w, idx, d, k_short, e_comp, tau=tau_s, support=sup)
            np.add.at(w.opt_correct, idx[(slot >= own[idx]) & y], 1)
            failed = idx[~y]
            quits = w.rng.random(len(failed)) < (quit_chance(w, failed, d, slot=slot) if QUIT_CURVE
                                                 else quit_chance(w, failed, d))
            stopped[failed[quits]] = True
            if q_at >= 0 and len(w.log["quit"]) == q_at + 1:  # QUIT_LOG: a quit with planned slots left (no draw)
                w.log["quit"][q_at][np.flatnonzero(~y)[quits & (count[failed] > slot + 1)]] = True
            acc_today[idx, d] += y
            n_today[idx, d] += 1
        if SIT_SCHED:
            w.sit_now[:] = 2
        w.quit_days[:, d] += stopped
        if d == MATHS and SUMMER_AT <= w.day < SCHOOL_DAYS:
            w.quit_day[:, w.day - SUMMER_AT], w.prac_day[:, w.day - SUMMER_AT] = stopped, count > 0
        w.prac_days[:, d] += count > 0
        if WD_CLOCK:  # row 401: on to the next domain
            w.wd_t = np.minimum(w.wd_t + WD_DOMAIN_GAP_S, WD_DAY_MAX)
    if SIT_SCHED:  # memory only: today's many one-slot log chunks joined into one per key (logs() reads the same rows)
        for key in w.log:
            if len(w.log[key]) - log_at > 1:
                w.log[key][log_at:] = [np.concatenate(w.log[key][log_at:])]
    with np.errstate(invalid="ignore", divide="ignore"):
        w.yesterday_acc = np.where(n_today > 0, acc_today / np.maximum(n_today, 1), w.yesterday_acc)
    if extra is not None:
        extra(w)
    if HELP_DAY:  # helplessness lasts its school day (off: the release's day-level decay)
        w.helpless[:] = 0.0
    else:
        w.helpless *= HELP_DECAY
    if "C" in RIVAL:
        phi_d = 0.5 ** (1 / DRIFT_HALF)
        w.drift = phi_d * w.drift + np.sqrt(1 - phi_d ** 2) * w.rng.normal(scale=DRIFT_SD, size=n)
    phi = 0.5 ** (1 / (STATE_HL_SHORT or EFF_HALF))
    w.state = phi * w.state + np.sqrt(1 - phi ** 2) * w.rng.normal(scale=state_sd(), size=n)
    L = w.limit()
    w.theta += R_INTRINSIC * w.theta * np.maximum(0, 1 - w.theta / L)
    w.peak = np.maximum(w.peak, w.theta)
    new = (w.pK >= 0.5) & ~w.chunked
    w.chunked |= new
    w.chunk_day[new] = w.day
    if w.day % 5 == 4:
        weekly_beliefs(w)
        weekly_teaching(w, L)
        weekly_task(w)
        phi_e = 0.5 ** (1 / ENGAGE_HALF_LIFE)
        w.engage = phi_e * w.engage + np.sqrt(1 - phi_e ** 2) * w.rng.normal(scale=ENGAGE_SD * ENG_EPISODE, size=n)
    if TWO_STORE:
        day_end(w, calendar(w.day))
    w.day += 1
    if EXT_TRANSIENT:  # outstanding EXT_VAL hits decay; value gets back what they lose
        back = (1 - EXT_RETAIN) * w.ext_out
        w.value += back
        w.ext_out -= back


def end_of_day(w: World):
    """End school day w.day for a reading taken after it, without moving the clock: school_day's deterministic
    end-of-day updates, in its order (helplessness, the forgetting floor peak, the chunk flags, TWO_STORE's day_end).

    A delayed check branches the world on a day that no school_day has ended (evaluate.run_arm after its last session,
    patterns.il_interleaving after its practice) and then jumps with decay_to. Without this the gain made that day never
    enters peak, so decay_to forgets it toward an older, lower floor. Left out, as in a jump: the draws (the daily
    state, RIVAL C's drift, the weekly engagement), R_INTRINSIC's growth and the weekly updates, which a day with no
    lessons would not owe the reading and whose draws would desynchronise branches. Draws no random number."""
    if HELP_DAY:
        w.helpless[:] = 0.0
    else:
        w.helpless *= HELP_DECAY
    w.peak = np.maximum(w.peak, w.theta)
    new = (w.pK >= 0.5) & ~w.chunked
    w.chunked |= new
    w.chunk_day[new] = w.day
    if TWO_STORE:
        day_end(w, calendar(w.day))


def weekly_teaching(w: World, L):
    """A teacher who knows a taught component's misconception teaches against it once a week."""
    q_cur = min(PER_DOMAIN - 1, w.day // DAYS_PER_COMP)
    for k in w.mis_comps:
        if k % PER_DOMAIN > q_cur:
            continue
        who = np.flatnonzero(w.teacher_knows[w.cls, k])
        frac = w.theta[who, k] / L[who, k]
        for c in (0, 1):  # refutation addresses the intuition in both framings
            pk = w.prim_peak[who, w.prim_of[k], c]
            mis_set(w, who, k, c, np.maximum(MIS_FLOOR * pk, mis_get(w, who, k, c) * (1 - REFUTE * REFUTE_TEACH * frac)), spill=0.0)
            w.sc[who, k, c] += SC_REF * (SC_MAX - w.sc[who, k, c])


def new_sitting(w: World):
    """Starts a probe sitting (PSTATE): once per harness call, again after feedback within one (HC1). Branches made
    after it copy the token, so counterfactual branches read on one day share U."""
    w.sitting += 1


def probe_u(w: World, idx, k):
    """Right/wrong uniform of probe answers to an item of component k. The main stream's draw is always made, so w.rng
    stays aligned; with PSTATE it is discarded for U[i, k]: indexed by learner id (a subset of learners reads the same
    U), from a stream keyed by seed, day, sitting and component."""
    u = w.rng.random(len(idx))
    if not PSTATE:
        return u
    return np.random.default_rng([int(w.seed), 4343, int(w.day), int(w.sitting), int(k)]).random(N_LEARNERS)[idx]


def answer_short(w: World, idx, d, item, inst=None, var=None):
    """Answers to one given short item, without learning: (correct, judged chance of success). inst (an
    RSP.Instrument) sets the format and options; None: the item's drawn format. var (SPARSE_ITEMS): the variant id
    per learner, whose difficulty replaces the base item's; None: the item's own."""
    k = item // ITEMS_PER_COMP
    L = w.limit()
    tau = effort(w, idx, d)
    eta = item_eta_v(w, ability(w.theta[idx, k]), item, var) + w.idio[idx, item] + ZETA * tau + v8e4_es(w, idx, d)
    q = respond(logistic_resp(eta), known(w.theta[idx, k] / L[idx, k]))
    mc, opt = (w.item_mc[item], {}) if inst is None else (inst.mc, dict(options=inst.options, keyed=inst.keyed))
    if RESP_RECOG_SHORT:  # recognition as in practice and tests (response model, step 2)
        p = RSP.observed(q, mc, FAM_REC, w.fam[idx, k], 1 - w.lure[item], **opt)
    else:
        p = RSP.observed(q, mc, **opt)
    y = probe_u(w, idx, k) < p
    y = y & ~intuitive_fires(w, idx, item, L)
    return y, judged(w, idx, d, p)


def intuitive_fires(w: World, idx, item, L=None, with_frag=False):
    """Whether the intuitive fragment answers a trap item instead of the schema (False on other items); with_frag:
    (that, fragmentary). With FRAG on, n decision uniforms are drawn on every call, trap item or not, so the frag
    stream stays aligned across FRAG_H arms."""
    n = len(idx)
    u = w.frag_rng.random(n) if FRAG else None
    if not w.item_trap[item]:
        out = np.zeros(n, bool), np.zeros(n, bool)
    else:
        L = w.limit() if L is None else L
        k = item // ITEMS_PER_COMP
        out = readout(w, idx, np.full(n, k), np.full(n, item), w.theta[idx, k] / L[idx, k], u)[:2]
    return out if with_frag else out[0]


def answer_kind(w: World, idx, d, item, inst=None, with_option=False):
    """Answer type to one short item, without learning: (kind, p), kind 0 right, 1 the intuitive answer, 2 other
    wrong; p the chance of a right answer it was drawn from. inst (an RSP.Instrument) sets the format, options and
    lure options; None: the item's drawn format, four options, one lure. with_option: (kind, p, j), j the misconception
    (option) of a kind-1 answer, 0 otherwise: mis_which for the fragment's own answers under MISVAR, 1 for an
    elimination onto the lure and at MISVAR 0. Draws nothing more."""
    k = item // ITEMS_PER_COMP
    L = w.limit()
    eta = item_eta(w, ability(w.theta[idx, k]), item) + w.idio[idx, item] + ZETA * effort(w, idx, d) + v8e4_es(w, idx, d)
    q = respond(logistic_resp(eta), known(w.theta[idx, k] / L[idx, k]))
    mc, opt = (w.item_mc[item], {}) if inst is None else (inst.mc, dict(options=inst.options, keyed=inst.keyed))
    if RESP_RECOG_KIND:  # recognition and guessing as in every other answer (response model, step 3)
        q = RSP.observed(q, mc, FAM_REC, w.fam[idx, k], 1 - w.lure[item], **opt)
    right = probe_u(w, idx, k) < q
    fired, frag = intuitive_fires(w, idx, item, L, with_frag=True)
    own = fired.copy()  # c4m: the fragment's own answers, before elimination joins them
    if w.item_trap[item] and mc and USE_ELIM:  # a fragmentary wrong answer lands with no elimination (c4e)
        lures = {} if inst is None else dict(opt, lures=inst.lures)
        fr = np.where(frag, 0.0, np.clip(w.theta[idx, k] / L[idx, k], 0, 1))
        fired |= ~right & (w.rng.random(len(idx)) < RSP.lure_pick(fr, **lures))
    kind = np.where(fired, 1, np.where(right, 0, 2))
    if not with_option:
        return kind, q
    j = mis_which(w, idx, np.full(len(idx), k), w.theta[idx, k] / L[idx, k]) if MISVAR else 1
    return kind, q, np.where(kind == 1, np.where(own, j, 1), 0)


def reason(w: World, idx, item, y):
    """Strength of the reason a learner can give for their answer to a short item (v5c2)."""
    k = item // ITEMS_PER_COMP
    frac = w.theta[idx, k] / w.limit()[idx, k]
    wrong = MIS_ARG * mis_get(w, idx, k, w.item_ctx[item]) if w.item_trap[item] else 0.0
    return np.where(y, frac, wrong)


def revise(w: World, idx, item, y, c, other_y, other_c):
    """Each learner in idx meets a bare answer (other_y, held with confidence other_c, no reason given)
    to the same short item and keeps or takes it. Learning follows the change. Returns the revised answers."""
    k = item // ITEMS_PER_COMP
    differ = y != other_y
    own = w.theta[idx, k] / w.limit()[idx, k]
    pull = SWITCH_K * (other_c - c) - ARG * own * reason(w, idx, item, y)
    take = differ & (w.rng.random(len(idx)) < 1 / (1 + np.exp(-pull)))
    new = np.where(take, other_y, y)
    _discussion_learning(w, idx, k, item, y, new)
    return new


def discuss_pairs(w: World, a, b, item, y, c):
    """Discussion of one short item in pairs (a[j], b[j]), given every learner's first answer y and
    judged confidence c (indexed by learner). Returns the answers after discussion, for a and b."""
    k = item // ITEMS_PER_COMP
    ya, yb = y[a], y[b]
    follow = 0.5 * (w.theta[a, k] / w.limit()[a, k] + w.theta[b, k] / w.limit()[b, k])  # the pair settles on one answer
    pull = SWITCH_K * (c[b] - c[a]) + ARG * follow * (reason(w, b, item, yb) - reason(w, a, item, ya))
    a_takes = w.rng.random(len(a)) < 1 / (1 + np.exp(-pull))
    na = np.where(ya != yb, np.where(a_takes, yb, ya), ya)
    nb = np.where(ya != yb, np.where(a_takes, yb, ya), yb)
    L = w.limit()
    both_wrong = ~ya & ~yb
    share = 0.5 * (w.theta[a, k] / L[a, k] + w.theta[b, k] / L[b, k])
    together = both_wrong & (w.rng.random(len(a)) < CO_CONSTRUCT * share)
    na, nb = na | together, nb | together
    _discussion_learning(w, a, k, item, ya, na)
    _discussion_learning(w, b, k, item, yb, nb)
    return na, nb


def _discussion_learning(w: World, idx, k, item, before, after):
    L = w.limit()
    up, down = idx[~before & after], idx[before & ~after]
    frac = w.theta[up, k] / L[up, k]
    w.theta[up, k] += G_PRACTICE * ROLE_GAIN_SOCIAL * np.maximum(0, 1 - frac)
    c = w.item_ctx[item]
    mis_set(w, up, k, c, mis_get(w, up, k, c) * (1 - REFUTE * REFUTE_DISC * frac))
    if w.item_trap[item]:
        cur = mis_get(w, down, k, c)
        mis_set(w, down, k, c, cur + _part(MIS_PASS_DISC, MIS_PASS) * (1 - cur))


def weekly_task(w: World):
    """One whole task a week, cycling through the task classes: only this raises task-class knowledge."""
    r = (w.day // 5) % N_TASK_CLASSES
    w.psi[:, r] += G_TASK * rate(w)


def weekly_beliefs(w: World):
    have = w.week_n > 0
    acc = np.where(have, w.week_correct / np.maximum(w.week_n, 1), np.nan)
    z = np.full_like(acc, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            for c in np.unique(w.cls):
                m = w.cls == c
                a = acc[m]
                mu, sd = np.nanmean(a, 0), np.nanstd(a, 0) + 1e-6
                z[m] = (a - mu) / sd
    sc_on = SC_V7W or V8E2  # v8e2 runs SC_V7W's code path with its own constants
    lam, a_far, c_near, sigma, scale, tau_r = ((V8E2_LAM, V8E2_A, V8E2_C, v8e2_sigma(w), V8E2_S, V8E2_TAU) if V8E2 else
                                               (SC_LAMBDA, SC_A, SC_C, SC_SIGMA, SC_SCALE, SC_RESID_TAU))
    if sc_on and tau_r > 0:
        rho_r = np.exp(-1.0 / tau_r)
        g_sc = w.sc_rng
        w.sc_g = rho_r * w.sc_g + np.sqrt(1 - rho_r ** 2) * g_sc.standard_normal(w.sc_g.shape)
        w.sc_u = rho_r * w.sc_u + np.sqrt(1 - rho_r ** 2) * g_sc.standard_normal(w.sc_u.shape)
        w.sc_b = rho_r * w.sc_b + np.sqrt(1 - rho_r ** 2) * g_sc.standard_normal(w.sc_b.shape)
        w.sc_resid = sc_residual(w)
    zs = z  # standing for self-concept; goals, belonging and the rest below keep the class-relative z
    if sc_on:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            zc = (acc - np.nanmean(acc, 0)) / (np.nanstd(acc, 0) + 1e-6)
        zs = lam * z + (1 - lam) * zc
        k_far, k_near = a_far * RHO_SELF, c_near * RHO_SELF
    else:
        k_far, k_near = KAPPA_SELF, KAPPA_NEAR
    for d in TAUGHT:
        near = family()[d]
        far = [o for o in TAUGHT if o not in (d, near)]
        ok = have[:, d] & have[:, far].all(1) & have[:, near]
        own, other, nb = zs[ok, d], zs[ok][:, far].mean(1), zs[ok, near]
        if w.adol:
            own = own + OPT0 - OPT_SLOPE * (age(w) - 8.5)
        if sc_on:  # the whole update is scaled, so its fixed point scales and its ratios do not move
            target = own + sigma * w.sc_resid[ok, d]
            w.beta[ok, d] += (RHO_SELF * (scale * target - w.beta[ok, d])
                              - scale * (k_far * (other - own) - k_near * (nb - own)))
            if V8F:  # the accuracy-only shadow (draw-free): beta - f_bach keeps the residual and attribution hits
                w.f_bach[ok, d] += (RHO_SELF * (scale * own - w.f_bach[ok, d])
                                    - scale * (k_far * (other - own) - k_near * (nb - own)))
        else:
            w.beta[ok, d] += RHO_SELF * (own - w.beta[ok, d]) - k_far * (other - own) + k_near * (nb - own)
    value_update(w)
    # goal states: failure, decay, class climate, spread of work avoidance
    gs = w.goal_state
    zz = np.nan_to_num(z)
    fail = np.maximum(0, -zz)
    gs[:, :, MAP] -= GOAL_FAIL * fail
    gs[:, :, PAV] += GOAL_FAIL * fail
    gs *= 1 - GOAL_DECAY
    clim = w.climate[w.cls]
    total = w.goal_trait + gs
    pull = GOAL_CLIMATE * (2 / (1 + np.exp(-2 * w.ident)) - 0.5)  # low identity: away from the climate
    gs[:, :, MAP] += pull * (clim[:, None, 0] - total[:, :, MAP])
    gs[:, :, PAP] += pull * (clim[:, None, 1] - total[:, :, PAP])
    gs[:, :, PAV] += pull * (clim[:, None, 1] - total[:, :, PAV])
    wa = total[:, :, WA]
    class_wa = np.zeros((w.cls.max() + 1, N_DOMAINS))
    np.add.at(class_wa, w.cls, wa)
    class_wa /= np.bincount(w.cls)[:, None]
    gs[:, :, WA] += WA_SPREAD * peer_weight(w)[:, None] * (class_wa[w.cls] - wa)
    if w.adol:
        weekly_adolescence(w, np.nan_to_num(z))
    weekly_belonging(w, np.nan_to_num(z))
    w.week_correct[:] = 0
    w.week_n[:] = 0


def v8e_c(f: float) -> float:
    """1 / (SD of a relaxed AR(1) part of value per unit SD of its input): value relaxes at RHO_VALUE a week toward an
    AR(1) input with persistence f, so scaling the input by v8e_c(f) keeps that part's stationary SD."""
    a, q = RHO_VALUE, (1 - RHO_VALUE) * f
    return 1 / np.sqrt(a ** 2 * (1 + q) / ((1 - (1 - a) ** 2) * (1 - q)))


def perceived_support(w: World):
    """Perceived learning support: the learner's tsup plus, with V8E, an own deviation."""
    return w.tsup + w.v8_u if V8E or V8E2 else w.tsup


def value_update(w: World):
    """Value's weekly update, the one place value relaxes. Runs before weekly_belonging, so P reads last week's tsup.
    With EXT_TRANSIENT the relaxation acts on value without the outstanding EXT_VAL hits."""
    X = w.ext_out if EXT_TRANSIENT else 0.0
    if not V8E and not V8E2:
        if EXT_TRANSIENT:
            v0 = w.value + X
            w.value = v0 + RHO_VALUE * (w.beta - v0) - X
        else:
            w.value += RHO_VALUE * (w.beta - w.value)
        return
    if w.adol and not V8_ADOL:
        raise ValueError("V8E with adolescence counts support twice (TV_W): out of scope")
    if V8F:
        v8f_value_update(w)
        return
    if V8E2:
        v8e2_value_update(w)
        return
    v0 = w.value + X
    n, D = N_LEARNERS, N_DOMAINS
    eps = (VALUE_SD_G * w.v8_ri.standard_normal((n, 1)) + VALUE_SD_D * w.v8_ri.standard_normal((n, D))) / v8e_sig0()
    w.v8_I = V8E_PHI_I * w.v8_I + np.sqrt(1 - V8E_PHI_I ** 2) * eps
    w.v8_u = V8E_PHI_U * w.v8_u + np.sqrt(1 - V8E_PHI_U ** 2) * w.v8_ru.normal(scale=w.v8_sdu, size=n)
    P = w.tsup + w.v8_u
    z = lambda x: (x - x.mean(0)) / (x.std(0) + 1e-9)
    wi = np.sqrt(max(0.0, 1 - V8E_WB ** 2 - V8E_WP ** 2))
    target = v8e_sig0() * (V8E_WB * z(w.beta) + V8E_WP * v8e_c(V8E_PHI_U) * z(P)[:, None]
                         + wi * v8e_c(V8E_PHI_I) * w.v8_I)
    w.value = v0 + RHO_VALUE * (target - v0) - X


def v8e2_value_update(w: World):
    """v8e2: v8e's set point with support split into its class mean (permanent warmth) and the within-class rest,
    each with its own weight (class part fitted to C2, within part to within-class r(P, value))."""
    n, D = N_LEARNERS, N_DOMAINS
    eps = (VALUE_SD_G * w.v8_ri.standard_normal((n, 1)) + VALUE_SD_D * w.v8_ri.standard_normal((n, D))) / v8e_sig0()
    w.v8_I = V8E2_PHI_I * w.v8_I + np.sqrt(1 - V8E2_PHI_I ** 2) * eps
    w.v8_u = V8E_PHI_U * w.v8_u + np.sqrt(1 - V8E_PHI_U ** 2) * w.v8_ru.normal(scale=w.v8_sdu, size=n)
    P = w.tsup + w.v8_u
    Pc = (np.bincount(w.cls, weights=P) / np.bincount(w.cls))[w.cls]
    z = lambda x: (x - x.mean(0)) / (x.std(0) + 1e-9)
    wi = np.sqrt(max(0.0, 1 - V8E2_WB ** 2 - V8E2_WPC ** 2 - V8E2_WPU ** 2))
    target = v8e_sig0() * (V8E2_WB * z(w.beta) + (V8E2_WPC * z(Pc) + V8E2_WPU * v8e_c(V8E_PHI_U) * z(P - Pc))[:, None]
                         + wi * v8e_c(V8E2_PHI_I) * w.v8_I)
    w.value = w.value + RHO_VALUE * (target - w.value)


def weekly_belonging(w: World, z):
    """Appraisal, identity, teacher support and agentic engagement, once a week (v5d)."""
    low = np.maximum(0, -z)
    if RELATIONAL:
        nf = (w.friends >= 0).sum(1).astype(float)
        given = w.help_given - w.help_given.mean(0)
        peer = 0.5 * ((nf - nf.mean()) / (nf.std() + 1e-6))[:, None] + 0.5 * given / (given.std(0) + 1e-6)
    else:
        recv = w.help_recv - w.help_recv.mean(0)
        peer = recv / (recv.std(0) + 1e-6)
    if ABL_PEERS:  # ablation: friendship and peer help give appraisal nothing
        peer = np.zeros_like(peer)
    target = BS_TEACH * w.tsup[:, None] + BS_PEER * peer + BS_REC * z - BS_STEREO * w.stereo * low
    w.app_state += RHO_APP * (target - w.app_state)
    if not ABL_BELONGING:  # ablation: identity held at its built cohort mean
        w.ident += RHO_ID * (bel_logit(w) + ID_REC * z - w.ident)
    w.help_recv_year += w.help_recv
    w.help_recv[:] = 0
    w.help_given_year += w.help_given
    w.help_given[:] = 0
    g_map = (w.goal_trait + w.goal_state)[:, list(TAUGHT), MAP].mean(1)
    if ABL_GOALS:  # ablation: no between-learner goal term in engagement, the cohort mean kept
        g_map = np.full_like(g_map, g_map.mean())
    bel_ae = bel_logit(w)[:, list(TAUGHT)].mean(1)
    if ABL_BELONGING:  # ablation: no between-learner belonging term in engagement, the cohort mean kept
        bel_ae = np.full_like(bel_ae, bel_ae.mean())
    s_ae = AE_GOAL_SCALE * GOAL_SCALE_GB
    if not ABL_GOALS and (AE_SRC or s_ae != 1):  # (row 222): the goal term scaled, or at the sources' size
        m = g_map.mean()
        slope = AE_SD_REF * AE_MAP_W / (g_map.std() + 1e-9) if AE_SRC else 0.5
        g_term = 0.5 * m + s_ae * slope * (g_map - m)
        ae_now = g_term + 0.5 * bel_ae + w.rng.normal(scale=0.5, size=N_LEARNERS)
    else:
        ae_now = 0.5 * g_map + 0.5 * bel_ae + w.rng.normal(scale=0.5, size=N_LEARNERS)
    if AE_PAP or AE_INT or AE_EFF or AE_AUT:  # rival drivers, each AE_SD_REF x W x z (mean 0)
        T = list(TAUGHT)
        zs = lambda x: (x - x.mean()) / (x.std() + 1e-9)
        if AE_PAP:
            ae_now = ae_now + AE_SD_REF * s_ae * AE_PAP_W * zs((w.goal_trait + w.goal_state)[:, T, PAP].mean(1))
        if AE_INT:
            ae_now = ae_now + AE_SD_REF * AE_INT_SCALE * AE_INT_W * zs(w.value[:, T].mean(1))
        if AE_EFF:
            ae_now = ae_now + AE_SD_REF * AE_EFF_SCALE * AE_EFF_W * zs(w.beta[:, T].mean(1))
        if AE_AUT:
            ae_now = ae_now + AE_SD_REF * AE_AUT_SCALE * AE_AUT_W * zs(w.tsup)
    w.weekly_ae.append((w.ae.copy(), w.tsup.copy()))
    w.tsup += RHO_TS * (w.warmth[w.cls] + TS_AE * w.ae - w.tsup)  # responds to last week's engagement
    w.ae = ae_now


def age(w: World):
    """8.5 + 2 cycle + day / 180; under NO_AGE_INPUT the cycle term is dropped (cycle-0 ages at every cycle)."""
    return 8.5 + (0 if NO_AGE_INPUT else 2 * w.cycle) + w.day / 180


def puberty(w: World):
    return 1 / (1 + np.exp(-(age(w) - w.onset) / P_WIDTH)) if w.adol else np.zeros(N_LEARNERS)


def peer_weight(w: World):
    if not w.adol:
        return np.ones(N_LEARNERS)
    return (1 + puberty(w)) * max(0.0, 1 - RESIST_SLOPE * max(0.0, age(w) - 14))


def weekly_adolescence(w: World, z):
    """Stage-environment fit, teacher support and friends' pull on value, once a week (v7b)."""
    T = list(TAUGHT)
    gap = np.maximum(0, AUT_NEED0 + AUT_P * puberty(w) - w.aut_offer[w.cls])
    w.value[:, T] -= FIT_V * gap[:, None]
    w.goal_state[:, T, MAP] -= FIT_G * gap[:, None]
    low = np.maximum(0, -z[:, T])
    stack = V8_ADOL and (V8E or V8E2)  # V8F rides on V8E2
    sup = np.full(N_LEARNERS, w.tsup.mean()) if stack else w.tsup  # (a): the set point carries tsup's deviation
    w.value[:, T] += TV_W * sup[:, None] * (1 + LOW_W * low)
    fr = w.friends
    has = fr >= 0
    fv = np.where(has[:, :, None], w.value[np.maximum(fr, 0)], 0.0).sum(1) / np.maximum(has.sum(1), 1)[:, None]
    some = has.any(1)
    w.value[some] += FRIEND_V * peer_weight(w)[some, None] * (fv[some] - w.value[some])
    if stack and V8F:  # (b): this week's increments join the offset
        w.f_adol = w.value - w.f_vbase


def make_friends(w: World, rng):
    n = N_LEARNERS
    L = w.limit()
    lvl = (w.theta / L).mean(1)
    sociable = rng.normal(scale=SOC_SD, size=n)
    tie = np.zeros((n, n), bool)
    for c in np.unique(w.cls):
        members = np.flatnonzero(w.cls == c)
        for i_ in members:
            others = members[members != i_]
            wgt = np.exp(-np.abs(lvl[others] - lvl[i_]) / lvl.std())
            m = min(len(others), rng.poisson(N_FRIENDS / 2 * np.exp(sociable[i_] - SOC_SD ** 2 / 2)))
            tie[i_, rng.choice(others, m, replace=False, p=wgt / wgt.sum())] = True
    tie |= tie.T
    w.friends = np.full((n, F_MAX), -1)
    for i_ in range(n):
        f = np.flatnonzero(tie[i_])[:F_MAX]
        w.friends[i_, :len(f)] = f


def start_adolescence(w: World, seed: int):
    w.adol = True
    r = np.random.default_rng(seed + 7101)
    w.onset = r.normal(ONSET_MEAN, ONSET_SD, size=N_LEARNERS)
    w.aut_offer = np.full(w.cls.max() + 1, AUT_ELEM)
    w.theta_start = w.theta.copy()
    if V8_ADOL and V8F:
        w.f_adol = np.zeros_like(w.value)  # V8_ADOL (b)


def new_cycle(w: World):
    """The next two grades: a new curriculum on the same structure, starting from a level set by the last
    cycle's attainment; everything about the learner other than knowledge of the old content carries."""
    n = N_LEARNERS
    L = w.limit()
    att = (w.theta[:, :PER_DOMAIN * len(TAUGHT)] / L[:, :PER_DOMAIN * len(TAUGHT)]).mean(1)
    zt = (att - att.mean()) / att.std()
    w.theta = w.theta_start * np.exp(CARRY * zt)[:, None]
    w.peak, w.theta0 = w.theta.copy(), w.theta.copy()
    w.last_prac[:] = -1
    w.mem_S, w.ic_clk, w.ic_gain, w.ic_upto = None, None, None, 0  # memory rivals: a new curriculum starts empty
    w.half[:] = KC_HALF
    w.prac_n[:] = 0
    w.fam = np.clip(w.theta / w.limit(), 0, 1)
    w.fam_peak = w.fam.copy()
    w.span[:] = SPAN0
    w.discrim[:] = 0
    w.r231_choice[:] = 0
    w.last_seen[:] = -999
    w.stab[:] = 0
    w.rev_day[:] = 0
    if WD_CLOCK:  # row 401
        w.wd_seen[:], w.wd_rev[:] = -999.0, 0.0
    if R401_SD == 3:  # row 401 (D0024)
        w.r401_grev[:] = -2 ** 30
    for a in (w.chunked, w.disc, w.last_fail):
        a[:] = False
    for a in (w.together, w.pK, w.prof):
        a[:] = 0
    w.chunk_day[:] = -1
    w.disc_n[:] = -1
    w.day, w.decay_cal = 0, 0
    w.cycle += 1
    if WD_SLEEP or R401_CS:  # row 401: the new year's age sets the bedtime
        _sleep_window(w)
    if V8_ADOL and V8F:
        w.f_summer = False  # V8_ADOL (c): each cycle's summer gets V8F's 12-week state step
    init_stores(w)
    w.log = {k: [] for k in w.log}
    w.help_edges = []
    w.weekly_ae = []


def to_middle_school(w: World, seed: int):
    """Entering a middle school: classes re-formed by level, new friends, new teachers (v7b)."""
    r = np.random.default_rng(seed + 7102)
    n = N_LEARNERS
    L = w.limit()
    lvl = (w.theta / L).mean(1)
    noise = r.normal(scale=lvl.std(), size=n)
    order = np.argsort(noise if os.environ.get("MS_CLASSES") == "random" else lvl + noise)
    w.cls = np.empty(n, int)
    w.cls[order] = np.arange(n) // CLASS_SIZE
    n_cls = w.cls.max() + 1
    w.warmth = r.normal(-WARM_DROP, 0.5, size=n_cls)
    w.tsup = w.warmth[w.cls].copy()
    w.aut_offer = np.full(n_cls, AUT_MS)
    w.climate = r.normal(scale=0.5, size=(n_cls, 2)) + np.array([-CLIM_SHIFT, CLIM_SHIFT])
    w.teacher_knows = r.random((n_cls, K)) < TEACHER_KNOWS
    make_friends(w, r)


def age_precycles(w: World, seed: int):
    """AGE_CYCLES: run the cohort through AGE_CYCLES two-grade cycles before the year a harness reads (step 2).
    The v7b age machinery (start_adolescence, new_cycle, to_middle_school under AGE_MS) as adolescence.py runs it; then
    the year tallies that harnesses read as one year's counts start again from zero, as build() leaves them."""
    start_adolescence(w, seed)
    for _ in range(AGE_CYCLES):
        while w.day < SCHOOL_DAYS:
            school_day(w)
        new_cycle(w)
        if AGE_MS and w.cycle == 2:
            to_middle_school(w, seed)
    n = N_LEARNERS
    w.rapid_n = np.zeros(n)
    w.quit_days, w.prac_days = np.zeros((n, N_DOMAINS)), np.zeros((n, N_DOMAINS))
    w.help_recv_year, w.help_given_year = np.zeros((n, N_DOMAINS)), np.zeros((n, N_DOMAINS))
    w.f_summer, w.su_done = False, False
    # Harness logs read as one year's counts that new_cycle leaves in place (registration review C2): G4_skip's
    # skip share reads assigned / skipped, AT1_d / AT2_r / fail_ability_share read attr_counts. No dynamics read them.
    w.assigned, w.skipped = np.zeros((n, N_DOMAINS)), np.zeros((n, N_DOMAINS))
    w.attr_counts = np.zeros((n, N_DOMAINS, 2, 3))
    if V8_ADOL and (V8E or V8E2):  # (c): the value stack's year tallies (bookkeeping arrays build() made), zeroed with the others
        for a in ("opt_n", "opt_wk", "quit_day", "prac_day", "rapid_d", "v8e2_le", "v8e2_le_n"):
            if hasattr(w, a):
                getattr(w, a)[:] = 0


def board_chance(w: World):
    """Chance of appearing on a board of the class's BOARD_TOP best answerers, from last week's standing."""
    acc = w.yesterday_acc[:, list(TAUGHT)].mean(1)
    pct = np.zeros(N_LEARNERS)
    for c in np.unique(w.cls):
        m = np.flatnonzero(w.cls == c)
        pct[m] = np.argsort(np.argsort(acc[m])) / max(len(m) - 1, 1)
    cut = 1 - BOARD_TOP / CLASS_SIZE
    return 1 / (1 + np.exp(-20 * (pct - cut)))


def attribute(w: World, idx, d, y, conf, p):
    """How each learner in idx explains an outcome (v6b): 0 ability, 1 effort or strategy, 2 external."""
    ms = w.mindset[idx]
    stab = STAB_W * np.where(y, conf - 0.5, 0.5 - conf)  # an expected outcome gets a stable cause
    s = np.column_stack([AB0 + w.style[idx, d] - MS_W * ms + stab + np.where(y, AB_SUCC + SSB, 0.0),
                         EF0 + 0.5 * MS_W * ms + CLIM_W * w.errclim[w.cls[idx]],
                         EX0 + np.where(y, -SSB, SSB) + TASK_W * (0.5 - p)])
    pr = np.exp(s - s.max(1, keepdims=True))
    pr /= pr.sum(1, keepdims=True)
    cat = (pr.cumsum(1) < w.rng.random(len(idx))[:, None]).sum(1)
    np.add.at(w.attr_counts, (idx, d, y.astype(int), cat), 1)
    fail = ~y
    ab, ef, ex = idx[fail & (cat == 0)], idx[fail & (cat == 1)], idx[fail & (cat == 2)]
    w.beta[ab, d] -= AB_BETA
    w.goal_state[ab, d, PAV] += AB_PAV
    w.helpless[ab, d] += HELP_TAU
    w.helpless[ef, d] -= EFF_TAU
    if not V8E2:  # v8e2: EXT_VAL's value hit off (no source)
        w.value[ex, d] -= EXT_VAL
    if EXT_TRANSIENT:
        w.ext_out[ex, d] += EXT_VAL
    w.last_attr[idx] = np.where(fail, cat + 1, 0)
    w.err_run[idx, d] = np.where(y, 0, w.err_run[idx, d] + 1)
    return cat


def value_units(w: World, idx, d):
    """Value as the pre-v8e2 consumers were calibrated to read it (VALUE_UNITS); raw value otherwise."""
    raw = w.value[idx][:, d] if isinstance(d, list) else w.value[idx, d]
    if not (VALUE_UNITS and V8E2):
        return raw
    v = w.value[:, d]
    return VU_MU + VU_SD * (raw - v.mean(0)) / (v.std(0) + 1e-9)


def quit_chance(w: World, idx, d, slot=None):
    """Chance that a learner stops this sitting's practice after a failure. slot: the attempt's 0-based position in
    its sitting, read only under QUIT_CURVE (None: no position term)."""
    g = goals(w, idx, d)
    run = Q_RUN * w.err_run[idx, d]
    if QUIT_CURVE >= 2:  # row 12: the rule's step at the first failure, one measured step from the second, then flat
        k = w.err_run[idx, d]
        run = Q_RUN * np.minimum(k, 1) + QC_KSTEP * (k >= 2)
    logit = (Q0 + run + Q_AB * (w.last_attr[idx] == 1) - Q_PI * w.pi[idx]
             - GOAL_SCALE * GOAL_SCALE_Q * Q_MAP * g[:, MAP] - Q_CLIM * w.errclim[w.cls[idx]])
    if V8E2:
        if V8E5:
            logit = logit - V8E5_QV * w.value[idx, d] / w.value[:, d].std() - V8E5_QS * w.beta[idx, d] / w.beta[:, d].std()
        else:
            logit = logit - V8E2_QUIT * w.value[idx, d] / w.value[:, d].std()
    if QUIT_CURVE and slot is not None:  # row 12: position t = slot + 1, flat to QC_T0
        logit = logit + QC_GAMMA * np.log2(np.maximum(np.asarray(slot) + 1, QC_T0) / QC_T0)
    return 1 / (1 + np.exp(-logit))


def practice_game(w: World, committed_share: float, days: int | None = None, rng=None):
    """A class practice (0 settled) against a committed minority using 1 (Centola et al. 2018). Each day
    learners meet a random classmate and record their practice; a learner updates to the more frequent
    practice in memory with probability rising with identity with the class. Returns the share of the
    uncommitted using 1 at the end. days: default PG_DAYS (row 113)."""
    days = PG_DAYS if days is None else days
    rng = rng or np.random.default_rng(0)
    n = N_LEARNERS
    ident = w.ident[:, list(TAUGHT)].mean(1)
    conform = 1 / (1 + np.exp(-2 * ident))
    committed = np.zeros(n, bool)
    for c in np.unique(w.cls):
        m = np.flatnonzero(w.cls == c)
        # D0039: round half up (Python's round sends 2.5 to 2, so C = .10 committed 2 of 25, 8%, not 3)
        committed[rng.choice(m, int(np.floor(committed_share * len(m) + 0.5)), replace=False)] = True
    use = committed.astype(int)
    mem = np.zeros((n, MEMORY), int)
    for t in range(days * 4):
        partner = np.empty(n, int)
        for c in np.unique(w.cls):
            m = rng.permutation(np.flatnonzero(w.cls == c))
            partner[m] = np.roll(m, 1)
        mem[:, t % MEMORY] = use[partner]
        share = mem.mean(1)
        update = ~committed & (rng.random(n) < conform)
        flip = np.where(share > 0.5, 1, np.where(share < 0.5, 0, use))
        use = np.where(update, flip, use)
    return float(use[~committed].mean())


def fatigue_z(seed: int) -> np.ndarray:
    """FATIGUE: each learner's latent log-slope deviation per subject, (N_LEARNERS, N_DOMAINS), from its own stream
    keyed on the seed alone, so it is the same whenever it is first read and draws nothing from the world."""
    g = np.random.default_rng([seed, 5353])
    shared = g.standard_normal(N_LEARNERS)
    own = g.standard_normal((N_LEARNERS, N_DOMAINS))
    return np.sqrt(FAT_RHO) * shared[:, None] + np.sqrt(1.0 - FAT_RHO) * own


def fatigue_sd(d: int) -> float:
    """FATIGUE: the lognormal spread of subject d's slope multiplier: FAT_SD_BY_SUBJECT[d] where the tuple reaches d,
    else FAT_SD (so with the tuple empty, every subject's is FAT_SD)."""
    return FAT_SD_BY_SUBJECT[d] if d < len(FAT_SD_BY_SUBJECT) else FAT_SD


def fatigue_slope(w: World, d: int, th: np.ndarray) -> np.ndarray:
    """FATIGUE: each learner's stamina slope (tau units per 10 items) on a test of subject d; th the learner-by-item
    knowledge the test reads. Every factor is 1 when its constant is 0, so the slope is STAMINA exactly."""
    mult = np.ones(N_LEARNERS)
    sd = fatigue_sd(d)
    if sd:
        mult = mult * np.exp(sd * fatigue_z(w.seed)[:, d] - sd ** 2 / 2.0)
    if FAT_EXP:
        a = th.mean(axis=1)
        mult = mult * np.exp(-FAT_EXP * (a - a.mean()) / (a.std() or 1.0))
    if FAT_TRAIN:
        days = w.prac_days[:, d] if FAT_TRAIN_SCOPE == "domain" else w.prac_days.sum(axis=1)
        mult = mult * np.exp(-FAT_TRAIN * np.log1p(days))
    return STAMINA * mult


def pos_drift_u(seed: int) -> np.ndarray:
    """POS_DRIFT: each learner's standard-normal drift deviate per subject, (N_LEARNERS, N_DOMAINS), from its own stream
    keyed on the seed alone (draws nothing from the world); POS_DRIFT_RHO is the correlation across subjects."""
    g = np.random.default_rng([seed, 5454])
    shared = g.standard_normal(N_LEARNERS)
    own = g.standard_normal((N_LEARNERS, N_DOMAINS))
    return np.sqrt(POS_DRIFT_RHO) * shared[:, None] + np.sqrt(1.0 - POS_DRIFT_RHO) * own


def pos_drift(w: World, d: int) -> np.ndarray:
    """POS_DRIFT: each learner's logit drift per 10 items on a test of subject d (0 past the tuple's end or at SD 0)."""
    sd = POS_DRIFT_SD_BY_SUBJECT[d] if d < len(POS_DRIFT_SD_BY_SUBJECT) else 0.0
    return sd * pos_drift_u(w.seed)[:, d] if sd else np.zeros(N_LEARNERS)


def pos_drift_eta(w: World, d: int, n_items: int) -> np.ndarray:
    """POS_DRIFT: the (N_LEARNERS, n_items) term added to the response logit: -drift x (position - mean) / 10."""
    pos = np.arange(n_items, dtype=float)
    return -pos_drift(w, d)[:, None] * ((pos - pos.mean()) / 10.0)[None, :]


def fatigue_position(n_items: int) -> np.ndarray:
    """FATIGUE: the fatigue position of each item. Without a break it is the item's position; with parts of FAT_BREAK
    items the count restarts at each part from 1 - FAT_RECOVER of the fatigue built before it."""
    pos = np.arange(n_items, dtype=float)
    if not FAT_BREAK:
        return pos
    out, carry = np.empty(n_items), 0.0
    for start in range(0, n_items, FAT_BREAK):
        part = np.arange(min(FAT_BREAK, n_items - start), dtype=float)
        out[start:start + len(part)] = carry + part
        carry = (1.0 - FAT_RECOVER) * (carry + len(part))
    return out


def test_score(w: World, d: int, n_items: int = 40, upto: int | None = None, form: int | None = None,
               fmt: str = "cr", dist: float = 0.0, comps=None, select: bool = True, raw: bool = False, options: int = 4,
               item_table: bool = False, offset: float = 0.0, occ_cal: int | None = None):
    """A test of fresh items on the components taught so far (or comps); no learning, no memory. With form
    set, every learner gets the same items, and the same form can be given twice. fmt 'mc' or 'cr'; dist:
    distance from the taught context; select: items do not announce their component (v6a); options: on 'mc'.
    item_table: the items are the components' own items at the world's difficulties (delta_item, item_a), not a fresh
    table; offset: added to every item's difficulty (fix-queue row 9). occ_cal: the sitting's calendar day for the
    occasion draw (None: calendar(w.day)); D0022: a sitting before the day's events on another day than w.day's."""
    q_hi = min(PER_DOMAIN - 1, w.day // DAYS_PER_COMP) if upto is None else upto
    pool = np.arange(comp(d, 0), comp(d, q_hi) + 1) if comps is None else np.asarray(comps)
    n = N_LEARNERS
    if form is None:
        k = pool[w.rng.integers(0, len(pool), size=(n, n_items))]
        if item_table:  # row 9: each learner's items are its components' own, at the world's difficulties
            item = k * ITEMS_PER_COMP + w.rng.integers(0, ITEMS_PER_COMP, size=(n, n_items))
            delta = w.delta_item[item] + offset
            if OBS_2PL:
                a_it = w.item_a[item]
        else:
            delta = w.rng.normal(scale=OBS_COMP_SD if OBS_2PL else 0.3, size=K)[k] + w.rng.normal(scale=obs_item_sd(), size=(n, n_items))
            if OBS_2PL:  # each learner's fresh items get their own discrimination (own stream)
                a_it = np.exp(obs_loga_sd(fmt == "mc") * w.obs_rng.standard_normal((n, n_items)))
    else:
        f = np.random.default_rng(form)
        k1 = pool[f.integers(0, len(pool), size=n_items)]
        k = np.broadcast_to(k1, (n, n_items))
        if item_table:  # row 9: the form's items are its components' own (drawn from the form's stream), world difficulties
            item = k1 * ITEMS_PER_COMP + f.integers(0, ITEMS_PER_COMP, size=n_items)
            delta = np.broadcast_to(w.delta_item[item] + offset, (n, n_items))
            if OBS_2PL:
                a_it = np.broadcast_to(w.item_a[item], (n, n_items))
        else:
            delta = np.broadcast_to(f.normal(scale=OBS_COMP_SD if OBS_2PL else 0.3, size=K)[k1] + f.normal(scale=obs_item_sd(), size=n_items), (n, n_items))
            if OBS_2PL:  # a form's items keep their discrimination when the form is given again (own stream per form)
                a_it = np.broadcast_to(np.exp(obs_loga_sd(fmt == "mc") * np.random.default_rng([form, 2203]).standard_normal(n_items)), (n, n_items))
    if offset and not item_table:  # row 9: a harder (or easier) check on the fresh table
        delta = delta + offset
    th = np.take_along_axis(w.theta, k, 1)
    mot = V8E2_BV * w.value[:, d] / w.value[:, d].std() if V8E2 else 0.5 * w.value[:, d]  # v8e2: value only (Penk)
    if V8F:  # r4: test-taking effort mostly from the test's own importance (K42); subject value at b_V
        mot = V8F_BV * w.value[:, d] / w.value[:, d].std() + V8F_BI * w.f_m
    # v8e4: test effort reads value only
    tau = (mot[:, None] if V8E4 else (mot + 0.4 * w.pi + w.incentive[w.cls])[:, None]) + w.rng.normal(scale=0.6, size=(n, n_items))
    if "A" in RIVAL:
        tau = tau + (w.state + w.engage + w.rng.normal(scale=TEST_SD, size=n))[:, None]
    if STAMINA and FATIGUE:  # stamina step 3 rival: per-learner slope, expertise, training, breaks (own stream)
        pos = fatigue_position(n_items)
        tau = tau - fatigue_slope(w, d, th)[:, None] * ((pos - pos.mean()) / 10.0)[None, :]
    elif STAMINA:  # S2: no draws; centred, so mean effort over the sitting is unchanged
        pos = np.arange(n_items, dtype=float)
        tau = tau - STAMINA * ((pos - pos.mean()) / 10.0)[None, :]
    if "B" in RIVAL and dist == 0.0:
        dist = TEST_DIST
    span = np.take_along_axis(w.span, k, 1)
    noise = w.rng.normal(scale=IDIO_SD, size=(n, n_items))
    if RESP_PERSIST:  # a learner's state on a test item persists if the same form is given again
        g = np.random.default_rng((form + 99991) if form is not None else None) if form is not None else w.resp_rng
        noise = g.normal(scale=resp_sd(), size=(n, n_items))
    core = ability(th) - delta
    if OBS_2PL:
        core = a_it * core
    eta = core + ZETA * tau + noise
    if POS_DRIFT and any(POS_DRIFT_SD_BY_SUBJECT):  # draw-free: own stream keyed on the seed
        eta = eta + pos_drift_eta(w, d, n_items)
    if IL_D2:
        eta = eta + d2_eta_grid(w, k)
    if OCC_SD:  # the sitting's occasion state: own stream per learner, day and domain
        oc = calendar(w.day) if occ_cal is None else occ_cal
        eta = eta + OCC_SD * np.random.default_rng([int(w.seed), 9971, int(oc), int(d)]).standard_normal(n)[:, None]
    if V8E4:  # expectancy's direct term (as the pre-check: added last)
        eta = eta + V8E4_ES * (w.beta[:, d] / w.beta[:, d].std())[:, None]
    Lk = np.take_along_axis(w.limit(), k, 1)
    q = respond(logistic_resp(eta), known(th / Lk)) / (1 + np.exp(-(NOTICE_K * (span - dist) + NOTICE_0)))
    lure = (np.random.default_rng(form) if form is not None else w.rng).random(n_items)
    p = RSP.observed(q, fmt == "mc", FAM_REC, np.take_along_axis(w.fam, k, 1), (1 - lure), options=options)
    if ANX_DEMAND:  # anxiety x item demand, the answer channel, on the observed credit logit (draw-free; the trait is
        a_x, dz = anx_trait(w)[:, None], demand_z(delta - item_cohort_ability(th, k))  # drawn once, own stream)
        p = anx_answer_p(p, a_x, dz)
    p = np.where(tau < -1.8, RSP.floor(fmt == "mc", options) if FIX_GUESS_FLOOR else RSP.CHANCE_MC, p)
    if select:
        in_pool = np.zeros(K + 1, bool)
        in_pool[pool] = True
        pos = k % PER_DOMAIN
        kl = np.maximum(k - 1, 0)
        if R231:  # row 231 rival (diag/row230_il_b5_decomp.py): the item's own component's learned choice
            ch_k = 1 / (1 + np.exp(np.take_along_axis(w.r231_choice, k, 1) - R231_C0))
            p_l = np.where((pos > 0) & in_pool[kl], w.sim[kl] * ch_k, 0.0)
            p_r = np.where((pos < PER_DOMAIN - 1) & in_pool[np.minimum(k + 1, K)], w.sim[k] * ch_k, 0.0)
        elif IL_D1:
            p_l = np.where((pos > 0) & in_pool[kl],
                           w.sim[kl] / (1 + np.exp(np.take_along_axis(w.discrim, kl, 1) - D1_C0)), 0.0)
            p_r = np.where((pos < PER_DOMAIN - 1) & in_pool[np.minimum(k + 1, K)],
                           w.sim[k] / (1 + np.exp(np.take_along_axis(w.discrim, k, 1) - D1_C0)), 0.0)
        else:
            p_l = np.where((pos > 0) & in_pool[kl], w.sim[kl] / (1 + np.exp(np.take_along_axis(w.discrim, kl, 1))), 0.0)
            p_r = np.where((pos < PER_DOMAIN - 1) & in_pool[np.minimum(k + 1, K)],
                           w.sim[k] / (1 + np.exp(np.take_along_axis(w.discrim, k, 1))), 0.0)
        confused = w.rng.random((n, n_items)) < 1 - (1 - p_l) * (1 - p_r)
        p = np.where(confused, RSP.floor(fmt == "mc", options), p)
    y = w.rng.random((n, n_items)) < p
    if ANX_DEMAND and ANX_OMIT_P > 0:  # the omission channel: drawn from the anxiety stream, after the main draws
        omit = w.anx_rng.random((n, n_items)) < anx_omit_p(a_x, dz)
        y = y & ~omit
        w.anx_omit = omit  # the last sitting's omissions, for a harness (read by no dynamics)
    return (y, k) if raw else y.mean(1)


def anx_trait(w: World) -> np.ndarray:
    """ANX_DEMAND: each learner's maths-anxiety trait, N(0, 1), drawn once from its own stream keyed on the seed (with
    the omission stream beside it); the world's stream is untouched."""
    if getattr(w, "anx", None) is None:
        g = np.random.default_rng([int(w.seed), 7741])
        w.anx = g.standard_normal(N_LEARNERS)
        w.anx_rng = np.random.default_rng([int(w.seed), 7742])
    return w.anx


def item_cohort_ability(th, k) -> np.ndarray:
    """ANX_DEMAND: for each cell of a sitting (components k, the learners' knowledge th, both n x items), the cohort's mean
    ability on the cell's component, so that difficulty less it is how hard the item is for the cohort (the demand a test's
    observed item difficulty measures)."""
    k, a = np.asarray(k), ability(np.asarray(th))
    s = np.zeros(K)
    c = np.zeros(K)
    np.add.at(s, k.ravel(), a.ravel())
    np.add.at(c, k.ravel(), 1)
    return (s / np.maximum(c, 1))[k]


def demand_z(delta) -> np.ndarray:
    """ANX_DEMAND: item demand standardised over the sitting's cells (0 when it is the same everywhere)."""
    delta = np.asarray(delta, float)
    sd = delta.std()
    return (delta - delta.mean()) / sd if sd > 0 else np.zeros_like(delta)


def anx_answer_term(a, dz):
    """ANX_DEMAND, answer channel: (ANX_DC a + ANX_DC2 (a^2 - 1)) dz on the response logit (0 where both terms are 0)."""
    if not ANX_DC and not ANX_DC2:
        return 0.0
    return (ANX_DC * a + ANX_DC2 * (a * a - 1.0)) * dz


def anx_answer_p(p, a, dz):
    """ANX_DEMAND, answer channel: the chance of credit p moved by anx_answer_term on its logit (p unchanged, the same
    array, where both terms are 0)."""
    t = anx_answer_term(a, dz)
    if np.isscalar(t) and t == 0.0:
        return p
    pc = np.clip(p, 1e-12, 1 - 1e-12)
    return 0.5 * (1.0 + np.tanh(0.5 * (np.log(pc) - np.log1p(-pc) + t)))


def anx_omit_p(a, dz):
    """ANX_DEMAND, omission channel: logistic(logit(ANX_OMIT_P) + ANX_O a + ANX_DO a dz); 0 when ANX_OMIT_P is 0."""
    if ANX_OMIT_P <= 0:
        return np.zeros(np.broadcast(a, dz).shape)
    base = np.log(ANX_OMIT_P / (1.0 - ANX_OMIT_P))
    return 0.5 * (1.0 + np.tanh(0.5 * (base + ANX_O * a + ANX_DO * a * dz)))  # the logistic, without overflow


def d2_dissim(w: World, k):
    """IL_D2: 1 - the component's larger neighbour similarity, on [0, 1]."""
    k = np.asarray(k)
    pos = k % PER_DOMAIN
    top = D1_SIM_MAX if IL_D1 else (R101_SIM_MAX if R101 else SIM_MAX)
    s_l = np.where(pos > 0, w.sim[np.maximum(k - 1, 0)], 0.0)
    s_r = np.where(pos < PER_DOMAIN - 1, w.sim[np.minimum(k, K - 1)], 0.0)
    return 1 - np.maximum(s_l, s_r) / top


def d2_eta(w: World, idx, k):
    """IL_D2: commonality's execution term for learners idx on components k (same length)."""
    return D2_B * w.d2_r[idx, k] * d2_dissim(w, k)


def d2_eta_grid(w: World, k):
    """IL_D2 on a test grid k (n x items)."""
    return D2_B * np.take_along_axis(w.d2_r, k, 1) * d2_dissim(w, k)


def case_lesson(w: World, idx, k: int, kind: str):
    """A lesson on component k for learners idx (v6a experiments): 'tell' (one case), 'separate' (two cases
    studied apart), 'compare' (two cases compared) or 'invent' (inventing with contrasting cases, then told).
    The same knowledge gain; they differ in how far they widen the span. LESSON_ONE_PATH 1 (fix-queue row 11): the gain,
    encoding, hybrids, familiarity and half-life are the curriculum's attachment path (_lesson_targeted); the kind sets
    only how far the span widens."""
    if LESSON_ONE_PATH:
        idx = np.asarray(idx)
        s0 = w.span[idx, k].copy()
        th0 = w.theta.copy()
        _lesson_targeted(w, idx, [k])
        if XFER:  # as lessons() under XFER
            _xfer(w, th0)
        add = {"tell": SPAN_CASE, "separate": 2 * SPAN_CASE, "compare": SPAN_CMP, "invent": SPAN_INV}[kind]
        w.span[idx, k] = s0 + add * (1 - s0)
        return
    L = w.limit()
    w.theta[idx, k] += G_LESSON * rate(w, idx) * np.maximum(0, 1 - w.theta[idx, k] / L[idx, k])
    add = {"tell": SPAN_CASE, "separate": 2 * SPAN_CASE, "compare": SPAN_CMP, "invent": SPAN_INV}[kind]
    w.span[idx, k] += add * (1 - w.span[idx, k])
    w.fam[idx, k] += FAM_LESSON * (1 - w.fam[idx, k])
    w.fam_peak[idx, k] = np.maximum(w.fam_peak[idx, k], w.fam[idx, k])
    w.last_prac[idx, k] = calendar(w.day)


def restudy(w: World, idx, k: int, item_memory: bool = False, scale=None):
    """Re-exposure to component k without retrieval: familiarity, and the gain of feedback without a
    successful retrieval. item_memory (fix-queue row 10): also one practice item per learner is restudied (item
    stability, study=True, and last_seen); returns those items. scale (row 30 candidate E2): multiplies the gain per
    learner."""
    L = w.limit()
    gain = _part(RESTUDY_LEARN, FAIL_LEARN) * G_PRACTICE * ROLE_GAIN_FAIL * rate(w, idx) * np.maximum(0, 1 - w.theta[idx, k] / L[idx, k])
    if scale is not None:
        gain = gain * scale
    w.theta[idx, k] += gain
    if R30_LAB_DAYS > 0:
        if getattr(w, "r30_lab", None) is None:
            w.r30_lab = np.zeros_like(w.theta)
        w.r30_lab[idx, k] += (1 - R30_KAPPA) * gain
    w.fam[idx, k] += FAM_G * (1 - w.fam[idx, k])
    w.fam_peak[idx, k] = np.maximum(w.fam_peak[idx, k], w.fam[idx, k])
    w.last_prac[idx, k] = calendar(w.day)
    if item_memory:
        idx = np.asarray(idx)
        cal = calendar(w.day)
        item = short_item(w, np.full(len(idx), k))
        update_stability(w, idx, item, None, np.zeros(len(idx)), cal, study=True)
        stamp_seen(w, idx, item, cal)
        if WD_CLOCK:  # row 401: a restudy takes WD_RESTUDY_S (it had no time cost: row 30)
            w.wd_t[idx] = np.minimum(w.wd_t[idx] + WD_RESTUDY_S, WD_DAY_MAX)
        return item
    if WD_CLOCK:  # row 401
        w.wd_t[idx] = np.minimum(w.wd_t[idx] + WD_RESTUDY_S, WD_DAY_MAX)


def rich_contract(w: World, idx, task_comps, th, L):
    """CHUNK_1104 change 2: per learner, each formed chunk inside the task is one automated element (level
    mean(theta) * prof); overlapping chunks are resolved by pK, then size. Returns level, n_auto, n_un."""
    edges = [(e, [task_comps.index(c) for c in comps]) for e, (_, comps) in enumerate(w.hyper) if set(comps) <= set(task_comps)]
    Lt = L[np.ix_(idx, task_comps)]
    n = len(idx)
    level, n_auto, n_un = np.empty(n), np.zeros(n), np.zeros(n)
    for r in range(n):
        i = idx[r]
        formed = sorted((e for e, _ in edges if w.chunked[i, e]), key=lambda e: (-w.pK[i, e], -len(w.hyper[e][1])))
        taken = set()
        lv = []
        for e in formed:
            pos = [p for p in dict(edges)[e] if p not in taken]
            if not pos:
                continue
            taken.update(pos)
            lv.append(th[r, pos].mean() * w.prof[i, e])
            n_auto[r] += 1
        rest = [p for p in range(len(task_comps)) if p not in taken]
        if rest:
            fr = th[r, rest] / Lt[r, rest]
            auto = fr > auto_at(ROLE_AUTO_LOAD)
            n_auto[r] += auto.sum()
            n_un[r] = np.where(auto, 0, 1 + E_INNER * np.maximum(0, 1 - fr)).sum()
            lv.extend(th[r, rest])
        lv = np.asarray(lv)
        level[r] = 0.5 * lv.min() + 0.5 * lv.mean()
    return level, n_auto, n_un


def rich_score(w: World, idx, task_comps, context, support=False, task_class=None):
    """A rich task scored on a continuous scale by a rater: elements across domains, a setting the
    learner may know from outside school, overload, state that day, rater error."""
    L = w.limit()
    th = w.theta[np.ix_(idx, task_comps)]
    if CHUNK_1104:
        level, n_auto, n_un = rich_contract(w, idx, task_comps, th, L)
    else:
        for e, (_, comps) in enumerate(w.hyper):
            if set(comps) <= set(task_comps):
                pos = [task_comps.index(c) for c in comps]
                ch = w.chunked[idx, e]
                th[np.ix_(ch, pos)] = th[np.ix_(ch, pos)].mean(1, keepdims=True)
        level = 0.5 * th.min(1) + 0.5 * th.mean(1)
        frac = th / L[np.ix_(idx, task_comps)]
        automated = frac > auto_at(ROLE_AUTO_LOAD)
        n_auto = automated.sum(1)
        n_un = np.where(automated, 0, 1 + E_INNER * np.maximum(0, 1 - frac)).sum(1)
    if task_class is not None:
        # Knowing how to do this kind of whole task is a chunked schema for it: it scales the
        # unautomated elements the task poses by 2 * sigmoid(-psi), 1 for an average learner (v3b).
        if not ABL_TASK_CLASS:  # ablation: no task-class scaling (as psi 0)
            n_un = n_un * 2 / (1 + np.exp(w.psi[idx, task_class]))
    un_eff = np.maximum(0, n_un - 2) if support else n_un
    overload = np.maximum(0.0, un_eff + 0.3 * n_auto - w.capacity()[idx])
    tau = (0.5 * value_units(w, idx, list({c // PER_DOMAIN for c in task_comps})).mean(1) + 0.4 * w.pi[idx] + w.state[idx]
           + w.rng.normal(scale=DAILY_SD, size=len(idx)))
    eta = (ability(level) - GAMMA_R * overload + ZETA * tau + CONTEXT_SD * w.x[idx, context]
           + SUPPORT * support)
    if OCC_PT_SD:  # row 263: this sitting's approach to this task; own stream per learner, setting and day
        eta = eta + OCC_PT_SD * np.random.default_rng(
            [int(w.seed), 9977, int(calendar(w.day)), int(context)]).standard_normal(N_LEARNERS)[idx]
    if task_class is not None:
        wrong_turn = w.rng.random(len(idx)) < 1 / (1 + np.exp(eta))
        eta = eta - CASCADE * wrong_turn
    return eta + w.rng.normal(scale=0.3, size=len(idx))


def logs(w: World) -> dict:
    out = {k: np.concatenate(v) if v else np.array([]) for k, v in w.log.items()}
    if SIT_TIME and len(out["day"]):  # realism fix 1: each row's time of day
        out["sec"] = sitting_seconds(w, out)
    return out


def branch(w: World) -> World:
    """A deep copy that shares the logged arrays: they are fresh copies when appended and never written
    again, and copying tens of thousands of them was 12% of a run."""
    memo = {id(a): a for v in w.log.values() for a in v}
    memo.update({id(a): a for a in w.help_edges})
    return copy.deepcopy(w, memo)


# Overrides for ablation and sensitivity runs (consolidate.py): OVERRIDE="NAME=value,NAME=value" replaces
# module constants after import; they are read at call time, so build() and every update see them. A
# name with a module prefix ("open_tasks.GEN_B=0.1") is applied by that module when it is imported.


def apply_overrides(namespace: dict, module: str | None = None):
    for _pair in filter(None, os.environ.get("OVERRIDE", "").split(",")):
        _name, _val = _pair.split("=")
        if "." in _name:
            _mod, _name = _name.split(".", 1)
            if _mod != module:
                continue
        elif module is not None:
            continue
        _old = namespace[_name]  # an unknown name is an error, not a silent no-op
        namespace[_name] = type(_old)(_val) if not isinstance(_old, bool) else _val in ("1", "True", "true")


def xfer_matrix():
    S = np.zeros((K, K))
    for d in TAUGHT:
        for e in HYPER:
            for a in e:
                for b in e:
                    if a != b:
                        S[comp(d, a), comp(d, b)] = 1.0
    deg = S.sum(1, keepdims=True)
    return np.where(deg > 0, S / np.maximum(deg, 1), 0.0)


_attempt_direct, _lessons_direct = attempt, lessons


def _xfer(w: World, th0):
    gain = np.maximum(w.theta - th0, 0)
    if gain.any():
        w.theta += XFER_TAU * (gain @ xfer_matrix().T) * np.maximum(0, 1 - w.theta / w.limit())


def attempt(w: World, *a, **k):  # noqa: F811 (XFER wrapper; the direct rule is _attempt_direct)
    if not XFER:
        return _attempt_direct(w, *a, **k)
    th0 = w.theta.copy()
    r = _attempt_direct(w, *a, **k)
    _xfer(w, th0)
    return r


def lessons(w: World, *a, **k):  # noqa: F811
    if not XFER:
        return _lessons_direct(w, *a, **k)
    th0 = w.theta.copy()
    r = _lessons_direct(w, *a, **k)
    _xfer(w, th0)
    return r


def _mem_wrap(fn):
    """MEM_SAV / MEM_INTF: wrap a function that makes gains (attempt, lessons, case_lesson, restudy); off, it is fn."""
    def wrapped(w: World, *a, **k):
        if not (MEM_SAV or MEM_INTF):
            return fn(w, *a, **k)
        th0, pk0 = w.theta.copy(), w.peak.copy()
        r = fn(w, *a, **k)
        _mem_gain(w, th0, pk0)
        return r
    wrapped.__name__, wrapped.__doc__ = fn.__name__, fn.__doc__
    return wrapped


attempt, lessons, case_lesson, restudy = (_mem_wrap(attempt), _mem_wrap(lessons), _mem_wrap(case_lesson),  # noqa: F811
                                          _mem_wrap(restudy))


# ---- G9: the shared level (diag/g9_memory.py)
def _g9_init(w: World):
    if getattr(w, 'g9_G', None) is not None:
        return
    _check_memory_config()  # build() checks it too; here again for a switch set after the build
    n, kk = w.theta.shape
    w.g9_G, w.g9_ret = np.zeros((n, kk)), np.ones((n, kk))
    w.g9_clk, w.g9_cday = np.zeros(n), np.full(n, -1)
    w.g9_dbar = w.delta_item[:K * ITEMS_PER_COMP].reshape(K, ITEMS_PER_COMP).mean(1)
    if G9_DL:
        w.dl_n, w.dl_last, w.dl_top = np.zeros((n, kk)), np.full((n, kk), -np.inf), w.theta.copy()
    if G9_CONS:
        w.cons_day, w.cons_cal = np.full((n, kk), -1), None
        w.cons_c = np.zeros((n, kk))  # DOL's c (G9_CONS 3)
    _G9_FORMS[G9]['init'](w)


def _g9_dl_floor(w: World, i=None, k=None):
    """G9_DL: the permanent level theta0 + phi (top - theta0) (all learners and components, or the pairs i, k)."""
    if i is None:
        n, top, t0 = w.dl_n, w.dl_top, w.theta0
    else:
        n, top, t0 = w.dl_n[i, k], w.dl_top[i, k], w.theta0[i, k]
    phi = 1.0 - (1.0 - G9_DL_PHI) ** np.maximum(n - 1.0, 0.0)
    return t0 + phi * np.maximum(top - t0, 0.0)


def _g9_dl_mark(w: World, i, k, cal):
    """G9_DL: count a session where this event is at least G9_DL_GAP days after the last counted one; keep the top."""
    new = cal >= w.dl_last[i, k] + G9_DL_GAP
    w.dl_n[i[new], k[new]] += 1.0  # (learner, component) pairs repeated in one call are one session (assignment)
    w.dl_last[i[new], k[new]] = cal
    w.dl_top[i, k] = np.maximum(w.dl_top[i, k], w.theta[i, k])


def _g9_tick(w: World, i, cal):
    """Each learner's seconds within the day (F2's psychological time); reset on a new day."""
    i = np.unique(i)
    new = w.g9_cday[i] != cal
    w.g9_clk[i[new]] = 0.0
    w.g9_cday[i] = cal
    w.g9_clk[i] += G9_EV_S


def _g9_set_ret(w: World, i, k, new):
    """Move ret to new, moving theta by G x the change (a rise is capped at the limit; a fall stops at theta0)."""
    d = w.g9_G[i, k] * (new - w.g9_ret[i, k])
    th = w.theta[i, k]
    lo = w.theta0[i, k] if not G9_DL else np.maximum(w.theta0[i, k], _g9_dl_floor(w, i, k))
    w.theta[i, k] = np.where(d >= 0, th + np.minimum(d, np.maximum(w.limit()[i, k] - th, 0)),
                             np.maximum(th + d, np.minimum(th, lo)))
    w.g9_ret[i, k] = new


def _g9_event(w: World, i, k, kind, R, cal):
    """kind 1 successful retrieval, 0 failed retrieval followed by the answer, 2 study; R retrieval strength."""
    if not len(i):
        return
    _g9_init(w)
    _g9_set_ret(w, i, k, _G9_FORMS[G9]['event'](w, i, k, np.asarray(kind), np.asarray(R, float), cal))
    if G9_DL:
        _g9_dl_mark(w, i, k, cal)
    if G9_CONS == 2:
        _g9_cons_retr(w, i, k, np.asarray(kind), cal)
    if G9_CONS == 3:
        _g9_cons_dol_mark(w, i, k)


def _g9_add(w: World, i, k, dg):
    up = dg > 0
    if up.any():
        _g9_init(w)
        i, k = i[up], k[up]
        share = 1.0 - G9_TT_RHO if G9_TT == 2 else 1.0  # G9_TT 2: the durable share never enters the labile trace
        w.g9_G[i, k] += share * dg[up] / np.maximum(w.g9_ret[i, k], 1e-6)
        if G9_DL:
            w.dl_top[i, k] = np.maximum(w.dl_top[i, k], w.theta[i, k])
        if G9_CONS == 3:
            _g9_cons_dol_mark(w, i, k)


def _g9_decay(w: World, cal):
    if getattr(w, 'g9_G', None) is None:
        return
    i, k = np.nonzero(w.g9_G > 0)
    if not len(i):
        if G9_CONS:
            w.cons_cal = _cons_night(cal) if w.cons_cal is None else max(w.cons_cal, _cons_night(cal))
        return
    new = np.minimum(w.g9_ret[i, k], _G9_FORMS[G9]['ret'](w, i, k, cal))
    if G9_TT == 1:
        _g9_tt_chain(w, i, k, new)
    elif G9_CONS in (3, 4):
        _g9_cons_fall(w, i, k, new)
    else:
        _g9_set_ret(w, i, k, new)
    if G9_CONS == 1:
        nights = 0 if w.cons_cal is None else max(_cons_night(cal) - w.cons_cal, 0)
        if nights:
            G = w.g9_G[i, k].copy()
            rp = np.minimum(1.0, _G9_FORMS[G9]['ret'](w, i, k, w.cons_cal))
            for j in range(1, nights + 1):
                rj = np.minimum(1.0, _G9_FORMS[G9]['ret'](w, i, k, w.cons_cal + j))
                # the night's transfer raises theta by T (1 - rj); at most the night's labile fall G (rp - rj), so
                # consolidation can hold a fading trace but never make it more retrievable than the night before
                cap = np.where(rj < 1.0, (rp - rj) / np.maximum(1.0 - rj, 1e-12), np.inf)
                G -= G * np.minimum(G9_CONS_K * rj, cap)
                rp = rj
            _g9_cons_move(w, i, k, w.g9_G[i, k] - G)
    if G9_CONS:
        w.cons_cal = _cons_night(cal) if w.cons_cal is None else max(w.cons_cal, _cons_night(cal))


def _cons_night(cal):
    """G9_CONS's calendar day: the whole day of cal (some readouts pass a time within the day)."""
    return int(np.floor(cal))


def _g9_cons_move(w: World, i, k, T):
    """G9_CONS: move T of latent labile strength into the durable part (theta rises by T x (1 - ret))."""
    T = np.clip(T, 0.0, w.g9_G[i, k])
    th = w.theta[i, k]
    w.theta[i, k] = th + np.minimum(T * (1.0 - w.g9_ret[i, k]), np.maximum(w.limit()[i, k] - th, 0.0))
    w.g9_G[i, k] = w.g9_G[i, k] - T


def _g9_cons_dol_mark(w: World, i, k):
    """G9_CONS 3 (DOL): the degree of learning, c = min(1, K x theta / limit), read where learning happens (after each G9
    event and each gain) and held until the next, so the falls between them share one c."""
    w.cons_c[i, k] = np.minimum(1.0, G9_CONS_K * w.theta[i, k] / np.maximum(w.limit()[i, k], 1e-9))


def _g9_cons_fall(w: World, i, k, new):
    """G9_CONS 3, 4: ret falls to new as M1's; a share c of the fall moves to the durable part as it falls, dG = c G dret,
    with c fixed between events (DOL: c = min(1, K x theta / limit), the degree of learning at the last event or gain,
    _g9_cons_dol_mark; CHAINC: c = min(1, K x S)). Over the step the latent amount moved is T = G (1 - exp(-c (ret -
    new))), the exact solution: the result does not depend on how often decay_to is called, and with c <= 1 theta never
    rises as ret falls. (T = c x G x (ret - new), as first built, moved the whole step's fall at the step's final ret, so a
    readout calling decay_to once per gap kept more than one calling it daily, and the kept share could rise with the gap.
    DOL then read theta at each step's start, so its c fell with every step: a readout calling decay_to daily moved less
    than one calling it once per gap. theta falls with the component decay as well as with ret, and the two together have
    no closed form, so c is the degree of learning reached, not the level left.)"""
    fall = np.maximum(w.g9_ret[i, k] - new, 0.0)
    c = w.cons_c[i, k] if G9_CONS == 3 else np.minimum(1.0, G9_CONS_K * w.g9_S[i, k])
    T = w.g9_G[i, k] * -np.expm1(-c * fall)
    _g9_set_ret(w, i, k, new)  # the fall first, then the move at the new ret (the same sum, clipped at the limit less)
    _g9_cons_move(w, i, k, T)


def _g9_cons_retr(w: World, i, k, kind, cal):
    """G9_CONS 2: the first successful retrieval of a (learner, component) on a calendar day moves K x G (ret is 1 after
    the event, so theta does not move; the moved part no longer decays with ret)."""
    s_ = kind == 1
    i, k = i[s_], k[s_]
    if not len(i):
        return
    ik = np.unique(np.stack([i, k]), axis=1)
    i, k = ik[0], ik[1]
    cal = _cons_night(cal)
    new = w.cons_day[i, k] != cal
    i, k = i[new], k[new]
    w.cons_day[i, k] = cal
    _g9_cons_move(w, i, k, G9_CONS_K * w.g9_G[i, k])


def _g9_tt_chain(w: World, i, k, new):
    """G9_TT 1: ret falls to new, and theta falls by (1 - c) of G x the fall, c = min(1, G9_TT_MU x S); the share c stays
    as durable gain (theta - G x ret rises by it). The fall stops at theta0, as in _g9_set_ret."""
    c = np.minimum(1.0, G9_TT_MU * w.g9_S[i, k])
    d = (1.0 - c) * w.g9_G[i, k] * (new - w.g9_ret[i, k])
    th = w.theta[i, k]
    lo = w.theta0[i, k] if not G9_DL else np.maximum(w.theta0[i, k], _g9_dl_floor(w, i, k))
    w.theta[i, k] = np.maximum(th + d, np.minimum(th, lo))
    w.g9_ret[i, k] = new


def _g9_study(w: World, th0, g9_kind=2):
    """After a study (lesson, restudy): an event at the component's expected correctness, then its gains."""
    dg = w.theta - th0
    i, k = np.nonzero(dg > 0)
    if not len(i):
        return
    _g9_init(w)
    R = 1 / (1 + np.exp(-(ability(th0[i, k]) - w.g9_dbar[k])))
    cal = calendar(w.day)
    _g9_event(w, i, k, np.full(len(i), g9_kind), R, cal)
    _g9_add(w, i, k, dg[i, k])
    _g9_tick(w, i, cal)


def _g9_wrap(fn, g9_kind=2):
    def wrapped(w: World, *a, **k):
        if not G9:
            return fn(w, *a, **k)
        th0 = w.theta.copy()
        r = fn(w, *a, **k)
        _g9_study(w, th0, g9_kind)
        return r
    wrapped.__name__, wrapped.__doc__ = fn.__name__, fn.__doc__
    return wrapped


# ---- Row 56 (diag/vbc_55_57.py; NOT REGISTERED, 0.0 = off = HEAD): a failed retrieval attempt potentiates the
# next study of that component the same day (Kornell, Hays & Bjork 2009; Richland, Kornell & Kao 2009).
R56_POT = 0.11248  # release base (D0010), world default since row 404 (D0026); 0.0 = off. The study's gain x (1 + R56_POT); on at 0.317 (row 83,: the mean of Richland, Kornell &
# Kao 2009 Exps 1-5, equal time; diag/SOURCE-CHECKS.md), range 0-0.429; the first rule's 0.331 mixed in a
# Kornell et al. 2009 experiment whose test trials had more time


def _r56_mark(w: World, i, k, cal):
    if getattr(w, 'r56_day', None) is None:
        w.r56_day = np.full(w.theta.shape, -1)
    w.r56_day[i, k] = cal


def _r56_apply(w: World, th0):
    """After a study: a marked learner and component (a failed attempt today) gains R56_POT times the study's own
    gain more (capped at the limit); the mark is used up."""
    if getattr(w, 'r56_day', None) is None:
        return
    pot = (w.r56_day == calendar(w.day)) & (w.theta > th0)
    if not pot.any():
        return
    i, k = np.nonzero(pot)
    th = w.theta[i, k]
    w.theta[i, k] = np.minimum(th + R56_POT * (th - th0[i, k]), np.maximum(w.limit()[i, k], th))
    w.r56_day[i, k] = -1


def _r56_wrap(fn):
    def wrapped(w: World, *a, **k):
        if not R56_POT:
            return fn(w, *a, **k)
        th0 = w.theta.copy()
        r = fn(w, *a, **k)
        _r56_apply(w, th0)
        return r
    wrapped.__name__, wrapped.__doc__ = fn.__name__, fn.__doc__
    return wrapped


lessons, case_lesson, restudy = _r56_wrap(lessons), _r56_wrap(case_lesson), _r56_wrap(restudy)  # noqa: F811
lessons, case_lesson, restudy = _g9_wrap(lessons), _g9_wrap(case_lesson), _g9_wrap(restudy, 3)  # noqa: F811 (3: a restudy pass)
_G9_FORMS = {}
# ---- G9 forms
# F1: storage vs retrieval strength (Bjork & Bjork 1992; constants by diag/g9_memory.py's rule)
def _g9_f1_init(w):
    w.g9_ss, w.g9_tev = np.zeros_like(w.theta), np.zeros_like(w.theta)


def _g9_f1_ret(w, i, k, cal):
    return np.exp(-np.maximum(cal - w.g9_tev[i, k], 0) / (G9_T1 * (1 + w.g9_ss[i, k])))


def _g9_f1_event(w, i, k, kind, R, cal):
    if G9_F1_BLOCK or G9_F1_SESS or G9_F1_RTRACE:
        R, wt = _g9_f1_scale(w, i, k, kind, R, cal)
        ar, as_ = (G9_R102_AR, G9_R102_AS) if G9_R102 else (G9_AR, G9_AS)
        np.add.at(w.g9_ss, (i, k), wt * np.where(kind == 1, ar, as_) * np.clip(1 - R, 0, 1))
    else:
        np.add.at(w.g9_ss, (i, k), np.where(kind == 1, G9_AR, G9_AS) * np.clip(1 - R, 0, 1))
    w.g9_tev[i, k] = cal
    return np.ones(len(i))


def _g9_f1_scale(w, i, k, kind, R, cal):
    """Row 58 (diag/g9_f1_timescale.py): (c) R on the trace; (a) an attempt or restudy pass (kind 0, 1, 3) adds
    1 / G9_F1_BLOCK of a period's storage, a lesson (kind 2) one period; (b) only the first G9_F1_SESS events per
    learner, component and day add storage (repeated pairs within one call are counted as one)."""
    if getattr(w, 'g9_seen', None) is None:
        w.g9_seen, w.g9_nday = np.zeros(w.theta.shape, bool), np.zeros(w.theta.shape)
        w.g9_dday = np.full(w.theta.shape, -1)
    if G9_F1_RTRACE:
        R = np.where(w.g9_seen[i, k], G9_F1_RBAR * w.g9_ret[i, k], 0.0)
    w.g9_seen[i, k] = True
    wt = np.where(kind == 2, 1.0, 1.0 / G9_F1_BLOCK) if G9_F1_BLOCK else np.ones(len(i))
    if G9_F1_SESS:
        new = w.g9_dday[i, k] != cal
        w.g9_nday[i[new], k[new]] = 0
        w.g9_dday[i, k] = cal
        wt = wt * (w.g9_nday[i, k] < G9_F1_SESS)
        np.add.at(w.g9_nday, (i, k), 1)
    return R, wt


_G9_FORMS[1] = {'init': _g9_f1_init, 'ret': _g9_f1_ret, 'event': _g9_f1_event}


# M1: multiplicative stability (G9 5; D0062). Per learner and component, ret(t) = exp(-(t - t_ev) / S). The first
# successful retrieval sets S = max(S, G9_M1_S1); a later success multiplies S by 1 + (m - 1)(1 - R) / (1 - e^-1), R the
# trace's ret at the event, so a review at full retrievability adds nothing and one at R = e^-1 multiplies S by m; a
# failure followed by the answer, a lesson or a restudy pass (kinds 0, 2, 3) adds F1's study storage,
# S = S0 + G9_T1 x G9_R102_AS x (1 - R), S0 = S once the trace has an event, else G9_T1. Every event sets ret to 1.
# Repeated (learner, component) pairs inside one call take the last assignment (attempt()'s np.add.at case).
def _g9_m1_init(w):
    sh = w.theta.shape
    w.g9_S, w.g9_tev = np.full(sh, G9_T1), np.zeros(sh)
    w.g9_seen, w.g9_succ = np.zeros(sh, bool), np.zeros(sh, bool)


def _g9_m1_ret(w, i, k, cal):
    return np.exp(-np.maximum(cal - w.g9_tev[i, k], 0) / np.maximum(w.g9_S[i, k], 1e-9))


def _g9_m1_event(w, i, k, kind, R, cal):
    kind = np.broadcast_to(np.asarray(kind), (len(i),))
    seen, S = w.g9_seen[i, k], w.g9_S[i, k]
    Rt = np.where(seen, np.exp(-np.maximum(cal - w.g9_tev[i, k], 0) / np.maximum(S, 1e-9)), 0.0)
    sinc = 1 + (G9_M1_M - 1) * (1 - Rt) / (1 - np.exp(-1.0))
    succ = kind == 1
    first = succ & ~w.g9_succ[i, k]
    study = np.where(seen, S, G9_T1) + G9_T1 * G9_R102_AS * (1 - Rt)
    if G9_M1_FB > 0:
        fb = np.where(seen, S, G9_T1) * (1 + (G9_M1_FB - 1) * (1 - Rt) / (1 - np.exp(-1.0)))
        study = np.where(kind == 0, fb, study)
    w.g9_S[i, k] = np.where(first, np.maximum(S, G9_M1_S1), np.where(succ, S * sinc, study))
    w.g9_succ[i, k] = w.g9_succ[i, k] | succ
    w.g9_seen[i, k] = True
    w.g9_tev[i, k] = cal
    return np.ones(len(i))


_G9_FORMS[5] = {'init': _g9_m1_init, 'ret': _g9_m1_ret, 'event': _g9_m1_event}




apply_overrides(globals())
_check_effort_state()
if STATE_HL_SHORT < 0:  # a negative half-life would make phi > 1 (an exploding state)
    raise ValueError(f"STATE_HL_SHORT must be >= 0 (0 = off), got {STATE_HL_SHORT}")
