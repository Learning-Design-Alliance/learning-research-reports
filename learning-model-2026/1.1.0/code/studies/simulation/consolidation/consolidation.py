"""
Consolidation: which labile-to-durable transfer rule lets the LearnerSim release base keep a sourced share of taught gain
at long gaps without breaking the short-gap targets (7 Dec 2026). This docstring is the registration.

WHY. On the release base (G9 5, M1, G9_M1_S1 33.6 d) a lesson's gain sits almost entirely in G9's labile trace
(context-forgetting phase 2: seed 430, theta .421 at the end against .161 before, a labile trace of .258), and the base
keeps about 1% of taught gain at 180 d (two-trace-memory Part A: the one-lesson B6 arm keeps .47 / .12 / -.01 / -.04 at
30 / 90 / 180 / 365 d). Two-trace-memory Part B adopted CHAIN (G9_TT 1, mu .03, S1 7 d) on fresh seeds 442-451; its
LearnerSim pull request (#437, draft) is held by the release session until the retention step is diagnosed (every memory
arm, the release base included, fails the 1d-referenced pooled band at 7 d and 14 d; curriculum composition). This
study asks the consolidation question directly, with rules that Part B did not test, and reads every rule (CHAIN, SPLIT
and C6 as named rivals) against one rule that adds the 1d-referenced band.

TREE. LearnerSim branch `consolidation` (pushed, public): main 948b067 + the two-trace switches (9e35ed7, off by
default) + commits fc2edf9 (adds G9_CONS) and e412139 (SLEEP moves only the still-retrievable trace; DESIGN
HISTORY). Default byte-identical at e412139: fast tier RULE, BASE c6e49e9e1f3fa037, IDENTITY 458 scalars exact, PLANTS,
TARGETS 17/17; constants_registry --check 0 problems; checks/test_g9_cons.py 19/0, among them a check that no rule lets
a lesson's kept share rise without practice. Every G9_CONS rule moves an amount T of LATENT labile strength out of G into the durable part (theta - G x ret),
so theta rises by T x (1 - ret) and a later retrieval restores G - T: strength is conserved at full retrievability.
  SL  (G9_CONS 1) SLEEP: each calendar night j, T = K G ret_j (a share of the still-retrievable labile trace per night;
      the standard systems-consolidation account, Rasch & Born 2013: reactivation of recently encoded traces).
  RT  (G9_CONS 2) RETR: at the first successful retrieval of a (learner, component) on a calendar day T = K G
      (testing-effect consolidation: Antony, Ferreira, Norman & Wimber 2017; Roediger & Karpicke 2006).
  DG  (G9_CONS 3) DOL: of each labile fall F = G (ret before - ret after), T = min(1, K theta / limit) F (transfer
      scaled by degree of learning: Semb & Ellis 1994 pp. 273-275, Bahrick 1984 p. 23, as the methods review records).
  CC  (G9_CONS 4) CHAINC: of each labile fall, T = min(1, K S) F (CHAIN's share, conserving bookkeeping).
  Rivals through the two-trace switches (tree 9e35ed7, unchanged): CHAIN (G9_TT 1, G9_TT_MU), SPLIT (G9_TT 2,
  G9_TT_RHO) and C6 (G9_DL 1, G9_DL_PHI, gap 14 d). CHAIN keeps G whole when it keeps a share of a fall, so a retrieval
  after a fall restores G on top of the kept share (a driven check at mu .03: one lesson to theta .601 from .101, 30 d
  on .534, then one success: .790, above the lesson's own top). CC is CHAIN without that; CHAIN against CC is reported.

ARMS. BASE (the release base, no override). The registered grid: GRID below, chosen on spent seeds 0-2 (DESIGN HISTORY),
named S<s1>-<code><K>. Each arm sets G9_M1_S1 to s1 (33.6 is world.py's 33.6053, no override). RIVALS below: Part B's
three qualifying arms and its best SPLIT arm, re-read on these seeds under this rule.

BATTERY, SHORT GAP, LONG GAP. Part B's readouts unchanged (part_b.py, imported: battery at its source level with this
study's own per-seed dose (out/dose.json, made at BASE from the reference arms' first-check levels only), Rohrer & Taylor
2007's short gap, the seven-week course arm). Bands as Part B (re-checked against the primary text, README "Sources"):
  short gap  massed [.34, .86], spaced [.66, 1.00]   Rohrer & Taylor 2007 Exp 1, p. 489 (82% -> 49%, 83% -> 74%)
  long gap   90 d [.53, .86], 180 d [.49, .81], 365 d [.42, .70]   Semb & Ellis 1994 Table 2 p. 265, pretest-adjusted
  The course arm's gain kept at 30 d is reported beside the rule, no verdict: Table 2's 5-week entries are two studies
  (.805 Dishner; .59 Roberts), too few for a band. Custers 2010 (p. 116: "70% retention after an RI of one year can be
  considered the modal retention value"; p. 122: around 70% after one year, 40-50% after two) corroborates the 365 d
  upper edge and sets no band. The one-lesson B6 arm's gain kept at 30/90/180/365 d (context-forgetting's 1%) is reported
  beside the rule, no verdict: a massed lesson is not what the course sources measured.
THE 1d-REFERENCED BAND (A5). One world per (arm, seed): world.build(seed) at its default size, a full school year, the
  log's short-item answers, retention_ref.curve(..., ref="1d", B=200) exactly as two-trace-memory/retention_arms.py
  (reused), on BAND_SEEDS (the first eight reading seeds). D_arm(b) = the mean over seeds; bins 3d, 7d, 14d, 30d (60d
  reported). excess(b) = distance of D_arm(b) outside bands-1d.json's pooled band at b (0 inside).
  A5 passes when, at every bin 3d-30d, excess_arm(b) <= excess_BASE(b) + 2 x SE of the paired (by seed) difference
  D_arm - D_BASE. The release base fails the band itself at 7d and 14d (curriculum composition, not memory), so the
  rule is "no worse than the base"; each arm's own band verdict is printed beside it:
  "RETENTION PASS: <arm> ON pooled (1d-referenced)" | "RETENTION FAIL: <arm> ON pooled (1d-referenced) AT <bins>".

ADOPTION RULE (registered before any fresh seed is read). For each arm (rivals included), paired by seed against BASE:
  A1 B2 in band with the right sign (Part B's), A2 no battery row worse beyond 2 paired SE (B8 among them), A3 short gap
  in band, A4 long gap in range at 90, 180 and 365 d, A5 the 1d-referenced band no worse than BASE; LEVEL met at the
  arm and at BASE (Part B's). Several qualify: Part B's tie-break (summed squared band-normalised distance of the five
  retention readouts from their band midpoints, then B2's g nearest .62).
VERDICTS (registered strings):
  ADOPT-<arm>  "<arm>: ADOPT (B2 IN BAND, NO ROW WORSE, SHORT GAP IN BAND, LONG GAP IN RANGE, 1D BAND NO WORSE)" |
               "<arm>: NOT ADOPTED (<each failing condition: level not met; A1 B2 not in band; A2 worse: <rows>; A3 short
               gap out of band: <massed, spaced>; A4 long gap out of range at <lags>; A5 1d band worse at <bins>>)"
  STUDY        "CONSOLIDATION: ADOPT <arm>" | "CONSOLIDATION: NO RULE QUALIFIES (A1 fails at <arms>; ...)" |
               "CONSOLIDATION: FLOOR FAIL: NOT READ (<checks>)".
  RULE-<code>  per rule family, beside the study verdict: "<code>: QUALIFIES AT <arms>" | "<code>: NO ARM QUALIFIES".

DETECTION FLOOR (reading seeds, before any verdict is read). Part B's floor unchanged, on this study's BASE and doses:
FL1, FL_TH, FL_D, FLB2, FLC2, FLSG, FLLG (part_b.py PLANTS PA, PB, PC, PS_IN, PS_OUT). Added:
  FLK_MECH  consolidation planted at a known rate, recovered: a driven one-component world (N 200, component decay off:
            half 1e12) with SL at K in {.05, .2} and K 0; one lesson, decay to 90 d; under SL with M1 the gain kept is
            1 - q + q exp(-n / S), q = prod_j (1 - K exp(-j / S)), n = 90 nights, S the trace's stability; K is
            recovered by inverting it (bisection; |K_hat - K| <= 1e-6) and K 0 recovers 0. Fails if the planted rate is
            not recovered (mutation: K read .001 off).
  FLK_READ  the course readout sees a planted rate: among the registered SL arms at one S1, the course arm's gain kept
            at 365 d rises with K, and the lowest planted K is above BASE at S1's own no-consolidation arm by more than
            2 paired SE. The twin (an arm against itself) fails it.
  FL_A5     the A5 rule on run data: BASE's band records with D(7d) lowered by .03 on every seed fail A5; BASE against
            itself passes.
  A failed check makes the study verdict "CONSOLIDATION: FLOOR FAIL: NOT READ (<checks>)".
IDENTIFIABILITY. Logs of repeated items cannot separate durable from item-specific memory; delayed answers on items not
yet seen can (the Lean two-trace toy David shared; context-forgetting's SAME). The simulator has no item-specific
memory under G9 (theta is per component), so its readouts do not mix the two; no corpus is read here. Corpora that hold
delayed re-encounters on a different item (README "Identifiability"): EDM Cup 2023, ASSISTments 2012, Bridge 2006-07,
XES3G5M; whether the item was never seen before is not yet computed for any of them.
FEASIBILITY: out/feasibility.json (shared/feasibility.py), on spent seeds 0-2, before any fresh seed.
SEEDS. Reading 456-465 (battery, short gap, course arm; BAND_SEEDS 456-463 for A5), spares 466-467 (a failed job's
rerun only); reserved in whole-model/holdout.yaml in the registration commit, before any job on them.
COMPUTE. Placement table out/placement.json. Each finished job is its own record (a relaunch skips it). No corpus is
read, nothing sealed is read.

DESIGN HISTORY (spent seeds 0-2, first-success-stability's doses; out/scan-spent-fc2edf9.json, out/scan-spent-e412139.json).
  Course arm's gain kept at 90/180/365 d; B2 g; one-lesson B6 kept at 30/90/180/365 d (means over 3 seeds):
    BASE .545/.374/.208, B2 .23 (A1 fails at the base); S7 .483/.314/.149, B2 1.19; S15 .511/.341/.175, B2 .74.
    SL as first built (fc2edf9: T = (1-(1-K)^nights) G, latent trace): in range from K .01 at S1 7, but the one-lesson
      kept share ROSE without practice (S7-SL0.003: .331/.265/.429/.517): latent, already forgotten strength was being
      consolidated. Replaced by e412139 (T = K G ret_j); test_g9_cons.py now checks that no rule lets it rise.
    SL (e412139): S7 K .01 .664/.576/.495, .03 .763/.663/.551, .1 .788/.677/.558, .3 .787/.674/.555 (B2 .31, out);
      S15 K .01 .679/.588/.503, .03 .767/.666/.552, .1 (B2 .47, B8 worse), .3 (B2 .20, out). B6 falls monotonically.
    RT (fc2edf9): S7 K .1 .581/.438/.347 (365 out), .3 .682/.556/.453, .6 .738/.620/.509 (B8 g -.96, B1_0d worse on 3
      seeds); S15 K .3 .689/.560/.453, .6 B2 .32 (out). RT moves B8 toward its registered sign (- or 0).
    DG (fc2edf9): no K reaches the range (S7 K .1: .500/.342/.203): theta / limit is small on these components.
    CC (fc2edf9): S7 K .01 .641/.571/.516, .03 .672/.597/.533, .1 (B8 worse); S15 K .03 .667/.587/.524.
  GRID chosen: the in-range K values of each rule at S1 7 and 15, two SL values per S1 for FLK_READ, and DG's best arm
  (expected NOT ADOPTED, A4). BASE, S7 and S15 read identically on both trees (rules 2-4 untouched by e412139).

    python3 consolidation.py scan-run ; scan              # design evidence, spent 0-2 (out/scan-spent.json)
    python3 consolidation.py band-run --set feas          # 1d band on spent seeds (feasibility)
    python3 consolidation.py grid-run --set feas ; feas   # out/feasibility.json
    python3 rent_cons.py launch ...                       # the reading on rented machines
    python3 consolidation.py report                       # out/consolidation.json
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
ROOT = HERE.parents[2]
OUT = HERE / "out"
TTDIR = HERE.parent / "two-trace-memory"
RRDIR = ROOT / "studies" / "models" / "e3-gap-decomposition"
sys.path.insert(0, str(TTDIR))
import part_b as PB  # noqa: E402
FS, BL = PB.FS, PB.BL
sys.path.insert(0, str(ROOT / "shared"))
from paths import scratch_root  # noqa: E402
sys.path.remove(str(ROOT / "shared"))

READ_SEEDS = (456, 457, 458, 459, 460, 461, 462, 463, 464, 465)
SPARE_SEEDS = (466, 467)
BAND_SEEDS = READ_SEEDS[:8]
FEAS_SEEDS = (0, 1, 2)
LS_DEFAULT = str(scratch_root() / "ls-cons")
SCR_DEFAULT = str(scratch_root() / "cons")
EXPECT_SIM = "e412139"
S1_REL = PB.S1_REL
CODES = {"SL": 1, "RT": 2, "DG": 3, "CC": 4}


def sets(s1, code=None, k=None):
    st = {} if s1 == S1_REL else {"G9_M1_S1": float(s1)}
    if code in CODES:
        st.update({"G9_CONS": CODES[code], "G9_CONS_K": float(k)})
    elif code == "CH":
        st.update({"G9_TT": 1, "G9_TT_MU": float(k)})
    elif code == "SP":
        st.update({"G9_TT": 2, "G9_TT_RHO": float(k)})
    elif code == "C6-":
        st.update({"G9_DL": 1, "G9_DL_PHI": float(k)})
    return st


def name(s1, code=None, k=None):
    n = f"S{s1:g}" if s1 != S1_REL else "S33.6"
    return n + (f"-{code}{k:g}" if code else "")


SCAN_K = {"SL": (0.01, 0.03, 0.1, 0.3), "RT": (0.1, 0.3, 0.6), "DG": (0.01, 0.03, 0.1), "CC": (0.01, 0.03, 0.1)}
SCAN = {"BASE": {}}
for _s in (7.0, 15.0):
    SCAN[name(_s)] = sets(_s)
    for _c, _ks in SCAN_K.items():
        for _k in _ks:
            SCAN[name(_s, _c, _k)] = sets(_s, _c, _k)
# the registered grid (chosen from the spent-seed scan; DESIGN HISTORY)
GRID_K: dict = {("SL", 7.0): (0.01, 0.03), ("SL", 15.0): (0.01, 0.03), ("RT", 7.0): (0.3, 0.6), ("RT", 15.0): (0.3,),
                 ("CC", 7.0): (0.01, 0.03), ("CC", 15.0): (0.03,), ("DG", 7.0): (0.1,)}
GRID = {name(s, c, k): sets(s, c, k) for (c, s), ks in GRID_K.items() for k in ks}
RIVALS = {name(7.0, "CH", 0.03): sets(7.0, "CH", 0.03), name(15.0, "CH", 0.01): sets(15.0, "CH", 0.01),
          name(15.0, "C6-", 0.3): sets(15.0, "C6-", 0.3), name(7.0, "SP", 0.45): sets(7.0, "SP", 0.45)}
NOCONS = {name(7.0): sets(7.0), name(15.0): sets(15.0)}  # FLK_READ's references (not candidates)

# ------------------------------------------------------------------------------------------------ part_b, re-pointed
PB.READ_SEEDS, PB.SPARE_SEEDS = READ_SEEDS, SPARE_SEEDS
PB.HERE = HERE                       # run_jobs starts HERE/tt_job.py, which admits this study's seeds
PB.OUT = OUT
PB.DOSE_FILE = {"read": OUT / "dose.json"}
PB.SETS = {"feas": FS.FEAS_DOSE_SEEDS, "read": READ_SEEDS}
PB.COMPARATORS = ()
PB.SCAN = SCAN
PB.GRID = {**GRID, **RIVALS, **NOCONS}
PB.EXPECT_PARENT = "e136119"


def _lab(FC, arms):
    L = FC.lab("CONS")
    for nm, st in arms.items():
        FC.spec(L, nm, st)
    return L


def _job(FC, L, RO, spec_name, seed):
    return L.job(RO, "edit", spec_name, seed,
                 pythonpath=FC.PYPATH + [str(PB.BLDIR), str(PB.FSDIR), str(TTDIR), str(HERE)])


PB.lab, PB.job = _lab, _job


def arms_all():
    return {**SCAN, **GRID, **RIVALS, **NOCONS}


PB.arms_all = arms_all


def candidates():
    return list(GRID) + list(RIVALS)


# ------------------------------------------------------------------------------------------------ the 1d band
BANDS_1D = RRDIR / "out" / "bands-1d.json"
A5_BINS = ("3d", "7d", "14d", "30d")


def band_dir(scratch):
    return Path(scratch) / "lab-CONS" / "runs" / "band"


def band_file(scratch, arm, seed):
    return band_dir(scratch) / f"seed{seed}-{arm}.json"


def band_job(model_dir: str, arm: str, seed: int) -> dict:
    """Runs in a fresh process (OVERRIDE is read when world is imported): retention_arms._job unchanged."""
    sys.path.insert(0, str(TTDIR))
    import retention_arms as RA
    r = RA._job(model_dir, arm, seed)
    import world as W
    r["took"] = {k: getattr(W, k) for k in ("G9", "G9_TT", "G9_TT_MU", "G9_TT_RHO", "G9_DL", "G9_DL_PHI", "G9_CONS",
                                            "G9_CONS_K", "G9_M1_S1", "WD_CLOCK")}
    return r


def check_tree(tree):
    head = subprocess.run(["git", "-C", str(tree), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(tree), "status", "--porcelain", "--untracked-files=no"],
                           capture_output=True, text=True, check=True).stdout.strip()
    assert head.startswith(EXPECT_SIM) and not dirty, f"tree is {head[:9]} (dirty: {bool(dirty)}), expected {EXPECT_SIM}"
    return head


def band_launch(tree: Path, scratch, arm, seed):
    f = band_file(scratch, arm, seed)
    if f.exists():
        return True
    f.parent.mkdir(parents=True, exist_ok=True)
    st = arms_all()[arm]
    env = dict(os.environ, OMP_NUM_THREADS="1", OVERRIDE=",".join(f"{k}={v}" for k, v in st.items()))
    code = (f"import json,sys; sys.path.insert(0,{str(HERE)!r}); import consolidation as C; "
            f"r=C.band_job({str(tree / 'model')!r},{arm!r},{seed}); r['ok']=True; "
            f"open({str(f) + '.tmp'!r},'w').write(json.dumps(r,default=float))")
    t = time.time()
    p = subprocess.run(["nice", "-n", "10", sys.executable, "-c", code], env=env, cwd=str(tree / "model"))
    if p.returncode != 0:
        print(f"FAILED band {arm} {seed} rc {p.returncode}", flush=True)
        return False
    os.replace(str(f) + ".tmp", f)
    print(f"{time.strftime('%H:%M:%S')} band {arm} s{seed} {time.time() - t:.0f}s", flush=True)
    return True


def band_run(tree, scratch, arms, seeds, workers, hours=20.0):
    from concurrent.futures import ThreadPoolExecutor
    check_tree(tree)
    deadline = time.time() + hours * 3600
    todo = [(a, s) for s in seeds for a in arms]
    ok = True
    with ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(lambda a_s: time.time() < deadline and band_launch(Path(tree), scratch, *a_s), x) for x in todo]
        for f in futs:
            ok = bool(f.result()) and ok
    return ok


def band_read(scratch, arms, seeds):
    sys.path.insert(0, str(RRDIR))
    import retention_ref as R
    pooled = json.loads(BANDS_1D.read_text())["pooled"]
    band = {b: {"lo": v["lo"], "hi": v["hi"]} for b, v in pooled.items()}
    per = {}
    res = {}
    for arm in arms:
        recs = [json.loads(band_file(scratch, arm, s).read_text()) for s in seeds]
        for r in recs:
            want = {k: float(v) for k, v in arms_all()[arm].items()}
            assert all(float(r["took"][k]) == v for k, v in want.items()), f"{arm} seed {r['seed']}: settings not taken"
        if any(r["curve"].get("verdict") == "UNREADABLE" or r["curve"].get("ref") != "1d" for r in recs):
            res[arm] = {"verdict": f"UNREADABLE: {arm}"}
            continue
        common = [b for b in R.BINS if all(b in r["curve"]["std"] for r in recs)]
        per[arm] = {b: [r["curve"]["std"][b]["D"] for r in recs] for b in common}
        D = {b: float(np.mean(v)) for b, v in per[arm].items()}
        rd = R.read(D, band)
        res[arm] = {"verdict": (f"RETENTION PASS: {arm} ON pooled (1d-referenced)" if rd["max_excess"] == 0 else
                                f"RETENTION FAIL: {arm} ON pooled (1d-referenced) AT {', '.join(rd['outside'])}"),
                    "D": D, "seed_sd": {b: float(np.std(v, ddof=1)) for b, v in per[arm].items()},
                    "excess": rd["excess"], "not_reached": [b for b in band if b not in D]}
    return res, per, band


def excess(D, band, b):
    lo, hi = band[b]["lo"], band[b]["hi"]
    return max(0.0, lo - D) + max(0.0, D - hi)


def a5(per_arm, per_base, band):
    """A5: bins (3d-30d) where the arm's excess over the band exceeds BASE's by more than 2 paired SE of D_arm - D_BASE."""
    worse = []
    for b in A5_BINS:
        if b not in per_arm or b not in per_base:
            worse.append(f"{b} (not reached)")
            continue
        d = np.asarray(per_arm[b]) - np.asarray(per_base[b])
        se = float(np.std(d, ddof=1) / math.sqrt(len(d)))
        if excess(float(np.mean(per_arm[b])), band, b) > excess(float(np.mean(per_base[b])), band, b) + 2 * se:
            worse.append(b)
    return worse


# ------------------------------------------------------------------------------------------------ the floor's additions
def flk_mech(model_dir: str) -> dict:
    """FLK_MECH, in a fresh process: SL at K planted on a driven one-component world (component decay off), K recovered
    from the gain kept at 90 d by inverting kept = 1 - (1-K)^n + (1-K)^n exp(-n/S)."""
    code = r'''
import json, math, sys, numpy as np
import world as W
out = {}
for K in (0.0, 0.05, 0.2):
    W.G9_CONS, W.G9_CONS_K = (1 if K else 0), K
    w = W.build(0); w.g9_G = None; W._g9_init(w)
    w.half[:] = 1e12
    I, Kk = np.array([0]), np.array([0])
    w.last_prac[0, 0] = 0; w.decay_cal = 0
    w.cons_cal = 0  # the lesson's day; a world's first decay call only starts the night count
    pre = w.theta[0, 0]; w.theta[0, 0] += 0.3
    W._g9_event(w, I, Kk, np.array([1]), np.array([0.5]), 0); W._g9_add(w, I, Kk, np.array([0.3]))
    end = w.theta[0, 0]; S = float(w.g9_S[0, 0]); n = 90
    for d in range(1, n + 1):
        W.decay_to(w, d)
    kept = (w.theta[0, 0] - pre) / (end - pre)
    e = math.exp(-n / S)
    # kept = 1 - q + q e, q = prod_j (1 - K exp(-j / S)) (the labile trace left after n nights); q from kept, K by bisection
    q = (1 - kept) / (1 - e)
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        qm = math.prod(1 - mid * math.exp(-j / S) for j in range(1, n + 1))
        lo, hi = (mid, hi) if qm > q else (lo, mid)
    out[str(K)] = {"kept": kept, "S": S, "K_hat": (lo + hi) / 2}
print(json.dumps(out))
'''
    env = dict(os.environ, OVERRIDE="N_LEARNERS=200", OMP_NUM_THREADS="1")
    p = subprocess.run([sys.executable, "-c", code], cwd=model_dir, env=env, capture_output=True, text=True, check=True)
    r = json.loads(p.stdout.strip().splitlines()[-1])
    err = max(abs(v["K_hat"] - float(k)) for k, v in r.items())
    return {"worlds": r, "max_abs_error": err, "pass": err <= 1e-6}


def flk_read(J, recs):
    """FLK_READ: the registered SL arms at each S1 rise with K at 365 d, and the lowest K is above the S1's no-consolidation
    arm by more than 2 paired SE."""
    res = {}
    for s1 in sorted({s for (c, s) in GRID_K if c == "SL"}):
        ks = sorted(GRID_K[("SL", s1)])
        v365 = [J[name(s1, "SL", k)]["ret"]["long_gap"]["365"]["mean"] for k in ks]
        lo = [PB.crs_kept(r)["365"] for r in recs[name(s1, "SL", ks[0])]]
        ref = [PB.crs_kept(r)["365"] for r in recs[name(s1)]]
        d = np.asarray(lo) - np.asarray(ref)
        se = float(np.std(d, ddof=1) / math.sqrt(len(d)))
        res[f"S{s1:g}"] = {"K": ks, "kept365": v365, "rises": all(b > a for a, b in zip(v365, v365[1:])),
                           "lowest_minus_ref": float(d.mean()), "se": se, "detects": float(d.mean()) > 2 * se}
    ok = bool(res) and all(v["rises"] and v["detects"] for v in res.values())
    return {"by_s1": res, "pass": ok}


def flk_read_twin(recs, arm):
    a = [PB.crs_kept(r)["365"] for r in recs[arm]]
    d = np.asarray(a) - np.asarray(a)
    return float(d.mean()) > 2 * float(np.std(d, ddof=1) / math.sqrt(len(d)))


# ------------------------------------------------------------------------------------------------ the rule
def rule5(J, base_level_ok, worse5):
    fails = PB.rule(J, base_level_ok)
    if worse5:
        fails.append("A5 1d band worse at " + ", ".join(worse5))
    return fails


def arm_verdict(v, fails):
    return (f"{v}: ADOPT (B2 IN BAND, NO ROW WORSE, SHORT GAP IN BAND, LONG GAP IN RANGE, 1D BAND NO WORSE)" if not fails
            else f"{v}: NOT ADOPTED ({'; '.join(fails)})")


def family(v):
    return v.split("-", 1)[1].rstrip("0123456789.") if "-" in v else None


def study_verdict(Js, floor_failed):
    if floor_failed:
        return f"CONSOLIDATION: FLOOR FAIL: NOT READ ({', '.join(floor_failed)})", None
    ok = [v for v in candidates() if v in Js and not Js[v]["fails"]]
    if ok:
        best = min(ok, key=lambda v: PB.fit_distance(Js[v]))
        return f"CONSOLIDATION: ADOPT {best}", best
    parts = []
    for tag, pre in (("A1", "A1"), ("A2", "A2"), ("A3", "A3"), ("A4", "A4"), ("A5", "A5"), ("LEVEL", "level")):
        vs = [v for v in candidates() if v in Js and any(f.startswith(pre) for f in Js[v]["fails"])]
        if vs:
            parts.append(f"{tag} fails at {', '.join(vs)}")
    return f"CONSOLIDATION: NO RULE QUALIFIES ({'; '.join(parts)})", None


def family_verdicts(Js):
    fam = {}
    for v in candidates():
        fam.setdefault(family(v), []).append(v)
    return {f: (f"{f}: QUALIFIES AT {', '.join(v for v in vs if not Js[v]['fails'])}"
                if any(not Js[v]["fails"] for v in vs) else f"{f}: NO ARM QUALIFIES") for f, vs in fam.items()}


# ------------------------------------------------------------------------------------------------ commands
def ctx(a):
    FC, CL, commit = PB.setup(a)
    KA = BL.ka_module(FC)
    return FC, CL, KA, _lab(FC, arms_all()), commit


def cmd_scan_run(a):
    FC, CL, KA, L, commit = ctx(a)
    dz = PB.feas_doses()
    names = a.arms.split(",") if a.arms != "ALL" else list(SCAN)
    js = [_job(FC, L, PB.main_readout(FC, KA, s, dz[s]), v, s) for s in FEAS_SEEDS for v in names]
    PB.run_jobs(FC, CL, L, js, hours=a.hours, workers=a.workers)


def cmd_scan(a):
    FC, CL, KA, L, commit = ctx(a)
    dz = PB.feas_doses()
    names = a.arms.split(",") if a.arms != "ALL" else list(SCAN)
    arms = {v: SCAN[v] for v in names}
    recs, rows = PB.scan_table(FC, L, KA, arms, FEAS_SEEDS, dz)
    for v in rows:
        rows[v]["taught_b6"] = {t: x["mean"] for t, x in FS.long_gap(KA, recs[v])["taught"].items()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"scan-spent-{commit[:7]}.json").write_text(json.dumps({"tree": commit, "seeds": list(FEAS_SEEDS), "note":
                                                     "design evidence on spent seeds 0-2 (first-success-stability's "
                                                     "doses), not a reading", "arms": arms, "rows": rows},
                                                    indent=1, default=float) + "\n")
    for v, r in rows.items():
        print(f"{v:14s} B2 {r['g']['B2']:+.2f} B8 {r['g']['B8']:+.2f} worse {','.join(r['worse']) or '-':14s} "
              f"sg {r['sg']['massed']:.3f}/{r['sg']['spaced']:.3f} crs " +
              "/".join(f"{r['lg'][t]:.3f}" for t in ("30", "90", "180", "365")) + " b6 " +
              "/".join(f"{r['taught_b6'].get(t, float('nan')):.3f}" for t in ("30", "90", "180", "365")))


def cmd_band_run(a):
    seeds = a.seeds if a.set == "spot" else (FEAS_SEEDS if a.set == "feas" else BAND_SEEDS)
    arms = a.arms.split(",") if a.arms != "ALL" else ["BASE"] + candidates() + list(NOCONS)
    ok = band_run(a.learnersim, a.scratch, arms, seeds, a.workers, a.hours)
    sys.exit(0 if ok else 1)


def cmd_dose_run(a):
    PB.cmd_dose_run(a)


def cmd_dose(a):
    PB.cmd_dose(a)


def grid_jobs(FC, L, KA, seeds, dz):
    js = []
    for s in seeds:
        js += [_job(FC, L, PB.main_readout(FC, KA, s, dz[s]), v, s) for v in ["BASE"] + candidates() + list(NOCONS)]
        js += [_job(FC, L, PB.main_readout(FC, KA, s, dz[s], k), "BASE", s) for k in PB.PLANTS]
    return js


def cmd_grid_run(a):
    FC, CL, KA, L, _ = ctx(a)
    dz = PB.doses_for(a.set)
    seeds = a.only or (FEAS_SEEDS if a.set == "feas" else READ_SEEDS)
    PB.run_jobs(FC, CL, L, grid_jobs(FC, L, KA, seeds, dz), hours=a.hours, workers=a.workers)


def cmd_rent_shard(a):
    """One rented machine: on shard 0 the identity jobs, then every dose job of the reading seeds (each shard runs them
    all), the doses, this shard's share of the reading seeds' battery jobs, then its share of the band jobs."""
    FC, CL, KA, L, _ = ctx(a)
    if a.k == 0:   # the identity jobs (BASE on spent seed 0, made locally): one readout, one 1d-band job
        fz = PB.feas_doses()
        PB.run_jobs(FC, CL, L, [_job(FC, L, PB.main_readout(FC, KA, 0, fz[0]), "BASE", 0)], workers=1)
        check_tree(a.learnersim)
        band_launch(Path(a.learnersim), a.scratch, "BASE", 0)
    PB.run_jobs(FC, CL, L, [_job(FC, L, PB.dose_readout(FC, KA, m), "BASE", s) for m in PB.M_GRID for s in READ_SEEDS],
                hours=a.hours, workers=a.workers)
    PB.cmd_dose(argparse.Namespace(**{**vars(a), "set": "read"}))
    dz = PB.doses_for("read")
    ok = PB.run_jobs(FC, CL, L, grid_jobs(FC, L, KA, list(READ_SEEDS)[a.k::a.n], dz), hours=a.hours, workers=a.workers)
    arms = ["BASE"] + candidates() + list(NOCONS)
    pairs = [(x, s) for s in BAND_SEEDS for x in arms][a.k::a.n]
    from concurrent.futures import ThreadPoolExecutor
    check_tree(a.learnersim)
    with ThreadPoolExecutor(a.band_workers or a.workers) as ex:
        ok = all(f.result() for f in [ex.submit(band_launch, Path(a.learnersim), a.scratch, x, s) for x, s in pairs]) and ok
    sys.exit(0 if ok else 1)


def read_all(FC, L, KA, seeds, dz, scratch, bseeds):
    arms = ["BASE"] + candidates() + list(NOCONS)
    recs = {v: [PB.load(L, PB.main_readout(FC, KA, s, dz[s]), v, [s])[0] for s in seeds] for v in arms}
    ref = recs["BASE"]
    Js = {v: PB.judge(KA, rv, ref) for v, rv in recs.items()}
    bres, bper, band = band_read(scratch, arms, bseeds)
    for v, J in Js.items():
        J["a5_worse"] = a5(bper[v], bper["BASE"], band) if v != "BASE" and v in bper else []
        J["fails"] = rule5(J, Js["BASE"]["level_ok"], J["a5_worse"]) if v != "BASE" else []
    pl = {k: [PB.load(L, PB.main_readout(FC, KA, s, dz[s], k), "BASE", [s])[0] for s in seeds] for k in PB.PLANTS}
    Jp = {k: PB.judge(KA, P, ref) for k, P in pl.items()}
    for k, J in Jp.items():
        J["fails"] = PB.rule(J, Js["BASE"]["level_ok"])
    Js["BASE"]["dg_self"] = {r: FS.row_change(KA, ref, ref, r) for r in PB.ROWS}
    fl = PB.floor_checks(KA, ref, pl, Jp, Js["BASE"])
    fl["FL_D"] = PB.dose_identity(ref, dz)
    fl["FLK_MECH"] = flk_mech(str(Path(a_learnersim()) / "model"))
    fl["FLK_READ"] = flk_read(Js, recs)
    fl["FLK_READ"]["twin_detects"] = flk_read_twin(recs, "BASE")
    fl["FLK_READ"]["pass"] = fl["FLK_READ"]["pass"] and not fl["FLK_READ"]["twin_detects"]
    planted = {b: (list(np.asarray(v) - 0.03) if b == "7d" else v) for b, v in bper["BASE"].items()}
    fl["FL_A5"] = {"planted_worse": a5(planted, bper["BASE"], band), "twin_worse": a5(bper["BASE"], bper["BASE"], band)}
    fl["FL_A5"]["pass"] = "7d" in fl["FL_A5"]["planted_worse"] and not fl["FL_A5"]["twin_worse"]
    return recs, Js, pl, Jp, fl, bres


_LS = {"path": LS_DEFAULT}


def a_learnersim():
    return _LS["path"]


FLOOR_NEED = PB.FLOOR_NEED + ("FLK_MECH", "FLK_READ", "FL_A5")


def summary(KA, recs, Js, bres):
    arms = {}
    for v, J in Js.items():
        sc = J["score"]
        arms[v] = {"set": arms_all().get(v, {}), "verdict": arm_verdict(v, J["fails"]) if v != "BASE" else None,
                   "level": FS.level_verdict(J["levels"], v), "fails": J["fails"],
                   "battery": {c: {"g": sc[c]["g"], "g_95": sc[c]["g_95"], "verdict": sc[c]["verdict"]} for c in PB.ROWS},
                   "short_gap": J["ret"]["short_gap"], "course_kept": J["ret"]["long_gap"],
                   "taught_b6": FS.long_gap(KA, recs[v])["taught"], "band_1d": bres.get(v), "a5_worse": J.get("a5_worse"),
                   "fit_distance": PB.fit_distance(J)}
    return arms


def cmd_feas(a):
    """out/feasibility.json on spent seeds 0-2 (Part B's feasibility with A5 and the three added floor checks)."""
    import copy
    _LS["path"] = a.learnersim
    FC, CL, KA, L, commit = ctx(a)
    sys.path.insert(0, str(ROOT / "shared"))
    import feasibility as F  # noqa: E402
    reg = F.Registration(__file__, OUT)
    q4 = 4.302652729911275  # t on 2 df
    dz = PB.feas_doses()
    recs, Js, pl, Jp, fl, bres = read_all(FC, L, KA, FEAS_SEEDS, dz, a.scratch, FEAS_SEEDS)
    JB = Js["BASE"]
    spent = lambda s: F.plant(seeds=list(FEAS_SEEDS), setting=s)  # noqa: E731
    lvc = [F.band(f"LVL_{g}", PB.REF[g][2] - FS.TOL, PB.REF[g][2] + FS.TOL) for g in FS.LEVEL_SCOPE]
    v_ = reg.verdict("LEVEL", "LEVEL MET (<arm>; B2 ..., registered unreachable)",
                     "LEVEL NOT MET (<arm>: ...; B2 ..., registered unreachable)", lvc)
    for v, J in Js.items():
        v_.arm(v, {k: x for k, x in PB.stats_range(J, q4).items() if k.startswith("LVL_")},
               spent(f"{v} at first-success-stability's doses (dose-feas.json)"))
    dl = {g: [dz[s]["level"][g] for s in FS.FEAS_DOSE_SEEDS] for g in FS.SCOPE}
    v_.floor_world("pass", "DOSED-0-9", {f"LVL_{g}": float(np.mean(dl[g])) for g in FS.LEVEL_SCOPE},
                   F.plant(seeds=list(FS.FEAS_DOSE_SEEDS), setting="each seed's m (dose-feas.json): the levels the rule gave"))
    v_.floor_world("null", "UNDOSED", {f"LVL_{g}": PB.REF[g][2] - 0.2 for g in FS.LEVEL_SCOPE},
                   F.formula("every deciding level .2 below its target", shift=-0.2))
    adopt_c = lvc + [F.ge("B2_t", 2.0), F.band("B2_g", *PB.BANDS["B2"]), F.le("N_WORSE", 0),
                     F.band("SG_massed", *PB.SG_BANDS["massed"]), F.band("SG_spaced", *PB.SG_BANDS["spaced"])] + \
        [F.band(f"LG_{t}", *PB.LG_BANDS[t]) for t in PB.LG_BANDS] + [F.le("A5_N_WORSE", 0)]
    pa, pc, psi, pb, pso = (PB.stats_point(Jp[k]) for k in ("PA", "PC", "PS_IN", "PB", "PS_OUT"))
    pw = {**pa, "B2_t": pc["B2_t"], "B2_g": pc["B2_g"], "SG_massed": psi["SG_massed"], "SG_spaced": psi["SG_spaced"],
          "A5_N_WORSE": len(fl["FL_A5"]["twin_worse"])}
    nw = {**pb, "SG_massed": pso["SG_massed"], "SG_spaced": pso["SG_spaced"],
          "A5_N_WORSE": len(fl["FL_A5"]["planted_worse"])}
    pw_set = ("BASE composed: B2 from PC (+2 logits on spaced), the course arm's gain kept from PA (raised to its band "
              "midpoints), the short gap from PS_IN, levels and rows from PA, A5 from BASE against itself")
    nw_set = ("BASE + PB (B2 spaced +1, B5 interleaved -1, course gain kept -.05) + PS_OUT's short-gap plants + FL_A5's "
              "planted D(7d) -.03")
    n_adopt, expect = 0, {}
    for v, J in Js.items():
        if v == "BASE":
            continue
        rng = PB.stats_range(J, q4)
        rng["A5_N_WORSE"] = (len(J["a5_worse"]),) * 2
        st = F.reachable(adopt_c, rng, "plant")
        exp = None
        if st == "false":
            exp = arm_verdict(v, J["fails"]) if J["fails"] else None
            expect[v] = exp
        pt = {**PB.stats_point(J), "A5_N_WORSE": len(J["a5_worse"])}
        n_adopt += F.passes(adopt_c, pt) and v in candidates()
        vv = reg.verdict(f"ADOPT-{v}", f"{v}: ADOPT (B2 IN BAND, NO ROW WORSE, SHORT GAP IN BAND, LONG GAP IN RANGE, "
                         "1D BAND NO WORSE)", f"{v}: NOT ADOPTED (...)", adopt_c)
        vv.arm(v, rng, spent(f"{v}, {json.dumps(arms_all()[v])}"), expected=exp)
        vv.arm("PLANTED-PASS", {k: (x, x) for k, x in pw.items()}, F.plant(seeds=list(FEAS_SEEDS), setting=pw_set,
                                                                          planted_pass_world=True))
        vv.floor_world("pass", "PLANTED-PASS", pw, spent(pw_set))
        vv.floor_world("null", "PLANTED-FAIL", nw, spent(nw_set))
    vs = reg.verdict("STUDY", "CONSOLIDATION: ADOPT <arm>", "CONSOLIDATION: NO RULE QUALIFIES (...)", [F.ge("N_ADOPT", 1)])
    vs.arm("GRID", {"N_ADOPT": (n_adopt, n_adopt)}, spent("the registered arms and the rivals (NOCONS not counted)"),
           expected=None if n_adopt else "CONSOLIDATION: NO RULE QUALIFIES (...)")
    vs.arm("PLANTED-PASS", {"N_ADOPT": (1, 1)}, F.plant(seeds=list(FEAS_SEEDS), setting=pw_set, planted_pass_world=True))
    vs.floor_world("pass", "PLANTED-PASS", {"N_ADOPT": int(F.passes(adopt_c, pw))}, spent(pw_set))
    vs.floor_world("null", "PLANTED-FAIL", {"N_ADOPT": int(F.passes(adopt_c, nw))}, spent(nw_set))
    # Part B's floor checks, then this study's
    reg.floor_check("FL1", lambda e: abs(e) <= 1e-9, mutations={"planted difference off by .01": .01,
                                                               "planted with the opposite sign": .2},
                    observed=[{"input": f"PA/PB/PC on spent 0-2: max error {fl['FL1']['max_abs_error']:.2e}",
                               "returned": fl["FL1"]["pass"], "basis": "run"}],
                    what="score plant: planted minus unplanted equals the recorded expected difference")
    reg.floor_check("FL_TH", lambda e: abs(e) <= 1e-9, mutations={"gain kept moved .01 off the plant": .01},
                    observed=[{"input": f"PA/PB/PS_IN/PS_OUT on spent 0-2: max error {fl['FL_TH']['max_abs_error']:.2e}",
                               "returned": fl["FL_TH"]["pass"], "basis": "run"}],
                    what="theta plant: planted minus unplanted gain kept equals -d at each planted check")
    reg.floor_check("FL_D", lambda e: abs(e) <= 1e-12, mutations={"reading level .001 off the dose job's": .001},
                    observed=[{"input": f"spent 0-2 against dose-feas.json: max diff {fl['FL_D']['max_abs_diff']:.2e}",
                               "returned": fl["FL_D"]["pass"], "basis": "run"}],
                    what="the reading's reference level equals the dose job's")
    sc0 = JB["score"]
    reg.floor_check("FL_A1", lambda sc: FS.c1(sc), mutations={
        "B2 g .30 (out of band)": {"B2": dict(sc0["B2"], g=0.30, verdict="PASS")},
        "B2 no effect": {"B2": dict(sc0["B2"], g=0.6, verdict="FAIL (no effect)")}},
                    observed=[{"input": "B2's readout-level null world on spent 0-2", "returned": fl["FLB2"]["null_world_c1"],
                               "basis": "run"}], what="B2 in band with the right sign")
    bad7 = copy.deepcopy(sc0)
    bad7["B7"] = dict(bad7["B7"], verdict="FAIL (sign -)", g=-0.5)
    reg.floor_check("FL_A2", lambda w: not w, mutations={
        "B7 leaves PASS": FS.c2(sc0, bad7, {r: {"mean": (-2.0 if r == "B7" else 0.0), "se": 0.01} for r in PB.ROWS})},
                    observed=[{"input": "PB (-1 on B5's interleaved) against its twin, spent 0-2",
                               "returned": not Jp["PB"]["worse"], "basis": "run"}],
                    what="no battery row worse (c2 returns no row)")
    sgw = lambda m_, s_: PB.sg_ok({"short_gap": {"massed": {"mean": m_}, "spaced": {"mean": s_}}})  # noqa: E731
    reg.floor_check("FL_A3", lambda out: not out, mutations={"massed .20": sgw(.20, .80), "spaced 1.05": sgw(.6, 1.05)},
                    observed=[{"input": "PS_OUT on spent 0-2", "returned": not Jp["PS_OUT"]["sg_out"], "basis": "run"},
                              {"input": "PS_IN on spent 0-2", "returned": not Jp["PS_IN"]["sg_out"], "basis": "run"}],
                    what="short gap in band")
    lgw = lambda a_, b_, c_: PB.lg_ok({"long_gap": {"90": {"mean": a_}, "180": {"mean": b_}, "365": {"mean": c_}}})  # noqa: E731
    reg.floor_check("FL_A4", lambda out: not out, mutations={"365 d .30": lgw(.7, .6, .30), "90 d .90": lgw(.9, .6, .5)},
                    observed=[{"input": "PB on spent 0-2", "returned": not Jp["PB"]["lg_out"], "basis": "run"},
                              {"input": "PA on spent 0-2", "returned": not Jp["PA"]["lg_out"], "basis": "run"}],
                    what="long gap in the sourced range at 90, 180 and 365 d")
    reg.floor_check("FL_LEVEL", lambda x: BL.level_met(*x), mutations={"level .06 above target": (.81, .75),
                                                                       "level .06 below target": (.32, .38)},
                    what="level_met(level, target) within .05")
    km = fl["FLK_MECH"]
    reg.floor_check("FLK_MECH", lambda e: abs(e) <= 1e-6, mutations={"K read .001 off": .001},
                    observed=[{"input": "driven world, SL at K 0/.05/.2, 90 nights: max |K_hat - K| "
                               f"{km['max_abs_error']:.2e}", "returned": km["pass"], "basis": "run"}],
                    what="a planted consolidation rate is recovered from the gain kept at 90 d")
    kr = fl["FLK_READ"]
    reg.floor_check("FLK_READ", lambda x: x[0] and x[1] > 2 * x[2], mutations={
        "kept at 365 d does not rise with K": (False, 0.05, 0.01), "lowest K within 2 SE of its reference": (True, 0.01, 0.01)},
                    observed=[{"input": f"SL arms on spent 0-2: {json.dumps(kr['by_s1'], default=float)}",
                               "returned": kr["pass"], "basis": "run"},
                              {"input": "twin (BASE against itself)", "returned": not kr["twin_detects"], "basis": "run"}],
                    what="the course readout sees a planted consolidation rate")
    fa = fl["FL_A5"]
    reg.floor_check("FL_A5", lambda w: not w, mutations={"D(7d) lowered by .03 on every seed": fa["planted_worse"]},
                    observed=[{"input": "BASE's band records against themselves, spent 0-2",
                               "returned": not fa["twin_worse"], "basis": "run"},
                              {"input": "BASE's band records with D(7d) -.03 (must fail)",
                               "returned": "7d" in fa["planted_worse"], "basis": "run"}],
                    what="A5 returns no bin worse")
    reg.write()
    prev = {"tree": commit, "seeds": list(FEAS_SEEDS), "floor": fl, "expected_not_adopted": expect, "band_1d": bres,
            "arms": {v: {"fails": J["fails"], "a5_worse": J.get("a5_worse"), "point": PB.stats_point(J)}
                     for v, J in Js.items()},
            "plants": {k: {"fails": J["fails"], "point": PB.stats_point(J)} for k, J in Jp.items()}}
    (OUT / "feas-preview.json").write_text(json.dumps(prev, indent=1, default=float) + "\n")
    print(json.dumps({k: v.get("pass") for k, v in fl.items()}))
    for v, P in prev["arms"].items():
        print(f"{v:16s}", {k: round(x, 3) for k, x in P["point"].items() if not k.startswith("LVL")}, P["fails"])


def cmd_report(a):
    _LS["path"] = a.learnersim
    FC, CL, KA, L, commit = ctx(a)
    dz = PB.doses_for("read")
    recs, Js, pl, Jp, fl, bres = read_all(FC, L, KA, READ_SEEDS, dz, a.scratch, BAND_SEEDS)
    failed = [k for k in FLOOR_NEED if not fl[k]["pass"]]
    verdict, best = study_verdict(Js, failed)
    res = {"tree": commit, "seeds": list(READ_SEEDS), "band_seeds": list(BAND_SEEDS), "floor": fl, "verdict": verdict,
           "adopted": best, "adopted_set": arms_all().get(best) if best else None, "families": family_verdicts(Js),
           "bands": {"short_gap": PB.SG_BANDS, "long_gap": PB.LG_BANDS},
           "plants": {k: {"fails": J["fails"], "point": PB.stats_point(J)} for k, J in Jp.items()},
           "arms": summary(KA, recs, Js, bres)}
    (OUT / "consolidation.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("floor:", {k: v["pass"] for k, v in fl.items()})
    print("VERDICT:", verdict)
    print(json.dumps(res["families"], indent=1))
    table(res["arms"])


def table(arms):
    for v, A in arms.items():
        b = A.get("band_1d") or {}
        print(f"{v:14s} B2 {A['battery']['B2']['g']:+.2f} B8 {A['battery']['B8']['g']:+.2f} sg "
              f"{A['short_gap']['massed']['mean']:.3f}/{A['short_gap']['spaced']['mean']:.3f} crs " +
              "/".join(f"{A['course_kept'][t]['mean']:.3f}" for t in ("30", "90", "180", "365")) + " b6 " +
              "/".join(f"{A['taught_b6'][t]['mean']:.3f}" for t in ("30", "90", "180", "365") if t in A['taught_b6']) +
              " D1 " + "/".join(f"{b.get('D', {}).get(x, float('nan')):+.3f}" for x in A5_BINS) + f" | {A['verdict']}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--set", choices=("feas", "read", "spot"), default="feas")
    ap.add_argument("--learnersim", default=LS_DEFAULT)
    ap.add_argument("--scratch", default=os.environ.get("CONS_SCRATCH", SCR_DEFAULT))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--band-workers", type=int, default=None)
    ap.add_argument("--hours", type=float, default=1.9)
    ap.add_argument("--arms", default="ALL")
    ap.add_argument("--seeds", type=lambda s: [int(x) for x in s.split(",")], default=[0])
    ap.add_argument("--only", type=lambda s: [int(x) for x in s.split(",")], default=None)
    ap.add_argument("--k", type=int, default=0)
    ap.add_argument("--n", type=int, default=1)
    a = ap.parse_args(argv)
    _LS["path"] = a.learnersim
    globals()["cmd_" + a.cmd.replace("-", "_")](a)


if __name__ == "__main__":
    main()
