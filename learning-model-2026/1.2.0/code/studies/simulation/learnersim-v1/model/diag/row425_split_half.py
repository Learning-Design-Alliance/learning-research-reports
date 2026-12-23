"""
Work queue row 425 (David, 25 Nov; from row 417): in row 400's advice test, search every comparison on a split
half of the 31 spent seeds and confirm on the other half, not only E7. Row 417 searched E1, E2, E3, E6, E8 and E9 on 8
seeds (S8) and found coupling/no-intrinsic-growth's E3 -.035 there, not a candidate, while all 31 seeds give -.073
(SE .009); spacing/v7f's E3 behaves the same way (-.051, SE .009). The row's target: the search sees what 31 seeds show.
DEVELOPMENT EVIDENCE ON SPENT SEEDS: a re-read of row 417's records with a changed rule, not a calibration, a
registration or a flight. No run, no default change; no pinned file is touched. This docstring is the pre-registration,
committed alone before the re-read. Row 417's per-comparison 31-seed D and SE are already published (report.md), so
the 31-seed values are known; what is not yet read is the split-half search and confirmation, and the classes it gives.

RECORDS: row 417's, exactly (its clone, its cells, its seeds, its readout A400), loaded through row417_e7_31.lab() from
LDA_SCRATCH_DIR/row417/. Nothing is re-run. If any record is missing the re-read stops.

THE RULE (row 417's E7 rule, applied to all seven comparisons E1, E2, E3, E6, E7, E8, E9):
  search on S16 = 0-11 and 13-16: CANDIDATE when |z| >= 4 and (|D| >= .05 or the classes differ, row 108's rule,
  margin .05 SD); CONFIRMED on A15 = 17-31 when D has the same sign, |D| >= 3 SE and (|D| >= .05 or the classes differ
  there); FR31: 3 SE(D) <= .05 on all 31 seeds; CANDIDATE31: the CANDIDATE rule on all 31 seeds.
  A comparison reads CHANGES when an S16 candidate is confirmed on A15; NO CHANGE when FR31 holds and there is neither
  an S16 candidate nor a CANDIDATE31; NOT SETTLED otherwise. A rival's advice and class follow row 417's precedence
  unchanged ((a), (b), (c), (c?), UNSORTED; row 400's separability carried beside).

FLOOR (nothing is read unless all pass; a failure is NOT READ, fixed by a dated amendment):
  F0  row 417's F0 (REL2 equals REL by digest) and F3 (every rival constant took) hold on the loaded records.
  F1  ADVICE PLANT: PL_ADV reads CHANGES under this rule with a confirmed comparison at E6 or E7 whose D < 0.
  F2  DERANGED CONTROL (REL against REL, seeds paired with the next seed in S8, C8 and A15 cyclically, as row 417):
      no CANDIDATE on any of the seven comparisons (S16 or CANDIDATE31).

THE READ (fixed here):
  "ROW 425: FLOOR PASS" | "ROW 425: FLOOR FAIL: NOT READ (<checks>)"
  "ROW 425: THE SPLIT-HALF SEARCH CHANGES NO RIVAL'S CLASS" |
  "ROW 425: THE SPLIT-HALF SEARCH CHANGES <n> RIVALS' CLASSES (<rival> <row 417 class> -> <class>, ...)"
  "ROW 425 COUPLING: <class line>" and "ROW 425 V7F: <class line>" (the two rivals that prompted the row), then one
  line per rival in row 417's form: "ROW 425 <rival>: <class line>; row 417: <class>".
  A rival read (c) here goes to a discriminating-design search (row 400's route for class (c)); a (b) rival whose advice
  now changes at a new comparison is disclosed (release disclosures section 36). Neither is decided here.
ORDER (added at commit, rule unchanged): the first commit of this file was refused by the namecheck hook (a private
ledger id in line 2) and the refusal went unnoticed, so the re-read ran once before this file was committed. The only
change between that run and this commit is the removed id and this paragraph; the rule, floor and verdict strings are
as run. The result is reported as read after an uncommitted pre-registration.
AMENDMENT 2 (26 Nov, after the verdicts had been read; an independent code review): F0's "every rival constant took"
part is checked on the loaded records (as row 417's F3 does) rather than read from row 417's report. Nothing else
changes.
CAVEATS: development evidence on spent seeds; the 31-seed values were public before this rule was written, so a
change of class is reported with that disclosed; row 417's caveats carry over.

    LDA_SCRATCH_DIR=<scratch> python3 diag/row425_split_half.py report
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import row417_e7_31 as R417  # noqa: E402

R400 = R417.R400
ADV, MARGIN = R417.ADV, R417.MARGIN
S16, A15, ALL = R417.S16, R417.A15, R417.ALL
OUT = HERE / "out" / "row425"


def advice(base: dict, riv: dict, pair=None) -> dict:
    pair = pair or {s: s for s in ALL}

    def pr(seeds):
        return R417._take(base, [pair[s] for s in seeds]), R417._take(riv, seeds)

    s16, a15, a31 = (R400.adv_cells(*pr(x)) for x in (S16, A15, ALL))
    comps = {}
    for c in ADV:
        v = s16[c]
        conf = bool(v["candidate"] and math.copysign(1, a15[c]["D"]) == math.copysign(1, v["D"]) and R417._confirm(a15[c]))
        fr31, cand31 = bool(a31[c]["FR"]), bool(a31[c]["candidate"])
        st = "CHANGES" if conf else ("NO CHANGE" if fr31 and not v["candidate"] and not cand31 else "NOT SETTLED")
        comps[c] = {"status": st, "candidate": bool(v["candidate"] or cand31), "search": v, "confirm": a15[c],
                    "ALL31": a31[c], "FR31": fr31, "candidate31": cand31}
    ch = [c for c in ADV if comps[c]["status"] == "CHANGES"]
    ns = [c for c in ADV if comps[c]["status"] == "NOT SETTLED"]
    verdict = "CHANGES" if ch else ("NO CHANGE" if not ns else "NOT SETTLED")
    same = all(base[s]["digest"] == riv[s]["digest"] for s in ALL) if pair == {s: s for s in ALL} else False
    return {"verdict": verdict, "changes": ch, "not_settled": ns, "comps": comps, "identical": same}


def classify(a, seps):
    if a["identical"]:
        return "UNSORTED: THE SWITCH DOES NOT REACH THE BASE", "unsorted-inert"
    if a["verdict"] == "NO CHANGE":
        return "(a) DOES NOT CHANGE THE ADVICE", "(a)"
    if seps:
        tl = ", ".join(f"{t} {sp:.2f}" for t, sp in seps)
        adv = ("CHANGES at " + "; ".join(R417._fmt_ch(a["comps"], x) for x in a["changes"]) if a["verdict"] == "CHANGES"
               else "NOT SETTLED at " + ", ".join(a["not_settled"]))
        return f"(b) SEPARABLE (row 400: {tl}); advice {adv}", "(b)"
    if a["verdict"] == "CHANGES":
        x = a["changes"][0]
        v = a["comps"][x]["search"]
        return (f"(c) CHANGES THE ADVICE AT {x} (D {v['D']:+.3f}, SE {v['se']:.3f}; {v['base']} -> {v['rival']}); "
                "NO TARGET SEPARATES IT"), "(c)"
    return f"(c?) ADVICE NOT SETTLED AT {', '.join(a['not_settled'])}; NO TARGET SEPARATES IT", "(c?)"


def report():
    L = R417.lab()
    rels = R417._by_seed(R417._load(L, "REL", ALL))
    recs = {}
    for c in R417.cells():
        r = R417._by_seed(R417._load(L, c, ALL))
        if sorted(r) != sorted(ALL):
            raise SystemExit(f"records missing for {c}")
        recs[c] = r
    old = json.loads((HERE / "out" / "row417" / "report.json").read_text())
    # Amendment 2 (26 Nov, after an independent code review; the verdicts had been read): F3 (every record ran on the
    # base, every rival constant took) is checked here on the loaded records, as row 417 checks it, instead of being
    # read from row 417's report. The rule, the other floors and the verdict strings are unchanged.
    bad = []
    for c, st in R417.cells().items():
        for sd, r in recs[c].items():
            if r["stats"].get("base_kind") != "rel":
                bad.append(f"{c} s{sd} base_kind {r['stats'].get('base_kind')}")
            for t in r["stats"].get("rival_took", []):
                for k, val in t["vals"].items():
                    if k not in t["design_sets"] and val != type(val)(st[k]):
                        bad.append(f"{c} s{sd} {k}={val}")
    ok = {"F0": bool(old["floor"]["F0"]) and not bad}
    rel2 = R417._load(L, "REL2", (0,))
    ok["F0"] = ok["F0"] and bool(rel2) and rel2[0]["digest"] == rels[0]["digest"]
    pl = advice(rels, recs["PL_ADV"])
    ok["F1"] = pl["verdict"] == "CHANGES" and any(
        c in ("E6", "E7") and pl["comps"][c]["search"]["D"] < 0 for c in pl["changes"])
    dr = advice(rels, rels, pair=R417._deranged())
    cands = [c for c in ADV if dr["comps"][c]["candidate"]]
    ok["F2"] = not cands
    res = {"floor": ok, "F1": {"verdict": pl["verdict"], "changes": pl["changes"]},
           "F2": {"candidates": cands, "per_comp": {c: {k: dr["comps"][c]["search"][k] for k in ("D", "se", "z")}
                                                    for c in ADV}}}
    floor_ok = all(ok.values())
    lines = ["ROW 425: FLOOR PASS" if floor_ok else
             f"ROW 425: FLOOR FAIL: NOT READ ({', '.join(k for k, v in ok.items() if not v)})"]
    OUT.mkdir(parents=True, exist_ok=True)
    if floor_ok:
        r400 = R417.row400_report()
        ro = R417.rival_of()
        per, moved = {}, []
        for c in R417.cells():
            if c in ("REL", "PL_ADV"):
                continue
            rid = ro[c]
            o = r400.get(rid, {})
            seps = sorted(((t, v["SP"]) for t, v in (o.get("sep") or {}).items()
                           if v.get("defined") and v.get("separable")), key=lambda x: -x[1])
            a = advice(rels, recs[c])
            cl, klass = classify(a, seps)
            k417 = old["per_cell"][c]["class"]
            if klass != k417:
                moved.append(f"{rid} {k417} -> {klass}")
            per[c] = {"rival": rid, "class": klass, "row417_class": k417, "line": f"ROW 425 {rid}: {cl}; row 417: {k417}",
                      "comps": {x: {"status": a["comps"][x]["status"], "S16": a["comps"][x]["search"],
                                    "A15": a["comps"][x]["confirm"], "ALL31": a["comps"][x]["ALL31"]} for x in ADV}}
        lines.append("ROW 425: THE SPLIT-HALF SEARCH CHANGES NO RIVAL'S CLASS" if not moved else
                     f"ROW 425: THE SPLIT-HALF SEARCH CHANGES {len(moved)} RIVALS' CLASSES ({', '.join(moved)})")
        for tag, rid in (("COUPLING", "coupling/no-intrinsic-growth"), ("V7F", "spacing/v7f-deficient-processing")):
            hit = [v for v in per.values() if v["rival"] == rid]
            if hit:
                lines.append(f"ROW 425 {tag}: " + hit[0]["line"].split(": ", 1)[1])
        lines += [v["line"] for v in per.values()]
        counts = {}
        for v in per.values():
            counts[v["class"]] = counts.get(v["class"], 0) + 1
        res.update({"per_cell": per, "class_counts": counts, "moved": moved})
    res["verdicts"] = lines
    (OUT / "report.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=float) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    report()
