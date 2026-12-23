"""The re-flight of `next-answers` (flight 1's hop again, with the bundle) on KDD Cup Algebra I 2006-07 half A: gates,
jobs, manifests and the run-once rule. Scorer: score_reflight.py (opens a sealed file only through `read_open()` here).
Registration: reviews/<date>-reflight-registration.md (the reviewed, non-DRAFT file; the draft is
reviews/2026-11-06-reflight-registration-DRAFT.md). Rule source for the gates: that registration, s7 and s9.

DATA (CLAUDE.md "Data never enters this repo"):
  algebra0607  KDD Cup 2010 Algebra I 2006-07 train (`kddcup2010-algebra0607`, $KDD_ALGEBRA0607; DataShop ds4524 terms,
               research use, no redistribution). HELD OUT. Half A is the re-flight's corpus, half B is never opened
               (reflight_split.py v1). Read only through reflight_loader.py, only after RUN-OPEN, and only half A.
               Nothing in this module has been run on it.
  bridge06     KDD Cup 2010 Bridge to Algebra 2006-07 train (`kddcup2010-bridge06`, $KDD_BRIDGE06; same terms), SPENT by
               flight 1. The rehearsal of the full run path runs here, through the loader's half-drop path with
               the bridge06-only rehearsal salt; H0 runs here with --keep all. The gates do not apply to it.
Per-row data (the row cache, baseline and E3 predictions, planted worlds) stay in $REFLIGHT_SCRATCH; they never go
through git or to a rented machine (DataShop terms; pre-flight Amendment 3). Only aggregates, integrity records (no
outcome statistic), manifests (hashes) and the reading go to out/.

THE TWO GATES (algebra0607 only; registration s7, s9):
  RUN-OPEN   (1) exactly one reviewed registration reviews/*-reflight-registration.md (no DRAFT in the name), committed
             unchanged, carrying the line `Half A may be opened: yes` (the loader checks the same line);
             (2) exactly one review reviews/*-reflight-registration-review.md, committed unchanged, with exactly one
             `Verdict:` line reading `Verdict: APPROVED` or `Verdict: APPROVED WITH CONDITIONS ...`; WITH CONDITIONS
             also needs a `Conditions: <N>` line in the review and, in the registration, a last `Review conditions met:`
             line listing 1..N once each with a commit that is an ancestor of HEAD;
             (3) the registration's LAST `Bundle pre-flight verdict: <text>` line equals, verbatim, the `verdict` field
             of the pre-flight result file (default out/preflight2-RESULT.json; a later amendment may name another on a
             last `Bundle pre-flight result file: <repo path>` line), that file is committed unchanged, and its verdict
             begins `BUNDLE PRE-FLIGHT: GO` (a NO-GO keeps the gate shut until an amendment names a GO result);
             (4) the M6 rehearsal record out/reflight-m6-rehearsal.json committed, verdict `M6 REHEARSAL: PASS`;
             (5) the H0 record out/reflight-h0.json committed, verdict `H0: PASS`, its recorded sha256 of every
             harness-path file (H0_FILES) equal to the file now;
             (6) the full-path rehearsal record out/reflight-fullpath-rehearsal.json committed, verdict
             `FULL-PATH REHEARSAL: PASS`, recorded at the sha256 of every PINNED file now;
             (7) the independent code check committed, its pins equal to the files now (review condition 4: the check
             comes BEFORE any half-A job, so no fix can be forced after outcomes are on disk).
             Run-open lets the jobs run once: the loader on half A, the baselines, the E3 fits (sealed), the floor.
  READ-OPEN  run-open, plus: the run's manifest out/sealed/reflight/MANIFEST.json committed, equal to its blob at the
             commit that added it (written once, never rewritten), listing exactly the expected outputs, each of
             which re-hashes to its entry; every job's integrity record present and committed; the independent code
             check reviews/*-reflight-code-check.md (exactly one), committed unchanged, with exactly one line
             `Verdict: CODE CHECKED` and a line `sha256 <path> <hash>` for every file in PINNED, each equal to the file
             now AND to the code hashes every job recorded when it ran (so the runs used the checked code).
             Only read-open lets score_reflight.py open a sealed file.

RUN ONCE: every job refuses when its output (or its integrity record) exists, and takes an exclusive lock while it
runs; every attempt is logged (attempts.ndjson). A crash with no output may be re-run after a fix; an invalid run
(C7) is recorded and final. The manifest is written once (`open(..., "x")`) and refuses an incomplete set.

    python3 reflight.py --corpus algebra0607 --gates            # run-open and read-open with their reasons
    python3 reflight.py --corpus algebra0607 --run --workers 4  # after RUN-OPEN: load, then every job, then manifest
    python3 reflight.py --corpus bridge06 --run --workers 2     # the full-path rehearsal on spent bridge06 half A
    python3 reflight.py --h0 --workers 2                        # H0 on spent bridge06 (--keep all); out/reflight-h0.json
    python3 reflight.py --corpus <c> --plan                     # the job list and the expected local run time
    python3 reflight.py --gate-selftest                         # gate mutations on temporary copies (nothing opened)
One core per process (OMP/BLAS threads 1); `--workers` processes at once (the fits are independent: folds in
parallel). Env: $REFLIGHT_SCRATCH (scratch root), $FLIGHT1_SCRATCH (flight 1's own scratch, read only, for H0).
    python3 reflight.py --reproduce --h0 --workers 2                        # the port: H0 first, then
    python3 reflight.py --reproduce --corpus algebra0607 --run --workers 2  # the run, then score_reflight.py --reproduce

PORT (learning-simulator, 28 Nov 2026). This file is the re-flight's registered driver as flown, copied into the public
simulator. The jobs, the rule and every verdict string are unchanged, E0 (the prior-only arm of E3's model) included.
What the copy cannot carry is the programme's git history: the registration, its
review, the code check and the committed records the gates read. So the gates can no longer open on algebra0607 here,
and `--reproduce` (env REFLIGHT_REPRODUCE=1, passed to every job) runs the spent half A the way the rehearsal runs spent
bridge06: run-open and read-open hold as "spent corpus (reproduction)", every record and manifest stays in
$REFLIGHT_SCRATCH, and the jobs are checked against the code as it is now (PINNED lists this repository's files). H0
must still pass (`--h0`, against a flight 1 run's scratch in $FLIGHT1_SCRATCH and its outputs in $FLIGHT1_OUT) before
the scorer reads. README.md in this folder records the reproduction.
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

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent                                  # model/: the loader, the split, preflight2, E3
ROOT = HERE.parents[1]
FB_DIR = HERE                                        # flight1_bridge06.py sits beside this file
GATE = "reflight"
RSCR = Path(os.environ.get("REFLIGHT_SCRATCH", "/tmp/reflight"))
F1_ORIG = Path(os.environ.get("FLIGHT1_SCRATCH", "/tmp/flight1-bridge06"))   # flight 1's own scratch (read only)
F1_OUT = Path(os.environ.get("FLIGHT1_OUT", str(F1_ORIG / "out")))           # flight 1's outputs (harness.json)
REPRODUCE = os.environ.get("REFLIGHT_REPRODUCE") == "1"    # the port's spent-corpus mode (PORT, above)
RECORDS = RSCR / "records"                           # the records the flown run kept in the study's out/ folder
REVIEWS = RECORDS / "reviews"
M6_FILE = RECORDS / "reflight-m6-rehearsal.json"
H0_FILE = RECORDS / "reflight-h0.json"
FULLPATH_FILE = RECORDS / "reflight-fullpath-rehearsal.json"
PF_RESULT_DEFAULT = "out/preflight2-RESULT.json"
REPRO_NOTE = RSCR / "reproduction-note.md"           # stands for the registration in --reproduce (the loader's gate)
OPEN_LINE = "Half A may be opened: yes"

# The model that flies (registration s2): flight 1's E3, the accepted configuration (preflight2.CAL_KW) + sparse-item EB pooling
# (preflight2.ITEM_POOL) + the gap term below, through preflight2.run_e3 (pinned, code-checked with the pre-flight).
GAP_FORM = "step+dose@all"
FOLDS = range(5)
VARIANTS = ("cur", "none", "fast")
MODELS = ("IRT", "Best-LR")
FLOOR_WORLDS = ("null-a", "null-b", "null-c", "phi0.15", "phi0.3", "phi0.6")   # flight1_bridge06.FLOOR_WORLDS
NULLS = ("null-a", "null-b", "null-c")
LR_ITER_BESIDE = 5000
# the raw file's identity (the programme's data registry; flight 1's README, "Data"): checked
# by bytes and MD5 before the loader runs, so the run reads the registered file and no other
FILE_ID = {"algebra0607": ("KDD_ALGEBRA0607", 546631752, "0123660549c5cff5ebf351705d6c14e4"),
           "bridge06": ("KDD_BRIDGE06", 819909067, "ab7fcfe9cd131f82c468ffd26ab0152a")}

# Every file the run and the reading execute (`closure()` checks nothing else is imported). In the port these are this
# repository's files; the flown run pinned the programme's study copies of the same code.
PINNED = ("model/flights/reflight.py", "model/flights/score_reflight.py", "model/reflight_loader.py",
          "model/reflight_split.py", "model/preflight2.py", "model/score_preflight2.py", "model/estimator.py",
          "model/e3_core.py", "model/e3_forgetting_laws.py", "model/flights/flown_forgetting.py",
          "model/flights/flight1_bridge06.py", "model/flights/dry_flight.py", "model/flights/retention_v2.py",
          "model/flights/kt_check.py", "model/flights/reflight_rehearsal.py", "model/layout.py", "shared/paths.py")
# H0's code path: the loader and flight 1's harness job (registration s4, open question 4)
H0_FILES = ("model/reflight_loader.py", "model/reflight_split.py", "model/flights/flight1_bridge06.py",
            "model/flights/kt_check.py", "shared/paths.py")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def code_hashes(files=PINNED) -> dict:
    return {f: sha(ROOT / f) for f in files}


def closure() -> list:
    """Repo modules this process has loaded that PINNED does not list (must be empty: nothing unchecked runs)."""
    got = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and f.endswith(".py") and str(Path(f).resolve()).startswith(str(ROOT) + os.sep):
            got.add(str(Path(f).resolve().relative_to(ROOT)))
    return sorted(got - set(PINNED))


# ---------------------------------------------------------------- where things live
def paths(corpus: str) -> dict:
    """Real run (algebra0607): records and manifests in the repo, per-row data in scratch. Rehearsal (bridge06):
    everything in scratch, so the rehearsal can never write where the real run writes."""
    real = corpus == "algebra0607"
    root = RSCR / ("algebra0607-A" if real else "rehearsal-bridge06-A")
    rec = RECORDS if real else root                  # the port: no record goes to a repository folder
    return {"corpus": corpus, "real": real and not REPRODUCE, "root": root, "cache": root / "cache",
            "jobs": root / "cache" / "jobs", "sealed": root / "sealed",
            "integ": (rec / "reflight-integrity") if real else root / "integrity",
            "manifests": (rec / "sealed" / GATE) if real else root / "manifests",
            "result_json": (rec / "reflight-RESULT.json") if real else root / "RESULT.json",
            "result_md": (rec / "reflight-RESULT.md") if real else root / "RESULT.md",
            "logs": root / "logs"}


def job_list() -> list:
    """Every job after the load: the baselines first, then the E3 fits (longest), so the pool's tail is short."""
    j = [f"harness:{m}:{f}" for m in MODELS for f in FOLDS]      # first: short, and H2/H3 fail early
    j += [f"e3:{v}:{f}" for v in VARIANTS for f in FOLDS]
    j += [f"floor-est:{n}:{f}" for n in NULLS for f in FOLDS]
    j += [f"lr{LR_ITER_BESIDE}:{f}" for f in FOLDS]
    j += [f"floor-world:{w}" for w in FLOOR_WORLDS]
    return j


