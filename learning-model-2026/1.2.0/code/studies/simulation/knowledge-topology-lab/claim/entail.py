"""KTL-CLAIM entailment check: is a claim entailed by the observations and the assumptions, or is there a counterexample?

Reads no corpus. A claim is ENTAILED (conditionally, on the stated assumptions) iff

    observations AND assumptions AND NOT claim

is UNSAT; when it is SAT the solver returns a counterexample world (a law on the finite world set that matches every
observation, meets every assumption and makes the claim false). Unknown or a solver failure is ABSTAIN, never a pass.
(Scope follow-on, lab D: "SAT: witness; UNSAT: conditional entailment only; unknown/weak bounds: abstain".)

THE FINITE MODEL. A world is a tuple of binary potential responses over named cells (e.g. success unaided on the
familiar task at delay 1). A law is a probability vector over the 2^k worlds. Every constraint is linear in the law:
  observations  {event or cell set: exact probability}, or a full outcome law on a block of cells (every sign pattern),
                as a reading reports it;
  assumptions   a support restriction (worlds an assumption rules out, e.g. "help never hurts": aided >= unaided) or a
                linear inequality;
  claim         P(event) >= theta (a probabilistic claim) or "event holds on every world in the support" (theta = 1,
                a deterministic claim).
NOT claim is P(event) < theta. The check is exact:
  1. Z3 (linear real arithmetic over rationals) decides obs AND assump AND P(event) < theta: sat with a model, or unsat.
  2. Z3's Optimize gives the exact identified interval [min, max] of P(event) over every compatible law (an LP; exact
     rational optimum).
  3. The witness is re-verified in Fractions, independently of Z3: every observation equality and assumption checked
     exactly, the claim's probability computed and compared with theta.
  4. scipy's HiGHS LP recomputes [min, max] in floats as a second solver; disagreement beyond 1e-9 is ABSTAIN.
Labels: the interval and the verdict are SOLVER-PROVED-BOUNDED (an exact LP over every law on the stated finite world
set, for these cells and no others); the witness is EXACT-FINITE (verified in rational arithmetic).

WHAT IT DOES NOT DO. It accounts for no sampling or posterior uncertainty: the observations are taken as exact laws.
For a posterior claim, run it at the interval ends of the evidence (or treat the posterior mass as the observation) and
report both. Population extrapolation (LearnerSim premise P6) stays empirical: nothing here can entail it.

    python3 claim/entail.py --self-test     # writes out/claim/entail_selftest.json; the mastery-series lab 01 fixture, and a planted entailed/non-entailed pair
"""
from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction as Fr
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

Pred = Callable[[Dict[str, int]], bool]


def _fr(x) -> Fr:
    if isinstance(x, Fr):
        return x
    if isinstance(x, float):
        return Fr(str(x))
    return Fr(x)


class Model:
    """A finite world set over binary cells, with linear observations and assumptions."""

    def __init__(self, cells: Sequence[str]):
        self.cells = list(cells)
        self.worlds = [dict(zip(self.cells, bits)) for bits in itertools.product((0, 1), repeat=len(self.cells))]
        self.obs: List[Tuple[str, List[int], Fr]] = []        # (name, world indices, probability)
        self.allowed = [True] * len(self.worlds)
        self.assumptions: List[str] = []
        self.ineq: List[Tuple[str, List[Tuple[int, Fr]], Fr]] = []   # (name, coeffs, rhs): sum c_w p_w >= rhs

    def idx(self, pred: Pred) -> List[int]:
        return [i for i, w in enumerate(self.worlds) if pred(w)]

    def observe(self, name: str, pred: Pred, prob) -> "Model":
        self.obs.append((name, self.idx(pred), _fr(prob)))
        return self

    def observe_block(self, name: str, block: Sequence[str], law: Dict[Tuple[int, ...], object]) -> "Model":
        """A full outcome law on a block of cells (every sign pattern), as a joint reading reports it."""
        for signs in itertools.product((0, 1), repeat=len(block)):
            p = law.get(tuple(signs), 0)
            self.observe(f'{name}{signs}', lambda w, s=signs: all(w[c] == v for c, v in zip(block, s)), p)
        return self

    def assume_support(self, name: str, pred: Pred) -> "Model":
        """An assumption that rules out every world where pred is false."""
        self.assumptions.append(name)
        for i, w in enumerate(self.worlds):
            if not pred(w):
                self.allowed[i] = False
        return self

    def assume_ineq(self, name: str, coef: Callable[[Dict[str, int]], object], rhs) -> "Model":
        self.assumptions.append(name)
        self.ineq.append((name, [(i, _fr(coef(w))) for i, w in enumerate(self.worlds) if _fr(coef(w)) != 0], _fr(rhs)))
        return self


