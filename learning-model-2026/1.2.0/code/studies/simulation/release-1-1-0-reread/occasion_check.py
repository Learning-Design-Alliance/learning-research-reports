"""
The occasion check behind the article's clock disclosure (learning-model-2026 1.2.0, Section 7.4; 18 Dec 2026).

WHY. LearnerSim's decay_to(w, cal) applies forgetting up to calendar day cal but leaves w.day unchanged, and
test_score keys its occasion draw (OCC_SD .32) on calendar(w.day). So two delayed sittings taken from one branch day
(patterns.il_interleaving's IL1_d1 and IL1_d30) share the practice day's occasion draw. The one reported number that
pairs two such sittings is IL1_d30_minus_d1 (report-only). This check measures how much the shared draw moves it, on
one seed: the shipped value (shared draw) against a fresh draw per sitting. A check, not a study: it registers no
verdict and changes no reading.

WHAT IT RUNS. A LearnerSim tree at 3ee7025 (first cd94c79) (--learnersim, its model/ on the path). patterns.py's main() is run for the
seed exactly as the release's readout runs it (python3 patterns.py --seed <s>; it writes its usual
model/out/patterns-<version>-seed<s>.json in that tree), with one wrapper: when main() calls il_interleaving on day 300,
the wrapper calls it once as shipped ("shared", the value main() records), then 20 more times with test_score wrapped so
that a sitting with no occ_cal of its own draws its occasion on calendar day decay_cal + offset: offset 0 is the delayed
sitting's own day (what the corrected step will read), offsets 100000 j (j = 1..19) are 19 further independent draws.
il_interleaving branches the world (a deep copy) and seeds its own streams, so the 21 calls differ only in the occasion
draw, and main() goes on with the shipped result. Rounded nowhere; the article rounds once.

OUTPUT (out/occasion-check-seed0.json): {"shared": {IL1_d1, IL1_d30, IL1_d30_minus_d1}, "fresh0" .. "fresh19": the
same, "fresh_summary": {"keys", "mean", "sd" (ddof 1), "corr_d1_d30"}, "seed", "learnersim"}. The article prints
the 3ee7025 run's shared IL1_d30_minus_d1 (-0.140), fresh0's (-0.084), the twenty fresh draws' mean and SD (-0.123,
0.023), and the SD of IL1_d1 over them (.013). The shared value equals the IL1_d30_minus_d1 of patterns.py's own seed-0 output at the same tree.

WHY NOT THE FIRST VALUES. The disclosure first printed -0.176, -0.159, -0.163, 0.018 and .015 from an uncommitted
scratch check that built the world with W.build and school_day alone and called il_interleaving outside patterns.main,
so its world on day 300 was not the readout's (its shared IL1_d30_minus_d1, -0.176, is not seed 0's -0.148 at cd94c79). The scope
audit of 18 Dec found those values in no shipped output; this check replaces them.

RERUN AT 3ee7025 (19 Dec 2026). LearnerSim's 1.2.0 release branch gained D0079: il_interleaving now ends the practice
day (world.end_of_day: helplessness, the forgetting floor's peak, chunks, the two-store day end; no random number) on its
branch before each delayed sitting. The check is rerun unchanged at that commit (EXPECT), and its values replace the
first run's (-0.148, -0.107, -0.139, 0.021, .013 at cd94c79). The fresh draws still key on decay_cal + offset.

    python3 occasion_check.py --learnersim <LearnerSim tree at 3ee7025> [--seed 0] [--out out/occasion-check-seed0.json]

About 8 minutes on one core (patterns.py's run for the seed, about 6.5 minutes, plus 20 calls of il_interleaving), peak
under 2 GB.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXPECT = "3ee7025ce0998f91657089e5c81e384aec34ff14"  # 1.2.0 with D0079 (first cd94c79; see the docstring)
KEYS = ("IL1_d1", "IL1_d30", "IL1_d30_minus_d1")
N_FRESH = 20


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--learnersim", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(HERE / "out" / "occasion-check-seed0.json"))
    a = ap.parse_args(argv)
    ls = Path(a.learnersim).resolve()
    out = Path(a.out).resolve()
    head = subprocess.run(["git", "-C", str(ls), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != EXPECT:
        sys.exit(f"the LearnerSim tree is at {head or '(not a git tree)'}, not {EXPECT[:7]}")
    sys.path.insert(0, str(ls / "model"))
    os.chdir(ls / "model")
    import world as W  # noqa: E402
    import patterns as P  # noqa: E402
    assert P.W is W
    ts, il = W.test_score, P.il_interleaving
    mode = {"off": None}

    def wrapped(c, *args, **kw):
        if mode["off"] is not None and kw.get("occ_cal") is None:
            kw["occ_cal"] = int(c.decay_cal) + mode["off"]
        return ts(c, *args, **kw)

    res = {}

    def il_checked(w):
        assert not res, "il_interleaving called twice by patterns.main"
        shipped = il(w)
        res["shared"] = {k: shipped[k] for k in KEYS}
        W.test_score = wrapped
        try:
            for j in range(N_FRESH):
                mode["off"] = 100000 * j
                o = il(w)
                res[f"fresh{j}"] = {k: o[k] for k in KEYS}
        finally:
            mode["off"] = None
            W.test_score = ts
        return shipped

    P.il_interleaving = il_checked
    sys.argv = ["patterns.py", "--seed", str(a.seed)]
    P.main()
    assert "shared" in res and f"fresh{N_FRESH - 1}" in res, "patterns.main did not call il_interleaving"
    fr = np.array([[res[f"fresh{j}"][k] for k in KEYS] for j in range(N_FRESH)])
    res["fresh_summary"] = {"keys": list(KEYS), "mean": fr.mean(0).tolist(), "sd": fr.std(0, ddof=1).tolist(),
                            "corr_d1_d30": float(np.corrcoef(fr[:, 0], fr[:, 1])[0, 1])}
    res["seed"] = a.seed
    res["learnersim"] = head
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(f"shared {res['shared']['IL1_d30_minus_d1']:+.4f}; fresh0 {res['fresh0']['IL1_d30_minus_d1']:+.4f}; "
          f"{N_FRESH} fresh: mean {fr[:, 2].mean():+.4f} sd {fr[:, 2].std(ddof=1):.4f}; IL1_d1 sd {fr[:, 0].std(ddof=1):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
