"""Scorer of the re-flight of `next-answers` on KDD Cup Algebra I 2006-07 half A (registration
reviews/<date>-reflight-registration.md, s4-s6; the draft is reviews/2026-11-06-reflight-registration-DRAFT.md).

It opens a sealed file only through `_sealed()`, which refuses unless `reflight.read_open()` holds (registration and
review committed and approved, the pre-flight's GO verbatim from its committed result, M6 and H0 records PASS, the
run's manifest committed write-once and re-hashing, every job's record at the pinned code, and the independent code
check's pins equal to the files). It creates out/reflight-RESULT.json exclusively before anything is read, computes
integrity first (readable records and the cache only), then the harness (H0, H2, H3) before any E3 file is opened,
and writes the result once.

Every statistic comes from flight 1's own functions (flight1_bridge06: rows, sets, kt, DFm, next_answer_verdict,
retention_on, retention_steps, prediction_region, stat, summarise, ctx_for; dry_flight: auc, calib, learner_boot,
false_mastery) and the pre-flight scorer's (score_preflight2: strata_masks, _fill, _c7). Lines copied rather than
called are marked "copied from" with their source. Strings are computed in flight 1's wording and renamed
("FLIGHT 1 " -> "REFLIGHT ") only at the end, so the self-test on flight 1 compares the same code path.

DATA: algebra0607 half A (`kddcup2010-algebra0607`; DataShop terms, research use, no redistribution; HELD OUT) through
the run's row cache and sealed predictions in $REFLIGHT_SCRATCH, read-open only. The self-test reads flight 1's spent
bridge06 cache and stored outputs ($FLIGHT1_SCRATCH, `kddcup2010-bridge06`); the rehearsal reads spent bridge06 half A
($REFLIGHT_SCRATCH/rehearsal-bridge06-A). Per-row values never leave scratch; out/ gets aggregates only.

    python3 score_reflight.py                     # the reading (read-open only; once)
    python3 score_reflight.py --selftest-flight1  # on flight 1's stored bridge06 outputs: must reproduce flight 1's
                                                  # recorded strings (out/flight1.json, out/floor.json v2) exactly
    python3 score_reflight.py --rehearse          # the full path on the spent bridge06 half-A rehearsal run; the
                                                  # reading stays in scratch, unprinted; a redacted record is written
    python3 score_reflight.py --reproduce         # the port: the reading of a reflight.py --reproduce run (below)

PORT (learning-simulator, 28 Nov 2026). The registered scorer as flown, copied into the public simulator. The reading
and every verdict string are unchanged, E0 (the prior-only arm of E3's model) included. Records
go to $REFLIGHT_SCRATCH and $FLIGHT1_OUT, not to a repository folder. `--reproduce` scores a run made with
`reflight.py --reproduce` on the spent half A: read-open then holds as "spent corpus (reproduction)" instead of on the
programme's committed registration, review and code check (reflight.py, PORT). README.md in this folder records the
reproduction.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))     # model/: score_preflight2, preflight2, the loader, E3
sys.path.insert(0, str(HERE))
import reflight as R  # noqa: E402

_OPEN = {"ok": False, "P": None}
FB = DF = KT = SP2 = None
B_FM = 0.05                     # false-mastery tolerance (flight 1 F1/F2)
# Review condition 1 (M1): H2's lower bound, from Gervet et al. (2020, JEDM 12(3)) Table 3 (algebra05) and Table 4
# (bridge06), the KDD Cup corpora, printed "Our AUC" values only (never any output of ours): half the smaller gap.
GERVET_KDD = {"algebra05": {"Best-LR": 0.831, "IRT": 0.768}, "bridge06": {"Best-LR": 0.803, "IRT": 0.749}}
H2_MIN = round(min(v["Best-LR"] - v["IRT"] for v in GERVET_KDD.values()) / 2, 4)      # .054 / 2 = .027
H3_MAX_SHARE = 0.01             # review condition 3 (M3): the {0,1} filter may drop at most 1% of half A's raw rows
C12 = ("a pass on N1 means E3 is within .02 AUC of Best-LR, the range of the published sequence models on bridge06 "
       "(SAKT -.019, DKT -.013); it is never reported as matching Best-LR or the state of the art")
SELFTEST_OUT = R.RECORDS / "reflight-selftest-flight1.json"
REHEARSAL_OUT = R.FULLPATH_FILE


def setup(cache: Path):
    """Point flight 1's module at a row cache, before it is imported (flight1_bridge06 binds its scratch at import)."""
    global FB, DF, KT, SP2
    if FB is not None:
        assert Path(FB.SCR).resolve() == Path(cache).resolve()
        return
    os.environ["FLIGHT1_SCRATCH"] = str(cache)
    import score_preflight2 as _SP2   # imports preflight2 and flight1_bridge06 (with this scratch); opens nothing
    SP2 = _SP2
    FB, DF, KT = _SP2.FB, _SP2.DF, _SP2.KT
    assert Path(FB.SCR).resolve() == Path(cache).resolve()
    import reflight_loader, reflight_split, retention_v2  # noqa: F401  (the lazy imports, loaded now for closure())


def _sealed(name: str) -> Path:
    """The only door to a sealed file."""
    if not _OPEN["ok"]:
        raise SystemExit("refused (sealed, PROCESS 38): read-open does not hold")
    return _OPEN["P"]["sealed"] / name


