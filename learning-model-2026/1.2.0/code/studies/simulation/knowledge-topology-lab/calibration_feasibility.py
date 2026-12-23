"""Feasibility records for the observability map's exact calibration rows C2 and C3 (18 Dec 2026).

c2_noise_sparsity.py and c3_paired_worlds.py are exact computations (no seed, no sampling), so they need no detection
floor (handover section 7); board/feasibility_gate.py still asks every script with a reading rule for a record, and
this writes it with shared/feasibility.py. The ranges and floor worlds are the scripts' own exact outputs
(out/c2_noise_sparsity.json, out/c3_paired_worlds.json), read after they ran: an exact computation has no first seed to
spend, so nothing here could be screened before it. The formal screen is each script's SymPy part (in its output).

It also writes out/calibration.json, the calibration reading (handover decision 1): each row's verdict re-read from its
exact source, and the count of rows "not separable" from exact results (3 needed; a partial pass does not count).

    python3 calibration_feasibility.py   # writes out/feasibility-c2_noise_sparsity.json, out/feasibility-c3_paired_worlds.json,
                                         # out/calibration.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared"))
import feasibility as F  # noqa: E402

OUT = HERE / "out"


def c2():
    res = json.loads((OUT / "c2_noise_sparsity.json").read_text())
    zero = {k: 2 ** res["world"]["items"] - v["support_observed"] for k, v in res["eps"].items()}
    reg = F.Registration(HERE / "c2_noise_sparsity.py")
    reg.formal_screen("run", file="studies/simulation/knowledge-topology-lab/out/c2_noise_sparsity.json")
    v = reg.verdict("C2", "NOT SEPARABLE", "SEPARABLE", [F.le("ZERO_CELLS", 0)])
    v.arm("eps .05, unidentified", {"ZERO_CELLS": (zero["0.05"], zero["0.05"])},
          F.formula("P_A^eps = M_eps pi_A; every entry of M_eps >= eps^8 > 0, so no pattern has probability 0 "
                    "and the noise-free power-set world with state law P_A^eps ties exactly", eps=0.05))
    v.floor_world("pass", "eps .05", {"ZERO_CELLS": zero["0.05"]},
                  F.formula("exact enumeration, out/c2_noise_sparsity.json eps 0.05", eps=0.05))
    v.floor_world("null", "eps 0 (noise-free learning space)", {"ZERO_CELLS": zero["0.00"]},
                  F.formula("exact enumeration: 46 of 256 patterns possible, so a full-support world is told apart "
                            "by any excluded pattern", eps=0.0))
    reg.floor_check("ZERO-CELLS", lambda z: z == 0,
                    mutations={f"eps {k}: {z} zero cells": z for k, z in zero.items()},
                    what="the tie needs a full-support observed law; fails at eps 0")
    reg.write(OUT / "feasibility-c2_noise_sparsity.json")


def c3():
    res = json.loads((OUT / "c3_paired_worlds.json").read_text())
    g = res["c_half_grid"]
    lam = {k: v["P1"]["lambda"] for k, v in g.items()}
    crit = g["0.6"]["P1"]["lambda_crit"]
    gap = [v["target_gap"] for v in g.values()]
    reg = F.Registration(HERE / "c3_paired_worlds.py")
    reg.formal_screen("run", file="studies/simulation/knowledge-topology-lab/out/c3_paired_worlds.json")
    v = reg.verdict("C3", "NOT SEPARABLE AT n 1500", "SEPARABLE AT n 1500",
                    [F.le("P1_LAMBDA", crit), F.ge("TARGET_GAP", 0.08)])
    v.arm("c .5, m 0-4", {"P1_LAMBDA": (min(lam.values()), max(lam.values())), "TARGET_GAP": (min(gap), max(gap))},
          F.formula("LS-core exact enumeration over all 2^24 paths per type, out/c3_paired_worlds.json c_half_grid"))
    v.floor_world("pass", "c .5, m .6", {"P1_LAMBDA": lam["0.6"], "TARGET_GAP": g["0.6"]["target_gap"]},
                  F.formula("exact, c_half_grid 0.6"))
    v.floor_world("null", "c .5, m .3 (base trace)", {"P1_LAMBDA": lam["0.3"], "TARGET_GAP": g["0.3"]["target_gap"]},
                  F.formula("exact, c_half_grid 0.3"))
    pw = res["paired_worlds_pairs"]
    reg.floor_check("TIE-RULE", None, observed=[
        {"input": "null pair (A against A)", "returned": bool(res["null_pair"]["P1"]), "basis": "null_pair"},
        {"input": "extreme pair c 0, m 2.0", "returned": bool(pw["c0.0 m2.0"]["P1"]["ties"]),
         "basis": "paired_worlds_pairs"},
        {"input": "c .5, m 2.0 (the simulator's named pair)", "returned": bool(pw["c0.5 m2.0"]["P1"]["ties"]),
         "basis": "paired_worlds_pairs"}],
        what="the screen's tie rule (channel_tie v1, exact laws) ties equal laws and separates unequal ones")
    reg.write(OUT / "feasibility-c3_paired_worlds.json")


C1_SOURCE = ("studies/identifiability/claims-and-structure/voi/out/"
             "formal-screen-claims-and-structure-voi-2026-12-10T183859Z.json")
EXACT = ("EXACT-FINITE", "SYMBOLIC", "SOLVER-PROVED-BOUNDED", "LEAN-PROVED")


def calibration():
    voi = json.loads((HERE.parents[2] / C1_SOURCE).read_text())["tiers"]["sympy"]["the gated same-law argument"]
    c1_ok = all(voi[k]["difference"] == "0" and voi[k]["pass"] for k in ("gated_B_same_eta", "gated_A_same_eta"))
    r2 = json.loads((OUT / "c2_noise_sparsity.json").read_text())["verdict"]
    r3 = json.loads((OUT / "c3_paired_worlds.json").read_text())["verdict"]
    rows = {
        "C1": {"verdict": "NOT SEPARABLE" if c1_ok else "CHECK FAILED", "label": voi["gated_B_same_eta"]["label"],
               "source": C1_SOURCE, "scope": "one parent per module"},
        "C2": {"verdict": r2["eps_free_channel"], "label": r2["eps_free_label"],
               "source": "out/c2_noise_sparsity.json#/verdict/eps_free_channel",
               "scope": "one mastery pattern per learner, noise rate not identified; with eps .05 known: "
                        + r2["eps_known_channel_at_5pct"]},
        "C3": {"verdict": r3["learning_curve"], "label": "EXACT-FINITE",
               "source": "out/c3_paired_worlds.json#/verdict/learning_curve",
               "scope": "LS-core at LearnerSim 948b067, n 1500; delayed new items separate: "
                        + str(r3["delayed_new_items_separate_tied_pairs"])},
    }
    n_ok = sum(r["verdict"].startswith("NOT SEPARABLE") and r["label"] in EXACT for r in rows.values())
    out = {"rows": rows, "rows_not_separable_exact": n_ok,
           "verdict": ("CALIBRATION PASSES: SEPARABLE-CELL RULE IN EFFECT" if n_ok == 3 else
                       f"CALIBRATION NOT YET: {3 - n_ok} OF 3 ROWS NOT SEPARABLE FROM EXACT RESULTS")}
    (OUT / "calibration.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["verdict"])


if __name__ == "__main__":
    c2()
    c3()
    calibration()
