# Observability map (KTL M1)

Which structural distinctions an observation channel can separate. One row per cell: the two objects (worlds), the
channel, the design and sample size, the verdict (**separable**, **not separable**, **separable at n >= N** or
**not separable at n = N**), its label (EXACT-FINITE, SYMBOLIC, SOLVER-PROVED-BOUNDED, LEAN-PROVED; SIMULATION and
EMPIRICAL-UNTESTED do not count for calibration), the script and its output. A verdict holds only on the stated
channel and assumptions. Plan: `docs/notes/KNOWLEDGE-TOPOLOGY-LAB-PLAN-2026-12-18.md` §2; handover decision 1.

## Calibration rows (the programme's own dead ends)

| row | objects | channel | design | verdict | label | script | output |
|---|---|---|---|---|---|---|---|
| C1 | FAC A->B against its reversal with difficulties b' = b + gamma (g' - g) | gated log (the order is fixed by the prerequisite map) | one parent per module | **not separable** (identical logits for both modules, difference 0); a varying order separates (difference nonzero whenever gamma != 0, c1 != c2) | SYMBOLIC | `studies/identifiability/claims-and-structure/voi/voi_cmds.py` (`cmd_screen`, `reversed_reparam`) | `studies/identifiability/claims-and-structure/voi/out/formal-screen-claims-and-structure-voi-2026-12-10T183859Z.json` (tier `sympy`) |
| C2a | a learning space with flip noise eps (antimatroid floor's planted world: 8 items, 46 states) against a noise-free dense knowledge structure (the power set) | one mastery pattern per learner, eps not identified by the design (the antimatroid study's channel) | any N; any eps in (0, 1/2) | **not separable** (exact tie: P_A^eps has full support, so it is the state law of a noise-free power-set world) | SYMBOLIC | `c2_noise_sparsity.py` | `out/c2_noise_sparsity.json` (`symbolic`, `verdict.eps_free_channel`) |
| C2b | the same learning space with eps = .05 known, against its margin-matched unstructured law (maximum entropy given item margins and pattern sizes: what the curveball null preserves) | one mastery pattern per learner, eps known | N for Bayes error <= .05 | **separable at n >= 80** (Chernoff; Pinsker lower bound 14); KL .116 | EXACT-FINITE | `c2_noise_sparsity.py` | `out/c2_noise_sparsity.json` (`eps."0.05"`) |
| C3 | LS-core world A (LearnerSim 948b067 base: G_PRACTICE, MEM_DUR .3) against world B (G_PRACTICE x .5, MEM_DUR m) | learning curve on three repeated items (4 session accuracies) | paired-worlds protocol, n 1500, the screen's rule (`shared/feasibility.py` channel_tie v1) | **not separable at n 1500** for m in [.5, .6] (lambda 10.4 and 3.5 against 11.9; target gap .095 against margin .08) | EXACT-FINITE (+ SYMBOLIC tie curve) | `c3_paired_worlds.py` | `out/c3_paired_worlds.json` (`c_half_grid`, `verdict`) |
| C3s | the same tied pairs | the curve plus 17 delayed never-seen items | n 1500 | **separable** (new items alone lambda 303-305 against 7.8) | EXACT-FINITE (+ SYMBOLIC: dp/dm = 0 on a new item) | `c3_paired_worlds.py` | `out/c3_paired_worlds.json` |
| C3-FULL | full LearnerSim 948b067 world A (base) against world B (G_PRACTICE x .5, MEM_DUR m), from paired-worlds' warm worlds (seeds 0, 1) | learning curve (4 session accuracies); + 17 delayed new items | paired-worlds protocol, n 1500, channel_tie v1 (v2 beside it); each world's law from 8 independent streams (n_sim 12,000) | **not separable at n 1500** on the curve for m in [.5, 4] (seed 0) and [.5, 2] (seed 1), MEM_DUR 2.0 included (lambda .9 and 10.8 against 11.9; gap .102 / .086); the base trace m .3 separates (12.9, 19.4). Delayed new items separate every tied c .5 pair (P2 lambda 10.9-31.5 against 12.8, with a statistic beyond its 2.8 SE in each) | SIMULATION (agrees with C3; does not count for calibration) | `c3_full_law.py` | `out/c3_full_law.json` (`manifold_c_half`, `verdict`) |

