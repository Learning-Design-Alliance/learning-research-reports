"""Floor rule version 3 with the floor review's two amendments, rehearsed per gap bin out to 28-56 and 56+ days (7 Nov 2026; flight
2's retention test on Algebra I 2006-07 half B). Nothing is registered here.

Priors (committed before this ran): out/ledger/prior-flight2-retention-prep-1107.json.
Write-up: out/audit/flight2-retention-prep-2026-11-07.md. Aggregates: out/audit/flight2-retention-prep-2026-11-07.json.

Reads corpora (both SPENT; only through the existing row caches and the stored floor worlds in the scratch root ($FLOOR_V3_ROOT),
exactly as reflight_floor_v3_rehearsal.py, whose world list, paths and summaries this imports):
  - A: KDD Cup 2010 Algebra I 2006-07 half A (DataShop; research use, no redistribution), spent by the re-flight.
  - bridge06: KDD Cup 2010 Bridge to Algebra 2006-07 (DataShop ds4524; research use, no redistribution), spent by
    flight 1.
Half B is not read here (its structure count is reflight_halfa_structure.py --half B, non-outcome fields only). No new
world is fitted: the 20 nulls (10 plain, 5 slopes, 5 itemfreq) and the phi .15 / .3 / .6 worlds of the v3 rehearsal are
re-scored on new row selections. No new environment variable.

THE AMENDED RULE, per bin (the floor review): N-centring: the 20 nulls' pooled mean T with its t-CI inside +-.005;
N-calibration: across-world SD / median bootstrap SE in [0.8, 1.25] and at most 3 of 20 CIs excluding 0; FAMILY
(amendment 1): each family's mean systematic part T(p_true - pred) inside +-.0025 (the point mean of T beside);
S: phi .3's CI below 0; K: phi .15 and .6 CIs below 0 and T monotone in phi. Amendment 2 is this file: the bins past
28 days.

Row selections (statistic version 2's arithmetic throughout, flight1_bridge06.stat(2, ...)):
  registered-1-28   the registered context (gap rows 1-28 d, same-session rows paired on them): reproduces the v3
                    rehearsal's pooled T to 1e-12 (the plumbing check).
  short bins        1-3, 3-7, 7-14, 14-28: the rehearsal's per-bin construction (gap rows in the bin; same rows as
                    registered).
  long bins         28-56 = [28, 56) and 56+ = [56, inf): gap rows in the bin; same-session rows (< 1 h) on any
                    (learner, KC combination) with a return >= 1 d, i.e. the registered pairing with the 28-day cap
                    lifted (prior file, definitions_fixed_now).
  all-returns       gap rows >= 1 d, the long bins' pairing: the pooled statistic flight 2 could register.

    python3 reflight_floor_v3_longbins.py --corpus A
    python3 reflight_floor_v3_longbins.py --corpus bridge06

Ported to learning-simulator (28 Nov 2026) for the flight 2 scorer, which calls its functions: paths only changed (the
row caches and worlds sit under $FLOOR_V3_ROOT, the records the study kept in its out/audit/ folder under
$FLOOR_V3_ROOT/out; flight 1's and the re-flight's outputs come from $FLIGHT1_OUT and $REFLIGHT_SCRATCH/records).
"""
from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflight_floor_v3_rehearsal as R  # noqa: E402  (sets FLIGHT1_SCRATCH from --corpus before F is imported)

import numpy as np  # noqa: E402

F = R.F
OUT = R.V3_ROOT / "out" / "audit" / "flight2-retention-prep-2026-11-07.json"
FAM_EDGE = 0.0025
SHORT = [(1, 3), (3, 7), (7, 14), (14, 28.0001)]
LONG = [(28, 56), (56, float("inf"))]


def contexts(df):
    base = F.ctx_for(df)
    g = np.nan_to_num(df.gap_days.values, nan=-1.0)
    cs = {"registered-1-28": base}
    for lo, hi in SHORT:
        cs[f"{lo}-{int(hi)}"] = F.ctx_for(df, (g >= lo) & (g < hi) | ~base.gap_rows)
    ret = g >= 1.0
    K = int(base.k.max()) + 1
    pair = np.zeros(base.nl * K, bool)
    pair[base.u[ret] * K + base.k[ret]] = True
    same = base.same_any & pair[base.u * K + base.k]
    for name, sel in [("28-56", (g >= 28) & (g < 56)), ("56+", g >= 56), ("all-returns", ret)]:
        c = copy.copy(base)
        c.gap_rows = sel
        c.same_rows = same
        cs[name] = c
    return cs


