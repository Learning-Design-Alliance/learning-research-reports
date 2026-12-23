# KTL-PROV: the route of a correct answer, and success with a scaffold but not without (M2 step 1, 18 Dec 2026)

**Asked** (handover §6 step 1, plan §12 E). Sharp bounds on independent success when a share of answers came by an
external route whose dependence on the learner's own ability is unknown; an operational definition of a zone of
proximal development (ZPD) and the design that identifies what can be identified about it; the observability-map row
"route of a correct answer"; the join with guessing-gaming.

**Definitions.** An attempt's route is independent or external (a supplied, copied or tool-generated answer, a guess,
help that gives the answer, a group's answer). Y is the scored outcome and Y_I the learner's independent potential
outcome on the same task at the same time; on the independent route Y = Y_I. What counts as external is set by the
claim's attribution (`claim/scoped_claim.py`, `Scope.attribution`): accessibility support is not solution assistance,
and AI collaboration can be the target competence. Nothing here infers misconduct from a model residual.
**Operational ZPD**: for a task, a defined scaffold and a population, a learner is in the zone when they succeed with
the scaffold and not unaided (both potential outcomes, same time). Whether the scaffold then causes later independent
success is a separate causal question with its own design.

## Results (`bounds.py` -> `out/prov/bounds.json`)

| | result | label |
|---|---|---|
| B1 unknown dependence | P(Y_I = 1) in [max(0, o - e), min(1, o + e)], each end attained. At o = .9: e .05 [.85, .95]; .10 [.80, 1]; .20 [.70, 1]; .40 [.50, 1]; with only e <= ebar the same intervals. Matches the scope follow-on pilot exactly | SOLVER-PROVED-BOUNDED (exact LP; Z3 and HiGHS agree), witnesses EXACT-FINITE; **LEAN-PROVED** (LearnerSim `RouteProvenance.indep_bounds`, `indep_lower_attained`, `indep_upper_attained`, `example_nine_tenths`) |
| B2 route logged | width e, not 2e: o .9, e .1 gives [.80, .90], [.85, .95] or [.90, 1] as the external attempts were all correct, half, or all wrong | SOLVER-PROVED-BOUNDED |
| B3 a route scored correct (guess) | [o - e, o]; reading "a guesser could not have done it" is the lower end | SOLVER-PROVED-BOUNDED; **LEAN-PROVED** (`correct_route_bounds`, `correct_route_cannot_do`) |
| B4 route independent of Y_I | P(Y_I = 1) = P(Y = 1 \| independent route); o .9, e <= .2 gives [7/8, 1], the pilot's number. Warranted only by that assumption | SOLVER-PROVED-BOUNDED; **LEAN-PROVED** (`indep_of_route`) |
| Z1 ZPD share from two marginals | [max(0, s - u), min(s, 1 - u)]; s .9, u .6: [3/10, 2/5]; exactly s - u = 3/10 under a monotone scaffold | SOLVER-PROVED-BOUNDED; **LEAN-PROVED** (`zpd_bounds`, `zpd_monotone`, `example_zpd`) |
| Z2 the identifying design | randomise the scaffold offer; probe success with the scaffold in the offered arm and unaided in the other, then unaided after a delay in both. The offer's effect on delayed unaided success (ITT) is identified (2/25 in the example); the ZPD share stays [3/10, 2/5]; whether the gain falls on ZPD learners is not identified (P(ZPD and gains) in [0, 19/50]) | SOLVER-PROVED-BOUNDED (16 potential-outcome types) |
| G guessing-gaming join | at each corpus's 4PL base rate and guess share of correct answers (G1, spent data): XES3G5M o .791, e .035, independent success in [.756, .791]; Eedi o .643, e .093, in [.550, .643]. The 4PL estimate is the lower end | exact given EMPIRICAL model-based inputs |

**What this means for a claim.** A claim of independent success (`attribution: independent`) read from a scored log
with an external share e is checked at its lower end, o - e (scoped_claim marks it as needing entailment). The route
log (claim_record's V5a help share) halves the width; only an unaided probe under a randomised offer removes it. The
map rows are R6a-e in `../OBSERVABILITY-MAP-ROWS.md` ("route of a correct answer").

**What it joins.** guessing-gaming measured the external routes it could see (lucky guesses through 4PL asymptotes,
gaming and help-seeking from action logs) and treated a guessed correct answer as one the learner could not have
produced. B3 says that reading is the lower end of an interval, exact given the share; the upper end is the scored rate
itself. ObservationTies' self-selection tie (map R4a) is the same structure on the choice to take help.

## Limits

- Bounds are for one population and one task family, with exact inputs; sampling error in o and e is not in them.
- Which routes count as external is the claim's decision, not the data's. A guess share from a 4PL fit is a model
  estimate with its own floor (guessing-gaming G1: about 2% of correct answers read as guesses in a world with none).
- The Z2 arm rates are illustrative, not a design for a particular corpus. The design itself is a backlog item, not a
  blocker (`docs/notes/RESEARCH-BACKLOG.md`, KTL-PROV row).

## Reproduce

    python3 prov/bounds.py
    python3 regress.py --only claim-prov

Reads no corpus (only guessing-gaming's committed aggregates); no stochastic comparison, so no floor.
