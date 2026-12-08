# Reproduction 8: learning-model-2026 1.1.0

Independent reproduction agent, 7 Dec 2026. I had no part in the analyses, the draft, the release, any correction pass
or the earlier audits. Branch `audit/lm2026-repro-8`.

**Commits.** The work started at f0714c1a019af75d6493a6ffd22f9b25cd9a9da6 (release commit 91536dc5b9; last headline
correction 64b9d56073 an ancestor). Two headline corrections landed on main during the run: a6a6268494 (corrections 18)
and c40854a8f8 (corrections 19, follow-up de22e6e671). Then corrections 20 (53ed9b2223, not a headline correction)
repackaged `consolidation.py` in answer to U1 below. I rebased onto origin/main three times. The audited commit is
53ed9b222314a752a5813cd064518df2729b56f6, the commit that adds `corrections-20.md`. `git merge-base --is-ancestor
c40854a8f8 HEAD` succeeds, and `readiness.yaml`'s `cooling_off.last_headline_correction_commit` is
c40854a8f87fdc140cdc71d8f19ad9da494fce2a. The long steps ran on the release directory at f0714c1. Every quick step, the
new `d0072-rows` step, the notebooks and the sign check were rerun on the release directory at
f5437880523fb0ef04cf131f1120da132593e0ff, which includes corrections 19. The package checks and the consolidation
script were checked again at 53ed9b2. "Carried over" says what carried over between the three commits, and why.

Held-out (sealed) values: none read, printed or written. Logs and the outputs I printed went through
`python3 shared/sealed.py redact`. Outputs were compared with `cmp` and by program, and their values were not printed.

## Setup

- For each commit I copied the release directory (`research/wiki/research/releases/learning-model-2026/`, 12 MB) to a
  fresh scratch folder and ran every step from that copy.
- Simulator: a fresh clone of <https://github.com/Learning-Design-Alliance/LearnerSim> (its main at 531a473). It holds
  650ff54dfa67c250977b18bcda8c8f59339015c1, e136119901ab2b0780ded1c8fc1901f5fc07f480, e412139, 5cb9afa and the tag
  v1.0.0, which resolves to 0119d088b9b604b673006324bdaa7539025006d8. I passed the clone to every step with `--ls`
  (absolute path; see N3).
- Python 3.13.18 with numpy 2.4.6, scipy 1.17.1, PyYAML 6.0.3 and pandas 3.0.5, the pins in `model/requirements.txt`.
  `OMP_NUM_THREADS=1`, `TMPDIR` in my scratch folder. Four cores, shared with another agent's consolidation jobs
  (load average 7 to 9 during the long steps).
- Corpora: `reproduce.py` found none (no `KDD_*` or other corpus variable is set), so the steps that need one are
  SKIPPED. See N6.

## Steps

| step | at f0714c1 | at f543788 (c40854a included) | time | note |
|---|---|---|---|---|
| `copies` | MISMATCH-explained | MISMATCH-explained | s | U0 below: `reproduce.py` re-redacts without the package's key-line rule. With that one argument the step reads MATCH ("18 redacted copies checked against LearnerSim at 0119d08") |
| `registries` | MATCH | MATCH | s | |
| `component-appendix` | MISMATCH-explained | MISMATCH-explained | s | same cause as `copies`. MATCH with the argument |
| `flights` | MATCH | MATCH | s | 5 files against the release file's hashes |
| `e3-benchmark` | MATCH | MATCH | s | |
| `e3v1-edmcup` | MATCH | MATCH | s | against its hash, and rebuilt from the per-job records |
| `pi-band-recount` | MATCH | MATCH | s | `out/recount.json` and `out/recount-1.1.0-base.json`, byte for byte |
| `table3b-rescore` | MATCH | MATCH | min | `rescore-3b3c-1.1.0-650ff54.json`, `rescore-3b3c-1.1.0.json` and `rescore-3b3c-v1readings-e136119.json`, byte for byte |
| `d0072-rows` (new in corrections 19) | n/a | MATCH | s | `d0072-rows.json`, byte for byte |
| `fast-tier` | MATCH | carried over | min | BASE, IDENTITY, PLANTS, RULE and TARGETS checks |
| `world-ensemble-quick` | MATCH | carried over | min | `corners.json` byte-identical. `check.json` equal except for the wall-clock seconds. `trace.json` equal once paths are relative. `freeze.json` differs as REPRODUCE.md says it will (commit and `source`; 18 of 22 hashes equal; `levels.yaml` in place of the board file) |
| `release-1-1-0-reread` | **MATCH** | carried over | 41 min | `stage-c-b1-1.1.0.json`, byte for byte, from `reread.py run` and `report` at e136119 |
| `final-calibration`, `fingerprints`, `rival-sort`, `advice-b1`, `world-ensemble` | SKIPPED | SKIPPED | hours | each takes hours, and none is new or changed in 1.1.0. The outputs are unchanged at 0119d08 and checked by `copies` |
| `flight-reruns` | SKIPPED | SKIPPED | | needs `KDD_BRIDGE06` and `KDD_ALGEBRA0607`, which are not set (N6). The published aggregates read MATCH in `flights` |
| `consolidation`, `retention-band-1d` | not rerun | not rerun | | records by design: rented machines and four corpora that are not redistributed (REPRODUCE.md). At 53ed9b2 the packaged script is f1e20e17's (U1, resolved). On a copy, `python3 consolidation.py report` stops at `import part_b`, a helper study that is not packaged, as the release file says; the shipped `out/consolidation.json` is untouched. Checked through `SHA256SUMS` and the provenance |

