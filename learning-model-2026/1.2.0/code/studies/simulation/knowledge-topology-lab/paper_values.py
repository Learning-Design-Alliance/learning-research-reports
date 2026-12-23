"""The numbers learning-model-2026 1.2.0 prints for its research question on observability (Section 5.4), each read
from the lab's committed outputs and checked against the printed string (18 Dec 2026).

Reads no corpus and runs no simulation. Every value is taken from an output file this lab committed (paths below,
relative to this folder), rounded once from the unrounded source in the way the article prints it, and compared with
the article's printed string. A mismatch stops the script (exit 1): a value it cannot match is a paper error to fix,
never an exception to keep (release-pipeline, the figure rule). Two runs write byte-identical output.

What it reads, and the label each value carries in the article:
  out/c2_noise_sparsity.json          C2: mastery noise and sparsity (SYMBOLIC tie; EXACT-FINITE n with eps known)
  out/c3_paired_worlds.json           C3: the paired-worlds tie in LS-core (EXACT-FINITE)
  out/map/r1_arity.json               R1d: what a pairwise channel can certify (SOLVER-PROVED-BOUNDED optima)
  out/map/r4_selfselect.json          R4: self-selected help (EXACT-FINITE; bounds SOLVER-PROVED-BOUNDED)
  out/map/r5_susceptibility.json      R5b: the spillover a one-lag reading assigns a common factor (SYMBOLIC)
  out/claim/entail_selftest.json      R7: the joint claim four marginals of .9 entail (exact law)
  out/claim/e3_transfer_check.json    R8: forecast gain against a transfer effect (SOLVER-PROVED-BOUNDED)
  dx/out/dx_grid.json                 D1: the cost of reading probes that teach as if they only measure (EXACT-FINITE)
  fiber/out/fiber_lab.json            G1-G3: which grains are exact Markov states, on the model variants without the
                                      composability state (the rest of the fiber lab reads code that is not in
                                      LearnerSim 1.2.0 and is not printed)
  osse/out/reading.json, osse/out/reading-superseded-r0.json
                                      O1-O5: the observing-system simulation (SIMULATION; LearnerSim code identical to
                                      the 1.2.0 release head; the delayed-probe clock check found its
                                      delayed readings unaffected)

    python3 paper_values.py            # writes out/paper-values.json; exit 1 on any mismatch
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "paper-values.json"


def load(rel):
    return json.loads((HERE / rel).read_text())


def f2(x, d):
    """Round once to d decimals, printed with a leading zero and a U+2212 minus where negative."""
    s = f"{x:.{d}f}"
    return s.replace("-", "\u2212")


def sgn(x, d):
    s = f"{x:+.{d}f}"
    return s.replace("-", "\u2212")


def build():
    v = {}

    def put(key, src, value, printed, label):
        v[key] = {"source": src, "value": value, "printed": printed, "label": label}

    c2 = load("out/c2_noise_sparsity.json")
    for e in ("0.05", "0.10"):
        n = math.ceil(c2["eps"][e]["n_upper_bound"])
        put(f"c2_n_eps_{e}", "out/c2_noise_sparsity.json#/eps/" + e + "/n_upper_bound", c2["eps"][e]["n_upper_bound"],
            str(n), "EXACT-FINITE")

    c3 = load("out/c3_paired_worlds.json")
    tie = c3["verdict"]["tie_set_c_half"]
    put("c3_tie_lo", "out/c3_paired_worlds.json#/verdict/tie_set_c_half/0", tie[0], f2(float(tie[0]), 1), "EXACT-FINITE")
    put("c3_tie_hi", "out/c3_paired_worlds.json#/verdict/tie_set_c_half/1", tie[-1], f2(float(tie[-1]), 1),
        "EXACT-FINITE")
    gaps = [c3["c_half_grid"][m]["target_gap"] for m in tie]
    put("c3_gap_lo", "out/c3_paired_worlds.json#/c_half_grid/<tie>/target_gap", min(gaps), f2(min(gaps), 3),
        "EXACT-FINITE")
    put("c3_margin", "out/c3_paired_worlds.json#/margin", c3["margin"], f2(c3["margin"], 2), "EXACT-FINITE")
    put("c3_n", "out/c3_paired_worlds.json#/n", c3["n"], f"{c3['n']:,}", "EXACT-FINITE")

    r1 = load("out/map/r1_arity.json")["z3_pairwise_support"]
    put("r1d_or", "out/map/r1_arity.json#/z3_pairwise_support/OR/max_mass_on_c_alone_matching_all_pairs",
        r1["OR"]["max_mass_on_c_alone_matching_all_pairs"], r1["OR"]["max_mass_on_c_alone_matching_all_pairs"],
        "SOLVER-PROVED-BOUNDED")
    put("r1d_add", "out/map/r1_arity.json#/z3_pairwise_support/ADD/max_mass_on_c_alone_matching_all_pairs",
        r1["ADD"]["max_mass_on_c_alone_matching_all_pairs"], r1["ADD"]["max_mass_on_c_alone_matching_all_pairs"],
        "SOLVER-PROVED-BOUNDED")
    put("r1d_and", "out/map/r1_arity.json#/z3_pairwise_support/AND/max_mass_on_c_alone_matching_all_pairs",
        r1["AND"]["max_mass_on_c_alone_matching_all_pairs"], r1["AND"]["max_mass_on_c_alone_matching_all_pairs"],
        "SOLVER-PROVED-BOUNDED")

    r4 = load("out/map/r4_selfselect.json")
    true_ate, naive = F(r4["ate_true"]), F(r4["naive_logged_difference"])
    put("r4_true_ate", "out/map/r4_selfselect.json#/ate_true", r4["ate_true"], sgn(float(true_ate), 2), "EXACT-FINITE")
    put("r4_naive", "out/map/r4_selfselect.json#/naive_logged_difference", r4["naive_logged_difference"],
        sgn(float(naive), 2), "EXACT-FINITE")
    wc = r4["ate_bounds"]["manski_worst_case"]
    put("r4b_lo", "out/map/r4_selfselect.json#/ate_bounds/manski_worst_case/min", wc["min"], sgn(float(F(wc["min"])), 3),
        "SOLVER-PROVED-BOUNDED")
    put("r4b_hi", "out/map/r4_selfselect.json#/ate_bounds/manski_worst_case/max", wc["max"], sgn(float(F(wc["max"])), 3),
        "SOLVER-PROVED-BOUNDED")
    cells = {(c["channel"], c["design"]): c for c in r4["cells"]}
    put("r4c_assigned", "out/map/r4_selfselect.json#/cells/1/n_alpha", cells[("CHOICE-OUTCOME", "ASSIGNED")]["n_alpha"],
        str(cells[("CHOICE-OUTCOME", "ASSIGNED")]["n_alpha"]), "EXACT-FINITE")
    put("r4c_pretest", "out/map/r4_selfselect.json#/cells/2/n_alpha", cells[("PRETEST", "SELF")]["n_alpha"],
        str(cells[("PRETEST", "SELF")]["n_alpha"]), "EXACT-FINITE")

    r5 = load("out/map/r5_susceptibility.json")["worlds"]
    put("r5b_spill", "out/map/r5_susceptibility.json#/worlds/VAR-TWIN/spillover_1_to_2",
        r5["VAR-TWIN"]["spillover_1_to_2"], r5["VAR-TWIN"]["spillover_1_to_2"], "SYMBOLIC")

    ent = load("out/claim/entail_selftest.json")["fixtures"]
    for key, fx in (("r7_marg", "marginals"), ("r7_within", "within_context_pairs"), ("r7_pairs", "all_pairs")):
        lo, hi = (F(x) for x in ent[fx]["interval"])
        put(key + "_lo", f"out/claim/entail_selftest.json#/fixtures/{fx}/interval/0", str(lo), f2(float(lo), 2),
            "SOLVER-PROVED-BOUNDED")
        put(key + "_hi", f"out/claim/entail_selftest.json#/fixtures/{fx}/interval/1", str(hi), f2(float(hi), 2),
            "SOLVER-PROVED-BOUNDED")

    tr = load("out/claim/e3_transfer_check.json")["claims"]["T2"]["grid"]
    gains = {}
    for g in tr:
        gains.setdefault(g["gain_source"], g["gain_nats"])
    put("r8_gain_near", "out/claim/e3_transfer_check.json#/claims/T2/grid/0/gain_nats", gains["COVAR-NEAR"],
        sgn(gains["COVAR-NEAR"], 5), "SOLVER-PROVED-BOUNDED")
    put("r8_gain_gk16", "out/claim/e3_transfer_check.json#/claims/T2/grid/4/gain_nats", gains["COVAR-OVER-GK16"],
        sgn(gains["COVAR-OVER-GK16"], 5), "SOLVER-PROVED-BOUNDED")
    lo = min(F(g["ate_interval"][0]) for g in tr)
    hi = max(F(g["ate_interval"][1]) for g in tr)
    put("r8_ate_lo", "out/claim/e3_transfer_check.json#/claims/T2/grid/*/ate_interval/0 (min)", str(lo),
        sgn(float(lo), 2), "SOLVER-PROVED-BOUNDED")
    put("r8_ate_hi", "out/claim/e3_transfer_check.json#/claims/T2/grid/*/ate_interval/1 (max)", str(hi),
        sgn(float(hi), 2), "SOLVER-PROVED-BOUNDED")
    put("r8_n_grid", "out/claim/e3_transfer_check.json#/claims/T2/grid (length)", len(tr), str(len(tr)),
        "SOLVER-PROVED-BOUNDED")
    rates = sorted({F(g["base_rate"]) for g in tr})
    put("r8_n_rates", "out/claim/e3_transfer_check.json#/claims/T2/grid/*/base_rate (distinct)", len(rates),
        str(len(rates)), "SOLVER-PROVED-BOUNDED")
    put("r8_rate_lo", "out/claim/e3_transfer_check.json#/claims/T2/grid/*/base_rate (min)", str(rates[0]),
        f2(float(rates[0]), 1)[1:], "SOLVER-PROVED-BOUNDED")
    put("r8_rate_hi", "out/claim/e3_transfer_check.json#/claims/T2/grid/*/base_rate (max)", str(rates[-1]),
        f2(float(rates[-1]), 1)[1:], "SOLVER-PROVED-BOUNDED")
    put("r8_n_gains", "out/claim/e3_transfer_check.json#/claims/T2/grid/*/gain_source (distinct)", len(gains),
        str(len(gains)), "SOLVER-PROVED-BOUNDED")

    dx = load("dx/out/dx_grid.json")["regret"]
    act = "probes act (a_probe > 0 or phi > 0)"
    static_claim = max(dx["CLAIM_NOW"][act][p]["max"] for p in ("EVSI-static", "EC2-static"))
    static_route = max(dx["ROUTE"][act][p]["max"] for p in ("EVSI-static", "EC2-static"))
    aware_evsi = dx["CLAIM_NOW"][act]["EVSI-aware"]["max"]
    aware_ec2 = dx["CLAIM_NOW"][act]["EC2-aware"]["max"]
    put("d1_static_claim", "dx/out/dx_grid.json#/regret/CLAIM_NOW/<probes act>/{EVSI,EC2}-static/max (larger)",
        static_claim, f2(static_claim, 2), "EXACT-FINITE")
    put("d1_static_route", "dx/out/dx_grid.json#/regret/ROUTE/<probes act>/{EVSI,EC2}-static/max (larger)",
        static_route, f2(static_route, 2), "EXACT-FINITE")
    put("d1_aware_claim_evsi", "dx/out/dx_grid.json#/regret/CLAIM_NOW/<probes act>/EVSI-aware/max",
        aware_evsi, f2(aware_evsi, 2), "EXACT-FINITE")
    put("d1_aware_claim_ec2", "dx/out/dx_grid.json#/regret/CLAIM_NOW/<probes act>/EC2-aware/max",
        aware_ec2, f2(aware_ec2, 2), "EXACT-FINITE")

    fl = load("fiber/out/fiber_lab.json")["models"]
    n_avg = n_avg_lump = n_kc = n_kc_lump = 0
    avg_combos = set()
    for k, model in fl.items():
        if "comp=off" not in k:
            continue
        coupled_or_forget = "coupling=default" in k or "forget=1" in k
        for mname, menu in model["menus"].items():
            for g, gv in menu["grains"].items():
                if g in ("SKILL_MEAN", "MODULE_MEAN") and coupled_or_forget:
                    n_avg += 1
                    avg_combos.add((k, mname))
                    n_avg_lump += bool(gv["strong_lumpable"])
                if g == "KC_LEVELS" and "forget=0" in k:
                    n_kc += 1
                    n_kc_lump += bool(gv["strong_lumpable"])
    put("g_avg_combos", "fiber/out/fiber_lab.json#/models/*comp=off*/menus/* (variant and menu pairs with an average)",
        len(avg_combos), str(len(avg_combos)), "EXACT-FINITE")
    for key, val in (("g_avg_cells", n_avg), ("g_avg_lumpable", n_avg_lump), ("g_kc_cells", n_kc),
                     ("g_kc_lumpable", n_kc_lump)):
        put(key, "fiber/out/fiber_lab.json#/models/*comp=off*/menus/*/grains (count)", val, str(val), "EXACT-FINITE")

    osse = load("osse/out/reading.json")
    r0 = load("osse/out/reading-superseded-r0.json")
    called = len(osse["right"]) + len(osse["wrong"])
    put("osse_right", "osse/out/reading.json#/right (length)", len(osse["right"]), str(len(osse["right"])),
        "SIMULATION")
    put("osse_called", "osse/out/reading.json#/right+wrong (length)", called, str(called), "SIMULATION")
    put("osse_r0_right", "osse/out/reading-superseded-r0.json#/right (length)", len(r0["right"]),
        str(len(r0["right"])), "SIMULATION")
    for key, fam, des in (("dur_novel", "DUR", "NOVEL"), ("dur_paired", "DUR", "PAIRED"), ("dur_log", "DUR", "LOG"),
                          ("route_prepost", "ROUTE", "PREPOST"), ("xfer_prepost", "XFER", "PREPOST"),
                          ("predir_prepost", "PRE-DIR", "PREPOST"), ("predir_order", "PRE-DIR", "ORDER")):
        c = osse["cells"][fam][des]
        lo, hi = c["nstar_90"]
        put("osse_" + key, f"osse/out/reading.json#/cells/{fam}/{des}/nstar", c["nstar"], f"{round(c['nstar']):,}",
            "SIMULATION")
        put("osse_" + key + "_lo", f"osse/out/reading.json#/cells/{fam}/{des}/nstar_90/0", lo, f"{round(lo):,}",
            "SIMULATION")
        put("osse_" + key + "_hi", f"osse/out/reading.json#/cells/{fam}/{des}/nstar_90/1", hi, f"{round(hi):,}",
            "SIMULATION")
    return v


# The strings the article prints (Section 5.4). Each must equal the value's printed form.
PRINTED = {
    "c2_n_eps_0.05": "80", "c2_n_eps_0.10": "131",
    "c3_tie_lo": "0.5", "c3_tie_hi": "0.6", "c3_gap_lo": "0.095", "c3_margin": "0.08", "c3_n": "1,500",
    "r1d_or": "113/1296", "r1d_add": "487/10368", "r1d_and": "0",
    "r4_true_ate": "+0.15", "r4_naive": "\u22120.29", "r4b_lo": "\u22120.645", "r4b_hi": "+0.355",
    "r4c_assigned": "76", "r4c_pretest": "15",
    "r5b_spill": "4/11",
    "r7_marg_lo": "0.60", "r7_marg_hi": "0.90", "r7_within_lo": "0.62", "r7_within_hi": "0.81",
    "r7_pairs_lo": "0.63", "r7_pairs_hi": "0.66",
    "r8_gain_near": "+0.00119", "r8_gain_gk16": "+0.00040", "r8_ate_lo": "\u22120.49", "r8_ate_hi": "+0.52",
    "r8_n_grid": "8", "r8_n_rates": "4", "r8_rate_lo": ".6", "r8_rate_hi": ".9", "r8_n_gains": "2",
    "d1_static_claim": "0.46", "d1_static_route": "0.53", "d1_aware_claim_evsi": "0.11", "d1_aware_claim_ec2": "0.16",
    "g_avg_combos": "21", "g_avg_cells": "27", "g_avg_lumpable": "0", "g_kc_cells": "22", "g_kc_lumpable": "22",
    "osse_right": "23", "osse_called": "27", "osse_r0_right": "10",
    "osse_dur_novel": "228", "osse_dur_novel_lo": "196", "osse_dur_novel_hi": "259",
    "osse_dur_paired": "269", "osse_dur_paired_lo": "217", "osse_dur_paired_hi": "311",
    "osse_dur_log": "569", "osse_dur_log_lo": "427", "osse_dur_log_hi": "779",
    "osse_route_prepost": "94", "osse_route_prepost_lo": "79", "osse_route_prepost_hi": "105",
    "osse_xfer_prepost": "41", "osse_xfer_prepost_lo": "37", "osse_xfer_prepost_hi": "45",
    "osse_predir_prepost": "4,195", "osse_predir_prepost_lo": "2,362", "osse_predir_prepost_hi": "6,542",
    "osse_predir_order": "21,523", "osse_predir_order_lo": "5,092", "osse_predir_order_hi": "64,232",
}


def main():
    v = build()
    bad = [f"{k}: source gives {v[k]['printed']!r}, article prints {p!r}" for k, p in PRINTED.items()
           if k not in v or v[k]["printed"] != p]
    missing = sorted(set(v) - set(PRINTED))
    if bad or missing:
        print("PAPER VALUES DO NOT MATCH", *bad, *(f"{k}: not in PRINTED" for k in missing), sep="\n  ")
        sys.exit(1)
    OUT.write_text(json.dumps({"values": v}, indent=1, sort_keys=True, default=str) + "\n")
    print(f"PAPER VALUES MATCH: {len(v)} values; wrote {OUT.relative_to(HERE)}")


if __name__ == "__main__":
    main()
