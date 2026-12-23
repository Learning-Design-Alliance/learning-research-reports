#!/usr/bin/env python3
"""
reproduce.py: recompute the results of release learning-model-2026 ("An Open, Bottom-Up Simulator of Learning") from
what is published, and check each against the published output.

Licence: MIT, Copyright (c) 2026 Learning Design Alliance (full text in code/LICENSE).

    python3 reproduce.py                 the quick and the minutes-long steps
    python3 reproduce.py --list          every step: the result it reproduces, its cost and what it needs
    python3 reproduce.py --only registries fast-tier
    python3 reproduce.py --long          also the steps that take hours (the 1.1.0 base's re-read and the flight
                                         reruns)
    python3 reproduce.py --ls <dir>      use this clone of LearnerSim (else LS_DIR, else a fresh clone)

THE SIMULATOR. Every simulator step checks out LearnerSim at the commit the release file (1.2.0.yaml,
analyses:) records (320fc29, the head of the 1.2.0 release branch, whose release base carries D0076's V8E_PHI_U .976
and whose evaluator ends the last practice day before a delayed check (D0079); and 3ee7025, whose code 320fc29 holds
(7741750 only regenerates the component appendix, and 320fc29 only rewords comments), for the 1.2.0 re-read and the occasion check, whose outputs record
it; the flights' scripts at 0119d08; the 1.1.0 base's steps at e136119
and 650ff54), in a temporary worktree, runs the analysis there as recorded, and compares each file it writes,
byte for byte, with the copy published in code/studies/simulation/learnersim-v1/ (the same path as in
LearnerSim). It never changes code/ or the clone's own checkout. The simulator reads no data, so these steps
need only the code and its pinned Python packages (model/requirements.txt).

THE 1.1.0 RESULTS. Version 1.2.0 reports its results as study cards and claims and carries five of version 1.1.0's
analyses only as that version's results (the final calibration, the fingerprints, the rival sort, the design advice on
version 1's base and the world ensemble). Their steps are in version 1.1.0's reproduce.py, which reruns them at
0119d08 against that version's package; this version's package holds LearnerSim's files at 320fc29, so they are not
steps here.

THE FLIGHTS. The three test flights read KDD Cup 2010 files, which cannot be redistributed. The `flights` step checks
the published aggregates against the hashes in the release file. The `flight-reruns` step reruns flight 1 and the
re-flight from LearnerSim's model/flights/ at the recorded commit, on files the reader obtains from DataShop
($KDD_BRIDGE06, $KDD_ALGEBRA0607; skipped without them), compares each output with its published aggregate
(model/flights/compare_aggregate.py: every leaf but the run's own times, code hashes and gate reasons), and runs flight
2's scorer on those two spent runs (its flight 1 and re-flight self-tests). Flight 2 itself read its held-out half once
and is not rerun. About 16 core-hours; FLIGHT_WORKERS (default 2) jobs at once, about 1 GB each.

E3 UNDER THE BENCHMARK'S PROTOCOL. Tables 7 and 8 print E3's fits in the knowledge-tracing benchmark's harness, which is
not packaged; the `e3-benchmark` step checks the published aggregates against the hash in the release file.

HELD-OUT STATISTICS. The simulator's held-out (sealed) statistics are to be scored once, in a separate held-out
test. A packaged file in which the scan of the packaged shared/sealed.py finds a sealed name beside a value or band
ships redacted, and code/SEALED.json lists those files. The scan misses a sealed rival explanation named only by
its `id` inside its process model's record, so model/mechanisms.yaml ships as LearnerSim publishes it, with those
rivals' source figures and predicted results. Every comparison of such a file redacts the rerun's output the same way first, and the
`copies` step checks a redacted copy against LearnerSim's file at the recorded commit (its hash in FILES.tsv, then
its redaction), which needs a clone. So a rerun is checked on everything but the sealed entries. The final
calibration's records ship as LearnerSim holds them: they keep the band and one reading of the correlation of fall
and spring scores, a held-out target, and the readings of the correlation between prior knowledge and the
normalized gain from a lesson, which the calibration used and which is closely related to a held-out target from
the same source (public since version 1.0.0, or 1.1.0 for the reading on its base, but for one new reading, on the
1.2.0 release base, in release-1-1-0-reread/out/stage-c-b1-1.2.0.json).
The simulator's disclosures (model/out/release/disclosures-draft.md) also ship as LearnerSim holds them: they
keep readings, bands or source estimates of several statistics this project holds out (among them P4_expert, P4_novice,
P1_share, G2_heavy_ts, N2_bottom and P8_pre_post), public since version 1.0.0.

A step whose inputs are absent is SKIPPED, not failed. Every step runs whatever an earlier one did (a step that
raises is reported as FAILED); the run ends with each step's pass, fail or skip and exits 1 if any failed. See
REPRODUCE.md.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE / "code"
COPIES = CODE / "studies/simulation/learnersim-v1"
FLIGHTS = CODE / "studies/simulation/flight-aggregates/out"
E3BENCH = CODE / "studies/models/e3-benchmark-protocol/out"
E3V1 = CODE / "studies/models/state-estimator-benchmark/out/e3v1-edmcup"
LS_URL = "https://github.com/Learning-Design-Alliance/LearnerSim"

# The simulator steps run at LearnerSim's 320fc29, the head of the 1.2.0 release branch (first frozen at 8bef95a, with
# dev merged at 8c8c713 in ba917a6, including D0076; 254685d corrects only the text of D0076's record; cd94c79 adds Lean
# files under formal/ and a changelog line, LearnerSim #551; 3ee7025 merges LearnerSim #556, D0079, which ends the last
# practice day before the evaluator's delayed checks; 7741750 merges #558, which regenerates the component appendix
# after it; 320fc29 merges #587, which rewords comments in model/world.py and one Lean file and changes no line of
# code), whose files the package copies; the flights' scripts at 0119d08,
# where version 1.1.0 ran them (an ancestor of 320fc29; model/flights/ did not change between them). The 1.2.0 re-read
# and the occasion check ran at 3ee7025 (RERUN_AT), whose code is 320fc29's, and the occasion check's output records
# that commit, so both steps rerun there.
TAG = "320fc29bdbf0bfc01a2cec90c93145f18fc5c055"
RERUN_AT = "3ee7025ce0998f91657089e5c81e384aec34ff14"
REG = APPENDIX = TAG
FLIGHTS_C = "0119d088b9b604b673006324bdaa7539025006d8"

FC = "model/diag/out/final-calibration"
EMU = ["check", "computed-in", "corners", "design", "emulator", "floor", "freeze", "match", "placement", "runs",
       "summary", "trace", "worlds"]
EMU_QUICK = ("freeze", "check", "trace", "corners")
# Not compared after a rerun of the full ensemble, because no stage writes them as published: freeze.json differs by
# design (reported instead); placement.json is the placement table committed by hand before the run; summary.json is a
# summary of emulator.json made after the run; runs.json was compacted after the run (a note added, the design and
# validation rows' unit-cube inputs `u` removed). The last two are checked against their published hashes by the
# `copies` step.
EMU_NOT_RERUN = ("freeze", "placement", "summary", "runs")
# freeze.json records the frozen copy; the run took it at a development commit LearnerSim does not hold, so a rerun's
# differs by design (commit, "source", the copy's path, levels.yaml for the board file, three hashes): reported only.
EMU_FREEZE = "model/emulator/out/v6/freeze.json"

# The steps for the analyses in 1.2.0.yaml that can be rerun or checked from the package.
# `runs`: (commit, working dir in the clone, argv) in order; `outs`: files the
# runs write, compared with the published copies; `expect`: text the runs' output must contain (registry counts the
# article prints); `cost`: quick (seconds), minutes, hours.
STEPS = [
    dict(id="copies", analysis="(all)", result="the published copies of LearnerSim's files (FILES.tsv)",
         cost="quick", kind="copies"),
    dict(id="registries", analysis="registries", cost="quick", kind="ls",
         result="the process-model registry's check and the settings counts (4.10)",
         runs=[(REG, "model", ["subsystems.py", "--export"]), (REG, "model", ["mechanisms_registry.py", "--check"]),
               (REG, "model", ["constants_registry.py", "--summary"])],
         expect=["0 problem(s)", "624 entries", "roles: judgement 310, structural 201, fitted 70, sourced 43"],
         outs=[]),
    dict(id="fast-tier", analysis="fast-tier", cost="minutes", kind="ls",
         result="the release base B1 is world.py's defaults and reproduces its reference (4.4)",
         runs=[(REG, ".", ["checks/fast_tier.py"])], expect=[], outs=[]),
    dict(id="component-appendix", analysis="component-appendix", cost="quick", kind="ls",
         result="the per-component appendix, rebuilt from the registry",
         runs=[(APPENDIX, ".", ["model/release/component_appendix.py", "--check"])], expect=[],
         outs=["model/out/release/component-appendix.md"], keep=True),
    dict(id="flights", analysis="flight1, reflight, flight2, flight2-secondaries", cost="quick", kind="flights",
         result="flight 1, the re-flight and flight 2 (CLM-e3-retention-after-break; 1.1.0 Table 6): the published aggregates against their hashes"),
    dict(id="e3-benchmark", analysis="e3-benchmark-protocol", cost="quick", kind="e3bench",
         dataset="e3-benchmark-aggregates",
         result="E3's row of 1.1.0's Tables 7 and 8 as flown (CLM-e3-edmcup-ranking): the published aggregates against their hash"),
    dict(id="e3v1-edmcup", analysis="e3v1-edmcup", cost="quick", kind="e3bench", dir="e3v1",
         dataset="e3v1-edmcup-aggregates",
         result="version 1's form of E3 in 1.1.0's Tables 7 and 8 and Figure 3 (CLM-e3-edmcup-ranking): the published aggregate against its hash, "
                "and rebuilt from the per-job records"),
    dict(id="release-1-1-0-reread", analysis="release-1-1-0-reread", cost="hours", kind="reread",
         result="the tuned readouts and the known-answer battery on the 1.2.0 release base at 3ee7025 and on the 1.1.0 base at e136119 (CLM-tuned-findings-1-1-0, CLM-known-answer-battery-1-1-0; 1.1.0 Table 3)"),
    dict(id="pi-band-recount", analysis="pi-band-recount", cost="quick", kind="recount",
         result="the 1.2.0 base's tuned findings under prediction-interval bands, 25 of 28 at the estimated tau^2 "
                "(CLM-tuned-findings-1-1-0); 1.1.0's Table 3d (26 of 28); and the earlier recount of version 1's readings"),
    dict(id="table3b-rescore", analysis="table3b-rescore", cost="minutes", kind="rescore",
         result="the 1.2.0 base's tuned readings scored against the registry at 650ff54, 26 of 32 "
                "(CLM-tuned-findings-1-1-0); 1.1.0's Tables 3b and 3c (27 of 28); the readings at e136119 (4.3)"),
    dict(id="d0072-rows", analysis="d0072-rows", cost="quick", kind="d0072",
         result="MF_longgap_drop's source estimate, band and spent-seed mean, read from LearnerSim D0072 at 650ff54 "
                "(7.2)"),
    dict(id="occasion-check", analysis="occasion-check", cost="minutes", kind="occasion",
         result="the clock disclosure's values (7.4): IL1_d30_minus_d1 on seed 0 with the shared occasion draw and "
                "with twenty fresh draws, and IL1_d1's spread over them, at 3ee7025"),
    dict(id="flight-reruns", analysis="flight1, reflight, flight2", cost="hours", kind="flight-reruns",
         result="flight 1 and the re-flight rerun from the KDD Cup files, and flight 2's scorer on those spent runs "
                "(CLM-e3-retention-after-break; 1.1.0 Table 6)"),
    dict(id="ktl-regress", analysis="ktl-observability-map", cost="minutes", kind="ktl",
         result="the observability map's exact rows rerun from their scripts and compared with the shipped outputs "
                "(CLM-ktl-outcome-ties, CLM-ktl-claim-scope, CLM-ktl-separating-designs; the claim and provenance rows are "
                "shipped as records); needs sympy, scipy, numpy "
                "and z3-solver; about 15 minutes, most of it the C3 row",
         cmd=["regress.py", "--only", "map-rows", "c2-noise-sparsity", "c3-paired-worlds", "dx", "fiber"]),
    dict(id="ktl-fixtures", analysis="ktl-observability-map", cost="minutes", kind="ktl",
         result="the observability study's registered verdict KTL-FIXTURES (card simulation/knowledge-topology-lab): "
                "the eight pilot bundles the registration names rerun from their shipped scripts and compared with "
                "their shipped outputs; needs sympy, scipy, numpy and z3-solver; a few minutes",
         cmd=["regress.py", "--only", "pilot01", "pilot02", "pilot03", "pilot04", "pilot05", "labs-05-10",
              "mastery-series", "scope-followon", "--out", "out/regress-fixtures-rerun.json"],
         copy=["docs/notes/knowledge-topology-lab-pilot", "docs/notes/knowledge-topology-lab-pilot02",
               "docs/notes/knowledge-topology-lab-pilot03", "docs/notes/knowledge-topology-lab-pilot04",
               "docs/notes/knowledge-topology-lab-pilot05", "docs/notes/knowledge-topology-lab-labs-05-10",
               "docs/notes/knowledge-topology-lab-mastery-series"]),
    dict(id="ktl-calibration", analysis="ktl-observability-map", cost="quick", kind="ktl",
         result="the observability study's registered verdict KTL-CALIBRATION (card simulation/knowledge-topology-lab): "
                "out/calibration.json re-read from the shipped exact outputs of rows C1, C2 and C3",
         cmd=["calibration_feasibility.py"], compare="out/calibration.json",
         copy=["shared", "studies/identifiability/claims-and-structure/voi/out"]),
    dict(id="ktl-paper-values", analysis="ktl-paper-values", cost="quick", kind="ktl",
         result="the values Section 5.4 prints, read from the shipped outputs and checked against the printed strings "
                "(the four observability claims of RQ4); the simulated designs are not rerun",
         cmd=["paper_values.py"], compare="out/paper-values.json"),
    dict(id="unit-fade-floor", analysis="unit-fade", cost="quick", kind="floor",
         result="the detection floor of the study of how long a unit's evidence stays informative "
                "(CLM-unit-evidence-half-life), its summary "
                "recomputed from the shipped per-world records; the reading needs XES3G5M and is not rerun; needs numpy "
                "and scipy",
         dir="studies/measurement/unit-fade", cmd=["fade.py", "floor-summary"], compare="out/floor.json",
         needs=["studies/measurement/transfer-future", "studies/measurement/transfer-battery", "studies/learners/rosetta",
                "shared"]),
    dict(id="composition-bridge-floor", analysis="structure-composition-bridge", cost="quick", kind="floor",
         result="the detection floor of first attempts at skill sets not met together (CLM-unseen-skill-sets-compose), "
                "its summary recomputed from the shipped per-world records; the worlds need LearnerSim development code "
                "and the reading needs KDD Cup 2010 Bridge to Algebra 2008-09, so neither is rerun; needs numpy, scipy "
                "and numba",
         dir="studies/identifiability/structure-composition-bridge", cmd=["floor_summary.py"], compare="out/floor.json",
         needs=["studies/identifiability/structure-composition", "shared"]),
]
COST = {"quick": 0, "minutes": 1, "hours": 2}
SEALED_RECORD = CODE / "SEALED.json"
LS_PREFIX = "studies/simulation/learnersim-v1/"


def redacted_paths() -> set[str]:
    """The package's files that ship with the held-out statistics redacted (paths under code/)."""
    import json
    return set(json.loads(SEALED_RECORD.read_text())["redacted"]) if SEALED_RECORD.is_file() else set()


