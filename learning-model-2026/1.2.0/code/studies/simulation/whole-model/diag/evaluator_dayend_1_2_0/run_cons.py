"""
Size the evaluator's unended last day on the consolidation study as packaged in learning-model-2026 1.2.0
(QUEUE (r6e5), 19 Dec 2026). Sizing on the study's own reading seeds 456-465 (already read and published within the
embargo); nothing here is a new reading and no verdict here replaces the study's.

What the 1.2.0 article prints from it (Section 7.2, "The shape of forgetting over long gaps"): the arm BASE's course
gain kept at 30, 90, 180 and 365 d (0.79, 0.55, 0.38, 0.21) against Semb & Ellis's ranges at 90/180/365 d. The
packaged out/consolidation.json also carries the study verdict "CONSOLIDATION: ADOPT S7-CC0.03", chosen among 14
qualifying arms by the registered tie-break (summed squared band-normalised distance of the short-gap and long-gap
retention readouts from their band midpoints; part_b.fit_distance), which the article reports as superseded.

Each job is the study's own stored job (tree e412139, the lab $SCRATCH/cons/lab-CONS, the stored readout's params and
doses), started through cons_job.py (consolidation/tt_job.py with the first registration's seeds), with one change: the readout is
dayend_instr:de_instr wrapping tt_instr:tt_instr, and the designs are cut to the three the retention readouts read (CRS,
the course arm; B2SRC_M and B2SRC_S, the short gap). Every job is run with the day end off, on or last (README); off must equal the
stored record on every value these readouts read (checked, exit 1 otherwise), so the on-off difference is the day-end
alone.

    python3 run_cons.py run --arms BASE,S7-CC0.03,... --seeds 456-465 --workers 2   # resumable, a record per job
    python3 run_cons.py table                                                       # out/consolidation-dayend.json
    python3 run_cons.py run --arms BASE --seeds 456-465 --modes last-full,on-full     # every design, the battery too
    python3 run_cons.py battery     # out/consolidation-battery-dayend.json: BASE's dose-matched battery (g 0.26, 0.07)
    python3 run_cons.py base        # out/consolidation-base-dayend.json: the 1.1.0 base's readings with the last day
                                    # ended (modes off-full and last-full, every design), as release 1.2.0 prints them

THE 1.1.0 BASE WITH THE LAST DAY ENDED (19 Dec 2026, the maintainer: "Correct 1.2.0 and reaudit."). Release
learning-model-2026 1.2.0 prints the 1.1.0 base's course retention at 30/90/180/365 d and its dose-matched B2 and B8
from the consolidation study's arm BASE, read on LearnerSim e412139, whose evaluator did not end the last practice day
before a delayed check (fixed in LearnerSim 1.2.0, D0079). The 1.1.0 code is published and is not rewritten; these
readings are taken on it with the day ended by this wrapper in mode "last", which applies exactly what LearnerSim's
world.end_of_day applies (helplessness, the floor's peak, chunks, the two-store day end), then the same single
decay_to. `base` reads the BASE jobs of modes off-full and last-full (seeds 456-465, every design), checks that every
off-full record equals the study's stored record on every value read (exit 1 otherwise), and writes the course
retention and the battery's B2 and B8 at the source dose from the last-full records. Set LS_DAYEND_JOBS to a fresh
folder for a fresh run.

Reads no corpus. No sealed value: the consolidation readouts are LearnerSim runs, and none is a sealed key.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
def _scratch():  # shared/paths.scratch_root, loaded under its own name: LearnerSim also has a module `paths`
    import importlib.util
    spec = importlib.util.spec_from_file_location("lda_paths", HERE.parents[4] / "shared" / "paths.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.scratch_root()


SCR = _scratch()
LAB = SCR / "cons" / "lab-CONS"
LS = SCR / "ls-e412139"          # git archive of LearnerSim e412139 (model/), the study's tree
JOBS = Path(os.environ.get("LS_DAYEND_JOBS") or (SCR / "evaldayend-jobs" / "cons"))  # job records (scratch)
CONS = REPO / "studies" / "simulation" / "consolidation"
TT = REPO / "studies" / "simulation" / "two-trace-memory"
FSD = REPO / "studies" / "simulation" / "first-success-stability"
BLD = REPO / "studies" / "simulation" / "battery-level"
PORTABLE = {"NPY_DISABLE_CPU_FEATURES": "X86_V4 AVX512_ICL AVX512_SPR", "OPENBLAS_CORETYPE": "Haswell"}
KEEP = ("CRS", "B2SRC_M", "B2SRC_S")
CRS = "ka-TT-course"
LAGS = (1, 7, 30, 90, 180, 365)
SG = {"massed": (0.34, 0.86), "spaced": (0.66, 1.00)}
LG = {"90": (0.53, 0.86), "180": (0.49, 0.81), "365": (0.42, 0.70)}


def stored(arm, seed):
    d = [p for p in (LAB / "runs").glob(f"TT-s{seed}-*") if "-P" not in p.name[len(f"TT-s{seed}-"):]]
    assert len(d) == 1, d
    return json.loads((d[0] / "edit" / arm / f"seed{seed}.json").read_text())


MODES = {"off": False, "on": True, "last": "last"}


def out_path(arm, seed, mode):
    return JOBS / mode / arm / f"seed{seed}.json"  # mode "<m>-full": every design (the battery too)


def job(arm, seed, mode):
    rec = stored(arm, seed)
    p = dict(rec["readout"]["params"])
    if not mode.endswith("-full"):
        p["specs"] = {k: v for k, v in p["specs"].items() if k in KEEP}
    p["inner"], p["func"], p["dayend"] = p["func"], "dayend_instr:de_instr", MODES[mode.removesuffix("-full")]
    out = out_path(arm, seed, mode)
    jd = JOBS / "jobfiles"
    jd.mkdir(parents=True, exist_ok=True)
    jp = jd / f"{arm}-{seed}-{mode}.json"
    jp.write_text(json.dumps({
        "seed": seed, "tree": rec["tree"], "spec_name": arm, "spec": rec["spec"], "tree_hash": rec["tree_hash"],
        "readout": {"name": rec["readout"]["name"] + "-dayend-" + mode, "kind": "custom", "params": p},
        "pythonpath": [str(LS / "model" / "diag"), str(LS / "model" / "lab"), str(BLD), str(FSD), str(TT), str(CONS),
                       str(HERE)],
        "out": str(out)}))
    env = {**os.environ, **PORTABLE, "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.Popen([sys.executable, str(HERE / "cons_job.py"), str(LS / "model" / "lab" / "clone_lab.py"),
                             str(LAB), str(jp)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


def cmd_run(a):
    seeds = expand(a.seeds)
    todo = [(arm, s, m) for s in seeds for arm in a.arms.split(",") for m in a.modes.split(",")
            if not out_path(arm, s, m).exists()]
    running = []
    t0 = time.time()
    while todo or running:
        while todo and len(running) < a.workers:
            arm, s, m = todo.pop(0)
            running.append(((arm, s, m), job(arm, s, m), time.time()))
        time.sleep(2)
        for item in list(running):
            (arm, s, on), pr, ts = item  # on: the mode
            if pr.poll() is not None:
                running.remove(item)
                err = pr.stderr.read()
                ok = out_path(arm, s, on).exists() and json.loads(out_path(arm, s, on).read_text()).get("ok")
                print(f"{arm} s{s} {on} rc={pr.returncode} ok={ok} {time.time() - ts:.0f}s"
                      f" (elapsed {time.time() - t0:.0f}s)", flush=True)
                if not ok:
                    print(err[-2000:], flush=True)
                    if out_path(arm, s, on).exists():
                        print(json.loads(out_path(arm, s, on).read_text()).get("trace", "")[-2000:], flush=True)


def expand(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


# ------------------------------------------------------------------------------------------------ readouts
def crs_kept(rec):
    I, pre = rec["stats"]["instr"], rec["stats"]["pre"][f"{CRS}|course"]
    end = I[f"{CRS}|course|immediate"]["theta"]
    return {str(t): (I[f"{CRS}|course|delayed_{t}"]["theta"] - pre) / (end - pre) for t in LAGS}


def sg(rec):
    """part_b.sg_retained: the 1-week check score over the end-of-last-set score, all learners, at the reading
    design's scoring (first_success_stability.DES "T": battery_level.summ reads rec["stats"]["extras"]["T"])."""
    S = rec["stats"]["extras"]["T"]["summary"]
    out = {}
    for lab_, d, arm in (("massed", "B2SRC_M", "heavy_massed"), ("spaced", "B2SRC_S", "spaced")):
        out[lab_] = S[d][arm]["delayed_7|all"][0] / S[d][arm]["immediate|all"][0]
    return out


