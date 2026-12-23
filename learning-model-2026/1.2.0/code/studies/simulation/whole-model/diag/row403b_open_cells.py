"""
Handoff row 403, second part (R0809, R0812; David 21 Nov: "rerun the open ends at all 31 spent seeds on REL with row
108's rule"). Row 109 (B, 8 seeds), row 115 (16 seeds) and row 403's part 4 (8 seeds, on the release base) left E6, E7
and E9 OPEN at many ends of the 12 inputs run 4 dropped and of row 115's evaluator defaults, without any end moving them
at 3 SE. This row re-reads those open cells on all 31 spent seeds on the CURRENT release base, so they are no longer
8-seed readings. DEVELOPMENT EVIDENCE ON SPENT SEEDS (R0155): a reading, not a fit, a registration or a flight. No pinned
file is edited (world.py, patterns.py, the simulator-statistic files, flight2_*, score_flight2, mechanisms.yaml,
targets.yaml, target_registry.py); constants.yaml is not changed; no corpus is opened; spent seeds only (clone_lab
asserts it in every job). No held-out target is read: E6, E7 and E9 are evaluator advice comparisons, not targets.
This docstring is the pre-registration; the file is committed alone, before any run of it.

THE BASE. release_base.py, imported, never retyped: every on-base spec is {"set": {**release_base.REL, <variant>},
"harness": {**release_base.HARNESS, <variant>}} and a variant may not change a REL key. Every job wraps quit_curve's
_set_world (the one place row 108's readout installs a design world) and calls release_base.assert_module(world) on each
install of an on-base spec, recording the REL keys' values it found (stats.rel_took). Since row 403 Addendum 1 the base
gained R56_POT .11248 (R0624), so nothing from row 403's runs is reused as a reading; row 403 A1's records serve only as
the reproduction control (FL1). One spec is deliberately off the base: R0 = REL with R56_POT 0 (row 403 A1's base).
The clone: lab/clone_lab.py frozen at HEAD, edit/ = HEAD + diag/row115_slot_tau.patch (SLOT_TAU = .05, the literal;
inert at default, row 115 FL0), as in row 403, so row 115's SLOT_TAU alternative can run.

READOUTS (row 115's adv_readout, so row 115's plan plumbing applies; wrapped by rb_readout below):
  "rb-full"  row 108's eva_readout, every design (E1-E13).
  "rb-bc"    the same, narrowed to designs b (worked examples) and c (leaderboard) on the base world, keys E6-E9: the
             only designs E6, E7 and E9 read. Measured on seed 0 (diag/out/row403b/timing.json): b 15.9 s and c 4.7 s of
             the full readout's about 70 s. Each design builds its own world from the seed, so narrowing should not move
             E6, E7 or E9; FL0 checks that it does not, bit for bit.
  "rb-e19"   designs a (base and no_quitting worlds), b and c, keys E1-E9 (row 26b's readout; not run here).
  "rb-e10"   row 109's e10_readout (design d only), for the E10 reproduction check.

THE ENDS (34). Row 109's 24 (R109.DROPPED at each end of R109.ranges(): G_STAB, S0, NOTICE_K, REFUTE, SKIP_PAV, MIS_K,
PK0, SC_MAX, ANSWER_AI_P, G_UNANCHORED, G_LESSON, PROF_RATE, lo and hi) and row 115's ten open full-readout alternatives
(R115.KNOBS): SLOT_TAU lo/hi, phase.order interleaved, phase.hints off, pop.prior_attainment novice/advanced,
CHOOSE_NEWEST lo/hi, CHOOSE_COMPOSITE lo/hi. Every one of the 34 read OPEN at E6, E7 or E9 in row 403's part 4 (8 seeds).
Not rerun: above_factor and prior_spread narrow (settled in row 115 and in row 403's part 4 at E9), the E10-only
alternatives (E10 is held out of the advice, R0822). Each end runs on "rb-bc" at all 31 spent seeds (0-31 less 12).

THE RULE (row 108's, imported from diag/row108_advice.py: summarise, classify; M .05 SD, a judgement; .02 and .10
printed beside, deciding nothing; K 3). Primary: each end's own 31 seeds summarised by row 108's rule (g = paired
difference / pooled learner SD per seed; I3 = g-bar +- 3 SE; SETTLED FOR ADVICE: ARM AHEAD if I3 >= +m, NO MATERIAL
DIFFERENCE inside (-m, +m), REFERENCE AHEAD if <= -m, else OPEN: SIGN CLEAR or SIGN NOT SETTLED). Beside, deciding
nothing: row 109's paired end (b_end: REL's g plus the mean paired shift, SEs combined), the paired shift with its SE and
whether it moves at 3 SE, and whether the end reaches the comparison at all (per-seed d bit-identical to REL's = DOES NOT
REACH). Each end's label is also set against its row 403 part-4 label (8 seeds, base before R56_POT) with row 403's
change_line, as "(old at 8 seeds)".

VERDICT STRINGS (fixed here). For each comparison c in E6, E7, E9, with REL's 31-seed label B:
  base line:  "ROW 403b BASE <c>: <B>" and, against row 403 A1's 31-seed label, row 403's change_line with "ROW 403b"
              ("ROW 403b: <c> base UNCHANGED (<old>)" or "... CHANGED (<old> -> <new>) [tag]").
  per end:    "ROW 403b <c> AT <end>: <label>" (g, SE, I3, shift, moves, reaches beside).
  verdict, if B is SETTLED in class X:
      "ROW 403b <c>: RECOMMENDATION CHANGES AT <end (label)>; ..."   if any end is SETTLED in a class other than X;
      else "ROW 403b <c>: SETTLED FOR ADVICE AT EVERY END (<X>; <n> ends, 31 seeds)" if every reaching end is SETTLED
           in X (an end that does not reach counts as X);
      else "ROW 403b <c>: NOT RESOLVED AT 31 SEEDS AT <ends> (NO END SETTLES IN ANOTHER CLASS)".
  verdict, if B is OPEN (sign s, + - or 0 at 3 SE):
      "ROW 403b <c>: BASE OPEN (<B>); SIGN REVERSES AT <ends>" if any end is SETTLED in the class of the opposite sign
           (ARM AHEAD for s -, REFERENCE AHEAD for s +) or is OPEN with sign clear opposite to s;
      else "ROW 403b <c>: BASE OPEN (<B>); NO END REVERSES ITS SIGN; SETTLED <class> AT <ends>; ...; OPEN AT <ends>"
           (classes listed in the order ARM AHEAD, NO MATERIAL DIFFERENCE, REFERENCE AHEAD; empty ones left out).
  advice line: "ROW 403b ADVICE: NO ADVICE LABEL CHANGES" or "ROW 403b ADVICE: <c> CHANGES AT <ends>", where an advice
      label changes at an end if the end is SETTLED in a class other than B's (B settled) or reverses the sign (B open).
      The advice in force: E6 and E9 no material difference; E7 disclosed open, sign clear (R0824).
  overall: "ROW 403b: FLOOR PASS; " + the three verdicts, or "ROW 403b: FLOOR FAIL: NOT READ (<checks>)".
E1, E2 and E3 are not read here (row 403's part 4 found no recommendation change at any end; they are row 26b's).
E10 is held out of the advice (R0822) and is reported only as a reproduction check:
  "ROW 403b E10 REPRODUCTION: EQUALS ROW 403 A1 ON ALL 31 SEEDS (g <g>; HELD OUT OF THE ADVICE, R0822)" or
  "ROW 403b E10 REPRODUCTION: DIFFERS FROM ROW 403 A1 AT <n> SEEDS (g <new> against <old>; HELD OUT OF THE ADVICE,
  R0822)", comparing E10's per-seed d and g on the current REL ("rb-e10", 31 seeds) with row 403 A1's kept REL records.
  It gates nothing and labels nothing.

FLOOR (nothing above is read unless FL0-FL5 pass; a failure is fixed only by a dated amendment committed before the read
it affects, and the registered verdict is reported beside the amended one). Centres written before any run:
  FL0 NARROWING: on REL seeds 0 and 1, "rb-bc"'s comp E6, E7, E9 equal "rb-full"'s exactly, and "rb-e10"'s comp E10
      equals "rb-full"'s exactly. Centre: identical (each design builds its own world from the seed).
  FL1 REPRODUCTION: R0 ("rb-full", seeds 0 and 1) equals row 403 A1's kept REL records (diag/out/row403/a1/records/
      rb-n400/edit/REL) by digest, E and comp. Centre: identical (since row 403 A1's clone world.py changed only by the
      R56 and R188 builds, both off at R56_POT 0 and R188_RED 0; the patch is the same). Shows that every difference
      between REL and row 403 A1 is R56_POT.
  FL2 DETERMINISM: RELX (REL under another name) equals REL by digest, "rb-bc", seeds 0 and 1.
  FL3 THE JOBS RAN ON THE BASE: every on-base record's stats.rel_took equals release_base.REL (assert_settings, parent
      side, as well as the job's assert_module), and R0's took R56_POT 0 with every other key at REL. Reported beside,
      deciding nothing: whether R56_POT reaches E6, E7, E9 (REL against R0, "rb-full", seeds 0-1).
  FL4 PLANTS ON REL'S OWN RECORDS ("rb-bc", 31 seeds; row 109's Amendment 1 lesson: build plants from the base's own
      records, never on a real point):
      a  sign: for each of E6, E7, E9, REL's per-seed g minus .30 SD must read SETTLED FOR ADVICE: REFERENCE AHEAD,
         and that planted set negated must read SETTLED FOR ADVICE: ARM AHEAD, with change_line tagging the pair
         [RECOMMENDATION CHANGES];
      b  direction: for each of E6, E9 whose REL label is NO MATERIAL DIFFERENCE, +.10 and -.10 SD added to the per-seed
         g must read ARM AHEAD and REFERENCE AHEAD (if neither is NO MATERIAL DIFFERENCE, FL4b is "not applicable");
      c  the verdict machinery: a planted end PLANT+ (REL's own records, +.10 SD on E6's and E9's g) and an end SAME (REL's
         own records unchanged), passed with the real ends to this file's verdict function, must give: SAME's label
         equal to B with shift exactly 0 and moves False, for E6, E7, E9; PLANT+ named among the ends that change E6
         and E9 when their B is NO MATERIAL DIFFERENCE (PLANT+ and SAME are removed before the real verdicts are printed).
  FL5 INERT, FAMILY-MATCHED: INF = FACT_G_STAB x2 (30; read only by world.fact_update_stability, on the fact path that
      designs b and c never call), seeds 0-7: "rb-bc" comp E6, E7, E9 bit-identical to REL's on every seed (centre
      exactly 0), and "rb-e10" comp E10 differs from REL's on at least one seed (the constant took).
  FL6 DERANGED CONTROL (reported, deciding nothing): REL's 31 seeds paired with a derangement of themselves (seed i
      against seed pi(i), pi a fixed derangement, no fixed point) as an "end": mean paired shift 0 to rounding, moves
      False, for E6, E7, E9.

PRIORS (before any run). R56_POT is potentiation of a study after a same-day failed attempt (row 56); designs b and c
include failed attempts and lessons, so it may reach E6, E7, E9 a little (row 56: the KA battery's B6 moved). Row 403's
part 4 found E6 and E9 near zero (|g| < .045) and E7 near -.06 to -.12 at every end; at 31 seeds I3's half-width is
about a third of 8 seeds', so most E6 and E9 ends should settle NO MATERIAL DIFFERENCE; E7 likely stays OPEN with sign
clear (-) at many ends, settling REFERENCE AHEAD at some; a reversal of sign at any end would be a surprise.

COMPUTE AND PLACEMENT (docs/notes/RENTED-COMPUTE-LESSONS.md section 11; local only, no rented machine):
  | job                     | n    | measured s/job                 | peak memory      | source                        | device                 | limit             |
  | rb-bc (b + c designs)   | 1095 | about 24 (15.9 + 4.7 + start)  | about 140 MB     | diag/out/row403b/timing.json  | local, 4 workers, nice 10 | bash cgroup 13,674 MB (4 x .14 GB) |
  | rb-full                 | 4    | 68.8 (row 403's mean)          | about 140-400 MB | diag/out/row403/part4_plan.json; timing.json | local          | same              |
  | rb-e10                  | 39   | about 3                        | about 140 MB     | timing.json (design d .3 s)   | local                  | same              |
  Projected wall: (1095 x 24 + 4 x 69 + 39 x 3) / 4 = about 1.9 h (x1.2: 2.3 h). Local is the only measured device and
  fits the memory limit with a wide margin; a CPU-bound numpy job of 24 s gains nothing from a GPU. Stages in order:
  (1) floor and base (FL0-FL5 jobs, REL "rb-bc" and "rb-e10" at 31 seeds), (2) the 34 ends. Launched detached (setsid
  nohup) with a tracked watcher beside it (pgrep loop, sleep 120, timeout 7200000, restarted at its limit), resumable
  (a finished record is never re-run; checkpoint = the per-job record files). Scratch and per-seed records under
  shared.paths.scratch_root() (LDA_SCRATCH_DIR = the session scratchpad); only aggregates are committed, in
  diag/out/row403b/ (report.json, report.md).

    LDA_SCRATCH_DIR=<scratch> python3 diag/row403b_open_cells.py setup
    LDA_SCRATCH_DIR=<scratch> python3 diag/row403b_open_cells.py go [hours]
    LDA_SCRATCH_DIR=<scratch> python3 diag/row403b_open_cells.py report
"""
from __future__ import annotations

