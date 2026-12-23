"""The corpus arm's formal screen (docs/specs/FORMAL-SCREEN.md), committed before any fresh floor seed and before any
outcome of the corpus is read. SymPy: the parent's identities carried to sets of any size (z = 1 reads no n_c; z = 0 on
a new set reads no part; W8 equals W2 on a seen set; W7's trace falls with every part's difficulty). Hypothesis-style
code check: `_sim`'s P on random small layouts equals a row-by-row reference built from LearnerSim composability's own
functions (envelope, and_gate, assoc_logit, response_p) at the commit recorded, in every world; and LearnerSim's
invariant tests pass on that commit. Z3: COMPOSES and ASSOCIATES never both hold and each region is reachable. Calls:
each world's floor result, predicted from the spent development plants on the corpus layout (out/plants.json)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(HERE))

import feasibility as F  # noqa: E402
import formal_screen as FS  # noqa: E402
import sc_bridge as B  # noqa: E402


def reference_p(C, world, ns, learner, ks, sets, tpos, Tl, g, b, dk, dc, rate, tsw):
    """Row-by-row P from LearnerSim's functions (W8's novelty cost and W7's inherited difficulty are the corpus
    mimics' own laws, written here from the registration)."""
    cfg = C.Config(enabled=world != "W2", rule="count", n_star=ns, assoc="matched" if world == "W1" else "traced")
    out = []
    cur, nk, nc, nmet, z = None, None, None, 0, False
    for r in range(len(ks)):
        i = learner[r]
        if i != cur:
            cur, nk, nc, nmet, z = i, {}, {}, 0, False
        s = sets[ks[r]]
        reff = rate[i] * (2.0 if world == "W4" and tpos[r] >= tsw[i] else 1.0)
        sc = 1.0 + min(1.0, tpos[r] / max(1, Tl[r])) if world == "W6" else 1.0
        logit = lambda k: (g[i] + b[i, k] - dk[k] + reff * np.log1p(nk.get(k, 0))) * sc  # noqa: E731
        if len(s) == 1:
            p = float(C.envelope(C.sigmoid(logit(s[0])), .1, .05))
        else:
            pc = [C.sigmoid(logit(k)) for k in s]
            n_c = nc.get(ks[r], 0)
            d_c = dc[ks[r]] + (sum(dk[k] for k in s) if world == "W7" else 0.0)
            if world == "W8":
                q = float(np.prod(pc))
                p = float(C.envelope(C.sigmoid(np.log(q / (1 - q)) - B.NOVELTY), .1, .05)) if n_c == 0 else \
                    float(C.and_gate(pc, .1, .05))
            elif world == "W6":
                tr = C.envelope(C.sigmoid(C.assoc_logit(cfg, g[i], reff, n_c, d_c) * sc), .1, .05)
                p = float(tr)
            else:
                zz = True if world == "W2" else (z if world == "W3" else False)
                p = float(C.response_p(cfg, zz, pc, g[i], reff, n_c, d_c, .1, .05))
        out.append(p)
        for k in s:
            nk[k] = nk.get(k, 0) + 1
        if len(s) > 1:
            if nc.get(ks[r], 0) == 0:
                nmet += 1
            nc[ks[r]] = nc.get(ks[r], 0) + 1
            if world == "W3" and nmet >= ns:
                z = True
    return np.array(out)


def code_check(C, n_layouts=6):
    rng = np.random.default_rng(424242)
    worst = 0.0
    for t in range(n_layouts):
        K = 6
        sets = [[k] for k in range(K)] + [sorted(rng.choice(K, int(rng.integers(2, 4)), replace=False).tolist())
                                          for _ in range(8)]
        size = np.array([len(s) for s in sets])
        mem = np.full((len(sets), 3), -1, np.int64)
        for i, s in enumerate(sets):
            mem[i, :len(s)] = s
        N, n = 5, 300
        learner = np.sort(rng.integers(0, N, n)).astype(np.int64)
        ks = rng.integers(0, len(sets), n).astype(np.int64)
        tpos = np.concatenate([np.arange((learner == i).sum()) for i in range(N)]).astype(np.int64)
        Tn = np.bincount(learner, minlength=N)
        Tl = Tn[learner].astype(np.int64)
        g, b, dk, dc = rng.normal(0, .5, N), rng.normal(0, .5, (N, K)), rng.normal(0, .5, K), rng.normal(0, .3, len(sets))
        rate = np.exp(rng.normal(np.log(.8), .3, N))
        tsw = rng.integers(0, np.maximum(1, Tn))
        u = rng.random(n)
        for world, wid in B.WORLD_ID.items():
            _, P = B._sim(learner, ks, size, mem, tpos, Tl, wid, 3, g, b, dk, dc, rate, tsw, u, .1, .05, -1.5, 1.0, 1.0,
                          2.0, B.NOVELTY, K, len(sets))
            ref = reference_p(C, world, 3, learner, ks, sets, tpos, Tl, g, b, dk, dc, rate, tsw)
            worst = max(worst, float(np.abs(P - ref).max()))
    return worst