**Timings.** At f0714c1, the eight quick steps took 8 min 07 s in one `reproduce.py` call, almost all of it
`table3b-rescore`. `fast-tier`, `world-ensemble-quick` and `release-1-1-0-reread` took 60 min together. The reread
took 41 min of that. Its docstring estimates about 20 minutes on 4 workers; the difference is the shared machine's
load. At f543788, the nine quick steps took 8 min 44 s. The reread is resumable from its per-job records (each job
under 7 minutes), and it ran detached under a tracked memory and disk watcher.

**Invocations run by hand, exactly as `1.1.0.yaml` writes them**, each on a fresh copy of `code/`:
- `pi-band-recount`, from its folder: `--stage-c ../release-1-1-0-reread/out/stage-c-b1-1.1.0.json` (the relative
  path the release file gives), then without `--stage-c`, then `--floor`. Each exited 0.
  `recount-1.1.0-base.json`, `recount.json`, `floor.json` and `feasibility.json` are byte-identical to the shipped
  copies.
- `d0072-rows`, from the package root: `d0072_rows.py --learnersim <clone> --commit 650ff54... --json <out>`. It exited
  0 and its output is byte-identical.
- The three `table3b-rescore` invocations in the release file are the ones `reproduce.py` runs (I compared them
  argument by argument).

**The 1.1.0 analyses' code.** `reread.py` is identical to ce81d514, `pi_band_recount.py` to e058fb33,
`rescore_3b3c.py` to 16341fa1, `d0072_rows.py` to 8e32eefa and `retention_ref.py` to 70a6b6e5. Each named commit is an
ancestor of HEAD. `consolidation.py` matched its named commit f1e20e17 at f0714c1 and at 53ed9b2, but not at f543788 (U1).

## Checks of what ships (at 53ed9b2 unless stated)

- Registry dataset `learnersim-target-registry-1-1-0`: at 650ff54, `model/targets-2.yaml`, `targets-3.yaml` and
  `targets.yaml` have the listed SHA-256s (33be2e05..., 74d3682b..., 4d33504a...). Their sizes sum to 1,829,507 bytes,
  as recorded. The SHA-256 of their `<sha256>  <path>` listing in path order is
  b72c183a550f14570a9a6b77a5a5460793d1edf074ea9df8dc2ab532ca78a731, as recorded. MATCH.
- Base digest: `checks/fast_tier.py`'s `read_digest()` is c6e49e9e1f3fa037 at both 650ff54 and e136119. The reference
  files `checks/reference/release-base-n500-seed0.json` and `base.json` at 650ff54 have the SHA-256s the release file
  lists (3ece7e15..., 30a10f88...). MATCH.
- `code/SHA256SUMS`: `sha256sum -c` passes for all 199 entries, and the files listed are exactly the files present.
  `board/package_code.py --release learning-model-2026 --check` reads "current (199 files)", so the manifest matches.
  The packaged `studies/simulation/consolidation/consolidation.py` is byte-identical, apart from the marker, to
  f1e20e17e9, the commit `1.1.0.yaml` names. The results were the same at f543788, except for that script (U1).
- The report: `board/render_report.py --release learning-model-2026 --check` reads "current". At f0714c1, a full build
  into scratch was byte-identical to the committed `index.html` and to its four executed notebooks.
