"""
E3's gap term (the study's README, not in this package: the rule, floor and priors were committed before any run): rig 0, the planted floor worlds,
the real arms on two spent corpora, and the aggregates. The term itself lives in estimator.py (gap_term="step+dose",
gap_basis, gap_offset, fit_gap); this script only drives it.

READS TWO SPENT CORPORA through their own studies' row caches (never the raw files directly, never an untouched KDD
Cup file):
  assist17  `assist-longitudinal` (ASSISTments 2017; research use, no redistribution) via dry_flight.load() in
            $DRY_SCRATCH ($ASSIST_LONG on first build).
  bridge06  `kddcup2010-bridge06` (KDD Cup 2010 Bridge to Algebra 2006-07, DataShop; research use, no redistribution)
            via flight1_bridge06.rows("main") in $FLIGHT1_SCRATCH. Spent by flight 1.
Per-row predictions stay in $GAP_SCRATCH; only aggregates go to out/. Floor worlds are synthetic (shared/semisynth.py
gen_irt on the corpus's structure): screen and rehearse only.

    python3 gap_dev.py --corpus assist17 --rig0b              # flag off == stored E3 (fold 0), in-filter gap == cache
    python3 gap_dev.py --corpus assist17 --real 0             # the six arms on fold 0
    python3 gap_dev.py --corpus assist17 --floor W2 --fold 0  # a planted world's three arms on one fold
    python3 gap_dev.py --corpus assist17 --baselines          # Best-LR (and IRT) out of fold
    python3 gap_dev.py --corpus assist17 --analyse            # -> out/<corpus>.json
    python3 gap_dev.py --verdict                              # both corpora's json -> out/verdict.json

Speed (stated, no effect on E3's predictions): the stage 1-2 memo of pool_dev.install_memo is used within a process,
and calibrate's side fits for E1 (BKT EM) and E2 (the Elo grid) are replaced by stubs, since only E3 is scored here.
One core per process (OMP/BLAS threads 1).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
GSCR = Path(os.environ.get("GAP_SCRATCH", "/tmp/e3-gap-term"))
sys.path.insert(0, str(ROOT / "studies/measurement/sparse-item-pooling"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "studies/simulation/whole-model"))
DAY = 86400.0
RET_DAYS = 1.0 / 24.0
MIN_AB = 30
B = 200
# README: worlds (step, dose, seed); arms
WORLDS = {"W0": (0.0, 0.0, 11), "W1": (0.2, 0.0, 12), "W2": (0.2, 0.1, 13)}
POSTHOC_WORLDS = {"W3": (0.0, 0.2, 14)}     # Addendum 3 (post hoc): a dose of the size Bridge 2006-07 reported
# Addendum 4: the floor at the observed sizes, all five folds, the all-rows fit
FLOOR2_WORLDS = {"N": (0.0, 0.0, 31), "S": (0.17, 0.0, 32), "D": (0.0, 0.2, 33), "SD": (0.17, 0.2, 34)}
FLOOR2_ARMS = ("pool", "gapA+pool", "ctrlA+pool")
FLOOR_FOLDS = (0, 1)
REAL_ARMS = {"off": (None, None, False), "pool": (("eb", 1), None, False), "gap": (None, "step+dose", False),
             "gap+pool": (("eb", 1), "step+dose", False), "ctrl": (None, "step+dose", True),
             "ctrl+pool": (("eb", 1), "step+dose", True)}
FLOOR_ARMS = ("pool", "gap+pool", "ctrl+pool")
EXPLORE_ARMS = {"gapA+pool": (("eb", 1), "step+dose@all", False), "ctrlA+pool": (("eb", 1), "step+dose@all", True)}
LL_MARGIN, T_MARGIN, AUC_HARM = 0.0005, 0.005, -0.002
G_DAYS = (1.0, 3.0, 7.0, 14.0, 28.0, 90.0)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def corpus(name):
    import pool_dev as PD
    C = PD.Corpus(name)
    C.gap = C.df.gap_days.values.astype(float)
    if name == "bridge06":
        C.sets = C.M.sets(C.df)[0]
        _, Q = C.M.rows("main")
        nkc = Q.sum(1)
        C.multi = nkc[C.df.item_id.values] > 1
        C.version = 2
    else:
        C.sets = {"all": np.ones(len(C.df), bool), "U": C.df.help.values == 0}
        C.multi = np.zeros(len(C.df), bool)
        C.version = 3
    return C, PD


def stubs():
    import estimator as ES
    ES.fit_bkt = lambda at, K, iters=25, cap=150, log=print: np.tile([0.5, 0.1, 0.2, 0.1], (K, 1))
    ES.fit_elo_c = lambda at, m, grid=None, log=print: 1.0


def derange_gaps(gap, rows, seed):
    """The shuffled-gap control's gaps on `rows`: the gaps of the rows with gap >= 1 hour permuted among themselves with
    no row keeping its own position (README)."""
    g = gap.copy()
    r = rows[np.nan_to_num(gap[rows], nan=-1.0) >= RET_DAYS]
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(r))
    while len(r) > 1 and np.any(perm == np.arange(len(r))):
        fix = np.flatnonzero(perm == np.arange(len(r)))
        # swap each fixed point with a random other position (keeps a permutation, removes the fixed point)
        for j in fix:
            k = int(rng.integers(0, len(r) - 1))
            k += k >= j
            perm[j], perm[k] = perm[k], perm[j]
    g[r] = gap[r[perm]]
    return g


def obs(C, y, mask, gap_override=None):
    import estimator as ES
    d = C.df
    o = ES.Obs(d.user_id.values.astype(np.int64), d.item_id.values.astype(np.int64),
               (d.combo if C.name == "bridge06" else d.kc).values.astype(np.int64), np.asarray(y, float),
               d.t.values, d.mc.values.astype(bool), d.help.values.astype(np.int8))
    if gap_override is not None:
        o.gap = gap_override
    return o.subset(mask)


def fit_arm(C, y, te, arm, seed):
    """Calibrate the arm on ~te, run it on te: P per test row (df order), meta."""
    import estimator as ES
    import pool_dev as PD
    pool, gap_term, shuffled = arm
    I, K, item_comp, item_mc = C.item
    tr = ~te
    gov = None
    if shuffled:
        gov = np.full(len(C.df), np.nan)
        rtr, rte = np.flatnonzero(tr), np.flatnonzero(te)
        g1 = derange_gaps(C.gap, rtr, seed)
        g2 = derange_gaps(C.gap, rte, seed + 1)
        gov[rtr], gov[rte] = g1[rtr], g2[rte]
    t0 = time.time()
    m = ES.calibrate(obs(C, y, tr, gov), item_comp, item_mc, K, log=log, item_pool=pool, gap_term=gap_term,
                     **PD.CAL_KW)
    t1 = time.time()
    rws = np.flatnonzero(te)
    at = ES.Att(obs(C, y, te, gov))
    assert np.array_equal(at.ob.t, C.df.t.values[rws]) and np.array_equal(at.ob.l, C.users[rws])
    o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
    fit_arm.last_model = m
    meta = {"pool": pool, "gap_term": gap_term, "shuffled": shuffled, "cal_seconds": round(t1 - t0),
            "run_seconds": round(time.time() - t1), "beta": m.beta, "clipped_share": o["clipped"] / max(len(rws), 1),
            "tau_b": (m.meta.get("item_pool") or {}).get("tau_b"), "gap_fit": m.meta.get("gap_fit")}
    if gap_term is not None:
        th = m.meta["gap"]
        meta["g_days"] = {str(dd): ES.gap_at(th, dd) for dd in G_DAYS}
        meta["step"] = float(th[0])
        if not shuffled:
            gd = o["gap_days"]
            meta["infilter_gap_equals_cache"] = bool(np.array_equal(np.isnan(gd), np.isnan(C.gap[rws])) and
                                                     np.allclose(np.nan_to_num(gd), np.nan_to_num(C.gap[rws]),
                                                                 rtol=0, atol=1e-9))
    return o["P"], (o.get("h") if gap_term is not None else None), meta


# ---------------------------------------------------------------- jobs
def job_real(C, f):
    fp = GSCR / f"{C.name}-real-f{f}.npz"
    if fp.exists():
        return log("exists", fp)
    import pool_dev as PD
    state = PD.install_memo()
    stubs()
    te = np.isin(C.users, C.groups[f])
    preds, hs, metas = {}, {}, {}
    for name, arm in REAL_ARMS.items():
        p, h, meta = fit_arm(C, C.y, te, arm, seed=500 + 10 * f)
        preds[name] = p
        if h is not None:
            hs[f"h:{name}"] = h
        metas[name] = meta
        log(C.name, "real", f, name, json.dumps({k: meta.get(k) for k in ("cal_seconds", "run_seconds", "step",
                                                                          "g_days", "infilter_gap_equals_cache")}))
    stored = C.stored / f"est-cur-f{f}.npz"
    if stored.exists():
        z = np.load(stored)
        metas["off"]["equals_stored_E3_bitwise"] = bool(preds["off"].tobytes() == z["E3"].tobytes())
        log(C.name, f, "off equals stored E3 bitwise:", metas["off"]["equals_stored_E3_bitwise"])
    I = C.item[0]
    n_item = np.bincount(C.df.item_id.values[~te], None, I)
    rws = np.flatnonzero(te)
    GSCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(fp, rows=rws, item_train_rows=n_item[C.df.item_id.values[rws]], **preds, **hs)
    (GSCR / f"{C.name}-real-f{f}.json").write_text(json.dumps({"fold": f, "arms": metas, "memo": state["hits"]},
                                                              indent=1, default=str))


def world(C, name):
    """A planted world on the corpus's structure (README): 2PL + learning + the step/dose offset on return rows."""
    import shared.semisynth as SS
    step, dose, seed = {**WORLDS, **POSTHOC_WORLDS, **FLOOR2_WORLDS}[name]
    d = C.df
    comp = (d.combo if C.name == "bridge06" else d.kc).values
    tpl = SS.from_arrays("kddcup2010-bridge06" if C.name == "bridge06" else "assist-longitudinal",
                         d.user_id.values, d.item_id.values, comp, d.t.values)
    g = tpl.gap_days
    on = np.nan_to_num(g, nan=-1.0) >= RET_DAYS
    off = -np.where(on, step + dose * (np.log1p(np.maximum(np.nan_to_num(g), 0)) - np.log1p(RET_DAYS)), 0.0)
    rng = np.random.default_rng(seed)
    p, truth, params = SS.gen_irt(tpl, rng, model="2PL", theta_sd=1.0, comp_b_sd=1.0, item_b_sd=0.62,
                                  item_la_sd=0.3, learn=0.3, offset=off, target_rate=float(C.y.mean()))
    y = (rng.random(tpl.n) < p).astype(float)
    assert np.allclose(np.nan_to_num(g), np.nan_to_num(C.gap)), "template gap differs from the row cache's"
    return y, p, {"source_type": SS.SOURCE_TYPE, "may_decide": SS.MAY_DECIDE, "params": params,
                  "planted": {"step": step, "dose": dose, "seed": seed}}


