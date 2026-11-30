"""
Decision R0604 (21 Nov 2026): two settings re-read on the V1 RELEASE BASE. The V1 quitting-curve test (R0601,
diag/v1_quit_curve.py) and row 262's FAM_HALF_X test (R0592, diag/row262_fam_half.py) ran against world defaults by
mistake; V1 ships the release base. This script re-reads both against it. DEVELOPMENT EVIDENCE ON SPENT SEEDS (R0155):
nothing here is a registration and no default is changed by it. This docstring is the pass rule; it was committed
alone, before any run.

THE RELEASE BASE (REL; R0538, R0804): Vbc + G9_R102 1 + OCC_SD .32 = {G9 1, G9_F1_SESS 4, G9_F1_RTRACE True, G9_R102 1,
OCC_SD 0.32}, set at runtime as diag/row115_eval_defaults.py (docstring l. 23, REL_SET) and diag/row239_occ_sd.py (REL,
P32) set it; HEAD's other defaults (QUIT_CURVE 0, FAM_HALF_X 3, FACT_FIX 0, ELIM_NO_CORRECT 1). For patterns.main the
constants travel in OVERRIDE (world.apply_overrides, at world's import, so every importer sees them) on top of
discrimination_v2.BASE_OV, as the two templates did; each job asserts every REL constant and the arm's constant on the
imported module, and records QUIT_CURVE, FAM_HALF_X and FACT_FIX. For the clone-lab readouts (known answers, design
advice) they are the spec's `set` (clone_lab._apply_spec / row 108's install), as rows 115 and 239 did.

ARMS, all on REL, seeds 0-9 paired (patterns.main, written to V1R_SCRATCH/runs):
  base  REL. No release-base runs exist on disk, so they are run here, by this script, on this tree.
  qc2   REL + QUIT_CURVE 2 (R0601; QC_GAMMA .433, QC_KSTEP .181, QC_T0 6 at their defaults).
  fam1  REL + FAM_HALF_X 1 (row 262, R0592).
FACT_FIX stays 0 throughout (another session owns it).

CODE CHECK (row 262 Amendment 1's rule). Every base and arm run carries discrimination_v2._code_now(); the fingerprints
must agree on every module both list, world.py and patterns.py must be among them, and a module listed by one only must
be harness (clean_switches.py, diag/*, lab/*), recorded. All three arms run from this one script, so they are expected
identical. R0 of the quitting test (reproducing a stored base) does not apply: there is no stored release base; the per
job constant assertions stand in for it.

ARM 1, QUIT_CURVE 2. The pass rule is diag/v1_quit_curve.py's, with REL in place of world defaults:
  P0 EXPRESSES. QUIT_CURVE == 2 asserted per job; on seed 0 at least one of PS1_spin, PS2_quit, PS2_share,
     quit_day_share, V8E4_quit_day_share, AT3_quit, V8E2_EVC3_value_quit differs from base. Else INERT, stop.
  VERDICTS. Every targets.yaml target with role tuned or held-out and a band [lo, hi]: IN if lo <= mean over seeds 0-9
     <= hi, else OUT; non-finite or missing on any seed: NOT COMPUTABLE (listed). IN -> OUT is a HARM, OUT -> IN a GAIN.
     EDGE (base or arm mean within one seed SE of the nearest edge) is labelled and still counts. Each flip with its
     direction (sign of arm minus base) and whether it moved toward or away from the band.
  KNOWN ANSWERS. clone_lab Readout.ka() (N 400, diag/known_answers.SPECS), seeds 0-9, spec REL {"set": REL} on head/
     against qc2 {"set": REL + QUIT_CURVE 2} on edit/ of a clone frozen at this commit with no edits; clone_lab.
     ka_compare. Each contrast's verdict is known_answers' own. PASS -> not PASS (B6's composite and reported-only B1_0d
     included) is a HARM; not PASS -> PASS a GAIN; any other verdict or sign change reported; NOT EXPRESSIBLE reported.
  DESIGN ADVICE (reported, not a criterion). Row 108's readout (row108_advice.eva_readout, N 400) with harness
     evaluate.R58_DESIGN_FIX True, REL_df = REL against qc2_df = REL + QUIT_CURVE 2, all 31 spent seeds (0-31 less 12),
     paired; row108_advice.summarise labels for E1, E2, E3, E6, E7, E9; every label that differs listed; row 210's
     quitting share (E1 - E2) / E1 on each. Floor as the template: F0 null (head/ REL_df equals edit/ REL_df, digest and
     stats, seed 0); F2 plant (qc2_df + R55_WE 2 against qc2_df, seeds 0-7: E6's paired change + at 3 SE, E1, E2, E3, E9
     equal per seed); F3 resolution (row108_advice.floor_f3 on qc2_df); F4 the switch takes (E4 differs on every seed).
     If F0 or F2 fails: FLOOR FAIL: NOT READ.
  READ AND REPORTED: every patterns.main statistic whose paired change is >= 3 base SDs, with sign and role.
  DECISION. No HARM (no target IN -> OUT, no KA PASS -> not PASS): "ADOPT FOR V1". Any HARM: "BRING TO DAVID", each harm
     with its direction.

ARM 2, FAM_HALF_X 1. The pass rule is diag/row262_fam_half.py's, with REL in place of world defaults:
  P0 EXPRESSES. FAM_HALF_X == 1.0 asserted per job; on seed 0 at least one of LA_diff, LB_ratio, H1_bottom,
     P8_pre_post, G3_value differs from base. Else INERT, stop.
  VERDICT. As arm 1's VERDICTS (same bands, same seeds, EDGE labelled and counting). A flip either way is a flip; an
     IN -> OUT flip is reported as a HARM and OUT -> IN as a GAIN, with direction.
  DECISION. 0 flips: "KEEP 3 AND DISCLOSE". >= 1 flip: "BRING TO DAVID", each flip with its direction.
  READ AND REPORTED: statistics moving >= 3 base SDs, with sign and role.

FACT_FIX DEPENDENCE (reported, decides nothing). FACT_FIX 1 changes the fact engine only (world.fact_recall_p,
fact_update_stability). In patterns.main the one caller is p9_testing, so P9_testing, P9_recall_tested and
P9_recall_restudied are FACT-ENGINE keys; in the battery, a contrast whose design compiles to engine "facts" is
FACT-ENGINE; in the advice, none of E1, E2, E3, E6, E7, E9 (E10 is the fact readout and is not read). Every flip, KA
change and label change is marked FACT-ENGINE or not; a non-fact one cannot move with FACT_FIX by construction, a
fact one could.

AMENDMENT 1 (22 Nov, after the 30 patterns.main runs and before any result was read; the lab stage stopped at clone_lab's
own assertion). clone_lab runs only spec base ({}) on head/ ("an edit's flags do not exist there"). The clone is frozen
with no edits, so head/ and edit/ are byte copies: the known-answer battery reads REL on edit/ against qc2 on edit/
(paired by seed, clone_lab.ka_compare as before), and F0 is the template's own null, head/ base {} against edit/ base {}
(digest and stats, seed 0), which is what shows the two trees agree. A harness import-order fix (ka_compare imported
after the lab path is set) went in with this amendment. Nothing else changes.

Rounded once, from the unrounded means. Raw runs live in V1R_SCRATCH and are deleted once the report is written;
aggregates go to out/v1-release-base-reread/ (result.json, ka.json).

    V1R_SCRATCH=<dir> V1R_WORKERS=2 python3 diag/v1_release_base_reread.py run    # resumable
    python3 diag/v1_release_base_reread.py job <seed> <base|qc2|fam1>             # one patterns.main run
    V1R_SCRATCH=<dir> python3 diag/v1_release_base_reread.py report
"""
from __future__ import annotations

import contextlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
HERE = Path(__file__).resolve().parent
WM = HERE.parent
sys.path.insert(0, str(WM))
OUT = WM / "out" / "v1-release-base-reread"
SEEDS = list(range(10))
EVS_SEEDS = sorted(set(range(32)) - {12})
PLANT_SEEDS = list(range(8))
REL = {"G9": 1, "G9_F1_SESS": 4, "G9_F1_RTRACE": True, "G9_R102": 1, "OCC_SD": 0.32}
ARMS = {"base": {}, "qc2": {"QUIT_CURVE": 2}, "fam1": {"FAM_HALF_X": 1.0}}
QUIT_KEYS = ("PS1_spin", "PS2_quit", "PS2_share", "quit_day_share", "V8E4_quit_day_share", "AT3_quit",
             "V8E2_EVC3_value_quit")
FAM_KEYS = ("LA_diff", "LB_ratio", "H1_bottom", "P8_pre_post", "G3_value")
FACT_KEYS = ("P9_testing", "P9_recall_tested", "P9_recall_restudied")
ADVICE = ["E1", "E2", "E3", "E6", "E7", "E9"]
K = 3.0
DF = {"evaluate.R58_DESIGN_FIX": True}
PYPATH = [str(HERE), str(WM / "lab")]


def _scr():
    s = os.environ.get("V1R_SCRATCH")
    assert s, "set V1R_SCRATCH"
    return Path(s)


