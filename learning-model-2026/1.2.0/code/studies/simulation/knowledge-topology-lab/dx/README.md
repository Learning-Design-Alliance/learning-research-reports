# KTL-DX: adaptive design when every probe is also practice (KTL M2, 18 Dec 2026)

**What was asked.** The decision-region and value-of-information results assume that a test does not change what it
measures. These include EC2 and equivalence-class determination (golovin-2010), DRD and HEC (javdani-2014), and EVSI
(howard-1966). A practice offer does change it. LITERATURE.md §4.4 names this as the gap KTL-DX sits in. The plan is
§8 of `docs/notes/KNOWLEDGE-TOPOLOGY-LAB-PLAN-2026-12-18.md`. The question has four parts:
- (a) What decision must the engine make, and what are its regions?
- (b) What are the exact optimal adaptive designs for small worlds, and how do greedy EC2, EVSI and entropy rules
  compare when they ignore the state change?
- (c) Where does ignoring it cost, and is there a condition under which the greedy guarantee survives?
- (d) Do pilot 04's M(n) and pilot 02's n(n+1)/2 still hold as design minima?

**Scope.** These are toy worlds from the M1 kernel (`ktl/kernel.py`). No corpus is read. Every number is an exact
expectation over the full outcome tree, so nothing here is a simulation and no floor applies (handover §7).
LearnerSim is not touched. Labels are those of handover §7. The labs 05-10 uncertainty toy (`05_uncertainty.py`) is
regression case 0. It stays in the `labs-05-10` fixture bundle; it is the measurement-only, fresh-learner limit of
this setup.

## (a) The decision problem

