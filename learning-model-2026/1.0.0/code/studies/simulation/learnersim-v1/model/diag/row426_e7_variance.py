"""
Work queue row 426 (David, 25 Nov 2026; from row 417): a variance-reduced E7 contrast for the five rivals E7
leaves unresolved at all 31 spent seeds: AEINT (belonging-identity/ae-interest, E7 paired SE .0167), EXPR
(peer-help-networks/explain-competence-rate, .0178), NSPAN (transfer/no-span, .0177), SUSE (summer/use, .0169) and VR1
(value/R1-slow-consolidation, .0170), against the .0167 that row 417's resolution rule needs (3 SE <= .05). No spent
seed is left, so the contrast has to resolve them without new seeds. DEVELOPMENT EVIDENCE ON SPENT SEEDS: a readout
change to the advice test, made in this script; not a calibration, a registration or a flight. No default changes;
world.py, patterns.py, the simulator statistics, flight2_*, score_flight2, mechanisms.yaml, targets.yaml,
target_registry.py, release_base.py and score.py are untouched. This docstring is the pre-registration; the file is
committed alone, before any run of it that computes a statistic. Amendments are separate commits that say what had
been seen before them.

THE ESTIMAND (unchanged from row 417). E7 is design b (b-worked-examples-fading), world "base", arm worked_then_faded
against reference problem_solving, outcome the immediate check, learners in the top tercile t3 of general maths level
at the design's start (evaluate.group_masks). Per seed s and cell x, g_x(s) = (mean immediate score of the arm - mean
of the reference, over t3) / sqrt((sd_arm^2 + sd_ref^2) / 2) (row 108's eva_readout, unchanged). The estimand is
  D_r = E_s[ g_r(s) - g_REL(s) ],
the expected per-world standardised effect of design b's worked-examples arm under rival r minus the same under the
release base REL, over worlds drawn from the simulator's population of learners. It is a property of the world model
per learner; the number of learners simulated per world is a sampling setting of the readout, not part of it (the
world's learners are i.i.d. draws, classes are CLASS_SIZE 25 whatever N is, t3 is a tercile, and every whole-population
normalisation in world.py is a population moment whose expectation does not depend on N). So a run with more learners
per world estimates the same D_r with less sampling error; F2 below checks this on the data rather than assuming it.

THE METHOD: MORE LEARNERS PER DESIGN-WORLD RUN (N 1600 in place of design b's run.n_learners 400), DESIGN b ONLY.
Why this one, read from the code and from row 417's committed per-seed records (the only results looked at before
this registration; they are row 417's, published in diag/out/row417/):
  (i) common random numbers across the comparison's arms are ALREADY in place: evaluate.run_component builds one world
      per seed and runs each arm on W.branch(w), a deep copy carrying the same learners, the same pre-period state and
      the same rng state. The arm difference is already within-learner. Nothing more is to be had there without
      changing world.py's draw order (pinned).
 (ii) common random numbers between REL and the rival are ALREADY in place (same seed, same build), and buy almost
      nothing: on row 417's records the across-seed correlation of g_r and g_REL at E7 is -.42 to -.07 for the five
      cells (about 0 for most rivals, at most .74; .64 for the plant), because a rival's constants act on the whole pre-period
      (about a school year of days before design b starts) and the world diverges long before the design. Starting the
      rival's design from REL's pre-period state would buy correlation by deleting the rival's pre-period effect, which
      is part of D_r: a different estimand. Rejected.
(iii) a control variate on pre-period state needs a covariate whose expectation is known, or a per-learner adjustment.
      Per learner, the arm contrast is already paired on the same learners (i), so pre-state adjustment removes only
      the arm-by-pre-state interaction; per world, no pre-period statistic has an expectation known under the rival
      (the rival changes it). A covariate with an estimated mean would change the estimator and need its own floor.
      Rejected as weaker and riskier than (iv).
 (iv) more learners: per seed g's spread on row 417's records is SD .042-.073 across cells at n 133 learners in t3; a
      within-world sampling component scales as 1/N. N 1600 (t3 about 533) cuts that component's variance 4x. If all of
      the per-seed variance were within-world, the five SEs would fall from .0167-.0178 to about .009; if half were
      seed-level (the world's item draws), to about .013. Either clears .0167. Cost is linear in N and only design b is
      run (row 417 ran four designs per job).
  The seed is the only randomness drawn (spent seeds only; no derived sub-seeds, which would be new seeds in effect).
  At N 1600 a seed's world is a different realisation from its N 400 world (draws of size N shift every later draw),
  so row 426's and row 417's D are close to independent estimates of D_r; F2 treats them as independent, which, if
  anything, widens its tolerance a little (a shared prefix of draws can only correlate them positively).

THE READOUT (B426, defined below as b_readout, run per job on one spent seed): row 403b's rb_readout procedure
(row 115's adv_readout -> row 108's eva_readout) narrowed to design b's base world (quit_curve.RUNS_NEEDED =
[("b-worked-examples-fading", "base")], EVAL_KEYS E6 and E7), with the compiled plan's run.n_learners set to
params["n"] (asserted 400 before it is set), the release base asserted at every world install (row 403b's
_check_module, stats.base_kind), and each rival constant's value recorded at every install (row 400's stats.rival_took,
with the design world's own sets counted as MASKED). Specs: row403b_open_cells.on_base_spec({"set": <constants>}), the
constants row 400's RUN table gives (diag/row400_separability.RUN, unchanged). E6 is recorded and printed beside,
deciding nothing.

THE CELLS (fixed here): REL; the five unresolved rivals AEINT, EXPR, NSPAN, SUSE, VR1 (row 400's constants);
the advice plant PL_ADV (R188_NOHALF 0; row 417's F1, E7 D -.135 at S16, -.120 at 31 seeds); and six cells row 417
resolved at E7 (paired SE <= .0167 at 31 seeds), chosen to span its E7 D from about -.005 to +.08: RCOM
(response/common-rate, D +.081, SE .0145), NIG (coupling/no-intrinsic-growth, +.054, .0139), CURR
(lesson/curriculum-ceiling, +.042, .0134), M1F (spacing/m1f-failure-as-study, +.034, .0116), GHARD (gaming/hard-item,
-.002, .0117), O2PL (observation/2pl-items, -.004, .0163). Every cell at N 1600 on all 31 spent seeds (0-31 less 12).
S8 = 0-7, C8 = 8-11 and 13-16, A15 = 17-31; S16 = S8 + C8 (row 417's sets). Also REL2 (REL under a second name) at
N 1600, seed 0; and REL and PL_ADV at N 400, seed 0 (the identity floor F4).

THE E7 RULE (row 417's, unchanged, on the new records; D = g_r - g_REL paired by seed, SE its paired SE, z = D / SE,
classes by row 108's rule with margin .05 SD for REL's and r's g on the same seeds):
  CANDIDATE on a seed set: |z| >= 4 and (|D| >= .05 or REL's and r's g are settled in different classes).
  E7 reads CHANGES when a S16 CANDIDATE is CONFIRMED on A15 (same sign, |D| >= 3 SE, and |D| >= .05 or the classes
  differ there); NO CHANGE when FR31 holds (3 SE <= .05 on all 31 seeds) and there is neither a S16 CANDIDATE nor a
  CANDIDATE31; NOT SETTLED otherwise.
  RESOLVES (the row's target) for a cell when FR31 holds at N 1600: paired SE <= .05 / 3 (.016667, unrounded).
  CLASS BESIDE (row 417's precedence, with E7's status replaced by this row's and the other six comparisons' statuses
  carried from row 417's report, diag/out/row417/report.json, unchanged): (a) when every comparison is NO CHANGE;
  (b) when some comparison CHANGES or is NOT SETTLED and row 400 found the rival separable at some target (carried
  from row 417's report); (c) when some comparison CHANGES and no target separates it; (c?) when NOT SETTLED and none
  does.

FLOOR (first; nothing is read unless all pass; a failure is NOT READ, fixed by a dated amendment):
  F0  PLANT: PL_ADV's E7 at N 1600 is recovered with the right sign: D < 0 and a CANDIDATE on all 31 seeds
      (|z| >= 4 and (|D| >= .05 or the classes differ)), and E7 reads CHANGES by the rule above.
  F1  DERANGED CONTROL (family-matched, REL against REL at N 1600; deranged: within S8, within C8 and within A15 each
      seed is paired with the next seed of its set, cyclically, so no seed meets itself): no CANDIDATE at E7 on S16 nor
      on all 31 seeds. Its E7 SE on 31 seeds is reported (row 417's, at N 400: .019).
  F2  AGREEMENT AND REDUCTION on the six resolved cells and the plant (7 cells): for each, |D_426 - D_417| <=
      3 sqrt(SE_426^2 + SE_417^2), where D_417 and SE_417 are row 417's E7 paired D and SE on all 31 seeds (report.json
      per_cell <cell> advice comps E7 ALL31); and SE_426 < SE_417 on every one of the 7. Beside: the joint chi-square of
      the 7 z-differences (7 df) and its p, and the median SE ratio SE_426 / SE_417.
  F3  TOOK: every record of every cell has base_kind "rel"; every rival constant took its value at every design-world
      install except where the design world sets that key itself (MASKED, counted and reported), as row 417's F3; and
      N took: every N 1600 record has E7 n_arm = n_ref > 500 (t3 of 1600) and every N 400 record n_arm = n_ref = 133.
  F4  IDENTITY: the readout at N 400 reproduces row 417 exactly: for REL and PL_ADV at seed 0, E7's g and E6's g equal
      row 417's records' (row 417's per-seed records, read-only, from the row 417 scratch named by ROW417_RECORDS) to
      1e-12. So the only change between row 417's E7 and this row's is N (and the other three designs not run, which
      do not touch design b: each design builds its own world from the seed).
  FN  NULL: REL2 equals REL by digest at N 1600, seed 0.
VERDICT STRINGS (fixed here):
  "ROW 426: FLOOR PASS" | "ROW 426: FLOOR FAIL: NOT READ (<floors>)"
  "ROW 426: E7 RESOLVES FOR <cells> (E7 paired SE <se>, ...; N 1600, 31 seeds)" listing every one of the five that
    resolves (omitted when none does), and
  "ROW 426: E7 STILL DOES NOT RESOLVE FOR <cells> (E7 paired SE <se>, ...; N 1600, 31 seeds)" listing every one that
    does not (omitted when all do).
  per rival: "ROW 426 <rival>: E7 <NO CHANGE | CHANGES | NOT SETTLED> (D <d>, SE <se>; row 417: D <d>, SE <se>);
    with row 417's other six comparisons: <(a) DOES NOT CHANGE THE ADVICE | (b) SEPARABLE (row 400: <targets>); advice
    <CHANGES at <c> | NOT SETTLED at <cells>> | (c) CHANGES THE ADVICE AT <c>; NO TARGET SEPARATES IT | (c?) ADVICE NOT
    SETTLED AT <cells>; NO TARGET SEPARATES IT>; row 417: <class>"
  Every printed SE is printed to 4 places from the unrounded value; the resolution test uses the unrounded value.
CAVEATS: development evidence on spent seeds; every class rests on the release base before the three-constant
re-score, as row 417's; a switch as built may not produce its rival's own effect; the class beside carries six of
seven comparisons from row 417 at N 400 and only E7 is re-read here; separability is row 400's, carried; no seeds remain
to confirm a CANDIDATE31 on its own; N 1600 is a sampling setting of this readout, and the registered advice test (row
417's) stays at N 400 unless David adopts this readout.

COMPUTE AND PLACEMENT (local only; this container: 4 cores, 15 GB, cgroup memory.max unset, so the host's 15 GB binds;
1.9 GB free disk; another agent's job uses one core, so at most 3 workers). Measured by one timed unit each on spent
seed 0 before this commit (REL, design b only, through b_readout run directly on this tree; only wall seconds and peak
RSS were read, no statistic; outputs discarded):
  | job                         | jobs                         | s/job | peak RSS | device                    | limit |
  | B426 N 1600 (design b only) | 13 cells x 31 + 1 (REL2)     | 35    | 538 MB   | local, 3 workers, nice 10 | 15 GB |
  | B426 N 400 (design b only)  | 2 (F4)                       | 17    | 185 MB   | same                      | same  |
PROJECTION: 404 jobs, about 14,100 core-seconds, 1.3 h wall at 3 workers (x1.3 for the other agent's load: 1.7 h);
peak 3 x 538 MB = 1.6 GB. Records about 20 kB each (row 417's), under 10 MB. Launched detached (setsid nohup), resumable from
the per-job records (clone_lab), with a tracked watcher on its PID (timeout 2 h, restarted at its limit until the job
ends). Per-seed records stay in LDA_SCRATCH_DIR/row426/ (the session scratch); aggregates only in diag/out/row426/
(report.json, report.md).

    LDA_SCRATCH_DIR=<scratch> ROW417_RECORDS=<row 417 records dir> python3 diag/row426_e7_variance.py setup | go [hours] | report
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
WM = HERE.parent
sys.path.insert(0, str(HERE))
import row400_separability as R400  # noqa: E402
import release_base as RB  # noqa: E402  (on the path through row 400's import)
from clone_lab import Lab, Readout  # noqa: E402
import paths as _paths  # noqa: E402

REL = dict(RB.REL)
ROOT = _paths.scratch_root() / "row426"
OUT = HERE / "out" / "row426"
PYPATH = [str(HERE), str(WM / "lab")]
SELF_FILES = [f"{R400.layout.MODEL_REL}/diag/{f}" for f in ("row426_e7_variance.py", "row400_separability.py")]
S8, C8 = R400.S8, R400.C8
A15 = tuple(range(17, 32))
S16 = S8 + C8
ALL = S16 + A15
assert sorted(ALL) == sorted(set(range(32)) - {12})
MARGIN, K_CAND = R400.MARGIN, R400.K_CAND
FR_SE = MARGIN / 3
N_BIG, N_OLD = 1600, 400
DESIGN = ("b-worked-examples-fading", "base")
B_KEYS = ("E6", "E7")
FIVE = ["AEINT", "EXPR", "NSPAN", "SUSE", "VR1"]
AGREE = ["RCOM", "NIG", "CURR", "M1F", "GHARD", "O2PL"]
B426 = Readout.custom("row426_e7_variance:b_readout", {"n": N_BIG}, name="r426-b-n1600")
B400 = Readout.custom("row426_e7_variance:b_readout", {"n": N_OLD}, name="r426-b-n400")
ROW417_REPORT = HERE / "out" / "row417" / "report.json"


# ------------------------------------------------------------------------------------------------ job side
def b_readout(root, spec, seed, params):
    """Row 403b's rb_readout procedure on design b's base world only, at params['n'] learners, with the release base
    asserted at every install (stats.base_kind) and each rival constant's value recorded (stats.rival_took)."""
    import compile as C
    import quit_curve as QC
    import row403b_open_cells as R403B
    n = int(params["n"])
    QC.RUNS_NEEDED = [DESIGN]
    QC.EVAL_KEYS = {k: v for k, v in QC.EVAL_KEYS.items() if k in B_KEYS}
    assert all((v[0], v[1]) == DESIGN for v in QC.EVAL_KEYS.values()) and sorted(QC.EVAL_KEYS) == list(B_KEYS)
    _cd = C.compile_design

    def compile_design(spec_, *a, **k):
        plan = _cd(spec_, *a, **k)
        assert plan["design"] == DESIGN[0] and int(plan["run"]["n_learners"]) == N_OLD, plan["run"]
        plan["run"]["n_learners"] = n
        return plan

    C.compile_design = compile_design
    kind = R403B.base_kind(spec.get("set", {}))
    keys = sorted(k for k in spec.get("set", {}) if k not in REL)
    took, n_inst = [], [0]
    _sw = QC._set_world

    def set_world(W_, sets, defaults):
        _sw(W_, sets, defaults)
        R403B._check_module(W_, kind)
        n_inst[0] += 1
        took.append({"vals": {k: getattr(W_, k) for k in keys},
                     "design_sets": sorted(k for k in keys if k in sets and sets[k] != spec["set"][k])})

    QC._set_world = set_world
    r = R403B.R115.adv_readout(root, spec, seed, {})
    assert n_inst[0] >= 1, "no world was installed"
    r["stats"]["rival_took"] = took
    r["stats"]["base_kind"] = kind
    r["stats"]["n_learners"] = n
    return r


