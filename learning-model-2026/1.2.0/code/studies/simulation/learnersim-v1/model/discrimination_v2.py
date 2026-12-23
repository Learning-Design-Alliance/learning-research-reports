"""
Discrimination audit, re-run (11 Nov 2026): is each held-out target's `discriminating` value backed by current, adequately
powered evidence? Exploration on spent development seeds; no counted statistic. Written before any run of this script.

Why (the brief, 11 Nov). Every held-out target's `discriminating` field (targets.yaml, target_registry.discriminating)
cites out/discrimination.json: discrimination.py on 2 Nov, consolidate.ABLATIONS on seeds 0-1 against the base on 0-4.
(1) The base has changed since. (2) Two ablation seeds is thin: 15 held-out targets read "no" (moved by 0 of 19).
(3) Coupling: the brief says the set holds confounded C_COUPLING = 0 arms. Checked in the code before writing this:
consolidate.ABLATIONS' `no_coupling` is C_COUPLING = 0.05, not 0, so it keeps anchor encoding (anchor_strength is
invariant to the scale of M for every C > 0; item 1b of a work queue not in this repository lists it as not affected). It is still not
a clean switch: at .05 growth coupling is cut to 1/16, not removed, and anchor encoding (a separate dependence of lesson
encoding on a learner's other components) has never been ablated. This re-run replaces it with the two explicit
switches rival_coupling_cc.py tested (Amendment 1, A1: t1 bit-identity at defaults, t2 limit() = k_tilde, t3 zero
between-learner anchor variance with the mean kept, t4 the exact-zero collapse), reused by import (rival_coupling_cc.
install), the frozen file unedited. (4) The four IAFM targets were never computed: patterns.HARNESS_IAFM = 1 computes
them from the attempt log alone (iafm.stats_from_log; no random draw, so no other statistic moves), and it is on in
every run here, base and ablations alike.

Design (fixed before any run)
-----------------------------
Model. The current base: world.py defaults at HEAD, full size (N_LEARNERS 1500), OVERRIDE
"patterns.HARNESS_1101=1,patterns.HARNESS_1101B=1,patterns.HARNESS_IAFM=1" (STATUS.md's deciding harnesses plus the
IAFM harness). Each ablation adds its own overrides to these.

Ablations (20). The 18 of consolidate.ABLATIONS other than base and no_coupling, with their overrides unchanged:
space_v7f, space_off, no_forgetting, no_misconceptions, no_discrimination, no_span, no_familiarity, no_known,
no_elimination, no_goals, no_attribution, no_belonging, no_peers, no_parents, no_teacher_refute, no_state, no_rapid,
no_task_class. Plus two switches in place of no_coupling (rival_coupling_cc.install at base learner-factor constants):
  no_growth_coupling  GC 0, AE 1: World.limit returns k_tilde exactly; M stays at C_COUPLING .80, so anchors still see it.
  no_anchor_encoding  GC 1, AE 0: per-learner anchor_strength replaced at each lesson by its cross-learner mean on the same
                      state (mean encoding kept; its dependence on a learner's other components removed).
Each switch job asserts its switch on the built world before running (GC 0: limit() == k_tilde exactly; AE 0: zero
between-learner variance in anchor_strength on the first lesson's components, mean equal to the unpatched formula's).

Seeds. Spent development seeds only (a working note not in this repository: 0-31 spent). Base on seeds 0-9 (10 runs); every ablation on seeds 0-4
(5 runs each, paired with the base on the same seed). Not used: 12 (patterns.py's es1_answers fault at N 500; not
expected at full size, avoided anyway), 32-36 (v8f), 62-117 and every seed the work queues (not in this repository)
reserve. Total 110 full-size runs. Compute: nice -n 15, 2 workers, OMP threads 1; resume-safe from the run
files in out/discrimination-v2/runs/ (gitignored); only the aggregates are committed.

Statistic. Per key k and ablation a: z(a, k) = mean over s in 0-4 of [a_s(k) - base_s(k)] / SD_b(k), where SD_b is the
base's between-seed SD over seeds 0-9 (ddof 1). This is the old audit's z, with the SD on 10 seeds instead of 5 and the
paired mean over 5 seeds instead of 2. The sign is kept (CLAUDE.md: direction, not just magnitude).
Moved: |z| >= 3 (the old threshold, kept so the registry's meaning of "moved" does not change).
A key is computable when it is a finite scalar on every base seed 0-9 and every ablation seed, with SD_b > 0.

Decision ("discriminating", as target_registry.discriminating: moved by some but not every ablation):
  yes          moved by n ablations with 0 < n < 20, and the key passes the floor below;
  no           moved by 0 (or by all 20), and the key passes the floor;
  unspecified  not computable, or below the floor (the reason is written).
The floor's verdict does not depend on which value the key reads; it is computed on base runs only.

Power argument (analytic, before the floor is run). With independent seeds a paired difference has SD sqrt(2) SD_b, so
z's sampling SD at n paired seeds is about sqrt(2/n): 1.00 at n = 2 (the old audit), .63 at n = 5. The threshold is an
effect size (3 base SDs), so more seeds sharpen the decision around 3 rather than lower it: the shift detected with 80%
power is about 3 + .84 sqrt(2/n) = 3.84 SD at n = 2 and 3.53 SD at n = 5. A true 4-SD shift is missed with
probability Phi(-1.00) = .16 at n = 2 and Phi(-1.58) = .06 at n = 5; a true 3.5-SD shift .31 against .21. Pairing (shared seed draws) usually makes the paired SD smaller than sqrt(2) SD_b, so these are conservative. What
more seeds buys most is a better SD_b (10 seeds, df 9, instead of 5, df 4): an SD_b estimated low on 4 df inflates every
z for that key, which is how a 2-seed "yes" can be a false positive; one estimated high hides moves.

Detection floor (CLAUDE.md: plant a known effect in data shaped like the real data). On the 10 base runs only: every
split of seeds 0-9 into 5 "base" and 5 "pseudo-ablation" seeds (252 splits; pairs in ascending order), with a planted
shift of delta x SD_b(k) added to the pseudo-ablation values, delta in {-5, -4, -3.5, 0, 3.5, 4, 5}. Detection: z >= 3
for delta > 0, z <= -3 for delta < 0 (the sign must be right); a false positive: |z| >= 3 at delta 0. The pseudo-
ablation is unpaired (different seeds), so its noise is the upper bound of the real paired noise. Per key:
  floor passes if the false-positive rate at delta 0 is <= .05 AND detection at |delta| = 4 is >= .80 in both signs.
The detectable shift reported is the smallest |delta| on the grid with detection >= .80 in both signs, per key and
pooled over the held-out keys. A key failing the floor reads unspecified ("below detection floor"), whatever it reads.

Reported beside the decision, deciding nothing: per held-out key, the ablations that move it (signed z), max |z| over
ablations, and near misses (2 <= |z| < 3); "reliably moved": paired t over the 5 seeds with Holm correction across the
20 ablations at alpha .05 (a move that is consistent but smaller than 3 SD); old value vs new; how no_coupling (.05) on
2 Nov compares with the two switches on the same key.

What is never read or used: no band (targets.bands, patterns.BANDS, targets.yaml band fields) and no held-out value is
read to make any design choice, and the report prints z, counts and floor rates only, never a model value of a held-out
key. Nothing unpublished is opened. The staging writes `discriminating_staged` beside (never over) each held-out
entry's `discriminating` in targets.yaml; adopting it is a registration step.

Amendment 1 (12 Nov 2026, after the ablation switches landed on world.py). The 11 Nov
run above is the record of the arms it ran (out/discrimination-v2/result.json, unchanged). From now the arm set points at
the landed switches, one named mechanism per arm, and a run writes out/discrimination-v2/result-landed.json:
  no_growth_coupling   ABL_GROWTH_COUP 1 (world.py; was rival_coupling_cc.install GC 0, identical: ablation_switch_tests T5)
  no_anchor_encoding   ABL_ANCHOR 1 (was install AE 0, identical: T5); a partial lesson-attachment arm (mechanism_map.yaml)
  no_goals, no_forgetting, no_teacher_refute, no_belonging: the isolated arms of clean_switches.SWITCHES (GOAL_SCALE_GB 0;
    NO_DECAY 1; REFUTE_TEACH 0 + SC_REF 0; the old no_belonging without IDC) in place of consolidate's arms of the same
    name, which over-reached (mechanism_map.yaml keeps them as <name>@consolidate);
  no_item_memory, no_lesson_attachment, no_chunks: the targets branch's clean switches (discrimination_clean.py ran them
    on 12 Nov beside the 20).
So 23 ablations; every switch is a constant override (OVERRIDE), no install. "Moved by all" means all 23. A run file
whose recorded override differs from its arm's current one (an 11 Nov run of a replaced arm) is not reused. The
statistic, threshold, floor, seeds and decision rule are unchanged; the first run of this arm set is a new exploration,
on spent seeds, with its own prior.
  Run-file reuse and the pinned code (12 Nov 2026, before any Amendment 1 run; out/ledger/prior-disc-v2-amend1.json).
  world.py changed after the 11 Nov runs, and reuse keyed only on the override, so an old
  run of an unchanged arm would have been read against a new base. Every run file now records `code` (the sha256 of
  every module under this directory the job imported, discrimination_v2.py itself excepted) and `commit` (git HEAD, and
  whether the tree was dirty); a run is reused only when its override AND every recorded file's current hash match, so
  no 11 Nov run is reused. `report` refuses unless every run shares one code fingerprint, and writes it, the commit(s)
  and world.py's blob into the result. Every arm, not only the coupling switches, asserts its switch took: each
  constant of its OVERRIDE reads its arm value on the imported world module, and the file records the constants whose
  arm value equals the world.py default (a no-op arm; labelled, not fixed). The six arms listed as defective on 12 Nov
  (no_misconceptions, no_task_class, no_attribution, no_belonging, no_peers, no_goals) are labelled in the result, and
  a "yes" whose movers are all defect arms is reported as resting on defect arms only.

Amendment 2 (12 Nov 2026, ablation-defects worker). The six defect arms are replaced by
clean_switches.SWITCHES arms on world.py's new switches (ABL_MIS, ABL_TASK_CLASS, ABL_BELONGING, ABL_PEERS, ABL_GOALS;
no_attribution without Q_RUN; boundaries in mechanism_map.yaml, tests traces/ablation_defect_tests.py). Only the base and
the six fixed arms are re-run (base seeds 0-9, arms 0-4), at one pinned commit with code fingerprints as in Amendment 1,
and `report-fixed` writes out/discrimination-v2/result-fixed.json: the six arms' z against the new base, the other 17
arms' z taken unchanged from result-landed.json (world.py since its commit differs only by the new default-off switches,
byte-identical when off), and each held-out key's decision recomputed over the 23 arms with the same statistic,
threshold, floor (on the new base) and rule. A key becomes unspecified if it is not computable on the new runs or was not
on the landed ones. The base is checked against result-landed's base runs when they are on disk (`report-fixed <dir>`, a
directory of those run files): per seed, how many statistics are bit-identical, and the largest difference in base-SD
units (no value printed). The nine values held provisional are reported confirmed (still yes, and still moved
by its fixed arm or by another arm) or withdrawn, with each fixed arm's z and a t interval (df 4) over the five paired
seeds. `stage-fixed` stages the result as `stage` does.

Amendment 3 (20 Nov 2026, fix-queue row 221, after the G9-off restriction on no_forgetting was lifted; before any Amendment 3 run). The
release's per-mechanism fingerprints cite this file's arms, but world.py has since gained H4's five arms on
clean_switches (no_help_seeking, no_gaming, no_error_run_quit, belonging_frozen, no_identity_effort), the post-flight-2
fix stack (H3, H1, H2 through the port) and the adoptions of ELIM_NO_CORRECT 1 and OCC_PT_SD 4.79 (20 Nov).
So every arm of arms() as it now stands (28 arms; the five join through clean_switches.SWITCHES, the loop already in
arms()) is re-run with the base at world.py's defaults at one pinned commit: base seeds 0-9, arms 0-4, 150 runs. The
statistic, threshold, floor and decision rule are unchanged; no run file is reused unless its code fingerprint matches
(Amendment 1's rule, so none is). The run goes from a frozen copy of this directory at the pinned commit, so a merge to
main during the run cannot change the code it reads; `commit` is then recorded as empty and the code fingerprint
(every module's sha256) is the pin. `report` writes out/discrimination-v2/result-v3.json; result.json (11 Nov),
result-landed.json (12 Nov) and result-fixed.json stay as records, and report-fixed still reads result-landed.json.
`stage` stages from result-v3.json. Placement: out/discrimination-v2/placement-v3.md (committed with this amendment).
The certainty board's fingerprint rows (certainty/board.yaml, CERTAINTY.md) are then re-pointed at result-v3.json; an
arm whose fingerprint changes is reported, not re-chosen.
Amendment 4 (26 Nov 2026, the final calibration pass; committed before any Amendment 4 run). The release fingerprints on
the final base: every arm of arms() re-run with the base at world.py's defaults at the commit that records the final
calibration's adoption (the release base after D0029-D0032), base seeds 0-9, arms 0-4, 150 runs, from a frozen copy of
this directory at that commit (Amendment 3's way; `commit` may read empty and the code fingerprint is the pin). The
statistic, threshold, floor and decision rule are unchanged. The held-out set is targets.yaml's at that commit, which
since D0031 includes G2_heavy_ts and PS1_spin, so their detection floors are this run's floor (PS1_spin's "own floor").
`report` writes out/discrimination-v2/result-v4.json (result-v3.json stays the record of Amendment 3); `stage` reads v4.
THE HELD-OUT READ (registered here; read once, on the final base, never tuned to): `heldout` reads each held-out key's
mean over the 10 base runs (seed SE beside) against targets.current()'s band for it (P8_pre_post through its scored form
P8_pre_post_dis, D0030); verdict per key "IN" (the mean inside the band, closed) or "OUT (<z> SE outside)"; the two keys
added by D0031 carry their registered verdicts "G2_heavy_ts: <PASS | FAIL> (<mean> [SE <se>] against [[sealed], [sealed]];
FLOOR <PASS | FAIL>)" and the same for PS1_spin against [.005, .12], a key whose floor fails reading "BELOW DETECTION
FLOOR" beside its value; reported with the count IN of every held-out key read. Writes
out/discrimination-v2/heldout-v4.json and .md. Placement: out/discrimination-v2/placement-v4.md.
Amendment 4's base, stated (26 Nov 2026, before any Amendment 4 run): the final calibration's stage C read KEEP B1 (no
D0032), so the final base is the release base after D0029-D0031 (ee7be3200aeb46cd), and the pinned commit is the one
that records stage C's result.
Amendment 5 (10 Dec 2026, LearnerSim #472/#474 and the fingerprint batch; committed before any Amendment 5 run). The
registry's `discriminating` fields still cite the 2 Nov 19-arm audit (out/discrimination.json); since Amendment 4
clean_switches gained `no_board` (VIS_COST 0, VIS_PAP 0: the peer-help board's cost and payoff; #476) and world.py named
three literals with byte-identical outputs (#477). So every arm of arms() as it now stands (29 ablations, `no_board`
joining through clean_switches.SWITCHES as Amendment 3's five did) is re-run with the base at world.py's defaults at the
commit that merges this amendment: base seeds 0-9, arms 0-4, 155 runs, from a frozen copy of this directory at that
commit (Amendment 3's way; `commit` may read empty and the code fingerprint is the pin). Statistic, threshold, floor and
decision rule unchanged; no floor rerun is declared, so none is allowed. No run file is reused (the code fingerprint
differs from Amendment 4's). `report` writes out/discrimination-v2/result-v5.json (result-v4.json stays Amendment 4's
record; `heldout` still reads v4 and is not re-run). Formal screen: not applicable (no new statistic, threshold or
state update; the new arm's switch is tested in checks/test_no_board_arm.py).
  Held-out values (D0068/D0069), at write time. `job` writes each run's sealed statistics (checks/sealed-keys.json)
  to sealed-runs/<arm>-seed<s>.json and the rest to runs/; both are gitignored, the sealed half stays on the machine
  that ran it, and only runs/ may be copied elsewhere. `report` reads both and writes every number of a held-out row
  (z, near misses, the Holm set's z, the coupling z, the floor's rates and detectable shift) and every held-out entry
  of the z map as null: for held-out keys the result carries only arm names, counts, booleans and verdicts, and
  nothing else is printed. `propose` rewrites each held-out entry's `discriminating` {value, basis} in the target
  registry from result-v5.json (arm names and counts only); adopting it is the band-reviewed pull request that
  commits it. Placement: out/discrimination-v2/placement-v5.md.
  The split by machine (10 Dec 2026, before any rented run; the local run had finished 3 base runs). Measured locally,
  155 runs take about 9.1 h, so the arms are split over several machines (placement-v5.md, second table). The held-out
  values of a run may not leave the machine that ran it, so each machine runs all 10 base seeds and its own arms, and
  `report` there writes a part (DV2_ARMS names the arms, DV2_RESULT the part file): the same statistic, floor and z,
  with every number of a held-out key null as above. A key's z for an arm depends only on the base runs and that arm's
  runs, so whether an arm moves a key is the same on whichever machine computed it. `merge <part>...` then writes
  result-v5.json: each arm from exactly one part (all 29 covered, one code fingerprint); a held-out key is computable
  only if every part computed it; its floor passes only if it passed in every part; moved_by is the union of the
  parts' movers, and the decision rule is applied to that union over all 29 arms. Reported beside it, deciding
  nothing: the Holm set is each part's own (the correction runs over that part's arms, not all 29); the floor's
  rates and detectable shift stay null. Each part also carries its base runs' public statistics (neither held-out
  nor sealed: a sealed key that is not held out is withheld from the z map and base_public too, 10 Dec), and `merge` reports
  the largest relative difference between parts' base runs per seed (rounding between CPUs; nothing sealed compared).
    python3 discrimination_v2.py propose   # Amendment 5: `discriminating` {value, basis} from result-v5.json
    python3 discrimination_v2.py heldout   # Amendment 4: the held-out read on the base runs
    python3 discrimination_v2.py run       # every job not yet on disk (2 workers, nice 15); resume-safe
    python3 discrimination_v2.py job <arm> <seed>
    python3 discrimination_v2.py report    # floor + z + decisions -> out/discrimination-v2/result.json
    python3 discrimination_v2.py stage     # write `discriminating_staged` beside each held-out entry in targets.yaml
    python3 discrimination_v2.py jobs-fixed / run-fixed / report-fixed / stage-fixed   # Amendment 2
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import contextlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from itertools import combinations  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "discrimination-v2"
RUNS = OUT / "runs"
sys.path.insert(0, str(HERE))

BASE_OV = "patterns.HARNESS_1101=1,patterns.HARNESS_1101B=1,patterns.HARNESS_IAFM=1"
BASE_SEEDS = list(range(10))
ABL_SEEDS = list(range(5))
SPENT_DEV = set(range(0, 32)) - {12}
Z = 3.0
DELTAS = (-5.0, -4.0, -3.5, 0.0, 3.5, 4.0, 5.0)
SWITCHES = {"no_growth_coupling": {"ABL_GROWTH_COUP": 1}, "no_anchor_encoding": {"ABL_ANCHOR": 1}}  # Amendment 1
RESULT_LANDED = OUT / "result-landed.json"  # Amendment 1; result.json stays the 11 Nov record (discrimination_clean reads it)
RESULT = Path(os.environ["DV2_RESULT"]) if os.environ.get("DV2_RESULT") else OUT / "result-v5.json"  # Amendment 5
# (DV2_RESULT: one machine's part); result-v4.json is Amendment 4's record (heldout reads it)
RESULT_V4 = OUT / "result-v4.json"
SEALED_RUNS = OUT / "sealed-runs"  # Amendment 5: each run's sealed statistics; never committed or copied
DEFECT_ARMS = ("no_misconceptions", "no_task_class", "no_attribution", "no_belonging", "no_peers", "no_goals")  # listed as defective on 12 Nov
FIXED_ARMS = DEFECT_ARMS  # Amendment 2: the same six, now on clean_switches.SWITCHES
RESULT_FIXED = OUT / "result-fixed.json"
PROVISIONAL = {"AT3_beta": "no_attribution", "AT3_quit": "no_attribution", "AT4_r": "no_attribution",
               "Z3_increase": "no_attribution", "D1_trap": "no_misconceptions", "M4_density": "no_peers",
               "B1_test": "no_belonging", "G4_map": "no_goals", "G4_wa": "no_goals"}  # held provisional on 12 Nov


def _sha(path) -> str:
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _code_now() -> dict:
    """Every module under HERE the job has imported (discrimination_v2.py excepted) -> sha256."""
    out = {}
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        f = Path(f).resolve()
        if f.suffix == ".py" and HERE in f.parents and f.name != "discrimination_v2.py":
            out[str(f.relative_to(HERE))] = _sha(f)
    return dict(sorted(out.items()))


def _commit() -> dict:
    g = lambda *a: subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True).stdout.strip()
    return {"head": g("rev-parse", "HEAD"), "dirty_py": bool(g("status", "--porcelain", "--", "*.py")),
            "world_blob": g("hash-object", "world.py")}


def _override_check(W, ov: str) -> list:
    """Assert each world constant of the arm's OVERRIDE took; return those equal to world.py's default (no-op)."""
    import importlib.util
    pairs = [p.split("=") for p in filter(None, ov.split(","))]
    if not pairs:
        return []
    saved = os.environ.get("OVERRIDE")
    os.environ["OVERRIDE"] = BASE_OV
    try:
        spec = importlib.util.spec_from_file_location("_world_default", HERE / "world.py")
        D = importlib.util.module_from_spec(spec)
        sys.modules["_world_default"] = D  # dataclasses look their module up
        spec.loader.exec_module(D)
    finally:
        os.environ["OVERRIDE"] = saved
        sys.modules.pop("_world_default", None)
    noop = []
    for k, v in pairs:
        cur, dflt = getattr(W, k), getattr(D, k)
        want = type(dflt)(v) if not isinstance(dflt, bool) else v in ("1", "True", "true")
        assert cur == want, f"{k}: arm value {want} did not take (reads {cur})"
        if dflt == want:
            noop.append(k)
    return noop


def arms() -> dict:
    """arm -> (description, OVERRIDE extra, switch cfg or None)."""
    import clean_switches as CS
    import consolidate as C
    out = {"base": ("nothing", "", None)}
    for tag, (what, ov) in C.ABLATIONS.items():
        if tag in ("base", "no_coupling"):
            continue
        if tag in CS.SWITCHES:  # replaced by its isolated arm (Amendment 1)
            sw = CS.SWITCHES[tag]
            out[tag] = (sw["what"], _ov(sw["set"]), None)
            continue
        out[tag] = (what, ov, None)
    out["no_growth_coupling"] = ("growth coupling (ABL_GROWTH_COUP 1: limit = k_tilde)", _ov(SWITCHES["no_growth_coupling"]),
                                 SWITCHES["no_growth_coupling"])
    out["no_anchor_encoding"] = ("anchor encoding's per-learner dependence (ABL_ANCHOR 1: cohort-mean anchors)",
                                 _ov(SWITCHES["no_anchor_encoding"]), SWITCHES["no_anchor_encoding"])
    for tag, sw in CS.SWITCHES.items():
        if tag not in out:
            out[tag] = (sw["what"], _ov(sw["set"]), None)
    keep = [a for a in os.environ.get("DV2_ARMS", "").split(",") if a]  # Amendment 5: one machine's part
    if keep:
        assert set(keep) <= set(out), sorted(set(keep) - set(out))
        out = {a: v for a, v in out.items() if a == "base" or a in keep}
    return out


def _ov(sets: dict) -> str:
    return ",".join(f"{k}={v}" for k, v in sets.items())


def _current(arm, seed) -> bool:
    """A run file on disk that was run with the arm's current override (Amendment 1: 11 Nov runs of a replaced arm are
    not reused)."""
    p = run_path(arm, seed)
    if not p.exists() or not sealed_path(arm, seed).exists():
        return False
    d = json.loads(p.read_text())
    if d.get("override") != ",".join(filter(None, [BASE_OV, arms()[arm][1]])) or not d.get("code"):
        return False
    return all((HERE / f).exists() and _sha(HERE / f) == h for f, h in d["code"].items())


def run_path(arm, seed):
    return RUNS / f"{arm}-seed{seed}.json"


def sealed_path(arm, seed):
    return SEALED_RUNS / f"{arm}-seed{seed}.json"


def _SK():
    sys.path.insert(0, str(HERE.parent / "checks"))
    import sealed_keys
    return sealed_keys


def jobs():
    for arm in arms():
        for s in (BASE_SEEDS if arm == "base" else ABL_SEEDS):
            yield arm, s


def job(arm, seed):
    seed = int(seed)
    assert seed in SPENT_DEV, seed
    what, ov, sw = arms()[arm]
    os.environ["OVERRIDE"] = ",".join(filter(None, [BASE_OV, ov]))
    os.environ["TAG"] = f"dv2-{arm}"
    t0 = time.time()
    import world as W
    noop = _override_check(W, ov)  # Amendment 1: every arm's constants asserted on the imported world module
    if sw is not None:  # Amendment 1: the switch is in the OVERRIDE; assert it on the built world
        _switch_check(W, sw, seed)
    import patterns as P
    sys.argv = ["patterns.py", "--seed", str(seed)]
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
        P.main()
    f = HERE / "out" / f"patterns-{P.VERSION}-seed{seed}.json"
    d = json.loads(f.read_text())
    f.unlink()
    sealed = {k: v for k, v in d["stats"].items() if _SK().is_sealed(k)}  # Amendment 5: split at write time
    public = {k: v for k, v in d["stats"].items() if k not in sealed}
    for dst, body in ((sealed_path(arm, seed), {"arm": arm, "seed": seed, "stats": sealed}),
                      (run_path(arm, seed), {"arm": arm, "seed": seed, "override": os.environ["OVERRIDE"], "switch": sw,
                                             "noop_constants": noop, "code": _code_now(), "commit": _commit(),
                                             "seconds": round(time.time() - t0, 1), "stats": public})):
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_suffix(".tmp")
        tmp.write_text(json.dumps(body, default=float))
        tmp.replace(dst)  # the sealed half first, so a run file on disk always has its sealed half


def _switch_check(W, sw, seed):
    """sw: a rival_coupling_cc cfg ({GC, AE}: the evaluator's worlds still pass one) or world.py switch constants
    ({ABL_GROWTH_COUP, ABL_ANCHOR}, Amendment 1); the same assertions either way."""
    w = W.build(seed)
    if sw.get("GC", 1) == 0 or sw.get("ABL_GROWTH_COUP", 0) == 1:
        assert np.array_equal(w.limit(), w.k_tilde), "GC 0: limit() != k_tilde"
    if sw.get("AE", 1) == 0 or sw.get("ABL_ANCHOR", 0) == 1:
        ks = np.array([W.comp(W.MATHS, 0)])
        L = w.limit()
        A = W.anchor_strength(w, ks, L, organiser=True)  # organiser: act = 1, so the unpatched values vary by learner
        ref = (w.theta @ w.M[ks].T) / np.maximum(L @ w.M[ks].T, 1e-9)
        assert float(ref.std(0).max()) > 0, "AE check has no between-learner variance to remove"
        assert float(np.ptp(A, axis=0).max()) <= 1e-12, "AE 0: anchor varies between learners"
        assert np.allclose(A.mean(0), ref.mean(0), rtol=0, atol=1e-12), "AE 0: mean anchor changed"


def run(workers=2):
    pri = lambda j: (j[0] != "base", j[0] not in SWITCHES, j[1])  # base, then the two switches, then the rest by seed
    todo = sorted([(a, s) for a, s in jobs() if not _current(a, s)], key=pri)
    print(f"{len(todo)} jobs to run", flush=True)
    live = []
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    while todo or live:
        while todo and len(live) < workers:
            a, s = todo.pop(0)
            log = open(OUT / "logs" / f"{a}-seed{s}.log", "w")
            p = subprocess.Popen(["nice", "-n", "15", sys.executable, __file__, "job", a, str(s)], cwd=HERE,
                                 stdout=log, stderr=subprocess.STDOUT)
            live.append((p, a, s))
            print(f"start {a} {s}", flush=True)
        time.sleep(5)
        for p, a, s in list(live):
            if p.poll() is not None:
                live.remove((p, a, s))
                print(f"done {a} {s} rc={p.returncode}", flush=True)


# ---------------------------------------------------------------------------------------------------------- report
def _scalar(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _load(arm, seeds):
    """Each run's statistics, its sealed half merged back in (Amendment 5; earlier runs have none)."""
    out = {}
    for s in seeds:
        d = json.loads(run_path(arm, s).read_text())["stats"]
        if sealed_path(arm, s).exists():
            d = {**d, **json.loads(sealed_path(arm, s).read_text())["stats"]}
        out[s] = d
    return out


def _seal_row(r: dict) -> dict:
    """Amendment 5: a held-out row with every number written null (arm names, counts, booleans, verdicts kept)."""
    out = dict(r)
    for f in ("moved_by", "near_misses", "reliably_moved_holm", "coupling"):
        if isinstance(r.get(f), dict):
            out[f] = {a: None for a in r[f]}
    if "max_abs_z" in r:
        out["max_abs_z"] = None
    if "floor" in r:
        out["floor"] = {"pass": r["floor"]["pass"], "detectable_shift_sd": None,
                        "rates": {d: None for d in r["floor"]["rates"]}}
    return out


def floor(base, keys, sd):
    """Planted-shift detection on base runs only (docstring). Returns key -> {delta: rate}."""
    X = np.array([[base[s][k] for k in keys] for s in BASE_SEEDS])  # (10, K)
    splits = list(combinations(range(10), 5))
    rates = {}
    for di in DELTAS:
        hits = np.zeros(len(keys))
        for b in splits:
            p = [i for i in range(10) if i not in b]
            z = ((X[p] + di * sd) - X[list(b)]).mean(0) / sd
            hits += (z >= Z) if di > 0 else (z <= -Z) if di < 0 else (np.abs(z) >= Z)
        rates[di] = hits / len(splits)
    return {k: {f"{d:+g}": float(rates[d][i]) for d in DELTAS} for i, k in enumerate(keys)}


def holm(ps, alpha=0.05):
    order = np.argsort(ps)
    rej = np.zeros(len(ps), bool)
    for r, i in enumerate(order):
        if ps[i] <= alpha / (len(ps) - r):
            rej[i] = True
        else:
            break
    return rej


def report():
    import yaml
    from scipy import stats as st
    A = arms()
    abl = [a for a in A if a != "base"]
    missing = [(a, s) for a, s in jobs() if not _current(a, s)]
    assert not missing, f"{len(missing)} runs missing, e.g. {missing[:3]}"
    base = _load("base", BASE_SEEDS)
    ab = {a: _load(a, ABL_SEEDS) for a in abl}
    raw = [json.loads(run_path(a, s).read_text()) for a, s in jobs()]  # Amendment 1: one pinned code fingerprint
    fps = {json.dumps(r["code"], sort_keys=True) for r in raw}
    assert len(fps) == 1, f"runs come from {len(fps)} code versions"
    pinned = {"code": json.loads(fps.pop()), "commits": sorted({r["commit"]["head"] for r in raw}),
              "dirty_py_any": any(r["commit"]["dirty_py"] for r in raw),
              "world_blob": sorted({r["commit"]["world_blob"] for r in raw}),
              "noop_constants": {a: sorted({c for r in raw if r["arm"] == a for c in r["noop_constants"]}) for a in A}}
    reg = __import__("targets_files").load(HERE)
    ents = {e["key"]: e for e in reg["entries"]}
    held = [k for k, e in ents.items() if e.get("role") == "held-out"]
    allk = sorted(set().union(*[set(base[s]) for s in BASE_SEEDS]))
    comp = [k for k in allk if all(_scalar(base[s].get(k)) for s in BASE_SEEDS)
            and all(_scalar(ab[a][s].get(k)) for a in abl for s in ABL_SEEDS)]
    sd = {k: float(np.std([base[s][k] for s in BASE_SEEDS], ddof=1)) for k in comp}
    comp = [k for k in comp if sd[k] > 0]
    z, t_p = {}, {}
    for a in abl:
        for k in comp:
            d = np.array([ab[a][s][k] - base[s][k] for s in ABL_SEEDS])
            z[(a, k)] = float(d.mean() / sd[k])
            sdd = d.std(ddof=1)
            t_p[(a, k)] = 0.0 if sdd == 0 and d.mean() != 0 else (1.0 if sdd == 0 else
                                                                    float(2 * st.t.sf(abs(d.mean() / (sdd / math.sqrt(len(d)))), len(d) - 1)))
    fl = floor(base, comp, np.array([sd[k] for k in comp]))

    def fl_pass(k):
        r = fl[k]
        return r["+0"] <= 0.05 and r["+4"] >= 0.80 and r["-4"] >= 0.80

    def detectable(k):
        for m in (3.5, 4.0, 5.0):
            if fl[k][f"+{m:g}"] >= 0.80 and fl[k][f"-{m:g}"] >= 0.80:
                return m
        return None

    _old = HERE / "out" / "discrimination.json"  # the 2 Nov audit: not in this repository, so optional (Amendment 5)
    old = json.loads(_old.read_text()) if _old.exists() else {"moved": {}, "z": {}}
    old_abl = list(old["moved"])
    rows = {}
    for k in held:
        e = ents[k]
        oldv = (e.get("discriminating") or {}).get("value")
        if k not in comp:
            why = ("never computed by the harness" if not any(k in base[s] for s in BASE_SEEDS)
                   else "not a finite scalar on every run, or no between-seed variance in the base")
            rows[k] = {"old": oldv, "new": "unspecified", "basis": f"not computable: {why}"}
            continue
        mv = {a: z[(a, k)] for a in abl if abs(z[(a, k)]) >= Z}
        near = {a: z[(a, k)] for a in abl if 2 <= abs(z[(a, k)]) < Z}
        rel = holm(np.array([t_p[(a, k)] for a in abl]))
        reliably = {a: z[(a, k)] for a, r in zip(abl, rel) if r}
        n = len(mv)
        if not fl_pass(k):
            new, why = "unspecified", "below detection floor"
        else:
            new, why = ("yes" if 0 < n < len(abl) else "no"), ""
        o_mv = [a for a in old_abl if k in old["moved"][a]]
        rows[k] = {"old": oldv, "new": new,
                   "basis": (f"moved (|z| >= 3) by {n} of {len(abl)} ablations, discrimination_v2.py Amendment 5 (all arms on the current base; "
                             f"ablations on seeds 0-4, base SD on seeds 0-9)" + (f"; {why}" if why else "")),
                   "moved_by": {a: round(v, 2) for a, v in sorted(mv.items(), key=lambda x: -abs(x[1]))},
                   "near_misses": {a: round(v, 2) for a, v in sorted(near.items(), key=lambda x: -abs(x[1]))},
                   "reliably_moved_holm": {a: round(v, 2) for a, v in sorted(reliably.items(), key=lambda x: -abs(x[1]))},
                   "max_abs_z": round(max(abs(z[(a, k)]) for a in abl), 2),
                   "coupling": {a: round(z[(a, k)], 2) for a in ("no_growth_coupling", "no_anchor_encoding")
                                if (a, k) in z} | {

                                "old_no_coupling_.05": (round(old["z"][f"no_coupling|{k}"], 2)
                                                        if f"no_coupling|{k}" in old["z"] else None)},
                   "old_moved_by": o_mv,
                   "rests_on_defect_arms_only": bool(mv) and set(mv) <= set(DEFECT_ARMS),
                   "defect_movers": sorted(set(mv) & set(DEFECT_ARMS)),
                   "floor": {"pass": fl_pass(k), "detectable_shift_sd": detectable(k), "rates": fl[k]}}
    OUT.mkdir(parents=True, exist_ok=True)
    hide = set(held) | {k for k in comp if _SK().is_sealed(k)}  # no number of a held-out or sealed key is written
    det = [r["floor"]["detectable_shift_sd"] for r in rows.values() if "floor" in r]
    fp0 = [r["floor"]["rates"]["+0"] for r in rows.values() if "floor" in r]
    res = {"design": "discrimination_v2.py docstring", "base_override": BASE_OV, "base_seeds": BASE_SEEDS,
           "ablation_seeds": ABL_SEEDS, "threshold_z": Z, "ablations": {a: A[a][0] for a in abl},
           "floor_summary": {"held_out_keys_with_floor": len(det), "pass": sum(r["floor"]["pass"] for r in rows.values() if "floor" in r),
                             "detectable_shift_sd_counts": {str(m): det.count(m) for m in sorted(set(det), key=lambda x: (x is None, x or 0))},
                             "false_positive_rate_at_0_max": max(fp0) if fp0 else None,
                             "false_positive_rate_at_0_mean": float(np.mean(fp0)) if fp0 else None},
           "held_out": {k: _seal_row(r) for k, r in rows.items()},  # Amendment 5: no number of a held-out key
           "z": {f"{a}|{k}": (None if k in hide else round(v, 4)) for (a, k), v in z.items()},
           "moved": {a: sorted(k for k in comp if abs(z[(a, k)]) >= Z) for a in abl}}
    res["design"] = f"discrimination_v2.py docstring, Amendment 5 (all {len(abl)} arms on current code)"
    res["pinned"] = pinned
    res["defect_arms_listed"] = list(DEFECT_ARMS)
    res["base_public"] = {str(s): {k: base[s][k] for k in comp if k not in hide} for s in BASE_SEEDS}  # merge's check
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: (r["old"], r["new"], list(r.get("moved_by", {}))) for k, r in rows.items()}, indent=0))
    print(json.dumps(res["floor_summary"]))


