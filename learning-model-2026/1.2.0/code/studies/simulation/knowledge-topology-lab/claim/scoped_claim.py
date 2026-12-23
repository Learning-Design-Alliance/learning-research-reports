"""KTL-CLAIM: the scoped-claim contract, as an extension of the contracts the programme already has.

Reads no corpus. Nothing here is a new claim rule: it types what the existing contracts already say, puts the four
quantities a mastery claim mixes up in four separate fields, and refuses what they would refuse.

WHAT IT EXTENDS (build nothing parallel; handover section 6, plan section 12 D)
  learning-design-spec (read-only, 31d3c67): a goal's `levels` (ordered, the last is the bar), `passLevel` (a lower
      level that also passes) and `targetConditions` {support, resources, collaboration, pace}, with `support` and
      `collaboration` ordered hardest first (grammar/blocks/assessment.md). The spec refuses a goal carrying
      `uncertainty`, `confidence`, `mastery` or `probability`: those live on a CLAIM about a learner, never on the goal.
      So a claim names a goal and a level, and carries the probabilities itself.
  LearnerSim model/claim_reader.py (dev d8f9dce): the target is the domain score D = f_k(S), the probability of success
      on a fresh task from k's aligned pool, done independently (CLAIM_TARGET); the rule is P(D >= c) >= tau with
      c = CUT .80 and tau = TAU .95; a decision within REVIEW_BAND is "unresolved"; the task condition is announced or
      unannounced (CONDITION per reader); the interval is credible, never confidence.
  this repo's studies/simulation/whole-model/claim_record.py: the evidence record V1-V8 (answer counts, repeats,
      formats, thin items, help shares V5a, days, contexts, person fit, horizon V7 with HORIZON_DAYS 30, scorer types
      V8). A claim carries its record; the record's help share is the evidence's route (see prov/).
  LearnerSim formal (formal/README.md): premises P0-P5 of ScopedMasteryClaim.scoped_mastery_claim and P6 (population
      transfer) outside it. P5 (`readiness_requires_scope`) is "not yet supported: LearnerSim has no receiving readiness
      function". `licenses()` below is that function's exact-match form, with the spec's condition order.
  LearnerSim Lean: MultipleClaims (union bound; now `all_true_le`, `four_claims_frechet`), NoisyProbe (a probe with
      miss m and false pass f recovers the rate only when m + f != 1), RouteProvenance (new: the route of a correct
      answer; success with a scaffold but not without).

THE FOUR QUANTITIES, KEPT APART (lab D: "separate ordinal level, probability of meeting that level, posterior
confidence and out-of-sample calibration")
  level        an ordinal rubric level of the goal (spec `levels`); "meets the level" = a task scored at or above it.
  q, cut       q = P(score >= level | state, do(protocol), pool): the probability of meeting the level on one fresh
               task, i.e. claim_reader's domain score D when "success" is "at or above the level". `cut` is c: the
               claim says D >= c.
  confidence   the posterior mass P(D >= c | evidence) and its threshold tau (claim_reader's mass and TAU). A claim
               with mass .97 says "we are 97% sure D >= .80", not "the learner succeeds 97% of the time".
  calibration  whether the mass has been checked out of sample (P4) on THIS claim's scope cells, at the issuing tail
               (first crossing, TailCalibration and SequentialIssuance), with its tolerance and record. Unchecked is a
               state, never a default pass.

THE SCOPE (lab D's list; every field is required, "not established" is a legal value and is reported)
  goal, level, pass_level; target_conditions (spec vocabulary); task pool and weights; contexts and transfer distance;
  condition (announced or unannounced, claim_reader); horizon(s) in days; intervening practice policy; attribution
  (independent, assisted, group, productivity); aggregation over scope cells ("min-over-cells": every cell's own claim
  holds; "joint-block": all cells succeed together on one occasion, which needs a joint law, not multiplied marginals);
  timing (CLAIM_NOW: the state after the evidence's updates; CLAIM_PRIOR: placement, the state before teaching, read
  from first attempts only, refused otherwise; the DX screen, SCREEN.md KTL-CLAIM); evidence (kind, the claim_record,
  the route shares, which attempts it reads); assumptions (named: P0-P6, monotone aid, ...).

KINDS OF CLAIM, and what evidence can carry each
  mastery      a scoped domain-score claim (the claim_reader claim). Evidence: answers on the scope's pool.
  transfer     a mastery claim on a pool, context or horizon OTHER than the evidence's. Needs a transfer premise (P5/P6
               on the receiving scope) or evidence on the receiving scope; never a forecast statistic.
  predictive   "a forecast of the next first attempt improves by G nats": the statement a forecast gain or a next-item
               AUC supports. It licenses nothing else. NEXT-ITEM AUC (OR LOG LOSS, OR A FORECAST GAIN) IS NOT A MASTERY
               OR TRANSFER CLAIM: it ranks or scores single next answers, says nothing about the level reached on a
               pool, nothing about a delay, and nothing about what practice does (it is identified on any channel where
               a confounded twin ties a causal one: map row R5a, LEAN-PROVED `snapshot_twin`).
  causal       "practice on j raises success on k". Needs an assigned or randomised design (map R4c, R5c).

    python3 claim/scoped_claim.py --self-test   # writes out/claim/scoped_claim_selftest.json
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Sequence

# learning-design-spec grammar/blocks/assessment.md: ordered hardest first
SUPPORT = ('none', 'hints', 'worked-examples', 'ai-tutor', 'ai-allowed')
COLLABORATION = ('individual', 'peer')
RESOURCES = ('none', 'notes', 'provided-materials', 'web', 'people', 'ai')
# LearnerSim model/claim_reader.py (dev d8f9dce)
CUT, TAU = 0.80, 0.95
READERS = {'e3': 'announced', 'lapse-rlc': 'unannounced'}
# this repo, claim_record.py
HORIZON_DAYS_CHECKED = 30.0
KINDS = ('mastery', 'transfer', 'predictive', 'causal')
ATTRIBUTION = ('independent', 'assisted', 'group', 'productivity')
AGGREGATION = ('single-cell', 'min-over-cells', 'joint-block')
FORECAST_EVIDENCE = ('next-item-auc', 'next-item-logloss', 'forecast-gain')
NOT_ESTABLISHED = 'not established'
# SCREEN.md KTL-CLAIM row (the DX screen): a claim says which state it is about
TIMING = ('CLAIM_NOW', 'CLAIM_PRIOR')       # the state after the evidence's updates; the state before the first attempt
ATTEMPTS = ('first', 'all')                 # which attempts the evidence reads
AUC_RULE = 'NEXT-ITEM AUC (OR LOG LOSS, OR A FORECAST GAIN) IS NOT A MASTERY OR TRANSFER CLAIM'


@dataclass(frozen=True)
class Goal:
    """A spec goal, as much of it as a claim needs (spec/goals.md)."""
    id: str
    levels: Sequence[str]                       # ordered lowest first; the last is the bar
    pass_level: Optional[str] = None
    target_conditions: Dict = field(default_factory=dict)   # support, resources, collaboration, pace

    def rank(self, level: str) -> int:
        return list(self.levels).index(level)

    @property
    def passing(self) -> str:
        return self.pass_level or self.levels[-1]


@dataclass(frozen=True)
class Scope:
    pool: str                                   # task pool id (k's aligned pool)
    weights: str = 'equal'                      # or a named weighting
    contexts: Sequence[str] = ('familiar',)
    transfer_distance: str = 'none'             # none, near (hop 1), far, NOT_ESTABLISHED
    condition: str = 'unannounced'              # announced or unannounced (claim_reader)
    horizons_days: Sequence[float] = (0.0,)
    practice_policy: str = NOT_ESTABLISHED      # intervening practice between evidence and horizon
    conditions: Dict = field(default_factory=dict)   # the conditions the claim is about (spec vocabulary)
    attribution: str = 'independent'
    aggregation: str = 'single-cell'
    timing: str = 'CLAIM_NOW'                   # CLAIM_NOW (post-update state) or CLAIM_PRIOR (placement, first attempts)


@dataclass(frozen=True)
class Calibration:
    status: str = 'unchecked'                  # checked, unchecked, failed
    check: str = 'P4'
    record: str = NOT_ESTABLISHED               # study path or commit
    cells: Sequence[str] = ()                   # scope cells it was checked on ("pool|context|horizon")
    tail: str = NOT_ESTABLISHED                 # first-crossing, fixed-day, whole-sample
    tolerance: Optional[float] = None


@dataclass(frozen=True)
class Evidence:
    kind: str                                   # answers, joint-block, forecast-gain, next-item-auc, ...
    pool: Optional[str] = None
    contexts: Sequence[str] = ()
    horizon_days: Optional[float] = None
    conditions: Dict = field(default_factory=dict)
    record: Dict = field(default_factory=dict)  # claim_record V1-V8 fields, when it is answers
    external_share: Optional[float] = None      # route share not shown independent (prov/); None = not established
    design: str = 'observational'               # observational, assigned, randomised
    attempts: str = 'all'                       # first (first attempts only) or all


@dataclass(frozen=True)
class ScopedClaim:
    learner: str
    kind: str
    goal: Goal
    level: str
    scope: Scope
    cut: float = CUT                            # the probability of meeting the level the claim asserts (D >= cut)
    tau: float = TAU                            # the confidence threshold on P(D >= cut)
    mass: Optional[float] = None                # the posterior confidence P(D >= cut | evidence), from the reader
    reader: str = 'lapse-rlc'
    calibration: Calibration = Calibration()
    evidence: Sequence[Evidence] = ()
    assumptions: Sequence[str] = ()

    def to_json(self) -> Dict:
        return asdict(self)


def _harder_or_equal(a: Dict, b: Dict) -> List[str]:
    """Conditions on which `a` is EASIER than `b` (spec: more support, more collaboration, a resource b rules out)."""
    out = []
    if 'support' in a and 'support' in b and SUPPORT.index(a['support']) > SUPPORT.index(b['support']):
        out.append(f"support {a['support']} is easier than {b['support']}")
    if ('collaboration' in a and 'collaboration' in b
            and COLLABORATION.index(a['collaboration']) > COLLABORATION.index(b['collaboration'])):
        out.append(f"collaboration {a['collaboration']} is easier than {b['collaboration']}")
    ra, rb = set(a.get('resources', ())), set(b.get('resources', ()))
    if 'resources' in a and 'resources' in b and ra - rb:
        out.append(f'resources {sorted(ra - rb)} are ruled out by the target')
    return out


def validate(c: ScopedClaim) -> Dict:
    """What the contracts refuse, what they mark, and what needs an entailment check. Returns
    {'refusals': [...], 'marks': [...], 'needs_entailment': [...], 'issuable': bool}."""
    ref, marks, ent = [], [], []
    if c.kind not in KINDS:
        ref.append(f'kind {c.kind!r} is not one of {KINDS}')
    if c.level not in c.goal.levels:
        ref.append(f'level {c.level!r} is not a level of goal {c.goal.id} (spec: a passLevel naming no level fails)')
    elif c.kind in ('mastery', 'transfer') and c.goal.rank(c.level) < c.goal.rank(c.goal.passing):
        marks.append(f'level {c.level} is below the goal\'s passing level {c.goal.passing}: the claim does not pass the goal')
    if c.scope.attribution not in ATTRIBUTION:
        ref.append(f'attribution {c.scope.attribution!r} is not one of {ATTRIBUTION}')
    if c.scope.aggregation not in AGGREGATION:
        ref.append(f'aggregation {c.scope.aggregation!r} is not one of {AGGREGATION}')
    if c.scope.timing not in TIMING:
        ref.append(f'timing {c.scope.timing!r} is not one of {TIMING}')
    for e in c.evidence:
        if e.attempts not in ATTEMPTS:
            ref.append(f'evidence attempts {e.attempts!r} is not one of {ATTEMPTS}')
    if c.kind in ('mastery', 'transfer'):
        answers = [e for e in c.evidence if e.kind not in FORECAST_EVIDENCE]
        if c.scope.timing == 'CLAIM_PRIOR' and any(e.attempts != 'first' for e in answers):
            ref.append('CLAIM_PRIOR (prior knowledge) read from attempts after teaching: a prior claim uses first '
                       'attempts only (DX screen, D2)')
        if c.scope.timing == 'CLAIM_NOW' and answers and all(e.attempts == 'first' for e in answers):
            marks.append('CLAIM_NOW from first attempts only: a static reading of a teaching probe can be wrong about '
                         'the state now (DX screen, D4); read the post-update state')
    if c.reader in READERS and READERS[c.reader] != c.scope.condition and c.kind in ('mastery', 'transfer'):
        ref.append(f'reader {c.reader} reads an {READERS[c.reader]} claim; the scope says {c.scope.condition}')
    # the four quantities are four fields
    if not (0 < c.cut < 1 and 0 < c.tau < 1):
        ref.append('cut and tau must both be stated, in (0, 1): the probability of meeting the level and the confidence')
    if c.kind in ('mastery', 'transfer') and c.mass is None:
        ref.append('no posterior mass: confidence is a field, not implied by the level')
    if c.mass is not None and c.kind in ('mastery', 'transfer') and c.mass < c.tau:
        ref.append(f'posterior mass {c.mass} is below tau {c.tau}: not issued')
    if c.calibration.status != 'checked':
        marks.append(f'calibration {c.calibration.status}: the mass is not checked out of sample (P4) on this scope')
    else:
        cells = {f'{c.scope.pool}|{x}|{h:g}' for x in c.scope.contexts for h in c.scope.horizons_days}
        miss = sorted(cells - set(c.calibration.cells))
        if miss:
            marks.append(f'calibration checked, but not on scope cells {miss} (P4 holds per population, context, horizon)')
        if c.calibration.tail not in ('first-crossing',):
            marks.append(f'calibration tail {c.calibration.tail}: P4 is stated on the issuing tail (TailCalibration)')
    if max(c.scope.horizons_days) > HORIZON_DAYS_CHECKED:
        marks.append(f'horizon beyond {HORIZON_DAYS_CHECKED:g} days, the farthest E3 delay ever checked (claim_record V7)')
    # evidence against kind
    kinds = {e.kind for e in c.evidence}
    if c.kind in ('mastery', 'transfer', 'causal') and kinds and kinds <= set(FORECAST_EVIDENCE):
        ref.append(f'{AUC_RULE}: a {c.kind} claim rests only on {sorted(kinds)}')
    if c.kind == 'causal' and all(e.design == 'observational' for e in c.evidence):
        ref.append('a causal claim on observational evidence only: a confounded twin ties it (map R4a, R5a); '
                   'needs an assigned or randomised design')
    if c.kind == 'predictive' and kinds - set(FORECAST_EVIDENCE) - {'answers'}:
        marks.append('a predictive claim carries evidence beyond forecasts; it still licenses only the forecast')
    if c.kind in ('mastery', 'transfer'):
        for e in c.evidence:
            if e.kind in FORECAST_EVIDENCE:
                continue
            easier = _harder_or_equal(e.conditions, c.scope.conditions)
            if easier:
                ref.append(f'evidence under easier conditions than the claim: {easier} (spec: it evidences a different capability)')
            if c.scope.attribution == 'independent':
                if e.external_share is None:
                    marks.append('external-route share not established: independent success is bounded only by '
                                 '[o - e, o + e] once a share e is known (prov/)')
                elif e.external_share > 0:
                    ent.append(f'independent attribution with external share {e.external_share}: '
                               f'check the claim at the lower bound o - e (prov/ bounds)')
            if c.kind == 'mastery' and e.pool is not None and e.pool != c.scope.pool:
                ref.append(f'evidence pool {e.pool} differs from the claim pool {c.scope.pool}: that is a transfer claim')
        if c.kind == 'transfer':
            on_target = [e for e in c.evidence if e.pool == c.scope.pool and e.kind not in FORECAST_EVIDENCE]
            if not on_target and not any(a.startswith(('P5', 'P6', 'transfer:')) for a in c.assumptions):
                ref.append('a transfer claim with no evidence on the receiving scope and no named transfer premise')
    if c.scope.aggregation == 'joint-block' and not any(e.kind == 'joint-block' for e in c.evidence):
        ent.append('joint-block claim from per-cell evidence: entailment check needed (marginals give only '
                   '[1 - k(1 - p), min p]; MultipleClaims.four_claims_frechet)')
    if c.scope.transfer_distance not in ('none',) and c.kind == 'mastery':
        ref.append(f'transfer distance {c.scope.transfer_distance} on a mastery claim: that is a transfer claim')
    return {'refusals': ref, 'marks': marks, 'needs_entailment': ent, 'issuable': not ref and not ent}


def licenses(c: ScopedClaim, requirement: Dict) -> Dict:
    """P5 in its exact-match form (`readiness_requires_scope`): may this claim be read against a receiving requirement
    {goal, level, pool, weights, contexts, horizons_days, conditions, attribution}? A claim licenses only its own
    scope; a broader reading needs a named transport premise (CalibrationTransfer.precision_transfer)."""
    why = []
    if requirement.get('goal') != c.goal.id:
        why.append('different goal')
    if 'level' in requirement and c.goal.rank(c.level) < c.goal.rank(requirement['level']):
        why.append(f"claim level {c.level} is below the required {requirement['level']}")
    for k in ('pool', 'weights', 'attribution'):
        if k in requirement and requirement[k] != getattr(c.scope, k):
            why.append(f'{k}: claim {getattr(c.scope, k)!r}, required {requirement[k]!r}')
    for k in ('contexts', 'horizons_days'):
        if k in requirement and not set(requirement[k]) <= set(getattr(c.scope, k)):
            why.append(f'{k}: required {sorted(set(requirement[k]) - set(getattr(c.scope, k)))} not in the claim')
    easier = _harder_or_equal(c.scope.conditions, requirement.get('conditions', {}))
    if easier:
        why.append(f'the claim was made under easier conditions: {easier}')
    return {'licensed': not why, 'why_not': why}


def from_reader(learner: str, goal: Goal, level: str, decision: Dict, scope: Scope, reader: str = 'lapse-rlc',
                **kw) -> ScopedClaim:
    """Build a claim from a claim_reader decision dict ({'mass', 'issue', 'unresolved', ...}); the reader's own fields
    are copied, never recomputed."""
    if decision.get('unresolved'):
        raise ValueError('the reader returned unresolved (within REVIEW_BAND): send it to review, not to a claim')
    return ScopedClaim(learner=learner, kind='mastery', goal=goal, level=level, scope=scope,
                       mass=float(decision['mass']), reader=reader, **kw)


def self_test(verbose=True) -> Dict:
    g = Goal('locate-the-transaction', ('notEvident', 'approaching', 'competent'), 'approaching',
             {'support': 'none', 'resources': ['notes'], 'collaboration': 'individual'})
    sc = Scope(pool='k-pool', conditions=g.target_conditions)
    ans = Evidence('answers', pool='k-pool', conditions=g.target_conditions, external_share=0.0)
    cal = Calibration('checked', record='study path', cells=('k-pool|familiar|0',), tail='first-crossing', tolerance=.05)
    cases = {}
    good = ScopedClaim('L1', 'mastery', g, 'competent', sc, mass=.97, calibration=cal, evidence=(ans,))
    cases['good'] = (validate(good), True)
    cases['auc'] = (validate(ScopedClaim('L1', 'transfer', g, 'competent', Scope(pool='u-pool', transfer_distance='near',
                    conditions=g.target_conditions), mass=.97, evidence=(Evidence('next-item-auc'),))), False)
    cases['easier'] = (validate(ScopedClaim('L1', 'mastery', g, 'competent', sc, mass=.97, calibration=cal,
                       evidence=(Evidence('answers', pool='k-pool', conditions={'support': 'hints'}, external_share=0.0),))), False)
    cases['low_mass'] = (validate(ScopedClaim('L1', 'mastery', g, 'competent', sc, mass=.90, evidence=(ans,))), False)
    cases['joint'] = (validate(ScopedClaim('L1', 'mastery', g, 'competent',
                      Scope(pool='k-pool', contexts=('familiar', 'novel'), aggregation='joint-block',
                            conditions=g.target_conditions), mass=.97, evidence=(ans,))), False)
    cases['assisted_route'] = (validate(ScopedClaim('L1', 'mastery', g, 'competent', sc, mass=.97, calibration=cal,
                               evidence=(Evidence('answers', pool='k-pool', conditions=g.target_conditions,
                                                  external_share=.1),))), False)
    first = Evidence('answers', pool='k-pool', conditions=g.target_conditions, external_share=0.0, attempts='first')
    prior = Scope(pool='k-pool', conditions=g.target_conditions, timing='CLAIM_PRIOR')
    cases['prior_first'] = (validate(ScopedClaim('L1', 'mastery', g, 'competent', prior, mass=.97, calibration=cal,
                            evidence=(first,))), True)
    cases['prior_all'] = (validate(ScopedClaim('L1', 'mastery', g, 'competent', prior, mass=.97, calibration=cal,
                          evidence=(ans,))), False)
    now_first = validate(ScopedClaim('L1', 'mastery', g, 'competent', sc, mass=.97, calibration=cal, evidence=(first,)))
    cases['now_first'] = (now_first, True)
    lic = licenses(good, {'goal': g.id, 'level': 'approaching', 'pool': 'k-pool', 'contexts': ['familiar'],
                          'conditions': {'support': 'none'}})
    nolic = licenses(good, {'goal': g.id, 'pool': 'k-pool', 'contexts': ['novel']})
    fails = [k for k, (v, exp) in cases.items() if v['issuable'] != exp]
    if not any('CLAIM_NOW from first attempts' in m for m in now_first['marks']):
        fails.append('now_first_mark')
    if not lic['licensed'] or nolic['licensed']:
        fails.append('licenses')
    if verbose:
        for k, (v, _) in cases.items():
            print(f"{k:15s} issuable={v['issuable']} refusals={v['refusals'][:1]} entail={v['needs_entailment'][:1]}")
        print('licenses:', lic['licensed'], nolic)
        print('SELF-TEST', 'PASS' if not fails else 'FAIL', fails)
    return {'cases': {k: v for k, (v, _) in cases.items()}, 'licenses': [lic, nolic], 'pass': not fails, 'fails': fails}


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        import os
        r = self_test()
        out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'claim', 'scoped_claim_selftest.json')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w') as f:
            json.dump(r, f, indent=1, sort_keys=True, default=str)
        sys.exit(0 if r['pass'] else 1)
    print(__doc__)
