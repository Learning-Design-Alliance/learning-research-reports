"""Scorer of the next flight's bundle pre-flight (rig 3b, spent data). Registration:
reviews/2026-11-06-bundle-preflight-registration.md, s4-s5 as amended by Amendment 1 (written before the seal opens).

It opens a sealed file only through `_sealed()`, which refuses unless `preflight2.read_open()` holds: review approved,
conditions 1-9 recorded with commits, the gap floor's verdict verified at its commit, every manifest committed and
unchanged, and the sha256 of every file in `preflight2.PINNED` (this file included) equal to the independent code
check's. It writes out/preflight2-RESULT.json and .md once; it refuses if either exists (the reading is run once).

Every statistic comes from flight 1's own functions (flight1_bridge06: rows, sets, kt, DFm, next_answer_verdict,
retention_on, retention_steps, prediction_region, stat, summarise, ctx_for, planted_world; dry_flight: auc, calib,
learner_boot, false_mastery) and, for the dose rule of W2, from the gap study's `gap_dev.dose_rule` (clause (a)). The
few lines copied rather than called are marked "copied from" with their source.

DATA: reads `kddcup2010-bridge06` (DataShop ds4524; research use, no redistribution; spent) through flight 1's
row cache and stored harness predictions, and synthetic outcomes in $PF2_SCRATCH. Never an untouched KDD Cup corpus.

    python3 score_preflight2.py                    # the reading (read-open only)
    python3 score_preflight2.py --selftest-flight1 # the real-data path on flight 1's own stored E3: must reproduce
                                                   # a separate study's strings
    python3 score_preflight2.py --rehearse-sim     # the simulator path on spent, already-read arms (ov1b vs ov1b-base,
                                                   # seeds 0-4): code path only, prints the verdict line
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight2 as P  # noqa: E402
import layout  # noqa: E402  (model/layout.py: where things sit in this repository)

P._paths()
FB = P.flight1()
DF = FB.DFm()
KT = FB.kt()
OUT_JSON = HERE / "out" / "preflight2-RESULT.json"
OUT_MD = HERE / "out" / "preflight2-RESULT.md"
B_FM = 0.05            # false-mastery excess tolerance (flight 1 F1/F2)
STRATUM_MIN_U = 2000   # R3: strata with at least this many U test rows
_OPEN = {"ok": False}


def _sealed(rel):
    """The only door to a sealed file."""
    if not _OPEN["ok"]:
        raise SystemExit("refused (sealed, PROCESS 38): read-open does not hold")
    base = P.SEAL_REPO if rel.startswith(("sim/", "counted/")) else P.SEAL_SCR
    return base / rel


# ---------------------------------------------------------------- sources: the sealed run, or flight 1 (selftest)
class Sealed:
    label = "sealed pre-flight outputs"

    def real(self, arm, variant, f):
        v = "" if variant == "cur" else f"@{variant}"
        return dict(np.load(_sealed(f"real-{arm}{v}-f{f}.npz")))

    def real_valid(self, arm, f):
        return bool(json.loads((P.INTEG / f"real-{arm}-f{f}.json").read_text()).get("valid"))

    def floor(self, name, arm, f):
        return dict(np.load(_sealed(f"floor-{name}-{arm}-f{f}.npz")))


class Flight1:
    """Flight 1's own stored E3 (accept-, no pooling, no gap term), in place of the pre-flight's arm."""
    label = "flight 1's stored E3 (selftest)"

    def real(self, arm, variant, f):
        return dict(np.load(FB.JOBS / f"est-{variant}-f{f}.npz"))

    def real_valid(self, arm, f):
        return bool(json.loads((FB.JOBS / f"est-cur-f{f}.json").read_text()).get("valid"))

    def floor(self, name, arm, f):
        return dict(np.load(FB.JOBS / f"floor-est-{name}-f{f}.npz"))


# ---------------------------------------------------------------- the real-data reading (s4; R1-R4)
def _fill(n, parts, keys):
    out = {k: np.full(n, np.nan) for k in keys}
    for z in parts:
        for k in keys:
            if k in z:
                out[k][z["rows"]] = z[k]
    return {k: v for k, v in out.items() if np.isfinite(v).all()}


def real_reading(src, arm, ref_arm=None, light=False):
    """Flight 1's analysis (flight1_bridge06.analyse, which writes its own file and runs once, so its body is
    followed here call for call) for E3 = `arm`; with `ref_arm`, the R3 comparison against it."""
    df, Q = FB.rows("main")
    y = df.correct.values.astype(float)
    users = df.user_id.values
    n = len(df)
    groups = KT.folds(np.unique(users))
    S, hint_first, ambiguous = FB.sets(df)
    preds = {}
    for m in ("IRT", "Best-LR"):            # flight 1's stored harness fits, exempt by name from clause I (M5)
        p = np.full(n, np.nan)
        for f, tu in enumerate(groups):
            p[np.isin(users, tu)] = np.load(FB.JOBS / f"harness-main-{m}-f{f}.npy")
        preds[m] = p
    cur = [src.real(arm, "cur", f) for f in range(5)]
    got = _fill(n, cur, ("E3", "E0", "E1", "E2", "E3_mast", "E3_mast_h", "E1_known_pre"))
    for k in ("E3", "E0", "E1", "E2"):
        if k in got:
            preds[k] = got[k]
    extra = {k: got[k] for k in ("E3_mast", "E1_known_pre") if k in got}
    for v in ("none", "fast"):
        z = _fill(n, [src.real(arm, v, f) for f in range(5)], ("E3",))
        if "E3" in z:
            preds[f"E3@{v}"] = z["E3"]
    valid = "E3" in preds and all(src.real_valid(arm, f) for f in range(5))
    res = {"arm": arm, "source": src.label, "valid_e3_run": valid, "models": {}}
    for sname, s in S.items():
        res["models"][sname] = {m: {"auc": DF.auc(y[s], p[s]), **{k: v for k, v in DF.calib(y[s], p[s]).items()
                                                                   if k != "reliability"}}
                                for m, p in preds.items()}
    # next answers (s4: N1, N2, N3 on all rows; U and U-strict calibration reported beside, C1)
    if not valid:
        na = {"U": {"string": "FLIGHT 1 NEXT ANSWERS: FAIL: NOT A VALID E3 RUN"}}
    else:
        cal_all = res["models"]["all"]["E3"]   # valid implies "E3" in preds (m10)
        na = {k: FB.next_answer_verdict(DF, y, preds, users, S[k], cal_all) for k in ("U", "U-strict", "all")}
        if na["U-strict"]["string"] != na["U"]["string"]:
            na["U"]["string"] += " (U-STRICT: " + na["U-strict"]["string"].replace("FLIGHT 1 NEXT ANSWERS: ", "") + ")"
    na["N3_on_U_reported"] = {k: res["models"][k]["E3"].get(x) for k in ("U", "U-strict") for x in ("ece", "cal_slope")}
    res["next_answers"] = na
    # forgetting-curve sensitivity (required report, m5): copied from flight1_bridge06.analyse
    sens = {}
    for sname in ("U", "all"):
        sens[sname] = {v: {"auc": res["models"][sname].get(nm, {}).get("auc"),
                           "brier": res["models"][sname].get(nm, {}).get("brier")}
                       for v, nm in (("cur", "E3"), ("none", "E3@none"), ("fast", "E3@fast"))}
        a = [x["auc"] for x in sens[sname].values() if x["auc"] is not None]
        b_ = [x["brier"] for x in sens[sname].values() if x["brier"] is not None]
        sens[sname]["spread_auc"] = float(max(a) - min(a)) if len(a) == 3 else None
        sens[sname]["spread_brier"] = float(max(b_) - min(b_)) if len(b_) == 3 else None
    su = sens["U"]
    sens["reading"] = (None if su["spread_auc"] is None else
                       "next answers do not depend on the forgetting form"
                       if su["spread_auc"] <= 0.005 and su["spread_brier"] <= 0.002
                       else "next answers DEPEND on the forgetting form")
    res["forgetting_sensitivity"] = sens
    # retention: flight 1's floor (version 2, Best-LR part, stored) and E3's null floor for THIS arm (C2)
    fl = json.loads((FB.OUT / "floor.json").read_text())["versions"]["2"]["all"]
    ctx = FB.ctx_for(df)
    e3n = []
    for name in P.NULLS:
        yn, _, _, _ = FB.planted_world(df, name)
        pn = _fill(n, [src.floor(name, arm, f) for f in range(5)], ("E3",))["E3"]
        D, me = FB.stat(2, ctx, yn - pn)
        e3n.append(FB.summarise(D, me))
    # copied from flight1_bridge06.floor: every null CI covers 0 and |mean of the three T| <= .01
    e3_null_pass = (all(e["ci"][0] <= 0 <= e["ci"][1] for e in e3n)
                    and abs(float(np.mean([e["T"] for e in e3n]))) <= 0.01)
    ret_preds = {m: preds[m] for m in ("E3", "Best-LR", "IRT", "E2", "E3@none", "E3@fast") if m in preds}
    rt = {"U": FB.retention_on(df, y, ret_preds, S["U"], 2), "all": FB.retention_on(df, y, ret_preds, None, 2),
          "floor_best_lr_pass": fl["pass"], "E3_null": e3n, "E3_null_pass": bool(e3_null_pass)}
    # copied from flight1_bridge06.analyse (C1-C3 order: floor, then steps 2-4 on U, then on all rows)
    if not fl["pass"]:
        rstr = "RETENTION NOT READ: FLOOR"
    elif not e3_null_pass:
        rstr = "RETENTION NOT READ: FLOOR (E3)"
    elif not valid:
        rstr = "RETENTION NOT JUDGED: NOT A VALID E3 RUN"
    else:
        rstr = None
        for sname in ("U", "all"):
            st = FB.retention_steps(rt[sname])
            if st is not None:
                rstr = f"{st} ({'U' if sname == 'U' else 'ALL ROWS'})"
                break
        rstr = rstr or "FLIGHT 1 RETENTION: PASS"
    rt["string"] = rstr
    rt["prediction_region_U"] = (FB.prediction_region(rt["U"]) if rstr and "NOT" not in rstr.split(":")[0]
                                 else "untested: retention not read")
    res["retention"] = rt
    # false mastery: knowledge-state claim gates (C3); offset-predictive claim reported beside
    fm = DF.false_mastery(df, y, preds, extra)
    e = fm.get("E3", {})
    ok = valid and all((not e.get(g, {}).get("too_few", True)) and e[g]["excess_ci"][1] <= B_FM
                       for g in ("all", "slow", "fast"))
    fm["string"] = ("FALSE MASTERY NOT JUDGED: NOT A VALID E3 RUN" if not valid else
                    "FALSE MASTERY WITHIN TOLERANCE" if ok else "FALSE MASTERY OUT OF TOLERANCE OR TOO FEW")
    res["false_mastery"] = fm
    if "E3_mast_h" in got:
        fh = DF.false_mastery(df, y, preds, {**extra, "E3_mast": got["E3_mast_h"]})
        res["false_mastery_offset_predictive_report_only"] = fh.get("E3")
    if light:
        return res, None
    # PROCESS 40 strata (reported; R3 reads them when ref_arm is given)
    strata = strata_masks(df, Q, groups, S)
    refp = None
    if ref_arm is not None:
        refp = _fill(n, [src.real(ref_arm, "cur", f) for f in range(5)], ("E3",))["E3"]
    rows = {}
    for nm, m in strata.items():
        s = m & S["U"]
        if s.sum() < 50 or len(np.unique(y[s])) < 2:
            continue
        r = {"n_U": int(s.sum())}
        for lab, p in (("E3", preds["E3"]), ("Best-LR", preds["Best-LR"])) + ((("ref", refp),) if refp is not None else ()):
            c = DF.calib(y[s], p[s])
            r[lab] = {"auc": DF.auc(y[s], p[s]), "cal_slope": c["cal_slope"], "ece": c["ece"],
                      "mean_pred": c["mean_pred"], "mean_obs": c["mean_obs"]}
        ys, es, bs, us = y[s], preds["E3"][s], preds["Best-LR"][s], users[s]
        r["E3-Best-LR"] = DF.auc(ys, es) - DF.auc(ys, bs)
        r["E3-Best-LR_ci"] = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3)
        rows[nm] = r
    res["strata_U"] = rows
    res["share_test_rows_own_item_parameters"] = float(strata[">=30 rows"].mean())
    r3 = None
    if refp is not None:
        harm = []
        for nm, r in rows.items():
            if r["n_U"] < STRATUM_MIN_U:
                continue
            vals = (r["E3"]["auc"], r["ref"]["auc"], r["E3"]["cal_slope"], r["ref"]["cal_slope"])
            if not all(np.isfinite(vals)):            # code check m4: a non-finite reading counts as harm
                harm.append(nm + " (non-finite)")
            elif r["E3"]["auc"] < r["ref"]["auc"] - 0.002 or abs(r["E3"]["cal_slope"] - 1) - abs(r["ref"]["cal_slope"] - 1) > 0.05:
                harm.append(nm)
        r3 = {"harmed_strata": harm, "holds": not harm}
    return res, r3


def strata_masks(df, Q, groups, S):
    """PROCESS 40 strata (registration s2.1). Each is later intersected with U, so "U (all)" is the whole U set and
    "U-strict" is U-strict (code check B1: s2.1's list ends "all rows vs U vs U-strict")."""
    users = df.user_id.values
    n = len(df)
    ntr = np.full(n, -1)
    for tu in groups:
        te = np.isin(users, tu)
        ntr[te] = np.bincount(df.item_id.values[~te], None, int(df.item_id.max()) + 1)[df.item_id.values[te]]
    pos = df.groupby("user_id").cumcount().values
    multi = np.asarray(Q.sum(1)).ravel()[df.item_id.values] > 1
    gap = np.nan_to_num(df.gap_days.values.astype(float), nan=-1.0)
    m = {"U (all)": np.ones(n, bool), "U-strict": S["U-strict"], ">=30 rows": ntr >= 30, "<30 rows": ntr < 30}
    for lo, hi in ((0, 0), (1, 4), (5, 14), (15, 29), (30, 99), (100, 10 ** 9)):
        m[f"rows {lo}-{hi if hi < 10 ** 8 else 'inf'}"] = (ntr >= lo) & (ntr <= hi)
    m.update({"first encounter": df.opp.values == 0, "not first encounter": df.opp.values > 0,
              "cold start (first 10)": pos < 10, "after first 10": pos >= 10,
              "multi-KC": multi, "single-KC": ~multi, "return (gap >= 1 h)": gap >= P.RET_DAYS,
              "within sitting": (gap >= 0) & (gap < P.RET_DAYS), "first step of a view": df.first_step.values,
              "later step": ~df.first_step.values})
    return m


def n1_width_at(src, arm, n_learners, reps=5, seed=11):
    """M7 (report only): N1's 95% CI half-width at `n_learners` learners, from bridge06 learner subsets."""
    df, _ = FB.rows("main")
    y = df.correct.values.astype(float)
    users = df.user_id.values
    S = FB.sets(df)[0]["U"]
    e = _fill(len(df), [src.real(arm, "cur", f) for f in range(5)], ("E3",))["E3"]
    b = np.full(len(df), np.nan)
    for f, tu in enumerate(KT.folds(np.unique(users))):
        b[np.isin(users, tu)] = np.load(FB.JOBS / f"harness-main-Best-LR-f{f}.npy")
    rng = np.random.default_rng(seed)
    w = []
    for _ in range(reps):
        pick = rng.choice(np.unique(users), n_learners, replace=False)
        s = S & np.isin(users, pick)
        ys, es, bs, us = y[s], e[s], b[s], users[s]
        ci = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3)
        w.append((ci[1] - ci[0]) / 2)
    return {"n_learners": int(n_learners), "reps": reps, "half_width_mean": float(np.mean(w)), "half_widths": w}


