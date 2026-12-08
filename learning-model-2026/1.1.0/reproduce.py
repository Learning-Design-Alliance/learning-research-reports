#!/usr/bin/env python3
"""
reproduce.py: recompute the results of release learning-model-2026 ("An Open, Bottom-Up Simulator of Learning") from
what is published, and check each against the published output.

Licence: MIT, Copyright (c) 2026 Learning Design Alliance (full text in code/LICENSE).

    python3 reproduce.py                 the quick and the minutes-long steps
    python3 reproduce.py --list          every step: the result it reproduces, its cost and what it needs
    python3 reproduce.py --only registries fast-tier
    python3 reproduce.py --long          also the steps that take hours (the calibration, fingerprints, rival
                                         sort, design advice, world ensemble and the 1.1.0 base's re-read)
    python3 reproduce.py --ls <dir>      use this clone of LearnerSim (else LS_DIR, else a fresh clone)

THE SIMULATOR. Every simulator step checks out LearnerSim at the commit the release file (1.1.0.yaml,
analyses:) records (0119d08; the 1.1.0 base's steps at e136119 and 650ff54), in a temporary worktree, runs the analysis there as recorded, and compares each file it writes,
byte for byte, with the copy published in code/studies/simulation/learnersim-v1/ (the same path as in
LearnerSim). It never changes code/ or the clone's own checkout. The simulator reads no data, so these steps
need only the code and its pinned Python packages (model/requirements.txt).

THE WORLD ENSEMBLE. `world-ensemble-quick` (minutes) runs the ensemble's first four stages: freeze (the frozen copy of
22 simulator files, taken from the clone's working tree), check, trace and corners. It compares check.json (but the
jobs' wall-clock seconds), trace.json (with the checkout's absolute paths made relative to it, as the published file
records them) and corners.json with the published copies; freeze.json is expected to differ (the run took its copy at a
development commit LearnerSim does not hold) and its differences are reported. `world-ensemble` (hours) runs every
stage, with each run stage's job-launching deadline raised (EMU4_HOURS) so it finishes in one pass, and compares the
files the stages write, with the machine's measurements set aside (measured timings and planned hours, and
emulator.json's copies of the freeze and check records). freeze.json is reported; placement.json, summary.json and
runs.json are not compared after a rerun (see EMU_NOT_RERUN; `copies` checks their hashes). Its plan stage sizes the
design from the measured job times: on a machine too slow to fit the published 344 points in the registered budget it
cuts the design, and the step reports NOT COMPARABLE; below 176 points the stage stops and the step reports FAILED.

THE FLIGHTS. The three test flights read KDD Cup 2010 files, which cannot be redistributed. The `flights` step checks
the published aggregates against the hashes in the release file. The `flight-reruns` step reruns flight 1 and the
re-flight from LearnerSim's model/flights/ at the recorded commit, on files the reader obtains from DataShop
($KDD_BRIDGE06, $KDD_ALGEBRA0607; skipped without them), compares each output with its published aggregate
(model/flights/compare_aggregate.py: every leaf but the run's own times, code hashes and gate reasons), and runs flight
2's scorer on those two spent runs (its flight 1 and re-flight self-tests). Flight 2 itself read its held-out half once
and is not rerun. About 16 core-hours; FLIGHT_WORKERS (default 2) jobs at once, about 1 GB each.

E3 UNDER THE BENCHMARK'S PROTOCOL. Tables 7 and 8 print E3's fits in the knowledge-tracing benchmark's harness, which is
not packaged; the `e3-benchmark` step checks the published aggregates against the hash in the release file.

HELD-OUT STATISTICS. The simulator's held-out (sealed) statistics are kept from the package: their values and bands
are scored once, in a separate held-out test. A packaged file that names one beside a value or band ships redacted by
the packaged shared/sealed.py, and code/SEALED.json lists those files. Every comparison of such a file redacts the
rerun's output the same way first, and the `copies` step checks a redacted copy against LearnerSim's file at the
recorded commit (its hash in FILES.tsv, then its redaction), which needs a clone. So a rerun is checked on everything
but the sealed entries.

A step whose inputs are absent is SKIPPED, not failed. See REPRODUCE.md.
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

# Every step runs at LearnerSim's 0119d08 (first published at f95eea9; between the two only the world ensemble's freeze
# stage changed among the files the release cites). Each output was written at an earlier commit of the simulator's
# development history (the release file names it) and is unchanged at 0119d08.
TAG = "0119d088b9b604b673006324bdaa7539025006d8"
REG = FINAL_C = ROW417 = ROW425 = ROW426 = ADVICE_REG = ENSEMBLE_REG = APPENDIX = FLIGHTS_C = TAG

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

# One step per analysis in 1.1.0.yaml. `runs`: (commit, working dir in the clone, argv) in order; `outs`: files the
# runs write, compared with the published copies; `expect`: text the runs' output must contain (registry counts the
# article prints); `cost`: quick (seconds), minutes, hours.
STEPS = [
    dict(id="copies", analysis="(all)", result="the published copies of LearnerSim's files (FILES.tsv)",
         cost="quick", kind="copies"),
    dict(id="registries", analysis="registries", cost="quick", kind="ls",
         result="Table 2 (rungs, rivals), the settings counts (5.1) and the target counts (4.3)",
         runs=[(REG, "model", ["subsystems.py", "--export"]), (REG, "model", ["mechanisms_registry.py", "--check"]),
               (REG, "model", ["constants_registry.py", "--summary"]),
               (REG, "model", ["target_registry.py", "--summary"])],
         expect=["0 problem(s)", "583 entries", "roles: judgement 295, structural 177, fitted 63, sourced 48",
                 "153 targets", "by role: diagnostic 70, held-out 46, tuned 37"], outs=[]),
    dict(id="fast-tier", analysis="fast-tier", cost="minutes", kind="ls",
         result="the release base B1 is world.py's defaults and reproduces its reference (4.4)",
         runs=[(REG, ".", ["checks/fast_tier.py"])], expect=[], outs=[]),
    dict(id="component-appendix", analysis="component-appendix", cost="quick", kind="ls",
         result="the per-component appendix, rebuilt from the registry",
         runs=[(APPENDIX, ".", ["model/release/component_appendix.py", "--check"])], expect=[],
         outs=["model/out/release/component-appendix.md"], keep=True),
    dict(id="final-calibration", analysis="final-calibration", cost="hours", kind="ls", scratch="CAL_SCRATCH",
         result="the release base's calibration: tuned rows (5.2), the known-answer battery (Table 3), KEEP B1",
         runs=[(FINAL_C, "model", ["diag/final_calibration.py", s]) for s in
               ("s-run", "s-report", "j-run", "j-report", "c-run", "c-report")],
         expect=[], outs=[f"{FC}/stage-{s}.{e}" for s in "sjc" for e in ("json", "md")]),
    dict(id="fingerprints", analysis="fingerprints", cost="hours", kind="ls",
         result="the fingerprints and the held-out read on B1, 25 of 38 in band (5.2)",
         runs=[(FINAL_C, "model", ["discrimination_v2.py", s]) for s in ("run", "report", "heldout")], expect=[],
         outs=[f"model/out/discrimination-v2/{f}" for f in ("result-v4.json", "heldout-v4.json", "heldout-v4.md")]),
    dict(id="rival-sort", analysis="rival-sort", cost="hours", kind="ls", scratch="LDA_SCRATCH_DIR",
         result="the rival sort (5.3)",
         runs=[(ROW417, "model", ["diag/row417_e7_31.py", s]) for s in ("setup", "go", "report")]
         + [(ROW425, "model", ["diag/row425_split_half.py", "report"])]
         + [(ROW426, "model", ["diag/row426_e7_variance.py", s]) for s in ("setup", "go", "report")],
         expect=[], outs=["model/diag/out/row417/report.json", "model/diag/out/row425/report.json",
                          "model/diag/out/row426/report.json"]),
    dict(id="advice-b1", analysis="advice-b1", cost="hours", kind="ls", scratch="LDA_SCRATCH_DIR",
         result="the design advice on B1 (Table 4)",
         runs=[(ADVICE_REG, "model", ["diag/row26_b1_advice.py", s]) for s in ("setup", "go", "report")],
         expect=[], outs=["model/diag/out/row26-b1/report.json"]),
    dict(id="world-ensemble-quick", analysis="world-ensemble", cost="minutes", kind="ls", scratch="EMU_SCRATCH",
         result="the world ensemble's frozen copy and its checks: check, trace and corners (4.5)",
         runs=[(ENSEMBLE_REG, "model/emulator", ["emulator_v6.py", s]) for s in EMU_QUICK],
         expect=[], outs=[f"model/emulator/out/v6/{p}.json" for p in EMU_QUICK if p != "freeze"],
         reported=[EMU_FREEZE], bytecode=True),
    dict(id="world-ensemble", analysis="world-ensemble", cost="hours", kind="ls", scratch="EMU_SCRATCH",
         result="the world ensemble on B1 (4.5, Table 5)",
         runs=[(ENSEMBLE_REG, "model/emulator", ["emulator_v6.py", s]) for s in
               EMU_QUICK + ("plan", "floor", "run", "match", "run-confirm", "run-eval", "report")],
         expect=[], outs=[f"model/emulator/out/v6/{p}.json" for p in EMU if p not in EMU_NOT_RERUN],
         reported=[EMU_FREEZE], design_size=344, env={"EMU4_HOURS": "1000"},
         bytecode=True),
    dict(id="flights", analysis="flight1, reflight, flight2, flight2-secondaries", cost="quick", kind="flights",
         result="flight 1, the re-flight and flight 2 (5.4, Table 6): the published aggregates against their hashes"),
    dict(id="e3-benchmark", analysis="e3-benchmark-protocol", cost="quick", kind="e3bench",
         dataset="e3-benchmark-aggregates",
         result="E3's row of Tables 7 and 8 as flown (5.4): the published aggregates against their hash"),
    dict(id="e3v1-edmcup", analysis="e3v1-edmcup", cost="quick", kind="e3bench", dir="e3v1",
         dataset="e3v1-edmcup-aggregates",
         result="version 1's form of E3 in Tables 7 and 8 and Figure 3 (5.4): the published aggregate against its hash, "
                "and rebuilt from the per-job records"),
    dict(id="release-1-1-0-reread", analysis="release-1-1-0-reread", cost="hours", kind="reread",
         result="the tuned readouts and the known-answer battery on the 1.1.0 release base (5.2, Table 3)"),
    dict(id="pi-band-recount", analysis="pi-band-recount", cost="quick", kind="recount",
         result="Table 3d: the 1.1.0 base's tuned findings under prediction-interval bands, 26 of 28 at the estimated "
                "tau^2 (5.2); and the earlier recount of version 1's readings"),
    dict(id="table3b-rescore", analysis="table3b-rescore", cost="minutes", kind="rescore",
         result="Tables 3b and 3c: the 1.1.0 base's tuned readings scored against the registry at 650ff54, 27 of 28; "
                "both bases' readings at e136119 (4.3, 5.2)"),
    dict(id="d0072-rows", analysis="d0072-rows", cost="quick", kind="d0072",
         result="MF_longgap_drop's source estimate, band and spent-seed mean, read from LearnerSim D0072 at 650ff54 "
                "(Abstract, Changes, 7.2)"),
    dict(id="flight-reruns", analysis="flight1, reflight, flight2", cost="hours", kind="flight-reruns",
         result="flight 1 and the re-flight rerun from the KDD Cup files, and flight 2's scorer on those spent runs "
                "(5.4, Table 6)"),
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
    for line in (HERE / "1.1.0.yaml").read_text(encoding="utf-8").splitlines():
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
        return "FAILED: no file listing for flight-aggregates in 1.1.0.yaml"
    return f"MATCH ({len(want)} files; the reruns are the flight-reruns step)" if not bad else "DIFFERS: " + ", ".join(bad)


def step_e3bench(s, tmp: Path):
    """E3 under the knowledge-tracing benchmark's protocol: its fits ran in the benchmark's harness, which is not
    packaged, so the published aggregates are checked against the hash in the release file. For version 1's form the
    per-job records ship too, and collect.py rebuilds the aggregate from them in a copy, compared byte for byte."""
    want = release_listing(s["dataset"])
    if not want:
        return f"FAILED: no file listing for {s['dataset']} in 1.1.0.yaml"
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


def step_recount(ls: Path, tmp: Path) -> str:
    """The recount re-scores the final calibration's base readings (shipped) against the target registry at two
    LearnerSim commits, which it reads from the clone with git. Run on a copy of code/; recount.json compared byte for
    byte."""
    root = tmp / "recount-code"
    shutil.copytree(CODE, root)
    d = root / "studies/simulation/pi-band-recount"
    runs = [([], "recount.json"),
            (["--stage-c", str(root / READINGS_11)], "recount-1.1.0-base.json")]      # Amendment 1 (Table 3d)
    for extra, name in runs:
        r = subprocess.run([sys.executable, "-I", "pi_band_recount.py", "--learnersim", str(ls), *extra], cwd=d,
                           capture_output=True, text=True)
        if r.returncode:
            return f"FAILED: pi_band_recount.py {' '.join(extra)}: {r.stderr.strip()[-200:]}"
        pub = CODE / "studies/simulation/pi-band-recount/out" / name
        if (d / "out" / name).read_bytes() != pub.read_bytes():
            return f"DIFFERS: out/{name}"
    return "MATCH (out/recount.json, out/recount-1.1.0-base.json)"


READINGS_11 = "studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json"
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
             "rescore-3b3c-v1readings-e136119.json")]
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


def step_reread(ls: Path, tmp: Path) -> str:
    """The final calibration's stage-C readouts for B1 rerun on the 1.1.0 release base: LearnerSim at e136119 in a
    temporary worktree, reread.py (run, then report) from a copy of code/; stage-c-b1-1.1.0.json compared byte for byte.
    Its jobs resume from the scratch folder, so a relaunch after a stop continues (REREAD_SCRATCH keeps it)."""
    root = tmp / "reread-code"
    shutil.copytree(CODE, root)
    wt = tmp / "ls-reread"
    r = subprocess.run(["git", "-C", str(ls), "worktree", "add", "--detach", str(wt), REREAD_AT], capture_output=True,
                       text=True)
    if r.returncode:
        return f"FAILED: worktree at {REREAD_AT[:7]}: {r.stderr.strip()[-200:]}"
    scr = os.environ.get("REREAD_SCRATCH", str(tmp / "reread-scratch"))
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    d = root / "studies/simulation/release-1-1-0-reread"
    try:
        for cmd in ("run", "report"):
            q = subprocess.run([sys.executable, "reread.py", cmd, "--learnersim", str(wt), "--scratch", scr], cwd=d,
                               env=env, capture_output=True, text=True)
            if q.returncode:
                return f"FAILED: reread.py {cmd}: {(q.stdout + q.stderr).strip()[-200:]}"
        name = "stage-c-b1-1.1.0.json"
        if (d / "out" / name).read_bytes() != (CODE / REREAD_OUT / name).read_bytes():
            return f"DIFFERS: {name}"
        return f"MATCH ({name})"
    finally:
        subprocess.run(["git", "-C", str(ls), "worktree", "remove", "--force", str(wt)], capture_output=True)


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
        return Path(src) if (Path(src) / ".git").exists() else None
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
        for s in steps:
            if s["kind"] == "copies":
                def ls_get():
                    nonlocal ls
                    ls = ls or ls_clone(a.ls, tmp)
                    return ls
                results.append((s["id"], step_copies(s, ls_get)))
            elif s["kind"] == "flights":
                results.append((s["id"], step_flights(s)))
            elif s["kind"] == "e3bench":
                results.append((s["id"], step_e3bench(s, tmp)))
            elif COST[s["cost"]] == 2 and not a.long and not a.only:
                results.append((s["id"], "SKIPPED (takes hours; pass --long or --only)"))
            else:
                ls = ls or ls_clone(a.ls, tmp)
                if ls is None:
                    results.append((s["id"], "SKIPPED (no LearnerSim clone: pass --ls or LS_DIR, or allow "
                                             "git to reach github.com)"))
                    continue
                results.append((s["id"], step_flight_reruns(ls, tmp) if s["kind"] == "flight-reruns"
                                else step_recount(ls, tmp) if s["kind"] == "recount"
                                else step_rescore(ls, tmp) if s["kind"] == "rescore"
                                else step_d0072(ls, tmp) if s["kind"] == "d0072"
                                else step_reread(ls, tmp) if s["kind"] == "reread"
                                else step_ls(s, ls, tmp)))
    for sid, res in results:
        print(f"{sid:20s} {res}")
    return 0 if all(r.startswith(("MATCH", "SKIPPED")) for _, r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
