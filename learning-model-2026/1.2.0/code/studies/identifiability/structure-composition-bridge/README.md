# structure-composition-bridge ((h8d)'s corpus arm, KDD Bridge 2008-09 half A, traced skills)

**Asked.** The parent study (`../structure-composition/`, floor passed at m = 4) showed that answers on unseen skill
combinations can tell associative from composable learners, and date a switch between them, in LearnerSim's
composability worlds. Here: on the learners of KDD Cup Bridge to Algebra 2008-09 half A whose traced-skill log holds an
unseen skill set (every part answered alone before, the set never), do first attempts read as associative, composable
or a switch? The docstring of `sc_bridge.py` is the registration and the primary record.

**Standing.** Development evidence only: half A was spent by flight 3 (R1171); under R1173 a re-read is development
and regression evidence, logged in `holdout.yaml`'s use_log, never confirmatory. No unspent corpus can confirm it now:
Algebra I 2006-07 (outcomes unread for this question, but both parts spent, R0200, R0510) and XES3G5M (R0534) are
development material; Bridge 2008-09 half B (sealed, no reading named) and KDD Algebra 2008-09 (untouched, kept unopened
since 14 Dec) are not opened. (h8d) is declared in `holdout.yaml` as a secondary measure of whichever registered reading
first opens either, with a floor on that corpus's own layout committed before it opens.