# ---------------------------------------------------------------- sources
class RunSrc:
    """A re-flight run (the real half A, or the bridge06 rehearsal): its cache, baselines, sealed E3 and floor."""

    def __init__(self, P):
        self.P = P
        self.label = f"re-flight run on {P['corpus']} half A"

    def harness(self, m, f):
        return np.load(self.P["jobs"] / f"harness-main-{m}-f{f}.npy")

    def lr_beside(self, f):
        return np.load(self.P["jobs"] / f"harness-main-Best-LR-iter{R.LR_ITER_BESIDE}-f{f}.npy")

    def lr_beside_meta(self, f):
        return json.loads((self.P["jobs"] / f"harness-main-Best-LR-iter{R.LR_ITER_BESIDE}-f{f}.json").read_text())

    def e3(self, variant, f):
        """None for a fit that raised (C7: recorded, final, no output)."""
        if self.e3_record(variant, f).get("error"):
            return None
        return dict(np.load(_sealed(f"e3-{variant}-f{f}.npz")))

    def e3_record(self, variant, f):
        return json.loads((self.P["integ"] / f"e3-{variant}-f{f}.json").read_text())

    def floor_world(self, name):
        return np.load(self.P["jobs"] / f"floor-world-{name}.npz")

    def floor_est(self, name, f):
        return dict(np.load(_sealed(f"floor-{name}-f{f}.npz")))

    def floor_est_record(self, name, f):
        return json.loads((self.P["integ"] / f"floor-{name}-f{f}.json").read_text())


class Flight1Src:
    """Flight 1's own stored bridge06 outputs (the accepted configuration, no pooling, no gap term): the self-test source."""
    label = "flight 1's stored bridge06 outputs (self-test)"

    def harness(self, m, f):
        return np.load(FB.JOBS / f"harness-main-{m}-f{f}.npy")

    def lr_beside(self, f):
        return None

    def lr_beside_meta(self, f):
        return None

    def e3(self, variant, f):
        return dict(np.load(FB.JOBS / f"est-{variant}-f{f}.npz"))

    def e3_record(self, variant, f):
        return json.loads((FB.JOBS / f"est-{variant}-f{f}.json").read_text())

    def floor_world(self, name):
        return np.load(FB.JOBS / f"floor-world-{name}.npz")

    def floor_est(self, name, f):
        return dict(np.load(FB.JOBS / f"floor-est-{name}-f{f}.npz"))

    def floor_est_record(self, name, f):
        return json.loads((FB.JOBS / f"floor-est-{name}-f{f}.json").read_text())


# ---------------------------------------------------------------- integrity (readable records and the cache only)
def integrity(P) -> list:
    import reflight_split as RS
    fails = []
    lj = json.loads((P["cache"] / "load.json").read_text())
    rj = json.loads((P["cache"] / "rows.json").read_text())
    rec = json.loads((P["integ"] / "load.json").read_text())
    if lj["corpus"] != P["corpus"] or lj["keep"] != "A" or lj["poison"] is not None:
        fails.append("the cache is not a clean half-A load of this corpus")
    if lj["pass2"]["rows_parsed"] != lj["pass1"]["kept_rows"] or lj["pass2"]["learners_parsed"] != lj["pass1"]["kept_learners"]:
        fails.append("the parser saw other rows or learners than pass 1 kept")
    for v in ("main", "no10"):
        md5 = __import__("hashlib").md5((P["cache"] / f"rows-{v}.npz").read_bytes()).hexdigest()
        if not (md5 == rj["md5"][v] == rec["md5"][v]):
            fails.append(f"rows-{v}.npz md5 differs from its load record")
    salt = R_LOADER_SALT(P["corpus"])
    users = (P["cache"] / "users-main.txt").read_text().splitlines()
    if P["corpus"] == "algebra0607" and salt != RS.SALT:
        fails.append("the loader's salt is not reflight_split's")
    if any(_half(salt, u) != "A" for u in users):
        fails.append("a learner of the cache is not in half A")
    if len(users) != rj["main"]["learners"]:
        fails.append("users-main.txt and rows.json disagree on learners")
    kept = (P["cache"] / "kept-ids.txt").read_text().splitlines()       # m4: the kept ids, every one in half A
    if any(_half(salt, u) != "A" for u in kept) or len(kept) != lj["pass1"]["kept_learners"]:
        fails.append("kept-ids.txt is not exactly pass 1's half-A learners")
    if P["corpus"] == "algebra0607" and any(_half(RS.SALT, x) != RS.half(x) for x in RS.GOLDEN):   # m14
        fails.append("the loader's half rule differs from reflight_split's on the golden ids")
    import kt_check as KTm                                               # m4: per-fold cover, not only a total
    z = np.load(P["cache"] / "rows-main.npz")
    uid = z["user_id"]
    per_fold = [int(np.isin(uid, tu).sum()) for tu in KTm.folds(np.unique(uid))]
    for f in R.FOLDS:
        r = json.loads((P["integ"] / f"e3-cur-f{f}.json").read_text())
        if r.get("n_test_rows") != per_fold[f]:
            fails.append(f"e3-cur-f{f}: test rows differ from the fold's rows in the cache")
    for nm in R.NULLS:                                                   # m4: the null-floor records' fields
        for f in R.FOLDS:
            r = json.loads((P["integ"] / f"floor-{nm}-f{f}.json").read_text())
            need = ("error", "gap_converged", "n_test_rows", "code_sha256") + (
                () if r.get("error") else ("all_finite", "clipped_share"))
            if any(k not in r for k in need):
                fails.append(f"floor-{nm}-f{f}: an integrity field is missing")
    n_test = 0
    for f in R.FOLDS:
        for v in R.VARIANTS:
            r = json.loads((P["integ"] / f"e3-{v}-f{f}.json").read_text())
            need = ("error", "gap_converged", "n_test_rows", "code_sha256") + (
                () if r.get("error") else ("all_finite", "clipped_share"))   # a fit that raised has no output fields
            for k in need:
                if k not in r:
                    fails.append(f"e3-{v}-f{f}: integrity field {k} missing")
            if v == "cur":
                n_test += r.get("n_test_rows", 0)
        for m in R.MODELS:
            if not (P["jobs"] / f"harness-main-{m}-f{f}.npy").exists():
                fails.append(f"harness {m} fold {f} missing")
    if n_test != rj["main"]["rows"]:
        fails.append("the E3 folds' test rows do not cover the cache's rows once")
    return fails


