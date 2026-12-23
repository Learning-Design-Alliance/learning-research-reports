"""KTL-DX (d): do pilot 04's M(n) and pilot 02's n(n+1)/2 extend as design minima when probes change the learner?

Reads no corpus. Both pilot bounds already concern state-changing offers: an arm of pilot 04 is a practice sequence (each
offer acquires its skill if feasible), and pilot 02's teacher reaches mastery by offering. What they assume is
DETERMINISTIC acquisition, and (pilot 04) a fresh learner per arm. This script asks what survives acquisition at rate a.

B1 (EXACT-FINITE, n <= 5). Pilot 04's witness pairs (F, H) for each canonical arm q (construction copied from
   docs/notes/knowledge-topology-lab-pilot04/general_bound.py, `witness`, `canonical`, `candidates`) are run with
   acquisition at rate a = 1, 1/2 and 1/3, and the exact law of every candidate arm's full acquisition trace is
   computed in both worlds. With a = 1 only arm q separates the pair (pilot 04). With a < 1 other arms separate it too:
   an arm whose extra letters fail to be acquired passes through exactly the state q reaches, so failures act as random
   sub-words. Reported: how many arms separate each pair. The indispensability half of pilot 04's proof needs a = 1.
B2 (EXACT-FINITE, n <= 4; prose proof for the trace channel). The minimum fixed design (fewest distinct arms, any number
   of fresh learners per arm, so each arm's law is known) that certifies a shortest curriculum in every world consistent
   with the baseline, by exhaustive search over arm subsets, for a in {1, 1/2, 1/3} and two channels (the full
   acquisition trace; the goal outcome only). a = 1 reproduces M(n) (3 and 8) on both channels. With a < 1:
   - trace channel: (n - 2)! arms. Lower bound: for each full arrangement sigma of the skills after the first, pilot
     04's witness pair for (sigma, g) is separated only by arms whose restriction to those skills is sigma (reaching
     exactly that state needs them acquired in sigma's order and the first skill not acquired), and an arm has one
     restriction. Upper bound: the arms (a1, sigma, g) for every sigma contain every canonical word as a subsequence,
     and the trace law of an arm gives the deterministic outcome of each of its subsequences (the event "exactly these
     letters acquired, then g acquired" has positive probability iff that subsequence succeeds).
   - goal-only channel: 2 and 4 arms at n = 3, 4 (the canonical words of maximal length; sum over t <= n-2 of t! is a
     conjecture beyond n = 4).
   So with stochastic acquisition the minimum number of ARMS falls below M(n); what grows is the number of LEARNERS.
   One learner with no reset cannot run any of these designs: after one arm its state is no longer empty, and the arms
   are defined from the empty state.
   B2 also tabulates (SYMBOLIC) an upper bound on learners for the canonical M(n)-arm design: an observed success
   proves a successful word (eligibility is monotone), so "shortest observed success" errs only if every replicate of
   the shortest successful canonical arm fails, probability (1 - a^|q|)^r. With r_q = ceil(ln delta / ln(1 - a^|q|))
   learners on arm q every world is certified with error <= delta: N(n, a, delta) = sum of r_q, N(n, 1, delta) = M(n);
   n 2-7, a in {1/2, 3/4, 1}, delta .05. The minimum cohort under a < 1 is not settled here (QUEUE).
B3 (EXACT-FINITE, n <= 4, and a prose proof). Pilot 02's adaptive minimax n(n+1)/2 with exact acquisition feedback.
   With rate a the worst case is unbounded (an eligible offer can fail any number of times), so the bound becomes one
   on expected cost: the sweep policy (offer every unmastered skill in a fixed order, repeat) costs at most
   n(n+1)/(2a) in expectation on every antimatroid (each pass over the j unmastered skills costs at most j and acquires
   an eligible skill with probability >= a), and exactly that on the chain ordered against the sweep. Checked by
   solving the sweep's Markov chain exactly on every antimatroid with n <= 4 for a in {1/2, 3/4, 1}. Whether some
   other policy has a smaller worst-case expectation is not settled here (pilot 02's adversary argument needs
   deterministic acquisition): QUEUE.
Run from the lab folder: python3 dx/dx_bounds.py (under a minute).
"""
import json
import math
import os
from fractions import Fraction as Fr
from itertools import combinations, permutations
from math import factorial

HERE = os.path.dirname(os.path.abspath(__file__))