def redacted_form(path_in_code: str, data: bytes) -> bytes:
    """A file's bytes as the package ships them: redacted by the packaged shared/sealed.py when the package lists the
    file as redacted, else unchanged."""
    if path_in_code not in redacted_paths():
        return data
    import importlib.util
    spec = importlib.util.spec_from_file_location("packaged_sealed", CODE / "shared/sealed.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.redact_text(mod.decode(data, path_in_code), Path(path_in_code).name,
                          key_lines_only=True).encode("utf-8")   # as board/package_code.py redacts


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def release_listing(dataset_id: str) -> dict[str, str]:
    """The `<sha256>  <file>` lines in a dataset's note in 1.1.0.yaml (text scan; no YAML library needed)."""
    out, inside = {}, False
    for line in (HERE / "1.2.0.yaml").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("- id: "):
            inside = line.strip() == f"- id: {dataset_id}"
        elif inside:
            parts = line.split()
            if len(parts) == 2 and len(parts[0]) == 64 and all(c in "0123456789abcdef" for c in parts[0]):
                out[parts[1]] = parts[0]
    return out


def step_copies(_, ls_get=None):
    """Each verbatim copy against its hash in FILES.tsv. A redacted copy cannot match that hash: LearnerSim's file at
    the recorded commit is checked against it instead, and its redaction against the copy (needs a clone)."""
    rows = [x.split("\t") for x in (COPIES / "FILES.tsv").read_text().splitlines() if x and not x.startswith("#")]
    red = redacted_paths()
    plain = [(p, h) for _, p, h in rows if LS_PREFIX + p not in red]
    sealed_rows = [(p, h) for _, p, h in rows if LS_PREFIX + p in red]
    bad = [p for p, h in plain if not (COPIES / p).is_file() or sha(unmarked(COPIES / p)) != h]
    note = ""
    if sealed_rows:
        ls = ls_get() if ls_get else None
        if ls is None:
            note = (f"; {len(sealed_rows)} redacted copies not checked (no LearnerSim clone: pass --ls or LS_DIR, or "
                    "allow git to reach github.com)")
        else:
            for p, h in sealed_rows:
                r = subprocess.run(["git", "-C", str(ls), "show", f"{TAG}:{p}"], capture_output=True)
                if r.returncode or sha(r.stdout) != h or not (COPIES / p).is_file() \
                        or redacted_form(LS_PREFIX + p, r.stdout) != unmarked(COPIES / p):
                    bad.append(p)
            note = f"; {len(sealed_rows)} redacted copies checked against LearnerSim at {TAG[:7]}"
    return ("MATCH" + note) if not bad else "DIFFERS: " + ", ".join(bad)