def _z3_constraints(m: Model, z3, v):
    cons = [x >= 0 for x in v]
    cons.append(z3.Sum(v) == 1)
    cons += [v[i] == 0 for i, ok in enumerate(m.allowed) if not ok]
    for _, ix, p in m.obs:
        cons.append((z3.Sum([v[i] for i in ix]) if ix else z3.RealVal(0)) == z3.RealVal(str(p)))
    for _, cs, rhs in m.ineq:
        cons.append(z3.Sum([v[i] * z3.RealVal(str(c)) for i, c in cs]) >= z3.RealVal(str(rhs)))
    return cons


def _q(z3val) -> Fr:
    s = str(z3val.as_fraction()) if hasattr(z3val, 'as_fraction') else str(z3val)
    return Fr(s)


def _coefs(m: Model, event) -> List[Tuple[int, Fr]]:
    """An event (predicate) gives coefficient 1 on its worlds; a functional gives its own coefficients."""
    out = []
    for i, w in enumerate(m.worlds):
        c = event(w)
        c = Fr(1) if c is True else Fr(0) if c is False else _fr(c)
        if c != 0:
            out.append((i, c))
    return out


def _obj(z3, v, cs):
    return z3.Sum([v[i] * z3.RealVal(str(c)) for i, c in cs]) if cs else z3.RealVal(0)


def interval(m: Model, event) -> Optional[Tuple[Fr, Fr]]:
    """Exact [min, max] of E[event] (P(event) for a predicate) over every compatible law (Z3 Optimize); None if no law
    is compatible."""
    import z3
    cs = _coefs(m, event)
    out = []
    for sense in ('min', 'max'):
        v = [z3.Real(f'p{i}') for i in range(len(m.worlds))]
        o = z3.Optimize()
        o.add(*_z3_constraints(m, z3, v))
        obj = _obj(z3, v, cs)
        h = o.minimize(obj) if sense == 'min' else o.maximize(obj)
        r = o.check()
        if r == z3.unsat:
            return None
        if r != z3.sat:
            raise RuntimeError(f'Z3 Optimize returned {r}')
        val = o.lower(h) if sense == 'min' else o.upper(h)
        out.append(Fr(str(val)))
    return out[0], out[1]


def interval_lp(m: Model, event: Pred) -> Optional[Tuple[float, float]]:
    """The same interval from scipy's HiGHS (float), the second solver."""
    import numpy as np
    from scipy.optimize import linprog
    n = len(m.worlds)
    A = [np.ones(n)]
    b = [1.0]
    for _, ix, p in m.obs:
        row = np.zeros(n)
        row[ix] = 1
        A.append(row)
        b.append(float(p))
    Aub, bub = [], []
    for _, cs, rhs in m.ineq:
        row = np.zeros(n)
        for i, c in cs:
            row[i] = -float(c)
        Aub.append(row)
        bub.append(-float(rhs))
    c = np.zeros(n)
    for i, cf in _coefs(m, event):
        c[i] = float(cf)
    bounds = [(0, None) if ok else (0, 0) for ok in m.allowed]
    kw = dict(A_eq=np.array(A), b_eq=np.array(b), bounds=bounds, method='highs')
    if Aub:
        kw.update(A_ub=np.array(Aub), b_ub=np.array(bub))
    lo = linprog(c, **kw)
    hi = linprog(-c, **kw)
    if not (lo.success and hi.success):
        return None
    return float(lo.fun), float(-hi.fun)