**Calibration verdict (18 Dec 2026): all three rows come out "not separable" from exact results** (C1 SYMBOLIC, C2
SYMBOLIC on its own channel, C3 EXACT-FINITE at its own n; `out/calibration.json`, re-read from each row's source by
`calibration_feasibility.py`). The separable-cell rule is in effect (CLAUDE.md, "How a study is expected to behave";
decision log R1212).

## What the exact rows add to the dead ends they reproduce

**C2: the noise rate, not 5%, is what erases sparsity, and the floor's statistic was weaker than the channel.**
- The exact expected sparsity ratio at N 9000 (expected distinct states under each law, no sampling) is .306, .846,
  .951 and .991 at eps 0, .02, .05 and .10. The floor's Monte Carlo read .31, .87, .96 and 1.00, so the floor is
  reproduced.
- With eps free, the tie holds at every eps > 0, 2% included. The floor's "still visible" at 2% saw dependence between
  items (distance from the margin-matched null), not excluded states. Sparsity, the property the study asked about,
  is not identified on a one-pattern channel whatever the noise rate.
- With eps known (from a separate channel: repeated measurement, a fitted slip/guess model of the mastery rule),
  M_eps is invertible (det = (1 - 2 eps)^(n 2^(n-1))), so the state law and its support are identified. Against the
  floor's own rival the planted world is then separable from about 80 learners at 5% and 131 at 10%. The dead end was
  the statistic (a count of distinct states saturates), not the observation law.
- So the separating design is a channel that pins the misclassification rate. It goes to `docs/notes/RESEARCH-BACKLOG.md`
  (row of 18 Dec), not as a blocker.
- **Literature check** (Spoto, Stefanutti & Vidotto, 2013, *J. Math. Psych.* 57, 249-254, read in full on 18 Dec;
  `data/articles.json` key `spoto-2013`). The paper agrees with C2 and names the same remedy. Every learning space is
  forward-graded in some item (their Corollary 4). On a forward-graded structure, the basic local independence model's
  lucky-guess rate for that item trades off exactly against the state probabilities (their Theorem 1). So on a channel
  that does not pin the error rates, sparsity and noise are not separable. This is the published form of C2a's tie, at
  the level of local identifiability. Their remedy is an equally informative twin for each item (Definition 6, Theorem 8).
  It restored local identifiability for every structure on 3 and 4 items, and for all 1,050 sampled structures on 5 items
  and 2,394 on 6 (sec. 6.2.2, 6.3.2). That is a conjecture checked by enumeration and sampling, not a theorem. It is the
  same design as C2b's channel that pins the misclassification rate, and the backlog row's "measure each mastery
  classification twice". Heller (2017) and Stefanutti et al. (2020) are still to be read (David's library trip).

**C3: the tie is structural in LearnerSim's response law, and its location depends on the population.**
- SYMBOLIC. Outside the known state, a repeated item's answer depends on (theta, m) only through
  eta = 1.6 ln(theta/.6) + m R - d. The single-attempt tie set is the exact curve m' = m + 1.6 ln(theta/theta')/R.
  The known gate breaks it: at fixed eta, dp/dtheta = known'(f)(1 - SLIP - q)/L. On a never-seen item R = 0, so
  dp/dm = 0 and dp/dtheta > 0 wherever q < 1 - SLIP: the new items read theta alone.
- EXACT-FINITE. Every one of the 2^24 outcome paths of the 24 practice attempts was enumerated, for each of four
  learner types. For c .5 the learning-curve tie set at n 1500 is m in [.5, .6] on a .1 grid, with lambda minimised at
  m .6 (3.5). There the session-by-attempt cells tie too (lambda 7.1 against 22.5), and the delayed new items
  separate (lambda 305).
- The null pair ties on every channel and c 0, m 2.0 separates on every channel, so the tie check passes on equal laws
  and fails on unequal ones.
- **It does not reproduce the simulator's named pair.** In LS-core, MEM_DUR 2.0 separates (lambda 1054), and so do
  MEM_DUR 1.0 and every gradient pair. In full LearnerSim (n 1500, seeds 0 and 1) MEM_DUR 1.0 and 2.0 tied and the
  base trace (.3) separated.
