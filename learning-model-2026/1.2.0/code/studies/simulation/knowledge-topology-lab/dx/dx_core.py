"""KTL-DX core: adaptive design when every probe is also practice (exact enumeration, no sampling).

Reads no corpus. Worlds come from the M1 kernel (`ktl/kernel.py`: Gate, World, its step and forgetting). Nothing here
is a simulation: every expected loss is an exact sum over the full outcome tree (Fractions, or doubles for the grid,
where the rounding is <= 1e-12 and every reported witness is recomputed in Fractions).

The decision problem (DX plan, LITERATURE.md section 4.4).
  Hypotheses   h = (topology, initial state s0). Topologies on three skills A, B, G (the goal): A/B order free, A<B
               (B needs A) or B<A; G's gate NONE, AND(A), AND(B), AND(A,B), OR(A,B). 15 topologies, uniform prior;
               s0 is the empty state ("empty") or uniform over the topology's feasible states ("feasible").
  A probe      is one attempt on a skill by the one learner in front of the engine. Its response is read from the
               current state through slip and guess; then the attempt acts on the learner (kernel convention): the
               skill is acquired with rate a_probe if its gate is open, and every mastered skill is forgotten with phi.
               a_probe = 0 and phi = 0 is the measurement-only world that decision-region results assume
               (golovin-2010, javdani-2014); a_probe = a_teach is "every probe is practice".
  The budget   k probes, chosen adaptively, then one terminal decision:
               CLAIM_NOW    certify "G is mastered now" or not; loss 1 if wrong about the state at decision time.
               CLAIM_PRIOR  certify "G was mastered when the session began" (a placement claim about s0).
               ROUTE        commit to a two-offer teaching plan (a word over A, B, G, 9 plans); loss is the exact
                            probability that G is still unmastered after the plan, from the state the probes left.
               ROUTE's plan teaches with rate a_teach (and phi); the decision regions are the sets of hypotheses for
               which a plan is optimal (overlapping where plans tie: DRD's regions, javdani-2014).
Policies (probe choice / terminal reading):
  OPT          Bayes-optimal adaptive policy under the true dynamics: dynamic programming over beliefs on
               (topology, s0, current state). EXACT-FINITE.
  EVSI-aware   greedy one-step expected value of sample information, true dynamics; aware reading.
  EC2-aware    EC2's edge-cutting objective with each hypothesis classed by its optimal decision at its CURRENT state
               ("state-indexed" EC2: the classes move with the probes, so EC2's guarantee is not claimed for it).
  EVSI-static, EC2-static, ENT-static
               the same greedy rules, and greedy topology-entropy reduction, under the static model that the
               literature's guarantees assume: the posterior over (topology, s0) is updated as if no probe changed
               the learner, and the decision is read at s0. A path the static model gives probability 0 (a response
               it cannot explain) leaves the static policy with no posterior: it falls back to the prior decision and
               the path's mass is reported as `static_contradiction`.
  EC2-static+aware   EC2-static's probes, aware reading (separates the cost of the probe choice from the reading).
  RANDOM-aware uniformly random probes, aware reading (the exact average over all probe sequences).
EC2 here is the noise-as-realisation form: a hypothesis's consistent mass is its joint mass with the observations, and
the uncut edge weight of a belief is (M^2 - sum_c M_c^2) / 2 over decision classes c (golovin-2010, ECD; ties go to the
first decision in the menu).

A second objective, CERTAINTY (noise-free only), is DRD's own: probe until the posterior lies inside one decision region
(some decision optimal for every hypothesis still possible), cap K, cost = probes used. OPT minimises the expected cost
to certainty under the true dynamics; a static policy stops when its static posterior is certain, and its error is the
true probability that the decision it then makes is not optimal.
"""
from __future__ import annotations

import math
import os
import sys
from fractions import Fraction as Fr
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ktl.kernel import Gate, World, members  # noqa: E402

A, B, G = 0, 1, 2
NAMES = 'ABG'
ORDERS = {'free': {}, 'A<B': {B: (A,)}, 'B<A': {A: (B,)}}
GGATES = {'NONE': ('NONE', ()), 'AND(A)': ('AND', (A,)), 'AND(B)': ('AND', (B,)), 'AND(AB)': ('AND', (A, B)),
          'OR(AB)': ('OR', (A, B))}