import copy
import json
import math
import os
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
WM = HERE.parent
REPO = WM.parents[2]
sys.path.insert(0, str(WM))
import release_base as RB  # noqa: E402  (the release base, defined once: R0813)
sys.path.remove(str(WM))
sys.path.insert(0, str(HERE))
import row108_advice as R108  # noqa: E402  (row 108's rule and readout)
import row109_dropped_inputs as R109  # noqa: E402  (row 109's ends, paired end, E10-only readout)
import row115_eval_defaults as R115  # noqa: E402  (row 115's alternatives and plumbing)
sys.path.insert(0, str(WM / "lab"))
from clone_lab import Lab, Readout, SPENT  # noqa: E402
sys.path.remove(str(WM / "lab"))
sys.path.insert(0, str(REPO / "shared"))
import paths as _paths  # noqa: E402
sys.path.remove(str(REPO / "shared"))

SCR = _paths.scratch_root() / "row403b" / "lab"
KEEP = _paths.scratch_root() / "row403b" / "records"
OUT = HERE / "out" / "row403b"
R403 = HERE / "out" / "row403"
PYPATH = [str(HERE), str(WM / "lab")]
SEEDS = sorted(SPENT)
assert len(SEEDS) == 31
S8 = SEEDS[:8]
REL = dict(RB.REL)
HARNESS = dict(RB.HARNESS)
CELLS = ["E6", "E7", "E9"]
RUNS = {"bc": [("b-worked-examples-fading", "base"), ("c-third-grade-leaderboard", "base")],
        "e19": [("a-spaced-retrieval", "base"), ("a-spaced-retrieval", "no_quitting"),
                ("b-worked-examples-fading", "base"), ("c-third-grade-leaderboard", "base")]}
