"""
Retention statistic v2 for flight 1 (the flight's retention rule, item 2): a within-learner contrast to replace the dry run's pooled residual
slope on log gap, which failed its floor (phi = 0 world: -.010 [-.018, -.003]). The rule (statistic, floor worlds,
pass clauses, iteration limit, reading strings, prior) is README.md, section "Retention statistic v2", written before
any floor world or real outcome was read by this script. A rebuild of a harness on a spent corpus: it decides nothing
about flight 1 and never opens ds4524.

DATA: reads `assist-longitudinal` (ASSISTments Longitudinal / 2017 competition full release, Gervet's assist17;
research use, no redistribution) from $ASSIST_LONG (data/data-sources.json), through dry_flight.load(). The floor
worlds use only its schedule (learners, items, timestamps, skill tags: counts and timing); their outcomes are planted.
The real outcomes are read once, by --real, and only after the floor has passed (the corpus is spent).
Raw rows, planted worlds and per-row predictions stay in $DRY_SCRATCH; only aggregates go to out/.

Statistic (version 1, as the retention rule words it): residual = y - p. Gap rows: 1-28 days since the learner's previous answer on
the same skill tag. Same-session rows: < 1 hour since it, on skill tags where that learner has a gap row. Per learner
D_u = mean gap residual - mean same-session residual; T = mean of D_u over learners with both; learner-bootstrap 95%
CI (200, percentile). T < 0: the model misses forgetting.
Floor worlds (dry_flight.job_floor's construction, reproduced): logit = alpha - delta + 0.3 log(1 + opp) - phi log(1 +
gap days); Best-LR (C = 1, the 5 learner folds, no time features) out-of-fold. Worlds: the dry run's own phi = .3 and
phi = 0 worlds (rng 11, in that order), two fresh nulls, phi = .15 and .6. Planted truth: T with the residual replaced
by P_true - P_true(phi = 0).
Controls / checks (same author: a smoke check, not an independent floor): the old slope on the two reproduced worlds
must give the dry run's -.053 and -.010 (harness check); three null worlds, not one; the planted truth beside T.
Iterations (README, "Iterations"): version 1 is the retention rule's statistic as worded; later versions are added here only with
a reason read off floor worlds.
Iterations run (README): v1 failed N (null mean +.008; one null CI above 0): Best-LR's residual differs by row kind
and gap rows are mostly main problems on first try; v2 (bracket within the pair) failed N worse (+.014); v3 (v1
stratified by main/scaffold x first try) PASSED: nulls +.002/+.005/+.007 (mean +.0046, limit .005), phi .15/.3/.6
-.058/-.131/-.247 against truth -.073/-.146/-.281. Real outcomes, once (v3): E3 -.038 [-.048, -.028], Best-LR -.043,
IRT -.048, E2 -.035: all MISSES SHORT-GAP FORGETTING (a dry-run number; decides nothing).
Usage (resumable: each world writes $DRY_SCRATCH/v2/world-<name>.npz and is skipped when present):
    python3 retention_v2.py --world <name>           # build one planted world and its Best-LR predictions
    python3 retention_v2.py --floor --version 1      # score a statistic version on every world -> out/
    python3 retention_v2.py --real --version 1       # once, after the floor passed: real outcomes -> out/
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
sys.path.insert(0, str(HERE))
import dry_flight as DF  # noqa: E402

KT = DF.KT
V2 = DF.SCR / "v2"
OUT = Path(os.environ.get("DRY_SCRATCH", "/tmp/dry-flight-assist17")) / "out"
FLOOR_OUT = OUT / "retention_v2_floor.json"
REAL_OUT = OUT / "retention_v2_real.json"
SAME_MAX_DAYS = 1 / 24
B = 200
# name -> (phi, seed); seed "dry" reproduces dry_flight.job_floor's two worlds (rng 11: phi .3 first, then 0)
WORLDS = {"dry-phi0.3": (0.3, "dry"), "dry-phi0": (0.0, "dry"), "null-a": (0.0, 101), "null-b": (0.0, 102),
          "phi0.15": (0.15, 201), "phi0.6": (0.6, 401)}
NULLS = ("dry-phi0", "null-a", "null-b")
log = DF.log


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


# ---------------------------------------------------------------- worlds
def planted(df, phi, rng, nl, I):
    """The dry run's floor world: returns (y, p_true, p_noforget). Draw order as job_floor: alpha, delta, uniforms."""
    alpha = rng.normal(0, 1, nl)
    delta = rng.normal(0, 1, I)
    gap = np.nan_to_num(df.gap_days.values, nan=0.0)
    base = alpha[df.user_id.values] - delta[df.item_id.values] + 0.3 * np.log1p(df.opp.values)
    logit = base - phi * np.log1p(np.maximum(gap, 0))
    y = (rng.random(len(df)) < 1 / (1 + np.exp(-logit))).astype(np.int32)
    return y, sigmoid(logit), sigmoid(base)