- Notebooks: each of the release's four notebooks was copied alone into an empty folder and run with
  `jupyter execute`, at both commits.
  - With `RELEASE_DIR` set to the release copy (the data), all exit 0. At f543788: `rq1-components` 10 asserts,
    `rq2-calibration` 4, `rq3-advice` 6, `rq4-flights` 11. At f0714c1, `rq2-calibration` had 3 asserts.
  - Without data, each stops on its first cell with the preamble's FileNotFoundError, which says where to get the
    release and how to set `RELEASE_DIR`.
  - The release's notebooks are byte-identical to the report's.
- The redacted file count: `code/SEALED.json` lists 28 redacted files (18 of them LearnerSim copies), as Section 9
  prints.

## Numbers that changed since 1.0.0, checked with their sign

I wrote my own checker rather than using the renderer's. For every entry in the seven provenance files, it does three
things:
- it reads the source value from the release copy's outputs (byte-identical to the reruns above);
- it formats the value with the printed decimals and **its sign**;
- it requires the `in` text to occur in exactly one paragraph of the article and the printed number to occur in it.

A negative value printed without a minus is flagged. The renderer compares such a number with the absolute value, so
each flagged one was read in context.

- **272 of 272 MATCH at f543788** (261 of 261 at f0714c1). That covers Table 3 (known answers g and 95% intervals), Table
  3c, Table 3d, the recount and registry text, and the §7.2 limitations (consolidation arm BASE only: every §7.2 path
  is `arms › BASE` or `bands-1d.json` or `d0072-rows.json`).
- **Table 3b** is integers, so neither the renderer's number pattern nor mine reads it. I checked it separately
  against `table3b.new` of `rescore-3b3c-1.1.0-650ff54.json`. All four rows MATCH:
  - match the simulated ages: 19, 3, 16, 15, 1;
  - in part: 7, 0, 7, 7, 0;
  - do not match: 16, 11, 5, 5, 0;
  - total: 42 tuned, 14 not scored, 28 scored, 27 inside, 1 outside.
  So the headline **27 of 28** is confirmed. The registry counts (161 targets: 42 tuned, 45 held out, 74 diagnostic)
  equal `registry.new`.
- **Six of eight**: in the regenerated `stage-c-b1-1.1.0.json`, the verdicts are as follows.
  - PASS: B1, B3, B4, B5, B6 (novice and reversal) and B7.
  - FAIL: B2 ("no effect") and B8 ("sign +").
  - NOT EXPRESSIBLE: B9.
  That is six of the eight scored designs. B1's and B5's "size out of band" agree with the text: above the band for B1,
  below it for B5. The B2 and B8 readings (+0.026 [−0.005, +0.058] and +0.055 [+0.027, +0.082]) and their version 1
  counterparts (+0.040, −0.066) match with sign.
- **§7.2 limitation numbers**: these 18 values are negative falls, printed as "falls by" with an `abs` flag, each
  read in context:
  - the one-day-referenced falls: 0.084 and 0.090 against bands 0.009 to 0.052 and 0.015 to 0.088;
  - MF_longgap_drop: 0.051 against 0.109, band 0.072 to 0.17.
  Each direction is right. The base falls more than the band allows at 7 and 14 days, and it falls less than the band
  allows for MF_longgap_drop, so "loses too little" is right. I also checked MF_longgap_drop against LearnerSim
  `decisions/D0072-gap-and-day-carry-rows.md` at 650ff54:
  - −0.051 (seed SD 0.016), outside on every seed;
  - the source estimate −0.1089;
  - the band [−0.17, −0.072], which `targets-3.yaml` also carries.
  The long-gap retention (0.79, 0.55, 0.38, 0.21) and the B2 and B8 matched-dose intervals (0.26 [0.25, 0.28];
  0.07 [0.03, 0.10]) match consolidation arm BASE.

## Carried over from f0714c1 to f543788

Between the two copies, `diff -r` lists these files as changed:
- `1.1.0.yaml`, `REPRODUCE.md`, `reproduce.py` and `code-manifest.txt`;
- `code/SHA256SUMS`;
- `code/studies/simulation/consolidation/README.md` and `consolidation.py`;
- the new `d0072_rows.py` and `d0072-rows.json`;
- `notebooks/rq2-calibration.ipynb`.

The change to `reproduce.py` only adds the `d0072-rows` step; the `fast-tier`, `world-ensemble-quick` and reread code
is unchanged. No input of `fast-tier`, `world-ensemble-quick` or `release-1-1-0-reread` changed: the reread's script
and its shipped output, the simulator copies and the pinned commits are byte-identical. Their MATCH carries over. Every
step whose inputs changed (`copies`, `flights`, `e3-benchmark` and `e3v1-edmcup` read hashes from `1.1.0.yaml`; and
`d0072-rows`) and every quick step was rerun at f543788, as was the rq2 notebook (all four, in fact).

