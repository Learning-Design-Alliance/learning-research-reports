"""FL4 investigation diagnostic (2 Dec 2026; not part of the registration; spent seeds only, 0-7).

Reruns the G0 unit of guess_forms.py at N 400 on a spent seed, keeps its logs (scratch only), and reads the three FL4
worlds (NULL, STOCK3, CHALF) twice: as registered ("raw") and with the dead-column fix ("fixed": a covariate that is
all zero on the sample, `home` on simulated logs, is dropped by fe_logit with coefficient NaN; the fix sets that
coefficient and its covariance row/column to 0 before the ratio statistics, which changes nothing where no column is
dead, as on assist17). Writes <out>/fl4-<seed>.json. Usage: GF_SCRATCH=... python3 fl4_diag.py <out_dir> <seed> [N].
No corpus is read. Findings: FL4-INVESTIGATION.md.
"""
import sys, json, os, pickle
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guess_forms as GF
GC = GF.GC
OUT = Path(sys.argv[1]); seed = int(sys.argv[2])
assert seed < 178, "spent seeds only (178-185 are the registered reading)"; n = int(sys.argv[3]) if len(sys.argv) > 3 else 400
cap = {}
def read_logs(lg, seed_, fl4):
    cap["lg"] = lg
    return {}, None
GF.read_logs = read_logs
u = GF.run_unit("G0", seed, n, "release")
lg = cap["lg"]
lg.to_pickle(OUT / f"lg-{seed}.pkl")
F = GF.frame_of(lg)
_fit = GC.fit
def fit_fixed(*a, **k):
    r = _fit(*a, **k)
    dead = np.isnan(r["b"])
    r["dead"] = [nm for nm, d in zip(r["names"], dead) if d]
    r["b"] = np.where(dead, 0.0, r["b"]); V = r["V"].copy(); V[dead, :] = 0; V[:, dead] = 0; r["V"] = V
    return r
res = {"seed": seed, "rows": len(lg), "guess_share": float(lg.rapid.mean())}
c0 = GC.covariates(F, F.rapid, F.correct)
res["home_sd"] = float(np.std(c0["home"])); res["mc_sd"] = float(np.std(c0["mc"]))
res["pairs_by_bin"] = {k: int(((c0["_pbin"] == k)).sum()) for k in range(5)}  # answer rows
for wname, plant in (("NULL", {}), ("STOCK3", {"stock": 0.312}), ("CHALF", {"carry": 0.5})):
    flag = GF.plant_draw(F, plant, seed)
    cc = GC.covariates(F, flag, F.correct)
    GC.fit = _fit
    s = GC.all_stats(F, cc, flag, with_p=False)
    GC.fit = fit_fixed
    rC = fit_fixed(F, cc, flag, GC.MODEL_C)
    s2 = GC.all_stats(F, cc, flag, with_p=False)
    GC.fit = _fit
    keys = ("b_stock10", "rho_long", "rho_1", "rho_2", "rho_3", "b_sess_fail")
    res[wname] = {"raw": {k: {kk: s[k][kk] for kk in ("b", "lo", "hi")} for k in keys},
                  "fixed": {k: {kk: s2[k][kk] for kk in ("b", "lo", "hi")} for k in keys},
                  "dead_C": rC["dead"], "share": float(flag.mean())}
(OUT / f"fl4-{seed}.json").write_text(json.dumps(res, indent=1, default=float))
print(seed, "done", flush=True)
