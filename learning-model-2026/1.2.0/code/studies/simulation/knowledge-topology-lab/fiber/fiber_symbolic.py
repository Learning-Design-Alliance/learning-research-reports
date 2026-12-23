"""KTL fiber lab, SYMBOLIC part: for which parameters is an averaged grain of LS-fiber strongly lumpable?

Reads no corpus. The models are fiber/ls_models.py's, built with SymPy symbols in place of the rationals: practice
rate a, coupling c_in (inside a skill) and c_out (across skills), forgetting rate f. For a grain phi and an action menu
the strong-lumpability conditions are the identities P_a(x, B) = P_a(y, B) for x, y in one fiber; each is reduced to
the numerator of its difference and the system is solved over a in (0, 1], c >= 0, f in [0, 1].

S1  skill average, single-KC practice of a random KC of the skill (LearnerSim's gain a (1 - theta/L), L = K + M theta):
    lumpable iff c_in = 0. The gain is linear in the level with no coupling, so the chance that the skill's total
    rises is a (1 - S / (n (m-1))): a function of the total S. Coupling makes each KC's limit depend on the others'
    levels one by one, and the total no longer carries it.
S2  skill average, combination practice (both KCs trained together): lumpable iff a = 0, for every coupling: joint
    training of (1, 1) can raise the total by 2, of (2, 0) never.
S3  skill orbit (min and mean) with forgetting and no peak in the grain: lumpable iff f = 0: the floor
    max(theta0, FLOOR_FRAC peak) makes the peak part of the state.
S4  module average, single practice of a random KC of the module: lumpable iff c_in = c_out = 0.
S5  module average, two skills, single practice: with uniform coupling c_in = c_out = c, lumpable iff c = 0 (a
    symmetric coupling does not rescue the average; only the orbit of the symmetry is lumpable).

LABEL SYMBOLIC (SymPy, exact rational functions; the discretisation m = 3 levels and the menus are ls_models.py's).
Run from the lab folder: python3 fiber/fiber_symbolic.py   (seconds). Output: fiber/out/fiber_symbolic.json
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ls_models import Module  # noqa: E402

a, ci, co, f = sp.symbols('a c_in c_out f', nonnegative=True)
PARAMS = (a, ci, co, f)


def conditions(mod: Module, menu: str, phi):
    states = mod.states()
    K = mod.menus()[menu]
    groups = defaultdict(list)
    for s in states:
        groups[phi(s)].append(s)
    eqs = set()
    for act, ker in K.items():
        rows = {s: ker(s) for s in states}
        for block in groups.values():
            laws = []
            for s in block:
                m = defaultdict(lambda: sp.Integer(0))
                for t, p in rows[s].items():
                    m[phi(t)] += sp.sympify(p)
                laws.append(m)
            ref = laws[0]
            for other in laws[1:]:
                for B in set(ref) | set(other):
                    d = sp.factor(sp.together(ref[B] - other[B]))
                    if d != 0:
                        eqs.add(sp.numer(d))
    return eqs


def solve(eqs, unknowns):
    if not eqs:
        return 'identically lumpable (no condition)'
    sols = sp.solve(list(eqs), list(unknowns), dict=True)
    return [{str(k): str(v) for k, v in s.items()} for s in sols]


def main():
    sk = lambda s, sks: tuple(sum(s[0][k] for k in ks) for ks in sks)
    out = {'label': 'SYMBOLIC (SymPy %s)' % sp.__version__, 'cases': {}}

    m1 = Module([[0, 1]], a=a, c_in=ci, c_out=co, name='pair')
    e = conditions(m1, 'ANON_SKILL_SINGLE', lambda s: sk(s, m1.skills))
    out['cases']['S1_skill_mean_single_practice'] = {
        'conditions': sorted(map(str, e)), 'solutions_in_(a,c_in)': solve(e, (a, ci)),
        'reading': 'lumpable iff c_in = 0 (a > 0): growth coupling breaks the skill average'}

    m2 = Module([[0, 1]], a=a, c_in=ci, c_out=co, composability='count', name='pair')
    e = conditions(m2, 'ANON_SKILL', lambda s: (sk(s, m2.skills), s[2]))
    out['cases']['S2_skill_mean_plus_schema_with_combination'] = {
        'conditions': sorted(map(str, e)), 'solutions_in_(a,c_in)': solve(e, (a, ci)),
        'reading': 'lumpable only at a = 0: combination practice breaks average plus schema at every coupling'}

    m3 = Module([[0, 1]], a=a, c_in=0, c_out=0, forgetting=True, f=f, name='pair-forget')
    phi3 = lambda s: tuple((min(s[0][k] for k in ks), sum(s[0][k] for k in ks)) for ks in m3.skills)
    e = conditions(m3, 'ANON_SKILL_SINGLE', phi3)
    out['cases']['S3_skill_orbit_without_peak_under_forgetting'] = {
        'conditions': sorted(map(str, e)), 'solutions_in_(a,f)': solve(e, (a, f)),
        'reading': 'lumpable iff f = 0 (a > 0): the decay floor needs the peak in the grain'}

    m4 = Module([[0, 1], [2, 3]], a=a, c_in=ci, c_out=co, name='module')
    e = conditions(m4, 'ANON_MODULE_SINGLE', lambda s: sum(s[0]))
    out['cases']['S4_module_mean_single_practice'] = {
        'n_conditions': len(e), 'solutions_in_(a,c_in,c_out)': solve(e, (a, ci, co)),
        'reading': 'lumpable iff c_in = c_out = 0 (a > 0)'}

    c = sp.symbols('c', nonnegative=True)
    m5 = Module([[0, 1], [2, 3]], a=a, c_in=c, c_out=c, name='module-uniform')
    e = conditions(m5, 'ANON_MODULE_SINGLE', lambda s: sum(s[0]))
    out['cases']['S5_module_mean_uniform_coupling'] = {
        'n_conditions': len(e), 'solutions_in_(a,c)': solve(e, (a, c)),
        'reading': 'uniform coupling does not rescue the module average: lumpable iff c = 0'}

    # the general identity behind S1 and S4, checked for n = 2..8 KCs with symbolic levels and cap T
    T = sp.symbols('T', positive=True)
    resid = {}
    for n in range(2, 9):
        ls = sp.symbols(f'l1:{n + 1}', nonnegative=True)
        lhs = sum(a * (1 - x / T) for x in ls) / n
        resid[n] = str(sp.simplify(lhs - a * (1 - sum(ls) / (n * T))))
    out['general_identity'] = {
        'statement': 'with no coupling the chance that a random one of n KCs rises is a (1 - S/(n T)), a function of '
                     'the total S alone (a KC at its cap T gains 0, as the formula gives)',
        'residual_by_n': resid}
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'fiber_symbolic.json'), 'w') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    for kk, v in out['cases'].items():
        print(kk, {x: y for x, y in v.items() if x.startswith('solutions')})
    print('identity residuals', set(out['general_identity']['residual_by_n'].values()))


if __name__ == '__main__':
    main()
