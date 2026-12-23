#!/usr/bin/env python3
"""
snapshot.py: verbatim copies, at a pinned commit, of the LearnerSim files that the version 1 release of the
learning model (release learning-model-2026; research/article/an-open-learning-model-specification.md) prints numbers
from, so that the release's code package, its provenance files and its notebooks can read them like any other
committed output.

WHY A COPY. The simulator, its registries and its run outputs live in the public repository LearnerSim
(https://github.com/Learning-Design-Alliance/LearnerSim). The release cites that repository by commit and
path, and its reproduce.py reruns each analysis from a clone of it. The report builder, the code-package builder and
the notebooks read committed outputs from this repository's tree, so the cited outputs are copied here, byte for byte,
from the commit named beside each, and shipped in the release's code/ under
studies/simulation/learnersim-v1/<the same path as in LearnerSim>. Nothing is edited. The copies are not a
runnable tree: run the simulator from LearnerSim at the commit (REPRODUCE.md in the release folder).

WHICH COMMIT. Every file is taken at one commit, TAG. For version 1.2.0 that is 320fc29, the head of LearnerSim's
release branch for 1.2.0 (repinned 22 Dec 2026 from 7741750: 320fc29 merges LearnerSim #587, which rewords comments in
model/world.py and one Lean file and rebuilds the model explorer and the component appendix; no line of code changes, and
of the copies only model/world.py, by one docstring, and model/out/release/component-appendix.md, by world.py's hash,
differ). Before it, 7741750 (repinned 19 Dec 2026 from cd94c79: 3ee7025 merges LearnerSim #556, D0079, which makes the
evaluator and the IL pattern end the day of the last practice before a delayed check, and 7741750 merges #558, which
regenerates the component appendix after it; of the copies only model/world.py, by the new function end_of_day, and
model/out/release/component-appendix.md, by world.py's hash and its Code rows' line numbers, differ). Before it, cd94c79 (repinned 18 Dec 2026 from 254685d: cd94c79 merges LearnerSim #551, which adds Lean files
under formal/ and a changelog line and changes no other file, so no copy here changes). Before it, 254685d (release-1.2.0, PR #530; repinned 16 Dec 2026 from ba917a6, its parent, which 254685d changes
only in the text of decision record D0076, a file not copied here, so no copy changes). ba917a6 merged `dev` into the
branch on 16 Dec 2026 (maintainer: a version
takes every correction found before its release): D0076 (V8E_PHI_U .975 -> .976, a value rounded twice), the
sourced-figure fixes, the wiki references and four estimator options off by default. Of the copies, eight differ
between fbd6e02 and ba917a6 (the three target files, mechanisms.yaml, constants.yaml, world.py, estimator.py and the
component appendix). fbd6e02 (repinned 16 Dec 2026) was the code freeze 8bef95a plus the release notes, the Lean
specification's cut-over and the component appendix rebuilt from the registry (reproduction 9, F1); of the copies only
model/out/release/component-appendix.md differs between 8bef95a and fbd6e02. 8bef95a was the pin from the first 1.2.0
repin (15 Dec 2026; 27 of the copies change from 0119d08, README.md says which). Before it, TAG was
0119d08 (David, 28 Nov 2026: everything is pinned at one
commit; repinned 29 Nov 2026 from c79d80f, the private development repository's v1.0.0 tag, to f95eea9, the commit
that first published LearnerSim; repinned 30 Nov 2026 to 0119d08, where the world ensemble's `freeze` stage copies its
files from LearnerSim's own working tree instead of a development commit LearnerSim does not hold). Of the files here
only model/emulator/emulator_v6.py differs between f95eea9 and 0119d08; f95eea9 to 0119d08 otherwise changes only
LearnerSim's site and README prose, which V1 does not pin (David, 30 Nov 2026: V1 pins the code needed to run the
simulator; site and prose changes on LearnerSim's main never trigger a repin). The outputs were written at earlier
commits of the development history, which is not public (named beside each constant below, for the record), and are
unchanged at TAG; `verify` checks each copy against TAG. At f95eea9 some registry and record files differ in their
prose from c79d80f (numbers of studies not yet published removed); no value the article prints changed. The registries at TAG hold 31
component records, the 29 of the version 1 base and two switches that are off by default (carry-over, D0036, and
missed school days, D0037), and their settings; the article counts them at TAG.

READS NO CORPUS. The simulator reads no data file; every file here is code, a registry or an aggregate output.

    LS_DIR=<LearnerSim clone> python3 studies/simulation/learnersim-v1/snapshot.py build
    LS_DIR=<LearnerSim clone> python3 studies/simulation/learnersim-v1/snapshot.py verify
    python3 studies/simulation/learnersim-v1/snapshot.py list     # FILES as a table (no clone needed)

LS_DIR defaults to ../LearnerSim beside this repository. `verify` fails if any copy differs from its commit
or any file here is not listed. FILES.tsv (commit, path, SHA-256) is written by `build` and shipped beside the copies.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LS = Path(os.environ.get("LS_DIR", ROOT.parent / "LearnerSim"))
REPO = "https://github.com/Learning-Design-Alliance/LearnerSim"

TAG = "320fc29bdbf0bfc01a2cec90c93145f18fc5c055"   # LearnerSim 320fc29 (release-1.2.0 head: cd94c79 plus #556, D0079, the evaluator day end, #558, the appendix regenerated, and #587, comments reworded): every file below is copied at this commit
# The development commits that wrote each output, for the record (not public; each output is unchanged from its
# commit to TAG):
#   registries and release base, as first counted 852f612; final calibration stage S 89f9cfc, stage J f156f90,
#   stage C 1bc0d35; fingerprints and held-out read 4b56870; rival sort 81cee9d, 968ce0d, e703f4f; design advice on
#   B1 f87097c (registration f026cf5); world ensemble on B1 25a8216 (registration ec3b678, Amendment 4); appendix
#   da58edc, regenerated at 28edae2 for two prose wordings of the registry, at 83ad851 for the new checksum of
#   model/constants.yaml, and at the v1.0.0 tag (c79d80f) for its wording ("process model", "entry"; tables' values
#   unchanged); the flights' scripts ported to model/flights/, with E0 restored at 83ad851.
REG = FINAL_C = STAGE_J = STAGE_S = DISC_V4 = ROW417 = ROW425 = ROW426 = TAG
ADVICE = ADVICE_REG = ENSEMBLE = ENSEMBLE_REG = APPENDIX = FLIGHTS = TAG

EMU = ["check", "computed-in", "corners", "design", "emulator", "floor", "freeze", "match", "placement", "runs",
       "summary", "trace", "worlds"]

FILES: list[tuple[str, str]] = [
    # registries, release base, decision records, disclosures (Table 2; Sections 4.1-4.4)
    *[(REG, f"model/{p}") for p in [
        "mechanisms.yaml", "mechanisms_registry.py", "constants.yaml", "constants_registry.py", "targets.yaml",
        "targets-2.yaml", "targets-3.yaml", "target_registry.py", "release_base.py", "flight.yaml",
        "out/release/disclosures-draft.md"]],
    *[(REG, f"decisions/{p}") for p in [
        "D0029-final-calibration-settled-changes.md", "D0030-p8-reliability-matched.md",
        "D0031-heldout-additions.md", "D0032-d0030-diagnosis-corrected.md", "D0033-v1-registry-fixes.md",
        "D0034-cross-family-grades-on-full-text.md"]],
    (REG, "checks/EQUIVALENCE.md"),
    # final calibration (Section 4.4, 5.2, Table 3)
    (FINAL_C, "model/diag/final_calibration.py"),
    (STAGE_S, "model/diag/out/final-calibration/stage-s.json"), (STAGE_S, "model/diag/out/final-calibration/stage-s.md"),
    (STAGE_J, "model/diag/out/final-calibration/stage-j.json"), (STAGE_J, "model/diag/out/final-calibration/stage-j.md"),
    (FINAL_C, "model/diag/out/final-calibration/stage-c.json"), (FINAL_C, "model/diag/out/final-calibration/stage-c.md"),
    (FINAL_C, "model/diag/out/final-calibration/PLACEMENT.md"),
    # fingerprints and the held-out read (Section 5.2)
    (FINAL_C, "model/discrimination_v2.py"),
    *[(DISC_V4, f"model/out/discrimination-v2/{p}") for p in
      ["result-v4.json", "heldout-v4.json", "heldout-v4.md", "placement-v4.md"]],
    # rival sort (Section 5.3)
    (ROW417, "model/diag/row417_e7_31.py"), (ROW417, "model/diag/out/row417/report.json"),
    (ROW417, "model/diag/out/row417/report.md"),
    (ROW425, "model/diag/row425_split_half.py"), (ROW425, "model/diag/out/row425/report.json"),
    (ROW426, "model/diag/row426_e7_variance.py"), (ROW426, "model/diag/out/row426/report.json"),
    (ROW426, "model/diag/out/row426/report.md"),
    # the design advice on B1 (Table 4)
    (ADVICE_REG, "model/diag/row26_b1_advice.py"),
    (ADVICE, "model/diag/out/row26-b1/report.json"), (ADVICE, "model/diag/out/row26-b1/README.md"),
    # the world ensemble on B1 (Section 4.5, Table 5)
    (ENSEMBLE_REG, "model/emulator/emulator_v6.py"),
    *[(ENSEMBLE, f"model/emulator/out/v6/{p}.json") for p in EMU],
    # the per-component appendix (Appendix; generated from the registry at its own commit, which holds 31 records:
    # Table 2's 29 and the two default-off switches carry-over and attendance)
    (APPENDIX, "model/release/component_appendix.py"), (APPENDIX, "model/out/release/component-appendix.md"),
    # the code the appendix cites by line (model/world.py, model/code_anchors.yaml), at the appendix's commit
    (APPENDIX, "model/world.py"), (APPENDIX, "model/code_anchors.yaml"),
    # the scripts that ran and scored the three test flights (Section 5.4, Table 6), ported to the simulator with the
    # two arms of flight 2's secondary roster removed (model/flights/README.md); flight 2's driver and scorer and the modules they call
    *[(FLIGHTS, f"model/flights/{p}") for p in [
        "README.md", "flight1_bridge06.py", "kt_check.py", "dry_flight.py", "retention_v2.py", "flown_forgetting.py",
        "reflight.py", "score_reflight.py", "reflight_rehearsal.py", "reflight_floor_v3_rehearsal.py",
        "reflight_floor_v3_longbins.py", "flight2_secondaries.py", "compare_aggregate.py", "run_harness.sh",
        "run_rest.sh", "run_analyse.sh"]],
    *[(FLIGHTS, f"model/{p}") for p in [
        "flight2.py", "score_flight2.py", "preflight2.py", "score_preflight2.py", "reflight_loader.py",
        "reflight_split.py", "estimator.py", "e3_core.py", "e3_forgetting_laws.py", "layout.py"]],
]


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(LS), *args], check=True, capture_output=True).stdout


def full(c: str) -> str:
    return git("rev-parse", c).decode().strip()


def rows() -> list[tuple[str, str, bytes]]:
    return [(full(c), p, git("show", f"{c}:{p}")) for c, p in FILES]


def tsv(rs) -> str:
    head = f"# LearnerSim ({REPO}): commit, path, SHA-256 of the copy under this folder\n"
    return head + "".join(f"{c}\t{p}\t{hashlib.sha256(b).hexdigest()}\n" for c, p, b in rs)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if mode == "list":
        for c, p in FILES:
            print(f"{c[:9]}  {p}")
        return 0
    if len({p for _, p in FILES}) != len(FILES):
        sys.exit("a path is listed twice")
    rs = rows()
    if mode == "build":
        for c, p, b in rs:
            dst = HERE / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(b)
        (HERE / "FILES.tsv").write_text(tsv(rs))
        print(f"BUILD OK: {len(rs)} files")
        return 0
    bad = [p for _, p, b in rs if not (HERE / p).is_file() or (HERE / p).read_bytes() != b]
    if (HERE / "FILES.tsv").read_text() != tsv(rs):
        bad.append("FILES.tsv")
    listed = {p for _, p in FILES} | {"FILES.tsv", "snapshot.py", "README.md", "MEMORY.md", "explorer_figures.py", "V1.0.1-QUEUE.md"}
    extra = [str(f.relative_to(HERE)) for f in HERE.rglob("*") if f.is_file()
             and "__pycache__" not in f.parts and str(f.relative_to(HERE)) not in listed]
    bad += [f"not listed: {x}" for x in extra]
    print("VERIFY FAILS: " + "; ".join(bad) if bad else f"VERIFY OK: {len(rs)} files match their commits")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
