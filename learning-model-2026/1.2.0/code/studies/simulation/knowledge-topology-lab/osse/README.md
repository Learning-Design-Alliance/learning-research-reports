# KTL-OSSE: which observation design recovers which target (SIMULATION)

KTL step 2 (handover §6). This is an observing-system simulation experiment in LearnerSim dev d8f9dce, with release
defaults and every switch set only on this study's branches. **Every result here is a SIMULATION result.** It says which
observation designs separate which pairs of LearnerSim worlds. It does not say what any corpus or any learner shows.

## Asked

The budget is equal across designs: 12 answers per learner beyond a shared 24-answer practice log, so every design
costs 36 answers a learner. The question: which observation design separates each target the programme cares about
from a twin world that matches it on the log? The designs:

| design | what it adds |
|---|---|
| `LOG` | the log extended |
| `DELAY` | delayed probes a week on |
| `NOVEL` | never-seen items after practice |
| `PAIRED` | paired unaided/assisted probes |
| `INTEG` | an integrated (composite) task |
| `PREPOST` | probes before and after practice |
| `ORDER` | assigned lesson order |

The targets are five families, each a world A and a twin B:

| family | target | map row | how B differs from A |
|---|---|---|---|
| DUR | durable level vs item trace | C3 | half the practice gain and a stronger item trace |
| ROUTE | independent vs externally routed success | plan §12 E | 30% of A's practice answers come by an unlogged route; B starts higher instead |
| XFER | spillover vs common cause | R5 | B has transfer off and starts with the gain A's transfer produced |
| PRE-DIR | prerequisite direction | C1, R1 | the gate runs c3 → c2 instead of c2 → c3 |
| PRE-GATE | gate form | R1 | compensatory instead of conjunctive (AND) |

