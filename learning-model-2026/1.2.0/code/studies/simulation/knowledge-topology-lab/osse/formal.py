"""
Formal screen of the KTL observing-system simulation experiment (docs/specs/FORMAL-SCREEN.md; osse.py's registration
names this file through Registration.formal_screen("run", ...)). Run and committed before any design result was read:
the only LearnerSim output read before it is the twins' calibration on the LOG channel (spent seeds 0, 1;
out/calibration.json).

WHAT IT CALLS. For every (family, design) cell, a prediction of whether the design recovers the family's target at
n 1500 per world against the calibrated twin: SEP (recovered), TIE (not recovered) or DEPENDS (not called; not
scored). A call comes from the observability map (OBSERVABILITY-MAP.md, OBSERVABILITY-MAP-ROWS.md; plan section 12 E
for the route row), with the row it rests on, and is checked against a SymPy reduction below.

THE REDUCTION (SYMBOLIC; what it leaves out is stated). One learner-type per world; a response is
sigma(1.6 ln l - d + m r) (LearnerSim's ability 1.6 ln(theta/.6) up to a constant, the repeated item's memory term
m r), with l the component's theta/L, d an item difficulty (an item-difficulty shift delta for the PRE twins), r the
item's retrievability (generic symbols r_t; 0 on a never-seen item), and an assisted answer adding h. Practice adds g
per session (DUR's twin g/2); ROUTE's world A answers a share s externally (.95 right, no learning); XFER's twin starts
at A's end state on the partner; PRE's lesson gain is G e(A), e the encoding chance of the anchor A. Left out:
heterogeneity, effort, the known-state gate, slip, forgetting's shape (one factor rho for the week), the school days'
curriculum, the coupled limit, composite items' element structure (a composite reads the sum of its components' log
levels).
A cell is TIE-STRUCTURAL when, with the twin's nuisance solved (nsolve) from the LOG channel's first statistic(s) at a
generic point, every statistic of the design is the same expression in the two worlds or differs by under 1e-12 at that
point; otherwise IDENTIFIED, with the difference at the point as its witness. Structural identification says nothing about n 1500 (C3's tie is practical), so
the calls rest on the map and the structural result is recorded beside them.

Z3 (SOLVER-PROVED, on the call rule). With margin(n) = n (c - z sd1) - K (osse.reading_at), (Z1) separation is
monotone in n: c - z sd1 > 0 and margin(n1) > 0 and n2 > n1 imply margin(n2) > 0; (Z2) each of RECOVERED,
NOT RECOVERED and UNSETTLED is producible by some interval [lo, hi] (the three-way rule is not vacuous).

    python3 formal.py      # writes out/formal-screen-ktl-osse-<UTC>.json (never overwritten)
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

DESIGNS = ("LOG", "DELAY", "NOVEL", "PAIRED", "INTEG", "PREPOST", "ORDER")

# the registered calls: (call, map row it rests on)
CALLS = {
    "DUR": {
        "LOG": ("TIE", "C3: the learning curve on repeated items ties durable gain with item trace at n 1500 (EXACT-FINITE, LS-core)"),
        "DELAY": ("DEPENDS", "no row: a repeated item a week later still carries m R (C3's eta), at a new R"),
        "NOVEL": ("SEP", "C3s: never-seen items read theta alone (dp/dm = 0), lambda 303-305"),
        "PAIRED": ("SEP", "C3s on the unaided half (6 never-seen items)"),
        "INTEG": ("SEP", "C3s: a composite item carries no item trace of the practised items"),
        "PREPOST": ("SEP", "C3s on the post half (6 never-seen items)"),
    },
    "ROUTE": {
        "LOG": ("TIE", "plan section 12 E (KTL-PROV): correctness alone bounds independent success, the route share unknown"),
        "DELAY": ("SEP", "12 E: a controlled unaided probe reads independent success"),
        "NOVEL": ("SEP", "12 E"),
        "PAIRED": ("SEP", "12 E (the unaided half)"),
        "INTEG": ("SEP", "12 E (unaided composites)"),
        "PREPOST": ("SEP", "12 E (the post half)"),
    },
    "XFER": {
        "LOG": ("TIE", "R5a: c1's log says nothing of c2; the twin matches every post-practice state"),
        "DELAY": ("TIE", "R5a: a snapshot ties influence with a common cause (LEAN-PROVED snapshot_twin)"),
        "NOVEL": ("TIE", "R5a"),
        "PAIRED": ("TIE", "R5a"),
        "INTEG": ("TIE", "R5a"),
        "PREPOST": ("SEP", "R5b/R5c: a measure of c2 before and after c1's practice reads the spillover"),
    },
    "PRE-DIR": {
        "LOG": ("TIE", "C1: a gated log ties a prerequisite and its reversal (SYMBOLIC); R1a"),
        "DELAY": ("TIE", "R1a: under a gated design no channel separates (LEAN-PROVED for designs gated on mastery)"),
        "NOVEL": ("TIE", "R1a"),
        "PAIRED": ("TIE", "R1a"),
        "INTEG": ("DEPENDS", "R1a says tie; the reduction identifies it (composites are not on the twin's shift)"),
        "PREPOST": ("DEPENDS", "R1a says tie; the pre half reads states before teaching"),
        "ORDER": ("SEP", "R1c: assigned order separates every pair"),
    },
    "PRE-GATE": {
        "LOG": ("TIE", "R1a: under a gated design gate forms tie on every channel"),
        "DELAY": ("TIE", "R1a"),
        "NOVEL": ("TIE", "R1a"),
        "PAIRED": ("TIE", "R1a"),
        "INTEG": ("DEPENDS", "R1a says tie; the reduction identifies it"),
        "PREPOST": ("DEPENDS", "R1a says tie; no row for a pre-teaching measure of the dependant"),
        "ORDER": ("SEP", "R1c: assigned order separates AND from compensatory gates"),
    },
}

a = sp.Rational(8, 5)
sig = lambda x: 1 / (1 + sp.exp(-x))  # noqa: E731


def family_exprs(fam):
    """{world: {design: [expected statistics]}} and the twin's nuisance symbol."""
    l0, g, m, mB, d, dn, dc, h, rho, lo, s, f, D, G, e1, e2, L0 = sp.symbols(
        "l0 g m mB d dn dc h rho lo s f Delta G e1 e2 l0b", positive=True)
    r = sp.symbols("r0:7", positive=True)
    dl2, dl3 = sp.symbols("delta2 delta3", real=True)

    def single(level_t, week, mem, nov_extra=0, pre_level=None, comp_other=lo):
        log = [sig(a * sp.log(level_t(t)) + mem * r[t] - d) for t in range(6)]
        out = {"LOG": log,
               "DELAY": log[:4] + [sig(a * sp.log(week) + mem * r[6] - d)],
               "NOVEL": log[:4] + [sig(a * sp.log(week) - dn)],
               "PAIRED": log[:4] + [sig(a * sp.log(week) - dn), sig(a * sp.log(week) - dn + h)],
               "INTEG": log[:4] + [sig(a * sp.log(week) + a * sp.log(comp_other) - dc)],
               "PREPOST": log[:4] + [sig(a * sp.log(pre_level if pre_level is not None else level_t(0)) - dn),
                                     sig(a * sp.log(week) - dn)]}
        return out

    if fam == "DUR":
        A = single(lambda t: l0 + t * g, rho * (l0 + 4 * g), m)
        B = single(lambda t: l0 + t * g / 2, rho * (l0 + 2 * g), mB)
        return A, B, mB
    if fam == "ROUTE":
        def route(t):
            return s * sp.Rational(19, 20) + (1 - s) * sig(a * sp.log(l0 + t * g * (1 - s)) + m * r[t] - d)
        A = single(lambda t: l0 + t * g * (1 - s), rho * (l0 + 4 * g * (1 - s)), m)
        A["LOG"] = [route(t) for t in range(6)]
        for k in ("DELAY", "NOVEL", "PAIRED", "INTEG", "PREPOST"):
            A[k] = A["LOG"][:4] + A[k][4:]
        B = single(lambda t: f * l0 + t * g, rho * (f * l0 + 4 * g), m, pre_level=f * l0)
        return A, B, f
    if fam == "XFER":
        # c1's practice (identical in both); c2: A gains Delta during practice, B starts with it
        c1 = [sig(a * sp.log(l0 + t * g) + m * r[t] - d) for t in range(6)]
        wk = rho * (L0 + D)
        A = {"LOG": c1, "DELAY": c1[:4] + [sig(a * sp.log(wk) - d)], "NOVEL": c1[:4] + [sig(a * sp.log(wk) - dn)],
             "PAIRED": c1[:4] + [sig(a * sp.log(wk) - dn), sig(a * sp.log(wk) - dn + h)],
             "INTEG": c1[:4] + [sig(a * sp.log(rho * (l0 + 4 * g)) + a * sp.log(wk) - dc)],
             "PREPOST": c1[:4] + [sig(a * sp.log(L0) - dn), sig(a * sp.log(wk) - dn)]}
        B = {k: list(v) for k, v in A.items()}
        B["PREPOST"] = c1[:4] + [sig(a * sp.log(L0 + D) - dn), sig(a * sp.log(wk) - dn)]
        return A, B, None
    # PRE-*: c2 taught (lesson + practice) then c3; levels after the lesson: l + G e(anchor)
    l2A, l3A = L0 + G * e1, lo + G * e2          # A: c3's anchor reads c2 (e2 = e(share of c2))
    l2B, l3B = L0 + G * e2 * 0 + G * e1 * sp.Symbol("q", positive=True), lo + G * e1  # B: c2's anchor reads c3 (q < 1)

    def pre(l2, l3, d2, d3, order_flip):
        ses = [sig(a * sp.log(l2 + t * g) - d - d2) for t in range(2)] + \
              [sig(a * sp.log(l3 + t * g) - d - d3) for t in range(2)]
        extra = [sig(a * sp.log(l2 + 2 * g) - d - d2), sig(a * sp.log(l3 + 2 * g) - d - d3)]
        nov = [sig(a * sp.log(rho * (l2 + 2 * g)) - dn - d2), sig(a * sp.log(rho * (l3 + 2 * g)) - dn - d3)]
        return {"LOG": ses + extra, "DELAY": ses + [sig(a * sp.log(rho * (l2 + 2 * g)) - d - d2),
                                                     sig(a * sp.log(rho * (l3 + 2 * g)) - d - d3)],
                "NOVEL": ses + nov, "PAIRED": ses + nov + [x.subs(dn, dn - h) for x in nov],
                "INTEG": ses + [sig(a * sp.log(rho * (l2 + 2 * g)) + a * sp.log(rho * (l3 + 2 * g)) - dc)],
                "PREPOST": ses + [sig(a * sp.log(L0) - dn - d2), sig(a * sp.log(lo) - dn - d3)] + nov,
                "ORDER": ses + extra + order_flip}
    # ORDER's reversed group: A's c3 taught first reads an untaught c2 (anchor ~ 0: e0); B's c2 taught second reads c3
    e0 = sp.Symbol("e0", positive=True)
    A = pre(l2A, l3A, 0, 0, [sig(a * sp.log(lo + G * e0) - d)])
    B = pre(l2B, l3B, dl2, dl3, [sig(a * sp.log(lo + G * e1) - d - dl3)])
    return A, B, (dl2, dl3)


