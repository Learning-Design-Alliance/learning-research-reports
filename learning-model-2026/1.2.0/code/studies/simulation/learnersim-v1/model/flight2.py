"""Flight 2 (`retention-weeks`) on KDD Cup Algebra I 2006-07 half B: gates G1-G13, jobs, seal, manifest, lockdown,
discard, H0, the full-path rehearsal and the plan. Scorer: score_flight2.py (opens a sealed file only through
`read_open()` here). Registration: reviews/<date>-flight2-registration.md (the reviewed, non-DRAFT file; the draft is
reviews/2026-11-07-flight2-registration-DRAFT.md, s7-s8 and Amendment 1 A1.1, A1.12). Modelled on reflight.py, which is
pinned and never edited: its functions are called where they take paths and texts as arguments (sha, _git, _commit_ok,
committed, added_blob_equal, last_line, review_verdict, pins' text check pattern, _attempt), and copied, marked
"copied from reflight.py:<function>", where they hard-code the re-flight's paths, job list or gate set.

DATA (CLAUDE.md "Data never enters this repo"):
  algebra0607 half B  KDD Cup 2010 Algebra I 2006-07 train (`kddcup2010-algebra0607`, $KDD_ALGEBRA0607; DataShop ds4524
                      terms, research use, no redistribution). HELD OUT, flight 2's corpus. Read only through
                      flight2_loader.py, only after RUN-OPEN. Nothing in this module has been run on it.
  algebra0607 half A  SPENT. The full-path rehearsal (G5) runs here, `--target rehearse-A`, through the loader's
                      half-drop path in rehearse mode; everything it writes stays in scratch. The gates do not apply.
  bridge06            Bridge to Algebra 2006-07 train (`kddcup2010-bridge06`, $KDD_BRIDGE06; same terms), SPENT by flight 1
: H0 (G3) runs here with --keep all through flight2_loader.py.
Amendment 2 (A2.6): the loader also writes the side file cache/rows-extra.npz (real run and rehearse mode only); when
load.json records it built, expected() lists it, so the manifest seals it with the cache.
Per-row data (caches, worlds, predictions, the spread's per-row m, v, h, x) stay in $FLIGHT2_SCRATCH; only aggregates,
integrity records (no outcome statistic), manifests (hashes) and the reading go to out/.

RUN-OPEN (`run_open()`; registration s8 G1-G11, A1.1, A1.6 Q6, A1.8):
  G1   exactly one reviewed registration reviews/*-flight2-registration.md (no DRAFT), committed unchanged, carrying
       `Half B may be opened: yes`; exactly one review reviews/*-flight2-registration-review.md, committed unchanged,
       one `Verdict:` line APPROVED or APPROVED WITH CONDITIONS with `Conditions: <N>`; the registration's last
       `Review conditions met:` line lists 1..N once each with a commit that is an ancestor of HEAD and descends from
       the commit that added the review (REVIEW_COMMIT, for the review of record).
  G2   the independent code check reviews/*-flight2-code-check.md, committed, one `Verdict: CODE CHECKED`, a
       `sha256 <path> <hash>` line for every file in PINNED, each equal to the file now.
  G3   out/flight2-h0.json `H0: PASS`, committed, at the current harness-path code (H0_FILES).
  G4   out/flight2-g4-rehearsal.json `G4 REHEARSAL: PASS`, committed, at the current loader-path code (H0_FILES).
  G5   out/flight2-fullpath-rehearsal.json `FULL-PATH REHEARSAL: PASS`, committed, at the sha256 of every PINNED file
       now (its record carries the scorer's self-tests: flight 1, re-flight, rename, suffixes, grammar).
  G6   E3's null rule VERSION 2 (Amendment 12 A12.2 (e), revision 2: 35 worlds, 30 judged, no invalid judged world
       allowed) rehearsed on spent half A, bridge06 and assist17: out/flight2-e3null-rehearsal-v2-<corpus>.json (the
       version-1 records out/flight2-e3null-rehearsal-<corpus>.json stay beside it, unchanged),
       committed, verdict `E3 NULL RULE V2: PASS`, written by `flight2.py --g6 <corpus>` (the rule as coded,
       score_flight2.e3_null_rule) at the current G6_FILES, its current version committed AFTER a per-corpus prior
       out/ledger/prior-flight2-e3null-rehearsal-<corpus>-*.json and after its previous version (G2 M4, m5); a
       version-1 `E3 NULL RULE: PASS` no longer opens. Or (A12.2 (e), NEW): the registration's last
       `G6 <corpus> accepted: <Rnnnn>` line names a decision in the log once, decided_by exactly human:david, whose
       text names the record's file and the commit that first added its version-2 FAIL, added to the log by a commit
       descending from that commit and dated no earlier (revision 2: a decision made before the record does not
       count, Q2 among them); the record is that committed version-2 FAIL, unchanged since, after its prior, at
       the current G6_FILES (R8: flight2.py there may instead be at its run-time pin, readopen_runtime's).
       assist17 may instead be cut by a decision named on a registration line
       `G6 assist17 cut: <decision id>` (A1.8, a cost cut; a different act).
  G7   out/flight2-blr-assist17-rehearsal.json, committed, verdict exactly `Retention floor: PASS at <commit>` (       no prefix match), after its prior
       out/ledger/prior-flight2-blr-assist17-*.json, written by `flight2_floor.py --rehearse-bank` at the current
       FLOOR_FILES (G2 M4). Or (A12.1): the registration's last `G7 assist17 accepted:` line reads is in
       the log once with decided_by exactly human:david, and the record is exactly
       `Retention floor: FAIL at an earlier commit: N-centring, N-calibration, family`, unchanged since first added, after its
       prior, at the current FLOOR_FILES.
  G8   traces/untested_spread/flight2/<mechanism>.json for the eight simulator nulls of the nine fly_flagged entries
       (Amendment 2 A2.2: four and memory's cone of four) and SUMMARY.md, committed
       (whatever they read: a DEPENDS never blocks, A1.6 Q6); each file's mechanism, null, arm, setting, proxies,
       seeds, N and code_sha256 equal the runner's now (G2 M4). R4: the check runs in a child process, so neither
       untested_spread_flight2 nor traces/untested_spread.py (unpinned) enters the calling process.
  G9   out/flight2-floor.json, committed, verdict `Retention floor: PASS at <commit>` with <commit> an ancestor of HEAD,
       recorded at the current floor-path code (FLOOR_FILES).
  G10  flight.yaml's computed block reads flight 2 `CAN FLY`, or the registration's condition-1 entry names a decision
       (`Review conditions met: 1 <commit> <Rnnnn>; ...`) that the earlier decision log (not in this repository) holds with decided_by
       `human:david`, or `agent (delegated by human:david, <date>)` with the delegation naming flight 2 (A1.1).
  G14  (Q5 condition 4, 14 Nov 2026; flight2_roster.py) the order-W roster amendment and rented-machine
       safeguards exist: the registration's last `Roster amendment (order W): reviews/<file>.md` line names one
       committed, non-DRAFT amendment carrying exactly one line `Roster amendment: REGISTERED`, one line
       `safeguard <k>: <code path> <function> <guarded path>:<guarded function> [...]` for each k = 1..4 and one
       `safeguard: <code path> <function> <guarded path>:<guarded function> [...]`, each a committed file whose
       function, CALLED BY THE GATE when run_open asks, returns pass with every check true and every behaviour
       flight2_roster.REQUIRED names for it present, runs every guarded production function it names, and FAILS when
       the gate plants a failure in each of them in turn (a self-test that only returns a constant, or does not
       notice its production code disabled, refuses); its review
       reviews/<stem>-review.md, committed, with one `Verdict:` line APPROVED or APPROVED WITH CONDITIONS; and its code
       check reviews/<stem>-code-check.md, committed, with one `Verdict: CODE CHECKED` and a `sha256 <path> <hash>` line
       equal to the file now for every safeguard path, every guarded path and every file a safeguard runs. Until all of
       that exists run_open refuses (G14).
  G11  all of the above, and the open line.
READ-OPEN (`read_open()`, G12): run-open, plus the manifest out/sealed/flight2/MANIFEST.json committed and write-once,
  listing exactly the expected outputs, each re-hashing; every job's integrity record present and committed, run at the
  pinned code at start and end, with no unpinned module; the code check's pins equal the files now; and (option
  B) the roster amendment's read-open condition, flight2_roster.read_open_condition, holds (`read_open_condition` here:
  STRICTER ONLY, asked last, after every other read-open check has passed, so it can add a refusal and never remove
  one; anything but exactly (True, <str>) refuses; it gets a copy of the paths and every read-open check is re-run
  after it; for half B it refuses until the roster amendment names its condition, elsewhere vacuous until then). The
  roster amendment's half-B code (A12.4 items 2-4, the training jobs) lives outside G6_FILES; flight2_roster.py's
  docstring says where.
READ-OPEN AMENDMENT (reviews/2026-11-17-flight2-readopen-amendment.md): for the real half-B run, records_ok
  compares every job record and load.json with the RUN-TIME pins (the code check committed at the parent of
  the one commit that added out/flight2-integrity/load.json); every PINNED file but this one must still be
  at them; the one extra module accepted is traces/untested_spread.py at its 6 Nov blob. The
  rehearsal (rehearse-A) walks half B's gate path (G8 must hold), records each job's gate_modules and is read against
  the committed probe out/flight2-gate-modules.json; it runs from the half-A extract recorded in
  out/flight2-g5-extract.json (built here by the pinned loader; half A only by the loader's half rule; with the 26
  rehearsal floor worlds that flight2_floor.py --rehearse-fit fits on its structure cache). G6's records
  may carry flight2.py at its run-time pin (R8).
G13 (run once, the empty placeholder) is the scorer's: score_flight2.py --placeholder, then --read.

    python3 flight2.py --gates                                # run-open and read-open with their reasons (half B)
    python3 flight2.py --target halfB --run --workers 2       # after RUN-OPEN: load, every job, manifest
    python3 flight2.py --target rehearse-A --run --workers 2  # G5's run on spent half A (scratch only)
    python3 flight2.py --h0 --workers 2                       # G3 on spent bridge06 (--keep all): out/flight2-h0.json
    python3 flight2.py --target <t> --plan                    # the job list and the expected run time
    python3 flight2.py --gate-selftest                        # gate mutations on temporary texts (nothing opened)
    python3 flight2.py --closure-selftest                     # the modules a dry E3 job loads, against PINNED
    python3 flight2_readopen_selftest.py                      # mutations (scratch copies only)
    python3 flight2.py --gate-modules                         # R5: the gate-path probe (here; commit it)
    python3 flight2.py --target rehearse-A --extract          # R6: G5's half-A extract (here only)
    python3 flight2.py --target rehearse-A --verify-extract   # R6: on the rented machine, before --run
    python3 flight2.py --target rehearse-A --set-aside REASON # review B1: move the rehearse root aside (never --discard)
One core per process (OMP/BLAS threads 1); `--workers` processes at once. Env: $FLIGHT2_SCRATCH (scratch root),
$FLIGHT1_SCRATCH (flight 1's own scratch, read only, for H0).
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
import layout  # noqa: E402  (model/layout.py: where things sit in this repository)

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
ROOT = layout.repo(HERE)
sys.path.insert(0, str(HERE))
RF = layout.need("reflight", "the first re-flight's driver, which flight 2 pins and calls")  # noqa: E402  (pinned; its functions are called, never edited)

FB_DIR = ROOT / layout.outside('flight1-bridge06')
GATE = "flight2"
SCR2 = Path(os.environ.get("FLIGHT2_SCRATCH", "/tmp/flight2"))
F1_ORIG = Path(os.environ.get("FLIGHT1_SCRATCH", "/tmp/flight1-bridge06"))
REVIEWS = HERE / "reviews"
OUTD = HERE / "out"
H0_FILE = OUTD / "flight2-h0.json"
G4_FILE = OUTD / "flight2-g4-rehearsal.json"
FULLPATH_FILE = OUTD / "flight2-fullpath-rehearsal.json"
FLOOR_FILE = OUTD / "flight2-floor.json"
G7_FILE = OUTD / "flight2-blr-assist17-rehearsal.json"
SPREAD_DIR = HERE / "traces" / "untested_spread" / "flight2"
UNTESTED4 = ("effort-state", "familiarity-recognition", "coupling", "cognitive-load")
# Amendment 2 A2.2: G8 covers the eight simulator nulls of the nine fly_flagged entries (the ninth, the state
# estimator's, is the real-data spread of s4.8, read in flight)
SPREAD_MECHANISMS = UNTESTED4 + ("memory-forgetting", "spacing", "lesson-attachment", "summer-break")
G6_CORPORA = ("A", "bridge06", "assist17")
DECISIONS = OUTD / "ledger" / "decisions.ndjson"
FLIGHT_YAML = HERE / "flight.yaml"
OPEN_LINE = "Half B may be opened: yes"
REVIEW_COMMIT = layout.history('an earlier commit')      # reviews/2026-11-07-flight2-registration-review.md

GAP_FORM = RF.GAP_FORM          # "step+dose@all" (registration s2: the bundle the re-flight flew)
FOLDS = range(5)
VARIANTS = ("cur", "none", "fast")
MODELS = ("IRT", "Best-LR")
LR_ITER_BESIDE = 5000
FILE_ID = {"algebra0607": RF.FILE_ID["algebra0607"], "bridge06": RF.FILE_ID["bridge06"]}

NEW_FILES = ((layout.MODEL_REL + '/flight2.py'), (layout.MODEL_REL + '/flight2_loader.py'),
             (layout.MODEL_REL + '/flight2_floor.py'), (layout.MODEL_REL + '/score_flight2.py'),
             (layout.MODEL_REL + '/flight2_relearning.py'),
             (layout.MODEL_REL + '/traces/untested_spread_flight2.py'),
             (layout.MODEL_REL + '/flight2_secondary.py'),          # Amendment 2: S-H1 and the tertiary reads
             (layout.MODEL_REL + '/flight2_assist17.py'),           # Amendment 3 A3.5: assist17's cache
             (layout.MODEL_REL + '/flight2_rivals.py'),             # Amendment 5: the rival readouts
             (layout.MODEL_REL + '/flight2_decomp.py'),             # Amendment 7: the decomposition
             (layout.MODEL_REL + '/flight2_blrplus.py'),            # Amendment 9: Best-LR+
             (layout.MODEL_REL + '/flight2_e3worlds.py'),           # Amendment 12 (A12.2): E3's null worlds v2
             # flight2_roster.py (G14, Q5 condition 4) is not in this repository: it runs the benchmark's code
             (layout.MODEL_REL + '/flight2_a12_recovery.py'),       # the recovery runner, pinned
             (layout.MODEL_REL + '/diag/g6_slopes_offset.py'),      # executed by selftest_e3v2
             # imported by the new files (unchanged; pinned here so closure() finds nothing unchecked)
             (layout.MODEL_REL + '/flights/reflight_floor_v3_rehearsal.py'),
             (layout.MODEL_REL + '/flights/reflight_floor_v3_longbins.py'),
             (layout.MODEL_REL + '/reflight_halfa_structure.py'))
PINNED = tuple(RF.PINNED) + NEW_FILES
H0_FILES = ((layout.MODEL_REL + '/flight2_loader.py'), (layout.MODEL_REL + '/reflight_loader.py'),
            (layout.MODEL_REL + '/reflight_split.py'), (layout.MODEL_REL + '/reflight_halfa_structure.py'),
            (layout.MODEL_REL + '/flights/flight1_bridge06.py'),
            (layout.MODEL_REL + '/flights/kt_check.py'), "shared/paths.py")
FLOOR_FILES = ((layout.MODEL_REL + '/flight2_floor.py'), (layout.MODEL_REL + '/flight2_loader.py'),
               (layout.MODEL_REL + '/flight2_assist17.py'),
               (layout.MODEL_REL + '/flights/reflight_floor_v3_rehearsal.py'),
               (layout.MODEL_REL + '/flights/reflight_floor_v3_longbins.py'),
               (layout.MODEL_REL + '/flights/flight1_bridge06.py'),
               (layout.MODEL_REL + '/flights/retention_v2.py'),
               (layout.MODEL_REL + '/flights/kt_check.py'))


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


sha = RF.sha
_git = RF._git
_commit_ok = RF._commit_ok
committed = RF.committed
added_blob_equal = RF.added_blob_equal
last_line = RF.last_line


def code_hashes(files=PINNED) -> dict:
    return {f: sha(ROOT / f) for f in files}


def closure() -> list:
    """Copied from reflight.py:closure, against this PINNED: repo modules loaded that PINNED does not list."""
    got = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and f.endswith(".py") and str(Path(f).resolve()).startswith(str(ROOT) + os.sep):
            got.add(str(Path(f).resolve().relative_to(ROOT)))
    return sorted(got - set(PINNED))


# ---------------------------------------------------------------- where things live
TARGETS = ("halfB", "rehearse-A") + tuple(f"g6-{c}" for c in G6_CORPORA)
# G2 M4: G6 runs E3's 20 null fits (job_e3, unchanged) on each spent corpus's flight-1-format cache and is
# scored by score_flight2.e3_null_rule; G7 fits the 26 floor worlds on spent assist17 (flight2_floor --rehearse-bank).
# assist17's flight-1-format cache is built by flight2_assist17.py (Amendment 3 A3.8) at $FLIGHT2_ASSIST17_CACHE
# (default $FLIGHT2_SCRATCH/assist17/cache).
_SP = Path(layout.scratch(''))
G6_CACHES = {"A": _SP / "reflight" / "algebra0607-A" / "cache", "bridge06": _SP / "flight1"}


def g6_cache(c: str) -> Path:
    """G2 N1: the spent cache of a G6/G7 corpus, refused when it could be half B's. Refuses a cache that
    resolves under $FLIGHT2_SCRATCH/algebra0607-B or whose load.json names algebra0607 half B; half A's must name
    algebra0607 half A; assist17's ($FLIGHT2_ASSIST17_CACHE, read at call time) must name assist17 (flight2_assist17.py
    writes it). bridge06's is flight 1's fixed cache."""
    if c not in G6_CORPORA:
        raise SystemExit(f"REFUSED: {c!r} is not a G6 corpus")
    cache = G6_CACHES.get(c) or Path(os.environ.get("FLIGHT2_ASSIST17_CACHE", str(SCR2 / "assist17" / "cache")))
    r, hb = Path(cache).resolve(), (SCR2 / "algebra0607-B").resolve()
    if r == hb or hb in r.parents:
        raise SystemExit(f"REFUSED: the {c} cache {cache} lies under half B's folder")
    lj = Path(cache) / "load.json"
    rec = json.loads(lj.read_text()) if lj.exists() else {}
    if rec.get("corpus") == "algebra0607" and rec.get("keep") not in ("A",):
        raise SystemExit(f"REFUSED: the {c} cache's load.json names algebra0607 half {rec.get('keep')!r}")
    if c == "assist17" and not str(rec.get("corpus", "")).startswith("assist17"):
        raise SystemExit(f"REFUSED: the assist17 cache's load.json does not name assist17 ({rec.get('corpus')!r})")
    if c == "assist17":                          # G2 r1 (Amendment 5): the arrays are the committed build's
        built = OUTD / "flight2-assist17-cache.json"
        want = json.loads(built.read_text())["md5"]["main"] if built.exists() else None
        got = hashlib.md5((Path(cache) / "rows-main.npz").read_bytes()).hexdigest() if (
            Path(cache) / "rows-main.npz").exists() else None
        if want is None or got != want:
            raise SystemExit(f"REFUSED: the assist17 cache's rows-main.npz md5 {got} is not the committed build's {want}")
    if c == "A" and not (rec.get("corpus") == "algebra0607" and rec.get("keep") == "A"):
        raise SystemExit("REFUSED: half A's cache's load.json does not name algebra0607 half A")
    return Path(cache)


def job_allowed(target: str, job: str) -> bool:
    """G2 N1: a g6 target runs E3 null fits only (planted outcomes), never a real-outcome job."""
    return not target.startswith("g6-") or job.startswith("e3null:")
G6_FILES = ((layout.MODEL_REL + '/score_flight2.py'), (layout.MODEL_REL + '/flight2_floor.py'),
            (layout.MODEL_REL + '/flight2.py'), (layout.MODEL_REL + '/preflight2.py'),
            (layout.MODEL_REL + '/flight2_assist17.py'),
            (layout.MODEL_REL + '/flight2_e3worlds.py'))       # Amendment 12 (A12.2): the v2 worlds and rule


def paths(target: str) -> dict:
    """Copied from reflight.py:paths. Real run (halfB): records and manifests in the repo, per-row data in scratch.
    Rehearsal (spent half A): everything in scratch, under the loader's rehearse root."""
    assert target in TARGETS, target
    if target.startswith("g6-"):                         # a spent corpus (G6): its own cache, read only
        root = SCR2 / target
        return {"target": target, "corpus": target[3:], "keep": None, "real": False, "root": root,
                "cache": g6_cache(target[3:]), "jobs": root / "jobs", "sealed": root / "sealed",
                "structure": None, "integ": root / "integrity", "manifests": root / "manifests",
                "result_json": root / "RESULT.json", "result_md": root / "RESULT.md", "logs": root / "logs"}
    real = target == "halfB"
    root = SCR2 / "algebra0607-B" if real else SCR2 / "rehearse-algebra0607-A" / "run"
    struct = SCR2 / "algebra0607-B" / "structure" if real else SCR2 / "rehearse-algebra0607-A" / "structure"
    return {"target": target, "corpus": "algebra0607", "keep": "B" if real else "A", "real": real, "root": root,
            "cache": root / "cache", "jobs": root / "cache" / "jobs", "sealed": root / "sealed", "structure": struct,
            "integ": (OUTD / "flight2-integrity") if real else root / "integrity",
            "manifests": (OUTD / "sealed" / GATE) if real else root / "manifests",
            "result_json": (OUTD / "flight2-RESULT.json") if real else root / "RESULT.json",
            "result_md": (OUTD / "flight2-RESULT.md") if real else root / "RESULT.md",
            "logs": root / "logs"}