From f543788 to 53ed9b2, the release directory changes in only four files:
- `REPRODUCE.md`, a note on the cost column;
- `code-manifest.txt`;
- `code/SHA256SUMS`;
- `code/studies/simulation/consolidation/consolidation.py`.

The article and provenance are unchanged, and the report differs only in its digest. No step of `reproduce.py` reads
`consolidation.py`. `reproduce.py`, `1.1.0.yaml`, the notebooks and every compared output are byte-identical. Every
result at f543788 therefore carries over to 53ed9b2.

## Mismatches

**U0 (MISMATCH-explained): `copies` and `component-appendix` read DIFFERS as written.** The cause: since 4618f43c0e,
`sealed.redact_text` masks every number in free text by default. The package ships its 18 redacted LearnerSim copies
with `key_lines_only=True` (`board/package_code.py`, `expected()`). `reproduce.py`'s `redacted_form()` calls
`redact_text` without that argument, so its re-redaction of LearnerSim's file masks more numbers than the shipped copy.
The package was re-redacted in 72fc5c209e, after reproduction 7, which read MATCH.

I tested this on each of the ten files the step names. LearnerSim's file at 0119d08 has the `FILES.tsv` hash.
Redacted with `key_lines_only=True`, it equals the shipped copy byte for byte; with the default, it does not. A scratch
copy of `reproduce.py` with only that argument added reads MATCH for both steps, at both commits.

The shipped files are correct. No printed number changes, and the reader's verification step is what is wrong. It
needs a one-line fix in `reproduce.py`, line 185: add `key_lines_only=True`. It is not counted as unexplained.

**U1 (MISMATCH-explained, resolved at 53ed9b2): the packaged `consolidation.py` was not the commit the release file names.** At f543788,
`1.1.0.yaml`'s `consolidation` analysis names `consolidation.py` at f1e20e17e9. That is the version that wrote the
shipped `out/consolidation.json`, and it is the version packaged at f0714c1. The package at f543788 ships the working
tree's version instead, which carries consolidation amendment 1 (01446aadd4, f0939e2589 and 755863a510; 122 lines
differ). The cause is that the package is built from the working tree. This file is not rerun by `reproduce.py`;
`out/consolidation.json` is unchanged and the printed §7.2 numbers come from it, so no printed number changes. It is not
counted as unexplained. Still, a reader who runs the shipped script with `report` would be running amendment-1 code
that did not write the published output. Corrections 20 (53ed9b2) packaged f1e20e17's script. At the audited
commit, the package and the release file agree.

Unexplained: none.

## Notes

- **N1.** Table 3b's integer cells are covered by no provenance check: the renderer's `NUM` pattern matches decimals
  only. They match (above), but a later change to them would build without a failure.
- **N2.** Section 7.2's MF_longgap_drop paragraph ends "Source: `code/studies/simulation/consolidation/` (README and
  `out/consolidation.json`, the arm named BASE)". Its MF_longgap_drop values are not in that file. They are in
  `d0072-rows.json` (from LearnerSim D0072), which the provenance names and which the paragraph cites as "LearnerSim
  decision D0072". This is wording only.
- **N3.** `reproduce.py --ls ../ls` (a relative path) fails `pi-band-recount` and `table3b-rescore`, and makes
  `copies` read DIFFERS, because the steps run `git -C <path>` from other working folders. With an absolute path they
  run. REPRODUCE.md could say the path must be absolute, or `reproduce.py` could resolve it.
- **N4.** `reproduce.py --list` describes `pi-band-recount` as "26 of 28 at the estimated tau^2". That is Table 3d's
  estimated-τ² count, as the article prints it. The headline 27 of 28 is the registered-band count (Table 3b).
  Consistent.
- **N5.** The reread took 41 minutes on a loaded machine, against about 20 in its placement note. It is resumable and
  needed no relaunch.
- **N6.** KDD Cup 2010 files exist in this session's shared scratchpad, but no `KDD_*` variable points at them. I
  followed the brief: a corpus absent from the step's inputs is SKIPPED. Running `flight-reruns` (about 16 core-hours)
  was outside the brief and the disk budget.
- **N7.** `world-ensemble-quick` matched as REPRODUCE.md describes. `trace.json` needs Python 3.13, which was used.
- Scratch copies, the LearnerSim clone and the reread's records were deleted after the run.

reproduction: {date: 2026-12-07, by: agent, report: reproduction-8.md, unexplained_mismatches: 0, audited_commit: 53ed9b222314a752a5813cd064518df2729b56f6}