# ------------------------------------------------------------------------------------------------ parent side
def cells() -> dict:
    by_cell = {c: st for _rid, (c, st) in R400.RUN.items()}
    out = {"REL": {}}
    for c in FIVE + AGREE:
        out[c] = dict(by_cell[c])
    out["PL_ADV"] = dict(R400.PLANTS["PL_ADV"])
    return out


def rival_of() -> dict:
    return {c: rid for rid, (c, _st) in R400.RUN.items()}


def specs() -> dict:
    import row403b_open_cells as R403B
    sp = {nm: R403B.on_base_spec({"set": dict(st)}) for nm, st in cells().items()}
    sp["REL2"] = R403B.on_base_spec({})
    return sp


def lab():
    return Lab(ROOT / "lab", keep=ROOT / "records")


def setup():
    L = lab()
    if not L.meta_path.exists():
        sha = L.freeze(extra_files=SELF_FILES)
        print("clone at", sha, "in", L.dir, flush=True)
    for k, v in specs().items():
        L.add_spec(k, v)


def all_jobs(L):
    js = [L.job(B400, "edit", c, 0, pythonpath=PYPATH) for c in ("REL", "PL_ADV")]
    js.append(L.job(B426, "edit", "REL2", 0, pythonpath=PYPATH))
    for s in ALL:  # seed-major: every cell's seed s before seed s + 1, so a partial run is balanced across cells
        js += [L.job(B426, "edit", c, s, pythonpath=PYPATH) for c in cells()]
    return js