KEYS = {"bc": ["E6", "E7", "E8", "E9"], "e19": [f"E{i}" for i in range(1, 10)]}
FULL = Readout.custom("row403b_open_cells:rb_readout", {"part": "full"}, name="rb-full")
BC = Readout.custom("row403b_open_cells:rb_readout", {"part": "bc"}, name="rb-bc")
E10R = Readout.custom("row403b_open_cells:rb_readout", {"part": "e10", "e10": True}, name="rb-e10")
R115_ENDS = [("SLOT_TAU", "lo"), ("SLOT_TAU", "hi"), ("phase.order", "interleaved"), ("phase.hints", "off"),
             ("pop.prior_attainment", "novice"), ("pop.prior_attainment", "advanced"), ("CHOOSE_NEWEST", "lo"),
             ("CHOOSE_NEWEST", "hi"), ("CHOOSE_COMPOSITE", "lo"), ("CHOOSE_COMPOSITE", "hi")]
PLANT_SD = 0.10
FLIP_SD = 0.30
FG_INERT = 30.0
OPPOSITE = {"ARM AHEAD": "REFERENCE AHEAD", "REFERENCE AHEAD": "ARM AHEAD"}
ORDER = ["ARM AHEAD", "NO MATERIAL DIFFERENCE", "REFERENCE AHEAD"]


