"""KTL-CLAIM tried on E3's outputs for one transfer battery family: family (1), neighbouring tasks, on XES3G5M.

READS NO CORPUS. It reads only aggregates already committed by the transfer battery's registered readings (XES3G5M is
spent, R0534; TRAIN learners only, TEST never parsed there):
  studies/measurement/transfer-battery/out/result.json        12f' part ii: COVAR / LLM / MODULE beyond g
  studies/measurement/transfer-battery/out/k16/result.json    12f'(K16): E3/K16 with and without the LLM prior
  studies/measurement/transfer-battery/out/k16b/result.json   12f'(K16b): COVAR beyond g and E3/K16's forecast
Every number below is copied from those files at run time, never retyped.

WHAT IS CHECKED. Five claims a reader might draw from those readings, each typed as a ScopedClaim and run through
scoped_claim.validate (what the contracts refuse) and, where it is a question of entailment, entail.check
("observations AND assumptions AND NOT claim": UNSAT = entailed on the assumptions, SAT = a counterexample world).
  T1 predictive   COVAR hop-1 neighbours improve g + E3/K16's forecast of the first attempt on a never-met unit.
  T2 causal       practising (succeeding on) a hop-1 neighbour raises success on the never-met unit.
  T3 mastery      a learner whose forecast for the never-met unit is high has mastered it (domain score >= .80 with
                  posterior mass >= .95, unaided), read from the first-attempt forecast.
  T4 joint        the learner succeeds on the unit in familiar and novel contexts at two delays together (lab 01's
                  four-cell claim), read from per-cell rates.
  T5 the unanswerable row: COVAR beyond E3/K16 alone (12f'(K16), UNANSWERABLE: FLOOR).

T2'S WITNESS. A forecast gain is a functional of the observational law of (neighbour outcome N, cold-unit outcome Y);
the battery's gain is a cross-fitted logistic excess beyond g, which this check abstracts as the mutual information of
a binary N and Y with that gain (the Bayes-optimal population gain of adding N; the README says co-variation,
transfer and allocation give the same gain). For P(N = 1) = 1/2 and a grid of cold-unit base rates (the aggregates
carry none, so the verdict must not depend on it), the observational joint with I(N; Y) = the observed excess is
solved, rounded to a rational, and the causal claim ATE = P(Y1) - P(Y0) >= 1/1000 is checked over every law of the
potential-outcome types (N, Y0, Y1) with that observational law (Manski: no assumption on selection). The general
statement (every observational law has a no-effect twin) is LEAN-PROVED in LearnerSim (ObservationTies.twin_logged_eq,
snapshot_twin; map rows R4a, R5a); this run gives the witness at the battery's own magnitude.

Labels: T1 EMPIRICAL (the registered development reading, quoted); T2-T4 verdicts SOLVER-PROVED-BOUNDED, witnesses
EXACT-FINITE; T3 and T5 refusals are the contract's (no solver needed).

    python3 claim/e3_transfer.py          # writes out/claim/e3_transfer_check.json (seconds)
"""
from __future__ import annotations

import json
import math
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(LAB, '..', '..', '..'))
sys.path.insert(0, HERE)
import entail as EN                       # noqa: E402
import scoped_claim as SC                 # noqa: E402

TB = os.path.join(REPO, 'studies', 'measurement', 'transfer-battery', 'out')
OUT = os.path.join(LAB, 'out', 'claim', 'e3_transfer_check.json')
BASE_RATES = [Fr(3, 5), Fr(7, 10), Fr(4, 5), Fr(9, 10)]
DELTA = Fr(1, 1000)                       # the smallest effect T2 would assert


def load(rel):
    with open(os.path.join(TB, rel)) as f:
        return json.load(f)


def mi_binary(a: float, d: float) -> float:
    """I(N; Y) in nats for P(N=1) = 1/2, P(Y=1 | N=1) = a + d, P(Y=1 | N=0) = a - d."""
    def h(p):
        return 0.0 if p <= 0 or p >= 1 else -(p * math.log(p) + (1 - p) * math.log(1 - p))
    return h(a) - 0.5 * (h(a + d) + h(a - d))


