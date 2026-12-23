"""KTL-DX grid: exact optimal adaptive designs against greedy EC2 / EVSI / entropy designs when probes are practice.

Reads no corpus. Every number is an exact expectation over the full outcome tree (dx_core.py), so nothing here is a
simulation and no floor applies (handover section 7). The budgeted grid is computed in doubles (rounding <= 1e-12);
each witness and the certainty table are recomputed in exact rationals.

Grid (864 points): decision CLAIM_NOW / CLAIM_PRIOR / ROUTE; (a_teach, a_probe) in (1/2, 0), (1/2, 1/4), (1/2, 1/2),
(1, 0), (1, 1/2), (1, 1) (a_probe = 0: probes only measure; a_probe = a_teach: every probe is practice); forgetting
phi 0 or 1/10 per step; (slip, guess) (0, 0), (1/10, 1/10), (1/5, 1/5); initial state empty or uniform over the
topology's feasible states; budget k = 1..4 probes, repeats allowed.

Outputs (out/dx_grid.json):
  points           every grid point's exact expected terminal loss per policy, first probe, static contradiction mass
  control          at a_probe = 0 and phi = 0 the static and aware versions of each rule must agree exactly (the
                   measurement world is the literature's); max |difference|
  regret           per decision: each policy's regret against OPT (max, mean, the worst point), split by whether the
                   probes act on the learner
  ignore_cost      per rule (EVSI, EC2): loss(static) - loss(aware), the cost of ignoring the state change, and how it
                   splits into the reading (EC2-static vs EC2-static+aware) and the probe choice (EC2-static+aware vs
                   OPT)
  witnesses        the worst point per decision for EC2-static and EVSI-static, recomputed in Fractions
  certainty        DRD's own objective, noise-free and phi = 0, a_probe 0 / 1/2 / 1 with a_teach 1, cap K = 6: expected
                   probes to a certain decision, the mass still uncertain at the cap, the error of the stopping
                   decision; with EC2's bound 2 ln(1/p_min) + 1 (golovin-2010) for the measurement rows
Run from the lab folder: python3 dx/dx_grid.py   (about 5 minutes on four cores; CHECKPOINT=short)
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr
from itertools import product
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dx_core import Problem, POLICIES, budget_value, certainty_value  # noqa: E402

RATES = [('1/2', '0'), ('1/2', '1/4'), ('1/2', '1/2'), ('1', '0'), ('1', '1/2'), ('1', '1')]
PHIS = ['0', '1/10']
NOISE = [('0', '0'), ('1/10', '1/10'), ('1/5', '1/5')]
INITS = ['empty', 'feasible']
KS = [1, 2, 3, 4]
DECS = ['CLAIM_NOW', 'CLAIM_PRIOR', 'ROUTE']
RULES = ['EVSI', 'EC2']


def run_point(args):
    dec, (at, ap), phi, (sl, gu), init, k = args
    P = Problem(dec, ap, at, phi=phi, slip=sl, guess=gu, init=init)
    vals, first, contra = {}, {}, {}
    for pol in POLICIES:
        v, st = budget_value(P, pol, k)
        vals[pol] = float(v)
        first[pol] = st['first']
        if pol.endswith('-static'):
            contra[pol] = float(st['contradiction'])
    return {'decision': dec, 'a_teach': at, 'a_probe': ap, 'phi': phi, 'slip': sl, 'guess': gu, 'init': init, 'k': k,
            'loss': vals, 'first_probe': first, 'static_contradiction': contra}


def exact_point(p, pols):
    P = Problem(p['decision'], p['a_probe'], p['a_teach'], phi=p['phi'], slip=p['slip'], guess=p['guess'],
                init=p['init'], exact=True)
    return {pol: str(budget_value(P, pol, p['k'])[0]) for pol in pols}


def key(p):
    return {x: p[x] for x in ('decision', 'a_teach', 'a_probe', 'phi', 'slip', 'guess', 'init', 'k')}


def main():
    grid = list(product(DECS, RATES, PHIS, NOISE, INITS, KS))
    with Pool(4) as pool:
        pts = pool.map(run_point, grid, chunksize=4)
    # control: measurement world, static == aware
    ctrl = 0.0
    for p in pts:
        if p['a_probe'] == '0' and p['phi'] == '0':
            for r in RULES:
                ctrl = max(ctrl, abs(p['loss'][f'{r}-static'] - p['loss'][f'{r}-aware']))
    regret, ignore, wit = {}, {}, {}
    for dec in DECS:
        regret[dec], ignore[dec] = {}, {}
        for acts in ('measurement (a_probe 0, phi 0)', 'probes act (a_probe > 0 or phi > 0)'):
            sel = [p for p in pts if p['decision'] == dec and
                   ((p['a_probe'] == '0' and p['phi'] == '0') == acts.startswith('measurement'))]
            regret[dec][acts] = {}
            for pol in POLICIES[1:]:
                rs = [(p['loss'][pol] - p['loss']['OPT'], p) for p in sel]
                worst = max(rs, key=lambda x: x[0])
                regret[dec][acts][pol] = {'max': round(worst[0], 12), 'mean': round(sum(r for r, _ in rs) / len(rs), 12),
                                          'points_positive': sum(1 for r, _ in rs if r > 1e-12), 'points': len(rs),
                                          'worst_at': key(worst[1]), 'opt_loss_at_worst': round(worst[1]['loss']['OPT'], 12)}
            ig = {}
            for r in RULES:
                d = [(p['loss'][f'{r}-static'] - p['loss'][f'{r}-aware'], p) for p in sel]
                w = max(d, key=lambda x: x[0])
                ig[r] = {'max': round(w[0], 12), 'min': round(min(x for x, _ in d), 12),
                         'mean': round(sum(x for x, _ in d) / len(d), 12),
                         'points_static_worse': sum(1 for x, _ in d if x > 1e-12),
                         'points_static_better': sum(1 for x, _ in d if x < -1e-12), 'worst_at': key(w[1])}
            rd = [p['loss']['EC2-static'] - p['loss']['EC2-static+aware'] for p in sel]
            pc = [p['loss']['EC2-static+aware'] - p['loss']['OPT'] for p in sel]
            ig['EC2 split'] = {'reading (EC2-static minus EC2-static+aware)': {'max': round(max(rd), 12), 'mean': round(sum(rd) / len(rd), 12)},
                               'probe choice (EC2-static+aware minus OPT)': {'max': round(max(pc), 12), 'mean': round(sum(pc) / len(pc), 12)}}
            ignore[dec][acts] = ig
        # witnesses (exact)
        wit[dec] = {}
        for pol in ('EC2-static', 'EVSI-static'):
            sel = [p for p in pts if p['decision'] == dec]
            w = max(sel, key=lambda p: p['loss'][pol] - p['loss']['OPT'])
            ex = exact_point(w, ['OPT', pol, pol.replace('static', 'aware'), 'EC2-static+aware'])
            wit[dec][pol] = {'at': key(w), 'exact_loss': ex,
                             'regret_exact': str(Fr(ex[pol]) - Fr(ex['OPT'])),
                             'regret': float(Fr(ex[pol]) - Fr(ex['OPT'])),
                             'first_probe': w['first_probe'], 'static_contradiction': w['static_contradiction'][pol]}
    # certainty objective (exact)
    cert = []
    for dec, init, ap in product(DECS, INITS, ['0', '1/2', '1']):
        P = Problem(dec, ap, '1', init=init, exact=True)
        pmin = min(P.s0.values())
        row = {'decision': dec, 'init': init, 'a_probe': ap, 'a_teach': '1', 'K': 6,
               'p_min': str(pmin), 'ec2_bound_factor': round(2 * math.log(1 / float(pmin)) + 1, 6), 'policies': {}}
        for pol in ['OPT', 'EC2-aware', 'EVSI-aware', 'EC2-static', 'EVSI-static', 'ENT-static', 'EC2-static+aware']:
            r = certainty_value(P, pol, 6)
            row['policies'][pol] = {k2: str(v) for k2, v in r.items()}
            row['policies'][pol].update({k2 + '_float': float(v) for k2, v in r.items()})
        opt = row['policies']['OPT']
        for pol, r in row['policies'].items():
            r['cost_ratio_to_opt'] = (r['cost_float'] / opt['cost_float']) if opt['cost_float'] else None
        cert.append(row)
    out = {'label': 'EXACT-FINITE (exact outcome-tree expectations; grid in doubles, witnesses and certainty in '
                    'Fractions)',
           'grid': {'decisions': DECS, 'rates (a_teach, a_probe)': RATES, 'phi': PHIS, 'noise (slip, guess)': NOISE,
                    'init': INITS, 'k': KS, 'points': len(pts), 'topologies': 15},
           'control_max_abs_static_minus_aware_in_measurement_world': ctrl,
           'regret': regret, 'ignore_cost': ignore, 'witnesses': wit, 'certainty': cert, 'points': pts}
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'dx_grid.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('control', ctrl)
    for dec in DECS:
        for acts, d in regret[dec].items():
            print(dec, acts, {p: (v['max'], v['mean']) for p, v in d.items()})
        for pol, w in wit[dec].items():
            print('  witness', pol, w['regret'], w['at'])


if __name__ == '__main__':
    main()