**Files.** `bridge_stream.py` streams half A through `flight3_loader.load_half_a` (layout first; the outcome only after
a committed passing floor, with the layout's sha256 checked); `sc_bridge.py` replays the floor worlds on the corpus's
own rows and computes the parent's statistics generalised to skill sets of any size; `register.py` writes
`out/layout.json`, `out/plants.json` (spent seeds 9001-9005) and `out/feasibility.json`; `sc_formal.py` the formal
screen. Raw arrays stay in the scratchpad.

## Registration (18 Dec 2026)

Layout (`out/layout.json`, no outcome): 5,677,512 traced-skill rows, 2,956 learners, 804 skills, 958 skill sets; the
analysis population is the 1,106 learners with at least one probe (4,236,837 rows, 8,088 probes, 7 a learner at the
median). Probes come late: d (distinct multi-skill sets met before) at probes has percentiles 14 (5th), 27 (25th), 32
(50th), 40 (75th), 117 (95th), so switch worlds sit at n* 24, 32, 40 and the onset grid is 14..50 by 2 plus 60-120.

Worlds: the parent's W1, W1t, W2, W3 (n* 24/32/40), W4, W5, W6, replayed on the corpus rows, plus two corpus mimics:
W7 (associative, each set's difficulty inherited from its parts; must not read COMPOSES or SWITCHES) and W8 (a composer
with a .5-logit cost on every first encounter; must not read ASSOCIATES). Constants re-fixed on the spent plants before
any fresh seed: LR_CRIT 150 (non-switch worlds reach 78.5 here), SLOPE_MAX .30 (W8 read ASSOCIATES at the parent's .60);
GAP_MAX .40 and CONT_MAX .30 kept. Every plant then reads its expected verdict (5 of 5 in every world). Formal screen:
`_sim` equals a LearnerSim-function reference to 2e-16, LearnerSim's invariant tests pass at ede3e70, Z3 regions as
the parent. Identifiability (version 2, n 1,106): W1/W2 tie on seen sets and separate on unseen ones (seen-only arm
UNANSWERABLE as declared); W8/W1t and W3-32/W4 separate.

Floor: fresh seeds 20261219001-040, every world; each core world right in 36 of 40, each mimic in 36 of 40.

## Amendment 1 (18 Dec 2026, before any fresh seed and before any outcome)

From the knowledge topology lab's screen of this read (`studies/simulation/knowledge-topology-lab/SCREEN.md`, (h8d)
rows) and its map cells D1, Y3, G1/G3 (`OBSERVABILITY-MAP.md`) and R1b/R1c (`OBSERVABILITY-MAP-ROWS.md`): the primary
reading now takes each component's state at the moment of the first attempt from a learner model (additive factors on
single answers, every earlier answer carrying the skill counted, so combination attempts teach), reads first attempts
only (no repeat is pooled: S2 becomes S2A, the first attempts' deficit against the composed prediction), and stays at KC
level. The registered static reading is reported beside it as the rival. On spent seeds 9001-9005 every world reads its
expected primary verdict 5 of 5 with the constants unchanged (`out/plants-a1.json`); W8, a composer with a
first-encounter cost, reads COMPOSES under the primary where the static rival read NOT SEPARATED. No mastery claim is
issued, so `claim_record` has nothing to issue. Details: `sc_bridge.py` docstring, AMENDMENT 1.

## Floor (18 Dec 2026)

`out/floor.json` (tallied by `floor_summary.py` under the registered rule; per-seed files in `out/floor/`): fresh seeds
20261219001-040, LearnerSim dev f36689e (contains #545, ede3e70), on the layout re-streamed with the registered sha256
(49fa881c...). **FLOOR PASSES: core and mimics.** The primary (amendment 1) verdict is right in 40 of 40 seeds in all
11 worlds: W1, W1t, W4, W5, W6 ASSOCIATES; W2 COMPOSES; W3 SWITCHES at n* 24, 32 and 40 within 25%; W7 (inherited
difficulty) never COMPOSES or SWITCHES; W8 (first-encounter cost) never ASSOCIATES. No rerun was used. The static rival
passes too (W2 36 of 40, W3-24 39, the rest 40).

## Reading (18 Dec 2026, once)

`bridge_stream.py --read` after the floor was committed (3a3cf5f64): checks passed and the layout was equal to the
floor's. Then `sc_bridge.py --read` and `read_extras.py` (the reported extras, committed with the floor). Everything is
in `out/reading.json`. 1,106 learners, 8,088 probes (first attempts at an unseen skill set).

| reading | verdict | composition slope | unseen deficit | onset |
|---|---|---|---|---|
| primary (amendment 1: state at the attempt, first attempts only) | **COMPOSES** | S1A +0.25 [+0.14, +0.36] | S2A **+0.49** [+0.43, +0.55] | LR3A 65 (< 150), JUMP_A −0.89: no switch |
| rival (registered static reading) | **COMPOSES** | S1 +0.27 [+0.20, +0.34] | S2 +0.01 [−0.05, +0.06] | LR3 55 (< 150): no switch |
| seen combinations only | **UNANSWERABLE: seen-item channel ties associative and compositional worlds** (declared at registration) | | | |

Intervals are 95% Wald (S2A learner-clustered). Signs were checked: S1 > 0 and S2 ≥ −.40 are COMPOSES's conditions; the
switch condition (JUMP > 0) fails in the primary reading. On learners with at least 4 probes (937; the map's separable
cell), the primary reading gives the same: COMPOSES, S1A +0.27 [+0.16, +0.38], S2A +0.48 [+0.43, +0.54].

**What the verdict says, and what it does not.** There is no unseen-combination deficit on these learners: their first
attempts at skill sets never met are not worse than their components predict, which is what an associative learner
would show (associative worlds read S2A −1.4 to −2.0 on this layout). That is the registered COMPOSES. But the corpus
sits **above every floor world on S2A**, and outside the composer worlds (W2, W8) on both statistics; on the slope alone
W7 (0.155 to 1.024) and W3-40 (−0.210 to 0.961) span it. Its slope
(+0.25) is about a quarter of the composer world's (W2: 0.93 to 1.18 over 40 seeds). Its S2A (+0.49) is not by itself
the departure from the product, since W2, which follows the product, reads S2A +0.207 to +0.330 on this layout; the
corpus's lower end (+0.431) is above W2's highest. (Corrected 18 Dec, corrections-1.2.0-cards-28; it said "outside
every floor world on both statistics". Corrected again 18 Dec, corrections-1.2.0-cards-29: it then added "so only the
pair places it outside every world", but S2A alone places it outside every world.) Development evidence only: half A is spent (R1171, R1173).

**Separate finding (scoped, its own verdict; CLAUDE.md, 10 Dec rule).** ON UNSEEN SKILL SETS THE CORPUS DID NOT
FOLLOW THE PRODUCT OF THEIR PARTS: S2A +0.49 [+0.43, +0.55] has its lower end above the product world W2's highest
reading (+0.330), and S1A +0.25 [+0.14, +0.36] lies below W2's range (0.93 to 1.18). A positive S2A by itself does not
separate them, since W2 also reads above zero (+0.207 to +0.330); the comparison with W2 is what places the corpus
outside the product world, and only for first attempts on traced-skill sets in this corpus. Candidate causes, none tested here: traced skills that overlap or are partly redundant within a step
(a compensatory or min-like law), the tutor's scaffolding of multi-skill steps, and attenuation of x_m by estimation
error (the floor worlds use the same estimator and keep slopes near 1, so attenuation alone is unlikely). Queued as a
composition-law rival study on spent data (QUEUE (h8d), follow-ups).

## Triage checks

(a) **Same-law pair and mimics.** W1 and W2 tie on seen sets (identifiability screen, version 2, n 1,106), so the
seen-only arm stays UNANSWERABLE as declared (studies/UNANSWERABLE-ISSUES.md; issue #61). The mimics are separated on
the unseen channel: W7 (inherited difficulty) never read COMPOSES or SWITCHES in 40 seeds, so the corpus's COMPOSES is
not explained by part difficulties carried into the sets. W8 (first-encounter cost) never read ASSOCIATES. W4
(learning-rate change), W5 and W6 read ASSOCIATES in 40 of 40, so none of them imitates COMPOSES or a switch.

(b) **Decision relevance (reported, not a verdict).** Suppose E3's claim about a combination took the reading's
structure term (x_m + S2A) instead of the conjunctive product alone (x_m). On the 8,088 probes, the predicted-correct
claim (P ≥ .5) would change on 1,721 (21.3%). The readiness claim (P ≥ .8: the learner is ready for the
combination) would change on 997 (12.3%), across 424 of the 1,106 learners. 99.0% of probes
would move by more than .05 (mean |dP| .105).

(c) **Prior art.** The synthetic arm (`../structure-composition/`, floor passed at m = 4) and the knowledge topology lab
bundles (SCREEN.md (h8d) rows; OBSERVABILITY-MAP.md D1, Y3, G1/G3; OBSERVABILITY-MAP-ROWS.md R1b/R1c) set this design.
The lab's composition-laws study ((h8c), `../composition-laws/`) read COMPOSES UNDER PRODUCT for fitted relation
structures on XES3G5M. That is a different object (relations between KC states, not answers on unseen sets), and it is
not contradicted here.

**Map cells (18 Dec separable-cell rule).** D1 (probes teach: the component state counts combination attempts), Y3
(first attempts only), G1/G3 (per KC), R1b/R1c (separable only where the layout gives ≥ 4 unseen combinations per
learner). 169 of the 1,106 learners have fewer than 4 probes and are **individually UNANSWERABLE**, not null. The
population verdict pools them, and the ≥ 4 sensitivity above agrees with it.

**Data exposure.** Bridge 2008-09 half A only (spent), layout and Correct First Attempt, streamed once for the layout and
once for the read (holdout.yaml use_log). Raw arrays stayed in the scratchpad. Half B (sealed) and KDD Algebra 2008-09
were not opened; (h8d) remains declared as a secondary measure on both. Cost US$0 (local, about 45 minutes of 4 cores).