# ---------------------------------------------------------------- the worlds (W1, W2)
class _C:
    name = "bridge06"
    M = FB


def worlds_reading(form):
    sys.path.insert(0, str(P.GAP_DIR))
    GD = layout.need("gap_dev", "the gap-term study's development code")
    out = {}
    for name, (shape, step, dose, seed) in P.WORLDS.items():
        df, _, _, y, _ = P._world_df(name)
        n = len(df)
        wf = P.WSCR / f"{name}.npz"            # the world's synthetic outcomes and truth (scratch, not sealed)
        if P._sha(wf) != json.loads((P.INTEG / "world-hashes.json").read_text())[name]:
            raise SystemExit(f"refused: world file {name} does not hash to its integrity record (code check m6)")
        z = np.load(wf)
        p_true = z["p"]          # the TRUE probability, planted offset included: the oracle (M8)
        users = df.user_id.values
        A = {k: np.full(n, np.nan) for k in ("E3-ref", "Best-LR", "IRT", "Best-LR@1000", "IRT@1000", "E3-bundle",
                                             "E3-ctrl")}
        ntr = np.full(n, -1)
        sel = np.zeros(n, bool)
        for f in P.WORLD_FOLDS:
            r0 = dict(np.load(_sealed(f"world-{name}-f{f}.npz")))
            r5 = dict(np.load(_sealed(f"world-{name}-f{f}-lr5000.npz")))
            r = r0["rows"]
            assert np.array_equal(r, r5["rows"])
            sel[r] = True
            ntr[r] = r0["item_train_rows"]
            A["E3-ref"][r] = r0["E3-ref"]
            A["Best-LR@1000"][r], A["IRT@1000"][r] = r0["Best-LR"], r0["IRT"]
            A["Best-LR"][r], A["IRT"][r] = r5["Best-LR"], r5["IRT"]          # s3.3: the max_iter-5000 fits are read
            if form == "step+dose@all":
                for arm in ("bundle", "ctrl"):
                    ra = dict(np.load(_sealed(f"world-{name}-{arm}-f{f}.npz")))
                    A[f"E3-{arm}"][ra["rows"]] = ra[f"E3-{arm}"]
        A["oracle"] = p_true
        w = {"shape": shape, "planted": {"step": step, "dose": dose}, "n_learners": int(len(np.unique(users))),
             "test_learners": int(len(np.unique(users[sel]))), "share_sparse": float((sel & (ntr < 30)).sum() / sel.sum()),
             "label": "SYNTHETIC recovery check of a correctly specified effect (m2): screens, never decides alone"}
        sp = sel & (ntr < 30)
        w["sparse"] = {k: DF.auc(y[sp], v[sp]) for k, v in A.items() if np.isfinite(v[sp]).all()}
        arms = ["E3-ref"] + (["E3-bundle"] if form == "step+dose@all" else [])
        w["W1"] = {a: {"minus_best_lr": w["sparse"][a] - w["sparse"]["Best-LR"]} for a in arms}
        w["W1"]["oracle_minus_best_lr"] = w["sparse"]["oracle"] - w["sparse"]["Best-LR"]
        w["W1_holds"] = all(w["W1"][a]["minus_best_lr"] >= -0.02 for a in arms)
        for a in arms:                          # M7, for ref and the bundle that flies (code check m9)
            ys, es, bs, us = y[sel], A[a][sel], A["Best-LR"][sel], users[sel]
            ci = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3)
            w[f"M7_{a}_minus_best_lr_ci_half_width"] = (ci[1] - ci[0]) / 2
        if form == "step+dose@all":
            ctx = FB.ctx_for(df, sel)
            T = {}
            for k in ("E3-ref", "E3-bundle", "E3-ctrl", "oracle"):
                p = np.where(sel, A[k], 0.5) if k != "oracle" else A[k]
                D, me = FB.stat(2, ctx, y - p)
                T[k] = FB.summarise(D, me)
            w["T"] = T
            ret = sel & (np.nan_to_num(df.gap_days.values.astype(float), nan=-1.0) >= P.RET_DAYS)
            pg, pc = np.where(sel, A["E3-bundle"], 0.5), np.where(sel, A["E3-ctrl"], 0.5)
            dr = GD.dose_rule(_C, y.astype(float), users, ctx, ret, pg, pc, DF)
            w["dose_rule_clause_a"] = {k: dr[k] for k in ("a_dlogloss", "a_ci", "a_holds", "n_return_rows")}
            tr, tb, to = T["E3-ref"]["T"], T["E3-bundle"]["T"], T["oracle"]["T"]
            if dose == 0 and step == 0:
                w["W2"] = {"kind": "null", "fires": dr["a_holds"], "dT": tb - tr,
                           "holds": (not dr["a_holds"]) and abs(tb - tr) <= 0.005}
            elif tr >= 0:
                w["W2"] = {"kind": "planted", "string": "W2 NOT READ: T_ref >= 0 (no contrast to remove)",
                           "holds": False}
            else:
                w["W2"] = {"kind": "planted", "T_ref": tr, "T_bundle": tb, "T_oracle": to,
                           "holds": abs(tb - to) <= 0.5 * abs(tr - to)}
        out[name] = w
    return out