def structural(fam):
    A, B, nu = family_exprs(fam)
    rng = __import__("random").Random(20261218)
    out = {}
    syms = sorted(set().union(*[e.free_symbols for v in list(A.values()) + list(B.values()) for e in v]), key=str)
    point = {x: sp.Rational(rng.randint(15, 85), 100) for x in syms}
    sol = {}
    if nu is not None:   # solve the twin's nuisance from LOG's first statistic(s), at the generic point for the rest
        nus = nu if isinstance(nu, tuple) else (nu,)
        eqs = [sp.Eq(B["LOG"][i].subs({k: v for k, v in point.items() if k not in nus}),
                     A["LOG"][i].subs({k: v for k, v in point.items() if k not in nus}))
               for i in ([0, 2] if len(nus) == 2 else [0])]
        try:
            res = sp.nsolve([e.lhs - e.rhs for e in eqs], nus, [sp.Rational(1, 2)] * len(nus) if fam != "ROUTE" else [1.2])
            sol = {n_: sp.Float(res[i]) for i, n_ in enumerate(nus)}
        except Exception as ex:   # no exact twin on the LOG channel at this point
            sol = {"error": str(ex)}
    for dsg in A:
        diffs = []
        for ea, eb in zip(A[dsg], B[dsg]):
            if ea == eb:   # the same expression: identical in every world
                diffs.append(0.0)
                continue
            pt = dict(point)
            pt.update({k: v for k, v in sol.items() if k != "error"})
            diffs.append(float(sp.N(ea.subs(pt) - eb.subs(pt))))
        tie = all(abs(x) < 1e-12 for x in diffs)
        out[dsg] = {"structural": "TIE-STRUCTURAL" if tie else "IDENTIFIED",
                    "max_abs_diff_at_generic_point": max(abs(x) for x in diffs)}
    return out, {str(k): float(v) for k, v in sol.items() if k != "error"}


