"""
Work queue row 417 (approved by David before the model freeze): read E7 at all 31 spent seeds in every advice test of
row 400's kind. At 16 seeds E7's paired SE is about .02 against the .0167 the resolution rule needs (3 SE <= .05), so
every rival row 400 left NOT SETTLED was unsettled at E7 alone. The row's target: E7 is resolvable in advice tests.
DEVELOPMENT EVIDENCE ON SPENT SEEDS: a re-read of the advice test, not a calibration, a registration or a flight. No
default changes; world.py, patterns.py, the simulator statistics, flight2_*, score_flight2, mechanisms.yaml,
targets.yaml, target_registry.py, release_base.py and score.py are untouched. This docstring is the pre-registration;
the file is committed alone (with row 400's script, unchanged, which it imports), before any run of it.

BASE: release_base.REL and HARNESS, imported, never retyped. At this commit REL holds the motivation stack R5 (D0027),
which row 400's advice runs did not; row 415 found that the targets readout and the advice readout now install the same
world (576 constants identical; H cannot reach the advice) and that R5 reaches the advice comparisons. So this run is
also row 400's advice test re-read on the agreed base.

THE CELLS (row 400's, diag/row400_separability.RUN, values unchanged): REL; every rival row 400 ran on the advice
readout (RUN less the three memory rivals G9 refuses: 35 cells, the two row 400 found inert among them); the four row
400 held TGT-ONLY because V8F and V8E2 were off in the advice (VR1, VR3, GFN, SUPPR), which now run in it; and the advice
plant PL_ADV (R188_NOHALF 0). Specs: row403b_open_cells.on_base_spec({"set": <the rival's constants>}). Readout: row
400's A400 (rb_readout part e19 with each rival constant's value recorded at every design-world install). Seeds: all 31
spent seeds (0-31 less 12), for every cell. S8 = 0-7, C8 = 8-11 and 13-16, A15 = 17-31; S16 = S8 + C8.

THE ADVICE TEST (row 400's rule, diag/row400_separability.advice, with E7 alone changed):
  E1, E2, E3, E6, E8, E9: unchanged. Search on S8: CANDIDATE when |z| >= 4 and (|D| >= .05 or REL's and the rival's g
    are settled in different classes, row 108's rule, margin .05 SD); CONFIRMED on C8 when D has the same sign, |D| >= 3
    SE and (|D| >= .05 or the classes differ there). FR: 3 SE(D) <= .05 at S8 or at S16.
  E7: search on S16 (the same CANDIDATE rule); CONFIRMED on A15 (the same confirmation rule); FR31: 3 SE(D) <= .05 on all
    31 seeds; CANDIDATE31: the CANDIDATE rule on all 31 seeds. E7 reads CHANGES when a S16 candidate is confirmed on
    A15; NO CHANGE when FR31 holds and there is neither a S16 candidate nor a CANDIDATE31; NOT SETTLED otherwise.
  A rival's advice: CHANGES if some comparison is CONFIRMED (E7: CHANGES); NO CHANGE if no comparison changes and every
  comparison resolves (FR for the six, the E7 rule's NO CHANGE for E7); NOT SETTLED otherwise.
  Class (row 400's precedence, with row 400's separability, read by its targets readout, beside): (a) when NO CHANGE;
  (b) when CHANGES or NOT SETTLED and row 400 found the rival separable at some target; (c) when CHANGES and no target
  separated it; (c?) when NOT SETTLED and none did; UNSORTED: THE SWITCH DOES NOT REACH THE BASE when every record
  equals REL's by digest. Row 400's targets-readout separating powers were read on C2, which is the current base plus
  H; its battery (KA) and carry (SA1) powers were read on the base before D0027. They are carried, not re-read.
  Beside, deciding nothing: every comparison's paired D and SE on all 31 seeds, and row 400's verdict for each rival.

THE READ (fixed here):
  E7 RESOLVES when FR31 holds at E7 (paired SE <= .0167) for every rival cell and the plant.
  "ROW 417: E7 RESOLVES AT 31 SEEDS IN EVERY ADVICE TEST (max E7 paired SE <x> at <cell>)" |
  "ROW 417: E7 DOES NOT RESOLVE AT 31 SEEDS FOR <cells> (E7 paired SE <x>, ...)"
  per rival: "ROW 417 <rival>: <class line>; E7 D <d> (SE <se>, 31 seeds); row 400: <row 400's class>" with the class
  line "(a) DOES NOT CHANGE THE ADVICE" | "(b) SEPARABLE (row 400: <targets>); advice <CHANGES at <c>: D <d> (SE <se>),
  <class> -> <class> | NOT SETTLED at <cells>>" | "(c) CHANGES THE ADVICE AT <c> (D <d>, SE <se>; <class> -> <class>);
  NO TARGET SEPARATES IT" | "(c?) ADVICE NOT SETTLED AT <cells>; NO TARGET SEPARATES IT" | "UNSORTED: THE SWITCH DOES
  NOT REACH THE BASE"; " [PROVISIONAL: THREE-CONSTANT RE-SCORE]" appended where row 400 appended it.
  Every advice change is stated with both labels, so a size change inside one label is not read as a flip.

FLOOR (first; nothing is read unless all pass; a failure is NOT READ, fixed by a dated amendment):
  F0  NULL: REL under a second spec name (REL2) equals REL by digest at seed 0.
  F1  ADVICE PLANT: PL_ADV reads CHANGES with a confirmed comparison at E6 or E7 whose D < 0 (row 400's FA).
  F2  DERANGED CONTROL (family-matched, REL against REL; deranged: within S8, within C8 and within A15 the seeds are
      paired with the next seed in their set, cyclically, so no seed meets itself): no CANDIDATE on any of the seven
      comparisons (E7 by its S16 and CANDIDATE31 rules, the others on S8).
  F3  TOOK: every record of every cell has base_kind "rel", and every rival constant took its value at every
      design-world install except where the design world sets that key itself (counted as MASKED, reported), as row
      400's FT.
CAVEATS: development evidence on spent seeds; every class rests on the release base before the three-constant
re-score; a switch as built may not produce its rival's own effect; the separability beside each class is row 400's
and part of it was read on the base before D0027; no seeds remain after 31 to confirm a CANDIDATE31 on its own.

COMPUTE AND PLACEMENT (local only; this container: 4 cores, 15 GB, no cgroup memory limit, 2.2 GB free disk).
Measured: row 415's whole advice jobs on this machine, 4 at once, 62-70 s each (row 415's job lines, 25 Nov); peak
memory per advice job 172 MB (row 400's placement table, same readout).
  | job                       | jobs                    | s/job | peak   | device                    | limit |
  | A400 (designs a, a, b, c) | 41 cells x 31 + 1 (REL2)| 70    | 172 MB | local, 4 workers, nice 10 | 15 GB |
PROJECTION: 1,272 jobs, about 89,000 core-seconds, 6.2 h wall at 4 workers (x1.2: 7.4 h); peak 4 x 172 MB = 0.7 GB;
records about 60 MB. Launched detached (setsid nohup), resumable from the per-job records (clone_lab), with a tracked
watcher on its PID (timeout 2 h, restarted at its limit until the job ends). Per-seed records stay in
LDA_SCRATCH_DIR/row417/ (the session scratch); aggregates only in diag/out/row417/ (report.json, report.md).

    LDA_SCRATCH_DIR=<scratch> python3 diag/row417_e7_31.py setup | go [hours] | report
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
WM = HERE.parent
sys.path.insert(0, str(HERE))
import row400_separability as R400  # noqa: E402
import release_base as RB  # noqa: E402  (already on the path through row 400's import)
from clone_lab import Lab  # noqa: E402
import paths as _paths  # noqa: E402

REL = dict(RB.REL)
ROOT = _paths.scratch_root() / "row417"
OUT = HERE / "out" / "row417"
PYPATH = [str(HERE), str(WM / "lab")]
SELF_FILES = [f"{R400.layout.MODEL_REL}/diag/{f}" for f in ("row417_e7_31.py", "row400_separability.py")]
S8, C8 = R400.S8, R400.C8
A15 = tuple(range(17, 32))
S16 = S8 + C8
ALL = S16 + A15
ADV, MARGIN, K_CAND = R400.ADV, R400.MARGIN, R400.K_CAND
assert sorted(ALL) == sorted(set(range(32)) - {12})
A400 = R400.A400


def cells() -> dict:
    out = {"REL": {}}
    for rid, (c, st) in R400.RUN.items():
        if c in R400.G9_REFUSED:
            continue
        out[c] = dict(st)
    out["PL_ADV"] = dict(R400.PLANTS["PL_ADV"])
    return out


def rival_of() -> dict:
    return {c: rid for rid, (c, _st) in R400.RUN.items() if c not in R400.G9_REFUSED}


def specs() -> dict:
    sys.path.insert(0, str(HERE))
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
    js = []
    for c in cells():  # seed-major within a cell keeps REL and PL_ADV first
        js += [L.job(A400, "edit", c, s, pythonpath=PYPATH) for s in ALL]
    js.append(L.job(A400, "edit", "REL2", 0, pythonpath=PYPATH))
    return js


def go(hours=None):
    deadline = time.time() + float(hours) * 3600 if hours else None
    setup()
    L = lab()
    os.environ.pop("OVERRIDE", None)
    r = L.run(all_jobs(L), workers=int(os.environ.get("R417_WORKERS", "4")), deadline=deadline, nice=10)
    for f in r.get("failed", []):
        print("FAILED:", f, flush=True)
    print("left:", r["left"], "failed:", len(r.get("failed", [])), flush=True)


# ------------------------------------------------------------------------------------------------ the rule
def _load(L, cell, seeds):
    x = L.load(A400, "edit", cell, seeds, strict=True)
    return sorted(x, key=lambda r: list(ALL).index(r["seed"]) if r["seed"] in ALL else r["seed"])


def _by_seed(recs):
    return {r["seed"]: r for r in recs}


def _take(rs, seeds):
    return [rs[s] for s in seeds]


def _confirm(w):
    return bool(w["D"] != 0 and abs(w["D"]) >= 3 * w["se"] and (abs(w["D"]) >= MARGIN or w["class_change"]))


def advice(base: dict, riv: dict, pair=None) -> dict:
    """base, riv: {seed: record}. pair maps a rival seed to the base seed it is paired with (identity by default)."""
    pair = pair or {s: s for s in ALL}

    def pr(seeds):
        return _take(base, [pair[s] for s in seeds]), _take(riv, seeds)

    s8, c8, s16, a15, a31 = (R400.adv_cells(*pr(x)) for x in (S8, C8, S16, A15, ALL))
    comps = {}
    for c in ADV:
        if c != "E7":
            v = s8[c]
            conf = bool(v["candidate"] and math.copysign(1, c8[c]["D"]) == math.copysign(1, v["D"]) and _confirm(c8[c]))
            fr = bool(v["FR"] or s16[c]["FR"])
            st = "CHANGES" if conf else "NO CHANGE" if fr else "NOT SETTLED"
            comps[c] = {"status": st, "candidate": v["candidate"], "search": v, "confirm": c8[c], "S16": s16[c],
                        "ALL31": a31[c], "FR": fr}
        else:
            v = s16[c]
            conf = bool(v["candidate"] and math.copysign(1, a15[c]["D"]) == math.copysign(1, v["D"]) and _confirm(a15[c]))
            fr31 = bool(a31[c]["FR"])
            cand31 = bool(a31[c]["candidate"])
            st = "CHANGES" if conf else ("NO CHANGE" if fr31 and not v["candidate"] and not cand31 else "NOT SETTLED")
            comps[c] = {"status": st, "candidate": bool(v["candidate"] or cand31), "search": v, "confirm": a15[c],
                        "ALL31": a31[c], "FR31": fr31, "candidate31": cand31}
    ch = [c for c in ADV if comps[c]["status"] == "CHANGES"]
    ns = [c for c in ADV if comps[c]["status"] == "NOT SETTLED"]
    verdict = "CHANGES" if ch else ("NO CHANGE" if not ns else "NOT SETTLED")
    same = all(base[s]["digest"] == riv[s]["digest"] for s in ALL) if pair == {s: s for s in ALL} else False
    return {"verdict": verdict, "changes": ch, "not_settled": ns, "comps": comps, "identical": same}


def _deranged():
    pair = {}
    for grp in (S8, C8, A15):
        g = list(grp)
        for i, s in enumerate(g):
            pair[s] = g[(i + 1) % len(g)]
    return pair


# ------------------------------------------------------------------------------------------------ row 400 beside
def row400_report() -> dict:
    p = HERE / "out" / "row400" / "report.json"
    try:
        txt = p.read_text() if p.exists() else subprocess.check_output(
            ["git", "show", "origin/row400:" + str(p.relative_to(R400.REPO))], cwd=R400.REPO, text=True,
            stderr=subprocess.DEVNULL)
    except Exception:
        return {}
    return {x["id"]: x for x in json.loads(txt)["rivals"]}


def _fmt_ch(comps, c):
    v = comps[c]["search"]
    return f"{c}: D {v['D']:+.3f} (SE {v['se']:.3f}), {v['base']} -> {v['rival']}"


def report():
    L = lab()
    res, ok = {}, {}
    rels = _by_seed(_load(L, "REL", ALL))
    missing = {}
    recs = {}
    for c in cells():
        r = _by_seed(_load(L, c, ALL))
        if sorted(r) != sorted(ALL):
            missing[c] = sorted(set(ALL) - set(r))
        recs[c] = r
    if missing:
        raise SystemExit(f"records missing: {missing}")
    rel2 = _load(L, "REL2", (0,))
    ok["F0"] = bool(rel2) and rel2[0]["digest"] == rels[0]["digest"]
    pl = advice(rels, recs["PL_ADV"])
    hit = [c for c in pl["changes"] if c in ("E6", "E7") and pl["comps"][c]["search"]["D"] < 0]
    ok["F1"] = pl["verdict"] == "CHANGES" and bool(hit)
    res["F1"] = {"verdict": pl["verdict"], "changes": pl["changes"],
                 "E6": pl["comps"]["E6"]["search"], "E7": pl["comps"]["E7"]["search"]}
    dr = advice(rels, rels, pair=_deranged())
    cands = [c for c in ADV if dr["comps"][c]["candidate"]]
    ok["F2"] = not cands
    res["F2"] = {"candidates": cands, "E7_se_31": dr["comps"]["E7"]["ALL31"]["se"],
                 "per_comp": {c: {k: dr["comps"][c]["search"][k] for k in ("D", "se", "z")} for c in ADV}}
    bad, masked = [], {}
    for c, st in cells().items():
        for s, r in recs[c].items():
            if r["stats"].get("base_kind") != "rel":
                bad.append(f"{c} s{s} base_kind {r['stats'].get('base_kind')}")
            for t in r["stats"].get("rival_took", []):
                for k, val in t["vals"].items():
                    if k in t["design_sets"]:
                        masked[f"{c}:{k}"] = masked.get(f"{c}:{k}", 0) + 1
                    elif val != type(val)(st[k]):
                        bad.append(f"{c} s{s} {k}={val}")
    ok["F3"] = not bad
    res["F3"] = {"bad": bad[:20], "n_bad": len(bad), "masked_installs": masked}
    floor_ok = all(ok.values())
    res["floor"] = ok
    lines = ["ROW 417: FLOOR PASS" if floor_ok else
             f"ROW 417: FLOOR FAIL: NOT READ ({', '.join(k for k, v in ok.items() if not v)})"]
    res["verdicts"] = lines
    OUT.mkdir(parents=True, exist_ok=True)
    if not floor_ok:
        (OUT / "report.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=float) + "\n")
        print("\n".join(lines))
        return
    r400 = row400_report()
    ro = rival_of()
    per, e7se = {}, {}
    for c in cells():
        if c == "REL":
            continue
        a = advice(rels, recs[c])
        e7se[c] = a["comps"]["E7"]["ALL31"]["se"]
        if c == "PL_ADV":
            per[c] = {"advice": a}
            continue
        rid = ro[c]
        old = r400.get(rid, {})
        seps = sorted(((t, v["SP"]) for t, v in (old.get("sep") or {}).items() if v.get("defined") and v.get("separable")),
                      key=lambda x: -x[1])
        e7 = a["comps"]["E7"]["ALL31"]
        if a["identical"]:
            cl = "UNSORTED: THE SWITCH DOES NOT REACH THE BASE"
            klass = "unsorted-inert"
        elif a["verdict"] == "NO CHANGE":
            cl, klass = "(a) DOES NOT CHANGE THE ADVICE", "(a)"
        elif seps:
            tl = ", ".join(f"{t} {sp:.2f}" for t, sp in seps)
            adv = ("CHANGES at " + "; ".join(_fmt_ch(a["comps"], x) for x in a["changes"]) if a["verdict"] == "CHANGES"
                   else "NOT SETTLED at " + ", ".join(a["not_settled"]))
            cl, klass = f"(b) SEPARABLE (row 400: {tl}); advice {adv}", "(b)"
        elif a["verdict"] == "CHANGES":
            x = a["changes"][0]
            v = a["comps"][x]["search"]
            cl = (f"(c) CHANGES THE ADVICE AT {x} (D {v['D']:+.3f}, SE {v['se']:.3f}; {v['base']} -> {v['rival']}); "
                  "NO TARGET SEPARATES IT")
            klass = "(c)"
        else:
            cl, klass = f"(c?) ADVICE NOT SETTLED AT {', '.join(a['not_settled'])}; NO TARGET SEPARATES IT", "(c?)"
        prov = " [PROVISIONAL: THREE-CONSTANT RE-SCORE]" if old.get("provisional") else ""
        oldc = old.get("class") or ("TGT-ONLY, (a) BY CONSTRUCTION" if c in R400.TGT_ONLY else "not in row 400's report")
        line = f"ROW 417 {rid}: {cl}; E7 D {e7['D']:+.3f} (SE {e7['se']:.3f}, 31 seeds); row 400: {oldc}{prov}"
        per[c] = {"rival": rid, "class": klass, "line": line, "advice": a, "row400_class": old.get("class"),
                  "row400_line": old.get("line"), "separable_row400": seps}
    worst = max(e7se, key=e7se.get)
    unres = {c: s for c, s in e7se.items() if not 3 * s <= MARGIN}
    head = (f"ROW 417: E7 RESOLVES AT 31 SEEDS IN EVERY ADVICE TEST (max E7 paired SE {e7se[worst]:.4f} at {worst})"
            if not unres else "ROW 417: E7 DOES NOT RESOLVE AT 31 SEEDS FOR "
            + ", ".join(f"{c} (E7 paired SE {s:.4f})" for c, s in sorted(unres.items())))
    lines.append(head)
    lines += [per[c]["line"] for c in per if c != "PL_ADV"]
    counts = {}
    for c, v in per.items():
        if c != "PL_ADV":
            counts[v["class"]] = counts.get(v["class"], 0) + 1
    res.update({"verdicts": lines, "e7_se_31": e7se, "per_cell": per, "class_counts": counts,
                "clone_commit": L.meta["commit"], "seeds": {"S8": S8, "C8": C8, "A15": A15}})
    (OUT / "report.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=float) + "\n")
    write_md(res)
    print("\n".join(lines))
    print("classes:", counts)


def write_md(res):
    L = ["# Row 417 report (generated by diag/row417_e7_31.py report)", "", "```"] + res["verdicts"] + ["```", "",
         "## Every comparison on all 31 seeds (beside; D = rival - REL, paired SE)", "",
         "| cell | " + " | ".join(ADV) + " | advice |", "|---|" + "---:|" * len(ADV) + "---|"]
    for c, v in res["per_cell"].items():
        a = v["advice"]
        L.append(f"| {c} | " + " | ".join(f"{a['comps'][x]['ALL31']['D']:+.3f} ({a['comps'][x]['ALL31']['se']:.3f})"
                                           for x in ADV) + f" | {a['verdict']} |")
    L += ["", f"Classes: {res['class_counts']}", ""]
    (OUT / "report.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "go":
        go(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        {"setup": setup, "report": report}[cmd]()