def go(hours=None):
    deadline = time.time() + float(hours) * 3600 if hours else None
    setup()
    L = lab()
    os.environ.pop("OVERRIDE", None)
    r = L.run(all_jobs(L), workers=int(os.environ.get("R426_WORKERS", "3")), deadline=deadline, nice=10)
    for f in r.get("failed", []):
        print("FAILED:", f, flush=True)
    print("left:", r["left"], "failed:", len(r.get("failed", [])), flush=True)


# ------------------------------------------------------------------------------------------------ the rule
def _by_seed(recs):
    return {r["seed"]: r for r in recs}


def _load(L, ro, cell, seeds):
    return _by_seed(L.load(ro, "edit", cell, seeds, strict=True))


def comp_cell(base, riv, c="E7"):
    """Row 400's adv_cells for one comparison: paired D, SE, z, both labels, the CANDIDATE and FR flags."""
    import numpy as np
    gb = np.asarray([r["stats"]["comp"][c]["g"] for r in base], float)
    gr = np.asarray([r["stats"]["comp"][c]["g"] for r in riv], float)
    m, se = R400._ms(gr - gb)
    lb, sb = R400._label(gb)
    lr, sr = R400._label(gr)
    cc = bool(sb and sr and lb != lr)
    z = m / se if se > 0 else (0.0 if m == 0 else math.copysign(math.inf, m))
    return {"D": m, "se": se, "z": z, "base": lb, "rival": lr, "class_change": cc,
            "candidate": bool(abs(z) >= K_CAND and (abs(m) >= MARGIN or cc)), "FR": bool(3 * se <= MARGIN)}