def verify(m: Model, law: Sequence[Fr], event: Pred) -> Dict:
    """Check a law exactly in Fractions: nonnegative, total 1, support, every observation and inequality."""
    fails = []
    if any(p < 0 for p in law):
        fails.append('negative mass')
    if sum(law) != 1:
        fails.append(f'total {sum(law)}')
    fails += [f'mass on excluded world {m.worlds[i]}' for i, ok in enumerate(m.allowed) if not ok and law[i] != 0]
    for name, ix, p in m.obs:
        if sum((law[i] for i in ix), Fr(0)) != p:
            fails.append(f'observation {name}')
    for name, cs, rhs in m.ineq:
        if sum((law[i] * c for i, c in cs), Fr(0)) < rhs:
            fails.append(f'assumption {name}')
    return {'ok': not fails, 'fails': fails, 'p_event': sum((law[i] * c for i, c in _coefs(m, event)), Fr(0))}


def check(m: Model, event, theta, name: str = 'claim') -> Dict:
    """Decide obs AND assumptions AND NOT(E[event] >= theta), E[event] = P(event) for a predicate or a linear functional
    of the law (e.g. an average effect) for a coefficient function. Returns the verdict, the exact interval, the
    witness."""
    import z3
    theta = _fr(theta)
    cs = _coefs(m, event)
    v = [z3.Real(f'p{i}') for i in range(len(m.worlds))]
    s = z3.Solver()
    s.add(*_z3_constraints(m, z3, v))
    base = s.check()
    res = {'claim': name, 'theta': str(theta), 'cells': m.cells, 'assumptions': list(m.assumptions),
           'observations': [o[0] for o in m.obs]}
    if base == z3.unsat:
        res.update(verdict='ABSTAIN: OBSERVATIONS AND ASSUMPTIONS ARE INCONSISTENT', status='inconsistent')
        return res
    s.add(_obj(z3, v, cs) < z3.RealVal(str(theta)))
    r = s.check()
    iv = interval(m, event)
    lp = interval_lp(m, event)
    res['interval'] = [str(iv[0]), str(iv[1])] if iv else None
    res['interval_float'] = [float(iv[0]), float(iv[1])] if iv else None
    res['interval_highs'] = list(lp) if lp else None
    agree = bool(iv and lp and abs(float(iv[0]) - lp[0]) < 1e-9 and abs(float(iv[1]) - lp[1]) < 1e-9)
    res['solvers_agree'] = agree
    if r == z3.unsat:
        consistent = iv is not None and iv[0] >= theta
        res.update(status='unsat', verdict='ENTAILED (CONDITIONAL ON THE ASSUMPTIONS)' if (agree and consistent)
                   else 'ABSTAIN: SOLVERS DISAGREE')
    elif r == z3.sat:
        mod = s.model()
        law = [Fr(str(mod.eval(x, model_completion=True).as_fraction())) for x in v]
        ver = verify(m, law, event)
        ok = ver['ok'] and ver['p_event'] < theta and agree and iv[0] < theta
        res.update(status='sat', verdict='NOT ENTAILED: COUNTEREXAMPLE WORLD' if ok else 'ABSTAIN: WITNESS FAILED',
                   witness={'law': {''.join(str(m.worlds[i][c]) for c in m.cells): str(p)
                                    for i, p in enumerate(law) if p != 0},
                            'p_event': str(ver['p_event']), 'verified_exact': ver['ok'], 'fails': ver['fails']})
        # the low-mastery extreme world: the law attaining the interval's minimum, from the same solver
        res['min_world_note'] = 'interval[0] is the smallest P(event) any compatible law gives'
    else:
        res.update(status=str(r), verdict='ABSTAIN: SOLVER UNKNOWN')
    res['label'] = {'verdict_and_interval': 'SOLVER-PROVED-BOUNDED (exact LP over every law on these cells)',
                    'witness': 'EXACT-FINITE (re-verified in rational arithmetic)'}
    return res


# --------------------------------------------------------------------------------------------- the lab 01 fixture
MASTERY01_CELLS = ['F_d1', 'F_d2', 'N_d1', 'N_d2', 'F_now', 'F_aided']
MASTERY01_P = [Fr(9, 10)] * 4 + [Fr(19, 20), Fr(49, 50)]


