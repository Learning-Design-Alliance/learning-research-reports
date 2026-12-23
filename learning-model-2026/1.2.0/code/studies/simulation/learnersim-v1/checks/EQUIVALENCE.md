# Equivalence with the code it was copied from

Recorded 23 Nov 2026. The simulator here was copied from the programme's working repository and its text rewritten
(decision ids, private paths, commit hashes and pointers to unpublished work removed; reasons restated in
`decisions/`). No number and no line of code was meant to change. This record shows that none did.

## What was compared

The source files (sha256):

| file | sha256 of the source copy |
|---|---|
| `world.py` | 50a64d7cb785ffedd3d3901715a6bb678da23258301cd42d099fa1a1ee3915a5 |
| `patterns.py` | 203ebb2459c312013a7c646cba8017b7a8f76ff9e94c7e22e2df00d15bcba579 |
| `response.py` | 49fee373dbc85e6bebfb5a04025d9fba48349f73e80f240130ed2f5bc4e8f336 |
| `open_tasks.py` | de81e718fed842df0bf8b998a6991ecb98ca2afb8dca181265497bcffe3338ee |
| `iafm.py` | 6b9b7deac88396a602fb847b81b501d1824cdd95542ea71b6b54af1410bc9d7c |
| `targets.py` | 48463573ad3c297f0ccac7eb57c913ee1dcc146f4764e92d74c1d0944b5ba06f |
| `consolidate.py` | 3723048db2e1c526ed795ad37269f87c5671ae57e6c8dd6e4b082d458577fd7f |
| `release_base.py` | b12e968a747d79bb5e42081ca212d057b540f829bc77ea633599841df5ffbb51 |

## 1. The code is unchanged (static check)

For every Python file, the two abstract syntax trees are equal once docstrings are blanked (comments are not in the
tree, so any change to code fails). The string constants that differ are free text only:

| file | string constants changed | what they are |
|---|---|---|
| `world.py` | 1 | an error message's decision pointer |
| `patterns.py` | 1 | the note `note_P7b` (a pointer to the pre-registration) |
| `iafm.py` | 1 | a command-line help string |
| `targets.py` | 9 | band-source labels in two dictionaries |
| `release_base.py` | 26 | `SOURCES`: decision pointers, now D-ids |
| `response.py`, `open_tasks.py`, `consolidate.py` | 0 | |

For every YAML registry (`constants.yaml`, `mechanisms.yaml`, `flight.yaml`, and `targets.yaml` read whole through
`targets_files.load()` against the unsplit source), the parsed documents have the same structure, the same keys
(seven renamed, each listed in the rewrite: `preflight-checks`, `question-gate`, `rig-gates`, `pre_band_source_change`,
`conditional_check`, and four mapping keys that were paths), and the same value for every non-string leaf; only
strings differ.

## 2. The outputs are identical (run check)

Same seeds, same settings, pinned versions (Python 3.13, numpy 2.4.6, scipy 1.17.1), `OMP_NUM_THREADS=1`, one run of
each in the source tree and in this repository:

    cd model
    OMP_NUM_THREADS=1 OVERRIDE=N_LEARNERS=500 TAG=eq python3 patterns.py --seed 0
    OMP_NUM_THREADS=1 OVERRIDE="N_LEARNERS=500,$(python3 -c 'import release_base as r; print(",".join(r.REL_OVERRIDE))')" \
        TAG=eq python3 patterns.py --seed 0

then every leaf of the two output files compared exactly (NaN equal to NaN; the wall-time and version fields left
out).

| world | leaves compared | differ |
|---|---|---|
| `world.py` defaults, 500 learners, seed 0 | 721 | 1: `note_P7b`, the free-text note above |
| release base (D0002), 500 learners, seed 0 | 721 | 1: `note_P7b` |

Every statistic (720 of 720 in each world) is identical, and the printed summaries of the runs are identical line for
line.

## 3. The fast tier's reference