# ---------------------------------------------------------------- the simulator (S)
_REVIEWED = {}


def reviewed_registry():
    """Amendment 5: the target registry S reads is overlay 1b's REVIEWED targets.yaml, taken from git at
    preflight2.REVIEWED_TARGETS_COMMIT (sha256 must equal score_overlay1b.PINNED_SHA['targets.yaml']), written to the
    working copy and substituted for the working-tree file in target_registry.load. Installed before score_flight1 or
    score_overlay1b is imported (score_flight1 captures target_registry.load at import)."""
    if _REVIEWED:
        return _REVIEWED["path"]
    import subprocess
    import target_registry as TR
    blob = subprocess.run(["git", "show", f"{P.REVIEWED_TARGETS_COMMIT}:{P.REVIEWED_TARGETS_PATH}"], cwd=P.ROOT,
                          capture_output=True, check=True).stdout
    want = "fc84905df5d2bba682f7b3aef80526ecc26c3bd2944c06524748a30d4e15b0fe"   # score_overlay1b.PINNED_SHA
    if hashlib.sha256(blob).hexdigest() != want:
        raise SystemExit("refused: the reviewed targets.yaml blob does not hash to overlay 1b's pin")
    fp = P.PSCR / "reviewed-targets.yaml"
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_bytes(blob)
    orig, work = TR.load, Path(TR.REGISTRY).resolve()

    def load(path=TR.REGISTRY):
        return orig(fp if Path(path).resolve() == work else path)
    TR.load = load
    _REVIEWED.update(path=fp, sha256=want, commit=P.REVIEWED_TARGETS_COMMIT)
    return fp


