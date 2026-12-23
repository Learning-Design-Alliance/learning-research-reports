"""
Triage of the known-answer battery on the 1.1.0 release base (6 Dec 2026). A diagnostic, not a verdict: no threshold
decides anything here, and nothing is adopted from it.

WHY. reread.py's known-answer readout (KA, N 400, seeds 0-9, all spent) on LearnerSim e136119 gives B2 (spacing at equal
dose) no detectable effect and B8 (productive failure) a small benefit, where the version 1 base gave B2 +0.040
[+0.013, +0.066] and B8 -0.066 [-0.083, -0.049] (the 1.0.0 paper's Table 3). Neither D0063's nor D0064's confirmation
read B8, and both read B2 only against each form alone. Which step moved them?

ARMS (same tree, same readout, same spent seeds; each a set of overrides on world.py's defaults, which are the 1.1.0
release base):
  BASE11  none (the 1.1.0 base; the same cell as reread.py's B1, rerun here so the arms share one lab)
  D0063   D0064's seven constants at their D0063 values (ATT_ETA0 0, C4S_DIAG 0, C4_ETA0 0, ASK_DT 0, G_LESSON .35,
          G_PRACTICE .04, G9_M1_S1 30; the handoff's table)
  NOIL    D0063 with interleaving off (IL_D1 0, IL_D2 0)
  V1LIKE  NOIL with G9 1 and G9_GFIX 0 (version 1's G9 setting; G9_M1_* are inert at G9 1)
V1LIKE is not the version 1 tree: later commits changed code as well as defaults, so V1LIKE is read only as the end of
a chain of switches, not as a reproduction of the 1.0.0 Table 3.

    python3 triage_ka.py run    --learnersim <tree> [--scratch <dir>]   # 40 jobs of about 30 s; resumable
    python3 triage_ka.py report --learnersim <tree> [--scratch <dir>]   # writes out/triage-ka.json

Development evidence on spent seeds. Reads no corpus. Nothing sealed is read: the battery's contrasts are not targets.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reread as RR  # noqa: E402

OUT = HERE / "out" / "triage-ka.json"
LAB = "REL11T"
D0063 = {"ATT_ETA0": 0.0, "C4S_DIAG": 0, "C4_ETA0": 0.0, "ASK_DT": 0.0, "G_LESSON": 0.35, "G_PRACTICE": 0.04,
         "G9_M1_S1": 30.0}
NOIL = {**D0063, "IL_D1": 0, "IL_D2": 0}
V1LIKE = {**NOIL, "G9": 1, "G9_GFIX": 0}
ARMS = {"BASE11": {}, "D0063": D0063, "NOIL": NOIL, "V1LIKE": V1LIKE}
SHOW = ("B1", "B2", "B3", "B4", "B5", "B6_novice", "B6_reversal", "B7", "B8")


def _jobs(FC, L):
    jobs = []
    for name, sets in ARMS.items():
        FC.spec(L, name, sets)
        jobs += FC.jobs_for(L, "KA", name, FC.WSEEDS)
    return jobs


def run(a):
    FC, _, commit = RR._setup(a)
    L = FC.lab(LAB)
    done = FC.run(L, _jobs(FC, L), hours=2)
    print(f"triage jobs {'done' if done else 'left for a relaunch'} (tree {commit[:12]})", flush=True)


def report(a):
    FC, _, commit = RR._setup(a)
    L = FC.lab(LAB)
    _jobs(FC, L)
    CL = FC._CL()
    res = {"tree": commit, "arms": {k: dict(v) for k, v in ARMS.items()}, "seeds": list(FC.WSEEDS), "contrasts": {}}
    for name in ARMS:
        ka = CL.ka_table(FC.recs(L, "KA", name, FC.WSEEDS))
        res["contrasts"][name] = {c: {k: ka["contrasts"][c].get(k) for k in ("g", "se_g", "verdict")}
                                  for c in SHOW if c in ka["contrasts"]}
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    t9 = 2.262157162740992
    print(f"{'':12s}" + "".join(f"{n:>24s}" for n in ARMS))
    for c in SHOW:
        row = []
        for n in ARMS:
            x = res["contrasts"][n].get(c, {})
            row.append(f"{x['g']:+.3f}±{t9 * x['se_g']:.3f} {x['verdict'][:6]:>6s}" if x.get("g") is not None else "-")
        print(f"{c:12s}" + "".join(f"{r:>24s}" for r in row))
    print(f"wrote {OUT.relative_to(RR.ROOT)}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "report"))
    ap.add_argument("--learnersim", required=True)
    ap.add_argument("--scratch", default=os.environ.get("REREAD_SCRATCH", "/tmp/reread-1-1-0"))
    a = ap.parse_args(argv)
    {"run": run, "report": report}[a.cmd](a)


if __name__ == "__main__":
    main()
