"""
Packaged copy: e3-forgetting-actr's and the benchmark's functions named below are imported from e3_fits.py (beside this
file), which holds the parts used; three import lines and the import path differ from the study's file, nothing else.

Context-dependent forgetting, the E3 question: should E3-A12's forgetting law (pow50, r = (1 + 0.1 dt_days)^-0.5) take a
measured context term? A screen on the held-out predictions e3-forgetting-actr already made, before any refit.

Registered 6 Dec 2026, after phase 1's moderator readings (ctx_forget.py; out/summary.json) and before this script read
any outcome. Phase 1 found one context that moderates forgetting in the same direction on every corpus where it was read
(SAME: a re-encounter of the very item seen before forgets more over the gap; MODERATES on ASSISTments 2012, XES3G5M
and EDM Cup, INCONCLUSIVE on Bridge 2006-07) and one with a corpus-dependent sign (EASY). Those two are screened here.

DATA. READS CORPORA (aggregates only are written): e3-forgetting-actr's pow50 held-out predictions on its five learner
folds (scratch actr2/preds/real-<corpus>-f<k>-pow50.npz: p, y, learner, gap_days per test row), for kddcup2010-bridge06
(DataShop terms) and edmcup2023 (ASSISTments Data Terms of Use), and the benchmark row structure they were made on
(actr_real.structure, bench_floors.test_rows) for each test row's item, component and time. The rows are asserted to
align (learner order equal, gap_days equal with missing values matched). Algebra 2005-06 half A is not read.

MODERATORS (per test row, from the row structure only):
  SAME   1 when the learner answered this item before (any earlier row of the learner with the same item).
  EASY   1 when the component's first-encounter accuracy over the fold's NON-test learners is at or above the median
         over components (computed per fold, so no test outcome enters it); components with no such learner are dropped.

THE SCREEN (per corpus, moderator m). On the pow50 prediction as an offset, logistic corrections are fitted on four folds'
test rows and applied to the fifth (cross-fitting; no row is scored by a correction fitted on it):
  CTRL   logit p' = logit p + b0 + b1 g                       g = log(1 + gap_days), 0 where gap_days is missing
  CTX    logit p' = logit p + b0 + b1 g + c0 m + c1 m g
  dLL(m) = mean over held-out rows of [LL(CTX) - LL(CTRL)]   (nats per row; negative = the context term helps)
ROWS: the long-gap rows only (gap_days >= 1, e3-forgetting-actr's long-gap rows), for fitting and scoring both. A
forgetting term acts on these rows; on all rows its gain is diluted by the within-day rows it does not touch.
CTRL is the control the size of the effect: any recalibration of forgetting by the gap alone, so dLL credits only the
context. Interval: learner bootstrap (500 resamples of per-learner sums, seed 20261206).

VERDICTS (registered; MARGIN .002 nats per row, e3-forgetting-actr's margin for a forgetting law):
  "CONTEXT TERM WORTH AN E3 REFIT: <m> ON <corpus>"   dLL <= -.002 and its 95% interval below 0
  "POW50 TAKES NO <m> TERM ON <corpus>"               the 95% interval's lower edge above -.002
  "INCONCLUSIVE: <m> ON <corpus>"                     otherwise
  "NOT READ (FLOOR): <m> ON <corpus>"                 when a floor check below failed for that pair
Overall: "POW50 KEPT WITHOUT CONTEXT TERMS" unless some pair reads WORTH; then "CONTEXT TERM <m> GOES TO AN E3 REFIT"
(a refit as e3-forgetting-actr ran, not an adoption).

FLOOR (drawn outcomes on each corpus's own held-out rows and real moderator; no held-out outcome read; EASY's level
uses the non-test learners' first-encounter outcomes, as ctx_forget.py's EASY uses its conditioning variable):
  E-NULL   y ~ Bernoulli(p_pow50): pow50 is the truth; must read POW50 TAKES NO <m> TERM (not WORTH).
  E-PLANT  y ~ Bernoulli(sigmoid(logit p_pow50 - .3 m g)): level 1 forgets faster with the gap (a delta of .3 per log
           day, the size e3-forgetting-actr planted); must read WORTH.
Each pair is NOT READ (FLOOR) if either fails.
  E-REAL   (reported, no verdict) the plant at the measured size, .12 per log day (SAME's 30-day Delta on EDM Cup,
           about -.4 logit at g = log 31): what dLL a real effect of that size would give.

DEVIATION BEFORE ANY READ (disclosed). The first floor (6 Dec) scored ALL held-out rows. Its plant read dLL -.0001 to
-.0007 on all four pairs against the .002 margin, so WORTH was unreachable at any plausible size and every pair failed
its floor (out/e3-context.json "floor_allrows"). No held-out outcome had been read ("read" empty). The rows were then
restricted to the long-gap rows, as above, before the floor was rerun; margin, plant and verdicts are unchanged.
FLOOR RESULT (long-gap rows, before the read; out/e3-context.json "floor"): passes on Bridge SAME (plant dLL -.0023),
Bridge EASY (-.0085) and EDM Cup EASY (-.0085); FAILS on EDM Cup SAME (plant -.0014, short of the margin), so that pair
is NOT READ (FLOOR). E-REAL, the plant at the measured size, reads -.0002 to -.0013 on every pair: an effect the size
phase 1 measured would not clear the margin, so the expected verdict on each read pair is POW50 TAKES NO <m> TERM, and
WORTH is reachable only for an effect about 2.5 times the measured one.

PRIORS. SAME worth a refit on EDM Cup .3, on Bridge .2 (E3 carries item-level evidence through its item parameters,
which absorb part of an item-memory effect); EASY .1 on each.

    python3 e3_context.py floor|read|feas|report     # out/e3-context.json, out/feasibility-e3_context.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
OUT = HERE / "out"
CORP = {"kddcup2010-bridge06": ("bridge06", "real-bridge06"), "edmcup2023": ("edmcup", "real-edmcup")}
MODS = ["SAME", "EASY"]
MARGIN, PLANT, PLANT_REAL, NB, SEED = 0.002, 0.3, 0.12, 500, 20261206


def _sig(x):
    return 1 / (1 + np.exp(-x))


def load(corpus):
    import e3_fits as A
    F = A
    name, tag = CORP[corpus]
    tpl, _ = A.structure(name, outcomes=True)
    user, item, comp, t = tpl.user, np.asarray(tpl.item), np.asarray(tpl.comp), np.asarray(tpl.t)
    # SAME: an earlier row of this learner with this item (rows are in learner-time order within the structure)
    o = np.lexsort((np.arange(len(user)), t, item, user))
    seen = np.zeros(len(user), bool)
    dup = np.r_[False, (user[o][1:] == user[o][:-1]) & (item[o][1:] == item[o][:-1])]
    seen[o[dup]] = True
    folds = []
    first = np.r_[True, (user[1:] != user[:-1])]
    for k in range(5):
        test = F.test_rows(tpl, k)
        d = np.load(A.SCR / "preds" / f"{tag}-f{k}-pow50.npz")
        assert np.array_equal(user[test], d["learner"])
        gd = np.asarray(tpl.gap_days, float)[test]
        assert np.allclose(gd, d["gap_days"], equal_nan=True)
        # EASY from the fold's non-test learners' first encounters of each component
        tl = np.unique(user[test])
        o2 = np.lexsort((t, comp, user))
        fc = np.zeros(len(user), bool)
        fc[o2[np.r_[True, (user[o2][1:] != user[o2][:-1]) | (comp[o2][1:] != comp[o2][:-1])]]] = True
        tr = fc & ~np.isin(user, tl)
        y_all = tpl.outcomes()
        acc = np.full(int(comp.max()) + 1, np.nan)
        if True:
            n = np.bincount(comp[tr], minlength=len(acc))
            s = np.bincount(comp[tr], weights=np.asarray(y_all, float)[tr], minlength=len(acc))
            acc = np.where(n > 0, s / np.maximum(n, 1), np.nan)
        med = np.nanmedian(acc)
        easy = np.where(np.isnan(acc[comp[test]]), -1, (acc[comp[test]] >= med).astype(int))
        folds.append({"p": np.clip(d["p"], 1e-6, 1 - 1e-6), "y": d["y"].astype(float), "learner": d["learner"],
                      "g": np.log1p(np.nan_to_num(gd, nan=0.0)),
                      "long": np.nan_to_num(gd, nan=0.0) >= 1, "SAME": seen[test].astype(int), "EASY": easy})
    return folds


def _fit(off, X, y, iters=30):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = _sig(off + X @ b)
        g = X.T @ (y - p)
        H = (X * (p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        b += step
        if np.abs(step).max() < 1e-9:
            break
    return b


def _X(f, m, ctx, keep):
    g = f["g"][keep]
    cols = [np.ones(keep.sum()), g]
    if ctx:
        mm = f[m][keep].astype(float)
        cols += [mm, mm * g]
    return np.stack(cols, 1)


def _keep(f, m):
    return (f[m] >= 0) & f["long"]


def screen(folds, m, y_override=None):
    ll_rows, learners = [], []
    for k in range(5):
        tr = [j for j in range(5) if j != k]
        res = {}
        for ctx in (False, True):
            off = np.concatenate([np.log(folds[j]["p"] / (1 - folds[j]["p"]))[_keep(folds[j], m)] for j in tr])
            X = np.concatenate([_X(folds[j], m, ctx, _keep(folds[j], m)) for j in tr])
            y = np.concatenate([(folds[j]["y"] if y_override is None else y_override[j])[_keep(folds[j], m)] for j in tr])
            b = _fit(off, X, y)
            f = folds[k]
            keep = _keep(f, m)
            p2 = _sig(np.log(f["p"] / (1 - f["p"]))[keep] + _X(f, m, ctx, keep) @ b)
            yk = (f["y"] if y_override is None else y_override[k])[keep]
            res[ctx] = -(yk * np.log(p2) + (1 - yk) * np.log(1 - p2))
        ll_rows.append(res[True] - res[False])
        learners.append(folds[k]["learner"][_keep(folds[k], m)])
    d = np.concatenate(ll_rows)
    L = np.unique(np.concatenate(learners), return_inverse=True)[1]
    s = np.bincount(L, weights=d)
    c = np.bincount(L)
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(NB):
        i = rng.integers(0, len(s), len(s))
        bs.append(s[i].sum() / c[i].sum())
    lo, hi = np.quantile(bs, [.025, .975])
    return {"dLL": float(d.mean()), "ci": [float(lo), float(hi)], "rows": int(len(d)), "learners": int(len(s))}


def verdict(r, m, corpus):
    if r["dLL"] <= -MARGIN and r["ci"][1] < 0:
        return f"CONTEXT TERM WORTH AN E3 REFIT: {m} ON {corpus}"
    if r["ci"][0] > -MARGIN:
        return f"POW50 TAKES NO {m} TERM ON {corpus}"
    return f"INCONCLUSIVE: {m} ON {corpus}"


def run(mode):
    p = OUT / "e3-context.json"
    res = json.loads(p.read_text()) if p.exists() else {"floor": {}, "read": {}}
    for corpus in CORP:
        folds = load(corpus)
        for m in MODS:
            key = f"{corpus}/{m}"
            if mode == "floor" and key not in res["floor"]:
                rng = np.random.default_rng(SEED + len(key))
                yn = [(rng.random(len(f["p"])) < f["p"]).astype(float) for f in folds]
                yp = [(rng.random(len(f["p"])) < _sig(np.log(f["p"] / (1 - f["p"])) - PLANT * np.maximum(f[m], 0) * f["g"]))
                      .astype(float) for f in folds]
                yr = [(rng.random(len(f["p"])) < _sig(np.log(f["p"] / (1 - f["p"]))
                                                      - PLANT_REAL * np.maximum(f[m], 0) * f["g"])).astype(float)
                      for f in folds]
                rn, rp = screen(folds, m, yn), screen(folds, m, yp)
                vn, vp = verdict(rn, m, corpus), verdict(rp, m, corpus)
                res["floor"][key] = {"E-NULL": rn, "E-NULL_verdict": vn, "E-PLANT": rp, "E-PLANT_verdict": vp,
                                     "E-REAL": screen(folds, m, yr),
                                     "ok": (not vn.startswith("CONTEXT")) and vp.startswith("CONTEXT")}
                print(key, vn, "|", vp, flush=True)
            if mode == "read" and key not in res["read"]:
                fl = res["floor"][key]
                r = screen(folds, m)
                r["verdict"] = verdict(r, m, corpus) if fl["ok"] else f"NOT READ (FLOOR): {m} ON {corpus}"
                res["read"][key] = r
                print(key, r["verdict"], round(r["dLL"], 5), flush=True)
            p.write_text(json.dumps(res, indent=1) + "\n")
    if mode == "read" and len(res["read"]) == len(CORP) * len(MODS):
        worth = [k for k, r in res["read"].items() if r["verdict"].startswith("CONTEXT")]
        res["overall"] = ("POW50 KEPT WITHOUT CONTEXT TERMS" if not worth else
                          "; ".join(f"CONTEXT TERM {k.split('/')[1]} GOES TO AN E3 REFIT" for k in worth))
        p.write_text(json.dumps(res, indent=1) + "\n")
        print(res["overall"])


def feas():
    sys.path.insert(0, str(REPO / "shared"))
    import feasibility as F
    res = json.loads((OUT / "e3-context.json").read_text())
    reg = F.Registration(__file__)
    v = reg.verdict("WORTH", pass_string="CONTEXT TERM WORTH AN E3 REFIT: <m> ON <corpus>",
                    fail_string="POW50 TAKES NO <m> TERM / INCONCLUSIVE",
                    conditions=[F.le("dLL", -MARGIN), F.le("dLL_hi", 0.0)])
    for key, fl in res["floor"].items():
        vals = {"dLL": fl["E-PLANT"]["dLL"], "dLL_hi": fl["E-PLANT"]["ci"][1]}
        v.arm(f"E-PLANT-{key}", {k: (x, x) for k, x in vals.items()},
              F.plant(seeds=[SEED], setting=f"delta .3 per log day at level 1 on {key}", planted_pass_world=True,
                      note="drawn outcomes on the held-out rows; no real outcome read"))
        v.floor_world("pass", f"E-PLANT-{key}", vals, F.plant(seeds=[SEED], setting=key, planted_pass_world=True,
                                                               note="drawn"))
        v.floor_world("null", f"E-NULL-{key}", {"dLL": fl["E-NULL"]["dLL"], "dLL_hi": fl["E-NULL"]["ci"][1]},
                      F.plant(seeds=[SEED], setting=key, note="drawn"))
    k0 = next(iter(res["floor"]))
    f0 = res["floor"][k0]

    def ok(pair):
        rn, rp = pair
        return (not verdict(rn, "m", "c").startswith("CONTEXT")) and verdict(rp, "m", "c").startswith("CONTEXT")
    reg.floor_check("E-FLOOR", ok, mutations={"null and plant swapped": (f0["E-PLANT"], f0["E-NULL"]),
                                              "the null read as the plant": (f0["E-NULL"], f0["E-NULL"])},
                    what=f"null reads no term, plant reads WORTH (first: {k0})")
    reg.write(OUT / "feasibility-e3_context.json")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("floor", "read"):
        run(cmd)
    elif cmd == "feas":
        feas()
