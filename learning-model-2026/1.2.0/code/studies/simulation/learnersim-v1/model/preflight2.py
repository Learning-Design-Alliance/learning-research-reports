"""The next flight's bundle pre-flight (rig 3b, spent data): runner, gates and seal.
Registration: reviews/2026-11-06-bundle-preflight-registration.md (reviewed APPROVED WITH CONDITIONS; Amendment 1).
Scorer: score_preflight2.py (reads sealed outputs only through `read_open()` here).

DEVELOPMENT RUNS ON SPENT DATA, computed early and read late (PROCESS 38). Two gates (Amendment 1, M9):
  RUN-OPEN   the review reads APPROVED; the registration's conditions line lists conditions 1-9 each with an existing
             commit; and the authoritative `Gap floor:` line matches the gap term's floor verdict file
             (a separate study) AT the commit it names, which descends from the
             floor's registration. There is no other way to open it: no floor verdict, no bundle run, and the
             no-term branch opens only on a recorded floor FAIL. Run-open lets the bundle-arm jobs run (sealed), once.
  READ-OPEN  run-open, plus every expected output of the branch present and listed in committed, never-overwritten
             manifests whose hashes still match, plus a code check file pinning the sha256 of every file the scorer
             runs (PINNED). Only read-open lets `score_preflight2.py` open a sealed file.
Integrity records that read no outcome (bitwise identity, finiteness, clipping, convergence, provenance, counts) are
written to out/preflight2-integrity/ and are readable at any time (registration s3.1).

DATA (CLAUDE.md "Data never enters this repo"):
  bridge06  KDD Cup 2010 Bridge to Algebra 2006-07 (`kddcup2010-bridge06`, DataShop ds4524; research use, no
            redistribution), SPENT by flight 1. Read only through flight 1's row cache ($FLIGHT1_SCRATCH/
            rows-main.npz) and its stored harness predictions; never the raw file here.
  worlds    semi-synthetic outcomes (shared/semisynth.py gen_irt) on bridge06's structure, and on a learner subsample
            of it (one third of learners). SYNTHETIC: screen and rehearse only (PLAYBOOK 5e).
  floor     flight 1's planted null floor worlds (flight1_bridge06.planted_world), synthetic outcomes on bridge06.
  NEVER opened here: KDD Cup Algebra I 2005-06, Algebra I 2006-07, Algebra 2008-09, Bridge to Algebra 2008-09
  (PROCESS 39; semisynth refuses them by name as well).
Per-row predictions and worlds go to $PF2_SCRATCH (a working copy); only aggregates and seal records go to out/.

    python3 preflight2.py --gen-worlds                       # the four rehearsal worlds (drawn 6 Nov, done)
    python3 preflight2.py --real 0 --arm ref [--variant none] # bridge06 fold, an arm, a forgetting variant (sealed)
    python3 preflight2.py --world B1-null --fold 0 [--arm bundle|ctrl]   # one world fold (sealed)
    python3 preflight2.py --floor-null null-a --fold 0 --arm ref         # flight 1's null floor world (sealed)
    python3 preflight2.py --refit-lr B1-null --fold 0        # s3.3: world baselines at max_iter 5000 (sealed)
    python3 preflight2.py --sim-jobs | --counted-jobs        # simulator job lists (spent 0-4; counted 77-81)
    python3 preflight2.py --manifest <name>                  # a NEW seal manifest (refuses to overwrite)
    python3 preflight2.py --gates                            # run-open and read-open, with their reasons
One core per process (OMP/BLAS threads 1). Every job runs once (Amendment 1, M9): a job whose output exists refuses;
an attempt that crashed with no output may be re-run after a fix, and every attempt is logged in
out/preflight2-integrity/attempts.ndjson.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import layout  # noqa: E402  (model/layout.py: where things sit in this repository)

HERE = Path(__file__).resolve().parent
ROOT = layout.repo(HERE)
GATE = "preflight2"
REG = HERE / "reviews" / "2026-11-06-bundle-preflight-registration.md"
REVIEW = HERE / "reviews" / "2026-11-06-bundle-preflight-registration-review.md"
SEAL_REPO = HERE / "out" / "sealed" / GATE                 # simulator outputs + manifest (sealed: --score only)
INTEG = HERE / "out" / "preflight2-integrity"              # outcome-free integrity records (readable now)
PSCR = Path(os.environ.get("PF2_SCRATCH", "/tmp/preflight2"))
SEAL_SCR = PSCR / "sealed"                                 # per-row predictions and fitted meta (sealed)
WSCR = PSCR / "worlds"                                     # synthetic outcomes (scratch; never committed)
F1SCR = Path(os.environ.get("FLIGHT1_SCRATCH", "/tmp/flight1-bridge06"))
POOL_STORED = Path(os.environ.get("POOL_SCRATCH", "/tmp/sparse-item-pooling"))

GAP_DIR = ROOT / "studies" / "models" / "e3-gap-term"
FLOOR_FILE = layout.outside('e3-gap-term/out/verdict-floor2.json')   # the gap floor's registered verdict (Addendum 4)
FLOOR_REG_COMMIT = layout.history('an earlier commit')                                        # Addendum 4's registration commit
FLOOR_CORPORA = ("assist17", "bridge06")
CONDITIONS = tuple(range(1, 10))                                     # the review's conditions 1-9
# The first code check (2026-11-06-preflight2-code-check.md) read NOT CHECKED (B1); its fixes are Amendment 4. Read-open
# reads only the RE-CHECK file below, which must carry exactly one Verdict line, `Verdict: CODE CHECKED`, and be committed.
CODE_CHECK = HERE / "reviews" / "2026-11-06-preflight2-code-recheck.md"
PINNED = ((layout.MODEL_REL + '/preflight2.py'), (layout.MODEL_REL + '/score_preflight2.py'),
          (layout.MODEL_REL + '/estimator.py'), layout.outside('graph-state/gstate.py'),
          (layout.MODEL_REL + '/score.py'), (layout.MODEL_REL + '/score_flight1.py'),
          (layout.MODEL_REL + '/score_overlay1b.py'),
          layout.outside('flight1-bridge06/flight1_bridge06.py'),
          layout.outside('dry-flight-assist17/dry_flight.py'),
          layout.outside('dry-flight-assist17/retention_v2.py'),
          layout.outside('e3-gap-term/gap_dev.py'),
          # code check M5: the fold assignment and the counted simulator rule's chain
          layout.outside('kt-pipeline-check/kt_check.py'),
          (layout.MODEL_REL + '/targets.py'),
          (layout.MODEL_REL + '/consolidate.py'), (layout.MODEL_REL + '/staged_check.py'),
          (layout.MODEL_REL + '/target_registry.py'), (layout.MODEL_REL + '/target_grades.py'),
          (layout.MODEL_REL + '/patterns.py'))
# Amendment 5: S reads overlay 1b's REVIEWED targets.yaml from git (the blob at this commit, whose sha256 must equal
# overlay 1b's PINNED_SHA), never the working tree, which other agents edit (take effect from the next
# registration).
REVIEWED_TARGETS_COMMIT = layout.history('an earlier commit')
REVIEWED_TARGETS_PATH = (layout.MODEL_REL + '/targets.yaml')
# code check M5: data files the scorer reads, required committed unchanged at read-open (as the manifests are)
PINNED_DATA = ((layout.MODEL_REL + '/out/flight1-gated-rows.json'),
               layout.outside('flight1-bridge06/out/floor.json'),
               layout.outside('flight1-bridge06/out/harness.json'),
               layout.outside('flight1-bridge06/out/flight1.json'),
               (layout.MODEL_REL + '/out/preflight2-integrity'))
# code check m5: each manifest pinned to the commit that wrote it
MANIFEST_COMMITS = {"MANIFEST.json": layout.history('an earlier commit'), "MANIFEST-ref2.json": layout.history('an earlier commit'),
                    "MANIFEST-counted.json": layout.history('an earlier commit'), "MANIFEST-bundle.json": layout.history('an earlier commit')}

# The bundle (registration s1). The gap term is step+dose@all, included only if its floor passes (s1.4): None
# runs the bundle minus the gap term ("ref"); the "bundle" and "ctrl" arms run only after run-open with Gap floor PASS.
ITEM_POOL = ("eb", 1.0)                                    # item_unc retired
GAP_FORMS = (None, "step+dose", "step+dose@all")
CAL_KW = dict(decay_read=True, engine="own", first_encounter=3, ref_cr_only=True)   # accept-, as flight 1
E3_A12 = dict(d_freq_n=30, gap_dose_free=True, gap_refit_ftol=1e-10)   # flight 2 Amendment 12: s30 + h1 + g2
CAL_KW_A12 = {**CAL_KW, **E3_A12}      # the E3 flight 2 flies; CAL_KW (the default of run_e3) is unchanged
SIM_SEEDS = (0, 1, 2, 3, 4)                                # spent; counted seeds 77-81 only after the review
SIM_SWITCHES = ("V8E2=1,V8E4=1,VALUE_UNITS=1,V8E5=1,V8F=1,V8F_BV=0.0,V8F_BI=0.40,V8F_CA=0.30,GAME_HARD=2.0,"
                "GAME_BASE=-6.25,OBS_2PL=1,HARV_MAP=0.0,HARV_PAP=0.0,OCC_SD=0.32,V8E2_PSI=0.0,STATE_HL_SHORT=0.001")
SIM_HARNESS = ("patterns.HARNESS_1101=1,patterns.HARNESS_1101B=1,patterns.HARNESS_1104=1,patterns.HARNESS_P8REL=1,"
               "patterns.HARNESS_IAFM=1,patterns.HARNESS_OCCRT=1,patterns.HARNESS_IAFM_EXACT=1")
SIM_TAG = "pf2"

# Rehearsal worlds (registration s2.3; written before any world was drawn). 2PL + learning .3 log(1 + opportunity),
# theta N(0,1), component b N(0,1), item log a SD .3, item b SD 1.0 (flight 1's floor-world spread), base rate
# bridge06's observed mean; "gap" worlds add the e3-gap-term floor's W2 offset (step .2 + dose .1 (log(1 + gap) -
# log(1 + 1 h)) on component returns after >= 1 hour). B = bridge06's own learners; H = a third of them by a seeded
# learner hash (about the row volume of one half of Algebra I 2006-07 if its rows have bridge06's bytes per row).
WORLDS = {"B1-null": ("B", 0.0, 0.0, 21), "B1-gap": ("B", 0.2, 0.1, 22),
          "H1-null": ("H", 0.0, 0.0, 23), "H1-gap": ("H", 0.2, 0.1, 24)}
WORLD_FOLDS = (0, 1)
ITEM_B_SD = 1.0
RET_DAYS = 1.0 / 24.0
H_SALT = "lda-preflight2-halfshape-v1"
NULLS = ("null-a", "null-b", "null-c")          # flight 1's null floor worlds (flight1_bridge06.FLOOR_WORLDS)
VARIANTS = ("cur", "none", "fast")              # forgetting-curve sensitivity (flight 1; required report, m5)
COUNTED_SEEDS = (77, 78, 79, 80, 81)            # reserved in a working note not in this repository, unread
COUNTED_TAGS = ("pf2", "ov1b-base")             # candidate and base re-run (base-f1 + exact iAFM, overlay 1b's base)
BASE_SWITCHES = ""


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _paths():
    for p in (ROOT, ROOT / "shared", ROOT / layout.outside('flight1-bridge06'),
              ROOT / layout.outside('kt-pipeline-check'), ROOT / layout.outside('dry-flight-assist17'), HERE):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    os.environ.setdefault("FLIGHT1_SCRATCH", str(F1SCR))


def flight1():
    _paths()
    FB = layout.need("flight1_bridge06", "flight 1's module (the flight1-bridge06 study)")
    return FB


# ---------------------------------------------------------------- attempts (run once, M9)
def _attempt(job, status, **kw):
    INTEG.mkdir(parents=True, exist_ok=True)
    with open(INTEG / "attempts.ndjson", "a") as fh:
        fh.write(json.dumps({"job": job, "status": status, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                             **kw}, default=str) + "\n")


def _once(fp: Path, job: str) -> bool:
    """True if the job may run: its sealed output does not exist (a job runs once; Amendment 1, M9)."""
    if fp.exists():
        log("refused (runs once):", fp.name, "exists")
        return False
    lock = fp.with_suffix(".running")
    try:   # a second copy of the same job started while the first runs is refused too
        lock.parent.mkdir(parents=True, exist_ok=True)
        with open(lock, "x") as fh:
            fh.write(str(os.getpid()))
    except FileExistsError:
        log("refused (runs once):", fp.name, "is running")
        return False
    _attempt(job, "start")
    return True


# ---------------------------------------------------------------- one E3 fit (flight 1's run_e3 with the bundle flags)
def run_e3(df, y, te, gap_term, arms, variant="cur", gap_override=None, cal_kw=None):
    """flight1_bridge06.run_e3's body with item_pool and gap_term. C7 (Amendment 1, M4): an error raised by the
    calibration or the filter, a gap-term pass whose optimiser reports `converged` False, more than 10% of the fold's
    test answers clipped, or a non-finite prediction makes the run invalid (`valid` False); invalid runs are recorded,
    not retried. cal_kw: None (the default) calibrates with CAL_KW, as registered; flight 2 passes CAL_KW_A12
    (Amendment 12)."""
    FB = flight1()
    DF = FB.DFm()
    DF.set_retention(variant)
    import estimator as ES
    import e3_core as GS
    from scipy.stats import norm
    I, K, item_comp, item_mc = FB.item_meta(df)
    ob = FB.obs_from(df, y)
    if gap_override is not None:
        ob.gap = gap_override
    rws = np.flatnonzero(te)
    t0 = time.time()
    try:
        m = ES.calibrate(ob.subset(~te), item_comp, item_mc, K, log=lambda *a: None, item_pool=ITEM_POOL,
                         gap_term=gap_term, **(CAL_KW if cal_kw is None else cal_kw))
        t_cal = time.time() - t0
        at = ES.Att(ob.subset(te))
        assert np.array_equal(at.ob.t, df.t.values[rws]) and np.array_equal(at.ob.l, df.user_id.values[rws])
        o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
    except Exception as e:      # C7: recorded, not retried
        return None, {}, {"n_test_rows": int(len(rws)), "error": repr(e), "valid": False, "gap_converged": None}
    a, b, c, d, beta = m.items()
    sx = o["m"] + beta * at.x
    sc = ES.ref_cut(m, np.full(at.n, math.log(DF.CUT_P / (1 - DF.CUT_P))), at.k)
    sd = np.sqrt(np.maximum(o["v"], 1e-12))
    out = {"rows": rws, "E3": o["P"], "E3_mast": norm.sf((sc - sx) / sd)}
    if "h" in o and gap_term is not None:   # the claim on the knowledge state (gating) and on the offset predictive
        out["E3_mast_h"] = norm.sf((sc - (sx - o["h"])) / sd)
    if arms:
        W, D, mu = m.prior.W[:, 0], m.prior.D, m.prior.mu
        it = at.i
        out["E0"] = GS._probit_P(a[it], b[it], c[it], d[it], mu[at.k] + beta * at.x, W[at.k] ** 2 + D[at.k])
        bo = ES.run_bkt(at, m)
        out["E1"] = bo["P"]
        G, S_ = m.bkt[at.k, 2], m.bkt[at.k, 3]
        out["E1_known_pre"] = np.clip((bo["P"] - G) / np.maximum(1 - S_ - G, 1e-6), 0, 1)
        out["E2"] = ES.run_elo(at, m)["P"]
    gf = m.meta.get("gap_fit")
    fitted = {"calibration_seconds": round(t_cal), "beta": m.beta, "item_pool": m.meta.get("item_pool"),
              "gap_fit": gf, "variant": variant}
    if "e3_a12" in m.meta:                       # Amendment 12: the per-round d_freq record (absent under CAL_KW)
        fitted["e3_a12"] = m.meta["e3_a12"]
    gconv = None if gf is None else [bool(q.get("converged")) for q in gf["passes"]]
    integ = {"n_test_rows": int(len(rws)), "clipped_share": o["clipped"] / max(len(rws), 1),
             "all_finite": bool(all(np.isfinite(v).all() for k, v in out.items() if k != "rows")),
             "calibration_seconds": round(t_cal), "error": None, "gap_converged": gconv,
             "gap_iterations": None if gf is None else [q.get("nit") for q in gf["passes"]]}
    integ["valid"] = bool(integ["all_finite"] and integ["clipped_share"] <= FB.CLIP_MAX
                          and (gconv is None or all(gconv)))
    return out, fitted, integ


def _arm_gap(arm):
    """The gap_term an arm runs with. ref: none (any time). bundle, ctrl: step+dose@all, only after run-open with
    Gap floor PASS (on FAIL the ref arm is the bundle and these arms are never run)."""
    if arm == "ref":
        return None
    ok, why, form = run_open()
    if not ok:
        raise SystemExit(f"refused: arm {arm!r} needs run-open ({why})")
    if form != "step+dose@all":
        raise SystemExit("refused: Gap floor FAIL: the bundle flies without the term; the ref arm is the bundle")
    return form


def _name(kind, arm, variant, fold, extra=""):
    v = "" if variant == "cur" else f"@{variant}"
    return f"{kind}-{arm}{v}{extra}-f{fold}"


def _write(stem, out, fitted, integ, label, **meta):
    SEAL_SCR.mkdir(parents=True, exist_ok=True)
    INTEG.mkdir(parents=True, exist_ok=True)
    fp = SEAL_SCR / f"{stem}.npz"
    if out is not None:
        np.savez_compressed(fp, **out)
        fp.with_suffix(".json").write_text(json.dumps(fitted, indent=1, default=float))
    (INTEG / f"{stem}.json").write_text(json.dumps({"label": label, **meta, **integ}, indent=1, default=float))
    _attempt(stem, "done" if out is not None else "invalid (C7, recorded)", valid=integ.get("valid"))
    fp.with_suffix(".running").unlink(missing_ok=True)
    log(stem, json.dumps(integ, default=float))


def job_real(fold, arm, variant="cur"):
    FB = flight1()
    KT = FB.kt()
    stem = _name("real", arm, variant, fold)
    if arm == "ctrl":
        raise SystemExit("no ctrl arm on real data (the gap study ran it)")
    gap = _arm_gap(arm)
    fp = SEAL_SCR / f"{stem}.npz"
    if (INTEG / f"{stem}.json").exists() or not _once(fp, stem):
        return
    df, _ = FB.rows("main")
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    out, fitted, integ = run_e3(df, df.correct.values, te, gap, arms=(variant == "cur"), variant=variant)
    # outcome-free integrity: the ref arm must equal sparse-item-pooling's stored eb1.0 predictions bit for bit
    # (absent = failure, m4)
    if arm == "ref" and variant == "cur":
        st = POOL_STORED / f"bridge06-f{fold}.npz"
        integ["equals_pool_dev_eb1.0_bitwise"] = bool(
            out is not None and st.exists() and np.array_equal(np.load(st)["rows"], out["rows"])
            and np.load(st)["eb1.0"].tobytes() == out["E3"].tobytes())
    _write(stem, out, fitted, integ, "DEVELOPMENT RUN ON SPENT DATA (bridge06)", arm=arm, fold=fold, variant=variant)


def job_floor_null(name, fold, arm):
    """Flight 1's null floor world `name` (planted outcomes; flight1_bridge06.planted_world), E3 of `arm` on one fold:
    the E3_null_pass input (registration s4, flight 1 Amendment 1 C2)."""
    FB = flight1()
    KT = FB.kt()
    assert name in NULLS
    stem = _name(f"floor-{name}", arm, "cur", fold)
    gap = _arm_gap(arm)
    fp = SEAL_SCR / f"{stem}.npz"
    if (INTEG / f"{stem}.json").exists() or not _once(fp, stem):
        return
    df, _ = FB.rows("main")
    y, _, _, _ = FB.planted_world(df, name)
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    out, fitted, integ = run_e3(df, y, te, gap, arms=False)
    if out is not None:
        out = {"rows": out["rows"], "E3": out["E3"]}
    _write(stem, out, fitted, integ, "DEVELOPMENT RUN ON SYNTHETIC OUTCOMES (flight 1 null floor world)",
           arm=arm, fold=fold, world=name)


# ---------------------------------------------------------------- semi-synthetic worlds
def _h_keep(users):
    u = np.unique(users)
    keep = np.array([int(hashlib.sha256(f"{H_SALT}:{int(x)}".encode()).hexdigest()[:8], 16) % 3 == 0 for x in u])
    return np.isin(users, u[keep])


def world_frame(name):
    """(df, Q, mask over the cache's rows) for a world's template; outcomes replaced later."""
    FB = flight1()
    df, Q = FB.rows("main")
    shape = WORLDS[name][0]
    mask = np.ones(len(df), bool) if shape == "B" else _h_keep(df.user_id.values)
    return df, Q, mask


def gen_worlds():
    _paths()
    SS = layout.need("semisynth", "the semi-synthetic worlds of a separate study")
    FB = flight1()
    df0, Q = FB.rows("main")
    rate = float(df0.correct.values.mean())                 # bridge06 is spent: its mean may be read
    WSCR.mkdir(parents=True, exist_ok=True)
    for name, (shape, step, dose, seed) in WORLDS.items():
        fp = WSCR / f"{name}.npz"
        if fp.exists():
            continue
        _, _, mask = world_frame(name)
        d = df0[mask]
        tpl = SS.from_arrays("kddcup2010-bridge06", d.user_id.values, d.item_id.values, d.combo.values, d.t.values)
        g = tpl.gap_days
        on = np.nan_to_num(g, nan=-1.0) >= RET_DAYS
        off = -np.where(on, step + dose * (np.log1p(np.maximum(np.nan_to_num(g), 0)) - np.log1p(RET_DAYS)), 0.0)
        rng = np.random.default_rng(seed)
        p, truth, params = SS.gen_irt(tpl, rng, model="2PL", theta_sd=1.0, comp_b_sd=1.0, item_b_sd=ITEM_B_SD,
                                      item_la_sd=0.3, learn=0.3, offset=off, target_rate=rate)
        y = (rng.random(tpl.n) < p).astype(np.int8)
        # p (stored as "p") is the TRUE probability, planted offset included: the oracle (T_oracle uses y - p).
        # p0 (stored under the key "p_noforget", a misleading name kept because the file is sealed and hashed) is the
        # same world WITHOUT the offset; it is never the oracle (Amendment 1, M8).
        p0 = SS._sig(np.log(p / (1 - p)) - off)
        np.savez_compressed(fp, mask=mask, y=y, p=p, p_noforget=p0, offset=off)
        meta = {"source_type": SS.SOURCE_TYPE, "may_decide": SS.MAY_DECIDE, "semisynth_version": SS.VERSION,
                "world": name, "shape": shape, "planted": {"step": step, "dose": dose}, "seed": seed,
                "params": {k: v for k, v in params.items() if not isinstance(v, np.ndarray)},
                "n_rows": int(mask.sum()), "n_learners": int(len(np.unique(d.user_id.values))),
                "label": "SYNTHETIC: screen and rehearse only (PLAYBOOK 5e)"}
        fp.with_suffix(".json").write_text(json.dumps(meta, indent=1, default=float))
        INTEG.mkdir(parents=True, exist_ok=True)
        (INTEG / f"world-{name}.json").write_text(json.dumps({k: meta[k] for k in
                                                              ("world", "shape", "planted", "seed", "n_rows",
                                                               "n_learners", "label")}, indent=1))
        log("world", name, meta["n_rows"], "rows", meta["n_learners"], "learners")


def _world_df(name):
    FB = flight1()
    KT = FB.kt()
    z = np.load(WSCR / f"{name}.npz")
    df0, Q, mask = world_frame(name)
    assert np.array_equal(mask, z["mask"])
    df = df0[mask].reset_index(drop=True).copy()
    y = z["y"].astype(np.int32)
    df["correct"] = y
    df["cfa"] = y
    df["help"] = np.zeros(len(df), np.int8)
    for c in ("inc", "hints"):
        df[c] = 0
    return df, df0, Q, y, KT


def job_world(name, fold, arm="ref"):
    """ref (done 6 Nov): E3 ref + IRT + Best-LR (max_iter 1000; re-fitted at 5000 by --refit-lr). bundle: E3 with the
    gap term. ctrl: E3 with the gap term fitted and applied on deranged gaps (the gap study's shuffled-gap control,
    gap_dev.derange_gaps, separately within training and test rows), for clause (a) of the dose rule (W2)."""
    if arm == "ref":
        stem = f"world-{name}-f{fold}"
    else:
        stem = f"world-{name}-{arm}-f{fold}"
    gap = _arm_gap(arm)
    fp = SEAL_SCR / f"{stem}.npz"
    if (arm != "ref" and (INTEG / f"{stem}.json").exists()) or not _once(fp, stem):
        return
    df, df0, Q, y, KT = _world_df(name)
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    t0 = time.time()
    gov = None
    if arm == "ctrl":
        sys.path.insert(0, str(GAP_DIR))
        GD = layout.need("gap_dev", "the gap-term study's development code")
        g = df.gap_days.values.astype(float)
        seed = 1000 * WORLDS[name][3] + fold
        gov = np.full(len(df), np.nan)
        rtr, rte = np.flatnonzero(~te), np.flatnonzero(te)
        gov[rtr] = GD.derange_gaps(g, rtr, seed)[rtr]
        gov[rte] = GD.derange_gaps(g, rte, seed + 1)[rte]
    out, fitted, integ = run_e3(df, y.astype(float), te, gap, arms=False, gap_override=gov)
    if arm != "ref":
        if out is not None:
            out = {"rows": out["rows"], f"E3-{arm}": out["E3"], f"E3-{arm}_mast": out["E3_mast"]}
        _write(stem, out, fitted, integ, "DEVELOPMENT RUN ON SYNTHETIC OUTCOMES (bridge06 structure)",
               world=name, fold=fold, arm=arm, seconds=round(time.time() - t0))
        return
    preds = {"rows": out["rows"], "E3-ref": out["E3"], "E3-ref_mast": out["E3_mast"]}
    for model, best in (("IRT", False), ("Best-LR", True)):
        X = KT.encode(df, Q, best)
        preds[model], _ = KT.fit_predict(X[~te], y[~te], X[te], 1.0)
        del X
    n_item = np.bincount(df.item_id.values[~te], None, int(df0.item_id.max()) + 1)
    preds["item_train_rows"] = n_item[df.item_id.values[te]]
    integ.update(baselines_finite=bool(np.isfinite(preds["IRT"]).all() and np.isfinite(preds["Best-LR"]).all()))
    _write(stem, preds, fitted, integ, "DEVELOPMENT RUN ON SYNTHETIC OUTCOMES (bridge06 structure)",
           world=name, fold=fold, arm=arm, seconds=round(time.time() - t0))


def job_refit_lr(name, fold, max_iter=5000):
    """Registration s3.3 (change C6): both baselines re-fitted at max_iter 5000 on a world fold whose first fit warned,
    before any scoring; predictions sealed, iteration counts recorded as integrity fields."""
    from sklearn.linear_model import LogisticRegression
    fp = SEAL_SCR / f"world-{name}-f{fold}-lr{max_iter}.npz"
    if not _once(fp, fp.stem):
        return
    df, df0, Q, y, KT = _world_df(name)
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    out, rec = {"rows": np.flatnonzero(te)}, {}
    for model, best in (("IRT", False), ("Best-LR", True)):
        X = KT.encode(df, Q, best)
        m = LogisticRegression(solver="lbfgs", max_iter=max_iter, C=1.0).fit(X[~te], y[~te])
        out[model] = m.predict_proba(X[te])[:, 1]
        it = int(m.n_iter_[0])
        rec[model] = {"n_iter": it, "converged": it < max_iter}
        del X
    np.savez_compressed(fp, **out)
    f = INTEG / f"world-{name}-f{fold}.json"
    integ = json.loads(f.read_text())
    integ[f"refit_max_iter_{max_iter}"] = rec
    f.write_text(json.dumps(integ, indent=1))
    fp.with_suffix(".running").unlink(missing_ok=True)
    log("refit", name, fold, json.dumps(rec))


def record_warnings():
    """Integrity field baseline_convergence_warnings: ConvergenceWarning lines in each world job's log (no values)."""
    for name in WORLDS:
        for fold in WORLD_FOLDS:
            lg = PSCR / "logs" / f"e3-world{name.replace('-', '')}fold{fold}.log"
            f = INTEG / f"world-{name}-f{fold}.json"
            if lg.exists() and f.exists():
                integ = json.loads(f.read_text())
                integ["baseline_convergence_warnings"] = lg.read_text().count("ConvergenceWarning")
                integ["baseline_max_iter_first_pass"] = 1000
                f.write_text(json.dumps(integ, indent=1))


# ---------------------------------------------------------------- simulator (rig 3b, sealed)
def _sim_lines(D, tags_switches, seeds, sc_tag=None):
    lines = []
    for tag, sw in tags_switches:
        ov = ",".join(x for x in (sw, SIM_HARNESS) if x)
        for s_ in seeds:
            lines.append(f'mkdir -p {D}; [ -f {D}/patterns-v7k-ee-{tag}-seed{s_}.json ] || '
                         f'(OVERRIDE="{ov}" TAG={tag} OMP_NUM_THREADS=1 python3 patterns.py '
                         f'--seed {s_} > {D}/{tag}-seed{s_}.log 2>&1; '
                         f'mv out/patterns-v7k-ee-{tag}-seed{s_}.json {D}/)')
            if tag == sc_tag:   # the candidate's self-concept run, which flight 1's pre-flight rule reads (sc_tag)
                lines.append(f'mkdir -p {D}; [ -f {D}/explore-selfconcept-{tag}-seed{s_}.json ] || '
                             f'(OVERRIDE="{ov}" TAG={tag} SEED={s_} OMP_NUM_THREADS=1 python3 explore_selfconcept.py '
                             f'> {D}/sc-{tag}-seed{s_}.log 2>&1; '
                             f'mv out/explore-selfconcept-{tag}-seed{s_}.json {D}/)')
    return lines


def sim_jobs():
    fp = HERE / "out" / "consolidate" / f"{GATE}-go-jobs.txt"
    fp.write_text("\n".join(_sim_lines(f"out/sealed/{GATE}/sim", [(SIM_TAG, SIM_SWITCHES)], SIM_SEEDS, SIM_TAG)) + "\n")
    log("wrote", fp)


def counted_jobs():
    """Counted seeds 77-81 (reserved, unread): the candidate pf2 and the base re-run ov1b-base (world defaults + every
    harness flag incl. the exact iAFM fit, overlay 1b's base arm), sealed under out/sealed/preflight2/counted/. The
    job list may be written any time; the runs start only at run-open (Amendment 1, M2/M9)."""
    fp = HERE / "out" / "consolidate" / f"{GATE}-counted-jobs.txt"
    fp.write_text("\n".join(_sim_lines(f"out/sealed/{GATE}/counted", [(SIM_TAG, SIM_SWITCHES), ("ov1b-base", "")],
                                       COUNTED_SEEDS, SIM_TAG)) + "\n")
    log("wrote", fp)


def _flat(x, pre=""):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            out.update(_flat(v, f"{pre}{k}/"))
        return out
    return {pre.rstrip("/"): x}


def sim_identity():
    """Integrity (s3.1): the COUNT of non-IAFM leaves of each sealed pf2 run that differ from the stored f1occ-nocarry
    run of the same seed (old iAFM fit). Counts only, never which (m7)."""
    rec = {}
    for s_ in SIM_SEEDS:
        a = SEAL_REPO / "sim" / f"patterns-v7k-ee-{SIM_TAG}-seed{s_}.json"
        b = HERE / "out" / "sealed" / "rig3-nocarry" / f"patterns-v7k-ee-f1occ-nocarry-seed{s_}.json"
        if not (a.exists() and b.exists()):
            rec[s_] = "missing"
            continue
        A, B = _flat(json.loads(a.read_text())), _flat(json.loads(b.read_text()))
        keys = [k for k in set(A) | set(B) if "IAFM" not in k and k.split("/")[0] not in ("version", "seconds")]
        rec[s_] = {"non_iafm_leaves": len(keys),
                   "differ": sum(json.dumps(A.get(k), default=str) != json.dumps(B.get(k), default=str) for k in keys)}
    INTEG.mkdir(parents=True, exist_ok=True)
    (INTEG / "sim-identity.json").write_text(json.dumps(rec, indent=1))
    log("sim identity (counts only)", json.dumps(rec))


# ---------------------------------------------------------------- manifests (append-only, M9)
# Each manifest is written once and committed; none is ever overwritten. MANIFEST.json (6 Nov, ~10:15 UTC, commit
#) lists the first sealed set; it was rewritten twice before the review (after the runs, then after the
# max_iter-5000 re-fits) and is frozen from Amendment 1 on. Later sets get their own named manifest.
MANIFESTS = {
    "MANIFEST.json": "first set: ref real folds, ref world folds, max_iter-5000 re-fits, simulator pf2 seeds 0-4",
    "MANIFEST-ref2.json": "ref arm's null floor worlds (15), forgetting-curve sensitivity (10), pf2 self-concept runs "
                          "on spent seeds 0-4 (5)",
    "MANIFEST-bundle.json": "PASS branch only: bundle arm real folds and sensitivity, bundle null floor, world bundle "
                            "and ctrl arms",
    "MANIFEST-counted.json": "simulator counted seeds 77-81 (pf2, ov1b-base, pf2 self-concept)",
}


def expected(branch_form: str) -> dict:
    """Every sealed output the scorer reads, by manifest, for the branch flown ('step+dose@all' or 'none')."""
    sim = [f"sim/patterns-v7k-ee-{SIM_TAG}-seed{x}.json" for x in SIM_SEEDS]
    sc_spent = [f"sim/explore-selfconcept-{SIM_TAG}-seed{x}.json" for x in SIM_SEEDS]
    first = ([f"real-ref-f{f}.npz" for f in range(5)]
             + [f"world-{w}-f{f}.npz" for w in WORLDS for f in WORLD_FOLDS]
             + [f"world-{w}-f{f}-lr5000.npz" for w in WORLDS for f in WORLD_FOLDS] + sim)
    ref2 = ([f"floor-{n}-ref-f{f}.npz" for n in NULLS for f in range(5)]
            + [f"real-ref@{v}-f{f}.npz" for v in ("none", "fast") for f in range(5)])
    counted = ([f"counted/patterns-v7k-ee-{t}-seed{x}.json" for t in COUNTED_TAGS for x in COUNTED_SEEDS]
               + [f"counted/explore-selfconcept-{SIM_TAG}-seed{x}.json" for x in COUNTED_SEEDS])
    out = {"MANIFEST.json": first, "MANIFEST-ref2.json": ref2 + sc_spent, "MANIFEST-counted.json": counted}
    if branch_form == "step+dose@all":
        out["MANIFEST-bundle.json"] = (
            [f"real-bundle{v}-f{f}.npz" for v in ("", "@none", "@fast") for f in range(5)]
            + [f"floor-{n}-bundle-f{f}.npz" for n in NULLS for f in range(5)]
            + [f"world-{w}-{a}-f{f}.npz" for a in ("bundle", "ctrl") for w in WORLDS for f in WORLD_FOLDS])
    return out


def manifest(name):
    if name not in MANIFESTS:
        raise SystemExit(f"unknown manifest {name}: {sorted(MANIFESTS)}")
    fp = SEAL_REPO / name
    if fp.exists():
        raise SystemExit(f"refused: {fp.name} exists; a manifest is written once and never overwritten (M9)")
    want = set(expected("step+dose@all").get(name, []))
    files = []
    for rel in sorted(want):
        p = (SEAL_REPO if rel.startswith(("sim/", "counted/")) else SEAL_SCR) / rel
        if not p.exists():
            raise SystemExit(f"refused: {rel} missing; a manifest lists a complete set")
        files.append({"path": rel, "where": "repo" if rel.startswith(("sim/", "counted/")) else "scratch",
                      "bytes": p.stat().st_size, "sha256": _sha(p),
                      "mtime_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(p.stat().st_mtime))})
    SEAL_REPO.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps({"gate": GATE, "manifest": name, "what": MANIFESTS[name],
                              "label": "DEVELOPMENT RUNS ON SPENT OR SYNTHETIC DATA; sealed under PROCESS 38",
                              "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": files},
                             indent=1))
    log("manifest", name, len(files), "files")


# ---------------------------------------------------------------- gates (Amendment 1: M1, M9)
def _git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout


def _commit_ok(c):
    """The commit exists and is an ancestor of HEAD (code check m2)."""
    return (bool(re.fullmatch(r"[0-9a-f]{7,40}", c)) and _git("cat-file", "-e", f"{c}^{{commit}}")[0] == 0
            and _git("merge-base", "--is-ancestor", c, "HEAD")[0] == 0)


def _committed(path: Path) -> bool:
    """Tracked and unchanged against HEAD (a file, or every file under a directory)."""
    rel = str(path.relative_to(ROOT))
    return (_git("ls-files", "--error-unmatch", rel)[0] == 0 and _git("diff", "--quiet", "HEAD", "--", rel)[0] == 0
            and not _git("ls-files", "--others", "--exclude-standard", "--", rel)[1].strip())


def review_ok():
    if not REVIEW.exists():
        return False, "no independent review file"
    if not (_committed(REVIEW) and _committed(REG)):
        return False, "the review or the registration has uncommitted changes (code check m2)"
    rv = REVIEW.read_text().splitlines()
    if any(l.startswith("Verdict: NOT APPROVED") for l in rv):
        return False, "review reads NOT APPROVED"
    if not any(l.strip() == "Verdict: APPROVED" or l.startswith("Verdict: APPROVED WITH CONDITIONS") for l in rv):
        return False, "review has no APPROVED verdict line"
    return True, "review approved"


def amendments(text=None):
    """[(number, body)] of every '## Amendment N' section, in order (a body runs to the next '## ' heading)."""
    text = REG.read_text() if text is None else text
    parts = re.split(r"^## Amendment (\d+)\s*$", text, flags=re.M)
    out = []
    for i in range(1, len(parts), 2):
        body = re.split(r"^## (?!#)", parts[i + 1], maxsplit=1, flags=re.M)[0]
        out.append((int(parts[i]), body))
    return out


def conditions_ok(ams):
    """The LAST 'Review conditions met:' line must list each condition 1-9 exactly once, each with a commit that
    exists: 'Review conditions met: 1 <commit>; 2 <commit>; ...'."""
    lines = [l for _, b in ams for l in b.splitlines() if l.startswith("Review conditions met:")]
    if not lines:
        return False, "no 'Review conditions met:' line in any amendment"
    pairs = re.findall(r"\b(\d+) ([0-9a-f]{7,40})\b", lines[-1])
    nums = [int(n) for n, _ in pairs]
    if sorted(nums) != list(CONDITIONS):
        return False, f"conditions line lists {sorted(nums)}, not exactly {list(CONDITIONS)}"
    bad = [c for _, c in pairs if not _commit_ok(c)]
    if bad:
        return False, f"conditions line names commits that do not exist: {bad}"
    return True, "conditions 1-9 recorded with commits"


def floor_verdict_at(commit):
    """(PASS | FAIL | None, detail) from the gap floor's verdict file AT `commit` (Addendum 4 strings)."""
    if not _commit_ok(commit):
        return None, f"commit {commit} does not exist"
    if _git("merge-base", "--is-ancestor", FLOOR_REG_COMMIT, commit)[0] != 0:
        return None, f"{commit} does not descend from the floor's registration {FLOOR_REG_COMMIT}"
    rc, txt = _git("show", f"{commit}:{FLOOR_FILE}")
    if rc != 0:
        return None, f"{FLOOR_FILE} not in {commit}"
    try:
        fl = json.loads(txt)["floor"]
        if not isinstance(fl, dict):
            raise TypeError(f"floor block is {type(fl).__name__}, not a mapping")
    except Exception as e:
        return None, f"floor file unreadable: {e!r}"
    st = {c: fl.get(c) for c in FLOOR_CORPORA}
    if any(v is None for v in st.values()):
        return None, f"floor strings missing: {st}"
    if all(v == "FLOOR PASSES" for v in st.values()):
        return "PASS", st
    if all(v == "FLOOR PASSES" or str(v).startswith("FLOOR FAILS") for v in st.values()):
        return "FAIL", st
    return None, f"unrecognised floor strings: {st}"


def gap_floor_ok(ams):
    """The single 'Gap floor:' line (refused if amendments carry more than one) must read
    'Gap floor: PASS|FAIL at <commit>' and agree with the floor's verdict file at that commit; the matching
    'Gap term form:' line in the same amendment must read step+dose@all (PASS) or none (FAIL)."""
    hits = [(n, l) for n, b in ams for l in b.splitlines() if l.startswith("Gap floor:")]
    if not hits:
        return False, "no 'Gap floor:' line: the floor's verdict is not recorded (no escape: s1.4 as amended)", None
    if len(hits) > 1:
        return False, f"{len(hits)} 'Gap floor:' lines; exactly one is allowed", None
    n, line = hits[0]
    m = re.match(r"Gap floor: (PASS|FAIL) at ([0-9a-f]{7,40})\b", line)
    if not m:
        return False, "the 'Gap floor:' line must read 'Gap floor: PASS|FAIL at <commit> ...'", None
    got, detail = floor_verdict_at(m.group(2))
    if got is None:
        return False, f"gap floor verdict not verifiable: {detail}", None
    if got != m.group(1):
        return False, f"amendment says {m.group(1)}, the floor file at {m.group(2)} says {got} ({detail})", None
    body = dict(ams)[n]
    mf = re.search(r"^Gap term form: (\S+)", body, flags=re.M)
    form = mf.group(1).strip("`") if mf else None
    if (got, form) not in (("PASS", "step+dose@all"), ("FAIL", "none")):
        return False, f"form {form!r} does not match floor {got}", None
    return True, f"gap floor {got} at {m.group(2)}: {detail}", form


def run_open():
    ok, why = review_ok()
    if not ok:
        return False, why, None
    ams = amendments()
    ok, why = conditions_ok(ams)
    if not ok:
        return False, why, None
    return gap_floor_ok(ams)


def pins():
    """{path: sha256} recorded in the independent code check (lines 'sha256 <path> <hash>'), and its verdict."""
    if not CODE_CHECK.exists():
        return False, "no independent code check file", {}
    t = CODE_CHECK.read_text()
    verdicts = [l.strip() for l in t.splitlines() if l.startswith("Verdict:")]
    if verdicts != ["Verdict: CODE CHECKED"]:
        return False, f"the code check must carry exactly one line 'Verdict: CODE CHECKED' (has {verdicts})", {}
    if not _committed(CODE_CHECK):
        return False, "the code check file is not committed unchanged (code check m1)", {}
    got = dict(re.findall(r"^sha256 (\S+) ([0-9a-f]{64})\s*$", t, flags=re.M))
    miss = [p for p in PINNED if p not in got]
    if miss:
        return False, f"code check pins no hash for {miss}", got
    bad = [p for p in PINNED if _sha(ROOT / p) != got[p]]
    if bad:
        return False, f"files changed since the code check: {bad}", got
    return True, "pinned files match the code check", got


def manifests_ok(form):
    """Every expected manifest exists, is committed unchanged (git), lists exactly the branch's expected outputs,
    and every listed file still hashes to its entry. A lost scratch file fails here (m6: a deterministic rerun must
    hash-equal its entry; otherwise it is a disclosed rerun recorded by a new amendment)."""
    for name, want in expected(form).items():
        fp = SEAL_REPO / name
        rel = str(fp.relative_to(ROOT))
        if not fp.exists():
            return False, f"{name} missing"
        if not _committed(fp):
            return False, f"{name} is not committed unchanged"
        rc, txt = _git("show", f"{MANIFEST_COMMITS[name]}:{rel}")
        if rc != 0 or txt != fp.read_text():
            return False, f"{name} differs from its version at {MANIFEST_COMMITS[name]} (code check m5)"
        man = json.loads(fp.read_text())
        listed = {f["path"]: f for f in man["files"]}
        if not set(want) <= set(listed):
            return False, f"{name} does not list {sorted(set(want) - set(listed))[:3]}..."
        for rel_f, f in listed.items():
            p = (SEAL_REPO if f["where"] == "repo" else SEAL_SCR) / rel_f
            if not p.exists() or _sha(p) != f["sha256"]:
                return False, f"{rel_f} missing or changed since {name} (m6)"
    for d in PINNED_DATA:
        if not _committed(ROOT / d):
            return False, f"{d} is not committed unchanged (code check M5)"
    return True, "every manifest committed and every sealed file unchanged; pinned data committed"


def read_open():
    ok, why, form = run_open()
    if not ok:
        return False, why, None
    ok2, why2 = manifests_ok(form)
    if not ok2:
        return False, why2, form
    ok3, why3, _ = pins()
    if not ok3:
        return False, why3, form
    return True, f"{why}; {why2}; {why3}", form


def world_hashes():
    """Code check m6: sha256 of each world's outcome file (bytes only, nothing read), recorded as an integrity field;
    the scorer refuses a world whose file no longer hashes to it."""
    rec = {w: _sha(WSCR / f"{w}.npz") for w in WORLDS}
    fp = INTEG / "world-hashes.json"
    if fp.exists():
        raise SystemExit("refused: world-hashes.json exists (written once)")
    fp.write_text(json.dumps(rec, indent=1))
    log("world hashes recorded", len(rec))


def gates():
    r = run_open()
    print("RUN-OPEN:", "open" if r[0] else "shut", "-", r[1])
    q = read_open()
    print("READ-OPEN:", "open" if q[0] else "shut", "-", q[1])
    return 0 if q[0] else 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen-worlds", action="store_true")
    ap.add_argument("--real", type=int)
    ap.add_argument("--arm", default="ref", choices=("ref", "bundle", "ctrl"))
    ap.add_argument("--variant", default="cur", choices=VARIANTS)
    ap.add_argument("--world", choices=tuple(WORLDS))
    ap.add_argument("--floor-null", choices=NULLS)
    ap.add_argument("--fold", type=int)
    ap.add_argument("--refit-lr", choices=tuple(WORLDS))
    ap.add_argument("--record-warnings", action="store_true")
    ap.add_argument("--sim-jobs", action="store_true")
    ap.add_argument("--counted-jobs", action="store_true")
    ap.add_argument("--sim-identity", action="store_true")
    ap.add_argument("--manifest")
    ap.add_argument("--gates", action="store_true")
    ap.add_argument("--world-hashes", action="store_true")
    a = ap.parse_args()
    if a.gen_worlds:
        gen_worlds()
    if a.real is not None:
        job_real(a.real, a.arm, a.variant)
    if a.world:
        job_world(a.world, a.fold, a.arm)
    if a.floor_null:
        job_floor_null(a.floor_null, a.fold, a.arm)
    if a.refit_lr:
        job_refit_lr(a.refit_lr, a.fold)
    if a.record_warnings:
        record_warnings()
    if a.sim_jobs:
        sim_jobs()
    if a.counted_jobs:
        counted_jobs()
    if a.sim_identity:
        sim_identity()
    if a.manifest:
        manifest(a.manifest)
    if a.world_hashes:
        world_hashes()
    if a.gates:
        return gates()
    return 0


if __name__ == "__main__":
    sys.exit(main())
