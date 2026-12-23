"""KTL map row R4: self-selected help (sign reversal; what an assigned design or a bound recovers).

Reads no corpus. Exact laws from ktl.kernel (EXACT-FINITE); sharp bounds as exact linear programs in Z3
(SOLVER-PROVED-BOUNDED: exact LP optima over every joint distribution of the finite potential-outcome types).

Worlds (two skills: H, a latent high-prior stratum, half the learners, never practised; Y, the outcome skill, one
attempt; Y is read by a final probe; mastery series 05's numbers):
  TRUE  P(Y acquired): high stratum solo .90, help .95; low stratum solo .25, help .50 (ATE +.15). Help chosen with
        probability r = .1 by the high stratum and .9 by the low stratum (SELF design).
  TWIN  no stratum effect; help acquires Y with TRUE's observed P(Y | help) = .545, solo with P(Y | solo) = .165;
        help chosen with probability .5 (ATE -.29, the naive logged difference).
Designs: SELF (TRUE's self-selection; TWIN's .5), ASSIGNED (help with probability .5 for everyone, independent of H),
ENCOURAGE (a randomised encouragement Z, logged: encouraged learners choose help with probability r + .4 in each
stratum, capped at 1; TWIN gets the observed choice shares).
Channels: CHOICE-OUTCOME (the logged action and the final Y probe; H unobserved), PRETEST (the same plus a probe of H
at the start: a measured prognostic variable).
Bounds on the ATE from the CHOICE-OUTCOME law alone (Manski worst case, then adding monotone treatment response,
help never hurts), and from the ENCOURAGE law (Balke-Pearl instrument bounds), each an exact LP over type shares.
Output: out/map/r4_selfselect.json. Run from the lab folder: python3 map/r4_selfselect.py.
"""
import json, os, sys
from fractions import Fraction as Fr
from itertools import product
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ktl.kernel import Gate, World, Design, Channel, separate, law, compare_laws

N, ALPHA = 1000, 0.05
HI = {'solo': Fr(9, 10), 'help': Fr(19, 20)}
LO = {'solo': Fr(1, 4), 'help': Fr(1, 2)}
R_ = Fr(1, 10)
H, Y = 0, 1


def true_world():
    g = Gate('CUSTOM', fn=lambda s: HI['solo'] if s & 1 else LO['solo'])
    mods = {'help': lambda w, q, s, p: HI['help'] if s & 1 else LO['help'],
            'solo': lambda w, q, s, p: HI['solo'] if s & 1 else LO['solo']}
    return World(2, [Gate('NONE', (), Fr(0)), g], init={0: Fr(1, 2), 1: Fr(1, 2)}, modifiers=mods, name='TRUE')


def observed_rates():
    ph = (R_ * HI['help'] + (1 - R_) * LO['help'])         # P(Y | help), equal strata, P(help | high) = r
    ps = ((1 - R_) * HI['solo'] + R_ * LO['solo'])
    return ph, ps


def twin_world():
    ph, ps = observed_rates()
    mods = {'help': lambda w, q, s, p: ph, 'solo': lambda w, q, s, p: ps}
    return World(2, [Gate('NONE', (), Fr(0)), Gate('NONE', (), ps)], init={0: Fr(1, 2), 1: Fr(1, 2)},
                 modifiers=mods, name='TWIN')


def self_policy(r_high):
    def f(s, t):
        ph = r_high if s & 1 else 1 - r_high
        return [((Y, 'help'), ph), ((Y, 'solo'), 1 - ph)]
    return f


def ate_bounds(obs, mtr=False):
    """obs: dict (d, y) -> prob. Types: (d, y0, y1). Exact LP in Z3."""
    import z3
    types = list(product((0, 1), repeat=3))
    v = {t: z3.Real('t%d%d%d' % t) for t in types}
    out = {}
    for sense in ('min', 'max'):
        o = z3.Optimize()
        o.add(*[x >= 0 for x in v.values()], z3.Sum(list(v.values())) == 1)
        for d, y in product((0, 1), repeat=2):
            o.add(z3.Sum([v[t] for t in types if t[0] == d and (t[2] if d else t[1]) == y]) ==
                  z3.RealVal(str(obs.get((d, y), Fr(0)))))
        if mtr:
            o.add(*[v[t] == 0 for t in types if t[2] < t[1]])
        ate = z3.Sum([v[t] * (t[2] - t[1]) for t in types])
        h = o.minimize(ate) if sense == 'min' else o.maximize(ate)
        assert o.check() == z3.sat
        out[sense] = str(o.lower(h) if sense == 'min' else o.upper(h))
    return out


