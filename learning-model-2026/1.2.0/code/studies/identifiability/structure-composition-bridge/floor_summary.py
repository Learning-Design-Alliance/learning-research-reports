"""(h8d) corpus arm: tally the floor (out/floor/<world>-s<seed>.json) under the registered pass rule and write
out/floor.json. The rule is the registration's (sc_bridge.py docstring, FLOOR and AMENDMENT 1), applied to the primary
verdicts (`correct_A`); the static rival's tally under the same rule is reported beside it and does not decide.
  core (W1, W1t, W2, W3-24, W3-32, W3-40, W4, W5, W6): each right in >= 36 of 40;
  mimics (W7, W8): each right in >= 36 of 40;
  precommitted rerun, at most once: if exactly one core world has 34 or 35 (every other world passing), every world is run
  on seeds 20261219101-140 (`sc_bridge.py --floor --rerun`) and passes if every world is wrong in at most 8 of 80.
Declared consequences: core fails -> "UNANSWERABLE: BRIDGE 2008-09 HALF A LAYOUT FAILS THE FLOOR", no outcome read; core
passes and a mimic fails -> the reading is made and the imitated verdict is replaced on the corpus by
"UNANSWERABLE: <VERDICT> NOT SEPARATED FROM <MIMIC>". Reads no corpus outcome."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sc_bridge as B  # noqa: E402

IMITATES = {"W7": ("COMPOSES or SWITCHES", "inherited difficulty"), "W8": ("ASSOCIATES", "a first-encounter cost")}


def tally(folder, seeds, key):
    out = {}
    for st in B.SETTINGS:
        rows = [json.loads((HERE / "out" / folder / f"{st}-s{s}.json").read_text()) for s in seeds
                if (HERE / "out" / folder / f"{st}-s{s}.json").exists()]
        vk = "verdict_A" if key == "correct_A" else "verdict"
        out[st] = {"n": len(rows), "right": sum(bool(r[key]) for r in rows),
                   "verdicts": {v: sum(r[vk] == v for r in rows) for v in sorted({r[vk] for r in rows})},
                   "learnersim": sorted({r["learnersim"] for r in rows}),
                   "seconds_median": sorted(r["seconds"] for r in rows)[len(rows) // 2] if rows else None}
    return out


def judge(t):
    core_fail = [s for s in B.CORE if t[s]["right"] < 36]
    mimic_fail = [s for s in ("W7", "W8") if t[s]["right"] < 36]
    return core_fail, mimic_fail


def main():
    t = tally("floor", B.FLOOR_SEEDS, "correct_A")
    missing = {s: v["n"] for s, v in t.items() if v["n"] != 40}
    if missing:
        raise SystemExit(f"floor incomplete: {missing}")
    core_fail, mimic_fail = judge(t)
    summ = {"rule": "primary (amendment 1) verdicts: each core world right in >= 36 of 40, each mimic in >= 36 of 40; "
                    "rerun once on seeds 20261219101-140 if exactly one core world has 34-35 (pass: every world wrong "
                    "<= 8 of 80)",
            "seeds": [B.FLOOR_SEEDS[0], B.FLOOR_SEEDS[-1]],
            "layout_sha256": json.loads((HERE / "out" / "layout.json").read_text())["layout_sha256"],
            "constants_A": {"GAP_A": B.GAP_A, "SLOPE_A": B.SLOPE_A, "LR_A": B.LR_A, "CONT_MAX": B.CONT_MAX},
            "primary": t, "core_failing": core_fail, "mimics_failing": mimic_fail, "rerun_used": False}
    rerun_due = (len(core_fail) == 1 and t[core_fail[0]]["right"] in (34, 35) and not mimic_fail)
    core_pass = not core_fail
    if rerun_due:
        t2 = tally("floor-rerun", B.RERUN_SEEDS, "correct_A")
        if any(v["n"] != 40 for v in t2.values()):
            summ["outcome"] = "RERUN DUE: run sc_bridge.py --floor --rerun (seeds 20261219101-140)"
            (HERE / "out" / "floor.json").write_text(json.dumps(summ, indent=1))
            print(summ["outcome"])
            return
        wrong = {s: (40 - t[s]["right"]) + (40 - t2[s]["right"]) for s in B.SETTINGS}
        summ.update(rerun_used=True, rerun={"primary": t2, "wrong_of_80": wrong})
        core_pass = all(wrong[s] <= 8 for s in B.CORE)
        mimic_fail = [s for s in ("W7", "W8") if wrong[s] > 8]
        summ["mimics_failing"] = mimic_fail
    if not core_pass:
        summ["outcome"] = "FLOOR FAILS: UNANSWERABLE: BRIDGE 2008-09 HALF A LAYOUT FAILS THE FLOOR"
    elif not mimic_fail:
        summ["outcome"] = "FLOOR PASSES: core and mimics"
    else:
        summ["outcome"] = "FLOOR PASSES (core); mimic failing: " + "; ".join(
            f"{m}: corpus {IMITATES[m][0]} reads UNANSWERABLE: {IMITATES[m][0]} NOT SEPARATED FROM {IMITATES[m][1]}"
            for m in mimic_fail)
    rv = tally("floor", B.FLOOR_SEEDS, "correct")
    cf, mf = judge(rv)
    summ["rival_static"] = {"worlds": {s: {"right": v["right"], "verdicts": v["verdicts"]} for s, v in rv.items()},
                            "core_failing": cf, "mimics_failing": mf,
                            "outcome": "passes" if not cf and not mf else
                            f"fails (core {cf}, mimics {mf}); reported only, the rival does not decide"}
    (HERE / "out" / "floor.json").write_text(json.dumps(summ, indent=1))
    print(summ["outcome"])
    print(json.dumps({s: v["right"] for s, v in t.items()}), json.dumps({s: v["right"] for s, v in rv.items()}))


if __name__ == "__main__":
    main()