def members(mask):
    i = 0
    while mask:
        if mask & 1:
            yield i
        mask >>= 1
        i += 1


# ---- pilot 04's construction (general_bound.py), unchanged in substance
def candidates(n):
    m = n - 1
    return [p + (m,) for l in range(m + 1) for p in permutations(range(m), l)]


def canonical(n):
    m = n - 1
    out = []
    for k in range(m):
        for r in range(m - k):
            out.extend(tuple(range(k)) + p + (m,) for p in permutations(range(k + 1, m), r))
    return out


def witness(n, q):
    m = n - 1
    gbit = 1 << m
    S = sum(1 << i for i in q[:-1])
    pivot = next(1 << j for j in range(m) if not (S >> j & 1))
    prefs = {sum(1 << i for i in q[:k]) for k in range(len(q))}
    base = [x for x in range(1 << m) if x & pivot or x & S in prefs]
    F = sum(1 << x for x in base)
    H = F
    for x in base:
        if x & S == S:
            H |= 1 << (x | gbit)
            if x != S:
                F |= 1 << (x | gbit)
    return F, H


def M(n):
    return sum(factorial(t) // factorial(t - r) for t in range(n - 1) for r in range(t + 1))


def trace_law(f, word, a):
    """Exact law of the acquisition trace (tuple of acquired flags) of a word from the empty state, rate a."""
    front = {(0, ()): Fr(1)}
    for i in word:
        nxt = {}
        for (st, tr), p in front.items():
            t = st | 1 << i
            if not st >> i & 1 and f >> t & 1:
                for (u, flag, pu) in ((t, True, a), (st, False, 1 - a)):
                    k = (u, tr + (flag,))
                    nxt[k] = nxt.get(k, 0) + p * pu
            else:
                k = (st, tr + (False,))
                nxt[k] = nxt.get(k, 0) + p
        front = nxt
    out = {}
    for (st, tr), p in front.items():
        if p:
            out[tr] = out.get(tr, 0) + p
    return out


def b1():
    rows = []
    for a in (Fr(1), Fr(1, 2), Fr(1, 3)):
        for n in range(2, 6):
            Q = candidates(n)
            seps = []
            for q in canonical(n):
                F, H = witness(n, q)
                differ = [w for w in Q if trace_law(F, w, a) != trace_law(H, w, a)]
                assert q in differ
                seps.append(len(differ))
            rows.append({'n': n, 'a': str(a), 'canonical_arms': len(seps), 'M(n)': M(n),
                         'pairs_separated_by_q_alone': sum(1 for x in seps if x == 1),
                         'max_arms_separating_a_pair': max(seps)})
    return {'label': 'EXACT-FINITE (n <= 5)', 'rows': rows,
            'a=1 every pair separated by q alone': all(r['pairs_separated_by_q_alone'] == r['canonical_arms']
                                                       for r in rows if r['a'] == '1')}


def N_cohort(n, a, delta):
    tot = 0
    for q in canonical(n):
        if a == 1:
            tot += 1
        else:
            tot += math.ceil(math.log(delta) / math.log(1 - float(a) ** len(q)))
    return tot


def run_det(f, w):
    st = 0
    for i in w:
        t = st | 1 << i
        if f >> t & 1:
            st = t
    return st


def min_design(n, a, channel):
    m = n - 1
    gbit = 1 << m
    worlds = [f for f in antimatroids(n) if all(f >> sum(1 << i for i in range(k)) & 1 for k in range(m + 1))]
    Q = candidates(n)
    opt = []
    for f in worlds:
        succ = [w for w in Q if run_det(f, w) & gbit]
        L = min(len(w) for w in succ)
        opt.append(frozenset(w for w in succ if len(w) == L))

    def key(f, w):
        L = trace_law(f, w, a)
        return sum(p for tr, p in L.items() if tr[-1]) if channel == 'goal' else tuple(sorted(L.items()))
    K = [[key(f, w) for w in Q] for f in worlds]
    for size in range(len(Q) + 1):
        for D in combinations(range(len(Q)), size):
            cls = {}
            for i in range(len(worlds)):
                cls.setdefault(tuple(K[i][j] for j in D), []).append(i)
            if all(frozenset.intersection(*[opt[i] for i in c]) for c in cls.values()):
                return {'n': n, 'a': str(a), 'channel': channel, 'worlds': len(worlds), 'min_arms': size,
                        'a_minimum_design': [''.join('abcdefg'[x] if x < m else 'G' for x in Q[j]) for j in D]}


def b2():
    rows = [min_design(n, a, ch) for n in (3, 4) for a in (Fr(1), Fr(1, 2), Fr(1, 3)) for ch in ('trace', 'goal')]
    for r in rows:
        n = r['n']
        r['M(n)'] = M(n)
        r['(n-2)!'] = factorial(n - 2)
        r['sum_t<=n-2 t!'] = sum(factorial(t) for t in range(n - 1))
    tab = []
    for n in range(2, 8):
        row = {'n': n, 'M(n) arms': M(n), '(n-2)! arms (trace, a<1)': factorial(n - 2)}
        for a in (Fr(1, 2), Fr(3, 4), Fr(1)):
            row[f'canonical design learners, a={a}, delta=.05 (upper bound)'] = N_cohort(n, a, 0.05)
        tab.append(row)
    return {'label': 'EXACT-FINITE (minimum designs, n <= 4) + SYMBOLIC (trace lower and upper bounds; cohort upper bound)',
            'min_designs': rows, 'cohort_upper_bound': tab,
            'formula': 'canonical design: N(n, a, delta) = sum over canonical arms q of ceil(ln delta / ln(1 - a^|q|)); '
                       'N(n, 1, delta) = M(n)'}


def antimatroids(n):
    full = (1 << n) - 1
    sts = list(range(1 << n))
    out = []
    for fam in range(1 << (1 << n)):
        if not (fam & 1 and fam >> full & 1):
            continue
        S = [s for s in sts if fam >> s & 1]
        if any(not fam >> (x | y) & 1 for x in S for y in S):
            continue
        if any(s and not any(fam >> (s ^ (1 << i)) & 1 for i in members(s)) for s in S):
            continue
        out.append(fam)
    return out


def sweep_cost(fam, n, a):
    """Exact expected offers of the sweep policy to full mastery: states (mastered, pointer); solve the linear system."""
    full = (1 << n) - 1
    idx, keys = {}, []
    for st in range(1 << n):
        if fam >> st & 1 and st != full:
            for ptr in range(n):
                idx[(st, ptr)] = len(keys)
                keys.append((st, ptr))
    N = len(keys)
    Mx = [[Fr(0)] * (N + 1) for _ in range(N)]

    def nextptr(st, ptr):
        for d in range(n):
            q = (ptr + d) % n
            if not st >> q & 1:
                return q
        return None
    for (st, ptr), i in idx.items():
        q = nextptr(st, ptr)
        Mx[i][i] += 1
        Mx[i][N] += 1                     # one offer
        nptr = (q + 1) % n
        t = st | 1 << q
        if fam >> t & 1:
            for u, pu in ((t, a), (st, 1 - a)):
                if u != full:
                    Mx[i][idx[(u, nptr)]] -= pu
        else:
            Mx[i][idx[(st, nptr)]] -= 1
    for c in range(N):                    # Gauss-Jordan, exact
        p = next(r for r in range(c, N) if Mx[r][c] != 0)
        Mx[c], Mx[p] = Mx[p], Mx[c]
        pv = Mx[c][c]
        Mx[c] = [x / pv for x in Mx[c]]
        for r in range(N):
            if r != c and Mx[r][c] != 0:
                fct = Mx[r][c]
                Mx[r] = [x - fct * y for x, y in zip(Mx[r], Mx[c])]
    return Mx[idx[(0, 0)]][N]


def b3():
    rows = []
    for n in (2, 3, 4):
        fams = antimatroids(n)
        for a in (Fr(1, 2), Fr(3, 4), Fr(1)):
            costs = [sweep_cost(f, n, a) for f in fams]
            worst = max(costs)
            rows.append({'n': n, 'a': str(a), 'antimatroids': len(fams), 'sweep_worst_expected': str(worst),
                         'n(n+1)/(2a)': str(Fr(n * (n + 1), 2) / a), 'equal': worst == Fr(n * (n + 1), 2) / a,
                         'oracle_expected': str(Fr(n) / a)})
    return {'label': 'EXACT-FINITE (n <= 4) + prose proof of the upper bound for all n', 'rows': rows,
            'holds': all(r['equal'] for r in rows)}


def main():
    res = {'B1_Mn_witnesses_under_rate_a': b1(), 'B2_minimum_fixed_designs': b2(), 'B3_sweep_bound': b3()}
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'dx_bounds.json'), 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