TOPOLOGIES = [(o, g) for o in ORDERS for g in GGATES]
PLANS = [(x, y) for x in range(3) for y in range(3)]
DECISIONS = {'CLAIM_NOW': ['not', 'certify'], 'CLAIM_PRIOR': ['not', 'certify'],
             'ROUTE': [NAMES[x] + NAMES[y] for x, y in PLANS]}


def rat(x):
    """Exact rational from an int, Fraction, string or float (a float by its decimal text: 0.1 is 1/10)."""
    return Fr(str(x)) if isinstance(x, float) else Fr(x)


def make_world(order, ggate, rate, phi, conv):
    gates = []
    for q in (A, B):
        pre = ORDERS[order].get(q)
        gates.append(Gate('AND', pre, rat(rate)) if pre else Gate('NONE', (), rat(rate)))
    kind, pre = GGATES[ggate]
    gates.append(Gate(kind, pre, rat(rate)))
    return World(3, gates, forget=[rat(phi)] * 3 if phi else None, name=f'{order}|{ggate}')


def table(world, conv):
    """T[s][q] = [(u, p)] for all 8 states (the kernel's step), as numbers of type conv."""
    return {s: {q: [(u, conv(p)) for u, p in world.step(s, q).items() if p] for q in range(3)} for s in range(8)}


class Problem:
    def __init__(self, decision, a_probe, a_teach, phi=0, slip=0, guess=0, init='empty', exact=False,
                 topologies=None, prior=None):
        self.conv = (lambda x: rat(x)) if exact else (lambda x: float(rat(x)))
        c = self.conv
        self.zero, self.one = c(0), c(1)
        self.decision = decision
        self.D = DECISIONS[decision]
        self.topos = topologies or TOPOLOGIES
        self.Tp, self.Tt, self.feas = [], [], []
        for o, gg in self.topos:
            wp = make_world(o, gg, a_probe, phi, c)
            wt = make_world(o, gg, a_teach, phi, c)
            self.Tp.append(table(wp, c))
            self.Tt.append(table(wt, c))
            self.feas.append(sorted(make_world(o, gg, 1, 0, c).space().states))
        sl, gu = c(slip), c(guess)
        self.pc = [[(1 - sl) if s >> q & 1 else gu for s in range(8)] for q in range(3)]
        # ROUTE loss table: P(G not mastered after the plan) from each state, per topology
        self.route = []
        for h in range(len(self.topos)):
            per = {}
            for s in range(8):
                row = []
                for x, y in PLANS:
                    dist = {s: self.one}
                    for q in (x, y):
                        nd = {}
                        for t, p in dist.items():
                            for u, pu in self.Tt[h][t][q]:
                                nd[u] = nd.get(u, self.zero) + p * pu
                        dist = nd
                    row.append(sum((p for t, p in dist.items() if not t >> G & 1), self.zero))
                per[s] = row
            self.route.append(per)
        ph = prior or [Fr(1, len(self.topos))] * len(self.topos)
        self.b0, self.s0 = {}, {}
        for h in range(len(self.topos)):
            starts = [0] if init == 'empty' else self.feas[h]
            for s in starts:
                m = c(Fr(ph[h]) / len(starts))
                self.b0[(h, s, s)] = m
                self.s0[(h, s)] = m

    # ---------------------------------------------------------------- losses
    def loss(self, d, h, s0, s):
        if self.decision == 'CLAIM_NOW':
            return self.one if (d == 1) != bool(s >> G & 1) else self.zero
        if self.decision == 'CLAIM_PRIOR':
            return self.one if (d == 1) != bool(s0 >> G & 1) else self.zero
        return self.route[h][s][d]

    def expected(self, b, d):
        return sum((m * self.loss(d, h, s0, s) for (h, s0, s), m in b.items()), self.zero)

    def best_aware(self, b):
        vals = [self.expected(b, d) for d in range(len(self.D))]
        v = min(vals)
        return v, vals.index(v)

    def best_static(self, bs):
        vals = [sum((m * self.loss(d, h, s0, s0) for (h, s0), m in bs.items()), self.zero) for d in range(len(self.D))]
        v = min(vals)
        return v, vals.index(v)

    def cls(self, h, s0, s):
        vals = [self.loss(d, h, s0, s) for d in range(len(self.D))]
        return vals.index(min(vals))

    def optset(self, h, s0, s):
        vals = [self.loss(d, h, s0, s) for d in range(len(self.D))]
        v = min(vals)
        return frozenset(i for i, x in enumerate(vals) if x == v)

    # ---------------------------------------------------------------- updates
    def aware(self, b, q, r):
        out = {}
        for (h, s0, s), m in b.items():
            c = self.pc[q][s]
            pr = c if r else 1 - c
            if not pr:
                continue
            for u, pu in self.Tp[h][s][q]:
                k = (h, s0, u)
                out[k] = out.get(k, self.zero) + m * pr * pu
        return out

    def static(self, bs, q, r):
        out = {}
        for (h, s0), m in bs.items():
            c = self.pc[q][s0]
            pr = c if r else 1 - c
            if pr:
                out[(h, s0)] = m * pr
        return out