def R_LOADER_SALT(corpus):
    import reflight_loader as L
    return L.CORPORA[corpus]["salt"]


def _half(salt, x):
    import reflight_loader as L
    return L.half(salt, x)


# ---------------------------------------------------------------- the reading
def _pool(n, users, groups, get):
    p = np.full(n, np.nan)
    for f, tu in enumerate(groups):
        p[np.isin(users, tu)] = get(f)
    return p


def harness_check(src, mode, df, y, users, groups):
    """H0 (record), H2 (Best-LR - IRT >= H2_MIN, pooled AUC, all rows), H3 (the {0,1} filter drops at most 1% of the raw
    rows). In the self-test,
    flight 1's own harness record stands in for H0, and the stored predictions must reproduce it to 1e-12."""
    preds = {m: _pool(len(df), users, groups, lambda f, m=m: src.harness(m, f)) for m in R.MODELS}
    a = {m: DF.auc(y, preds[m]) for m in R.MODELS}
    rj = json.loads((FB.SCR / "rows.json").read_text())
    out = {"pooled_auc_all_rows": a, "h3_dropped_correct_not01": rj["h3_dropped_correct_not01"]}
    if mode == "flight1":
        hz = json.loads((FB.OUT / "harness.json").read_text())
        out["H0"] = bool(hz.get("verdict") == "HARNESS PASS" and all(
            abs(a[m] - hz["variants"]["main"][m]["pooled_auc"]) <= 1e-12 for m in R.MODELS))
        out["H0_basis"] = "flight 1's harness record, reproduced to 1e-12 (self-test)"
    else:
        h0 = json.loads(R.H0_FILE.read_text()) if R.H0_FILE.exists() else {}
        if mode == "real":
            ok, why = R.h0_ok()
        else:
            ok, why = (h0.get("verdict") == "H0: PASS"), "rehearsal: out/reflight-h0.json verdict " + str(h0.get("verdict"))
        out["H0"], out["H0_basis"] = bool(ok), why
    out["H2"] = bool(a["Best-LR"] - a["IRT"] >= H2_MIN)
    out["H2_rule"] = f"Best-LR - IRT >= {H2_MIN} (half the smaller printed KDD gap, Gervet et al. 2020 Tables 3-4)"
    out["H3"] = bool(rj["h3_dropped_correct_not01"] <= H3_MAX_SHARE * rj["raw_rows"])
    out["H3_rule"] = (f"the correct-in-{{0,1}} filter drops at most {H3_MAX_SHARE:.0%} of the raw rows; the drop is "
                      "reported and the cache is built after it (flight 1's rule with a stated limit)")
    out["best_lr_minus_irt"] = a["Best-LR"] - a["IRT"]
    out["holds"] = bool(out["H0"] and out["H2"] and out["H3"])
    return out, preds


def floor_reading(src, df, S):
    """Flight 1's floor, version 2, on this corpus's own schedule (C2, C4): copied from flight1_bridge06.floor, which
    writes flight 1's committed floor.json and so cannot be called. Best-LR's N, S, K on the six planted worlds, and
    E3's null rule (every null CI covers 0, |mean of the three T| <= .01) for the E3 that flies."""
    res = {}
    for mname, mask in (("all", None), ("U (report only)", S["U"])):
        ctx = FB.ctx_for(df, mask)
        w = {}
        for name in R.FLOOR_WORLDS:
            z = src.floor_world(name)
            D, meta = FB.stat(2, ctx, z["y"] - z["pred"])
            r = FB.summarise(D, meta)
            Dt, _ = FB.stat(2, ctx, z["p_true"] - z["p_noforget"])
            r.update(truth=float(Dt.mean()), phi=float(z["phi"]))
            if name in R.NULLS:
                recs = [src.floor_est_record(name, f) for f in R.FOLDS]
                if all(SP2._c7(x) for x in recs):
                    p = np.full(len(df), np.nan)
                    for f in R.FOLDS:
                        e = src.floor_est(name, f)
                        p[e["rows"]] = e["E3"]
                    De, me = FB.stat(2, ctx, z["y"] - p)
                    r["E3"] = FB.summarise(De, me)
                else:
                    r["E3"] = None
                    r["E3_invalid_folds"] = [f for f, x in zip(R.FOLDS, recs) if not SP2._c7(x)]
            w[name] = r
        nm = float(np.mean([w[n]["T"] for n in R.NULLS]))
        N = all(w[n]["ci"][0] <= 0 <= w[n]["ci"][1] for n in R.NULLS) and abs(nm) <= 0.005
        S_ = w["phi0.3"]["ci"][1] < 0
        K = (w["phi0.15"]["ci"][1] < 0 and w["phi0.6"]["ci"][1] < 0
             and w["phi0.6"]["T"] < w["phi0.3"]["T"] < w["phi0.15"]["T"])
        e3 = [w[n].get("E3") for n in R.NULLS]
        e3_ok = False
        if all(e3):
            e3_ok = (all(e["ci"][0] <= 0 <= e["ci"][1] for e in e3)
                     and abs(float(np.mean([e["T"] for e in e3]))) <= 0.01)
        res[mname] = {"worlds": w, "null_mean": nm, "N": bool(N), "S": bool(S_), "K": bool(K),
                      "pass": bool(N and S_ and K), "E3_null_pass": bool(e3_ok)}
    return res