def unmarked(p: Path) -> bytes:
    """The copy without the embargo marker line the release adds to .md, .yaml and .txt files while it is
    embargoed (absent once the release is published)."""
    b = p.read_bytes()
    if p.suffix not in (".md", ".yaml", ".txt"):
        return b
    return b"".join(x for x in b.splitlines(keepends=True) if b"LDA-" b"EMBARGO" not in x)


def step_flights(_):
    want = release_listing("flight-aggregates")
    bad = [f for f, h in want.items() if not (FLIGHTS / f).is_file() or sha((FLIGHTS / f).read_bytes()) != h]
    if not want:
        return "FAILED: no file listing for flight-aggregates in 1.2.0.yaml"
    return f"MATCH ({len(want)} files; the reruns are the flight-reruns step)" if not bad else "DIFFERS: " + ", ".join(bad)


def step_e3bench(s, tmp: Path):
    """E3 under the knowledge-tracing benchmark's protocol: its fits ran in the benchmark's harness, which is not
    packaged, so the published aggregates are checked against the hash in the release file. For version 1's form the
    per-job records ship too, and collect.py rebuilds the aggregate from them in a copy, compared byte for byte."""
    want = release_listing(s["dataset"])
    if not want:
        return f"FAILED: no file listing for {s['dataset']} in 1.2.0.yaml"
    d = E3V1 if s.get("dir") == "e3v1" else E3BENCH
    bad = [f for f, h in want.items() if not (d / f).is_file() or sha((d / f).read_bytes()) != h]
    if bad:
        return "DIFFERS: " + ", ".join(bad)
    if s.get("dir") != "e3v1":
        return f"MATCH ({len(want)} file; the fits are not rerun)"
    root = tmp / "e3v1-collect"
    for rel in ("studies/models/state-estimator-benchmark/e3v1/collect.py",
                "studies/models/state-estimator-benchmark/out/e3v1-edmcup/state.json",
                "studies/models/state-estimator-benchmark/out/e3v1-edmcup/push",
                "studies/models/e3-benchmark-protocol/out/e3a12-benchmark.json"):
        src, dst = CODE / rel, root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
    r = subprocess.run([sys.executable, "-I", "collect.py"], cwd=root / "studies/models/state-estimator-benchmark/e3v1",
                       capture_output=True, text=True)
    if r.returncode:
        return f"FAILED: collect.py: {r.stderr.strip()[-200:]}"
    rebuilt = root / "studies/models/state-estimator-benchmark/out/e3v1-edmcup/summary.json"
    if rebuilt.read_bytes() != (d / "summary.json").read_bytes():
        return "DIFFERS: summary.json rebuilt from the per-job records"
    return "MATCH (1 file, against its hash and rebuilt from the per-job records; the fits are not rerun)"


