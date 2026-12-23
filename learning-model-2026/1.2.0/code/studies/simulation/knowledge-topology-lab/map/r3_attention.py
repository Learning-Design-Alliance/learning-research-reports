"""KTL map row R3: attention x instructional efficiency (rank-1 product; what breaks it).

Reads no corpus. Exact laws from ktl.kernel (EXACT-FINITE) and a SymPy Jacobian rank (SYMBOLIC).

Worlds (one skill, unmastered at the start; acquisition per attempt = a x e, attention a, conditional efficiency e;
mastery series 05's pair): ATTN-BOTTLENECK (a, e) = (1/4, 4/5) and ACQ-BOTTLENECK (4/5, 1/4); a e = 1/5 in both.
Variant SLIP-A: attention also sets the slip on a mastered skill, slip = 1/10 + (1 - a)/5 (attention entering a
second pathway, performance as well as learning).
Designs: BASE (4 assigned attempts); ATTN-SUPPORT (4 attempts, each with attention support: a -> 3a / (1 + 2a), odds
x3, the selective idealised effect of mastery 05); INSTR-SUPPORT (the same on e).
Channels: LOG (responses on each attempt), DELAYED (one probe after the 4 attempts and 3 forgetting steps at 1/10),
both with slip .1 and guess .2 where the world does not set its own slip.
Claims: under BASE every channel ties (the law is a function of a e only; the Jacobian of all outcome probabilities
in (a, e) has rank 1); a selective intervention separates; a second pathway for a (SLIP-A) separates on the log
under BASE; a channel that records attention directly (response times, engagement) separates by construction
(readback-designs D4).
Output: out/map/r3_attention.json. Run from the lab folder: python3 map/r3_attention.py.
"""
import json, os, sys
from fractions import Fraction as Fr
import sympy as sp
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ktl.kernel import Gate, World, Design, Channel, separate

N, ALPHA = 1000, 0.05


def boost(x):
    return 3 * x / (1 + 2 * x)


def world(a, e, name, slip_a=False):
    mods = {'attn': lambda w, q, s, p: boost(a) * e, 'instr': lambda w, q, s, p: a * boost(e)}
    return World(1, [Gate('NONE', (), a * e)], forget=[Fr(1, 10)], modifiers=mods, name=name,
                 slip=[Fr(1, 10) + (1 - a) / 5] if slip_a else None, guess=[Fr(1, 5)] if slip_a else None)


def main():
    A = world(Fr(1, 4), Fr(4, 5), 'ATTN-BOTTLENECK')
    B = world(Fr(4, 5), Fr(1, 4), 'ACQ-BOTTLENECK')
    As = world(Fr(1, 4), Fr(4, 5), 'ATTN-BOTTLENECK+SLIP-A', True)
    Bs = world(Fr(4, 5), Fr(1, 4), 'ACQ-BOTTLENECK+SLIP-A', True)
    designs = [Design.fixed([0] * 4, 'BASE'), Design.fixed([(0, 'attn')] * 4, 'ATTN-SUPPORT'),
               Design.fixed([(0, 'instr')] * 4, 'INSTR-SUPPORT')]
    chans = [Channel('LOG', final=(), slip=Fr(1, 10), guess=Fr(1, 5)),
             Channel('DELAYED', log_actions=False, log_responses=False, final=(0,), delay=3, slip=Fr(1, 10),
                     guess=Fr(1, 5))]
    cells = []
    for d in designs:
        for ch in chans:
            for w1, w2 in ((A, B), (As, Bs)):
                r = separate(w1, w2, ch, d, n=N, alpha=ALPHA)
                cells.append({k: r.get(k) for k in ('worlds', 'design', 'channel', 'verdict', 'tv_exact', 'n_alpha',
                                                  'verdict_at_n', 'label')})
    # Jacobian rank, in (a, e), of every outcome probability of a 3-attempt log (slip s, guess g fixed symbols):
    # forward over (mastered?, responses); acquisition after each answer with p = a e, no forgetting.
    a, e, s, g = sp.symbols('a e s g', positive=True)

    def log_probs(slip):
        p = a * e
        front = {(0, ()): sp.Integer(1)}
        for _ in range(3):
            nxt = {}
            for (m, obs), pr in front.items():
                c = (1 - slip) if m else g
                for r, pr_r in ((1, c), (0, 1 - c)):
                    for m2, pm in (((1, 1),) if m else ((1, p), (0, 1 - p))):
                        k = (m2, obs + (r,))
                        nxt[k] = nxt.get(k, 0) + pr * pr_r * pm
            front = nxt
        tot = {}
        for (m, obs), pr in front.items():
            tot[obs] = tot.get(obs, 0) + pr
        return [sp.expand(v) for _, v in sorted(tot.items())]
    rank = sp.Matrix(log_probs(s)).jacobian([a, e]).rank(simplify=True)
    s_a = sp.Rational(1, 10) + (1 - a) / 5
    rank2 = sp.Matrix(log_probs(s_a)).jacobian([a, e]).rank(simplify=True)
    out = {'row': 'R3 attention x efficiency', 'n': N, 'alpha': ALPHA, 'cells': cells,
           'jacobian_rank_base': int(rank), 'jacobian_rank_slip_depends_on_attention': int(rank2),
           'labels': {'cells': 'EXACT-FINITE', 'ranks': 'SYMBOLIC'},
           'literature': 'bellman-1970 (parameters entering only as a product); LITERATURE.md 5.2 item 2; '
                         'LearnerSim RivalBacklog I1 (LEAN-PROVED, product vs additive)'}
    assert rank == 1 and rank2 == 2
    os.makedirs('out/map', exist_ok=True)
    with open('out/map/r3_attention.json', 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    for c_ in cells:
        print(c_['design'], c_['channel'], c_['worlds'][0], c_['verdict'], c_.get('n_alpha'))
    print('ranks', rank, rank2)


if __name__ == '__main__':
    main()