def outputs(job: str, P: dict) -> dict:
    """{'out': [files the job writes], 'record': integrity record or None, 'sealed': bool}."""
    k = job.split(":")
    if k[0] == "e3":
        stem = f"e3-{k[1]}-f{k[2]}"
        return {"out": [P["sealed"] / f"{stem}.npz", P["sealed"] / f"{stem}.json"], "record": P["integ"] / f"{stem}.json",
                "sealed": True}
    if k[0] == "floor-est":
        stem = f"floor-{k[1]}-f{k[2]}"
        return {"out": [P["sealed"] / f"{stem}.npz"], "record": P["integ"] / f"{stem}.json", "sealed": True}
    if k[0] == "harness":
        stem = f"harness-main-{k[1]}-f{k[2]}"
        return {"out": [P["jobs"] / f"{stem}.npy", P["jobs"] / f"{stem}.json"], "record": None, "sealed": False}
    if k[0] == f"lr{LR_ITER_BESIDE}":
        stem = f"harness-main-Best-LR-iter{LR_ITER_BESIDE}-f{k[1]}"
        return {"out": [P["jobs"] / f"{stem}.npy", P["jobs"] / f"{stem}.json"], "record": None, "sealed": False}
    if k[0] == "floor-world":
        stem = f"floor-world-{k[1]}"
        return {"out": [P["jobs"] / f"{stem}.npz", P["jobs"] / f"{stem}.json"], "record": None, "sealed": False}
    raise SystemExit(f"unknown job {job}")