def _confirm(w):
    return bool(w["D"] != 0 and abs(w["D"]) >= 3 * w["se"] and (abs(w["D"]) >= MARGIN or w["class_change"]))


def e7_rule(base: dict, riv: dict, pair=None, c="E7") -> dict:
    """Row 417's E7 rule. base, riv: {seed: record}; pair maps a rival seed to its base seed (identity by default)."""
    pair = pair or {s: s for s in ALL}

    def pr(seeds):
        return [base[pair[s]] for s in seeds], [riv[s] for s in seeds]

    s16, a15, a31 = (comp_cell(*pr(x), c=c) for x in (S16, A15, ALL))
    conf = bool(s16["candidate"] and math.copysign(1, a15["D"]) == math.copysign(1, s16["D"]) and _confirm(a15))
    fr31, cand31 = bool(a31["FR"]), bool(a31["candidate"])
    st = "CHANGES" if conf else ("NO CHANGE" if fr31 and not s16["candidate"] and not cand31 else "NOT SETTLED")
    return {"status": st, "S16": s16, "A15": a15, "ALL31": a31, "FR31": fr31, "candidate31": cand31,
            "candidate": bool(s16["candidate"] or cand31)}


def _deranged():
    pair = {}
    for grp in (S8, C8, A15):
        g = list(grp)
        for i, s in enumerate(g):
            pair[s] = g[(i + 1) % len(g)]
    return pair