# ------------------------------------------------------------------------------------------------ patterns.main
def job(seed, arm):
    import discrimination_v2 as D
    seed = int(seed)
    assert seed in D.SPENT_DEV, seed
    assert arm in ARMS, arm
    os.chdir(WM)
    ov = {**REL, **ARMS[arm]}
    os.environ["OVERRIDE"] = ",".join([D.BASE_OV] + [f"{k}={v}" for k, v in ov.items()])
    os.environ["TAG"] = f"v1r-{arm}"
    t0 = time.time()
    import world as W
    for k, v in ov.items():
        assert getattr(W, k) == v and type(getattr(W, k)) is type(v), (k, getattr(W, k))
    assert W.QUIT_CURVE == ARMS[arm].get("QUIT_CURVE", 0) and W.FAM_HALF_X == ARMS[arm].get("FAM_HALF_X", 3.0)
    assert W.FACT_FIX == 0
    import patterns as P
    sys.argv = ["patterns.py", "--seed", str(seed)]
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
        P.main()
    f = WM / "out" / f"patterns-{P.VERSION}-seed{seed}.json"
    d = json.loads(f.read_text())
    f.unlink()
    runs = _scr() / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    tmp = runs / f"{arm}-seed{seed}.tmp"
    tmp.write_text(json.dumps({"arm": arm, "seed": seed, "override": os.environ["OVERRIDE"], "code": D._code_now(),
                               "consts": {k: getattr(W, k) for k in list(REL) + ["QUIT_CURVE", "FAM_HALF_X",
                                                                                 "FACT_FIX"]},
                               "seconds": round(time.time() - t0, 1), "stats": d["stats"]}, default=float))
    tmp.replace(runs / f"{arm}-seed{seed}.json")


def _patterns_stage(workers):
    runs = _scr() / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    todo = [(a, s) for s in SEEDS for a in ARMS]
    todo = [t for t in todo if not (runs / f"{t[0]}-seed{t[1]}.json").exists()]
    live = []
    while todo or live:
        while todo and len(live) < workers:
            a, s = todo.pop(0)
            log = open(runs / f"{a}-seed{s}.log", "w")
            live.append((subprocess.Popen(["nice", "-n", "15", sys.executable, __file__, "job", str(s), a], cwd=WM,
                                          stdout=log, stderr=subprocess.STDOUT), a, s))
            print(f"start {a} {s}", flush=True)
        time.sleep(5)
        for p, a, s in list(live):
            if p.poll() is not None:
                live.remove((p, a, s))
                print(f"done {a} {s} rc={p.returncode}", flush=True)