# ------------------------------------------------------------------------------------------------ job side
def base_kind(sets: dict) -> str:
    """'rel' (the release base), 'rel_qc0' (the base with QUIT_CURVE 0 only; row 26b's second base) or 'off'."""
    if all(k in sets and sets[k] == v for k, v in REL.items()):
        return "rel"
    if sets.get("QUIT_CURVE") == 0 and all(k in sets and sets[k] == v for k, v in REL.items() if k != "QUIT_CURVE"):
        return "rel_qc0"
    return "off"


def _check_module(W_, kind):
    if kind == "rel":
        RB.assert_module(W_)
    elif kind == "rel_qc0":
        bad = {k: getattr(W_, k) for k, v in REL.items() if k != "QUIT_CURVE" and getattr(W_, k) != v}
        assert not bad and W_.QUIT_CURVE == 0, ("not the release base with QUIT_CURVE 0", bad, W_.QUIT_CURVE)


def rb_readout(root, spec, seed, params):
    """row 115's adv_readout (row 108's eva_readout or row 109's e10_readout), narrowed to params['part']'s designs,
    with the base asserted on every design world installed and the REL keys' values recorded (stats.rel_took)."""
    import quit_curve as QC
    import world as W
    part = params.get("part", "full")
    if part in RUNS:
        keep = RUNS[part]
        QC.RUNS_NEEDED = [rw for rw in QC.RUNS_NEEDED if rw in keep]
        QC.EVAL_KEYS = {k: v for k, v in QC.EVAL_KEYS.items() if k in KEYS[part]}
        assert sorted(QC.RUNS_NEEDED) == sorted(keep), QC.RUNS_NEEDED
        assert sorted(QC.EVAL_KEYS) == sorted(KEYS[part]) and all((v[0], v[1]) in keep for v in QC.EVAL_KEYS.values())
    kind = base_kind(spec.get("set", {}))
    took = []
    _sw = QC._set_world

    def set_world(W_, sets, defaults):
        _sw(W_, sets, defaults)
        _check_module(W_, kind)
        took.append({k: getattr(W_, k) for k in REL})

    QC._set_world = set_world
    r = R115.adv_readout(root, spec, seed, params)
    assert took, "no world was installed"
    assert W is sys.modules["world"]
    r["stats"]["rel_took"] = [dict(t) for t in {json.dumps(t, sort_keys=True): t for t in took}.values()]
    r["stats"]["base_kind"] = kind
    r["stats"]["part"] = part
    return r


# ------------------------------------------------------------------------------------------------ parent side
def on_base_spec(delta: dict) -> dict:
    for k in REL:
        assert k not in delta.get("set", {}), f"a variant may not change the base key {k}"
    s = {"set": {**REL, **delta.get("set", {})}, "harness": {**HARNESS, **delta.get("harness", {})}}
    if delta.get("plan"):
        s["plan"] = {"row115": copy.deepcopy(delta["plan"])}
    RB.assert_settings(s["set"], "row 403b spec")
    return s