def mean_se(v):
    v = [float(x) for x in v]
    return {"mean": float(np.mean(v)), "se": float(np.std(v, ddof=1) / math.sqrt(len(v))), "per_seed": v}


def fit_distance(R):
    d = 0.0
    for k, (lo, hi) in SG.items():
        d += ((R["short_gap"][k]["mean"] - (lo + hi) / 2) / (hi - lo)) ** 2
    for t, (lo, hi) in LG.items():
        d += ((R["long_gap"][t]["mean"] - (lo + hi) / 2) / (hi - lo)) ** 2
    return d


def summarise(recs):
    lg = [crs_kept(r) for r in recs]
    sgs = [sg(r) for r in recs]
    R = {"long_gap": {t: mean_se([x[t] for x in lg]) for t in map(str, LAGS)},
         "short_gap": {k: mean_se([x[k] for x in sgs]) for k in SG}}
    R["fit_distance"] = fit_distance(R)
    R["lg_out"] = [t for t, (lo, hi) in LG.items() if not lo <= R["long_gap"][t]["mean"] <= hi]
    R["sg_out"] = [k for k, (lo, hi) in SG.items() if not lo <= R["short_gap"][k]["mean"] <= hi]
    return R


def cmd_table(a):
    """stored: the study's own records (= off, checked on every seed run off); on and last where every seed has run."""
    cons = json.loads((CONS / "out" / "consolidation.json").read_text())
    seeds = cons["seeds"]
    res, problems, checked = {}, [], []
    for arm in sorted({p.name for m in ("on", "last") if (JOBS / m).is_dir() for p in (JOBS / m).iterdir()}):
        R = {"stored": summarise([stored(arm, s) for s in seeds])}
        if abs(cons["arms"][arm]["fit_distance"][0] - R["stored"]["fit_distance"]) > 1e-9:
            problems.append(f"{arm}: recomputed fit_distance {R['stored']['fit_distance']} != shipped "
                            f"{cons['arms'][arm]['fit_distance'][0]}")
        for s in seeds:  # off must equal the stored record on every value read here
            if out_path(arm, s, "off").exists():
                o, st = json.loads(out_path(arm, s, "off").read_text()), stored(arm, s)
                d = max([abs(crs_kept(o)[t] - crs_kept(st)[t]) for t in map(str, LAGS)]
                        + [abs(sg(o)[k] - sg(st)[k]) for k in SG])
                checked.append(f"{arm} s{s}")
                if d > 1e-12:
                    problems.append(f"{arm} s{s}: off differs from the stored record by {d:.3g}")
        for m in ("on", "last"):
            if all(out_path(arm, s, m).exists() for s in seeds):
                recs = [json.loads(out_path(arm, s, m).read_text()) for s in seeds]
                assert all(r.get("ok") and r["stats"]["dayend"]["dayend_calls"] > 0 for r in recs), (arm, m)
                R[m] = summarise(recs)
                R[f"delta_{m}"] = {"long_gap": {t: R[m]["long_gap"][t]["mean"] - R["stored"]["long_gap"][t]["mean"]
                                                for t in R[m]["long_gap"]},
                                   "short_gap": {k: R[m]["short_gap"][k]["mean"] - R["stored"]["short_gap"][k]["mean"]
                                                 for k in SG},
                                   "fit_distance": R[m]["fit_distance"] - R["stored"]["fit_distance"]}
        R["shipped_verdict"] = cons["arms"][arm]["verdict"]
        res[arm] = R
    qual = [x for x in res if x not in ("BASE", "S7", "S15") and not cons["arms"][x]["fails"]]
    rank = {m: sorted((x for x in qual if m in res[x]), key=lambda x: res[x][m]["fit_distance"])
            for m in ("stored", "on", "last")}
    shipped_rank = sorted((x for x in cons["arms"] if cons["arms"][x]["fit_distance"] and not cons["arms"][x]["fails"]
                           and x != "BASE"), key=lambda x: cons["arms"][x]["fit_distance"][0])
    out = {"tree": cons["tree"], "seeds": seeds, "lab": str(LAB), "designs": list(KEEP), "arms": res,
           "tie_break_rank_among_arms_run": rank, "shipped_tie_break_rank_all_qualifying": shipped_rank,
           "off_checked": checked, "reproduction_problems": problems,
           "note": "on = the evaluator ends the design's last day and passes the school days to each check with their "
                   "day-end (dayend_instr.py); last = only the last day ended, then one decay_to; stored = the "
                   "study's own records (off reruns equal them). Only the retention readouts (course arm, short gap) "
                   "are rerun; A1, A2 and A5 are not (README)."}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "consolidation-dayend.json").write_text(json.dumps(out, indent=1))
    for arm, R in res.items():
        line = [arm]
        for m in ("stored", "on", "last"):
            if m in R:
                line.append(f"{m}: LG " + "/".join(f"{R[m]['long_gap'][t]['mean']:.4f}" for t in ("30", "90", "180", "365"))
                            + " SG " + "/".join(f"{R[m]['short_gap'][k]['mean']:.4f}" for k in SG)
                            + f" dist {R[m]['fit_distance']:.4f} out {R[m]['lg_out'] + R[m]['sg_out']}")
        print(" | ".join(line))
    print("rank", json.dumps(rank))
    print("off checked", checked, "problems", problems)
    return 1 if problems else 0


