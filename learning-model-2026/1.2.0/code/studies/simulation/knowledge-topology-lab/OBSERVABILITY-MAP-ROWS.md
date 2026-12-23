# Observability map: rows R1-R5 (KTL M1, 18 Dec 2026)

These are five rows of the observability map, computed with the M1 kernel (`ktl/kernel.py`). Each cell says whether a
channel under a design can separate two worlds. It reads one of three ways:
- **not separable**: the observation laws are equal, exactly;
- **separable**: the laws differ, with the exact total-variation distance and the Chernoff information;
- **separable at n** for a given number of learners: from the Bhattacharyya bounds on the Bayes error at equal priors,
  where `n_alpha` is the number of learners at which the error's upper bound reaches .05.

The rows are toy worlds with stated parameters. Each cell is exact for its worlds and says nothing for others; the
scope is in each row. No corpus was read.

The calibration rows (C1-C3) and the separable-cell rule are not here; another agent builds them in
`OBSERVABILITY-MAP.md`, which will absorb these rows. **The rule is not in effect**, so these rows are advice only.
`SCREEN.md` applies them to the queue.

Reproduce from the lab folder with `python3 map/r<k>_*.py` (each takes seconds). `regress.py` reruns them as the
`map-rows` fixture bundle. Kernel invariants I1-I5 are Hypothesis tests: `python3 -m pytest ktl/test_kernel.py`.
Tools: Python 3.13, SymPy 1.14.0, Z3 5.5.0.

## Kernel (`ktl/kernel.py`)

The kernel has these typed objects:
- **`Space`**: a knowledge structure built from per-skill clauses (OR across clauses, AND within one), with
  learning-space checks and k-skill projections.
- **`Gate`**: AND, OR, ADD (compensatory), NONE or CUSTOM, each with a rate.
- **`World`**: one gate per skill, plus the initial state law, forgetting, optional per-world slip and guess, and
  intervention modifiers keyed by a design step's tag.
- **`Design`**: a policy from (latent state, step) to actions. It is `assigned` when the policy ignores the state
  (fixed or randomised), and state-dependent when it is gated on mastery or self-selected.
- **`Channel`**: an optional pretest, a log of actions and/or responses, and a final probe after an optional delay,
  with slip, guess and a grader flip.
- **`LinearStores`**: a SymPy memory trace with a transfer function and an impulse response.

`law()` computes an exact rational observation law. `separate()` and `separate_projected()` return the verdict with its
evidence; the pairwise channel is the projection onto every pair.

Transition convention: an attempt is answered from the current state, the skill is then acquired with the gate's
probability, then forgetting acts. Mastery is persistent unless a world sets forgetting.

The pilots stay untouched as regression fixtures. The kernel does not import them. Pilot 01's enumerator and pilot 05's
projection probe remain the reference for the n <= 5 atlas and the n - k bound.

## Rows