def h3_dropped(P) -> int | None:
    fp = P["cache"] / "rows.json"
    return json.loads(fp.read_text())["h3_dropped_correct_not01"] if fp.exists() else None


def null_worlds():
    import flight2_floor as FL
    return [(f, n) for f, n, _ in FL.world_list()]


def e3_null_worlds():
    """A12.2 (d): E3's 35 null worlds: Best-LR's 20 (unchanged, null_worlds()) and the 15 E3-only worlds."""
    import flight2_e3worlds as E3W
    return null_worlds() + [(f, n) for f, n, _ in E3W.E3_ONLY]


def floor_rerun_worlds():
    import flight2_floor as FL
    return [(f, n) for f, n, _ in FL.all_worlds()]


def job_list(P=None) -> list:
    """Every job after the load (registration s7): the baselines, the E3 fits (cur also writes the spread's per-row
    arrays in its own sealed job), the E3 null fits on the 35 worlds (A12.2), Best-LR at max_iter 5000, and, only if H3 dropped
    a row, Best-LR on the 23 floor worlds and the three L worlds rebuilt on the run cache (A1.10 m8)."""
    j = [f"harness:{m}:{f}" for m in MODELS for f in FOLDS]
    j += [f"e3:{v}:{f}" for v in VARIANTS for f in FOLDS]
    j += [f"e3spread:{f}" for f in FOLDS]
    j += [f"e3null:{fam}:{n}:{f}" for fam, n in e3_null_worlds() for f in FOLDS]   # A12.2: 35 worlds
    j += [f"lr{LR_ITER_BESIDE}:{f}" for f in FOLDS]
    j += [f"e3nogap:{f}" for f in FOLDS]          # Amendment 9 (M4): E3 with gap_term=None, report only
    j += [f"blrplus:{f}" for f in FOLDS]          # Amendment 9: Best-LR+, report only
    if P is not None and (h3_dropped(P) or 0) > 0:
        j += [f"floorrun:{fam}:{n}" for fam, n in floor_rerun_worlds()]
    return j


def outputs(job: str, P: dict) -> dict:
    """Copied from reflight.py:outputs, with flight 2's job kinds."""
    k = job.split(":")
    if k[0] == "e3":
        stem = f"e3-{k[1]}-f{k[2]}"
        return {"out": [P["sealed"] / f"{stem}.npz", P["sealed"] / f"{stem}.json"], "record": P["integ"] / f"{stem}.json",
                "sealed": True}
    if k[0] == "e3spread":
        stem = f"e3spread-f{k[1]}"
        return {"out": [P["sealed"] / f"{stem}.npz"], "record": P["integ"] / f"{stem}.json", "sealed": True}
    if k[0] == "e3null":
        stem = f"e3null-{k[1]}-{k[2]}-f{k[3]}"
        return {"out": [P["sealed"] / f"{stem}.npz"], "record": P["integ"] / f"{stem}.json", "sealed": True}
    if k[0] == "harness":
        stem = f"harness-main-{k[1]}-f{k[2]}"
        return {"out": [P["jobs"] / f"{stem}.npy", P["jobs"] / f"{stem}.json"], "record": None, "sealed": False}
    if k[0] == f"lr{LR_ITER_BESIDE}":
        stem = f"harness-main-Best-LR-iter{LR_ITER_BESIDE}-f{k[1]}"
        return {"out": [P["jobs"] / f"{stem}.npy", P["jobs"] / f"{stem}.json"], "record": None, "sealed": False}
    if k[0] == "floorrun":
        return {"out": [P["sealed"] / f"floorrun-{k[1]}-{k[2]}.npz"], "record": P["integ"] / f"floorrun-{k[1]}-{k[2]}.json",
                "sealed": True}
    if k[0] == "e3nogap":
        stem = f"e3nogap-f{k[1]}"
        return {"out": [P["sealed"] / f"{stem}.npz"], "record": P["integ"] / f"{stem}.json", "sealed": True}
    if k[0] == "blrplus":
        stem = f"harness-main-Best-LR+-f{k[1]}"
        return {"out": [P["jobs"] / f"{stem}.npy", P["jobs"] / f"{stem}.json"], "record": None, "sealed": False}
    raise SystemExit(f"unknown job {job}")


CACHE_FILES = RF.CACHE_FILES
EXTRA_FILE = "rows-extra.npz"       # Amendment 2 A2.6: the loader's side file, listed when load.json says it was built


def extra_built(P: dict) -> bool:
    fp = P["cache"] / "load.json"
    return bool(fp.exists() and (json.loads(fp.read_text()).get("extra") or {}).get("built"))


def expected(P: dict) -> list:
    """Copied from reflight.py:expected (flight 2's job list; the structure-equality record of s4.3a); with the side
    file rows-extra.npz when the load built it (Amendment 2 A2.6)."""
    out = [f"cache/{f}" for f in CACHE_FILES] + ([f"cache/{EXTRA_FILE}"] if extra_built(P) else [])
    for j in job_list(P):
        o = outputs(j, P)
        if o["record"] is not None and o["record"].exists() and json.loads(o["record"].read_text()).get("error"):
            continue
        out += [str(p.relative_to(P["root"])) for p in o["out"]]
    return sorted(out)


# ---------------------------------------------------------------- gate parts (each takes text so it can be mutated)
def find_one(pattern: str, draft_ok=False):
    """Copied from reflight.py:find_one (REVIEWS is the same folder; kept local so a test can point it elsewhere)."""
    hits = sorted(p for p in glob.glob(str(REVIEWS / pattern)) if draft_ok or "DRAFT" not in Path(p).name)
    if len(hits) != 1:
        return None, f"{len(hits)} files match reviews/{pattern} (exactly one is required)"
    return Path(hits[0]), "found"


def review_ok(review_text: str, reg_text: str, review_added: str | None):
    """reflight.review_verdict (called), with the conditions' commits required to descend from the review's commit."""
    if not review_added:
        return False, "the review's adding commit is unknown (the review must be committed)"
    return RF.review_verdict(review_text, reg_text, review_added)


def open_line_ok(reg_text: str):
    if OPEN_LINE not in reg_text.splitlines():
        return False, f"the registration lacks the line '{OPEN_LINE}'"
    return True, "open line present"


def pins(text: str | None = None):
    """Copied from reflight.py:pins, against flight 2's code check and PINNED. (ok, why, {path: sha256})."""
    if text is None:
        cc, why = find_one("*-flight2-code-check.md")
        if cc is None:
            return False, why, {}
        if not committed(cc):
            return False, "the code check is not committed unchanged", {}
        text = cc.read_text()
    vs = [l.strip() for l in text.splitlines() if l.startswith("Verdict:")]
    if vs != ["Verdict: CODE CHECKED"]:
        return False, f"the code check must carry exactly one line 'Verdict: CODE CHECKED' (has {vs})", {}
    got = dict(re.findall(r"^sha256 (\S+) ([0-9a-f]{64})\s*$", text, flags=re.M))
    miss = [p for p in PINNED if p not in got]
    if miss:
        return False, f"the code check pins no hash for {miss}", got
    bad = [p for p in PINNED if sha(ROOT / p) != got[p]]
    if bad:
        return False, f"files changed since the code check: {bad}", got
    return True, "pinned files match the code check", got


def record_ok(fp: Path, want_prefix: str, exact=True, need_committed=True):
    if not fp.exists():
        return False, f"{fp.name} missing"
    if need_committed and not committed(fp):
        return False, f"{fp.name} not committed unchanged"
    try:
        v = json.loads(fp.read_text()).get("verdict")
    except Exception as e:
        return False, f"{fp.name} unreadable: {e!r}"
    ok = (v == want_prefix) if exact else (isinstance(v, str) and v.startswith(want_prefix))
    return ok, f"{fp.name}: {v}"


def at_code(fp: Path, files, also: dict | None = None) -> tuple:
    """`also` (R8, G6 only): {file: hash} a record may carry for that file in place of the file's hash now."""
    rec = json.loads(fp.read_text()).get("code_sha256", {})
    bad = [f for f in files if rec.get(f) != sha(ROOT / f) and not (also and f in also and rec.get(f) == also[f])]
    return (not bad), (f"files changed since {fp.name} was recorded: {bad}" if bad else "at the current code")


def h0_ok():
    ok, why = record_ok(H0_FILE, "H0: PASS")
    if not ok:
        return ok, why
    ok2, why2 = at_code(H0_FILE, H0_FILES)
    return ok2, f"{why} {why2}"


def g4_ok():
    ok, why = record_ok(G4_FILE, "G4 REHEARSAL: PASS")
    if not ok:
        return ok, why
    ok2, why2 = at_code(G4_FILE, H0_FILES)
    return ok2, f"{why} {why2}"


def fullpath_ok():
    ok, why = record_ok(FULLPATH_FILE, "FULL-PATH REHEARSAL: PASS")
    if not ok:
        return ok, why
    if json.loads(FULLPATH_FILE.read_text()).get("code_sha256") != code_hashes():
        return False, "pinned files changed since the full-path rehearsal (re-run it)"
    return True, why + " at the current code"


def _added(path: Path):
    rc, out = _git("log", "--diff-filter=A", "--format=%H", "--", str(path.resolve().relative_to(ROOT)))
    c = out.split()
    return c[-1] if rc == 0 and c else None


def prior_first(record: Path, prior_glob: str, git=None, root: Path = ROOT, ledger: Path = None):
    """The record's current version was committed after a matching prior (G2 m5): some prior's adding commit
    is a strict ancestor of the commit that last changed the record and, if the record had an earlier version, a strict
    descendant of the commit of that earlier version (a re-run needs a fresh prior; A1.8)."""
    git = git or _git
    ledger = ledger or (OUTD / "ledger")
    rel = str(record.resolve().relative_to(Path(root).resolve()))
    rc, out = git("log", "--format=%H", "--", rel)
    versions = out.split() if rc == 0 else []
    if not versions:
        return False, f"{record.name} was never committed"
    last, prev = versions[0], (versions[1] if len(versions) > 1 else None)
    anc = lambda a_, b_: a_ != b_ and git("merge-base", "--is-ancestor", a_, b_)[0] == 0  # noqa: E731

    def added(p_):
        rc_, o_ = git("log", "--diff-filter=A", "--format=%H", "--", str(Path(p_).resolve().relative_to(
            Path(root).resolve())))
        c_ = o_.split()
        return c_[-1] if rc_ == 0 and c_ else None
    for p in sorted(glob.glob(str(Path(ledger) / prior_glob))):
        pc = added(p)
        if pc and anc(pc, last) and (prev is None or anc(prev, pc)):
            return True, f"prior {Path(p).name} committed before this version of {record.name}"
    return False, (f"no prior out/ledger/{prior_glob} committed before this version of {record.name}"
                   + (" and after its previous version" if prev else ""))


def g6_prior_glob(c):
    return f"prior-flight2-e3null-rehearsal-{c}-*.json"


def g6_record(c):
    """A12.2: the version-2 record has its own file; the version-1 records (flight2-e3null-rehearsal-<c>.json) are kept
    beside it, never replaced (main session, 14 Nov 2026: earlier records are never overwritten)."""
    return OUTD / f"flight2-e3null-rehearsal-v2-{c}.json"


def g6(corpus, workers):
    """G6 (G2 M4; A12.2): the 175 E3 null fits on spent `corpus` (the 35 worlds x 5 folds, job_e3), then the rule as
    coded (score_flight2.py --g6-score), which writes out/flight2-e3null-rehearsal-<corpus>.json with its code_sha256.
    Refuses without a committed per-corpus prior, without the cache, or when the record exists."""
    P = paths(f"g6-{corpus}")
    if g6_record(corpus).exists():
        raise SystemExit(f"refused: {g6_record(corpus).name} exists (delete it, commit a fresh prior, re-run)")
    pri = [p for p in glob.glob(str(OUTD / "ledger" / g6_prior_glob(corpus))) if committed(Path(p))]
    if not pri:
        raise SystemExit(f"refused: no committed out/ledger/{g6_prior_glob(corpus)} (A1.8: predictions first)")
    if not (P["cache"] / "rows-main.npz").exists():
        raise SystemExit(f"refused: no flight-1-format cache for {corpus} at {P['cache']}")
    left = pool(P, [f"e3null:{fam}:{n}:{f}" for fam, n in e3_null_worlds() for f in FOLDS], workers)
    if left:
        raise SystemExit(f"G6 {corpus}: jobs not done: {left}")
    return subprocess.run([sys.executable, str(HERE / "score_flight2.py"), "--g6-score", corpus], env=_env(P)).returncode


INTEG_LOAD = OUTD / "flight2-integrity" / "load.json"     # the first record written after RUN-OPEN (load())


def sh1_sign_timing(path: Path, anchor: Path = None, git=None, root: Path = ROOT):
    """G2 M2, read by the scorer, never a gate (A2.9): the S-H1 sign file was first added in a commit that is a
    strict ancestor of the commit that first added `anchor`, it equals that first-added blob, and it is committed
    unchanged. `anchor` is the registration of record (the file carrying the open line: exactly "before RUN-OPEN";
    G2 n1, Amendment 4); `git(*args) -> (rc, stdout)` runs in `root` (a scratch repository in the self-test)."""
    git = git or _git
    if anchor is None:
        anchor, why = find_one("*-flight2-registration.md")
        if anchor is None:
            return False, f"no registration of record to date the sign against ({why})"
    rel = lambda p: str(Path(p).resolve().relative_to(Path(root).resolve()))  # noqa: E731

    def added(p):
        rc, out = git("log", "--diff-filter=A", "--format=%H", "--", rel(p))
        c = out.split()
        return c[-1] if rc == 0 and c else None
    sc, ac = added(path), added(anchor)
    if sc is None:
        return False, "the sign file was never committed"
    if ac is None:
        return False, f"{Path(anchor).name} was never committed (no RUN-OPEN record to date the sign against)"
    if sc == ac or git("merge-base", "--is-ancestor", sc, ac)[0] != 0:
        return False, f"the sign file was first added at {sc[:8]}, not before {Path(anchor).name} ({ac[:8]})"
    rc, txt = git("show", f"{sc}:{rel(path)}")
    if rc != 0 or txt != Path(path).read_text():
        return False, f"the sign file changed since it was first added ({sc[:8]})"
    if git("diff", "--quiet", "HEAD", "--", rel(path))[0] != 0:
        return False, "the sign file has uncommitted changes"
    return True, (f"first added {sc[:8]}, a strict ancestor of {ac[:8]} (first commit of "
                  f"{Path(anchor).name}), unchanged since")


def _decision_rec(did: str, decisions_text: str | None = None):
    """(record or None, why): the decision `did`, present in the log exactly once."""
    txt = decisions_text if decisions_text is not None else DECISIONS.read_text()
    hit = [r for r in (json.loads(l) for l in txt.splitlines() if l.strip().startswith("{")) if r.get("id") == did]
    if len(hit) != 1:
        return None, f"decision {did} is not in the decision log exactly once ({len(hit)})"
    return hit[0], "found"


def _lines_with_id(txt: str, did: str) -> list:
    out = []
    for l in txt.splitlines():
        if l.strip().startswith("{"):
            try:
                if json.loads(l).get("id") == did:
                    out.append(l)
            except ValueError:
                pass
    return out


def committed_decision(did: str, git=None, root: Path = ROOT, path: Path = DECISIONS):
    """(record or None, why, adding commit): the decision as COMMITTED at HEAD (an uncommitted line does not count),
    present there exactly once, and its line unchanged since the commit that first added it (an edited decision does
    not count). Used by the G6 and G7 acceptance lines (code check of parts 1 and 2, major item 1)."""
    git = git or _git
    rel = str(Path(path).resolve().relative_to(Path(root).resolve()))
    rc, txt = git("show", f"HEAD:{rel}")
    if rc != 0:
        return None, "the decision log is not committed", None
    now = _lines_with_id(txt, did)
    if len(now) != 1:
        return None, f"decision {did} is not in the committed decision log exactly once ({len(now)})", None
    rc, out = git("log", "--format=%H", "-S", f'"id": "{did}"', "--", rel)
    first = out.split()[-1] if rc == 0 and out.split() else None
    if first is None:
        return None, f"decision {did}: the commit that added it was not found", None
    rc, t0 = git("show", f"{first}:{rel}")
    if rc != 0 or _lines_with_id(t0, did) != now:
        return None, f"decision {did} was edited after the commit that added it ({first[:8]})", first
    return json.loads(now[0]), "found", first


def first_version_unchanged(fp: Path, select=None, git=None, root: Path = ROOT):
    """(ok, why, commit): the file equals its blob at the OLDEST commit whose blob `select` accepts (default: the
    oldest commit of the path, i.e. as first added) and has no uncommitted change. A12.1's "unchanged since first
    added" (G7: select None); A12.2 (e)'s "the committed version-2 FAIL, unchanged since first added" (G6: select reads
    a version-2 verdict, because the path held a version-1 record before). Same test as reflight.added_blob_equal,
    with the selection and the injected git for --gate-selftest. "first added" is read within the path's
    current incarnation, from the latest commit that added it: a record removed and re-added by a re-run is judged as
    its re-added version (the superseded one stays in history and counts for nothing)."""
    git = git or _git
    root = Path(root)
    if not fp.exists():
        return False, f"{fp.name} missing", None
    rel = str(fp.resolve().relative_to(root.resolve()))
    rc, out = git("log", "--format=%H", "--", rel)
    commits = out.split() if rc == 0 else []
    rc_a, out_a = git("log", "--diff-filter=A", "--format=%H", "--", rel)
    adds = out_a.split() if rc_a == 0 else []
    if adds and adds[0] in commits:                               # the current incarnation only (a re-run
        commits = commits[:commits.index(adds[0]) + 1]            # removes the superseded record, then re-adds it)
    first = None
    for c in reversed(commits):                                   # oldest first
        rc2, txt = git("show", f"{c}:{rel}")
        if rc2 == 0 and (select is None or select(txt)):
            first = (c, txt)
            break
    if first is None:
        return False, f"{fp.name}: no committed version {'of the kind required ' if select else ''}was found", None
    if fp.read_text() != first[1]:
        return False, f"{fp.name} differs from the version first committed at {first[0][:8]}", first[0]
    if git("diff", "--quiet", "HEAD", "--", rel)[0] != 0:
        return False, f"{fp.name} has an uncommitted change", first[0]
    return True, f"{fp.name} unchanged since {first[0][:8]}", first[0]


