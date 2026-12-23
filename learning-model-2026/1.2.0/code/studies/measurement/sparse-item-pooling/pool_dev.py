"""Partial pooling of sparse items in E3's stage-3 calibration: rig 0b (flag off byte-identical), rig 0c (assist17, no
harm) and the development test on bridge06 (README.md: the rule, gates and priors were committed before any run).

Reads two spent corpora through their own studies' row caches, never the raw files here:
  bridge06  KDD Cup 2010 Bridge to Algebra 2006-07 (DataShop ds4524; research use, no redistribution), the row cache
            and stored predictions of studies/measurement/flight1-bridge06 in $FLIGHT1_SCRATCH. Spent since R0155.
  assist17  ASSISTments 2017 (analysis only), the row cache and stored predictions of
            studies/measurement/dry-flight-assist17 in $DRY_SCRATCH. Spent.
Per-row predictions go to $POOL_SCRATCH; only aggregates go to out/. Never opens the untouched KDD Cup Algebra I files.

    python3 pool_dev.py --corpus bridge06 --identity     # rig 0b: the corpus's own E3 job, flag off, fold 0, no memo
    python3 pool_dev.py --corpus bridge06 --fold 0       # nested choice of s, then the outer fits (memo on)
    python3 pool_dev.py --corpus bridge06 --analyse      # aggregates -> out/<corpus>.json

Memo (README "Computation"): within one training set, stages 1-2 (gstate.static_items, cells, fit_dense) and BKT do not
read the flag, so they are cached by a fingerprint of their inputs and reused across variants; the outer flag-off fit
must reproduce the stored E3 predictions bit for bit on every fold, which is the check that the memo is harmless.
Only one core is used (OMP and BLAS threads 1).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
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
PSCR = Path(os.environ.get("POOL_SCRATCH", "/tmp/sparse-item-pooling"))
GRID = (0.5, 1.0, 2.0)
SEED = 0
MIN_AB = 30


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- corpora
class Corpus:
    """What the job needs from each corpus, through its own study's module (separate processes: the two modules set
    conflicting scratch paths at import)."""

    def __init__(self, name):
        self.name = name
        if name == "bridge06":
            sys.path.insert(0, str(ROOT / "studies/measurement/flight1-bridge06"))
            import flight1_bridge06 as FB
            self.M = FB
            self.DF = FB.DFm()
            self.df, _ = FB.rows("main")
            self.y = self.df.correct.values.astype(float)
            self.item = FB.item_meta(self.df)
            self.stored = FB.JOBS
            self.base = {m: [FB.JOBS / f"harness-main-{m}-f{f}.npy" for f in range(5)] for m in ("IRT", "Best-LR")}
        elif name == "assist17":
            sys.path.insert(0, str(ROOT / "studies/measurement/dry-flight-assist17"))
            import dry_flight as DF
            self.M = self.DF = DF
            self.df = DF.load()
            self.y = self.df.correct.values.astype(float)
            self.item = DF.item_meta(self.df)
            self.stored = DF.JOBS
            kc = Path(os.environ["KT_SCRATCH"]) / "cache"
            self.base = {m: [kc / f"dedup-{m}-f{f}.npy" for f in range(5)] for m in ("IRT", "Best-LR")}
        else:
            raise SystemExit(name)
        import kt_check as KT
        self.users = self.df.user_id.values
        self.groups = KT.folds(np.unique(self.users))
        self.U = self.df.help.values == 0     # bridge06: help 1 only on known hint-first steps (flight 1's U)

    def obs(self, mask):
        import estimator as ES
        d = self.df
        return ES.Obs(d.user_id.values.astype(np.int64), d.item_id.values.astype(np.int64),
                      (d.combo if self.name == "bridge06" else d.kc).values.astype(np.int64), self.y,
                      d.t.values, d.mc.values.astype(bool), d.help.values.astype(np.int8)).subset(mask)


CAL_KW = dict(decay_read=True, engine="own", first_encounter=3, ref_cr_only=True)


# ---------------------------------------------------------------- the memo
def _fp(*xs):
    h = hashlib.sha1()
    for x in xs:
        if isinstance(x, np.ndarray):
            h.update(str(x.dtype).encode() + str(x.shape).encode())
            h.update(np.ascontiguousarray(x).tobytes())
        else:
            h.update(repr(x).encode())
    return h.hexdigest()


def install_memo():
    import estimator as ES
    import gstate as GS
    cache = {}
    orig = {"static_items": GS.static_items, "cells": GS.cells, "fit_dense": GS.fit_dense, "fit_bkt": ES.fit_bkt}
    state = {"last_cells": None, "hits": 0, "misses": 0}

    def get(key, fn):
        if key in cache:
            state["hits"] += 1
        else:
            state["misses"] += 1
            cache[key] = fn()
        return copy.deepcopy(cache[key])

    def static_items(at, c, d, group, I, rounds=4, log=print):
        key = ("si", _fp(at.i, at.l, at.y, at.x, c, d, np.asarray(group), I, rounds))
        return get(key, lambda: orig["static_items"](at, c, d, group, I, rounds=rounds, log=log))

    def cells(at, th, a, b, c, d, K, beta=0.0):
        key = ("cells", _fp(at.i, at.l, at.y, at.x, at.S, th, a, b, c, d, K, beta))
        state["last_cells"] = key
        return get(key, lambda: orig["cells"](at, th, a, b, c, d, K, beta))

    def fit_dense(cl, r, *args, **kw):
        key = ("dense", state["last_cells"], r, repr(args), repr(sorted(kw.items())))
        return get(key, lambda: orig["fit_dense"](cl, r, *args, **kw))

    def fit_bkt(at, K, iters=25, cap=150, log=print):
        key = ("bkt", _fp(at.i, at.l, at.y, at.k, K, iters, cap))
        return get(key, lambda: orig["fit_bkt"](at, K, iters=iters, cap=cap, log=log))

    GS.static_items, GS.cells, GS.fit_dense, ES.fit_bkt = static_items, cells, fit_dense, fit_bkt
    return state


# ---------------------------------------------------------------- one fit, one prediction
def fit_predict(C, train, test, pool):
    """Calibrate on rows `train` (flag `pool`), run the filter on rows `test` in time order: E3's P per test row (in
    df order, asserted) and the model's meta."""
    import estimator as ES
    I, K, item_comp, item_mc = C.item
    t0 = time.time()
    m = ES.calibrate(C.obs(train), item_comp, item_mc, K, log=log, item_pool=pool, **CAL_KW)
    rws = np.flatnonzero(test)
    at = ES.Att(C.obs(test))
    assert np.array_equal(at.ob.t, C.df.t.values[rws]) and np.array_equal(at.ob.l, C.users[rws])
    o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
    meta = {"pool": None if pool is None else list(pool), "seconds": round(time.time() - t0), "beta": m.beta,
            "clipped_share": o["clipped"] / max(len(rws), 1), "item_pool": m.meta.get("item_pool")}
    return o["P"], meta


