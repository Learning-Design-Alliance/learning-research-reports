"""
The 1.1.0 release base re-read (5 Dec 2026). learning-model-2026's Tables 3b, 3c and 3d (and the abstract's count) score
the version 1 base's readings (LearnerSim model/diag/out/final-calibration/stage-c.json, direct.B1). LearnerSim's 1.1.0
release base is a different world: D0063 (interleaving IL_D1/IL_D2, G9_GFIX, G9 5 with M1) and D0064 (the practice-
accuracy fit r2_11), LearnerSim main 2131b4a23e, release base digest c6e49e9e1f3fa037. The release session's handoff
(out/audit/release-1.1.0-help-handoff-2026-12-04.md, addenda of 5 Dec) asks for the calibration readings again on that
base. DEVELOPMENT EVIDENCE ON SPENT SEEDS AND SPENT (TUNED) TARGETS. This docstring is the rule; it is committed alone,
before any job runs.

WHAT IS READ. Stage C's own readouts for cell B1 (final_calibration.py, registered 26 Nov 2026, imported unchanged from
the LearnerSim tree under test), on world.py's defaults at that tree, which are its release base (release_base.REL;
`WORLD_DEFAULTS_ARE_REL` asserted, and every job's `_took` asserts REL on the imported module):
  TGT  (the C2 rows, N 1500)                  seeds 0-3   (stage C's CSEEDS)
  PAT  (patterns.main, N 1500)                seeds 0-3
  W423 (row 414's world, pooled rNG: SIMON)   seeds 0-20 less 12 (stage C's WCSEEDS)
  KA   (known-answer battery, N 400)          seeds 0-9   (stage C's WSEEDS)
All seeds are spent. Nothing held out is read: final_calibration.NOT_READ (G2_heavy_ts, PS1_spin) is dropped by its own
stat_kind, and every key of this repository's sealed set (studies/simulation/whole-model/search/sealed.json, through
shared/sealed.py) and of LearnerSim's checks/sealed-keys.json is dropped before anything is written or printed.

THE TREE. A LearnerSim checkout given by --learnersim, at a commit whose release_base.REL is the 1.1.0 base. Expected:
e136119 (2131b4a plus #428, which changes world.build only when SIM_MAX is 0; the default is .6, so the base is the
same). The commit and REL are recorded; clone_lab freezes the tree and re-hashes it at every launch.

OUTPUT (out/stage-c-b1-1.1.0.json), stage-c.json's shape so that the scoring scripts read it unchanged:
  {"direct": {"B1": {key: {"mean", "se", "n"}}}, "ka": {"B1": ka_table}, "simon": {"mean", "se"}, "tree": {...}}
mean and se over the seeds read (stage C's _mean_se); no implausibility is stored (the scoring scripts compute their
own). Rounded nowhere; the scoring scripts round once.

SCORING (not this file). out/release-next/rescore_3b3c.py (Tables 3b and 3c, stage C's rule: inside lo <= mean <= hi on
the entry's raw band; misses from the unrounded mean) and studies/simulation/pi-band-recount/pi_band_recount.py (Table
3d, the inference stance's rules), each given --stage-c out/stage-c-b1-1.1.0.json and the registry at the same tree.
Their rules are unchanged; only the readings file is new. The headline is whatever they return; a headline that moves
is a headline correction (readiness.yaml cooling_off) in the commit that changes the paper.

CHECKS (each stops the report):
  R1 the tree's REL equals world.py's defaults (release_base.WORLD_DEFAULTS_ARE_REL) and every job's took records it;
  R2 every TGT and PAT record exists for seeds 0-3, W423 for its 20 seeds, KA for 0-9 (final_calibration.recs, strict);
  R3 the readout reproduces: on the version 1 tree (LearnerSim v1.0.0's final calibration lab is not on this machine),
     this is checked instead by the scoring scripts, whose stage-C rule reproduces Table 3b exactly from the version 1
     readings (rescore-3b3c-2026-12-04.md). The readouts here are final_calibration's own functions, not copies.

AMENDMENT 1 (6 Dec, after the jobs and before any value was read: the report stopped at R1's assertion). clone_lab's
targets readout (TGT) records no `took`; it runs world.py's defaults with emulator_v2.R5 and H added itself (config C2,
stage C's TGT readout unchanged). R1 is therefore checked on the records that carry `took` (PAT and W423), and for TGT by
checking at report time that every setting R5 adds equals world.py's default at this tree, so TGT also reads the release
base (H is a patterns.py harness, not a world setting). The verdicts and the scoring are unchanged.

AMENDMENT 2 (19 Dec 2026, before any job ran at the new commit). The 1.2.0 re-read (out/stage-c-b1-1.2.0.json, first at
LearnerSim ba917a6) is rerun at LearnerSim 3ee7025, the 1.2.0 release branch with D0079: evaluate.run_arm and
patterns.il_interleaving now end the day of the last practice before a delayed check (world.end_of_day; no random
number drawn). The readouts that hold delayed checks (KA's battery; PAT's IL and retention rows) move; TGT and W423 are
rerun too, and are expected unchanged. Seeds, readouts and checks unchanged; a fresh --scratch. The ba917a6 reading is
superseded in place (git history; the release's corrections record).

PLACEMENT (final_calibration's PLACEMENT.md, measured 26 Nov, this machine): TGT 218 s, PAT 391 s, W423 66 s, KA 30 s
per job, peak 1.3 GB. 4 x 218 + 4 x 391 + 20 x 66 + 10 x 30 = about 4,100 core-s, about 20 minutes on 4 workers, peak
about 5 GB of 15. Local: short, and the tree is not on the rented machines' route. Resumable: clone_lab's per-job records
are the checkpoint (each job is under 7 minutes), and a relaunch skips them.

    python3 reread.py run    --learnersim <tree> [--scratch <dir>]    # resumable
    python3 reread.py report --learnersim <tree> [--scratch <dir>]    # writes out/stage-c-b1-1.1.0.json
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out" / "stage-c-b1-1.1.0.json"
LAB = "REL11"
EXPECT_DIGEST = "c6e49e9e1f3fa037"


def _setup(a):
    ls = Path(a.learnersim).resolve()
    os.environ["CAL_SCRATCH"] = str(Path(a.scratch).resolve())
    for p in (ls / "model" / "diag", ls / "model", ls / "model" / "lab"):
        sys.path.insert(0, str(p))
    import final_calibration as FC  # noqa: E402
    import release_base as RB  # noqa: E402
    assert RB.WORLD_DEFAULTS_ARE_REL, "R1: world.py's defaults are not the release base"
    commit = subprocess.run(["git", "-C", str(ls), "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()
    return FC, RB, commit


def _jobs(FC, L):
    FC.spec(L, "B1", {})
    return (FC.jobs_for(L, "TGT", "B1", FC.CSEEDS) + FC.jobs_for(L, "PAT", "B1", FC.CSEEDS)
            + FC.jobs_for(L, "W423", "B1", FC.WCSEEDS) + FC.jobs_for(L, "KA", "B1", FC.WSEEDS))


def run(a):
    FC, _, commit = _setup(a)
    L = FC.lab(LAB)
    done = FC.run(L, _jobs(FC, L), hours=6)
    print(f"reread jobs {'done' if done else 'left for a relaunch'} (tree {commit[:12]})", flush=True)


def _sealed_test(ls: Path):
    """A key is dropped if this repository's sealed set (shared/sealed.is_sealed: keys, families, aliases) or LearnerSim's
    checks/sealed-keys.json (names) holds it."""
    sys.path.insert(0, str(ROOT / "shared"))
    import sealed as SH  # noqa: E402
    f = ls / "checks" / "sealed-keys.json"
    names = set(json.loads(f.read_text()).get("names", [])) if f.exists() else set()
    return lambda k: SH.is_sealed(k) or k in names


def _r1_tgt(ls: Path) -> None:
    """Amendment 1: every setting emulator_v2.R5 adds to TGT equals world.py's default at this tree."""
    code = ("import sys,os; sys.path[:0]=['.', 'emulator']; os.environ.pop('OVERRIDE', None); import world as W, "
            "emulator_v2 as V2; bad=[k for k,v in (x.split('=') for x in V2.R5.split(',')) "
            "if float(getattr(W,k)) != float(v)]; print(','.join(bad))")
    r = subprocess.run([sys.executable, "-c", code], cwd=ls / "model", capture_output=True, text=True, check=True)
    bad = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    assert not bad, f"R1 (Amendment 1): TGT's R5 differs from world defaults at {bad}"