def job_explore(C, f):
    """Addendum 2 (exploratory): the term fitted on all calibration rows; two arms per fold, here."""
    fp = GSCR / f"{C.name}-explore-f{f}.npz"
    if fp.exists():
        return log("exists", fp)
    import pool_dev as PD
    PD.install_memo()
    stubs()
    te = np.isin(C.users, C.groups[f])
    preds, metas = {}, {}
    for name, arm in EXPLORE_ARMS.items():
        p, _, meta = fit_arm(C, C.y, te, arm, seed=500 + 10 * f)
        preds[name], metas[name] = p, meta
        log(C.name, "explore", f, name, json.dumps({k: meta.get(k) for k in ("cal_seconds", "step", "g_days")}))
    GSCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(fp, rows=np.flatnonzero(te), **preds)
    (GSCR / f"{C.name}-explore-f{f}.json").write_text(json.dumps({"arms": metas}, indent=1, default=str))


def analyse_explore(C):
    """Addendum 2: exploratory arms against the stored pool arm (pool_dev's eb1.0, $POOL_SCRATCH) and off (stored)."""
    DF = C.DF
    n = len(C.df)
    y, users = C.y, C.users
    P = {a: np.full(n, np.nan) for a in list(EXPLORE_ARMS) + ["pool", "off"]}
    pscr = Path(os.environ["POOL_SCRATCH"])
    metas = []
    for f in range(5):
        z = np.load(GSCR / f"{C.name}-explore-f{f}.npz")
        for a in EXPLORE_ARMS:
            P[a][z["rows"]] = z[a]
        zp = np.load(pscr / f"{C.name}-f{f}.npz")
        P["pool"][zp["rows"]], P["off"][zp["rows"]] = zp["eb1.0"], zp["off"]
        metas.append(json.loads((GSCR / f"{C.name}-explore-f{f}.json").read_text()))
    assert all(np.isfinite(p).all() for p in P.values())
    U = C.sets["U"]
    retn = np.nan_to_num(C.gap, nan=-1.0) >= RET_DAYS
    res = {"corpus": C.name, "rule": "README.md Addendum 2 (EXPLORATORY)", "models": {}, "T": {}}
    for sname, s in C.sets.items():
        res["models"][sname] = {a: summ(DF, y, p, s) for a, p in P.items()}
    res["models"]["U return"] = {a: summ(DF, y, p, U & retn) for a, p in P.items()}
    for sname, mk in {"U": U, "all": None}.items():
        ctx = ctx_masked(C, mk)
        Ds, res["T"][sname] = {}, {}
        for a, p in P.items():
            Ds[a], res["T"][sname][a] = T_of(C, ctx, y, p)
        res["T"][sname]["paired"] = {"gapA+pool - pool": boot_mean(Ds["gapA+pool"] - Ds["pool"]),
                                     "ctrlA+pool - pool": boot_mean(Ds["ctrlA+pool"] - Ds["pool"]),
                                     "gapA+pool - ctrlA+pool": boot_mean(Ds["gapA+pool"] - Ds["ctrlA+pool"])}
    res["dose_rule_U"] = dose_rule(C, y, users, ctx_masked(C, U), U & retn, P["gapA+pool"], P["ctrlA+pool"], DF)
    res["dose_rule_all"] = dose_rule(C, y, users, ctx_masked(C, None), retn, P["gapA+pool"], P["ctrlA+pool"], DF)
    res["fitted"] = {a: {"step": [m["arms"][a]["step"] for m in metas],
                         "g_days": {str(d): float(np.mean([m["arms"][a]["g_days"][str(d)] for m in metas])) for d in G_DAYS}}
                     for a in EXPLORE_ARMS}
    res["harm_d_auc_U"] = DF.auc(y[U], P["gapA+pool"][U]) - DF.auc(y[U], P["pool"][U])
    (OUT / f"{C.name}-explore.json").write_text(json.dumps(res, indent=1))
    log("written", OUT / f"{C.name}-explore.json")


