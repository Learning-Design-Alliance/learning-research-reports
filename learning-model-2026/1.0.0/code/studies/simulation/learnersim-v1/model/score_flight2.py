"""Scorer of flight 2 (`retention-weeks`) on KDD Cup Algebra I 2006-07 half B (registration
reviews/<date>-flight2-registration.md s4-s6 and Amendment 1; the draft is reviews/2026-11-07-flight2-registration-
DRAFT.md). Retention leads: the verdict is retention's (s4.2), next answers and false mastery are secondary suffixes
(s4.7, A1.4), and the disclosures of A1.2 (E3 bias-corrected), A1.3 (PASS wording, m50), m6 (the real C note), m7
(the U floor) and s4.8 (the state-estimator spread) ride beside or after it in A1.11's order.

It opens a sealed file only through `_sealed()`, which refuses unless, at every call, `flight2.read_open()` holds (every
gate re-run), and the RUN-OPEN record, the manifest read_open checked and the file's own listed sha256 hold.
The reading is run
once, in two steps (G13, the re-flight's pattern): `--placeholder` creates out/flight2-RESULT.json
exclusively, EMPTY, before anything sealed is opened, and the main session commits it with a note saying so; `--read`
then refuses unless that file is committed and still empty, computes integrity first, then the harness alone (a failure
stops the reading), then validity, then the floor strings (the Best-LR floor of record, E3's null rule), and only then
any real T.

Every statistic comes from flight 1's functions (flight1_bridge06: rows, sets, kt, DFm, next_answer_verdict,
retention_steps, prediction_region, stat, summarise, ctx_for; dry_flight: auc, calib, learner_boot, false_mastery), the
pre-flight scorer's (score_preflight2: strata_masks, _fill, _c7), the re-flight scorer's (score_reflight: setup,
harness_check for the flight-1 self-test, floor_reading for the re-flight self-test, rename, GERVET_KDD, H2_MIN,
H3_MAX_SHARE, C12, B_FM), the floor rehearsals' (reflight_floor_v3_longbins.contexts and judge,
reflight_floor_v3_rehearsal.summ and pooled), flight2_floor's worlds and flight2_relearning's offsets. Lines copied
rather than called are marked "copied from <file>:<function>". estimator_spread.py is NOT imported (it rebinds
$FLIGHT1_SCRATCH at import): its P_k formula and K_GRID are copied, marked.

Amendment 2 (A2.3-A2.7): the secondary S-H1 and the tertiary readouts (T-S4, T-G, T-E, T-P, T-A) come from
flight2_secondary.py, after the retention clauses are decided; they add two suffixes after the spread's, never change
the verdict, and read the loader's side file (rows-extra.npz) through `extra()`, read-open only.

Strings are computed in flight 1's wording and, at the very end, renamed ("FLIGHT 1 " -> "FLIGHT 2 ", "FLIGHT 1:" ->
"FLIGHT 2:") and mapped with A1.9's fixed reading-word map (`rename2`).

DATA: algebra0607 half B (`kddcup2010-algebra0607`; DataShop ds4524 terms, research use, no redistribution; HELD OUT)
through flight 2's run cache and sealed fits in $FLIGHT2_SCRATCH, read-open only; nothing here has read a half-B
outcome. The self-tests read SPENT data only: flight 1's stored bridge06 outputs ($FLIGHT1_SCRATCH, `kddcup2010-bridge06`,
) and the re-flight's spent half-A run, its sealed fits and the estimator-spread fits (working copy).
Per-row values never leave scratch; out/ gets aggregates only.

    python3 score_flight2.py --placeholder        # read-open only: create out/flight2-RESULT.json, empty (then commit it)
    python3 score_flight2.py --read               # read-open only, once: the reading
    python3 score_flight2.py --rehearse           # G5: the full path on the spent half-A rehearsal run (scratch only)
    python3 score_flight2.py --selftest-flight1   # flight 1's stored strings through this scorer's path, before rename
    python3 score_flight2.py --selftest-reflight  # the re-flight's recorded floor and retention blocks on spent half A
    python3 score_flight2.py --selftest-rename    # A1.9's map on every string form
    python3 score_flight2.py --selftest-units     # M2, m7, m6, A1.4, A1.3, m1 (10,000 pairs), GRAMMAR, compose_flight2
    python3 score_flight2.py --selftest-spent     # the spread, the relearning offsets and the dose read on spent half A
    python3 score_flight2.py --selftest-dry       # reading() end to end on a FIXTURE (spent half A, stand-ins), form only
    python3 score_flight2.py --selftest-secondary # Amendment 2: S-H1 and the tertiary readouts on spent half A
    python3 score_flight2.py --selftest-errors    # and Amendment 9 (M1): every report-only part raising,
                                                  # in turn and then all at once in a whole reading(); each reads
                                                  # NOT READ (error: <type>) where it sits, the retention string unchanged

AMENDMENT 9: every secondary and tertiary call in reading is guarded (`guarded`); the PASS wording is
agent- and cause-neutral and excludes a rival only as the whole drop (M3, M4); two report-only SECONDARY comparators,
E3 without its gap term (`e3nogap`) and Best-LR+ (flight2_blrplus.py), print their retention T beside the primary
(`comparators`) and never enter a verdict or a suffix.

AMENDMENT 10: the PASS lead prints T on U and on all rows; the mixing bounds are labelled approximate;
the window comparator is reported as "Best-LR with per-KC time windows"; R7's half-B cap T is printed as a share of half
B's own Best-LR T(U) (`r7_share`, report only); `region`, `replication_record` and `pass_wording` are guarded; the
pairing guard carries its why and repr(e) to S-H1 and the tertiary readouts; --selftest-errors has a third run raising
only in the two suffixes. Next answers and false mastery are computed with the harness in core() and stay scorer errors.

AMENDMENT 12 (A12.2 (d)-(e) revision 2, A12.3 (e); adopted for flight 2 by): E3's null rule is VERSION 2
(`e3_null_rule`): 35 worlds, Best-LR's 20 plus the 15 E3-only worlds of flight2_e3worlds.py, planted on this frame and
checked against each e3null job's world_sha256 before any sealed file is opened (`e3_world_integrity`, in score(), as
an integrity failure; again in `e3_worlds`); 30 judged, 5 disclosed; NO invalid judged world allowed (revision 2); the
clauses' arithmetic is flight2_e3worlds.clauses_v2. The G6 record reads `E3 NULL RULE V2: PASS | FAIL: <clauses>`; the
stress-family line is report only. E3's bias correction subtracts the valid judged pool (the registered 20-world pool
printed beside it); per-bin keeps the registered 20. The PASS wording carries A12.3 (e)'s E3-change and three-misses
sentence (`known_misses`), with H_r and H_s and their t-CIs, the stress line, and the recovery numbers of
out/flight2-a12-recovery/recovery-a12-2026-11-14.json once committed and complete (else, labelled).
    python3 score_flight2.py --selftest-e3v2      # A12: the worlds bit for bit on spent half A, the rule's arithmetic,
                                                  # the sha refusal, _null_y's resolution, the version-2 strings
    python3 score_flight2.py --selftest-sealed    #: _sealed refuses unless the flag, the RUN-OPEN record, the
                                                  # manifest read-open checked and the file's listed sha256 all hold

AMENDMENT 11 (n1): the pass_wording guard's fallback has pass_wording's shape (wording, beside, m50_line), and
write_md reads it with .get, so a raising PASS wording can no longer stop RESULT.md after RESULT.json is written;
--selftest-errors has a fourth run that raises in pass_wording on a (forced) PASS and writes the .md to scratch.
    python3 score_flight2.py --selftest           # all of the above but flight 1's (its own process); writes
                                                  # out/flight2-score-selftest.json
"""
from __future__ import annotations

import copy
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flight2 as F2  # noqa: E402
import layout  # noqa: E402  (model/layout.py: where things sit in this repository)
SR = layout.need("score_reflight", "the first re-flight's scorer")  # noqa: E402  (pinned; called, never edited)
import flight2_secondary as FS  # noqa: E402  (Amendment 2: S-H1 and the tertiary readouts)
import flight2_rivals as FR  # noqa: E402  (Amendment 5: the rival readouts)
import flight2_decomp as FD  # noqa: E402  (Amendment 7: the decomposition, secondary, report only)
import flight2_blrplus as BP  # noqa: E402  (Amendment 9,: Best-LR+, secondary, report only)
import flight2_e3worlds as E3W  # noqa: E402  (Amendment 12, A12.2: E3's null worlds and rule, version 2)

_OPEN = {"ok": False, "P": None, "manifest_sha": None}
FB = DF = KT = SP2 = LB = RR = FL = None
SCRATCH_ROOT = Path(layout.scratch(''))
HALF_A_RUN = SCRATCH_ROOT / "reflight" / "algebra0607-A"          # spent: self-tests only
ESTSPREAD = SCRATCH_ROOT / "estimator-spread"                       # spent: self-tests only
SELFTEST_OUT = HERE / "out" / "flight2-score-selftest.json"
REHEARSAL_OUT = F2.FULLPATH_FILE

EDGE_E3 = 0.005             # s4.3b: E3 N-centring, t-CI of the pooled mean inside +-.005, on all rows and on U
MAX_EXCL_E3 = 3             # s4.3b: at most 3 of 20 E3 null CIs exclude 0, on each set
FAM_EDGE_E3 = 0.0025        # s4.3b: each family's mean systematic part of E3 inside +-.0025, on all rows
SPREAD_TOL = 0.0025         # s4.8: |dT(k = 2)| > .0025 on either set gives the DEPENDS suffix
K_GRID = (1.0, 1.5, 2.0)    # copied from estimator_spread.py (K_GRID)
DOSE_DELTA = 0.05           # s4.5, NEW, report only
KNOTS = ["1h", "6h", "1d", "3d", "7d", "14d", "28d", "56d", "365d", "3000d"]
WORD_MAP = (("MISSES SHORT-GAP FORGETTING", "MISSES FORGETTING OVER RETURNS"),
            ("NO SHORT-GAP CONTRAST DETECTED", "NO RETURN-GAP CONTRAST DETECTED"))   # A1.9; OVER-PREDICTS unchanged
PASS_WORDING = "retention over returns of 1 day or more, pooled (about 85% of gap rows under 28 days)"   # A1.3 (b)
SHARE_UNDER_28 = 1 - 15136 / 101132      # half B's v2-kept gap rows (s4.2): 85.0% under 28 days
HALF_A_RELEARN = {"resid": -0.0102, "ci": (-0.0154, -0.0046)}    # the committed script's printout (A1.5 item 9)
SPREAD_TU_REGISTERED = {1.0: -0.0045, 1.5: -0.0048, 2.0: -0.0053}


def setup(cache: Path):
    """score_reflight.setup (called): points flight 1's module at `cache` before it is imported; then the floor and
    world libraries, which reuse the same flight1_bridge06 module object."""
    global FB, DF, KT, SP2, LB, RR, FL
    SR.setup(Path(cache))
    FB, DF, KT, SP2 = SR.FB, SR.DF, SR.KT, SR.SP2
    if LB is None:
        import flight2_floor as _FL
        FL = _FL
        _, RR, LB, _ = FL.libs()
        import flight2_relearning  # noqa: F401  (loaded now, for closure())


def _sealed(name: str) -> Path:
    """The only door to a sealed file. MAJOR 2 (final-pins code check): not one flag. Every call requires,
    each checked then and there:
      (0) flight2.read_open(target) holds NOW: every gate is re-run at this call (the code check: a gate that
          stops holding during the reading closes the door at the next sealed file);
      (1) the flag score() sets once flight2.read_open held, with the sha256 of the manifest read_open checked, taken
          straight after it held;
      (2) the run's RUN-OPEN record: integ/load.json, the first record flight2.run writes after run_open held
          (flight2.load), present, and on the real run committed unchanged;
      (3) the write-once manifest: the very file read_open checked (its sha256 now equals the one taken then) and, on
          the real run, committed unchanged;
      (4) the sealed file itself: inside the sealed folder, listed in that manifest, and re-hashing now to the sha256
          the manifest lists for it.
    Any one missing refuses (SystemExit), whatever the flag says."""
    def refuse(why):
        raise SystemExit(f"refused (sealed, PROCESS 38): {why}")
    if not _OPEN.get("ok") or _OPEN.get("P") is None or not _OPEN.get("manifest_sha"):
        refuse("read-open does not hold")
    P = _OPEN["P"]
    ok_now, why_now = F2.read_open(P["target"])
    if not ok_now:
        refuse(f"read-open no longer holds: {why_now}")
    run_rec = P["integ"] / "load.json"
    if not run_rec.is_file() or (P["real"] and not F2.committed(run_rec)):
        refuse(f"the RUN-OPEN record {run_rec.name} is missing or not committed unchanged")
    mf = P["manifests"] / "MANIFEST.json"
    if not mf.is_file() or F2.sha(mf) != _OPEN["manifest_sha"] or (P["real"] and not F2.committed(mf)):
        refuse("the manifest is not the one read-open checked (missing, changed or not committed unchanged)")
    sealed = Path(P["sealed"]).resolve()
    fp = (Path(P["sealed"]) / name).resolve()
    if sealed not in fp.parents:
        refuse(f"{name!r} is not inside the sealed folder")
    try:
        rel = str(fp.relative_to(Path(P["root"]).resolve()))
        listed = {f["path"]: f["sha256"] for f in json.loads(mf.read_text())["files"]}
    except Exception as e:  # noqa: BLE001
        refuse(f"the manifest cannot list {name!r} ({type(e).__name__})")
    if rel not in listed:
        refuse(f"{rel} is not listed in the manifest")
    if not fp.is_file() or F2.sha(fp) != listed[rel]:
        refuse(f"{rel} differs from the sha256 the manifest lists for it")
    return Path(P["sealed"]) / name


# ---------------------------------------------------------------- sources
class RunSrc:
    """A flight 2 run (half B, or the spent half-A rehearsal): its cache, baselines, sealed E3, nulls and spread."""

    def __init__(self, P):
        self.P = P
        self.label = f"flight 2 run ({P['target']})"

    def harness(self, m, f):
        return np.load(self.P["jobs"] / f"harness-main-{m}-f{f}.npy")

    def harness_meta(self, m, f):
        return json.loads((self.P["jobs"] / f"harness-main-{m}-f{f}.json").read_text())

    def lr_beside(self, f):
        return np.load(self.P["jobs"] / f"harness-main-Best-LR-iter{F2.LR_ITER_BESIDE}-f{f}.npy")

    def lr_beside_meta(self, f):
        return json.loads((self.P["jobs"] / f"harness-main-Best-LR-iter{F2.LR_ITER_BESIDE}-f{f}.json").read_text())

    def e3(self, variant, f):
        if self.e3_record(variant, f).get("error"):
            return None
        return dict(np.load(_sealed(f"e3-{variant}-f{f}.npz")))

    def e3_record(self, variant, f):
        return json.loads((self.P["integ"] / f"e3-{variant}-f{f}.json").read_text())

    def e3_fit(self, f):
        return json.loads(_sealed(f"e3-cur-f{f}.json").read_text())

    def e3null(self, fam, name, f):
        return dict(np.load(_sealed(f"e3null-{fam}-{name}-f{f}.npz")))

    def e3null_record(self, fam, name, f):
        return json.loads((self.P["integ"] / f"e3null-{fam}-{name}-f{f}.json").read_text())

    def spread(self, f):
        if json.loads((self.P["integ"] / f"e3spread-f{f}.json").read_text()).get("error"):
            return None
        return dict(np.load(_sealed(f"e3spread-f{f}.npz")))

    def e3nogap(self, f):
        """Amendment 9 (M4): E3 with gap_term=None, one fold (sealed): (rows, P), or None on a failed job."""
        if json.loads((self.P["integ"] / f"e3nogap-f{f}.json").read_text()).get("error"):
            return None
        z = np.load(_sealed(f"e3nogap-f{f}.npz"))
        return z["rows"], z["E3"]

    def blrplus(self, f):
        """Amendment 9: Best-LR+'s test predictions for fold f, in the fold's row order."""
        fp = self.P["jobs"] / f"harness-main-Best-LR+-f{f}.npy"
        if not fp.exists():
            return None
        z = np.load(self.P["cache"] / "rows-main.npz")
        u = z["user_id"]
        return np.flatnonzero(np.isin(u, KT.folds(np.unique(u))[f])), np.load(fp)

    def extra(self):
        """Amendment 2 A2.6: the loader's side file (read-open only, as the cache), or None when it was not built."""
        if not _OPEN["ok"]:
            raise SystemExit("refused (sealed, PROCESS 38): read-open does not hold")
        ok_now, why_now = F2.read_open(self.P["target"])          # re-run at the read, as _sealed does
        if not ok_now:
            raise SystemExit(f"refused (sealed, PROCESS 38): read-open no longer holds: {why_now}")
        return dict(np.load(self.P["cache"] / F2.EXTRA_FILE)) if F2.extra_built(self.P) else None

    def floor_world(self, fam, name):
        """Best-LR's floor worlds: the pre-RUN-OPEN floor's (structure cache) with no H3 drop; else the sealed
        in-flight rebuild (A1.10 m8)."""
        if (F2.h3_dropped(self.P) or 0) > 0:
            return dict(np.load(_sealed(f"floorrun-{fam}-{name}.npz")))
        d = FL.FLOOR_DIR if self.P["real"] else FL.REHEARSE_FLOOR
        return dict(np.load(FL.world_file(fam, name, d)))


class Flight1Src(SR.Flight1Src):
    """Flight 1's own stored bridge06 outputs (the self-test source; score_reflight's, unchanged)."""

    def harness_meta(self, m, f):
        return json.loads((FB.JOBS / f"harness-main-{m}-f{f}.json").read_text())


class HalfASrc:
    """The re-flight's spent half-A run: its cache, baselines and sealed fits, read directly (spent)."""
    label = "the re-flight's spent half-A run (self-test)"

    def __init__(self, root=HALF_A_RUN):
        self.root = root

    def harness(self, m, f):
        return np.load(self.root / "cache" / "jobs" / f"harness-main-{m}-f{f}.npy")

    def harness_meta(self, m, f):
        return json.loads((self.root / "cache" / "jobs" / f"harness-main-{m}-f{f}.json").read_text())

    def lr_beside(self, f):
        return np.load(self.root / "cache" / "jobs" / f"harness-main-Best-LR-iter5000-f{f}.npy")

    def lr_beside_meta(self, f):
        return json.loads((self.root / "cache" / "jobs" / f"harness-main-Best-LR-iter5000-f{f}.json").read_text())

    def e3(self, variant, f):
        return dict(np.load(self.root / "sealed" / f"e3-{variant}-f{f}.npz"))

    def e3_record(self, variant, f):
        return json.loads((SR.R.RECORDS / "reflight-integrity" / f"e3-{variant}-f{f}.json").read_text())

    def e3_fit(self, f):
        return json.loads((self.root / "sealed" / f"e3-cur-f{f}.json").read_text())

    def floor_world(self, name):
        return np.load(self.root / "cache" / "jobs" / f"floor-world-{name}.npz")

    def floor_est(self, name, f):
        return dict(np.load(self.root / "sealed" / f"floor-{name}-f{f}.npz"))

    def floor_est_record(self, name, f):
        return json.loads((SR.R.RECORDS / "reflight-integrity" / f"floor-{name}-f{f}.json").read_text())

    def extra(self):
        """Spent half A's side-file fields: the answerability audit's read (aligned to this cache, A2.6's check)."""
        fp = F2.SCR2 / "answerability" / "extra-A.npz"
        return dict(np.load(fp)) if fp.exists() else None


# ---------------------------------------------------------------- integrity (records and the cache only)
def integrity(P) -> list:
    """Copied from score_reflight.py:integrity (flight 2's half, jobs and the structure-equality record)."""
    import hashlib
    import reflight_split as RS
    import reflight_loader as L
    fails = []
    lj = json.loads((P["cache"] / "load.json").read_text())
    rj = json.loads((P["cache"] / "rows.json").read_text())
    rec = json.loads((P["integ"] / "load.json").read_text())
    if lj["corpus"] != "algebra0607" or lj["keep"] != P["keep"] or lj["poison"] is not None:
        fails.append(f"the cache is not a clean half-{P['keep']} load of algebra0607")
    if lj["pass2"]["rows_parsed"] != lj["pass1"]["kept_rows"] or lj["pass2"]["learners_parsed"] != lj["pass1"]["kept_learners"]:
        fails.append("the parser saw other rows or learners than pass 1 kept")
    for v in ("main", "no10"):
        md5 = hashlib.md5((P["cache"] / f"rows-{v}.npz").read_bytes()).hexdigest()
        if not (md5 == rj["md5"][v] == rec["md5"][v]):
            fails.append(f"rows-{v}.npz md5 differs from its load record")
    salt = L.CORPORA["algebra0607"]["salt"]
    if salt != RS.SALT:
        fails.append("the loader's salt is not reflight_split's")
    users = (P["cache"] / "users-main.txt").read_text().splitlines()
    if any(L.half(salt, u) != P["keep"] for u in users):
        fails.append(f"a learner of the cache is not in half {P['keep']}")
    if len(users) != rj["main"]["learners"]:
        fails.append("users-main.txt and rows.json disagree on learners")
    kept = (P["cache"] / "kept-ids.txt").read_text().splitlines()
    if any(L.half(salt, u) != P["keep"] for u in kept) or len(kept) != lj["pass1"]["kept_learners"]:
        fails.append(f"kept-ids.txt is not exactly pass 1's half-{P['keep']} learners")
    if any(L.half(RS.SALT, x) != RS.half(x) for x in RS.GOLDEN):
        fails.append("the loader's half rule differs from reflight_split's on the golden ids")
    z = np.load(P["cache"] / "rows-main.npz")
    uid = z["user_id"]
    per_fold = [int(np.isin(uid, tu).sum()) for tu in KT.folds(np.unique(uid))]
    n_test = 0
    for f in F2.FOLDS:
        for v in F2.VARIANTS:
            r = json.loads((P["integ"] / f"e3-{v}-f{f}.json").read_text())
            need = ("error", "gap_converged", "n_test_rows", "code_sha256") + (
                () if r.get("error") else ("all_finite", "clipped_share"))
            if any(k not in r for k in need):
                fails.append(f"e3-{v}-f{f}: an integrity field is missing")
            if r.get("n_test_rows") != per_fold[f]:
                fails.append(f"e3-{v}-f{f}: test rows differ from the fold's rows in the cache")
            if v == "cur":
                n_test += r.get("n_test_rows", 0)
        for fam, name in F2.e3_null_worlds():                         # A12.2: the 35 worlds
            r = json.loads((P["integ"] / f"e3null-{fam}-{name}-f{f}.json").read_text())
            need = ("error", "gap_converged", "n_test_rows", "code_sha256", "world_sha256") + (
                () if r.get("error") else ("all_finite", "clipped_share"))
            if any(k not in r for k in need):
                fails.append(f"e3null-{fam}-{name}-f{f}: an integrity field is missing")
            if r.get("n_test_rows") != per_fold[f]:                       # G2 m10: the cover, as the cur records
                fails.append(f"e3null-{fam}-{name}-f{f}: test rows differ from the fold's rows in the cache")
        for m in F2.MODELS:
            if not (P["jobs"] / f"harness-main-{m}-f{f}.npy").exists():
                fails.append(f"harness {m} fold {f} missing")
    if n_test != rj["main"]["rows"]:
        fails.append("the E3 folds' test rows do not cover the cache's rows once")
    se = json.loads((P["integ"] / "structure-equal.json").read_text())
    if not se.get("h3_dropped") and not se.get("all_equal"):
        fails.append("no H3 drop, but the run cache's non-outcome arrays differ from the structure-only cache (s4.3a)")
    fails += floor_world_integrity(P, z)
    # G2 m1: the side file, when the load says it was built, is the one the load recorded
    ex = lj.get("extra") or {}
    if ex.get("built"):
        fx = P["cache"] / F2.EXTRA_FILE
        if not fx.exists() or hashlib.md5(fx.read_bytes()).hexdigest() != ex.get("md5"):
            fails.append(f"{F2.EXTRA_FILE} differs from its load record")
    return fails