def logloss(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def job_fold(C, f):
    out_fp = PSCR / f"{C.name}-f{f}.npz"
    if out_fp.exists():
        log("exists", out_fp)
        return
    state = install_memo()
    te = np.isin(C.users, C.groups[f])
    tr_users = np.setdiff1d(np.unique(C.users), C.groups[f])
    rng = np.random.default_rng(SEED + 100 + f)          # the harness's inner split
    val_users = rng.choice(tr_users, size=int(round(0.2 * len(tr_users))), replace=False)
    va = np.isin(C.users, val_users)
    meta = {"corpus": C.name, "fold": f, "inner": {}, "outer": {}}
    # outer flag off first (fail fast): it must equal the stored E3 bit for bit
    preds = {}
    p_off, mm = fit_predict(C, ~te, te, None)
    z = np.load(C.stored / f"est-cur-f{f}.npz")
    assert np.array_equal(z["rows"], np.flatnonzero(te))
    mm["equals_stored_E3_bitwise"] = bool(p_off.tobytes() == z["E3"].tobytes())
    log(C.name, f, "flag off equals stored E3 bitwise:", mm["equals_stored_E3_bitwise"])
    if not mm["equals_stored_E3_bitwise"]:
        raise SystemExit("rig 0b FAILED: flag off differs from the stored E3 (README: any difference stops the run)")
    meta["outer"]["off"] = mm
    preds["off"] = p_off
    # inner: choose s on the validation learners' U rows (README rule 5)
    for s in GRID:
        p, mm = fit_predict(C, ~te & ~va, va, ("eb", s))
        rv = np.flatnonzero(va)
        mm["val_logloss_U"] = logloss(C.y[rv][C.U[rv]], p[C.U[rv]])
        meta["inner"][str(s)] = mm
        log(C.name, f, "inner s", s, "val logloss U", round(mm["val_logloss_U"], 6), mm["item_pool"]["tau_b"])
    ll = {s: meta["inner"][str(s)]["val_logloss_U"] for s in GRID}
    best = min(ll.values())
    s_star = 1.0 if ll[1.0] == best else min(GRID, key=lambda s: ll[s])
    meta["s_chosen"] = s_star
    # outer: every s on the test fold
    for s in GRID:
        p, mm = fit_predict(C, ~te, te, ("eb", s))
        meta["outer"][str(s)] = mm
        preds[f"eb{s}"] = p
        log(C.name, f, "outer s", s, mm["item_pool"]["tau_b"], mm["seconds"], "s")
    I = C.item[0]
    n_item = np.bincount(C.df.item_id.values[~te], None, I)
    rws = np.flatnonzero(te)
    meta["memo"] = {"hits": state["hits"], "misses": state["misses"]}
    PSCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_fp, rows=rws, item_train_rows=n_item[C.df.item_id.values[rws]], **preds)
    (PSCR / f"{C.name}-f{f}.json").write_text(json.dumps(meta, indent=1))