def job_floor(C, name, f):
    fp = GSCR / f"{C.name}-floor-{name}-f{f}.npz"
    if fp.exists():
        return log("exists", fp)
    import pool_dev as PD
    PD.install_memo()
    stubs()
    y, p_true, wmeta = world(C, name)
    te = np.isin(C.users, C.groups[f])
    preds, metas = {}, {}
    for arm in FLOOR_ARMS:
        p, _, meta = fit_arm(C, y, te, REAL_ARMS[arm], seed=900 + 10 * f)
        preds[arm] = p
        metas[arm] = meta
        log(C.name, "floor", name, f, arm, json.dumps({k: meta.get(k) for k in ("cal_seconds", "step", "g_days")}))
    GSCR.mkdir(parents=True, exist_ok=True)
    rws = np.flatnonzero(te)
    np.savez_compressed(fp, rows=rws, y=y[rws], p_true=p_true[rws], **preds)
    (GSCR / f"{C.name}-floor-{name}-f{f}.json").write_text(json.dumps({"world": wmeta, "arms": metas}, indent=1,
                                                                       default=str))


def job_floor2(C, name, f):
    """Addendum 4: one world (N, S, D, SD) on one fold, the three all-rows arms."""
    fp = GSCR / f"{C.name}-floor2-{name}-f{f}.npz"
    if fp.exists():
        return log("exists", fp)
    import pool_dev as PD
    PD.install_memo()
    stubs()
    y, p_true, wmeta = world(C, name)
    te = np.isin(C.users, C.groups[f])
    arms = {"pool": REAL_ARMS["pool"], **EXPLORE_ARMS}
    preds, metas = {}, {}
    for arm in FLOOR2_ARMS:
        p, _, meta = fit_arm(C, y, te, arms[arm], seed=1300 + 10 * f)
        preds[arm], metas[arm] = p, meta
        log(C.name, "floor2", name, f, arm, json.dumps({k: meta.get(k) for k in ("cal_seconds", "step", "g_days")}))
    GSCR.mkdir(parents=True, exist_ok=True)
    rws = np.flatnonzero(te)
    np.savez_compressed(fp, rows=rws, y=y[rws], p_true=p_true[rws], **preds)
    (GSCR / f"{C.name}-floor2-{name}-f{f}.json").write_text(json.dumps({"world": wmeta, "arms": metas}, indent=1,
                                                                        default=str))


