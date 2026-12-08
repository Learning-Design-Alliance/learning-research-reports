"""Floor rule version 3 rehearsal (7 Nov 2026; the floor audit's proposal): the retention floor for flight 2, rehearsed on the two
SPENT corpora before anything is registered.

Rule text, predictions and world list were committed first: out/audit/retention-floor-v3-rehearsal-2026-11-07-priors.md.
Write-up: out/audit/retention-floor-v3-rehearsal-2026-11-07.md. Aggregates: out/audit/retention-floor-v3-rehearsal-2026-11-07.json.

Reads corpora (both SPENT; only through the existing row caches and stored floor worlds in the scratch root ($FLOOR_V3_ROOT)):
  - A: KDD Cup 2010 Algebra I 2006-07 half A (DataShop; research use, no redistribution), spent by the re-flight, read
    from the re-flight's row cache <root>/reflight/algebra0607-A/cache (sha256 checked against the sealed manifest by
    the floor audit; here its stored worlds are re-scored to the recorded T as the plumbing check).
  - bridge06: KDD Cup 2010 Bridge to Algebra 2006-07 (DataShop ds4524; research use, no redistribution), spent by
    flight 1, read from flight 1's row cache <root>/flight1 (md5 checked against out/harness.json's rows md5).
Half B and every untouched KDD file are never opened. score_reflight.py is not re-run; out/sealed/ and reflight.PINNED
files are not read or written. Paths are CLI-fixed (no new environment variable); FLIGHT1_SCRATCH is set in-process
so flight1_bridge06.rows() reads the chosen cache. Raw rows and per-row worlds stay in <root>/floor-v3/.

Worlds (fixed before the run, priors file):
  plain     the registered construction (flight1_bridge06.planted_world's body, phi 0): stored null-a/b/c (seeds
            101-103) and seeds 1001-1007. On half A seeds 1001-1007 are the floor audit's stored it1000 worlds (same
            construction and fit), reused, not refitted.
  slopes    learning slopes varying by learner and by KC combination: 0.3 x L_u x M_c x log1p(opp), log L_u ~ N(0, .5)
            per learner, log M_c ~ N(0, .5) per KC combination (the unit opp counts on); seeds 2001-2005.
  itemfreq  item difficulty correlated with the item's corpus rows: delta_i = -0.5 z_i + sqrt(.75) e_i, z_i the
            standardised log row count of item i over items, e_i ~ N(0, 1) (frequent items easier); seeds 3001-3005.
  Best-LR on every world as on the real data: kt_check.encode, kt_check.folds, C 1 (the harness chose C 1 in every
  fold of both corpora), max_iter 1000, out of fold.
Statistic: flight1_bridge06.stat(2, ...) (version 2's arithmetic), on all rows, CI by flight1_bridge06.summarise.

    python3 reflight_floor_v3_rehearsal.py --corpus A --worlds [--workers 3]
    python3 reflight_floor_v3_rehearsal.py --corpus bridge06 --worlds
    python3 reflight_floor_v3_rehearsal.py --corpus A --score      # then bridge06; writes the aggregate JSON
Controls: the stored worlds' version-2 T and CI must reproduce the recorded values to 1e-12 before anything else is
read; the noise term T(y - p_true) of every null is the planted-zero control (its CI coverage is reported).

Ported to learning-simulator (28 Nov 2026) for the flight 2 scorer, which calls its functions: paths only changed (the
row caches and worlds sit under $FLOOR_V3_ROOT, the records the study kept in its out/audit/ folder under
$FLOOR_V3_ROOT/out; flight 1's and the re-flight's outputs come from $FLIGHT1_OUT and $REFLIGHT_SCRATCH/records).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3_ROOT = Path(os.environ.get("FLOOR_V3_ROOT", "/tmp/floor-v3-root"))   # the study's scratch root, as a variable
CACHES = {"A": V3_ROOT / "reflight" / "algebra0607-A" / "cache", "bridge06": V3_ROOT / "flight1"}
AUDIT_WORLDS = V3_ROOT / "floor-audit" / "worlds"      # the floor audit's extra half-A worlds (null-s100X-it1000.npz)
OUT = V3_ROOT / "out" / "audit" / "retention-floor-v3-rehearsal-2026-11-07.json"
F1_OUT = Path(os.environ.get("FLIGHT1_OUT", str(V3_ROOT / "flight1" / "out")))
RF_RECORDS = Path(os.environ.get("REFLIGHT_SCRATCH", str(V3_ROOT / "reflight"))) / "records"
PLAIN_SEEDS = list(range(1001, 1008))
SLOPE_SEEDS = list(range(2001, 2006))
ITEM_SEEDS = list(range(3001, 3006))
EDGE = 0.005
CAL = (0.8, 1.25)
MAX_EXCL = 3


def _corpus():
    a = sys.argv
    return a[a.index("--corpus") + 1] if "--corpus" in a else None


CORPUS = _corpus()
if CORPUS is not None:
    os.environ["FLIGHT1_SCRATCH"] = str(CACHES[CORPUS])
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
sys.path.insert(0, str(HERE.parent))      # model/: E3
sys.path.insert(0, str(HERE))             # model/flights/: flight1_bridge06, dry_flight

import numpy as np  # noqa: E402

import flight1_bridge06 as F  # noqa: E402

WORK = V3_ROOT / "floor-v3" / (CORPUS or "none")


def world_list():
    w = [("plain", n, None) for n in F.NULLS] + [("plain", f"s{s}", s) for s in PLAIN_SEEDS]
    w += [("slopes", f"s{s}", s) for s in SLOPE_SEEDS] + [("itemfreq", f"s{s}", s) for s in ITEM_SEEDS]
    return w


def world_path(family, name):
    if family == "plain" and name in F.NULLS:
        return F.JOBS / f"floor-world-{name}.npz"
    if family == "plain" and CORPUS == "A":
        return AUDIT_WORLDS / f"null-{name}-it1000.npz"
    return WORK / f"null-{family}-{name}.npz"


def truth(df, family, seed):
    rng = np.random.default_rng(seed)
    nl, I = int(df.user_id.max()) + 1, int(df.item_id.max()) + 1
    u, i, c = df.user_id.values, df.item_id.values, df.combo.values
    alpha = rng.normal(0, 1, nl)
    delta = rng.normal(0, 1, I)
    slope = 0.3
    if family == "slopes":
        Lu = np.exp(rng.normal(0, 0.5, nl))
        Mc = np.exp(rng.normal(0, 0.5, int(c.max()) + 1))
        slope = 0.3 * Lu[u] * Mc[c]
    elif family == "itemfreq":
        lc = np.log(np.maximum(np.bincount(i, minlength=I), 1).astype(float))
        z = (lc - lc.mean()) / lc.std()
        delta = -0.5 * z + np.sqrt(0.75) * delta
    base = alpha[u] - delta[i] + slope * np.log1p(df.opp.values)
    pt = 1 / (1 + np.exp(-base))
    y = (rng.random(len(df)) < pt).astype(np.int32)
    return y, pt


def job(family, name, seed):
    from sklearn.linear_model import LogisticRegression
    import warnings
    fp = world_path(family, name)
    if fp.exists():
        return str(fp), "present"
    t0 = time.time()
    df, Q = F.rows("main")
    y, pt = truth(df, family, seed)
    KT = F.kt()
    sim = df[["user_id", "item_id", "timestamp", "skill_id"]].copy()
    sim["correct"] = y
    X = KT.encode(sim, Q, True)
    pred = np.zeros(len(sim))
    users = sim.user_id.values
    iters = []
    for tu in KT.folds(np.unique(users)):
        tem = np.isin(users, tu)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = LogisticRegression(solver="lbfgs", max_iter=1000, C=1.0).fit(X[~tem], y[~tem])
        iters.append(int(m.n_iter_[0]))
        pred[tem] = m.predict_proba(X[tem])[:, 1]
    WORK.mkdir(parents=True, exist_ok=True)
    tmp = fp.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, y=y, pred=pred, p_true=pt, iters=np.array(iters))
    tmp.rename(fp)
    return str(fp), f"{time.time() - t0:.0f}s iters {iters}"


def worlds(args):
    from concurrent.futures import ProcessPoolExecutor
    os.nice(19)
    todo = [(f, n, s) for f, n, s in world_list() if not world_path(f, n).exists()]
    F.log("todo", CORPUS, len(todo))
    with ProcessPoolExecutor(max_workers=min(3, args.workers)) as ex:
        for r in ex.map(job, *zip(*todo)):
            F.log("world", CORPUS, *r)


def summ(D, meta):
    import retention_v2 as RV
    r = F.summarise(D, meta)
    rng = np.random.default_rng(3)                 # the same draws summarise uses, for the bootstrap SE
    n = len(D)
    b = np.array([D[rng.integers(0, n, n)].mean() for _ in range(RV.B)])
    r["boot_se"] = float(b.std(ddof=1))
    r["covers0"] = bool(r["ci"][0] <= 0 <= r["ci"][1])
    return r


def tcrit(k):
    from scipy.stats import t
    return float(t.ppf(0.975, k - 1))


def pooled(T):
    T = np.asarray(T, float)
    k = len(T)
    m, sd = float(T.mean()), float(T.std(ddof=1))
    h = tcrit(k) * sd / np.sqrt(k)
    return {"k": k, "mean": m, "sd": sd, "se": sd / np.sqrt(k), "ci": [m - h, m + h],
            "inside": bool(-EDGE <= m - h and m + h <= EDGE)}


def recorded_floor():
    if CORPUS == "A":
        return json.loads((RF_RECORDS / "reflight-RESULT.json").read_text())["floor"]["all"]["worlds"]
    f = json.loads((F1_OUT / "floor.json").read_text())
    return f["versions"]["2"]["all"]["worlds"]


def recorded_real():
    if CORPUS == "A":
        r = json.loads((RF_RECORDS / "reflight-RESULT.json").read_text())["retention"]["all"]
    else:
        r = json.loads((F1_OUT / "flight1.json").read_text())[
            "retention"]["all"]
    return {m: {"T": r[m]["T"], "ci": r[m]["ci"]} for m in ("Best-LR", "E3") if m in r}


def score(args):
    df, _ = F.rows("main")
    ctx = F.ctx_for(df)
    rec = recorded_floor()
    out = {"corpus": CORPUS, "reproduce": {}, "worlds": [], "phi": {}}
    # (1) plumbing: the stored six worlds reproduce their recorded version-2 T and CI
    for name in F.FLOOR_WORLDS:
        z = np.load(F.JOBS / f"floor-world-{name}.npz")
        r = F.summarise(*F.stat(2, ctx, z["y"] - z["pred"]))
        d = max(abs(r["T"] - rec[name]["T"]), *(abs(a - b) for a, b in zip(r["ci"], rec[name]["ci"])))
        out["reproduce"][name] = d
        assert d < 1e-12, (name, d)
    F.log("reproduced", CORPUS, out["reproduce"])
    # (2) the 20 nulls
    for fam, name, seed in world_list():
        z = np.load(world_path(fam, name))
        r = summ(*F.stat(2, ctx, z["y"] - z["pred"]))
        nz = summ(*F.stat(2, ctx, z["y"] - z["p_true"]))
        sy = F.stat(2, ctx, z["p_true"] - z["pred"])[0].mean()
        w = {"family": fam, "world": name, "T": r["T"], "ci": r["ci"], "boot_se": r["boot_se"], "covers0": r["covers0"],
             "noise": nz["T"], "noise_covers0": nz["covers0"], "systematic": float(sy),
             "learners": r["learners"], "gap_rows": r["gap_rows"]}
        if "iters" in z.files:
            w["iters"] = z["iters"].tolist()
        out["worlds"].append(w)
    W = out["worlds"]
    T = [w["T"] for w in W]
    P = pooled(T)
    med_se = float(np.median([w["boot_se"] for w in W]))
    ratio = P["sd"] / med_se
    n_ex = sum(not w["covers0"] for w in W)
    fams = {f: pooled([w["T"] for w in W if w["family"] == f]) for f in ("plain", "slopes", "itemfreq")}
    for f in fams:
        sel = [w for w in W if w["family"] == f]
        fams[f]["mean_systematic"] = float(np.mean([w["systematic"] for w in sel]))
        fams[f]["mean_noise"] = float(np.mean([w["noise"] for w in sel]))
        fams[f]["ci_excluding_0"] = sum(not w["covers0"] for w in sel)
    N_centre = P["inside"]
    N_cal = bool(CAL[0] <= ratio <= CAL[1] and n_ex <= MAX_EXCL)
    for v in fams.values():
        v["point_inside"] = bool(abs(v["mean"]) <= EDGE)
    N_family = {"ci_inside_every_family": all(v["inside"] for v in fams.values()),
                "point_mean_inside_every_family": all(v["point_inside"] for v in fams.values())}
    # (3) S and K on the stored phi worlds, and each gap bin's sign (out to weeks)
    for name in ("phi0.15", "phi0.3", "phi0.6"):
        z = np.load(F.JOBS / f"floor-world-{name}.npz")
        r = summ(*F.stat(2, ctx, z["y"] - z["pred"]))
        tr = float(F.stat(2, ctx, z["p_true"] - z["p_noforget"])[0].mean())
        bins = {}
        for lo, hi in F.GAP_BINS:
            g = np.nan_to_num(df.gap_days.values, nan=-1.0)
            c2 = F.ctx_for(df, (g >= lo) & (g < hi) | ~ctx.gap_rows)
            br = summ(*F.stat(2, c2, z["y"] - z["pred"]))
            bins[f"{lo}-{int(hi)}"] = {"T": br["T"], "ci": br["ci"], "gap_rows": br["gap_rows"]}
        out["phi"][name] = {"T": r["T"], "ci": r["ci"], "truth": tr, "bins": bins}
        F.log("phi", CORPUS, name, round(r["T"], 4), {k: round(v["T"], 4) for k, v in bins.items()})
    ph = out["phi"]
    S = ph["phi0.3"]["ci"][1] < 0
    K = bool(ph["phi0.15"]["ci"][1] < 0 and ph["phi0.6"]["ci"][1] < 0
             and ph["phi0.6"]["T"] < ph["phi0.3"]["T"] < ph["phi0.15"]["T"])
    K_weeks = bool(all(b["T"] < 0 for p in ph.values() for b in p["bins"].values())
                   and all(b["ci"][1] < 0 for b in ph["phi0.3"]["bins"].values()))
    # (4) beside, not judged: bias-corrected real T and the noise/misfit split
    real = recorded_real()
    bc = {}
    for m, r in real.items():
        hw = (r["ci"][1] - r["ci"][0]) / 2
        h2 = float(np.sqrt(hw ** 2 + (1.96 * P["se"]) ** 2))
        c = r["T"] - P["mean"]
        bc[m] = {"T": r["T"], "ci": r["ci"], "T_bias_corrected": c, "ci_bias_corrected": [c - h2, c + h2]}
    out["rule"] = {
        "N_centring": {"pooled": P, "pass": N_centre},
        "N_calibration": {"sd_over_median_boot_se": ratio, "median_boot_se": med_se, "ci_excluding_0": n_ex,
                          "pass": N_cal},
        "N_family_beside": {"families": fams, **N_family},
        "S": S, "K": K, "K_weeks": K_weeks,
        "noise_ci_coverage": float(np.mean([w["noise_covers0"] for w in W])),
        "mean_noise": float(np.mean([w["noise"] for w in W])),
        "mean_systematic": float(np.mean([w["systematic"] for w in W])),
        "pass": bool(N_centre and N_cal and S and K and K_weeks),
        "real_beside": bc}
    prev = json.loads(OUT.read_text()) if OUT.exists() else {}
    prev[CORPUS] = out
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(prev, indent=1))
    F.log("scored", CORPUS, json.dumps({k: (v["pass"] if isinstance(v, dict) else v)
                                        for k, v in out["rule"].items() if k not in ("real_beside", "N_family_beside")}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=sorted(CACHES), required=True)
    ap.add_argument("--worlds", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.worlds:
        worlds(a)
    if a.score:
        score(a)


if __name__ == "__main__":
    main()