def job_identity(C):
    """Rig 0b, clean: the corpus's own E3 job for fold 0 with today's code (flag off), no memo; every stored array."""
    fp = PSCR / f"{C.name}-identity.json"
    if fp.exists():
        log("exists", fp)
        return
    z = np.load(C.stored / "est-cur-f0.npz")
    if C.name == "bridge06":
        out, _ = C.M.run_e3(C.df, C.df.correct.values, 0, "cur", arms=True)
    else:
        d = PSCR / "identity-assist17"
        d.mkdir(parents=True, exist_ok=True)
        C.M.JOBS = d                      # job_est writes its npz here, not over the stored one
        C.M.job_est("cur", 0)
        out = dict(np.load(d / "est-cur-f0.npz"))
    keys = sorted(set(z.files) | set(out))
    res = {k: bool(k in z.files and k in out and np.asarray(out[k]).dtype == z[k].dtype
                   and np.asarray(out[k]).tobytes() == z[k].tobytes()) for k in keys}
    r = {"corpus": C.name, "fold": 0, "arrays": res, "all_identical": all(res.values())}
    PSCR.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(r, indent=1))
    log("identity", json.dumps(r))


# ---------------------------------------------------------------- aggregates
def analyse(C):
    DF = C.DF
    n = len(C.df)
    y = C.y
    metas = [json.loads((PSCR / f"{C.name}-f{f}.json").read_text()) for f in range(5)]
    preds = {}
    ntr = np.full(n, -1)
    for f in range(5):
        z = np.load(PSCR / f"{C.name}-f{f}.npz")
        ntr[z["rows"]] = z["item_train_rows"]
        for k in z.files:
            if k not in ("rows", "item_train_rows"):
                preds.setdefault(k, np.full(n, np.nan))[z["rows"]] = z[k]
        s = metas[f]["s_chosen"]
        preds.setdefault("chosen", np.full(n, np.nan))[z["rows"]] = z[f"eb{s}"]
    for m, fps in C.base.items():
        p = np.full(n, np.nan)
        for f, tu in enumerate(C.groups):
            p[np.isin(C.users, tu)] = np.load(fps[f])
        preds[m] = p
    assert all(np.isfinite(p).all() for p in preds.values()) and (ntr >= 0).all()
    own = ntr >= MIN_AB
    sets = {"all": np.ones(n, bool), "U": C.U, "U own": C.U & own, "U sparse": C.U & ~own,
            "all own": own, "all sparse": ~own}

    def summ(p, s):
        c = DF.calib(y[s], p[s])
        return {"auc": DF.auc(y[s], p[s]), "cal_slope": c["cal_slope"], "ece": c["ece"], "logloss": c["logloss"],
                "mean_pred": c["mean_pred"], "mean_obs": c["mean_obs"], "n": int(s.sum())}

    res = {"corpus": C.name, "rule": "README.md (committed before any run)", "grid": GRID,
           "s_chosen": [m["s_chosen"] for m in metas],
           "inner_val_logloss_U": [{k: v["val_logloss_U"] for k, v in m["inner"].items()} for m in metas],
           "tau": [{k: (v["item_pool"] or {}).get("tau_b") for k, v in m["outer"].items()} for m in metas],
           "tau_la": [{k: (v["item_pool"] or {}).get("tau_la") for k, v in m["outer"].items()} for m in metas],
           "flag_off_equals_stored_bitwise": [m["outer"]["off"]["equals_stored_E3_bitwise"] for m in metas],
           "clipped_share": [{k: v["clipped_share"] for k, v in m["outer"].items()} for m in metas],
           "share_test_rows_own_params": float(own.mean()), "share_test_rows_any_training_row": float((ntr >= 1).mean()),
           "share_U_rows_own_params": float(own[C.U].mean()), "models": {}}
    for sname, s in sets.items():
        res["models"][sname] = {k: summ(p, s) for k, p in preds.items()}
    # the pre-stated reading (README)
    U = res["models"]
    gap = {k: U["U sparse"][k]["auc"] - U["U sparse"]["Best-LR"]["auc"] for k in preds}
    res["sparse_gap_U"] = gap
    res["sparse_gap_closed_share"] = {k: 1 - gap[k] / gap["off"] for k in preds if k.startswith("eb") or k == "chosen"}
    if C.name == "bridge06":
        us = C.users[C.U]
        ys = y[C.U]
        boot = {}
        for k in ("off", "chosen"):
            e = preds[k][C.U]
            for ref in ("Best-LR", "IRT"):
                b = preds[ref][C.U]
                boot[f"{k} - {ref}"] = {"d_auc": DF.auc(ys, e) - DF.auc(ys, b),
                                        "ci": DF.learner_boot(us, lambda ix: DF.auc(ys[ix], e[ix]) - DF.auc(ys[ix], b[ix]),
                                                              B=200, seed=3)}
        res["bootstrap_U"] = boot
        ch, off = U, "off"
        a_ = ch["U sparse"]["chosen"]["auc"]
        closed = res["sparse_gap_closed_share"]["chosen"]
        slope = ch["U"]["chosen"]["cal_slope"]
        slope_off = ch["U"]["off"]["cal_slope"]
        own_drop = ch["U own"]["off"]["auc"] - ch["U own"]["chosen"]["auc"]
        res["reading_parts"] = {"a_gap_closed_half": closed >= 0.5, "b_slope_in_band": 0.9 <= slope <= 1.1,
                                "c_own_items_not_worse_002": own_drop <= 0.002, "own_items_drop": own_drop,
                                "closed_share": closed, "slope_U": slope, "slope_U_off": slope_off,
                                "sparse_auc_chosen": a_}
        res["diagnostic_N1"] = boot["chosen - Best-LR"]["ci"][0] >= -0.02
        res["diagnostic_N3"] = (U["all"]["chosen"]["ece"] <= 0.02 and 0.9 <= U["all"]["chosen"]["cal_slope"] <= 1.1)
    else:
        dr = json.loads((ROOT / "studies/measurement/dry-flight-assist17/out/dry_flight.json").read_text())
        res["dry_run_printed"] = {"auc_all": dr["models"]["E3"]["auc"], "auc_help_none": dr["slices"]["help none"]["E3"]["auc"]
                                  if "E3" in dr["slices"]["help none"] else None,
                                  "cal_slope_all": dr["models"]["E3"]["cal_slope"]}
        c = U
        res["rig0c"] = {"d_auc_all": c["all"]["chosen"]["auc"] - c["all"]["off"]["auc"],
                        "d_auc_U": c["U"]["chosen"]["auc"] - c["U"]["off"]["auc"],
                        "d_slope_all": c["all"]["chosen"]["cal_slope"] - c["all"]["off"]["cal_slope"]}
        r0 = res["rig0c"]
        res["rig0c"]["pass"] = bool(abs(r0["d_auc_all"]) <= 0.002 and abs(r0["d_auc_U"]) <= 0.002
                                    and abs(r0["d_slope_all"]) <= 0.02)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{C.name}.json").write_text(json.dumps(res, indent=1))
    log(C.name, "written", OUT / f"{C.name}.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True, choices=("bridge06", "assist17"))
    ap.add_argument("--identity", action="store_true")
    ap.add_argument("--fold", type=int)
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    C = Corpus(a.corpus)
    if a.identity:
        job_identity(C)
    if a.fold is not None:
        job_fold(C, a.fold)
    if a.analyse:
        analyse(C)


if __name__ == "__main__":
    main()