- LS-core leaves out terms that move where the tie sits:
  - lessons between sessions;
  - the R401 same-day trace rules (R401_CS on at the base);
  - effort, rate and response heterogeneity: LS-core's per-learner session variance is .016-.033, against .071-.077
    simulated;
  - the decay to +7 d.
- So the row certifies that the tie exists and how it is broken (by the known gate, and by new items), not that it
  sits at MEM_DUR 2.0.
- Unlike the simulator, LS-core's cells channel ties at the tie point.

**C3-FULL: under the full law the tie holds at n 1500 and is wider than LS-core's (18 Dec 2026).**
`c3_full_law.py` (registered d6e9c17c61 before any grid world; `out/feasibility-c3_full_law.json`) runs LearnerSim
948b067 itself on paired-worlds' protocol, so every rule LS-core left out runs: rate, ability and item heterogeneity,
effort, lessons between sessions, the R401 same-day rules, prior exposure (26% of learners had met a practice item
before day 50) and the +7 d decay. Each world's law is estimated from 8 independent streams of the same warm
population. Floor: the null pair ties on every channel (lambda -0.4 to -0.1) and c 0, m 2 separates (43.2, 15.6).
- **C3F-CURVE: NOT SEPARABLE AT n 1500.** At c .5 the curve ties the base for MEM_DUR .5 to 4 on seed 0 and .5 to 2
  on seed 1; MEM_DUR .3 (the base trace) separates on both. The tie manifold is a band in m from the base trace's
  neighbour upward, not LS-core's point [.5, .6]. Which left-out term widens it (heterogeneity's larger session
  variance, lessons, prior exposure, the same-day rules) is not attributed here (QUEUE KTL C3-FULL NEXT).
- **C3F-M2: TIE HOLDS AT MEM_DUR 2.0** under the C3 rule (v1) on both seeds (lambda .9 and 10.8 against 11.9). On
  seed 1 it is narrow: screen version 2 separates it, and v2 ties only m .6-1.75 there.
- **C3F-NEW: DELAYED NEW ITEMS SEPARATE EVERY TIED PAIR** at c .5. New items alone fail on seed 1 for m >= 2.5
  (lambda 4.1-6.9 against 7.8), and at c .6, m 2 on seed 0 (gap .080, at the margin) the curve plus new items tie
  (P2 lambda 6.3 against 12.8): 17 new items resolve the durable level to about .08 of the limit, as paired-worlds said.
- **Bearing on calibration: agrees with row C3.** The full law does not separate the pair at n 1500, so C3's "not
  separable" stands and the separable-cell rule's calibration is not reopened. The cells channel separates every pair
  (lambda 31-381 against 22.5), as in the simulator and unlike LS-core: the known gate's item profile is what the
  cells read. C3-FULL is SIMULATION, so it supports C3 without replacing it as an exact row.

**Limits.**
- C2 is computed on the floor's one planted world (8 items). The identities in C2a hold for any learning space and any
  n.
- C3 is a reduced model (the docstring lists every term kept and left out), four learner types, and one c on a .1 grid
  in m. Its "not separable" is at the study's n (1500), not for all n. At larger n the curve separates; the n at which
  it does is not computed here.
- No Lean. `docs/notes/knowledge-topology-lab-labs-05-10/LEAN_TARGETS.md` does not list these rows.

## Rows R1-R5 (kernel `ktl/kernel.py`)

Arity against channel (R1), serial against parallel memory (R2), attention x efficiency (R3), self-selected help (R4)
and E3 covariance as susceptibility (R5) are in `OBSERVABILITY-MAP-ROWS.md`, in the same columns as the table above,
built by another lane the same day from exact laws (`map/r1_arity.py` ... `map/r5_susceptibility.py`, the `map-rows`
fixture bundle). They are part of this map by reference: a study cites its cell there under the same rule. Rows R6
(the route of a correct answer, with label **route of a correct answer**: SOLVER-PROVED-BOUNDED and LEAN-PROVED; KTL-PROV,
`prov/`), R7 (a joint claim from per-cell evidence) and R8 (a forecast gain against a transfer claim; KTL-CLAIM, `claim/`)
are in the same file, from the `claim-prov` fixture bundle. Rows still to build are in QUEUE KTL.