# ------------------------------------------------------------------------------------------------ clone lab (EVS, KA)
def _lab():
    sys.path.insert(0, str(WM / "lab"))
    from clone_lab import Lab, Readout
    lab = Lab(_scr() / "lab", keep=False)
    if not lab.meta_path.exists():
        lab.freeze()
    qc = {**REL, "QUIT_CURVE": 2}
    lab.add_spec("REL", {"set": dict(REL)})
    lab.add_spec("qc2", {"set": dict(qc)})
    lab.add_spec("REL_df", {"set": dict(REL), "harness": dict(DF)})
    lab.add_spec("qc2_df", {"set": dict(qc), "harness": dict(DF)})
    lab.add_spec("qc2_df_55", {"set": {**qc, "R55_WE": 2}, "harness": dict(DF)})
    return lab, Readout


def _evs(Readout):
    return Readout.custom("row108_advice:eva_readout", {}, name="evs-n400")


def _lab_stage(workers):
    lab, Readout = _lab()
    from clone_lab import ka_compare
    RD = _evs(Readout)
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "ka.json").exists():
        h = lab.known_answers("REL", "edit", SEEDS, Readout.ka(), workers=workers, nice=15)  # Amendment 1
        e = lab.known_answers("qc2", "edit", SEEDS, Readout.ka(), workers=workers, nice=15)
        ka = ka_compare(h, e)
        ka.update({"spec": "qc2 (edit) against REL (edit), Amendment 1", "commit": lab.meta["commit"],
                   "label": "development evidence on spent seeds (R0155)"})
        (OUT / "ka.json").write_text(json.dumps(ka, indent=1, default=float) + "\n")
    stages = [[lab.job(RD, t, "base", 0, pythonpath=PYPATH) for t in ("head", "edit")],  # F0, Amendment 1
              [lab.job(RD, "edit", sp, s, pythonpath=PYPATH) for sp in ("qc2_df", "qc2_df_55") for s in PLANT_SEEDS],
              [lab.job(RD, "edit", sp, s, pythonpath=PYPATH) for sp in ("REL_df", "qc2_df") for s in EVS_SEEDS]]
    for jobs in stages:
        r = lab.run(jobs, workers=workers, nice=15)
        assert not r.get("failed"), r.get("failed")


def run(workers=2):
    _patterns_stage(workers)
    _lab_stage(workers)
    print("all runs done; run report", flush=True)


# ------------------------------------------------------------------------------------------------ report
def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _mse(runs, k):
    v = [runs[s]["stats"].get(k) for s in SEEDS]
    if not all(_num(x) for x in v):
        return None
    m = sum(v) / len(v)
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
    return m, sd / math.sqrt(len(v)), sd


def _code_check(B, A):
    cb = {json.dumps(r["code"], sort_keys=True) for r in B.values()}
    ca = {json.dumps(r["code"], sort_keys=True) for r in A.values()}
    assert len(cb) == 1 and len(ca) == 1, "base or arm runs come from more than one code version"
    fb, fa = json.loads(cb.pop()), json.loads(ca.pop())
    shared = set(fb) & set(fa)
    assert {"world.py", "patterns.py"} <= shared, "world.py or patterns.py missing from a fingerprint"
    assert all(fb[f] == fa[f] for f in shared), "a shared module differs between base and arm"
    only = sorted(set(fb) ^ set(fa))
    assert all(f == "clean_switches.py" or f.startswith(("diag/", "lab/")) for f in only), \
        f"non-harness modules in one fingerprint only: {only}"
    return {f: fb[f] for f in sorted(shared)}, only