def analyse_floor2(C):
    """Addendum 4: the floor's four clauses per corpus, pooled over the five test folds."""
    DF = C.DF
    n = len(C.df)
    users = C.users
    worlds = {}
    for wn in FLOOR2_WORLDS:
        fps = [GSCR / f"{C.name}-floor2-{wn}-f{f}.npz" for f in range(5)]
        if not all(p.exists() for p in fps):
            worlds[wn] = {"missing_folds": [f for f, p in enumerate(fps) if not p.exists()]}
            continue
        yy, pt = np.full(n, np.nan), np.full(n, np.nan)
        P = {a: np.full(n, np.nan) for a in FLOOR2_ARMS}
        for fp in fps:
            z = np.load(fp)
            r = z["rows"]
            yy[r], pt[r] = z["y"], z["p_true"]
            for a in FLOOR2_ARMS:
                P[a][r] = z[a]
        assert np.isfinite(yy).all() and all(np.isfinite(p).all() for p in P.values())
        wm = [json.loads(fp.with_suffix(".json").read_text()) for fp in fps]
        ctx = ctx_masked(C, None)
        T = {a: T_of(C, ctx, yy, P[a])[1] for a in FLOOR2_ARMS}
        T["oracle"] = T_of(C, ctx, yy, pt)[1]
        ret = np.nan_to_num(C.gap, nan=-1) >= RET_DAYS
        rule = dose_rule(C, yy, users, ctx, ret, P["gapA+pool"], P["ctrlA+pool"], DF)
        base_left = T["pool"]["T"] - T["oracle"]["T"]
        gap_left = T["gapA+pool"]["T"] - T["oracle"]["T"]
        worlds[wn] = {"planted": wm[0]["world"]["planted"], "source_type": wm[0]["world"]["source_type"],
                      "T": T, "fires": rule["dose_beats_control_v2"], "clause_a": rule["a_dlogloss"],
                      "clause_a_ci": rule["a_ci"], "clause_b_reported": rule["b_dT"], "base_left": base_left,
                      "gap_left": gap_left, "removes_contrast": bool(abs(gap_left) <= 0.5 * abs(base_left)),
                      "dT_gap_minus_base": T["gapA+pool"]["T"] - T["pool"]["T"],
                      "step_gapA": [m["arms"]["gapA+pool"]["step"] for m in wm],
                      "g_gapA": {str(d): float(np.mean([m["arms"]["gapA+pool"]["g_days"][str(d)] for m in wm]))
                                 for d in G_DAYS},
                      "auc": {a: DF.auc(yy, P[a]) for a in FLOOR2_ARMS} | {"oracle": DF.auc(yy, pt)},
                      "converged": all(all(q["converged"] for q in m["arms"][a]["gap_fit"]["passes"])
                                       for m in wm for a in ("gapA+pool", "ctrlA+pool"))}
    res = {"corpus": C.name, "rule": "README.md Addendum 4 (committed before the run)", "worlds": worlds}
    if all("fires" in worlds[w] for w in FLOOR2_WORLDS):
        N, S, D, SD = (worlds[w] for w in ("N", "S", "D", "SD"))
        F = {"F1": (not N["fires"]) and abs(N["dT_gap_minus_base"]) <= 0.005,
             "F2": (not S["fires"]) and S["removes_contrast"],
             "F3": D["fires"] and D["removes_contrast"], "F4": SD["fires"] and SD["removes_contrast"]}
        res["clauses"] = {k: bool(v) for k, v in F.items()}
        res["pass"] = all(F.values())
        res["string"] = "FLOOR PASSES" if res["pass"] else "FLOOR FAILS: " + ", ".join(k for k, v in F.items() if not v)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{C.name}-floor2.json").write_text(json.dumps(res, indent=1))
    log("written", OUT / f"{C.name}-floor2.json", res.get("string"))