def jobs_fixed():
    for arm in ("base",) + FIXED_ARMS:
        for s in (BASE_SEEDS if arm == "base" else ABL_SEEDS):
            yield arm, s


def run_fixed(workers=1):
    todo = [(a, s) for a, s in jobs_fixed() if not _current(a, s)]
    print(f"{len(todo)} jobs to run", flush=True)
    for a, s in todo:
        subprocess.run(["nice", "-n", "15", sys.executable, __file__, "job", a, str(s)], cwd=HERE, check=False)


def report_fixed(landed_runs=None):
    """Amendment 2 (docstring)."""
    import yaml
    from scipy import stats as st
    A = arms()
    abl = [a for a in A if a != "base"]
    missing = [(a, s) for a, s in jobs_fixed() if not _current(a, s)]
    assert not missing, f"{len(missing)} runs missing, e.g. {missing[:3]}"
    raw = [json.loads(run_path(a, s).read_text()) for a, s in jobs_fixed()]
    fps = {json.dumps(r["code"], sort_keys=True) for r in raw}
    assert len(fps) == 1, f"runs come from {len(fps)} code versions"
    for r in raw:  # every fixed arm ran its fixed override
        assert r["override"] == ",".join(filter(None, [BASE_OV, A[r["arm"]][1]])), r["arm"]
    land = json.loads(RESULT_LANDED.read_text())
    pinned = {"code": json.loads(fps.pop()), "commits": sorted({r["commit"]["head"] for r in raw}),
              "dirty_py_any": any(r["commit"]["dirty_py"] for r in raw),
              "world_blob": sorted({r["commit"]["world_blob"] for r in raw}),
              "noop_constants": {a: sorted({c for r in raw if r["arm"] == a for c in r["noop_constants"]}) for a in FIXED_ARMS},
              "other_arms_from": {"file": str(RESULT_LANDED.relative_to(HERE)), "commits": land["pinned"]["commits"],
                                  "world_blob": land["pinned"]["world_blob"]}}
    base = _load("base", BASE_SEEDS)
    ab = {a: _load(a, ABL_SEEDS) for a in FIXED_ARMS}
    land_comp = {k.split("|", 1)[1] for k in land["z"]}
    comp = [k for k in sorted(land_comp) if all(_scalar(base[s].get(k)) for s in BASE_SEEDS)
            and all(_scalar(ab[a][s].get(k)) for a in FIXED_ARMS for s in ABL_SEEDS)]
    sd = {k: float(np.std([base[s][k] for s in BASE_SEEDS], ddof=1)) for k in comp}
    comp = [k for k in comp if sd[k] > 0]
    z, ci, t_p = {}, {}, {}
    tq = float(st.t.ppf(0.975, len(ABL_SEEDS) - 1))
    for a in FIXED_ARMS:
        for k in comp:
            d = np.array([ab[a][s][k] - base[s][k] for s in ABL_SEEDS])
            z[(a, k)] = float(d.mean() / sd[k])
            se = float(d.std(ddof=1) / math.sqrt(len(d)) / sd[k])
            ci[(a, k)] = (z[(a, k)] - tq * se, z[(a, k)] + tq * se)
            sdd = d.std(ddof=1)
            t_p[(a, k)] = 0.0 if sdd == 0 and d.mean() != 0 else (1.0 if sdd == 0 else
                                                                    float(2 * st.t.sf(abs(d.mean() / (sdd / math.sqrt(len(d)))), len(d) - 1)))
    for a in abl:
        if a in FIXED_ARMS:
            continue
        for k in comp:
            z[(a, k)] = float(land["z"][f"{a}|{k}"])
    # the base against the landed base (counts and SD units only)
    repro = None
    lr = landed_runs
    if lr and all((Path(lr) / f"base-seed{s}.json").exists() for s in BASE_SEEDS):
        repro = {"identical_keys": 0, "differing_keys": 0, "max_abs_diff_base_sd": 0.0, "seeds": len(BASE_SEEDS)}
        big = {}
        for s in BASE_SEEDS:
            o = json.loads((Path(lr) / f"base-seed{s}.json").read_text())["stats"]
            for k in comp:
                if o.get(k) == base[s][k]:
                    repro["identical_keys"] += 1
                elif _scalar(o.get(k)):
                    repro["differing_keys"] += 1
                    dk = abs(o[k] - base[s][k]) / sd[k]
                    repro["max_abs_diff_base_sd"] = max(repro["max_abs_diff_base_sd"], dk)
                    if dk > 0.01:
                        big[k] = round(max(big.get(k, 0.0), dk), 4)
        repro["max_abs_diff_base_sd"] = round(repro["max_abs_diff_base_sd"], 6)
        repro["keys_differing_by_more_than_0.01_sd"] = big
        repro["note"] = ("world.py is byte-identical with the switches off (traces/ablation_defect_tests.py D1), so a "
                         "difference is the host's floating point (the landed base ran on other hosts), amplified by "
                         "fits and rank splits")
    fl = floor(base, comp, np.array([sd[k] for k in comp]))

    def fl_pass(k):
        r = fl[k]
        return r["+0"] <= 0.05 and r["+4"] >= 0.80 and r["-4"] >= 0.80

    def detectable(k):
        for m in (3.5, 4.0, 5.0):
            if fl[k][f"+{m:g}"] >= 0.80 and fl[k][f"-{m:g}"] >= 0.80:
                return m
        return None

    reg = __import__("targets_files").load(HERE)
    held = [e["key"] for e in reg["entries"] if e.get("role") == "held-out"]
    rows = {}
    for k in held:
        prev = (land["held_out"].get(k) or {})
        if k not in comp:
            why = ("not computable on the landed runs" if k not in land_comp else
                   "not a finite scalar on every new run (base or a fixed arm), or no between-seed variance in the base")
            rows[k] = {"landed": prev.get("new"), "new": "unspecified", "basis": f"not computable: {why}"}
            continue
        mv = {a: z[(a, k)] for a in abl if abs(z[(a, k)]) >= Z}
        near = {a: z[(a, k)] for a in abl if 2 <= abs(z[(a, k)]) < Z}
        rel = holm(np.array([t_p[(a, k)] for a in FIXED_ARMS]))
        n = len(mv)
        if not fl_pass(k):
            new, why = "unspecified", "below detection floor"
        else:
            new, why = ("yes" if 0 < n < len(abl) else "no"), ""
        rows[k] = {"landed": prev.get("new"), "new": new,
                   "basis": (f"moved (|z| >= 3) by {n} of {len(abl)} ablations, discrimination_v2.py Amendment 2 (the six "
                             f"defective arms fixed and re-run; the other 17 from Amendment 1; ablations on seeds 0-4, "
                             f"base SD on seeds 0-9)" + (f"; {why}" if why else "")),
                   "moved_by": {a: round(v, 2) for a, v in sorted(mv.items(), key=lambda x: -abs(x[1]))},
                   "near_misses": {a: round(v, 2) for a, v in sorted(near.items(), key=lambda x: -abs(x[1]))},
                   "fixed_arms": {a: {"z": round(z[(a, k)], 2), "t95": [round(x, 2) for x in ci[(a, k)]],
                                      "landed_z": (round(land["z"][f"{a}|{k}"], 2) if f"{a}|{k}" in land["z"] else None),
                                      "reliably_moved_holm_6": bool(r)} for a, r in zip(FIXED_ARMS, rel)},
                   "max_abs_z": round(max(abs(z[(a, k)]) for a in abl), 2),
                   "floor": {"pass": fl_pass(k), "detectable_shift_sd": detectable(k), "rates": fl[k]}}
    prov = {}
    for k, arm in PROVISIONAL.items():
        r = rows[k]
        fa = (r.get("fixed_arms") or {}).get(arm)
        conf = r["new"] == "yes"
        prov[k] = {"arm": arm, "landed": r["landed"], "new": r["new"],
                   "verdict": "confirmed" if conf else "withdrawn",
                   "fixed_arm_z": fa["z"] if fa else None, "t95": fa["t95"] if fa else None,
                   "landed_z": fa["landed_z"] if fa else None,
                   "moved_by": r.get("moved_by", {}), "rests_on_fixed_arm_only": bool(r.get("moved_by")) and
                   set(r["moved_by"]) <= {arm}}
    det = [r["floor"]["detectable_shift_sd"] for r in rows.values() if "floor" in r]
    fp0 = [r["floor"]["rates"]["+0"] for r in rows.values() if "floor" in r]
    res = {"design": "discrimination_v2.py docstring, Amendment 2 (six arms fixed)", "base_override": BASE_OV,
           "base_seeds": BASE_SEEDS, "ablation_seeds": ABL_SEEDS, "threshold_z": Z,
           "ablations": {a: A[a][0] for a in abl}, "fixed_arms": list(FIXED_ARMS),
           "floor_summary": {"held_out_keys_with_floor": len(det), "pass": sum(r["floor"]["pass"] for r in rows.values() if "floor" in r),
                             "detectable_shift_sd_counts": {str(m): det.count(m) for m in sorted(set(det), key=lambda x: (x is None, x or 0))},
                             "false_positive_rate_at_0_max": max(fp0) if fp0 else None,
                             "false_positive_rate_at_0_mean": float(np.mean(fp0)) if fp0 else None},
           "base_vs_landed_base": repro,
           "provisional_on_defect_arm": prov,
           "changed_vs_landed": {k: [r["landed"], r["new"]] for k, r in rows.items() if r["landed"] != r["new"]},
           "held_out": rows,
           "z": {f"{a}|{k}": round(v, 4) for (a, k), v in z.items()},
           "moved": {a: sorted(k for k in comp if abs(z[(a, k)]) >= Z) for a in abl},
           "pinned": pinned}
    # The held-out statistics' z are written here and must leave for the private file before a commit (D0069):
    # tools/seal_bands.py --extract --private PATH updates its z site and writes them null; --check fails until then.
    RESULT_FIXED.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: [v["verdict"], v["fixed_arm_z"], v["t95"]] for k, v in prov.items()}))
    print(json.dumps(res["changed_vs_landed"]))
    print(json.dumps(res["floor_summary"]), json.dumps(repro))