def _is_v2(txt: str) -> bool:
    try:
        return str(json.loads(txt).get("verdict", "")).startswith("E3 NULL RULE V2: ")
    except Exception:
        return False


def g6_accepted_ok(c: str, did: str, fp: Path, git=None, root: Path = ROOT, decisions_path: Path = DECISIONS):
    """A12.2 (e), revision 2: `G6 <c> accepted: <did>` holds only when the decision is in the log once with decided_by
    exactly human:david (no delegated or agent decision), names the record's file and the commit that first added its
    version-2 FAIL (8+ hex), was added to the log by a commit descending from that commit, and is dated no earlier
    than it, read as committed at HEAD and unchanged since it was added (committed_decision); and the record is that
    version-2 FAIL, unchanged since. (ok, why)."""
    git = git or _git
    root = Path(root)
    rec, why, dc = committed_decision(did, git=git, root=root, path=decisions_path)
    if rec is None:
        return False, f"G6 {c} accepted names {did!r}: {why}"
    if rec.get("decided_by") != "human:david":
        return False, f"G6 {c} accepted names {did}, decided_by {rec.get('decided_by')!r}, not human:david"
    ok, why, first = first_version_unchanged(fp, _is_v2, git=git, root=root)
    if not ok:
        return False, f"G6 {c} accepted: {why}"
    try:
        v = json.loads(fp.read_text()).get("verdict", "")
    except Exception as e:
        return False, f"G6 {c} accepted: {fp.name} unreadable: {e!r}"
    if not v.startswith("E3 NULL RULE V2: FAIL: "):
        return False, f"G6 {c} accepted: {fp.name} reads {v!r}, not a version-2 FAIL"
    text = " ".join(str(rec.get(k, "")) for k in ("subject", "value", "evidence", "reason"))
    if fp.name not in text:
        return False, f"G6 {c} accepted: decision {did} does not name {fp.name}"
    if not re.search(rf"\b{first[:8]}[0-9a-f]{{0,32}}\b", text):
        return False, f"G6 {c} accepted: decision {did} does not name the record's commit {first[:8]}"
    if dc is None or dc == first or git("merge-base", "--is-ancestor", first, dc)[0] != 0:
        return False, (f"G6 {c} accepted: decision {did} was not added to the log after the record's commit "
                       f"{first[:8]} (revision 2: the decision must postdate the record)")
    rc, ct = git("show", "-s", "--format=%cs", first)
    if rc != 0 or str(rec.get("date", "")) < ct.strip():
        return False, f"G6 {c} accepted: decision {did} is dated {rec.get('date')!r}, before the record ({ct.strip()})"
    return True, f"{v}; accepted by {did} (human:david), naming {fp.name} at {first[:8]}"


def g6_ok(reg_text: str):
    cut = last_line(reg_text, "G6 assist17 cut:")
    out = []
    for c in G6_CORPORA:
        if c == "assist17" and cut:
            ok, why = decision_exists(cut.strip(), any_actor=True)
            if not ok:
                return False, f"G6 assist17 cut names {cut!r}: {why}"
            out.append(f"assist17 cut by {cut.strip()}")
            continue
        fp = g6_record(c)                                      # the version-2 record's own file
        ok, why = record_ok(fp, "E3 NULL RULE V2: PASS")             # A12.2: a version-1 PASS no longer opens
        acc = last_line(reg_text, f"G6 {c} accepted:")
        if not ok and acc:
            ok, why = g6_accepted_ok(c, acc.strip(), fp)
        if not ok:
            return False, why
        ok, why2 = prior_first(fp, g6_prior_glob(c))
        if not ok:
            return False, why2
        ok, why3, rt = readopen_runtime(pins()[2])           # R8: flight2.py at its run-time pin, or now
        if ok:
            ok, why3 = at_code(fp, G6_FILES, also={AMENDED_FILE: rt[AMENDED_FILE]})   # G2 M4: the rule as coded now
        if not ok:
            return False, f"G6 {c}: {why3}"
        out.append(why)
    return True, "; ".join(out)


G7_ACCEPTED = (layout.history("an earlier decision"), "Retention floor: FAIL at " + layout.history("an earlier commit")
               + ": N-centring, N-calibration, family")   # A12.1
G7_PASS_FORM = r"Retention floor: PASS at [0-9a-f]{7,40}"     # flight2_floor.floor_string's PASS, nothing after it


def g7_pass_ok(fp: Path):
    """(ok, why): G7's direct PASS (MINOR, final-pins code check): the record's verdict is exactly the PASS
    string flight2_floor --rehearse-bank writes, `Retention floor: PASS at <commit>` (G7_PASS_FORM, matched whole),
    never any verdict that merely begins with `Retention floor: PASS`."""
    try:
        v = json.loads(fp.read_text()).get("verdict")
    except Exception as e:
        return False, f"{fp.name} unreadable: {e!r}"
    ok = isinstance(v, str) and re.fullmatch(G7_PASS_FORM, v) is not None
    return ok, f"{fp.name}: {v}"


def _tracked_unchanged(fp: Path, git=None, root: Path = ROOT) -> bool:
    """reflight.committed's test with an injected git (tracked, unchanged against HEAD), for --gate-selftest."""
    if git is None:
        return committed(fp)
    rel = str(fp.resolve().relative_to(Path(root).resolve()))
    return git("ls-files", "--error-unmatch", rel)[0] == 0 and git("diff", "--quiet", "HEAD", "--", rel)[0] == 0


def g7_ok(reg_text: str = "", decisions_text: str | None = None, fp: Path | None = None, git=None,
          root: Path = ROOT, ledger: Path | None = None, files=None):
    """G7 (s8; A12.1). fp, git, root, ledger and files default to the real record, repository and FLOOR_FILES; the
    self-test passes temporary ones."""
    fp = fp or G7_FILE
    files = FLOOR_FILES if files is None else files
    if not fp.exists() or not _tracked_unchanged(fp, git, root):
        return False, f"{fp.name} missing or not committed unchanged"
    ok, why = g7_pass_ok(fp)                      # MINOR: the registered PASS form exactly, no prefix
    if not ok:
        acc = (last_line(reg_text, "G7 assist17 accepted:") or "").strip()
        if not acc:
            return False, why
        if acc != G7_ACCEPTED[0]:
            return False, f"G7 assist17 accepted names {acc!r}, not {G7_ACCEPTED[0]}"
        if decisions_text is not None:              # the self-test's text mutations
            rec, whyd = _decision_rec(acc, decisions_text)
        else:                                        # the real path: as committed, unchanged since added
            rec, whyd, _ = committed_decision(acc, git=git, root=root)
        if rec is None:
            return False, f"G7 assist17 accepted: {whyd}"
        if rec.get("decided_by") != "human:david":
            return False, f"G7 assist17 accepted: {acc} decided_by {rec.get('decided_by')!r}, not human:david"
        ok, why = record_ok(fp, G7_ACCEPTED[1], need_committed=False)   # exact: the FAIL David accepted, no other
        if not ok:
            return False, why
        ok, why1, _ = first_version_unchanged(fp, git=git, root=root)
        if not ok:
            return False, why1
        why = f"{why}; accepted by {acc} (human:david); {why1}"
    ok2, why2 = prior_first(fp, "prior-flight2-blr-assist17-*.json", git=git, root=root, ledger=ledger)
    if not ok2:
        return False, why2
    ok3, why3 = at_code(fp, files)                             # G2 M4: written by flight2_floor --rehearse-bank now
    return ok3, f"{why}; {why2}; {why3}"


ROSTER_LINE = "Roster amendment (order W):"          # = flight2_roster.ROSTER_LINE


def roster_ok(reg_text: str, reviews: Path = REVIEWS, committed_fn=None, root: Path = ROOT):
    """G14 (Q5 condition 4): flight2_roster.roster_ok (its docstring is the rule): the order-W roster
    amendment registered, reviewed and code-checked, and each safeguard's self-test executed by the gate now. Kept in
    its own pinned file, outside G6_FILES, so a change to it voids G2 and G5 and never a G6 record."""
    FR14 = layout.need("flight2_roster", "flight 2's roster safeguard (G14)")
    return FR14.roster_ok(reg_text, reviews, committed_fn or committed, sha, root, last_line)


def g8_ok():
    need = [SPREAD_DIR / f"{m}.json" for m in SPREAD_MECHANISMS] + [SPREAD_DIR / "SUMMARY.md"]
    miss = [p.name for p in need if not p.exists() or not committed(p)]
    if miss:
        return False, f"the flight-2 proxy spreads are not committed: {miss}"
    # Read-open amendment R4: the check runs untested_spread_flight2.record_ok, unchanged, in a child process,
    # so neither it nor traces/untested_spread.py (which it imports, and which PINNED does not list) enters the
    # calling process's sys.modules, and traces/ is never put on its sys.path. Before this, every half-B job process
    # (and the loader's) carried traces/untested_spread.py into its closure() through this import.
    res, why = _g8_child([[m, str(SPREAD_DIR / f"{m}.json")] for m in SPREAD_MECHANISMS])
    if res is None:
        return False, f"G8's check did not run to a result ({why})"
    if [r[0] for r in res] != list(SPREAD_MECHANISMS):
        return False, "G8's check did not answer for exactly the eight mechanisms, in order"
    for m, ok, why in res:
        if ok is not True:
            return False, f"{m}.json: {why}"
    return True, ("the eight simulator nulls' spreads on flight 2's proxies are committed (A2.2; a DEPENDS never "
                  "blocks)")


# R4: the child G8 runs. It imports untested_spread_flight2 exactly as g8_ok did (traces/ first on sys.path) and
# prints one JSON line [[mechanism, ok, why], ...]; a record it cannot read answers ok false. `-I` keeps PYTHONPATH,
# PYTHONSTARTUP and the user site out of it, so nothing but the repository's traces/ folder and the interpreter's own
# packages can be imported under those names.
G8_CHILD = r"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import untested_spread_flight2 as USF
out = []
for m, fp in json.loads(sys.argv[2]):
    try:
        ok, why = USF.record_ok(json.loads(Path(fp).read_text()), m)
    except Exception as e:
        ok, why = False, "not checkable: " + type(e).__name__
    out.append([m, ok is True, str(why)])
print("G8-CHILD " + json.dumps(out))
"""


def _g8_child(todo, traces: Path | None = None):
    """(result list or None, why). Runs G8_CHILD on [[mechanism, record path], ...]. Any failure to run, a non-zero
    exit or a missing or malformed answer line is None: G8 then refuses."""
    try:
        r = subprocess.run([sys.executable, "-I", "-c", G8_CHILD, str(traces or (HERE / "traces")), json.dumps(todo)],
                           capture_output=True, text=True, timeout=900, cwd=str(HERE))
    except Exception as e:  # noqa: BLE001
        return None, f"child failed to start: {type(e).__name__}"
    lines = [l for l in r.stdout.splitlines() if l.startswith("G8-CHILD ")]
    if r.returncode != 0 or len(lines) != 1:
        return None, f"child exit {r.returncode}, {len(lines)} answer lines"
    try:
        res = json.loads(lines[0][len("G8-CHILD "):])
        ok = isinstance(res, list) and all(isinstance(x, list) and len(x) == 3 and isinstance(x[0], str)
                                           and isinstance(x[1], bool) for x in res)
    except Exception:  # noqa: BLE001
        ok = False
    return (res, "ran") if ok else (None, "malformed answer")


def floor_text_ok(verdict):
    """G9's text part: the floor of record reads PASS at a commit that is an ancestor of HEAD."""
    m = re.fullmatch(r"Retention floor: PASS at ([0-9a-f]{7,40})", verdict or "")
    if not m:
        return False, f"the floor of record does not read 'Retention floor: PASS at <commit>': {verdict!r}"
    if not _commit_ok(m.group(1)):
        return False, f"the floor's commit {m.group(1)} is not an ancestor of HEAD"
    return True, verdict


def g9_ok():
    if not FLOOR_FILE.exists():
        return False, f"{FLOOR_FILE.name} missing"
    if not committed(FLOOR_FILE):
        return False, f"{FLOOR_FILE.name} not committed unchanged"
    ok, why = floor_text_ok(json.loads(FLOOR_FILE.read_text()).get("verdict"))
    if not ok:
        return ok, why
    ok2, why2 = at_code(FLOOR_FILE, FLOOR_FILES)
    return ok2, f"{why} ({why2})"


def can_fly(yaml_text: str):
    """flight.yaml's computed block (below the marker) reads flight 2 CAN FLY."""
    marker = "# --- written by"
    if marker not in yaml_text:
        return False
    comp = yaml_text.split(marker, 1)[1]
    hits = re.findall(r"headline: '(Flight 2 \(retention over weeks\): [^.']*)", comp)
    return bool(hits) and all(h.endswith(": CAN FLY") for h in hits)


def decision_exists(did: str, decisions_text: str | None = None, any_actor=False):
    """(ok, why): the decision id is in the decision log, by human:david or delegated by him with flight 2 named."""
    txt = decisions_text if decisions_text is not None else DECISIONS.read_text()
    recs = [json.loads(l) for l in txt.splitlines() if l.strip().startswith("{")]
    hit = [r for r in recs if r.get("id") == did]
    if len(hit) != 1:
        return False, f"decision {did} is not in the decision log exactly once ({len(hit)})"
    r = hit[0]
    if any_actor:
        return True, f"decision {did} by {r.get('decided_by')}"
    by = r.get("decided_by", "")
    if by == "human:david":
        return True, f"decision {did} by human:david"
    m = re.fullmatch(r"agent \(delegated by human:david, (\d{4}-\d{2}-\d{2})\)", by)
    if m:
        text = " ".join(str(r.get(k, "")) for k in ("subject", "value", "delegation"))
        if re.search(r"\bflight 2\b", text, flags=re.I):
            return True, f"decision {did} delegated by human:david ({m.group(1)}), naming flight 2"
        return False, f"decision {did} is delegated, but the delegation does not name flight 2"
    return False, f"decision {did} decided_by {by!r}: not human:david nor delegated by him"


def g10_ok(reg_text: str, yaml_text: str | None = None, decisions_text: str | None = None):
    yt = yaml_text if yaml_text is not None else FLIGHT_YAML.read_text()
    if can_fly(yt):
        return True, "flight.yaml's computed block reads flight 2 CAN FLY"
    line = last_line(reg_text, "Review conditions met:")
    m = re.search(r"(?:^|;)\s*1 [0-9a-f]{7,40} (D\d{4})\b", line or "")
    if not m:
        return False, ("flight 2 is not CAN FLY and the conditions line names no decision for condition 1 (G10 awaits "
                       "David's scope decision, A1.1)")
    return decision_exists(m.group(1), decisions_text)


def run_open(target: str = "halfB"):
    if target == "rehearse-A":
        return rehearse_gate_path()
    if target.startswith("g6-"):
        return True, f"spent {target[3:]} (G6 rehearsal of E3's null rule): the gates do not apply", None
    return _gates()


def _gates(walk: bool = False):
    """Half B's gates, G1-G14, in order (run_open). With walk=True (R5, the rehearsal's gate path) the same
    checks are evaluated without gating, each one's outcome returned as a list of (gate, ok, why); G14 runs only if
    every earlier check held (order holds in the walk too), and otherwise flight2_roster is only imported, as
    run_open's G14 imports it. The walk opens nothing: its outcomes decide nothing but rehearse_gate_path's G8."""
    reg, why = find_one("*-flight2-registration.md")
    rv, rt, g1 = None, None, None
    if reg is None:
        g1 = "G1: " + why
    else:
        rv, why = find_one("*-flight2-registration-review.md")
        if rv is None:
            g1 = "G1: " + why
        elif not (committed(reg) and committed(rv)):
            g1 = "G1: the registration or its review has uncommitted changes"
        else:
            rt = reg.read_text()
    if g1 is not None and not walk:
        return False, g1, reg
    # code check (MAJOR): each gate is evaluated only after every earlier one held, so G14's safeguard code (the
    # roster amendment's) never runs while G1-G10 refuse
    checks = [("G1", lambda: open_line_ok(rt)), ("G1", lambda: review_ok(rv.read_text(), rt, _added(rv))),
              ("G2", lambda: pins()[:2]), ("G3", lambda: h0_ok()), ("G4", lambda: g4_ok()),
              ("G5", lambda: fullpath_ok()), ("G6", lambda: g6_ok(rt)), ("G7", lambda: g7_ok(rt)),
              ("G8", lambda: g8_ok()), ("G9", lambda: g9_ok()), ("G10", lambda: g10_ok(rt)),
              ("G14", lambda: roster_ok(rt))]
    if not walk:
        held = []
        for g, fn in checks:
            ok, w = fn()
            if not ok:
                return False, f"{g}: {w}", reg
            held.append(f"{g}: {w}")
        return True, "; ".join(held), reg
    walked = [("G1", g1 is None, g1 or "registration and review found, committed")]
    for g, fn in checks[:-1]:
        if rt is None and g in ("G1", "G6", "G7", "G10"):
            walked.append((g, None, "not walked: no committed registration"))
            continue
        try:
            ok, w = fn()
        except Exception as e:  # noqa: BLE001  (an outcome to record, never a gate)
            ok, w = False, f"raised {type(e).__name__}"
        walked.append((g, bool(ok), w))
    if all(ok is True for _, ok, _ in walked):
        ok, w = checks[-1][1]()
        walked.append(("G14", bool(ok), w))
    else:
        layout.need("flight2_roster", "flight 2's roster safeguard (G14)")  # noqa: F401  (run_open's G14 import; its safeguard code is not run)
        walked.append(("G14", None, "not run: an earlier gate refuses; flight2_roster imported only"))
    return walked


def manifest_ok(P: dict):
    """Copied from reflight.py:manifest_ok (flight 2's expected())."""
    fp = P["manifests"] / "MANIFEST.json"
    if not fp.exists():
        return False, "MANIFEST.json missing"
    if P["real"]:
        if not committed(fp):
            return False, "MANIFEST.json is not committed unchanged"
        ok, c = added_blob_equal(fp)
        if not ok:
            return False, f"MANIFEST.json differs from the blob that first added it ({c}): manifests are write-once"
    man = json.loads(fp.read_text())
    listed = {f["path"]: f for f in man["files"]}
    want = expected(P)
    if sorted(listed) != want:
        return False, f"MANIFEST.json does not list exactly the expected outputs ({len(listed)} vs {len(want)})"
    for rel, f in listed.items():
        p = P["root"] / rel
        if not p.exists() or sha(p) != f["sha256"]:
            return False, f"{rel} missing or changed since the manifest"
    return True, f"MANIFEST.json ({len(listed)} files) unchanged"