CACHE_FILES = ("rows-main.npz", "rows-no10.npz", "rows.json", "load.json", "users-main.txt", "users-no10.txt",
               "kept-ids.txt")


def expected(P: dict) -> list:
    """Every file the reading depends on, relative to the run root."""
    out = [f"cache/{f}" for f in CACHE_FILES]
    for j in job_list():
        o = outputs(j, P)
        if o["record"] is not None and o["record"].exists() and json.loads(o["record"].read_text()).get("error"):
            continue     # an invalid fit (C7) that raised: recorded, final, and it wrote no output
        out += [str(p.relative_to(P["root"])) for p in o["out"]]
    return sorted(out)


# ---------------------------------------------------------------- git helpers
def _git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout


def _commit_ok(c):
    return (bool(re.fullmatch(r"[0-9a-f]{7,40}", c)) and _git("cat-file", "-e", f"{c}^{{commit}}")[0] == 0
            and _git("merge-base", "--is-ancestor", c, "HEAD")[0] == 0)


def committed(path: Path) -> bool:
    """Tracked and unchanged against HEAD (a file, or every file under a directory)."""
    rel = str(path.resolve().relative_to(ROOT))
    return (_git("ls-files", "--error-unmatch", rel)[0] == 0 and _git("diff", "--quiet", "HEAD", "--", rel)[0] == 0
            and not _git("ls-files", "--others", "--exclude-standard", "--", rel)[1].strip())


def added_blob_equal(path: Path) -> tuple:
    """Append-only check: the file equals its blob at the commit that first added it."""
    rel = str(path.resolve().relative_to(ROOT))
    rc, out = _git("log", "--diff-filter=A", "--format=%H", "--", rel)
    commits = out.split()
    if rc != 0 or not commits:
        return False, "never committed"
    first = commits[-1]
    rc, txt = _git("show", f"{first}:{rel}")
    return (rc == 0 and txt == path.read_text()), first[:8]


# ---------------------------------------------------------------- gate parts (each takes text so it can be mutated)
def find_one(pattern: str, draft_ok=False):
    hits = sorted(p for p in glob.glob(str(REVIEWS / pattern)) if draft_ok or "DRAFT" not in Path(p).name)
    if len(hits) != 1:
        return None, f"{len(hits)} files match reviews/{pattern} (exactly one is required)"
    return Path(hits[0]), "found"


def last_line(text: str, prefix: str):
    ls = [l[len(prefix):].strip() for l in text.splitlines() if l.startswith(prefix)]
    return ls[-1] if ls else None


def review_verdict(review_text: str, reg_text: str, review_added: str | None = None):
    vs = [l.strip() for l in review_text.splitlines() if l.startswith("Verdict:")]
    if len(vs) != 1:
        return False, f"the review must carry exactly one 'Verdict:' line (has {len(vs)})"
    v = vs[0]
    if v == "Verdict: APPROVED":
        return True, "review APPROVED"
    if not v.startswith("Verdict: APPROVED WITH CONDITIONS"):
        return False, f"review verdict is not APPROVED: {v!r}"
    m = re.search(r"^Conditions: (\d+)\s*$", review_text, flags=re.M)
    if not m:
        return False, "APPROVED WITH CONDITIONS needs a 'Conditions: <N>' line in the review"
    n = int(m.group(1))
    line = last_line(reg_text, "Review conditions met:")
    if line is None:
        return False, "no 'Review conditions met:' line in the registration"
    pairs = re.findall(r"\b(\d+) ([0-9a-f]{7,40})\b", line)
    if sorted(int(a) for a, _ in pairs) != list(range(1, n + 1)):
        return False, f"conditions line lists {sorted(int(a) for a, _ in pairs)}, not 1..{n}"
    bad = [c for _, c in pairs if not _commit_ok(c)]
    if bad:
        return False, f"conditions line names commits that are not ancestors of HEAD: {bad}"
    if review_added:                                      # code check m8: a condition is met after the review
        early = [c for _, c in pairs if _git("merge-base", "--is-ancestor", review_added, c)[0] != 0]
        if early:
            return False, f"conditions met by commits that do not descend from the review's commit: {early}"
    return True, f"review APPROVED WITH CONDITIONS, conditions 1-{n} met with commits"