## Design rows D1-D6 (KTL-DX, M2): when the probe is also practice

These rows record what a design can certify and what the literature's design rules cost, not whether two worlds
separate. The worlds are three skills and 15 topologies from the kernel, one learner, and k <= 4 adaptive probes. The
detail is in `dx/README.md`. A study whose design picks probes adaptively, or reads a claim after practice, cites the
row for its decision.

| row | decision | channel / design | result | label | script | output |
|---|---|---|---|---|---|---|
| D1 | claim about the state now (CLAIM_NOW); a plan from the state now (ROUTE) | adaptive probes that teach (a_probe > 0) or forget | The EVSI and EC2 greedy rules under the static model lose up to .46 (claim) and .53 (route) in expected terminal loss against the exact optimum (the entropy rule up to .61 and .53). Under the true dynamics EVSI-aware loses at most .110 (claim) and .033 (route), and EC2-aware .155 (claim) and .273 (route). The loss is in ignoring the state change, mostly in the reading. | EXACT-FINITE | `dx/dx_grid.py` | `dx/out/dx_grid.json#/regret` |
| D2 | placement claim about s0 (CLAIM_PRIOR) | non-repeating probes, response read before the attempt acts, no forgetting (P1-P5) | **The guarantee survives.** The response law and the Bayes decision equal the static problem's, so EC2/HEC's bounds transfer. Re-probing a skill breaks it (gap .216). | SYMBOLIC (L1) + EXACT-FINITE (P) | `dx/dx_screen.py` | `dx/out/dx_screen.json#/S1_lemma_L1`, `#/S2_proposition_P` |
| D3 | route certainty (DRD's stopping rule) | measurement-only probes on one learner, against practice probes | Measurement cannot certify a route: uncertain mass 1 from an empty start, .196 from a feasible one. Practice probes certify it in one probe. The topology information comes from the state change. | EXACT-FINITE | `dx/dx_grid.py` | `dx/out/dx_grid.json#/certainty` |
| D4 | one probe of the claimed skill, claim about now | slip, guess <= .2 | The static reading's regret is up to 1 for a in [0,1], about .2 for a <= 1/2, and 0 for a = 0 (each on its box). | SYMBOLIC + SOLVER-PROVED-BOUNDED | `dx/dx_screen.py` | `dx/out/dx_screen.json#/S3_one_probe_claim` |
| D5 | shortest curriculum, fixed arms on fresh learners | acquisition rate a < 1; full trace or goal only | M(n) is not the minimum number of arms when a < 1. It is (n-2)! with traces (n <= 4 exact, prose proof) and 2, 4 goal-only at n = 3, 4. The learners needed grow instead (upper bound 130 at n 4, a 1/2, delta .05). One learner without reset cannot run the design. | EXACT-FINITE (n <= 4) + SYMBOLIC | `dx/dx_bounds.py` | `dx/out/dx_bounds.json#/B2_minimum_fixed_designs` |
| D6 | teach to full mastery with acquisition feedback | rate a < 1 | n(n+1)/2 becomes n(n+1)/(2a) in expectation for the sweep, attained on the reversed chain; the worst case is unbounded. Whether this is the minimax value is open. | EXACT-FINITE (n <= 4) + prose proof | `dx/dx_bounds.py` | `dx/out/dx_bounds.json#/B3_sweep_bound` |

## Granularity rows G1-G4 (KTL fiber lab, M2 step 3): which grain of LearnerSim's state is exact

These rows ask whether a coarse grain can stand in for the fine learner state: does it keep every claim (C = g∘phi),
and is it a Markov chain of its own for a given action menu (Kemeny-Snell strong lumpability; and Markov
from the programme's start state)? The model is LS-fiber, a discretised LearnerSim module at dev ba027c4: KC levels
with the gain a (1 - theta/L), L = K + M theta, combination practice, the composability state z and the decay floor.
Detail and every witness: `fiber/README.md`. A study that plans, forecasts a trajectory, or issues claims from a coarse
grain cites the row for its grain, claims and menu.

| row | grain | claims kept | menu | verdict | label | script | output |
|---|---|---|---|---|---|---|---|
| G1 | skill mean, skill mean + z (average plus schema), module mean (+ z), mastered bits, mastered counts, claims only | an average keeps the conjunctive and compensatory parents at its own grain or coarser (+ INT with z), never KC or composite claims; mastered bits keep KC and conjunctive claims | every menu | **not exact**: strongly lumpable on no menu with coupling on (LearnerSim default) or forgetting on, and in all 698 failing cells also not Markov from the start state (witness within 3 steps). The toy's average plus schema: 10 of 18 states in a split fiber, reproduced | EXACT-FINITE; LEAN-PROVED (toy, `Lumpability`) | `fiber/fiber_lab.py` | `fiber/out/fiber_lab.json#/models/*/menus/*/grains`, `#/P0_pilot` |
| G2 | the same averages, parametrically | as G1 | single practice of a random KC of the skill (module) | skill mean exact iff c_in = 0; module mean iff c_in = c_out = 0 (uniform coupling does not rescue it); with combination practice only at a = 0; a grain without the peak under forgetting iff f = 0 | SYMBOLIC; LEAN-PROVED (`uncoupled_rise`, `coupled_rise_eq_iff`) | `fiber/fiber_symbolic.py` | `fiber/out/fiber_symbolic.json` |
| G3 | KC levels (+ peaks under forgetting; + z for INT) | all (INT needs z) | every menu | **exact**; the coarsest valid grain for KC claims among programme grains, and for conjunctive claims under a NAMED menu | EXACT-FINITE | `fiber/fiber_lab.py` | `#/models/*/menus/NAMED/coarsest_per_claim` |
| G4 | skill orbit (sorted levels per skill; = min and mean for two KCs) (+ z; + peaks); module orbit | skill orbit: every skill and module claim, no KC claim; module orbit: module claims only | menus that name no KC (random KC of a skill, weakest of a skill, random KC of the module); module orbit only under the module-anonymous menu | **exact** there, **not exact** under a NAMED menu; the coarsest valid grain for conjunctive claims (attained exactly); for KC, compensatory and composite claims the per-claim quotient is smaller (claim-specific) | EXACT-FINITE | `fiber/fiber_lab.py` | `#/models/*/menus/*/coarsest_per_claim` |

Limits: three levels per KC, at most two skills of two KCs, claims on the true state (not E3's posterior), and none of
lessons, daily state, item memory, chunk discovery, beliefs or the calendar. Exact for these models and nothing beyond.

## Dynamics rows Y1-Y4, Y1a, Y1h (KTL-DYN, step 4): which of LearnerSim's mechanisms the channels separate, per region

These rows sweep LearnerSim's own growth, coupling, forgetting, response and gate code at dev f36689e. The axes are
coupling C (0-1.2), half-life h (none to 60 days), noise σ (0-1) and the gate. Each world is paired with its
counterpart on paired streams. The rows ask, per region, whether each mechanism is separable on the practice log, a
day-28 snapshot or a day-58 delayed probe at n 1500 and 300 (screen v2, whitened). The state carried is the full
component state plus z, because the G-rows show no average is exact. The protocol runs 58 days over two units of two
components. Detail: `dyn/README.md`.

| row | mechanism (pair) | channel | separable at n 1500 (region) | verdict | label | script | output |
|---|---|---|---|---|---|---|---|
| Y1 | coupling (C vs 0) | log, snapshot, delayed probe | none at C ≤ .95. Above the balance threshold (C 1.2, σ 0) only on the log, in 3 of 24 cells, and never at n 300. n* on the log is 3,100-50,000 at C .95, and on the probes it is none. The day-58 target θ/L still differs by up to .12 | **NOT SEPARABLE** in the stable range: a latent difference the channels tie on at the programme's n | SIMULATION | `dyn/dyn_sweep.py` | `dyn/out/dyn_sweep.json#/regions` |
| Y2 | forgetting (h vs none) | delayed probe (and all channels) | h 60 days only, at every C and σ (30 of 30). n* is 208-508 there and 2,500-58,000 or none at h 195. Never at h 390. The log never separates it; the snapshot does in 2 cells | **SEPARABLE** on the delayed probe at short half-lives, **NOT** at h ≥ 195 | SIMULATION | `dyn/dyn_sweep.py` | `#/regions`, `#/cells/*/pairs/RET` |
| Y3 | schema gate (on vs off) | log (combination answers) | every cell, n* ≤ 48. On the snapshot and the delayed probe there is an **exact tie** (l1 = 0): z = 1 by day 14 and the gate never changes θ | **SEPARABLE** on the log only, before z flips | SIMULATION; the probe tie is structural | `dyn/dyn_sweep.py` | `#/cells/*/pairs/GATE` |
| Y4 | stationarity and balance | all | none of 120 cells is stationary over the protocol. Drift is .03-.09 and the distance to balance is ≥ .60. Time to balance is 2,500-32,300 days (C 0-.95), and no balance exists at C ≥ 1. With forgetting on, the box is invariant only when g ≤ k_min, and overshoot happens only with coupling | **TRAJECTORY STATEMENTS ONLY**. Equilibrium claims come from the algebra, never from a run | SYMBOLIC; NUMERIC; SOLVER-PROVED-BOUNDED (Z3, box); EXACT-FINITE (g ≤ k_min, seeds 0-4) | `dyn/dyn_symbolic.py` | `dyn/out/dyn_symbolic.json` |
| Y1a | coupling, assigned contrast (unit A practised by a random half; unit B unpractised, probed for all on days 14, 28, 58; 10 items per B component) | B probe, arm T against arm U | 58 days, n total 1500 (750 per arm), screen v2 whitened; read seeds 8-11 (n_sim 6000) | none: C .8 and C .95 margins -9.1 (null C 0: -9.1). The coupling part of the B contrast (paired against C 0) is at most 2e-4 (day 28), which needs about 2.4 x 10^7 learners. A planted direct transfer (.5) separates at n* 4.3 [4.1, 4.5] | **NOT SEPARABLE** at any feasible n: in LearnerSim coupling raises L_B, and θ_B follows only by intrinsic growth (.002 a day) | SIMULATION | `dyn/dyn_assigned.py` | `dyn/out/dyn_assigned.json#/assigned`, `#/coupling_effect_on_contrast` |
| Y1h | coupling (C vs 0), natural logs plus probes over months | LOG (unit-instance accuracies), PROBE (all 8 components every 28 days), ALL | four units cycled (14 days each), horizons 58, 182, 365 days; screen v2; seeds 8-11 | day 58: none (n* on ALL none; LOG 5,960-12,900). Day 182: ALL n* 26 [23, 28] at C .8 and 18 [16, 20] at C .95 (PROBE alone 261 and 172). Day 365: ALL n* 7.1 [6.4, 7.3] and 4.6 [4.2, 4.7] (PROBE alone 61 and 38) | **SEPARABLE BY DAY 182** at n 1500 (both C), not at course length | SIMULATION | `dyn/dyn_assigned.py` | `dyn/out/dyn_assigned.json#/horizon`, `#/nstar` |

Limits: one 58-day protocol on 4 seeds. The G9 labile layer, spacing updates, item traces and effort are left out.
n* values are point readings, not intervals (Y1-Y3); Y1a and Y1h give bootstrap percentile intervals over learners,
which lean low because a resample's l1 carries its own noise.

**Y1a and Y1h (NEXT b and a, 18 Dec; registered 9864eee76d before the read seeds; floor FL-NULL-A, FL-PLANT-A,
FL-NULL-H, FL-PLANT-H all pass).** The assigned contrast that request #66 proposed cannot see coupling at course length
in LearnerSim, at any n a programme could field: what practice on unit A changes is unit B's limit, and unit B's level
climbs toward it only through intrinsic growth, so 58 days move B's answers by about 10^-4. The horizon does what the
contrast cannot: by six months the coupled and uncoupled worlds' logs differ enough that tens of learners per world
separate them, and by a year a handful do, mostly on the practice log (the probes alone need 40-260). Both readings
are about the COUP pair. A world without coupling but with a higher intrinsic rate or higher k_tilde may produce the
same long-horizon curves; that cross-mechanism pair is KTL-DYN NEXT d and is not screened here, so "coupling separable
by day 182" means separable from C 0, not identified against every rival.

## OSSE rows O1-O5 (KTL-OSSE, step 2): which design recovers which target at an equal budget

These rows test the map's predictions in full LearnerSim (dev d8f9dce, release defaults). Each design adds 12 answers
per learner to a 24-answer practice log, so every design costs the same. Each target family pairs a world with a twin
matched to it on the log, on spent seeds. A cell is read at 1,500 learners per world (screen v2's discriminant, paired
seed bootstrap over 12 worlds, 90%). n* is the number of learners per world at which the pair separates. The probes
teach, and both laws are simulated with them acting. Detail and every interval: `osse/README.md`. The map's 27 SEP/TIE
calls scored **23 of 27** (MAP verdict passes at .80).

| row | target (pair) | recovered by (n*, learners per world) | ties | map calls that failed | label | script | output |
|---|---|---|---|---|---|---|---|
| O1 | durable level vs item trace (C3) | `NOVEL` 228 [196, 259], `PAIRED` 269, `PREPOST` 349, `DELAY` 526, `LOG` 569, `INTEG` 673 | none at n 1500 | LOG (TIE called): the 2-seed log-matched twin separates on fresh seeds. C3's tie is exact in LS-core; in full LearnerSim the log separates weakly from n ≈ 550 | SIMULATION | `osse/osse.py` | `osse/out/reading.json#/cells/DUR` |
| O2 | independent vs externally routed success (plan §12 E; R6) | `PREPOST` 94 [79, 105], `NOVEL` 149, `DELAY` 169, `PAIRED` 180, `INTEG` 419, `LOG` 535 | none at n 1500 | LOG (TIE called), as O1 | SIMULATION | `osse/osse.py` | `#/cells/ROUTE` |
| O3 | spillover vs common cause (R5) | `PREPOST` only, 41 [37, 45] | every post-practice design: LOG, DELAY, NOVEL, PAIRED, INTEG (also TIE-STRUCTURAL in SymPy) | none | SIMULATION; SYMBOLIC (the structural tie) | `osse/osse.py`, `osse/formal.py` | `#/cells/XFER` |
| O4 | prerequisite direction (C1, R1) | none at n 1500. PREPOST n* ≈ 4,200 [2,360, 6,540]; PAIRED, NOVEL about 6,200 | all seven | ORDER (SEP called): the weakest design, n* ≈ 21,500. The gate acts only on a lesson's encoding anchor | SIMULATION | `osse/osse.py` | `#/cells/PRE-DIR` |
| O5 | gate form, AND vs compensatory (R1) | none: λ ≈ 0 in every design, a same-law pair under any protocol that teaches both prerequisites | all seven | ORDER (SEP called) | SIMULATION | `osse/osse.py` | `#/cells/PRE-GATE` |

Static misfit (declared secondary): a reading that treats the probes as pure measurement is detectably wrong in every
probe design and every family (margins +18 to +435). This is D1-D2 at LearnerSim scale.

Limits: one commit, one protocol (4 sessions from day 50), PRE-* with `PREREQ_GATE` on, and twins matched on 2 spent
seeds. n* is a simulated cost, not a corpus power analysis.

## Reproduce

    python3 c2_noise_sparsity.py   # seconds
    python3 c3_paired_worlds.py    # about 10 minutes on four cores
    python3 calibration_feasibility.py   # feasibility records and out/calibration.json, from the outputs
    python3 c3_full_law.py         # C3-FULL: 288 runs of LearnerSim 948b067 (LEARNERSIM_MODEL), about 10 minutes on four free cores
    python3 regress.py --only c2-noise-sparsity c3-paired-worlds
    python3 regress.py --only dx         # design rows D1-D6, about 1.5 minutes
    python3 regress.py --only fiber      # granularity rows G1-G4, about 25 s
    python3 regress.py --only osse       # OSSE rows O1-O5 (fixture: DUR on spent seed 0), about 10 s
    python3 regress.py --only dyn        # dynamics rows Y1-Y4 (symbolic screen + seed-1 fixture), about 55 s
    python3 regress.py --only dyn-assigned   # rows Y1a, Y1h (seed-8 fixture), about 5 s
