# KTL-CLAIM: the scoped-claim contract and its entailment check (M2 step 1, 18 Dec 2026)

**Asked** (handover §6 step 1, plan §11 lab 01 and §12 D). Type a mastery claim so that its level, the probability of
meeting it, the posterior confidence and the calibration are four separate fields, built on the contracts the programme
already has. Give it a check that a claim is entailed by the observations and the assumptions, or else exhibit a
counterexample world. Try it on E3's outputs for one transfer battery family.

**Built.** Nothing parallel. The claim type names a learning-design-spec goal and level (`levels`, `passLevel`,
`targetConditions`, the condition order hardest first), takes its target, rule, thresholds and condition from LearnerSim's
`claim_reader` (domain score D = f_k(S), P(D >= .80) >= .95, announced or unannounced, review band), carries
`claim_record`'s V1-V8 as its evidence record, and states its premises as LearnerSim's P0-P6. Its `licenses()` is the
exact-match form of P5 (`readiness_requires_scope`), which LearnerSim does not yet implement ("no receiving readiness
function"), with the spec's rule that evidence under easier conditions evidences a different capability. The Lean side
went into LearnerSim's existing `MultipleClaims` (PR #549).

| file | does |
|---|---|
| `scoped_claim.py` | `Goal`, `Scope`, `Calibration`, `Evidence`, `ScopedClaim`; `validate()` (refusals, marks, what needs an entailment check), `licenses()` (P5, exact match), `from_reader()` (a claim_reader decision, copied) |
| `entail.py` | the check: a claim is ENTAILED (on the assumptions) iff observations AND assumptions AND NOT claim is UNSAT; SAT returns a counterexample law. Z3 decides it and gives the exact identified interval, HiGHS recomputes the interval, the witness is re-verified in Fractions; disagreement or unknown is ABSTAIN |
| `e3_transfer.py` | the transfer battery family (1) check, from committed aggregates only |
| `out/claim/*.json` | in the lab's `out/`: `entail_selftest.json`, `scoped_claim_selftest.json`, `e3_transfer_check.json` |

## The four quantities, kept apart

| field | is | from |
|---|---|---|
| `level` | an ordinal rubric level of the goal; "meets it" = a task scored at or above it | spec `levels`, `passLevel` |
| `cut` | the probability of meeting the level on one fresh task that the claim asserts, D >= cut | claim_reader `CUT` (.80) |
| `tau`, `mass` | the posterior confidence P(D >= cut \| evidence) and its threshold | claim_reader `TAU` (.95), the reader's `mass` |
| `calibration` | whether the mass was checked out of sample (P4) on this claim's scope cells, at the issuing tail, with its tolerance | TailCalibration, SequentialIssuance; a study record |

A claim with mass .97 says "we are 97% sure the learner's domain score is at least .80", not "the learner succeeds 97%
of the time". An unchecked calibration is a mark on the claim, never a default pass.

**Next-item AUC is not a mastery or transfer claim.** It (and log loss, and a forecast gain in nats) scores single next
answers. It says nothing about the level reached on a task pool, nothing about a delay or a new context, and nothing
about what practice does. The contract refuses a mastery, transfer or causal claim whose only evidence is a forecast
statistic (`AUC_RULE`), and allows it as a **predictive** claim, which licenses the forecast and nothing else.

## Results (each labelled)

**The engine reproduces mastery lab 01 exactly** (`entail.py --self-test`; SOLVER-PROVED-BOUNDED, the witnesses
EXACT-FINITE). The four-cell joint claim (familiar and novel contexts, two delays, every cell .9), checked at .65:

| evidence | identified interval of the joint claim | at .65 |
|---|---|---|
| per-cell marginals | [3/5, 9/10] | NOT ENTAILED (counterexample world) |
| within-context pairs | [31/50, 81/100] | NOT ENTAILED |
| all pairs | [63/100, 33/50] | NOT ENTAILED |
| the full joint block | 6561/10000 | ENTAILED (conditional) |

The planted pair passes both ways: P(a and b) >= 1/4 from P(a) = 1/2 alone is refuted, and P(a and b) >= 1/2 with b >= a
assumed is entailed. LEAN-PROVED in LearnerSim (PR #549): `MultipleClaims.four_claims_frechet` (four marginals at 9/10
give [3/5, 9/10], both ends attained) and `all_true_le`.

**E3's transfer battery outputs** (`e3_transfer.py`; XES3G5M TRAIN aggregates already committed by 12f' part ii, K16
and K16b; no corpus read):