def sim_spec(cand, base, seeds, version, sc_tag=None):
    if "score_flight1" in sys.modules and not _REVIEWED:
        raise SystemExit("refused: score_flight1 imported before the reviewed registry was installed")
    reviewed_registry()
    import score_overlay1b as O1B   # applies overlay 1b's overlay: part of the model,
    import score_flight1 as SF      # flight 1's pre-flight counted rule (its SPEC), the ordinary counted rule here
    # code check M5 and Amendment 5: overlay 1b's pins and frozen overlay. Its targets.yaml pin is met by the reviewed
    # blob above (the working-tree file is not read by S); targets.py's pin is checked as written.
    _, bad = O1B.sha_problems()
    bad = [b for b in bad if not b.startswith("targets.yaml ")] + O1B.freeze_problems(O1B.apply_overlay())
    if bad:
        raise SystemExit(f"refused: overlay 1b pins or frozen overlay: {bad}")
    return dataclasses.replace(SF.SPEC, candidate=cand, base=base, null=base, sc_tag=sc_tag or cand, zero_arms={},
                               match_arms={}, seeds=list(seeds), version=version), SF


def sim_reading(cand="pf2", base="ov1b-base", counted=True, rehearse=False):
    import score as SC
    seeds = P.COUNTED_SEEDS if counted else P.SIM_SEEDS
    if not rehearse:
        pairs = [(_sealed(f"{'counted' if counted else 'sim'}/patterns-v7k-ee-{t}-seed{s_}.json"), SC.C.out_path(t, s_))
                 for t in ((cand, base) if counted else (cand,)) for s_ in seeds]
        pairs += [(_sealed(f"{'counted' if counted else 'sim'}/explore-selfconcept-{cand}-seed{s_}.json"),
                   SC.OUT / f"explore-selfconcept-{cand}-seed{s_}.json") for s_ in seeds]
        for src, dst in pairs:   # code check M4: an existing out/ file must be byte-identical to the sealed one
            if dst.exists() and P._sha(dst) != P._sha(src):
                raise SystemExit(f"refused: {dst.name} in out/ differs from the sealed (manifested) file")
            if not dst.exists():
                shutil.copyfile(src, dst)
        if counted:              # code check m7 (overlay 1b's I1): each counted run's job line carries the exact flag
            bad = __import__("score_overlay1b").exact_flag_problems(
                cand, base, list(seeds), ["out/consolidate/preflight2-counted-rent-jobs.txt"])
            if bad:
                raise SystemExit(f"refused: counted job lines without the exact iAFM flag: {bad}")
    spec, SF = sim_spec(cand, base, seeds, f"preflight2-{'rehearse' if rehearse else 'counted' if counted else 'spent'}",
                        sc_tag="f1occ" if rehearse else None)
    lines, summ = SC.run(spec, standard=False, write=False)
    kept = summ.get("counted", {})
    res = {"seeds": list(seeds), "adopted": bool(summ.get("adopted")), "harmed": summ.get("harmed"),
           "go": summ.get("go"), "counted": {k: bool(v.get("ok")) for k, v in kept.items()}}
    watch = {}
    for t in (cand, "ov1b") if not counted and not rehearse else (cand, base):
        for key in ("V8E4_PF2_value_direct", "P7_level_ratio"):
            try:
                v = np.array([json.loads(SC.C.out_path(t, s_).read_text())["stats"][key] for s_ in seeds], float)
                watch[f"{key}/{t}"] = {"per_seed": v.tolist(), "mean": float(v.mean()), "sd": float(v.std(ddof=1))}
            except Exception as e:  # a missing key is reported, not guessed
                watch[f"{key}/{t}"] = repr(e)
    res["watch_rows"] = watch
    res["target_registry"] = {"commit": _REVIEWED.get("commit"), "sha256": _REVIEWED.get("sha256"),
                              "note": "overlay 1b's reviewed targets.yaml, read from git (Amendment 5)"}
    # code check m8: on counted seeds score.run's `go` (margin) decides nothing, so A1.2's "a GO-advisory returns
    # to triage" has nothing to bite on here; S is the counted label with no vetoing harm. `go` is printed beside it.
    res["S_holds"] = bool(res["adopted"] and not res["harmed"]) if counted else None
    return res, lines