def floor_world_integrity(P, z) -> list:
    """G2 M1, before anything sealed is opened. With no H3 drop the floor's pre-RUN-OPEN world files are the
    truth E3's null rule, the U floor, the Best-LR bias correction and the per-bin offsets read, so: (real run) the
    structure cache read at the run has the floor record's md5 and every world file its recorded sha256; (both modes)
    every world's y and p_true equal flight2_floor.planted() on this run cache's frame, bit for bit. After an H3 drop
    the worlds are the sealed floorrun files (covered by the manifest); reading() checks them once read-open holds."""
    import hashlib
    if (F2.h3_dropped(P) or 0) > 0:
        return []
    fails = []
    d = FL.FLOOR_DIR if P["real"] else FL.REHEARSE_FLOOR
    if P["real"]:
        rec = json.loads(F2.FLOOR_FILE.read_text()) if F2.FLOOR_FILE.exists() else {}
        md5 = hashlib.md5((P["structure"] / "rows-main.npz").read_bytes()).hexdigest()
        if rec.get("structure_cache_md5") != md5:
            fails.append("the structure cache differs from the one the floor of record was fitted on")
        wh = rec.get("world_sha256")
        if not isinstance(wh, dict):
            fails.append("the floor of record carries no world_sha256")
        else:
            now = FL.world_hashes(d)
            bad = [k for k in now if now[k] is None or wh.get(k) != now[k]]
            if bad or set(wh) != set(now):
                fails.append(f"floor world files differ from the floor of record: {bad or 'the set'}")
    df, _ = FL.frame_from_arrays({k: z[k] for k in FL.STRUCT_ARRAYS})
    ws = []
    for fam, name, _ in FL.all_worlds():
        fp = FL.world_file(fam, name, d)
        if not fp.exists():
            fails.append(f"floor world {fam}:{name} missing")
            continue
        zz = np.load(fp)
        ws.append((fam, name, {"y": zz["y"], "p_true": zz["p_true"]}))
    bad = FL.planted_mismatches(df, ws)
    if bad:
        fails.append(f"floor worlds differ from planted() on the run cache: {bad}")
    return fails


# ---------------------------------------------------------------- the reading's parts
def _pool(n, users, groups, get):
    return SR._pool(n, users, groups, get)


def harness_check(src, mode, df, y, users, groups):
    """Copied from score_reflight.py:harness_check, with flight 2's H0 record (G3): H0, H2 (Best-LR - IRT >= .027,
    pooled AUC, all rows), H3 (the {0,1} filter drops at most 1% of the raw rows)."""
    if mode == "flight1":
        return SR.harness_check(src, mode, df, y, users, groups)
    preds = {m: _pool(len(df), users, groups, lambda f, m=m: src.harness(m, f)) for m in F2.MODELS}
    a = {m: DF.auc(y, preds[m]) for m in F2.MODELS}
    rj = json.loads((FB.SCR / "rows.json").read_text())
    out = {"pooled_auc_all_rows": a, "h3_dropped_correct_not01": rj["h3_dropped_correct_not01"]}
    if mode == "real":
        ok, why = F2.h0_ok()
    elif mode == "selftest-halfA":
        ok, why = True, "self-test on the re-flight's spent half-A run: H0 is not this test's subject"
    else:
        h0 = json.loads(F2.H0_FILE.read_text()) if F2.H0_FILE.exists() else {}
        ok, why = (h0.get("verdict") == "H0: PASS"), "rehearsal: out/flight2-h0.json verdict " + str(h0.get("verdict"))
    out["H0"], out["H0_basis"] = bool(ok), why
    out["H2"] = bool(a["Best-LR"] - a["IRT"] >= SR.H2_MIN)
    out["H2_rule"] = f"Best-LR - IRT >= {SR.H2_MIN} (half the smaller printed KDD gap, Gervet et al. 2020 Tables 3-4)"
    out["H3"] = bool(rj["h3_dropped_correct_not01"] <= SR.H3_MAX_SHARE * rj["raw_rows"])
    out["H3_rule"] = f"the correct-in-{{0,1}} filter drops at most {SR.H3_MAX_SHARE:.0%} of the raw rows"
    out["best_lr_minus_irt"] = a["Best-LR"] - a["IRT"]
    out["holds"] = bool(out["H0"] and out["H2"] and out["H3"])
    return out, preds


def ctx_judged(df, mask=None):
    """The judged statistic's rows (s4.2): reflight_floor_v3_longbins.contexts(df)['all-returns'], masked to a set the
    way flight1_bridge06.ctx_for masks (after the pairing is built on all rows)."""
    c = copy.copy(LB.contexts(df)["all-returns"])
    if mask is not None:
        c.gap_rows = c.gap_rows & mask
        c.same_rows = c.same_rows & mask
    return c


def ctx_registered(df, mask=None):
    """The re-flight's registered 1-28 d context (flight1_bridge06.ctx_for), for the self-tests."""
    return FB.ctx_for(df, mask)


def word(ci):
    """flight1_bridge06.retention_on's reading rule (copied: it is inline there)."""
    lo, hi = ci
    return ("MISSES SHORT-GAP FORGETTING" if hi < 0 else "OVER-PREDICTS FORGETTING" if lo > 0
            else "NO SHORT-GAP CONTRAST DETECTED")


def retention_on(ctx, y, preds):
    """Copied from flight1_bridge06.py:retention_on, with the context passed in (it builds the registered 1-28 d one)."""
    out, Ds = {}, {}
    for m, p in preds.items():
        D, meta = FB.stat(2, ctx, y - p)
        Ds[m] = D
        r = FB.summarise(D, meta)
        r["reading"] = word(r["ci"])
        out[m] = r
    if "E3" in Ds and "Best-LR" in Ds:
        out["E3-Best-LR"] = FB.summarise(Ds["E3"] - Ds["Best-LR"], {})
    return out, Ds


def retention_rule(rt):
    """flight1_bridge06.retention_steps (called) on U, then on all rows; the first string that applies names its set.
    Copied from score_reflight.py:reading (its loop). Returns (string, set or None)."""
    for sname in ("U", "all"):
        st = FB.retention_steps(rt[sname])
        if st is not None:
            return f"{st} ({'U' if sname == 'U' else 'ALL ROWS'})", sname
    return "FLIGHT 1 RETENTION: PASS", None


def core(src, mode, ctx_fn):
    """The parts shared with the self-tests: harness, E3 predictions and validity, models, next answers (with the
    U-STRICT and MAX_ITER 5000 suffixes), retention readings on `ctx_fn`'s rows, false mastery. Copied from
    score_reflight.py:reading (lines in the same order), with the retention context passed in."""
    df, Q = FB.rows("main")
    y = df.correct.values.astype(float)
    users = df.user_id.values
    n = len(df)
    groups = KT.folds(np.unique(users))
    S, hint_first, ambiguous = FB.sets(df)
    res = {"source": src.label, "mode": mode, "n_rows": n, "n_learners": int(len(np.unique(users)))}
    hz, preds = harness_check(src, mode, df, y, users, groups)
    res["harness"] = hz
    if not hz["holds"]:
        res["stop"] = "FLIGHT 1 NOT READ: HARNESS"
        return res, None
    cur = [z for z in (src.e3("cur", f) for f in F2.FOLDS) if z is not None]
    got = SP2._fill(n, cur, ("E3", "E0", "E1", "E2", "E3_mast", "E3_mast_h", "E1_known_pre"))
    for k in ("E3", "E0", "E1", "E2"):
        if k in got:
            preds[k] = got[k]
    extra = {k: got[k] for k in ("E3_mast", "E1_known_pre") if k in got}
    for v in ("none", "fast"):
        z = SP2._fill(n, [x for x in (src.e3(v, f) for f in F2.FOLDS) if x is not None], ("E3",))
        if "E3" in z:
            preds[f"E3@{v}"] = z["E3"]
    recs = {f"{v}-f{f}": src.e3_record(v, f) for v in F2.VARIANTS for f in F2.FOLDS}
    valid = "E3" in preds and all(SP2._c7(recs[f"cur-f{f}"]) for f in F2.FOLDS)
    res["valid_e3_run"] = bool(valid)
    res["e3_integrity"] = {k: {x: r.get(x) for x in ("clipped_share", "all_finite", "error", "gap_converged", "valid")}
                           for k, r in recs.items()}
    res["models"] = {}
    for sname, s in S.items():
        res["models"][sname] = {m: {"auc": DF.auc(y[s], p[s]), **{k: v for k, v in DF.calib(y[s], p[s]).items()
                                                                   if k != "reliability"}}
                                for m, p in preds.items()}
    if not valid:
        na = {"U": {"string": "FLIGHT 1 NEXT ANSWERS: FAIL: NOT A VALID E3 RUN"}}
    else:
        cal_all = res["models"]["all"]["E3"]
        na = {k: FB.next_answer_verdict(DF, y, preds, users, S[k], cal_all) for k in ("U", "U-strict", "all")}
        if na["U-strict"]["string"] != na["U"]["string"]:
            na["U"]["string"] += " (U-STRICT: " + na["U-strict"]["string"].replace("FLIGHT 1 NEXT ANSWERS: ", "") + ")"
    if src.lr_beside(0) is not None and "E3" in preds:
        b5 = _pool(n, users, groups, src.lr_beside)
        s = S["U"]
        ys, es, bs, us = y[s], preds["E3"][s], b5[s], users[s]
        na["N1_beside_best_lr_iter5000"] = {
            "E3-Best-LR": DF.auc(ys, es) - DF.auc(ys, bs),
            "ci": DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]), B=200, seed=3),
            "converged": [src.lr_beside_meta(f)["converged"] for f in F2.FOLDS], "judged": False}
        if valid:
            n1_5000 = na["N1_beside_best_lr_iter5000"]["ci"][0] >= -0.02
            na["N1_beside_best_lr_iter5000"]["N1"] = bool(n1_5000)
            if n1_5000 != na["U"]["N1"]:
                na["U"]["string"] += f" (BEST-LR MAX_ITER 5000: N1 {'PASS' if n1_5000 else 'FAIL'})"
    na["N1_wording"] = SR.C12
    res["next_answers"] = na
    ret_preds = {m: preds[m] for m in ("E3", "Best-LR", "IRT", "E2", "E3@none", "E3@fast") if m in preds}
    rt, Ds = {}, {}
    for sname, mask in (("U", S["U"]), ("all", None), ("U-strict", S["U-strict"])):
        rt[sname], Ds[sname] = retention_on(ctx_fn(df, mask), y, ret_preds)
    fm = DF.false_mastery(df, y, preds, extra)
    e = fm.get("E3", {})
    F1 = valid and not e.get("all", {}).get("too_few", True) and e["all"]["excess_ci"][1] <= SR.B_FM
    F2_ = valid and all((not e.get(g, {}).get("too_few", True)) and e[g]["excess_ci"][1] <= SR.B_FM
                        for g in ("slow", "fast"))
    fm["F1"], fm["F2"] = bool(F1), bool(F2_)
    fm["string"] = ("FALSE MASTERY NOT JUDGED: NOT A VALID E3 RUN" if not valid else
                    "FALSE MASTERY WITHIN TOLERANCE" if (F1 and F2_) else "FALSE MASTERY OUT OF TOLERANCE OR TOO FEW")
    res["false_mastery"] = fm
    ctx = dict(df=df, Q=Q, y=y, users=users, groups=groups, S=S, preds=preds, rt=rt, Ds=Ds, valid=valid,
               hint_first=hint_first)
    return res, ctx


# ---------------------------------------------------------------- the floor strings (s4.3) and the null offsets
def best_lr_worlds(src):
    worlds = [(f, n, src.floor_world(f, n)) for f, n in F2.null_worlds()]
    phis = {n: src.floor_world("phi", n) for n in FL.PHIS}
    return worlds, phis


class IntegrityError(Exception):
    """A12.2 (d): an E3-only world's re-planted sha256 differs from its jobs' records."""


def _planted_any(df, fam, name, R, seeds):
    """(y, p_true) of any of the 35 worlds planted on `df`: an E3-only world by (family, name) through
    flight2_e3worlds, a registered one through flight2_floor.planted (as job_e3's _null_y)."""
    if fam in E3W.E3_ONLY_FAMILIES:
        return E3W.planted(df, fam, E3W.e3_only_seed(fam, name), R)
    return FL.planted(df, fam, name, seeds[name])[:2]


def e3_world_integrity(P, df) -> list:
    """A12.2 (d), before any sealed file is opened (score() runs it after integrity()): EVERY one of the 35 worlds
    planted on this frame from non-outcome fields has the sha256 each of its five e3null job records carries (the code
    check of parts 1 and 2: the registered 20 too). Records only."""
    _, R, _, _ = FL.libs()
    seeds = {n: sd for _, n, sd in FL.all_worlds()}
    fails = []
    for fam, name in F2.e3_null_worlds():
        sha = E3W.world_sha(*_planted_any(df, fam, name, R, seeds))
        bad = [k for k in F2.FOLDS if json.loads((P["integ"] / f"e3null-{fam}-{name}-f{k}.json").read_text()).get(
            "world_sha256") != sha]
        if bad:
            fails.append(f"E3 null world {fam}:{name} differs from its jobs' planted world (folds {bad})")
    return fails


def e3_worlds(src, df, worlds):
    """A12.2 (d): the registered 20 (Best-LR's worlds, `worlds`, as read and integrity-checked) plus the 15 E3-only
    worlds planted on this frame. Every world's sha256 (the registered 20 as read, the 15 as re-planted) must equal its
    e3null job records' world_sha256, every fold; a mismatch raises IntegrityError (score() has already refused it as FLIGHT 2 NOT READ: INTEGRITY before any
    sealed file opened; g6_score refuses on it)."""
    _, R, _, _ = FL.libs()
    for fam, name, z in worlds:                      # the registered 20 as the scorer reads them: the jobs' worlds too
        sha = E3W.world_sha(z["y"], z["p_true"])
        bad = [k for k in F2.FOLDS if src.e3null_record(fam, name, k).get("world_sha256") != sha]
        if bad:
            raise IntegrityError(f"E3 null world {fam}:{name} differs from its jobs' planted world (folds {bad})")
    out = list(worlds)
    for fam, name, seed in E3W.E3_ONLY:
        y, pt = E3W.planted(df, fam, seed, R)
        sha = E3W.world_sha(y, pt)
        bad = [k for k in F2.FOLDS if src.e3null_record(fam, name, k).get("world_sha256") != sha]
        if bad:
            raise IntegrityError(f"E3-only world {fam}:{name} differs from its jobs' planted world (folds {bad})")
        out.append((fam, name, {"y": y, "p_true": pt, "seed": seed}))
    return out


def e3_null_rule(src, df, S, worlds):
    """A12.2 (e), version 2 (revision 2): E3 fitted on the 35 worlds `worlds` (e3_worlds' list: 30 judged, 5 disclosed).
    1 validity: a world with any C7-invalid fold fit is invalid; the rule fails if ANY judged world is invalid (no
    allowance). 2 N-centring: the valid judged worlds' pooled T, t-CI at k - 1 df, inside +-.005 on all rows AND on U.
    3 N-calibration: at most 4 of 30 CIs excluding 0, each set. 4 plain-type: mean systematic part over the 20
    plain-type worlds inside +-.0025, all rows. 5 slopes paired and 6 item frequency (real strength) paired: H_s and
    H_r inside +-.0025, all rows, t-CIs printed. 7 the stress family (itemfreq): disclosed, in no clause. The SD ratio
    is reported, not judged. Arithmetic: flight2_e3worlds.clauses_v2. Also returns E3's pooled null mean and SE per set
    (A1.2: the valid judged pool) and the registered 20 worlds' pool (report only)."""
    assert len(worlds) == 35 and {f for f, _, _ in worlds} == set(E3W.JUDGED + E3W.DISCLOSED), "35 worlds expected"
    recs = {(f, n, k): src.e3null_record(f, n, k) for f, n, _ in worlds for k in F2.FOLDS}
    valid = {(f, n): all(SP2._c7(recs[(f, n, k)]) for k in F2.FOLDS) for f, n, _ in worlds}
    usable = {(f, n): all(not recs[(f, n, k)].get("error") for k in F2.FOLDS) for f, n, _ in worlds}
    inv_judged = [f"{f}:{n}" for f, n, _ in worlds if f in E3W.JUDGED and not valid[(f, n)]]
    out = {"sets": {}, "version": 2}
    for sname, mask in (("all", None), ("U", S["U"])):
        ctx = ctx_judged(df, mask)
        W = []
        for fam, name, z in worlds:
            if not usable[(fam, name)]:                     # no prediction exists for an errored fit
                W.append({"family": fam, "world": name, "valid": False})
                continue
            p = np.full(len(df), np.nan)
            for k in F2.FOLDS:
                e = src.e3null(fam, name, k)
                p[e["rows"]] = e["E3"]
            r = RR.summ(*FB.stat(2, ctx, z["y"] - p))
            sy = float(FB.stat(2, ctx, z["p_true"] - p)[0].mean())
            W.append({"family": fam, "world": name, "valid": bool(valid[(fam, name)]), "T": r["T"], "ci": r["ci"],
                      "boot_se": r["boot_se"], "covers0": r["covers0"], "systematic": sy})
        c = E3W.clauses_v2(W, valid)
        reg20 = [w for w in W if (w["family"], w["world"]) in {(f, n) for f, n in F2.null_worlds()}]
        c["registered20_pooled_report_only"] = (RR.pooled([w["T"] for w in reg20])
                                                if len(reg20) == 20 and all(w["valid"] for w in reg20) else None)
        out["sets"][sname] = c | {"worlds": W}
    a, u = out["sets"]["all"], out["sets"]["U"]
    out["validity"] = {"invalid_judged_worlds": len(inv_judged), "pass": not inv_judged, "invalid_judged": inv_judged,
                       "invalid": [f"{f}:{n}" for (f, n), v in valid.items() if not v]}
    clipped = [recs[(f, n, k)].get("clipped_share") for f, n, _ in worlds if f in E3W.DISCLOSED for k in F2.FOLDS]
    out["stress_family_disclosed"] = {"line": guarded(lambda: E3W.stress_line(a["stress"], clipped, FB.CLIP_MAX),
                                                      lambda why, e: f"ITEM-FREQUENCY STRESS FAMILY (report only): "
                                                                     f"NOT READ ({why})"), **a["stress"],
                                      "clipped_shares": clipped,
                                      "valid_worlds": [n for f, n, _ in worlds if f in E3W.DISCLOSED and valid[(f, n)]]}
    out["verdict"] = E3W.verdict_v2(out)
    out["pass"] = out["verdict"] == "E3 NULL RULE V2: PASS"
    out["limit_m5"] = ("E3's null worlds keep the real help column: this rule cannot see an offset that comes from how E3 "
                       "uses help (A1.10 m5)")
    return out


def floor_in_flight(src, df, S, worlds, phis):
    """Best-LR's floor on the run (s4.3a): all rows (the floor of record when H3 dropped a row, else a re-score of the
    pre-RUN-OPEN worlds) and U (report only, m7)."""
    return {"all": LB.judge(ctx_judged(df), worlds, phis), "U": LB.judge(ctx_judged(df, S["U"]), worlds, phis)}


def bias_corrected(r, null_pooled):
    """s4.2 / A1.2: T minus the pooled null mean, its CI the judged CI's centre moved by the same amount, half-width
    sqrt(hw^2 + (1.96 SE)^2); the word from flight 1's rule on that CI."""
    hw = (r["ci"][1] - r["ci"][0]) / 2
    centre = (r["ci"][0] + r["ci"][1]) / 2 - null_pooled["mean"]
    h2 = float(np.sqrt(hw ** 2 + (1.96 * null_pooled["se"]) ** 2))
    t = r["T"] - null_pooled["mean"]
    ci = [centre - h2, centre + h2]
    return {"T": t, "ci": ci, "reading": word(ci), "null_mean": null_pooled["mean"], "null_se": null_pooled["se"]}


def bias_corrected_suffix(rt_e3_by_set: dict, bc_by_set: dict) -> str:
    """A1.2: on each judged set, U first, then ALL ROWS, where the bias-corrected word differs from the judged CI's word:
    ` (E3 BIAS-CORRECTED <U|ALL ROWS>: <reading>, T <v> [<lo>, <hi>])`, three decimals, rounded once. Flight 1's words
    (the map is applied at the end)."""
    out = ""
    for sname, lab in (("U", "U"), ("all", "ALL ROWS")):
        e, b = rt_e3_by_set[sname], bc_by_set[sname]
        if b["reading"] != e["reading"]:
            out += (f" (E3 BIAS-CORRECTED {lab}: {b['reading']}, T {b['T']:+.3f} "
                    f"[{b['ci'][0]:+.3f}, {b['ci'][1]:+.3f}])")
    return out


def u_floor_suffix(u_rule: dict) -> str:
    """m7: ` (U FLOOR: <clauses> FAIL, report only)` when any U floor clause fails; never changes the verdict."""
    failed = [c for c in FL.CLAUSES if not u_rule[FL._RULE_KEY[c]]]
    return f" (U FLOOR: {', '.join(failed)} FAIL, report only)" if failed else ""


def real_c_note(chosen: dict) -> str:
    """m6: the C the real Best-LR chose per fold; a note after the floor string when any is not 1."""
    off = [f for f, c in sorted(chosen.items()) if float(c) != 1.0]
    return f" (REAL BEST-LR C != 1 ON FOLDS {', '.join(map(str, off))}; THE FLOOR USED C 1)" if off else ""


def replication_record(na_u: dict, fm: dict, valid: bool) -> str:
    """A1.4: `replication on half B: PASS` or `replication on half B: FAIL: <clauses>` (N1, N2, N3, F1, F2)."""
    if not valid:
        return "replication on half B: FAIL: NOT A VALID E3 RUN"
    failed = [k for k in ("N1", "N2", "N3") if not na_u.get(k)] + [k for k in ("F1", "F2") if not fm.get(k)]
    return "replication on half B: PASS" if not failed else "replication on half B: FAIL: " + ", ".join(failed)