def ends() -> dict:
    """{end name: spec delta}, the 34 ends in registered order."""
    rg = R109.ranges()
    out = {}
    for c in R109.DROPPED:
        out[f"{c}_lo"] = {"set": {c: rg[c][0]}}
        out[f"{c}_hi"] = {"set": {c: rg[c][2]}}
    for k, a in R115_ENDS:
        out[f"{k}_{a}"] = copy.deepcopy(R115.KNOBS[k][2][a])
    assert len(out) == 34
    return out


def specs() -> dict:
    sp = {"REL": on_base_spec({}), "RELX": on_base_spec({}),
          "R0": {"set": {**REL, "R56_POT": 0}, "harness": dict(HARNESS)},
          "INF": on_base_spec({"set": {"FACT_G_STAB": FG_INERT}})}
    for e, d in ends().items():
        sp[f"END_{e}"] = on_base_spec(d)
    return sp


def lab():
    return Lab(SCR, keep=KEEP)


def setup():
    L = lab()
    sha = L.freeze()
    L.apply_patch(R115.PATCH, label="row115_slot_tau.patch (SLOT_TAU = .05, the literal)")
    for k, v in specs().items():
        L.add_spec(k, v)
    print("clone at", sha, "in", L.dir)


def _run(L, jobs, deadline):
    r = L.run(jobs, workers=4, deadline=deadline)
    for f in r.get("failed", []):
        print("FAILED:", f, flush=True)
    assert not r.get("failed"), "jobs failed"
    return r["left"] == 0


def go(hours):
    deadline = time.time() + float(hours) * 3600
    L = lab()
    j = lambda ro, sp, s: L.job(ro, "edit", sp, s, pythonpath=PYPATH)  # noqa: E731
    stages = [
        [j(FULL, "REL", s) for s in (0, 1)] + [j(FULL, "R0", s) for s in (0, 1)]
        + [j(BC, "REL", s) for s in SEEDS] + [j(BC, "RELX", s) for s in (0, 1)] + [j(BC, "INF", s) for s in S8]
        + [j(E10R, "REL", s) for s in SEEDS] + [j(E10R, "INF", s) for s in S8],
        [j(BC, f"END_{e}", s) for e in ends() for s in SEEDS],
    ]
    for i, jobs in enumerate(stages):
        t0 = time.time()
        if not _run(L, jobs, deadline):
            return print("chunk ended; run go again", flush=True)
        print(f"stage {i + 1} done in {time.time() - t0:.0f} s", flush=True)
    print("all runs done; run report", flush=True)


# ------------------------------------------------------------------------------------------------ reading
def _load(L, ro, spec, seeds):
    r = L.load(ro, "edit", spec, seeds, strict=True)
    assert len(r) == len(seeds), (ro.name, spec, len(r), len(seeds))
    return sorted(r, key=lambda x: x["seed"])


def _comp(recs, c, f):
    return [r["stats"]["comp"][c][f] for r in recs]


def _cls(label):
    return label.split(": ", 1)[1] if label.startswith("SETTLED") else None


def change_line(x, old, new, head="ROW 403b:"):
    if old == new:
        return f"{head} {x} UNCHANGED ({old})"
    so, sn = old.startswith("SETTLED"), new.startswith("SETTLED")
    tag = ("RECOMMENDATION CHANGES" if so and sn else "NOW OPEN" if so else "NOW SETTLED" if sn else "OPEN, OTHER KIND")
    return f"{head} {x} CHANGED ({old} -> {new}) [{tag}]"


def summ(gs, ds):
    return R108.summarise(list(gs), list(ds))


def read_end(base_recs, base_sum, end_recs, c):
    """Primary: the end's own seeds by row 108's rule; beside: row 109's paired end and the paired shift."""
    import numpy as np
    s = summ(_comp(end_recs, c, "g"), _comp(end_recs, c, "d"))
    pe = R109.b_end(None, base_recs, end_recs, c, base_sum)
    d0, d1 = np.array(_comp(base_recs, c, "d")), np.array(_comp(end_recs, c, "d"))
    return {"g": s["g"], "se": s["se_g"], "I3": s["primary"]["I3"], "label": s["primary"]["label"],
            "settled": s["primary"]["settled"], "sign_k3": s["primary"]["sign_k3"], "sensitivity": s["sensitivity"],
            "d": s["d"], "se_d": s["se_d"], "shift": pe["shift"], "se_shift": pe["se_shift"], "moves": bool(pe["moves"]),
            "paired_label": pe["primary"]["label"], "reaches": not bool(np.array_equal(d0, d1))}


def reverses(base, e):
    """An end reverses an OPEN base's sign: SETTLED in the opposite sign's class, or OPEN with the opposite clear sign."""
    s = base["sign_k3"]
    if s == "0":
        return False
    want = "ARM AHEAD" if s == "-" else "REFERENCE AHEAD"
    if e["settled"]:
        return _cls(e["label"]) == want
    return e["sign_k3"] not in ("0", s)