def mastery01_model(menu: str) -> Model:
    """Mastery series lab 01: four target cells (familiar/novel context x two delays), unassisted; observed laws on
    blocks of cells taken from a product reference law (synthetic, as in the lab). menu: marginals, all_pairs,
    within_context_pairs, full_joint."""
    m = Model(MASTERY01_CELLS)
    p = dict(zip(MASTERY01_CELLS, MASTERY01_P))
    blocks = [('F_now',), ('F_aided',)] + [(c,) for c in MASTERY01_CELLS[:4]]
    tgt = MASTERY01_CELLS[:4]
    if menu == 'all_pairs':
        blocks += list(itertools.combinations(tgt, 2))
    elif menu == 'within_context_pairs':
        blocks += [('F_d1', 'F_d2'), ('N_d1', 'N_d2')]
    elif menu == 'full_joint':
        blocks += [tuple(tgt)]
    for blk in blocks:
        law = {}
        for signs in itertools.product((0, 1), repeat=len(blk)):
            q = Fr(1)
            for c, sgn in zip(blk, signs):
                q *= p[c] if sgn else 1 - p[c]
            law[signs] = q
        m.observe_block('obs' + '/'.join(blk), blk, law)
    return m


def joint_event(w):
    return all(w[c] for c in MASTERY01_CELLS[:4])


def self_test(verbose=True) -> Dict:
    """Reproduces lab 01's intervals in exact arithmetic and checks the engine on a planted pair."""
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    ref = json.load(open(os.path.join(here, '..', '..', '..', '..', 'docs', 'notes',
                                      'knowledge-topology-lab-mastery-series', '01_claims.json')))
    out, fails = {}, []
    menus = {'marginals': 'all_target_marginals', 'within_context_pairs': 'within_context_pairs',
             'all_pairs': 'all_pairs', 'full_joint': 'full_joint'}
    for menu, refkey in menus.items():
        r = check(mastery01_model(menu), joint_event, Fr(13, 20), f'joint four-cell claim >= .65 from {menu}')
        out[menu] = r
        lo, hi = ref['bounds'][refkey]['lo'], ref['bounds'][refkey]['hi']
        if abs(r['interval_float'][0] - lo) > 1e-8 or abs(r['interval_float'][1] - hi) > 1e-8:
            fails.append(f'{menu}: interval {r["interval_float"]} vs lab 01 [{lo}, {hi}]')
    # expected verdicts at .65: marginals and pairs do not entail (min .60, .63...); the full joint does (.6561)
    exp = {'marginals': 'NOT', 'within_context_pairs': 'NOT', 'all_pairs': 'NOT', 'full_joint': 'ENTAILED'}
    for k, e in exp.items():
        if not out[k]['verdict'].startswith(e):
            fails.append(f'{k}: verdict {out[k]["verdict"]}, expected {e}')
    # the check must be able to fail and to pass on a planted pair (every floor check fails on some input):
    m = Model(['a', 'b']).observe('a', lambda w: w['a'] == 1, Fr(1, 2))
    planted_not = check(m, lambda w: w['a'] == 1 and w['b'] == 1, Fr(1, 4), 'P(a and b) >= 1/4 from P(a) only')
    m2 = Model(['a', 'b']).observe('a', lambda w: w['a'] == 1, Fr(1, 2)).assume_support('b >= a', lambda w: w['b'] >= w['a'])
    planted_yes = check(m2, lambda w: w['a'] == 1 and w['b'] == 1, Fr(1, 2), 'P(a and b) >= 1/2 when b >= a')
    if not planted_not['verdict'].startswith('NOT'):
        fails.append('planted non-entailed claim was not refuted')
    if not planted_yes['verdict'].startswith('ENTAILED'):
        fails.append('planted entailed claim was not entailed')
    res = {'fixtures': out, 'planted': {'not_entailed': planted_not, 'entailed': planted_yes},
           'pass': not fails, 'fails': fails}
    if verbose:
        for k, r in out.items():
            print(f'{k:22s} {r["interval"]} {r["verdict"]}')
        print('planted:', planted_not['verdict'], '|', planted_yes['verdict'])
        print('SELF-TEST', 'PASS' if not fails else 'FAIL', fails)
    return res


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        import os
        r = self_test()
        out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'claim', 'entail_selftest.json')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w') as f:
            json.dump(r, f, indent=1, sort_keys=True, default=str)
        sys.exit(0 if r['pass'] else 1)
    print(__doc__)