def mass(b):
    return sum(b.values()) if b else 0


def W_ec2(masses_by_class):
    M = sum(masses_by_class.values())
    return (M * M - sum(v * v for v in masses_by_class.values())) / 2


def ec2_weight_aware(P, b):
    cl = {}
    for (h, s0, s), m in b.items():
        c = P.cls(h, s0, s)
        cl[c] = cl.get(c, 0) + m
    return W_ec2(cl)


def ec2_weight_static(P, bs):
    cl = {}
    for (h, s0), m in bs.items():
        c = P.cls(h, s0, s0)
        cl[c] = cl.get(c, 0) + m
    return W_ec2(cl)


def topo_entropy(bs):
    M = float(mass(bs))
    if M <= 0:
        return 0.0
    t = {}
    for (h, s0), m in bs.items():
        t[h] = t.get(h, 0.0) + float(m)
    return -sum((v / M) * math.log2(v / M) for v in t.values() if v > 0)


# ---------------------------------------------------------------- probe-choice rules
def choose(P, rule, b, bs, allowed=(0, 1, 2)):
    """Index of the probe a greedy rule picks (ties to the first skill). rule in
    EVSI-aware, EC2-aware, EVSI-static, EC2-static, ENT-static."""
    scores = []
    for q in allowed:
        if rule == 'EVSI-aware':
            sc = sum(P.best_aware(P.aware(b, q, r))[0] for r in (0, 1))
        elif rule == 'EC2-aware':
            sc = 0
            for r in (0, 1):
                br = P.aware(b, q, r)
                sc += mass(br) * ec2_weight_aware(P, br)
        elif rule == 'EVSI-static':
            sc = sum(P.best_static(P.static(bs, q, r))[0] for r in (0, 1))
        elif rule == 'EC2-static':
            sc = 0
            for r in (0, 1):
                br = P.static(bs, q, r)
                sc += mass(br) * ec2_weight_static(P, br)
        elif rule == 'ENT-static':
            sc = sum(float(mass(P.static(bs, q, r))) * topo_entropy(P.static(bs, q, r)) for r in (0, 1))
        else:
            raise ValueError(rule)
        scores.append((float(sc), q))
    return min(scores)[1]


POLICIES = ['OPT', 'EVSI-aware', 'EC2-aware', 'EVSI-static', 'EC2-static', 'ENT-static', 'EC2-static+aware',
            'RANDOM-aware']