def verdict(c, base, rows):
    """The registered verdict for comparison c, and the ends whose advice label changes."""
    B = base["label"]
    if base["settled"]:
        X = _cls(B)
        ch = [(e, v["label"]) for e, v in rows.items() if v["reaches"] and v["settled"] and _cls(v["label"]) != X]
        if ch:
            return (f"ROW 403b {c}: RECOMMENDATION CHANGES AT " + "; ".join(f"{e} ({lb})" for e, lb in ch),
                    [e for e, _ in ch])
        op = [e for e, v in rows.items() if v["reaches"] and not v["settled"]]
        if not op:
            return f"ROW 403b {c}: SETTLED FOR ADVICE AT EVERY END ({X}; {len(rows)} ends, 31 seeds)", []
        return f"ROW 403b {c}: NOT RESOLVED AT 31 SEEDS AT {', '.join(op)} (NO END SETTLES IN ANOTHER CLASS)", []
    rev = [e for e, v in rows.items() if v["reaches"] and reverses(base, v)]
    if rev:
        return f"ROW 403b {c}: BASE OPEN ({B}); SIGN REVERSES AT {', '.join(rev)}", rev
    parts = []
    for k in ORDER:
        es = [e for e, v in rows.items() if v["settled"] and _cls(v["label"]) == k]
        if es:
            parts.append(f"SETTLED {k} AT {', '.join(es)}")
    op = [e for e, v in rows.items() if not v["settled"]]
    if op:
        parts.append(f"OPEN AT {', '.join(op)}")
    return f"ROW 403b {c}: BASE OPEN ({B}); NO END REVERSES ITS SIGN; " + "; ".join(parts), []