The equivalence runs above used every instruction set this machine has. On GitHub's runners the same run differed
from them in the last bit of 53 statistics on some machines, and on one machine a statistic that bins learners into
thirds (`ES1_by_third`) moved a learner across a boundary. So the fast tier runs with numpy's dispatch held to the
AVX2 level and OpenBLAS's kernels to Haswell's (`checks/fast_tier.py`, `PORTABLE`), on every machine, and its
reference (`checks/reference/release-base-n500-seed0.json`) was made that way. Against the full-instruction-set run
it differs in the last bit of 53 statistics and in `ES1_by_third` / `ES1_gap_thirds` (one learner), and nowhere else.
The equivalence with the source code is the comparison in section 2, made with the same settings on both sides.

## 4. The design evaluator (added 23 Nov 2026, D0014)

What moved: `model/evaluator/` (29 files, its six aggregate outputs among them), the three modules it builds worlds with (`clean_switches.py`,
`rival_coupling_cc.py`, `discrimination_v2.py`), `model/principles/` (12 files), the certainty board's rows
(`model/certainty/board.yaml`) and the frozen pattern table (`model/out/ledger/pattern-status.json`). It does not
import `estimator.py` (E3): neither it nor anything it imports names E3 in an import, and an audit hook
on three of the runs below listed every file opened, none of them E3's.

The source copies of the code and configuration (sha256; the source tree as of 23 Nov 2026, 21:53 UTC):

| file | sha256 of the source copy |
|---|---|
| `clean_switches.py` | 4de7cff9d33efa15d60846297c6104b0049b69222fbc4411e1ff5153d84418ad |
| `discrimination_v2.py` | 14260580a7d967f5878f47653fc742af14c0fc5964b16f03de985fd64a6dc576 |
| `rival_coupling_cc.py` | def3d1b6bb0ae19d523c221b80473d37b79dc395a9f3540104226dbf1efdd9b1 |
| `evaluator/compile.py` | af3038601faf75838dec9dfdce730cb95a03cb7a970f6daf904428006e8a7780 |
| `evaluator/evaluate.py` | 281af7b38e9c534d46ecd2000692585eec7a3e7460706456e05357d27d70a086 |
| `evaluator/workarounds.py` | 322129b0730f9cd3b5afcb391374641a5bd75e655f28c3c4491bd58c309bc50c |
| `evaluator/report.py` | 811058579c933363ad9842c050d8babd18ca02974ba2b379023837a238f0ef94 |
| `evaluator/levers.yaml` | cc67c79a05bbb237dc76ea8ed1582f5ed8c3d137533fcb0c643f5c5ca9a24fee |
| `evaluator/designs/a-spaced-retrieval.yaml` | 201b1b42c45c8b20430e07d89d02e1e107d93d9e79c8f700cef1558dd5d1d9e3 |
| `evaluator/designs/b-worked-examples-fading.yaml` | 84d9d9aa94e4cd061e08973fa5c5df3562e1a1b79bb4eb1b7e4ceae5a6f1b848 |
| `evaluator/designs/c-third-grade-leaderboard.yaml` | c2f99a1eba81c9d99a664c2ff92203e86297f53fa0f3f01e2ad3f89027cb4b7f |
| `evaluator/designs/d-catalogue-adult-italian.yaml` | f20fca9da604fe3da0d4bb1131199ee27375094b88d47aaa9b6a79aadc9517e7 |
| `evaluator/designs/e-single-pack-retrieval.yaml` | 1cc4cbf20bb7ac0d69accf43dadb0b97015e635d5ee5e87bcab7d22b33620a7b |
| `principles/check_alignment.py` | a0e064aaa318af9e9cb8938467d3653bde4ef8d72427f708dcd1379c697c0b69 |
| `principles/principles.yaml` | 46796d4249aa4718aecbb78af038431454b56fdf0d71677397b31d51a04fe735 |
| `certainty/board.yaml` | 1453e490f3ef05411cb9ecc6e70b772a337b453b1ab87f045edc840064692e1b |
| `out/ledger/pattern-status.json` | 4d638e1e2e5b859db152088bd264b6b459bc299cdfb63be4d7a15510603f1067 |