def report(a):
    FC, RB, commit = _setup(a)
    L = FC.lab(LAB)
    _jobs(FC, L)
    a_ = FC.stat_of(L, "B1", FC.CSEEDS)                      # R2: strict loads
    simon = [r["stats"]["w"]["P"] for r in FC.recs(L, "W423", "B1", FC.WCSEEDS)]
    for r in FC.recs(L, "PAT", "B1", FC.CSEEDS) + FC.recs(L, "W423", "B1", FC.WCSEEDS):
        took = r["stats"].get("took") or {}
        assert all(took.get(k) == v for k, v in RB.REL.items()), "R1: a job's took is not REL"
    _r1_tgt(Path(a.learnersim).resolve())                      # Amendment 1
    sealed = _sealed_test(Path(a.learnersim).resolve())
    direct = {}
    for k, v in a_.items():
        if sealed(k) or k in FC.NOT_READ:
            continue
        m, se = FC._mean_se(v)
        direct[k] = {"mean": m, "se": se, "n": len(v)}
    m, se = FC._mean_se(simon)
    direct["SIMON"] = {"mean": m, "se": se, "n": len(simon)}
    CL = FC._CL()
    ka = CL.ka_table(FC.recs(L, "KA", "B1", FC.WSEEDS))
    dropped = sorted(k for k in a_ if sealed(k))
    res = {"direct": {"B1": direct}, "ka": {"B1": ka}, "simon": {"mean": m, "se": se},
           "tree": {"learnersim_commit": commit, "rel": RB.REL, "expected_digest": EXPECT_DIGEST,
                    "seeds": {"TGT": list(FC.CSEEDS), "PAT": list(FC.CSEEDS), "W423": list(FC.WCSEEDS),
                              "KA": list(FC.WSEEDS)}},
           "sealed_dropped": len(dropped), "note": "development evidence on spent seeds and tuned targets"}
    out = Path(a.out).resolve() if a.out else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(direct)} statistics, {len(ka.get('contrasts', {}))} known-answer "
          f"contrasts, {len(dropped)} sealed keys dropped (names not printed); tree {commit[:12]}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "report"))
    ap.add_argument("--learnersim", required=True)
    ap.add_argument("--scratch", default=os.environ.get("REREAD_SCRATCH", "/tmp/reread-1-1-0"))
    ap.add_argument("--out", help="report: the readings file (default out/stage-c-b1-1.1.0.json); the 1.2.0 re-read on "
                    "LearnerSim 3ee7025 (Amendment 2; first ba917a6) writes out/stage-c-b1-1.2.0.json")
    a = ap.parse_args(argv)
    {"run": run, "report": report}[a.cmd](a)


if __name__ == "__main__":
    main()