def _q(x: str) -> str:
    return "'" + str(x).replace("'", "''") + "'"


def stage(fixed=False):
    """Write `discriminating_staged` after each held-out entry's `discriminating` block in targets.yaml (text insert;
    an existing staged block is replaced; `discriminating` itself is never touched). fixed: from result-fixed.json
    (Amendment 2)."""
    res = json.loads((RESULT_FIXED if fixed else RESULT).read_text())
    src = ("out/discrimination-v2/result-fixed.json (discrimination_v2.py Amendment 2, the six arms fixed; "
           "exploration, spent seeds)") if fixed else ("out/discrimination-v2/result-v5.json (discrimination_v2.py "
                                                       "Amendment 5, all arms on the current base; exploration, spent seeds)")
    for _part in __import__("targets_files").parts(HERE):  # each part edited entry by entry (targets_files.py)
        lines = _part.read_text().split("\n")
        out, key, i = [], None, 0
        while i < len(lines):
            ln = lines[i]
            if ln.startswith("- key: "):
                key = ln[7:].strip()
            if ln.startswith("  discriminating_staged:"):  # drop an old staged block
                i += 1
                while i < len(lines) and lines[i].startswith("    "):
                    i += 1
                continue
            out.append(ln)
            i += 1
            if ln == "  discriminating:" and key in res["held_out"]:
                while i < len(lines) and lines[i].startswith("    "):
                    out.append(lines[i])
                    i += 1
                r = res["held_out"][key]
                mv = ", ".join(a if v is None else f"{a} {v:+.1f}" for a, v in (r.get("moved_by") or {}).items()) or "none"
                blk = ["  discriminating_staged:", f"    value: {_q(r['new'])}", f"    basis: {_q(r['basis'])}",
                       f"    moved_by: {_q(mv)}"]
                if "floor" in r:
                    f = r["floor"]
                    txt = ("passes" if f["pass"] else "fails") + ("" if f["detectable_shift_sd"] is None else (
                        f"; planted shift detected (80%, both signs) from {f['detectable_shift_sd']} base SDs; "
                        f"false positives at 0: {f['rates']['+0']:.3f}"))
                    blk.append(f"    floor: {_q(txt)}")
                blk += [f"    previous: {_q(r['landed'] if fixed else r['old'])}",
                        f"    source: {src}",
                        "    status: staged evidence; replaces `discriminating` only when a registration adopts it"]
                out += blk
        _part.write_text("\n".join(out))


