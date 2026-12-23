"""KTL kernel: typed objects for the knowledge topology lab and the separability test (M1).

Reads no corpus. Exact rational arithmetic (fractions.Fraction) wherever the world is finite; SymPy for closed forms.

Objects (plan section 3, M1; handover section 6):
  Space      a knowledge structure on n skills: a family of states (bitmasks), built from per-skill clauses
             (alternative prerequisite sets: AND within a clause, OR across clauses). Checks learning-space axioms
             (union closure, accessibility) and gives k-skill projections (pilot 05's object).
  Gate       how a skill is acquired from a state: AND / OR / ADD (additive, compensatory) / NONE / CUSTOM, with a rate.
  World      skills, one gate per skill, an initial state law, per-step forgetting, optional per-world response
             parameters (slip, guess) and intervention modifiers (a design step's tag changes the acquisition rate).
             Transition convention: an attempt on skill q is answered first (from the current state), then q is
             acquired with the gate's probability (no-op if mastered), then each mastered skill is lost with its
             forgetting probability. Persistent mastery is forgetting 0 (the default).
  Design     who is shown what when: a policy (latent state, step) -> distribution over actions (skill, tag), with
             `assigned` True when the policy ignores the latent state (fixed or randomised) and False when it depends
             on it (gated on mastery, self-selected).
  Channel    what is observed: an initial probe (pretest), the log (actions and/or responses), a final snapshot after
             an optional delay of forgetting-only steps; responses through slip/guess and a grader flip.
  LinearStores  a linear compartment memory trace (SymPy): transfer function readout (zI - A)^-1 input.

separate(w1, w2, channel, design, n) computes both observation laws exactly and returns
  'not separable' (the laws are equal, exactly), or 'separable' with the total-variation distance, KL both ways,
  the Bhattacharyya coefficient rho and the Chernoff information; with n (independent learners) it adds
  'separable at n' when the Bayes error bound 0.5 rho^n <= alpha (equal priors), 'not separable at n' when the lower
  bound 0.5 (1 - sqrt(1 - rho^(2n))) > alpha, and 'undetermined at n' between them, plus n_alpha, the n at which the
  upper bound reaches alpha. Labels: an exact equality of finite laws is EXACT-FINITE; a SymPy identity is SYMBOLIC.
separate_projected(...) does the same for a channel that only sees projections of the outcome (e.g. pairwise
marginals of a snapshot): not separable iff every projected law is equal.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction as Fr
from itertools import combinations
from math import ceil, log, sqrt
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

State = int


def members(mask: int):
    i = 0
    while mask:
        if mask & 1:
            yield i
        mask >>= 1
        i += 1


def bits(skills: Iterable[int]) -> int:
    m = 0
    for s in skills:
        m |= 1 << s
    return m


# ----------------------------------------------------------------------------------------------- knowledge structures
@dataclass(frozen=True)
class Space:
    """A knowledge structure: n skills and a family of states (bitmasks)."""
    n: int
    states: frozenset

    @staticmethod
    def from_clauses(n: int, clauses: Dict[int, List[int]]) -> 'Space':
        """clauses[q] = list of prerequisite masks; q is learnable from s if some clause is a subset of s
        (OR across clauses, AND within one). A skill with no entry (or an empty list) is free. States are those
        reachable from the empty state by single-skill acquisitions (an antimatroid when clauses are monotone)."""
        def learnable(q, s):
            cl = clauses.get(q) or [0]
            return any(c & s == c for c in cl)
        seen, todo = {0}, [0]
        while todo:
            s = todo.pop()
            for q in range(n):
                if not s >> q & 1 and learnable(q, s):
                    t = s | 1 << q
                    if t not in seen:
                        seen.add(t)
                        todo.append(t)
        return Space(n, frozenset(seen))

    def union_closed(self) -> bool:
        return all((a | b) in self.states for a in self.states for b in self.states)

    def accessible(self) -> bool:
        return all(s == 0 or any((s ^ (1 << q)) in self.states for q in members(s)) for s in self.states)

    def is_learning_space(self) -> bool:
        full = (1 << self.n) - 1
        return 0 in self.states and full in self.states and self.union_closed() and self.accessible()

    def projection(self, skills: Sequence[int]) -> frozenset:
        """Trace of the family on a subset of skills (bitmask over positions in `skills`)."""
        return frozenset(sum(1 << j for j, q in enumerate(skills) if s >> q & 1) for s in self.states)


# ------------------------------------------------------------------------------------------------------------ gates
@dataclass(frozen=True)
class Gate:
    kind: str                 # AND | OR | ADD | NONE | CUSTOM
    prereqs: Tuple[int, ...] = ()
    rate: Fr = Fr(1, 2)
    fn: Optional[Callable[[State], Fr]] = None   # CUSTOM: state -> acquisition probability

    def p(self, s: State) -> Fr:
        m = [s >> q & 1 for q in self.prereqs]
        if self.kind == 'NONE' or (not self.prereqs and self.kind in ('AND', 'OR', 'ADD')):
            return self.rate
        if self.kind == 'AND':
            return self.rate if all(m) else Fr(0)
        if self.kind == 'OR':
            return self.rate if any(m) else Fr(0)
        if self.kind == 'ADD':
            return self.rate * Fr(sum(m), len(m))
        if self.kind == 'CUSTOM':
            return self.fn(s)
        raise ValueError(self.kind)


# ------------------------------------------------------------------------------------------------------------ worlds
@dataclass
class World:
    n: int
    gates: List[Gate]
    init: Dict[State, Fr] = field(default_factory=lambda: {0: Fr(1)})
    forget: Optional[List[Fr]] = None
    slip: Optional[List[Fr]] = None       # per skill; None defers to the channel
    guess: Optional[List[Fr]] = None
    modifiers: Dict[str, Callable] = field(default_factory=dict)   # tag -> f(world, q, s, p) -> p
    name: str = ''

    def acquire_p(self, q: int, s: State, tag=None) -> Fr:
        p = self.gates[q].p(s)
        if tag is not None and tag in self.modifiers:
            p = self.modifiers[tag](self, q, s, p)
        return p

    def forget_step(self, s: State) -> Dict[State, Fr]:
        out = {s: Fr(1)}
        if not self.forget:
            return out
        for q in members(s):
            f = self.forget[q]
            if not f:
                continue
            nxt = {}
            for t, p in out.items():
                nxt[t] = nxt.get(t, 0) + p * (1 - f)
                u = t & ~(1 << q)
                nxt[u] = nxt.get(u, 0) + p * f
            out = nxt
        return out

    def step(self, s: State, q: int, tag=None) -> Dict[State, Fr]:
        if s >> q & 1:
            pre = {s: Fr(1)}
        else:
            a = self.acquire_p(q, s, tag)
            pre = {s | 1 << q: a, s: 1 - a} if a else {s: Fr(1)}
        out = {}
        for t, p in pre.items():
            if not p:
                continue
            for u, r in self.forget_step(t).items():
                out[u] = out.get(u, 0) + p * r
        return out

    def space(self) -> Space:
        """Support of the reachable states under persistent mastery (positive-rate acquisitions)."""
        seen, todo = set(self.init), list(self.init)
        while todo:
            s = todo.pop()
            for q in range(self.n):
                if not s >> q & 1 and self.acquire_p(q, s) > 0:
                    t = s | 1 << q
                    if t not in seen:
                        seen.add(t)
                        todo.append(t)
        return Space(self.n, frozenset(seen))


# ----------------------------------------------------------------------------------------------------------- designs
Action = Tuple[int, Optional[str]]


@dataclass
class Design:
    name: str
    T: int
    policy: Callable[[State, int], List[Tuple[Action, Fr]]]
    assigned: bool            # True: the policy ignores the latent state

    @staticmethod
    def fixed(seq: Sequence, name='FIXED') -> 'Design':
        seq = [a if isinstance(a, tuple) else (a, None) for a in seq]
        return Design(name, len(seq), lambda s, t: [(seq[t], Fr(1))], True)

    @staticmethod
    def randomised(actions: Sequence, T: int, name='RANDOM') -> 'Design':
        acts = [a if isinstance(a, tuple) else (a, None) for a in actions]
        w = Fr(1, len(acts))
        return Design(name, T, lambda s, t: [(a, w) for a in acts], True)

    @staticmethod
    def state_policy(fn: Callable[[State, int], List[Tuple[Action, Fr]]], T: int, name: str) -> 'Design':
        """A policy that reads the latent state: gated on mastery, or self-selected."""
        return Design(name, T, fn, False)


# ---------------------------------------------------------------------------------------------------------- channels
@dataclass(frozen=True)
class Channel:
    name: str
    initial: Tuple[int, ...] = ()      # skills probed before the design starts (pretest)
    log_actions: bool = True
    log_responses: bool = True
    final: Tuple[int, ...] = ()        # skills probed at the end (snapshot / delayed probe)
    delay: int = 0                     # forgetting-only steps before the final probe
    slip: Fr = Fr(0)
    guess: Fr = Fr(0)
    flip: Fr = Fr(0)                   # grader noise: the recorded grade is flipped with this probability

    def p_correct(self, world: World, q: int, s: State) -> Fr:
        sl = world.slip[q] if world.slip is not None else self.slip
        gu = world.guess[q] if world.guess is not None else self.guess
        c = (1 - sl) if s >> q & 1 else gu
        return c * (1 - self.flip) + (1 - c) * self.flip


def _probe(world, ch, s, skills, frontier_obs, p):
    """Distribution over response tuples on `skills` from state s."""
    out = [((), p)]
    for q in skills:
        c = ch.p_correct(world, q, s)
        nxt = []
        for r, pr in out:
            if c:
                nxt.append((r + (1,), pr * c))
            if 1 - c:
                nxt.append((r + (0,), pr * (1 - c)))
        out = nxt
    return out


def law(world: World, ch: Channel, design: Design) -> Dict[tuple, Fr]:
    """Exact observation law: outcome tuple -> probability. Outcome = (initial responses, log entries, final)."""
    front: Dict[Tuple[State, tuple], Fr] = {}
    for s, p in world.init.items():
        for r, pr in _probe(world, ch, s, ch.initial, None, p):
            key = (s, (('init', r),) if ch.initial else ())
            front[key] = front.get(key, 0) + pr
    for t in range(design.T):
        nxt: Dict[Tuple[State, tuple], Fr] = {}
        for (s, obs), p in front.items():
            for (q, tag), pa in design.policy(s, t):
                if not pa:
                    continue
                if ch.log_responses:
                    c = ch.p_correct(world, q, s)
                    resp = [(1, c), (0, 1 - c)]
                else:
                    resp = [(None, Fr(1))]
                for r, pr in resp:
                    if not pr:
                        continue
                    entry = ((q, tag) if ch.log_actions else None, r)
                    o2 = obs + ((entry,) if (ch.log_actions or ch.log_responses) else ())
                    for u, pu in world.step(s, q, tag).items():
                        k = (u, o2)
                        nxt[k] = nxt.get(k, 0) + p * pa * pr * pu
        front = nxt
    for _ in range(ch.delay):
        nxt = {}
        for (s, obs), p in front.items():
            for u, pu in world.forget_step(s).items():
                nxt[(u, obs)] = nxt.get((u, obs), 0) + p * pu
        front = nxt
    out: Dict[tuple, Fr] = {}
    for (s, obs), p in front.items():
        for r, pr in _probe(world, ch, s, ch.final, None, p):
            o = obs + ((('final', r),) if ch.final else ())
            out[o] = out.get(o, 0) + pr
    out = {o: p for o, p in out.items() if p}
    assert sum(out.values()) == 1, sum(out.values())
    return out


# ------------------------------------------------------------------------------------------------------ separation
def _chernoff(P, Q, keys):
    def f(lam):
        return sum((P.get(k, 0) ** lam) * (Q.get(k, 0) ** (1 - lam)) for k in keys if P.get(k, 0) and Q.get(k, 0))
    lo, hi = 0.0, 1.0
    for _ in range(200):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if f(a) < f(b):
            hi = b
        else:
            lo = a
    m = f((lo + hi) / 2)
    return -log(m) if m > 0 else float('inf')


def compare_laws(L1: Dict, L2: Dict, n: Optional[int] = None, alpha: float = 0.05) -> dict:
    keys = sorted(set(L1) | set(L2), key=repr)
    if all(L1.get(k, 0) == L2.get(k, 0) for k in keys):
        return {'verdict': 'not separable', 'basis': 'observation laws equal exactly', 'outcomes': len(keys),
                **({'verdict_at_n': 'not separable at n', 'n': n} if n is not None else {})}
    tv = sum(abs(Fr(L1.get(k, 0)) - Fr(L2.get(k, 0))) for k in keys) / 2
    P = {k: float(L1.get(k, 0)) for k in keys}
    Q = {k: float(L2.get(k, 0)) for k in keys}
    rho = sum(sqrt(P[k] * Q[k]) for k in keys)

    def kl(A, B):
        if any(A[k] > 0 and B[k] == 0 for k in keys):
            return float('inf')
        return sum(A[k] * log(A[k] / B[k]) for k in keys if A[k] > 0)
    worst = max(keys, key=lambda k: abs(P[k] - Q[k]))
    res = {'verdict': 'separable', 'outcomes': len(keys), 'tv': float(tv), 'tv_exact': str(tv),
           'kl_12': kl(P, Q), 'kl_21': kl(Q, P), 'bhattacharyya': rho, 'chernoff': _chernoff(P, Q, keys),
           'support_only_1': sum(1 for k in keys if P[k] > 0 and Q[k] == 0),
           'support_only_2': sum(1 for k in keys if Q[k] > 0 and P[k] == 0),
           'largest_difference': {'outcome': repr(worst), 'p1': P[worst], 'p2': Q[worst]}}
    res['n_alpha'] = 1 if rho <= 2 * alpha else ceil(log(2 * alpha) / log(rho)) if rho < 1 else None
    if n is not None:
        up = 0.5 * rho ** n
        lo = 0.5 * (1 - sqrt(max(0.0, 1 - rho ** (2 * n))))
        res.update({'n': n, 'bayes_error_upper': up, 'bayes_error_lower': lo,
                    'verdict_at_n': 'separable at n' if up <= alpha else
                    'not separable at n' if lo > alpha else 'undetermined at n'})
    return res


def separate(w1: World, w2: World, ch: Channel, design: Design, n: Optional[int] = None, alpha: float = 0.05) -> dict:
    r = compare_laws(law(w1, ch, design), law(w2, ch, design), n, alpha)
    r.update({'worlds': [w1.name, w2.name], 'channel': ch.name, 'design': design.name,
              'design_assigned': design.assigned, 'label': 'EXACT-FINITE'})
    return r


def project(L: Dict, fn: Callable) -> Dict:
    out = {}
    for o, p in L.items():
        k = fn(o)
        out[k] = out.get(k, 0) + p
    return out


def final_pairs(skills_count: int) -> Dict[str, Callable]:
    """Projections of a final snapshot onto each pair of probed positions (the pairwise channel)."""
    def mk(i, j):
        return lambda o: (o[-1][1][i], o[-1][1][j])
    return {f'{i}{j}': mk(i, j) for i, j in combinations(range(skills_count), 2)}


def separate_projected(w1, w2, ch, design, projections: Dict[str, Callable]) -> dict:
    L1, L2 = law(w1, ch, design), law(w2, ch, design)
    per = {k: compare_laws(project(L1, f), project(L2, f)) for k, f in projections.items()}
    sep = [k for k, v in per.items() if v['verdict'] == 'separable']
    return {'verdict': 'separable' if sep else 'not separable', 'separating_projections': sep,
            'max_tv': max((per[k]['tv'] for k in sep), default=0.0), 'worlds': [w1.name, w2.name],
            'channel': ch.name + ' (projected)', 'design': design.name, 'label': 'EXACT-FINITE'}


# ------------------------------------------------------------------------------------------- symbolic (SymPy) helpers
def symbolic_tie(e1, e2) -> bool:
    import sympy as sp
    return sp.simplify(sp.together(e1 - e2)) == 0


@dataclass
class LinearStores:
    """dx/dt = A x + B u, y = C x (memory trace as linear compartments). Matrices as SymPy objects."""
    A: object
    B: object
    C: object
    name: str = ''

    def transfer(self, z):
        import sympy as sp
        n = self.A.shape[0]
        return sp.simplify((self.C * (z * sp.eye(n) - self.A).inv() * self.B)[0, 0])

    def impulse(self, t):
        import sympy as sp
        return sp.simplify((self.C * (self.A * t).exp() * self.B)[0, 0])