def report():
    import numpy as np
    L = lab()
    out = {"label": "DEVELOPMENT EVIDENCE ON SPENT SEEDS (R0155); a reading on the current release base, not a fit",
           "commit": L.meta["commit"], "base": {"set": REL, "harness": HARNESS}, "margin": R108.M,
           "margins_beside": R108.M_SENS, "k": R108.K, "seeds": SEEDS}
    a1 = json.loads((R403 / "a1" / "report.json").read_text())
    run1 = json.loads((R403 / "report.json").read_text())
    k403 = lambda ro, s: json.loads((R403 / "a1" / "records" / ro / "edit" / "REL" / f"seed{s}.json").read_text())  # noqa: E731
    # ---------------- floor
    full_rel, full_r0 = _load(L, FULL, "REL", [0, 1]), _load(L, FULL, "R0", [0, 1])
    bc_rel = _load(L, BC, "REL", SEEDS)
    bc_by = {r["seed"]: r for r in bc_rel}
    e10_rel = _load(L, E10R, "REL", SEEDS)
    e10_by = {r["seed"]: r for r in e10_rel}
    FL0 = {"bc_equals_full": {r["seed"]: all(bc_by[r["seed"]]["stats"]["comp"][c] == r["stats"]["comp"][c] for c in CELLS)
                              for r in full_rel},
           "e10_equals_full": {r["seed"]: e10_by[r["seed"]]["stats"]["comp"]["E10"] == r["stats"]["comp"]["E10"]
                               for r in full_rel}}
    FL0["pass"] = all(FL0["bc_equals_full"].values()) and all(FL0["e10_equals_full"].values())
    FL1 = {r["seed"]: {"digest": r["digest"] == k403("rb-n400", r["seed"])["digest"],
                       "E": r["stats"]["E"] == k403("rb-n400", r["seed"])["stats"]["E"],
                       "comp": r["stats"]["comp"] == k403("rb-n400", r["seed"])["stats"]["comp"]} for r in full_r0}
    FL1 = {"seeds": FL1, "pass": all(all(v.values()) for v in FL1.values())}
    relx = _load(L, BC, "RELX", [0, 1])
    FL2 = {"RELX_equals_REL": {r["seed"]: r["digest"] == bc_by[r["seed"]]["digest"] for r in relx}}
    FL2["pass"] = all(FL2["RELX_equals_REL"].values())
    bad = []
    inf_bc, inf_e10 = _load(L, BC, "INF", S8), _load(L, E10R, "INF", S8)
    for name, recs in (("REL full", full_rel), ("REL bc", bc_rel), ("RELX", relx), ("REL e10", e10_rel),
                       ("INF bc", inf_bc), ("INF e10", inf_e10)):
        for r in recs:
            if r["stats"]["base_kind"] != "rel":
                bad.append(f"{name} seed {r['seed']}: base_kind {r['stats']['base_kind']}")
            for t in r["stats"]["rel_took"]:
                try:
                    RB.assert_settings(t, name)
                except AssertionError as e:
                    bad.append(str(e))
    r0_want = {**REL, "R56_POT": 0}
    r0_ok = all(all(t[k] == v for k, v in r0_want.items()) for r in full_r0 for t in r["stats"]["rel_took"])
    FL3 = {"bad": bad, "R0_took": r0_ok, "pass": not bad and r0_ok,
           "R56_POT_reaches_beside": {c: any(a["stats"]["comp"][c] != b["stats"]["comp"][c] for a, b in zip(full_rel, full_r0))
                                      for c in CELLS + ["E1", "E2", "E3", "E10"]}}
    base = {}
    for c in CELLS:
        s = summ(_comp(bc_rel, c, "g"), _comp(bc_rel, c, "d"))
        base[c] = {"g": s["g"], "se": s["se_g"], "se_g": s["se_g"], "I3": s["primary"]["I3"], "label": s["primary"]["label"],
                   "settled": s["primary"]["settled"], "sign_k3": s["primary"]["sign_k3"], "sensitivity": s["sensitivity"],
                   "d": s["d"], "se_d": s["se_d"]}
    # FL4
    fl4a = {}
    for c in CELLS:
        g = np.array(_comp(bc_rel, c, "g")) - FLIP_SD
        d = _comp(bc_rel, c, "d")
        p1 = summ(g, d)["primary"]["label"]
        p2 = summ(-g, [-x for x in d])["primary"]["label"]
        ln = change_line(f"{c} (planted)", p1, p2)
        fl4a[c] = {"planted": p1, "negated": p2, "line": ln,
                   "pass": p1 == "SETTLED FOR ADVICE: REFERENCE AHEAD" and p2 == "SETTLED FOR ADVICE: ARM AHEAD"
                   and ln.endswith("[RECOMMENDATION CHANGES]")}
    fl4b = {}
    for c in ("E6", "E9"):
        if base[c]["label"] != "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE":
            fl4b[c] = {"applicable": False}
            continue
        r_ = {}
        for sgn, want in ((+1, "SETTLED FOR ADVICE: ARM AHEAD"), (-1, "SETTLED FOR ADVICE: REFERENCE AHEAD")):
            lb = summ([x + sgn * PLANT_SD for x in _comp(bc_rel, c, "g")], _comp(bc_rel, c, "d"))["primary"]["label"]
            r_[f"{sgn * PLANT_SD:+.2f}"] = {"label": lb, "pass": lb == want}
        fl4b[c] = {"applicable": True, **r_, "pass": all(v["pass"] for v in r_.values())}
    FL4b_pass = all(v.get("pass", True) for v in fl4b.values())

    def plant_recs(add):
        out_ = []
        for r in bc_rel:
            q = copy.deepcopy(r)
            for c, v in add.items():
                q["stats"]["comp"][c]["g"] += v
            out_.append(q)
        return out_

    fake = {"PLANT+": plant_recs({"E6": PLANT_SD, "E9": PLANT_SD}), "SAME": plant_recs({})}
    fl4c = {}
    for c in CELLS:
        rows = {e: read_end(bc_rel, base[c], recs, c) for e, recs in fake.items()}
        rows["PLANT+"]["reaches"] = True  # the plant edits g only; d (the reach test) is REL's own
        v, chg = verdict(c, base[c], rows)
        same = rows["SAME"]
        ok = same["label"] == base[c]["label"] and same["shift"] == 0 and not same["moves"]
        if c in ("E6", "E9") and base[c]["label"] == "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE":
            ok = ok and "PLANT+" in chg
        fl4c[c] = {"verdict": v, "changes": chg, "pass": ok}
    FL4 = {"a_sign": fl4a, "b_direction": fl4b, "c_machinery": fl4c,
           "pass": all(v["pass"] for v in fl4a.values()) and FL4b_pass and all(v["pass"] for v in fl4c.values())}
    FL5 = {"bc_bit_identical": {r["seed"]: all(r["stats"]["comp"][c] == bc_by[r["seed"]]["stats"]["comp"][c] for c in CELLS)
                                for r in inf_bc},
           "e10_took": any(r["stats"]["comp"]["E10"] != e10_by[r["seed"]]["stats"]["comp"]["E10"] for r in inf_e10)}
    FL5["pass"] = all(FL5["bc_bit_identical"].values()) and FL5["e10_took"]
    n = len(SEEDS)
    pi = [(i + 1) % n for i in range(n)]  # a fixed derangement: every seed against the next
    der = [bc_rel[i] for i in pi]
    FL6 = {c: {k: read_end(bc_rel, base[c], der, c)[k] for k in ("shift", "se_shift", "moves")} for c in CELLS}
    checks = {"FL0": FL0["pass"], "FL1": FL1["pass"], "FL2": FL2["pass"], "FL3": FL3["pass"], "FL4": FL4["pass"],
              "FL5": FL5["pass"]}
    out["floor"] = {"FL0_narrowing": FL0, "FL1_reproduces_row403_a1": FL1, "FL2_determinism": FL2, "FL3_base": FL3,
                    "FL4_plants": FL4, "FL5_inert": FL5, "FL6_deranged_beside": FL6, "checks": checks}
    # E10 reproduction (gates nothing)
    diff = [s for s in SEEDS if any(e10_by[s]["stats"]["comp"]["E10"][f] != k403("rb-e10-n400", s)["stats"]["comp"]["E10"][f]
                                    for f in ("d", "g"))]
    e10s = summ(_comp(e10_rel, "E10", "g"), _comp(e10_rel, "E10", "d"))
    old_g = a1["part1"]["E10"]["new"]["g"]
    out["E10_reproduction"] = {
        "g": e10s["g"], "se": e10s["se_g"], "row403_a1_g": old_g, "differing_seeds": diff,
        "line": (f"ROW 403b E10 REPRODUCTION: EQUALS ROW 403 A1 ON ALL 31 SEEDS (g {e10s['g']:+.4f}; HELD OUT OF THE "
                 "ADVICE, R0822)" if not diff else
                 f"ROW 403b E10 REPRODUCTION: DIFFERS FROM ROW 403 A1 AT {len(diff)} SEEDS (g {e10s['g']:+.4f} against "
                 f"{old_g:+.4f}; HELD OUT OF THE ADVICE, R0822)")}
    failed = [k for k, v in checks.items() if not v]
    if failed:
        out["verdict"] = f"ROW 403b: FLOOR FAIL: NOT READ ({', '.join(failed)})"
        return _write(out)
    # ---------------- the reading
    base_lines = []
    for c in CELLS:
        base_lines.append(f"ROW 403b BASE {c}: {base[c]['label']}")
        base_lines.append(change_line(f"{c} base", a1["part1"][c]["new"]["label"], base[c]["label"]))
    out["base"] = {c: base[c] for c in CELLS}
    out["base_lines"] = base_lines
    rows = {c: {} for c in CELLS}
    lines = []
    old4 = run1["part4"]
    for e in ends():
        recs = _load(L, BC, f"END_{e}", SEEDS)
        key = f"B_{e}" if not any(e.startswith(k + "_") for k, _ in R115_ENDS) else f"K_{e}"
        for c in CELLS:
            v = read_end(bc_rel, base[c], recs, c)
            o = (old4.get(key) or {}).get(c) if isinstance(old4.get(key), dict) else None
            v["old_8_seeds"] = o["label"] if o and "label" in o else None
            v["line"] = (f"ROW 403b {c} AT {e}: {v['label']}" if v["reaches"] else f"ROW 403b {c} AT {e}: DOES NOT REACH")
            if v["old_8_seeds"]:
                v["vs_old"] = change_line(f"{c} at {e}", v["old_8_seeds"], v["label"]) + " (old at 8 seeds)"
            rows[c][e] = v
            lines.append(v["line"])
    out["ends"] = rows
    out["end_lines"] = lines
    verd, adv = {}, {}
    for c in CELLS:
        verd[c], adv[c] = verdict(c, base[c], {e: v for e, v in rows[c].items() if v["reaches"]})
    out["verdicts"] = verd
    out["advice_line"] = ("ROW 403b ADVICE: NO ADVICE LABEL CHANGES" if not any(adv.values()) else
                          "ROW 403b ADVICE: " + "; ".join(f"{c} CHANGES AT {', '.join(v)}" for c, v in adv.items() if v))
    out["not_reaching"] = {c: [e for e, v in rows[c].items() if not v["reaches"]] for c in CELLS}
    out["largest"] = {c: max(((e, abs(v["shift"]) + 3 * v["se_shift"]) for e, v in rows[c].items() if v["reaches"]),
                             key=lambda q: q[1]) for c in CELLS}
    out["moved_3se"] = {c: [e for e, v in rows[c].items() if v["moves"]] for c in CELLS}
    out["verdict"] = "ROW 403b: FLOOR PASS; " + " | ".join(verd[c] for c in CELLS)
    return _write(out)


def _write(out):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    md = ["# Row 403b: E6, E7, E9 at the open ends, 31 seeds, release base", "", f"commit {out['commit']}", "",
          out.get("verdict", ""), "", "Floor: " + json.dumps(out.get("floor", {}).get("checks")), "",
          out.get("E10_reproduction", {}).get("line", "")]
    if "base_lines" in out:
        md += [""] + out["base_lines"] + ["", out["advice_line"], ""] + [out["verdicts"][c] for c in CELLS]
        md += ["", "| end | " + " | ".join(f"{c} g [I3] label" for c in CELLS) + " |", "|---|" + "---|" * len(CELLS)]
        for e in ends():
            cells = []
            for c in CELLS:
                v = out["ends"][c][e]
                cells.append("does not reach" if not v["reaches"] else
                             f"{v['g']:+.3f} [{v['I3'][0]:+.3f}, {v['I3'][1]:+.3f}] {v['label'].replace('SETTLED FOR ADVICE: ', '')}")
            md.append(f"| {e} | " + " | ".join(cells) + " |")
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return out


if __name__ == "__main__":
    a = sys.argv[2:]
    {"setup": setup, "go": lambda: go(a[0] if a else 1.9), "report": report}[sys.argv[1]]()
