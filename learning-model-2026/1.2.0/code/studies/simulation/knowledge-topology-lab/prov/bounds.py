"""KTL-PROV: the route of a correct answer. Sharp bounds on independent success under an external route of unknown
dependence; success with a scaffold but not without (an operational zone of proximal development) and the design that
identifies what can be identified about it; the join with guessing-gaming.

Reads no corpus. Inputs are exact rationals, plus aggregates already committed by guessing-gaming
(studies/measurement/guessing-gaming/out/irt-eedi.json, irt-xes.json: 4PL base rates and guess shares of correct
answers; spent corpora, fitted there), copied at run time.

DEFINITIONS
  Route of an attempt: independent (I), or external (X): a supplied, copied or tool-generated answer, a guess, help that
  gives the answer, a group's answer. Y is the scored outcome, Y_I the learner's independent potential outcome on the
  same task at the same time. On route I, Y = Y_I. On route X, Y_I is not observed. o = P(Y = 1), e = P(route X).
  Accessibility support is not solution assistance, and AI collaboration can be a legitimate target competence: what
  counts as X is set by the claim's attribution (scoped_claim.Scope.attribution), not by this file. No inference of
  misconduct is made from any model residual.
  Operational ZPD (for one task, a defined scaffold s, a population): a learner is in the zone for that task when they
  succeed with the scaffold (S_a = 1) and not unaided (S_u = 0), both potential outcomes at the same time. It is a
  property of (learner, task, scaffold), distinct from static difficulty, and says nothing by itself about whether the
  scaffold causes later independent success: that is a separate causal question with its own design.

RESULTS (each labelled)
  B1 sharp bounds, unknown dependence: P(Y_I = 1) in [max(0, o - e), min(1, o + e)] with e known; [max(0, o - ebar),
     min(1, o + ebar)] with only e <= ebar. Exact LP over every law on (route, Y, Y_I) (SOLVER-PROVED-BOUNDED), endpoint
     witnesses verified in Fractions (EXACT-FINITE); the bound and attainment are LEAN-PROVED in LearnerSim
     (RouteProvenance.indep_bounds, indep_lower_attained, indep_upper_attained, example_nine_tenths).
  B2 the route is logged per attempt (help codes): P(Y = 1, route I) is observed and the width is e, not 2e.
  B3 a route whose answers are scored correct (a lucky guess): [o - e, o]; a guessing asymptote's reading ("a learner
     who guessed could not have done it") is the lower end (RouteProvenance.correct_route_bounds, correct_route_cannot_do).
  B4 route independent of Y_I: P(Y_I = 1) = P(Y = 1 | route I) (RouteProvenance.indep_of_route); the pilot's
     [.875, 1] at o = .9, e <= .2 comes from it. A stronger interval, warranted only by that assumption.
  Z1 ZPD share from the two marginals: [max(0, s - u), min(s, 1 - u)]; exactly s - u under a monotone scaffold
     (RouteProvenance.zpd_bounds, zpd_monotone, example_zpd).
  Z2 the identifying design (exact potential-outcome LP over types): randomise the scaffold offer R; probe unaided
     immediately only in the R = 0 arm and success with the scaffold in the R = 1 arm; probe unaided again after a delay
     D in both arms. Then (i) s and u are identified (randomisation), so the ZPD share is bounded as in Z1 and point
     identified only by monotonicity; (ii) the effect of the offer on delayed unaided success, E[Y_D | R=1] -
     E[Y_D | R=0], is identified (ITT); (iii) whether the scaffold's effect falls on the ZPD learners is NOT identified
     from the arms' marginals: the LP gives its range. A within-learner design (both conditions on parallel tasks)
     would add the joint, at the cost of carry-over.
  G  the join with guessing-gaming: B3 at each corpus's 4PL base rate and guess share. Those inputs are model-based
     estimates (4PL asymptotes; EMPIRICAL on spent data, with their own floor), so the interval is exact given them.

    python3 prov/bounds.py           # writes out/prov/bounds.json (seconds)
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(LAB, '..', '..', '..'))
sys.path.insert(0, os.path.join(LAB, 'claim'))
import entail as EN                         # noqa: E402

OUT = os.path.join(LAB, 'out', 'prov', 'bounds.json')
GG = os.path.join(REPO, 'studies', 'measurement', 'guessing-gaming', 'out')


def closed(o, e):
    return max(Fr(0), o - e), min(Fr(1), o + e)


def route_model(o, e, *, route_logged_correct=None, correct_route=False, indep_route=False, e_le=False):
    """Cells: X (external route), Y (scored), YI (independent potential outcome). On route I, Y = YI."""
    m = EN.Model(['X', 'Y', 'YI'])
    m.assume_support('Y = YI on the independent route', lambda w: w['X'] == 1 or w['Y'] == w['YI'])
    m.observe('P(Y=1) = o', lambda w: w['Y'] == 1, o)
    if e_le:
        m.assume_ineq('P(X) <= ebar', lambda w: -w['X'], -e)
    else:
        m.observe('P(X) = e', lambda w: w['X'] == 1, e)
    if route_logged_correct is not None:
        m.observe('P(Y=1, route I) logged', lambda w: w['X'] == 0 and w['Y'] == 1, route_logged_correct)
    if correct_route:
        m.assume_support('external answers are scored correct', lambda w: w['X'] == 0 or w['Y'] == 1)
    if indep_route:
        # P(YI=1, X=1) = P(YI=1) P(X=1): linear in the law once P(X) = e is fixed
        m.assume_ineq('YI independent of route (>=)', lambda w: (w['YI'] * w['X']) - e * w['YI'], 0)
        m.assume_ineq('YI independent of route (<=)', lambda w: -(w['YI'] * w['X']) + e * w['YI'], 0)
    return m


def yi(w):
    return w['YI'] == 1


def b1(o, e, **kw):
    r = EN.check(route_model(o, e, **kw), yi, Fr(0), 'P(YI=1)')   # theta 0: always entailed; we want the interval
    lo, hi = (Fr(x) for x in r['interval'])
    # endpoint witnesses: check the claims P(YI) >= lo (entailed) and P(YI) >= lo + 1/1000 (refuted at lo)
    w_lo = EN.check(route_model(o, e, **kw), yi, lo + Fr(1, 1000), 'P(YI=1) above the lower end')
    w_hi = EN.check(route_model(o, e, **kw), lambda w: w['YI'] == 0, 1 - hi + Fr(1, 1000), 'P(YI=0) above 1 - upper end')
    return {'o': str(o), 'e': str(e), 'interval': [str(lo), str(hi)], 'interval_float': [float(lo), float(hi)],
            'solvers_agree': r['solvers_agree'],
            'lower_end_attained_by': w_lo.get('witness'), 'upper_end_attained_by': w_hi.get('witness'),
            'lower_verdict': w_lo['verdict'], 'upper_verdict': w_hi['verdict']}


def zpd_model(s, u, monotone=False):
    m = EN.Model(['Sa', 'Su'])
    m.observe('P(Sa=1) = s', lambda w: w['Sa'] == 1, s)
    m.observe('P(Su=1) = u', lambda w: w['Su'] == 1, u)
    if monotone:
        m.assume_support('monotone scaffold: Su <= Sa', lambda w: w['Su'] <= w['Sa'])
    return m


def design_model(s, u, d1, d0):
    """Types (Sa, Su, YD1, YD0): success with the scaffold now, unaided now, delayed unaided success if offered (YD1) or
    not (YD0). The randomised design observes P(Sa) in arm 1, P(Su) in arm 0, P(YD1) in arm 1, P(YD0) in arm 0, each
    marginal only (one arm per learner)."""
    m = EN.Model(['Sa', 'Su', 'YD1', 'YD0'])
    m.observe('arm 1: P(Sa=1)', lambda w: w['Sa'] == 1, s)
    m.observe('arm 0: P(Su=1)', lambda w: w['Su'] == 1, u)
    m.observe('arm 1: P(YD=1)', lambda w: w['YD1'] == 1, d1)
    m.observe('arm 0: P(YD=1)', lambda w: w['YD0'] == 1, d0)
    return m


def main():
    out = {'what': 'KTL-PROV: route of a correct answer; ZPD; join with guessing-gaming', 'reads_no_corpus': True}
    o = Fr(9, 10)
    pilot = {}
    for e in (Fr(0), Fr(1, 20), Fr(1, 10), Fr(1, 5), Fr(2, 5), Fr(1)):
        r = b1(o, e)
        assert [Fr(x) for x in r['interval']] == list(closed(o, e)), (e, r['interval'])
        pilot[str(e)] = r
    out['B1_unknown_dependence_e_known'] = pilot
    out['B1_e_at_most'] = {str(e): b1(o, e, e_le=True)['interval'] for e in (Fr(1, 20), Fr(1, 10), Fr(1, 5), Fr(2, 5))}
    # the scope follow-on pilot's numbers (results.json support_attribution) reproduced
    ref = json.load(open(os.path.join(REPO, 'docs', 'notes', 'knowledge-topology-lab-scope-followon', 'results.json')))
    sa = ref['support_attribution']
    pil = {str(x['external_fraction_upper']): x['unaided_bounds'] for x in sa['no_independence_bounds']}
    agree = all(abs(float(Fr(out['B1_unknown_dependence_e_known'][str(Fr(k).limit_denominator(100))]['interval'][i]))
                    - v[i]) < 1e-12 for k, v in pil.items() for i in (0, 1))
    out['B1_matches_scope_followon_pilot'] = agree
    # B2: route logged. Same o, e; P(Y=1, route I) observed = o - (external correct share)
    out['B2_route_logged'] = {'o': '9/10', 'e': '1/10', 'cases': {
        lab: b1(o, Fr(1, 10), route_logged_correct=v)['interval']
        for lab, v in (('external all correct', Fr(4, 5)), ('external half correct', Fr(17, 20)),
                       ('external all wrong', Fr(9, 10)))}}
    # B3: correct route (guess)
    out['B3_correct_route'] = {str(e): b1(o, e, correct_route=True)['interval'] for e in (Fr(1, 20), Fr(1, 10))}
    # B4: route independent of YI (pilot: e <= .2 gives [.875, 1]); exact at e = 1/5 and the union over e <= 1/5
    b4 = b1(o, Fr(1, 5), indep_route=True)
    out['B4_route_independent'] = {'e=1/5': b4['interval'],
                                   'union_e_le_1/5': [str(min((o - e) / (1 - e) for e in [Fr(k, 100) for k in range(21)])),
                                                      '1'],
                                   'pilot': sa['external_route_independent_example']}
    # Z1
    s, u = Fr(9, 10), Fr(3, 5)
    z = EN.check(zpd_model(s, u), lambda w: w['Sa'] == 1 and w['Su'] == 0, Fr(0), 'zpd share')
    zm = EN.check(zpd_model(s, u, monotone=True), lambda w: w['Sa'] == 1 and w['Su'] == 0, Fr(0), 'zpd share, monotone')
    out['Z1_zpd'] = {'s': '9/10', 'u': '3/5', 'interval': z['interval'], 'monotone': zm['interval'],
                     'pilot': sa['logical_ZPD_support_only']}
    # Z2: the design. Illustrative arm rates: delayed unaided .70 if offered, .62 if not.
    d1, d0 = Fr(7, 10), Fr(31, 50)
    dm = design_model(s, u, d1, d0)
    itt = EN.check(dm, lambda w: Fr(w['YD1'] - w['YD0']), Fr(0), 'ITT of the offer on delayed unaided success')
    # does the effect fall on the ZPD learners? P(ZPD and YD1 > YD0) over every compatible law
    on_zpd = EN.check(dm, lambda w: w['Sa'] == 1 and w['Su'] == 0 and w['YD1'] > w['YD0'], Fr(0), 'gain on ZPD learners')
    gain = EN.check(dm, lambda w: w['YD1'] > w['YD0'], Fr(0), 'share gaining from the offer')
    out['Z2_design'] = {
        'arms': {'R=1': {'P(Sa)': '9/10', 'P(YD)': '7/10'}, 'R=0': {'P(Su)': '3/5', 'P(YD)': '31/50'}},
        'ITT_delayed_unaided': itt['interval'], 'ITT_point_identified': itt['interval'][0] == itt['interval'][1],
        'zpd_share': z['interval'],
        'P(ZPD and offer helps the delayed probe)': on_zpd['interval'],
        'P(offer helps the delayed probe)': gain['interval'],
        'reading': 'the ITT is identified (a point); whether it falls on the ZPD learners is not: the joint of '
                   'arm-specific potential outcomes is unobserved (one arm per learner)',
        'label': 'SOLVER-PROVED-BOUNDED (exact LP over the 16 potential-outcome types); ITT identity by randomisation'}
    # G: guessing-gaming join
    g = {}
    for corpus, fn in (('Eedi', 'irt-eedi.json'), ('XES3G5M', 'irt-xes.json')):
        d = json.load(open(os.path.join(GG, fn)))
        base = Fr(d['base_rate']).limit_denominator(10 ** 6)
        share = d['models']['4PL']['shares']['guess_share_of_correct']
        rows = {}
        for lab in ('est', 'lo', 'hi'):
            e = base * Fr(share[lab]).limit_denominator(10 ** 6)
            r = b1(base, e, correct_route=True)
            rows[lab] = {'e': float(e), 'interval': r['interval_float']}
        g[corpus] = {'base_rate': d['base_rate'], 'guess_share_of_correct': share, 'bounds_on_independent_success': rows,
                     '4PL_reading': 'the lower end (a guesser could not have done it); unknown dependence allows up to o',
                     'label': 'exact bounds (SOLVER-PROVED-BOUNDED) on EMPIRICAL model-based inputs (4PL, spent corpora)'}
    out['G_guessing_gaming'] = g
    out['labels'] = {'B1-B4, Z1, Z2': 'SOLVER-PROVED-BOUNDED (exact LP, Z3 and HiGHS agree), witnesses EXACT-FINITE',
                     'Lean': 'B1, B3, B4, Z1: LEAN-PROVED in LearnerSim formal/supports RouteProvenance.lean (PR to dev)',
                     'G': 'exact given EMPIRICAL inputs'}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps({k: out[k] for k in ('B1_e_at_most', 'B1_matches_scope_followon_pilot', 'B2_route_logged',
                                          'B3_correct_route', 'B4_route_independent', 'Z1_zpd')}, indent=1))
    print(json.dumps({k: v for k, v in out['Z2_design'].items() if k != 'reading'}, indent=1))
    print(json.dumps({c: v['bounds_on_independent_success'] for c, v in g.items()}, indent=1))
    return out


if __name__ == '__main__':
    main()