def build_world(name):
    fp = V2 / f"world-{name}.npz"
    if fp.exists():
        log("skip, done", name)
        return
    from sklearn.linear_model import LogisticRegression
    phi, seed = WORLDS[name]
    df = DF.load()
    _, Q, _ = KT.load(True)
    nl, I = int(df.user_id.max()) + 1, int(df.item_id.max()) + 1
    if seed == "dry":
        rng = np.random.default_rng(11)
        first = planted(df, 0.3, rng, nl, I)
        y, pt, pn = first if phi == 0.3 else planted(df, 0.0, rng, nl, I)
    else:
        y, pt, pn = planted(df, phi, np.random.default_rng(seed), nl, I)
    t0 = time.time()
    sim = df[["user_id", "item_id", "timestamp", "skill_id"]].copy()
    sim["correct"] = y
    X = KT.encode(sim, Q, True)
    pred = np.zeros(len(sim))
    users = sim.user_id.values
    for tu in DF.folds(df):
        tem = np.isin(users, tu)
        mdl = LogisticRegression(solver="lbfgs", max_iter=1000, C=1.0).fit(X[~tem], y[~tem])
        pred[tem] = mdl.predict_proba(X[tem])[:, 1]
    V2.mkdir(parents=True, exist_ok=True)
    tmp = V2 / f"world-{name}.tmp.npz"
    np.savez_compressed(tmp, y=y, pred=pred, p_true=pt, p_noforget=pn, phi=phi)
    tmp.rename(fp)
    log("world", name, "phi", phi, round(time.time() - t0), "s")


# ---------------------------------------------------------------- statistics
class Ctx:
    """Row selections shared by every version (schedule only: no outcome)."""

    def __init__(self, df):
        self.u = df.user_id.values.astype(np.int64)
        self.k = df.kc.values.astype(np.int64)
        self.gap = df.gap_days.values
        self.t = df.t.values
        self.opp = df.opp.values
        self.nl = int(self.u.max()) + 1
        g = np.nan_to_num(self.gap, nan=-1.0)
        self.gap_rows = (g >= DF.GAP_LO) & (g <= DF.GAP_HI)
        same = (g >= 0) & (g < SAME_MAX_DAYS)
        K = int(self.k.max()) + 1
        pair_gap = np.zeros(self.nl * K, bool)
        pair_gap[self.u[self.gap_rows] * K + self.k[self.gap_rows]] = True
        self.same_rows = same & pair_gap[self.u * K + self.k]
        self.same_any = same
        first_try = df.groupby(["user_id", "item_id"], sort=False).cumcount().values == 0
        self.kind = (df.original.values.astype(np.int64) == 1) * 2 + first_try.astype(np.int64)
        # each row's previous and next answer in the same (learner, skill) pair (-1 when none)
        order = np.lexsort((self.t, self.k, self.u))
        key = self.u[order] * K + self.k[order]
        first = np.r_[True, key[1:] != key[:-1]]
        last = np.r_[key[1:] != key[:-1], True]
        self.pair_prev = np.full(len(self.u), -1, np.int64)
        self.pair_next = np.full(len(self.u), -1, np.int64)
        self.pair_prev[order[~first]] = order[np.flatnonzero(~first) - 1]
        self.pair_next[order[~last]] = order[np.flatnonzero(~last) + 1]


def per_learner_mean(ctx, sel, r):
    n = np.bincount(ctx.u[sel], minlength=ctx.nl)
    s = np.bincount(ctx.u[sel], r[sel], ctx.nl)
    with np.errstate(invalid="ignore", divide="ignore"):
        return s / n, n


def stat_v1(ctx, r):
    """The retention rule as worded: per-learner mean gap residual minus mean same-session residual (same skills); learners equal."""
    mg, ng = per_learner_mean(ctx, ctx.gap_rows, r)
    ms, ns = per_learner_mean(ctx, ctx.same_rows, r)
    ok = (ng > 0) & (ns > 0)
    return mg[ok] - ms[ok], {"learners": int(ok.sum()), "gap_rows": int(ng[ok].sum()),
                             "same_rows": int(ns[ok].sum())}


