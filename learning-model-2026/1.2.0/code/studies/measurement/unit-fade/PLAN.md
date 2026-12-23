# Plan: unit-fade (QUEUE 12f'(4d), rescoped 18 Dec 2026)

Written before any code was run on answers. The registration (`fade.py` docstring) is the record; this note carries
the triage the coordinator's order asks for (docs/notes/KTL-BACKLOG-STRATEGY-2026-12-18.md, §2a row 12f'(4d), §2c item 7).

## Question (rescoped)

Not the store architecture. On spent XES3G5M TRAIN (a development reading), does the predictive weight of a learner's
own-unit state, read before a gap, on their first attempts at NEW items of that unit after the gap fall with the length
of the gap? Targets are transfer-future's distance-0 targets (`studies/measurement/transfer-future/`, family (4)):
gap >= 24 h, the unit answered before the gap, >= 20 answers before it; 274,811 targets, about 7,300 learners. That
study's reported contrast (coefficient .68 at 24-168 h, .32 at >= 7 days) is the lead, not evidence: this registration
reads a single gap slope with its own floor.

## Cell of the observability map (`studies/simulation/knowledge-topology-lab/OBSERVABILITY-MAP.md`)

- **Y2** forgetting (h vs none): SEPARABLE on a delayed probe at short half-lives (h 60 days, n* 208-508), NOT at
  h >= 195. This design is a delayed probe on new items, so it sits in Y2's separable part only for short half-lives.
  The verdict wording says so, and the floor states the half-life it detects at this n. XES3G5M's gaps are short (D0
  targets: median 6.8 days, 90% under 15 days, 99% under 42 days, counted from timestamps only), so the detectable
  half-life is expected to be shorter than Y2's 60 days.
- **O1** durable level vs item trace: delayed answers on new items separate them (NOVEL design); the log alone ties.
  Every target here is a first attempt on a new item after a gap of a day or more, so an item trace cannot carry the
  weight and a session-transient state cannot cross the gap (transfer-future's TRACE floor arm read null).

## Triage

**(a) Observable?** Same-law pairs and what this channel separates:
1. *Serial vs parallel memory stores* (map C3, C3-FULL, O1): **not separated** by outcome-only data. This study makes
   no store-architecture claim; no verdict is registered on it (dropped by the coordinator's order).
2. *Durable gain vs item trace* (O1): **separated** by the channel (new items after a gap), as in transfer-future.
3. *Fade of unit state toward the learner's level vs a mean-reverting refresh of unit state (state replaced, not lost)*:
   both lower the weight of a pre-gap snapshot by the same factor; **tied** on this channel. The verdict is therefore
   worded as the fading of the snapshot's information, not as absolute forgetting of the
   unit. No verdict is registered on the distinction, so nothing is declared UNANSWERABLE for it; it goes to the
   backlog line below only if a reader needs it.
4. *Fade vs heterogeneity* (learners who take long gaps carry less unit-specific state, no fade at all): would mimic a
   slope across learners. The slope is identified within learner (a Mundlak term, the learner's mean gap x state) and
   the floor holds a HET world (no fade, unit-state spread falling with the learner's typical gap) that must read null.
5. *Fade vs pre-gap contamination* (a session-transient state in the snapshot when the unit was answered just before
   the gap): the snapshot age before the gap enters as its own interaction; every floor world carries a transient state.
6. *Fade with h above the floor's detectable half-life vs no fade*: tied at this n by construction. Not UNANSWERABLE:
   the fail verdict names the half-life above which fade is not excluded ("FADE NOT DETECTED ... ABOVE H* DAYS").
   If the floor detects no half-life at all (DECAY-7 under 8 of 10), the verdict reads UNANSWERABLE: FLOOR, and a
   `data-request` issue asks for a corpus with long gaps on new items (Junyi 2015 or EdNet; 12f'(4b)).

**(b) Decision relevance.** Reported, not a verdict: on the reading data, with the fitted half-life (or, if fade is
not detected, the shortest half-life the interval allows), how many of the learners' return episodes would change the
weakest-unit review choice (argmin of predicted unit standing, with and without fade), and how many (episode, unit)
review flags (lowest quartile of standing) flip.

**(c) Already answered?** Checked:
- `studies/models/forgetting-timescales/` (12 Dec): on XES3G5M, NO SLOW DECLINE WITH ABSENCE at the learner level
  (D_A -.0042 [-.0083, -.0001]); the slow part rides the item trace. That is the learner's level after absence, on
  re-attempts. This study reads the unit-specific deviation's weight on new items. Not answered there; the two together
  say whether absence moves the level (no) and whether it erodes unit-specific information (this study).
- `studies/learners/neighbour-gap/` and QUEUE 12f'(gap-d) (neighbour weight vs time since met): the same question at
  distance 1, queued; this study's instrument is built so 12f'(gap-d) can reuse it.
- `studies/learners/stage-dynamics/`, `studies/identifiability/paired-worlds/`: design rules only (paired-worlds' NOVEL
  channel is used here). `lag-forgetting(-v2)`: prerequisite-drop decay, a different estimand; XES3G5M UNANSWERABLE on
  positivity there.
- Lab bundles (`studies/simulation/knowledge-topology-lab/` dyn/, osse/; `docs/notes/knowledge-topology-lab-*`): Y2 and
  O1 are simulation rows (separability), not readings on data. Nothing reads this slope on XES3G5M.

## Design in one paragraph

Logistic model on the D0 targets: transfer-future's distance-0 base (g, item logit, log answers, log gap, session
position, log answers on the unit, log hours from its last answer to the gap) plus X0 (the unit's deviation before the
gap), X0 x gap days (capped at 45, centred), and nuisance interactions X0 x the learner's mean gap (Mundlak), X0 x
log answers on the unit and X0 x log pre-gap recency. Learner-clustered sandwich intervals. Fade rate k = -gamma/beta
(per day at the mean gap), half-life ln 2 / k. Floor on synthetic answers over the real exposure (no LearnerSim, so
the decay_to clock bug does not apply): NULL-G, NODECAY, HET, and DECAY-h at h 7, 15, 30, 60, 120 days, 10 worlds each
on fresh seeds; the unit-state size calibrated on spent seeds to the reported short-gap weight (.68).

## Order

Plan (this note) -> formal screen and feasibility committed -> registration commit -> floor (fresh seeds) -> the
reading, once -> README, study.yaml observed block, QUEUE STATUS. TRAIN only; TEST, held-out and sealed are never opened.