| row | objects | channel | design | verdict | label | script / output | precedent |
|---|---|---|---|---|---|---|---|
| **R1a** arity under a full gate | AND, OR, ADD, NONE gates on c from (a, b) | SNAP, LOG, PAIR; ideal and noisy (slip .1, guess .2) | GATED (an authored map naming a and b; unlock on latent mastery) | **not separable**, every pair, every channel | EXACT-FINITE; **LEAN-PROVED** for every design that offers c only after a and b are mastered, every channel and any gates equal at full mastery (LearnerSim `ObservationTies.gated_and_or_add_none_tie`, `gated_tie`, `obsLaw_congr`; dev d8f9dce) | `map/r1_arity.py`, `out/map/r1_arity.json` | C1's gated tie, one arity up (`studies/identifiability/claims-and-structure/voi/`); unequal-mastery and order-bounds (forms part only at unequal prerequisites); positivity (LITERATURE §3: rosenbaum-1983) |
| **R1b** arity under a pairwise map | as R1a | SNAP, LOG, PAIR | GATED-A (a map naming only a) | **OR vs NONE not separable**; every other pair separable (AND vs OR n_alpha 3 ideal, 10-12 noisy; OR vs ADD 44-121) | EXACT-FINITE; the OR vs NONE tie **LEAN-PROVED** for every design that offers c only after a (LearnerSim `ObservationTies.mapA_or_none_tie`; dev d8f9dce) | as R1a | pilot 05: a k-ary map underestimates cost by up to n - k |
| **R1c** arity under assigned order | as R1a | SNAP, LOG | FIXED (a, b, c, c, c), RANDOM (4 steps) | **separable**, every pair. Noisy n_alpha: AND vs NONE 17-53; AND vs OR 36-407; OR vs ADD 296-1962 (RANDOM LOG the hardest) | EXACT-FINITE | as R1a | surmise-vs-positivity (planted edges found less often as fan-in rises) |
| **R1d** what a pairwise channel can certify | AND, OR, ADD | PAIR (all 2-marginals), ideal | RANDOM | AND's clause is certified (no law matching AND's pairs puts mass on {c} alone, max 0). **OR's and ADD's are not** (a law matching every pair puts up to 113/1296 and 487/10368 on {c} alone). Laws can still differ by rate (OR vs NONE separable by magnitude), but a pairwise structure read returns "no relation" for both | SOLVER-PROVED-BOUNDED (n = 3, exact LP optimum); AND certified and OR not certified **LEAN-PROVED** for every law on three binary skills (LearnerSim `ObservationTies.and_clause_pairwise_certified`, `or_clause_not_pairwise_certified`, `parity_preserves_pairs`; dev d8f9dce; the optima 113/1296 and 487/10368 stay solver-proved) | as R1a, `z3_pairwise_support` | LITERATURE birkhoff-1937, doignon-1999 (pairwise = quasi-ordinal); pilot 05 (63 of 672 types rebuilt) |
| **R2a** serial vs parallel memory, outcome-only | serial consolidation (c, lf, ls) and its parallel twin (w = c/(a - b)) | any function of the aggregate readout: log, snapshot, delayed probe, any readout noise | any input schedule (spacing, sessions, counts) | **not separable**: equal transfer functions `(c+ls+z)/((ls+z)(c+lf+z))` and equal impulse responses. A delayed probe does not separate them | SYMBOLIC; **LEAN-PROVED**: equal readouts for every input schedule in discrete time, equal transfer functions and impulse responses in continuous time (LearnerSim `ObservationTies.serial_eq_parallel`, `transfer_eq`, `impulse_eq`; dev d8f9dce) | `map/r2_memory.py`, `out/map/r2_memory.json` | mastery 02; LITERATURE zhang-1991, bellman-1970; LearnerSim `RivalPairs.one_gap_tie` (a different pair: more delays separate it) |
| **R2b** what separates them | as R2a | aggregate | a selective disruption of the fast store (fraction q at tau) | **separable**: the difference at tau + d is -q w e^(-a tau - b d) | SYMBOLIC; **LEAN-PROVED** (LearnerSim `ObservationTies.disruption_separates`; dev d8f9dce) | as R2a | mastery 02's perturbation; no internal study |
| **R2c** when the twin exists | serial with lf < ls | dense aggregate readout | any | **separable**: no parallel twin with weights in [0, 1] exists iff lf < ls (Z3 unsat both ways) | SOLVER-PROVED (nonlinear real arithmetic, unbounded); **LEAN-PROVED** (LearnerSim `ObservationTies.twin_weight_mem_iff`; dev d8f9dce) | as R2a | exponential sums are unique (standard) |
| **R2d** store-specific readout | as R2a | a readout of one store | any | **separable** (transfer functions differ) | SYMBOLIC | as R2a | consolidation-formal (`MemoryM1`) |
| **R3a** attention x efficiency, passive | (a, e) = (1/4, 4/5) vs (4/5, 1/4), a e = 1/5 | LOG, DELAYED (slip .1, guess .2, forgetting .1) | BASE (4 assigned attempts) | **not separable**. The Jacobian of every 3-attempt log probability in (a, e) has rank 1 | EXACT-FINITE + SYMBOLIC; **LEAN-PROVED** for every kernel that depends on a and e only through a e, every channel (LearnerSim `ObservationTies.product_tie`, `product_jacobian_minor`; dev d8f9dce) | `map/r3_attention.py`, `out/map/r3_attention.json` | mastery 05; LITERATURE bellman-1970; LearnerSim `RivalBacklog` I1 |
| **R3b** what breaks rank 1 | as R3a | LOG, DELAYED | ATTN-SUPPORT or INSTR-SUPPORT (a selective boost, odds x3) | **separable**: n_alpha 122 (LOG), 458 (DELAYED) | EXACT-FINITE | as R3a | mastery 05's interventions |
| **R3c** attention in a second pathway | as R3a, plus slip = .1 + (1 - a)/5 | LOG, DELAYED | BASE | **separable**: n_alpha 941 (LOG), 3127 (DELAYED); Jacobian rank 2 | EXACT-FINITE + SYMBOLIC | as R3a | readback-designs (performance separates from learning only with response times, D4) |
| **R4a** self-selected help | TRUE (ATE +.15; high stratum chooses help at .1, low at .9) vs TWIN (no strata, ATE -.29) | CHOICE-OUTCOME (logged help choice and outcome) | SELF | **not separable**: the logged law is equal exactly, so even the sign is unidentified | EXACT-FINITE; **LEAN-PROVED** for every stratified world (help share in (0, 1)) and for these numbers, ATE +3/20 vs -29/100 (LearnerSim `ObservationTies.twin_logged_eq`, `twin_ate`, `selfselect_true_ate`, `selfselect_twin_ate`; dev d8f9dce) | `map/r4_selfselect.py`, `out/map/r4_selfselect.json` | mastery 05; LITERATURE heckman-1979, rosenbaum-1983; KNOWLEDGE-STRUCTURE-FINDINGS point 3; voi LOG-C |
| **R4b** bounds from the log alone | TRUE's logged law | CHOICE-OUTCOME | SELF | Manski worst case **[-.645, +.355]** (width 1); with monotone response (help never hurts) [0, +.355]: the sign is recovered by assumption, not by data | SOLVER-PROVED-BOUNDED (exact LP over the type simplex) | as R4a | LITERATURE manski-2003, horowitz-1995 |
| **R4c** what recovers it | as R4a | CHOICE-OUTCOME; PRETEST (stratum probed) | ASSIGNED (help at .5 for all); SELF with a pretest; ENCOURAGE (+.4 help probability, randomised) | **ASSIGNED: separable**, n_alpha 76, ATE identified. **PRETEST: separable**, n_alpha 15, ATE identified by standardising on the measured stratum. **ENCOURAGE: bounds only**, [-.43, +.32] (Balke-Pearl), still containing 0 | EXACT-FINITE / SOLVER-PROVED-BOUNDED | as R4a | LITERATURE balke-1997; issues #56, #57 |
| **R5a** E3 covariance as susceptibility, snapshot | INFLUENCE (A = [[1/2,0],[1/4,1/2]]) vs COMMON (A = 0, same Sigma) | SNAPSHOT (Sigma_0: E3's static prior covariance) | none | **not separable**. Every Sigma has an A = 0 twin, so spillover 1 vs 0 is unidentified. The forecast of a never-met skill from a met one (Sigma_21/Sigma_11 = 1/6) is equal: **forecasting is identified, susceptibility is not** | SYMBOLIC; **LEAN-PROVED**: every stationary covariance has the A = 0 twin, spillover 1 vs 0 (LearnerSim `ObservationTies.snapshot_twin`, `influence_spillover`, with `RivalPairs.influence_eq_commonCause`; dev d8f9dce) | `map/r5_susceptibility.py`, `out/map/r5_susceptibility.json` | LearnerSim `RivalPairs` (influence vs common cause on second moments, LEAN-PROVED); transfer-battery (COVAR-NEAR forecasts, hop 1); LITERATURE katz-1953 |
| **R5b** lagged log | INFLUENCE vs COMMON; FACTOR (AR(1) common factor, no spillover) vs VAR-TWIN | LAG-1; LAG-2 | repeated measures, no intervention | INFLUENCE vs COMMON **separable** at LAG-1 (A = Sigma_1 Sigma_0^-1). **FACTOR vs VAR-TWIN not separable at LAG-1** (VAR-TWIN reads a spillover of 4/11 where none exists). **Separable at LAG-2** while the domains carry unique variance | SYMBOLIC; the one-lag tie **LEAN-PROVED** for every invertible lag-0 covariance, and FACTOR vs VAR-TWIN (spillover 4/11, positive definite shocks, lag 2 separates) for these numbers (LearnerSim `ObservationTies.var_twin_lag0`, `var_twin_lag1`, `factor_twin_lag0`, `factor_twin_lag1`, `factor_twin_lag2_separates`, `factor_twin_spillover`, `factor_twin_noise_posdef`; dev d8f9dce) | as R5a | labs 05-10 dynamics (resolvent spillover); Yule-Walker (standard) |
| **R5c** assigned practice | all pairs above | mean response of skill 2 | ASSIGNED sustained practice on skill 1 | **separable**: the resolvent column itself (1 vs 0; 4/11 vs 0) | SYMBOLIC | as R5a | backlog "randomised earlier-day practice" (ROSETTA LEARN) |
| **R6a** route of a correct answer, route unlogged | worlds with the same scored success o and external-route share e, independent success anywhere in [o - e, o + e] (e.g. o .9, e .1: 4/5 vs 1) | CORRECTNESS (scored outcome only; the route is not logged) | any, incl. the share known from elsewhere | **not separable**: every value in [max(0, o - e), min(1, o + e)] is attained by a law with the same (o, e); with only e <= ebar the interval is [o - ebar, o + ebar] clipped | SOLVER-PROVED-BOUNDED (exact LP, Z3 and HiGHS agree; endpoint witnesses EXACT-FINITE); **LEAN-PROVED** for every finite law (LearnerSim `RouteProvenance.indep_bounds`, `indep_lower_attained`, `indep_upper_attained`, `example_nine_tenths`; PR #549) | `prov/bounds.py` / `out/prov/bounds.json` (`B1_*`) | scope follow-on lab E (reproduced); LITERATURE manski-2003 |
| **R6b** route logged per attempt | as R6a | CORRECTNESS + ROUTE (help codes, logged supply or tool use) | any | **not separable**, width e instead of 2e: P(Y = 1, route I) is observed, Y_I on the external attempts is not | SOLVER-PROVED-BOUNDED | as R6a (`B2_route_logged`) | claim_record V5a (help share) |
| **R6c** a route scored correct (lucky guess) | guessers who could not have done it vs guessers who could | CORRECTNESS, guess share from a 4PL asymptote | any | **not separable**: [o - e, o]; the 4PL reading is the lower end by assumption. guessing-gaming's own aggregates: XES3G5M [.756, .791], Eedi [.550, .643] | SOLVER-PROVED-BOUNDED on EMPIRICAL inputs; **LEAN-PROVED** (`correct_route_bounds`, `correct_route_cannot_do`) | as R6a (`G_guessing_gaming`, `B3_correct_route`) | guessing-gaming G1 (`irt-*.json`) |
| **R6d** what separates it | as R6a | an unaided probe of the same learners (same task family, no external route available) | RANDOMISED scaffold or help offer, unaided arm; or a delayed unaided probe | **separable**: the unaided arm reads P(Y_I = 1) directly (randomisation). Assuming the route independent of Y_I instead gives P(Y = 1 \| route I) (o .9, e .2: [7/8, 1]), an assumption, not data | SOLVER-PROVED-BOUNDED; **LEAN-PROVED** (`indep_of_route`) | as R6a (`B4_*`, `Z2_design`) | scope follow-on lab E |
| **R6e** success with a scaffold but not without (operational ZPD) | populations with the same scaffolded rate s and unaided rate u, ZPD share anywhere in [max(0, s - u), min(s, 1 - u)] (s .9, u .6: 3/10 vs 2/5) | SCAFFOLDED and UNAIDED success, one condition per learner | RANDOMISED scaffold offer with a delayed unaided probe | **not separable** on the share (point s - u only under a monotone scaffold); the offer's effect on delayed unaided success (ITT) **separable** (identified); whether it falls on the ZPD learners **not separable** (P(ZPD and gains) in [0, 19/50] in the example) | SOLVER-PROVED-BOUNDED (16 potential-outcome types); ZPD share **LEAN-PROVED** (`zpd_bounds`, `zpd_monotone`, `example_zpd`) | as R6a (`Z1_zpd`, `Z2_design`) | scope follow-on lab E (dynamic assessment: responsiveness to a scaffold is not later independent transfer) |
| **R7** a joint claim from per-cell evidence | laws on four target cells (familiar/novel x two delays) with every marginal .9, joint success anywhere in [.60, .90] | per-cell rates; within-context pairs; all pairs; the full joint block | any | marginals **not separable** on the joint ([3/5, 9/10]); within-context pairs [31/50, 81/100]; all pairs [63/100, 33/50]; **separable** only with the joint block | SOLVER-PROVED-BOUNDED (`claim/entail.py`, reproduces mastery lab 01 exactly); **LEAN-PROVED** for four marginals (LearnerSim `MultipleClaims.four_claims_frechet`, `all_true_le`; PR #549) | `claim/entail.py` / `out/claim/entail_selftest.json` | mastery series lab 01; LearnerSim `MultipleClaims` (union bound) |
| **R8** a forecast gain against a transfer claim | a world where neighbour success causes cold-unit success vs one where a shared cause gives the same observational law (ATE 0) | FORECAST (the first attempt on a never-met unit; any predictive statistic: AUC, log loss, nats gained) | OBSERVATIONAL (curriculum order, learner-chosen) | **not separable** at the battery's own gains (COVAR-NEAR +.00119, COVAR-OVER-GK16 +.00040 nats) for every base rate .6-.9: ATE in about [-.48, +.52], witness ATE 0. A forecast also leaves a pool-level mastery claim unentailed (one forecast at .99: P(all four tasks) in [0, .99]). **Next-item AUC is not a mastery or transfer claim** | SOLVER-PROVED-BOUNDED, witnesses EXACT-FINITE; the general tie **LEAN-PROVED** (`ObservationTies.twin_logged_eq`, `snapshot_twin`) | `claim/e3_transfer.py` / `out/claim/e3_transfer_check.json` | R4a, R5a; transfer battery README ("the claim is predictive") |

## Reading the rows together

- **The design decides more than the channel does.** Under a gate that unlocks on mastery of every named prerequisite,
  no channel separates any gate form (R1a). Under assigned order, every channel does (R1c). A pairwise authored map
  leaves OR and NONE tied (R1b). Self-selection hides even the sign of an effect (R4a). These are positivity statements
  made exact (LITERATURE §3.3).
- **A pairwise channel can certify AND clauses only** (R1d). Any prerequisite estimator that reads pairs (IITA, surmise
  relations, a COVAR neighbour map) returns "no relation" for an OR clause. Pilot 05's n - k bound is what that costs.
- **Outcome-only memory data fixes the decay curve, never the store architecture** (R2a). Only an intervention on one
  store (R2b), a store-specific readout (R2d) or a physical constraint (R2c) separates the architectures.
- **A product of two factors is fixed, the factors are not** (R3a). A selective intervention, or the factor entering a
  second observable pathway, breaks the tie (R3b, R3c).
- **E3's covariance gives forecasts, not susceptibilities** (R5a). The question "what does practising j do
  to k" needs an assigned practice design (R5c). A lagged log answers it only with two or more lags and no dynamic
  common factor left unmodelled (R5b).

- **The route of a correct answer is an attribution question no correctness log answers** (R6a-c). A scored log
  bounds independent success to an interval as wide as twice the external share, a route log halves that, and only an
  unaided probe under a randomised offer reads it (R6d). Success with a scaffold but not without has the same shape: its
  share is an interval from two marginals, and only the offer's average effect on later unaided success is identified
  (R6e). KTL-PROV, `prov/README.md`.
- **A claim's scope decides what can entail it** (R7, R8). Per-cell rates do not entail a joint claim across contexts
  and delays, and no forecast statistic entails a mastery, transfer or causal claim. KTL-CLAIM, `claim/README.md`.

## What these rows still need

These items are queued under KTL M1 in QUEUE:
- R1 at n = 4 with k-of-n gates;
- R2 at LearnerSim's own G9/M1 memory form (`MemoryM1`);
- R3 with LearnerSim's attention parameters;
- R5 with E3's fitted covariance from TRAIN outputs on disk;
- Lean for the cells still EXACT-FINITE, SYMBOLIC or solver-proved only: the separations at n (R1c, R3b, R3c, R4c),
  the bounds (R4b, R4c's Balke-Pearl interval), the LP optima of R1d and R5's INFLUENCE vs COMMON lag-1 and assigned
  (R5c) separations. The ties of R1a, R1b, R1d (certification), R2a-c, R3a, R4a, R5a and R5b's one-lag tie are
  LEAN-PROVED (LearnerSim `formal/supports/LearnerSimSupports/ObservationTies.lean`, §27 of its README, dev
  d8f9dce).

The separating experiments are in `docs/notes/RESEARCH-BACKLOG.md` (KTL rows of 18 Dec).