def stat_v2(ctx, r):
    """Version 2 (after v1 failed N: null T +.002/+.012/+.008, null-a CI [+.003, +.022]). Read off the null worlds
    only: Best-LR's residual varies with the position in a skill's history (opportunity 1: -.033; same-session rows
    +.004; gap rows +.014), and gap rows sit at other positions than the same-session rows of their skills (82% main
    problems against 19%). So each gap row is contrasted with its own bracket in the same (learner, skill) pair: the
    pair's previous answer and its next answer, each used only if it is itself a same-session row (< 1 hour after the
    pair's answer before it). A gap row with neither is dropped. Per learner D_u = mean over its gap rows of
    (gap residual - mean bracket residual); T = mean of D_u, learners equal."""
    u, k, n = ctx.u, ctx.k, len(r)
    same_any = ctx.same_any
    gi = np.flatnonzero(ctx.gap_rows)
    # rows are in (learner, time) order; a pair's previous / next answer is found through the pair-sorted order
    prv, nxt = ctx.pair_prev, ctx.pair_next
    a = prv[gi]
    b = nxt[gi]
    ua = (a >= 0) & same_any[np.maximum(a, 0)]
    ub = (b >= 0) & same_any[np.maximum(b, 0)]
    ok = ua | ub
    br = (np.where(ua, r[np.maximum(a, 0)], 0) + np.where(ub, r[np.maximum(b, 0)], 0)) / np.maximum(ua + ub.astype(int), 1)
    d = r[gi] - br
    gi, d = gi[ok], d[ok]
    cnt = np.bincount(u[gi], minlength=ctx.nl)
    s = np.bincount(u[gi], d, ctx.nl)
    has = cnt > 0
    return s[has] / cnt[has], {"learners": int(has.sum()), "gap_rows": int(len(gi)),
                               "bracket_rows": int(ua[ok].sum() + ub[ok].sum())}


def stat_v3(ctx, r):
    """Version 3 (after v2 failed N worse: null T +.009/+.020/+.013). Read off the null worlds only: the gap rows'
    excess residual is not a smooth trend by position (the bracket did not remove it) but a property of the row's
    kind. 82% of gap rows are main problems answered for the first time, against 19% of same-session rows; on the
    nulls, main-problem first tries in the same session carry +.010 to +.012, close to the gap rows' +.012 to +.016,
    while scaffolds carry +.003. So v1 is kept and stratified by row kind: (main problem or scaffold) x (first try on
    the item or not). Per learner, within each stratum holding both a gap row and a same-session row of the same
    skill tags: gap mean residual - same-session mean residual; D_u = their mean weighted by the learner's gap rows in
    each such stratum; gap rows in a stratum with no same-session row of that learner are dropped. T = mean of D_u,
    learners equal."""
    S = ctx.kind
    nk = int(S.max()) + 1
    key = ctx.u * nk + S
    M = ctx.nl * nk
    ng = np.bincount(key[ctx.gap_rows], minlength=M)
    sg = np.bincount(key[ctx.gap_rows], r[ctx.gap_rows], M)
    ns = np.bincount(key[ctx.same_rows], minlength=M)
    ss = np.bincount(key[ctx.same_rows], r[ctx.same_rows], M)
    ok = (ng > 0) & (ns > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = np.where(ok, sg / np.maximum(ng, 1) - ss / np.maximum(ns, 1), 0.0)
    w = np.where(ok, ng, 0).reshape(ctx.nl, nk)
    d = d.reshape(ctx.nl, nk)
    W = w.sum(1)
    has = W > 0
    return (d * w).sum(1)[has] / W[has], {"learners": int(has.sum()), "gap_rows": int(W.sum()),
                                           "same_rows": int(np.where(ok, ns, 0).sum())}


VERSIONS = {1: stat_v1, 2: stat_v2, 3: stat_v3}


def summarise(D, meta, seed=3):
    rng = np.random.default_rng(seed)
    n = len(D)
    boots = np.array([D[rng.integers(0, n, n)].mean() for _ in range(B)])
    return {"T": float(D.mean()), "ci": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))], **meta}


def old_slope(ctx, y, p):
    """The dry run's statistic (pooled residual slope on log gap), for the harness check only."""
    st = DF.retention_stat(y.astype(float), p, ctx.gap, ctx.u, B=DF.BOOT)
    return {"slope": st["slope"], "slope_ci": st["slope_ci"]}