# ---------------------------------------------------------------- integrity (clause I) and the verdict
def _c7(r):
    """C7 validity from an integrity record's fields (code check M2): finite, clipped <= .10, no error, every gap-term
    pass converged."""
    gc = r.get("gap_converged")
    return bool(r.get("all_finite") and r.get("clipped_share", 1) <= FB.CLIP_MAX and not r.get("error")
                and (gc is None or (len(gc) > 0 and all(gc))))


def integrity(form):
    """Clause I, from readable records only (no sealed file is opened)."""
    fails = []
    exp = P.expected(form)
    for name, files in exp.items():               # every E3 fit of the branch (code check M2)
        for rel in files:
            if rel.startswith(("sim/", "counted/")) or rel.endswith("-lr5000.npz"):
                continue
            rec = P.INTEG / (rel[:-4] + ".json")
            if not rec.exists():
                fails.append(f"{rel}: no integrity record")
                continue
            r = json.loads(rec.read_text())
            if not _c7(r):
                fails.append(f"{rel}: not valid under C7")
    for f in range(5):
        r = json.loads((P.INTEG / f"real-ref-f{f}.json").read_text())
        if r.get("equals_pool_dev_eb1.0_bitwise") is not True:            # absent = failure (m4)
            fails.append(f"real ref fold {f} not bitwise eb1.0")
    for w in P.WORLDS:
        for f in P.WORLD_FOLDS:
            r = json.loads((P.INTEG / f"world-{w}-f{f}.json").read_text())
            if not r.get("baselines_finite"):
                fails.append(f"world {w} fold {f} baselines not finite")
            rf = r.get("refit_max_iter_5000") or {}
            for m in ("IRT", "Best-LR"):     # world baselines only; real folds' stored fits exempt by name (M5)
                if not (rf.get(m) or {}).get("converged"):
                    fails.append(f"world {w} fold {f} {m} not converged at max_iter 5000")
    si = json.loads((P.INTEG / "sim-identity.json").read_text())
    for s_ in P.SIM_SEEDS:
        if not isinstance(si.get(str(s_)), dict) or si[str(s_)]["differ"] != 0:
            fails.append(f"sim identity seed {s_}")
    # code check M3: the row cache is flight 1's (MD5) and the stored harness reproduces flight 1's record
    rj = json.loads((FB.SCR / "rows.json").read_text())
    md5 = hashlib.md5((FB.SCR / "rows-main.npz").read_bytes()).hexdigest()
    if md5 != rj["md5"]["main"]:
        fails.append("rows-main.npz MD5 differs from flight 1's rows.json")
    hz = json.loads((FB.OUT / "harness.json").read_text())
    if hz.get("verdict") != "HARNESS PASS" or not hz.get("H3"):
        fails.append("flight 1's harness record is not a pass with H3")
    else:
        df, _ = FB.rows("main")
        y = df.correct.values.astype(float)
        users = df.user_id.values
        for m in ("IRT", "Best-LR"):
            p = np.full(len(df), np.nan)
            for f, tu in enumerate(KT.folds(np.unique(users))):
                p[np.isin(users, tu)] = np.load(FB.JOBS / f"harness-main-{m}-f{f}.npy")
            got = DF.auc(y, p)
            if not np.isfinite(got) or abs(got - hz["variants"]["main"][m]["pooled_auc"]) > 1e-12:
                fails.append(f"stored {m} harness does not reproduce flight 1's pooled AUC")
    return fails