def cmd_battery(a):
    """BASE's battery at its source dose (the article's g = 0.26 for B2 and 0.07 for B8): part_b.judge's BL.score on
    the stored records and on the full-design records of each mode; off-full must reproduce the stored score."""
    for d in (LS / "model" / "diag", LS / "model" / "lab", BLD, FSD, TT):
        sys.path.insert(0, str(d))
    import known_answers as KA
    import battery_level as BL
    import first_success_stability as FS
    cons = json.loads((CONS / "out" / "consolidation.json").read_text())
    seeds = cons["seeds"]
    out = {"stored": BL.score(KA, [stored("BASE", s) for s in seeds], FS.DES)}
    problems = []
    for c in ("B2", "B8"):
        if abs(out["stored"][c]["g"] - cons["arms"]["BASE"]["battery"][c]["g"]) > 1e-12:
            problems.append(f"stored {c} g {out['stored'][c]['g']} != shipped {cons['arms']['BASE']['battery'][c]['g']}")
    for m in ("off-full", "on-full", "last-full"):
        have = [s for s in seeds if out_path("BASE", s, m).exists()]
        if m == "off-full":
            for s in have:
                o = BL.score(KA, [json.loads(out_path("BASE", s, m).read_text())], FS.DES)
                st = BL.score(KA, [stored("BASE", s)], FS.DES)
                if any(abs(o[c]["D"] - st[c]["D"]) > 1e-12 for c in st):
                    problems.append(f"off-full s{s} differs from the stored record")
            out["off_checked"] = have
        elif len(have) == len(seeds):
            out[m.removesuffix("-full")] = BL.score(KA, [json.loads(out_path("BASE", s, m).read_text()) for s in seeds],
                                                    FS.DES)
    keep = ("g", "g_95", "verdict")
    res = {"tree": cons["tree"], "seeds": seeds, "arm": "BASE",
           "rows": {c: {m: {k: out[m][c][k] for k in keep} for m in ("stored", "on", "last") if m in out}
                    for c in out["stored"]},
           "off_checked": out.get("off_checked", []), "reproduction_problems": problems}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "consolidation-battery-dayend.json").write_text(json.dumps(res, indent=1))
    for c in ("B2", "B8"):
        print(c, {m: (round(v["g"], 4), [round(x, 4) for x in v["g_95"]]) for m, v in res["rows"][c].items()})
    print("off checked", res["off_checked"], "problems", problems)
    return 1 if problems else 0


