# Scope audit 11: learning-model-2026, verification of corrections 15

An independent agent with no part in the analyses, the draft, the release, any correction pass or the earlier audits
wrote this audit on 2026-11-30. It was run at e8936006e74d290e0906784f014c519d16a7cb11 on the branch
`audit/learning-model-2026-scope-11`. `git merge-base --is-ancestor da2349e16 HEAD` holds, so the last headline
correction (corrections 10) is in the audited commit.

**Scope.** Corrections 15 (`research/readiness/learning-model-2026/corrections-15.md`), which answers scope audit 10
(F1, F2 and notes N1 to N3). The audit read `git diff 1103b1074..HEAD -- research/article
research/wiki/research/releases/learning-model-2026` (Section 9 of the article, the `world-ensemble` analysis in
`1.0.0.yaml`, and `REPRODUCE.md`). It checked them against `model/emulator/emulator_v6.py` and
`model/emulator/README.md` at LearnerSim 0119d08 (from a no-checkout clone in scratch), against `reproduce.py`,
against the published files in the release's `code/studies/simulation/learnersim-v1/model/emulator/out/v6/`, and,
for the order of commits, against the development history that the release file names (25a8216 and its parent
commits, from a no-checkout clone in scratch). No multi-hour stage was run. An OPEN finding is text that is wrong,
unsupported or misleading. A wording issue is a note.

## What was checked, and how

| Check | Result |
|---|---|
| F1: the run stages stop launching jobs after `EMU4_HOURS` (default 1.9) | Confirmed. At 0119d08 the `run`, `run-confirm` and `run-eval` entries read `float(os.environ.get("EMU4_HOURS", "1.9"))` and pass `deadline = time.time() + hours * 3600` to `run_jobs`, which stops launching at the deadline and waits for live jobs. "Stop launching jobs" is the exact behaviour. |
| F1: the published run ran them in chunks; a rerun sets `EMU4_HOURS` high (`reproduce.py`: 1000) | Confirmed. The published `placement.json` says "run in chunks under 2 h (EMU4_HOURS 1.9), resumable from per-job records". `reproduce.py`'s `world-ensemble` step has `env={"EMU4_HOURS": "1000"}` and runs the stages in the recorded order (freeze, check, trace, corners, plan, floor, run, match, run-confirm, run-eval, report). |
| F1: which files the stages write | Confirmed. `freeze()`, `check()`, `trace()`, `corners()`, `plan()`, `floor()`, `match()`, `fit_all()` (called from `match`, writes `computed-in.json`), `worlds_pick()` (called from `match`) and `report()` (writes `emulator.json`) write the ten files the release file names. No file at 0119d08 writes `summary.json` or `placement.json`. `candidates.json` is written only when `match` registers a search candidate; the published `match.json` has `pending: []`, and no `candidates.json` is published. See N2 on `runs.json`. |
| F1: `placement.json` was committed before the run; `summary.json` and the compacted `runs.json` after it | Confirmed in the development history. `placement.json` appears in one commit only, 5c3f8b8 ("placement table, and the check and corners results, before plan and the long run", 27 Nov), before the result commit 25a8216 (28 Nov), which adds `summary.json`, `runs.json`, `emulator.json` and the rest. The published `runs.json` carries the note "Written by emulator_v6 collect, compacted for the 1 MB limit". |
| F1: Section 9's "runs the analysis as the release file records it" | Holds for this step now: the release file records the stage order, `EMU_SCRATCH`, `OMP_NUM_THREADS=1` and that a rerun raises `EMU4_HOURS`, and `reproduce.py` does exactly that. The files the step does not compare (`freeze`, `placement`, `summary`, `runs`, in `EMU_NOT_RERUN`) are the ones the release file says are not stage-written as published, or (freeze) differ by design, as the release file and Section 9 both state. |
| F2: Section 9's set-aside sentence | Resolved. "lists the values set aside, such as the wall-clock times ... and the paths of the checkout" reads as examples, and `REPRODUCE.md` holds the full list. "two published files made from them after the run (a summary and a compacted record of the jobs)" describes `summary.json` and `runs.json`. |
| N1: `REPRODUCE.md`'s time estimate | Supported by its stated sources. `placement.json` estimates "about 10.4 h ... plus about 0.5 h" (10.9); `design.json` has `planned_hours_at_3_workers` 10.476 (10.5). See N3. |
| N3: `REPRODUCE.md`'s table row | Resolved: the row names the checkout's paths among the set-aside values, matching the prose and `EMU_SET_ASIDE`. |
| `copies` step | `reproduce.py --ls /home/user/learnersim --only copies`, run from a scratch copy of the release folder: MATCH. |
| Package and report | `package_code.py --release learning-model-2026 --check`: current (174 files). `render_report.py --release learning-model-2026 --check`: current. |

## Findings

None open.

## Notes (not counted)

- N1. The release file calls `summary.json` "a summary of emulator.json". It also carries run 5's verdict beside each
  advice comparison (`run5_verdict`) and an empty `run5` field; no `run5` field appears in `emulator.json`
  (`model/emulator/README.md` at 0119d08 presents the run 5 against run 6 comparison from these files). "A summary
  of emulator.json, with run 5's verdicts beside it" would be exact. It changes nothing a reader does: the file is
  checked by its hash in the `copies` step either way.
- N2. The release file lists the files the stages write without `runs.json`, then says the compacted `runs.json` was
  "made from them after the run". At 0119d08 `match` calls `collect()`, which writes a full `runs.json`; the published
  file is that output compacted afterwards (its own note says so), not a file made from the other outputs. A rerun
  will write an uncompacted `runs.json` that the release file's list does not lead a reader to expect. Section 9's
  "a compacted record of the jobs" and `REPRODUCE.md` describe it correctly. Suggested wording: "the stage-written
  runs.json was compacted after the run".
- N3. "About 10 to 11 hours" follows the two published estimates. The measured job-seconds in the published
  `runs.json` (96,943 s, 8.98 h at three workers) plus the 64 evaluator jobs (about 0.49 h at the published median
  of 83.4 s) give about 9.5 hours before the check, floor, fits and report stages, so a run on that machine is likely
  to fall near the lower end. Not misleading as a planning figure, since it names its sources.

Open findings: 0.

scope_audit: {date: 2026-11-30, by: agent, report: scope-audit-11.md, open_findings: 0, audited_commit: e8936006e74d290e0906784f014c519d16a7cb11}