def verdict(form, I, S, R, r3, W):
    na = R["next_answers"]["U"]["string"]
    clauses = {
        "S": S["S_holds"],
        "R1": na.startswith("FLIGHT 1 NEXT ANSWERS: PASS"),
        "R2": R["false_mastery"]["string"] == "FALSE MASTERY WITHIN TOLERANCE",
        "R3": True if form == "none" else bool(r3 and r3["holds"]),            # NOT APPLICABLE counts as holding (m3)
        "R4": (R["retention"]["E3_null_pass"] and (form == "none" or R["retention"]["string"] == "FLIGHT 1 RETENTION: PASS")),
        "W1": all(w["W1_holds"] for w in W.values()),
        "W2": True if form == "none" else all(w["W2"]["holds"] for w in W.values()),
    }
    if I:
        return "BUNDLE PRE-FLIGHT: NOT READ: INTEGRITY: " + "; ".join(I), clauses
    bad = [k for k, v in clauses.items() if not v]
    na_txt = "" if form != "none" else " (gap term not included: R3, W2 NOT APPLICABLE)"
    lic = ("; the re-flight on Algebra I 2006-07 half A may be registered, and may not open half A before its own "
           "loader-and-harness rehearsal on spent bridge06 passes (Amendment 1, M6(b))")
    return ("BUNDLE PRE-FLIGHT: GO" + na_txt + lic if not bad else "BUNDLE PRE-FLIGHT: NO-GO: " + ", ".join(bad) + na_txt), clauses