F1_JOBS = ([f"harness:{v}:{m}:{f}" for v in ("main", "no10") for m in ("Best-LR", "IRT") for f in range(5)]
           + [f"est:{v}:{f}" for v in ("cur", "none", "fast") for f in range(5)]
           + [f"floor-world:{w}" for w in ("null-a", "null-b", "null-c", "phi0.15", "phi0.3", "phi0.6")]
           + [f"floor-est:{w}:{f}" for w in ("null-a", "null-b", "null-c") for f in range(5)])


KTL = "studies/simulation/knowledge-topology-lab"


def step_ktl(s, tmp: Path) -> str:
    """The observability study: run on a copy of its packaged folder (with the package root above it, as the scripts
    expect), and compare. regress.py compares each rerun bundle with the shipped outputs itself; paper_values.py's
    output is compared byte for byte with the shipped one."""
    root = tmp / f"ktl-code-{s['id']}"    # one copy per step, so the two steps can run in one call
    shutil.copytree(CODE / KTL, root / KTL)
    notes = "docs/notes/knowledge-topology-lab-scope-followon"    # the fiber bundle's input (a toy's exact output)
    shutil.copytree(CODE / notes, root / notes)
    for rel in s.get("copy", []):    # further packaged folders a step reads (pilot bundles, shared helpers)
        if not (root / rel).exists():
            shutil.copytree(CODE / rel, root / rel)
    r = subprocess.run([sys.executable, *s["cmd"]], cwd=root / KTL, capture_output=True, text=True)
    if r.returncode:
        miss = [m for m in ("sympy", "scipy", "numpy", "z3") if f"No module named '{m}" in r.stderr]
        if miss:
            return f"SKIPPED (needs {', '.join(miss)}: pip install sympy scipy numpy z3-solver)"
        return f"FAILED: {(r.stdout + r.stderr).strip()[-300:]}"
    if s.get("compare"):
        if (root / KTL / s["compare"]).read_bytes() != (CODE / KTL / s["compare"]).read_bytes():
            return f"DIFFERS: {s['compare']}"
        return f"MATCH ({s['compare']}, byte for byte)"
    lines = r.stdout.strip().splitlines()
    passed = [ln.split()[0] for ln in lines if len(ln.split()) > 1 and ln.split()[1] == "PASS"]
    if passed:    # regress.py: one line per bundle
        return f"MATCH ({len(passed)} bundles PASS: {', '.join(passed)})"[:400]
    return "MATCH (" + (lines or ["regress.py passed"])[-1][:160] + ")"