| | |
|---|---|
| Hypotheses | (topology, initial state s0). There are 15 topologies on three skills A, B, G (G is the goal): A/B unordered, A<B or B<A, times G's gate NONE, AND(A), AND(B), AND(A,B) or OR(A,B). The prior is uniform. s0 is either empty or uniform over the topology's feasible states. |
| Probe | One attempt by the learner in front of the engine. The response is read from the current state through slip and guess. The attempt then acts on the learner (the kernel's convention): the skill is acquired at rate `a_probe` if its gate is open, and each mastered skill is forgotten with probability `phi`. `a_probe = 0, phi = 0` is the measurement world the literature assumes. `a_probe = a_teach` means every probe is practice. |
| Budget | k adaptive probes, then one decision. |
| CLAIM_NOW | Certify "G mastered now" or not. Loss is 1 when wrong about the state at decision time. Regions: {G in s} and {G not in s}. |
| CLAIM_PRIOR | Certify "G was mastered when the session began" (a placement claim about s0). |
| ROUTE | Commit to a two-offer teaching plan (9 words over A, B, G). Loss is the exact probability that G is still unmastered after the plan, starting from the state the probes left. Regions are the hypotheses for which a plan is optimal, and they overlap where plans tie (DRD). |

A second objective, **CERTAINTY**, is DRD's own: probe until the posterior lies inside one region, with a cap of
K = 6 probes. It is noise-free, and it reports the expected number of probes, the mass still uncertain at the cap,
and the error of the stopping decision.

## (b) Optimal against greedy (EXACT-FINITE, `dx_grid.py` → `out/dx_grid.json`)

**Policies.**
- **OPT**: Bayes-optimal under the true dynamics, by dynamic programming over beliefs on (topology, s0, current
  state).
- **Greedy rules**: EVSI (one-step expected value of sample information), EC2 (edge cutting, with each hypothesis
  classed by its optimal decision) and ENT (topology entropy).
  - *-static*: the literature's model. The posterior is updated as if probes changed nothing, and the decision is
    read at s0.
  - *-aware*: the true dynamics. For EC2 this means classes indexed by the current state, which move with the probes,
    so no guarantee is claimed for it.
- **EC2-static+aware**: static probe choice with an aware reading. It separates the probe choice from the reading.
- **RANDOM-aware**: random probes with an aware reading.

**The grid.** 864 points: 3 decisions × 6 combinations of (a_teach, a_probe) × phi {0, 1/10} × (slip, guess)
{(0,0), (.1,.1), (.2,.2)} × s0 {empty, feasible} × k 1-4.

**Control.** In the measurement world, every static rule equals its aware version exactly (maximum difference 0).

Regret against OPT is in expected terminal loss: the probability of a wrong claim, or of an unfinished route.

| decision | probes | EVSI-static max / mean | EC2-static max / mean | EVSI-aware max / mean | EC2-aware max / mean | ENT-static max |
|---|---|---|---|---|---|---|
| CLAIM_NOW | measure (48 points) | .040 / .005 | 0 / 0 | .040 / .005 | 0 / 0 | .360 |
| CLAIM_NOW | act (240) | **.456 / .045** | **.446 / .042** | .110 / .003 | .155 / .013 | .609 |
| CLAIM_PRIOR | measure | .040 / .005 | 0 / 0 | .040 / .005 | 0 / 0 | .360 |
| CLAIM_PRIOR | act | **.151 / .007** | **.236 / .018** | .038 / .001 | .027 / .001 | .360 |
| ROUTE | measure | .00003 / .000001 | .058 / .004 | .00003 / .000001 | .058 / .004 | .006 |
| ROUTE | act | **.533 / .111** | **.533 / .107** | .033 / .002 | .273 / .036 | .533 |

**What it shows.**
- **The cost is in ignoring the state change, not in being greedy.** Once probes act, greedy EVSI under the true
  dynamics stays within .11 of optimal (mean ≤ .0035). The same rule under the static model loses up to .46 (a
  wrong claim) and .53 (an unfinished route).
- **Most of the static loss is in the reading.** On ROUTE, the reading costs up to .40 (mean .079) and the probe
  choice up to .18 (mean .027). For CLAIM_PRIOR, static EC2 probes with an aware reading are optimal at all 240
  "act" points. Only the reading costs there.
- **State-indexed EC2 is not a safe repair.** Its regret reaches .27 on ROUTE, against .033 for EVSI-aware.
- **Exact witnesses (Fractions).**
  - CLAIM_NOW, noise-free, a = 1, k = 3, feasible s0: EC2-static regret 2809/6300 (.446) against OPT 0. On 33.5% of
    paths the static posterior is empty: it cannot explain a probe that failed and then succeeded.
  - ROUTE, empty start, a = 1, slip = guess = .2, k = 2: EC2-static and EVSI-static regret 8/15 against OPT 0. The
    static reading plans from the empty state the probes have already left.
  - CLAIM_PRIOR, a = 1, slip = guess = .1, k = 3: EC2-static 589/2500 (.236). The static model reads a probe that
    taught as evidence about the start.

**Certainty objective** (exact, noise-free, `out/dx_grid.json#/certainty`).
- **Measurement-only probes on one learner cannot certify a route.**
  - From an empty start every policy, OPT included, ends uncertain with probability 1: a measurement of a learner in
    a known state carries no information about the gates.
  - From a feasible start, .196 of the mass stays uncertain.
- **Practice probes (a = 1) certify the route in one probe (OPT).** The probe acts as an intervention, so the
  information about the topology comes from the state change itself. DRD's measurement assumption does more than
  weaken a guarantee here: it removes the channel that carries the decision-relevant information.
- **Static policies stop "certain" and are wrong.**
  - CLAIM_NOW error .36 at a = 1 and .18 at a = 1/2.
  - ROUTE from empty: error .267, with an empty static posterior on .667 of paths.
- **EC2's bound in the measurement rows.** golovin-2010's factor is 2 ln(1/p_min) + 1 = 6.4 to 10.6. EC2/OPT is
  1.14 at most (ROUTE, feasible start: 2.547 against 2.231 probes). With practice probes, state-indexed EC2's cost
  ratio is 1.81 (CLAIM_NOW) and 1.92 (ROUTE). These are inside the numeric bound, but no theorem covers them.

## (c) Where the guarantee survives, and where it breaks (`dx_screen.py` → `out/dx_screen.json`)

**Lemma L1 (SYMBOLIC; prose proof for all n).** Assume:
- **P1**: a probe's response is read before the attempt acts;
- **P2**: an attempt changes only the attempted skill;
- **P3**: there is no forgetting;
- **P4**: no skill is probed twice.

Then the joint law of responses, topology and s0 is the same whether or not the probes act.

*Proof.* The t-th probe's response depends on the state only through s_t[q], and P2-P4 give s_t[q] = s0[q];
induction on t.

*Check.* A polynomial identity in (a, slip, guess) over 1,200 cases: every topology, every feasible s0, every
non-repeating sequence of length up to 3. No failures.

*Each premise dropped once.*
- A repeated probe of G changes the law by ±a·g·(g + s − 1).
- Forgetting changes it by ±phi·s·(g + s − 1).

Both vanish only for an uninformative probe (s + g = 1).

**Proposition P (EXACT-FINITE on this family; prose proof).** Assume P1-P4 and **P5**: the decision's loss depends on
(topology, s0) only, as in a placement claim. Then the posterior and the Bayes decision are the same as in the static
problem, so the dynamic problem is the static ECD/DRD problem. EC2's and HEC's guarantees (golovin-2010,
javdani-2014) transfer verbatim.

*Check.*
- 1,053 tree nodes have equal posteriors.
- Every policy's value is equal at a_probe 0, 1/2 and 1, for k ≤ 3 and three noise levels.

*Premises dropped (largest static-minus-aware gap).*

| premise dropped | largest gap |
|---|---|
| P5, CLAIM_NOW | 47/175 (.269) |
| P5, ROUTE | 19/225 (.084) |
| P4 (repeats), CLAIM_PRIOR | 1699/7875 (.216) |
| P3 (forgetting 1/10), CLAIM_PRIOR | 0 |

Forgetting breaks L1's identity, but on this family and k ≤ 3 it changed no decision. P3 stays a premise of the
proof.

So the information half of the guarantee survives non-repeating probes. What breaks it is either:
- a target that moves with the probes (a claim about the state now, a plan from the state now); or
- re-probing a skill the learner has just practised.

**The one-probe claim (SYMBOLIC closed form + SOLVER-PROVED-BOUNDED, Z3 5.5.0).** Set-up: G is open, it is mastered
at the start with probability p, one probe of G teaches at rate a, and the claim is about G now.
- With a in [0, 1] and s, g in [0, .2], the static reading's regret reaches **1** (p = 0, a = 1: the probe teaches
  and the static claim never certifies). Regret > 1 is UNSAT.