def main(argv):
    if "--selftest-flight1" in argv:
        res, _ = real_reading(Flight1(), "cur", light=True)
        ref = json.loads((FB.OUT / "flight1.json").read_text())
        # flight 1 judged E3's null floor from the same floor-est files, so the strings must agree exactly
        cmp = {"next_answers_U": (res["next_answers"]["U"]["string"], ref["next_answers"]["U"]["string"]),
               "E3-Best-LR_U": (res["next_answers"]["U"]["E3-Best-LR"], ref["next_answers"]["U"]["E3-Best-LR"]),
               "retention": (res["retention"]["string"], ref["retention"]["string"]),
               "false_mastery": (res["false_mastery"]["string"], ref["false_mastery"]["all_rows"]["string"])}
        ok = all((a == b) if isinstance(a, str) else abs(a - b) < 1e-12 for a, b in cmp.values())
        print(json.dumps({"selftest_flight1": "PASS" if ok else "FAIL", "compare": cmp}, indent=1, default=str))
        return 0 if ok else 1
    if "--rehearse-sim" in argv:
        res, _ = sim_reading(cand="ov1b", base="ov1b-base", counted=False, rehearse=True)
        print(json.dumps({"rehearse_sim (spent, already-read arms; code path only)": {k: res[k] for k in
                          ("adopted", "harmed", "go", "counted")}}, indent=1, default=str))
        print("\n".join(x for x in _ if x.startswith(("Calibration", "**Verdict"))))
        return 0
    ok, why, form = P.read_open()
    if not ok:
        print(f"refused (sealed, PROCESS 38): read-open: {why}")
        return 3
    if OUT_MD.exists():
        print("refused: the reading runs once and its result exists")
        return 2
    try:                         # code check m3: exclusive, before anything sealed is opened
        fh = open(OUT_JSON, "x")
    except FileExistsError:
        print("refused: the reading runs once and its result exists")
        return 2
    I = integrity(form)          # code check M1: integrity first, from readable records only
    if I:
        v = "BUNDLE PRE-FLIGHT: NOT READ: INTEGRITY: " + "; ".join(I)
        res = {"verdict": v, "clauses": {k: None for k in ("S", "R1", "R2", "R3", "R4", "W1", "W2")}, "form": form,
               "gate": why, "integrity_fails": I, "note": "no sealed file was opened (code check M1)"}
        txt = json.dumps(res, indent=1, default=float)
        fh.write(txt)
        fh.close()
        OUT_MD.write_text(f"# Bundle pre-flight result\n\n**{v}**\n\nNo sealed file was opened.\n")
        print(v)
        return 0
    _OPEN["ok"] = True
    arm = "bundle" if form == "step+dose@all" else "ref"
    R, r3 = real_reading(Sealed(), arm, ref_arm="ref" if arm == "bundle" else None)
    W = worlds_reading(form)
    hn = W["H1-null"]["n_learners"]
    R["M7_N1_half_width_at_H_learners"] = n1_width_at(Sealed(), arm, hn)
    S_spent, _ = sim_reading(counted=False)
    S, sim_lines = sim_reading(counted=True)
    v, clauses = verdict(form, I, S, R, r3, W)
    res = {"verdict": v, "clauses": clauses, "form": form, "gate": why, "integrity_fails": I,
           "integrity_checks_not_tests": ["H1-H3 on flight 1's stored harness", "ref = eb1.0 bitwise", "N2"],
           "simulator_counted": S, "simulator_spent_report": S_spent, "real": R, "R3": r3, "worlds": W,
           "known_before_reading": "registration Amendment 1, M2: R1 (ref), R3/R4 in part, S spent rows outside IAFM"}
    fh.write(json.dumps(res, indent=1, default=float))
    fh.close()
    OUT_MD.write_text(f"# Bundle pre-flight result\n\n**{v}**\n\nclauses: {json.dumps(clauses)}\n\n"
                      f"Full record: out/preflight2-RESULT.json. Development reading on spent data: never cite R1-R4 as "
                      f"out-of-sample evidence (Amendment 1, M2).\n")
    print(v)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