def m50_line(m50_value) -> str:
    """A1.3 (b): the m50 line beside a PASS (shared by pass_wording and its guard's fallback, Amendment 11)."""
    m = "not computed" if m50_value is None else f"{m50_value:+.3f}"
    return f"a miss confined to gaps of 28 days or more is detectable at about 50% only from m50 = {m}"


def pass_wording_fallback(why, e, m50_value, comps) -> dict:
    """Amendment 11 (n1): the pass_wording guard's fallback, in pass_wording's shape (wording, beside, m50_line),
    so write_md can render it; the beside line is the comparators' strings, each already guarded."""
    try:
        beside = "; ".join(c["string"] for c in (comps or {}).values())
    except Exception as e2:
        beside = f"NOT READ (error: {type(e2).__name__})"
    return {"wording": f"NOT READ ({why})", "error": repr(e)[:300], "beside": beside, "m50_line": m50_line(m50_value),
            "share_of_gap_rows_under_28d": SHARE_UNDER_28, "per_bin_report_beside": "s4.4 (report only)",
            "known_misses": f"NOT READ ({why})"}


# A12.3 (f): recovery at the new pins, per job. Re-pinned 19 Nov 2026 after flight 2 was read (the post-flight-2 merge,
# changed world.py, one of RECOVERY_CODE): the eight plain-world jobs were re-run unedited
# (flight2_a12_recovery.job, one process each) at the new world.py into runs-repin-2026-11-19/, and every record equals
# the flown one in runs/ except code_sha256's world.py entry and `seconds` (compare.json there). runs/ is kept as flown.
RECOVERY_RUNS = HERE / "out" / "flight2-a12-recovery" / "runs-repin-2026-11-19"
RECOVERY_JOBS = tuple(("plain", s_, o_) for s_ in (0, 1, 39, 40) for o_ in (0, 1))   # H1-H3's plain world
RECOVERY_E3_PATH = ((layout.MODEL_REL + '/estimator.py'), (layout.MODEL_REL + '/preflight2.py'))
RECOVERY_RUNNER = (layout.MODEL_REL + '/flight2_a12_recovery.py')
# MAJOR 1 (final-pins code check: recovery provenance): every file a recovery job's numbers depend on, the E3
# path, the recovery machinery and simulator (flight2_a12_recovery.CODE) AND the runner itself; a job record counts only
# when it carries each one's sha256 and each equals the file now. Written out here, not read from the runner.
RECOVERY_CODE = RECOVERY_E3_PATH + ((layout.MODEL_REL + '/estimator_recovery.py'),
                                    (layout.MODEL_REL + '/e3_trial4.py'),
                                    (layout.MODEL_REL + '/e3_dfix3.py'),
                                    (layout.MODEL_REL + '/world.py'), RECOVERY_RUNNER)
RECOVERY_RANGES_REGISTERED = {"cov80": (0.54, 0.73), "false_mastery": (0.13, 0.30)}


def recovery_ranges():
    """(cov80 (lo, hi), false mastery (lo, hi), label) for A12.3 (e), RECOMPUTED here from the committed per-job recovery
    records (flight2_a12_recovery.py's compact records; no aggregate is trusted): every one of the eight plain-world jobs
    (seeds 0, 1, 39, 40 x OBS 0, 1) present and committed, each run at every RECOVERY_CODE file as it is now (the E3
    path, the recovery machinery, the simulator and the runner flight2_a12_recovery.py itself),
    each with CAL_KW_A12's options and the flown ones; 80% coverage per (W1-off and W2, OBS, answer-count bin 2-3 to
    32+) pooled over the four seeds, false mastery per (world, OBS) pooled likewise; the ranges are their min and max.
    Anything missing or off: numbers, labelled "(registered E3, before Amendment 12)"."""
    import gzip
    try:
        recs = []
        for wt, s_, o_ in RECOVERY_JOBS:
            fp = RECOVERY_RUNS / f"{wt}-a12-seed{s_}-obs{o_}.json.gz"
            if not fp.exists() or not F2.committed(fp):
                raise LookupError(fp.name)
            r = json.loads(gzip.decompress(fp.read_bytes()))
            if any((r.get("code_sha256") or {}).get(f) != F2.sha(F2.ROOT / f) for f in RECOVERY_CODE):
                raise LookupError(f"{fp.name} not at the current E3, recovery and runner code")
            fl = r["job"].get("flown") or {}
            if not (fl.get("d_freq_n") == 30 and fl.get("gap_dose_free") is True and fl.get("gap_refit_ftol") == 1e-10
                    and fl.get("gap_term") == "step+dose@all" and list(fl.get("item_pool") or []) == ["eb", 1.0]
                    and r.get("seed") == s_ and r.get("obs") == o_ and r.get("world") == wt):
                raise LookupError(f"{fp.name} is not the A12 E3 on its world")
            recs.append(r)
        cov, fm = [], []
        for wn in ("W1off", "W2"):
            for o_ in (0, 1):
                rs = [r for r in recs if r["obs"] == o_]
                for b in ("2-3", "4-7", "8-15", "16-31", "32+"):
                    cnt = sum(r["worlds"][wn]["bins"][b]["tot"]["cnt"] for r in rs)
                    if cnt >= 2:
                        cov.append(sum(r["worlds"][wn]["bins"][b]["tot"]["c80"] for r in rs) / cnt)
                hi = sum(r["worlds"][wn]["fm"]["n_hi"] for r in rs)
                if hi:
                    fm.append(sum(r["worlds"][wn]["fm"]["n_hi_wrong"] for r in rs) / hi)
        return ((min(cov), max(cov)), (min(fm), max(fm)),
                "from the committed A12 recovery job records at the current E3, recovery and runner code (plain "
                "world, seeds 0, 1, 39, 40)")
    except Exception:
        return RECOVERY_RANGES_REGISTERED["cov80"], RECOVERY_RANGES_REGISTERED["false_mastery"], "(registered E3, before Amendment 12)"


def known_misses(e3n) -> str:
    """A12.3 (e): the E3-change and three-misses sentence, with <H_r> and <H_s> and their t-CIs (printed whether or not
    the clause passed), the stress line and the recovery numbers. Reads e3n['sets']['all'] only; never a verdict."""
    a = (e3n or {}).get("sets", {}).get("all")

    def pc(key):
        if a is None or a.get(key, {}).get("mean") is None:
            return "NOT READ"
        m = a[key]
        ci = m.get("ci")
        return f"{m['mean']:+.4f}" + (f" [{ci[0]:+.4f}, {ci[1]:+.4f}]" if ci else "")
    stress = (e3n or {}).get("stress_family_disclosed", {}).get("line", "the stress family NOT READ")
    cov, fm, lab = recovery_ranges()
    return ("E3 flies with a registered change (Amendment 12: items seen 30 or more times take a slip asymptote "
            "profiled on such items; the gap term's dose is unbounded; an ABNORMAL gap pass is refitted), chosen on the "
            "spent G6 worlds that also judge it (on spent half A its closest clause, the real-strength item-frequency "
            "pair, passed at +.0023 against a limit of .0025), and with three known misses flown as flagged gaps: it "
            "mis-places items with little calibration data when difficulty depends on frequency (on half B's "
            f"structure: the real-strength paired offset {pc('itemfreq_real_paired_mean_ci')} against the limit of "
            f".0025, and the stress family {stress}); it under-fits item-by-learner learning slopes (paired offset on "
            f"half B's structure {pc('slopes_paired_mean_ci')}); and on the simulator its knowledge-state intervals are "
            f"over-confident (80% coverage {cov[0]:.2f}-{cov[1]:.2f}, false mastery {fm[0]:.2f}-{fm[1]:.2f}, {lab}). "
            "The first pushes T toward a pass, the second toward a fail.")


def pass_wording(m50_value, not_excluded=None, rt=None, comps=None, e3n=None) -> dict:
    """A1.3 (b): the PASS wording and the m50 line, always beside a PASS. CHANGED (Amendment 9, M3 and M4): the
    wording is agent- and cause-neutral: "E3, with its gap term fitted on half B's training learners, leaves no detected
    residual drop at a return out of fold (T ...; Best-LR ...)"; a rival on the forgetting side is excluded as the whole
    drop, not as a share of it; the comparators (E3 without its gap term, Best-LR+) are printed beside it either way.
    "Forgetting" appears only when no rival is left (A6.2), which in flight 2 cannot happen (R1, R4)."""
    f = lambda v: f"{v:+.3f}"  # noqa: E731
    if rt is not None:          # Amendment 10 (m2): both sets, U and all rows
        def one(s_):
            e, b = rt[s_]["E3"], rt[s_]["Best-LR"]
            return (f"T {f(e['T'])} [{f(e['ci'][0])}, {f(e['ci'][1])}]; Best-LR {f(b['T'])} "
                    f"[{f(b['ci'][0])}, {f(b['ci'][1])}]")
        nums = f" (U: {one('U')}; ALL ROWS: {one('all')})"
    else:
        nums = ""
    lead = ("E3, with its gap term fitted on half B's training learners, leaves no detected residual drop at a return "
            "out of fold" + nums)
    if not_excluded == []:      # A6.2: SETTLING IN, R5, R1 on the forgetting side and R4, R7 excluded by size
        lead += (", read as forgetting: SETTLING IN, R1 and R5 fell on the forgetting side and R4 and R7 were "
                 "excluded by size")
    else:
        lead += ("; a rival on the forgetting side is excluded as the whole drop, not as a share of it (rivals not "
                 f"excluded as the whole drop: {', '.join(not_excluded) if not_excluded else 'no rival readouts'})")
    lead += f"; untested by this flight: {', '.join(FR.UNTESTED)}"
    beside = "; ".join(c["string"] for c in (comps or {}).values())
    return {"wording": f"{lead}; {PASS_WORDING}", "beside": beside, "share_of_gap_rows_under_28d": SHARE_UNDER_28,
            "mixing_bounds": "FORGETTING SIDE excludes a rival only as the whole drop: SETTLING IN could be up to "
                             "about .70 of the drop and R5 up to about .74, by linear mixing of the pure floor worlds "
                             "on half A (approximate; no mixture was planted), and still read FORGETTING SIDE (the "
                             "amendments review, M3; the A8-A9 review, m1)",
            "m50_line": m50_line(m50_value),
            "per_bin_report_beside": "s4.4 (report only)",
            "known_misses": guarded(lambda: known_misses(e3n), lambda why, e: f"NOT READ ({why})")}   # A12.3 (e)


def spread_suffix(dT: dict) -> str:
    """s4.8: ` (STATE-ESTIMATOR SPREAD: DEPENDS, dT <v> (<set>))` where |dT(k = 2)| > .0025, U first."""
    for sname, lab in (("U", "U"), ("all", "ALL ROWS")):
        v = dT.get(sname)
        if v is not None and abs(v) > SPREAD_TOL:
            return f" (STATE-ESTIMATOR SPREAD: DEPENDS, dT {v:+.4f} ({lab}))"
    return ""


def compose_flight2(rstr: str, valid: bool, na_string: str, fm_string: str, bc_sfx="", ufl_sfx="", sp_sfx="",
                    sh1_sfx="", ter_sfx="", riv_sfx=""):
    """NEW (A1.12): retention leads. `rstr` is the retention string in flight 1's wording; suffixes in A1.11's order:
    (1) E3 bias-corrected, (2) U floor, (3) next answers, (4) false mastery, (5) the state-estimator spread, then
    Amendment 2's (A2.7): (6) SECONDARY S-H1, (7) TERTIARY, EXPLORATORY. Returns (flight string, retention string with
    suffixes 1-2), both still in flight 1's wording (rename2 comes last). `FLIGHT 1: NOT A VALID E3 RUN` stays bare."""
    if not valid or rstr == "RETENTION NOT JUDGED: NOT A VALID E3 RUN":
        return "FLIGHT 1: NOT A VALID E3 RUN", rstr
    if rstr == "FLIGHT 1 RETENTION: PASS":
        if not riv_sfx:                         # Amendment 5 A5.5: a PASS always carries the rival suffix group
            raise ValueError("a retention PASS needs its (RIVALS NOT EXCLUDED: ...) suffix")
        head = "FLIGHT 1: RETENTION PASSED" + riv_sfx
        rstr = rstr + riv_sfx
    elif rstr.startswith("FLIGHT 1 RETENTION: FAIL: "):
        head = "FLIGHT 1: RETENTION FAILED: " + rstr[len("FLIGHT 1 RETENTION: FAIL: "):]
    elif rstr.startswith("RETENTION NOT READ: "):
        head = "FLIGHT 1: " + rstr
    elif rstr.startswith("RETENTION UNINFORMATIVE: "):
        head = "FLIGHT 1: " + rstr
    else:
        raise ValueError(f"unknown retention string {rstr!r}")
    read = not rstr.startswith("RETENTION NOT READ")
    s12 = (bc_sfx + ufl_sfx) if read else ""
    flight = head + s12
    if not na_string.startswith("FLIGHT 1 NEXT ANSWERS: PASS"):
        flight += " (NEXT ANSWERS: " + na_string.replace("FLIGHT 1 NEXT ANSWERS: ", "") + ")"
    if fm_string != "FALSE MASTERY WITHIN TOLERANCE":
        flight += " (FALSE MASTERY OUT OF TOLERANCE OR TOO FEW)"
    flight += sp_sfx + sh1_sfx + ter_sfx
    return flight, rstr + s12


def rename2(s):
    """score_reflight.rename's pattern with flight 2's names (copied: rename hard-codes REFLIGHT), then A1.9's map."""
    if not isinstance(s, str):
        return s
    s = s.replace("FLIGHT 1 ", "FLIGHT 2 ").replace("FLIGHT 1:", "FLIGHT 2:")
    for a, b in WORD_MAP:
        s = s.replace(a, b)
    return s


def region(rt, rstr):
    """s5.1's prediction regions (judged on U first, then all rows), in flight 2's labels."""
    if rstr is None or rstr.startswith(("RETENTION NOT", "RETENTION UNINFORMATIVE")):
        return "untested: retention not read, uninformative or not a valid run"
    if rstr == "FLIGHT 1 RETENTION: PASS":
        return "(a) confirmed: E3's CI covers 0 within the band and separates from Best-LR on U and on all rows"
    for sname in ("U", "all"):
        e3, d = rt[sname]["E3"], rt[sname]["E3-Best-LR"]
        lab = "U" if sname == "U" else "all rows"
        if e3["reading"] == "MISSES SHORT-GAP FORGETTING":
            big = " (a large one: CI wholly below -.03)" if e3["ci"][1] < -0.03 else ""
            other = "all rows" if sname == "U" else "U"
            if sname == "all":
                return f"(e) against: U passes, all rows fail: E3 misses forgetting over returns on all rows{big}"
            return f"(b) against: E3 misses forgetting over returns on {lab}{big}"
        if e3["reading"] == "OVER-PREDICTS FORGETTING":
            return f"(d) against: E3 over-predicts forgetting on {lab}"
        if d["ci"][0] <= 0:
            return f"(c) against: E3's CI covers 0 on {lab} but E3 - Best-LR's paired CI is not above 0"
    return "(e) against: the rule fails on E3's band on one set"


# ---------------------------------------------------------------- the spread (s4.8), the dose (s4.5), relearning (s4.6)
def p_k(E, k):
    """Copied from estimator_spread.py:read (its P_k line): only the predictive is rescaled."""
    sx = E["m"] + E["beta"] * E["x"] - E["h"]
    return E["c"] + (E["d"] - E["c"]) / (1 + np.exp(-(E["a"] * (sx - E["b"]) /
                                                     np.sqrt(1 + math.pi * E["a"] ** 2 * k * E["v"] / 8))))


def spread(E, P_e3, y, ctxs):
    """T at k = 1, 1.5, 2 on each judged set and dT = T(k = 2) - T(k = 1); k = 1 must reproduce E3's P to 1e-9 or the
    spread is reported as not computed (s4.8)."""
    P1 = p_k(E, 1.0)
    ok = np.isfinite(P1) & np.isfinite(P_e3)
    dev = float(np.abs(P1[ok] - P_e3[ok]).max()) if ok.any() else float("inf")
    out = {"k1_max_abs_vs_E3": dev, "rows_compared": int(ok.sum())}
    if not (dev < 1e-9 and ok.sum() == np.isfinite(P_e3).sum()):
        out["status"] = "NOT COMPUTED: P at k = 1 does not reproduce E3's P to 1e-9"
        return out
    out["status"] = "computed"
    out["T"], out["dT"], out["dT_value"] = {}, {}, {}
    for sname, ctx in ctxs.items():
        Ds = {}
        for k in K_GRID:
            D, meta = FB.stat(2, ctx, y - p_k(E, k))
            Ds[k] = D
            out["T"].setdefault(sname, {})[f"k{k:g}"] = FB.summarise(D, meta)
        out["dT"][sname] = FB.summarise(Ds[2.0] - Ds[1.0], {})
        out["dT_value"][sname] = out["dT"][sname]["T"]
    return out


def gather_spread(parts, n):
    keys = ("P", "m", "v", "h", "x", "a", "b", "c", "d")
    E = {k: np.full(n, np.nan) for k in keys}
    E["beta"] = np.full(n, np.nan)
    for z in parts:
        for k in keys:
            E[k][z["rows"]] = z[k]
        E["beta"][z["rows"]] = float(z["beta"])
    return E


def dose(fits):
    """s4.5: per fold g at the 28, 56, 365 and 3000 d knots (cumulative increments; theta[0] is the step) and
    Delta = g(3000 d) - g(28 d). FLAT if Delta < .05 on >= 4 of 5 folds; RISING if >= .05 on >= 3 of 5; else MIXED."""
    per = []
    for f, fit in enumerate(fits):
        th = np.asarray(fit["gap_fit"]["theta"], float)
        g = dict(zip(KNOTS[1:], np.cumsum(th[1:])))
        per.append({"fold": f, "step": float(th[0]), **{f"g{k}": float(g[k]) for k in ("28d", "56d", "365d", "3000d")},
                    "delta_3000_28": float(g["3000d"] - g["28d"])})
    lo = sum(p["delta_3000_28"] < DOSE_DELTA for p in per)
    hi = sum(p["delta_3000_28"] >= DOSE_DELTA for p in per)
    shape = "FLAT" if lo >= 4 else "RISING" if hi >= 3 else "MIXED"
    return {"folds": per, "shape": shape, "rule": "s4.5 (NEW threshold .05; report only)"}


def relearning(df, y, P, U):
    import flight2_relearning as RL
    return RL.offsets(df.user_id.values, df.combo.values, df.ts.values, df.gap_days.values, y, P, U)


def per_bin(df, y, preds, S, worlds, e3_null_preds, phis=None):
    """s4.4 (report only): per [lo, hi) bin, T with CI for E3 and Best-LR on U and all rows, the in-flight null offsets
    (Best-LR's 20 worlds; E3's 20 fits), the bias-corrected T, and the rehearsed half-A offset (prep audit)."""
    prep = json.loads(FL.PREP.read_text())["A"]["bins"]
    g = np.nan_to_num(df.gap_days.values, nan=-1.0)
    base = ctx_judged(df)                       # the uncapped pairing (long bins)
    reg = FB.ctx_for(df)                        # the registered pairing (short bins), as reflight_floor_v3_longbins
    out = {}
    for lo, hi in ((1, 3), (3, 7), (7, 14), (14, 28), (28, 56), (56, float("inf"))):
        name = f"{lo}-{hi if np.isfinite(hi) else 'inf'}"
        rep_name = {"56-inf": "56+", "14-28": "14-28"}.get(name, name)
        sel = (g >= lo) & (g < hi)              # [lo, hi) for every bin (A1.10 m10)
        b = {}
        for sname, mask in (("U", S["U"]), ("all", None)):
            mk = mask if mask is not None else np.ones(len(df), bool)
            src_ctx = reg if hi <= 28 else base
            c = copy.copy(src_ctx)
            c.gap_rows = src_ctx.gap_rows & sel & mk
            c.same_rows = src_ctx.same_rows & mk
            if (c.gap_rows.sum()) == 0:
                b[sname] = None
                continue
            blr_null = RR.pooled([RR.summ(*FB.stat(2, c, z["y"] - z["pred"]))["T"] for _, _, z in worlds])
            e3_null = RR.pooled([RR.summ(*FB.stat(2, c, z["y"] - p))["T"] for (_, _, z), p in zip(worlds, e3_null_preds)])
            row = {}
            for m, nl in (("E3", e3_null), ("Best-LR", blr_null)):
                r = FB.summarise(*FB.stat(2, c, y - preds[m]))
                row[m] = {"T": r["T"], "ci": r["ci"], "null_offset": nl, "bias_corrected": bias_corrected(r, nl)}
            b[sname] = row
        b["rehearsed_halfA_best_lr_null_offset"] = (prep.get(rep_name) or {}).get("pooled")
        if phis is not None and b.get("all") is not None:     # G2 m2: the bin's floor clauses, all rows, report only
            c = copy.copy(reg if hi <= 28 else base)
            c.gap_rows = c.gap_rows & sel
            jb = LB.judge(c, worlds, phis)
            b["floor_clauses_report_only"] = {"rule": jb["rule"], "pass": jb["pass"]}
        out[name] = b
    return out


def rival_struct(P):
    """Problem Hierarchy and Step Start Time for the run's rows: the structure-only cache's carried arrays when H3
    dropped no row (its other arrays equal the run cache's: integrity), else None (R1, R4, R7 read NOT READ (fields))."""
    st = P.get("structure")
    if st is None or (F2.h3_dropped(P) or 0) > 0 or not (Path(st) / "rows-main.npz").exists():
        return None
    z = np.load(Path(st) / "rows-main.npz")
    if not {"section", "sst"} <= set(z.files):
        return None
    return {"section": z["section"], "sst": z["sst"],
            "t0": json.loads((Path(st) / "structure.json").read_text())["rows"]["t0"]}


