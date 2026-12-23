# Knowledge topology laboratory (KTL)

**Asked** (David, 18 Dec 2026: "I feel like we still don't have a fully analytical understanding of the problem space
and we keep wasting cycles testing things that can't even be observed"). Before any real-data structural study, which
structural distinctions between knowledge topologies can an observation channel separate, and does separating them
matter for the decision (L5) or for the claim (L3/L4)? Front door:
`docs/notes/KNOWLEDGE-TOPOLOGY-LAB-HANDOVER-2026-12-18.md`; plan: `docs/notes/KNOWLEDGE-TOPOLOGY-LAB-PLAN-2026-12-18.md`;
queue item KTL in `studies/simulation/whole-model/QUEUE.md`.

## The six candidate questions (plan §7)

1. When are two topologies observationally indistinguishable but instructionally distinguishable? (the observability
   map with the goal quotient)
2. What is the minimum intervention that distinguishes them? (optimal design on the map's "not separable" cells)
3. When does changing grain size preserve optimal instructional decisions? (lumpability, MDP state abstraction)
4. When can local evidence across contexts be glued into a general competence claim? (sheaves, contextuality)
5. What are the upper and lower bounds on the value of a new kind of observation? (value of information, Blackwell)
6. Which structural properties stay invariant across binary, graded and continuous representations? (polytomous KST,
   cognitive diagnosis models)

Each gets a novelty verdict (answered, partly answered, open) in `LITERATURE.md` before any study is registered on it.

## Order of work

Literature, then Lean (LearnerSim `formal/supports`, beside the existing modules), then Z3 (counterexamples under
relaxed assumptions), then SymPy, then simulation (the observability map's calibration rows), then experimental design
(to `docs/notes/RESEARCH-BACKLOG.md` or a data request, never a blocker). Milestones M0-M2 in handover §6.

## Labels

Every result carries one: **EXACT-FINITE** (exhaustive enumeration), **SYMBOLIC** (SymPy identity), **SOLVER-PROVED-
BOUNDED** (Z3; says "for n <= k" and never more), **LEAN-PROVED** (`lake build`, no `sorry`), **SIMULATION**
(registered, with a floor), **EMPIRICAL-UNTESTED**. Each result states its assumptions (above all the transition
convention: persistent mastery, named single-skill actions), its witness or proof with tool, version and commit, and
its limits. "Not separable" cells and counterexamples are first-class results.

## What is here (M0, 18 Dec 2026)

- `PRIOR-ART.md`: the internal prior-art map (handover §5): each lab result and each map row against what the
  programme already established, with paths and commits, and the calibration rows' status.
- `LITERATURE.md` (written separately): the external extraction in five strands, with novelty verdicts.
- `regress.py`, `fixtures/bundles.json`: the pilots as regression fixtures. The bundles stay verbatim in
  `docs/notes/knowledge-topology-lab-*/`; the runner copies only each bundle's scripts into a scratch folder, reruns
  them in order and compares every output JSON (and every generated `.smt2`) with the committed one. Floats within
  1e-8 (absolute or relative), timing keys (`seconds`, `runtime`) ignored, tied argmin/argmax labels compared by their
  value. The ctypes Z3 scripts run against the z3-solver package's `libz3.so` (Z3 5.5.0), linked as `libz3.so.4`.
  `python3 regress.py --self-test` checks the comparator fails on planted differences. Output `out/regress.json`.
- `study.yaml`: the lab's card (registration stage).

## M1 so far (18 Dec 2026): the kernel, rows R1-R5 and the queue screen

- `ktl/kernel.py`: the typed kernel (Space, Gate, World, Design, Channel, LinearStores) and `separate()`, which returns
  not separable / separable / separable at n with its evidence (exact rational laws, TV, KL, Chernoff, Bhattacharyya
  bounds). Invariants I1-I5 are Hypothesis tests in `ktl/test_kernel.py`.
- `map/r1_arity.py` ... `map/r5_susceptibility.py` -> `out/map/*.json`: rows R1 (arity vs channel), R2 (serial vs
  parallel memory), R3 (attention x efficiency), R4 (self-selected help), R5 (E3 covariance as susceptibility),
  written up in `OBSERVABILITY-MAP-ROWS.md` (part of `OBSERVABILITY-MAP.md` by reference; the map holds the
  calibration rows C1-C3). Rerun as the `map-rows` fixture bundle.
- `SCREEN.md`: "Observable?" for every coordinator-queued and paused item, with a recommendation each.
- Exact and symbolic results only (EXACT-FINITE, SYMBOLIC, SOLVER-PROVED); no simulation, so no registration, floor or
  feasibility record applies; the Z3 and SymPy calls are the row scripts themselves.

## M2 step 3 (18 Dec 2026): the fiber lab, granularity rows G1-G4

- `fiber/`: claim sufficiency and lumpability (Kemeny-Snell strong, Buchholz exact, Markov from the start state) of
  coarse grains of LS-fiber, a discretised LearnerSim module at dev ba027c4 (coupled gain, combination practice,
  composability z, decay floor), with the coarsest valid grain per claim and menu. Averages are never exact under
  coupling (SYMBOLIC: exact iff c = 0, single practice only); KC levels always are; skill and module orbits are exact
  on menus that name no KC and are the coarsest grain for conjunctive claims. The scope follow-on's 10 of 18 is
  reproduced. Lean: LearnerSim `Lumpability.lean` (PR #550). Rows G1-G4 in `OBSERVABILITY-MAP.md`; grain screen in
  `SCREEN.md`; `fiber/README.md`.

## Step 2 (18 Dec 2026): KTL-OSSE, design rows O1-O5

- `osse/`: an observing-system simulation experiment in LearnerSim dev d8f9dce. Seven observation designs are compared
  at an equal budget on five target families, each a world with a twin matched to it on the log. It was registered
  before running (`osse/study.yaml`, `osse/out/feasibility.json`, formal screen), with repair R1 (a paired bootstrap)
  registered before the re-read.
- MAP verdict: 23 of 27 map calls held.
- Cheapest designs: NOVEL or PAIRED for the durable level; PREPOST for routed success (n* 94) and spillover (n* 41,
  the only design that recovers it).
- No design recovers prerequisite direction or gate form at n 1500.
- Failed calls: C3's log tie (in full LearnerSim the log separates weakly) and assigned order for prerequisites.
- Rows O1-O5 are in `OBSERVABILITY-MAP.md` and the OSSE screen in `SCREEN.md`. Data requests: #62 (comment) and #67.
  Research request: #68. Backlog: two rows. Regress bundle: `osse`.

## Step 4 (18 Dec 2026): KTL-DYN, dynamics rows Y1-Y4

- `dyn/`: LearnerSim's own growth law at dev f36689e, swept on paired streams over coupling, half-life, noise and the
  schema gate, and registered before running (`dyn/study.yaml`, `dyn/out/feasibility.json`).
  - Coupling: not separable from log, snapshot or delayed probe in the stable range at n 1500, though the target
    differs by up to .12.
  - Forgetting: separable on the delayed probe at h 60 days only.
  - Gate: separable on the log's combination answers only (the probes tie exactly).
  - No cell is stationary, so balance statements are SYMBOLIC or NUMERIC only.
  - Labels per claim (SIMULATION for the sweep). Rows Y1-Y4 in `OBSERVABILITY-MAP.md`; dynamics screen in
    `SCREEN.md`; `dyn/README.md`.

## Fixture result (18 Dec 2026, `out/regress.json`; Python 3.13, NumPy/SciPy/SymPy as recorded there)

| bundle | verdict | notes |
|---|---|---|
| pilot 01 (atlas, marginals, playability) | PASS | byte-identical, 37 s |
| pilot 02 (control) | PASS | identical but `seconds`; C++ searches not run (`verify_blind_curriculum.py` checks their lengths) |
| pilot 03 (stochastic) | PASS | 484 floats differ by at most 4.8e-15; 8 tied argmin/argmax labels differ with equal values (the `max_gain_family` gains are all round-off, max 2.2e-16) |
| pilot 04 (decision-identifying) | PASS | byte-identical; 10 of 10 `.smt2` identical, `smt_results.json` identical under Z3 5.5.0 |
| pilot 05 (projection probe) | PASS | byte-identical |
| labs 05-10 | PASS | byte-identical; 17 of 17 `.smt2` identical; `unit_tests()` passes |
| mastery series | PASS | identical but `runtime` |
| scope follow-on | PASS | byte-identical |
| map rows R1-R5 (M1, added 18 Dec) | PASS | byte-identical, 10 s |
| C2 noise sparsity (map row, 18 Dec) | PASS | byte-identical, 4 s |
| C3 paired worlds (map row, 18 Dec) | PASS | byte-identical, about 11 minutes on four cores |
| fiber (granularity rows G1-G4, 18 Dec) | PASS | byte-identical, 23 s |
| dyn (dynamics rows Y1-Y4, 18 Dec) | PASS | byte-identical, 55 s (needs the LearnerSim clone with f36689e) |

The pilot bundles run in about 2.5 minutes and C3 in about 11 minutes (four cores), so no job needs checkpointing
(CHECKPOINT=short).

## Claim and provenance contracts (KTL-CLAIM, KTL-PROV, 18 Dec 2026)

- `claim/`: the scoped claim type (level, probability of meeting it, posterior confidence, calibration as separate
  fields) and Z3/LP entailment with verified counterexample worlds, tried on the E3 transfer battery's committed
  aggregates. `claim/README.md`.
- `prov/`: sharp bounds on independent success when some correct answers came by an external route, and an
  operational ZPD from randomised scaffold offers with delayed unaided probes. `prov/README.md`.
- Map rows R6-R8 in `OBSERVABILITY-MAP-ROWS.md`; regression bundle `claim-prov`; bearings in `SCREEN.md`.

## Calibration rows and the separable-cell rule

David adopted the separable-cell rule on 18 Dec ("Adopt the separable-cell rule once calibration passes"), effective
when all three calibration rows come out "not separable" from exact results. The rows are in `OBSERVABILITY-MAP.md`:

| row | verdict | label | source |
|---|---|---|---|
| C1 gated logs tie a prerequisite and its reversal | not separable (one parent per module) | SYMBOLIC | `studies/identifiability/claims-and-structure/voi/out/formal-screen-claims-and-structure-voi-2026-12-10T183859Z.json` |
| C2 5% mastery noise erases antimatroid sparsity | not separable with the noise rate unidentified (any eps > 0); separable at n >= 80 with eps .05 known | SYMBOLIC / EXACT-FINITE | `c2_noise_sparsity.py`, `out/c2_noise_sparsity.json` |
| C3 the paired-worlds tie | not separable at n 1500 on the learning curve (LS-core, G_PRACTICE x .5, MEM_DUR .5-.6); delayed new items separate | EXACT-FINITE + SYMBOLIC | `c3_paired_worlds.py`, `out/c3_paired_worlds.json` |

**The rule is in effect from 18 Dec 2026** (CLAUDE.md, "How a study is expected to behave"). Two refinements the exact
rows make to the dead ends are in the map: the floor's 5% was its statistic's limit, not the channel's (C2), and
LS-core puts the tie at MEM_DUR .5-.6, not at the simulator's 2.0 (C3). Both rows are regression fixtures
(`fixtures/bundles.json`).

## M2: KTL-DX, design when probes are practice (18 Dec 2026)

`dx/README.md` reports the exact optimal adaptive designs against greedy EC2, EVSI and entropy designs, for small
kernel worlds where each probe also teaches or forgets. The results are in map rows D1-D6 (`OBSERVABILITY-MAP.md`),
and the design changes for queued studies are in `SCREEN.md`. The headlines, labelled:
- Ignoring the state change costs up to .46 on a claim about now and .53 on a route (EXACT-FINITE). The same greedy
  rules under the true dynamics stay within .11.
- The guarantee transfers when probes do not re-probe a skill and the target is the state before the probes
  (SYMBOLIC + EXACT-FINITE).
- Measurement-only probes cannot certify a route, while practice probes can (EXACT-FINITE).
- M(n) is not an arm minimum when acquisition is stochastic: (n-2)! arms with traces, at n <= 4.
- n(n+1)/2 becomes n(n+1)/(2a) in expectation.

All of it is exact, with no simulation and no floor. Fixture bundle `dx`.

## Formal screen and registration

M0 registers no stochastic comparison: the fixtures rerun committed scripts and the calibration reading quotes
committed exact results, so no feasibility record or formal screen applies to M0 itself (formal screen: not
applicable, no candidate or readout is put to a solver here). Every M1/M2 simulation is registered before it runs with
its own formal screen, feasibility record and floor; exact-finite results need no floor. No real data, no sealed,
held-out or TEST split, no LearnerSim default change; local CPU, about US$0. Open items live in QUEUE item KTL.