def _row417_records_dir() -> Path:
    p = os.environ.get("ROW417_RECORDS")
    if not p:
        raise SystemExit("ROW417_RECORDS (row 417's records directory, r400-e19/edit/<cell>/seed<s>.json) is not set")
    return Path(p)


def _klass(rid, statuses, seps):
    ch = [c for c, s in statuses.items() if s == "CHANGES"]
    ns = [c for c, s in statuses.items() if s == "NOT SETTLED"]
    if not ch and not ns:
        return "(a)", "(a) DOES NOT CHANGE THE ADVICE"
    if seps:
        tl = ", ".join(f"{t} {sp:.2f}" for t, sp in seps)
        adv = ("CHANGES at " + ", ".join(ch)) if ch else ("NOT SETTLED at " + ", ".join(ns))
        return "(b)", f"(b) SEPARABLE (row 400: {tl}); advice {adv}"
    if ch:
        return "(c)", f"(c) CHANGES THE ADVICE AT {', '.join(ch)}; NO TARGET SEPARATES IT"
    return "(c?)", f"(c?) ADVICE NOT SETTLED AT {', '.join(ns)}; NO TARGET SEPARATES IT"


def report():
    import numpy as np
    from scipy import stats as sst
    L = lab()
    r417 = json.loads(ROW417_REPORT.read_text())
    recs, missing = {}, {}
    for c in cells():
        r = _load(L, B426, c, ALL)
        if sorted(r) != sorted(ALL):
            missing[c] = sorted(set(ALL) - set(r))
        recs[c] = r
    small = {c: _load(L, B400, c, (0,)) for c in ("REL", "PL_ADV")}
    rel2 = _load(L, B426, "REL2", (0,))
    if missing or any(not v for v in small.values()) or not rel2:
        raise SystemExit(f"records missing: {missing}, small {[c for c, v in small.items() if not v]}, REL2 {bool(rel2)}")
    rel = recs["REL"]
    ok, res = {}, {}
    # F0
    pl = e7_rule(rel, recs["PL_ADV"])
    ok["F0"] = bool(pl["ALL31"]["D"] < 0 and pl["candidate31"] and pl["status"] == "CHANGES")
    res["F0"] = {"status": pl["status"], "ALL31": pl["ALL31"], "S16": pl["S16"], "A15": pl["A15"]}
    # F1
    dr = e7_rule(rel, rel, pair=_deranged())
    ok["F1"] = not dr["candidate"]
    res["F1"] = {"candidate_S16": dr["S16"]["candidate"], "candidate31": dr["candidate31"], "ALL31": dr["ALL31"],
                 "E7_se_31": dr["ALL31"]["se"], "row417_E7_se_31": r417["F2"]["E7_se_31"]}
    # F2
    agr, zs, ratios = {}, [], []
    for c in AGREE + ["PL_ADV"]:
        new = e7_rule(rel, recs[c])["ALL31"]
        old = r417["per_cell"][c]["advice"]["comps"]["E7"]["ALL31"]
        zd = (new["D"] - old["D"]) / math.sqrt(new["se"] ** 2 + old["se"] ** 2)
        agr[c] = {"D_426": new["D"], "SE_426": new["se"], "D_417": old["D"], "SE_417": old["se"], "z_diff": zd,
                  "agrees": bool(abs(zd) <= 3), "smaller_se": bool(new["se"] < old["se"]),
                  "se_ratio": new["se"] / old["se"]}
        zs.append(zd)
        ratios.append(new["se"] / old["se"])
    chi = float(np.sum(np.square(zs)))
    ok["F2"] = all(v["agrees"] and v["smaller_se"] for v in agr.values())
    res["F2"] = {"cells": agr, "chi2": chi, "df": len(zs), "p": float(sst.chi2.sf(chi, len(zs))),
                 "median_se_ratio": float(np.median(ratios))}
    # F3
    bad, masked = [], {}
    for c, st in cells().items():
        for s, r in recs[c].items():
            if r["stats"].get("base_kind") != "rel":
                bad.append(f"{c} s{s} base_kind {r['stats'].get('base_kind')}")
            e7 = r["stats"]["comp"]["E7"]
            if not (e7["n_arm"] == e7["n_ref"] and e7["n_arm"] > 500 and r["stats"].get("n_learners") == N_BIG):
                bad.append(f"{c} s{s} n {e7['n_arm']}/{e7['n_ref']}")
            for t in r["stats"].get("rival_took", []):
                for k, val in t["vals"].items():
                    if k in t["design_sets"]:
                        masked[f"{c}:{k}"] = masked.get(f"{c}:{k}", 0) + 1
                    elif val != type(val)(st[k]):
                        bad.append(f"{c} s{s} {k}={val}")
    for c, rr in small.items():
        e7 = rr[0]["stats"]["comp"]["E7"]
        if not (e7["n_arm"] == e7["n_ref"] == 133 and rr[0]["stats"].get("base_kind") == "rel"):
            bad.append(f"{c} N400 n {e7['n_arm']}/{e7['n_ref']}")
    ok["F3"] = not bad
    res["F3"] = {"bad": bad[:20], "n_bad": len(bad), "masked_installs": masked}
    # F4
    d417 = _row417_records_dir()
    f4 = {}
    for c, rr in small.items():
        old = json.loads((d417 / c / "seed0.json").read_text())["stats"]["comp"]
        f4[c] = {k: {"new": rr[0]["stats"]["comp"][k]["g"], "row417": old[k]["g"],
                     "equal": bool(abs(rr[0]["stats"]["comp"][k]["g"] - old[k]["g"]) <= 1e-12)} for k in B_KEYS}
    ok["F4"] = all(v["equal"] for x in f4.values() for v in x.values())
    res["F4"] = f4
    # FN
    ok["FN"] = rel2[0]["digest"] == rel[0]["digest"]
    floor_ok = all(ok.values())
    res["floor"] = ok
    lines = ["ROW 426: FLOOR PASS" if floor_ok else
             f"ROW 426: FLOOR FAIL: NOT READ ({', '.join(k for k, v in ok.items() if not v)})"]
    OUT.mkdir(parents=True, exist_ok=True)
    if not floor_ok:
        res["verdicts"] = lines
        (OUT / "report.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=float) + "\n")
        print("\n".join(lines))
        return
    ro = rival_of()
    per, se5 = {}, {}
    for c in FIVE:
        e = e7_rule(rel, recs[c])
        se5[c] = e["ALL31"]["se"]
        old = r417["per_cell"][c]
        oldE7 = old["advice"]["comps"]["E7"]["ALL31"]
        statuses = {x: v["status"] for x, v in old["advice"]["comps"].items()}
        statuses["E7"] = e["status"]
        klass, cl = _klass(ro[c], statuses, old.get("separable_row400") or [])
        line = (f"ROW 426 {ro[c]}: E7 {e['status']} (D {e['ALL31']['D']:+.3f}, SE {e['ALL31']['se']:.4f}; row 417: D "
                f"{oldE7['D']:+.3f}, SE {oldE7['se']:.4f}); with row 417's other six comparisons: {cl}; row 417: "
                f"{old['class']}")
        e6 = e7_rule(rel, recs[c], c="E6")["ALL31"]
        per[c] = {"rival": ro[c], "E7": e, "E6_beside": e6, "class": klass, "line": line, "row417_class": old["class"]}
    yes = {c: s for c, s in se5.items() if s <= FR_SE}
    no = {c: s for c, s in se5.items() if s > FR_SE}

    def lst(d):
        return ", ".join(f"{c} (E7 paired SE {s:.4f})" for c, s in d.items())
    if yes:
        lines.append(f"ROW 426: E7 RESOLVES FOR {lst(yes)}; N 1600, 31 seeds")
    if no:
        lines.append(f"ROW 426: E7 STILL DOES NOT RESOLVE FOR {lst(no)}; N 1600, 31 seeds")
    lines += [per[c]["line"] for c in FIVE]
    import numpy as np  # noqa: F811
    g_rel = np.asarray([rel[s]["stats"]["comp"]["E7"]["g"] for s in ALL])
    res.update({"verdicts": lines, "e7_se_31": se5, "per_cell": per, "clone_commit": L.meta["commit"],
                "beside": {"REL_E7_g_mean_N1600": float(g_rel.mean()), "REL_E7_g_sd_N1600": float(g_rel.std(ddof=1))},
                "seeds": {"S8": S8, "C8": C8, "A15": A15}, "n_learners": N_BIG})
    (OUT / "report.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=float) + "\n")
    write_md(res)
    print("\n".join(lines))


def write_md(res):
    L = ["# Row 426 report (generated by diag/row426_e7_variance.py report)", "", "```"] + res["verdicts"] + ["```", "",
         "## F2: agreement with row 417 on resolved cells (E7, all 31 seeds; D = rival - REL, paired SE)", "",
         "| cell | D 426 (N 1600) | SE 426 | D 417 (N 400) | SE 417 | z diff | SE ratio |", "|---|---:|---:|---:|---:|---:|---:|"]
    for c, v in res["F2"]["cells"].items():
        L.append(f"| {c} | {v['D_426']:+.4f} | {v['SE_426']:.4f} | {v['D_417']:+.4f} | {v['SE_417']:.4f} | "
                 f"{v['z_diff']:+.2f} | {v['se_ratio']:.2f} |")
    L += ["", f"Joint chi-square {res['F2']['chi2']:.2f} on {res['F2']['df']} df (p {res['F2']['p']:.3f}); median SE "
          f"ratio {res['F2']['median_se_ratio']:.2f}.", "",
          f"F1 deranged REL-against-REL E7 SE on 31 seeds: {res['F1']['E7_se_31']:.4f} (row 417 at N 400: "
          f"{res['F1']['row417_E7_se_31']:.4f}).", "",
          "## The five cells (E7 and, beside, E6; all 31 seeds)", "",
          "| cell | E7 D | E7 SE | E7 status | E6 D (beside) | E6 SE | class beside |", "|---|---:|---:|---|---:|---:|---|"]
    for c, v in res["per_cell"].items():
        e, e6 = v["E7"]["ALL31"], v["E6_beside"]
        L.append(f"| {c} | {e['D']:+.4f} | {e['se']:.4f} | {v['E7']['status']} | {e6['D']:+.4f} | {e6['se']:.4f} | "
                 f"{v['class']} |")
    L.append("")
    (OUT / "report.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "go":
        go(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        {"setup": setup, "report": report}[cmd]()
