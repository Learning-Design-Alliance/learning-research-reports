"""
Rows 55/188 KS edge screen (23 Nov 2026): does an H2-KS cell above KS32 beat it? R0638 adopted H2-KS at KS32
(R188_RED 2, R188_KNOWN 4, R188_TAU 0, R188_RED_C 32) from diag/row188_followup.py (result
diag/out/row188-followup/result.json; diag/README.md "Rows 55/188 follow-up"). KS32 is the top of that grid (8, 16, 32),
so the best cell may lie beyond it. This screens the edge. A SCREEN, NOT AN ADOPTION: release_base.py and the ledger are
not changed here; the main session decides. DEVELOPMENT EVIDENCE ON SPENT SEEDS 0-9 (P4 on 0-20 without 12; P13 on
0-3; R0155), the seeds of row188_followup.py.
This docstring is the read rule. It is committed alone, before any run of this script.

THE BASE. release_base.REL + HARNESS, imported. Each cell is spec = {**REL, **Z, **cell} with Z the follow-up's reset of
the four R188 keys (row188_followup.Z), exactly as row188_followup.spec_of builds its cells. REL carries KS32, so the cell
KS32 is REL exactly (asserted) and is the reference cell (REF).

THE CELLS (H2-KS's form, row188_followup.py's "H2-KS": R188_RED 2, R188_KNOWN 4, the model's known state counts a
step): KS32 (REF, the adopted default), KS64, KS128, KS256 (R188_RED_C 32, 64, 128, 256). No new switch, no change to
world.py; the grid doubles as the follow-up's did. Each cell is scored as its own family (four singleton families,
equal priors 1/4), so a cell's posterior is its likelihood's share: the read is a comparison of the four settings, not
of mechanisms.

THE MACHINERY is row188_followup.py's, imported, never copied: its readouts (KA, SRC, KB6, SA1 with amendment 1's
readout_sa1, P4, TGT), its job and record helpers (J, recs), its rebased row 245 patch (applied to the clone's edit/
tree; SA1 needs SA_C), its per-seed values (values_of, with its REF and REP pointed at this screen's cells), its targets
and its scorer (targets, scored over diag/rival_score.py, unchanged). The lab is frozen at the commit that last changed
this script, with row188_followup.py's extra files and this script among its files.
  Seeds as the follow-up: KB6, SRC, SA1 on 0-9; P4 on 0-20 without 12 (amendment 2's ten extra seeds); KA on seed 0 per
  cell and on 0-9 for REF; TGT on 0-3 for REF and on seed 0 for each other cell. N as the follow-up: KB6, SRC, KA 400;
  SA1 1000; P4 1500; TGT 1500.
  GUARDS (the follow-up's): a cell whose KA seed-0 per-design summaries of B1, B2SRC_M, B2SRC_S, B7 and B8 equal REF's
  to 1e-12 takes REF's KA on seeds 0-9, otherwise its KA runs on every seed; a cell whose TGT seed-0 digest equals REF's
  takes REF's P13, otherwise its TGT runs on 0-3. B1, B2, B3, B7, B8 and P13 are then asserted identical in every cell
  (they run no assisted attempt), so they cancel.

DETECTION FLOOR (nothing is read unless all pass: "KS EDGE: FLOOR FAIL: NOT READ (<which>)"; fixed only by a dated
amendment committed before results are read):
  REPRO  REF REPRODUCES THE FOLLOW-UP: KS32's records here equal the follow-up's kept KS32 records
         (diag/out/row188-followup/records/) by digest on every seed both have: KA seed 0, KB6, SRC and SA1 on 0-9, P4 on
         all twenty. world.py and every model file are unchanged since the follow-up's lab commit; only REL (now KS32)
         and the follow-up script moved, so any difference means the base moved under the comparison.
  TAKES  EVERY NEW CELL TAKES: P4 and KB6 seed-0 digests of KS64, KS128 and KS256 each differ from KS32's.
  KB6    CONSISTENCY: for every cell, KB6 seed-0 B6 contrasts (t1, t3-t1) equal its KA seed-0 ones (to 1e-9).
  FP     THE SCORING FINDS A PLANTED WINNER: rival_score.selftest passes; on the real targets (POOLED, main set) a
         planted family (published values plus REF's per-seed noise) added to the four has the top posterior, >= .5,
         P(top) >= .8.
  RV     A PLANTED CELL IS RECOVERED: for each cell, targets set to its per-target seed means with the POOLED sigmas; its
         point posterior must be within .05 of the highest (a tie names the cells it cannot be told from, reported).
  RES    REF's 3 x seed SE of g at most .15 for B6_novice and B6SRC_novice; REF's P4_expert seed SE at most .03.

THE SCORE: row188_followup.scored on its MAIN target set under the POOLED reading (the follow-up's verdict set and
reading: B6_novice, B6_reversal, B6SRC_novice, B6SRC_reversal, P4_novice, P4_expert, B1, B2, B3, B7, B8, P13, SA1), the
four singleton families, 2000 paired bootstrap replicates, rng seed 0. Reported per cell: p (point posterior) with its
bootstrap 2.5-97.5% interval, P(top), and z at P4_novice and P4_expert (rival_score's z) with the seed means. Reported,
not the verdict: the same score under the AGE, MEASURED and ONAGE-REP readings of P4 (top cell and its p each).

THE READ RULE (written before any run). Let BEST be the cell with the highest point posterior under POOLED.
  MOVE TO <BEST> only if BEST is not KS32 and BEST's P(top) is at least .8; anything else keeps KS32.
  P4 BANDS (patterns.BANDS, R0335): P4_novice [.20, .90], P4_expert [-.80, -.10]. A cell is IN BAND on a target when
  its seed mean lies inside the band. A target CROSSES when some new cell's band status differs from KS32's (the cells
  that cross are named).
THE VERDICT (string fixed here):
  "KS EDGE: BEST <cell> (p <p> [<lo>, <hi>], P(top) <q>); <KS32 STAYS | MOVE TO <cell>><; BEST AT THE NEW TOP OF THE
   GRID (KS256): THE OPTIMUM MAY LIE BEYOND, if BEST is KS256>; P4_novice <IN | OUT OF> BAND AT KS32 (z <z>), <CROSSES AT
   <cells> | DOES NOT CROSS>; P4_expert <IN | OUT OF> BAND AT KS32 (z <z>), <CROSSES AT <cells> | DOES NOT CROSS>;
   CELLS: <cell: p, P(top)> for each".
CAVEAT on the string: development evidence on spent seeds 0-9 (P4 0-20 without 12; targets 0-3); the RED_C grid is
judgement (doubling, as the follow-up's), H2-KS's form is read from Kalyuga & Sweller 2004 and mapped onto the model's
known state; every cell is far above Rey & Buchwald 2011's RED_C anchor (1.46 elements, upper end 3.04; follow-up S9);
the B6 sizes, the B6/B6SRC double count and P4's bands are as the follow-up's caveat states.

PRIORS (written before any run). In the follow-up KS32 led its family over KS16 and KS8 and missed only P4_novice (z
-2.50, mean about .11 against a band starting at .20); P4_expert sat inside its band (z +0.62). A larger RED_C charges
known steps more: P4_expert and B6's reversal should strengthen (both moving toward their targets' centres), while
P4_novice, already short of its band, should fall further, since the known state is not exactly 0 in P4's top novice
third. Expected: KS64 near KS32 (LEADING among the four, not 0.8), KS128 and KS256 losing on P4_novice; KS32 STAYS;
P4_novice does not cross (out of band in every cell), P4_expert crosses out of band, if at all, only at KS256.

PLACEMENT (docs/notes/RENTED-COMPUTE-LESSONS.md s11; this container: 4 cores, 15 GB, no cgroup memory limit found at
/sys/fs/cgroup/memory.max, as the follow-up found; measured per-job times are the medians of the "seconds" field of the
follow-up's kept KS records, diag/out/row188-followup/records/, run under 4 workers: KB6 21 s, SRC 25 s, SA1 41 s,
P4 91 s, KA 36 s, TGT 250 s; peak about 1 GB a worker, R0631's placement):
  per cell KB6, SRC, SA1 x 10 and P4 x 20, about 2700 s; four cells about 3.0 worker-hours; KA (REF 0-9, others seed 0)
  about 0.1; TGT (REF 0-3, others seed 0) about 0.5. About 3.6 worker-hours: R188F_WORKERS (default 4) at nice 15,
  about 1 hour wall, peak about 4 GB, under the 15 GB of the container. Local (no GPU work; no rented machine).
  Launched detached with a tracked watcher restarted at its 2-hour limit until done; resumable (the lab keeps every
  finished record on disk, per seed, and run() skips them).

Reads no corpus and nothing under research/. Scratch: R188F_SCRATCH (as row188_followup.py; this screen's lab is the
ks-edge-lab folder in it, deleted after the report). Workers: R188F_WORKERS (default 4). Kept: diag/out/row188-ks-edge/
(result.json, floor.json, records/).

    R188F_SCRATCH=<dir> python3 diag/row188_ks_edge.py run       # resumable
    R188F_SCRATCH=<dir> python3 diag/row188_ks_edge.py report
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
WM = HERE.parent
sys.path.insert(0, str(WM))
sys.path.insert(0, str(HERE))
from release_base import REL, HARNESS  # noqa: E402
import rival_score as RS  # noqa: E402
import row188_followup as F  # noqa: E402

OUT = HERE / "out" / "row188-ks-edge"
FOUT = HERE / "out" / "row188-followup" / "records"
REF = "KS32"
CELLS = {f"KS{c}": {"R188_RED": 2, "R188_KNOWN": 4, "R188_RED_C": float(c)} for c in (32, 64, 128, 256)}
assert CELLS[REF] == F.CELLS[REF]
FAMILIES = {c: [c] for c in CELLS}
NEW = [c for c in CELLS if c != REF]
SEEDS, P4SEEDS, TSEEDS = F.SEEDS, F.P4SEEDS, F.TSEEDS
MAIN = F.MAIN
BANDS = {"P4_novice": (0.20, 0.90), "P4_expert": (-0.80, -0.10)}
MOVE_P_TOP = 0.8
CAVEAT = ("development evidence on spent seeds 0-9 (P4 0-20 without 12; targets 0-3); the RED_C grid is judgement "
          "(doubling, as the follow-up's), H2-KS's form is read from Kalyuga & Sweller 2004 and mapped onto the model's "
          "known state; every cell is far above Rey & Buchwald 2011's RED_C anchor (1.46 elements, upper end 3.04; "
          "follow-up S9); the B6 sizes, the B6/B6SRC double count and P4's bands are as the follow-up's caveat states")


def _point_followup():
    """values_of, ka_guard_equal and tgt_equal read row188_followup's REF and REP: point them at this screen's cells."""
    F.REF = REF
    F.REP = {c: c for c in CELLS}


_point_followup()


def spec_of(nm):
    return {**REL, **F.Z, **CELLS[nm]}


assert spec_of(REF) == REL, "KS32 must be REL exactly"


def _git(*a):
    return subprocess.check_output(["git", *a], cwd=WM, text=True).strip()


def labs():
    CL = F._CL()
    scr = os.environ.get("R188F_SCRATCH")
    assert scr, "set R188F_SCRATCH"
    lab = CL.Lab(Path(scr) / "ks-edge-lab", keep=OUT / "records")
    if not lab.meta_path.exists():
        bc = _git("log", "-n1", "--format=%H", "--", "diag/row188_ks_edge.py")
        lab.freeze(commit=bc, extra_files=F._extra() + [f"{F.WMREL}/diag/row188_ks_edge.py"])
        lab.apply_patch(F.PATCH, label="row 245 rebased onto the build: SA_C, SA_RIV_C, PRESENTATION_SPLIT_EXT (off)")
    for nm in CELLS:
        lab.add_spec(nm, {"set": spec_of(nm), "harness": dict(HARNESS)})
        lab.add_spec("T" + nm, {"set": spec_of(nm)})
    return lab


def run():
    lab = labs()
    J, w = F.J, F._workers()
    jobs = []
    for nm in CELLS:  # seed 0 first, so the floor's digests exist early
        for kind in ("KA", "KB6", "SRC", "SA1", "P4", "TGT"):
            jobs += J(lab, kind, nm, (0,))
    for nm in CELLS:
        for kind in ("KB6", "SRC", "SA1"):
            jobs += J(lab, kind, nm, SEEDS[1:])
        jobs += J(lab, "P4", nm, P4SEEDS[1:])
    jobs += J(lab, "KA", REF, SEEDS[1:]) + J(lab, "TGT", REF, TSEEDS[1:])
    r = lab.run(jobs, workers=w, nice=15)
    print(r, flush=True)
    assert not r["failed"], r["failed"]
    more = []
    for nm in NEW:
        if not F.ka_guard_equal(lab, nm):
            more += J(lab, "KA", nm, SEEDS)
        if not F.tgt_equal(lab, nm):
            more += J(lab, "TGT", nm, TSEEDS)
    if more:
        r = lab.run(more, workers=w, nice=15)
        print(r, flush=True)
        assert not r["failed"], r["failed"]
    return report()


# ------------------------------------------------------------------------------------------------ floor
def _followup_digest(kind, seed):
    ro = F.readouts()[kind]
    p = FOUT / ro.name / "edit" / F._sn(kind, REF) / f"seed{seed}.json"
    return json.loads(p.read_text())["digest"] if p.exists() else None


def floor(lab, V, b7b8):
    CL = F._CL()
    res, ok = {}, {}
    rp = {}
    for kind, seeds in (("KA", (0,)), ("KB6", SEEDS), ("SRC", SEEDS), ("SA1", SEEDS), ("P4", P4SEEDS)):
        here = [x["digest"] for x in F.recs(lab, kind, REF, seeds)]
        there = [_followup_digest(kind, s) for s in seeds]
        rp[kind] = {"seeds": len(seeds), "followup_present": sum(t is not None for t in there),
                    "equal": all(a == b for a, b in zip(here, there))}
    res["REPRO"], ok["REPRO"] = rp, all(v["equal"] and v["followup_present"] == v["seeds"] for v in rp.values())
    tk = {nm: {k: F._d(lab, k, nm) != F._d(lab, k, REF) for k in ("P4", "KB6")} for nm in NEW}
    res["TAKES"], ok["TAKES"] = tk, all(all(x.values()) for x in tk.values())
    kb = {}
    for nm in CELLS:
        a, b = F.recs(lab, "KB6", nm, (0,)), F.recs(lab, "KA", nm, (0,))
        kb[nm] = all(abs(x - y) <= 1e-9 for c in ("t1", "t3-t1")
                     for x, y in zip(F._g(a, F._B6("B6", "delayed_7", c)), F._g(b, F._B6("B6", "delayed_7", c))))
    res["KB6"], ok["KB6"] = kb, all(kb.values())
    st = RS.selftest()
    T = F.targets("POOLED", b7b8)
    T = {t: T[t] for t in MAIN}
    vals = {c: {t: V[c][t] for t in MAIN} for c in V}
    pv = dict(vals, **RS.plant_family(vals, T, REF))
    r = RS.score(dict(FAMILIES, PLANT=["PLANT"]), pv, T, n_boot=500, seed=0)
    fp = {"selftest": st, "plant_top": r["top"], "plant_posterior": r["families"]["PLANT"]["posterior"],
          "plant_p_top": r["families"]["PLANT"]["p_top"]}
    fp["pass"] = bool(st["pass"] and r["top"] == "PLANT" and fp["plant_posterior"] >= .5 and fp["plant_p_top"] >= .8)
    res["FP"], ok["FP"] = fp, fp["pass"]
    rv = {}
    for cell in CELLS:
        Tp = {t: RS.Target(F._mean(V[cell][t]), T[t].sigma, f"planted: {cell}'s seed mean") for t in MAIN}
        rr = RS.score(FAMILIES, vals, Tp, n_boot=200, seed=0)
        post = {g: rr["families"][g]["posterior"] for g in FAMILIES}
        best = max(post.values())
        ties = sorted(g for g in FAMILIES if g != cell and post[g] >= best - .05 and post[cell] >= best - .05)
        rv[cell] = {"posterior": post[cell], "top": rr["top"], "top_posterior": best, "ties": ties,
                    "pass": post[cell] >= best - .05}
    res["RV"], ok["RV"] = rv, all(x["pass"] for x in rv.values())
    rs = {k: 3 * CL.paired_sign(V[REF][k])["se"] for k in ("B6_novice", "B6SRC_novice")}
    rs["P4_expert_se"] = CL.paired_sign(V[REF]["P4_expert"])["se"]
    res["RES"] = rs
    ok["RES"] = all(rs[k] <= F.RES_B6 for k in ("B6_novice", "B6SRC_novice")) and rs["P4_expert_se"] <= F.RES_P4
    res["ok"] = ok
    res["verdict"] = "FLOOR PASS" if all(ok.values()) else \
        "KS EDGE: FLOOR FAIL: NOT READ (" + ", ".join(k for k, v in ok.items() if not v) + ")"
    return res


# ------------------------------------------------------------------------------------------------ the read
def _in_band(V, c, t):
    lo, hi = BANDS[t]
    return lo <= F._mean(V[c][t]) <= hi


def read(V, b7b8):
    p = F._p
    main = F.scored(V, MAIN, "POOLED", b7b8, families=FAMILIES)
    out = {"score": main, "readings": {}}
    for rd in ("AGE", "MEASURED", "ONAGE-REP"):
        r = F.scored(V, MAIN, rd, b7b8, families=FAMILIES)
        out["readings"][rd] = {"top": r["top"], "p": r["families"][r["top"]]["posterior"],
                               "cells": {c: r["families"][c]["posterior"] for c in CELLS}}
    best = main["top"]
    q = main["families"][best]
    move = best != REF and q["p_top"] >= MOVE_P_TOP
    cells = {}
    for c in CELLS:
        f = main["families"][c]
        cells[c] = {"p": f["posterior"], "lo": f["boot_2.5"], "hi": f["boot_97.5"], "p_top": f["p_top"],
                    "misses": f["best_cell_misses"],
                    **{f"z_{t}": main["cell_z"][c][t] for t in BANDS},
                    **{f"mean_{t}": F._mean(V[c][t]) for t in BANDS},
                    **{f"in_band_{t}": _in_band(V, c, t) for t in BANDS}}
    out["cells"] = cells
    s = (f"KS EDGE: BEST {best} (p {p(q['posterior'])} [{p(q['boot_2.5'])}, {p(q['boot_97.5'])}], P(top) "
         f"{p(q['p_top'])}); {('MOVE TO ' + best) if move else 'KS32 STAYS'}")
    if best == "KS256":
        s += "; BEST AT THE NEW TOP OF THE GRID (KS256): THE OPTIMUM MAY LIE BEYOND"
    cross = {}
    for t in BANDS:
        ref_in = cells[REF][f"in_band_{t}"]
        cr = [c for c in NEW if cells[c][f"in_band_{t}"] != ref_in]
        cross[t] = cr
        s += (f"; {t} {'IN' if ref_in else 'OUT OF'} BAND AT KS32 (z {cells[REF]['z_' + t]:+.2f}), "
              + (f"CROSSES AT {', '.join(cr)}" if cr else "DOES NOT CROSS"))
    s += "; CELLS: " + "; ".join(f"{c}: p {p(cells[c]['p'])}, P(top) {p(cells[c]['p_top'])}" for c in CELLS)
    out["crosses"] = cross
    out["move"] = move
    out["verdict"] = s
    out["caveat"] = CAVEAT
    return out


def report():
    lab = labs()
    V = {c: F.values_of(lab, c, {x: x for x in CELLS}) for c in CELLS}
    for c in V:  # registered: identical in every cell
        for g in ("B1", "B2", "B3", "B7", "B8", "P13"):
            assert max(abs(x - y) for x, y in zip(V[c][g], V[REF][g])) <= 1e-12, (c, g)
    b7b8 = {c: F._mean(V[REF][c]) for c in ("B7", "B8")}
    f = floor(lab, V, b7b8)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "floor.json").write_text(json.dumps(f, indent=1, default=float) + "\n")
    print(f["verdict"], json.dumps(f["ok"]))
    res = {"design": "diag/row188_ks_edge.py docstring (read rule committed alone before any run)",
           "label": "development evidence on spent seeds (R0155); a screen, nothing adopted",
           "commit": lab.meta["commit"], "release_base": {"REL": REL, "HARNESS": HARNESS}, "cells": CELLS,
           "reset": F.Z, "bands": BANDS, "floor": f["verdict"]}
    if f["verdict"] == "FLOOR PASS":
        res.update(read(V, b7b8))
        res["table"] = F.table(V)
        res["per_seed"] = V
        print(res["verdict"])
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


if __name__ == "__main__":
    {"run": run, "report": report}[sys.argv[1]]()