def step_floor(s, tmp: Path) -> str:
    """A study read on a corpus that does not ship: its detection floor's summary is recomputed from the per-world
    records the package holds, on a copy of the study's folder and the folders it imports, and compared byte for
    byte with the shipped summary."""
    root = tmp / f"floor-code-{s['id']}"
    for d in [s["dir"], *s["needs"]]:
        shutil.copytree(CODE / d, root / d)
    r = subprocess.run([sys.executable, *s["cmd"]], cwd=root / s["dir"], capture_output=True, text=True)
    if r.returncode:
        miss = [m for m in ("numpy", "scipy", "numba", "networkx") if f"No module named '{m}" in r.stderr]
        if miss:
            return f"SKIPPED (needs {', '.join(miss)}: pip install {' '.join(miss)})"
        return f"FAILED: {(r.stdout + r.stderr).strip()[-300:]}"
    if (root / s["dir"] / s["compare"]).read_bytes() != (CODE / s["dir"] / s["compare"]).read_bytes():
        return f"DIFFERS: {s['compare']}"
    return f"MATCH ({s['compare']}, byte for byte)"


def step_recount(ls: Path, tmp: Path) -> str:
    """The recount re-scores the final calibration's base readings (shipped) against the target registry at two
    LearnerSim commits, which it reads from the clone with git. Run on a copy of code/; recount.json compared byte for
    byte."""
    root = tmp / "recount-code"
    shutil.copytree(CODE, root)
    d = root / "studies/simulation/pi-band-recount"
    runs = [([], "recount.json"),
            (["--stage-c", str(root / READINGS_11)], "recount-1.1.0-base.json"),      # Amendment 1 (Table 3d)
            (["--stage-c", str(root / READINGS_12), "--ref", "1.2.0-base"], "recount-1.2.0-base.json")]  # Amendment 2
    for extra, name in runs:
        r = subprocess.run([sys.executable, "-I", "pi_band_recount.py", "--learnersim", str(ls), *extra], cwd=d,
                           capture_output=True, text=True)
        if r.returncode:
            return f"FAILED: pi_band_recount.py {' '.join(extra)}: {r.stderr.strip()[-200:]}"
        pub = CODE / "studies/simulation/pi-band-recount/out" / name
        if (d / "out" / name).read_bytes() != pub.read_bytes():
            return f"DIFFERS: out/{name}"
    return "MATCH (out/recount.json, out/recount-1.1.0-base.json, out/recount-1.2.0-base.json)"


READINGS_11 = "studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json"
READINGS_12 = "studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.2.0.json"
REREAD_OUT = "studies/simulation/release-1-1-0-reread/out"
# The registry this version reads (650ff54), and the one before decision D0067 that the comparison and the recount read.
RESCORE_NEW = "650ff54dfa67c250977b18bcda8c8f59339015c1"
RESCORE_E = "e136119901ab2b0780ded1c8fc1901f5fc07f480"
RESCORE_DIR = "studies/simulation/whole-model/out/release-next"
# The 1.1.0 base's readouts ran at e136119; its release base (digest c6e49e9e1f3fa037) is the one 650ff54 holds.
REREAD_AT = RESCORE_E


def step_rescore(ls: Path, tmp: Path) -> str:
    """The re-scoring applies stage C's rule to the base readings (shipped) under the registry at LearnerSim tag v1.0.0
    and at the revised registry's commit, which it reads from the clone with git. Run on a copy of code/; its JSON
    compared byte for byte."""
    root = tmp / "rescore-code"
    shutil.copytree(CODE, root)
    runs = [(["--new", RESCORE_NEW, "--stage-c", READINGS_11], "rescore-3b3c-1.1.0-650ff54.json"),
            (["--new", RESCORE_E, "--stage-c", READINGS_11, "--no-attribution"], "rescore-3b3c-1.1.0.json"),
            (["--old", "90fe484c492ef5228feb9fe6c229b5a47f91d97b", "--new", RESCORE_E, "--no-attribution"],
             "rescore-3b3c-v1readings-e136119.json"),
            (["--new", RESCORE_NEW, "--stage-c", READINGS_12], "rescore-3b3c-1.2.0-650ff54.json"),
            (["--new", RESCORE_E, "--stage-c", READINGS_12, "--no-attribution"], "rescore-3b3c-1.2.0.json")]
    for extra, name in runs:
        out = tmp / name
        r = subprocess.run([sys.executable, "-I", f"{RESCORE_DIR}/rescore_3b3c.py", "--learnersim", str(ls), *extra,
                            "--json", str(out)], cwd=root, capture_output=True, text=True)
        if r.returncode:
            return f"FAILED: rescore_3b3c.py ({name}): {r.stderr.strip()[-200:]}"
        if out.read_bytes() != (CODE / REREAD_OUT / name).read_bytes():
            return f"DIFFERS: {name}"
    return "MATCH (" + ", ".join(n for _, n in runs) + ")"


def step_d0072(ls: Path, tmp: Path) -> str:
    """D0072's two tables, read from the clone with git at 650ff54; the JSON compared byte for byte."""
    out = tmp / "d0072-rows.json"
    r = subprocess.run([sys.executable, "-I", f"{RESCORE_DIR}/d0072_rows.py", "--learnersim", str(ls), "--commit",
                        RESCORE_NEW, "--json", str(out)], cwd=CODE, capture_output=True, text=True)
    if r.returncode:
        return f"FAILED: d0072_rows.py: {r.stderr.strip()[-200:]}"
    if out.read_bytes() != (CODE / RESCORE_DIR / "d0072-rows.json").read_bytes():
        return "DIFFERS: d0072-rows.json"
    return "MATCH (d0072-rows.json)"


def step_occasion(ls: Path, tmp: Path) -> str:
    """The clock disclosure's check: occasion_check.py on a copy of its folder, with LearnerSim at RERUN_AT (whose code
    is TAG's) in a temporary worktree; out/occasion-check-seed0.json compared byte for byte."""
    d = tmp / "occasion-code"
    shutil.copytree(CODE / "studies/simulation/release-1-1-0-reread", d)
    wt = tmp / f"ls-occasion-{RERUN_AT[:7]}"
    r = subprocess.run(["git", "-C", str(ls), "worktree", "add", "--detach", str(wt), RERUN_AT], capture_output=True,
                       text=True)
    if r.returncode:
        return f"FAILED: worktree at {RERUN_AT[:7]}: {r.stderr.strip()[-200:]}"
    try:
        out = d / "out" / "occasion-check-seed0.json"
        env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        q = subprocess.run([sys.executable, "occasion_check.py", "--learnersim", str(wt), "--out", str(out)], cwd=d,
                           env=env, capture_output=True, text=True)
        if q.returncode:
            return f"FAILED: occasion_check.py: {(q.stdout + q.stderr).strip()[-200:]}"
        if out.read_bytes() != (CODE / REREAD_OUT / "occasion-check-seed0.json").read_bytes():
            return "DIFFERS: occasion-check-seed0.json"
        return "MATCH (occasion-check-seed0.json)"
    finally:
        subprocess.run(["git", "-C", str(ls), "worktree", "remove", "--force", str(wt)], capture_output=True)