def records_ok(P: dict, pinned: dict):
    """Copied from reflight.py:records_ok (flight 2's jobs, PINNED, and the structure-equality record). Read-open
    amendment: for the real half-B run each record is compared with the RUN-TIME pins (readopen_runtime: the
    code check in force at RUN-OPEN), every pinned file but flight2.py must still be at them, and the one extra module
    accepted is traces/untested_spread.py at its 6 Nov blob (R2, R3); for the rehearsal each job's gate path must have
    loaded the probe's modules (R5). Every other check is _records_check's, unchanged."""
    if P["real"] and P["target"] == "halfB":
        ok, why, runtime = readopen_runtime(pinned)
        if not ok:
            return False, f"read-open amendment: {why}"
        ok, why = leak_ok()
        if not ok:
            return False, f"read-open amendment: {why}"
        ok, why = _records_check(P, runtime, allow=(LEAK_MODULE,))
        return ok, (f"{why} (the run-time pins of {RUNTIME_CODE_CHECK} at {RUN_OPEN_COMMIT[:9]}^; flight2.py amended "
                    f"since; {LEAK_MODULE} accepted at blob {LEAK_BLOB[:8]})" if ok else why)
    ok, why = _records_check(P, pinned, allow=())
    if ok and P["target"] == "rehearse-A":
        ok2, why2 = gate_modules_ok(P, pinned)
        return ok2, (f"{why}; {why2}" if ok2 else why2)
    return ok, why


def _records_check(P: dict, pinned: dict, allow: tuple = ()):
    """records_ok's body before, against `pinned`; `allow`: the one list besides [] an unpinned list may be."""
    want = {k: pinned[k] for k in PINNED}

    def clean(mods):
        return mods == [] or (bool(allow) and mods == list(allow))
    for j in job_list(P):
        o = outputs(j, P)
        rec = o["record"] if o["record"] is not None else P["integ"] / ("job-" + j.replace(":", "-") + ".json")
        if not rec.exists():
            return False, f"no integrity record for {j}"
        r = json.loads(rec.read_text())
        if r.get("code_sha256") != want or r.get("code_sha256_start") != want:
            return False, f"{j} ran with code other than the pinned code (start or end)"
        if not clean(r.get("unpinned_modules")):
            return False, f"{j} loaded repo code outside PINNED: {r.get('unpinned_modules')}"
    lr = P["integ"] / "load.json"
    if not lr.exists():
        return False, "no integrity record for the load"
    r = json.loads(lr.read_text())
    if r.get("code_sha256") != want or r.get("code_sha256_start") != want:
        return False, "the load ran with code other than the pinned code"
    if not clean(r.get("loader_unpinned_modules")) or not clean(r.get("unpinned_modules")):
        return False, "the load ran repo code outside PINNED"
    if not (r.get("file") or {}).get("checked"):
        return False, "the load record does not show the raw file's bytes and MD5 checked"
    rj = json.loads((P["cache"] / "rows.json").read_text())
    if r.get("md5") != rj.get("md5"):
        return False, "the load record's cache MD5 differs from rows.json"
    se = P["integ"] / "structure-equal.json"
    if not se.exists():
        return False, "no structure-equality record (s4.3a, A1.10 m8)"
    if P["real"] and not committed(P["integ"]):
        return False, "out/flight2-integrity/ is not committed unchanged"
    return True, "every job's record and the load's present, run at the pinned code"


# ---------------------------------------------------------------- read-open amendment (reviews/2026-11-17-
# flight2-readopen-amendment.md). Every constant below is a fact of committed history the code re-derives and checks;
# a constant is never trusted on its own.
AMENDED_FILE = (layout.MODEL_REL + '/flight2.py')       # R2: the only file allowed off its run-time pin
RUN_OPEN_RECORD = (layout.MODEL_REL + '/out/flight2-integrity/load.json')
RUN_OPEN_COMMIT = layout.history('an earlier commit')      # R1: the one commit that added RUN_OPEN_RECORD
RUNTIME_CODE_CHECK = (layout.MODEL_REL + '/reviews/2026-11-16-flight2-code-check.md')
RUNTIME_CODE_CHECK_SHA256 = "39da565c9e8c75fb0d82eeca5b0b22f8cc2dff4887bd4f0aa483ab9327c0aa06"
LEAK_MODULE = (layout.MODEL_REL + '/traces/untested_spread.py')   # R3
LEAK_COMMIT = layout.history('an earlier commit')                                          # its last change, 6 Nov 2026
LEAK_BLOB = layout.history('an earlier commit')           # its git blob at LEAK_COMMIT
LEAK_SHA256 = "d1ade4fd22ec57276a1681f4244bb3b52e54849e2dd4996bbd413a76c76c29c6"   # = the G8 records' hash of it


def readopen_runtime(pinned: dict, git=None):
    """R1-R2: (ok, why, run-time pins). The run-time code check is the one non-DRAFT reviews/*-flight2-code-check.md
    in the tree of RUN_OPEN_COMMIT's parent, where RUN_OPEN_COMMIT is the only commit that ever added
    out/flight2-integrity/load.json (the first record written after RUN-OPEN) and an ancestor of HEAD; it is
    RUNTIME_CODE_CHECK, unchanged by RUN_OPEN_COMMIT itself, its text hashing to RUNTIME_CODE_CHECK_SHA256, with one
    `Verdict: CODE CHECKED` and a pin for every PINNED file. `pinned` (the code check in force now, which pins() has
    already found equal to the files) must equal those pins for every PINNED file except flight2.py."""
    git = git or _git
    rc, out = git("log", "--diff-filter=A", "--format=%H", "--", RUN_OPEN_RECORD)
    adds = out.split() if rc == 0 else None
    if adds != [RUN_OPEN_COMMIT]:
        return False, f"the RUN-OPEN record was not added exactly once, by {RUN_OPEN_COMMIT[:9]} ({adds})", {}
    if git("merge-base", "--is-ancestor", RUN_OPEN_COMMIT, "HEAD")[0] != 0:
        return False, f"{RUN_OPEN_COMMIT[:9]} is not an ancestor of HEAD", {}
    rc, tree = git("ls-tree", "-r", "--name-only", f"{RUN_OPEN_COMMIT}^", "--", (layout.MODEL_REL + '/reviews'))
    hits = sorted(f for f in (tree.split("\n") if rc == 0 else []) if f.endswith("-flight2-code-check.md")
                  and "DRAFT" not in Path(f).name)
    if hits != [RUNTIME_CODE_CHECK]:
        return False, f"the code check at RUN-OPEN is not exactly {RUNTIME_CODE_CHECK} ({hits})", {}
    rc1, before = git("show", f"{RUN_OPEN_COMMIT}^:{RUNTIME_CODE_CHECK}")
    rc2, at = git("show", f"{RUN_OPEN_COMMIT}:{RUNTIME_CODE_CHECK}")
    if rc1 != 0 or rc2 != 0 or before != at:
        return False, "the run-time code check could not be read, or RUN_OPEN_COMMIT changed it", {}
    if hashlib.sha256(before.encode("utf-8")).hexdigest() != RUNTIME_CODE_CHECK_SHA256:
        return False, "the run-time code check's text is not the one this amendment names", {}
    if [l.strip() for l in before.splitlines() if l.startswith("Verdict:")] != ["Verdict: CODE CHECKED"]:
        return False, "the run-time code check does not carry exactly one 'Verdict: CODE CHECKED'", {}
    got = dict(re.findall(r"^sha256 (\S+) ([0-9a-f]{64})\s*$", before, flags=re.M))
    if [p for p in PINNED if p not in got]:
        return False, "the run-time code check does not pin every PINNED file", {}
    runtime = {p: got[p] for p in PINNED}
    if not set(PINNED) <= set(pinned):
        return False, "the code check in force now does not pin every PINNED file", {}
    moved = sorted(p for p in PINNED if p != AMENDED_FILE and pinned[p] != runtime[p])
    if moved:
        return False, f"pinned files other than flight2.py changed since RUN-OPEN: {moved}", {}
    return True, "run-time pins found", runtime


def leak_ok(git=None, root: Path = ROOT, sha_fn=None):
    """R3: traces/untested_spread.py is the 6 Nov file: its bytes hash to LEAK_SHA256 (the hash every G8 record
    carries, which run_open's G8 matched in each job at run time) and to LEAK_BLOB as a git blob, HEAD holds that
    blob, no commit since LEAK_COMMIT has touched the path, and it has no uncommitted change."""
    git, sha_fn = git or _git, sha_fn or sha
    fp = Path(root) / LEAK_MODULE
    if not fp.exists():
        return False, f"{LEAK_MODULE} missing"
    if sha_fn(fp) != LEAK_SHA256:
        return False, f"{LEAK_MODULE} is not at the hash the G8 records carry"
    if git("hash-object", str(fp))[1].strip() != LEAK_BLOB or git("rev-parse", f"HEAD:{LEAK_MODULE}")[1].strip() != LEAK_BLOB:
        return False, f"{LEAK_MODULE} is not git blob {LEAK_BLOB[:8]} (on disk and at HEAD)"
    rc, out = git("log", "--format=%H", f"{LEAK_COMMIT}..HEAD", "--", LEAK_MODULE)
    if rc != 0 or out.strip():
        return False, f"{LEAK_MODULE} has been changed since {LEAK_COMMIT}"
    rc, out = git("log", "--format=%H", f"{RUN_OPEN_COMMIT}^..HEAD", "--", (layout.MODEL_REL + '/traces/untested_spread/flight2'))
    if rc != 0 or out.strip():   # review condition 4: the G8 records each job matched at run time are the ones now
        return False, "the G8 records (traces/untested_spread/flight2/) have changed since RUN-OPEN"
    if git("diff", "--quiet", "HEAD", "--", LEAK_MODULE)[0] != 0:
        return False, f"{LEAK_MODULE} has an uncommitted change"
    return True, f"{LEAK_MODULE} at blob {LEAK_BLOB[:8]} ({LEAK_COMMIT})"


# R5: the rehearsal walks half B's gate path. rehearse-A used to return before any gate, so G5 never loaded what
# a half-B job's run_open loads (the cause of). Each job record now carries the repository modules its process
# gained during run_open (`gate_modules`); the probe below measures the same walk here, and the rehearsal's read
# requires every job's set to equal it.
GATE_PROBE_FILE = OUTD / "flight2-gate-modules.json"


def _repo_modules() -> set:
    got = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and f.endswith(".py") and str(Path(f).resolve()).startswith(str(ROOT) + os.sep):
            got.add(str(Path(f).resolve().relative_to(ROOT)))
    return got


def rehearse_gate_path():
    """run_open("rehearse-A") (R5): half B's checks walked (_gates(walk=True)) for their imports and their
    effect on the process, none of them gating (spent data: the gates do not apply) except G8, which must hold, so the
    rehearsal runs G8's real code path every time a half-B job would."""
    walked = _gates(walk=True)
    g8 = [w for w in walked if w[0] == "G8"]
    if len(g8) != 1 or g8[0][1] is not True:
        return False, f"rehearse-A walks half B's gate path and G8 refuses: {g8[0][2] if g8 else 'not run'}", None
    return True, "spent half A (rehearsal): the gates do not apply; half B's gate path walked, G8 holds", None


def gate_probe():
    """`--gate-modules`: the modules this process gains walking half B's gate path, as a half-B job's process does
    after `import flight2` (run here, fresh). Writes GATE_PROBE_FILE: commit it before the rehearsal runs."""
    before = _repo_modules()
    walked = _gates(walk=True)
    rec = {"what": "repository modules gained walking half B's gate path (R5; flight2._gates(walk=True))",
           "modules": sorted(_repo_modules() - before), "walk": [[g, ok] for g, ok, _ in walked],
           "python": sys.version.split()[0], "code_sha256": code_hashes(),
           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    GATE_PROBE_FILE.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({k: rec[k] for k in ("modules", "walk")}, indent=1))
    return 0


def gate_modules_ok(P: dict, pinned: dict, probe: Path = GATE_PROBE_FILE, committed_fn=None):
    """R5: the probe is committed, taken at `pinned` (the code now), with G8 held in its walk, and every rehearsal job
    record's gate_modules equals its modules."""
    committed_fn = committed_fn or committed
    if not probe.exists() or not committed_fn(probe):
        return False, f"{probe.name} is missing or not committed unchanged (run --gate-modules here and commit it)"
    pr = json.loads(probe.read_text())
    if pr.get("code_sha256") != {k: pinned[k] for k in PINNED}:
        return False, f"{probe.name} was not taken at the current code"
    if ["G8", True] not in pr.get("walk", []):
        return False, f"{probe.name}: G8 did not hold in the probe's walk"
    want = pr.get("modules")
    for j in job_list(P):
        o = outputs(j, P)
        rec = o["record"] if o["record"] is not None else P["integ"] / ("job-" + j.replace(":", "-") + ".json")
        got = json.loads(rec.read_text()).get("gate_modules")
        if got != want:
            return False, f"{j}: its gate path loaded {got}, half B's walk loads {want} (R5)"
    return True, f"every job's gate path loaded half B's walk's modules ({len(want)})"


# R6: G5's rented-machine extract. Built HERE by the pinned loader (rehearse mode, half-drop path) through
# load(), the same call run() makes; hashed; checked to hold half-A learners only by the loader's own half rule.
EXTRACT_FILE = OUTD / "flight2-g5-extract.json"
STRUCT_FILES = ("rows-main.npz", "users-main.txt", "kept-ids.txt", "structure.json")


FLOOR_KEYS = {"y", "pred", "p_true", "iters"}       # a rehearsal floor world's arrays, and p_noforget for the
FLOOR_NOFORGET = ("phi", "long")                     # families flight2_floor.planted gives one (its phi and L worlds)


def _floor_files() -> list:
    """: the 26 rehearsal floor worlds `flight2_floor.py --rehearse-fit` writes and
    score_flight2.floor_world_integrity reads on the rehearsal (flight2_floor.REHEARSE_FLOOR), relative to the
    rehearse root."""
    import flight2_floor as FL
    return [FL.world_file(f, n, Path("floor")).as_posix() for f, n, _ in FL.all_worlds()]


def _extract_files(P: dict) -> list:
    cache = [f"run/cache/{f}" for f in CACHE_FILES] + ([f"run/cache/{EXTRA_FILE}"] if extra_built(P) else [])
    return sorted(cache + ["run/integrity/load.json", "run/integrity/attempts.ndjson", "run/logs/load.log"]
                  + [f"structure/{f}" for f in STRUCT_FILES] + _floor_files())


def extract_check(P: dict, base: Path | None = None) -> tuple:
    """(ok, why, record): the extract under `base` (default $FLIGHT2_SCRATCH/rehearse-algebra0607-A) holds exactly
    _extract_files (no other file anywhere under it), every learner id in kept-ids.txt and users-*.txt (cache and
    structure) is half A under reflight_loader.half with algebra0607's salt, every rows-*.npz user_id indexes its
    users list, and every floor world holds exactly its family's arrays, at the structure cache's row count.
    No id leaves this function; the record holds hashes and counts only."""
    import numpy as np
    import reflight_loader as L
    base = Path(base) if base is not None else Path(P["root"]).parent
    want = _extract_files(P)
    have = sorted(str(f.relative_to(base)) for f in base.rglob("*") if f.is_file())
    if have != want:
        return False, (f"the extract does not hold exactly the expected files (extra: {sorted(set(have) - set(want))}, "
                       f"missing: {sorted(set(want) - set(have))})"), None
    salt = L.CORPORA["algebra0607"]["salt"]
    n = {}
    for rel in want:
        if rel.endswith(".txt"):
            ids = (base / rel).read_text().splitlines()
            if not ids or any(L.half(salt, x) != "A" for x in ids):
                return False, f"{rel} holds a learner the loader's half rule puts in half B (or is empty)", None
            n[rel] = len(ids)
    try:                                             # review B1 item 1 and condition 3
        att = [json.loads(l) for l in (base / "run/integrity/attempts.ndjson").read_text().splitlines()]
        lc = json.loads((base / "run/cache/load.json").read_text())
        st = json.loads((base / "structure/structure.json").read_text())
    except Exception as e:  # noqa: BLE001
        return False, f"an extract record is unreadable ({type(e).__name__})", None
    if not att or not all(isinstance(a, dict) and a.get("job") == "load" for a in att):
        return False, "run/integrity/attempts.ndjson holds a line whose job is not the load", None
    if (lc.get("keep"), lc.get("mode"), lc.get("poison")) != ("A", "rehearse", None) or st.get("half") != "A":
        return False, "the cache's load.json is not keep A, rehearse mode, poison null, or structure.json not half A", None
    for rows, users in (("run/cache/rows-main.npz", "run/cache/users-main.txt"),
                        ("run/cache/rows-no10.npz", "run/cache/users-no10.txt"),
                        ("structure/rows-main.npz", "structure/users-main.txt")):
        with np.load(base / rows) as z:
            u = z["user_id"]
            if u.size == 0 or int(u.min()) < 0 or int(u.max()) >= n[users]:
                return False, f"{rows}: a user_id outside its users list", None
    if f"run/cache/{EXTRA_FILE}" in want:
        with np.load(base / "run/cache/rows-main.npz") as z, np.load(base / f"run/cache/{EXTRA_FILE}") as x:
            if any(len(x[k]) != len(z["user_id"]) for k in x.files):
                return False, f"{EXTRA_FILE} does not have rows-main.npz's row count", None
    with np.load(base / "structure/rows-main.npz") as z:      # the floor worlds, fitted on this structure cache
        n_struct = len(z["user_id"])
    import flight2_floor as FL
    for fam, name, _ in FL.all_worlds():
        rel = FL.world_file(fam, name, Path("floor")).as_posix()
        with np.load(base / rel) as w:
            keys = set(w.files)
            if keys != FLOOR_KEYS | ({"p_noforget"} if fam in FLOOR_NOFORGET else set()):
                return False, f"{rel} holds arrays other than a {fam} floor world's ({sorted(keys)})", None
            if any(len(w[k]) != n_struct for k in keys - {"iters"}):
                return False, f"{rel} does not have the structure cache's row count", None
    rec = {"files": {rel: {"sha256": sha(base / rel), "bytes": (base / rel).stat().st_size} for rel in want},
           "learners": n, "half_rule": "reflight_loader.half(algebra0607 salt, id) == 'A' for every id"}
    return True, f"extract: {len(want)} files, half A only ({n['run/cache/kept-ids.txt']} learners)", rec