def judge(ctx, worlds, phis):
    W = []
    for fam, name, z in worlds:
        r = R.summ(*F.stat(2, ctx, z["y"] - z["pred"]))
        sy = float(F.stat(2, ctx, z["p_true"] - z["pred"])[0].mean())
        nz = R.summ(*F.stat(2, ctx, z["y"] - z["p_true"]))
        W.append({"family": fam, "world": name, "T": r["T"], "ci": r["ci"], "boot_se": r["boot_se"],
                  "covers0": r["covers0"], "systematic": sy, "noise": nz["T"], "noise_covers0": nz["covers0"],
                  "learners": r["learners"], "gap_rows": r["gap_rows"]})
    P = R.pooled([w["T"] for w in W])
    med = float(np.median([w["boot_se"] for w in W]))
    ratio = P["sd"] / med
    n_ex = sum(not w["covers0"] for w in W)
    fams = {}
    for f in ("plain", "slopes", "itemfreq"):
        s = [w for w in W if w["family"] == f]
        fams[f] = {"k": len(s), "mean_T": float(np.mean([w["T"] for w in s])),
                   "mean_systematic": float(np.mean([w["systematic"] for w in s])),
                   "mean_noise": float(np.mean([w["noise"] for w in s])),
                   "ci_excluding_0": sum(not w["covers0"] for w in s)}
        fams[f]["systematic_inside"] = bool(abs(fams[f]["mean_systematic"]) <= FAM_EDGE)
        fams[f]["point_T_inside"] = bool(abs(fams[f]["mean_T"]) <= R.EDGE)
    ph = {}
    for name, z in phis.items():
        r = R.summ(*F.stat(2, ctx, z["y"] - z["pred"]))
        tr = float(F.stat(2, ctx, z["p_true"] - z["p_noforget"])[0].mean())
        ph[name] = {"T": r["T"], "ci": r["ci"], "truth": tr, "learners": r["learners"], "gap_rows": r["gap_rows"]}
    S = ph["phi0.3"]["ci"][1] < 0
    K = bool(ph["phi0.15"]["ci"][1] < 0 and ph["phi0.6"]["ci"][1] < 0
             and ph["phi0.6"]["T"] < ph["phi0.3"]["T"] < ph["phi0.15"]["T"])
    rule = {"N_centring": P["inside"], "N_calibration": bool(R.CAL[0] <= ratio <= R.CAL[1] and n_ex <= R.MAX_EXCL),
            "family_systematic": all(v["systematic_inside"] for v in fams.values()), "S": bool(S), "K": K}
    return {"learners": W[0]["learners"], "gap_rows": W[0]["gap_rows"], "pooled": P, "sd_over_median_boot_se": ratio,
            "median_boot_se": med, "ci_excluding_0": n_ex,
            "noise_ci_coverage": float(np.mean([w["noise_covers0"] for w in W])), "families": fams, "phi": ph,
            "rule": rule, "pass": all(rule.values()), "worlds": W}


def main():
    corpus = R.CORPUS
    os.nice(19)
    df, _ = F.rows("main")
    def load(p, keys):
        z = np.load(p)
        return {k: z[k] for k in keys}
    worlds = [(f, n, load(R.world_path(f, n), ("y", "pred", "p_true"))) for f, n, _ in R.world_list()]
    phis = {n: load(F.JOBS / f"floor-world-{n}.npz", ("y", "pred", "p_true", "p_noforget"))
            for n in ("phi0.15", "phi0.3", "phi0.6")}
    cs = contexts(df)
    out = {"corpus": corpus, "bins": {}}
    prev_reh = json.loads((R.OUT).read_text())[corpus]
    for name, ctx in cs.items():
        out["bins"][name] = judge(ctx, worlds, phis)
        b = out["bins"][name]
        F.log(corpus, name, "PASS" if b["pass"] else "FAIL", b["rule"], round(b["pooled"]["mean"], 4),
              [round(x, 4) for x in b["pooled"]["ci"]], b["learners"], b["gap_rows"])
    # plumbing: the registered context reproduces the v3 rehearsal's pooled mean and phi .3
    d1 = abs(out["bins"]["registered-1-28"]["pooled"]["mean"] - prev_reh["rule"]["N_centring"]["pooled"]["mean"])
    d2 = abs(out["bins"]["registered-1-28"]["phi"]["phi0.3"]["T"] - prev_reh["phi"]["phi0.3"]["T"])
    out["reproduce_v3_rehearsal"] = {"pooled_mean_diff": d1, "phi0.3_diff": d2}
    assert d1 < 1e-12 and d2 < 1e-12, (d1, d2)
    for name in ("1-3", "3-7", "7-14", "14-28"):
        d = abs(out["bins"][name]["phi"]["phi0.3"]["T"] - prev_reh["phi"]["phi0.3"]["bins"][name]["T"])
        assert d < 1e-12, (name, d)
    for b in out["bins"].values():
        for w in b["worlds"]:
            del w["ci"]
    prev = json.loads(OUT.read_text()) if OUT.exists() else {}
    prev[corpus] = out
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(prev, indent=1))


if __name__ == "__main__":
    main()