def rival_block(src, df, y, preds, valid):
    P = src.P
    A = FR.inputs(df, ctx_judged(df), rival_struct(P), y=df.cfa.values, hints=df.hints.values)
    floors, fbasis = (FR.floor_status(committed=F2.committed, at_code=F2.at_code) if P.get("real")
                      else FR.floor_status(at_code=F2.at_code))
    r_blr = y - preds["Best-LR"]
    r_e3 = (y - preds["E3"]) if valid and "E3" in preds else None
    sizes = (FR.size_status(committed=F2.committed, at_code=F2.at_code) if P.get("real")
             else FR.size_status(at_code=F2.at_code))
    blk = FR.rivals_block(A, r_blr, r_e3, floors, sizes)
    try:                                         # (G2 m2): tertiary extras, guarded on their own
        ex = src.extra() if hasattr(src, "extra") else None
        blk["extra"] = FR.tertiary_extra(A, r_blr, None if ex is None else ex.get("dur"), df.cfa.values)
    except Exception as e:
        blk["extra"] = {"not_read": f"error: {type(e).__name__}", "error": repr(e)[:300]}
    try:                                         # (G2 m2): the decomposition, guarded on its own
        dfloor, dbasis = (FD.floor_status(committed=F2.committed, at_code=F2.at_code) if P.get("real")
                          else FD.floor_status(at_code=F2.at_code))
        blk["decomposition"] = {**FD.read(A, r_blr, dfloor), "floor_basis": dbasis}
    except Exception as e:
        blk["decomposition"] = error_decomposition(e)
    blk.update(floor_basis=fbasis, fields=A["fields"], clock=A.get("clock"),
               cautions=["neither model sees anything that changes at a return except time (the sweep's fact 1)",
                         "half B has a median of 1 learner per item, so item difficulty at a return is not modelled "
                         "(the sweep's fact 2)"])
    return blk


def guarded(fn, on_error):
    """Amendment 9 (M1): run a secondary or tertiary part; on an exception return on_error("error: <type>", e)."""
    try:
        return fn()
    except Exception as e:
        return on_error(f"error: {type(e).__name__}", e)


COMPARATORS = (("E3 WITHOUT GAP TERM", "e3nogap"), ("BEST-LR WITH PER-KC TIME WINDOWS", "blrplus"))
# Amendment 10 (m3): the reported name is "Best-LR with per-KC time windows", not Gervet's Best-LR+, because the
# per-KC-only window set was not checked against their -tw encoder. The job, the file (flight2_blrplus.py) and its floor
# record keep their names; the file is unchanged, so the floor record stays at its hash.


def comparator_string(label, r):
    if "not_read" in r:
        return f"{label}: NOT READ ({r['not_read']})"
    f = lambda v: f"{v:+.3f}"  # noqa: E731
    return (f"{label}: T U {f(r['U']['T'])} [{f(r['U']['ci'][0])}, {f(r['U']['ci'][1])}], ALL ROWS {f(r['all']['T'])} "
            f"[{f(r['all']['ci'][0])}, {f(r['all']['ci'][1])}]")


def comparators(src, df, y, S):
    """Amendment 9: E3 refitted with gap_term=None on the same training learners (M4) and Best-LR+, each
    with its retention T on U and on all rows computed as the primary T (retention_on on the judged context).
    Report only, SECONDARY: never in the verdict or a suffix; each guarded (M1)."""
    out = {}
    for label, kind in COMPARATORS:
        def one():
            get = getattr(src, kind, None)
            parts = [get(f) for f in F2.FOLDS] if get is not None else [None]
            if any(pt is None for pt in parts):
                return {"not_read": "missing"}
            if kind == "blrplus":   # its floor record: BEST-LR+ FLOOR: FAIL (A9.8), so this reads NOT READ (floor)
                ok, why = (BP.floor_status(committed=F2.committed, at_code=F2.at_code) if src.P.get("real")
                           else BP.floor_status(at_code=F2.at_code))
                if not ok:
                    return {"not_read": "floor", "floor_basis": why}
            p = np.full(len(df), np.nan)
            for rows, pr in parts:
                p[rows] = pr
            if not np.isfinite(p).all():
                raise ValueError("predictions do not cover every row")
            r = {s_: retention_on(ctx_judged(df, mask), y, {label: p})[0][label]
                 for s_, mask in (("U", S["U"]), ("all", None))}
            return r
        r = guarded(one, lambda why, e: {"not_read": why, "error": repr(e)[:300]})
        r["string"] = comparator_string(label, r)
        r["role"] = "SECONDARY, report only: never in the verdict or a suffix (Amendment 9)"
        out[label] = r
    return out


def r7_share(rv, rt):
    """Amendment 10 (m5): R7's cap T on half B's structure as a share of half B's own Best-LR T on U, at the
    reading. Report only: never in the verdict, the suffix or R7's string; the size limit stays as A6.4 set it."""
    o = (rv.get("readouts") or {}).get("R7") or {}
    cap, blr = o.get("cap_T_halfB"), rt["U"]["Best-LR"]["T"]
    if cap is None:
        return {"not_read": o.get("not_read") or "missing"}
    return {"cap_T_halfB": cap, "best_lr_T_U": blr, "share": (cap / blr) if blr < 0 else None,
            "note": "None when half B's Best-LR T(U) is not negative; report only (m5)"}


def error_decomposition(e):
    why = f"error: {type(e).__name__}"
    return {"not_read": why, "error": repr(e)[:300], "string": f"DECOMPOSITION: NOT READ ({why})",
            "role": "SECONDARY, report only: never in the verdict or a suffix"}


def rival_error_block(e):
    """(G2 m2): every rival readout and the decomposition NOT READ (error: <type>); every rival listed as not
    excluded; the primary reading is untouched."""
    why = f"error: {type(e).__name__}"
    reads = {rid: {"not_read": why, "prediction": FR.PREDICTION[rid], "string": f"{rid}: NOT READ ({why})"}
             for rid in FR.IDS}
    return {"readouts": reads, "not_excluded": list(FR.IDS), "untested": list(FR.UNTESTED),
            "suffix": FR.rival_suffix(list(FR.IDS)), "forgetting_wording_allowed": False, "tertiary": {},
            "extra": {"not_read": why}, "decomposition": error_decomposition(e), "error": repr(e)[:300]}


def rival_block_safe(src, df, y, preds, valid):
    """(G2 m2): flight 2 scores half B once, so an exception in a rival or decomposition readout (secondary or
    report only) reads NOT READ (error: <type>) and never ends the reading as SCORER ERROR."""
    try:
        return rival_block(src, df, y, preds, valid)
    except Exception as e:
        return rival_error_block(e)


# ---------------------------------------------------------------- the reading
def reading(src, mode):
    """mode: 'real' | 'rehearsal'. Returns the result dict (strings in flight 1's wording; rename2 at write)."""
    t0 = time.time()
    res, C = core(src, mode, ctx_judged)
    if C is None:
        res["flight"] = res.pop("stop")
        res["seconds"] = round(time.time() - t0)
        return res
    df, y, S, preds, rt, valid = C["df"], C["y"], C["S"], C["preds"], C["rt"], C["valid"]
    # floors before any real T is judged: the Best-LR floor of record, then E3's null rule
    worlds, phis = best_lr_worlds(src)
    if F2.h3_dropped(src.P):                     # G2 M1: the sealed floorrun worlds equal planted() on this frame
        bad = FL.planted_mismatches(df, worlds + [("phi", n, z) for n, z in phis.items()])
        if bad:
            res["integrity_fails"] = [f"floorrun worlds differ from planted() on the run cache: {bad}"]
            res["flight"] = "FLIGHT 1 NOT READ: INTEGRITY: " + res["integrity_fails"][0]
            res["seconds"] = round(time.time() - t0)
            return res
    fl = floor_in_flight(src, df, S, worlds, phis)
    res["floor_in_flight"] = {k: {x: v[x] for x in ("pooled", "sd_over_median_boot_se", "ci_excluding_0", "families",
                                                     "rule", "pass")} for k, v in fl.items()}
    h3 = F2.h3_dropped(src.P)
    if h3:
        floor_of_record_pass, basis = fl["all"]["pass"], "re-run in flight on the run cache after an H3 drop (m8)"
    elif src.P["real"]:
        rec = json.loads(F2.FLOOR_FILE.read_text())
        floor_of_record_pass, basis = rec["verdict"].startswith("Retention floor: PASS"), "out/flight2-floor.json " + rec["verdict"]
    else:
        floor_of_record_pass, basis = fl["all"]["pass"], "rehearsal: the re-score of the rehearsal's own worlds"
    res["floor_of_record"] = {"pass": bool(floor_of_record_pass), "basis": basis,
                              "real_c_note": real_c_note({f: src.harness_meta("Best-LR", f)["C"] for f in F2.FOLDS})}
    e3n = (e3_null_rule(src, df, S, e3_worlds(src, df, worlds)) if valid      # A12.2: the 35 worlds, version 2
           else {"pass": False, "note": "not computed: not a valid E3 run"})
    res["e3_null_rule"] = {k: v for k, v in e3n.items() if k != "sets"} | (
        {"sets": {s: {x: v[x] for x in v if x != "worlds"} for s, v in e3n["sets"].items()}} if "sets" in e3n else {})
    if not valid:
        rstr, rset = "RETENTION NOT JUDGED: NOT A VALID E3 RUN", None
    elif not floor_of_record_pass:
        rstr, rset = "RETENTION NOT READ: FLOOR", None
    elif not e3n["pass"]:
        rstr, rset = "RETENTION NOT READ: FLOOR (E3)", None
    else:
        rstr, rset = retention_rule(rt)
    res["retention"] = {s: rt[s] for s in ("U", "all", "U-strict")}
    res["retention"]["string_flight1_wording"] = rstr
    # disclosures: bias-corrected (both models), U floor, spread
    blr_null = {"all": fl["all"]["pooled"], "U": fl["U"]["pooled"]}
    bc, bc_sfx = {}, ""
    if "sets" in e3n:
        bc = {s: {"E3": guarded(lambda s=s: bias_corrected(rt[s]["E3"], e3n["sets"][s]["pooled"]),   # valid judged pool
                                lambda why, e: {"not_read": why}),
                  "E3 (registered 20 worlds, report only)": guarded(
                      lambda s=s: (bias_corrected(rt[s]["E3"], e3n["sets"][s]["registered20_pooled_report_only"])
                                   if e3n["sets"][s].get("registered20_pooled_report_only") else
                                   {"not_read": "an invalid fit among the registered 20"}),
                      lambda why, e: {"not_read": why}),
                  "Best-LR": bias_corrected(rt[s]["Best-LR"], blr_null[s])} for s in ("U", "all")}
        if rstr.startswith(("FLIGHT 1 RETENTION", "RETENTION UNINFORMATIVE")) and "T" in bc["U"]["E3"] \
                and "T" in bc["all"]["E3"]:
            bc_sfx = bias_corrected_suffix({s: rt[s]["E3"] for s in ("U", "all")}, {s: bc[s]["E3"] for s in ("U", "all")})
    res["bias_corrected"] = bc
    ufl_sfx = u_floor_suffix(fl["U"]["rule"]) if rstr.startswith(("FLIGHT 1 RETENTION", "RETENTION UNINFORMATIVE")) else ""
    n = len(df)
    # Amendment 9 (M1): every secondary and tertiary part below reads NOT READ (error: <type>) where it sits on an
    # exception; the retention string above is already decided and nothing below can change it

    def _spread():
        sp_parts = [z for z in (src.spread(f) for f in F2.FOLDS) if z is not None]
        return (spread(gather_spread(sp_parts, n), preds["E3"], y, {"U": ctx_judged(df, S["U"]), "all": ctx_judged(df)})
                if len(sp_parts) == 5 and "E3" in preds else {"status": "NOT COMPUTED: a spread job failed"})
    sp = guarded(_spread, lambda why, e: {"status": f"NOT READ ({why})", "error": repr(e)[:300]})
    res["state_estimator_spread"] = sp
    sp_sfx = spread_suffix(sp.get("dT_value", {})) if sp.get("status") == "computed" else ""
    na_u, fm = res["next_answers"]["U"], res["false_mastery"]
    # Amendment 2 (A2.3-A2.7): the secondary S-H1 and the tertiary readouts; never a change to the verdict
    sec_t0 = time.time()
    arr = {k: df[k].values for k in ("user_id", "item_id", "combo", "ts", "cfa", "inc", "hints")}
    ng = guarded(lambda: FS.next_same_combo(arr), lambda why, e: {"pairing_failed": why, "error": repr(e)[:300]})
    ng_fail = ng if isinstance(ng, dict) else None     # Amendment 10 (G2 m3): the pairing's own why and repr(e)

    def _sh1():
        if ng_fail:
            return {"S-H1": {"not_read": ng_fail["pairing_failed"], "string": f"S-H1: NOT READ ({ng_fail['pairing_failed']})",
                             "error": ng_fail["error"], "failed_in": "next-opportunity pairing"}, "prediction_basis": None}
        sign, sign_basis = (FS.sh1_prediction(committed=F2.committed, timing=F2.sh1_sign_timing) if src.P["real"]
                            else FS.sh1_prediction())
        return {"S-H1": FS.sh1(arr, sign, *ng), "prediction_basis": sign_basis}
    res["secondary"] = guarded(_sh1, lambda why, e: {"S-H1": {"not_read": why, "string": f"S-H1: NOT READ ({why})",
                                                              "error": repr(e)[:300]}, "prediction_basis": None})

    def _ter():
        if ng_fail:
            return {**{k: {"not_read": ng_fail["pairing_failed"], "string": f"{k}: NOT READ ({ng_fail['pairing_failed']})"}
                       for k in FS.TER_KEYS}, "error": ng_fail["error"], "failed_in": "next-opportunity pairing"}
        return FS.tertiary(arr, src.extra(), preds["E3"] if valid and "E3" in preds else None, *ng)
    res["tertiary"] = guarded(_ter, lambda why, e: {**{k: {"not_read": why, "string": f"{k}: NOT READ ({why})"}
                                                       for k in FS.TER_KEYS}, "error": repr(e)[:300]})
    res["tertiary"]["seconds"] = round(time.time() - sec_t0)
    try:                                         # G2 m1: the side file's state, from the load record
        _ex = json.loads((src.P["cache"] / "load.json").read_text()).get("extra") or {}
        res["tertiary"]["side_file"] = {"built": bool(_ex.get("built")), "why": _ex.get("why")}
    except Exception as e:
        res["tertiary"]["side_file"] = {"built": None, "why": f"load record unreadable: {e!r}"[:200]}
    sh1_sfx = guarded(lambda: FS.sh1_suffix(res["secondary"]["S-H1"]["string"]),
                      lambda why, e: f" (SECONDARY S-H1: NOT READ ({why}))")
    ter_sfx = guarded(lambda: FS.tertiary_suffix(res["tertiary"]),
                      lambda why, e: " (TERTIARY, EXPLORATORY: " + ", ".join(f"{k} NOT READ" for k in FS.TER_KEYS) + ")")
    res["suffixes"] = {"S-H1": sh1_sfx, "tertiary": ter_sfx}     # Amendment 10 (G2 m2): what composes, for the self-test
    # Amendment 9 (M4): the two report-only comparators, E3 without its gap term and Best-LR+
    res["secondary"]["comparators"] = comparators(src, df, y, S)
    # Amendment 5 (A5.3-A5.5): the rival readouts on Best-LR's residual (secondary), E3's twins and the other readouts
    # (tertiary); their suffix rides on a retention PASS only
    riv_t0 = time.time()
    rv = rival_block_safe(src, df, y, preds, valid)
    res["secondary"]["rivals"] = {k: v for k, v in rv.items() if k not in ("tertiary", "extra", "decomposition")}
    res["secondary"]["decomposition"] = rv["decomposition"]      # Amendment 7: report only, never in the verdict
    res["tertiary"]["rivals"] = {"label": "TERTIARY: exploratory, no binding prediction",
                                 "E3 residual": rv["tertiary"], "other readouts": rv["extra"],
                                 "seconds": round(time.time() - riv_t0)}
    riv_sfx = rv["suffix"] if rstr == "FLIGHT 1 RETENTION: PASS" else ""
    flight, rstr_full = compose_flight2(rstr, valid, na_u["string"], fm["string"], bc_sfx, ufl_sfx, sp_sfx, sh1_sfx,
                                        ter_sfx, riv_sfx)
    res["retention"]["string"] = rstr_full
    res["retention"]["region"] = guarded(lambda: region(rt, rstr), lambda why, e: f"untested: NOT READ ({why})")
    res["flight"] = flight
    res["flight1_replication"] = guarded(lambda: replication_record(na_u, fm, valid),
                                         lambda why, e: f"replication on half B: NOT READ ({why})")
    # beside, never in the strings
    L = json.loads(F2.FLOOR_FILE.read_text()).get("long_gap_line", {}) if src.P["real"] and F2.FLOOR_FILE.exists() else {}
    m50_reading = None
    if valid and L.get("s_pooled"):
        hw = (rt["all"]["E3"]["ci"][1] - rt["all"]["E3"]["ci"][0]) / 2
        m50_reading = -1.96 * (hw / 1.96) / L["s_pooled"]
    res["long_gap_line_at_reading"] = {"m50_preRUNOPEN": L.get("m50_signed_as_T"), "m50_E3_halfwidth": m50_reading}
    res["pass_wording"] = (guarded(lambda: pass_wording(m50_reading, rv["not_excluded"], rt,
                                                        res["secondary"]["comparators"], e3n),
                                   lambda why, e: pass_wording_fallback(why, e, m50_reading,
                                                                        res["secondary"].get("comparators")))
                           if rstr == "FLIGHT 1 RETENTION: PASS" else None)
    # Amendment 10 (m5): R7's half-B cap T as a share of half B's own Best-LR T(U) at the reading; report only
    res["secondary"]["r7_share_of_best_lr_T"] = guarded(lambda: r7_share(rv, rt), lambda why, e: {"not_read": why})
    err = lambda why, e: {"not_read": why, "error": repr(e)[:300]}  # noqa: E731
    if valid:
        def _per_bin():
            e3_null_preds = []
            for fam, name, _ in worlds:
                p = np.full(n, np.nan)
                for k in F2.FOLDS:
                    e = src.e3null(fam, name, k)
                    p[e["rows"]] = e["E3"]
                e3_null_preds.append(p)
            pb = per_bin(df, y, preds, S, worlds, e3_null_preds, phis)
            inv20 = [f"{f}:{n}" for f, n, _ in worlds if f"{f}:{n}" in e3n.get("validity", {}).get("invalid", [])]
            pb["e3_offsets_include_invalid_fits"] = ("(includes invalid fits: " + ", ".join(inv20) + ")") if inv20 \
                else None                                           # A12.2 (e): marked, report only
            return pb
        res["per_bin_report_only"] = guarded(_per_bin, err)
        res["dose_s4_5"] = guarded(lambda: dose([src.e3_fit(f) for f in F2.FOLDS]), err)
        res["relearning_s4_6"] = guarded(lambda: relearning(df, y, preds["E3"], S["U"]), err)
    res["strata_U_report_only"] = guarded(lambda: strata_report(C), err)
    # A12.3 (e): the E3-change and three-misses sentence, beside any retention string in RESULT.md (report only)
    res["known_misses_line"] = guarded(lambda: known_misses(e3n), lambda why, e: f"NOT READ ({why})")
    res["seconds"] = round(time.time() - t0)
    return res


def strata_report(C):
    """PROCESS 40 strata (report only): copied from score_reflight.py:reading (its strata block)."""
    df, Q, y, users, groups, S, preds = (C[k] for k in ("df", "Q", "y", "users", "groups", "S", "preds"))
    if "E3" not in preds:
        return None
    strata = SP2.strata_masks(df, Q, groups, S)
    rows = {}
    for nm, m in strata.items():
        s = m & S["U"]
        if s.sum() < 50 or len(np.unique(y[s])) < 2:
            continue
        ys, es, bs, us = y[s], preds["E3"][s], preds["Best-LR"][s], users[s]
        rows[nm] = {"n_U": int(s.sum()), "E3-Best-LR": DF.auc(ys, es) - DF.auc(ys, bs),
                    "E3-Best-LR_ci": DF.learner_boot(us, lambda ix: DF.auc(ys[ix], es[ix]) - DF.auc(ys[ix], bs[ix]),
                                                     B=200, seed=3)}
    sp = rows.get("<30 rows")
    return {"rows": rows, "mechanism_flag_s5_1": None if sp is None else {
        "E3-Best-LR": sp["E3-Best-LR"], "at_or_below_-.05": bool(sp["E3-Best-LR"] <= -0.05)}}


def strings(res):
    """The verdict strings, renamed and mapped to flight 2's wording (A1.9), after every clause was decided."""
    if "next_answers" not in res or "retention" not in res:
        return {"flight": rename2(res["flight"])}
    out = {"retention": rename2(res["retention"]["string"]), "next_answers": rename2(res["next_answers"]["U"]["string"]),
           "false_mastery": res["false_mastery"]["string"], "flight": rename2(res["flight"]),
           "region": res["retention"]["region"], "flight1_replication": res["flight1_replication"]}
    if "floor_of_record" in res:                 # G2 m3 (A1.10 m6): the floor string with its C note, not judged
        fr = res["floor_of_record"]
        out["floor_of_record"] = f"{fr['basis']} ({fr['real_c_note']})"
    if "secondary" in res:
        out["S-H1"] = res["secondary"]["S-H1"]["string"]
        for rid, o in (res["secondary"].get("rivals") or {}).get("readouts", {}).items():
            out[f"RIVAL {rid}"] = o["string"]
        if "decomposition" in res["secondary"]:
            out["DECOMPOSITION"] = res["secondary"]["decomposition"]["string"]
        for label, _ in COMPARATORS:
            if label in (res["secondary"].get("comparators") or {}):
                out[label] = res["secondary"]["comparators"][label]["string"]
    for k in FS.TER_KEYS:
        if k in res.get("tertiary", {}):
            out[k] = res["tertiary"][k]["string"]
    return out


_NUM = r"[+-]\d\.\d{3}"
_WORDS = r"(MISSES FORGETTING OVER RETURNS|OVER-PREDICTS FORGETTING|NO RETURN-GAP CONTRAST DETECTED)"
_BC = rf"( \(E3 BIAS-CORRECTED U: {_WORDS}, T {_NUM} \[{_NUM}, {_NUM}\]\))?( \(E3 BIAS-CORRECTED ALL ROWS: {_WORDS}, T {_NUM} \[{_NUM}, {_NUM}\]\))?"
_UF = r"( \(U FLOOR: (N-centring|N-calibration|family|S|K)(, (N-centring|N-calibration|family|S|K))* FAIL, report only\))?"
_RIV = FR.SFX_RIV           # Amendment 5 A5.5: mandatory on a retention PASS, absent otherwise
_RET = (rf"(FLIGHT 2 RETENTION: PASS{_RIV}|FLIGHT 2 RETENTION: FAIL: {_WORDS}, T {_NUM} \[{_NUM}, {_NUM}\], E3 - Best-LR {_NUM} "
        rf"\[{_NUM}, {_NUM}\] \((U|ALL ROWS)\)|RETENTION UNINFORMATIVE: (NO CONTRAST IN CORPUS|BAND DOES NOT SEPARATE) "
        r"\((U|ALL ROWS)\))")