def reflight_retention_region(rt, rstr):
    """The re-flight's retention prediction regions (registration s5), judged on U."""
    if rstr is None or rstr.startswith(("RETENTION NOT", "RETENTION UNINFORMATIVE")):
        return "untested: retention not read or uninformative"
    e3, d = rt["U"]["E3"], rt["U"]["E3-Best-LR"]
    if rstr == "FLIGHT 1 RETENTION: PASS":
        return "(a) confirmed: E3 predicts retention at short gaps and separates from Best-LR"
    if e3["reading"] == "MISSES SHORT-GAP FORGETTING":
        return "(b) against: E3 still misses short-gap forgetting"
    if e3["reading"] == "OVER-PREDICTS FORGETTING":
        return "(d) against: E3 over-predicts forgetting"
    if d["ci"][0] <= 0:
        return "(c) against: E3's CI covers 0 but does not separate from Best-LR"
    return "(e) against: E3's CI covers 0 and separates on U, but the rule fails on its band or on all rows"


def compose_flight(na_string, fm_string, rstr, valid):
    """Copied from flight1_bridge06.analyse (C9), in flight 1's wording."""
    nas = na_string
    marks = [nas.index(m) for m in (" (U-STRICT", " (BEST-LR MAX_ITER") if m in nas]   # C8 and review condition 6
    suffix = nas[min(marks):] if marks else ""
    if not valid:
        return "FLIGHT 1: FAILED: NOT A VALID E3 RUN"
    if nas.startswith("FLIGHT 1 NEXT ANSWERS: PASS") and fm_string == "FALSE MASTERY WITHIN TOLERANCE":
        if rstr == "FLIGHT 1 RETENTION: PASS":
            return "FLIGHT 1: PASSED" + suffix
        state = "FAIL" if "FAIL" in rstr else "NOT READ" if "NOT READ" in rstr else "UNINFORMATIVE"
        return f"FLIGHT 1: NEXT ANSWERS PASSED; RETENTION {state}" + suffix
    cl = []
    if not nas.startswith("FLIGHT 1 NEXT ANSWERS: PASS"):
        cl.append(nas.replace("FLIGHT 1 ", ""))
    if fm_string != "FALSE MASTERY WITHIN TOLERANCE":
        cl.append(fm_string)
    if rstr != "FLIGHT 1 RETENTION: PASS":
        cl.append(rstr.replace("FLIGHT 1 ", ""))
    return "FLIGHT 1: FAILED: " + "; ".join(cl)


def rename(s):
    return s.replace("FLIGHT 1 ", "REFLIGHT ").replace("FLIGHT 1:", "REFLIGHT:") if isinstance(s, str) else s