def step_reread(ls: Path, tmp: Path) -> str:
    """The final calibration's stage-C readouts for B1 rerun on the release base: on the 1.2.0 base at 3ee7025 (RERUN_AT,
    D0076 and D0079; its code is TAG's) and on the 1.1.0 base at e136119, each in a temporary worktree, reread.py (run, then report) from a copy of
    code/; stage-c-b1-1.2.0.json and stage-c-b1-1.1.0.json compared byte for byte. Its jobs resume from the scratch
    folder, so a relaunch after a stop continues (REREAD_SCRATCH keeps it; one subfolder per commit)."""
    root = tmp / "reread-code"
    shutil.copytree(CODE, root)
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    d = root / "studies/simulation/release-1-1-0-reread"
    done = []
    for at, name in ((RERUN_AT, "stage-c-b1-1.2.0.json"), (REREAD_AT, "stage-c-b1-1.1.0.json")):
        wt = tmp / f"ls-reread-{at[:7]}"
        r = subprocess.run(["git", "-C", str(ls), "worktree", "add", "--detach", str(wt), at], capture_output=True,
                           text=True)
        if r.returncode:
            return f"FAILED: worktree at {at[:7]}: {r.stderr.strip()[-200:]}"
        scr = str(Path(os.environ.get("REREAD_SCRATCH", str(tmp / "reread-scratch"))) / at[:7])
        try:
            for cmd in ("run", "report"):
                extra = ["--out", str(d / "out" / name)] if cmd == "report" else []
                q = subprocess.run([sys.executable, "reread.py", cmd, "--learnersim", str(wt), "--scratch", scr,
                                    *extra], cwd=d, env=env, capture_output=True, text=True)
                if q.returncode:
                    return f"FAILED: reread.py {cmd} at {at[:7]}: {(q.stdout + q.stderr).strip()[-200:]}"
            if (d / "out" / name).read_bytes() != (CODE / REREAD_OUT / name).read_bytes():
                return f"DIFFERS: {name}"
            done.append(name)
        finally:
            subprocess.run(["git", "-C", str(ls), "worktree", "remove", "--force", str(wt)], capture_output=True)
    return "MATCH (" + ", ".join(done) + ")"


