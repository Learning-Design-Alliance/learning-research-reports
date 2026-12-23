"""KTL fiber lab, the engine: claim sufficiency and lumpability of a coarse map, exactly, on a finite controlled chain.

Reads no corpus. Every probability is an exact rational (fractions.Fraction), so every verdict here is EXACT-FINITE
for the model it is run on, and says nothing beyond it.

Objects
  A finite controlled chain: a list of fine states and, per action a, a kernel P_a(x) = {y: prob} (rows sum to 1,
  checked). A coarse map phi: state -> coarse label; its fibers are the blocks phi^-1(u). A claim: state -> value.

Checks (definitions from Kemeny & Snell 1960, ch. 6, and Buchholz 1994; LITERATURE.md §5.1)
  claim_sufficiency   C = g o phi for some g: every fiber has one claim value. Witness: two states in one fiber with
                      different claim values.
  strong              (ordinary, Kemeny-Snell "lumpable") for every action a, block B, states x, y in one fiber:
                      P_a(x, B) = P_a(y, B). Then phi(X_t) is a Markov chain for EVERY initial law and every policy that
                      reads only phi (phi o T_a = T'_a o phi on laws). Witness: (x, y, a, B, P_a(x,B), P_a(y,B)).
                      For a deterministic chain this is exactly phi(T_a(x)) = phi(T_a(y)) on every fiber, the pilot's
                      "transition commutation".
  exact               (Buchholz's exact lumpability) for every a, blocks B, B', y, y' in B': sum_{x in B} P_a(x, y)
                      = sum_{x in B} P_a(x, y'). With an initial law uniform within each block, the aggregate is Markov
                      (a sufficient condition for weak lumpability). Reported, not used for validity.
  weak_from_start     the aggregate is Markov from one named initial law alpha (here the programme's start state):
                      for every history of actions and observed blocks up to a horizon, the law of the next block given
                      the history depends only on the current block and the action. Computed by breadth-first search
                      over the conditioned laws (Rubino & Sericola's characterisation, restricted to a finite horizon):
                      EXACT-FINITE for histories of length <= horizon, never more. Witness: two histories ending in one
                      block whose next-block laws differ.
  coarsest            the coarsest partition that is claim-sufficient and strongly lumpable for an action menu: the
                      probabilistic bisimulation quotient (Larsen & Skou 1991) of the claim partition, by partition
                      refinement. It is unique; every valid grain refines it.
"""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction as Fr

ONE = Fr(1)


def fr(x) -> str:
    return str(Fr(x))


class Chain:
    """A finite controlled chain with exact rational kernels."""

    def __init__(self, states, kernels: dict, start=None, name=''):
        self.states = list(states)
        self.index = {s: i for i, s in enumerate(self.states)}
        if len(self.index) != len(self.states):
            raise ValueError('duplicate states')
        self.name = name
        self.P = {}
        for a, f in kernels.items():
            rows = {}
            for s in self.states:
                row = defaultdict(Fr)
                for t, p in f(s).items():
                    if t not in self.index:
                        raise ValueError(f'{name}: action {a} from {s} leaves the state space ({t})')
                    if p < 0:
                        raise ValueError('negative probability')
                    if p:
                        row[t] += Fr(p)
                if sum(row.values()) != ONE:
                    raise ValueError(f'{name}: action {a} from {s} row sums to {sum(row.values())}')
                rows[s] = dict(row)
            self.P[a] = rows
        self.actions = list(self.P)
        self.start = start

    def restrict(self, actions):
        c = Chain.__new__(Chain)
        c.states, c.index, c.name, c.start = self.states, self.index, self.name, self.start
        c.P = {a: self.P[a] for a in actions}
        c.actions = list(actions)
        return c


def fibers(states, phi):
    g = defaultdict(list)
    for s in states:
        g[phi(s)].append(s)
    return g


def claim_sufficiency(chain, phi, claim):
    g = fibers(chain.states, phi)
    bad, wit = [], None
    for u, block in g.items():
        vals = {claim(s) for s in block}
        if len(vals) > 1:
            bad.append(u)
            if wit is None:
                a = block[0]
                b = next(s for s in block if claim(s) != claim(a))
                wit = {'fiber': repr(u), 'x': repr(a), 'y': repr(b), 'claim_x': claim(a), 'claim_y': claim(b)}
    n_bad = sum(len(g[u]) for u in bad)
    return {'sufficient': not bad, 'n_fibers': len(g), 'fibers_failing': len(bad),
            'states_in_failing_fibers': n_bad, 'fraction_states': fr(Fr(n_bad, len(chain.states))), 'witness': wit}


