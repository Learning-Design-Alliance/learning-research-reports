"""KTL-DX formal screen: where the greedy decision-region guarantee survives state-changing probes, and where it breaks.

Reads no corpus. Three parts, each labelled in out/dx_screen.json:

S1 (SYMBOLIC, SymPy). Lemma L1, observation-law invariance. Premises: P1 a probe's response is read before the attempt
   acts; P2 an attempt changes only the attempted skill; P3 no forgetting; P4 no skill is probed twice. Claim: for
   every probe sequence obeying P4, the joint law of (responses, topology, s0) is the same whether or not the probes
   act on the learner. Checked as a polynomial identity in (a, slip, guess) for all 15 topologies, every feasible s0
   and every non-repeating sequence of length 1-3 (15 sequences). Each premise is then dropped once and a sequence
   whose law differs is printed (the difference polynomial): a repeated probe (P4), forgetting phi (P3).
   Proof for all n (prose, README): the response to the t-th probe, on skill q, depends on the state only through
   s_t[q]; by P2-P4 no earlier step touched q, so s_t[q] = s0[q]; induction on t.
S2 (EXACT-FINITE). Proposition P (guarantee transfer). Under P1-P4 and P5 (the decision's loss depends on
   (topology, s0) only: a placement claim), the posterior over (topology, s0) and the terminal Bayes decision are the
   same in the dynamic and static problems, so any static policy (EC2's greedy rule included) has the same value in
   both, and EC2's bound (golovin-2010) carries over verbatim. Checked: every node of every non-repeating probe tree
   (k <= 3) has equal posteriors, and every policy's value is equal across a_probe 0, 1/2, 1. Each of P3, P4 and P5
   is dropped once and the largest static-minus-aware gap reported (a nonzero gap shows the premise is needed on this
   family).
S3 (SYMBOLIC + SOLVER-PROVED-BOUNDED, Z3). The one-probe claim. A learner whose goal G is open (eligible) and mastered
   at the start with probability p; one probe of G (slip s, guess g), which teaches G with rate a; the engine certifies
   "G mastered now" or not. Regret of the static reading (decides as if the probe changed nothing) against the aware
   reading, as an exact piecewise polynomial; Z3 (nonlinear real arithmetic) bounds its maximum over boxes:
   Z1 a in [0, 1], s, g in [0, 1/5]: maximum 1 (attained at p 0, a 1: the probe teaches, the static reading never
      certifies);
   Z2 a in [0, 1/2]: the maximum, by bisection to 1e-4 (UNSAT above, SAT below);
   Z3 a = 0 (measurement): UNSAT for any regret > 0 (the control).
Run from the lab folder: python3 dx/dx_screen.py (about a minute).
"""
import json
import os
import sys
from fractions import Fraction as Fr
from itertools import permutations

import sympy as sp
import z3

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dx_core import (Problem, POLICIES, TOPOLOGIES, ORDERS, GGATES, budget_value, mass)  # noqa: E402

A, B, G = 0, 1, 2
a, s, g, phi = sp.symbols('a s g phi', nonnegative=True)


def gate_open(topo, q, st):
    order, gg = topo
    if q in (A, B):
        pre = ORDERS[order].get(q)
        return not pre or all(st >> x & 1 for x in pre)
    kind, pre = GGATES[gg]
    if kind == 'NONE':
        return True
    if kind == 'AND':
        return all(st >> x & 1 for x in pre)
    return any(st >> x & 1 for x in pre)


def feasible(topo):
    seen, todo = {0}, [0]
    while todo:
        st = todo.pop()
        for q in range(3):
            if not st >> q & 1 and gate_open(topo, q, st):
                u = st | 1 << q
                if u not in seen:
                    seen.add(u)
                    todo.append(u)
    return sorted(seen)


def sym_law(topo, s0, seq, acts, forget):
    """{response tuple: probability} for a probe sequence, symbolic; acts: probes teach with rate a; forget: phi."""
    front = {(s0, ()): sp.Integer(1)}
    for q in seq:
        nxt = {}
        for (st, rs), p in front.items():
            c = (1 - s) if st >> q & 1 else g
            for r, pr in ((1, c), (0, 1 - c)):
                pre = {st: sp.Integer(1)}
                if acts and not st >> q & 1 and gate_open(topo, q, st):
                    pre = {st | 1 << q: a, st: 1 - a}
                for u, pu in pre.items():
                    dist = {u: sp.Integer(1)}
                    if forget:
                        for x in range(3):
                            if u >> x & 1:
                                nd = {}
                                for v, pv in dist.items():
                                    nd[v] = nd.get(v, 0) + pv * (1 - phi)
                                    w = v & ~(1 << x)
                                    nd[w] = nd.get(w, 0) + pv * phi
                                dist = nd
                    for v, pv in dist.items():
                        k = (v, rs + (r,))
                        nxt[k] = nxt.get(k, 0) + p * pr * pu * pv
        front = nxt
    out = {}
    for (st, rs), p in front.items():
        out[rs] = out.get(rs, 0) + p
    return out