def preflight_verdict(reg_text: str):
    """(ok, why). Reads the pre-flight result's `verdict` field only (never any other field)."""
    line = last_line(reg_text, "Bundle pre-flight verdict:")
    if line is None:
        return False, "no 'Bundle pre-flight verdict:' line"
    if line == "PENDING":
        return False, "the pre-flight verdict line reads PENDING"
    rel = last_line(reg_text, "Bundle pre-flight result file:") or PF_RESULT_DEFAULT
    rel = rel.strip("`")
    fp = ROOT / rel
    if not fp.exists():
        return False, f"pre-flight result file {rel} missing"
    if not committed(fp):
        return False, f"pre-flight result file {rel} is not committed unchanged"
    try:
        got = json.loads(fp.read_text())["verdict"]
    except Exception as e:
        return False, f"pre-flight result unreadable: {e!r}"
    if got != line:
        return False, "the registration's pre-flight verdict line differs from the result file's verdict"
    if not got.startswith("BUNDLE PRE-FLIGHT: GO"):
        return False, "the bundle pre-flight did not read GO (NO-GO clause: amend with the fixed bundle first)"
    return True, "pre-flight GO, verbatim from " + rel


def record_ok(fp: Path, want: str):
    if not fp.exists():
        return False, f"{fp.name} missing"
    if not REPRODUCE and not committed(fp):
        return False, f"{fp.name} not committed unchanged"
    v = json.loads(fp.read_text()).get("verdict")
    return (v == want), f"{fp.name}: {v}"


def h0_ok():
    ok, why = record_ok(H0_FILE, "H0: PASS")
    if not ok:
        return ok, why
    rec = json.loads(H0_FILE.read_text())
    bad = [f for f in H0_FILES if rec.get("code_sha256", {}).get(f) != sha(ROOT / f)]
    if bad:
        return False, f"harness-path files changed since H0 (re-run --h0): {bad}"
    return True, why + " at the current harness-path code"


def fullpath_ok():
    """The full-path rehearsal (score_reflight.py --rehearse) passed at the code that is pinned now."""
    ok, why = record_ok(FULLPATH_FILE, "FULL-PATH REHEARSAL: PASS")
    if not ok:
        return ok, why
    if json.loads(FULLPATH_FILE.read_text()).get("code_sha256") != code_hashes():
        return False, "pinned files changed since the full-path rehearsal (re-run it)"
    return True, why + " at the current code"


def run_open(corpus: str):
    if corpus == "bridge06":
        return True, "spent corpus (rehearsal): the gates do not apply", None
    if REPRODUCE:                                    # the port: half A was spent by the flown re-flight
        if not REPRO_NOTE.exists():
            REPRO_NOTE.parent.mkdir(parents=True, exist_ok=True)
            REPRO_NOTE.write_text("# Re-flight reproduction (public port)\n\nHalf A was spent by the flown re-flight; "
                                  "this run reproduces it from the public code.\n\n" + OPEN_LINE + "\n")
        return True, "spent corpus (reproduction): the gates do not apply", REPRO_NOTE
    reg, why = find_one("*-reflight-registration.md")
    if reg is None:
        return False, why, None
    rv, why = find_one("*-reflight-registration-review.md")
    if rv is None:
        return False, why, reg
    if not (committed(reg) and committed(rv)):
        return False, "the registration or its review has uncommitted changes", reg
    rt = reg.read_text()
    if OPEN_LINE not in rt.splitlines():
        return False, f"the registration lacks the line '{OPEN_LINE}'", reg
    rc, out = _git("log", "--diff-filter=A", "--format=%H", "--", str(rv.resolve().relative_to(ROOT)))
    review_added = out.split()[-1] if rc == 0 and out.split() else None
    checks = [review_verdict(rv.read_text(), rt, review_added), preflight_verdict(rt),
              record_ok(M6_FILE, "M6 REHEARSAL: PASS"), h0_ok(), fullpath_ok(), pins()[:2]]
    for ok, w in checks:
        if not ok:
            return False, w, reg
    return True, "; ".join(w for _, w in checks), reg


def pins(text: str | None = None):
    """(ok, why, {path: sha256}) from the independent code check."""
    if text is None:
        cc, why = find_one("*-reflight-code-check.md")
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


def manifest_ok(P: dict):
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
    """Every job's integrity record exists (committed, for the real run) and the code it ran with is `pinned`."""
    for j in job_list():
        o = outputs(j, P)
        rec = o["record"] if o["record"] is not None else P["integ"] / ("job-" + j.replace(":", "-") + ".json")
        if not rec.exists():
            return False, f"no integrity record for {j}"
        r = json.loads(rec.read_text())
        want = {k: pinned[k] for k in PINNED}
        if r.get("code_sha256") != want or r.get("code_sha256_start") != want:
            return False, f"{j} ran with code other than the pinned code (start or end)"
        if r.get("unpinned_modules") != []:
            return False, f"{j} loaded repo code outside PINNED: {r.get('unpinned_modules')}"
    lr = P["integ"] / "load.json"           # code check M1: the load is checked like every job
    if not lr.exists():
        return False, "no integrity record for the load"
    r = json.loads(lr.read_text())
    want = {k: pinned[k] for k in PINNED}
    if r.get("code_sha256") != want or r.get("code_sha256_start") != want:
        return False, "the load ran with code other than the pinned code"
    if r.get("loader_unpinned_modules") != [] or r.get("unpinned_modules") != []:
        return False, "the load ran repo code outside PINNED"
    if not (r.get("file") or {}).get("checked"):
        return False, "the load record does not show the raw file's bytes and MD5 checked"
    rj = json.loads((P["cache"] / "rows.json").read_text())
    if r.get("md5") != rj.get("md5"):
        return False, "the load record's cache MD5 differs from rows.json"
    if P["real"] and not committed(P["integ"]):
        return False, "out/reflight-integrity/ is not committed unchanged"
    return True, "every job's record and the load's present, run at the pinned code"