def _block_row(chain, a, s, phi):
    row = defaultdict(Fr)
    for t, p in chain.P[a][s].items():
        row[phi(t)] += p
    return row


def strong(chain, phi):
    """Kemeny-Snell (ordinary) lumpability, per action. Also the pilot's count: states in fibers where some action's
    block law is not constant."""
    g = fibers(chain.states, phi)
    per_action, bad_states, wit = {}, set(), None
    for a in chain.actions:
        nbad = 0
        for u, block in g.items():
            rows = [(_block_row(chain, a, s, phi), s) for s in block]
            ref, x = rows[0]
            for r, y in rows[1:]:
                if r != ref:
                    nbad += 1
                    bad_states.update(block)
                    if wit is None:
                        B = next(k for k in set(r) | set(ref) if r.get(k, 0) != ref.get(k, 0))
                        wit = {'fiber': repr(u), 'action': a, 'x': repr(x), 'y': repr(y), 'block': repr(B),
                               'P_x': fr(ref.get(B, 0)), 'P_y': fr(r.get(B, 0))}
                    break
        per_action[a] = nbad == 0
    return {'lumpable': all(per_action.values()), 'per_action': per_action,
            'states_in_ambiguous_fibers': len(bad_states),
            'fraction_states_ambiguous': fr(Fr(len(bad_states), len(chain.states))), 'witness': wit}


def exact(chain, phi):
    """Buchholz exact (backward) lumpability, per action."""
    g = fibers(chain.states, phi)
    out = {}
    for a in chain.actions:
        ok = True
        into = defaultdict(lambda: defaultdict(Fr))   # (B, y) -> mass from B
        for x in chain.states:
            for y, p in chain.P[a][x].items():
                into[phi(x)][y] += p
        for B in g:
            for Bp, block in g.items():
                vals = {into[B].get(y, Fr(0)) for y in block}
                if len(vals) > 1:
                    ok = False
                    break
            if not ok:
                break
        out[a] = ok
    return {'exactly_lumpable': all(out.values()), 'per_action': out}


def weak_from_start(chain, phi, horizon=8, cap=200000):
    """Is phi(X) Markov from chain.start, for every action sequence and observed history of length <= horizon?"""
    if chain.start is None:
        return None
    alpha = {chain.start: ONE}
    key = lambda beta: frozenset(beta.items())
    seen = {key(alpha): ((), )}
    frontier = [(alpha, ())]
    law = {}      # (block, action) -> (block law, history)
    for depth in range(horizon):
        nxt = []
        for beta, hist in frontier:
            u = phi(next(iter(beta)))
            for a in chain.actions:
                gamma = defaultdict(Fr)
                for x, px in beta.items():
                    for y, p in chain.P[a][x].items():
                        gamma[y] += px * p
                mass = defaultdict(Fr)
                for y, p in gamma.items():
                    mass[phi(y)] += p
                k = (u, a)
                frozen = frozenset(mass.items())
                if k in law and law[k][0] != frozen:
                    h0 = law[k][1]
                    B = next(b for b in set(dict(law[k][0])) | set(mass) if dict(law[k][0]).get(b, 0) != mass.get(b, 0))
                    return {'markov_from_start': False, 'horizon_checked': depth, 'witness': {
                        'block': repr(u), 'action': a, 'next_block': repr(B),
                        'history_1': [repr(h) for h in h0], 'P_1': fr(dict(law[k][0]).get(B, 0)),
                        'history_2': [repr(h) for h in hist], 'P_2': fr(mass.get(B, 0))}}
                law.setdefault(k, (frozen, hist))
                for B, m in mass.items():
                    nb = {y: p / m for y, p in gamma.items() if phi(y) == B}
                    kk = key(nb)
                    if kk not in seen:
                        seen[kk] = True
                        nxt.append((nb, hist + ((a, B),)))
                        if len(seen) > cap:
                            return {'markov_from_start': None, 'horizon_checked': depth,
                                    'note': f'stopped at {cap} conditioned laws'}
        frontier = nxt
        if not frontier:
            return {'markov_from_start': True, 'horizon_checked': 'all (the conditioned laws close)',
                    'conditioned_laws': len(seen)}
    return {'markov_from_start': True, 'horizon_checked': horizon, 'conditioned_laws': len(seen)}