def merge(paths):
    """Amendment 5: result-v5.json from machine parts (docstring, "The split by machine")."""
    parts = [json.loads(Path(p).read_text()) for p in paths]
    allarms = [a for a in arms() if a != "base"]
    owner = {}
    for i, pr in enumerate(parts):
        for a in pr["ablations"]:
            assert a not in owner, f"arm {a} in two parts"
            owner[a] = i
    assert sorted(owner) == sorted(allarms), f"arms missing: {sorted(set(allarms) - set(owner))}"
    fps = {json.dumps(pr["pinned"]["code"], sort_keys=True) for pr in parts}
    assert len(fps) == 1, f"parts come from {len(fps)} code versions"
    keys = sorted(set.intersection(*[set(pr["held_out"]) for pr in parts]))
    rows = {}
    for k in keys:
        rs = [pr["held_out"][k] for pr in parts]
        r0 = dict(rs[0])
        if any("floor" not in r for r in rs):
            r0.update(new="unspecified", basis=next(r["basis"] for r in rs if "floor" not in r))
            for f in ("moved_by", "near_misses", "reliably_moved_holm", "coupling", "floor", "max_abs_z"):
                r0.pop(f, None)
            rows[k] = r0
            continue
        mv = [a for a in allarms if any(a in r["moved_by"] for r in rs)]
        fpass = all(r["floor"]["pass"] for r in rs)
        n = len(mv)
        new, why = (("yes" if 0 < n < len(allarms) else "no"), "") if fpass else ("unspecified", "below detection floor")
        r0.update(
            new=new,
            basis=(f"moved (|z| >= 3) by {n} of {len(allarms)} ablations, discrimination_v2.py Amendment 5 (all arms on "
                   f"the current base, split over {len(parts)} machines; ablations on seeds 0-4, base SD on seeds 0-9)"
                   + (f"; {why}" if why else "")),
            moved_by={a: None for a in mv},
            near_misses={a: None for a in allarms if any(a in r["near_misses"] for r in rs)},
            reliably_moved_holm={a: None for a in allarms if any(a in r["reliably_moved_holm"] for r in rs)},
            max_abs_z=None,
            coupling={a: None for r in rs for a in r["coupling"]},
            rests_on_defect_arms_only=bool(mv) and set(mv) <= set(DEFECT_ARMS),
            defect_movers=sorted(set(mv) & set(DEFECT_ARMS)),
            floor={"pass": fpass, "detectable_shift_sd": None, "rates": {d: None for d in rs[0]["floor"]["rates"]},
                   "pass_by_part": [r["floor"]["pass"] for r in rs]})
        rows[k] = r0
    diff = {}
    for s in map(str, BASE_SEEDS):
        common = set.intersection(*[set(pr["base_public"][s]) for pr in parts])
        m = 0.0
        for k in common:
            vs = [pr["base_public"][s][k] for pr in parts]
            scale = max(abs(v) for v in vs)
            if scale > 0:
                m = max(m, (max(vs) - min(vs)) / scale)
        diff[s] = m
    zmap, moved = {}, {}
    for pr in parts:
        zmap.update(pr["z"])
        moved.update(pr["moved"])
    fl = [r for r in rows.values() if "floor" in r]
    res = {"design": f"discrimination_v2.py docstring, Amendment 5 (all {len(allarms)} arms, merged from {len(parts)} parts)",
           "base_override": BASE_OV, "base_seeds": BASE_SEEDS, "ablation_seeds": ABL_SEEDS, "threshold_z": Z,
           "ablations": {a: parts[owner[a]]["ablations"][a] for a in allarms},
           "parts": [{"path": str(p), "arms": list(pr["ablations"])} for p, pr in zip(paths, parts)],
           "base_max_rel_diff_between_parts": diff,
           "floor_summary": {"held_out_keys_with_floor": len(fl), "pass": sum(r["floor"]["pass"] for r in fl)},
           "held_out": rows, "z": zmap, "moved": moved, "pinned": parts[0]["pinned"],
           "defect_arms_listed": list(DEFECT_ARMS)}
    RESULT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: (r["old"], r["new"], list(r.get("moved_by", {}))) for k, r in rows.items()}, indent=0))
    print(json.dumps({"base_max_rel_diff_between_parts": diff, "floor_summary": res["floor_summary"]}))