def iv_bounds(obs_z):
    """obs_z: dict z -> dict (d, y) -> prob. Balke-Pearl: types (compliance c in never, always, complier, defier;
    y0, y1); Z independent of type. Exact LP in Z3."""
    import z3
    comp = {'never': lambda z: 0, 'always': lambda z: 1, 'complier': lambda z: z, 'defier': lambda z: 1 - z}
    types = [(c, y0, y1) for c in comp for y0 in (0, 1) for y1 in (0, 1)]
    v = {t: z3.Real('%s%d%d' % t) for t in types}
    out = {}
    for sense in ('min', 'max'):
        o = z3.Optimize()
        o.add(*[x >= 0 for x in v.values()], z3.Sum(list(v.values())) == 1)
        for zz in (0, 1):
            for d, y in product((0, 1), repeat=2):
                o.add(z3.Sum([v[t] for t in types if comp[t[0]](zz) == d and (t[2] if d else t[1]) == y]) ==
                      z3.RealVal(str(obs_z[zz].get((d, y), Fr(0)))))
        ate = z3.Sum([v[t] * (t[2] - t[1]) for t in types])
        h = o.minimize(ate) if sense == 'min' else o.maximize(ate)
        assert o.check() == z3.sat
        out[sense] = str(o.lower(h) if sense == 'min' else o.upper(h))
    return out


def choice_outcome(L):
    """Map a CHOICE-OUTCOME law to (d, y) -> prob."""
    out = {}
    for o, p in L.items():
        (act, _), = [e for e in o if e[0] != 'final']
        d = 1 if act[1] == 'help' else 0
        y = o[-1][1][0]
        out[(d, y)] = out.get((d, y), 0) + p
    return out


def main():
    T, W = true_world(), twin_world()
    self_t = Design.state_policy(self_policy(R_), 1, 'SELF')
    self_w = Design.state_policy(self_policy(Fr(1, 2)), 1, 'SELF')
    assigned = Design.state_policy(lambda s, t: [((Y, 'help'), Fr(1, 2)), ((Y, 'solo'), Fr(1, 2))], 1, 'ASSIGNED')
    assigned.assigned = True
    co = Channel('CHOICE-OUTCOME', log_actions=True, log_responses=False, final=(Y,))
    pre = Channel('PRETEST', initial=(H,), log_actions=True, log_responses=False, final=(Y,))
    cells = []
    # SELF: each world under its own selection; the laws are compared directly
    for ch in (co, pre):
        r = compare_laws(law(T, ch, self_t), law(W, ch, self_w), N, ALPHA)
        r.update({'worlds': ['TRUE', 'TWIN'], 'design': 'SELF', 'channel': ch.name, 'label': 'EXACT-FINITE'})
        cells.append(r)
        r = separate(T, W, ch, assigned, N, ALPHA)
        cells.append(r)
    obs = choice_outcome(law(T, co, self_t))
    ph, ps = observed_rates()
    ate_true = ((HI['help'] - HI['solo']) + (LO['help'] - LO['solo'])) / 2
    # ENCOURAGE: Z = 0 is SELF; Z = 1 raises each stratum's help probability by .4 (capped at 1)
    def enc(s, t):
        ph_ = min(Fr(1), (R_ if s & 1 else 1 - R_) + Fr(2, 5))
        return [((Y, 'help'), ph_), ((Y, 'solo'), 1 - ph_)]
    L1 = law(T, co, Design.state_policy(enc, 1, 'SELF+ENCOURAGED'))
    obs_z = {0: obs, 1: choice_outcome(L1)}
    bounds = {'manski_worst_case': ate_bounds(obs), 'manski_plus_mtr': ate_bounds(obs, mtr=True),
              'encouragement_iv_balke_pearl': iv_bounds(obs_z)}
    out = {'row': 'R4 self-selected help', 'n': N, 'alpha': ALPHA,
           'ate_true': str(ate_true), 'naive_logged_difference': str(ph - ps),
           'observed_choice_outcome_law': {f'{k[0]}{k[1]}': str(v) for k, v in sorted(obs.items())},
           'cells': [{k: c.get(k) for k in ('worlds', 'design', 'channel', 'verdict', 'tv_exact', 'n_alpha',
                                            'verdict_at_n', 'label')} for c in cells],
           'ate_bounds': bounds,
           'standardized_under_pretest': str(ate_true),
           'labels': {'cells': 'EXACT-FINITE', 'bounds': 'SOLVER-PROVED-BOUNDED (exact LP over the finite type '
                                                         'simplex; sharp for binary D, Y, Z)'},
           'literature': 'manski-2003 (worst-case and monotone bounds), horowitz-1995, balke-1997 (instrument '
                         'bounds), heckman-1979, rosenbaum-1983; LITERATURE.md 3.2'}
    assert cells[0]['verdict'] == 'not separable'
    os.makedirs('out/map', exist_ok=True)
    with open('out/map/r4_selfselect.json', 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps({k: out[k] for k in ('ate_true', 'naive_logged_difference', 'ate_bounds')}, indent=1))
    for c in out['cells']:
        print(c['design'], c['channel'], c['verdict'], c.get('n_alpha'))


if __name__ == '__main__':
    main()