def s1():
    seqs = [p for k in (1, 2, 3) for p in permutations(range(3), k)]
    checked, bad = 0, []
    for topo in TOPOLOGIES:
        for s0 in feasible(topo):
            for seq in seqs:
                L1, L0 = sym_law(topo, s0, seq, True, False), sym_law(topo, s0, seq, False, False)
                for r in set(L1) | set(L0):
                    if sp.expand(L1.get(r, 0) - L0.get(r, 0)) != 0:
                        bad.append([topo, s0, seq, r])
                checked += 1
    # premise dropped: a repeated probe (P4) and forgetting (P3)
    t = ('free', 'NONE')
    rep = {str(r): str(sp.factor(sp.expand(v - sym_law(t, 0, (G, G), False, False).get(r, 0))))
           for r, v in sym_law(t, 0, (G, G), True, False).items()}
    fl1, fl0 = sym_law(t, 0b011, (A, B), True, True), sym_law(t, 0b011, (A, B), False, False)
    fgt = {str(r): str(sp.factor(sp.expand(fl1.get(r, 0) - fl0.get(r, 0)))) for r in set(fl1) | set(fl0)}
    return {'label': 'SYMBOLIC', 'lemma': 'L1: under P1-P4 the response law is the same whether or not probes act',
            'cases_checked (topology, s0, non-repeating sequence)': checked, 'identity_failures': bad,
            'holds': not bad,
            'drop_P4_repeat (free|NONE, s0 empty, probes G,G): law(acting) - law(measurement)': rep,
            'drop_P3_forgetting (free|NONE, s0 {A,B}, probes A,B, phi): law(acting) - law(measurement)': fgt}


def post_marg(b):
    out = {}
    for (h, s0, st), m in b.items():
        out[(h, s0)] = out.get((h, s0), 0) + m
    return out


def tree_equal(P, k):
    """Every node of every non-repeating probe tree: aware posterior over (h, s0) == static posterior (exact)."""
    nodes, bad = 0, 0

    def walk(b, bs, used, t):
        nonlocal nodes, bad
        nodes += 1
        if post_marg(b) != {x: m for x, m in bs.items() if m}:
            bad += 1
        if t == k:
            return
        for q in range(3):
            if q in used:
                continue
            for r in (0, 1):
                b2, bs2 = P.aware(b, q, r), P.static(bs, q, r)
                if mass(b2) or mass(bs2):
                    walk(b2, bs2, used | {q}, t + 1)
    walk(P.b0, P.s0, frozenset(), 0)
    return nodes, bad


def s2():
    noise = [('0', '0'), ('1/10', '1/10'), ('1/5', '1/5')]
    res = {'label': 'EXACT-FINITE', 'proposition': 'P: under P1-P5 every static policy has the same value with and '
           'without state-changing probes, so EC2\'s guarantee transfers', 'P1-P5 holds': {}, 'premise dropped': {}}
    nodes = bad = 0
    eq_fail = []
    for sl, gu in noise:
        for k in (1, 2, 3):
            vals = {}
            for ap in ('0', '1/2', '1'):
                P = Problem('CLAIM_PRIOR', ap, '1', slip=sl, guess=gu, init='feasible', exact=True)
                n, bb = tree_equal(P, k)
                nodes += n
                bad += bb
                vals[ap] = {pol: budget_value(P, pol, k, norepeat=True)[0] for pol in POLICIES}
            for pol in POLICIES:
                if not (vals['0'][pol] == vals['1/2'][pol] == vals['1'][pol]):
                    eq_fail.append([sl, gu, k, pol])
            for r in ('EVSI', 'EC2'):
                for ap in vals:
                    if vals[ap][f'{r}-static'] != vals[ap][f'{r}-aware']:
                        eq_fail.append([sl, gu, k, ap, r, 'static != aware'])
    res['P1-P5 holds'] = {'tree_nodes_checked': nodes, 'nodes_posterior_differs': bad,
                          'policy_values_differ_across_a_probe': eq_fail, 'holds': bad == 0 and not eq_fail}

    def gap(dec, phi_, norep, rules=('EVSI', 'EC2')):
        worst = (Fr(0), None)
        for sl, gu in noise:
            for k in (1, 2, 3):
                P = Problem(dec, '1', '1', phi=phi_, slip=sl, guess=gu, init='feasible', exact=True)
                for r in rules:
                    d = budget_value(P, f'{r}-static', k, norepeat=norep)[0] - budget_value(P, f'{r}-aware', k, norepeat=norep)[0]
                    if d > worst[0]:
                        worst = (d, {'rule': r, 'slip': sl, 'guess': gu, 'k': k})
        return {'max_static_minus_aware': str(worst[0]), 'float': float(worst[0]), 'at': worst[1]}
    res['premise dropped'] = {
        'P5 (CLAIM_NOW: the claim is about the state now), P1-P4 kept': gap('CLAIM_NOW', '0', True),
        'P5 (ROUTE: a plan from the state now), P1-P4 kept': gap('ROUTE', '0', True),
        'P3 (forgetting phi 1/10), CLAIM_PRIOR, no repeats': gap('CLAIM_PRIOR', '1/10', True),
        'P4 (repeats allowed), CLAIM_PRIOR, phi 0': gap('CLAIM_PRIOR', '0', False)}
    return res