def floor(version):
    df = DF.load()
    ctx = Ctx(df)
    fn = VERSIONS[version]
    res = {}
    for name in WORLDS:
        fp = V2 / f"world-{name}.npz"
        if not fp.exists():
            raise SystemExit(f"world {name} not built")
        z = np.load(fp)
        D, meta = fn(ctx, z["y"] - z["pred"])
        r = summarise(D, meta)
        Dt, _ = fn(ctx, z["p_true"] - z["p_noforget"])
        r["truth"] = float(Dt.mean())
        r["phi"] = float(z["phi"])
        r["ratio_to_truth"] = r["T"] / r["truth"] if r["truth"] != 0 else None
        if name.startswith("dry-"):
            r["old_slope"] = old_slope(ctx, z["y"], z["pred"])
        res[name] = r
        log(name, json.dumps({k: r[k] for k in ("T", "ci", "truth")}))
    nulls = [res[w] for w in NULLS]
    null_mean = float(np.mean([w["T"] for w in nulls]))
    N = all(w["ci"][0] <= 0 <= w["ci"][1] for w in nulls) and abs(null_mean) <= 0.005
    S = res["dry-phi0.3"]["ci"][1] < 0
    K = (res["phi0.15"]["ci"][1] < 0 and res["phi0.6"]["ci"][1] < 0
         and res["phi0.6"]["T"] < res["dry-phi0.3"]["T"] < res["phi0.15"]["T"])
    hc = (abs(res["dry-phi0.3"]["old_slope"]["slope"] - (-0.053)) <= 0.001
          and abs(res["dry-phi0"]["old_slope"]["slope"] - (-0.010)) <= 0.001)
    out = json.loads(FLOOR_OUT.read_text()) if FLOOR_OUT.exists() else {"rule": "README.md, Retention statistic v2",
                                                                       "versions": {}}
    out["versions"][str(version)] = {"doc": fn.__doc__, "worlds": res, "null_mean": null_mean,
                                     "harness_check_old_slope_reproduced": hc,
                                     "N": N, "S": S, "K": K, "pass": bool(N and S and K and hc),
                                     "scored_at": time.strftime("%Y-%m-%d %H:%M")}
    OUT.mkdir(exist_ok=True)
    FLOOR_OUT.write_text(json.dumps(out, indent=1))
    log("version", version, "N", N, "S", S, "K", K, "harness", hc, "null mean", round(null_mean, 4))


# ---------------------------------------------------------------- real outcomes (once)
def real(version):
    fl = json.loads(FLOOR_OUT.read_text())["versions"].get(str(version), {})
    if not fl.get("pass"):
        raise SystemExit(f"version {version} has not passed the floor; the real outcomes are not read")
    if REAL_OUT.exists():
        raise SystemExit(f"{REAL_OUT} exists: the real number is computed once")
    df = DF.load()
    ctx = Ctx(df)
    y = df.correct.values.astype(float)
    n = len(df)
    groups = DF.folds(df)
    kt_cache = Path(os.environ["KT_SCRATCH"]) / "cache"
    preds = {}
    for m in ("IRT", "Best-LR"):
        p = np.full(n, np.nan)
        for f, tu in enumerate(groups):
            p[np.isin(ctx.u, tu)] = np.load(kt_cache / f"dedup-{m}-f{f}.npy")
        preds[m] = p
    for m in ("E3", "E2"):
        p = np.full(n, np.nan)
        for f in range(5):
            z = np.load(DF.JOBS / f"est-cur-f{f}.npz")
            p[z["rows"]] = z[m]
        preds[m] = p
    fn = VERSIONS[version]
    res = {"version": version, "rule": "README.md, Retention statistic v2", "models": {}}
    for m, p in preds.items():
        assert not np.isnan(p).any(), m
        D, meta = fn(ctx, y - p)
        r = summarise(D, meta)
        lo, hi = r["ci"]
        r["reading"] = ("MISSES SHORT-GAP FORGETTING" if hi < 0 else "OVER-PREDICTS FORGETTING" if lo > 0
                        else "NO SHORT-GAP CONTRAST DETECTED")
        res["models"][m] = r
        log(m, json.dumps(r))
    REAL_OUT.write_text(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world")
    ap.add_argument("--floor", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--version", type=int, default=1)
    a = ap.parse_args()
    if a.world:
        return build_world(a.world)
    if a.floor:
        return floor(a.version)
    if a.real:
        return real(a.version)
    ap.print_help()


if __name__ == "__main__":
    main()
