"""
Row 26 on B1: the design advice (E1, E2, E3, E6, E7, E8, E9, E10) re-read on the V1 release base B1. DEVELOPMENT
EVIDENCE ON SPENT SEEDS: a re-read with readouts already registered, not a fit, a registration of anything new or a
flight. Nothing is changed: no default, world setting, band, target or reference; no pinned file is edited; no corpus is
opened; spent seeds only (clone_lab asserts it in every job). This docstring is the pre-registration; the file is
committed alone, before any run of it (no smoke run is made). A bug is fixed only by a dated amendment committed before
the read it affects, and the registered verdict is reported beside the amended one. Written 28 Nov 2026.

WHY. The advice table of the release article was last read by row 26e (diag/row26e_split.py, part A: its REL at
GAMMA_R .5, "A1_base_REL"; its report is diag/out/row26e/report.md). That base predates D0025 (the same-day rule),
D0027 (the motivation stack) and D0029-D0031. B1 is release_base.REL at this commit, which equals world.py's defaults
(release_base.WORLD_DEFAULTS_ARE_REL; the default-off switches of D0036 and D0037 are off and byte-identical off).

THE ONE NEW THING: THE BASE (B1). Every job's spec is {"set": release_base.REL, "harness": release_base.HARNESS}
(row 403b's on_base_spec({})), asserted at every design-world install (release_base.assert_module). Nothing else
differs from the readouts named below.

SEEDS: the 31 spent development seeds, 0-31 less 12 (clone_lab.SPENT), every one, as row 26e. N 400 learners a design
world (each design's own run.n_learners), except E7, read on design b at N 1600 (the advice tests' E7 readout since
25 Nov, after row 426: diag/ROW426-E7-VARIANCE.md); E7 at N 400 is printed beside, deciding nothing.

THE READOUTS (imported and called unchanged):
  E1-E9   row 26e's "e19" readout: row26c_gamma_pk_reads.adv_readout (row 403b's rb_readout -> row 115's adv_readout ->
          row 108's eva_readout), designs a (base, no_quitting), b, c. Readout name "b1-e19".
  E7      row 426's b_readout (design b's base world only, run.n_learners 1600; row 403b's procedure). "b1-b-n1600".
  E10     row 405 re-read's readout, as in diag/out/row405-reread2/: row405_reread.rr_readout (row 405's dx_readout with
          its counting wrappers and its Amendment 1 copy of fact_recall_p, asserted equal to the engine's to 1e-12, then
          KA-C08). "b1-rr-e10". Beside, deciding nothing: row 26e's own E10 readout (adv_readout, part e10), "b1-e10d".
  The clone: lab/clone_lab.py frozen at this commit; edit/ = HEAD + diag/row115_slot_tau.patch as rows 26e and 403b
  applied it. That patch's file headers name the research repository's layout, so the path before evaluator/ in its
  --- and +++ headers is rewritten to this repository's model/ before it is applied (the text of every hunk unchanged); it replaces the literal .05 with
  SLOT_TAU = 0.05, inert at default.

THE STATISTIC AND THE CLASSES (row 108's, unchanged: row108_advice.summarise). Per comparison and seed g = paired
difference (arm minus reference, row 108's d) / pooled learner SD; g-bar over the 31 seeds, SE = SD / sqrt(31),
I3 = g-bar +- 3 SE, margin M .05 SD (.02 and .10 beside, deciding nothing). Verdict strings, the code's own:
  "SETTLED FOR ADVICE: ARM AHEAD" | "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE" | "SETTLED FOR ADVICE: REFERENCE AHEAD"
  | "OPEN: SIGN CLEAR, SIZE NOT SETTLED" | "OPEN: SIGN NOT SETTLED" (row 108's AT THE MARGIN string where it applies).
Direction: arm and reference as quit_curve.EVAL_KEYS names them (E1 spaced retrieval - massed practice, E2 the same with
quitting off, E3 massed restudy - massed practice (retrieval), E6 and E7 worked-then-faded - problem solving (E7 the top
tercile), E8 and E9 leaderboard - none, E10 game-based mastery - one-session drill), positive = the first design ahead;
the report records that sign(g) = sign(d) on every seed.
Per comparison, against row 26e (A1_base_REL; E10 against its E10_REL, and beside it row 405 re-read 2's (a) and (b)):
  "ROW 26-B1: <c> UNCHANGED (<label>)" or "ROW 26-B1: <c> CHANGED (<26e label> -> <B1 label>) [<tag>]" (row 403b's
  change_line, its tags RECOMMENDATION CHANGES / NOW OPEN / NOW SETTLED / OPEN, OTHER KIND), and the shift in g.
  Summary: "ROW 26-B1 ADVICE: NO CLASS CHANGES" or "ROW 26-B1 ADVICE: CLASS CHANGES AT <c (old -> new)>, ...".

FLOOR (nothing is read unless it passes, else "ROW 26-B1: FLOOR FAIL: NOT READ (<checks>)"; a failed check withholds
the comparisons it covers, named):
  FA1 TOOK (row 26e's FG1): every b1-e19 and b1-e10d record has base_kind "rel", every rel_took equal to REL, GAMMA_R
      recorded at every install .5.
  FA2 PLANTS on B1's own b1-e19 records (row 26e's FG2, unchanged): each settled ARM / REFERENCE AHEAD comparison negated
      reads the opposite class tagged [RECOMMENDATION CHANGES]; +-.10 SD on E6 and E9 where they read NO MATERIAL
      DIFFERENCE read ARM and REFERENCE AHEAD; E7's g minus .30 reads REFERENCE AHEAD and its negation ARM AHEAD; the
      verdict machinery names a planted E6 +.10 where E6 reads NO MATERIAL DIFFERENCE, and B1 against itself gives no
      change and no move. Applied also to the E7 N 1600 records and the E10 records (negation where settled).
  FA3 INERT, FAMILY-MATCHED (row 26e's FG3): FACT_G_STAB 30 (fact path only) on b1-e19, seeds 0-7: E1-E9 comps
      bit-identical to B1's. Centre exactly 0.
  FA4 RESOLUTION AT THE MARGIN, the no-difference plant (row 108's F3, row108_advice.floor_f3, unchanged), per
      comparison: its 31 per-seed g centred to mean 0 read NO MATERIAL DIFFERENCE, and centred + M have I3 above 0 with
      bootstrap power >= .80. A comparison failing it reads "PLANT TOO SMALL AT THIS MARGIN: NOT READ" in place of its
      label (row 108's string); the rest of the read stands.
  FE7 (row 426's floor, on B1 at N 1600): F0 PLANT, PL_ADV (R188_NOHALF 0; row 400's plant) on all 31 seeds: E7 D < 0, a
      CANDIDATE on all 31, and row 417's rule reads CHANGES; F3 TOOK, every N 1600 record base_kind "rel" with E7
      n_arm = n_ref > 500, the N 400 record n_arm = n_ref = 133; F4 IDENTITY, b_readout at N 400 on seed 0 equals
      b1-e19's seed 0 E6 and E7 g to 1e-12 (same tree: only N differs between the two E7 readouts); FN NULL, REL2 (B1
      under a second name) equals B1 by digest at N 1600, seed 0. Row 426's F1 (its deranged REL-against-REL control)
      is printed beside, NOT a floor: the code review of 26 Nov found it cannot fail (the cyclic pairing telescopes).
  FE10 (row 405 re-read's floor, on B1 only): FL1 NOTICE_0 x2 (2.0 -> 4.0) E10-digest-equal to B1 on all 31 seeds; FL2
      every install took REL, FACT_G_STAB 15.0 and the spec's NOTICE_0 (2.0 default); FL3 PLUS / MINUS (+-.30 logit at
      the delayed tests on facts retrieved on two or more distinct days): paired g shift I3 wholly on the planted side,
      raw-d shift of the planted sign on every seed and within 5% of the job's expected shift; FL4 INERT (the same +.30
      on every fact of both arms): |g shift| <= max(3 x seed SE of g, .02 x |g|) (Amendment 2's tolerance) and the label
      equal to B1's.
  Overall: "ROW 26-B1: FLOOR PASS" or "ROW 26-B1: FLOOR FAIL: NOT READ (<checks>)" with "; E1-E9 WITHHELD" (FA1-FA3),
  "; E7 WITHHELD" (FE7), "; E10 WITHHELD" (FE10).

PRIORS (before any run): E1 and E2 ARM AHEAD and E3 REFERENCE AHEAD stay (row 31's ensemble on B1 kept E3's sign though
not robust); E10 ARM AHEAD near row 405 re-read's (b) (B1 holds its R401_SDF 2), unless D0029-D0031's other keys reach
design d; E6, E7, E8 and E9 may move with the motivation stack (D0027) and D0029's skipping and quitting keys. Sizes
unknown.

COMPUTE AND PLACEMENT (local only; this container: 4 cores, 15 GB, no cgroup memory.max, so the host's 15 GB binds;
another agent's work uses up to one core, so 3 workers). Per-job seconds and memory from the earlier runs of the same
readouts (measured on earlier bases; B1 adds the motivation stack, so x1.5 is allowed):
  | job                | jobs | s/job (source)                         | peak memory     | device                    | limit |
  | b1-e19             | 39   | 60.2 (row 26e timing smoke)            | ~140 MB         | local, 3 workers, nice 10 | 15 GB |
  | b1-b-n1600 / n400  | 63+1 | 35 / 17 (row 426 timing)               | 538 MB          | same                      | same  |
  | b1-rr-e10          | 155  | ~4.5 (row 405)                         | ~400 MB         | same                      | same  |
  | b1-e10d            | 31   | 0.5 (row 26e timing smoke)             | ~140 MB         | same                      | same  |
  Projected: (39 x 60 + 63 x 35 + 17 + 155 x 4.5 + 31 x 0.5) / 3 = about 30 min, x1.5 about 45 min; peak 3 x 538 MB.
  Launched detached with a tracked watcher (pgrep loop, sleep 120, timeout 2 h, restarted at its limit until done);
  resumable (per-job records are the checkpoint). Per-seed records stay in the scratch; aggregates only in
  diag/out/row26-b1/ (report.json, README.md).

    LDA_SCRATCH_DIR=<scratch> python3 diag/row26_b1_advice.py setup | go [hours] | report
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
sys.path.insert(0, str(HERE))
import row26e_split as R26E  # noqa: E402  (row 26e: its imports and helpers)
import row405_reread as R405R  # noqa: E402  (row 405 re-read: rr_readout, its spec helper)
import row426_e7_variance as R426  # noqa: E402  (row 426: b_readout, e7_rule, comp_cell)

import release_base as RB  # noqa: E402  (the release base, defined once; on the path through row 26e's import)
R108, R26C, R403B, R115 = R26E.R108, R26E.R26C, R26E.R403B, R26E.R115
assert RB is R26E.RB
D405 = R405R.D
from clone_lab import Lab, Readout, SPENT  # noqa: E402
import paths as _paths  # noqa: E402

REL = dict(RB.REL)
HARNESS = dict(RB.HARNESS)
SEEDS = sorted(SPENT)
assert len(SEEDS) == 31
S8 = SEEDS[:8]
ADV = R26C.ADV
ALL8 = list(ADV) + ["E10"]
SCR = _paths.scratch_root() / "row26-b1"
OUT = HERE / "out" / "row26-b1"
PYPATH = [str(HERE), str(WM / "lab")]
E19 = Readout.custom("row26c_gamma_pk_reads:adv_readout", {"part": "e19"}, name="b1-e19")
E10D = Readout.custom("row26c_gamma_pk_reads:adv_readout", {"part": "e10", "e10": True}, name="b1-e10d")
RR = Readout.custom("row405_reread:rr_readout", {}, name="b1-rr-e10")
B16 = Readout.custom("row426_e7_variance:b_readout", {"n": 1600}, name="b1-b-n1600")
B4 = Readout.custom("row426_e7_variance:b_readout", {"n": 400}, name="b1-b-n400")

# Row 26e's A1_base_REL and E10_REL, unrounded, from its report.json (research record; report.md here prints them).
ROW26E = {
    "E1": (0.2626254896217283, 0.004140446530528057, "SETTLED FOR ADVICE: ARM AHEAD"),
    "E2": (0.21039857642199503, 0.004251473537789119, "SETTLED FOR ADVICE: ARM AHEAD"),
    "E3": (-0.4215479740656999, 0.008133738880295244, "SETTLED FOR ADVICE: REFERENCE AHEAD"),
    "E6": (0.03258583175149939, 0.003282586268053049, "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE"),
    "E7": (0.03478773099660333, 0.01003743879861564, "OPEN: SIGN CLEAR, SIZE NOT SETTLED"),
    "E8": (-0.06986727017955727, 0.0049252132322144095, "SETTLED FOR ADVICE: REFERENCE AHEAD"),
    "E9": (-0.003292982733722652, 0.004911618474866202, "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE"),
    "E10": (-0.012155061102211059, None, "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE"),
}
R405_2 = HERE / "out" / "row405-reread2" / "report.json"


def specs() -> dict:
    on = R403B.on_base_spec
    rel = on({})
    assert rel == R405R.spec(), "row 403b's and row 405's base specs differ"
    return {"REL": rel, "REL2": on({}), "INF": on({"set": {"FACT_G_STAB": 30.0}}),
            "PL_ADV": on({"set": dict(R426.cells()["PL_ADV"])}),
            "N0X2": R405R.spec({"NOTICE_0": 4.0}),
            "PLUS": R405R.spec(plan={"plant": D405.DELTA}), "MINUS": R405R.spec(plan={"plant": -D405.DELTA}),
            "INERT": R405R.spec(plan={"inert": D405.DELTA})}


def lab():
    return Lab(SCR / "lab", keep=SCR / "records")


def setup():
    assert RB.WORLD_DEFAULTS_ARE_REL, RB.differs_from_world()
    L = lab()
    if not L.meta_path.exists():
        sha = L.freeze()
        src = R115.PATCH.read_text()
        p = SCR / "row115_slot_tau.model.patch"
        import re
        new = re.sub(r"^(--- a/|\+\+\+ b/)\S*?(evaluator/)", lambda m: m.group(1) + RB.HERE.name + "/" + m.group(2), src, flags=re.M)
        assert new.count(RB.HERE.name + "/evaluator/") == 2 and new.splitlines()[2:] == src.splitlines()[2:], "patch rewrite"
        p.write_text(new)
        L.apply_patch(p, label="row115_slot_tau.patch (SLOT_TAU = .05, the literal), paths to model/")
        print("clone at", sha, "in", L.dir, flush=True)
    for k, v in specs().items():
        L.add_spec(k, v)


def all_jobs(L):
    j = lambda ro, sp, s: L.job(ro, "edit", sp, s, pythonpath=PYPATH)  # noqa: E731
    js = [j(B4, "REL", 0), j(B16, "REL2", 0)]
    js += [j(RR, x, s) for x in ("REL", "N0X2", "PLUS", "MINUS", "INERT") for s in SEEDS]
    js += [j(E10D, "REL", s) for s in SEEDS]
    js += [j(B16, x, s) for s in SEEDS for x in ("REL", "PL_ADV")]
    js += [j(E19, "REL", s) for s in SEEDS] + [j(E19, "INF", s) for s in S8]
    return js


def go(hours=None):
    deadline = time.time() + float(hours) * 3600 if hours else None
    setup()
    L = lab()
    os.environ.pop("OVERRIDE", None)
    r = L.run(all_jobs(L), workers=int(os.environ.get("B1_WORKERS", "3")), deadline=deadline, nice=10)
    for f in r.get("failed", []):
        print("FAILED:", f, flush=True)
    print("left:", r["left"], "failed:", len(r.get("failed", [])), flush=True)


# ------------------------------------------------------------------------------------------------ reading
def _load(L, ro, sp, seeds):
    r = L.load(ro, "edit", sp, seeds, strict=True)
    assert len(r) == len(seeds), (ro.name, sp, len(r))
    return sorted(r, key=lambda x: x["seed"])


def _gd(recs, c):
    return R26C._comp(recs, c, "g"), R26C._comp(recs, c, "d")


def _read(c, gs, ds):
    s = R108.summarise(gs, ds)
    f3 = R108.floor_f3(gs)
    f3_ok = bool(f3["null_label_ok"] and f3["planted_I3_lo"] > 0 and f3["power"] >= 0.80)
    lab_ = s["primary"]["label"] if f3_ok else "PLANT TOO SMALL AT THIS MARGIN: NOT READ"
    sign_ok = all((g > 0) == (d > 0) and (g < 0) == (d < 0) for g, d in zip(gs, ds))
    return {"g": s["g"], "se_g": s["se_g"], "sd_g": s["sd_g"], "I3": s["primary"]["I3"], "label": lab_,
            "code_label": s["primary"]["label"], "sensitivity": s["sensitivity"], "d": s["d"], "se_d": s["se_d"],
            "design_if_open": s["primary"].get("design"), "F3": {**f3, "pass": f3_ok}, "sign_g_equals_sign_d": sign_ok}


def _plants(c, gs, ds):
    """Row 26e's FG2 negation plant on one comparison's records (where settled ARM / REFERENCE AHEAD)."""
    b = R108.summarise(gs, ds)["primary"]
    if not (b["settled"] and R403B._cls(b["label"]) in R403B.OPPOSITE):
        return None
    p = R108.summarise([-x for x in gs], [-x for x in ds])["primary"]["label"]
    ln = R403B.change_line(c, b["label"], p, head="ROW 26-B1:")
    return {"label": p, "pass": R403B._cls(p) == R403B.OPPOSITE[R403B._cls(b["label"])]
            and ln.endswith("[RECOMMENDATION CHANGES]")}


def report():
    import numpy as np
    import quit_curve as QC
    L = lab()
    out = {"label": "DEVELOPMENT EVIDENCE ON SPENT SEEDS; a re-read of the design advice on B1, not a fit",
           "commit": L.meta["commit"], "edits": L.meta["edits"], "base": {"set": REL, "harness": HARNESS},
           "seeds": SEEDS, "margin": R108.M, "k": R108.K,
           "direction": {c: {"arm": QC.EVAL_KEYS[c][2], "reference": QC.EVAL_KEYS[c][3], "outcome": QC.EVAL_KEYS[c][4],
                             "group": QC.EVAL_KEYS[c][5]} for c in ALL8}}
    adv = _load(L, E19, "REL", SEEDS)
    inf = _load(L, E19, "INF", S8)
    e10d = _load(L, E10D, "REL", SEEDS)
    rr = {x: _load(L, RR, x, SEEDS) for x in ("REL", "N0X2", "PLUS", "MINUS", "INERT")}
    b16 = {x: _load(L, B16, x, SEEDS) for x in ("REL", "PL_ADV")}
    b4 = _load(L, B4, "REL", [0])[0]
    rel2 = _load(L, B16, "REL2", [0])[0]
    by = {r["seed"]: r for r in adv}
    # ---------------- FA1
    bad = []
    for nm, recs in (("e19", adv), ("e19 INF", inf), ("e10d", e10d)):
        for r in recs:
            if r["stats"]["base_kind"] != "rel":
                bad.append(f"{nm} seed {r['seed']}: base_kind {r['stats']['base_kind']}")
            if any(t[k] != v for t in r["stats"]["rel_took"] for k, v in REL.items()):
                bad.append(f"{nm} seed {r['seed']}: took")
            if r["stats"]["gamma_took"] != [0.5]:
                bad.append(f"{nm} seed {r['seed']}: GAMMA_R {r['stats']['gamma_took']}")
    FA1 = {"bad": bad, "pass": not bad}
    # ---------------- FA2 (row 26e's FG2 on B1's records)
    fl2 = {}
    for c in ADV:
        gs, ds = _gd(adv, c)
        p = _plants(c, gs, ds)
        if p:
            fl2[f"{c} flip"] = p
        b = R108.summarise(gs, ds)["primary"]
        if c in ("E6", "E9") and b["label"] == "SETTLED FOR ADVICE: NO MATERIAL DIFFERENCE":
            for sgn, want in ((+1, "SETTLED FOR ADVICE: ARM AHEAD"), (-1, "SETTLED FOR ADVICE: REFERENCE AHEAD")):
                lb = R108.summarise([x + sgn * 0.10 for x in gs], ds)["primary"]["label"]
                fl2[f"{c} {sgn * 0.10:+.2f}"] = {"label": lb, "pass": lb == want}
    g7, d7 = _gd(adv, "E7")
    p1 = R108.summarise(list(np.array(g7) - 0.30), d7)["primary"]["label"]
    p2 = R108.summarise(list(-(np.array(g7) - 0.30)), [-x for x in d7])["primary"]["label"]
    fl2["E7 -.30 and negated"] = {"label": [p1, p2], "pass": p1 == "SETTLED FOR ADVICE: REFERENCE AHEAD"
                                  and p2 == "SETTLED FOR ADVICE: ARM AHEAD"}
    plant = copy.deepcopy(adv)
    for r in plant:
        r["stats"]["comp"]["E6"]["g"] += 0.10
    pl = R26C.adv_level("PLANT", "PLANT", plant, adv, ADV)
    sm = R26C.adv_level("SAME", "SAME", adv, adv, ADV)
    e6_nmd = R108.summarise(*_gd(adv, "E6"))["primary"]["label"].endswith("NO MATERIAL DIFFERENCE")
    fl2["verdict machinery"] = {"plant_changes": [c for c, v in pl["comparisons"].items() if v["advice_change"]],
                                "same_changes": [c for c, v in sm["comparisons"].items() if v["advice_change"]],
                                "pass": ((not e6_nmd) or pl["comparisons"]["E6"]["advice_change"])
                                and not any(v["advice_change"] or v["shift"] != 0 for v in sm["comparisons"].values())}
    g16 = [r["stats"]["comp"]["E7"]["g"] for r in b16["REL"]]
    d16 = [r["stats"]["comp"]["E7"]["d"] for r in b16["REL"]]
    g10, d10 = D405._gd(rr["REL"])
    for nm, gs, ds in (("E7 N1600", g16, d16), ("E10", list(g10), list(d10))):
        p = _plants(nm, gs, ds)
        if p:
            fl2[f"{nm} flip"] = p
    FA2 = {"plants": fl2, "pass": all(v["pass"] for v in fl2.values())}
    # ---------------- FA3
    FA3 = {r["seed"]: all(r["stats"]["comp"][c] == by[r["seed"]]["stats"]["comp"][c] for c in ADV) for r in inf}
    FA3 = {"seeds": FA3, "pass": all(FA3.values())}
    # ---------------- FE7 (row 426's)
    base16, pl16 = R426._by_seed(b16["REL"]), R426._by_seed(b16["PL_ADV"])
    f0 = R426.e7_rule(base16, pl16)
    F0 = {"status": f0["status"], "D": f0["ALL31"]["D"], "se": f0["ALL31"]["se"], "candidate31": f0["candidate31"],
          "pass": bool(f0["ALL31"]["D"] < 0 and f0["candidate31"] and f0["status"] == "CHANGES")}
    f3b = [f"{x} seed {r['seed']}" for x, recs in b16.items() for r in recs
           if r["stats"]["base_kind"] != "rel" or not (r["stats"]["comp"]["E7"]["n_arm"] == r["stats"]["comp"]["E7"]["n_ref"] > 500)]
    if not (b4["stats"]["comp"]["E7"]["n_arm"] == b4["stats"]["comp"]["E7"]["n_ref"] == 133):
        f3b.append("N 400 seed 0 n")
    F3 = {"bad": f3b, "pass": not f3b}
    F4 = {c: {"n400": b4["stats"]["comp"][c]["g"], "e19": by[0]["stats"]["comp"][c]["g"]} for c in ("E6", "E7")}
    F4 = {"g": F4, "pass": all(abs(v["n400"] - v["e19"]) <= 1e-12 for v in F4.values())}
    FN = {"pass": rel2["digest"] == base16[0]["digest"]}
    der = R426.e7_rule(base16, base16, pair=R426._deranged())
    F1_beside = {"status": der["status"], "D": der["ALL31"]["D"], "se": der["ALL31"]["se"],
                 "note": "not a floor: the cyclic pairing telescopes, so D is 0 by construction (code review 26 Nov)"}
    FE7 = {"F0": F0, "F3": F3, "F4": F4, "FN": FN, "F1_beside": F1_beside, "pass": F0["pass"] and F3["pass"] and F4["pass"] and FN["pass"]}
    # ---------------- FE10 (row 405 re-read's, base (a) only)
    fl1 = all(a["digest"] == b["digest"] for a, b in zip(rr["N0X2"], rr["REL"]))
    sp = specs()
    badi = []
    for n, v in rr.items():
        for r in v:
            for t in r["stats"]["rel_took"]:
                for k in list(REL) + ["FACT_G_STAB", "NOTICE_0"]:
                    want = sp[n]["set"].get(k, {"FACT_G_STAB": 15.0, "NOTICE_0": 2.0}.get(k))
                    if t[k] != want:
                        badi.append(f"{n} seed {r['seed']}: {k} {t[k]} != {want}")
    g0, d0 = np.array(g10), np.array(d10)
    pls = {}
    for kind, sign in (("PLUS", 1), ("MINUS", -1)):
        g, d = (np.array(x) for x in D405._gd(rr[kind]))
        sg, sd_ = g - g0, d - d0
        se = float(sg.std(ddof=1) / math.sqrt(len(sg)))
        lo, hi = float(sg.mean() - 3 * se), float(sg.mean() + 3 * se)
        ex = np.array([r["stats"]["dx"]["expected_d_shift"] for r in rr[kind]])
        size = bool(np.all(np.sign(sd_) == sign) and abs(float(sd_.mean()) - float(ex.mean())) <= 0.05 * abs(float(ex.mean())))
        side = lo > 0 if sign > 0 else hi < 0
        pls[kind] = {"g_shift": float(sg.mean()), "I3": [lo, hi], "d_shift": float(sd_.mean()),
                     "expected_d_shift": float(ex.mean()), "side_ok": bool(side), "size_ok": size, "pass": bool(side and size)}
    gi = np.array(D405._gd(rr["INERT"])[0]) - g0
    tol4 = max(3 * float(g0.std(ddof=1) / math.sqrt(len(g0))), 0.02 * abs(float(g0.mean())))
    li, lb0 = R108.summarise(*D405._gd(rr["INERT"]))["primary"]["label"], R108.summarise(list(g0), list(d0))["primary"]["label"]
    pls["INERT"] = {"g_shift": float(gi.mean()), "tolerance": tol4, "label": li,
                    "pass": bool(abs(float(gi.mean())) <= tol4 and li == lb0)}
    FE10 = {"FL1": fl1, "FL2": not badi, "bad_installs": badi[:20], "plants": pls,
            "pass": bool(fl1 and not badi and all(v["pass"] for v in pls.values()))}
    checks = {"FA1": FA1["pass"], "FA2": FA2["pass"], "FA3": FA3["pass"], "FE7": FE7["pass"], "FE10": FE10["pass"]}
    out["floor"] = {"FA1": FA1, "FA2": FA2, "FA3": FA3, "FE7": FE7, "FE10": FE10, "checks": checks}
    failed = [k for k, v in checks.items() if not v]
    a_ok = not any(k.startswith("FA") for k in failed)
    out["verdict"] = ("ROW 26-B1: FLOOR PASS" if not failed else f"ROW 26-B1: FLOOR FAIL: NOT READ ({', '.join(failed)})"
                      + ("; E1-E9 WITHHELD" if not a_ok else "") + ("; E7 WITHHELD" if not FE7["pass"] else "")
                      + ("; E10 WITHHELD" if not FE10["pass"] else ""))
    # ---------------- readings
    comps = {}
    for c in ADV:
        if c == "E7":
            continue
        comps[c] = _read(c, *_gd(adv, c))
    comps["E7"] = _read("E7", g16, d16)
    comps["E7"]["design"] = "b, N 1600"
    e7_400 = _read("E7", *_gd(adv, "E7"))
    comps["E10"] = _read("E10", list(g10), list(d10))
    comps["E10"]["readout"] = "row 405 re-read (rr_readout)"
    e10d_r = _read("E10", *_gd(e10d, "E10"))
    withheld = set() if a_ok else set(ADV) - {"E7"}
    if not FE7["pass"]:
        withheld.add("E7")
    if not FE10["pass"]:
        withheld.add("E10")
    lines, changed = [], []
    for c in ALL8:
        v = comps[c]
        old_g, old_se, old_lab = ROW26E[c]
        v["row26e"] = {"g": old_g, "se": old_se, "label": old_lab}
        v["shift_vs_row26e"] = v["g"] - old_g
        if c in withheld:
            v["line"] = f"ROW 26-B1: {c} NOT READ (floor)"
        else:
            v["line"] = R403B.change_line(c, old_lab, v["label"], head="ROW 26-B1:")
            if v["label"] != old_lab:
                changed.append(f"{c} ({old_lab} -> {v['label']})")
        lines.append(f"{v['line']}; g {v['g']:+.3f} [I3 {v['I3'][0]:+.3f}, {v['I3'][1]:+.3f}] (row 26e {old_g:+.3f})")
    out["comparisons"] = comps
    out["E7_N400_beside"] = e7_400
    out["E10_design_d_beside"] = e10d_r
    try:
        r2 = json.loads(R405_2.read_text())["res"]
        out["E10_row405_reread2_beside"] = {t: {"g": r2[t]["g"], "se_g": r2[t]["se_g"], "label": r2[t]["label"]} for t in ("a", "b")}
    except (OSError, KeyError, ValueError):
        out["E10_row405_reread2_beside"] = None
    out["E10_ka_c08_beside"] = D405.ka_line("REL", rr["REL"])
    out["lines"] = lines
    out["advice_line"] = ("ROW 26-B1 ADVICE: NO CLASS CHANGES" if not changed else
                          "ROW 26-B1 ADVICE: CLASS CHANGES AT " + ", ".join(changed))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(out["verdict"])
    print(json.dumps(checks))
    for ln in lines:
        print(ln)
    print(out["advice_line"])
    print("E7 N400 beside:", e7_400["label"], f"{e7_400['g']:+.4f}", "| E10 design d beside:", e10d_r["label"], f"{e10d_r['g']:+.4f}")
    return out


if __name__ == "__main__":
    a = sys.argv[2:]
    {"setup": setup, "go": lambda: go(a[0] if a else None), "report": report}[sys.argv[1]]()