def _targets(B, A, ents):
    roles = {e["key"]: e.get("role") for e in ents}
    verdicts, harms, gains, nc = {}, [], [], []
    for e in ents:
        if e.get("role") not in ("tuned", "held-out") or not isinstance(e.get("band"), list):
            continue
        k, (lo, hi) = e["key"], e["band"]
        b, a = _mse(B, k), _mse(A, k)
        if b is None or a is None:
            verdicts[k] = {"role": e["role"], "verdict": "NOT COMPUTABLE", "base_ok": b is not None,
                           "arm_ok": a is not None}
            nc.append(k)
            continue
        vin = lambda m: lo <= m <= hi
        dist = lambda m: 0.0 if vin(m) else min(abs(m - lo), abs(m - hi))
        edge = lambda m, se: min(abs(m - lo), abs(m - hi)) <= se
        r = {"role": e["role"], "band": [lo, hi], "base": b[0], "base_se": b[1], "arm": a[0], "arm_se": a[1],
             "change": a[0] - b[0], "sign": "+" if a[0] > b[0] else ("-" if a[0] < b[0] else "0"),
             "base_in": vin(b[0]), "arm_in": vin(a[0]),
             "toward_band": dist(a[0]) < dist(b[0]), "away_from_band": dist(a[0]) > dist(b[0]),
             "fact_engine": k in FACT_KEYS}
        r["flip"] = r["base_in"] != r["arm_in"]
        r["edge"] = r["flip"] and (edge(b[0], b[1]) or edge(a[0], a[1]))
        verdicts[k] = r
        if r["flip"]:
            (harms if r["base_in"] else gains).append(k)
    moved = {}
    for k in sorted(set(B[0]["stats"]) & set(A[0]["stats"])):
        b, a = _mse(B, k), _mse(A, k)
        if b is None or a is None or b[2] == 0:
            continue
        diffs = [A[s]["stats"][k] - B[s]["stats"][k] for s in SEEDS]
        z = (sum(diffs) / len(diffs)) / b[2]
        if abs(z) >= K:
            moved[k] = {"role": roles.get(k, "unregistered"), "z_base_sd": z, "base": b[0], "arm": a[0],
                        "sign": "+" if z > 0 else "-", "fact_engine": k in FACT_KEYS}
    flips = {k: {f: verdicts[k][f] for f in ("role", "band", "base", "arm", "change", "sign", "toward_band",
                                             "away_from_band", "edge", "fact_engine")}
             | {"kind": "HARM (IN -> OUT)" if k in harms else "GAIN (OUT -> IN)"} for k in harms + gains}
    return {"verdicts": verdicts, "target_harms": harms, "target_gains": gains, "flips": flips, "not_computable": nc,
            "edge_flips": [k for k in harms + gains if verdicts[k]["edge"]], "moved_3sd": moved,
            "n_in_both": sum(1 for r in verdicts.values() if r.get("base_in") and r.get("arm_in"))}


def _fact_contrasts(ka):
    """Battery contrasts whose design compiles to the fact engine (FACT_FIX could move them)."""
    sys.path[:0] = [str(WM / "evaluator"), str(WM / "lab"), str(HERE)]
    from clone_lab import known_answers_module
    import compile as C
    KA = known_answers_module()
    levers = C.load_levers()
    facts = {k for k, v in KA.SPECS.items() if C.compile_design(v, levers)["engine"] == "facts"}
    design_of = {c[0]: c[1] for c in KA.CONTRASTS}
    return sorted(cid for cid in ka["rows"] if design_of.get(cid) in facts), sorted(facts)