def budget_value(P, policy, k, norepeat=False):
    """Exact expected terminal loss of `policy` with k probes, plus diagnostics. norepeat: each skill at most once
    (k <= 3), the menu of the guarantee-transfer proposition (README, P4)."""
    allow = (lambda used: tuple(q for q in range(3) if q not in used)) if norepeat else (lambda used: (0, 1, 2))
    stats = {'contradiction': P.zero, 'repeat_probes': P.zero, 'first': None}
    if policy == 'OPT':
        memo = {}

        def V(b, t, used):
            if t == k:
                return P.best_aware(b)[0], None
            key = (t, used, tuple(sorted(b.items())))
            if key in memo:
                return memo[key]
            best = None
            for q in allow(used):
                v = sum(V(P.aware(b, q, r), t + 1, used | {q})[0] for r in (0, 1))
                if best is None or v < best[0] - (0 if isinstance(v, Fr) else 1e-12):
                    best = (v, q)
            memo[key] = best
            return best
        v, q = V(P.b0, 0, frozenset())
        stats['first'] = NAMES[q]
        return v, stats
    if policy == 'RANDOM-aware':
        def R(b, t, used):
            if t == k:
                return P.best_aware(b)[0]
            acts = allow(used)
            return sum(R(P.aware(b, q, r), t + 1, used | {q}) for q in acts for r in (0, 1)) / len(acts)
        return R(P.b0, 0, frozenset()), stats
    rule = policy.replace('+aware', '')
    read_static = policy.endswith('-static')
    prior_dec = P.best_static(P.s0)[1]

    def visit(b, bs, t, used):
        M = mass(b)
        if not M:
            return P.zero
        if t == k:
            if read_static:
                if not mass(bs):
                    stats['contradiction'] += M
                    d = prior_dec
                else:
                    d = P.best_static(bs)[1]
            else:
                d = P.best_aware(b)[1]
            return P.expected(b, d)
        acts = allow(used)
        if bs and mass(bs):
            q = choose(P, rule, b, bs, acts)
        else:
            q = acts[0] if rule.endswith('static') else choose(P, rule, b, bs, acts)
        if t == 0:
            stats['first'] = NAMES[q]
        if q in used:
            stats['repeat_probes'] += M
        tot = P.zero
        for r in (0, 1):
            tot += visit(P.aware(b, q, r), P.static(bs, q, r), t + 1, used | {q})
        return tot
    return visit(P.b0, P.s0, 0, frozenset()), stats


# ---------------------------------------------------------------- certainty objective (noise-free)
def certain_aware(P, b):
    sets = [P.optset(h, s0, s) for (h, s0, s), m in b.items() if m]
    inter = frozenset.intersection(*sets) if sets else frozenset()
    return min(inter) if inter else None


def certain_static(P, bs):
    sets = [P.optset(h, s0, s0) for (h, s0), m in bs.items() if m]
    inter = frozenset.intersection(*sets) if sets else frozenset()
    return min(inter) if inter else None


def certainty_value(P, policy, K):
    """Expected probes to a certain decision (cap K; an uncertain stop at K counts K and is reported), the
    probability of stopping uncertain, and the expected loss of the stopping decision (its error)."""
    one = P.one
    if policy == 'OPT':
        memo = {}

        def C(b, t):
            M = mass(b)
            if certain_aware(P, b) is not None:
                return P.zero, P.zero
            if t == K:
                return P.zero, M        # (cost so far added by caller, uncertain mass)
            key = (t, tuple(sorted(b.items())))
            if key in memo:
                return memo[key]
            best = None
            for q in range(3):
                c, u = M, P.zero
                for r in (0, 1):
                    br = P.aware(b, q, r)
                    if mass(br):
                        cc, uu = C(br, t + 1)
                        c += cc
                        u += uu
                # lexicographic: least uncertain mass at the cap, then least cost
                if best is None or (u, c) < best:
                    best = (u, c)
            memo[key] = (best[1], best[0])
            return memo[key]
        c, u = C(P.b0, 0)
        return {'cost': c, 'uncertain': u, 'error': P.zero}
    rule = policy.replace('+aware', '')
    read_static = policy.endswith('-static')
    out = {'cost': P.zero, 'uncertain': P.zero, 'error': P.zero, 'contradiction': P.zero}

    def visit(b, bs, t):
        M = mass(b)
        if not M:
            return
        if read_static:
            if not mass(bs):
                out['contradiction'] += M
                d = P.best_static(P.s0)[1]
                out['error'] += sum((m for (h, s0, s), m in b.items() if d not in P.optset(h, s0, s)), P.zero)
                return
            d = certain_static(P, bs)
        else:
            d = certain_aware(P, b)
        if d is not None:
            out['error'] += sum((m for (h, s0, s), m in b.items() if d not in P.optset(h, s0, s)), P.zero)
            return
        if t == K:
            out['uncertain'] += M
            return
        q = choose(P, rule, b, bs)
        out['cost'] += M
        for r in (0, 1):
            visit(P.aware(b, q, r), P.static(bs, q, r), t + 1)
    visit(P.b0, P.s0, 0)
    return out