def reading(src, mode, light=False):
    """mode: 'real' | 'rehearsal' | 'flight1'. Returns the result dict (strings in flight 1's wording)."""
    t0 = time.time()
    df, Q = FB.rows("main")
    y = df.correct.values.astype(float)
    users = df.user_id.values
    n = len(df)
    groups = KT.folds(np.unique(users))
    S, hint_first, ambiguous = FB.sets(df)
    res = {"source": src.label, "mode": mode, "n_rows": n, "n_learners": int(len(np.unique(users)))}
    rj = json.loads((FB.SCR / "rows.json").read_text())
    res["kc_model_report"] = {"kcs": rj["main"]["kcs"], "kc_combinations": rj["main"]["kc_combinations"],
                              "items": rj["main"]["items"],
                              "mean_kcs_per_item": float(np.asarray(Q.sum(1)).mean()),
                              "share_rows_multi_kc": float((np.asarray(Q.sum(1)).ravel()[df.item_id.values] > 1).mean()),
                              "raw_rows": rj["raw_rows"], "rows_after_filters": n}
    # ---- harness first: nothing else is read unless it holds
    hz, preds = harness_check(src, mode, df, y, users, groups)
    res["harness"] = hz
    if not hz["holds"]:
        res["flight"] = "FLIGHT 1 NOT READ: HARNESS"
        res["seconds"] = round(time.time() - t0)
        return res
    # ---- E3 (sealed for a run) : flight 1's analyse body, as score_preflight2.real_reading follows it
    cur = [z for z in (src.e3("cur", f) for f in R.FOLDS) if z is not None]
    got = SP2._fill(n, cur, ("E3", "E0", "E1", "E2", "E3_mast", "E3_mast_h", "E1_known_pre"))
    for k in ("E3", "E0", "E1", "E2"):
        if k in got:
            preds[k] = got[k]
    extra = {k: got[k] for k in ("E3_mast", "E1_known_pre") if k in got}
    for v in ("none", "fast"):
        z = SP2._fill(n, [x for x in (src.e3(v, f) for f in R.FOLDS) if x is not None], ("E3",))
        if "E3" in z:
            preds[f"E3@{v}"] = z["E3"]
    recs = {f"{v}-f{f}": src.e3_record(v, f) for v in R.VARIANTS for f in R.FOLDS}
    valid = "E3" in preds and all(SP2._c7(recs[f"cur-f{f}"]) for f in R.FOLDS)
    res["valid_e3_run"] = bool(valid)
    res["e3_integrity"] = {k: {x: r.get(x) for x in ("clipped_share", "all_finite", "error", "gap_converged", "valid")}
                           for k, r in recs.items()}
    res["help_counts"] = {"hint_first": int(hint_first.sum()), "ambiguous": int(ambiguous.sum()),
                          "cfa0": int((y == 0).sum()),
                          "ambiguous_share_of_cfa0": float(ambiguous.sum() / max((y == 0).sum(), 1))}
    res["models"] = {}
    for sname, s in S.items():
        res["models"][sname] = {m: {"auc": DF.auc(y[s], p[s]), **{k: v for k, v in DF.calib(y[s], p[s]).items()
                                                                   if k != "reliability"},
                                    "fold_auc": [DF.auc(y[s & np.isin(users, tu)], p[s & np.isin(users, tu)])
                                                 for tu in groups]}
                                for m, p in preds.items()}
    # next answers (N1-N3; copied from flight1_bridge06.analyse)
    if not valid:
        na = {"U": {"string": "FLIGHT 1 NEXT ANSWERS: FAIL: NOT A VALID E3 RUN"}}
    else:
        cal_all = res["models"]["all"]["E3"]
        na = {k: FB.next_answer_verdict(DF, y, preds, users, S[k], cal_all) for k in ("U", "U-strict", "all")}
        if na["U-strict"]["string"] != na["U"]["string"]:
            na["U"]["string"] += " (U-STRICT: " + na["U-strict"]["string"].replace("FLIGHT 1 NEXT ANSWERS: ", "") + ")"
    na["N3_on_U_reported"] = {k: res["models"][k]["E3"].get(x) for k in ("U", "U-strict") for x in ("ece", "cal_slope")
                              if "E3" in res["models"][k]}
    # A1.5: N1 against Best-LR at max_iter 5000, printed beside (not judged)
    if src.lr_beside(0) is not None and "E3" in preds:
        b5 = _pool(n, users, groups, src.lr_beside)
        s = S["U"]
        ys, es, bs, us = y[s], preds["E3"][s], b5[s], users[s]
        na["N1_beside_best_lr_iter5000"] = {
            "E3-Best-LR": DF.auc(ys, es) - DF.auc(ys, bs),
            "ci": DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3),
            "best_lr_iter5000_pooled_auc_all": DF.auc(y, b5),
            "converged": [src.lr_beside_meta(f)["converged"] for f in R.FOLDS], "judged": False}
        if valid:   # review condition 6 (M5): a different N1 against the 5000-iteration fit is disclosed in the string
            n1_5000 = na["N1_beside_best_lr_iter5000"]["ci"][0] >= -0.02
            na["N1_beside_best_lr_iter5000"]["N1"] = bool(n1_5000)
            if n1_5000 != na["U"]["N1"]:
                na["U"]["string"] += f" (BEST-LR MAX_ITER 5000: N1 {'PASS' if n1_5000 else 'FAIL'})"
    na["N1_wording"] = C12
    res["next_answers"] = na
    # forgetting-curve sensitivity (copied from flight1_bridge06.analyse)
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
    # retention: the floor on this corpus's schedule, then C1-C3 (copied from flight1_bridge06.analyse)
    fl = floor_reading(src, df, S)
    res["floor"] = fl
    ret_preds = {m: preds[m] for m in ("E3", "Best-LR", "IRT", "E2", "E3@none", "E3@fast") if m in preds}
    rt = {"U": FB.retention_on(df, y, ret_preds, S["U"], 2), "all": FB.retention_on(df, y, ret_preds, None, 2)}
    if not fl["all"]["pass"]:
        rstr = "RETENTION NOT READ: FLOOR"
    elif not fl["all"]["E3_null_pass"]:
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
    rt["prediction_region_U_flight1"] = (FB.prediction_region(rt["U"]) if rstr and "NOT" not in rstr.split(":")[0]
                                         else "untested: retention not read")
    rt["prediction_region_U_reflight"] = reflight_retention_region(rt, rstr)
    ctx = FB.ctx_for(df)
    shares = {}
    for nm_, sel in (("gap", ctx.gap_rows), ("same", ctx.same_rows)):
        for k in range(4):
            s = sel & (ctx.kind == k)
            shares[f"{nm_}-{k >> 1}x{k & 1}"] = {"n": int(s.sum()),
                                                 "hint_first": float(hint_first[s].mean()) if s.any() else None,
                                                 "ambiguous": float(ambiguous[s].mean()) if s.any() else None}
    rt["help_shares_by_stratum"] = shares
    res["retention"] = rt
    # false mastery: the knowledge-state claim gates (C3); the offset-predictive claim is reported beside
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
    res["flight"] = compose_flight(na["U"]["string"], fm["string"], rstr, valid)
    if light:
        res["seconds"] = round(time.time() - t0)
        return res
    # PROCESS 40 strata (report only): score_preflight2's strata, E3 against Best-LR and IRT
    strata = SP2.strata_masks(df, Q, groups, S)
    rows, dropped = {}, {}
    for nm, m in strata.items():
        s = m & S["U"]
        if s.sum() < 50 or len(np.unique(y[s])) < 2 or "E3" not in preds:
            dropped[nm] = int(s.sum())
            continue
        r = {"n_U": int(s.sum())}
        for lab in ("E3", "Best-LR", "IRT"):
            c = DF.calib(y[s], preds[lab][s])
            r[lab] = {"auc": DF.auc(y[s], preds[lab][s]), "cal_slope": c["cal_slope"], "ece": c["ece"],
                      "mean_pred": c["mean_pred"], "mean_obs": c["mean_obs"]}
        ys, es, bs, us = y[s], preds["E3"][s], preds["Best-LR"][s], users[s]
        r["E3-Best-LR"] = DF.auc(ys, es) - DF.auc(ys, bs)
        r["E3-Best-LR_ci"] = DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3)
        rows[nm] = r
    res["strata_U"] = rows
    res["strata_U_not_reported_fewer_than_50_rows_or_one_class"] = dropped
    sp = rows.get("<30 rows")                # s5.1 as amended (A1.7 m3): report-only mechanism flag
    res["mechanism_flag_s5_1"] = (None if sp is None else {
        "E3-Best-LR_on_<30_training_rows_U": sp["E3-Best-LR"], "at_or_below_-.05": bool(sp["E3-Best-LR"] <= -0.05),
        "reading": ("against the pooling mechanism (report only)" if sp["E3-Best-LR"] <= -0.05
                    else "consistent with the pooling mechanism (report only)")})
    res["share_test_rows_own_item_parameters"] = float(strata[">=30 rows"].mean())
    # flight 1's slices (report only; copied from flight1_bridge06.analyse)
    opp = df.opp.values
    sl = {f"opp {lo + 1}-{hi if hi < 10 ** 8 else 'inf'}": (opp >= lo) & (opp < hi) for lo, hi in DF.OPP_BINS}
    sl.update({"first step of a problem view": df.first_step.values, "later step": ~df.first_step.values,
               "problem view 1": df.view1.values, "problem view 2+": ~df.view1.values})
    res["slices_U"] = {k: {"n": int((s & S["U"]).sum()), **{m: DF.auc(y[s & S["U"]], p[s & S["U"]])
                                                            for m, p in preds.items()}} for k, s in sl.items()}
    res["seconds"] = round(time.time() - t0)
    return res