def verdict_floor2():
    """Addendum 4's registered verdict: each corpus's floor2 string, applied to the all-rows real arms (Addendum 2)."""
    fl = {c: json.loads((OUT / f"{c}-floor2.json").read_text()) for c in ("assist17", "bridge06")}
    ex = {c: json.loads((OUT / f"{c}-explore.json").read_text())["dose_rule_U"] for c in ("assist17", "bridge06")}
    R = {c: {"dose_rule": {"pool on (primary)": {"dose_beats_control_v2": ex[c]["dose_beats_control_v2"]}},
             "floor": {"pass": fl[c].get("pass")}} for c in fl}
    v = verdict_v(R, "dose_beats_control_v2", lambda r: r["floor"]["pass"])
    out = {"rule": "README.md Addendum 4", "floor": {c: fl[c].get("string") for c in fl}, **v,
           "real_clause_a": {c: {"value": ex[c]["a_dlogloss"], "ci": ex[c]["a_ci"]} for c in ex}}
    (OUT / "verdict-floor2.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def job_baselines(C):
    if C.name == "assist17":
        import dry_flight as DF
        fp = Path(os.environ["KT_SCRATCH"]) / "cache" / "dedup-Best-LR-f4.npy"
        if not fp.exists():
            DF.job_baselines()
    else:
        FB = C.M
        FB.JOBS.mkdir(parents=True, exist_ok=True)
        for m in ("Best-LR",):
            for f in range(5):
                if not (FB.JOBS / f"harness-main-{m}-f{f}.npy").exists():
                    r = FB.job_harness("main", m, f)
                    (FB.JOBS / f"harness-main-{m}-f{f}.json").write_text(json.dumps(r))
    log("baselines done", C.name)


def job_rig0a():
    """Code check on a toy template (README rig 0a): planted step .4 and dose .2 above 1 h, and nothing planted."""
    import estimator as ES
    import shared.semisynth as SS
    stubs()
    if os.environ.get("RIG0A_VERSION", "2") == "1":
        tpl = SS.toy(n_users=400, n_items=200, n_comp=8, rows_per_user=(40, 160), seed=0)
    else:
        # version 2 (6 Nov, after v1 failed its step clause): semisynth.toy puts 81% of rows after a break of an hour
        # or more (each answer on its own random day), so the step is nearly an intercept and item difficulty absorbs
        # it. Here each learner has 8-14 sittings of 10-30 answers, minutes apart, on random days (returns ~ a third).
        rng0 = np.random.default_rng(0)
        ic = rng0.integers(0, 8, 200)
        U, It, Tt = [], [], []
        for u in range(400):
            for d in np.sort(rng0.choice(90, int(rng0.integers(8, 15)), replace=False)):
                k = int(rng0.integers(10, 31))
                It.append(rng0.integers(0, 200, k))
                U.append(np.full(k, u))
                tt = d * DAY + 9 * 3600 + np.cumsum(rng0.uniform(20, 120, k))
                if rng0.random() < 0.4:              # a second sitting the same day, 2-6 hours later
                    h2 = k // 2
                    tt[h2:] += rng0.uniform(2, 6) * 3600
                Tt.append(tt)
        user, item, t = np.concatenate(U), np.concatenate(It), np.concatenate(Tt)
        o = np.lexsort((t, user))
        tpl = SS.from_arrays("synthetic", user[o], item[o], ic[item[o]], t[o])
    g = tpl.gap_days
    on = np.nan_to_num(g, nan=-1.0) >= RET_DAYS
    res = {}
    for name, (st, ds) in {"planted": (0.4, 0.2), "null": (0.0, 0.0)}.items():
        off = -np.where(on, st + ds * (np.log1p(np.maximum(np.nan_to_num(g), 0)) - np.log1p(RET_DAYS)), 0.0)
        rng = np.random.default_rng(3)
        p, truth, _ = SS.gen_irt(tpl, rng, model="2PL", item_b_sd=0.6, item_la_sd=0.2, learn=0.3, offset=off)
        y = (rng.random(tpl.n) < p).astype(float)
        ob = ES.Obs(tpl.user, tpl.item, tpl.comp, y, tpl.t, np.zeros(tpl.n, bool), np.zeros(tpl.n, np.int8))
        m = ES.calibrate(ob, tpl.item_comp(), np.zeros(tpl.n_items, bool), tpl.n_comp, log=lambda *_: None,
                         decay_read=True, engine="own", first_encounter=3, ref_cr_only=True, item_pool=("eb", 1),
                         gap_term="step+dose")
        th = m.meta["gap"]
        res[name] = {"step": float(th[0]), "g_1h": ES.gap_at(th, RET_DAYS), "g_1d": ES.gap_at(th, 1.0),
                     "g_28d": ES.gap_at(th, 28.0), "converged": [q["converged"] for q in m.meta["gap_fit"]["passes"]],
                     "return_rows": int(on.sum()), "rows": int(tpl.n)}
    pl, nu = res["planted"], res["null"]
    res["pass"] = bool(pl["step"] > 0 and pl["g_28d"] - pl["g_1d"] > 0 and abs(nu["step"]) <= 0.1
                       and nu["g_28d"] - nu["g_1h"] <= 0.1)
    res["source_type"] = "synthetic (toy template)"
    OUT.mkdir(exist_ok=True)
    (OUT / "rig0a.json").write_text(json.dumps(res, indent=1))
    log("rig0a", json.dumps(res))


def job_rig0b(C):
    """Flag off == the stored E3 on fold 0 (bit for bit, memo on); a gap term with theta = 0 gives the same P bit for bit
    and its in-filter gap equals the row cache's gap_days."""
    import estimator as ES
    import pool_dev as PD
    PD.install_memo()
    stubs()
    te = np.isin(C.users, C.groups[0])
    p_off, _, meta = fit_arm(C, C.y, te, REAL_ARMS["off"], 0)
    z = np.load(C.stored / "est-cur-f0.npz")
    res = {"off_equals_stored_E3_bitwise": bool(p_off.tobytes() == z["E3"].tobytes()), "cal_seconds": meta["cal_seconds"]}
    m = fit_arm.last_model
    m.meta["gap"] = np.zeros(ES.GAP_NP)
    at = ES.Att(obs(C, C.y, te))
    o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
    rws = np.flatnonzero(te)
    gd = o["gap_days"]
    res["theta0_equals_off_bitwise"] = bool(o["P"].tobytes() == p_off.tobytes())
    res["infilter_gap_equals_cache"] = bool(np.array_equal(np.isnan(gd), np.isnan(C.gap[rws]))
                                            and np.allclose(np.nan_to_num(gd), np.nan_to_num(C.gap[rws]), rtol=0, atol=1e-9))
    res["max_gap_diff_days"] = float(np.nanmax(np.abs(gd - C.gap[rws])))
    res["pass"] = all(res[k] for k in ("off_equals_stored_E3_bitwise", "theta0_equals_off_bitwise",
                                       "infilter_gap_equals_cache"))
    OUT.mkdir(exist_ok=True)
    (OUT / f"rig0b-{C.name}.json").write_text(json.dumps(res, indent=1))
    log("rig0b", json.dumps(res))


# ---------------------------------------------------------------- statistics
def tstat(C, ctx, r):
    if C.name == "bridge06":
        return C.M.stat(2, ctx, r)
    import retention_v2 as RV
    return RV.stat_v3(ctx, r)


def ctx_masked(C, mask):
    import retention_v2 as RV
    c = RV.Ctx(C.df)
    if mask is not None:
        c.gap_rows = c.gap_rows & mask
        c.same_rows = c.same_rows & mask
    return c


def boot_mean(D, seed=3):
    rng = np.random.default_rng(seed)
    n = len(D)
    bs = np.array([D[rng.integers(0, n, n)].mean() for _ in range(B)])
    return {"T": float(D.mean()), "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], "n": int(n)}


def T_of(C, ctx, y, p):
    D, meta = tstat(C, ctx, y - p)
    return D, {**boot_mean(D), **meta}


def logloss_rows(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def dose_rule(C, y, users, ctx, ret, p_gap, p_ctrl, DF):
    """README: (a) log loss on return rows, ctrl - gap >= .0005 with CI > 0; (b) T(gap) - T(ctrl) >= .005, CI > 0."""
    dl = logloss_rows(y[ret], p_ctrl[ret]) - logloss_rows(y[ret], p_gap[ret])
    a_val = float(dl.mean())
    a_ci = DF.learner_boot(users[ret], lambda ix: float(dl[ix].mean()), B=B, seed=3)
    Dg, _ = tstat(C, ctx, y - p_gap)
    Dc, _ = tstat(C, ctx, y - p_ctrl)
    dT = boot_mean(Dg - Dc)
    a_ok = a_val >= LL_MARGIN and a_ci[0] > 0
    b_ok = dT["T"] >= T_MARGIN and dT["ci"][0] > 0
    return {"a_dlogloss": a_val, "a_ci": a_ci, "a_holds": bool(a_ok), "b_dT": dT["T"], "b_ci": dT["ci"],
            "b_holds": bool(b_ok), "dose_beats_control": bool(a_ok and b_ok),
            "dose_beats_control_v2": bool(a_ok), "n_return_rows": int(ret.sum())}


def summ(DF, y, p, s):
    if s.sum() < 50 or len(np.unique(y[s])) < 2:
        return {"n": int(s.sum())}
    c = DF.calib(y[s], p[s])
    return {"n": int(s.sum()), "auc": DF.auc(y[s], p[s]), "cal_slope": c["cal_slope"], "ece": c["ece"],
            "logloss": c["logloss"], "mean_pred": c["mean_pred"], "mean_obs": c["mean_obs"]}


def g_summary(metas, arm):
    out = {}
    for d in G_DAYS:
        v = [m["arms"][arm]["g_days"][str(d)] for m in metas]
        out[str(d)] = {"mean": float(np.mean(v)), "folds": v}
    out["step"] = [m["arms"][arm]["step"] for m in metas]
    return out


def analyse(C):
    DF = C.DF
    n = len(C.df)
    y, users = C.y, C.users
    # ---- floor
    floor = {}
    for wn in list(WORLDS) + list(POSTHOC_WORLDS):
        fps = [GSCR / f"{C.name}-floor-{wn}-f{f}.npz" for f in FLOOR_FOLDS]
        if not all(p.exists() for p in fps):
            continue
        yy, pt = np.full(n, np.nan), np.full(n, np.nan)
        P = {a: np.full(n, np.nan) for a in FLOOR_ARMS}
        mask = np.zeros(n, bool)
        for fp in fps:
            z = np.load(fp)
            r = z["rows"]
            mask[r] = True
            yy[r], pt[r] = z["y"], z["p_true"]
            for a in FLOOR_ARMS:
                P[a][r] = z[a]
        wm = [json.loads(fp.with_suffix(".json").read_text()) for fp in fps]
        ctx = ctx_masked(C, mask)
        T = {a: T_of(C, ctx, np.nan_to_num(yy), np.nan_to_num(P[a]))[1] for a in FLOOR_ARMS}
        T["oracle"] = T_of(C, ctx, np.nan_to_num(yy), np.nan_to_num(pt))[1]
        ret = mask & (np.nan_to_num(C.gap, nan=-1) >= RET_DAYS)
        rule = dose_rule(C, np.nan_to_num(yy), users, ctx, ret, np.nan_to_num(P["gap+pool"]),
                         np.nan_to_num(P["ctrl+pool"]), DF)
        base_left = T["pool"]["T"] - T["oracle"]["T"]
        gap_left = T["gap+pool"]["T"] - T["oracle"]["T"]
        removes = abs(gap_left) <= 0.5 * abs(base_left)
        floor[wn] = {"planted": wm[0]["world"]["planted"], "source_type": wm[0]["world"]["source_type"],
                     "T": T, "dose_rule": rule, "base_left": base_left, "gap_left": gap_left,
                     "removes_contrast": bool(removes),
                     "g_gap+pool": {str(d): float(np.mean([m["arms"]["gap+pool"]["g_days"][str(d)] for m in wm]))
                                    for d in G_DAYS},
                     "step_gap+pool": [m["arms"]["gap+pool"]["step"] for m in wm],
                     "step_ctrl+pool": [m["arms"]["ctrl+pool"]["step"] for m in wm],
                     "auc": {a: DF.auc(yy[mask], P[a][mask]) for a in FLOOR_ARMS} | {"oracle": DF.auc(yy[mask], pt[mask])}}
    fl = {"worlds": {w: v for w, v in floor.items() if w in WORLDS},
          "posthoc_worlds": {w: v for w, v in floor.items() if w in POSTHOC_WORLDS}}
    if C.name == "bridge06" and os.environ.get("FLOOR_ONLY"):
        OUT.mkdir(exist_ok=True)
        (OUT / f"{C.name}-floor-posthoc.json").write_text(json.dumps(fl, indent=1))
        return log("written", OUT / f"{C.name}-floor-posthoc.json")
    if all(w in floor for w in WORLDS):
        w0, w1, w2 = floor["W0"], floor["W1"], floor["W2"]
        F1 = (not w0["dose_rule"]["dose_beats_control"]) and abs(w0["T"]["gap+pool"]["T"] - w0["T"]["pool"]["T"]) <= 0.005
        F2 = (not w1["dose_rule"]["dose_beats_control"]) and w1["removes_contrast"]
        F3 = w2["dose_rule"]["dose_beats_control"] and w2["removes_contrast"]
        fl.update({"F1_null": bool(F1), "F2_step_only": bool(F2), "F3_step_dose": bool(F3),
                   "pass": bool(F1 and F2 and F3)})
        # Addendum 1: rule version 2 (clause (a) alone), decided from the floor worlds
        G1 = (not w0["dose_rule"]["dose_beats_control_v2"]) and abs(w0["T"]["gap+pool"]["T"] - w0["T"]["pool"]["T"]) <= 0.005
        G2 = (not w1["dose_rule"]["dose_beats_control_v2"]) and w1["removes_contrast"]
        G3 = w2["dose_rule"]["dose_beats_control_v2"] and w2["removes_contrast"]
        fl["v2"] = {"F1_null": bool(G1), "F2_step_only": bool(G2), "F3_step_dose": bool(G3), "pass": bool(G1 and G2 and G3)}
    # ---- real
    res = {"corpus": C.name, "rule": "README.md (committed before any run)", "source_type": "research (spent corpus)",
           "floor": fl}
    fps = [GSCR / f"{C.name}-real-f{f}.npz" for f in range(5)]
    if all(p.exists() for p in fps):
        P = {a: np.full(n, np.nan) for a in REAL_ARMS}
        H = {}
        ntr = np.full(n, -1)
        for fp in fps:
            z = np.load(fp)
            r = z["rows"]
            ntr[r] = z["item_train_rows"]
            for a in REAL_ARMS:
                P[a][r] = z[a]
            for k in z.files:
                if k.startswith("h:"):
                    H.setdefault(k[2:], np.full(n, np.nan))[r] = z[k]
        metas = [json.loads(fp.with_suffix(".json").read_text()) for fp in fps]
        for m in ("Best-LR",):
            p = np.full(n, np.nan)
            for f, tu in enumerate(C.groups):
                p[np.isin(users, tu)] = np.load(C.base[m][f])
            P[m] = p
        assert all(np.isfinite(p).all() for p in P.values())
        U = C.sets["U"]
        gap = np.nan_to_num(C.gap, nan=-1.0)
        retn = gap >= RET_DAYS
        first_l = C.df.groupby("user_id").cumcount().values < 10
        strata = {"items >= 30 rows": ntr >= MIN_AB, "items < 30 rows": ntr < MIN_AB,
                  "first encounter": C.df.opp.values == 0, "not first encounter": C.df.opp.values > 0,
                  "learner's first 10": first_l, "after first 10": ~first_l,
                  "return (gap >= 1 h)": retn, "within sitting": ~retn}
        if C.name == "bridge06":
            strata.update({"multi-KC": C.multi, "single-KC": ~C.multi})
        res["share_U_rows_own_items"] = float((ntr >= MIN_AB)[U].mean())
        res["share_U_return_rows"] = float(retn[U].mean())
        res["models"] = {}
        for sname, s in C.sets.items():
            res["models"][sname] = {a: summ(DF, y, p, s) for a, p in P.items()}
        res["strata_U"] = {st: {a: summ(DF, y, p, U & m) for a, p in P.items()} for st, m in strata.items()}
        # E3 arm - Best-LR on U, learner bootstrap
        us, ys = users[U], y[U]
        res["vs_best_lr_U"] = {}
        for a in REAL_ARMS:
            e, b = P[a][U], P["Best-LR"][U]
            res["vs_best_lr_U"][a] = {"d_auc": DF.auc(ys, e) - DF.auc(ys, b),
                                      "ci": DF.learner_boot(us, lambda ix: DF.auc(ys[ix], e[ix]) - DF.auc(ys[ix], b[ix]),
                                                            B=B, seed=3)}
        # retention T per arm, per set
        res["T"] = {}
        sets_T = {"U": U, "all": None}
        if C.name == "bridge06":
            sets_T["U-strict"] = C.sets["U-strict"]
        for sname, mk in sets_T.items():
            ctx = ctx_masked(C, mk)
            res["T"][sname] = {}
            Ds = {}
            for a, p in P.items():
                D, r = T_of(C, ctx, y, p)
                Ds[a] = D
                res["T"][sname][a] = r
            res["T"][sname]["paired"] = {
                "gap+pool - pool": boot_mean(Ds["gap+pool"] - Ds["pool"]),
                "ctrl+pool - pool": boot_mean(Ds["ctrl+pool"] - Ds["pool"]),
                "gap+pool - ctrl+pool": boot_mean(Ds["gap+pool"] - Ds["ctrl+pool"]),
                "gap - off": boot_mean(Ds["gap"] - Ds["off"]), "ctrl - off": boot_mean(Ds["ctrl"] - Ds["off"]),
                "gap - ctrl": boot_mean(Ds["gap"] - Ds["ctrl"])}
        # residual by gap bin on U (obs - pred), per arm
        bins = [(1 / 24, 1), (1, 3), (3, 7), (7, 14), (14, 28), (28, 365)]
        res["U_resid_by_gap_days"] = {f"{lo:.3g}-{hi}": {a: float(np.mean((y - p)[U & (gap >= lo) & (gap < hi)]))
                                                         for a, p in P.items()} | {"n": int((U & (gap >= lo) & (gap < hi)).sum())}
                                      for lo, hi in bins}
        # the pre-stated readings
        ctxU = ctx_masked(C, U)
        retU = U & retn
        res["dose_rule"] = {"pool on (primary)": dose_rule(C, y, users, ctxU, retU, P["gap+pool"], P["ctrl+pool"], DF),
                            "pool off (reported)": dose_rule(C, y, users, ctxU, retU, P["gap"], P["ctrl"], DF)}
        st = res["T"]["U"]["paired"]["ctrl+pool - pool"]
        res["step_reading"] = "STEP MOVES T" if (st["T"] >= T_MARGIN and st["ci"][0] > 0) else "STEP DOES NOT MOVE T"
        harm = []
        for nm, s in (("overall", U), ("items >= 30 rows", U & (ntr >= MIN_AB)), ("items < 30 rows", U & (ntr < MIN_AB))):
            d = DF.auc(y[s], P["gap+pool"][s]) - DF.auc(y[s], P["pool"][s])
            res.setdefault("harm_d_auc_U", {})[nm] = d
            if d < AUC_HARM:
                harm.append(nm)
        res["harm_reading"] = "NO HARM" if not harm else "HARM: " + ", ".join(harm)
        res["fitted"] = {a: g_summary(metas, a) for a in ("gap", "gap+pool", "ctrl", "ctrl+pool")}
        res["mean_logit_drop_U_return"] = {}
        for a in ("gap", "gap+pool", "ctrl", "ctrl+pool"):
            res["mean_logit_drop_U_return"][a] = float(np.mean((np.log(P["pool" if "pool" in a else "off"] /
                                                                       (1 - P["pool" if "pool" in a else "off"])) -
                                                                np.log(P[a] / (1 - P[a])))[retU]))
        res["h_state_units_U_return"] = {a: float(np.mean(h[retU])) for a, h in H.items()}
        res["runs"] = [{a: {k: m["arms"][a].get(k) for k in ("cal_seconds", "run_seconds", "clipped_share", "tau_b",
                                                             "infilter_gap_equals_cache", "equals_stored_E3_bitwise")}
                        for a in REAL_ARMS} for m in metas]
        res["gap_fit_convergence"] = [{a: [p["converged"] for p in m["arms"][a]["gap_fit"]["passes"]]
                                       for a in ("gap", "gap+pool", "ctrl", "ctrl+pool")} for m in metas]
    OUT.mkdir(exist_ok=True)
    (OUT / f"{C.name}.json").write_text(json.dumps(res, indent=1))
    log("written", OUT / f"{C.name}.json")


def verdict_v(R, key, floor_of):
    beats = {c: r["dose_rule"]["pool on (primary)"][key] for c, r in R.items()}
    floor_ok = {c: floor_of(r) for c, r in R.items()}
    ok = [c for c in R if floor_ok[c] and beats[c]]
    bad = [c for c in R if not floor_ok[c]]
    v = ("GAP DOSE REAL: BEATS THE SHUFFLED-GAP CONTROL ON BOTH CORPORA" if len(ok) == 2 else
         f"GAP DOSE ON {ok[0]} ONLY" if len(ok) == 1 else "NO GAP DOSE: A SESSION-START STEP ONLY")
    if bad and len(ok) < 2:   # README: a corpus whose floor fails is UNINTERPRETABLE, never "no dose"
        good = [c for c in R if floor_ok[c] and c not in ok]
        head = (f"GAP DOSE ON {ok[0]} ONLY" if ok else f"NO GAP DOSE ON {', '.join(good)}" if good
                else "NO DOSE VERDICT")
        v = head + "; " + ", ".join(bad) + " UNINTERPRETABLE (floor failed)"
    return {"verdict": v, "floor_pass": floor_ok,
            "per_corpus": {c: ("UNINTERPRETABLE (floor failed)" if not floor_ok[c] else ("beats" if beats[c] else "does not beat"))
                           for c in R}}


def verdict():
    R = {c: json.loads((OUT / f"{c}.json").read_text()) for c in ("assist17", "bridge06")}
    out = {"v1 (registered)": verdict_v(R, "dose_beats_control", lambda r: r["floor"].get("pass")),
           "v2 (Addendum 1: clause (a) alone)": verdict_v(R, "dose_beats_control_v2",
                                                          lambda r: r["floor"].get("v2", {}).get("pass")),
           "step": {c: r["step_reading"] for c, r in R.items()}, "harm": {c: r["harm_reading"] for c, r in R.items()}}
    (OUT / "verdict.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def _old_verdict():
    R = {c: json.loads((OUT / f"{c}.json").read_text()) for c in ("assist17", "bridge06")}
    beats = {c: r["dose_rule"]["pool on (primary)"]["dose_beats_control"] for c, r in R.items()}
    floor_ok = {c: r["floor"].get("pass") for c, r in R.items()}
    shown = {c: ("UNINTERPRETABLE (floor failed)" if not floor_ok[c] else ("beats" if beats[c] else "does not beat"))
             for c in R}
    ok = [c for c in R if floor_ok[c] and beats[c]]
    if len(ok) == 2:
        v = "GAP DOSE REAL: BEATS THE SHUFFLED-GAP CONTROL ON BOTH CORPORA"
    elif len(ok) == 1:
        v = f"GAP DOSE ON {ok[0]} ONLY"
    else:
        v = "NO GAP DOSE: A SESSION-START STEP ONLY"
    out = {"verdict": v, "per_corpus": shown, "floor_pass": floor_ok,
           "step": {c: r["step_reading"] for c, r in R.items()}, "harm": {c: r["harm_reading"] for c, r in R.items()}}
    (OUT / "verdict.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=("assist17", "bridge06"))
    ap.add_argument("--rig0a", action="store_true")
    ap.add_argument("--rig0b", action="store_true")
    ap.add_argument("--real", type=int)
    ap.add_argument("--floor")
    ap.add_argument("--fold", type=int)
    ap.add_argument("--baselines", action="store_true")
    ap.add_argument("--analyse", action="store_true")
    ap.add_argument("--explore", type=int)
    ap.add_argument("--floor2")
    ap.add_argument("--analyse-floor2", action="store_true")
    ap.add_argument("--verdict-floor2", action="store_true")
    ap.add_argument("--analyse-explore", action="store_true")
    ap.add_argument("--verdict", action="store_true")
    a = ap.parse_args()
    if a.verdict:
        return verdict()
    if a.verdict_floor2:
        return verdict_floor2()
    if a.rig0a:
        return job_rig0a()
    C, _ = corpus(a.corpus)
    if a.rig0b:
        job_rig0b(C)
    if a.real is not None:
        job_real(C, a.real)
    if a.floor:
        job_floor(C, a.floor, a.fold)
    if a.baselines:
        job_baselines(C)
    if a.analyse:
        analyse(C)
    if a.floor2:
        job_floor2(C, a.floor2, a.fold)
    if a.analyse_floor2:
        analyse_floor2(C)
    if a.explore is not None:
        job_explore(C, a.explore)
    if a.analyse_explore:
        analyse_explore(C)


if __name__ == "__main__":
    main()