def s3():
    p, aa, ss, gg = sp.symbols('p a s g')
    # joint P(r, m0, m1): m0 mastery at start, m1 after the probe (G open)
    J = {}
    for m0, pm in ((1, p), (0, 1 - p)):
        for r in (0, 1):
            pr = ((1 - ss) if m0 else gg) if r else (ss if m0 else 1 - gg)
            if m0:
                J[(r, 1, 1)] = J.get((r, 1, 1), 0) + pm * pr
            else:
                J[(r, 0, 1)] = J.get((r, 0, 1), 0) + pm * pr * aa
                J[(r, 0, 0)] = J.get((r, 0, 0), 0) + pm * pr * (1 - aa)
    terms = {}
    for r in (0, 1):
        st1 = sum(v for (rr, m0, m1), v in J.items() if rr == r and m0 == 1)
        st0 = sum(v for (rr, m0, m1), v in J.items() if rr == r and m0 == 0)
        aw1 = sum(v for (rr, m0, m1), v in J.items() if rr == r and m1 == 1)
        aw0 = sum(v for (rr, m0, m1), v in J.items() if rr == r and m1 == 0)
        terms[r] = [sp.expand(x) for x in (st1, st0, aw1, aw0)]
    closed = {str(r): {'static_certify_iff': f'{t[0]} > {t[1]}', 'aware_certify_iff': f'{t[2]} > {t[3]}',
                       'regret_if_readings_differ': f'|{sp.factor(t[2] - t[3])}|'} for r, t in terms.items()}

    zp, za, zs, zg = z3.Reals('p a s g')
    env = {p: zp, aa: za, ss: zs, gg: zg}

    def toz(e):
        return eval(sp.sstr(e).replace('^', '**'), {}, {'p': zp, 'a': za, 's': zs, 'g': zg})

    reg = 0
    for r, t in terms.items():
        st1, st0, aw1, aw0 = (toz(x) for x in t)
        cs, ca = st1 > st0, aw1 > aw0
        diff = z3.If(aw1 - aw0 >= 0, aw1 - aw0, aw0 - aw1)
        reg = reg + z3.If(cs != ca, diff, 0)

    def box(amax, afix=None):
        c = [zp >= 0, zp <= 1, zs >= 0, zs <= Fr(1, 5), zg >= 0, zg <= Fr(1, 5)]
        c += [za == afix] if afix is not None else [za >= 0, za <= amax]
        return c

    def sat(cons):
        so = z3.Solver()
        so.set('timeout', 60000)
        so.add(*cons)
        r = so.check()
        return str(r), (so.model() if r == z3.sat else None)

    out = {'label': 'SYMBOLIC (closed forms) + SOLVER-PROVED-BOUNDED (Z3 nonlinear real arithmetic, on the stated box)',
           'closed_forms': closed}
    r1, m1 = sat(box(1) + [reg >= 1])
    r1b, _ = sat(box(1) + [reg > 1])
    out['Z1 a in [0,1], s,g in [0,1/5]'] = {'regret >= 1': r1, 'regret > 1': r1b,
                                             'witness': {str(d): str(m1[d]) for d in m1} if m1 else None,
                                             'max_regret': '1' if r1 == 'sat' and r1b == 'unsat' else 'undetermined'}
    lo, hi = Fr(0), Fr(1)
    wit = None
    for _ in range(14):
        mid = (lo + hi) / 2
        r, m = sat(box(Fr(1, 2)) + [reg >= mid])
        if r == 'sat':
            lo, wit = mid, m
        elif r == 'unsat':
            hi = mid
        else:
            break
    out['Z2 a in [0,1/2], s,g in [0,1/5]'] = {
        'max_regret_in': [str(lo), str(hi)], 'max_regret_lo_float': float(lo), 'max_regret_hi_float': float(hi),
        'witness_at_lo': {str(d): str(wit[d]) for d in wit} if wit else None}
    r3, _ = sat(box(0, afix=0) + [reg > 0])
    out['Z3 a = 0 (measurement), s,g in [0,1/5]'] = {'regret > 0': r3, 'max_regret': '0' if r3 == 'unsat' else 'undetermined'}
    out['z3_version'] = z3.get_version_string()
    return out


def main():
    res = {'S1_lemma_L1': s1(), 'S2_proposition_P': s2(), 'S3_one_probe_claim': s3(),
           'tools': {'sympy': sp.__version__, 'z3': z3.get_version_string()}}
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'dx_screen.json'), 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ('closed_forms',)} for k, v in res.items()
                      if k != 'tools'}, indent=1, default=str)[:6000])


if __name__ == '__main__':
    main()