def strings(res):
    """The verdict strings, renamed to the re-flight's wording."""
    if "next_answers" not in res:
        return {"flight": rename(res["flight"])}       # NOT READ: INTEGRITY, HARNESS or SCORER ERROR
    return {"next_answers": rename(res["next_answers"]["U"]["string"]), "retention": rename(res["retention"]["string"]),
            "false_mastery": res["false_mastery"]["string"], "flight": rename(res["flight"]),
            "retention_region": res["retention"]["prediction_region_U_reflight"]}


# the registered string grammar (registration s6), used by the rehearsal to check form without reading content
_NUM = r"[+-]\d\.\d{3}"
GRAMMAR = {
    "next_answers": (r"^REFLIGHT NEXT ANSWERS: (PASS|FAIL: (NOT A VALID E3 RUN|N[123](, N[123])*))( \(U-STRICT: .+\))?"
                     r"( \(BEST-LR MAX_ITER 5000: N1 (PASS|FAIL)\))?$"),
    "retention": (r"^(REFLIGHT RETENTION: PASS|REFLIGHT RETENTION: FAIL: (MISSES SHORT-GAP FORGETTING|OVER-PREDICTS "
                  rf"FORGETTING|NO SHORT-GAP CONTRAST DETECTED), T {_NUM} \[{_NUM}, {_NUM}\], E3 - Best-LR {_NUM} "
                  rf"\[{_NUM}, {_NUM}\] \((U|ALL ROWS)\)|RETENTION UNINFORMATIVE: (NO CONTRAST IN CORPUS|BAND DOES NOT "
                  r"SEPARATE) \((U|ALL ROWS)\)|RETENTION NOT READ: FLOOR( \(E3\))?|RETENTION NOT JUDGED: NOT A VALID E3 RUN)$"),
    "false_mastery": r"^FALSE MASTERY (WITHIN TOLERANCE|OUT OF TOLERANCE OR TOO FEW|NOT JUDGED: NOT A VALID E3 RUN)$",
    "flight": (r"^(REFLIGHT: PASSED( \(.+\))?|REFLIGHT: NEXT ANSWERS PASSED; RETENTION (FAIL|NOT READ|"
               r"UNINFORMATIVE)( \(.+\))?|REFLIGHT: FAILED: .+|REFLIGHT NOT READ: (HARNESS|SCORER ERROR|INTEGRITY: .+))$"),
    "retention_region": r"^(\([a-e]\) (confirmed|against): .+|untested: .+)$",
}