def report():
    import yaml
    runs = _scr() / "runs"
    R = {a: {s: json.loads((runs / f"{a}-seed{s}.json").read_text()) for s in SEEDS} for a in ARMS}
    for a, rr in R.items():
        for r in rr.values():
            assert r["consts"]["FACT_FIX"] == 0 and all(r["consts"][k] == v for k, v in REL.items()), (a, r["consts"])
    assert all(r["consts"]["QUIT_CURVE"] == 2 for r in R["qc2"].values())
    assert all(r["consts"]["FAM_HALF_X"] == 1.0 for r in R["fam1"].values())
    B = R["base"]
    ents = yaml.safe_load((WM / "targets.yaml").read_text())["entries"]
    res = {"design": "diag/v1_release_base_reread.py docstring (pass rule committed before any run)",
           "label": "development evidence on spent seeds (R0155)", "seeds": SEEDS, "release_base": REL,
           "fact_fix": 0, "base_seconds_mean": sum(r["seconds"] for r in B.values()) / len(B)}
    OUT.mkdir(parents=True, exist_ok=True)

    # ---- arm 1: QUIT_CURVE 2
    A = R["qc2"]
    code, only = _code_check(B, A)
    q = {"code": code, "harness_only": only}
    b0, a0 = B[0]["stats"], A[0]["stats"]
    q["P0"] = {"quit_keys": {k: {"base": b0.get(k), "arm": a0.get(k)} for k in QUIT_KEYS},
               "expresses": any(b0.get(k) != a0.get(k) for k in QUIT_KEYS)}
    if not q["P0"]["expresses"]:
        q["decision"] = "INERT"
    else:
        q.update(_targets(B, A, ents))
        ka = json.loads((OUT / "ka.json").read_text())
        fact_c, fact_designs = _fact_contrasts(ka)
        ka_h, ka_g, ka_other = [], [], {}
        for cid, r in ka["rows"].items():
            hv, ev = r.get("head_verdict", r.get("head")), r.get("edit_verdict", r.get("edit"))
            if hv == "PASS" and ev != "PASS":
                ka_h.append(cid)
            elif hv != "PASS" and ev == "PASS":
                ka_g.append(cid)
            elif hv != ev or r.get("head_sign") != r.get("edit_sign"):
                ka_other[cid] = {"base": hv, "arm": ev, "base_sign": r.get("head_sign"),
                                 "arm_sign": r.get("edit_sign")}
        for cid in ("B6",):
            hb, eb = ka["head"]["contrasts"].get(cid), ka["edit"]["contrasts"].get(cid)
            if hb and eb and hb.get("verdict") == "PASS" and eb.get("verdict") != "PASS" and cid not in ka_h:
                ka_h.append(cid)
        q["known_answers"] = {"harms": ka_h, "gains": ka_g, "other_changes": ka_other,
                              "fact_engine_contrasts": fact_c, "fact_engine_designs": fact_designs,
                              "rows": {c: {k: r.get(k) for k in ("head_verdict", "edit_verdict", "head_sign",
                                                                 "edit_sign", "head_g", "edit_g", "change_D",
                                                                 "identical")} for c, r in ka["rows"].items()}}
        q["design_advice"] = _advice()
        q["decision"] = "ADOPT FOR V1" if not (q["target_harms"] + ka_h) else "BRING TO DAVID"
    res["quit_curve_2"] = q

    # ---- arm 2: FAM_HALF_X 1
    A = R["fam1"]
    code, only = _code_check(B, A)
    f = {"code_equal_to_arm1": code == res["quit_curve_2"]["code"], "harness_only": only}
    a0 = A[0]["stats"]
    f["P0"] = {"named": {k: {"base": b0.get(k), "arm": a0.get(k)} for k in FAM_KEYS},
               "expresses": any(b0.get(k) != a0.get(k) for k in FAM_KEYS)}
    if not f["P0"]["expresses"]:
        f["decision"] = "INERT"
    else:
        f.update(_targets(B, A, ents))
        f["decision"] = "KEEP 3 AND DISCLOSE" if not f["flips"] else "BRING TO DAVID"
    res["fam_half_x_1"] = f
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    for nm, r in (("QUIT_CURVE 2", res["quit_curve_2"]), ("FAM_HALF_X 1", f)):
        print(nm, r["decision"], "flips:", {k: (v["kind"], v["sign"], v["base"], v["arm"]) for k, v in
                                            r.get("flips", {}).items()}, "moved:", len(r.get("moved_3sd", {})))
    print("KA harms", res["quit_curve_2"].get("known_answers", {}).get("harms"),
          "advice changed", res["quit_curve_2"].get("design_advice", {}).get("changed"))