**Static.** Every moved Python file has the same syntax tree as its source once docstrings are blanked. String
constants that differ: `compile.py` 1 (a hole's remedy text), `check_alignment.py` 1 (the words around the wiki's
version), `clean_switches.py` 1 (a switch description), `discrimination_v2.py` 5 (two result keys that held a
decision id, now `defect_arms_listed` and `provisional_on_defect_arm`, and three description strings); none in the
other files. Every moved YAML file parses to the same structure with the same non-string leaves; strings changed:
`levers.yaml` 1, `principles.yaml` 4, the five designs 0 (comments only). `pattern-status.json`: the same structure,
three provenance strings changed. The certainty board keeps the 35 rows the evaluator reads (`synth-*` and `mech-*`)
with the same `id` and `level`.

**Compiled plans.** `python3 compile.py designs/<design>.yaml --json` for all five designs in both trees: every leaf
identical except the remedy text of two holes (the same text change as in `levers.yaml` and `compile.py`):

| design | leaves | differ |
|---|---|---|
| a-spaced-retrieval | 818 | 0 |
| b-worked-examples-fading | 932 | 0 |
| c-third-grade-leaderboard | 1084 | 1 (a remedy's text) |
| d-catalogue-adult-italian | 620 | 2 (two remedies' text) |
| e-single-pack-retrieval | 528 | 0 |

**Runs.** The (design, world) pairs behind E1-E10, seed 0 (a spent development seed), 400 learners as the designs set
them, pinned versions as above, `OMP_NUM_THREADS=1`, one process per job, in the source tree and here:

    cd model/evaluator
    python3 evaluate.py job designs/<design>.yaml <world> 0     # writes runs/v1/<design>/<world>-seed0.json

for (a-spaced-retrieval, base), (a-spaced-retrieval, no_quitting), (b-worked-examples-fading, base),
(c-third-grade-leaderboard, base) and (d-catalogue-adult-italian, base); then every leaf of each pair of run records
compared exactly as in section 2 (`seconds` and `version` left out). Run twice: at the world's defaults, and on the
release base (D0002), by a wrapper that calls `evaluate.job` after setting each of `release_base.REL` on the world
once `evaluate.install` has built it, asserting each, and `evaluate.R58_DESIGN_FIX = True` (`release_base.HARNESS`).

| pair | leaves | differ (defaults) | differ (release base) |
|---|---|---|---|
| a-spaced-retrieval, base | 14810 | 0 | 0 |
| a-spaced-retrieval, no_quitting | 14810 | 0 | 0 |
| b-worked-examples-fading, base | 10410 | 0 | 0 |
| c-third-grade-leaderboard, base | 10410 | 0 | 0 |
| d-catalogue-adult-italian, base | 3610 | 0 | 0 |

The comparisons themselves (arm minus reference arm, the mean over the design's analysis group; E4 and E5 are the
arm's completion alone), identical in both trees:

| id | design, world | comparison | defaults | release base |
|---|---|---|---|---|
| E1 | a, base | spaced_retrieval - massed_practice, delayed_30 | +0.015125 | +0.047063 |
| E2 | a, no_quitting | the same with quitting off | +0.001125 | +0.042563 |
| E3 | a, base | massed_restudy - massed_practice, delayed_30 | +0.057125 | -0.064125 |
| E4 | a, base | massed_practice, completion | +0.192500 | +0.352500 |
| E5 | a, base | spaced_retrieval, completion | +0.560000 | +0.773750 |
| E6 | b, base | worked_then_faded - problem_solving, immediate | -0.004688 | +0.013125 |
| E7 | b, base | the same, top third of prior attainment | -0.019925 | +0.007707 |
| E8 | c, base | leaderboard - no_leaderboard, curriculum attempts | -1.207500 | -2.382500 |
| E9 | c, base | leaderboard - no_leaderboard, immediate | +0.003500 | +0.006875 |
| E10 | d, base | game_based_mastery - one_session_drill, delayed_30 | +0.034402 | -0.000931 |

These are one seed's values, for the equivalence only; the evaluator's own reports aggregate over worlds and seeds.

**Tests.** `test_evaluator.py` (41 tests) and `test_workarounds.py` (9) pass in both trees. `test_check_alignment.py`
gives the same result in both: 22 of 23 pass, and `test_principles_md_is_current` fails in both, because
`PRINCIPLES.md` was last rendered before some mechanisms' certainty rungs moved (C0 to C1). The renderer's output is
identical in both trees apart from the text edits, so the moved copy keeps the source's `PRINCIPLES.md` as it was;
rendering it again is a separate change.

## 5. Pointers restored (23 Nov 2026)

The copy had left placeholders where a pointer named a file that was not here yet ("a document not yet published",
"the pre-registration (a record not in this repository)", "a working note not in this repository" for the evaluator's files) and
empty backtick pairs where an id or a private path was removed. They were put back from the source text: for each line
(Markdown; Python comments and docstrings) or YAML string, the source text that the rewrite turns into exactly that
line was found, the rewrite run again with the pointer kept, and the result accepted only if putting the placeholder
back gave the line again. A pointer to a file here became a relative link (Markdown) or its path (code, YAML); 6 whose
file is not here say so. Empty backticks were restated in words by what had been removed (a commit, a release file, a
programme note, a decision id dropped with its punctuation).

This touched the core registries' strings (`constants.yaml`, `mechanisms.yaml`, `targets.yaml` and its two parts)
and comments and docstrings of `world.py`, `patterns.py`, `targets.py` and `consolidate.py`. For every changed Python
file the syntax tree is the same once docstrings are blanked, with no other string constant changed; for every
changed YAML file the parsed document has the same keys and non-string values, and every string that changed held a
placeholder. The fast tier is identical (BASE, IDENTITY with all 376 scalars exactly equal, PLANTS, TARGETS 41 of 41).
Strings that code prints or writes were left as they were (24 lines, among them `patterns.py`'s `note_P7b`, which the
fast tier's reference holds).

## 6. Scripts with path code (23 Nov 2026)

294 Python files that computed paths onto the source's layout, or named its history, moved with their path code put
through `model/layout.py` (D0015), with 29 other files (shell scripts, the emulator's configurations, C1 drafts and
notes). Behaviour was meant to change in three places only: where a path is computed, where the earlier history is
named, and where a decision id was part of an identifier or a result key.

**Static check.** For each moved Python file the two syntax trees, docstrings blanked, were compared node by node with
the recorded renames applied to the source's tree. Allowed: a string constant that changed (347 in 125 files, every one
free text that the code prints or writes: decision ids and commit hashes dropped from labels, messages and notes); an
expression replaced by one that goes through `layout` (138 sites in 103 files); and the one-line import of `layout`
(103 files). Every other node is equal, in all 294 files. The 138 sites:

| replaced by | sites | what it was |
|---|---:|---|
| `layout.repo(...)` | 61 | the model folder's `.parents[2]` (or a file's `.parents[3]`), the source's root |
| `layout.MODEL_REL` | 43 | the model folder's path relative to the root, in git paths, tree copies and file lists |
| `layout.history(...)` | 17 | a commit or branch of the earlier history (frozen-commit asserts, `git show` refs, branch names) |
| `layout.MODEL`, `layout.REPO` | 9 | the source checkout's absolute path |
| `layout.scratch(...)` | 7 | a session's scratch directory |
| `layout.elsewhere(...)` | 1 | a step that runs another study's code (the bridge06 harness in `traces/estimator_partk.py`) |

Two hand edits, both strings: `traces/fulltext_apply_1106.py` and `score_overlay1.py` named a branch in a printed note
and a comment.

**Runs.** Each script below was run in a copy of the source tree and a copy of this tree, same environment
(`OMP_NUM_THREADS=1`, the fast tier's instruction-set settings, `PYTHONHASHSEED=0`), and its output and exit code
compared after the two trees' paths were replaced by one placeholder and test timings blanked.

| run | result |
|---|---|
| `test_clean_switches.py` (5 tests), `test_switches.py` (7), `emulator/test_ensemble_switches.py` | identical; all pass |
| `--help` of the 32 moved scripts that take arguments (an import of each and of what it imports at load) | identical, except `target_registry.py`, whose docstring lost two decision ids |
| `score.py --selftest` (the harm rule's planted cases and mutants) | identical apart from three printed labels that lost a decision id; every mutant caught in both |
| `traces/untested_spread_flight2.py --selftest` | the same failure in both (no stored runs to read in either copy) |

The scripts' real runs read corpora or stored run records that neither copy holds, so they were not run here.

**Not moved: anything that depends on E3.** Scripts that import `estimator.py`, at load or inside a function, wait
with it: `flight2.py` and the flight-2 scripts that call it (`flight2_loader.py`, `flight2_floor.py`,
`flight2_rivals.py`, `flight2_decomp.py`, `flight2_blrplus.py`, `flight2_assist17.py`, `flight2_a12_recovery.py`,
`flight2_readopen_selftest.py`, `flight2_read_launcher.py`, `score_flight2.py`), `preflight2.py`, `score_preflight2.py`,
`prestage_s_jobs.py`, `checks.py`, the E3 trials (`e3_dfix*.py`, `e3_trial4.py`, `e3_variants.py`),
`estimator_recovery*.py` (except the two already here), `estimator_spread.py`, `realism/realism.py` and `fix1.py`,
`traces/audit_flight1_misses.py`, `traces/realism_fix1_tests.py`, and in `diag/` `missing_switches.py`,
`g6_itemfreq_clipping.py`, `g6_slopes_offset.py`, `g6_v2_diagnosis.py`, `g6_v2_screen.py`, `rate_drift_81.py`,
`row80_readouts.py`, `row243_summer_spread.py`.

**Moved, with a step that needs something not here** (each fails at that step only, with an import error or
`layout.elsewhere`'s message): `score.py`'s `--job` cost report (the process ledger), `score_flight1.py`'s readiness
note, `precheck.py`'s process log, `reflight_loader.py`'s held-out gate (`reflight.py`, not moved),
`diag/row401_rivals.py`'s re-run stage, `diag/row35_sim.py`'s two triage helpers (another study),
`traces/effort_state_whole.py`'s rig import, and `traces/estimator_partk.py`'s bridge06 step.

## 7. E3 and its forgetting comparison (added 23 Nov 2026, D0016)

What moved: `model/estimator.py` (E3), `model/e3_core.py` (new: the calibration stages and the filter step E3 had
imported from three study folders), `model/e3_forgetting_laws.py`, `model/estimator_recovery.py`,
`model/diag/e3_forgetting.py` with its outputs (`model/diag/out/e3-forgetting/`) and record
(`model/diag/E3-FORGETTING.md`), and `checks/e3_smoke.py` with its reference.

What changed in code, on purpose:
- E3's forgetting term defaults to ACT-R's law (`estimator.FORGET`; D0016). The source keeps the law it carried
  before as its default; that law is not in this repository, nor is the code it came from.
- `e3_core.py` holds copies of the functions E3 called from the source's study modules (the static 4PL fit and its
  penalised item fit, the cells, the EM prior, the stage-3 item refit, the predictive probability and the
  moment-matching step), changed only in their module prefixes.
- The first build's filter engine (`engine="fstep"`, a lazy evidence chain under the earlier law) is removed:
  `run_filter` runs E3's own engine only, and `calibrate` and `estimator_recovery.evaluate` default to it. The two
  recovery variants that named that engine stop with a message.
- The rival comparison carries six families and the control (the reference family scored with the earlier law is
  not here), and gains `--all`, which runs every step in order.
- `model/requirements.txt` gains `pandas==3.0.5`, which `e3_core.cells` uses.

The source copies (sha256; the source tree as of 23 Nov 2026, 23:43 UTC): `estimator.py`
771eeb008c0814081ffe38706693e795b842831921446088be996c966a2af1ba, `e3_forgetting_laws.py`
1eac435184f2efc585b6ee96f0a716994efa538945a7cfc3a4c8925ec57cf2b4, `estimator_recovery.py`
e8a9692bcd965c25d95cdf668e31615b23eafe820d8a9b0924a11f26b3709cd7, `diag/e3_forgetting.py`
6ad2dad8da2183789b960b0539fc670dc18dae638c14f16480d12d5b174715f6; the study modules E3 imported: the graph-state
estimators c9ba9baa90166b7b534782d9fa4a0d2d52340d10bdf6a771c6ff2c6ccae77a5f, the filter re-check's step
71ad75ea32991fe46518c23a226e2f54003741c7a2bb59c674aab5c6b62afd7f, the item calibration
c4de053ff1ac0a00c2605f382719ee2e7bcc46e22521baa5e8cd45f72d7784a0.

**Runs.** With the forgetting term set to the same law in both trees, one scoring job of the comparison
(`e3_forgetting.py --score FAMILY 0 0`) on the smoke world (`EST_SMOKE`: 400 learners, 50 days), release base,
seed 0, OBS_2PL 0, after `estimator_recovery.py --cutoff` and `--cache 0 0` in each tree, pinned versions,
`OMP_NUM_THREADS=1`. The cut-off file and the world cache are byte-identical between the trees. Every readout of
E3 (W2, W1 with the practice term off, W0: coverage at 1+ and 16+ answers, bias, ECE less the oracle's, false
mastery, gap residual, next-answer log loss, clipped sites, the fitted practice slope and gap term) is identical, for
every family; only the job's wall time differs:

| family | leaves | differ |
|---|---|---|
| ACTR (the default here) | 47 | 0 |
| NONE | 41 | 0 |
| POW-WE | 43 | 0 |
| POW-FIT | 43 | 0 |
| EXP-FIT | 42 | 0 |
| MCM (Amendment 1) | 50 | 0 |
| RSIM | 53 | 0 |

The JSON files, wall time removed, are byte-identical. The full comparison's outputs in `diag/out/e3-forgetting/`
were produced in the source tree; `--report` run here on them gives the same verdict and scores: the verdict, the floor, the fits, every family's per-seed values and the candidates' scores are identical (the source's second scoring, with the earlier law's family added, is not made here).

**The CI check.** `checks/e3_smoke.py` repeats the ACT-R job with the fast tier's instruction-set settings and
compares it with `checks/reference/e3-smoke-actr-seed0-obs0.json` (made so); on this machine 7 floats differ from the
unrestricted run, all within 1e-9 relative.

## 8. The scripts that use E3, and the mechanism registry's checker (added 24 Nov 2026, D0019, D0020)

37 scripts that call E3 moved (D0020), and six files that were waiting for a single reason: the mechanism registry's
checker and its test (`mechanisms_registry.py`, `test_mechanisms_registry.py`) with the diagnosis that imports it
(`diag/row28_chunk_rt_halfa.py`), the certainty board's checker and renderer (`certainty/certainty.py`), and two
small calculations (`reviews/2026-10-31-v7t2-calc/noharm.py`, `reviews/2026-10-31-v7u2-calc/noharm.py`). With them,
the outputs the registry checker and `subsystems.py --export` read: `out/discrimination-v2/result-fixed.json`,
`out/NOCHUNKS-R5.txt`, the 22 `out/fan-ablation-*.json` and `traces/item_memory_rig1/{floor,rig1}.json` (string values
cleaned as for every moved file; keys, structure and every number equal; one key that held a decision id,
`provisional_fixed_arms`, renamed, and no code reads it).

**Static check.** For each of the 43 Python files, the two syntax trees, docstrings blanked and four renamed names
(`SCRATCH_ROOT` and three constants, D0020) mapped back, were unparsed and compared line by line. Every differing line
is one of: a string literal that differs (136: 36 are the self-tests' invented decision ids in this log's form, and
the rest held whitespace in the source and were rewritten as text, each read, with thirteen labels and strings the
rewrite had left without their subject restated by hand); a site through
`layout` (130 lines: `MODEL_REL` 91, `outside` 24, `repo` 22, `need` 17, `history` 13, `scratch` 10, `MODEL`,
`REPO`, `elsewhere` 2); an import of `e3_core` for `gstate`, `calibrate` or `fstep` (8); the one-line `layout`
import; and the changes D0019 and D0020 list (the registry's D-record ids and restated pointers, the targets read
through `targets_files`, the certainty board's owners and its refusal of the earlier repository's embargoed folder,
the self-tests' D-form ids and planted commit `0000000`, the three stops). No other line differs.

**Runs**, in a copy of the source tree at its last commit and in this tree, `OMP_NUM_THREADS=1`,
`PYTHONHASHSEED=0`, and with E3's forgetting term set to ACT-R's law in both (the source's default is the earlier
law); outputs compared after the trees' paths were replaced by one placeholder:

| run | result |
|---|---|
| `checks.py` (170 tests) | 162 of the 167 named results identical. The five that differ: the comparison with the first filter engine fails in the source (it runs the earlier law) and is skipped here, with its reason; one test skips here for a fit output that is not here (`out/srl-fit-v7p5.json`); three error here for files that are not here (`jobs/v8e4-tests.sh`, `out/patterns-v7k-ee-wt500-cnr-seed0.json`) or for a target row read from the registry's first part only (`P8_pre_post`, through `target_registry.load()`). `StateEstimator.test_decay_before_read` fails in both, identically: with ACT-R's law the claim-time posterior differs from the filter's predictive for a probe answer at the same time by 5.1e-4 in the mean; it passes only with the earlier law |
| `--help` of the 36 other scripts | identical output and exit code for 30 (17 of them print their docstring, which differs as text). Five stop here with `layout.need`'s message where the source loads the first re-flight's driver or flight 1's module: `flight2.py`, `flight2_readopen_selftest.py`, `score_flight2.py`, `score_preflight2.py`, `traces/audit_flight1_misses.py`. `flight2_read_launcher.py` refuses to run from inside the repository it serves: here that is this checkout (`layout.REPO`), while the source copy, outside the source checkout, printed its usage |
| `prestage_s_jobs.py` | its five job lists byte-identical to the source's committed files (written to a scratch copy, not committed here) |
| `realism/realism.py --smoke` | identical |
| `test_mechanisms_registry.py` | passes in both: all ten mutations fire and the live records are clean |
| `noharm.py` (both) | identical apart from one printed label (`Beta(.5,.5) prior:`) |
| `certainty.py`'s `render()` on this repository's board and ledger | identical to the source module's |

`mechanisms_registry.py --check` here reports 17 problems where the source reports none: 7 evidence paths name files
that are not here (five C1 drafts and the state-estimator design note, kept back for product content, and the clock
study's result, not moved), and 10 `isolation.block` values differ from `out/ledger/subsystems.json` as
`subsystems.py --export` builds it here. Nine of the ten go when the export reads the whole target registry
(`subsystems.py` reads `targets.yaml`, the first of its three parts, only); the last, item memory's block, remains.
`certainty.py --check` here reports 176 numbers whose cited files are not here (files of other studies and outputs
not moved). Neither check runs in CI; `test_mechanisms_registry.py` does.

Not run, and why: flight 2's scripts and the E3 trials read the spent corpora or flight 1's caches, which are not
here, or import the re-flight's driver; `diag/row243_summer_spread.py smoke` and the other clone-lab runs freeze the
model at a commit of the history they were written in; `estimator_recovery_gapresize.py` and `_gapobs.py` run full
two-year worlds (not a small fixed input).

## 9. The target registry read whole (24 Nov 2026)

The registry is split into `model/targets.yaml`, `targets-2.yaml` and `targets-3.yaml` (60, 58 and 33 entries) to stay
under the 1 MB limit. Before this change, `target_registry.load()` and 33 other scripts opened `targets.yaml` alone and
saw 60 of the 151 entries without saying so. Every reader now goes through `targets_files.load()` (or
`target_registry.load()`, which calls it), every writer through `targets_files.dump()`, the two text editors run over
`targets_files.parts()`, file lists that copy or pin the registry name every part, and the adoption manifest hashes
every part (`targets_files.sha256()`). `tools/check_targets_reads.py`, run in CI, fails on any script that builds the
path to `targets.yaml` itself.

- `target_registry.load()`: 151 entries (was 60), as in the private repository's unsplit file.
- `subsystems.py --export` here against the private code's export from a clean copy of its current head: the same five
  blocks with the same members and the same targets. The static statement and edge counts differ by the two world.py
  switches the private repository holds and this one does not yet (fix-queue rows 406 and 407), not by this change.
- The fast tier passes, unchanged (376 values exact, 41 of 41 targets).

## 8. The summer sittings' occasion draws (added 24 Nov 2026, D0022)

The fast tier's reference (`checks/reference/release-base-n500-seed0.json`) was regenerated with `--update-reference`
in the commit that gives the summer-loss statistic's two sittings their own occasion draws. The release base is
unchanged (base digest 86d19a688bb91113). Against the earlier reference exactly two of the 376 statistics differ, both
read off the before sitting: `P13_summer_loss` .23265 -> .23458 (a fast target; band [.05, .35]) and `SU5_obs_r`
-.46649 -> -.45430 (report-only). Every other statistic is identical, as expected: the before sitting's draw comes
from its own stream and no other statistic reads that sitting. With `OCC_SD` 0 the code gives the earlier output bit
for bit. The switch added just before (D0021) is off and changes nothing here.

## 10. The same-day rule joins the release base (24 Nov 2026, D0025)

The release base gains `R401_SD` 3, so its digest moves from 86d19a688bb91113 to 7d366b40e642d4f8. The fast tier's
reference (`checks/reference/release-base-n500-seed0.json`, `base.json`) was regenerated with
`python3 checks/fast_tier.py --update-reference`, and the seed SDs (`checks/fast-targets-sd.json`) with `--measure-sd`
(16 spent seeds, 500 learners, the CI settings, `PORTABLE`), both on the new base, in the same commit.

What moved. Against the earlier reference, 345 of the 375 scalars differ (the fast world, seed 0), 40 of them fast
targets. The largest is the testing effect, `P9_testing` .754 -> .376 (band [.2, .9]); the only fast target outside its
band on seed 0 is `AT5_d`, [sealed] -> [sealed] against a lower edge of [sealed], a near miss ([sealed] seed SDs). Over the 16 SD
seeds, only `P9_testing`'s mean moves by more than 3 standard errors (.753 -> .367; SD .046 -> .044); every other
target's 16-seed mean moves by less. The SDs that changed by more than a quarter: `P2_achievement` .024 -> .015,
`P8_pre_post` [sealed] -> [sealed], `P13_summer_loss` [sealed] -> [sealed], `PH_supportive` [sealed] -> [sealed], `AT5_d` [sealed] -> [sealed],
`TG_ratio` .215 -> .135, `C4S_top` .032 -> .023, `C4S_gap` .034 -> .045.

The RULE self-test's in-band case used the reference's own value, which assumed the reference passes every target.
On this base the reference is itself a near miss on `AT5_d`, so that one case now moves the value to its nearest band
edge (an in-band value must still pass); every other case is unchanged, and TARGETS still reads the run's own value.
With the rule broken as in D0023 (a 3-SD threshold; no near misses; everything passing) the self-test reports 75, 75
and 343 wrong cases. The fast tier passes: RULE, BASE, IDENTITY (376 of 376 exact), PLANTS, TARGETS 42 of 43 with one
near miss, `AT5_d`, read in band at full size (D0024: [sealed] over seeds 0-3 at N 1500).

E3's smoke check (`checks/e3_smoke.py`) also runs on the release base, so its reference
(`checks/reference/e3-smoke-actr-seed0-obs0.json`) was regenerated with `--update-reference` in the same commit; at
the commit before, the check passes on the old base. Its readouts move with the base (W2's 80% coverage of learners
with 16 or more answers .774 -> .730, its bias -.273 -> -.282, its calibration error above the oracle's .070 -> .054;
`false_mastery` on W2 was not computable before and reads .323 now). The smoke world's numbers are for the check only.

## 11. World.py's defaults are the release base (24 Nov 2026, D0026)

The release base is unchanged (digest 7d366b40e642d4f8); its 18 settings that differed from `world.py`'s defaults are
now those defaults. The fast tier runs the code as it stands (no base override) and its BASE check also requires
`release_base.WORLD_DEFAULTS_ARE_REL`. Its reference was regenerated with `--update-reference` and is identical, byte
for byte, to the one made by override on the same base (376 of 376 statistics exactly), which is the expected result:
the defaults are that base. Both directions were checked: world.py's defaults give the release base's reference, and
the 18 earlier defaults, written as an override on this tree, give every statistic of the commit before on its world
defaults (fast world, seed 0; 377 of 377 exactly). E3's smoke check reads the base through `release_base.REL` and is
unchanged.

## 12. The final calibration pass's settled changes (26 Nov 2026, D0029)

The release base moves from 27c8636ceda0d0c5 to ee7be3200aeb46cd (nine keys; the fast tier reads it with R5 off as
edaf43761f67e507). The reference and seed SDs were regenerated (`--measure-sd`, `--update-reference`) and the fast
tier passes: RULE, BASE, IDENTITY (376 of 376 exact), PLANTS, TARGETS 43 of 43 with no near miss. 349 of 375 fast-world
statistics changed. The state-estimator smoke reference was regenerated and its check passes.