def build_extract():
    """`--target rehearse-A --extract` (HERE only; the raw file is read): run_open's rehearsal path, then the
    structure-only half-A cache, the 26 rehearsal floor worlds on it (`flight2_floor.py --rehearse-fit`), then
    load() (the pinned flight2_loader.py in rehearse mode, half-drop path), then extract_check; writes EXTRACT_FILE
    (hashes and counts) once. Refuses if a rehearsal has already run in that folder or a floor/ or structure/
    folder is present."""
    P = paths("rehearse-A")
    if EXTRACT_FILE.exists():
        raise SystemExit(f"refused: {EXTRACT_FILE.name} exists (an extract is recorded once)")
    if any(Path(P[k]).exists() for k in ("root", "cache", "integ")):   # review B1 item 2, L6: load() runs the loader
        raise SystemExit(f"refused: {P['root']} exists; set the rehearse root aside first (--set-aside)")
    floor = Path(P["root"]).parent / "floor"         # the floor worlds are fitted here, by this call, on a
    for d in (floor, P["structure"]):                # structure cache this call builds (review condition 1)
        if Path(d).exists():
            raise SystemExit(f"refused: {d} exists; set the rehearse root aside first (--set-aside)")
    ok, why, _ = run_open("rehearse-A")
    if not ok:
        raise SystemExit(f"refused: {why}")
    if not (P["structure"] / "rows-main.npz").exists():
        r = subprocess.run([sys.executable, str(HERE / "flight2_loader.py"), "--structure", "--half", "A"], env=_env(P))
        if r.returncode != 0:
            raise SystemExit("the structure-only half-A cache failed")
    r = subprocess.run([sys.executable, str(HERE / "flight2_floor.py"), "--rehearse-fit", "--workers", "2"],
                       env=dict(os.environ, FLIGHT2_SCRATCH=str(SCR2)))      # G5's floor worlds, pinned code
    if r.returncode != 0:
        raise SystemExit("the rehearsal floor fit (flight2_floor.py --rehearse-fit) failed")
    load(P, None)
    ok, why, rec = extract_check(P)
    if not ok:
        raise SystemExit(f"refused: {why}")
    EXTRACT_FILE.write_text(json.dumps({"what": "G5's half-A extract for the rented machine (R6)", **rec,
                                        "loader_sha256": sha(ROOT / (layout.MODEL_REL + '/flight2_loader.py')),
                                        "code_sha256": code_hashes(),
                                        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=1) + "\n")
    log(why)
    return 0


def set_aside(reason: str, root: Path | None = None, ledger: Path | None = None):
    """Review B1 item 3: move the whole rehearse root (default $FLIGHT2_SCRATCH/rehearse-algebra0607-A) to
    <root>.set-aside-<utc>, outside it, and append one line in discard()'s format to out/flight2-discards.ndjson.
    rehearse-A is never cleared with --discard."""
    root = Path(root) if root is not None else Path(paths("rehearse-A")["root"]).parent
    if not root.exists():
        raise SystemExit(f"refused: {root} does not exist")
    utc = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    dst = root.with_name(f"{root.name}.set-aside-{utc}")
    root.rename(dst)
    with open(ledger or (OUTD / "flight2-discards.ndjson"), "a") as fh:
        fh.write(json.dumps({"target": "rehearse-A", "utc": utc, "reason": reason, "moved_unread": [[str(root), str(dst)]],
                             "code_sha256": code_hashes()}) + "\n")
    log("set aside", root, "->", dst)
    return dst


def verify_extract(P: dict, record: Path = EXTRACT_FILE, committed_fn=None):
    """R6 (the rented side, and before every rehearsal run): the extract record committed, taken at the code now, and
    the extract on disk passing extract_check with every file at its recorded sha256."""
    committed_fn = committed_fn or committed
    if not record.exists() or not committed_fn(record):
        return False, f"{record.name} missing or not committed unchanged"
    rec = json.loads(record.read_text())
    if rec.get("code_sha256") != code_hashes():
        return False, f"{record.name} was not taken at the current code"
    ok, why, now = extract_check(P)
    if not ok:
        return False, why
    if now["files"] != rec.get("files"):
        return False, "the extract's files differ from the recorded hashes"
    return True, why + ", at the recorded hashes"


def read_open(target: str = "halfB"):
    P = paths(target)
    ok, why, reg = run_open(target)
    if not ok:
        return False, why
    ok2, why2 = manifest_ok(P)
    if not ok2:
        return False, why2
    if P["real"]:
        ok3, why3, pinned = pins()
    else:
        ok3, why3, pinned = True, "rehearsal: jobs checked against the current code", code_hashes()
    if not ok3:
        return False, why3
    ok4, why4 = records_ok(P, pinned)
    if not ok4:
        return False, why4
    ok5, why5 = read_open_condition(target, P, reg)   # last, so its answer can only add a refusal
    if not ok5:
        return False, why5
    # code check (BLOCKING 1): the condition's EFFECTS cannot open either: everything read-open checked is
    # checked again after it ran (the manifest and every listed file re-hashed, every job record, the pins)
    p_now = pins() if P["real"] else (True, "", code_hashes())
    again = [manifest_ok(P), p_now[:2], records_ok(P, pinned),
             (p_now[2] == pinned, "the pinned code or the code check's pins changed while the condition ran")]
    bad = [w for ok_, w in again if not ok_]
    if bad:
        return False, f"read-open no longer holds after the roster read-open condition ran: {bad[0]}"
    return True, f"{why}; {why2}; {why3}; {why4}; {why5}"


def read_open_condition(target: str, P: dict, reg=None):
    """(option B): the roster amendment's read-open condition, kept in flight2_roster.py (outside G6_FILES, pinned
    in PINNED, so a change to it voids G2 and G5 and never a G6 record). read_open calls this LAST, after every other
    check has passed, so it is stricter only: it can refuse a read-open that would otherwise hold and can never open
    one that would not. It holds only when flight2_roster.read_open_condition(...) returns exactly a tuple
    (True, <str>); False, any other value or any exception refuses. It receives a deep copy of P (its changes to P
    reach nothing here), and read_open re-runs its own checks after it (its effects on files cannot open either).
    For half B it refuses until the registered roster amendment names its condition (flight2_roster: `Read-open
    condition: <code path> <function>`, pinned by the roster code check, executed from source); for the other targets
    it is vacuous until then."""
    import copy
    rt = reg.read_text() if reg is not None and Path(reg).exists() else ""
    try:
        FR14 = layout.need("flight2_roster", "flight 2's roster safeguard (G14)")
        r = FR14.read_open_condition(target, copy.deepcopy(P), ROOT, rt, REVIEWS, committed, sha, last_line)
    except BaseException as e:  # noqa: BLE001  (a condition that cannot run does not open)
        return False, f"roster read-open condition did not run ({type(e).__name__}: {str(e)[:200]})"
    if not (isinstance(r, tuple) and len(r) == 2 and r[0] is True and isinstance(r[1], str)):
        why = r[1] if isinstance(r, tuple) and len(r) == 2 and isinstance(r[1], str) else repr(r)[:200]
        return False, f"roster read-open condition: {why}"
    return True, f"roster read-open condition: {r[1]}"


def gates():
    r = run_open("halfB")
    print("RUN-OPEN:", "open" if r[0] else "shut", "-", r[1])
    q = read_open("halfB")
    print("READ-OPEN:", "open" if q[0] else "shut", "-", q[1])
    return 0 if q[0] else 3


# ---------------------------------------------------------------- run once (copied from reflight.py, flight 2's outputs)
def _attempt(P, job, status, **kw):
    RF._attempt(P, job, status, **kw)


def _lock(P, job):
    """Copied from reflight.py:_lock (flight 2's outputs())."""
    o = outputs(job, P)
    done = [p for p in o["out"] if p.exists()] + ([o["record"]] if o["record"] and o["record"].exists() else [])
    if done:
        return False
    lk = P["root"] / "locks" / (job.replace(":", "-") + ".running")
    lk.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(lk, "x") as fh:
            fh.write(str(os.getpid()))
    except FileExistsError:
        log("refused (runs once):", job, "is running")
        return False
    return True


def _unlock(P, job):
    (P["root"] / "locks" / (job.replace(":", "-") + ".running")).unlink(missing_ok=True)


def _env(P):
    return dict(os.environ, FLIGHT1_SCRATCH=str(P["cache"]), FLIGHT2_SCRATCH=str(SCR2))


def _frame():
    import preflight2 as PF
    FB = PF.flight1()
    assert Path(FB.SCR).resolve() == Path(os.environ["FLIGHT1_SCRATCH"]).resolve()
    return PF, FB


_START = {}


def _null_y(df, fam, name):
    """(y, p_true, _) of a null world. A12.2 (d): an E3-only world is resolved by (family, name) and planted on this
    frame by flight2_e3worlds; it never falls through to the registered path, which keys the seed by name alone (the
    E3-only worlds reuse the names s2001-s2005 and s3001-s3005)."""
    import flight2_floor as FL
    import flight2_e3worlds as E3W
    if fam in E3W.E3_ONLY_FAMILIES:
        seed = E3W.e3_only_seed(fam, name)
        _, R, _, _ = FL.libs()
        y, pt = E3W.planted(df, fam, seed, R)
        return y, pt, None
    seed = dict((n, s) for f, n, s in FL.all_worlds())[name]
    return FL.planted(df, fam, name, seed)


def job_e3(P, variant, fold, null=None, gap_term=GAP_FORM, stem_override=None):
    """Copied from reflight.py:job_e3: the bundle's E3 (preflight2.run_e3, unchanged) on one fold, on real outcomes or
    on a null floor world's planted outcomes (`null` = (family, name); s4.3b)."""
    import numpy as np
    PF, FB = _frame()
    KT = FB.kt()
    df, _ = FB.rows("main")
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    if null is None:
        y, stem, arms = df.correct.values, stem_override or f"e3-{variant}-f{fold}", (variant == "cur"
                                                                                       and gap_term == GAP_FORM)
    else:
        import flight2_e3worlds as E3W
        y, pt_null, _ = _null_y(df, *null)
        stem, arms = f"e3null-{null[0]}-{null[1]}-f{fold}", False
        wsha = E3W.world_sha(y, pt_null)                   # A12.2 (d): the scorer re-plants and compares
    t0 = time.time()
    out, fitted, integ = PF.run_e3(df, y, te, gap_term, arms=arms, variant=variant, cal_kw=PF.CAL_KW_A12)   # A12
    P["sealed"].mkdir(parents=True, exist_ok=True)
    if out is not None:
        if null is not None:
            out = {"rows": out["rows"], "E3": out["E3"]}
        np.savez_compressed(P["sealed"] / f"{stem}.npz", **out)
        if null is None and stem_override is None:
            (P["sealed"] / f"{stem}.json").write_text(json.dumps(fitted, indent=1, default=float))
    rec = {"job": stem, "label": "SEALED E3 FIT (" + ("planted null world" if null else "real outcomes") + ")",
           "target": P["target"], "variant": variant, "fold": fold, "world": list(null) if null else None,
           "gap_term": gap_term, "item_pool": list(PF.ITEM_POOL), "seconds": round(time.time() - t0),
           "code_sha256_start": _START.get("code"), "code_sha256": code_hashes(), "unpinned_modules": closure(),
           "gate_modules": _START.get("gate_modules"), "world_sha256": wsha if null is not None else None, **integ}
    P["integ"].mkdir(parents=True, exist_ok=True)
    (P["integ"] / f"{stem}.json").write_text(json.dumps(rec, indent=1, default=float))
    return rec


def job_e3spread(P, fold):
    """The spread's per-row arrays for E3 `cur` (s4.8): copied from estimator_spread.py:fit (which saved the filter's
    m, v, h, x and the item parameters beside preflight2.run_e3's body), on this run's cache. Its P must reproduce the
    sealed e3-cur P to 1e-9 at k = 1, or the scorer reports the spread as not computed (s4.8)."""
    import numpy as np
    PF, FB = _frame()
    import estimator as ES
    DF = FB.DFm()
    DF.set_retention("cur")
    KT = FB.kt()
    df, _ = FB.rows("main")
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    I, K, item_comp, item_mc = FB.item_meta(df)
    ob = FB.obs_from(df, df.correct.values)
    rws = np.flatnonzero(te)
    t0 = time.time()
    stem = f"e3spread-f{fold}"
    try:
        m = ES.calibrate(ob.subset(~te), item_comp, item_mc, K, log=lambda *a: None, item_pool=PF.ITEM_POOL,
                         gap_term=GAP_FORM, **PF.CAL_KW_A12)          # A12: the E3 job_e3 fits
        at = ES.Att(ob.subset(te))
        assert np.array_equal(at.ob.t, df.t.values[rws]) and np.array_equal(at.ob.l, users[rws])
        o = ES.run_filter(at, m, adf=True, decay_read=True, engine="own")
        err = None
    except Exception as e:
        err = repr(e)[:300]
    P["sealed"].mkdir(parents=True, exist_ok=True)
    rec = {"job": stem, "label": "SEALED E3 SPREAD ARRAYS (real outcomes)", "fold": fold, "error": err,
           "n_test_rows": int(len(rws)), "seconds": round(time.time() - t0)}
    if err is None:
        a, b, c, d, beta = m.items()
        it = at.i
        np.savez_compressed(P["sealed"] / f"{stem}.npz", rows=rws, P=o["P"], m=o["m"], v=o["v"], h=o["h"], x=at.x,
                            a=a[it], b=b[it], c=c[it], d=d[it], beta=np.float64(beta))
        rec["all_finite"] = bool(all(np.isfinite(o[k_]).all() for k_ in ("P", "m", "v", "h")))
    rec.update(code_sha256_start=_START.get("code"), code_sha256=code_hashes(), unpinned_modules=closure(),
               gate_modules=_START.get("gate_modules"))
    P["integ"].mkdir(parents=True, exist_ok=True)
    (P["integ"] / f"{stem}.json").write_text(json.dumps(rec, indent=1, default=float))
    return rec


def job_floorrun(P, fam, name):
    """A1.10 m8: after an H3 drop, a floor world rebuilt on the run cache and refitted (Best-LR, the floor's fit),
    sealed. Reads the run cache's non-outcome arrays only."""
    import numpy as np
    _frame()                 # G2 m9: flight 1 bound to this run's cache first, as job_e3 (not by flight2_floor.libs)
    import flight2_floor as FL
    z = np.load(P["cache"] / "rows-main.npz")
    df, Q = FL.frame_from_arrays({k: z[k] for k in FL.STRUCT_ARRAYS})
    seed = dict((n, s) for f, n, s in FL.all_worlds())[name]
    y, pt, pn = FL.planted(df, fam, name, seed)
    pred, iters = FL.fit_world(df, Q, y)
    P["sealed"].mkdir(parents=True, exist_ok=True)
    extra = {} if pn is None else {"p_noforget": pn}
    np.savez_compressed(P["sealed"] / f"floorrun-{fam}-{name}.npz", y=y, pred=pred, p_true=pt, iters=np.array(iters),
                        **extra)
    rec = {"job": f"floorrun:{fam}:{name}", "converged": bool(max(iters) < 1000), "code_sha256_start": _START.get("code"),
           "code_sha256": code_hashes(), "unpinned_modules": closure(), "gate_modules": _START.get("gate_modules")}
    P["integ"].mkdir(parents=True, exist_ok=True)
    (P["integ"] / f"floorrun-{fam}-{name}.json").write_text(json.dumps(rec, indent=1))
    return rec


def job_lr_beside(P, fold):
    """Copied from reflight.py:job_lr_beside (it calls reflight._frame, which asserts the re-flight's env)."""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    _, FB = _frame()
    KT = FB.kt()
    df, Q = FB.rows("main")
    users = df.user_id.values
    hz = json.loads((P["jobs"] / f"harness-main-Best-LR-f{fold}.json").read_text())
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    X = KT.encode(df, Q, True)
    y = df.correct.values
    m = LogisticRegression(solver="lbfgs", max_iter=LR_ITER_BESIDE, C=hz["C"]).fit(X[~te], y[~te])
    stem = f"harness-main-Best-LR-iter{LR_ITER_BESIDE}-f{fold}"
    np.save(P["jobs"] / f"{stem}.npy", m.predict_proba(X[te])[:, 1])
    it = int(m.n_iter_[0])
    r = {"fold": fold, "C": hz["C"], "n_iter": it, "converged": it < LR_ITER_BESIDE}
    (P["jobs"] / f"{stem}.json").write_text(json.dumps(r, indent=1))
    return r


def job_blrplus(P, fold):
    """Amendment 9: Best-LR+ (flight2_blrplus.job_harness_plus) on this run's cache, one fold; written beside
    the harness predictions (report only)."""
    import numpy as np
    _, FB = _frame()
    import flight2_blrplus as BP
    df, Q = FB.rows("main")
    t0 = time.time()
    p, r = BP.job_harness_plus(df, Q, int(fold))
    FB.JOBS.mkdir(parents=True, exist_ok=True)
    np.save(FB.JOBS / f"harness-main-Best-LR+-f{fold}.npy", p)
    r["seconds"] = round(time.time() - t0)
    (FB.JOBS / f"harness-main-Best-LR+-f{fold}.json").write_text(json.dumps(r, indent=1, default=float))
    return {"job": f"blrplus:{fold}", "via": "flight2_blrplus.job_harness_plus"}


def job_harness(P, model, fold):
    """Copied from reflight.py:job_flight1 (harness branch): flight1_bridge06.job_harness unchanged, in process."""
    _, FB = _frame()
    FB.JOBS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    name, r = f"harness-main-{model}-f{fold}", FB.job_harness("main", model, int(fold))
    r["seconds"] = round(time.time() - t0)
    (FB.JOBS / f"{name}.json").write_text(json.dumps(r, indent=1, default=float))
    return {"job": f"harness:{model}:{fold}", "via": "flight1_bridge06.job_harness (unchanged, in process)"}


def run_job(P, job):
    """Copied from reflight.py:run_job (flight 2's jobs)."""
    if not _lock(P, job):
        log("skip (done or running):", job)
        return 0
    _START["code"] = code_hashes()
    _attempt(P, job, "start")
    t0 = time.time()
    k = job.split(":")
    try:
        if k[0] == "harness":
            rec = job_harness(P, k[1], k[2])
        elif k[0] == "e3":
            rec = job_e3(P, k[1], int(k[2]))
        elif k[0] == "e3spread":
            rec = job_e3spread(P, int(k[1]))
        elif k[0] == "e3null":
            rec = job_e3(P, "cur", int(k[3]), null=(k[1], k[2]))
        elif k[0] == f"lr{LR_ITER_BESIDE}":
            rec = {"job": job, **job_lr_beside(P, int(k[1]))}
        elif k[0] == "floorrun":
            rec = job_floorrun(P, k[1], k[2])
        elif k[0] == "e3nogap":
            rec = job_e3(P, "cur", int(k[1]), gap_term=None, stem_override=f"e3nogap-f{k[1]}")
        elif k[0] == "blrplus":
            rec = job_blrplus(P, k[1])
        else:
            raise SystemExit(f"unknown job {job}")
        if outputs(job, P)["record"] is None:
            P["integ"].mkdir(parents=True, exist_ok=True)
            keep = {x: rec[x] for x in ("job", "via", "fold", "converged") if x in rec}   # no outcome statistic
            (P["integ"] / ("job-" + job.replace(":", "-") + ".json")).write_text(json.dumps(
                {**keep, "seconds": round(time.time() - t0), "code_sha256_start": _START["code"],
                 "code_sha256": code_hashes(), "unpinned_modules": closure(),
                 "gate_modules": _START.get("gate_modules")}, indent=1, default=float))
        _attempt(P, job, "done", seconds=round(time.time() - t0), valid=rec.get("valid"))
        return 0
    except Exception as e:
        _attempt(P, job, "crashed (no output)", error=repr(e)[:300])
        raise
    finally:
        _unlock(P, job)


# ---------------------------------------------------------------- the load, the integrity of s4.3a, pool, manifest
def load(P, reg):
    """Copied from reflight.py:load and _load: the raw file's bytes and MD5, then flight2_loader.py in a subprocess."""
    if (P["cache"] / "load.json").exists() and (P["integ"] / "load.json").exists():
        log("load done")
        return
    lk = P["root"] / "locks" / "load.running"
    lk.parent.mkdir(parents=True, exist_ok=True)
    try:
        open(lk, "x").close()
    except FileExistsError:
        raise SystemExit("refused: a load is running (locks/load.running)")
    try:
        start = code_hashes()
        sys.path.insert(0, str(ROOT))
        from shared.paths import data_path
        env_var, n_bytes, want_md5 = FILE_ID[P["corpus"]]
        if not os.environ.get(env_var):
            raise SystemExit(f"refused: set ${env_var} to the fetched, MD5-checked file")
        fp = data_path(env_var)
        h = hashlib.md5()
        with open(fp, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
        if fp.stat().st_size != n_bytes or h.hexdigest() != want_md5:
            raise SystemExit(f"refused: ${env_var} is not the registered file (bytes or MD5 differ)")
        cmd = [sys.executable, str(HERE / "flight2_loader.py"), "--corpus", P["corpus"], "--keep", P["keep"],
               "--out", str(P["cache"])]
        cmd += ["--registration", str(reg)] if P["real"] else ["--rehearse"]
        _attempt(P, "load", "start")
        t0 = time.time()
        P["logs"].mkdir(parents=True, exist_ok=True)
        with open(P["logs"] / "load.log", "a") as lf:
            r = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, env=dict(os.environ, FLIGHT2_SCRATCH=str(SCR2)))
        if r.returncode != 0:
            _attempt(P, "load", "crashed (no output)", exit=r.returncode)
            raise SystemExit(f"load failed (exit {r.returncode}); see {P['logs'] / 'load.log'}")
        lj = json.loads((P["cache"] / "load.json").read_text())
        assert lj["keep"] == P["keep"] and lj["poison"] is None and lj["pass2"]["rows_parsed"] == lj["pass1"]["kept_rows"]
        P["integ"].mkdir(parents=True, exist_ok=True)
        rec = {"job": "load", "file": {"env": env_var, "bytes": n_bytes, "md5": want_md5, "checked": True},
               "pass1": lj["pass1"], "pass2": lj["pass2"], "pass2_command": lj["pass2_command"],
               "md5": lj["rows"]["md5"], "counts": {v: lj["rows"][v] for v in ("main", "no10")},
               "extra": {k: v for k, v in (lj.get("extra") or {"built": False, "why": "not written"}).items()
                         if k in ("built", "why", "md5", "alignment", "arrays")},
               "note": "structure and counts; the H3 count is a harness criterion and is read by the scorer",
               "loader_unpinned_modules": lj.get("unpinned_modules"), "unpinned_modules": closure(),
               "seconds": round(time.time() - t0), "code_sha256_start": start, "code_sha256": code_hashes()}
        (P["integ"] / "load.json").write_text(json.dumps(rec, indent=1))
        _attempt(P, "load", "done", seconds=rec["seconds"])
    finally:
        lk.unlink(missing_ok=True)


def structure_equal(P):
    """s4.3a / A1.10 m8: with no H3 drop the run cache's non-outcome arrays must equal the structure-only cache's byte
    for byte (an integrity check; the pre-RUN-OPEN floor stands); after a drop the floor worlds are rebuilt (jobs).
    Writes integ/structure-equal.json (no outcome statistic)."""
    import numpy as np
    import flight2_floor as FL
    fp = P["integ"] / "structure-equal.json"
    if fp.exists():
        return json.loads(fp.read_text())
    z = np.load(P["cache"] / "rows-main.npz")
    s = np.load(P["structure"] / "rows-main.npz")
    drop = h3_dropped(P)
    eq = {k: bool(k in z.files and z[k].dtype == s[k].dtype and z[k].shape == s[k].shape
                  and np.array_equal(z[k], s[k], equal_nan=(k == "gap_days"))) for k in FL.STRUCT_ARRAYS}
    rec = {"h3_dropped": drop, "arrays_equal": eq, "all_equal": all(eq.values()),
           "rule": ("no H3 drop: the arrays must all be equal (else FLIGHT 2 NOT READ: INTEGRITY)" if not drop else
                    "H3 dropped rows: the floor's worlds are rebuilt on the run cache (floorrun jobs) and that reading "
                    "becomes the floor of record"), "code_sha256": code_hashes()}
    P["integ"].mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(rec, indent=1))
    return rec


