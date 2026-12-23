"""KTL observability map, calibration row C2: does 5% mastery noise erase antimatroid sparsity? (18 Dec 2026)

Reads no corpus. Exact computation on the antimatroid study's own planted world
(studies/identifiability/antimatroid/floor.py at 60e504a749: 8 items, the DAG drawn from seed 20260921 with edge
probability .35, learners who add an available item uniformly at random for a uniform number of steps 0..8,
N = 9000 learners). That study found its sparsity statistic (distinct observed states against a curveball null)
.31 clean, .87 at 2%, .96 at 5%, 1.00 at 10% flip noise: a Monte Carlo floor. This script replaces it with exact laws.

OBJECTS. The observation is one mastery pattern x in {0,1}^8 per learner, each item flipped independently with
probability eps (the floor's noise). pi_A is the exact state law of the planted learning space (rational arithmetic
over its down-sets); P_A^eps = M_eps pi_A, M_eps the 8-fold tensor power of [[1-eps, eps], [eps, 1-eps]].

PARTS
 1. SYMBOLIC (SymPy). det M_eps = (1 - 2 eps)^(n 2^(n-1)), checked symbolically for n = 1..3 and by the Kronecker
    determinant rule in general; and every entry of M_eps is >= eps^n, so P_A^eps has full support for eps in (0, 1/2).
    Consequences: (a) with eps NOT identified by the design (one pattern per learner, eps free), P_A^eps is exactly the
    law of a noise-free knowledge structure whose state law is P_A^eps itself: the power set (every state possible,
    no sparsity). The two worlds tie exactly at every eps in (0, 1/2) and every N. (b) With eps known, M_eps is
    invertible, so pi_A (and its support, the sparsity) is identified in the limit.
 2. EXACT-FINITE. With eps known, against the floor's own rival: the margin-matched unstructured law B_eps (maximum
    entropy given the 8 item margins and the pattern-size distribution of P_A^eps, i.e. the law the curveball null
    preserves; fitted by iterative scaling on all 256 patterns to 1e-14). KL both ways, Chernoff information C,
    and two sample bounds for telling A from B with Bayes error <= .05 at equal priors: an upper bound
    n_up = ln(10)/C (Chernoff: error <= exp(-n C)/2) and a lower bound n_lo = 2 (1 - 2 * .05)^2 / KL(A||B)
    (Pinsker on n-fold products). Also the exact expected number of distinct states at N = 9000 under each law
    (sum over x of 1 - (1 - P(x))^N), which is the floor's statistic computed without sampling.

VERDICT RULE (written before the run). On the antimatroid study's channel (eps not identified): "NOT SEPARABLE" if the
part 1 identities hold. With eps known: "SEPARABLE AT N >= n_up" if n_up <= 9000, "NOT SEPARABLE AT N 9000" if
n_lo > 9000, else "OPEN AT N 9000".

    python3 c2_noise_sparsity.py      # writes out/c2_noise_sparsity.json (a few seconds)
"""
from __future__ import annotations

import itertools
import json
import math
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import sympy as sp

SEED, ITEMS, EDGE_P, N = 20260921, 8, 0.35, 9000
EPS = (0.0, 0.02, 0.05, 0.10)
ALPHA = 0.05


def planted_dag():
    """floor.py's random_dag, same generator, same draws."""
    rng = np.random.default_rng(SEED)
    return [(i, j) for i in range(ITEMS) for j in range(i + 1, ITEMS) if rng.random() < EDGE_P]


def exact_state_law(edges):
    """floor.lattice_rows in law: steps ~ U{0..n}; each step adds an available item uniformly; stop early if none."""
    preds = {j: frozenset(i for i, jj in edges if jj == j) for j in range(ITEMS)}

    @lru_cache(maxsize=None)
    def walk(held: frozenset, steps: int):
        if steps == 0:
            return {held: Fraction(1)}
        avail = [j for j in range(ITEMS) if j not in held and preds[j] <= held]
        if not avail:
            return {held: Fraction(1)}
        out: dict = {}
        for j in avail:
            for s, p in walk(held | {j}, steps - 1).items():
                out[s] = out.get(s, 0) + p / len(avail)
        return out

    law: dict = {}
    for steps in range(ITEMS + 1):
        for s, p in walk(frozenset(), steps).items():
            law[s] = law.get(s, 0) + p / (ITEMS + 1)
    assert sum(law.values()) == 1
    return law


def code(s):
    return sum(1 << i for i in s)


def channel(eps):
    m = np.array([[1 - eps, eps], [eps, 1 - eps]])
    M = np.array([[1.0]])
    for _ in range(ITEMS):
        M = np.kron(M, m)
    # bit i of the pattern index is item i: kron order puts item 0 as the most significant factor, so reorder
    idx = np.array([int(f"{x:0{ITEMS}b}"[::-1], 2) for x in range(2 ** ITEMS)])
    return M[np.ix_(idx, idx)]


def maxent_margins(P):
    """Max-entropy law on {0,1}^n matching P's item margins and its pattern-size distribution (iterative scaling)."""
    X = np.array([[(x >> i) & 1 for i in range(ITEMS)] for x in range(2 ** ITEMS)], float)
    size = X.sum(1).astype(int)
    target_item = X.T @ P
    target_size = np.array([P[size == k].sum() for k in range(ITEMS + 1)])
    Q = np.full(2 ** ITEMS, 1 / 2 ** ITEMS)
    for it in range(200000):
        for i in range(ITEMS):
            on = X[:, i] == 1
            a, b = Q[on].sum(), Q[~on].sum()
            Q[on] *= target_item[i] / a
            Q[~on] *= (1 - target_item[i]) / b
        for k in range(ITEMS + 1):
            m = size == k
            if target_size[k] > 0:
                Q[m] *= target_size[k] / Q[m].sum()
            else:
                Q[m] = 0.0
        err = max(abs(X.T @ Q - target_item).max(),
                  abs(np.array([Q[size == k].sum() for k in range(ITEMS + 1)]) - target_size).max())
        if err < 1e-14:
            break
    return Q, it + 1, float(err)