def write_md(fp, res):
    st = strings(res)
    fp.write_text("# Re-flight result (Algebra I 2006-07 half A)\n\n" + f"**{st['flight']}**\n\n"
                  + "".join(f"- {k}: `{v}`\n" for k, v in st.items() if k != "flight")
                  + (f"\nN1 wording (flight 1's C12): {C12}.\n" if "next_answers" in res else "")
                  + "\nFull record: reflight-RESULT.json. The programme's held-out table records half A as spent by the "
                  "re-flight; half B stays untouched.\n")


# ---------------------------------------------------------------- entry points
def selftest_flight1():
    setup(R.F1_ORIG)
    res = reading(Flight1Src(), "flight1", light=True)
    ref = json.loads((FB.OUT / "flight1.json").read_text())
    flo = json.loads((FB.OUT / "floor.json").read_text())["versions"]["2"]
    cmp = {"flight": (res["flight"], ref["flight"]),
           "next_answers_U": (res["next_answers"]["U"]["string"], ref["next_answers"]["U"]["string"]),
           "E3-Best-LR_U": (res["next_answers"]["U"]["E3-Best-LR"], ref["next_answers"]["U"]["E3-Best-LR"]),
           "E3-Best-LR_U_ci": (res["next_answers"]["U"]["E3-Best-LR_ci"], ref["next_answers"]["U"]["E3-Best-LR_ci"]),
           "retention": (res["retention"]["string"], ref["retention"]["string"]),
           "prediction_region_U": (res["retention"]["prediction_region_U_flight1"], ref["retention"]["prediction_region_U"]),
           "false_mastery": (res["false_mastery"]["string"], ref["false_mastery"]["all_rows"]["string"]),
           "forgetting_sensitivity": (res["forgetting_sensitivity"]["reading"], ref["forgetting_sensitivity"]["reading"]),
           "valid": (res["valid_e3_run"], ref["valid_e3_run"])}
    for mname in ("all", "U (report only)"):
        cmp[f"floor_v2_{mname}_pass"] = (res["floor"][mname]["pass"], flo[mname]["pass"])
        cmp[f"floor_v2_{mname}_E3_null_pass"] = (res["floor"][mname]["E3_null_pass"], bool(flo[mname]["E3_null_pass"]))
        for w in R.FLOOR_WORLDS:
            cmp[f"floor_v2_{mname}_{w}_T"] = (res["floor"][mname]["worlds"][w]["T"], flo[mname]["worlds"][w]["T"])
            if w in R.NULLS:
                cmp[f"floor_v2_{mname}_{w}_E3_T"] = (res["floor"][mname]["worlds"][w]["E3"]["T"],
                                                     flo[mname]["worlds"][w]["E3"]["T"])

    def same(a, b):
        if isinstance(a, (list, tuple)):
            return len(a) == len(b) and all(same(x, z) for x, z in zip(a, b))
        if isinstance(a, float) or isinstance(b, float):
            return abs(float(a) - float(b)) < 1e-12
        return a == b
    ok = all(same(a, b) for a, b in cmp.values())
    rec = {"rule": "score_reflight.py --selftest-flight1: the re-flight scorer's path on flight 1's stored bridge06 "
                   "outputs (spent, published) must reproduce flight 1's recorded strings and floor v2 exactly",
           "selftest_flight1": "PASS" if ok else "FAIL",
           "mismatches": [k for k, (a, b) in cmp.items() if not same(a, b)],
           "strings": {k: v[0] for k, v in cmp.items() if isinstance(v[0], str)},
           "renamed_for_the_reflight": {k: rename(v[0]) for k, v in cmp.items() if isinstance(v[0], str)},
           "harness": res["harness"], "seconds": res["seconds"],
           "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "code_sha256": R.code_hashes()}
    SELFTEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    SELFTEST_OUT.write_text(json.dumps(rec, indent=1, default=float) + "\n")
    print(json.dumps({k: rec[k] for k in ("selftest_flight1", "mismatches", "strings", "seconds")}, indent=1))
    return 0 if ok else 1


def score(corpus):
    P = R.paths(corpus)
    real = corpus == "algebra0607"
    ok, why = R.read_open(corpus)
    if not ok:
        print(f"refused (sealed, PROCESS 38): read-open: {why}")
        return 3
    if P["result_md"].exists():
        print("refused: the reading runs once and its result exists")
        return 2
    setup(P["cache"])                      # imports only; nothing is read
    if R.closure():
        raise SystemExit(f"refused: the scorer would run repo code outside PINNED: {R.closure()}")
    P["result_json"].parent.mkdir(parents=True, exist_ok=True)
    try:                                   # exclusive, before anything sealed is opened
        fh = open(P["result_json"], "x")
    except FileExistsError:
        print("refused: the reading runs once and its result exists")
        return 2
    try:                                   # code check M2: an exception never leaves an empty, spent result
        I = integrity(P)
        if I:
            res = {"flight": "FLIGHT 1 NOT READ: INTEGRITY: " + "; ".join(I), "integrity_fails": I, "gate": why,
                   "note": "no sealed file and no outcome was read"}
        else:
            _OPEN.update(ok=True, P=P)
            res = reading(RunSrc(P), "real" if real else "rehearsal")
            res["gate"] = why
        res["unpinned_modules"] = R.closure()
        res["strings"] = strings(res)
    except BaseException as e:
        res = {"flight": "REFLIGHT NOT READ: SCORER ERROR", "error": repr(e)[:300], "opened_sealed": _OPEN["ok"],
               "strings": {"flight": "REFLIGHT NOT READ: SCORER ERROR"}}
        fh.write(json.dumps(res, indent=1, default=str))
        fh.close()
        write_md(P["result_md"], res)
        raise
    fh.write(json.dumps(res, indent=1, default=float))
    fh.close()
    write_md(P["result_md"], res)
    if real:
        print(res["strings"]["flight"])
    return res


def rehearse():
    """The full path on the spent bridge06 half-A rehearsal run. The reading (the bundle on spent bridge06 half A, a
    development number) is written to scratch and NOT printed: this worker states the re-flight's priors and they must
    not be informed by it. Only its form, the gates' behaviour, integrity and timing are recorded."""
    t0 = time.time()
    res = score("bridge06")
    if isinstance(res, int):
        return res
    P = R.paths("bridge06")
    st = res["strings"]
    form = {k: bool(re.match(GRAMMAR[k], v)) for k, v in st.items()}
    # the M6 rehearsal's half-A cache (same loader, same salt): the run path must reproduce it and its baselines
    m6a = Path(os.environ.get("REHEARSAL_SCRATCH", "/tmp/reflight-rehearsal")) / "A"
    same_cache = same_harness = None
    if (m6a / "rows-main.npz").exists():
        import hashlib
        same_cache = all(hashlib.md5((m6a / f"rows-{v}.npz").read_bytes()).hexdigest() ==
                         hashlib.md5((P["cache"] / f"rows-{v}.npz").read_bytes()).hexdigest() for v in ("main", "no10"))
        same_harness = all(np.array_equal(np.load(m6a / "jobs" / f"harness-main-{m}-f{f}.npy"),
                                          np.load(P["jobs"] / f"harness-main-{m}-f{f}.npy"))
                           for m in R.MODELS for f in R.FOLDS)
    att = [json.loads(l) for l in (P["integ"] / "attempts.ndjson").read_text().splitlines()]
    secs = {a["job"]: a.get("seconds") for a in att if a["status"] == "done"}
    rec = {"rule": "score_reflight.py --rehearse: reflight.py --corpus bridge06 --run, then this scorer, on SPENT "
                   "bridge06 half A through reflight_loader.py's half-drop path (rehearsal salt). Never Algebra I.",
           "reading_written_to": "$REFLIGHT_SCRATCH/rehearsal-bridge06-A/RESULT.json (scratch; not read by this "
                                 "worker, who states the re-flight's priors)",
           "gate": res.get("gate"), "integrity_fails": res.get("integrity_fails", []),
           "harness_reached": "harness" in res, "e3_reached": "next_answers" in res,
           "strings_well_formed": form, "all_strings_well_formed": all(form.values()),
           "cache_equals_m6_half_A_bytes": same_cache, "harness_predictions_equal_m6_bitwise": same_harness,
           "valid_e3_run": res.get("valid_e3_run"),
           "e3_integrity_max_clipped_share": max((v["clipped_share"] or 0) for v in res.get("e3_integrity", {}).values())
           if res.get("e3_integrity") else None,
           "job_seconds": secs, "job_core_seconds_total": int(sum(v or 0 for v in secs.values())),
           "scorer_seconds": round(time.time() - t0), "n_rows": res.get("n_rows"), "n_learners": res.get("n_learners"),
           "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "code_sha256": R.code_hashes()}
    ok = bool(rec["all_strings_well_formed"] and not rec["integrity_fails"] and rec["harness_reached"]
              and rec["e3_reached"] and rec["valid_e3_run"] and same_cache and same_harness
              and res.get("unpinned_modules") == [] and str(rec["gate"]).startswith("spent corpus"))
    rec["verdict"] = "FULL-PATH REHEARSAL: PASS" if ok else "FULL-PATH REHEARSAL: FAIL"
    REHEARSAL_OUT.parent.mkdir(parents=True, exist_ok=True)
    REHEARSAL_OUT.write_text(json.dumps(rec, indent=1, default=float) + "\n")
    print(json.dumps({k: rec[k] for k in ("verdict", "gate", "integrity_fails", "harness_reached", "e3_reached",
                                          "strings_well_formed", "cache_equals_m6_half_A_bytes",
                                          "harness_predictions_equal_m6_bitwise", "valid_e3_run",
                                          "job_core_seconds_total", "scorer_seconds")}, indent=1, default=str))
    return 0 if ok else 1


def main(argv):
    if "--selftest-flight1" in argv:
        return selftest_flight1()
    if "--rehearse" in argv:
        return rehearse()
    if "--reproduce" in argv and not R.REPRODUCE:        # the port's spent-corpus mode, for this process
        os.environ["REFLIGHT_REPRODUCE"] = "1"
        os.execv(sys.executable, [sys.executable] + argv)
    r = score("algebra0607")
    return r if isinstance(r, int) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