def step_flight_reruns(ls: Path, tmp: Path) -> str:
    """Flight 1 and the re-flight from the ported scripts, compared with the published aggregates; then flight 2's
    scorer on the two spent runs. Every per-row file stays under the temporary folder."""
    for v in ("KDD_BRIDGE06", "KDD_ALGEBRA0607"):
        if not os.environ.get(v) or not Path(os.environ[v]).is_file():
            return f"SKIPPED (set {v} to the KDD Cup 2010 file obtained from DataShop)"
    wt = tmp / f"wt-flights-{FLIGHTS_C[:9]}"
    r = subprocess.run(["git", "-C", str(ls), "worktree", "add", "-q", "--detach", str(wt), FLIGHTS_C],
                       capture_output=True, text=True)
    if r.returncode:
        return f"FAILED: cannot check out {FLIGHTS_C[:9]}: {r.stderr.strip()[-200:]}"
    scr = tmp / "flights"
    f1 = scr / "flight1"
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "FLIGHT1_SCRATCH": str(f1),
           "FLIGHT1_OUT": str(f1 / "out"), "LDA_SCRATCH_DIR": str(scr), "REFLIGHT_SCRATCH": str(scr / "reflight")}
    fl = wt / "model" / "flights"
    workers = os.environ.get("FLIGHT_WORKERS", "2")

    def run(argv, cwd=fl, threads=1):
        # the re-flight's scorer ran with four BLAS threads: its logistic recalibration then matches to the bit
        e = {**env, **({k: str(threads) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")})}
        q = subprocess.run([sys.executable, *argv], cwd=cwd, env=e, capture_output=True, text=True)
        return q.returncode, (q.stdout + q.stderr).strip()[-300:]
    try:
        for argv in (["flight1_bridge06.py", "--rows"], ["flight1_bridge06.py", "--counts"]):
            rc, out = run(argv)
            if rc:
                return f"FAILED ({' '.join(argv)}): {out}"
        procs, todo = [], list(F1_JOBS)
        while todo or procs:
            procs = [p for p in procs if p.poll() is None]
            while todo and len(procs) < int(workers):
                procs.append(subprocess.Popen([sys.executable, "flight1_bridge06.py", "--job", todo.pop(0)], cwd=fl,
                                              env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            if procs:
                procs[0].wait()
        for argv in (["flight1_bridge06.py", "--harness"], ["flight1_bridge06.py", "--floor", "--version", "1"],
                     ["flight1_bridge06.py", "--floor", "--version", "2"],
                     ["flight1_bridge06.py", "--analyse", "--version", "2"],
                     ["reflight.py", "--reproduce", "--h0", "--workers", workers],
                     ["reflight.py", "--reproduce", "--corpus", "algebra0607", "--run", "--workers", workers],
                     ["score_reflight.py", "--reproduce"]):
            rc, out = run(argv, threads=4 if argv[0] == "score_reflight.py" else 1)
            if rc:
                return f"FAILED ({' '.join(argv)}): {out}"
        cmp = [(f1 / "out" / "flight1.json", "flight1-bridge06.json"), (f1 / "out" / "harness.json",
                "flight1-bridge06-harness.json"),
               (scr / "reflight" / "records" / "reflight-RESULT.json", "reflight-algebra0607-halfA.json")]
        diff = []
        for got, pub in cmp:
            rc, out = run(["compare_aggregate.py", str(got), str(FLIGHTS / pub)])
            if rc:
                diff.append(f"{pub}: {out}")
        for flag in ("--selftest-flight1", "--selftest-reflight"):     # each needs its own process (its own cache)
            rc, out = run(["score_flight2.py", flag], cwd=wt / "model", threads=4 if "reflight" in flag else 1)
            if rc:
                diff.append(f"flight 2's scorer, {flag}: {out}")
        return "MATCH (flight 1, the re-flight; flight 2's scorer on both)" if not diff else "DIFFERS: " + "; ".join(diff)
    finally:
        subprocess.run(["git", "-C", str(ls), "worktree", "remove", "--force", str(wt)], capture_output=True)


def ls_clone(arg: str | None, tmp: Path) -> Path | None:
    src = arg or os.environ.get("LS_DIR")
    if src:
        # Absolute, because some steps' helpers run `git -C <clone>` from another working directory (reproduction 9, N1).
        return Path(src).resolve() if (Path(src) / ".git").exists() else None
    dst = tmp / "LearnerSim"
    r = subprocess.run(["git", "clone", "-q", LS_URL, str(dst)], capture_output=True, text=True)
    return dst if r.returncode == 0 else None


def same_but_commit(new: Path, pub: Path) -> bool:
    """True when two JSON outputs are equal except for a top-level "commit" field. The lab-based long steps record the
    commit of the checkout they ran in, so a rerun at 0119d08 writes that commit where the published copy records the
    development commit it ran at; every other byte must agree."""
    import json
    try:
        a, b = json.loads(new.read_bytes()), json.loads(unmarked(pub))
    except ValueError:
        return False
    if not (isinstance(a, dict) and isinstance(b, dict)):
        return False
    a.pop("commit", None), b.pop("commit", None)
    return a == b


# The world ensemble's check and trace outputs, compared the way the published copies were written.
EMU_SET_ASIDE = {"model/emulator/out/v6/check.json": "check.json's wall-clock seconds per job",
                 "model/emulator/out/v6/trace.json": "trace.json's paths, made relative to the checkout",
                 "model/emulator/out/v6/design.json": "design.json's measured timings",
                 "model/emulator/out/v6/emulator.json": "emulator.json's timings and its copies of the freeze and check "
                                                        "records"}
# Measurements of the machine, not results: set aside wherever they appear in the long stages' outputs.
EMU_TIMING = {"seconds", "seconds_per_run", "t_full", "planned_hours_at_3_workers", "eva_seconds_median", "fit_seconds",
              "seconds_by_config", "peak_rss_mb"}


def _drop_timing(x):
    if isinstance(x, dict):
        return {k: _drop_timing(v) for k, v in x.items() if k not in EMU_TIMING}
    if isinstance(x, list):
        return [_drop_timing(v) for v in x]
    return x


def same_as_written(o: str, new: Path, pub: Path, wt: Path) -> bool:
    """check.json: equal but for each configuration's "seconds" (wall-clock time of each job). trace.json: equal once
    the absolute paths the rerun records under its checkout are made relative to it, as the published file records
    them (e.g. model/__pycache__/layout.cpython-313.pyc)."""
    import json
    try:
        a, b = json.loads(new.read_bytes()), json.loads(unmarked(pub))
    except ValueError:
        return False
    if o.endswith("check.json"):
        for d in (a, b):
            for c in (d.get("configs") or {}).values():
                c.pop("seconds", None)
        return a == b
    if not o.endswith("trace.json"):
        if o.endswith("emulator.json"):
            for d in (a, b):
                d.pop("freeze", None), d.pop("check", None)
        return _drop_timing(a) == _drop_timing(b)
    root = str(wt.resolve()) + "/"

    def rel(x):
        if isinstance(x, str):
            return x[len(root):] if x.startswith(root) else x.replace(str(wt) + "/", "", 1)
        if isinstance(x, list):
            return [rel(y) for y in x]
        if isinstance(x, dict):
            return {k: rel(v) for k, v in x.items()}
        return x
    return rel(a) == b


def freeze_differences(new: Path, pub: Path, scratch: str) -> str:
    """freeze.json is expected to differ from the published record (the run's copy came from a development commit
    LearnerSim does not hold): say how."""
    import json
    if not new.is_file():
        return "freeze.json not written"
    a, b = json.loads(new.read_bytes()), json.loads(unmarked(pub))
    if scratch and isinstance(a.get("sim"), str):
        a["sim"] = a["sim"].replace(scratch, "<scratch>")
    keys = sorted(k for k in set(a) | set(b) if k != "files" and a.get(k) != b.get(k))
    fa, fb = a.get("files") or {}, b.get("files") or {}
    same = sum(1 for f in fa if fb.get(f) == fa[f])
    return (f"freeze.json differs as expected (fields {', '.join(keys) or 'none'}; {same} of {len(fa)} file hashes "
            f"equal; only in the rerun: {', '.join(sorted(set(fa) - set(fb))) or 'none'}; only in the published: "
            f"{', '.join(sorted(set(fb) - set(fa))) or 'none'}; hash differs: "
            f"{', '.join(sorted(f for f in fa if f in fb and fa[f] != fb[f])) or 'none'})")


def step_ls(s, ls: Path, tmp: Path) -> str:
    worktrees: dict[str, Path] = {}
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    if s.get("bytecode"):   # the run wrote bytecode, and trace.json lists the helpers' compiled files it then opened
        env.pop("PYTHONDONTWRITEBYTECODE")
    if s.get("scratch"):
        env[s["scratch"]] = str(tmp / f"scratch-{s['id']}")
    env.update(s.get("env", {}))   # the full ensemble: each run stage's job-launching deadline raised so it finishes
    if s["id"] == "rival-sort":
        env["ROW417_RECORDS"] = str(tmp / f"scratch-{s['id']}" / "row417")
    log = []
    try:
        for commit, cwd, argv in s["runs"]:
            if commit not in worktrees:
                wt = tmp / f"wt-{s['id']}-{commit[:9]}"
                r = subprocess.run(["git", "-C", str(ls), "worktree", "add", "-q", "--detach", str(wt), commit],
                                   capture_output=True, text=True)
                if r.returncode:
                    return f"FAILED: cannot check out {commit[:9]}: {r.stderr.strip()[-200:]}"
                for o in [] if s.get("keep") else s["outs"]:   # the run must write each output afresh
                    (wt / o).unlink(missing_ok=True)   # (a --check step compares the committed file instead)
                worktrees[commit] = wt
            r = subprocess.run([sys.executable, *argv], cwd=worktrees[commit] / cwd, env=env,
                               capture_output=True, text=True)
            log.append(r.stdout + r.stderr)
            if r.returncode:
                return f"FAILED ({' '.join(argv)}, exit {r.returncode}): {(r.stdout + r.stderr).strip()[-300:]}"
        text = "\n".join(log)
        missing = [e for e in s["expect"] if e not in text]
        last = worktrees[s["runs"][-1][0]] if s["runs"] else None
        diff = []
        commit_only = []
        normalised = []
        for o in s["outs"]:
            wt = next((w for w in worktrees.values() if (w / o).is_file()), last)
            if not (wt / o).is_file():
                diff.append(o)
                continue
            new = wt / o
            if LS_PREFIX + o in redacted_paths():   # compared as the package ships it: held-out entries redacted
                new = tmp / "redacted" / s["id"] / o
                new.parent.mkdir(parents=True, exist_ok=True)
                new.write_bytes(redacted_form(LS_PREFIX + o, (wt / o).read_bytes()))
            if new.read_bytes() != unmarked(COPIES / o):
                if same_but_commit(new, COPIES / o):
                    commit_only.append(o)
                elif o in EMU_SET_ASIDE and same_as_written(o, new, COPIES / o, wt):
                    normalised.append(o)
                else:
                    diff.append(o)
        if s.get("design_size"):
            # The plan stage sizes the design from this machine's measured job times; on a slower machine it cuts the
            # design below the published 344 points, and every later output then differs for that reason alone.
            import json
            dz = next((w / "model/emulator/out/v6/design.json" for w in worktrees.values()
                       if (w / "model/emulator/out/v6/design.json").is_file()), None)
            n = json.loads(dz.read_text()).get("n_design") if dz else None
            if n != s["design_size"]:
                return (f"NOT COMPARABLE: this machine's job times sized the design to {n} points, not the published "
                        f"{s['design_size']}, so the later stages ran a different design (see REPRODUCE.md)")
        reported = []
        for o in s.get("reported", []):
            wt = next((w for w in worktrees.values() if (w / o).is_file()), last)
            reported.append(freeze_differences(wt / o, COPIES / o, env.get(s.get("scratch", ""), "")))
        if missing or diff:
            return "DIFFERS: " + "; ".join([f"output lacks {m!r}" for m in missing] + diff)
        return ("MATCH" + (f" (in {', '.join(commit_only)} only the top-level 'commit' field differs: it records the "
                           "checkout the run used)" if commit_only else "")
                + (f" ({', '.join(Path(o).name for o in normalised)} equal with the values set aside as published: "
                   f"{'; '.join(EMU_SET_ASIDE[o] for o in normalised)})" if normalised else "")
                + "".join(f"; {r}" for r in reported))
    finally:
        for wt in worktrees.values():
            subprocess.run(["git", "-C", str(ls), "worktree", "remove", "--force", str(wt)], capture_output=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--long", action="store_true")
    ap.add_argument("--ls", metavar="DIR", help="a clone of LearnerSim (else LS_DIR, else a fresh clone)")
    a = ap.parse_args()
    if a.list:
        for s in STEPS:
            print(f"{s['id']:20s} {s['cost']:8s} {s['result']}  [analysis: {s['analysis']}]")
        return 0
    steps = [s for s in STEPS if not a.only or s["id"] in a.only]
    results = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        ls = None

        def ls_get():
            nonlocal ls
            ls = ls or ls_clone(a.ls, tmp)
            return ls

        def run(s) -> str:
            if s["kind"] == "copies":
                return step_copies(s, ls_get)
            if s["kind"] == "flights":
                return step_flights(s)
            if s["kind"] == "e3bench":
                return step_e3bench(s, tmp)
            if s["kind"] == "ktl":
                return step_ktl(s, tmp)
            if s["kind"] == "floor":
                return step_floor(s, tmp)
            if COST[s["cost"]] == 2 and not a.long and not a.only:
                return "SKIPPED (takes hours; pass --long or --only)"
            if ls_get() is None:
                return "SKIPPED (no LearnerSim clone: pass --ls or LS_DIR, or allow git to reach github.com)"
            return (step_flight_reruns(ls, tmp) if s["kind"] == "flight-reruns"
                    else step_recount(ls, tmp) if s["kind"] == "recount"
                    else step_rescore(ls, tmp) if s["kind"] == "rescore"
                    else step_d0072(ls, tmp) if s["kind"] == "d0072"
                    else step_reread(ls, tmp) if s["kind"] == "reread"
                    else step_occasion(ls, tmp) if s["kind"] == "occasion"
                    else step_ls(s, ls, tmp))

        # Every step runs, whatever an earlier one did: a step that raises is reported as FAILED and the run goes on
        # (reproduction 10, N4: one raising step had aborted the run with no step reported).
        for s in steps:
            try:
                res = run(s)
            except Exception as e:  # noqa: BLE001 -- reported, and the exit status says so
                res = f"FAILED (the step raised {type(e).__name__}: {e})"
            results.append((s["id"], res))
            print(f"{s['id']:20s} {res}", flush=True)

    status = {sid: "pass" if r.startswith("MATCH") else "skip" if r.startswith("SKIPPED") else "fail"
              for sid, r in results}
    print()
    for sid, _ in results:
        print(f"{sid:20s} {status[sid]}")
    n = {k: sum(v == k for v in status.values()) for k in ("pass", "fail", "skip")}
    print(f"{len(results)} step(s): {n['pass']} pass, {n['fail']} fail, {n['skip']} skip")
    return 1 if n["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