| claim | kind | outcome | label |
|---|---|---|---|
| T1 COVAR hop-1 neighbours improve g + E3/K16's forecast of the first attempt on a never-met unit | predictive | **licensed as registered**: +.00040 [+.00029, +.00052] nats per target (K16b) | EMPIRICAL (the registered development reading, quoted) |
| T2 succeeding on a hop-1 neighbour raises success on the never-met unit (ATE >= .001) | causal | **NOT ENTAILED**: at both gains (+.00119 COVAR-NEAR, +.00040 COVAR-OVER-GK16) and every base rate .6-.9, the observational law matching the gain allows ATE in about [-.48, +.52]; the witness has ATE 0. Refused by the contract too (observational, forecast-only) | SOLVER-PROVED-BOUNDED; witness EXACT-FINITE; the general tie LEAN-PROVED (`ObservationTies.twin_logged_eq`, `snapshot_twin`) |
| T3 a high forecast for the never-met unit means mastery (D >= .80, mass >= .95, unaided) | transfer | **REFUSED** (AUC rule; no evidence on the receiving scope, no transfer premise), and **NOT ENTAILED** even granting it: one first-attempt forecast of .99 leaves P(all four pool tasks) in [0, .99]; all four marginals at .95 leave [.80, .95] | contract; SOLVER-PROVED-BOUNDED |
| T4 success in both contexts at both delays together | mastery, joint block | **NOT ENTAILED** from marginals or pairs; entailed from the joint block (lab 01 numbers; the battery carries no such cells) | SOLVER-PROVED-BOUNDED; LEAN-PROVED for marginals |
| T5 COVAR adds beyond E3/K16 alone | predictive | **REFUSED**: its registered verdict is UNANSWERABLE: FLOOR | contract |

So the transfer battery's family (1) licenses exactly what its README says it does, a predictive claim, and the
contract would refuse or fail to entail every stronger reading. A naive forecast difference at the battery's gain is
not negligible (a difference of about 4 points between learners who succeeded on the neighbour and those who did not,
at a base rate of .8, for the .0012-nat gain of COVAR-NEAR), which is why the wording matters.

## Issuing: the check is bound to claim_record (18 Dec 2026)

`studies/simulation/whole-model/claim_record.py` now has `issue(claim, checks, record=..., log=...)`, the one path by
which a claim with a V1-V8 record is issued. It runs `scoped_claim.validate` and every `entail.check` given. A claim
issues only if the contract refuses nothing and every check reads ENTAILED; NOT ENTAILED refuses it and records the
counterexample world (law, cells, the claim's probability in it, re-verified in Fractions); any ABSTAIN refuses; a
check the contract asks for and nobody supplied refuses. `record()`/`answer_table()` are unchanged (`selftest` 19/19
still passes; qualifiers.py unaffected). `python3 claim_record.py issue-selftest` (11/11,
`out/claim/claim_record_issue.json`, in `regress.py --only claim-prov`):

| case | outcome |
|---|---|
| E3 T1 forecast (predictive, COVAR over g + E3/K16) | ISSUED |
| E3 T2 causal transfer at the COVAR-NEAR gain, base .8 | REFUSED (contract and NOT ENTAILED), counterexample world with ATE 0 recorded |
| the same causal claim labelled randomised, with no randomisation premise | REFUSED by entailment alone (the contract passes it) |
| the same with the randomisation premise (linear at P(N) = 1/2) | ISSUED (ATE identified at 2d) |
| lab 01 joint-block claim from marginals / from the full joint / with no check | REFUSED with world / ISSUED / REFUSED |
| planted P(a and b) >= 1/2 with b >= a / >= 1/4 from P(a) | ISSUED / REFUSED with world |
| inconsistent observations (ABSTAIN) | REFUSED |

## Limits

- The engine treats observations as exact laws. Sampling and posterior uncertainty are not in it: run it at the ends
  of an interval, or on the posterior mass. P6 (population transfer) cannot be entailed by anything here.
- T2 abstracts the battery's cross-fitted logistic excess beyond g as the mutual information of two binary variables.
  The verdict does not depend on that abstraction (any observational statistic has a no-effect twin, Lean-proved), only
  the witness's numbers do.
- The worlds are binary potential responses on a handful of cells (at most 2^6 here). Larger scopes need the same LP on
  more cells, or column generation.

## Reproduce

    python3 claim/entail.py --self-test
    python3 claim/scoped_claim.py --self-test
    python3 claim/e3_transfer.py
    python3 regress.py --only claim-prov       # all four, against the committed outputs (seconds)

Tools: Python 3, Z3 5.5.0, SciPy (HiGHS), Fractions. Reads no corpus; no stochastic comparison, so no floor or
feasibility record (handover §7: exact-finite and solver results need none).