_NACL = r"(NOT A VALID E3 RUN|N[123](, N[123])*)"
_NASFX = rf"( \(U-STRICT: (PASS|FAIL: {_NACL})\))?( \(BEST-LR MAX_ITER 5000: N1 (PASS|FAIL)\))?"   # tight (no .+)
_NA = rf"( \(NEXT ANSWERS: FAIL: {_NACL}{_NASFX}\))?"
_FM = r"( \(FALSE MASTERY OUT OF TOLERANCE OR TOO FEW\))?"
_SP = r"( \(STATE-ESTIMATOR SPREAD: DEPENDS, dT [+-]\d\.\d{4} \((U|ALL ROWS)\)\))?"
_SH1 = FS.SFX_SH1           # Amendment 2 A2.7: mandatory (no `?`) wherever a reading carries suffixes
_TER = FS.SFX_TER
GRAMMAR = {
    "retention": rf"^({_RET}{_BC}{_UF}|RETENTION NOT READ: FLOOR( \(E3\))?|RETENTION NOT JUDGED: NOT A VALID E3 RUN)$",
    "next_answers": rf"^FLIGHT 2 NEXT ANSWERS: (PASS|FAIL: {_NACL}){_NASFX}$",
    "false_mastery": SR.GRAMMAR["false_mastery"],
    "flight": (rf"^(FLIGHT 2: (RETENTION PASSED{_RIV}|RETENTION FAILED: {_WORDS}, T {_NUM} \[{_NUM}, {_NUM}\], E3 - Best-LR "
               rf"{_NUM} \[{_NUM}, {_NUM}\] \((U|ALL ROWS)\)|RETENTION UNINFORMATIVE: (NO CONTRAST IN CORPUS|BAND DOES "
               rf"NOT SEPARATE) \((U|ALL ROWS)\)){_BC}{_UF}{_NA}{_FM}{_SP}{_SH1}{_TER}"
               rf"|FLIGHT 2: RETENTION NOT READ: FLOOR( \(E3\))?{_NA}{_FM}{_SP}{_SH1}{_TER}"
               r"|FLIGHT 2: NOT A VALID E3 RUN"
               r"|FLIGHT 2 NOT READ: (HARNESS|SCORER ERROR|INTEGRITY: .+)|FLIGHT 2 NOT RUN: FLOOR)$"),
    "region": r"^(\([a-e]\) (confirmed|against): .+|untested: .+)$",
    "flight1_replication": (r"^replication on half B: (PASS|FAIL: (NOT A VALID E3 RUN|(N[123]|F[12])(, (N[123]|F[12]))*)"
                            rf"|NOT READ \({FR._ERR}\))$"),
    **FS.GRAMMAR,
    **{f"RIVAL {rid}": FR.grammar_for(rid) for rid in FR.IDS},
    "DECOMPOSITION": FD.GRAMMAR,
    **{label: (rf"^{re.escape(label)}: (T U {_NUM} \[{_NUM}, {_NUM}\], ALL ROWS {_NUM} \[{_NUM}, {_NUM}\]"
               rf"|NOT READ \((missing|floor|{FR._ERR})\))$") for label, _ in COMPARATORS},
}


def write_md(fp, res):
    st = strings(res)
    extra = ""
    pw = res.get("pass_wording")
    if pw:                      # Amendment 11 (n1): every field read with .get, so no shape can stop the .md
        extra += (f"\nPASS wording (A1.3): {pw.get('wording', 'NOT READ (missing)')}; "
                  f"{pw.get('m50_line', 'm50 line not computed')}.\n")
    if "retention" in res:      # A12.3 (e): beside any retention string, and beside the false-mastery readout
        extra += f"\nKnown misses (A12.3): {res.get('known_misses_line', 'NOT READ (missing)')}\n"
        sd = (res.get("e3_null_rule") or {}).get("stress_family_disclosed") or {}
        extra += f"\nE3 null rule version 2 (A12.2 (e)), report only: {sd.get('line', 'stress family NOT READ')}\n"
        _cov, _fm, _lab = recovery_ranges()
        extra += (f"\nFalse mastery, read beside (A12.3): on the simulator the flown E3 claims mastery too often (false "
                  f"mastery {_fm[0]:.2f}-{_fm[1]:.2f} at P >= .95, {_lab}).\n")
    fp.write_text("# Flight 2 result (Algebra I 2006-07 half B)\n\n" + f"**{st['flight']}**\n\n"
                  + "".join(f"- {k}: `{v}`\n" for k, v in st.items() if k != "flight") + extra
                  + "\nFull record: out/flight2-RESULT.json. holdout.yaml (algebra0607, part B) records half B as spent "
                    "by flight 2.\n")


# ---------------------------------------------------------------- entry points: the reading (G13)
def placeholder():
    P = F2.paths("halfB")
    ok, why = F2.read_open("halfB")
    if not ok:
        print(f"refused (sealed, PROCESS 38): read-open: {why}")
        return 3
    try:
        with open(P["result_json"], "x"):
            pass
    except FileExistsError:
        print("refused: the result file exists (the placeholder is created once)")
        return 2
    print(f"created {P['result_json']} (empty). Commit it with a note saying so, before --read (G13).")
    return 0


def score(target):
    P = F2.paths(target)
    real = P["real"]
    ok, why = F2.read_open(target)
    if not ok:
        print(f"refused (sealed, PROCESS 38): read-open: {why}")
        return 3
    man_sha = F2.sha(P["manifests"] / "MANIFEST.json")      # the manifest read_open just checked (_sealed (1), (3))
    if real:
        fp = P["result_json"]
        if not fp.exists() or fp.stat().st_size != 0 or not F2.committed(fp):
            print("refused (G13): out/flight2-RESULT.json must exist, be empty and be committed (run --placeholder, "
                  "commit it, then --read)")
            return 2
    if P["result_md"].exists():
        print("refused: the reading runs once and its result exists")
        return 2
    setup(P["cache"])
    if F2.closure():
        raise SystemExit(f"refused: the scorer would run repo code outside PINNED: {F2.closure()}")
    P["result_json"].parent.mkdir(parents=True, exist_ok=True)
    if real:
        fh = open(P["result_json"], "r+")      # empty and committed: checked above
        if fh.read():
            raise SystemExit("refused: the placeholder is not empty")
    else:
        fh = open(P["result_json"], "x")
    try:
        I = integrity(P)
        if not I:                                    # A12.2 (d): records only, before any sealed file is opened
            I = e3_world_integrity(P, FB.rows("main")[0])
        if I:
            res = {"flight": "FLIGHT 1 NOT READ: INTEGRITY: " + "; ".join(I), "integrity_fails": I, "gate": why,
                   "note": "no sealed file and no outcome was read"}
        else:
            _OPEN.update(ok=True, P=P, manifest_sha=man_sha)
            res = reading(RunSrc(P), "real" if real else "rehearsal")
            res["gate"] = why
        res["unpinned_modules"] = F2.closure()
        res["strings"] = strings(res)
    except BaseException as e:
        res = {"flight": "FLIGHT 2 NOT READ: SCORER ERROR", "error": repr(e)[:300], "opened_sealed": _OPEN["ok"],
               "strings": {"flight": "FLIGHT 2 NOT READ: SCORER ERROR"}}
        fh.seek(0)
        fh.write(json.dumps(res, indent=1, default=str))
        fh.close()
        write_md(P["result_md"], res)
        raise
    fh.seek(0)
    fh.write(json.dumps(res, indent=1, default=float))
    fh.close()
    write_md(P["result_md"], res)
    if real:
        print(res["strings"]["flight"])
    return res