def propose():
    """Amendment 5: rewrite each held-out entry's `discriminating` {value, basis} in the target registry parts from
    result-v5.json (text edit, entry by entry, as `stage`; nothing else in an entry is touched). The basis names the
    moving arms; no number of a held-out key is written."""
    res = json.loads(RESULT.read_text())
    n_abl = len(res["ablations"])
    changed = 0
    for _part in __import__("targets_files").parts(HERE):
        lines = _part.read_text().split("\n")
        out, key, i = [], None, 0
        while i < len(lines):
            ln = lines[i]
            if ln.startswith("- key: "):
                key = ln[7:].strip()
            out.append(ln)
            i += 1
            if ln == "  discriminating:" and key in res["held_out"]:
                while i < len(lines) and lines[i].startswith("    "):
                    i += 1
                r = res["held_out"][key]
                movers = list(r.get("moved_by") or {})
                basis = r["basis"].replace("Amendment 5 (", "Amendment 5, out/discrimination-v2/result-v5.json (")
                if movers:
                    basis += "; moved by " + ", ".join(movers)
                out += [f"    value: {_q(r['new'])}", f"    basis: {_q(basis)}"]
                changed += 1
        _part.write_text("\n".join(out))
    print(f"{changed} held-out entries rewritten ({n_abl} ablations)")