- With a ≤ 1/2, the maximum lies in [.19995, .20001], near a = 1/2, s = g = .2, p = .2.
- With a = 0, regret > 0 is UNSAT (the control).

These bounds hold on the stated boxes only.

## (d) The design minima under state-changing probes (`dx_bounds.py` → `out/dx_bounds.json`)

Both pilot bounds already concern offers that change the learner. What they assume is **deterministic acquisition**,
and pilot 04 also assumes a fresh learner per arm.
- **M(n) does not extend as a minimum number of arms.** (EXACT-FINITE n ≤ 5 / n ≤ 4.)
  - With acquisition at rate a < 1, pilot 04's witness pairs are separated by many arms, not by q alone: up to 65 of
    65 at n = 5. Failures act as random sub-words. The indispensability half of the proof needs a = 1.
  - The exact minimum fixed designs, by exhaustive search, at n = 3, 4:
    - a = 1 reproduces M(n) (3, 8) on both channels;
    - a = 1/2 and a = 1/3 give **1, 2 arms with full traces** and **2, 4 with goal-only outcomes**.
  - For full traces the minimum is (n − 2)! for every n. This rests on a prose proof (`dx_bounds.py` B2) with an
    exact check at n ≤ 4. The goal-only count, the sum over t ≤ n − 2 of t!, is a conjecture beyond n = 4.
  - What grows is the number of learners. An upper bound for the canonical design is the sum over arms q of
    ceil(ln δ / ln(1 − a^|q|)): 130 learners at n = 4, a = 1/2, δ = .05, against 8 at a = 1. The minimum cohort is
    open.
  - **One learner with no reset cannot run any of these designs.** On one learner, M(n) is a minimum cohort of M(n)
    fresh learners, one arm each, and only at a = 1.
- **n(n+1)/2 extends in expectation.** (EXACT-FINITE n ≤ 4 + prose proof.)
  - At a < 1 the worst case is unbounded.
  - The sweep policy's expected cost is at most n(n+1)/(2a) on every antimatroid. Each pass over the j unmastered
    skills costs at most j and gains an eligible skill with probability ≥ a.
  - The bound is attained on the chain ordered against the sweep. The check is exact on all 3, 22 and 485
    antimatroids at n = 2, 3, 4, for a in {1/2, 3/4, 1}.
  - Whether any policy has a smaller worst-case expectation is open: pilot 02's adversary argument needs
    deterministic acquisition.

## Limits

- Three skills, 15 topologies and k ≤ 4. One rate for every skill. The failed-retrieval gain (a failed attempt
  teaching differently from a correct one, f in row 56) is not modelled.
- Plans are two offers long. Losses are 0/1 claims, or the probability that a plan fails.
- No E3 or K16P parameters are used. The plan's "coupled-state model as world generator" is the next step (QUEUE
  KTL).
- EC2 is the noise-as-realisation form, with ties broken to the first decision. HEC is not implemented.
- No Lean. L1 and P are short inductions and are queued as Lean targets.

## Reproduce

    python3 dx/dx_grid.py     # about 1 minute on four cores
    python3 dx/dx_screen.py   # seconds (SymPy, Z3)
    python3 dx/dx_bounds.py   # about 30 seconds
    python3 regress.py --only dx