def kl(p, q):
    m = p > 0
    if np.any(q[m] == 0):
        return math.inf
    return float(np.sum(p[m] * np.log(p[m] / q[m])))


def chernoff(p, q):
    from scipy.optimize import minimize_scalar
    m = (p > 0) & (q > 0)
    if not np.all((p > 0) == (q > 0)):
        # disjoint mass: the bound below still applies with the common support
        pass
    f = lambda lam: float(np.log(np.sum(p[m] ** lam * q[m] ** (1 - lam))))
    r = minimize_scalar(f, bounds=(1e-9, 1 - 1e-9), method="bounded", options={"xatol": 1e-12})
    return -r.fun, r.x


def distinct(P, n):
    return float(np.sum(1 - (1 - P) ** n))


def symbolic():
    e = sp.symbols("epsilon", positive=True)
    m = sp.Matrix([[1 - e, e], [e, 1 - e]])
    dets = {}
    M = sp.Matrix([[1]])
    for n in range(1, 4):
        M = sp.kronecker_product(M, m)
        d = sp.factor(M.det())
        dets[n] = {"det": str(d), "matches": bool(sp.simplify(d - (1 - 2 * e) ** (n * 2 ** (n - 1))) == 0)}
    # general n: det(A (x) B) = det(A)^dim(B) det(B)^dim(A), so det M_n = det(m)^(n 2^(n-1)) by induction
    n = sp.symbols("n", positive=True, integer=True)
    induction = sp.simplify((sp.Integer(2) * (n * 2 ** (n - 1)) + 2 ** n) - ((n + 1) * 2 ** n)) == 0
    return {"det_small_n": dets, "kronecker_induction_exponent": bool(induction),
            "det_m": str(sp.factor(m.det())),
            "min_entry": "every entry of M_eps is a product of n factors each >= eps (eps <= 1/2), so >= eps^n > 0"}


def main():
    out_dir = Path.cwd() / "out"
    out_dir.mkdir(exist_ok=True)
    edges = planted_dag()
    law = exact_state_law(edges)
    pi = np.zeros(2 ** ITEMS)
    for s, p in law.items():
        pi[code(s)] = float(p)
    res = {"world": {"items": ITEMS, "edges": edges, "states_in_support": len(law), "N": N,
                     "source": "studies/identifiability/antimatroid/floor.py @ 60e504a749"},
           "symbolic": symbolic(), "eps": {}}
    for eps in EPS:
        P = channel(eps) @ pi
        assert abs(P.sum() - 1) < 1e-12
        B, iters, err = maxent_margins(P)
        C, lam = chernoff(P, B)
        kab, kba = kl(P, B), kl(B, P)
        n_up = math.log(1 / (2 * ALPHA)) / C if C > 0 else math.inf
        n_lo = 2 * (1 - 2 * ALPHA) ** 2 / kab if kab > 0 else math.inf
        if n_up <= N:
            v = f"SEPARABLE AT N >= {math.ceil(n_up)}"
        elif n_lo > N:
            v = f"NOT SEPARABLE AT N {N}"
        else:
            v = f"OPEN AT N {N}"
        row = {"support_observed": int((P > 0).sum()), "min_P": float(P.min()),
               "rival_B": {"kind": "max entropy given item margins and size distribution (curveball-preserved)",
                           "iterations": iters, "max_constraint_error": err},
               "KL_A_B": kab, "KL_B_A": kba, "chernoff": C, "chernoff_lambda": lam,
               "TV": 0.5 * float(np.abs(P - B).sum()),
               "n_upper_bound": n_up, "n_lower_bound": n_lo,
               "expected_distinct_states_A": distinct(P, N), "expected_distinct_states_B": distinct(B, N),
               "expected_sparsity_ratio": distinct(P, N) / distinct(B, N),
               "eps_known_verdict": v,
               "eps_free_verdict": ("NOT SEPARABLE (exact tie with the noise-free power set, state law P_A^eps)"
                                    if eps > 0 else "SEPARABLE (support 46 of 256: an unseen state is never "
                                    "produced; a full-support rival puts mass on it)")}
        res["eps"][f"{eps:.2f}"] = row
        print(f"eps {eps:.2f}: support {row['support_observed']:3d}  KL(A||B) {kab:.4f}  C {C:.5f}  "
              f"n in [{n_lo:.0f}, {n_up:.0f}]  distinct {row['expected_distinct_states_A']:.1f} vs "
              f"{row['expected_distinct_states_B']:.1f} (ratio {row['expected_sparsity_ratio']:.3f})  {v}")
    ok = all(d["matches"] for d in res["symbolic"]["det_small_n"].values()) and res["symbolic"]["kronecker_induction_exponent"]
    five = res["eps"]["0.05"]
    res["verdict"] = {
        "eps_free_channel": "NOT SEPARABLE" if ok and five["min_P"] > 0 else "CHECK FAILED",
        "eps_free_label": "SYMBOLIC",
        "eps_known_channel_at_5pct": five["eps_known_verdict"],
        "eps_known_label": "EXACT-FINITE",
    }
    (out_dir / "c2_noise_sparsity.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res["verdict"]))


if __name__ == "__main__":
    main()