def heldout():
    """Amendment 4: the held-out read on the final base's 10 base runs (registered in the docstring)."""
    import targets as T
    base = _load("base", BASE_SEEDS)
    reg = __import__("targets_files").load(HERE)
    held = [e["key"] for e in reg["entries"] if e.get("role") == "held-out"]
    cur = T.current()
    res = json.loads(RESULT_V4.read_text()) if RESULT_V4.exists() else {}
    fl = res.get("held_out", {})
    rows, new = {}, {}
    for k in held:
        sk = "P8_pre_post_dis" if k == "P8_pre_post" else k
        vals = [base[s].get(sk) for s in BASE_SEEDS]
        if not all(_scalar(v) for v in vals) or sk not in cur:
            rows[k] = {"read": False, "why": "not computable on every base run" if sk in cur else "no band"}
            continue
        m, se = float(np.mean(vals)), float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
        lo, hi = cur[sk]
        miss = lo - m if m < lo else m - hi if m > hi else 0.0
        rows[k] = {"read": True, "key": sk, "mean": m, "se": se, "band": [lo, hi],
                   "verdict": "IN" if miss == 0 else f"OUT ({miss / se:.1f} SE outside)" if se > 0 else "OUT"}
    lines = []
    for k in ("G2_heavy_ts", "PS1_spin"):
        r = rows.get(k, {})
        f = (fl.get(k) or {}).get("floor")
        fv = "PASS" if (f and f.get("pass")) else ("FAIL" if f else "NOT COMPUTED")
        if r.get("read"):
            v = "PASS" if r["verdict"] == "IN" else "FAIL"
            lines.append(f"{k}: {v} ({r['mean']:.4f} [SE {r['se']:.4f}] against [{r['band'][0]:.3f}, {r['band'][1]:.3f}]; "
                         f"FLOOR {fv})" + (" BELOW DETECTION FLOOR" if fv == "FAIL" else ""))
        else:
            lines.append(f"{k}: NOT READ ({r.get('why')})")
        new[k] = {**r, "floor": fv}
    n_in = sum(1 for r in rows.values() if r.get("verdict") == "IN")
    n_read = sum(1 for r in rows.values() if r.get("read"))
    lines.append(f"HELD-OUT READ ON THE FINAL BASE: {n_in} OF {n_read} IN BAND ({len(held)} held-out keys)")
    for k, r in sorted(rows.items()):
        lines.append(f"  {k}: " + (f"{r['mean']:.4f} [SE {r['se']:.4f}] against [{r['band'][0]:g}, {r['band'][1]:g}]: "
                                   f"{r['verdict']}" if r.get("read") else f"not read ({r['why']})"))
    (OUT / "heldout-v4.json").write_text(json.dumps({"rows": rows, "new": new}, indent=1, default=float) + "\n")
    (OUT / "heldout-v4.md").write_text("# The held-out read on the final base (Amendment 4)\n\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "heldout":
        heldout()
        sys.exit(0)
    if cmd == "run":
        run(int(os.environ.get("WORKERS", "2")))
    elif cmd == "job":
        job(sys.argv[2], sys.argv[3])
    elif cmd == "report":
        report()
    elif cmd == "stage":
        stage()
    elif cmd == "propose":
        propose()
    elif cmd == "merge":
        merge(sys.argv[2:])
    elif cmd == "jobs-fixed":  # the job list for the pool (one JSON spec per line)
        for a, s in jobs_fixed():
            if not _current(a, s):
                print(json.dumps({"command": f"python3 discrimination_v2.py job {a} {s}",
                                  "outputs": [f"out/discrimination-v2/runs/{a}-seed{s}.json"], "cores": 1, "est_minutes": 11}))
    elif cmd == "run-fixed":
        run_fixed()
    elif cmd == "report-fixed":
        report_fixed(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "stage-fixed":
        stage(fixed=True)
