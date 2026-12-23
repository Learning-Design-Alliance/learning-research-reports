"""KTL map row R1: relation arity against channel (which gate arities a pairwise, snapshot or log channel can see).

Reads no corpus. Exact rational laws from ktl.kernel (EXACT-FINITE); one linear feasibility question in Z3
(SOLVER-PROVED-BOUNDED, n = 3 skills).

Worlds (three skills a=0, b=1, c=2; a and b free at rate 1/2; c's gate on (a, b) at rate 1/2; persistent mastery):
  AND  c needs a and b;  OR  c needs a or b;  ADD  rate 1/2 x (share of a, b mastered);  NONE  c free.
Designs:
  GATED     the latent-mastery gate of an authored map that names both a and b: practise a until mastered, then b,
            then c (5 steps). Depends on the latent state (Junyi-style unlocking with perfect mastery detection).
  GATED-A   an authored map naming only a (a pairwise map): a until mastered, then c (5 steps).
  FIXED     a, b, c, c, c for every learner (assigned).
  RANDOM    each of 4 steps uniform over a, b, c (assigned).
Channels: SNAP (final probe of a, b, c), LOG (actions and responses on each attempt, no final probe), both ideal
(slip = guess = 0) and noisy (slip .1, guess .2, the order of E3's registered starts: guess .20 on multiple choice,
asymptote d .99; LearnerSim model/estimator.py calibrate, 3c59dc5), and PAIR, the pairwise marginals of SNAP (what a
pairwise prerequisite estimator such as IITA or a surmise relation reads).
Z3 question (support level, any law): given the OR world's pairwise marginals (SNAP, ideal, RANDOM), can a law with
mass on the state {c} alone (which OR forbids) match every pairwise marginal? And for AND? If yes for OR and no for AND,
a pairwise channel certifies an AND clause but can never certify an OR clause (Birkhoff: pairwise projections rebuild
exactly the quasi-ordinal spaces; pilot 05's n - k cost bound is what the missing arity costs).

Output: out/map/r1_arity.json. Run from the lab folder: python3 map/r1_arity.py (about 10 s).
"""
import json, os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ktl.kernel import Gate, World, Design, Channel, separate, separate_projected, final_pairs, law, project

R = Fr(1, 2)
N = 1000
ALPHA = 0.05


def world(kind):
    return World(3, [Gate('NONE', (), R), Gate('NONE', (), R), Gate(kind, (0, 1), R)], name=kind)


W = {k: world(k) for k in ('AND', 'OR', 'ADD', 'NONE')}


def gated(s, t):
    q = 0 if not s & 1 else 1 if not s & 2 else 2
    return [((q, None), Fr(1))]


def gated_a(s, t):
    return [((0 if not s & 1 else 2, None), Fr(1))]


DESIGNS = [Design.state_policy(gated, 5, 'GATED'), Design.state_policy(gated_a, 5, 'GATED-A'),
           Design.fixed([0, 1, 2, 2, 2]), Design.randomised([0, 1, 2], 4)]
NOISE = {'ideal': (Fr(0), Fr(0)), 'noisy': (Fr(1, 10), Fr(1, 5))}
PAIRS = [('AND', 'OR'), ('AND', 'ADD'), ('AND', 'NONE'), ('OR', 'ADD'), ('OR', 'NONE'), ('ADD', 'NONE')]


def channels(s, g, tag):
    return [Channel(f'SNAP-{tag}', log_actions=False, log_responses=False, final=(0, 1, 2), slip=s, guess=g),
            Channel(f'LOG-{tag}', log_actions=True, log_responses=True, final=(), slip=s, guess=g)]


def z3_pairwise_support():
    import z3
    d = Design.randomised([0, 1, 2], 4)
    ch = Channel('SNAP-ideal', log_actions=False, log_responses=False, final=(0, 1, 2))
    out = {}
    for kind in ('AND', 'OR', 'ADD'):
        L = law(W[kind], ch, d)
        st = {}
        for o, p in L.items():
            r = o[-1][1]
            st[r] = st.get(r, 0) + p
        q = {r: z3.Real(f'q{r[0]}{r[1]}{r[2]}') for r in [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]}
        opt = z3.Optimize()
        for v in q.values():
            opt.add(v >= 0)
        opt.add(z3.Sum(list(q.values())) == 1)
        for i, j in ((0, 1), (0, 2), (1, 2)):
            for x in (0, 1):
                for y in (0, 1):
                    target = sum((p for r, p in st.items() if r[i] == x and r[j] == y), Fr(0))
                    opt.add(z3.Sum([v for r, v in q.items() if r[i] == x and r[j] == y]) ==
                            z3.RealVal(f'{target.numerator}/{target.denominator}'))
        h = opt.maximize(q[(0, 0, 1)])
        assert opt.check() == z3.sat
        mx = opt.upper(h)
        out[kind] = {'true_mass_on_c_alone': str(st.get((0, 0, 1), Fr(0))),
                     'max_mass_on_c_alone_matching_all_pairs': str(mx),
                     'pairwise_channel_certifies_no_c_alone': str(mx) == '0'}
    out['z3'] = z3.get_version_string()
    out['label'] = 'SOLVER-PROVED-BOUNDED (n = 3 skills, the RANDOM design above; an exact LP optimum)'
    return out


def main():
    rows = []
    for d in DESIGNS:
        for tag, (s, g) in NOISE.items():
            for ch in channels(s, g, tag):
                for a, b in PAIRS:
                    r = separate(W[a], W[b], ch, d, n=N, alpha=ALPHA)
                    rows.append({k: r.get(k) for k in ('worlds', 'design', 'design_assigned', 'channel', 'verdict',
                                                     'tv', 'tv_exact', 'chernoff', 'n_alpha', 'verdict_at_n',
                                                     'label')})
            pch = Channel(f'PAIR-{tag}', log_actions=False, log_responses=False, final=(0, 1, 2), slip=s, guess=g)
            for a, b in PAIRS:
                r = separate_projected(W[a], W[b], pch, d, final_pairs(3))
                rows.append({**r, 'design_assigned': d.assigned})
    spaces = {k: sorted(w.space().states) for k, w in W.items()}
    # Support-level pairwise projections (noise-free family traces on each pair)
    from ktl.kernel import Space
    proj = {k: {f'{i}{j}': sorted(Space(3, frozenset(v)).projection((i, j))) for i, j in ((0, 1), (0, 2), (1, 2))}
            for k, v in spaces.items()}
    summary = {}
    for r in rows:
        key = f"{r['design']} | {r['channel']}"
        summary.setdefault(key, {})['/'.join(r['worlds'])] = (r['verdict'] if r['verdict'] == 'not separable' else
                                                              f"separable (n_alpha {r.get('n_alpha')})"
                                                              if 'n_alpha' in r else
                                                              f"separable (max pair tv {r.get('max_tv'):.3f})")
    out = {'row': 'R1 arity vs channel', 'alpha': ALPHA, 'n': N, 'rate': str(R),
           'feasible_states': {k: [format(s, '03b')[::-1] for s in v] for k, v in spaces.items()},
           'pairwise_support_projections': proj, 'z3_pairwise_support': z3_pairwise_support(),
           'summary': summary, 'cells': rows}
    os.makedirs('out/map', exist_ok=True)
    with open('out/map/r1_arity.json', 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    for k, v in summary.items():
        print(k, v)
    print(json.dumps(out['z3_pairwise_support'], indent=1))


if __name__ == '__main__':
    main()
