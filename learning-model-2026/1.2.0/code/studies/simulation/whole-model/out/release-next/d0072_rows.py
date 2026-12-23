"""Read LearnerSim decision D0072's two tables into JSON, so that the paper's numbers for its tuned long-gap rows have a
source in the code package.

D0072 (LearnerSim, 7 Dec 2026) added three tuned targets from one learner half of KDD Cup 2010 Bridge to Algebra
2008-09: MF_longgap_drop, MF_longgap_vs_short and ES_day_carry_r. It prints, per key, the source estimate with its 95%
interval and the registered band, and the release base's simulated values on spent seeds 0-3 (1,500 learners, maths
attempts): mean, seed SD and the value per seed. This script reads D0072 from a LearnerSim clone at a given commit with
`git show`, parses those two Markdown tables as printed, and writes them unchanged (numbers as decimals, no rounding,
no recomputation). It reads no corpus and runs no simulation: the numbers are D0072's, and anyone can read them there.

    python3 d0072_rows.py --learnersim <clone> [--commit 650ff54...] --json out/d0072-rows.json

The research release reads MF_longgap_drop's source estimate (-0.1089), band ([-0.17, -0.072]) and spent-seed mean
(-0.051) from the output (learning-model-2026 1.1.0, Abstract, Changes and Section 7.2).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

COMMIT = "650ff54dfa67c250977b18bcda8c8f59339015c1"
NUM = r"[-+]?\d*\.\d+|[-+]?\d+"


def num(s: str) -> float:
    return float(s.replace("−", "-"))


def nums(s: str) -> list[float]:
    return [num(x) for x in re.findall(NUM, s.replace("−", "-"))]


def rows(text: str, header: str) -> list[list[str]]:
    """The body rows of the Markdown table whose header line starts with `header`."""
    lines = text.splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith(header))
    out = []
    for l in lines[i + 2:]:
        if not l.startswith("|"):
            break
        out.append([c.strip() for c in l.strip().strip("|").split("|")])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--learnersim", type=Path, required=True)
    ap.add_argument("--commit", default=COMMIT)
    ap.add_argument("--json", type=Path, required=True)
    a = ap.parse_args()
    names = subprocess.run(["git", "-C", str(a.learnersim), "ls-tree", "--name-only", a.commit, "decisions/"],
                           capture_output=True, text=True, check=True).stdout.split()
    path = next(n for n in names if Path(n).name.startswith("D0072"))
    text = subprocess.run(["git", "-C", str(a.learnersim), "show", f"{a.commit}:{path}"],
                          capture_output=True, text=True, check=True).stdout
    out = {"learnersim_commit": a.commit, "decision": path, "source": {}, "spent_seeds": {}}
    for key, est, band, _mech in rows(text, "| key | source estimate"):
        e = nums(est)
        out["source"][key.strip("`")] = {"estimate": e[0], "ci95": e[1:3], "band": nums(band)[:2]}
    for key, sim, per_seed, band, _all in rows(text, "| key | maths (registered)"):
        m = nums(sim)
        out["spent_seeds"][key.strip("`")] = {"mean": m[0], "seed_sd": m[1], "per_seed": nums(per_seed),
                                              "band": nums(band.split(":")[0])[:2],
                                              "outside_on_every_seed": "outside on every seed" in band}
    a.json.parent.mkdir(parents=True, exist_ok=True)
    a.json.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