The study also asks whether the observability map's predictions hold, and which design is cheapest per target. The
design, the instrument (screen v2's discriminant, `channel_tie(version=2)`), the verdicts and the floor are in
`osse.py`'s docstring, which is the registration.

## Came back

### Map verdict

**THE MAP PREDICTS THE OSSE: 23 OF 27 CALLED CELLS AS CALLED** (pass at 80%). Source: `out/reading.json#/verdicts/MAP`.
Reading seeds 2617-2628: 12 warm worlds of 1,500 learners, paired seed bootstrap with 1,000 draws, 90% intervals.

### Design × target table

Each cell gives the call, MARGIN at n 1500 with its interval, and n* (learners per world at which MARGIN reaches 0,
i.e. the cost) with its interval. The map's call is in brackets. R = RECOVERED, not = NOT RECOVERED. Source:
`out/reading.json#/cells`.

| target | LOG | DELAY | NOVEL | PAIRED | INTEG | PREPOST | ORDER |
|---|---|---|---|---|---|---|---|
| DUR | **R** 13 [7, 20]; n* 569 [427, 779] (TIE ✗) | **R** 15 [8, 21]; 526 [405, 729] (DEPENDS) | **R** 44 [38, 52]; **228 [196, 259]** (SEP ✓) | **R** 36 [30, 46]; **269 [217, 311]** (SEP ✓) | **R** 10 [5, 15]; 673 [513, 929] (SEP ✓) | **R** 26 [18, 35]; 349 [278, 449] (SEP ✓) | — |
| ROUTE | **R** 14 [4, 27]; 535 [339, 1031] (TIE ✗) | **R** 62 [39, 87]; 169 [124, 249] (SEP ✓) | **R** 71 [58, 91]; 149 [120, 179] (SEP ✓) | **R** 58 [46, 75]; 180 [142, 220] (SEP ✓) | **R** 20 [11, 31]; 419 [301, 634] (SEP ✓) | **R** 118 [104, 141]; **94 [79, 105]** (SEP ✓) | — |
| XFER | not −8 [−9, −7] (TIE ✓) | not −9 [−9, −8] (TIE ✓) | not −9 [−9, −8] (TIE ✓) | not −9 [−9, −8] (TIE ✓) | not −6 [−7, −5] (TIE ✓) | **R** 279 [251, 310]; **41 [37, 45]** (SEP ✓) | — |
| PRE-DIR | not −6 [−7, −4] (TIE ✓) | not −7 [−8, −4] (TIE ✓) | not −6 [−7, −4] (TIE ✓) | not −6 [−7, −3] (TIE ✓) | not −6 [−7, −4] (DEPENDS) | not −5 [−6, −3]; n* ≈ 4,200 [2,360, 6,540] (DEPENDS) | not −7 [−8, −6]; n* ≈ 21,500 (SEP ✗) |
| PRE-GATE | not −9 (TIE ✓) | not −9 (TIE ✓) | not −9 (TIE ✓) | not −9 (TIE ✓) | not −9 (DEPENDS) | not −9 (DEPENDS) | not −9 (SEP ✗) |

### Cheapest design per target

Source: `out/reading.json#/cheapest`.
- **DUR**: `NOVEL` or `PAIRED` (n* 228 and 269; the intervals overlap).
- **ROUTE**: `PREPOST` (n* 94 [79, 105]).
- **XFER**: `PREPOST` (n* 41 [37, 45]); it is the only design that recovers XFER.
- **PRE-DIR, PRE-GATE**: NO DESIGN RECOVERS AT N 1500. These are filed as research request #68.

### Which map predictions held and which failed

- **Held (23).**
  - XFER: all five post-practice designs tie. SymPy also finds them TIE-STRUCTURAL: matching every post-practice state
    leaves nothing to read after practice. Only a pre/post contrast sees spillover (R5a, R5c).
  - DUR and ROUTE: every design the map called SEP recovers.
  - PRE-*: every TIE holds.
- **Failed: the two LOG ties (DUR, ROUTE).** The twins were matched on the log on the 2 spent seeds (LOG λ 2.5 and 4.0
  against λ_crit 7.85). On 12 fresh seeds they read λ 21-22, a small margin (n* 535-569). C3's tie was exact in LS-core;
  in full LearnerSim the practice log keeps some durable and route signal. readback-designs found the same: its
  learning pair separated under the practice log. The SymPy tier had called both cells structurally IDENTIFIED, against
  the map; this is recorded in the formal-screen score log.
  - So the map's C3 row stands for LS-core. For full LearnerSim it should read "ties at a tight n; the log separates
    weakly at n ≳ 550".
  - Read the LOG cells as the twin's match failing out of sample, not as the log being a good instrument. The cheapest
    designs are still 2-6 times cheaper.
- **Failed: ORDER for both PRE families.** The map called assigned order the separating design for direction and gate
  form. For PRE-DIR it is the weakest design (λ 1.2, n* about 21,500). For PRE-GATE no design separates at all (λ about
  0): a same-law pair under this protocol. The cause is in LearnerSim d8f9dce: the gate acts only on a lesson's encoding
  anchor. At the warm state the two prerequisites sit at similar levels, so AND and compensatory anchors nearly coincide,
  and direction moves one lesson's anchor per component. The map's R1 rows are exact on their kernel; in LearnerSim the
  gate is too weak for 1,500 learners. The research request (#68) and two backlog rows name the experiments that would
  pull the prerequisites apart.

### Secondary (SA, declared): the static reading is detectably wrong

A is compared with AS, the same world with probes that do not teach. Every probe design separates them in every family
(margins +18 to +435). LOG and ORDER do not, because they add no probe. So a reading that treats the probes as pure
measurement is wrong about the law it reads, which is the dx/ finding (rows D1-D2) at LearnerSim scale. Every reading
here is state-aware: both laws were simulated with the probes acting. Source: `out/reading.json#/static_misfit`.

### Floor and checks (spent seeds 0, 1)

The floor is in `out/floor-r1.json`, after repair R1:
- FL-PLANT: 32 of 32 cells RECOVERED, with item difficulty +1.5 logit on every item the family touches;
- FL-NULL: 0 of 32 cells RECOVERED, with A on another random stream;
- FL-SCREEN: the instrument's tie call equals `channel_tie(version=2)`'s on 60 of 60 cells.

The feasibility record (`out/feasibility.json`) passes. The formal screen (`formal.py`; calls committed before any
design result) scored 23 right and 4 wrong of 27, inputs matched.

## Deviations and repairs, all disclosed in the docstring

1. **Twin calibration rule.** The rule was amended before the floor, from "smallest LOG λ" to the TIE_BAND parsimony
   rule. The first rule picked noise-level differences.
2. **Floor plant.** A plant of .20 logit moved practice accuracy by only .007, because item difficulty enters only the
   logistic part of `respond()`, gated by `known()`. A plant sweep on spent seed 0 set 1.5 logit, before registration.
3. **Repair R1: the bootstrap was unpaired.** It resampled A's and B's seeds (learners on the floor) independently,
   although A and B branch from the same warm worlds and learners. This inflated every interval, and the first reading
   read MAP 10 of 27. Paired resampling was checked on the spent floor, registered (commit "repair R1") and then read
   once. The first reading is kept as superseded (`out/reading-cells-superseded-r0.json`,
   `out/reading-superseded-r0.json`). The point estimates are the same in both readings; only the intervals changed.
4. **Launch logistics.** The reading runs were split into launches of 4 seeds, and each warm world is built once per
   seed. A temp-file race between workers crashed the first launch; no result was affected.

## Data and research requests (generic data requirements; Lazuli instrumentation is out of scope)

| target | design | corpora that could supply it | filed |
|---|---|---|---|
| DUR, ROUTE | `NOVEL`: unaided never-seen items of practised skills after practice; `PREPOST`: unaided pretest at the cold point; `PAIRED`: a few hundred learners per skill | tutored practice followed by an untutored test on new items, with a pretest: the shape of EDM Cup's unit tests, at larger scale | added to **#62** (comment, 18 Dec) |
| XFER | unaided pre/post probes on **untaught neighbour** skills around a practice block | tutor studies with pre/post tests spanning untaught units (DataShop), curriculum trials testing adjacent topics | **#67** (data-request) |
| PRE-DIR | randomised topic order with pre/post probes on both topics, thousands per arm | none open: order is not assigned in observational logs | **#68** (research-request); backlog row |
| PRE-GATE | one prerequisite taught at random, then the dependant probed unaided | none open | **#68**; backlog row |

## Limits

- These are simulated laws under one LearnerSim commit and one protocol: a 4-session practice phase from day 50 and 12
  probe answers.
- n* is a simulated cost in learners per world, not a power analysis for a corpus with its own noise.
- The twins were matched on the log on 2 seeds, and two did not hold out of sample (see above).
- PRE-* are read under `PREREQ_GATE` on. At its release default (off) there is no gate to recover.
- The probes teach, as LearnerSim's attempts do, and both worlds are simulated with them acting.
- Follow-ons are queued in QUEUE KTL (the STATUS line for KTL-OSSE).

## Reproduce

All commands are local and short (`CHECKPOINT=short`), with no rented compute:

    LEARNERSIM_MODEL=<LearnerSim checkout at d8f9dce>/model LDA_SCRATCH_DIR=<scratch> python3 osse.py calibrate
    ... python3 osse.py floor --out floor-r1.json
    ... python3 osse.py register --out floor-r1.json
    ... python3 osse.py read --seeds 2617 2618 2619 2620     # then 2621-2624, 2625-2628; about 10-15 minutes each
    ... python3 osse.py read --table                          # about 15 minutes on 5 cores
    ... python3 osse.py report
    python3 ../regress.py --only osse                         # fixture: DUR on spent seed 0, about 10 s

`python3 formal.py` rewrites the formal screen's calls. It was committed before any design result was read.