def read_open(corpus: str):
    P = paths(corpus)
    ok, why, reg = run_open(corpus)
    if not ok:
        return False, why
    ok2, why2 = manifest_ok(P)
    if not ok2:
        return False, why2
    if P["real"]:
        ok3, why3, pinned = pins()
    else:   # rehearsal: no code check exists; the jobs must agree with the code as it is now
        ok3, why3, pinned = True, "rehearsal: jobs checked against the current code", code_hashes()
    if not ok3:
        return False, why3
    ok4, why4 = records_ok(P, pinned)
    if not ok4:
        return False, why4
    return True, f"{why}; {why2}; {why3}; {why4}"


def gates(corpus):
    r = run_open(corpus)
    print("RUN-OPEN:", "open" if r[0] else "shut", "-", r[1])
    q = read_open(corpus)
    print("READ-OPEN:", "open" if q[0] else "shut", "-", q[1])
    return 0 if q[0] else 3


# ---------------------------------------------------------------- run once
def _attempt(P, job, status, **kw):
    P["integ"].mkdir(parents=True, exist_ok=True)
    with open(P["integ"] / "attempts.ndjson", "a") as fh:
        fh.write(json.dumps({"job": job, "status": status, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                             **kw}, default=str) + "\n")


def _lock(P, job):
    """True if the job may run now: no output, no record, no other copy running."""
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
    """Subprocesses see the run cache as flight 1's scratch, so flight1_bridge06's jobs and rows() read it."""
    return dict(os.environ, FLIGHT1_SCRATCH=str(P["cache"]), REFLIGHT_SCRATCH=str(RSCR))


# ---------------------------------------------------------------- jobs (run in a subprocess with _env)
def _frame():
    sys.path.insert(0, str(MODEL))
    sys.path.insert(0, str(HERE))
    import preflight2 as PF
    FB = PF.flight1()
    assert Path(FB.SCR).resolve() == Path(os.environ["FLIGHT1_SCRATCH"]).resolve()
    return PF, FB


def job_e3(P, variant, fold, null=None):
    """The bundle's E3 (preflight2.run_e3: the accepted configuration + item_pool eb 1 + the gap term) on one fold; on real
    outcomes (e3) or a null floor world's planted outcomes (floor-est, the C2 null rule)."""
    import numpy as np
    PF, FB = _frame()
    KT = FB.kt()
    df, _ = FB.rows("main")
    users = df.user_id.values
    te = np.isin(users, KT.folds(np.unique(users))[fold])
    if null is None:
        y, stem, arms = df.correct.values, f"e3-{variant}-f{fold}", variant == "cur"
    else:
        y, stem, arms = FB.planted_world(df, null)[0], f"floor-{null}-f{fold}", False
    t0 = time.time()
    out, fitted, integ = PF.run_e3(df, y, te, GAP_FORM, arms=arms, variant=variant)
    P["sealed"].mkdir(parents=True, exist_ok=True)
    if out is not None:
        if null is not None:
            out = {"rows": out["rows"], "E3": out["E3"]}
        np.savez_compressed(P["sealed"] / f"{stem}.npz", **out)
        if null is None:
            (P["sealed"] / f"{stem}.json").write_text(json.dumps(fitted, indent=1, default=float))
    rec = {"job": stem, "label": "SEALED E3 FIT (" + ("planted null world" if null else "real outcomes") + ")",
           "corpus": P["corpus"], "variant": variant, "fold": fold, "world": null, "gap_term": GAP_FORM,
           "item_pool": list(PF.ITEM_POOL), "seconds": round(time.time() - t0),
           "code_sha256_start": _START.get("code"), "code_sha256": code_hashes(),
           "unpinned_modules": closure(), **integ}
    P["integ"].mkdir(parents=True, exist_ok=True)
    (P["integ"] / f"{stem}.json").write_text(json.dumps(rec, indent=1, default=float))
    return rec


def job_lr_beside(P, fold):
    """A1.5: Best-LR at the C the harness chose for this fold, max_iter 5000 (printed beside N1, never judged)."""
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


_START = {}


def job_flight1(P, job):
    """Flight 1's harness and floor-world jobs, IN THIS PROCESS (code check M3: so closure() measures what ran):
    flight1_bridge06.job_harness / job_floor_world, unchanged, and the done-json its main() writes."""
    _, FB = _frame()
    k = job.split(":")
    FB.JOBS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if k[0] == "harness":
        name, r = f"harness-main-{k[1]}-f{k[2]}", FB.job_harness("main", k[1], int(k[2]))
    else:
        name, r = f"floor-world-{k[1]}", FB.job_floor_world(k[1])
    r["seconds"] = round(time.time() - t0)
    (FB.JOBS / f"{name}.json").write_text(json.dumps(r, indent=1, default=float))   # as flight1_bridge06.main
    return {"job": job, "via": f"flight1_bridge06.{'job_harness' if k[0] == 'harness' else 'job_floor_world'} "
                              "(unchanged, in process)"}