def pool(P, jobs, workers):
    """Copied from reflight.py:pool (flight 2's job runner and outputs())."""
    P["logs"].mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not all(p.exists() for p in outputs(j, P)["out"])
            and not (outputs(j, P)["record"] and outputs(j, P)["record"].exists())]
    procs, t0 = [], time.time()
    while todo or procs:
        for j, p in procs:
            if p.poll() is not None:
                log("finished" if p.returncode == 0 else f"FAILED (exit {p.returncode})", j)
        procs = [(j, p) for j, p in procs if p.poll() is None]
        ready = [j for j in todo if not j.startswith(f"lr{LR_ITER_BESIDE}:")
                 or (P["jobs"] / f"harness-main-Best-LR-f{j.split(':')[1]}.json").exists()]
        while ready and len(procs) < workers:
            j = ready.pop(0)
            todo.remove(j)
            with open(P["logs"] / (j.replace(":", "-") + ".log"), "a") as lf:
                procs.append((j, subprocess.Popen(["nice", "-n", "19", sys.executable, str(HERE / "flight2.py"),
                                                   "--target", P["target"], "--job", j], env=_env(P), stdout=lf,
                                                  stderr=subprocess.STDOUT)))
            log("start", j, f"({len(todo)} queued)")
        if not ready and not procs and todo:
            raise SystemExit(f"jobs cannot start: {todo}")
        time.sleep(5)
    left = [j for j in jobs if not all(p.exists() for p in outputs(j, P)["out"])
            and not (outputs(j, P)["record"] and outputs(j, P)["record"].exists())]
    log(f"pool done in {round(time.time() - t0)} s; not done: {left}")
    return left


def write_manifest(P):
    """Copied from reflight.py:write_manifest (flight 2's labels)."""
    fp = P["manifests"] / "MANIFEST.json"
    files = []
    for rel in expected(P):
        p = P["root"] / rel
        if not p.exists():
            raise SystemExit(f"refused: {rel} missing; a manifest lists a complete set")
        files.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha(p),
                      "mtime_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(p.stat().st_mtime))})
    P["manifests"].mkdir(parents=True, exist_ok=True)
    try:
        fh = open(fp, "x")
    except FileExistsError:
        raise SystemExit("refused: MANIFEST.json exists; a manifest is written once and never overwritten")
    with fh:
        fh.write(json.dumps({"gate": GATE, "corpus": P["corpus"], "half": P["keep"],
                             "label": ("FLIGHT 2 RUN ON HELD-OUT HALF B (sealed until read-open)" if P["real"] else
                                       "REHEARSAL ON SPENT algebra0607 HALF A"),
                             "where": "per-row files stay in $FLIGHT2_SCRATCH; this manifest holds hashes only",
                             "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": files},
                            indent=1) + "\n")
    log("manifest", len(files), "files")


def lockdown(P):
    """Copied from reflight.py:lockdown (A1.7 m1: the seal is a rule plus tamper evidence)."""
    for d in (P["sealed"], P["jobs"], P["cache"], P["logs"], P["root"]):
        if d.exists():
            os.chmod(d, 0o700)


def discard(target, reason):
    """Copied from reflight.py:discard (the crash-fix rule, re-flight A1.4)."""
    P = paths(target)
    if P["result_json"].exists() and P["result_json"].stat().st_size > 0:
        raise SystemExit("refused: a reading exists; nothing is discarded after a reading")
    utc = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    moved = []
    for src in (P["root"], P["integ"], P["manifests"] / "MANIFEST.json"):
        if src.exists():
            dst = src.with_name(f"{src.name}.discarded-{utc}")
            src.rename(dst)
            moved.append([str(src), str(dst)])
    with open(OUTD / "flight2-discards.ndjson", "a") as fh:
        fh.write(json.dumps({"target": target, "utc": utc, "reason": reason, "moved_unread": moved,
                             "code_sha256": code_hashes()}) + "\n")
    log("discarded", moved)


def run(target, workers):
    P = paths(target)
    ok, why, reg = run_open(target)
    if not ok:
        raise SystemExit(f"refused: run-open is shut ({why})")
    if not (P["structure"] / "rows-main.npz").exists():
        raise SystemExit(f"refused: the structure-only cache {P['structure']} is missing (the floor's input)")
    if target == "rehearse-A":                         # R6: G5 runs from the recorded half-A extract only
        okx, whyx = verify_extract(P)
        if not okx:
            raise SystemExit(f"refused: G5 runs from the recorded extract: {whyx}")
        log("extract:", whyx)
    log("run-open:", why)
    t0 = time.time()
    load(P, reg)
    se = structure_equal(P)
    log("structure equality:", se["all_equal"], "h3 dropped", se["h3_dropped"])
    left = pool(P, job_list(P), workers)
    if left:
        raise SystemExit(f"not every job finished: {left} (a crash with no output may be re-run with --run)")
    if not (P["manifests"] / "MANIFEST.json").exists():
        write_manifest(P)
    lockdown(P)
    log(f"run complete in {round(time.time() - t0)} s")