def _advice():
    import numpy as np
    import row108_advice as R8
    from clone_lab import paired_sign
    lab, Readout = _lab()
    RD = _evs(Readout)
    h0 = lab.load(RD, "head", "base", [0], strict=True)  # Amendment 1
    e0 = lab.load(RD, "edit", "base", [0], strict=True)
    F0 = bool(h0 and e0 and h0[0]["digest"] == e0[0]["digest"] and h0[0]["stats"] == e0[0]["stats"])

    def ld(sp, seeds):
        r = sorted(lab.load(RD, "edit", sp, seeds, strict=True), key=lambda x: x["seed"])
        assert [x["seed"] for x in r] == list(seeds), (sp, len(r))
        return r
    p0, p1 = ld("qc2_df", PLANT_SEEDS), ld("qc2_df_55", PLANT_SEEDS)
    ch = paired_sign([b["stats"]["E"]["E6"] - a["stats"]["E"]["E6"] for a, b in zip(p0, p1)], k=K)
    same = {e: all(a["stats"]["E"][e] == b["stats"]["E"][e] for a, b in zip(p0, p1)) for e in ("E1", "E2", "E3", "E9")}
    F2 = {"E6_change": ch, "unmoved_bit_identical": same, "pass": ch["sign"] == "+" and all(same.values())}
    base, arm = ld("REL_df", EVS_SEEDS), ld("qc2_df", EVS_SEEDS)
    F4 = {"E4_differs_every_seed": all(a["stats"]["E"]["E4"] != b["stats"]["E"]["E4"] for a, b in zip(base, arm)),
          "E4_base": float(np.mean([r["stats"]["E"]["E4"] for r in base])),
          "E4_arm": float(np.mean([r["stats"]["E"]["E4"] for r in arm]))}
    F3 = {c: R8.floor_f3([r["stats"]["comp"][c]["g"] for r in arm]) for c in R8.ROW}
    out = {"seeds": EVS_SEEDS, "harness": DF, "fact_engine": [],
           "floor": {"F0_null": F0, "F2_plant_R55": F2, "F3_resolution": F3, "F4_switch_takes": F4}}
    if not (F0 and F2["pass"]):
        out["verdict"] = "FLOOR FAIL: NOT READ"
        return out
    comps = {}
    for nm, recs in (("base", base), ("arm", arm)):
        comps[nm] = {}
        for c in ADVICE:
            s = R8.summarise([r["stats"]["comp"][c]["g"] for r in recs], [r["stats"]["comp"][c]["d"] for r in recs])
            comps[nm][c] = {k: s[k] for k in ("g", "se_g", "d", "se_d", "P_plus")} | {"label": s["primary"]["label"],
                                                                                      "I3": s["primary"]["I3"]}
    changed = {c: {"base": comps["base"][c]["label"], "arm": comps["arm"][c]["label"]} for c in ADVICE
               if comps["base"][c]["label"] != comps["arm"][c]["label"]}
    for c in ADVICE:
        if c in R8.ROW and not F3[c]["pass"]:
            comps["arm"][c]["note"] = "F3 fails: PLANT TOO SMALL AT THIS MARGIN (the label is not settled advice)"
    share = {}
    for nm, recs in (("base", base), ("arm", arm)):
        e1 = np.array([r["stats"]["E"]["E1"] for r in recs])
        e2 = np.array([r["stats"]["E"]["E2"] for r in recs])
        share[nm] = {"E1": paired_sign(e1, k=K), "E2": paired_sign(e2, k=K), "E1_minus_E2": paired_sign(e1 - e2, k=K),
                     "share": float((e1.mean() - e2.mean()) / e1.mean())}
    out.update({"comparisons": comps, "changed": changed, "row210_share": share, "verdict": "FLOOR PASS; READ"})
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    {"run": lambda: run(int(os.environ.get("V1R_WORKERS", "2"))),
     "job": lambda: job(sys.argv[2], sys.argv[3]),
     "report": report}[cmd]()