def run_job(P, job):
    """One job in this process (the orchestrator starts it as a subprocess with _env)."""
    if not _lock(P, job):
        log("skip (done or running):", job)
        return 0
    _START["code"] = code_hashes()          # code check M3: hashed at the start and at the end
    _attempt(P, job, "start")
    t0 = time.time()
    k = job.split(":")
    try:
        if k[0] in ("harness", "floor-world"):
            rec = job_flight1(P, job)
        elif k[0] == "e3":
            rec = job_e3(P, k[1], int(k[2]))
        elif k[0] == "floor-est":
            rec = job_e3(P, "cur", int(k[2]), null=k[1])
        elif k[0] == f"lr{LR_ITER_BESIDE}":
            rec = {"job": job, **job_lr_beside(P, int(k[1]))}
        else:
            raise SystemExit(f"unknown job {job}")
        if outputs(job, P)["record"] is None:   # a job record for the unsealed jobs (code hashes, time)
            P["integ"].mkdir(parents=True, exist_ok=True)
            keep = {x: rec[x] for x in ("job", "via", "fold", "converged") if x in rec}   # no outcome statistic (m6)
            (P["integ"] / ("job-" + job.replace(":", "-") + ".json")).write_text(json.dumps(
                {**keep, "seconds": round(time.time() - t0), "code_sha256_start": _START["code"],
                 "code_sha256": code_hashes(), "unpinned_modules": closure()}, indent=1, default=float))
        _attempt(P, job, "done", seconds=round(time.time() - t0), valid=rec.get("valid"))
        return 0
    except Exception as e:   # a crash with no output may be re-run after a fix (flight 1's C5)
        _attempt(P, job, "crashed (no output)", error=repr(e)[:300])
        raise
    finally:
        _unlock(P, job)


# ---------------------------------------------------------------- the load, the pool, the manifest
def load(P, reg):
    if (P["cache"] / "load.json").exists() and (P["integ"] / "load.json").exists():   # code check M2: both
        log("load done")
        return
    lk = P["root"] / "locks" / "load.running"            # code check m9
    lk.parent.mkdir(parents=True, exist_ok=True)
    try:
        open(lk, "x").close()
    except FileExistsError:
        raise SystemExit("refused: a load is running (locks/load.running)")
    try:
        _load(P, reg)
    finally:
        lk.unlink(missing_ok=True)


def _load(P, reg):
    start = code_hashes()
    sys.path.insert(0, str(ROOT))
    from shared.paths import data_path
    env_var, n_bytes, want_md5 = FILE_ID[P["corpus"]]
    if P["real"] and not os.environ.get(env_var):      # code check m1: never the registry default (auto-fetch)
        raise SystemExit(f"refused: set ${env_var} to the fetched, MD5-checked file")
    fp = data_path(env_var)
    h = hashlib.md5()
    with open(fp, "rb") as fh:          # bytes only: nothing is parsed
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    if fp.stat().st_size != n_bytes or h.hexdigest() != want_md5:
        raise SystemExit(f"refused: ${env_var} is not the registered file (bytes or MD5 differ)")
    cmd = [sys.executable, str(MODEL / "reflight_loader.py"), "--corpus", P["corpus"], "--keep", "A",
           "--out", str(P["cache"])]
    if P["real"] or (REPRODUCE and P["corpus"] == "algebra0607"):
        cmd += ["--registration", str(reg)]
    _attempt(P, "load", "start")
    t0 = time.time()
    P["logs"].mkdir(parents=True, exist_ok=True)
    with open(P["logs"] / "load.log", "a") as lf:          # the loader imports this module for its gate
        r = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT,
                           env=dict(os.environ, PYTHONPATH=os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])))
    if r.returncode != 0:
        _attempt(P, "load", "crashed (no output)", exit=r.returncode)
        raise SystemExit(f"load failed (exit {r.returncode}); see {P['logs'] / 'load.log'}")
    lj = json.loads((P["cache"] / "load.json").read_text())
    assert lj["keep"] == "A" and lj["poison"] is None and lj["pass2"]["rows_parsed"] == lj["pass1"]["kept_rows"]
    P["integ"].mkdir(parents=True, exist_ok=True)
    rec = {"job": "load", "file": {"env": env_var, "bytes": n_bytes, "md5": want_md5, "checked": True},
           "pass1": lj["pass1"], "pass2": lj["pass2"], "pass2_command": lj["pass2_command"],
           "md5": lj["rows"]["md5"], "counts": {v: lj["rows"][v] for v in ("main", "no10")},
           "note": "structure and counts; the H3 count is a harness criterion and is read by the scorer",
           "loader_unpinned_modules": lj.get("unpinned_modules"), "unpinned_modules": closure(),
           "seconds": round(time.time() - t0), "code_sha256_start": start, "code_sha256": code_hashes()}
    (P["integ"] / "load.json").write_text(json.dumps(rec, indent=1))
    _attempt(P, "load", "done", seconds=rec["seconds"])


def pool(P, jobs, workers):
    P["logs"].mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not all(p.exists() for p in outputs(j, P)["out"])
            and not (outputs(j, P)["record"] and outputs(j, P)["record"].exists())]
    # the Best-LR max_iter-5000 fits read the harness's chosen C: they wait for their harness fold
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
                procs.append((j, subprocess.Popen([sys.executable, str(HERE / "reflight.py"), "--corpus", P["corpus"],
                                                   "--job", j], env=_env(P), stdout=lf, stderr=subprocess.STDOUT)))
            log("start", j, f"({len(todo)} queued)")
        if not ready and not procs and todo:
            raise SystemExit(f"jobs cannot start: {todo}")
        time.sleep(5)
    left = [j for j in jobs if not all(p.exists() for p in outputs(j, P)["out"])
            and not (outputs(j, P)["record"] and outputs(j, P)["record"].exists())]
    log(f"pool done in {round(time.time() - t0)} s; not done: {left}")
    return left


