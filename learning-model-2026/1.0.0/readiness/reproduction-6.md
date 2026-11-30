# Reproduction 6: learning-model-2026 1.0.0

Independent reproduction agent, 30 Nov 2026. I had no part in the analyses, the draft, the release, any correction pass
or the earlier audits. Branch `audit/learning-model-2026-repro-6`, at 094bcad4c5c34b4c3e107128926d40f2bd67cb61.
`git merge-base --is-ancestor da2349e16 HEAD` succeeds, so the audited commit contains the last headline correction
(corrections 10, named in `readiness.yaml` `cooling_off`; corrections 12 states it changes no headline).

## Setup

- I copied the release directory (`research/wiki/research/releases/learning-model-2026/`: `1.0.0.yaml`, `code/`,
  `reproduce.py`, `REPRODUCE.md`, `notebooks/`, 12 MB) to a scratch folder, and every step ran from that copy.
- Simulator: the local LearnerSim clone at `/home/user/learnersim`, read only, passed with `--ls`. `reproduce.py` pins
  0119d088b9b604b673006324bdaa7539025006d8 and adds a temporary `git worktree` of the clone at that commit for each
  step, removing it afterwards. For `world-ensemble-quick` I ran `reproduce.py` through a small wrapper that copied the
  step's `model/emulator/out/v6/` out of the worktree before its removal, so I could compare the outputs myself; it
  changes nothing else.
- Python 3.13.18. Four cores, 16 GB. `TMPDIR` was my scratch folder. One heavy step at a time.
- No corpus was present (no KDD Cup 2010, EDM Cup, ASSISTments, XES3G5M or TIMSS file).

## Steps

| step | how run | result | time / note |
|---|---|---|---|
| `copies` | `python3 reproduce.py --ls <clone> --only ...` | MATCH | every `FILES.tsv` hash, now at 0119d08 |
| `registries` | same | MATCH | each expected count string present |
| `component-appendix` | same | MATCH | |
| `fast-tier` | same | MATCH | 2 min 59 s |
| `world-ensemble-quick` | same (wrapped, see Setup) | MATCH | 15 min 45 s. "check.json, trace.json equal with the values set aside as published ...; freeze.json differs as expected (fields commit, source; 18 of 22 file hashes equal; only in the rerun: model/evaluator/levels.yaml; only in the published: model/certainty/board.yaml; hash differs: model/evaluator/compile.py, model/evaluator/levers.yaml, model/world.py)". New step since reproduction 5 |
| `flights` | same | MATCH | 5 files against the release file's hashes |
| `e3-benchmark` | same | MATCH | 1 file |
| `e3v1-edmcup` | same | MATCH | against its hash, and rebuilt from the per-job records |
| `final-calibration` | not run | SKIP | hours; outside this brief |
| `fingerprints` | not run | SKIP | hours; outside this brief |
| `rival-sort` | not run | SKIP | hours; outside this brief |
| `advice-b1` | not run | SKIP | hours; outside this brief (reproduction 5 ran it at f95eea9: MATCH) |
| `world-ensemble` | not run | SKIP | hours; outside this brief |
| `flight-reruns` | not run | SKIP | hours, needs the KDD Cup files; outside this brief, and being run separately |

