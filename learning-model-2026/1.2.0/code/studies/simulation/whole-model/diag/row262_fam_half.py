"""
Fix-queue row 262 (21 Nov 2026): does any tuned or held-out verdict depend on FAM_HALF_X = 3?
DEVELOPMENT EVIDENCE ON SPENT SEEDS (R0155): no constant is adopted and nothing here is a registration. This docstring
is the pass rule; it was committed before any run.

THE QUESTION. FAM_HALF_X (world.py, 3.0) makes familiarity forget three times slower than recall strength. Its size has
no source and its direction is contested: Yonelinas (2002), JML 46, 441-517, doi:10.1006/jmla.2002.2864, pp. 462-464,
reads comparable forgetting rates over delays up to 7 days, recollection often falling more over months (possibly a
floor effect), and Mandler, Pearlstone & Koopmans (1969) familiarity falling faster over 5 weeks. At the world's
timescale the best-supported reading is about 1. Row 262's plan: run the world at FAM_HALF_X 1; if no tuned or held-out
verdict flips, keep 3 and disclose it in the V1 article as a judgement with the source's reading beside it; if one
flips, bring the choice to David before the freeze.

THE ARM. OVERRIDE = discrimination_v2.BASE_OV + "FAM_HALF_X=1"; no code edit. The base is discrimination_v2
Amendment 3's base runs (world defaults, FAM_HALF_X 3), seeds 0-9, read from R262_BASE (the frozen copy's
out/discrimination-v2/runs). Arm runs: seeds 0-9, the same seeds, paired, written to R262_SCRATCH. Every arm run must
carry the same code fingerprint as the base runs (asserted at report), so the only difference is the constant.

PASS RULE (fixed here, before any run):
  P0 EXPRESSES. FAM_HALF_X == 1.0 on the imported module (asserted per job), and on seed 0 at least one of the five
     statistics row 262 names (LA_diff, LB_ratio, H1_bottom, P8_pre_post, G3_value) differs from the base. Else the
     constant is inert: record INERT and stop.
  VERDICT. For every target in targets.yaml with role tuned or held-out and a band [lo, hi]: IN if lo <= mean over seeds
     0-9 <= hi, else OUT (a non-finite or missing value on any seed: NOT COMPUTABLE). Computed for the base and the arm
     on the same seeds. A FLIP is a target IN under one and OUT under the other. A flip whose arm mean or base mean lies
     within one standard error of the mean (over seeds) of the nearest band edge is labelled EDGE; it still counts.
  DECISION. 0 flips: KEEP 3 AND DISCLOSE (row 262 (b)). >= 1 flip: BRING TO DAVID (the choice of FAM_HALF_X goes to
     him before the freeze, with the flips listed).
  READ AND REPORTED (not criteria): every tuned, held-out and diagnostic statistic whose paired change exceeds 3 base
  SDs (SD over base seeds 0-9), with sign. Rounded once, from the unrounded means.

AMENDMENT 1 (21 Nov, after the runs, before any result was read: the report stopped at its own assertion). The code
fingerprint is every module under whole-model/ the job imported, so it also holds the harness: the base runs list
clean_switches.py (the arm definitions discrimination_v2 imports) and the arm runs list this script. Every simulator
module both list (world.py, patterns.py, targets.py, response.py, iafm.py, consolidate.py, open_tasks.py) has the same
sha256. The check now compares the modules both fingerprints list, requires world.py and patterns.py among them, and
records the harness-only differences. Nothing else changes.

    R262_BASE=<frozen copy>/out/discrimination-v2/runs R262_SCRATCH=<dir> python3 diag/row262_fam_half.py run
    python3 diag/row262_fam_half.py job <seed>          # one arm run
    R262_BASE=... R262_SCRATCH=... python3 diag/row262_fam_half.py report   # out/row262-fam-half/result.json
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
OUT = WM / "out" / "row262-fam-half"
SEEDS = list(range(10))
NAMED = ("LA_diff", "LB_ratio", "H1_bottom", "P8_pre_post", "G3_value")
K = 3.0


def _dirs():
    b, s = os.environ.get("R262_BASE"), os.environ.get("R262_SCRATCH")
    assert b and s, "set R262_BASE and R262_SCRATCH"
    return Path(b), Path(s)


def job(seed):
    import discrimination_v2 as D
    seed = int(seed)
    assert seed in D.SPENT_DEV, seed
    _, scr = _dirs()
    os.chdir(WM)
    os.environ["OVERRIDE"] = ",".join([D.BASE_OV, "FAM_HALF_X=1"])
    os.environ["TAG"] = "row262-fam1"
    t0 = time.time()
    import world as W
    assert W.FAM_HALF_X == 1.0, W.FAM_HALF_X
    import patterns as P
    sys.argv = ["patterns.py", "--seed", str(seed)]
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
        P.main()
    f = WM / "out" / f"patterns-{P.VERSION}-seed{seed}.json"
    d = json.loads(f.read_text())
    f.unlink()
    scr.mkdir(parents=True, exist_ok=True)
    tmp = scr / f"fam1-seed{seed}.tmp"
    tmp.write_text(json.dumps({"arm": "fam1", "seed": seed, "override": os.environ["OVERRIDE"], "code": D._code_now(),
                               "seconds": round(time.time() - t0, 1), "stats": d["stats"]}, default=float))
    tmp.replace(scr / f"fam1-seed{seed}.json")


def run(workers=3):
    _, scr = _dirs()
    todo = [s for s in SEEDS if not (scr / f"fam1-seed{s}.json").exists()]
    live = []
    while todo or live:
        while todo and len(live) < workers:
            s = todo.pop(0)
            log = open(scr / f"fam1-seed{s}.log", "w")
            live.append((subprocess.Popen(["nice", "-n", "15", sys.executable, __file__, "job", str(s)], cwd=WM,
                                          stdout=log, stderr=subprocess.STDOUT), s))
            print(f"start {s}", flush=True)
        time.sleep(5)
        for p, s in list(live):
            if p.poll() is not None:
                live.remove((p, s))
                print(f"done {s} rc={p.returncode}", flush=True)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def report():
    import yaml
    base_dir, scr = _dirs()
    B = {s: json.loads((base_dir / f"base-seed{s}.json").read_text()) for s in SEEDS}
    A = {s: json.loads((scr / f"fam1-seed{s}.json").read_text()) for s in SEEDS}
    HARNESS = {"clean_switches.py", "diag/row262_fam_half.py"}  # Amendment 1
    cb = {json.dumps(r["code"], sort_keys=True) for r in B.values()}
    ca = {json.dumps(r["code"], sort_keys=True) for r in A.values()}
    assert len(cb) == 1 and len(ca) == 1, "base or arm runs come from more than one code version"
    fb, fa = json.loads(cb.pop()), json.loads(ca.pop())
    shared = set(fb) & set(fa)
    assert {"world.py", "patterns.py"} <= shared, "world.py or patterns.py missing from a fingerprint"
    assert all(fb[f] == fa[f] for f in shared), "a shared module differs between base and arm"
    only = sorted((set(fb) ^ set(fa)))
    assert set(only) <= HARNESS, f"non-harness modules in one fingerprint only: {only}"
    codes = {json.dumps({f: fb[f] for f in sorted(shared)})}
    b0, a0 = B[0]["stats"], A[0]["stats"]
    p0 = {k: {"base": b0.get(k), "arm": a0.get(k)} for k in NAMED}
    expresses = any(b0.get(k) != a0.get(k) for k in NAMED)
    res = {"design": "diag/row262_fam_half.py docstring (pass rule committed before any run)",
           "label": "development evidence on spent seeds (R0155)", "seeds": SEEDS,
           "code": json.loads(codes.pop()), "harness_only": only, "P0": {"named": p0, "expresses": expresses}}
    if not expresses:
        res["decision"] = "INERT"
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
        print("INERT")
        return

    def mse(runs, k):
        v = [runs[s]["stats"].get(k) for s in SEEDS]
        if not all(_num(x) for x in v):
            return None
        m = sum(v) / len(v)
        sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
        return m, sd / math.sqrt(len(v)), sd

    ents = yaml.safe_load((WM / "targets.yaml").read_text())["entries"]
    verdicts, flips = {}, []
    for e in ents:
        if e.get("role") not in ("tuned", "held-out") or not isinstance(e.get("band"), list):
            continue
        k, (lo, hi) = e["key"], e["band"]
        b, a = mse(B, k), mse(A, k)
        if b is None or a is None:
            verdicts[k] = {"role": e["role"], "verdict": "NOT COMPUTABLE", "base_ok": b is not None,
                           "arm_ok": a is not None}
            continue
        vin = lambda m: lo <= m <= hi
        edge = lambda m, se: min(abs(m - lo), abs(m - hi)) <= se
        r = {"role": e["role"], "band": [lo, hi], "base": b[0], "base_se": b[1], "arm": a[0], "arm_se": a[1],
             "base_in": vin(b[0]), "arm_in": vin(a[0])}
        r["flip"] = r["base_in"] != r["arm_in"]
        r["edge"] = r["flip"] and (edge(b[0], b[1]) or edge(a[0], a[1]))
        verdicts[k] = r
        if r["flip"]:
            flips.append(k)
    moved = {}
    roles = {e["key"]: e.get("role") for e in ents}
    for k in sorted(set(B[0]["stats"]) & set(A[0]["stats"])):
        b, a = mse(B, k), mse(A, k)
        if b is None or a is None or b[2] == 0:
            continue
        diffs = [A[s]["stats"][k] - B[s]["stats"][k] for s in SEEDS]
        z = (sum(diffs) / len(diffs)) / b[2]
        if abs(z) >= K:
            moved[k] = {"role": roles.get(k, "unregistered"), "z_base_sd": z, "base": b[0], "arm": a[0]}
    res.update({"verdicts": verdicts, "flips": flips, "edge_flips": [k for k in flips if verdicts[k]["edge"]],
                "moved_3sd": moved,
                "decision": "KEEP 3 AND DISCLOSE" if not flips else "BRING TO DAVID"})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(res["decision"], "flips:", flips, "edge:", res["edge_flips"], "moved:", len(moved))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    {"run": lambda: run(int(os.environ.get("WORKERS", "3"))), "job": lambda: job(sys.argv[2]),
     "report": report}[cmd]()