def write_manifest(P):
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
        fh.write(json.dumps({"gate": GATE, "corpus": P["corpus"], "half": "A",
                             "label": ("RE-FLIGHT RUN ON HELD-OUT HALF A (sealed until read-open)" if P["real"] else
                                       "REHEARSAL ON SPENT bridge06 HALF A"),
                             "where": "per-row files stay in $REFLIGHT_SCRATCH; this manifest holds hashes only",
                             "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": files},
                            indent=1) + "\n")
    log("manifest", len(files), "files")


def lockdown(P):
    """m1: the seal is a rule plus tamper evidence; make the per-row folders unreadable to other users as well."""
    for d in (P["sealed"], P["jobs"], P["cache"], P["logs"], P["root"]):
        if d.exists():
            os.chmod(d, 0o700)


def discard(corpus, reason):
    """Review condition 4's crash-fix rule: after a fix to a pinned file, every job is re-run from nothing at the new
    code; the first attempt's outputs are moved, unread, to a discarded folder and the move is logged (PROCESS 38)."""
    P = paths(corpus)
    if P["result_json"].exists():
        raise SystemExit("refused: a reading exists; nothing is discarded after a reading")
    utc = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    moved = []
    for src in (P["root"], P["integ"], P["manifests"] / "MANIFEST.json"):
        if src.exists():
            dst = src.with_name(f"{src.name}.discarded-{utc}")
            src.rename(dst)
            moved.append([str(src), str(dst)])
    RECORDS.mkdir(parents=True, exist_ok=True)
    with open(RECORDS / "reflight-discards.ndjson", "a") as fh:
        fh.write(json.dumps({"corpus": corpus, "utc": utc, "reason": reason, "moved_unread": moved,
                             "code_sha256": code_hashes()}) + "\n")
    log("discarded", moved)


def run(corpus, workers):
    P = paths(corpus)
    ok, why, reg = run_open(corpus)
    if not ok:
        raise SystemExit(f"refused: run-open is shut ({why})")
    log("run-open:", why)
    t0 = time.time()
    load(P, reg)
    left = pool(P, job_list(), workers)
    if left:
        raise SystemExit(f"not every job finished: {left} (a crash with no output may be re-run with --run)")
    if not (P["manifests"] / "MANIFEST.json").exists():
        write_manifest(P)
    lockdown(P)
    log(f"run complete in {round(time.time() - t0)} s")