**`world-ensemble-quick`, checked by hand from the kept outputs** (not only through `reproduce.py`'s own comparison):

- `corners.json`: byte-identical to the published copy (the marker line set aside). 264 builds, `failed` empty,
  `centre_is_b1` true.
- `check.json`: bytes differ; with each configuration's `seconds` removed from both, the two are equal. The rerun's
  `c000` and `c111` both read `identical: "24/24"`, `bit_identical: true`, as published. The seconds differ (rerun about
  1.7-2.2 times the published, e.g. `c000` full 612.1 against 324.3), as wall-clock times do on a busy machine.
- `trace.json`: bytes differ; the rerun lists each helper's compiled file as an absolute path inside the temporary
  worktree (`.../model/__pycache__/layout.cpython-313.pyc`, `targets_files.cpython-313.pyc`), the published copy the
  same files relative to the repository root, and `repo_not_helpers` is empty for all three jobs in both. With the
  worktree prefix removed they are equal.
- `freeze.json`: rerun `{branch: B1, commit: 0119d08..., source: "working tree", sim: <scratch>/emulator-sim-v6}`,
  published `{branch: B1, commit: 1bc0d35..., sim: <scratch>/emulator-sim-v6}`; 22 files each; 18 hashes equal;
  `levels.yaml` in the rerun in place of `certainty/board.yaml`; `world.py`, `evaluator/compile.py` and
  `evaluator/levers.yaml` hashes differ. The frozen copy's `model/evaluator/levels.yaml` holds 35 `synth-`/`mech-`
  entries. All exactly as `1.0.0.yaml`, `REPRODUCE.md`, the article and corrections 12 state.

## Checks of what ships

- `code/SHA256SUMS`: `sha256sum -c` passes for all 174 entries, and the set listed equals the set present.
  `board/package_code.py --release learning-model-2026 --check` (in the worktree): "current (174 files)".
- Dataset hashes and sizes in `1.0.0.yaml`, recomputed as the file defines them, all MATCH:
  - `learnersim-target-registry`: 3d59b6e9..., 2,312,430 bytes, and the three per-file hashes (copies with the
    marker line removed; each also byte-identical to the clone's working-tree file and to `FILES.tsv` at 0119d08).
  - `e3v1-edmcup-aggregates`: 3aa66ca9..., 9,671 bytes.
  - `e3-benchmark-aggregates`: b151d53d..., 7,265 bytes.
  - `flight-aggregates`: e6c2bbab..., 249,054 bytes, and each of the five per-file hashes.
  - The external corpora's hashes could not be checked (files absent).
- Every LearnerSim reference in `1.0.0.yaml` names 0119d08 (12 analyses' `commit:`, 3 `LearnerSim@` refs); the three
  other commits are in this research repository (unchanged since reproduction 5).
- The four notebooks: code cells extracted and run with `RELEASE_DIR` set to the copy; all exit 0 (`rq1-components`
  10 asserts, `rq2-calibration` 2, `rq3-advice` 6, `rq4-flights` 11). `rq1-components` names 0119d08.
- From `code/`: `figure_auc.py --check` prints "benchmark AUC figure is current"; `explorer_figures.py --check` prints
  "explorer figures are current".

## What changed since reproduction 5 (595db33e5..094bcad4c), checked against its source

`git diff 595db33e5..HEAD -- research/article research/wiki/research/releases/learning-model-2026` touches the
article's Section 9 and Table 9, the `rq1-components` notebook, the report's `figdata.py`, `ls-views.yaml` and
`ls-labels.yaml` (and their packaged copies), `1.0.0.yaml`, `REPRODUCE.md`, `reproduce.py`, the learnersim-v1 copies'
`FILES.tsv`, `README.md`, `snapshot.py` and `emulator_v6.py`, the code manifest and the checksums. No number in the
paper's results changed; every change concerns the pin (f95eea9 to 0119d08) and the world ensemble's `freeze`.

- **Only one cited file changed between the pins.** Comparing `FILES.tsv` before and after, the only one of the 86
  copies whose SHA-256 changed is `model/emulator/emulator_v6.py` (9819eaae... to 82e95647...); every other copy, every
  output among them, is byte-identical at both commits, and `copies` reads MATCH at 0119d08. This supports Section 9's
  "every output is unchanged" at 0119d08 and "one script changed before 0119d08", and `1.0.0.yaml`'s "only the world
  ensemble's freeze stage changed among the files cited". MATCH.
- **The new `freeze`.** The diff of `emulator_v6.py` replaces `git show` at `BASE_COMMIT` (1bc0d35) with a read of the
  repository's working tree, records HEAD and `"source": "working tree"`, and adds a docstring paragraph; nothing else in
  the script changed. As described in the article, `1.0.0.yaml`'s `world-ensemble` analysis and `REPRODUCE.md`. MATCH.
- **"The copy it takes is equivalent to the run's: rerun from it, ... check, trace and corners ... reproduce their
  published outputs."** Reproduced above, with the set-asides `REPRODUCE.md` lists. MATCH.
- **What the rerun's `freeze.json` differs in** (commit, source, the copy's path, `levels.yaml` for the board file,
  three hashes; "18 files byte-identical"). MATCH, above.
- **"The evaluator reads the same 35 evidence levels from `evaluator/levels.yaml`".** The 35 in `levels.yaml` is
  confirmed; that the development board file held the same 35 pairs is not checkable (the board file does not ship),
  but the equivalence it supports is shown by `check`'s 24/24 bit-identical runs and `corners`' byte-identical output.
  See N2.
- **The model explorer.** Running the report's own `figdata.py --check` with `LSIM_ROOT` set to the clone: "ls-views.yaml
  is the extract at 0119d088b9b6", "ls-labels.yaml is the extract at 0119d08". Extracting at both pins with
  `figdata.extract`: the page is `site/explorer.html` at 0119d08 and `site/index.html` at f95eea9, and the extracts
  differ only in `commit`, `source` and `source_sha256`; the labels differ only in `commit`. So "its data are the same
  at both commits" (article), "its data block is identical to that of site/index.html at f95eea9" (`1.0.0.yaml`) and
  "the labels are the same" (`figdata.py`) MATCH; `explorer_figures.py --check` passes, so Figures 1 and 2 are unchanged.
- **Target registry.** "the three files are byte-identical at f95eea9 and 0119d08": their `FILES.tsv` hashes are
  unchanged and equal the release file's. MATCH.
- **Table 9's new row** names `world-ensemble-quick` (the copy and its checks) and `world-ensemble`, as `reproduce.py`'s
  steps are. MATCH. **`REPRODUCE.md`'s step table** ("minutes"; compares `check.json`, `trace.json`, `corners.json`;
  `freeze.json` reported) agrees with what the step does. MATCH.
- **`reproduce.py`'s new comparisons.** `same_as_written` removes only `configs.*.seconds` from `check.json`, and for
  `trace.json` only the worktree prefix of strings; `freeze_differences` reports and never fails. The step's verdict
  agrees with my own comparison above.
- **Historical statements kept.** "at f95eea9, when the prose of one entry (state estimation) was reworded" (the
  appendix's last regeneration) and `REPRODUCE.md`'s 29 Nov record at f95eea9 remain as history; consistent with
  corrections 12 R2 and with reproduction 5.

## Mismatches

Unexplained: none.

## Notes

- **N1.** "Between the two commits ... the rest changed only the repository's website and its prose" (article, Section 9;
  likewise `1.0.0.yaml` and corrections 12) can be checked from the release only for the files it cites (above: only
  `emulator_v6.py` changed among the 86). That nothing else in LearnerSim's code changed in that range is not checkable
  from the release; I was not able to list the range's commits in the clone from this isolated worktree.
- **N2.** That the development repository's `certainty/board.yaml` held the same 35 id-to-level pairs as `levels.yaml`
  is stated, not checkable (the board file does not ship); the equivalence it supports is reproduced by check, trace
  and corners.
- **N3.** The article's parenthesis on how the rerun's record of the copy differs lists the commit, the source and the
  evidence-level file, but not that `world.py`, `compile.py` and `levers.yaml` have other hashes; `1.0.0.yaml` and
  `REPRODUCE.md` give the full list. Wording only.
- **N4.** `REPRODUCE.md` describes `trace` as checking that "every file a job opens comes from the copy"; the trace
  records two helpers' compiled files opened from the repository and passes because none is outside the helpers
  (`repo_not_helpers` empty). The same document says, a sentence later, that `trace.json` "lists the files a job opened
  from the repository". Wording only.
- **N5.** `world-ensemble-quick` took 15 min 45 s here on a shared machine; "minutes" holds.
- **N6.** `reproduce.py`'s docstring still gives the release's former title (reproduction 5 N4, unchanged).

reproduction: {date: 2026-11-30, by: agent, report: reproduction-6.md, unexplained_mismatches: 0, audited_commit: 094bcad4c5c34b4c3e107128926d40f2bd67cb61}