def coarsest(chain, claim):
    """Coarsest claim-sufficient, strongly lumpable partition (probabilistic bisimulation of the claim partition)."""
    lab = {s: claim(s) for s in chain.states}
    while True:
        sig = {}
        for s in chain.states:
            parts = [lab[s]]
            for a in chain.actions:
                row = defaultdict(Fr)
                for t, p in chain.P[a][s].items():
                    row[lab[t]] += p
                parts.append(tuple(sorted(((repr(k), v) for k, v in row.items()))))
            sig[s] = tuple(map(repr, parts))
        ids = {k: i for i, k in enumerate(dict.fromkeys(sig[s] for s in chain.states))}
        new = {s: ids[sig[s]] for s in chain.states}
        if len(set(new.values())) == len(set(lab.values())):
            return new
        lab = new


def refines(chain, finer, coarser):
    """Does the partition of `finer` refine that of `coarser` (every finer fiber inside one coarser fiber)?"""
    m = {}
    for s in chain.states:
        u = finer(s)
        if u in m and m[u] != coarser(s):
            return False
        m[u] = coarser(s)
    return True


def assess(chain, phi, claims: dict, horizon=8):
    """Every check for one grain: claim sufficiency per claim, strong and exact lumpability, weak from start."""
    st = strong(chain, phi)
    return {'n_fibers': len(fibers(chain.states, phi)),
            'claims': {c: claim_sufficiency(chain, phi, f) for c, f in claims.items()},
            'strong': st, 'exact': exact(chain, phi),
            'weak_from_start': weak_from_start(chain, phi, horizon) if not st['lumpable'] else
            {'markov_from_start': True, 'horizon_checked': 'all (strong lumpability)'}}


def self_test():
    """Every check passes on a planted input that should pass and fails on one that should fail."""
    h = Fr(1, 2)
    # a symmetric pair: two coins, each flips up with 1/2; the count is a strong lump, the first coin's value is not
    st = [(x, y) for x in (0, 1) for y in (0, 1)]
    def any_coin(s):    # (0,0) -> one coin up; one up -> the other up with 1/2; (1,1) stays
        if s == (0, 0):
            return {(1, 0): h, (0, 1): h}
        if s == (1, 1):
            return {s: ONE}
        return {(1, 1): h, s: h}
    ch = Chain(st, {'any': any_coin}, start=(0, 0), name='planted')
    out = {}
    out['count_is_lumpable'] = strong(ch, lambda s: s[0] + s[1])['lumpable'] is True
    ch2 = Chain(st, {'first': lambda s: {(1, s[1]): ONE}}, start=(0, 0))
    out['first_coin_not_lumpable_for_sum'] = strong(ch2, lambda s: s[0] + s[1])['lumpable'] is False
    out['claim_check_fails'] = claim_sufficiency(ch, lambda s: s[0] + s[1], lambda s: s[0])['sufficient'] is False
    out['claim_check_passes'] = claim_sufficiency(ch, lambda s: s[0] + s[1], lambda s: int(s == (1, 1)))['sufficient']
    # weakly but not strongly lumpable: state 3 is never reached from the start
    ch3 = Chain([1, 2, 3], {'go': lambda s: {2: ONE} if s == 1 else ({2: ONE} if s == 2 else {1: ONE})}, start=1)
    phi3 = lambda s: 'A' if s == 1 else 'B'
    out['weak_but_not_strong'] = (strong(ch3, phi3)['lumpable'] is False
                                  and weak_from_start(ch3, phi3)['markov_from_start'] is True)
    ch4 = Chain([1, 2, 3], {'go': lambda s: {2: h, 3: h} if s == 1 else ({2: ONE} if s == 2 else {1: ONE})}, start=1)
    out['weak_fails_when_both_reached'] = weak_from_start(ch4, phi3)['markov_from_start'] is False
    q = coarsest(ch, lambda s: int(s == (1, 1)))
    out['coarsest_planted'] = len(set(q.values())) == 3   # {00}, {01, 10}, {11}
    out['all_pass'] = all(out.values())
    return out