# ---------------------------------------------------------------- H0 (G3; spent bridge06, --keep all)
def h0(workers):
    """Copied from reflight.py:h0, through flight2_loader.py: the loader with --keep all on spent bridge06 and flight
    1's harness job, unchanged, reproduce flight 1's cache byte for byte and its harness predictions bitwise, pooled
    AUCs within 1e-9 (registration s4.1 H0)."""
    import numpy as np
    root = SCR2 / "h0-bridge06-all"
    cache = root / "cache"
    if H0_FILE.exists():
        raise SystemExit(f"refused: {H0_FILE.name} exists (H0 is recorded once per harness-path code)")
    if root.exists():
        raise SystemExit(f"refused: {root} exists; H0 runs from nothing (move it aside first)")
    before = code_hashes(H0_FILES)
    cache.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(HERE / "flight2_loader.py"), "--corpus", "bridge06", "--keep", "all",
                        "--out", str(cache)], capture_output=True, text=True)
    (root / "load.log").write_text(r.stdout + r.stderr)
    if r.returncode != 0:
        raise SystemExit("H0 load failed; see " + str(root / "load.log"))
    f1rows = json.loads((F1_ORIG / "rows.json").read_text())
    md5 = {v: hashlib.md5((cache / f"rows-{v}.npz").read_bytes()).hexdigest() for v in ("main", "no10")}
    env = dict(os.environ, FLIGHT1_SCRATCH=str(cache))
    procs = []
    (cache / "jobs").mkdir(exist_ok=True)
    for m in MODELS:
        for f in FOLDS:
            while sum(p.poll() is None for p in procs) >= workers:
                time.sleep(5)
            lf = open(root / f"harness-{m}-f{f}.log", "a")
            procs.append(subprocess.Popen(["nice", "-n", "19", sys.executable, str(FB_DIR / "flight1_bridge06.py"),
                                           "--job", f"harness:main:{m}:{f}"], cwd=FB_DIR, env=env, stdout=lf,
                                          stderr=subprocess.STDOUT))
    for p in procs:
        p.wait()
    os.environ["FLIGHT1_SCRATCH"] = str(F1_ORIG)
    RH = layout.need("reflight_rehearsal", "the first re-flight's rehearsal")
    got = RH.aucs(cache)
    f1h = json.loads((FB_DIR / "out" / "harness.json").read_text())["variants"]["main"]
    bit = all(np.array_equal(np.load(cache / "jobs" / f"harness-main-{m}-f{f}.npy"),
                             np.load(F1_ORIG / "jobs" / f"harness-main-{m}-f{f}.npy")) for m in MODELS for f in FOLDS)
    within = all(got.get(m) and abs(got[m]["pooled_auc"] - f1h[m]["pooled_auc"]) <= 1e-9 for m in MODELS)
    cache_eq = md5 == {v: f1rows["md5"][v] for v in ("main", "no10")}
    after = code_hashes(H0_FILES)
    rec = {"rule": "flight 2 registration s4.1 H0 (G3); flight2.py h0(), through flight2_loader.py",
           "corpus": "kddcup2010-bridge06 (SPENT, flight 1)", "keep": "all",
           "checks": {"cache_md5_equals_flight1": cache_eq, "predictions_bitwise_flight1": bit,
                      "pooled_auc_within_1e-9": within, "code_unchanged_during_run": before == after},
           "pooled_auc": {m: got[m]["pooled_auc"] if got.get(m) else None for m in MODELS},
           "flight1_recorded": {m: f1h[m]["pooled_auc"] for m in MODELS},
           "code_sha256": after, "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rec["verdict"] = "H0: PASS" if all(rec["checks"].values()) else "H0: FAIL"
    H0_FILE.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


# ---------------------------------------------------------------- the plan
def plan(target):
    """Measured costs (registration s7): about 5.5 core-minutes per E3 fold and 6 per Best-LR world on half A's 851k
    rows; harness about 1.5 min a fit; the spread job is an E3 calibration again."""
    P = paths(target)
    jobs = job_list(P)
    per = {"harness": 90, "e3": 330, "e3spread": 330, "e3null": 330, f"lr{LR_ITER_BESIDE}": 270, "floorrun": 360,
           "e3nogap": 330, "blrplus": 600}
    scale = 957236 / 851000 if target == "halfB" else 1.0
    core_s = sum(per[j.split(":")[0]] for j in jobs) * scale
    print(json.dumps({"target": target, "jobs": len(jobs),
                      "by_kind": {k: sum(j.startswith(k + ":") for j in jobs) for k in per},
                      "core_hours": round(core_s / 3600, 1),
                      "wall_hours": {w: round(core_s / 3600 / w, 1) for w in (2, 3, 4)}}, indent=1))


# ---------------------------------------------------------------- gate self-test (mutations; temporary text only)
def gate_selftest():
    """Mutation checks of the text-level gate parts, on temporary texts and the real repo state. Nothing under
    out/sealed/, no result file and no corpus is opened."""
    out = {}
    head = _git("rev-parse", "--short=8", "HEAD")[1].strip()
    rv_added = _git("rev-parse", "--short=8", REVIEW_COMMIT)[1].strip()
    before_review = _git("rev-parse", "--short=8", f"{REVIEW_COMMIT}~1")[1].strip()
    rv = "Verdict: APPROVED WITH CONDITIONS\nConditions: 5\n"
    good_line = "Review conditions met: " + "; ".join(f"{i} {head}" for i in range(1, 6)) + "\n"
    # G1: the review's verdict and conditions
    out["G1 review APPROVED opens"] = review_ok("Verdict: APPROVED\n", "", rv_added)[0] is True
    out["G1 two verdict lines refused"] = review_ok("Verdict: APPROVED\nVerdict: APPROVED\n", "", rv_added)[0] is False
    out["G1 NOT APPROVED refused"] = review_ok("Verdict: NOT APPROVED\n", "", rv_added)[0] is False
    out["G1 conditions met opens"] = review_ok(rv, good_line, rv_added)[0] is True
    out["G1 conditions count mutated refused"] = review_ok(rv.replace("5", "6"), good_line, rv_added)[0] is False
    out["G1 no Conditions line refused"] = review_ok("Verdict: APPROVED WITH CONDITIONS\n", good_line, rv_added)[0] is False
    out["G1 condition missing refused"] = review_ok(rv, good_line.replace(f"; 5 {head}", ""), rv_added)[0] is False
    out["G1 bad commit refused"] = review_ok(rv, good_line.replace(f"5 {head}", "5 deadbeef"), rv_added)[0] is False
    out["G1 condition commit not descending from an earlier commit refused"] = review_ok(
        rv, good_line.replace(f"5 {head}", f"5 {before_review}"), rv_added)[0] is False
    out["G1 review not committed refused"] = review_ok(rv, good_line, None)[0] is False
    out["G1 open line present opens"] = open_line_ok(f"x\n{OPEN_LINE}\n")[0] is True
    out["G1 open line missing refused"] = open_line_ok("x\nHalf B may be opened: no\n")[0] is False
    out["G1 open line mutated refused"] = open_line_ok("Half B may be opened : yes\n")[0] is False
    out["G1 half-A open line refused"] = open_line_ok("Half A may be opened: yes\n")[0] is False
    # G2: the pins
    out["G2 two verdicts refused"] = pins("Verdict: CODE CHECKED\nVerdict: CODE CHECKED\n")[0] is False
    out["G2 missing pins refused"] = pins("Verdict: CODE CHECKED\n")[0] is False
    good = "Verdict: CODE CHECKED\n" + "".join(f"sha256 {p} {h}\n" for p, h in code_hashes().items())
    out["G2 matching pins open"] = pins(good)[0] is True
    out["G2 stale pin refused"] = pins(good.replace(code_hashes()[PINNED[-1]], "0" * 64))[0] is False
    out["G2 re-flight-only pins refused"] = pins("Verdict: CODE CHECKED\n" + "".join(
        f"sha256 {p} {h}\n" for p, h in code_hashes(RF.PINNED).items()))[0] is False
    # G9: the floor string
    out["G9 floor PASS at an ancestor opens"] = floor_text_ok(f"Retention floor: PASS at {head}")[0] is True
    out["G9 floor FAIL refused"] = floor_text_ok(f"Retention floor: FAIL at {head}: S")[0] is False
    out["G9 floor PASS at a non-ancestor refused"] = floor_text_ok("Retention floor: PASS at deadbeef")[0] is False
    out["G9 floor string mutated refused"] = floor_text_ok(f"Retention floor: PASS at {head} (pending)")[0] is False
    out["G9 no floor refused"] = floor_text_ok(None)[0] is False
    # G10: CAN FLY or condition 1's decision
    yt = FLIGHT_YAML.read_text()
    dec_ok = json.dumps({"id": "D9001", "decided_by": "human:david", "subject": "flight 2 scope"})
    dec_agent = json.dumps({"id": "D9002", "decided_by": "agent", "subject": "flight 2 scope"})
    dec_deleg = json.dumps({"id": "D9003", "decided_by": "agent (delegated by human:david, 2026-11-08)",
                            "subject": "fly flight 2 with memory, misconceptions, help and motivation named"})
    dec_deleg_other = json.dumps({"id": "D9004", "decided_by": "agent (delegated by human:david, 2026-11-08)",
                                  "subject": "flight 3 scope"})
    decs = "\n".join([dec_ok, dec_agent, dec_deleg, dec_deleg_other]) + "\n"
    l1 = lambda d: f"Review conditions met: 1 {head} {d}; 2 {head}; 3 {head}; 4 {head}; 5 {head}\n"  # noqa: E731
    # the texts are built from the real file in both states, so the test does not depend on which it reads now
    pat = r"(Flight 2 \(retention over weeks\)): (CAN FLY|BLOCKED BY \d+)"
    yt_blocked = re.sub(pat, r"\1: BLOCKED BY 4", yt)
    yt_fly = re.sub(pat, r"\1: CAN FLY", yt)
    out["G10 BLOCKED headline: CAN FLY does not hold"] = can_fly(yt_blocked) is False
    out["G10 CAN FLY headline opens"] = can_fly(yt_fly) is True and g10_ok("", yt_fly, decs)[0] is True
    out["G10 no computed block refused"] = can_fly(yt.split("# --- written by")[0]) is False
    out["G10 human:david decision opens"] = g10_ok(l1("D9001"), yt_blocked, decs)[0] is True
    out["G10 condition-1 id missing from the decision log refused"] = g10_ok(l1("D9999"), yt_blocked, decs)[0] is False
    out["G10 condition-1 id decided_by a bare agent refused"] = g10_ok(l1("D9002"), yt_blocked, decs)[0] is False
    out["G10 delegated naming flight 2 opens"] = g10_ok(l1("D9003"), yt_blocked, decs)[0] is True
    out["G10 delegated not naming flight 2 refused"] = g10_ok(l1("D9004"), yt_blocked, decs)[0] is False
    out["G10 no decision id refused"] = g10_ok(good_line, yt_blocked, decs)[0] is False
    # the real gates, now: run-open and read-open shut (no registration of record, no code check, no David decision)
    ro = run_open("halfB")
    out["run-open shut now"] = ro[0] is False
    out["read-open shut now"] = read_open("halfB")[0] is False
    out["loader refuses half B now"] = _loader_refuses_b()
    out.update(g678_selftest())
    out.update(a12_gate_selftest())                    # Amendment 12 part 2 and Q5 condition 4
    print(json.dumps({"gate_selftest": "PASS" if all(out.values()) else "FAIL", "checks": out,
                      "run_open_reason_now": ro[1], "g10_now_report_only": g10_ok("", yt)}, indent=1))
    return 0 if all(out.values()) else 1


def a12_gate_selftest() -> dict:
    """Amendment 12 part 2 (A12.1, A12.2 (e) revision 2) and Q5 condition 4: the G6 version-2 and acceptance
    refusals, the G7 acceptance refusals and G14 (the roster amendment), on scratch repositories, temporary files and
    the real repo state (no corpus is opened, nothing tracked is written)."""
    import inspect
    import shutil
    import tempfile
    out = {}
    SCR2.mkdir(parents=True, exist_ok=True)
    td = Path(tempfile.mkdtemp(dir=str(SCR2)))
    today = time.strftime("%Y-%m-%d", time.gmtime())
    try:
        g = lambda *a: (lambda r: (r.returncode, r.stdout))(subprocess.run(  # noqa: E731
            ["git", "-C", str(td), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", *a],
            capture_output=True, text=True))
        g("init", "-q")

        def put(path, txt, msg=None):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(txt)
            g("add", "-A")
            g("commit", "-q", "-m", msg or path.name)
            return g("rev-parse", "HEAD")[1].strip()
        dj = lambda **k: json.dumps({"date": today, "decided_by": "human:david", **k})  # noqa: E731
        # ---- G6: version 2 only
        f6 = td / "v.json"
        f6.write_text(json.dumps({"verdict": "E3 NULL RULE: PASS"}))
        out["G6 a version-1 'E3 NULL RULE: PASS' record refused"] = record_ok(f6, "E3 NULL RULE V2: PASS",
                                                                              need_committed=False)[0] is False
        f6.write_text(json.dumps({"verdict": "E3 NULL RULE V2: PASS"}))
        out["G6 a version-2 PASS record opens (form)"] = record_ok(f6, "E3 NULL RULE V2: PASS", need_committed=False)[0]
        out["G6 the real records (version 1) do not open G6 now"] = g6_ok("")[0] is False
        out["G6 the version-2 record has its own file; the version-1 records are kept"] = all(
            g6_record(c).name == f"flight2-e3null-rehearsal-v2-{c}.json" for c in G6_CORPORA)
        # ---- G6: acceptance of a version-2 FAIL (revision 2)
        led = td / "out" / "ledger" / "decisions.ndjson"
        rec = td / "out" / "flight2-e3null-rehearsal-assist17.json"
        put(led, dj(id="D9100", subject="earlier: accept assist17's version-2 FAIL, flight2-e3null-rehearsal-assist17.json"
                    " (made before the record)") + "\n")
        put(rec, json.dumps({"verdict": "E3 NULL RULE: FAIL: family all rows"}) + "\n")
        first = put(rec, json.dumps({"verdict": "E3 NULL RULE V2: FAIL: slopes paired"}) + "\n")
        name = rec.name
        decs = [dj(id="D9100", subject=f"earlier: accept assist17's version-2 FAIL, {name} (made before the record)"),
                dj(id="D9101", subject=f"accept {name} at {first[:8]} (assist17 G6 v2 FAIL)"),
                dj(id="D9102", subject=f"accept {name} at {first[:8]}", decided_by="agent"),
                dj(id="D9103", subject=f"accept {name} at {first[:8]}",
                   decided_by="agent (delegated by human:david, 2026-11-14)"),
                dj(id="D9104", subject=f"accept {name}"),
                dj(id="D9105", subject=f"accept the record at {first[:8]}"),
                dj(id="D9106", subject=f"accept {name} at {first[:8]}", date="2026-01-01")]
        put(led, "\n".join(decs) + "\n")
        dt = led.read_text()
        A = lambda did, fp=rec: g6_accepted_ok("assist17", did, fp, git=g, root=td, decisions_path=led)  # noqa
        out["G6 accepted: a human:david decision after the record, naming its file and commit, opens"] = A("D9101")[0]
        out["G6 accepted: a decision made before the record refused"] = A("D9100")[0] is False
        out["G6 accepted: an agent decision refused"] = A("D9102")[0] is False
        out["G6 accepted: a delegated decision refused"] = A("D9103")[0] is False
        out["G6 accepted: not naming the record's commit refused"] = A("D9104")[0] is False
        out["G6 accepted: not naming the record's file refused"] = A("D9105")[0] is False
        out["G6 accepted: dated before the record refused"] = A("D9106")[0] is False
        out["G6 accepted: a decision not in the log refused"] = A("D9999")[0] is False
        led.write_text(dt + dj(id="D9108", subject=f"accept {name} at {first[:8]}") + "\n")   # in the worktree only
        out["G6 accepted: an uncommitted decision refused"] = A("D9108")[0] is False
        put(led, dt.replace("(assist17 G6 v2 FAIL)", "(assist17 G6 v2 FAIL, edited)"))
        out["G6 accepted: a decision edited after it was committed refused"] = A("D9101")[0] is False
        put(led, dt)
        out["G6 accepted: restored opens"] = A("D9101")[0] is True
        rec2 = td / "out" / "flight2-e3null-rehearsal-A.json"
        f2 = put(rec2, json.dumps({"verdict": "E3 NULL RULE V2: PASS"}) + "\n")
        put(led, dt + dj(id="D9107", subject=f"accept {rec2.name} at {f2[:8]}") + "\n")
        out["G6 accepted: a version-2 PASS is not an acceptable FAIL"] = g6_accepted_ok(
            "A", "D9107", rec2, git=g, root=td, decisions_path=led)[0] is False
        put(rec, json.dumps({"verdict": "E3 NULL RULE V2: FAIL: slopes paired", "edited": 1}) + "\n")
        out["G6 accepted: a FAIL record edited after it was first committed refused"] = A("D9101")[0] is False
        # a re-run removes the superseded record and re-adds the new one; a new decision names the re-add
        g("rm", "-q", "--", str(rec.relative_to(td)))
        g("commit", "-q", "-m", "remove the superseded record")
        again = put(rec, json.dumps({"verdict": "E3 NULL RULE V2: FAIL: slopes paired", "rerun": 1}) + "\n")
        put(led, dt + dj(id="D9110", subject=f"accept {name} at {again[:8]} (re-run)") + "\n")
        out["G6 accepted: a re-run record (removed, re-added) opens with a decision naming the re-add commit"] = (
            A("D9110")[0] is True)
        out["G6 accepted: a re-run record with the superseded record's decision refused"] = A("D9101")[0] is False
        put(rec, json.dumps({"verdict": "E3 NULL RULE V2: FAIL: slopes paired", "rerun": 1, "edited": 1}) + "\n")
        out["G6 accepted: a re-run record edited after its re-add refused"] = A("D9110")[0] is False
        # ---- G7: acceptance (A12.1)
        out["G7 the real FAIL record without the line refused"] = g7_ok("")[0] is False
        real_acc = g7_ok("G7 assist17 accepted: " + G7_ACCEPTED[0] + "\n")
        out["G7 accepted: the accepted decision opens on the real state"] = real_acc[0] is True
        out["G7 accepted: a decision other than the accepted one refused"] = g7_ok(
            "G7 assist17 accepted: " + layout.history("another earlier decision") + "\n")[0] is False
        drs = DECISIONS.read_text()
        r259 = [l for l in drs.splitlines() if l.startswith('{"id": "' + G7_ACCEPTED[0] + '"')]
        out["G7 accepted: the accepted decision by an agent refused"] = len(r259) == 1 and g7_ok(
            "G7 assist17 accepted: " + G7_ACCEPTED[0] + "\n", drs.replace(r259[0], r259[0].replace('"decided_by": "human:david"',
                                                                                  '"decided_by": "agent"')))[0] is False
        out["G7 accepted: the accepted decision delegated refused"] = len(r259) == 1 and g7_ok(
            "G7 assist17 accepted: " + G7_ACCEPTED[0] + "\n", drs.replace(r259[0], r259[0].replace(
                '"decided_by": "human:david"', '"decided_by": "agent (delegated by human:david, 2026-11-09)"')))[0] is False
        out["G7 accepted: the accepted decision not in the log refused"] = g7_ok("G7 assist17 accepted: " + G7_ACCEPTED[0] + "\n",
                                                                 drs.replace(r259[0] + "\n", ""))[0] is False
        led7 = td / "led7"
        put(led7 / "prior-flight2-blr-assist17-1.json", "{}")
        r7 = td / "g7.json"
        good7 = {"verdict": G7_ACCEPTED[1], "code_sha256": code_hashes(FLOOR_FILES)}
        put(r7, json.dumps(good7))
        G7 = lambda fp=r7, files=FLOOR_FILES: g7_ok("G7 assist17 accepted: " + G7_ACCEPTED[0] + "\n", drs, fp=fp, git=g, root=td,  # noqa
                                                    ledger=led7, files=files)[0]
        out["G7 accepted: the exact FAIL, first added, after its prior, at the floor code opens (scratch repo)"] = G7()
        r7b = td / "g7b.json"
        put(r7b, json.dumps({**good7, "verdict": G7_ACCEPTED[1] + ", S"}))
        out["G7 accepted: a FAIL record with other clauses refused"] = G7(r7b) is False
        r7c = td / "g7c.json"
        put(r7c, json.dumps({**good7, "code_sha256": {**good7["code_sha256"], FLOOR_FILES[0]: "0" * 64}}))
        out["G7 accepted: a floor-path file changed since the record refused"] = G7(r7c) is False
        put(r7, json.dumps({**good7, "note": "edited"}))
        out["G7 accepted: a FAIL record edited after it was first added refused"] = G7() is False
        # ---- G7: the direct PASS is the registered form exactly (MINOR; fails on the prefix test)
        n7 = iter(range(100))                     # a fresh file per case: one version each, after its prior

        def G7p(v):
            fp_ = td / f"g7p{next(n7)}.json"
            put(fp_, json.dumps({**good7, "verdict": v}))
            return g7_ok("", drs, fp=fp_, git=g, root=td, ledger=led7)[0]
        out["G7 PASS: 'Retention floor: PASS at <commit>' opens (scratch repo)"] = G7p("Retention floor: PASS at 0000000")
        out["G7 PASS: the PASS form with trailing text refused"] = G7p(
            "Retention floor: PASS at 0000000 (FAIL on N-centring)") is False
        out["G7 PASS: 'Retention floor: PASS' with no commit refused"] = G7p("Retention floor: PASS") is False
        out["G7 PASS: 'Retention floor: PASSED at <commit>' refused"] = G7p("Retention floor: PASSED at 0000000") is False
        out["G7 PASS: the exact form still opens after those (control)"] = G7p("Retention floor: PASS at 0000000")
        # ---- G14: the order-W roster amendment and safeguards (Q5 condition 4). BLOCKING: the
        # fixture safeguards are REAL self-tests of fixture production code (a refusal guard each); G14 must open on
        # them and refuse a self-test that only returns a constant, or that never notices its guarded code disabled
        rvw = td / "reviews"
        FR14 = layout.need("flight2_roster", "flight 2's roster safeguard (G14)")
        safe = {pre: (f"code/safe{k}.py", f"st{k}", f"code/prod{k}.py", f"guard{k}")
                for k, pre in enumerate(FR14.REQUIRED)}

        def prod_src(gfn):                       # production code: refuses an unregistered job, ships a registered one
            return (f"def {gfn}(job):\n    if job != 'registered':\n        raise PermissionError('refused')\n"
                    f"    return 'shipped'\n")

        def real_src(pre, fn, gmod, gfn, checks=None, ok_expr="ok"):   # a self-test exercising the guard both ways
            names = list(FR14.REQUIRED[pre]) if checks is None else checks
            return (f"import {gmod}\n\ndef {fn}():\n    refused = False\n    try:\n"
                    f"        {gmod}.{gfn}('unregistered')\n    except PermissionError:\n        refused = True\n"
                    f"    shipped = {gmod}.{gfn}('registered') == 'shipped'\n    ok = refused and shipped\n"
                    f"    return {{'pass': {ok_expr}, 'checks': {{c: ok for c in {names!r}}}}}\n")

        def const_src(fn, checks, ok=True):      # the old fixture: a constant, touching no production code
            return f"def {fn}():\n    return {{'pass': {ok}, 'checks': {dict(checks)!r}}}\n"

        def ignore_src(pre, fn, gmod, gfn):      # calls its guard but ignores what it does: still a constant
            return (f"import {gmod}\n\ndef {fn}():\n    try:\n        {gmod}.{gfn}('registered')\n"
                    f"    except Exception:\n        pass\n"
                    f"    return {{'pass': True, 'checks': {{c: True for c in {list(FR14.REQUIRED[pre])!r}}}}}\n")
        for pre, (rel, fn, grel, gfn) in safe.items():
            put(td / grel, prod_src(gfn))
            put(td / rel, real_src(pre, fn, Path(grel).stem, gfn))
        put(td / "code/cond.py", "def cond(target, P):\n    return (False, 'secondaries not finished') if "
            "P.get('block') else (True, 'secondary manifest present')\n")       # the read-open condition
        amend = ("Roster amendment: REGISTERED\n" + "".join(f"{k} {v[0]} {v[1]} {v[2]}:{v[3]}\n" for k, v in safe.items())
                 + "Read-open condition: code/cond.py cond\n")
        stem = "2026-12-01-flight2-roster-amendment"
        put(rvw / f"{stem}.md", amend)
        put(rvw / f"{stem}-review.md", "Verdict: APPROVED\n")
        pins_extra = []                          # helpers a case adds; the code check pins them too
        cc_good = lambda: "Verdict: CODE CHECKED\n" + "".join(  # noqa: E731
            f"sha256 {f} {sha(td / f)}\n" for f in [x for v in safe.values() for x in (v[0], v[2])] + ["code/cond.py"]
            + pins_extra)
        put(rvw / f"{stem}-code-check.md", cc_good())
        line = f"{ROSTER_LINE} reviews/{stem}.md\n"
        Rk = lambda txt=line, cf=lambda p: True: roster_ok(txt, rvw, cf, td)[0]  # noqa: E731

        def Rset(rel, src):                      # replace one fixture file, re-pin it, run G14
            put(td / rel, src)
            put(rvw / f"{stem}-code-check.md", cc_good())
            return Rk()
        pre1, (rel1, fn1, grel1, gfn1) = next(iter(safe.items()))
        gmod1 = Path(grel1).stem
        out["G14 a registered, reviewed, code-checked amendment whose real safeguards pass when run opens"] = Rk() is True
        out["G14 no roster line refused"] = Rk("") is False
        out["G14 the real state refused now"] = roster_ok("")[0] is False
        out["G14 a DRAFT named refused"] = Rk(f"{ROSTER_LINE} reviews/{stem}-DRAFT.md\n") is False
        out["G14 an uncommitted amendment refused"] = Rk(cf=lambda p: p.name != f"{stem}.md") is False
        out["G14 an uncommitted safeguard file refused"] = Rk(cf=lambda p: p.name != "safe2.py") is False
        out["G14 an uncommitted guarded production file refused"] = Rk(cf=lambda p: p.name != "prod2.py") is False
        put(rvw / f"{stem}-review.md", "Verdict: NOT APPROVED\n")
        out["G14 a review NOT APPROVED refused"] = Rk() is False
        put(rvw / f"{stem}-review.md", "Verdict: APPROVED WITH CONDITIONS: 2\n")
        out["G14 a review APPROVED WITH CONDITIONS opens"] = Rk() is True
        put(rvw / f"{stem}-code-check.md", cc_good().replace("Verdict: CODE CHECKED", "Verdict: NOT CHECKED"))
        out["G14 a code check NOT CHECKED refused"] = Rk() is False
        put(rvw / f"{stem}-code-check.md", "".join(l + "\n" for l in cc_good().splitlines() if "safe3.py" not in l))
        out["G14 a safeguard file the code check does not pin refused"] = Rk() is False
        put(rvw / f"{stem}-code-check.md", "".join(l + "\n" for l in cc_good().splitlines() if "prod3.py" not in l))
        out["G14 a guarded production file the code check does not pin refused"] = Rk() is False
        put(rvw / f"{stem}-code-check.md", cc_good())
        put(td / rel1, real_src(pre1, fn1, gmod1, gfn1) + "# changed\n")
        out["G14 a safeguard file changed since the code check refused"] = Rk() is False
        put(rvw / f"{stem}-code-check.md", cc_good())
        put(td / grel1, prod_src(gfn1) + "# changed\n")
        out["G14 a guarded production file changed since the code check refused"] = Rk() is False
        out["G14 re-checked opens"] = Rset(grel1, prod_src(gfn1)) is True
        # BLOCKING: constants and nominal self-tests never open (each of these opened, or could, before)
        out["G14 a constant self-test (pass and every check True, no production code run) refused"] = Rset(
            rel1, const_src(fn1, {c: True for c in FR14.REQUIRED[pre1]})) is False
        out["G14 a self-test that runs its guard but ignores what it does refused (planted failure not detected)"] = (
            Rset(rel1, ignore_src(pre1, fn1, gmod1, gfn1)) is False)
        out["G14 a real self-test reporting pass as a constant True refused (planted failure not detected)"] = Rset(
            rel1, real_src(pre1, fn1, gmod1, gfn1, ok_expr="True").replace("{c: ok for c", "{c: True for c")) is False
        out["G14 the planted failure is G14's own: the real self-test, restored, opens"] = Rset(
            rel1, real_src(pre1, fn1, gmod1, gfn1)) is True
        put(rvw / f"{stem}.md", amend.replace(f" {grel1}:{gfn1}\n", "\n", 1))
        out["G14 a safeguard line naming no guarded production function refused"] = Rk() is False
        put(rvw / f"{stem}.md", amend.replace(f" {grel1}:{gfn1}\n", f" {grel1}:nosuchguard\n", 1))
        out["G14 a guarded function its module lacks refused"] = Rk() is False
        put(td / "code/unused.py", "def other(job):\n    return 'shipped'\n")
        put(rvw / f"{stem}-code-check.md", cc_good() + f"sha256 code/unused.py {sha(td / 'code/unused.py')}\n")
        put(rvw / f"{stem}.md", amend.replace(f" {grel1}:{gfn1}\n", f" {grel1}:{gfn1} code/unused.py:other\n", 1))
        out["G14 a guarded function the self-test never runs refused (not exercised)"] = Rk() is False
        put(rvw / f"{stem}.md", amend)
        put(rvw / f"{stem}-code-check.md", cc_good())
        inmod = (prod_src(gfn1) + "\n" + real_src(pre1, fn1, gmod1, gfn1).replace(f"import {gmod1}\n", "")
                 .replace(f"{gmod1}.{gfn1}", gfn1))
        put(rvw / f"{stem}.md", amend.replace(f" {grel1}:{gfn1}\n", f" {rel1}:{gfn1}\n", 1))
        out["G14 a guard inside the self-test's own module, planted there, opens"] = Rset(rel1, inmod) is True
        out["G14 ... and its constant twin in the same module refused"] = Rset(
            rel1, prod_src(gfn1) + "\n" + const_src(fn1, {c: True for c in FR14.REQUIRED[pre1]})) is False
        put(rvw / f"{stem}.md", amend)
        out["G14 restored opens (separate production module)"] = Rset(rel1, real_src(pre1, fn1, gmod1, gfn1)) is True
        out["G14 a safeguard whose self-test fails a check refused"] = Rset(rel1, real_src(
            pre1, fn1, gmod1, gfn1).replace("{c: ok for c in", "{c: (ok and c != " + repr(FR14.REQUIRED[pre1][0])
                                            + ") for c in")) is False
        out["G14 a self-test that does not exercise a required behaviour refused"] = Rset(
            rel1, real_src(pre1, fn1, gmod1, gfn1, checks=list(FR14.REQUIRED[pre1][1:]))) is False
        out["G14 a safeguard whose self-test reports pass False refused"] = Rset(
            rel1, real_src(pre1, fn1, gmod1, gfn1, ok_expr="False")) is False
        out["G14 a safeguard whose self-test raises refused"] = Rset(
            rel1, f"def {fn1}():\n    raise RuntimeError('broken')\n") is False
        Rset(rel1, real_src(pre1, fn1, gmod1, gfn1))
        put(rvw / f"{stem}.md", amend.replace(f" {fn1} ", " nosuchfn ", 1))
        out["G14 a safeguard naming a function its module lacks refused"] = Rk() is False
        put(rvw / f"{stem}.md", amend.replace("safeguard 4:", "safeguard 5:"))
        out["G14 an amendment missing a safeguard line refused"] = Rk() is False
        put(rvw / f"{stem}.md", amend + "Roster amendment: REGISTERED\n")
        out["G14 two REGISTERED lines refused"] = Rk() is False
        put(rvw / f"{stem}.md", amend)
        out["G14 restored opens"] = Rk() is True
        # code check (G14 stale imported code): a helper the code check pins runs from its file as pinned, never
        # from an earlier import still in sys.modules, nor from a bytecode cache (each opened on the old gate)
        import importlib
        import importlib.util as ilu
        with_helper = lambda h: real_src(pre1, fn1, gmod1, gfn1).replace(  # noqa: E731
            "    ok = refused and shipped\n", f"    import {h}\n    ok = refused and shipped and {h}.ok()\n")
        put(td / "code/helper.py", "def ok():\n    return 1 == 1\n")
        sp_ = ilu.spec_from_file_location("helper", str(td / "code/helper.py"))
        hm_ = ilu.module_from_spec(sp_)
        sp_.loader.exec_module(hm_)
        sys.modules["helper"] = hm_                                    # an earlier import of the old file
        put(td / "code/helper.py", "def ok():\n    return 1 == 2\n")   # the file now: the safeguard must fail
        pins_extra[:] = ["code/helper.py"]
        out["G14 a stale helper module in sys.modules does not stand in for its pinned file (refused)"] = Rset(
            rel1, with_helper("helper")) is False
        out["G14 ... and the earlier import is put back afterwards"] = sys.modules.get("helper") is hm_
        sys.modules.pop("helper", None)
        h2 = td / "code/helper2.py"
        put(h2, "def ok():\n    return 1 == 1\n")
        sys.path.insert(0, str(td / "code"))
        try:
            importlib.invalidate_caches()
            importlib.import_module("helper2")                         # leaves a bytecode cache of the old file
        finally:
            sys.path.remove(str(td / "code"))
            sys.modules.pop("helper2", None)
        st_ = h2.stat()
        put(h2, "def ok():\n    return 1 == 2\n")                    # same size, and the same mtime below
        os.utime(h2, ns=(st_.st_atime_ns, st_.st_mtime_ns))
        out["G14 (precondition) a bytecode cache of the old helper2 that Python would accept exists"] = (
            Path(ilu.cache_from_source(str(h2))).exists() and h2.stat().st_size == st_.st_size)
        pins_extra[:] = ["code/helper2.py"]
        out["G14 a stale bytecode cache does not stand in for its pinned source file (refused)"] = Rset(
            rel1, with_helper("helper2")) is False
        pins_extra[:] = []
        out["G14 restored opens (after the helper cases)"] = Rset(rel1, real_src(pre1, fn1, gmod1, gfn1)) is True
        # code check (BLOCKING 2): a roster cannot pass with the read-open condition vacuous
        put(rvw / f"{stem}.md", amend.replace("Read-open condition: code/cond.py cond\n", ""))
        out["G14 an amendment naming no read-open condition refused"] = Rk() is False
        put(rvw / f"{stem}.md", amend + "Read-open condition: code/cond.py cond\n")
        out["G14 an amendment naming two read-open conditions refused"] = Rk() is False
        put(rvw / f"{stem}.md", amend)
        put(rvw / f"{stem}-code-check.md", "".join(l + "\n" for l in cc_good().splitlines() if "cond.py" not in l))
        out["G14 a read-open condition the code check does not pin refused"] = Rk() is False
        put(rvw / f"{stem}-code-check.md", cc_good())
        out["G14 restored opens (with its read-open condition)"] = Rk() is True
        RC = lambda tgt, P_: FR14.read_open_condition(tgt, P_, td, line, rvw, lambda p_: True, sha, last_line)  # noqa
        out["read-open condition: the registered amendment's condition holds when it holds"] = RC("halfB", {}) == (
            True, "secondary manifest present")
        out["read-open condition: the registered amendment's condition refuses when it refuses"] = (
            RC("halfB", {"block": 1})[0] is False)
        put(td / "code/cond.py", "def cond(target, P):\n    return True, 'changed'\n")
        out["read-open condition: a condition file changed since the code check refuses"] = RC("halfB", {})[0] is False
        put(rvw / f"{stem}-code-check.md", cc_good())
        out["read-open condition: re-checked, it runs"] = RC("halfB", {}) == (True, "changed")
        out["read-open condition: no roster amendment registered refuses half B"] = FR14.read_open_condition(
            "halfB", {}, td, "", rvw, lambda p_: True, sha, last_line)[0] is False
        out["G14 leaves no planted module behind"] = all(sys.modules.get(Path(v[2]).stem) is None for v in safe.values())
        out["G14's file is pinned and outside G6_FILES"] = ((layout.MODEL_REL + '/flight2_roster.py') in PINNED
                                                           and (layout.MODEL_REL + '/flight2_roster.py')
                                                           not in G6_FILES)
        # run_open reaches G14 last: every other gate forced open, run_open still refuses on G14 alone
        names = ("find_one", "committed", "open_line_ok", "review_ok", "pins", "h0_ok", "g4_ok", "fullpath_ok",
                 "g6_ok", "g7_ok", "g8_ok", "g9_ok", "g10_ok", "_added")
        saved = {k: globals()[k] for k in names}
        regf = td / "reg.md"
        regf.write_text("x\n")
        try:
            globals().update(find_one=lambda *a, **k: (regf, "found"), committed=lambda p: True,
                             _added=lambda p: "x", pins=lambda *a, **k: (True, "t", {}),
                             **{k: (lambda *a, **kw: (True, "t")) for k in names if k not in (
                                 "find_one", "committed", "_added", "pins")})
            ro = run_open("halfB")
            out["run_open: every other gate open, G14 refuses (no roster amendment)"] = (
                ro[0] is False and ro[1].startswith("G14: "))
            saved_r = globals()["roster_ok"]
            globals()["roster_ok"] = lambda *a, **k: (True, "t")
            try:
                out["run_open: G14 open too, run_open opens (the forced mock)"] = run_open("halfB")[0] is True
            finally:
                globals()["roster_ok"] = saved_r
        finally:
            globals().update(saved)
        # ---- (option B): read_open's roster condition is stricter only and vacuous by default
        names_ro = ("run_open", "manifest_ok", "records_ok")
        saved_ro = {k: globals()[k] for k in names_ro}
        saved_cond = FR14.read_open_condition
        try:
            out["read-open condition: with no roster amendment, vacuous for the rehearsal and refusing half B"] = (
                FR14.read_open_condition("rehearse-A", {}, ROOT)[0] is True
                and FR14.read_open_condition("halfB", {}, ROOT)[0] is False)
            globals().update(run_open=lambda *a, **k: (True, "t", None), manifest_ok=lambda *a, **k: (True, "t"),
                             records_ok=lambda *a, **k: (True, "t"))
            ro_def = read_open("rehearse-A")
            out["read-open condition: every other check forced open, the vacuous default opens"] = ro_def[0] is True
            for lbl, fn in (("a planted False condition", lambda *a, **k: (False, "planted refusal")),
                            ("a condition that raises", lambda *a, **k: 1 / 0),
                            ("a truthy non-True value", lambda *a, **k: (1, "x")),
                            ("a bare True (not a tuple)", lambda *a, **k: True)):
                FR14.read_open_condition = fn
                out[f"read-open condition: {lbl} refuses read_open"] = read_open("rehearse-A")[0] is False
            FR14.read_open_condition = lambda *a, **k: (False, "planted refusal")
            out["read-open condition: the refusal names the planted reason"] = (
                "planted refusal" in read_open("rehearse-A")[1])
            st_ = {"m": True}                    # code check (BLOCKING 1): effects cannot open either

            def flips(*a, **k):
                st_["m"] = False
                return True, "fine, but changed what manifest_ok reads"
            globals()["manifest_ok"] = lambda *a, **k: (st_["m"], "manifest as read")
            FR14.read_open_condition = flips
            out["read-open condition: a condition whose effects break an earlier check refuses read_open"] = (
                read_open("rehearse-A")[0] is False)
            seen = {}
            globals()["manifest_ok"] = lambda *a, **k: (True, "t")
            globals()["records_ok"] = lambda P_, pin: (seen.setdefault("integ", P_["integ"]) == P_["integ"], "t")

            def mutates(target, P_, *a, **k):
                P_["integ"] = Path("/nonexistent")
                return True, "mutated its P"
            FR14.read_open_condition = mutates
            out["read-open condition: it gets a copy of the paths (its changes to P reach nothing)"] = (
                read_open("rehearse-A")[0] is True)
            globals()["records_ok"] = lambda *a, **k: (True, "t")
            FR14.read_open_condition = lambda *a, **k: (True, "always")
            for nm in names_ro:                      # stricter only: a True condition never opens a failing check
                globals()[nm] = (lambda *a, **k: (False, "base shut", None)) if nm == "run_open" else (
                    lambda *a, **k: (False, "base shut"))
                out[f"read-open condition: True cannot open read_open when {nm} refuses"] = (
                    read_open("rehearse-A")[0] is False)
                globals()[nm] = ((lambda *a, **k: (True, "t", None)) if nm == "run_open"   # forced open again
                                 else (lambda *a, **k: (True, "t")))
        finally:
            FR14.read_open_condition = saved_cond
            globals().update(saved_ro)
        src_ro = inspect.getsource(read_open)
        out["read-open condition: asked last in read_open"] = (
            src_ro.index("read_open_condition(") > src_ro.index("records_ok(P, pinned)"))
        out["read-open condition: the real read-open stays shut before it is asked (run_open refuses first)"] = (
            read_open("halfB")[0] is False and "roster read-open condition" not in read_open("halfB")[1])
        out["diag/g6_slopes_offset.py is pinned"] = (layout.MODEL_REL + '/diag/g6_slopes_offset.py') in PINNED
        out["run_open lists G14, last"] = '("G14", lambda: roster_ok(rt))]' in inspect.getsource(_gates)    # run_open -> _gates
        out["run_open passes the registration to G7"] = '("G7", lambda: g7_ok(rt))' in inspect.getsource(_gates)
        out["G6 corpora jobs: 35 worlds, 175 fits"] = (len(e3_null_worlds()) == 35 and
                                                      sum(j.startswith("e3null:") for j in job_list()) == 175)
        out["G6_FILES carries flight2_e3worlds.py; PINNED carries it"] = (
            (layout.MODEL_REL + '/flight2_e3worlds.py') in G6_FILES
            and (layout.MODEL_REL + '/flight2_e3worlds.py') in PINNED)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    return out


def g678_selftest() -> dict:
    """G2 n4 and N1: prior_first by version, at_code on G6 and G7, G8's record_ok, the g6 cache refusals and the
    g6 job refusal, on scratch repositories and temporary files (no corpus is opened, nothing tracked is written)."""
    import shutil
    import tempfile
    out = {}
    SCR2.mkdir(parents=True, exist_ok=True)
    td = Path(tempfile.mkdtemp(dir=str(SCR2)))
    try:
        g = lambda *a: (lambda r: (r.returncode, r.stdout))(subprocess.run(  # noqa: E731
            ["git", "-C", str(td), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", *a],
            capture_output=True, text=True))
        g("init", "-q")
        led = td / "ledger"
        led.mkdir()
        rec = td / "flight2-e3null-rehearsal-A.json"

        def put(path, txt):
            path.write_text(txt)
            g("add", "-A")
            g("commit", "-q", "-m", path.name)
        pf = lambda: prior_first(rec, g6_prior_glob("A"), git=g, root=td, ledger=led)[0]  # noqa: E731
        put(led / "prior-flight2-e3null-rehearsal-A-1.json", "{}")
        put(rec, "1")
        out["n4 prior_first: prior then record opens"] = pf() is True
        put(rec, "2")
        out["n4 prior_first: record re-written with no fresh prior refused"] = pf() is False
        put(led / "prior-flight2-e3null-rehearsal-bridge06-1.json", "{}")
        put(rec, "3")
        out["n4 prior_first: another corpus's prior does not count"] = pf() is False
        put(led / "prior-flight2-e3null-rehearsal-A-2.json", "{}")
        put(rec, "4")
        out["n4 prior_first: fresh prior then new version opens"] = pf() is True
        for name, files in (("G6", G6_FILES), ("G7", FLOOR_FILES)):
            fp = td / f"{name}.json"
            now = code_hashes(files)
            fp.write_text(json.dumps({"code_sha256": now}))
            okn = at_code(fp, files)[0]
            fp.write_text(json.dumps({"code_sha256": {**now, files[0]: "0" * 64}}))
            out[f"n4 at_code on {name}: current opens, stale refused"] = okn is True and at_code(fp, files)[0] is False
        sys.path.insert(0, str(HERE / "traces"))
        import untested_spread_flight2 as U
        good = {"mechanism": "spacing", "null": U.NULLS9["spacing"], "arm": U.ARMS["spacing"],
                "setting": U.BUNDLE_SETTING, "flight": U.FLIGHT, "proxies": U.proxies_of(U.FLIGHT), "seeds": [0, 1],
                "n": U.N, "code_sha256": U.code_sha256()}
        bad = [U.record_ok({**good, k: v}, "spacing")[0] for k, v in (("arm", "SP_G2=0.0"), ("n", 400), ("seeds", [0]),
                                                                       ("setting", ""))]
        out["n4 G8 record_ok: the runner's fields open; arm, N, seeds, setting and mechanism refused"] = (
            U.record_ok(good, "spacing")[0] is True and not any(bad) and U.record_ok(good, "summer-break")[0] is False)

        def refused(c, cache):
            old = os.environ.get("FLIGHT2_ASSIST17_CACHE")
            os.environ["FLIGHT2_ASSIST17_CACHE"] = str(cache)
            try:
                g6_cache(c)
                return False
            except SystemExit as e:
                return str(e).startswith("REFUSED")
            finally:
                if old is None:
                    os.environ.pop("FLIGHT2_ASSIST17_CACHE", None)
                else:
                    os.environ["FLIGHT2_ASSIST17_CACHE"] = old
        hb = SCR2 / "algebra0607-B" / "cache"
        out["N1 g6 assist17 refuses a cache under half B's folder"] = refused("assist17", hb)
        c1 = td / "c-halfB"
        c1.mkdir()
        (c1 / "load.json").write_text(json.dumps({"corpus": "algebra0607", "keep": "B"}))
        out["N1 g6 assist17 refuses a cache whose load.json names half B"] = refused("assist17", c1)
        c2 = td / "c-none"
        c2.mkdir()
        out["N1 g6 assist17 refuses a cache with no load.json naming assist17"] = refused("assist17", c2)
        c3 = td / "c-a17"
        c3.mkdir()
        (c3 / "load.json").write_text(json.dumps({"corpus": "assist17 (spent)"}))
        out["r1 g6 assist17 refuses a cache naming assist17 whose arrays are not the committed build"] = refused(
            "assist17", c3)
        real = SCR2 / "assist17" / "cache"
        if (real / "rows-main.npz").exists():
            out["N1/r1 g6 assist17 accepts the committed build's cache"] = not refused("assist17", real)
        out["N1 a g6 target refuses every job but e3null"] = all(
            not job_allowed(f"g6-{c}", j) for c in G6_CORPORA for j in ("e3:cur:0", "harness:Best-LR:0",
                                                                         "e3spread:0", "lr5000:0", "floorrun:plain:s1001"))
        out["N1 a g6 target runs e3null jobs; halfB's jobs unaffected"] = job_allowed("g6-A", "e3null:plain:s1001:0") \
            and job_allowed("halfB", "e3:cur:0")
        out["N1 g6 jobs live under the g6 root, not the cache"] = paths("g6-bridge06")["jobs"] == SCR2 / "g6-bridge06" / "jobs"
    finally:
        shutil.rmtree(td, ignore_errors=True)
    return out


def _loader_refuses_b():
    import flight2_loader as FL2
    try:
        FL2.gate("algebra0607", "B", False, str(REVIEWS / "2026-11-07-flight2-registration-DRAFT.md"))
    except SystemExit as e:
        return str(e).startswith("REFUSED")
    return False


def closure_selftest():
    """The re-flight's 18:35 lesson: the modules a dry E3 job and the scorer load are all in PINNED. Imports only
    (preflight2, estimator and the scorer's libraries) against spent half A's cache; no fit, no file opened."""
    os.environ["FLIGHT1_SCRATCH"] = str(layout.scratch("reflight/algebra0607-A/cache"))
    PF, FB = _frame()
    import estimator, flight2_floor, flight2_loader, score_flight2  # noqa: F401,E401
    score_flight2.setup(Path(os.environ["FLIGHT1_SCRATCH"]))
    FL = flight2_floor
    FL.libs()
    DF = FB.DFm()
    DF.set_retention("cur")
    import e3_core  # noqa: F401  (run_e3's lazy import)
    import scipy.stats  # noqa: F401
    import flight2_relearning  # noqa: F401
    c = closure()
    print(json.dumps({"closure_selftest": "PASS" if c == [] else "FAIL", "unpinned": c}, indent=1))
    return 0 if c == [] else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", choices=TARGETS)
    ap.add_argument("--gates", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--job")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--h0", action="store_true")
    ap.add_argument("--g6", choices=G6_CORPORA)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--gate-selftest", action="store_true")
    ap.add_argument("--closure-selftest", action="store_true")
    ap.add_argument("--discard", metavar="REASON")
    ap.add_argument("--extract", action="store_true")          # R6 (here only): G5's half-A extract
    ap.add_argument("--verify-extract", action="store_true")   # R6 (the rented side)
    ap.add_argument("--gate-modules", action="store_true")     # R5: the gate-path probe
    ap.add_argument("--set-aside", metavar="REASON")           # review B1 item 3: rehearse-A's only clearing route
    a = ap.parse_args()
    if a.gate_modules:
        return gate_probe()
    if a.gate_selftest:
        return gate_selftest()
    if a.closure_selftest:
        return closure_selftest()
    if a.h0:
        return h0(a.workers)
    if a.g6:
        return g6(a.g6, a.workers)
    if a.gates:
        return gates()
    if not a.target:
        ap.error("--target is required")
    if a.discard:
        if a.target == "rehearse-A":                   # review B1 item 3
            ap.error("rehearse-A is not discarded: use --target rehearse-A --set-aside REASON")
        return discard(a.target, a.discard)
    if a.set_aside:
        if a.target != "rehearse-A":
            ap.error("--set-aside takes --target rehearse-A")
        set_aside(a.set_aside)
        return 0
    if a.extract or a.verify_extract:
        if a.target != "rehearse-A":
            ap.error("--extract and --verify-extract take --target rehearse-A")
        if a.extract:
            return build_extract()
        ok, why = verify_extract(paths("rehearse-A"))
        print("EXTRACT:", "verified" if ok else "REFUSED", "-", why)
        return 0 if ok else 3
    if a.plan:
        return plan(a.target)
    if a.job:
        if not job_allowed(a.target, a.job):
            raise SystemExit(f"REFUSED: a {a.target} target runs e3null jobs only (G2 N1)")
        P = paths(a.target)
        before = _repo_modules()                     # R5: what this job's gate path adds to the process
        if not run_open(a.target)[0]:
            raise SystemExit("refused: run-open is shut")
        _START["gate_modules"] = sorted(_repo_modules() - before)
        if Path(os.environ.get("FLIGHT1_SCRATCH", "")).resolve() != P["cache"].resolve():
            raise SystemExit("refused: a job runs with FLIGHT1_SCRATCH set to the run's cache (start it with --run)")
        return run_job(P, a.job)
    if a.run:
        return run(a.target, a.workers)
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