def cmd_base(a):
    """The 1.1.0 base (arm BASE) with the last practice day ended: course retention and the source-dose battery."""
    for d in (LS / "model" / "diag", LS / "model" / "lab", BLD, FSD, TT):
        sys.path.insert(0, str(d))
    import known_answers as KA
    import battery_level as BL
    import first_success_stability as FS
    cons = json.loads((CONS / "out" / "consolidation.json").read_text())
    seeds = cons["seeds"]
    problems = []
    st = [stored("BASE", s) for s in seeds]
    for s in seeds:
        if not (out_path("BASE", s, "off-full").exists() and out_path("BASE", s, "last-full").exists()):
            problems.append(f"seed {s}: a job record is missing")
    if problems:
        print(problems)
        return 1
    off = [json.loads(out_path("BASE", s, "off-full").read_text()) for s in seeds]
    last = [json.loads(out_path("BASE", s, "last-full").read_text()) for s in seeds]
    assert all(r.get("ok") and r["stats"]["dayend"]["dayend_calls"] > 0 for r in last)
    for s, o, r in zip(seeds, off, st):
        d = max([abs(crs_kept(o)[t] - crs_kept(r)[t]) for t in map(str, LAGS)]
                + [abs(sg(o)[k] - sg(r)[k]) for k in SG])
        bo, br = BL.score(KA, [o], FS.DES), BL.score(KA, [r], FS.DES)
        d = max([d] + [abs(bo[c]["D"] - br[c]["D"]) for c in br])
        if d > 1e-12:
            problems.append(f"off-full s{s} differs from the stored record by {d:.3g}")
    keep = ("g", "g_95", "verdict")
    res = {"tree": cons["tree"], "seeds": seeds, "arm": "BASE", "mode": "last",
           "reproduction_problems": problems}
    res["course_kept"] = {m: {t: mean_se([crs_kept(r)[t] for r in recs]) for t in map(str, LAGS)}
                          for m, recs in (("stored", st), ("last", last))}
    bs, bl = BL.score(KA, st, FS.DES), BL.score(KA, last, FS.DES)
    res["battery"] = {c: {"stored": {k: bs[c][k] for k in keep}, "last": {k: bl[c][k] for k in keep}} for c in ("B2", "B8")}
    for c in ("B2", "B8"):
        if abs(bs[c]["g"] - cons["arms"]["BASE"]["battery"][c]["g"]) > 1e-12:
            problems.append(f"stored {c} g differs from the shipped consolidation.json")
    res["note"] = ("last: LearnerSim e412139 with the last practice day ended before each delayed check (dayend_instr.py, "
                   "mode last; what LearnerSim 1.2.0's world.end_of_day applies), every design, seeds 456-465; stored: "
                   "the study's own records, which every off-full rerun equals (checked). Rounded nowhere.")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "consolidation-base-dayend.json").write_text(json.dumps(res, indent=1))
    for m in ("stored", "last"):
        print(m, "kept", "/".join(f"{res['course_kept'][m][t]['mean']:.4f}" for t in ("30", "90", "180", "365")))
    for c in ("B2", "B8"):
        print(c, {m: (round(v["g"], 4), [round(x, 4) for x in v["g_95"]]) for m, v in res["battery"][c].items()})
    print("problems", problems)
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--arms", required=True)
    r.add_argument("--seeds", default="456-465")
    r.add_argument("--workers", type=int, default=2)
    r.add_argument("--modes", default="off,on")
    sub.add_parser("table")
    sub.add_parser("battery")
    sub.add_parser("base")
    a = ap.parse_args()
    sys.exit({"run": cmd_run, "table": cmd_table, "battery": cmd_battery, "base": cmd_base}[a.cmd](a))


if __name__ == "__main__":
    main()