# ---------------------------------------------------------------- H0 (spent bridge06, --keep all)
def h0(workers):
    """H0 (registration s4): the loader with --keep all on spent bridge06 and flight 1's harness job, unchanged,
    reproduce flight 1's cache byte for byte and its harness predictions bitwise, pooled AUCs within 1e-9."""
    import numpy as np
    root = RSCR / "h0-bridge06-all"
    cache = root / "cache"
    if H0_FILE.exists():
        raise SystemExit(f"refused: {H0_FILE.name} exists (H0 is recorded once per harness-path code; a code change "
                         "needs a new record by an amendment)")
    if root.exists():                                     # code check m10: no leftover outputs reused
        raise SystemExit(f"refused: {root} exists; H0 runs from nothing (move it aside first)")
    before = code_hashes(H0_FILES)
    if not (cache / "load.json").exists():
        cache.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, str(MODEL / "reflight_loader.py"), "--corpus", "bridge06", "--keep", "all",
                            "--out", str(cache)], capture_output=True, text=True,   # the loader imports this module
                           env=dict(os.environ, PYTHONPATH=os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])))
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
            procs.append(subprocess.Popen([sys.executable, str(FB_DIR / "flight1_bridge06.py"), "--job",
                                           f"harness:main:{m}:{f}"], cwd=FB_DIR, env=env, stdout=lf,
                                          stderr=subprocess.STDOUT))
    for p in procs:
        p.wait()
    sys.path.insert(0, str(HERE))
    os.environ["FLIGHT1_SCRATCH"] = str(F1_ORIG)
    import reflight_rehearsal as RH
    got = RH.aucs(cache)
    f1h = json.loads((F1_OUT / "harness.json").read_text())["variants"]["main"]
    bit = all(np.array_equal(np.load(cache / "jobs" / f"harness-main-{m}-f{f}.npy"),
                             np.load(F1_ORIG / "jobs" / f"harness-main-{m}-f{f}.npy")) for m in MODELS for f in FOLDS)
    within = all(got.get(m) and abs(got[m]["pooled_auc"] - f1h[m]["pooled_auc"]) <= 1e-9 for m in MODELS)
    cache_eq = md5 == {v: f1rows["md5"][v] for v in ("main", "no10")}
    after = code_hashes(H0_FILES)
    rec = {"rule": "re-flight registration s4 H0 and open question 4; reflight.py h0()",
           "corpus": "kddcup2010-bridge06 (SPENT, flight 1)", "keep": "all",
           "checks": {"cache_md5_equals_flight1": cache_eq, "predictions_bitwise_flight1": bit,
                      "pooled_auc_within_1e-9": within, "code_unchanged_during_run": before == after},
           "pooled_auc": {m: got[m]["pooled_auc"] if got.get(m) else None for m in MODELS},
           "flight1_recorded": {m: f1h[m]["pooled_auc"] for m in MODELS},
           "code_sha256": after, "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rec["verdict"] = "H0: PASS" if all(rec["checks"].values()) else "H0: FAIL"
    H0_FILE.parent.mkdir(parents=True, exist_ok=True)
    H0_FILE.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


# ---------------------------------------------------------------- the plan (compute)
def plan(corpus):
    P = paths(corpus)
    jobs = job_list()
    # measured cost per fit (core-seconds), scaled by rows: the bundle's E3 on full bridge06 (1.82M rows) took 460-640 s
    # (out/preflight2-integrity, real-bundle*); flight 1's harness fits about 180 s each at 1.82M rows; refit at 5000
    # iterations about 3x; a floor world is 5 Best-LR fits at C 1 (about 900 s at 1.82M rows)
    per_m_rows = {"e3": 600 / 1.82, "floor-est": 600 / 1.82, "harness": 180 / 1.82, f"lr{LR_ITER_BESIDE}": 540 / 1.82,
                  "floor-world": 900 / 1.82}
    n_rows = None
    if (P["cache"] / "rows.json").exists():
        n_rows = json.loads((P["cache"] / "rows.json").read_text())["main"]["rows"] / 1e6
    print(json.dumps({"corpus": corpus, "jobs": len(jobs), "by_kind": {k: sum(j.startswith(k + ":") for j in jobs)
                                                                       for k in per_m_rows}}, indent=1))
    for rows_m in ([n_rows] if n_rows else [0.6, 0.9]):
        core_s = sum(per_m_rows[j.split(":")[0]] * rows_m for j in jobs)
        print(f"rows {rows_m:.2f}M: about {core_s / 3600:.1f} core-hours; wall about "
              + ", ".join(f"{core_s / 3600 / w:.1f} h on {w} cores" for w in (2, 3, 4))
              + " (plus the load, ~5 min, and the scorer, ~30-60 min on one core)")


# ---------------------------------------------------------------- gate self-test (mutations; temporary text only)
def gate_selftest():
    """Mutation checks of the text-level gate parts. Nothing under out/sealed/, no result file and no corpus is
    opened: the pre-flight verdict check is exercised on a temporary, uncommitted copy, which must refuse."""
    import tempfile
    out = {}
    out["review APPROVED"] = review_verdict("Verdict: APPROVED\n", "")[0] is True
    out["review two verdict lines refused"] = review_verdict("Verdict: APPROVED\nVerdict: APPROVED\n", "")[0] is False
    out["review NOT APPROVED refused"] = review_verdict("Verdict: NOT APPROVED\n", "")[0] is False
    head = _git("rev-parse", "--short=8", "HEAD")[1].strip()
    rv = "Verdict: APPROVED WITH CONDITIONS\nConditions: 2\n"
    out["conditions met opens"] = review_verdict(rv, f"Review conditions met: 1 {head}; 2 {head}\n")[0] is True
    out["condition missing refused"] = review_verdict(rv, f"Review conditions met: 1 {head}\n")[0] is False
    out["bad commit refused"] = review_verdict(rv, f"Review conditions met: 1 {head}; 2 deadbeef\n")[0] is False
    out["no Conditions line refused"] = review_verdict("Verdict: APPROVED WITH CONDITIONS\n",
                                                       f"Review conditions met: 1 {head}\n")[0] is False
    out["PENDING refused"] = preflight_verdict("Bundle pre-flight verdict: PENDING\n")[0] is False
    out["no verdict line refused"] = preflight_verdict("nothing\n")[0] is False
    with tempfile.TemporaryDirectory(dir=str(HERE)) as td:
        fake = Path(td) / "fake-RESULT.json"
        fake.write_text(json.dumps({"verdict": "BUNDLE PRE-FLIGHT: GO"}))
        rel = str(fake.relative_to(ROOT))
        out["uncommitted result file refused"] = preflight_verdict(
            f"Bundle pre-flight verdict: BUNDLE PRE-FLIGHT: GO\nBundle pre-flight result file: {rel}\n")[0] is False
    out["code check two verdicts refused"] = pins("Verdict: CODE CHECKED\nVerdict: CODE CHECKED\n")[0] is False
    out["code check missing pins refused"] = pins("Verdict: CODE CHECKED\n")[0] is False
    good = "Verdict: CODE CHECKED\n" + "".join(f"sha256 {p} {h}\n" for p, h in code_hashes().items())
    out["code check matching pins opens"] = pins(good)[0] is True
    bad = good.replace(code_hashes()[PINNED[0]], "0" * 64)
    out["code check stale pin refused"] = pins(bad)[0] is False
    out["algebra0607 run-open shut now"] = run_open("algebra0607")[0] is False
    out["algebra0607 read-open shut now"] = read_open("algebra0607")[0] is False
    print(json.dumps({"gate_selftest": "PASS" if all(out.values()) else "FAIL", "checks": out,
                      "algebra0607_run_open_reason": run_open("algebra0607")[1]}, indent=1))
    return 0 if all(out.values()) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=("algebra0607", "bridge06"))
    ap.add_argument("--gates", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--job")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--h0", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--gate-selftest", action="store_true")
    ap.add_argument("--discard", metavar="REASON", help="crash-fix rule: move a run's outputs aside, unread")
    ap.add_argument("--reproduce", action="store_true", help="the port's spent-corpus mode (PORT in the docstring)")
    a = ap.parse_args()
    if a.reproduce and not REPRODUCE:                # set it for this process and every job it starts
        os.environ["REFLIGHT_REPRODUCE"] = "1"
        os.execv(sys.executable, [sys.executable] + sys.argv)
    if a.gate_selftest:
        return gate_selftest()
    if a.h0:
        return h0(a.workers)
    if not a.corpus:
        ap.error("--corpus is required")
    if a.gates:
        return gates(a.corpus)
    if a.discard:
        return discard(a.corpus, a.discard)
    if a.plan:
        return plan(a.corpus)
    if a.job:
        P = paths(a.corpus)
        if not run_open(a.corpus)[0]:
            raise SystemExit("refused: run-open is shut")
        if Path(os.environ.get("FLIGHT1_SCRATCH", "")).resolve() != P["cache"].resolve():
            raise SystemExit("refused: a job runs with FLIGHT1_SCRATCH set to the run's cache (start it with --run)")
        return run_job(P, a.job)
    if a.run:
        return run(a.corpus, a.workers)
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