def z3_checks():
    import z3
    c, zs, K, n1, n2 = z3.Reals("c zs K n1 n2")
    m = lambda n: n * (c - zs) - K  # noqa: E731
    s = z3.Solver()
    s.add(c - zs > 0, K > 0, n1 > 0, n2 > n1, m(n1) > 0, z3.Not(m(n2) > 0))
    z1 = "PROVED" if s.check() == z3.unsat else "REFUTED"
    lo, hi = z3.Reals("lo hi")
    z2 = {}
    for name, cond in (("RECOVERED", lo > 0), ("NOT RECOVERED", hi < 0), ("UNSETTLED", z3.And(lo <= 0, hi >= 0))):
        s = z3.Solver()
        s.add(lo <= hi, cond)
        z2[name] = "PRODUCIBLE" if s.check() == z3.sat else "NOT PRODUCIBLE"
    return {"Z1_monotone_in_n": z1, "Z2_outcomes": z2, "z3_version": z3.get_version_string()}


def main():
    rec = {"search": "ktl-osse", "question": "which observation designs recover which targets at n 1500 per world",
           "written_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "posthoc": False,
           "read_before": ["out/calibration.json (LOG channel only, spent seeds 0, 1)"],
           "sympy_version": sp.__version__, "calls": {}, "structural": {}, "twin_solution": {}}
    for fam, row in CALLS.items():
        st, sol = structural(fam)
        rec["structural"][fam] = st
        rec["twin_solution"][fam] = sol
        rec["calls"][fam] = {d: {"call": c, "basis": b, "label": "map row (see basis); structural beside it",
                                 "structural": st.get(d, {}).get("structural")} for d, (c, b) in row.items()}
    rec["z3"] = z3_checks()
    rec["counted_calls"] = sum(1 for r in CALLS.values() for c, _ in r.values() if c != "DEPENDS")
    OUT.mkdir(exist_ok=True)
    p = OUT / f"formal-screen-ktl-osse-{rec['written_at'].replace(':', '').replace('-', '')}.json"
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(p.name, rec["counted_calls"], "counted calls")
    for fam, st in rec["structural"].items():
        print(fam, {d: v["structural"][:4] for d, v in st.items()}, rec["twin_solution"][fam])
    print(rec["z3"])


if __name__ == "__main__":
    main()
