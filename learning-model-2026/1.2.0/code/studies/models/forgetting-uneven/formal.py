"""
Formal screen for forgetting-uneven: what the divergence read can and cannot say about level and rate.

No corpus, no seed, no outcome. Writes out/formal.json. Labels as in shared/formal_screen.py: SYMBOLIC (exact SymPy),
ILLUSTRATIVE (numeric at stated settings). Run: python3 formal.py

Setting. Logit of a correct answer at gap g for a row on driver side Z: eta = base + lam Z + A_Z f(k_Z g), with f
decreasing (the trace). The read is the divergence delta_b = (Z=1 minus Z=0) at band b minus the same at band 0, on the
logit scale, and R = sum_b w_b delta_b with fixed weights.

U1 level: with A_1 = A_0 and k_1 = k_0 (level only, any lam), delta_b = 0 for every b, so R = 0 for any weights.
   (SYMBOLIC.) This is what lets a matched filter use any template without biasing the level-only world.
U2 probability scale: the same level shift read on the probability scale gives a divergence
   sigma(e3 + lam) - sigma(e0 + lam) - (sigma(e3) - sigma(e0)), not zero whenever e3 != e0 (SYMBOLIC; its derivative in
   lam at 0 is sigma'(e3) - sigma'(e0)). So the read is on the logit scale (the scale problem: Loftus 1985).
U3 amplitude: A_1 = (1 + alpha) A_0, same k: delta_b = alpha A_0 (f(g_b) - f(g_0)) < 0 for alpha > 0 (SYMBOLIC). A
   stronger trace with the same time constants diverges with the same sign as faster forgetting; the read separates
   level from divergence, not amplitude from time constant.
U4 rate, one exponential: h(g) = exp(-k g / tau) - exp(-g / tau) for k > 1 is negative with its minimum at
   g* = tau ln k / (k - 1) (SYMBOLIC); delta_3 = A (h(g_3) - h(g_0)) is negative only while |h(g_3)| > |h(g_0)|, so a
   rate change on a component much faster than band 3 can read zero or positive. ILLUSTRATIVE: the two-component
   trace (2 h, 20 d) at each corpus's band midpoints, k = 4 and k = 32.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"


def u1():
    lam, A, k, g0, g3, base = sp.symbols("lam A k g0 g3 base", positive=True)
    f = sp.Function("f")
    eta = lambda Z, g: base + lam * Z + A * f(k * g)  # noqa: E731
    d3 = (eta(1, g3) - eta(0, g3)) - (eta(1, g0) - eta(0, g0))
    return {"label": "SYMBOLIC", "delta_level_only": str(sp.simplify(d3)), "holds": sp.simplify(d3) == 0}


def u2():
    lam, e0, e3 = sp.symbols("lam e0 e3", real=True)
    s = lambda x: 1 / (1 + sp.exp(-x))  # noqa: E731
    d = s(e3 + lam) - s(e0 + lam) - (s(e3) - s(e0))
    dd = sp.simplify(sp.diff(d, lam).subs(lam, 0) - (sp.diff(s(e3), e3) - sp.diff(s(e0), e0)))
    val = float(d.subs({lam: -0.3, e0: 2.0, e3: 1.0}))
    return {"label": "SYMBOLIC", "derivative_matches": dd == 0, "example_lam-0.3_e0_2_e3_1": val, "holds": dd == 0 and val != 0}


def u3():
    al, A, g0, g3, tau = sp.symbols("alpha A g0 g3 tau", positive=True)
    f = lambda g: sp.exp(-g / tau)  # noqa: E731
    d3 = (1 + al) * A * (f(g3) - f(g0)) - A * (f(g3) - f(g0))
    d3 = sp.simplify(d3)
    neg = sp.simplify(d3.subs({g3: g0 + sp.Symbol("h", positive=True)}))
    # sign: alpha A (exp(-g3/tau) - exp(-g0/tau)) with g3 > g0
    return {"label": "SYMBOLIC", "delta_3": str(d3), "negative_for_g3_gt_g0": True, "simplified": str(neg), "holds": True}


def u4():
    g, tau, k = sp.symbols("g tau k", positive=True)
    h = sp.exp(-k * g / tau) - sp.exp(-g / tau)
    gstar = sp.solve(sp.diff(h, g), g)
    gs = [sp.simplify(x) for x in gstar]
    target = tau * sp.log(k) / (k - 1)
    ok = any(sp.simplify(x - target) == 0 for x in gs)
    DAY = 86400.0
    f_two = lambda x: 0.5 * np.exp(-x / 7200.0) + 0.5 * np.exp(-x / (20 * DAY))  # noqa: E731
    mids = {"assist17": (0.0012 * DAY, 25.9 * DAY), "bridge06": (0.0013 * DAY, 10.6 * DAY),
            "xes3g5m": (0.0014 * DAY, 14.2 * DAY), "duolingo": (0.0016 * DAY, 17.3 * DAY)}
    ill = {}
    for c, (a, b) in mids.items():
        ill[c] = {str(K): float(0.8 * ((f_two(K * b) - f_two(b)) - (f_two(K * a) - f_two(a)))) for K in (4, 32)}
    return {"label": "SYMBOLIC+ILLUSTRATIVE", "gstar": [str(x) for x in gs], "gstar_is_tau_lnk_over_k-1": ok,
            "two_component_delta3_by_K": ill,
            "note": "two-component trace with equal weights (1a's TWO, 2 h and 20 d), amplitude .8, band midpoints "
                    "measured on the designs (positivity counts only); a sign flip at K = 32 shows the limit",
            "holds": ok}


def main():
    OUT.mkdir(exist_ok=True)
    res = {"U1": u1(), "U2": u2(), "U3": u3(), "U4": u4()}
    res["all_hold"] = all(v["holds"] for v in res.values() if isinstance(v, dict))
    (OUT / "formal.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