def solve_d(a: float, gain: float) -> float:
    lo, hi = 0.0, min(a, 1 - a)
    for _ in range(200):
        mid = (lo + hi) / 2
        if mi_binary(a, mid) < gain:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def t2_model(a: Fr, d: Fr) -> EN.Model:
    """Potential-outcome types (N, Y0, Y1); observed Y = Y_N; observational law P(N, Y) fixed."""
    m = EN.Model(['N', 'Y0', 'Y1'])
    obs = {(1, 1): (a + d) / 2, (1, 0): (1 - a - d) / 2, (0, 1): (a - d) / 2, (0, 0): (1 - a + d) / 2}
    for (n, y), p in obs.items():
        m.observe(f'P(N={n},Y={y})', lambda w, n=n, y=y: w['N'] == n and (w['Y1'] if n else w['Y0']) == y, p)
    return m


def ate(w):
    return Fr(w['Y1'] - w['Y0'])


def main():
    base = load('result.json')
    k16 = load('k16/result.json')
    k16b = load('k16b/result.json')
    src = {'COVAR-NEAR': base['COVAR-NEAR'], 'COVAR-OVER-GK16': k16b['COVAR-OVER-GK16'],
           'LLM-PRIOR': k16['LLM-PRIOR'], 'COVAR-OVER-K16 verdict': k16['verdicts']['COVAR-OVER-K16'],
           'n_targets': base['n_targets'], 'n_learners': base['n_learners'],
           'development_reading': base['development_reading']}
    goal = SC.Goal('cold-unit-u', ('notEvident', 'approaching', 'competent'), None,
                   {'support': 'none', 'collaboration': 'individual'})
    fc = SC.Evidence('forecast-gain', pool=None, design='observational')
    res = {'what': "KTL-CLAIM on E3's outputs, transfer battery family (1) (XES3G5M TRAIN aggregates already committed)",
           'reads_no_corpus': True, 'sources': {k: v for k, v in src.items()}, 'claims': {}}

    # T1 predictive: the registered verdict on its own scope
    t1 = SC.ScopedClaim('population', 'predictive', goal, 'competent',
                        SC.Scope(pool='cold-unit first attempts', transfer_distance='near', condition='unannounced'),
                        evidence=(fc,), assumptions=('development reading: XES3G5M spent; TRAIN only',))
    v1 = SC.validate(t1)
    ex = k16b['COVAR-OVER-GK16']
    res['claims']['T1'] = {
        'claim': 'COVAR hop-1 neighbours improve g + E3/K16\'s forecast of the first attempt on a never-met unit',
        'kind': 'predictive', 'validate': v1,
        'verdict': ('SUPPORTED AS A PREDICTIVE CLAIM (registered verdict): ' + k16b['verdicts']['COVAR-OVER-GK16']
                    if ex['ci'][0] > 0 and k16b['calls']['COVAR-OVER-GK16'] else 'NOT SUPPORTED'),
        'licenses': 'the forecast only; ' + SC.AUC_RULE, 'label': 'EMPIRICAL (registered development reading, quoted)'}

    # T2 causal transfer
    t2c = SC.ScopedClaim('population', 'causal', goal, 'competent',
                         SC.Scope(pool='cold unit u', transfer_distance='near'), evidence=(fc,))
    grid = []
    for gname in ('COVAR-NEAR', 'COVAR-OVER-GK16'):
        g = src[gname]['excess']
        for a in BASE_RATES:
            d = Fr(solve_d(float(a), g)).limit_denominator(10 ** 7)
            m = t2_model(a, d)
            r = EN.check(m, ate, DELTA, f'ATE >= 1/1000 given the observational law ({gname} gain, base rate {a})')
            grid.append({'gain_source': gname, 'gain_nats': g, 'base_rate': str(a), 'd': str(d),
                         'gain_of_rational_law': mi_binary(float(a), float(d)),
                         'naive_difference': str(2 * d), 'ate_interval': r['interval'],
                         'verdict': r['verdict'], 'witness': r.get('witness'), 'solvers_agree': r['solvers_agree']})
    res['claims']['T2'] = {
        'claim': 'succeeding on a hop-1 neighbour raises success on the never-met unit (ATE >= 1/1000)',
        'kind': 'causal', 'validate': SC.validate(t2c), 'grid': grid,
        'verdict': ('NOT ENTAILED: A COUNTEREXAMPLE WORLD FOR EVERY BASE RATE AND BOTH GAINS'
                    if all(x['verdict'].startswith('NOT ENTAILED') for x in grid) else 'SEE GRID'),
        'general': 'LEAN-PROVED in LearnerSim: every observational law has a no-effect twin (ObservationTies.twin_logged_eq, '
                   'snapshot_twin); map rows R4a, R5a',
        'separating_design': 'assigned or randomised neighbour practice with a cold-unit probe (map R4c, R5c; backlog '
                             '"randomised earlier-day practice")',
        'label': {'verdict': 'SOLVER-PROVED-BOUNDED (exact LP over potential-outcome types, per grid point)',
                  'witness': 'EXACT-FINITE'}}

    # T3 mastery on the cold unit, from the forecast
    t3 = SC.ScopedClaim('learner', 'transfer', goal, 'competent',
                        SC.Scope(pool='cold unit u', transfer_distance='near', conditions={'support': 'none'}),
                        mass=.97, evidence=(fc,))
    # entailment: even granting a first-attempt success probability of 99/100 on one task of u's pool, and every
    # task's marginal at 19/20, the four-task pool claim "all four succeed" >= 19/20 is not entailed
    m1 = EN.Model(['u1', 'u2', 'u3', 'u4']).observe('first attempt (forecast) 99/100', lambda w: w['u1'] == 1, Fr(99, 100))
    r1 = EN.check(m1, lambda w: all(w.values()), Fr(19, 20), 'pool of four tasks all succeed >= .95, from one forecast')
    m2 = EN.Model(['u1', 'u2', 'u3', 'u4'])
    for c in m2.cells:
        m2.observe(f'P({c}) = 19/20', lambda w, c=c: w[c] == 1, Fr(19, 20))
    r2 = EN.check(m2, lambda w: all(w.values()), Fr(19, 20), 'all four succeed >= .95, from four marginals at .95')
    res['claims']['T3'] = {
        'claim': 'a learner with a high forecast for the never-met unit has mastered it (D >= .80, mass >= .95, unaided)',
        'kind': 'transfer', 'validate': SC.validate(t3),
        'entailment': {'one_forecast': r1, 'all_marginals': r2},
        'verdict': 'REFUSED BY THE CONTRACT (' + SC.AUC_RULE + '); NOT ENTAILED EVEN GRANTING THE FORECAST',
        'label': {'refusal': 'contract', 'entailment': 'SOLVER-PROVED-BOUNDED; witness EXACT-FINITE'}}

    # T4 the joint claim over contexts and delays (mastery series lab 01, the fixture of entail.py)
    j = {k: EN.check(EN.mastery01_model(k), EN.joint_event, Fr(13, 20), f'joint four-cell >= .65 from {k}')
         for k in ('marginals', 'all_pairs', 'full_joint')}
    res['claims']['T4'] = {
        'claim': 'succeeds on u in familiar and novel contexts at two delays together, P >= .65 (lab 01 numbers)',
        'kind': 'mastery (joint-block)',
        'validate': SC.validate(SC.ScopedClaim('learner', 'mastery', goal, 'competent',
                                               SC.Scope(pool='u', contexts=('familiar', 'novel'),
                                                        horizons_days=(1.0, 7.0), aggregation='joint-block'),
                                               mass=.97, evidence=(SC.Evidence('answers', pool='u', external_share=0.0),))),
        'entailment': {k: {x: v[x] for x in ('interval', 'verdict', 'witness') if x in v} for k, v in j.items()},
        'verdict': 'NOT ENTAILED FROM MARGINALS ([3/5, 9/10]) OR ALL PAIRS ([63/100, 33/50]); ENTAILED FROM THE FULL JOINT',
        'lean': 'MultipleClaims.four_claims_frechet (LearnerSim): [3/5, 9/10] from four marginals at 9/10, both ends attained',
        'note': 'the battery carries no such cells: this is what a transfer-battery claim across contexts would need'}

    # T5 the unanswerable row
    t5 = SC.ScopedClaim('population', 'predictive', goal, 'competent', SC.Scope(pool='cold-unit first attempts'),
                        evidence=(fc,))
    res['claims']['T5'] = {
        'claim': 'COVAR adds beyond E3/K16 alone (12f\'(K16))', 'kind': 'predictive', 'validate': SC.validate(t5),
        'verdict': f"REFUSED: THE REGISTERED VERDICT IS {src['COVAR-OVER-K16 verdict']}; a claim cannot rest on a "
                   f"reading its own floor did not pass (12f'(K16b) is the passing instrument: T1)",
        'label': 'contract'}
    res['summary'] = {
        'licensed': ['T1 (predictive, as registered)'],
        'refused_or_not_entailed': ['T2 causal transfer (counterexample world at every base rate)',
                                    'T3 mastery or transfer from a forecast (refused; not entailed even granting it)',
                                    'T4 joint claim from marginals or pairs', 'T5 unanswerable reading'],
        'rule': SC.AUC_RULE}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
    for k, v in res['claims'].items():
        print(k, v['verdict'][:150])
    return res


if __name__ == '__main__':
    main()