def rehearse():
    """G5: the full path on the spent half-A rehearsal run (flight2.py --target rehearse-A --run first). The reading
    stays in scratch and is not printed; only form, gates, integrity and timing are recorded. The scorer's self-test
    record must be PASS at the current code."""
    t0 = time.time()
    res = score("rehearse-A")
    if isinstance(res, int):
        return res
    st = res["strings"]
    form = {k: bool(re.match(GRAMMAR[k], v)) for k, v in st.items() if k in GRAMMAR}
    selft = json.loads(SELFTEST_OUT.read_text()) if SELFTEST_OUT.exists() else {}
    rec = {"rule": "score_flight2.py --rehearse (G5): flight2.py --target rehearse-A --run, then this scorer, on SPENT "
                   "algebra0607 half A through flight2_loader.py's half-drop path (rehearse mode). Never half B.",
           "reading_written_to": "$FLIGHT2_SCRATCH/rehearse-algebra0607-A/run/RESULT.json (scratch; not read)",
           "gate": res.get("gate"), "integrity_fails": res.get("integrity_fails", []),
           "harness_reached": "harness" in res, "e3_reached": "next_answers" in res, "strings_well_formed": form,
           "spread_status": (res.get("state_estimator_spread") or {}).get("status"),
           "tertiary_fields_read": {k: not str((res.get("tertiary") or {}).get(k, {}).get("string", "")).endswith(
               "NOT READ (fields)") and k in (res.get("tertiary") or {}) for k in ("T-G", "T-E", "T-P")},
           "side_file_built_in_this_load": bool((json.loads((F2.paths("rehearse-A")["cache"] / "load.json").read_text())
                                                 .get("extra") or {}).get("built")),
           "all_strings_well_formed": all(form.values()), "valid_e3_run": res.get("valid_e3_run"),
           "unpinned_modules": res.get("unpinned_modules"),
           "score_selftests": selft.get("verdict"), "score_selftests_at_current_code":
               selft.get("code_sha256") == F2.code_hashes(),
           "scorer_seconds": round(time.time() - t0), "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "code_sha256": F2.code_hashes()}
    ok = bool(rec["all_strings_well_formed"] and not rec["integrity_fails"] and rec["harness_reached"]
              and rec["e3_reached"] and rec["valid_e3_run"] and res.get("unpinned_modules") == []
              and rec["spread_status"] == "computed" and all(rec["tertiary_fields_read"].values())
              and rec["side_file_built_in_this_load"]
              and str(rec["gate"]).startswith("spent half A") and rec["score_selftests"] == "SCORE SELF-TESTS: PASS"
              and rec["score_selftests_at_current_code"])
    rec["verdict"] = "FULL-PATH REHEARSAL: PASS" if ok else "FULL-PATH REHEARSAL: FAIL"
    REHEARSAL_OUT.write_text(json.dumps(rec, indent=1, default=float) + "\n")
    print(json.dumps({k: rec[k] for k in ("verdict", "integrity_fails", "strings_well_formed", "valid_e3_run")}, indent=1))
    return 0 if ok else 1


class G6Src:
    """G6 (G2 M4): the E3 null fits flight2.py --g6 wrote on a spent corpus (no seal: the corpus is spent)."""

    def __init__(self, P):
        self.P = P

    def e3null(self, fam, name, f):
        return dict(np.load(self.P["sealed"] / f"e3null-{fam}-{name}-f{f}.npz"))

    def e3null_record(self, fam, name, f):
        return json.loads((self.P["integ"] / f"e3null-{fam}-{name}-f{f}.json").read_text())


def g6_record(corpus, e3n, cache_md5, commit, code):
    """The G6 record (A12.2 (e), version 2): the clauses and pooled values per set, the validity block, the stress
    family's disclosure (report only), its verdict, and the sha256 of the code."""
    return {"rule": "flight 2 registration s4.3b as amended (A12.2 (e), revision 2): E3's null rule version 2 as "
                    "coded (score_flight2.e3_null_rule, flight2_e3worlds.clauses_v2) on the 35 null worlds planted on "
                    "the spent corpus's frame (Best-LR's 20 by flight2_floor.planted, the 15 E3-only by "
                    "flight2_e3worlds.planted; 30 judged, 5 disclosed; no invalid judged world allowed), E3 = job_e3 "
                    "with preflight2.CAL_KW_A12"
                    + ("; on assist17 the Incorrects column is approximate (A3.8: inc = max(attemptCount - 1, 0)), and "
                       "it reaches E3 through the U set and the help column (G2 r2)" if corpus == "assist17" else ""),
            "corpus": corpus, "cache_md5": cache_md5, "commit": commit,
            "e3_null_rule": {k: v for k, v in e3n.items() if k != "sets"} | (
                {"sets": {sn: {x: v[x] for x in v if x != "worlds"} | {"worlds": v["worlds"]}
                          for sn, v in e3n["sets"].items()}} if "sets" in e3n else {}),
            "stress_family_disclosed": (e3n.get("stress_family_disclosed") or {}).get("line"),
            "code_sha256": code, "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "verdict": e3n["verdict"]}


def g6_score(corpus):
    """G6 (G2 M4; A12.2), run by flight2.py --g6 in a process bound to the corpus's cache: e3_null_rule version 2 on
    the 175 fits, written once to out/flight2-e3null-rehearsal-<corpus>.json."""
    import hashlib
    P = F2.paths(f"g6-{corpus}")
    fp = F2.g6_record(corpus)
    if fp.exists():
        raise SystemExit(f"refused: {fp.name} exists")
    setup(P["cache"])
    df, _ = FB.rows("main")
    S = FB.sets(df)[0]
    seeds = {n: sd for _, n, sd in FL.all_worlds()}
    worlds = []
    for fam, name in F2.null_worlds():                       # the registered 20, as now
        y, pt, _ = FL.planted(df, fam, name, seeds[name])
        worlds.append((fam, name, {"y": y, "p_true": pt}))
    now = F2.code_hashes()                          # G2 n3: every e3null job ran at the current code
    stale = [f"{fam}:{name}:f{k}" for fam, name in F2.e3_null_worlds() for k in F2.FOLDS
             if (lambda r: r.get("code_sha256") != now or r.get("code_sha256_start") != now)(
                 json.loads((P["integ"] / f"e3null-{fam}-{name}-f{k}.json").read_text()))]
    if stale:
        raise SystemExit(f"refused: e3null jobs not run at the current code: {stale[:5]} ({len(stale)})")
    try:
        worlds = e3_worlds(G6Src(P), df, worlds)            # + the 15 E3-only worlds, sha-checked
    except IntegrityError as e:
        raise SystemExit(f"refused: {e}")
    e3n = e3_null_rule(G6Src(P), df, S, worlds)
    rec = g6_record(corpus, e3n, hashlib.md5((P["cache"] / "rows-main.npz").read_bytes()).hexdigest(),
                    F2._git("rev-parse", "--short=8", "HEAD")[1].strip(), F2.code_hashes())
    fp.write_text(json.dumps(rec, indent=1, default=float) + "\n")
    print(rec["verdict"])
    print(rec["stress_family_disclosed"])
    return 0 if rec["verdict"] == "E3 NULL RULE V2: PASS" else 1


# ---------------------------------------------------------------- self-tests
def _same(a, b):
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_same(x, z) for x, z in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(float(a) - float(b)) < 1e-12
    return a == b


def selftest_flight1():
    """Flight 1's stored bridge06 outputs through this scorer's core and retention rule, on flight 1's registered
    context, BEFORE the rename: the retention, next-answers and false-mastery strings and flight 1's region."""
    setup(SR.R.F1_ORIG)
    res, C = core(Flight1Src(), "flight1", ctx_registered)
    ref = json.loads((FB.OUT / "flight1.json").read_text())
    rstr, _ = retention_rule(C["rt"])
    cmp = {"retention": (rstr, ref["retention"]["string"]),
           "next_answers_U": (res["next_answers"]["U"]["string"], ref["next_answers"]["U"]["string"]),
           "E3-Best-LR_U": (res["next_answers"]["U"]["E3-Best-LR"], ref["next_answers"]["U"]["E3-Best-LR"]),
           "false_mastery": (res["false_mastery"]["string"], ref["false_mastery"]["all_rows"]["string"]),
           "prediction_region_U": (FB.prediction_region(C["rt"]["U"]), ref["retention"]["prediction_region_U"]),
           "valid": (res["valid_e3_run"], ref["valid_e3_run"])}
    for s in ("U", "all"):
        for m in ("E3", "Best-LR"):
            cmp[f"T_{s}_{m}"] = (C["rt"][s][m]["T"], ref["retention"][s][m]["T"])
            cmp[f"ci_{s}_{m}"] = (C["rt"][s][m]["ci"], ref["retention"][s][m]["ci"])
    bad = [k for k, (a, b) in cmp.items() if not _same(a, b)]
    return {"selftest_flight1": "PASS" if not bad else "FAIL", "mismatches": bad,
            "strings_before_rename": {k: v[0] for k, v in cmp.items() if isinstance(v[0], str)},
            "renamed": {k: rename2(v[0]) for k, v in cmp.items() if isinstance(v[0], str)}}


def selftest_reflight():
    """The re-flight's recorded `floor` and `retention` blocks on spent half A, on the registered 1-28 d context (with
    the 28.0001 edge its short bins use): score_reflight.floor_reading (called) and this scorer's core."""
    setup(HALF_A_RUN / "cache")
    src = HalfASrc()
    res, C = core(src, "selftest-halfA", ctx_registered)
    ref = json.loads((SR.R.RECORDS / "reflight-RESULT.json").read_text())   # the re-flight's records (flights/reflight.py)
    fl = SR.floor_reading(src, C["df"], C["S"])
    cmp = {}
    for mname in ("all", "U (report only)"):
        for k in ("pass", "E3_null_pass", "N", "S", "K"):
            cmp[f"floor_{mname}_{k}"] = (fl[mname][k], ref["floor"][mname][k])
        cmp[f"floor_{mname}_null_mean"] = (fl[mname]["null_mean"], ref["floor"][mname]["null_mean"])
    for s in ("U", "all"):
        for m in ("E3", "Best-LR", "IRT"):
            cmp[f"T_{s}_{m}"] = (C["rt"][s][m]["T"], ref["retention"][s][m]["T"])
            cmp[f"ci_{s}_{m}"] = (C["rt"][s][m]["ci"], ref["retention"][s][m]["ci"])
            cmp[f"reading_{s}_{m}"] = (C["rt"][s][m]["reading"], ref["retention"][s][m]["reading"])
        cmp[f"E3-Best-LR_{s}"] = (C["rt"][s]["E3-Best-LR"]["T"], ref["retention"][s]["E3-Best-LR"]["T"])
    cmp["next_answers_U"] = (res["next_answers"]["U"]["string"], ref["next_answers"]["U"]["string"])
    cmp["false_mastery"] = (res["false_mastery"]["string"], ref["false_mastery"]["string"])
    bad = [k for k, (a, b) in cmp.items() if not _same(a, b)]
    return {"selftest_reflight": "PASS" if not bad else "FAIL", "mismatches": bad, "n_compared": len(cmp),
            "short_bin_edge": "reflight_floor_v3_longbins.SHORT 14-28.0001 (unchanged)"}


def string_forms():
    """Every string form of s6 and A1.11, in flight 1's wording, with the inputs that make it."""
    T = "FLIGHT 1 RETENTION: FAIL: MISSES SHORT-GAP FORGETTING, T -0.011 [-0.017, -0.005], E3 - Best-LR +0.064 [+0.058, +0.070] (ALL ROWS)"
    bc = " (E3 BIAS-CORRECTED U: MISSES SHORT-GAP FORGETTING, T -0.012 [-0.020, -0.004])"
    bc2 = " (E3 BIAS-CORRECTED ALL ROWS: NO SHORT-GAP CONTRAST DETECTED, T -0.004 [-0.010, +0.002])"
    uf = " (U FLOOR: N-centring, S FAIL, report only)"
    sp = " (STATE-ESTIMATOR SPREAD: DEPENDS, dT -0.0031 (U))"
    na_fail = "FLIGHT 1 NEXT ANSWERS: FAIL: N1, N3 (U-STRICT: FAIL: N1) (BEST-LR MAX_ITER 5000: N1 PASS)"
    # Amendment 2 A2.7: the secondary and tertiary suffixes, cycled over the forms
    sh = [" (SECONDARY S-H1: PASS, D -0.047 [-0.061, -0.034])", " (SECONDARY S-H1: NOT READ (prediction))",
          " (SECONDARY S-H1: FAIL, D +0.052 [+0.031, +0.070])", " (SECONDARY S-H1: NOT SEPARATED, D -0.004 [-0.020, +0.012])",
          " (SECONDARY S-H1: NOT READ (positivity))", " (SECONDARY S-H1: NOT READ (control))"]
    te = [" (TERTIARY, EXPLORATORY: T-S4 READ, T-G READ, T-E READ, T-P READ, T-A READ)",
          " (TERTIARY, EXPLORATORY: T-S4 READ, T-G NOT READ, T-E NOT READ, T-P NOT READ, T-A READ)",
          " (TERTIARY, EXPLORATORY: T-S4 NOT READ, T-G READ, T-E READ, T-P READ, T-A NOT READ)"]
    forms = [
        ("FLIGHT 1 RETENTION: PASS", True, "FLIGHT 1 NEXT ANSWERS: PASS", "FALSE MASTERY WITHIN TOLERANCE", "", "", ""),
        ("FLIGHT 1 RETENTION: PASS", True, "FLIGHT 1 NEXT ANSWERS: PASS", "FALSE MASTERY WITHIN TOLERANCE", bc2, uf, sp),
        (T, True, "FLIGHT 1 NEXT ANSWERS: PASS", "FALSE MASTERY WITHIN TOLERANCE", "", "", ""),
        (T, True, na_fail, "FALSE MASTERY OUT OF TOLERANCE OR TOO FEW", bc + bc2, uf, sp),
        (T.replace("MISSES SHORT-GAP FORGETTING", "OVER-PREDICTS FORGETTING").replace("(ALL ROWS)", "(U)"), True,
         "FLIGHT 1 NEXT ANSWERS: PASS", "FALSE MASTERY WITHIN TOLERANCE", "", "", ""),
        (T.replace("MISSES SHORT-GAP FORGETTING", "NO SHORT-GAP CONTRAST DETECTED"), True, "FLIGHT 1 NEXT ANSWERS: PASS",
         "FALSE MASTERY WITHIN TOLERANCE", bc, "", ""),
        ("RETENTION UNINFORMATIVE: NO CONTRAST IN CORPUS (U)", True, "FLIGHT 1 NEXT ANSWERS: PASS",
         "FALSE MASTERY WITHIN TOLERANCE", "", "", ""),
        ("RETENTION UNINFORMATIVE: BAND DOES NOT SEPARATE (ALL ROWS)", True, na_fail, "FALSE MASTERY WITHIN TOLERANCE",
         "", "", ""),
        ("RETENTION NOT READ: FLOOR", True, "FLIGHT 1 NEXT ANSWERS: PASS", "FALSE MASTERY WITHIN TOLERANCE", bc, uf, ""),
        ("RETENTION NOT READ: FLOOR (E3)", True, na_fail, "FALSE MASTERY WITHIN TOLERANCE", "", "", sp),
        ("RETENTION NOT JUDGED: NOT A VALID E3 RUN", False, "FLIGHT 1 NEXT ANSWERS: FAIL: NOT A VALID E3 RUN",
         "FALSE MASTERY NOT JUDGED: NOT A VALID E3 RUN", "", "", ""),
    ]
    rv = [FR.rival_suffix([]), FR.rival_suffix(["SETTLING IN", "R1", "R4"])]     # Amendment 5 A5.5, v2
    return [f + (sh[i % len(sh)], te[i % len(te)], rv[i % len(rv)] if f[0] == "FLIGHT 1 RETENTION: PASS" else "")
            for i, f in enumerate(forms)]


def selftest_rename():
    """A1.9's map on every string form: no flight-1 word or name survives; OVER-PREDICTS is unchanged; the map is
    applied after the clauses (the flight-1-wording strings are what compose_flight2 decides on)."""
    out = {}
    for i, args in enumerate(string_forms()):
        fl, rs = compose_flight2(*args)
        for nm, s in (("flight", fl), ("retention", rs), ("next_answers", args[2])):
            r = rename2(s)
            out[f"{i}:{nm}"] = bool("SHORT-GAP" not in r and "FLIGHT 1" not in r
                                    and r.count("OVER-PREDICTS FORGETTING") == s.count("OVER-PREDICTS FORGETTING")
                                    and r.count("MISSES FORGETTING OVER RETURNS") == s.count("MISSES SHORT-GAP FORGETTING")
                                    and r.count("NO RETURN-GAP CONTRAST DETECTED") == s.count("NO SHORT-GAP CONTRAST DETECTED"))
    out["exact example"] = rename2("FLIGHT 1: RETENTION FAILED: MISSES SHORT-GAP FORGETTING, T -0.011") == \
        "FLIGHT 2: RETENTION FAILED: MISSES FORGETTING OVER RETURNS, T -0.011"
    out["not a string untouched"] = rename2(None) is None
    return {"selftest_rename": "PASS" if all(out.values()) else "FAIL", "checks": out}


def sh1_timing_selftest() -> dict:
    """G2 M2: flight2.sh1_sign_timing on scratch git repositories: sign then anchor reads; anchor then sign, the same
    commit, a sign changed after, an uncommitted edit and no anchor are each refused."""
    import subprocess
    import tempfile
    res = {}

    def repo(steps):
        td = Path(tempfile.mkdtemp(dir=str(SCRATCH_ROOT)))
        g = lambda *a: (lambda r: (r.returncode, r.stdout))(subprocess.run(  # noqa: E731
            ["git", "-C", str(td), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True))
        g("init", "-q")
        for st in steps:
            for name, txt in st.items():
                (td / name).write_text(txt)
            g("add", "-A")
            g("commit", "-q", "-m", "s")
        return td, g
    sign = json.dumps({"sign": -1})
    cases = {"sign then anchor": ([{"sign.json": sign}, {"load.json": "{}"}], True, None),
             "anchor then sign": ([{"load.json": "{}"}, {"sign.json": sign}], False, None),
             "same commit": ([{"sign.json": sign, "load.json": "{}"}], False, None),
             "sign changed after": ([{"sign.json": sign}, {"load.json": "{}"}, {"sign.json": json.dumps({"sign": 1})}],
                                    False, None),
             "uncommitted edit": ([{"sign.json": sign}, {"load.json": "{}"}], False, json.dumps({"sign": 1})),
             "no anchor": ([{"sign.json": sign}], False, None)}
    import shutil
    for name, (steps, want, edit) in cases.items():
        td, g = repo(steps)
        if edit is not None:
            (td / "sign.json").write_text(edit)
        ok, _why = F2.sh1_sign_timing(td / "sign.json", td / "load.json", git=g, root=td)
        res[name] = ok == want
        shutil.rmtree(td)
    return {"pass": all(res.values()), **res}


def selftest_units():
    if FB is None:
        setup(HALF_A_RUN / "cache")      # imports only (flight 1's functions and the floor library); nothing is read
    out = {}
    # M2: the suffix on constructed inputs
    e = lambda lo, hi, t: {"T": t, "ci": [lo, hi], "reading": word([lo, hi])}  # noqa: E731
    pooled = lambda m, se: {"mean": m, "se": se}  # noqa: E731
    rtU, rtA = e(-0.0107, 0.0015, -0.0045), e(-0.0169, -0.0049, -0.0109)
    b_same = {"U": bias_corrected(rtU, pooled(-0.0022, 0.0005)), "all": bias_corrected(rtA, pooled(-0.0022, 0.0005))}
    out["M2 same word on both sets: no suffix"] = bias_corrected_suffix({"U": rtU, "all": rtA}, b_same) == ""
    b_all = {"U": bias_corrected(rtU, pooled(-0.0022, 0.0005)), "all": bias_corrected(rtA, pooled(-0.0080, 0.0005))}
    sfx = bias_corrected_suffix({"U": rtU, "all": rtA}, b_all)
    out["M2 all rows differs: ALL ROWS suffix only"] = (sfx.startswith(" (E3 BIAS-CORRECTED ALL ROWS: NO SHORT-GAP "
                                                                       "CONTRAST DETECTED, T ") and "U:" not in sfx)
    out["M2 three decimals, rounded once"] = bool(re.fullmatch(
        r" \(E3 BIAS-CORRECTED ALL ROWS: NO SHORT-GAP CONTRAST DETECTED, T [+-]\d\.\d{3} \[[+-]\d\.\d{3}, [+-]\d\.\d{3}\]\)", sfx))
    out["M2 CI centre moved, half-width widened"] = bool(
        abs((b_all["all"]["ci"][0] + b_all["all"]["ci"][1]) / 2 - ((rtA["ci"][0] + rtA["ci"][1]) / 2 + 0.0080)) < 1e-15
        and (b_all["all"]["ci"][1] - b_all["all"]["ci"][0]) / 2 > (rtA["ci"][1] - rtA["ci"][0]) / 2)
    rtU2 = e(-0.004, 0.004, 0.0)
    b_both = {"U": bias_corrected(rtU2, pooled(0.006, 0.0005)), "all": bias_corrected(rtA, pooled(-0.0080, 0.0005))}
    s2 = bias_corrected_suffix({"U": rtU2, "all": rtA}, b_both)
    out["M2 both sets: U before ALL ROWS"] = (s2.index("BIAS-CORRECTED U:") < s2.index("BIAS-CORRECTED ALL ROWS:"))
    fl_pass, rs_pass = compose_flight2("FLIGHT 1 RETENTION: PASS", True, "FLIGHT 1 NEXT ANSWERS: PASS",
                                       "FALSE MASTERY WITHIN TOLERANCE", s2, riv_sfx=FR.rival_suffix([]))
    out["M2 on a PASS: suffix after the retention part, verdict unchanged"] = (
        rename2(fl_pass).startswith("FLIGHT 2: RETENTION PASSED" + FR.rival_suffix([]) + " (E3 BIAS-CORRECTED U: ")
        and rs_pass.endswith(s2))
    # Amendment 5 A5.5: the rival suffix is mandatory on a PASS, right after it, and absent on every other reading
    try:
        compose_flight2("FLIGHT 1 RETENTION: PASS", True, "FLIGHT 1 NEXT ANSWERS: PASS", "FALSE MASTERY WITHIN TOLERANCE")
        out["A5.5 a PASS without the rival suffix is refused by compose"] = False
    except ValueError:
        out["A5.5 a PASS without the rival suffix is refused by compose"] = True
    T = "FLIGHT 1 RETENTION: FAIL: MISSES SHORT-GAP FORGETTING, T -0.011 [-0.017, -0.005], E3 - Best-LR +0.064 [+0.058, +0.070] (ALL ROWS)"
    fl_fail, _ = compose_flight2(T, True, "FLIGHT 1 NEXT ANSWERS: FAIL: N1", "FALSE MASTERY WITHIN TOLERANCE", sfx, "", "")
    out["M2 on a FAIL: still RETENTION FAILED, suffix before next answers"] = (
        rename2(fl_fail).startswith("FLIGHT 2: RETENTION FAILED: MISSES FORGETTING OVER RETURNS")
        and fl_fail.index("E3 BIAS-CORRECTED") < fl_fail.index("(NEXT ANSWERS"))
    # m7
    rule_ok = {"N_centring": True, "N_calibration": True, "family_systematic": True, "S": True, "K": True}
    out["m7 passing U floor: no suffix"] = u_floor_suffix(rule_ok) == ""
    out["m7 failing U floor: named clauses"] = u_floor_suffix({**rule_ok, "N_centring": False, "K": False}) == \
        " (U FLOOR: N-centring, K FAIL, report only)"
    # m6
    out["m6 all folds C 1: no note"] = real_c_note({0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}) == ""
    out["m6 folds 1 and 3 chose another C"] = real_c_note({0: 1.0, 1: 10.0, 2: 1.0, 3: 0.1, 4: 1.0}) == \
        " (REAL BEST-LR C != 1 ON FOLDS 1, 3; THE FLOOR USED C 1)"
    # A1.4
    na_pass = {"N1": True, "N2": True, "N3": True}
    out["A1.4 replication PASS"] = replication_record(na_pass, {"F1": True, "F2": True}, True) == "replication on half B: PASS"
    out["A1.4 replication N1 and F2 failing"] = replication_record({**na_pass, "N1": False}, {"F1": True, "F2": False},
                                                                   True) == "replication on half B: FAIL: N1, F2"
    # A1.3
    pw = pass_wording(-0.0351, ["R1", "R4"])
    pw0 = pass_wording(-0.0351, [])
    out["A1.3 PASS wording and m50 line"] = (pw["wording"].endswith("; " + PASS_WORDING)
                                             and pw["m50_line"].endswith("m50 = -0.035")
                                             and abs(SHARE_UNDER_28 - 0.850) < 0.0005)
    _rt = {"U": {"E3": {"T": -0.0123, "ci": [-0.031, 0.006]}, "Best-LR": {"T": -0.0712, "ci": [-0.09, -0.052]}},
           "all": {"E3": {"T": -0.0081, "ci": [-0.015, -0.001]}, "Best-LR": {"T": -0.0655, "ci": [-0.074, -0.057]}}}
    _bp = "BEST-LR WITH PER-KC TIME WINDOWS"
    pwn = pass_wording(-0.0351, ["R1", "R4"], _rt, {_bp: {"string": f"{_bp}: NOT READ (floor)"}})
    out["A9 PASS wording (M3, M4): agent-neutral, rivals excluded only as the whole drop, numbers and comparators beside"] = (
        pw["wording"].startswith("E3, with its gap term fitted on half B's training learners, leaves no detected residual "
                                 "drop at a return out of fold; a rival on the forgetting side is excluded as the whole "
                                 "drop, not as a share of it (rivals not excluded as the whole drop: R1, R4)")
        and "gap term accounts" not in pw["wording"] and "read as forgetting" not in pw["wording"]
        and "read as forgetting" in pw0["wording"]
        and "untested by this flight: R2, R3, R6, R8, R9, R10, R11" in pw0["wording"]
        and "read as forgetting" not in pass_wording(None, None)["wording"]
        and ("out of fold (U: T -0.012 [-0.031, +0.006]; Best-LR -0.071 [-0.090, -0.052]; ALL ROWS: T -0.008 "
             "[-0.015, -0.001]; Best-LR -0.066 [-0.074, -0.057])") in pwn["wording"]
        and pwn["beside"] == f"{_bp}: NOT READ (floor)" and ".70" in pw["mixing_bounds"]
        and "approximate; no mixture was planted" in pw["mixing_bounds"]
        and ".74" in pw["mixing_bounds"])
    out["A10 (m5): R7's share of half B's Best-LR T(U), report only"] = (
        abs(r7_share({"readouts": {"R7": {"cap_T_halfB": -0.0098}}}, _rt)["share"] - 0.0098 / 0.0712) < 1e-12
        and r7_share({"readouts": {}}, _rt) == {"not_read": "missing"}
        and r7_share({"readouts": {"R7": {"cap_T_halfB": -0.01}}}, {"U": {"Best-LR": {"T": 0.01}}})["share"] is None)
    out["A10 (G2 m1): region and replication fallbacks in their grammar"] = bool(
        re.match(GRAMMAR["region"], "untested: NOT READ (error: KeyError)")
        and re.match(GRAMMAR["flight1_replication"], "replication on half B: NOT READ (error: KeyError)"))
    out["A10 (m3): the comparator is reported as Best-LR with per-KC time windows"] = (
        [lb for lb, _ in COMPARATORS] == ["E3 WITHOUT GAP TERM", _bp])
    out["A9 comparator strings in their grammar"] = all(
        re.match(GRAMMAR[lb], comparator_string(lb, r)) for lb, _ in COMPARATORS
        for r in ({"not_read": "missing"}, {"not_read": "floor"}, {"not_read": "error: ValueError"},
                  {"U": {"T": -0.01, "ci": [-0.02, 0.0]}, "all": {"T": 0.004, "ci": [-0.001, 0.009]}}))
    # m1: step 3 never reached after step 2, on 10,000 random CI pairs
    rng = np.random.default_rng(12)
    reached = 0
    for _ in range(10000):
        lo = rng.uniform(-0.1, 0.05)
        hi = lo + rng.uniform(0.0, 0.08)
        el = rng.uniform(-0.06, 0.03)
        eh = el + rng.uniform(0.0, 0.06)
        dl = rng.uniform(-0.02, 0.05)
        r = {"Best-LR": {"ci": [lo, hi], "reading": word([lo, hi])}, "E3": {"ci": [el, eh], "reading": word([el, eh]),
                                                                           "T": (el + eh) / 2},
             "E3-Best-LR": {"ci": [dl, dl + 0.01], "T": dl + 0.005}}
        if FB.retention_steps(r) == "RETENTION UNINFORMATIVE: BAND DOES NOT SEPARATE":
            reached += 1
    out["m1 step 3 never reached on 10,000 random CI pairs"] = reached == 0
    # spread suffix
    out["s4.8 spread within tolerance: no suffix"] = spread_suffix({"U": -0.0008, "all": 0.0024}) == ""
    out["s4.8 spread DEPENDS on all rows"] = spread_suffix({"U": -0.0008, "all": -0.0031}) == \
        " (STATE-ESTIMATOR SPREAD: DEPENDS, dT -0.0031 (ALL ROWS))"
    # GRAMMAR: every form accepted after rename; a mutated one refused
    acc = {}
    for i, args in enumerate(string_forms()):
        fl, rs = compose_flight2(*args)
        acc[f"{i}:flight"] = bool(re.match(GRAMMAR["flight"], rename2(fl)))
        acc[f"{i}:retention"] = bool(re.match(GRAMMAR["retention"], rename2(rs)))
    for s in ("FLIGHT 2 NOT READ: HARNESS", "FLIGHT 2 NOT READ: SCORER ERROR", "FLIGHT 2 NOT READ: INTEGRITY: x",
              "FLIGHT 2 NOT RUN: FLOOR"):
        acc[s] = bool(re.match(GRAMMAR["flight"], s))
    acc["next answers"] = bool(re.match(GRAMMAR["next_answers"], rename2(
        "FLIGHT 1 NEXT ANSWERS: FAIL: N1, N3 (U-STRICT: FAIL: N1) (BEST-LR MAX_ITER 5000: N1 PASS)")))
    acc["replication"] = bool(re.match(GRAMMAR["flight1_replication"], "replication on half B: FAIL: N1, F2"))
    out["GRAMMAR accepts every form"] = all(acc.values())
    good = rename2(compose_flight2(*string_forms()[3])[0])
    muts = [good.replace("FLIGHT 2:", "FLIGHT 1:"), good.replace("MISSES FORGETTING OVER RETURNS", "MISSES SHORT-GAP FORGETTING"),
            good.replace("-0.011", "-0.0110"), good.replace(" (FALSE MASTERY", " (FALSE  MASTERY"),
            good.replace("(ALL ROWS)", "(ALL)"), "FLIGHT 2: RETENTION PASSED (NEXT ANSWERS: PASS)",
            "FLIGHT 2: RETENTION PASSED (STATE-ESTIMATOR SPREAD: DEPENDS, dT -0.003 (U))"]
    rej = {m: not re.match(GRAMMAR["flight"], m) for m in muts}
    out["GRAMMAR refuses mutated strings"] = all(rej.values())
    # compose order (A1.11): 1 bc, 2 U floor, 3 next answers, 4 false mastery, 5 spread
    fl, _ = compose_flight2(*string_forms()[3])
    idx = [fl.index(x) for x in ("E3 BIAS-CORRECTED U", "E3 BIAS-CORRECTED ALL ROWS", "U FLOOR", "NEXT ANSWERS",
                                 "FALSE MASTERY OUT", "STATE-ESTIMATOR", "SECONDARY S-H1", "TERTIARY, EXPLORATORY")]
    out["A1.11 and A2.7 suffix order"] = idx == sorted(idx)
    # A2.7: the secondary and tertiary suffixes are mandatory and tight
    sh_good = " (SECONDARY S-H1: PASS, D -0.047 [-0.061, -0.034])"
    te_good = " (TERTIARY, EXPLORATORY: T-S4 READ, T-G READ, T-E READ, T-P READ, T-A READ)"
    base = "FLIGHT 2: RETENTION PASSED" + FR.rival_suffix([])
    out["A2.7 grammar accepts the plain PASS with both suffixes"] = bool(re.match(GRAMMAR["flight"], base + sh_good + te_good))
    muts2 = {"no tertiary suffix": base + sh_good, "no secondary suffix": base + te_good,
             "secondary after tertiary": base + te_good + sh_good,
             "four decimals in D": base + sh_good.replace("-0.047", "-0.0470") + te_good,
             "PASS with no D": base + " (SECONDARY S-H1: PASS)" + te_good,
             "an unknown NOT READ reason": base + " (SECONDARY S-H1: NOT READ (late))" + te_good,
             "tertiary out of order": base + sh_good + te_good.replace("T-G READ, T-E READ", "T-E READ, T-G READ"),
             "a value inside the tertiary suffix": base + sh_good + te_good.replace("T-S4 READ", "T-S4 READ 0.901"),
             "trailing text": base + sh_good + te_good + " (EXTRA)",
             "a tertiary key missing": base + sh_good + te_good.replace(", T-A READ", ""),
             "spread after the secondary": base + sh_good + " (STATE-ESTIMATOR SPREAD: DEPENDS, dT -0.0031 (U))" + te_good,
             "a bare NOT A VALID E3 RUN with suffixes": "FLIGHT 2: NOT A VALID E3 RUN" + sh_good + te_good,
             "A5.5 a PASS with no rival suffix": "FLIGHT 2: RETENTION PASSED" + sh_good + te_good,
             "A5.5 an unknown rival id": base.replace("none", "R9") + sh_good + te_good,
             "A5.5 an empty rival list": base.replace("none", "") + sh_good + te_good,
             "A5.5 the rival suffix after the secondary": "FLIGHT 2: RETENTION PASSED" + sh_good
                                                          + FR.rival_suffix([]) + te_good,
             "A5.5 the rival suffix on a NOT READ: FLOOR": "FLIGHT 2: RETENTION NOT READ: FLOOR" + FR.rival_suffix([])
                                                           + sh_good + te_good,
             "a suffix without the untested part": "FLIGHT 2: RETENTION PASSED (RIVALS NOT EXCLUDED: none)"
                                                         + sh_good + te_good,
             "a tertiary rival listed as not excluded": base.replace("none;", "R2;") + sh_good + te_good}
    rej2 = {k: not re.match(GRAMMAR["flight"], v) for k, v in muts2.items()}
    out["A2.7 grammar refuses each mutation"] = all(rej2.values())
    rej.update({"A2.7 " + k: v for k, v in rej2.items()})
    # A2.3 reading words and the prediction record
    w = {"PASS": FS.sh1_reading(-0.047, [-0.061, -0.034], -1), "FAIL": FS.sh1_reading(0.05, [0.03, 0.07], -1),
         "NOT SEPARATED": FS.sh1_reading(-0.004, [-0.02, 0.012], -1),
         "mirrored PASS": FS.sh1_reading(0.05, [0.03, 0.07], +1), "mirrored FAIL": FS.sh1_reading(-0.047, [-0.061, -0.034], +1)}
    out["A2.3 reading words"] = (w["PASS"] == "S-H1: PASS, D -0.047 [-0.061, -0.034]"
                                 and w["FAIL"].startswith("S-H1: FAIL, D +0.050") and w["NOT SEPARATED"].startswith(
                                     "S-H1: NOT SEPARATED") and w["mirrored PASS"].startswith("S-H1: PASS")
                                 and w["mirrored FAIL"].startswith("S-H1: FAIL"))
    out["A2.3 gates name themselves"] = all(FS.sh1_reading(0, [0, 0], -1, g) == f"S-H1: NOT READ ({g})"
                                            for g in ("positivity", "control", "prediction"))
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        fp = Path(td) / "flight2-sh1-model-sign.json"
        none_missing = FS.sh1_prediction(fp)[0] is None
        fp.write_text(json.dumps({"sign": 0}))
        none_bad = FS.sh1_prediction(fp)[0] is None
        fp.write_text(json.dumps({"sign": -1}))
        none_no_command = FS.sh1_prediction(fp)[0] is None
        fp.write_text(json.dumps({"sign": -1, "command": "x", "code_sha256": {"patterns.py": "0" * 64}}))
        good_sign = FS.sh1_prediction(fp)[0] == -1
        none_uncommitted = FS.sh1_prediction(fp, committed=lambda _p: False)[0] is None
        none_late = FS.sh1_prediction(fp, timing=lambda _p: (False, "late"))[0] is None
    out["A2.3 prediction record: missing, bad sign, no command, uncommitted and late refused; -1 read"] = (
        none_missing and none_bad and none_no_command and good_sign and none_uncommitted and none_late)
    _t = sh1_timing_selftest()
    out["G2 M2 sign timing in scratch repositories (6 cases: " + ", ".join(k for k in _t if k != "pass") + ")"] = \
        bool(_t["pass"])
    ter = {k: {"string": f"{k}: NOT READ (fields)"} for k in FS.TER_KEYS}
    ter["T-S4"] = {"string": "T-S4: SINK LINE NOT CROSSED, OR 0.901 [0.874, 0.930]"}
    out["A2.7 tertiary suffix READ / NOT READ"] = FS.tertiary_suffix(ter) == (
        " (TERTIARY, EXPLORATORY: T-S4 READ, T-G NOT READ, T-E NOT READ, T-P NOT READ, T-A NOT READ)")
    forms_ok = {k: bool(re.match(GRAMMAR[k], v)) for k, v in {
        "S-H1": w["PASS"], "T-S4": ter["T-S4"]["string"], "T-G": "T-G: DESCRIPTIVE, flagged 0.0026, S1 r -0.295 (control -0.049)",
        "T-E": "T-E: TRADE OFF, r -0.103 [-0.135, -0.078]", "T-P": "T-P: RISES WITH ERRORS, slope +0.020 [+0.018, +0.022]",
        "T-A": "T-A: MORE SLIPS AFTER A HINT, OR 1.363 [1.314, 1.414]"}.items()}
    forms_ok.update({f"{k} NOT READ": bool(re.match(GRAMMAR[k], f"{k}: NOT READ (fields)"))
                     for k in ("T-G", "T-E", "T-P")})
    forms_ok.update({"T-S4 NOT READ": bool(re.match(GRAMMAR["T-S4"], "T-S4: NOT READ (E3)")),
                     "T-A NOT READ": bool(re.match(GRAMMAR["T-A"], "T-A: NOT READ (positivity)"))})
    acc.update({"A2 " + k: v for k, v in forms_ok.items()})
    out["A2 each reading string is in its grammar"] = all(forms_ok.values())
    out["A2 grammar refuses a T-E with a value in the word"] = not re.match(GRAMMAR["T-E"], "T-E: TRADE OFF -0.1, r -0.103 [-0.135, -0.078]")
    out["NOT READ: FLOOR carries no bias-corrected or U-floor suffix"] = "BIAS-CORRECTED" not in compose_flight2(
        *string_forms()[8])[0]
    out["NOT A VALID E3 RUN"] = rename2(compose_flight2(*string_forms()[10])[0]) == "FLIGHT 2: NOT A VALID E3 RUN"
    return {"selftest_units": "PASS" if all(out.values()) else "FAIL", "checks": out,
            "grammar_accepts": acc, "grammar_refuses": rej}


def selftest_spent():
    """On spent half A: the spread (k = 1 reproduces E3's P to 1e-9 against the re-flight's sealed E3; T(U) at k = 1,
    1.5, 2 equals the estimator-spread result to 1e-12 and -.0045 / -.0048 / -.0053 at four decimals, on the
    registered 1-28 d pairing); the relearning offsets reproduce the half-A table; the dose read gives FLAT."""
    setup(HALF_A_RUN / "cache")
    src = HalfASrc()
    df, _ = FB.rows("main")
    n = len(df)
    y = df.correct.values.astype(float)
    S, _, _ = FB.sets(df)
    cur = [src.e3("cur", f) for f in F2.FOLDS]
    P_e3 = SP2._fill(n, cur, ("E3",))["E3"]
    parts = [dict(np.load(ESTSPREAD / f"e3-f{f}.npz")) for f in F2.FOLDS]
    E = gather_spread(parts, n)
    sp = spread(E, P_e3, y, {"U": ctx_registered(df, S["U"])})
    ref = json.loads((F2.OUTD / "estimator-spread-RESULT.json").read_text())
    chk = {"spread k=1 reproduces E3 P to 1e-9": sp["status"] == "computed"}
    if sp["status"] == "computed":
        chk["spread T(U) equals the estimator-spread result to 1e-12"] = all(
            abs(sp["T"]["U"][f"k{k:g}"]["T"] - ref["T"][f"k{k:g}"]["T"]) < 1e-12 for k in K_GRID)
        chk["spread T(U) equals the registered values at four decimals"] = all(
            round(sp["T"]["U"][f"k{k:g}"]["T"], 4) == v for k, v in SPREAD_TU_REGISTERED.items())
        chk["spread dT(U) equals the estimator-spread dT to 1e-12"] = abs(sp["dT_value"]["U"] - ref["dT"]["k2-k1"]["T"]) < 1e-12
    rl = relearning(df, y, P_e3, ~((df.cfa.values == 0) & (df.inc.values == 0) & (df.hints.values >= 1)) & np.isfinite(P_e3))
    import flight2_relearning as RL
    _, recs = RL.legacy_table(df.user_id.values, df.combo.values, df.ts.values, df.cfa.values, df.inc.values,
                              df.hints.values, df.gap_days.values, P_e3)
    leg = recs[(7.0, 28, (2,))]
    chk["relearning: half-A table, 2nd answer after a 7-28 d return -.010 [-.015, -.005]"] = bool(
        round(leg["resid"], 4) == HALF_A_RELEARN["resid"] and tuple(round(x, 4) for x in leg["ci"]) == HALF_A_RELEARN["ci"]
        and round(leg["resid"], 3) == -0.010 and tuple(round(x, 3) for x in leg["ci"]) == (-0.015, -0.005))
    chk["relearning: offsets computed"] = rl["returns"][">=7d"]["2"]["offset"] is not None
    ds = dose([src.e3_fit(f) for f in F2.FOLDS])
    chk["dose read FLAT on half A's stored fits"] = ds["shape"] == "FLAT"
    ds["note"] = ("half A's Delta per fold, unrounded: fold 0 is about +.004, the others 0 (the draft's '0 on all five "
                  "folds' reads the rounded printout); all are below .05, so FLAT")
    return {"selftest_spent": "PASS" if all(chk.values()) else "FAIL", "checks": chk,
            "spread_k1_max_abs": sp.get("k1_max_abs_vs_E3"),
            "spread_T_U": {k: v["T"] for k, v in sp.get("T", {}).get("U", {}).items()},
            "relearning_halfA_offset2_ge7d": rl["returns"][">=7d"]["2"], "dose": ds}


AUDIT_JSON = F2.OUTD / "audit" / "flight2-answerability-2026-11-07.json"


def selftest_secondary():
    """Amendment 2 on spent half A (A2.3-A2.6): S-H1 reproduces the answerability audit's D, levels, learner and error
    counts to 1e-12 and reads PASS against sign -1, its CI (2,000 draws, seed 0) lies within .002 of the audit's (1,000
    draws), its control equals the audit's; T-G, T-E and T-P reproduce the audit's shares and statistics on the same
    fields; T-S4 and T-A compute on the re-flight's E3 P; without the side file T-G, T-E and T-P read NOT READ (fields)
    and T-S4, T-A still run; without E3, T-S4 and T-A read NOT READ (E3); the mastery latch equals a plain loop; T-A's
    OR inverts exactly when its arms are swapped; every string is in its grammar. Half A is spent: these values are
    known (audit), and the T-S4 and T-A values here are disclosed in the amendment."""
    setup(HALF_A_RUN / "cache")
    src = HalfASrc()
    df, _ = FB.rows("main")
    arr = {k: df[k].values for k in ("user_id", "item_id", "combo", "ts", "cfa", "inc", "hints")}
    A = json.loads(AUDIT_JSON.read_text())
    ex = src.extra()
    n = len(df)
    P_e3 = SP2._fill(n, [src.e3("cur", f) for f in F2.FOLDS], ("E3",))["E3"]
    nxt, gap = FS.next_same_combo(arr)
    h = FS.sh1(arr, -1, nxt, gap)
    a = A["H1"]
    chk = {"S-H1 D equals the audit to 1e-12": abs(h["D_top_minus_bottom"] - a["D_top_minus_bottom"]) < 1e-12,
           "S-H1 top and bottom equal the audit": abs(h["top"] - a["top"]) < 1e-12 and abs(h["bottom"] - a["bottom"]) < 1e-12,
           "S-H1 learners and paired errors equal the audit": (h["learners_top"], h["learners_bottom"], h["errors_paired_top"],
                                                               h["errors_paired_bottom"], h["errors_followed_by_hint"]) == (
               a["learners_top"], a["learners_bottom"], a["errors_paired_top"], a["errors_paired_bottom"],
               a["errors_followed_by_hint"]),
           "S-H1 CI within .002 of the audit's": all(abs(x - y) < 0.002 for x, y in zip(h["ci95"], a["D_ci95_learner_bootstrap"])),
           "S-H1 control equals the audit's": abs(h["control_deranged_attainment"]["mean"]
                                                   - a["control_deranged_attainment"]["mean"]) < 1e-12,
           "S-H1 reads PASS on half A (sign -1)": h["string"].startswith("S-H1: PASS, D -0.047"),
           "S-H1 NOT READ (prediction) with no sign": FS.sh1(arr, None, nxt, gap, B=50)["string"] == "S-H1: NOT READ (prediction)"}
    small = dict(arr)
    keep = arr["user_id"] < 150                        # 150 learners: positivity fails by construction
    small = {k: v[keep] for k, v in arr.items()}
    chk["S-H1 NOT READ (positivity) under 200 learners a half"] = FS.sh1(small, -1, B=50)["string"] ==         "S-H1: NOT READ (positivity)"
    T = FS.tertiary(arr, ex, P_e3, nxt, gap)
    g, e, pp = A["gaming"], A["effort"], A["persistence"]
    chk["T-G shares and S1 r equal the audit"] = (
        abs(T["T-G"]["G2_share_analogue"] - g["G2_share_analogue"]) < 1e-15 and T["T-G"]["flagged_rows"] == g["flagged_rows"]
        and abs(T["T-G"]["S1_r"] - g["S1_r_problem_gaming_vs_unflagged_accuracy"]) < 1e-12
        and abs(T["T-G"]["S1_control_deranged_within_learner"]["mean"]
                - g["S1_control_deranged_within_learner (removes placement, keeps who games)"]["mean"]) < 1e-12)
    chk["T-E shares and r equal the audit"] = (
        abs(T["T-E"]["share_rapid_wrong"] - e["share_rapid_wrong"]) < 1e-15
        and abs(T["T-E"]["share_slow_tail"] - e["share_slow_tail"]) < 1e-15
        and abs(T["T-E"]["within_learner_r"] - e["within_learner_r(rapid share, slow share) across days"]) < 1e-12)
    chk["T-P share and logistic slope equal the audit"] = (
        abs(T["T-P"]["share_abandoned"] - pp["share_short_and_returned_later"]) < 1e-15
        and abs(T["T-P"]["slope_logodds_per_wrong_first_attempt_steps_held"]
                - pp["slope_logodds_per_wrong_first_attempt (steps held)"]) < 1e-4)
    chk["T-S4 and T-A computed on E3's P"] = (not T["T-S4"]["string"].startswith("T-S4: NOT READ")
                                              and not T["T-A"]["string"].startswith("T-A: NOT READ"))
    T0 = FS.tertiary(arr, None, P_e3, nxt, gap)
    chk["no side file: T-G, T-E, T-P NOT READ (fields); T-S4, T-A still read"] = (
        all(T0[k]["string"] == f"{k}: NOT READ (fields)" for k in ("T-G", "T-E", "T-P"))
        and T0["T-S4"]["string"] == T["T-S4"]["string"] and T0["T-A"]["string"] == T["T-A"]["string"])
    chk["no E3: T-S4 and T-A NOT READ (E3)"] = (FS.t_s4(arr, nxt, gap, None)["string"] == "T-S4: NOT READ (E3)"
                                                and FS.t_a(arr, nxt, None)["string"] == "T-A: NOT READ (E3)")
    # the mastery latch against a plain loop, on 60 learners
    sub = arr["user_id"] < 60
    ds = {k: v[sub] for k, v in arr.items()}
    fast = FS.mastered(ds)
    slow = np.zeros(int(sub.sum()), bool)
    seen, run_ = {}, {}
    for i in np.lexsort((np.arange(len(ds["ts"])), ds["ts"], ds["combo"], ds["user_id"])):
        kk = (int(ds["user_id"][i]), int(ds["combo"][i]))
        slow[i] = seen.get(kk, False)
        run_[kk] = run_.get(kk, 0) + 1 if (ds["cfa"][i] == 1 and ds["hints"][i] == 0) else 0
        if run_[kk] >= FS.TA_STREAK:
            seen[kk] = True
    chk["T-A mastery latch equals a plain loop"] = bool(np.array_equal(fast, slow))
    rng = np.random.default_rng(5)
    yy, xx, st = rng.random(5000) < 0.3, rng.random(5000) < 0.4, rng.integers(0, 40, 5000)
    o1, _ = FS.mh_or(yy, xx, st)
    o2, _ = FS.mh_or(yy, ~xx, st)
    chk["T-A / T-S4 OR inverts exactly when the arms swap"] = abs(o1 * o2 - 1) < 1e-12
    strs = {"S-H1": h["string"], **{k: T[k]["string"] for k in FS.TER_KEYS}}
    chk["every string in its grammar"] = all(re.match(GRAMMAR[k], v) for k, v in strs.items())
    chk["the tertiary suffix in its grammar"] = bool(re.match(
        "^" + FS.SFX_SH1 + FS.SFX_TER + "$", FS.sh1_suffix(h["string"]) + FS.tertiary_suffix(T)))
    return {"selftest_secondary": "PASS" if all(chk.values()) else "FAIL", "checks": chk,
            "halfA_spent_values": {"S-H1": h["string"], **{k: T[k]["string"] for k in FS.TER_KEYS},
                                   "T-A": {x: T["T-A"].get(x) for x in ("string", "rows_after_hint", "rows_practice_alone",
                                                                         "learners_after_hint", "learners_practice_alone",
                                                                         "slip_rate_after_hint", "slip_rate_practice_alone")},
                                   "T-S4": {x: T["T-S4"].get(x) for x in ("string", "pairs", "hint_rate_after_error",
                                                                           "hint_rate_after_correct")}}}


class FixtureSrc(HalfASrc):
    """FIXTURE for a dry reading on spent half A: the re-flight's spent run in flight 2's shape. E3's null fits are the
    re-flight's three sealed null fits (null-a/b/c) and, for the other 17 registered worlds, STAND-INS (the Best-LR
    world's own out-of-fold predictions, not E3); for the 15 E3-only worlds (A12), the world's own p_true; the spread arrays are the estimator-spread fits. It exercises the code
    path only; its numbers mean nothing and are written to scratch, never printed."""
    label = "FIXTURE: spent half A in flight 2's shape (stand-ins for 17 E3 null fits)"

    def __init__(self, root=HALF_A_RUN):
        super().__init__(root)
        self.P = {"target": "rehearse-A", "real": False, "cache": root / "cache", "keep": "A",
                  "structure": F2.paths("rehearse-A")["structure"]}
        self._paths = {(f, n): p for f, n, p in FL.halfA_worlds()}

    def floor_world(self, fam, name=None):
        if name is None:                                   # score_reflight.floor_reading's one-argument call
            return super().floor_world(fam)
        if fam == "phi":
            return dict(np.load(self.root / "cache" / "jobs" / f"floor-world-{name}.npz"))
        return dict(np.load(self._paths[(fam, name)]))

    def _fold_rows(self, f):
        z = np.load(self.root / "cache" / "rows-main.npz")
        u = z["user_id"]
        return np.flatnonzero(np.isin(u, KT.folds(np.unique(u))[f]))

    def e3null(self, fam, name, f):
        if fam == "plain" and name in ("null-a", "null-b", "null-c"):
            return self.floor_est(name, f)
        rows = self._fold_rows(f)
        if fam in E3W.E3_ONLY_FAMILIES:                    # A12: a STAND-IN (the world's own p_true, as if E3 knew it)
            if not hasattr(self, "_pt"):
                self._pt = {}
            if (fam, name) not in self._pt:
                _, R, _, _ = FL.libs()
                self._pt[(fam, name)] = E3W.planted(FB.rows("main")[0], fam, E3W.e3_only_seed(fam, name), R)[1]
            return {"rows": rows, "E3": self._pt[(fam, name)][rows]}
        return {"rows": rows, "E3": self.floor_world(fam, name)["pred"][rows]}

    def e3null_record(self, fam, name, f):
        r = {"all_finite": True, "clipped_share": 0.0, "error": None, "gap_converged": [True]}
        if not hasattr(self, "_sha"):                      # A12.2 (d): the sha a job would have recorded (all 35)
            _, R, _, _ = FL.libs()
            df_, _ = FB.rows("main")
            seeds = {n_: sd for _, n_, sd in FL.all_worlds()}
            self._sha = {(f_, n_): E3W.world_sha(*_planted_any(df_, f_, n_, R, seeds)) for f_, n_ in F2.e3_null_worlds()}
        r["world_sha256"] = self._sha[(fam, name)]
        return r

    def spread(self, f):
        return dict(np.load(ESTSPREAD / f"e3-f{f}.npz"))

    def e3nogap(self, f):            # Amendment 9: a STAND-IN (null-a's E3 fit) to run the comparator's path only
        e = self.floor_est("null-a", f)
        return e["rows"], e["E3"]

    def blrplus(self, f):            # Amendment 9: the same STAND-IN; it reads only once the Best-LR+ floor passes
        return self.e3nogap(f)


def selftest_dry():
    """A dry reading on the FIXTURE (spent half A, stand-ins): reading() runs end to end, every string is well formed,
    and the result's blocks are present. Written to scratch only; the reading is not printed."""
    setup(HALF_A_RUN / "cache")
    t0 = time.time()
    res = reading(FixtureSrc(), "selftest-halfA")
    st = strings(res)
    form = {k: bool(re.match(GRAMMAR[k], v)) for k, v in st.items() if k in GRAMMAR}
    need = ("floor_in_flight", "floor_of_record", "e3_null_rule", "retention", "bias_corrected", "state_estimator_spread",
            "flight1_replication", "long_gap_line_at_reading", "per_bin_report_only", "dose_s4_5", "relearning_s4_6",
            "strata_U_report_only", "secondary", "tertiary")
    riv_ok = len((res.get("secondary") or {}).get("rivals", {}).get("readouts", {})) == len(FR.IDS) and \
        "DECOMPOSITION" in st
    out_fp = F2.SCR2 / "fixture-dry-reading.json"
    out_fp.parent.mkdir(parents=True, exist_ok=True)
    out_fp.write_text(json.dumps(res, indent=1, default=float))
    ok = all(form.values()) and all(k in res for k in need) and res["state_estimator_spread"].get("status") == "computed" \
        and riv_ok
    return {"selftest_dry": "PASS" if ok else "FAIL", "strings_well_formed": form,
            "missing_blocks": [k for k in need if k not in res],
            "spread_status": res["state_estimator_spread"].get("status"), "written_to": str(out_fp),
            "seconds": round(time.time() - t0), "note": "FIXTURE with stand-ins: numbers are not read or printed"}


def _md_tolerant(res):
    """Amendment 11: write_md on a pass_wording with neither m50_line nor beside (a shape no guard writes) still writes."""
    fp = F2.SCR2 / "selftest-errors-md-tolerant.md"
    try:
        write_md(fp, {**res, "pass_wording": {"wording": "x"}})
        return fp.exists()
    except BaseException:
        return False


def selftest_errors():
    """(G2 m2): on the spent half-A fixture, core once; then an exception injected into each report-only part
    in turn (FR.inputs, FR.rivals_block, FR.tertiary_extra, FD.read, FD.decompose). Each must read NOT READ (error:
    RuntimeError) where it sits, the strings stay in the grammar, the retention string decided before is unchanged and a
    PASS with the rival suffix composes and parses. reading() must call rival_block_safe."""
    import inspect
    setup(HALF_A_RUN / "cache")
    src = FixtureSrc()
    res, C = core(src, "selftest-halfA", ctx_judged)
    df, y, preds, valid, rt = C["df"], C["y"], C["preds"], C["valid"], C["rt"]
    rstr0, _ = retention_rule(rt)
    chk = {"reading() calls rival_block_safe, not rival_block": "rival_block_safe(src, df, y, preds, valid)" in
           inspect.getsource(reading) and "rv = rival_block(src" not in inspect.getsource(reading)}

    def boom(*a, **k):
        raise RuntimeError("injected (self-test)")
    targets = [(FR, "inputs"), (FR, "rivals_block"), (FR, "tertiary_extra"), (FD, "read"), (FD, "decompose")]
    for mod, name in targets:
        real = getattr(mod, name)
        setattr(mod, name, boom)
        try:
            rv = rival_block_safe(src, df, y, preds, valid)
            ok = True
        except BaseException:
            rv, ok = None, False
        finally:
            setattr(mod, name, real)
        key = f"{mod.__name__}.{name} raises"
        if not ok:
            chk[key + ": the block survives"] = False
            continue
        dec = rv["decomposition"]["string"]
        if name in ("inputs", "rivals_block"):
            hit = all(o["string"] == f"{rid}: NOT READ (error: RuntimeError)" for rid, o in rv["readouts"].items()) \
                and rv["suffix"] == FR.rival_suffix(list(FR.IDS))
        elif name == "tertiary_extra":
            hit = rv["extra"].get("not_read") == "error: RuntimeError" and len(rv["readouts"]) == len(FR.IDS)
        else:
            hit = dec == "DECOMPOSITION: NOT READ (error: RuntimeError)" and len(rv["readouts"]) == len(FR.IDS)
        strs_ok = all(re.match(GRAMMAR[f"RIVAL {rid}"], o["string"]) for rid, o in rv["readouts"].items()) and bool(
            re.match(GRAMMAR["DECOMPOSITION"], dec))
        fl, rs = compose_flight2("FLIGHT 1 RETENTION: PASS", True, "FLIGHT 1 NEXT ANSWERS: PASS",
                                 "FALSE MASTERY WITHIN TOLERANCE", sh1_sfx=" (SECONDARY S-H1: NOT READ (prediction))",
                                 ter_sfx=" (TERTIARY, EXPLORATORY: T-S4 READ, T-G READ, T-E READ, T-P READ, T-A READ)",
                                 riv_sfx=rv["suffix"])
        prim = retention_rule(rt)[0] == rstr0 and bool(re.match(GRAMMAR["flight"], rename2(fl)))
        chk[key + ": NOT READ (error) where it sits, strings in the grammar, primary verdict untouched"] = bool(
            hit and strs_ok and prim)
    # Amendment 9 (M1): a whole reading with every secondary and tertiary point raising at once (run 1),
    # then the pairing and the two suffixes (run 2). Each reads NOT READ (error: RuntimeError) where it sits, every string
    # stays in the grammar and the retention string is the one core() decided.
    G = globals()
    runs = {"run 1": [(G, "spread"), (FS, "sh1"), (FS, "tertiary"), (G, "per_bin"), (G, "dose"), (G, "relearning"),
                      (G, "strata_report"), ("src", "e3nogap"), ("src", "blrplus")],
            "run 2": [(FS, "next_same_combo"), (FS, "sh1_suffix"), (FS, "tertiary_suffix")],
            "run 3": [(FS, "sh1_suffix"), (FS, "tertiary_suffix")]}     # Amendment 10 (G2 m2): the suffixes alone
    E = "NOT READ (error: RuntimeError)"
    for run, pts in runs.items():
        s2 = FixtureSrc()
        saved = []
        for mod, name in pts:
            if mod == "src":
                setattr(s2, name, boom)
            elif mod is G:
                saved.append((mod, name, G[name]))
                G[name] = boom
            else:
                saved.append((mod, name, getattr(mod, name)))
                setattr(mod, name, boom)
        try:
            r2 = reading(s2, "selftest-halfA")
            st2, crash = strings(r2), None
        except BaseException as e:
            r2, st2, crash = None, {}, repr(e)[:200]
        finally:
            for mod, name, real in saved:
                if mod is G:
                    G[name] = real
                else:
                    setattr(mod, name, real)
        if crash:
            chk[f"A9 {run}: reading() survives"] = crash
            continue
        sec, ter = r2["secondary"], r2["tertiary"]
        here = {}
        if run == "run 1":
            here["spread"] = r2["state_estimator_spread"]["status"] == f"NOT READ (error: RuntimeError)"
            here["S-H1"] = sec["S-H1"]["string"] == f"S-H1: {E}"
            here["tertiary"] = all(ter[k]["string"] == f"{k}: {E}" for k in FS.TER_KEYS)
            for k in ("per_bin_report_only", "dose_s4_5", "relearning_s4_6", "strata_U_report_only"):
                here[k] = (r2.get(k) or {}).get("not_read") == "error: RuntimeError"
            for label, _ in COMPARATORS:
                here[label] = sec["comparators"][label]["string"] == f"{label}: {E}"
        elif run == "run 3":
            fb_s = " (SECONDARY S-H1: NOT READ (error: RuntimeError))"
            fb_t = " (TERTIARY, EXPLORATORY: " + ", ".join(f"{k} NOT READ" for k in FS.TER_KEYS) + ")"
            here["S-H1 read, not an error"] = "(error:" not in sec["S-H1"]["string"]
            here["tertiary read, not an error"] = all("(error:" not in ter[k]["string"] for k in FS.TER_KEYS)
            here["the genuine suffixes differ from the fallbacks"] = (
                FS.sh1_suffix(sec["S-H1"]["string"]) != fb_s and FS.tertiary_suffix(ter) != fb_t)
            here["sh1_suffix's guard fires"] = r2["suffixes"]["S-H1"] == fb_s
            here["tertiary_suffix's guard fires"] = r2["suffixes"]["tertiary"] == fb_t
        else:
            here["pairing: S-H1"] = sec["S-H1"]["string"] == f"S-H1: {E}"
            here["pairing: the type and message carried (G2 m3)"] = (
                "injected" in (sec["S-H1"].get("error") or "") and "injected" in (ter.get("error") or ""))
            here["pairing: tertiary"] = all(ter[k]["string"] == f"{k}: {E}" for k in FS.TER_KEYS)
            fl2 = r2["flight"]
            here["suffixes"] = "(SECONDARY S-H1: NOT READ (error: RuntimeError))" in fl2 or \
                not r2["retention"]["string_flight1_wording"].startswith("FLIGHT 1 RETENTION")
        form = all(re.match(GRAMMAR[k], v) for k, v in st2.items() if k in GRAMMAR)
        prim = r2["retention"]["string_flight1_wording"] == rstr0
        for k, v in here.items():
            chk[f"A9 {run}: {k} reads NOT READ (error) where it sits"] = bool(v)
        chk[f"A9 {run}: every string in the grammar"] = bool(form)
        chk[f"A9 {run}: the retention string is the one core() decided"] = bool(prim)
    # Amendment 11 (n1), run 4: on a PASS, pass_wording raises. The retention rule is forced to PASS on the
    # fixture (the only way a fixture reaches the PASS branch); the fallback must carry pass_wording's fields, every
    # string stays in the grammar, and write_md must write RESULT.md (to scratch) with the fallback wording.
    real_rule, real_pw = G["retention_rule"], G["pass_wording"]
    G["retention_rule"] = lambda rt_: ("FLIGHT 1 RETENTION: PASS", None)
    G["pass_wording"] = boom
    try:
        r4, crash4 = reading(FixtureSrc(), "selftest-halfA"), None
    except BaseException as e:
        r4, crash4 = None, repr(e)[:200]
    finally:
        G["retention_rule"], G["pass_wording"] = real_rule, real_pw
    if crash4:
        chk["A11 run 4: reading() survives a raising pass_wording on a PASS"] = crash4
    else:
        pw4 = r4.get("pass_wording") or {}
        chk["A11 run 4: the fallback reads NOT READ (error) in pass_wording's shape"] = (
            pw4.get("wording") == E and all(k in pw4 for k in ("m50_line", "beside")))
        md4 = F2.SCR2 / "selftest-errors-run4-RESULT.md"
        md4.parent.mkdir(parents=True, exist_ok=True)
        if md4.exists():
            md4.unlink()
        try:
            write_md(md4, r4)
            txt = md4.read_text()
            chk["A11 run 4: RESULT.md is written with the fallback"] = (
                f"PASS wording (A1.3): {E}; {pw4['m50_line']}." in txt)
        except BaseException as e:
            chk["A11 run 4: RESULT.md is written with the fallback"] = repr(e)[:200]
        chk["A11 run 4: every string in the grammar"] = all(
            re.match(GRAMMAR[k], v) for k, v in strings(r4).items() if k in GRAMMAR)
        chk["A11 run 4: write_md tolerates a pass_wording of any shape"] = _md_tolerant(r4)
    ok = all(v is True for v in chk.values())
    return {"selftest_errors": "PASS" if ok else "FAIL", "checks": chk,
            "note": "FIXTURE (spent half A); the injected exceptions are RuntimeError"}


def _diag_truth_variant():
    """diag/g6_slopes_offset.py's `draws` and `truth_variant` (worlds), compiled from that file's text without
    importing the module (its import rebinds $FLIGHT2_SCRATCH and it is not pinned), for the bit-for-bit check."""
    import ast
    src = (HERE / "diag" / "g6_slopes_offset.py").read_text()
    tree = ast.parse(src)
    fns = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("draws", "truth_variant")]
    assert len(fns) == 2, "diag functions not found"
    ns = {"np": np}
    exec(compile(ast.Module(body=fns, type_ignores=[]), "g6_slopes_offset.py", "exec"), ns)
    return ns["truth_variant"]


def selftest_e3v2():
    """Amendment 12 part 2 on spent half A (no fit, no sealed file): the 15 E3-only worlds bit for bit
    (flight2_e3worlds.selftest, with diag/g6_slopes_offset.truth_variant), the rule's arithmetic against a hand
    computation (selftest_arith: one invalid judged world fails on validity, its pair dropped), _null_y's resolution
    (every E3-only (family, name) from flight2_e3worlds, every registered world bit-equal to flight2_floor.planted),
    e3_worlds refusing a world whose sha differs by one bit of y, the version-2 strings and the stress line in their
    grammar, a dry version-2 reading on the FIXTURE (35 worlds, strings well formed, the known-misses line written),
    and the stress line and known-misses sentence raising in turn with the retention string unchanged."""
    setup(HALF_A_RUN / "cache")
    df, _ = FB.rows("main")
    _, R, _, _ = FL.libs()
    chk = {}
    w = E3W.selftest(df, R, FL, _diag_truth_variant())
    chk.update({f"worlds: {k}": v for k, v in w["checks"].items()})
    ar = E3W.selftest_arith()
    chk.update({f"arith: {k}": v for k, v in ar["checks"].items()})
    seeds = {n: sd for _, n, sd in FL.all_worlds()}
    reg_eq = all(all(np.array_equal(a_, b_) for a_, b_ in zip(F2._null_y(df, f_, n_)[:2],
                                                             FL.planted(df, f_, n_, seeds[n_])[:2]))
                 for f_, n_ in F2.null_worlds())
    chk["_null_y: the registered 20 bit-equal to flight2_floor.planted (the A11 path)"] = reg_eq
    e3o = all(all(np.array_equal(a_, b_) for a_, b_ in zip(F2._null_y(df, f_, n_)[:2], E3W.planted(df, f_, s_, R)))
              for f_, n_, s_ in E3W.E3_ONLY)
    chk["_null_y: every E3-only (family, name) from flight2_e3worlds"] = e3o
    chk["_null_y: slopes_twin s2001 differs from the registered slopes s2001"] = not np.array_equal(
        F2._null_y(df, "slopes_twin", "s2001")[1], F2._null_y(df, "slopes", "s2001")[1])
    src = FixtureSrc()
    worlds20 = [(f_, n_, dict(zip(("y", "p_true"), FL.planted(df, f_, n_, seeds[n_])[:2]))) for f_, n_ in F2.null_worlds()]
    chk["e3_worlds: 35 worlds when every sha matches"] = len(e3_worlds(src, df, worlds20)) == 35

    class Flip(FixtureSrc):
        def e3null_record(self, fam, name, f):
            r = super().e3null_record(fam, name, f)
            if (fam, name, f) == ("itemfreq_real", "s3003", 2):
                y, pt = E3W.planted(df, fam, 3003, R)
                y = y.copy()
                y[0] ^= 1                                    # one bit of y
                r["world_sha256"] = E3W.world_sha(y, pt)
            return r
    try:
        e3_worlds(Flip(), df, worlds20)
        chk["e3_worlds refuses a one-bit flip of y"] = False
    except IntegrityError as e:
        chk["e3_worlds refuses a one-bit flip of y"] = "itemfreq_real:s3003" in str(e) and "[2]" in str(e)
    w20f = [(f_, n_, ({"y": z["y"] ^ (np.arange(len(z["y"])) == 0), "p_true": z["p_true"]} if n_ == "s2004" else z))
            for f_, n_, z in worlds20]
    try:
        e3_worlds(src, df, w20f)
        chk["e3_worlds refuses a registered world one bit off its jobs' (the registered 20 too)"] = False
    except IntegrityError as e:
        chk["e3_worlds refuses a registered world one bit off its jobs' (the registered 20 too)"] = "slopes:s2004" in str(e)
    # the dry reading, version 2, and the report-only parts raising
    res = reading(FixtureSrc(), "selftest-halfA")
    st = strings(res)
    e3r = res.get("e3_null_rule") or {}
    chk["dry: the reading runs version 2 on 35 worlds"] = e3r.get("version") == 2 and bool(
        re.match(E3W.V2_GRAMMAR, e3r.get("verdict", "")))
    chk["dry: the stress line is in its grammar"] = bool(re.match(E3W.STRESS_GRAMMAR, (e3r.get(
        "stress_family_disclosed") or {}).get("line", "")))
    chk["dry: every string well formed"] = all(bool(re.match(GRAMMAR[k], v)) for k, v in st.items() if k in GRAMMAR)
    chk["dry: the known-misses line is written"] = str(res.get("known_misses_line", "")).startswith("E3 flies with")
    G = globals()
    real_sl, real_km = E3W.stress_line, G["known_misses"]

    def boom(*a, **k):
        raise RuntimeError("injected (A12 self-test)")
    E3W.stress_line, G["known_misses"] = boom, boom
    try:
        r2 = reading(FixtureSrc(), "selftest-halfA")
        ok2 = True
    except BaseException:
        r2, ok2 = {}, False
    finally:
        E3W.stress_line, G["known_misses"] = real_sl, real_km
    chk["errors: the reading survives a raising stress line and known-misses sentence"] = ok2
    chk["errors: the retention string is unchanged"] = ok2 and r2["retention"]["string"] == res["retention"]["string"] \
        and r2["flight"] == res["flight"]
    chk["errors: each reads NOT READ (error: RuntimeError)"] = ok2 and r2.get("known_misses_line") == \
        "NOT READ (error: RuntimeError)" and r2["e3_null_rule"]["stress_family_disclosed"]["line"].endswith(
        "NOT READ (error: RuntimeError)")
    fp = F2.SCR2 / "selftest-e3v2.md"
    fp.parent.mkdir(parents=True, exist_ok=True)
    write_md(fp, res)
    md = fp.read_text()
    chk["write_md: the known-misses, stress and false-mastery lines"] = ("Known misses (A12.3): E3 flies with" in md
                                                                         and "ITEM-FREQUENCY STRESS FAMILY" in md
                                                                         and "False mastery, read beside" in md)
    pw = pass_wording(-0.03, ["R1"], None, None, {"sets": {"all": {
        "itemfreq_real_paired_mean_ci": {"mean": 0.0023, "ci": [0.001, 0.0036]},
        "slopes_paired_mean_ci": {"mean": -0.0013, "ci": [-0.003, 0.0004]}}},
        "stress_family_disclosed": {"line": "ITEM-FREQUENCY STRESS FAMILY (report only): x"}})
    km = pw["known_misses"]
    chk["pass_wording: H_r and H_s printed with their t-CIs, the stress line and the margin"] = (
        "+0.0023 [+0.0010, +0.0036]" in km and "-0.0013 [-0.0030, +0.0004]" in km and "+.0023 against a limit of .0025"
        in km and "ITEM-FREQUENCY STRESS FAMILY (report only): x" in km)
    cov, fm, lab = recovery_ranges()
    chk["pass_wording: recovery numbers labelled by their source"] = (lab in km and f"{cov[0]:.2f}-{cov[1]:.2f}" in km)
    # recovery_ranges recomputes from the job records and falls back on anything off (code check of parts 1 and 2)
    import gzip
    import tempfile
    G = globals()
    td = Path(tempfile.mkdtemp(dir=str(F2.SCR2)))
    now = {f: F2.sha(F2.ROOT / f) for f in RECOVERY_CODE}
    fl = {"d_freq_n": 30, "gap_dose_free": True, "gap_refit_ftol": 1e-10, "gap_term": "step+dose@all",
          "item_pool": ["eb", 1.0]}

    def fake(wt, s_, o_, c80=0.6, code=None, flown=None):
        bins = {b: {"tot": {"cnt": 100, "c80": c80 * 100 + (10 if b == "32+" else 0)}} for b in
                ("1", "2-3", "4-7", "8-15", "16-31", "32+")}
        w = {wn: {"bins": bins, "fm": {"n_hi": 100, "n_hi_wrong": 20 + o_}} for wn in ("W1off", "W2")}
        (td / f"{wt}-a12-seed{s_}-obs{o_}.json.gz").write_bytes(gzip.compress(json.dumps(
            {"world": wt, "seed": s_, "obs": o_, "code_sha256": code or now, "job": {"flown": flown or fl},
             "worlds": w}).encode()))
    real_runs, real_comm = G["RECOVERY_RUNS"], F2.committed
    try:
        G["RECOVERY_RUNS"], F2.committed = td, (lambda p_: True)
        for wt, s_, o_ in RECOVERY_JOBS:
            fake(wt, s_, o_)
        c_, f_, l_ = recovery_ranges()
        chk["recovery: ranges recomputed from eight committed job records"] = (
            abs(c_[0] - 0.6) < 1e-12 and abs(c_[1] - 0.7) < 1e-12 and abs(f_[0] - 0.2) < 1e-12
            and abs(f_[1] - 0.21) < 1e-12 and l_.startswith("from the committed A12 recovery job records"))
        fake("plain", 39, 1, code={**now, RECOVERY_E3_PATH[0]: "0" * 64})
        chk["recovery: a job off the current E3 code falls back to the registered ranges, labelled"] = recovery_ranges()[2] == \
            "(registered E3, before Amendment 12)"
        # MAJOR 1: the runner and the recovery machinery are hashed too (each fails on the E3-path-only test)
        fake("plain", 39, 1, code={k: v for k, v in now.items() if k != RECOVERY_RUNNER})
        chk["recovery: a job record without the runner's sha256 falls back"] = recovery_ranges()[2].startswith(
            "(registered")
        fake("plain", 39, 1, code={**now, RECOVERY_RUNNER: "0" * 64})
        chk["recovery: a job run by a runner other than the current one falls back"] = recovery_ranges()[2].startswith(
            "(registered")
        fake("plain", 39, 1, code={**now, (layout.MODEL_REL + '/world.py'): "0" * 64})
        chk["recovery: a job run on a simulator other than the current one falls back"] = recovery_ranges()[
            2].startswith("(registered")
        fake("plain", 39, 1)
        chk["recovery: restored opens the recomputed ranges"] = recovery_ranges()[2].startswith("from the committed")
        fake("plain", 39, 1, flown={**fl, "d_freq_n": None})
        chk["recovery: a job without the A12 options falls back"] = recovery_ranges()[2].startswith("(registered")
        (td / "plain-a12-seed39-obs1.json.gz").unlink()
        chk["recovery: a missing job falls back"] = recovery_ranges()[2].startswith("(registered")
        fake("plain", 39, 1)
        F2.committed = lambda p_: p_.name != "plain-a12-seed0-obs0.json.gz"
        chk["recovery: an uncommitted job record falls back"] = recovery_ranges()[2].startswith("(registered")
    finally:
        G["RECOVERY_RUNS"], F2.committed = real_runs, real_comm
        import shutil
        shutil.rmtree(td, ignore_errors=True)
    return {"selftest_e3v2": "PASS" if all(chk.values()) else "FAIL", "checks": chk,
            "failed": [k for k, v in chk.items() if not v], "recovery_label_now": lab}


def selftest_sealed():
    """MAJOR 2: _sealed on a temporary run folder (no corpus, nothing sealed of any real run is touched):
    it opens a listed, unchanged file only while read-open holds at that call, and the flag, the RUN-OPEN record, the
    manifest read-open checked and the file's own listed sha256 all hold; each removed in turn refuses even with the
    flag set. flight2.read_open and the real run's commit checks are exercised with flight2.read_open and
    flight2.committed replaced, then restored."""
    import shutil
    import tempfile
    chk = {}
    F2.SCR2.mkdir(parents=True, exist_ok=True)
    td = Path(tempfile.mkdtemp(dir=str(F2.SCR2)))
    saved_open, saved_comm, saved_ro = dict(_OPEN), F2.committed, F2.read_open
    P = {"root": td, "sealed": td / "sealed", "manifests": td / "manifests", "integ": td / "integrity", "real": False,
         "target": "rehearse-A"}
    gate = {"holds": True}
    F2.read_open = lambda target="halfB": ((True, "selftest: held") if gate["holds"] and target == "rehearse-A"
                                           else (False, "selftest: a gate stopped holding"))

    def opens(name="e3-cur-f0.npz"):
        try:
            return _sealed(name) == P["sealed"] / name
        except SystemExit:
            return False

    def manifest(files):
        P["manifests"].mkdir(parents=True, exist_ok=True)
        (P["manifests"] / "MANIFEST.json").write_text(json.dumps({"files": [
            {"path": str(f.relative_to(td)), "sha256": F2.sha(f)} for f in files]}))
        return F2.sha(P["manifests"] / "MANIFEST.json")
    try:
        for d in ("sealed", "integ"):
            P[d].mkdir(parents=True, exist_ok=True)
        a, b = P["sealed"] / "e3-cur-f0.npz", P["sealed"] / "e3-cur-f1.npz"
        a.write_bytes(b"sealed a")
        b.write_bytes(b"sealed b")
        (P["integ"] / "load.json").write_text("{}")
        (td / "outside.npz").write_bytes(b"x")
        ms = manifest([a, b])
        _OPEN.update(ok=False, P=P, manifest_sha=ms)
        chk["flag unset: refused"] = opens() is False
        _OPEN.update(ok=True, P=P, manifest_sha=None)
        chk["flag set but no manifest sha256 taken at read-open: refused (the flag alone does not open)"] = (
            opens() is False)
        _OPEN.update(ok=True, P=P, manifest_sha=ms)
        chk["flag, RUN-OPEN record, manifest and listed file: opens"] = opens() is True
        gate["holds"] = False
        chk["read-open stops holding during the reading: refused at the next sealed file"] = opens() is False
        gate["holds"] = True
        chk["read-open holding again: opens"] = opens() is True
        b.write_bytes(b"sealed b, changed")
        chk["a sealed file changed since the manifest: refused"] = opens("e3-cur-f1.npz") is False
        chk["the unchanged neighbour still opens"] = opens() is True
        b.write_bytes(b"sealed b")
        (P["sealed"] / "e3-cur-f2.npz").write_bytes(b"not listed")
        chk["a file the manifest does not list: refused"] = opens("e3-cur-f2.npz") is False
        chk["a path leaving the sealed folder: refused"] = opens("../outside.npz") is False
        chk["a missing sealed file: refused"] = opens("e3-cur-f9.npz") is False
        manifest([a])
        chk["the manifest changed since read-open: refused"] = opens() is False
        manifest([a, b])
        chk["the manifest restored byte for byte: opens"] = opens() is True
        (P["integ"] / "load.json").unlink()
        chk["no RUN-OPEN record (integrity/load.json): refused"] = opens() is False
        (P["integ"] / "load.json").write_text("{}")
        P["real"] = True
        F2.committed = lambda p_: p_.name != "load.json"
        chk["real run, RUN-OPEN record not committed: refused"] = opens() is False
        F2.committed = lambda p_: p_.name != "MANIFEST.json"
        chk["real run, manifest not committed: refused"] = opens() is False
        F2.committed = lambda p_: True
        chk["real run, both committed: opens"] = opens() is True
    finally:
        F2.committed, F2.read_open = saved_comm, saved_ro
        _OPEN.clear()
        _OPEN.update(saved_open)
        shutil.rmtree(td, ignore_errors=True)
    chk["the door is closed again after the self-test"] = _OPEN.get("ok") is False
    return {"selftest_sealed": "PASS" if all(chk.values()) else "FAIL", "checks": chk,
            "failed": [k for k, v in chk.items() if not v]}


def selftest_all(which):
    t0 = time.time()
    rep = {}
    fns = {"flight1": selftest_flight1, "reflight": selftest_reflight, "rename": selftest_rename,
           "units": selftest_units, "spent": selftest_spent, "dry": selftest_dry, "secondary": selftest_secondary,
           "errors": selftest_errors, "e3v2": selftest_e3v2, "sealed": selftest_sealed}
    for k in which:
        rep[k] = fns[k]()
    verdicts = [v for r in rep.values() for kk, v in r.items() if kk.startswith("selftest")]
    rep["verdict"] = "SCORE SELF-TESTS: PASS" if all(v == "PASS" for v in verdicts) else "SCORE SELF-TESTS: FAIL"
    rep["seconds"] = round(time.time() - t0)
    rep["unpinned_modules"] = F2.closure()
    rep["code_sha256"] = F2.code_hashes()
    rep["run_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return rep


def main(argv):
    if "--placeholder" in argv:
        return placeholder()
    if "--read" in argv:
        r = score("halfB")
        return r if isinstance(r, int) else 0
    if "--rehearse" in argv:
        return rehearse()
    if "--g6-score" in argv:
        return g6_score(argv[argv.index("--g6-score") + 1])
    pick = [k for k, flag in (("flight1", "--selftest-flight1"), ("reflight", "--selftest-reflight"),
                              ("rename", "--selftest-rename"), ("units", "--selftest-units"),
                              ("spent", "--selftest-spent"), ("dry", "--selftest-dry"),
                              ("secondary", "--selftest-secondary"), ("errors", "--selftest-errors"),
                              ("e3v2", "--selftest-e3v2"), ("sealed", "--selftest-sealed")) if flag in argv]
    if "--selftest" in argv:
        pick = ["rename", "units", "spent", "secondary", "reflight", "dry", "errors", "e3v2",
                "sealed"]                                                                    # flight 1's: own process
    if pick:
        rep = selftest_all(pick)
        if "--selftest" in argv:        # flight 1's self-test needs flight 1's cache: its own process, merged here
            import subprocess
            r = subprocess.run([sys.executable, str(Path(__file__)), "--selftest-flight1"], capture_output=True,
                               text=True, env=dict(os.environ, FLIGHT1_SCRATCH=str(SR.R.F1_ORIG)))
            try:
                rep["flight1"] = json.loads(r.stdout)["flight1"]
            except Exception as e:
                rep["flight1"] = {"selftest_flight1": "FAIL", "error": repr(e)[:200], "stderr": r.stderr[-500:]}
            ok = all(v == "PASS" for x in rep.values() if isinstance(x, dict)
                     for kk, v in x.items() if kk.startswith("selftest"))
            rep["verdict"] = "SCORE SELF-TESTS: PASS" if ok else "SCORE SELF-TESTS: FAIL"
        print(json.dumps(rep, indent=1, default=float))
        if "--selftest" in argv:
            SELFTEST_OUT.write_text(json.dumps(rep, indent=1, default=float) + "\n")
        return 0 if rep["verdict"].endswith("PASS") else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