def run():
    import sympy as sp
    import z3
    scr = FS.Screen("structure-composition-bridge", "On Bridge 2008-09 half A traced skills, do answers on unseen "
                    "skill sets read as associative, composable or a switch, on worlds replayed on the corpus layout?",
                    str((HERE / "sc_bridge.py").relative_to(ROOT)))
    gu, sl, n, d, a0, eta, g, r, dl = sp.symbols("guess slip n_c d_c a0 eta g rate delta", real=True)
    ps = sp.symbols("p1 p2 p3", positive=True)
    dks = sp.symbols("dk1 dk2 dk3", real=True)
    env = lambda q: gu + (1 - gu - sl) * q  # noqa: E731
    gate = env(ps[0] * ps[1] * ps[2])
    trace = lambda nn, dd: env(1 / (1 + sp.exp(-(a0 + g + r * eta * sp.log(1 + nn) - dd))))  # noqa: E731
    s1 = sp.simplify(sp.diff(gate, n))
    scr.tier("sympy", "S1 z = 1, a 3-skill set: dP/dn_c = 0", {"derivative": str(s1), "pass": s1 == 0,
                                                                 "label": "SYMBOLIC"})
    s2 = [sp.simplify(sp.diff(trace(0, d), v)) for v in ps]
    scr.tier("sympy", "S2 z = 0, new set: dP/dp_k = 0 for every part", {"derivatives": [str(x) for x in s2],
                                                                         "pass": all(x == 0 for x in s2),
                                                                         "label": "SYMBOLIC"})
    w8 = sp.Piecewise((gate, n > 0), (env(1 / (1 + sp.exp(-(sp.log(ps[0] * ps[1] * ps[2] /
                                                                    (1 - ps[0] * ps[1] * ps[2])) - dl)))), True))
    s3 = sp.simplify(w8.subs(n, 2) - gate)
    scr.tier("sympy", "S3 W8 equals W2 on a seen set (n_c >= 1)", {"residual": str(s3), "pass": s3 == 0,
                                                                    "label": "SYMBOLIC"})
    t7 = trace(0, sum(dks))
    s4 = [sp.diff(t7, v) for v in dks]
    neg = all(sp.simplify(x.subs({gu: sp.Rational(1, 10), sl: sp.Rational(1, 20), a0: 0, g: 0, dks[0]: 0, dks[1]: 0,
                                  dks[2]: 0})) < 0 for x in s4)
    scr.tier("sympy", "S4 W7's trace on a new set falls with each part's difficulty (sign at the origin)",
             {"derivatives": [str(x) for x in s4], "pass": bool(neg), "label": "SYMBOLIC"})
    C = None
    sys.path.insert(0, str(B.LS))
    import composability as C  # noqa: E402,F811
    commit = B.ls_commit()
    worst = code_check(C)
    scr.tier("hypothesis", "_sim's P equals the LearnerSim-function reference on 6 random small layouts, every world",
             {"learnersim": commit, "max_abs_diff": worst, "pass": worst < 1e-9, "label": "CODE-VERIFIED"})
    rr = subprocess.run([sys.executable, str(B.LS.parent / "checks" / "test_composability.py")], cwd=B.LS.parent,
                        capture_output=True, text=True, timeout=900)
    scr.tier("hypothesis", "LearnerSim checks/test_composability.py",
             {"learnersim": commit, "returncode": rr.returncode, "tail": rr.stdout[-400:], "pass": rr.returncode == 0,
              "label": "CODE-VERIFIED"})
    V = {k: z3.Real(k) for k in ("S1", "S1_HI", "S2_LO", "S2_HI")}
    box = {k: (-5, 5) for k in V}
    ok = [V["S1"] <= V["S1_HI"], V["S2_LO"] <= V["S2_HI"]]
    comp = z3.And(V["S1"] > 0, V["S2_LO"] > -B.GAP_MAX)
    assoc = z3.And(V["S2_HI"] < -B.GAP_MAX, V["S1_HI"] < B.SLOPE_MAX)
    zr = {"COMPOSES and ASSOCIATES never both (PROVED expected)": FS.solver_prove(z3.Not(z3.And(comp, assoc)), V, box,
                                                                                    assume=ok),
          "COMPOSES reachable (REFUTED expected)": FS.solver_prove(z3.Not(comp), V, box, assume=ok),
          "ASSOCIATES reachable (REFUTED expected)": FS.solver_prove(z3.Not(assoc), V, box, assume=ok),
          "NOT SEPARATED reachable (REFUTED expected)": FS.solver_prove(z3.Or(comp, assoc), V, box, assume=ok)}
    scr.tier("z3", "verdict regions", zr)
    pl = json.loads((HERE / "out" / "plants.json").read_text())
    for st in B.SETTINGS:
        rows = pl["settings"][st]["rows"]
        right = sum(r["correct"] for r in rows)
        scr.candidate(st, {"basis": f"{len(rows)} spent development seeds on the corpus layout",
                           "expect": B.EXPECT[st]},
                      FS.call({"dev_right_share": right / len(rows)}, [F.ge("dev_right_share", .9)]),
                      {"dev_right": f"{right}/{len(rows)}"}, "ILLUSTRATIVE",
                      note="the floor needs every world at 36 of 40 fresh seeds")
    scr.note("Calls are each world's predicted floor result from the spent development plants on the corpus layout, "
             "made before any fresh seed. No outcome of the corpus is read.")
    path = scr.write(HERE / "out", lean=FS.lean_status(None, {}),
                     results_read="spent development plants (seeds 9001-9005) on the corpus layout; no corpus outcome")
    dd = json.loads(path.read_text())
    dd["all_checks_pass"] = all(t.get("pass", True) for t in dd["tiers"]["sympy"].values()) and rr.returncode == 0 \
        and worst < 1e-9
    path.write_text(json.dumps(dd, indent=1) + "\n")
    print(path.name, dd["all_checks_pass"], worst, {k: v.get("status") for k, v in zr.items()})
    return path


if __name__ == "__main__":
    run()
